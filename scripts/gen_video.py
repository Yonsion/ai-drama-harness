#!/usr/bin/env python3
"""Generate a shot video with HappyHorse 1.1 (DashScope async API).

mode "i2v" (default): first-frame image -> video. The aspect ratio follows the first frame.
mode "t2v": text -> video (uses project aspect_ratio).

The task_id is written into the shot JSON immediately after submission, so a re-run
resumes polling instead of submitting (and paying for) a second task.

Example:
  gen_video.py --project projects/demo --shot episodes/ep01/shots/003.json
"""
import argparse
import json
import time
from pathlib import Path

import common as c

POLL_SECONDS = 15
TIMEOUT_SECONDS = 30 * 60


def build_prompt(shot, language):
    parts = [shot.get("video_prompt", "").strip()]
    for line in shot.get("dialogue", []):
        who = line.get("speaker", "")
        emo = f"（{line['emotion']}）" if line.get("emotion") else ""
        parts.append(f"{who}{emo}说：“{line['text']}”")
    parts.append(c.VIDEO_LANG_HINT.get(language, ""))
    return "。".join(p.strip("。 ") for p in parts if p)


def poll(task_id, timeout=TIMEOUT_SECONDS):
    url = f"{c.base_url()}/api/v1/tasks/{task_id}"
    start = time.time()
    while True:
        resp = c.http_json("GET", url, timeout=60)
        out = resp.get("output", {})
        status = out.get("task_status")
        print(f"  task {task_id[:8]}… {status}", flush=True)
        if status in ("SUCCEEDED", "FAILED", "CANCELED", "UNKNOWN"):
            return resp
        if time.time() - start > timeout:
            c.die(f"timeout waiting for task {task_id}; re-run to keep polling")
        time.sleep(POLL_SECONDS)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--shot", required=True, help="shot JSON path relative to the project")
    ap.add_argument("--resolution", choices=["480P", "720P", "1080P"])
    ap.add_argument("--seed", type=int)
    ap.add_argument("--force", action="store_true", help="ignore a stored task_id and submit a new task")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    pdir = c.project_dir(args.project)
    project, style, models = c.load_project(pdir)
    language = project.get("language", "zh-CN")
    shot_path = pdir / args.shot
    shot = c.load_json(shot_path)

    mode = shot.get("mode", "i2v")
    resolution = args.resolution or style.get("video_resolution", "720P")
    duration = max(3, min(15, int(round(shot.get("duration_sec", 5)))))
    prompt = build_prompt(shot, language)
    params = {"resolution": resolution, "duration": duration, "watermark": False}
    if args.seed is not None:
        params["seed"] = args.seed

    inp = {"prompt": prompt}
    if mode == "i2v":
        frame = shot.get("assets", {}).get("first_frame")
        if not frame:
            c.die("i2v shot has no assets.first_frame; run gen_image.py first")
        inp["media"] = [{"type": "first_frame", "url": c.to_media_url(frame, pdir)}]
        model = models["video_i2v"]
    elif mode == "t2v":
        params["ratio"] = project.get("aspect_ratio", "9:16")
        model = models["video_t2v"]
    else:
        c.die(f"unsupported mode: {mode} (use i2v or t2v)")

    body = {"model": model, "input": inp, "parameters": params}

    if args.dry_run:
        shown = json.loads(json.dumps(body))
        for m in shown["input"].get("media", []):
            m["url"] = m["url"][:60] + "...(truncated)"
        print(json.dumps(shown, ensure_ascii=False, indent=2))
        return

    gen = shot.setdefault("generation", {})
    task_id = None if args.force else gen.get("video", {}).get("task_id")
    if task_id and shot.get("status") == "video_generating":
        print(f"Resuming existing task {task_id}")
    else:
        url = f"{c.base_url()}/api/v1/services/aigc/video-generation/video-synthesis"
        resp = c.http_json("POST", url, body, headers={"X-DashScope-Async": "enable"}, timeout=120, retries=0)
        task_id = resp.get("output", {}).get("task_id")
        if not task_id:
            c.die(f"submit failed: {json.dumps(resp, ensure_ascii=False)[:800]}")
        gen["video"] = {"model": model, "task_id": task_id, "submitted_at": c.now(),
                        "resolution": resolution, "duration": duration}
        shot["status"] = "video_generating"
        c.save_json(shot_path, shot)
        print(f"Submitted task {task_id}")

    resp = poll(task_id)
    out = resp.get("output", {})
    if out.get("task_status") != "SUCCEEDED":
        shot["status"] = "failed"
        gen["video"]["error"] = {"code": out.get("code"), "message": out.get("message"),
                                 "status": out.get("task_status")}
        c.save_json(shot_path, shot)
        c.die(f"video task {out.get('task_status')}: {out.get('code')} {out.get('message')}")

    video_rel = str(Path(args.shot).parent.parent / "assets" / "videos" / f"{shot['shot_id']}.mp4")
    c.download(out["video_url"], pdir / video_rel)
    usage = resp.get("usage", {})
    c.ledger_append(
        pdir, kind="video", model=model, resolution=resolution,
        seconds=usage.get("duration", duration), shot=shot["shot_id"], request_id=resp.get("request_id"),
    )
    shot.setdefault("assets", {})["video"] = video_rel
    shot["status"] = "video_generated"
    gen["video"].update({"finished_at": c.now(), "request_id": resp.get("request_id")})
    gen["video"].pop("error", None)
    c.save_json(shot_path, shot)
    print(f"OK video saved: {pdir / video_rel}")


if __name__ == "__main__":
    main()
