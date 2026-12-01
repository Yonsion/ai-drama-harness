#!/usr/bin/env python3
"""Generate an image with qwen-image-3.0-pro (DashScope sync API).

Two modes:
  --shot episodes/ep01/shots/003.json   generate the first frame of a shot and update the shot JSON
  --prompt "..." --out bible/assets/x.png   free mode (character sheets, scene plates)

Examples:
  gen_image.py --project projects/demo --shot episodes/ep01/shots/003.json
  gen_image.py --project projects/demo --prompt "林晚，三视图" --out bible/assets/linwan.png
  gen_image.py --project projects/demo --shot ... --dry-run
"""
import argparse
import json
from pathlib import Path

import common as c


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--shot", help="shot JSON path relative to the project")
    ap.add_argument("--prompt")
    ap.add_argument("--prompt-file")
    ap.add_argument("--out", help="output path relative to the project (free mode)")
    ap.add_argument("--ref", action="append", default=[], help="reference image (path rel. to project, or URL); max 3")
    ap.add_argument("--size", help='override size, e.g. "1080*1920"')
    ap.add_argument("--negative")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--no-style", action="store_true", help="do not prepend style prompt_prefix")
    ap.add_argument("--dry-run", action="store_true", help="print the request body and exit")
    args = ap.parse_args()

    pdir = c.project_dir(args.project)
    project, style, models = c.load_project(pdir)
    language = project.get("language", "zh-CN")
    aspect = project.get("aspect_ratio", "9:16")

    shot = shot_path = None
    refs = list(args.ref)
    prompt = args.prompt
    if args.prompt_file:
        prompt = Path(args.prompt_file).read_text(encoding="utf-8").strip()

    if args.shot:
        shot_path = pdir / args.shot
        shot = c.load_json(shot_path)
        prompt = prompt or shot.get("image_prompt")
        refs = refs or shot.get("reference_images", [])
        out_rel = args.out or str(
            Path(args.shot).parent.parent / "assets" / "frames" / f"{shot['shot_id']}.png"
        )
    else:
        if not args.out:
            c.die("--out is required in free mode")
        out_rel = args.out

    if not prompt:
        c.die("no prompt: pass --prompt/--prompt-file or set image_prompt in the shot")
    if len(refs) > 3:
        print(f"WARN: qwen-image-3.0 accepts at most 3 reference images; using the first 3 of {len(refs)}")
        refs = refs[:3]

    parts = []
    if style.get("prompt_prefix") and not args.no_style:
        parts.append(style["prompt_prefix"])
    parts.append(prompt)
    parts.append(c.IMAGE_LANG_HINT.get(language, ""))
    full_prompt = "，".join(p.strip("，。 ") for p in parts if p)

    content = [{"image": c.to_media_url(r, pdir)} for r in refs]
    content.append({"text": full_prompt})
    params = {
        "n": 1,
        "size": args.size or c.ASPECT_TO_SIZE.get(aspect, "1080*1920"),
        "watermark": False,
        "prompt_extend": style.get("prompt_extend", True),
    }
    negative = args.negative or style.get("negative_prompt")
    if negative:
        params["negative_prompt"] = negative
    if args.seed is not None:
        params["seed"] = args.seed

    body = {
        "model": models["image"],
        "input": {"messages": [{"role": "user", "content": content}]},
        "parameters": params,
    }

    if args.dry_run:
        shown = json.loads(json.dumps(body))
        for item in shown["input"]["messages"][0]["content"]:
            if "image" in item:
                item["image"] = item["image"][:60] + "...(truncated)"
        print(json.dumps(shown, ensure_ascii=False, indent=2))
        return

    url = f"{c.base_url()}/api/v1/services/aigc/multimodal-generation/generation"
    resp = c.http_json("POST", url, body, timeout=600)
    try:
        image_url = resp["output"]["choices"][0]["message"]["content"][0]["image"]
    except (KeyError, IndexError, TypeError):
        c.die(f"unexpected response: {json.dumps(resp, ensure_ascii=False)[:800]}")

    dest = c.download(image_url, pdir / out_rel)
    usage = resp.get("usage", {})
    c.ledger_append(
        pdir, kind="image", model=body["model"], count=usage.get("output_image_count", 1),
        size=params["size"], ref_count=len(refs), shot=shot["shot_id"] if shot else None,
        request_id=resp.get("request_id"),
    )

    if shot is not None:
        shot.setdefault("assets", {})["first_frame"] = out_rel
        shot["status"] = "frame_generated"
        shot.setdefault("generation", {})["image"] = {
            "model": body["model"], "at": c.now(), "request_id": resp.get("request_id"),
            "seed": args.seed,
        }
        c.save_json(shot_path, shot)
    print(f"OK image saved: {dest}")


if __name__ == "__main__":
    main()
