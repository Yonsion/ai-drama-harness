#!/usr/bin/env python3
"""Generate an image with a registered image model (default: qwen-image-3.0-pro).

Two modes:
  --shot episodes/ep01/shots/003.json   generate the first frame of a shot and update the shot JSON
  --prompt "..." --out bible/assets/x.png   free mode (character sheets, scene plates)

Model choice (highest priority first): --model > shot.image_model > project.json models.image
List models: gen_image.py --project P --list-models

Examples:
  gen_image.py --project projects/demo --shot episodes/ep01/shots/003.json
  gen_image.py --project projects/demo --prompt "林晚，三视图" --out bible/assets/linwan.png
  gen_image.py --project projects/demo --shot ... --model other-image --dry-run
"""
import argparse
import json
from pathlib import Path

import common as c
import providers


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--model", help="image model key from config/models.json")
    ap.add_argument("--list-models", action="store_true")
    ap.add_argument("--shot", help="shot JSON path relative to the project")
    ap.add_argument("--prompt")
    ap.add_argument("--prompt-file")
    ap.add_argument("--out", help="output path relative to the project (free mode)")
    ap.add_argument("--ref", action="append", default=[], help="reference image (path rel. to project, or URL)")
    ap.add_argument("--size", help='override size, e.g. "1080*1920"')
    ap.add_argument("--negative")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--no-style", action="store_true", help="do not prepend style prompt_prefix")
    ap.add_argument("--dry-run", action="store_true", help="print the request body and exit")
    args = ap.parse_args()

    pdir = c.project_dir(args.project)
    if args.list_models:
        for k, v in providers.load_registry(pdir)["image"].items():
            if not k.startswith("_"):
                print(f"{k}\tprovider={v['provider']}\tmax_refs={v.get('max_refs')}")
        return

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
        out_rel = args.out or str(Path(args.shot).parent.parent / "assets" / "frames" / f"{shot['shot_id']}.png")
    else:
        if not args.out:
            c.die("--out is required in free mode")
        out_rel = args.out
    if not prompt:
        c.die("no prompt: pass --prompt/--prompt-file or set image_prompt in the shot")

    key = args.model or (shot or {}).get("image_model") or models["image"]
    key, entry, provider = providers.resolve("image", key, pdir)

    max_refs = entry.get("max_refs", 0)
    if len(refs) > max_refs:
        print(f"WARN: {key} accepts at most {max_refs} reference images; using the first {max_refs} of {len(refs)}")
        refs = refs[:max_refs]

    parts = []
    if style.get("prompt_prefix") and not args.no_style:
        parts.append(style["prompt_prefix"])
    parts.append(prompt)
    parts.append(c.IMAGE_LANG_HINT.get(language, ""))
    full_prompt = "，".join(p.strip("，。 ") for p in parts if p)

    size = args.size or c.ASPECT_TO_SIZE.get(aspect, "1080*1920")
    body = provider.build_image_body(
        entry, key, full_prompt, [c.to_media_url(r, pdir) for r in refs], size,
        args.negative or style.get("negative_prompt"), args.seed, style.get("prompt_extend", True),
    )

    if args.dry_run:
        print(f"# model key: {key}")
        print(c.redact_json(body))
        return

    res = provider.generate_image(entry, body)
    dest = c.download(res["url"], pdir / out_rel)
    c.ledger_append(pdir, kind="image", model=key, count=res.get("count", 1), size=size,
                    ref_count=len(refs), shot=shot["shot_id"] if shot else None,
                    request_id=res.get("request_id"))

    if shot is not None:
        shot.setdefault("assets", {})["first_frame"] = out_rel
        shot["status"] = "frame_generated"
        shot.setdefault("generation", {})["image"] = {
            "model": key, "at": c.now(), "request_id": res.get("request_id"), "seed": args.seed}
        c.save_json(shot_path, shot)
    print(f"OK image saved: {dest}  (model: {key})")


if __name__ == "__main__":
    main()
