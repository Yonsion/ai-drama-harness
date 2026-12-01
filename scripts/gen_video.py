#!/usr/bin/env python3
"""Generate a shot video with a registered video model (HappyHorse, Kling, ...).

mode "i2v" (default): first-frame image -> video. The aspect ratio follows the first frame.
mode "t2v": text -> video (uses project aspect_ratio).

Model choice (highest priority first): --model > shot.video_model > project.json models.video
Quality tier: --tier > shot.video_tier > style.video_resolution (mapped per model: 720P -> std for Kling)

The task_id is written into the shot JSON right after submission, so a re-run
resumes polling instead of submitting (and paying for) a second task.

Examples:
  gen_video.py --project projects/demo --shot episodes/ep01/shots/003.json
  gen_video.py --project projects/demo --shot ... --model kling-v3-turbo --tier std
  gen_video.py --project projects/demo --list-models
"""
import argparse
import time
from pathlib import Path

import common as c
import providers

POLL_SECONDS = 15
TIMEOUT_SECONDS = 30 * 60


def build_prompt(shot, language, entry):
    parts = [shot.get("video_prompt", "").strip()]
    for line in shot.get("dialogue", []):
        who = line.get("speaker", "")
        emo = f"（{line['emotion']}）" if line.get("emotion") else ""
        parts.append(f"{who}{emo}说：“{line['text']}”")
    if entry.get("audio") != "none":
        parts.append(c.VIDEO_LANG_HINT.get(language, ""))
    return "。".join(p.strip("。 ") for p in parts if p)


def pick_tier(entry, requested):
    tiers = entry.get("tiers", [])
    if requested in tiers:
        return requested
    mapped = entry.get("resolution_map", {}).get(requested)
    if mapped:
        return mapped
    return entry.get("default_tier", tiers[0] if tiers else requested)


def poll(provider, entry, task_id, timeout=TIMEOUT_SECONDS):
    start = time.time()
    while True:
        res = provider.poll_video(entry, task_id)
        print(f"  task {task_id[:8]}… {res['status']}", flush=True)
        if res["status"] in ("succeeded", "failed"):
            return res
        if time.time() - start > timeout:
            c.die(f"timeout waiting for task {task_id}; re-run to keep polling")
        time.sleep(POLL_SECONDS)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--model", help="video model key from config/models.json")
    ap.add_argument("--list-models", action="store_true")
    ap.add_argument("--shot", help="shot JSON path relative to the project")
    ap.add_argument("--tier", help="quality tier: 480P/720P/1080P, or std/pro for Kling")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--force", action="store_true", help="ignore a stored task_id and submit a new task")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    pdir = c.project_dir(args.project)
    if args.list_models:
        for k, v in providers.load_registry(pdir)["video"].items():
            if not k.startswith("_"):
                print(f"{k}\tprovider={v['provider']}\tduration={v.get('duration')}\t"
                      f"audio={v.get('audio')}\ttiers={v.get('tiers')}")
        return
    if not args.shot:
        c.die("--shot is required")

    project, style, models = c.load_project(pdir)
    language = project.get("language", "zh-CN")
    shot_path = pdir / args.shot
    shot = c.load_json(shot_path)
    gen = shot.setdefault("generation", {})

    stored = gen.get("video", {})
    resuming = (not args.force and stored.get("task_id") and shot.get("status") == "video_generating")
    key = stored.get("model_key") if resuming else (args.model or shot.get("video_model") or models["video"])
    key, entry, provider = providers.resolve("video", key, pdir)

    mode = shot.get("mode", "i2v")
    requested = args.tier or shot.get("video_tier") or style.get("video_resolution")
    tier = pick_tier(entry, requested)
    lo, hi = entry.get("duration", [3, 15])
    duration = max(lo, min(hi, int(round(shot.get("duration_sec", 5)))))
    prompt = build_prompt(shot, language, entry)

    first_frame = None
    if mode == "i2v":
        frame = shot.get("assets", {}).get("first_frame")
        if not frame:
            c.die("i2v shot has no assets.first_frame; run gen_image.py first")
        first_frame = c.to_media_url(frame, pdir)
    elif mode != "t2v":
        c.die(f"unsupported mode: {mode} (use i2v or t2v)")

    body = provider.build_video_body(
        entry, key, mode, prompt, first_frame, duration, tier,
        project.get("aspect_ratio", "9:16"), args.seed, project.get("audio", True),
    )

    if args.dry_run:
        print(f"# model key: {key}  tier: {tier}  duration: {duration}s")
        print(c.redact_json(body))
        return

    if resuming:
        task_id = stored["task_id"]
        print(f"Resuming existing task {task_id} ({key})")
    else:
        task_id = provider.submit_video(entry, body)
        gen["video"] = {"model_key": key, "task_id": task_id, "submitted_at": c.now(),
                        "tier": tier, "duration": duration}
        shot["status"] = "video_generating"
        c.save_json(shot_path, shot)
        print(f"Submitted task {task_id} ({key}, {tier}, {duration}s)")

    res = poll(provider, entry, task_id)
    if res["status"] != "succeeded":
        shot["status"] = "failed"
        gen["video"]["error"] = {"code": res.get("code"), "message": res.get("message")}
        c.save_json(shot_path, shot)
        c.die(f"video task failed: {res.get('code')} {res.get('message')}")

    video_rel = str(Path(args.shot).parent.parent / "assets" / "videos" / f"{shot['shot_id']}.mp4")
    c.download(res["video_url"], pdir / video_rel)
    c.ledger_append(pdir, kind="video", model=key, tier=gen["video"].get("tier", tier),
                    seconds=res.get("seconds") or gen["video"].get("duration", duration),
                    shot=shot["shot_id"], request_id=res.get("request_id"))
    shot.setdefault("assets", {})["video"] = video_rel
    shot["status"] = "video_generated"
    gen["video"].update({"finished_at": c.now(), "request_id": res.get("request_id")})
    gen["video"].pop("error", None)
    c.save_json(shot_path, shot)
    print(f"OK video saved: {pdir / video_rel}  (model: {key})")


if __name__ == "__main__":
    main()
