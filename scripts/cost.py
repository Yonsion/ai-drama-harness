#!/usr/bin/env python3
"""Cost tracking from ledger.jsonl.

  cost.py report   --project projects/demo
  cost.py estimate --images 120 --video-seconds 900 [--res 720P] [--project projects/demo]

Unit prices come from config/pricing.json (or <project>/pricing.json override).
If a price is null only usage is reported.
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
    ap.add_argument("--res", default="720P")
    args = ap.parse_args()

    pdir = c.project_dir(args.project) if args.project else None
    pricing = load_pricing(pdir)
    cur = pricing.get("currency", "CNY")
    img_price = pricing.get("image_per_image")
    vid_price = (pricing.get("video_per_second") or {})

    if args.cmd == "estimate":
        p = vid_price.get(args.res)
        total = None
        if img_price is not None or p is not None:
            total = (img_price or 0) * args.images + (p or 0) * args.video_seconds
        print(f"images={args.images} video_seconds={args.video_seconds} res={args.res}")
        print(f"estimated cost: {money(total, cur)}")
        return

    if not pdir:
        c.die("--project required for report")
    images, secs = 0, collections.Counter()
    for line in (pdir / "ledger.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        e = json.loads(line)
        if e.get("kind") == "image":
            images += e.get("count", 1)
        elif e.get("kind") == "video":
            secs[e.get("resolution", "720P")] += e.get("seconds", 0)
    total, priced = 0.0, True
    print(f"images generated: {images}")
    if img_price is None:
        priced = priced and images == 0
    else:
        total += images * img_price
    for res, s in secs.items():
        print(f"video {res}: {s}s")
        if vid_price.get(res) is None:
            priced = False
        else:
            total += s * vid_price[res]
    print(f"total cost: {money(total if priced else None, cur)}")


if __name__ == "__main__":
    main()
