#!/usr/bin/env python3
"""Cost tracking from ledger.jsonl, per model.

  cost.py report   --project projects/demo
  cost.py estimate --images 120 --video-seconds 900 [--image-model K] [--video-model K] [--tier 720P]
                   [--project projects/demo]

Unit prices come from config/pricing.json (or <project>/pricing.json override):
  image_per_image[model], video_per_second[model][tier]
A null/missing price means "usage only".
"""
import argparse
import collections
import json
from pathlib import Path

import common as c

REPO = Path(__file__).resolve().parent.parent


def load_pricing(pdir):
    if pdir and (pdir / "pricing.json").exists():
        return c.load_json(pdir / "pricing.json")
    return c.load_json(REPO / "config" / "pricing.json")


def money(v, cur):
    return "n/a (price not set)" if v is None else f"{v:.2f} {cur}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["report", "estimate"])
    ap.add_argument("--project")
    ap.add_argument("--images", type=int, default=0)
    ap.add_argument("--video-seconds", type=float, default=0)
    ap.add_argument("--image-model", default=c.DEFAULT_MODELS["image"])
    ap.add_argument("--video-model", default=c.DEFAULT_MODELS["video"])
    ap.add_argument("--tier", default="720P")
    args = ap.parse_args()

    pdir = c.project_dir(args.project) if args.project else None
    pricing = load_pricing(pdir)
    cur = pricing.get("currency", "CNY")
    img_prices = pricing.get("image_per_image") or {}
    vid_prices = pricing.get("video_per_second") or {}

    if args.cmd == "estimate":
        ip = img_prices.get(args.image_model)
        vp = (vid_prices.get(args.video_model) or {}).get(args.tier)
        total = None if (ip is None and vp is None) else (ip or 0) * args.images + (vp or 0) * args.video_seconds
        print(f"images={args.images} ({args.image_model})  video={args.video_seconds}s ({args.video_model}/{args.tier})")
        print(f"estimated cost: {money(total, cur)}")
        return

    if not pdir:
        c.die("--project required for report")
    images, secs = collections.Counter(), collections.Counter()
    for line in (pdir / "ledger.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        e = json.loads(line)
        if e.get("kind") == "image":
            images[e.get("model", "?")] += e.get("count", 1)
        elif e.get("kind") == "video":
            secs[(e.get("model", "?"), e.get("tier") or e.get("resolution", "?"))] += e.get("seconds", 0)

    total, priced = 0.0, True
    for model, n in images.items():
        print(f"image  {model}: {n} images")
        p = img_prices.get(model)
        if p is None:
            priced = False
        else:
            total += n * p
    for (model, tier), s in secs.items():
        print(f"video  {model} [{tier}]: {s}s")
        p = (vid_prices.get(model) or {}).get(tier)
        if p is None:
            priced = False
        else:
            total += s * p
    if not images and not secs:
        print("no usage recorded yet")
    print(f"total cost: {money(total if priced else None, cur)}"
          + ("" if priced else "  (some prices unset -> usage only)"))


if __name__ == "__main__":
    main()
