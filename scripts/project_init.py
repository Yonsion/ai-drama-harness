#!/usr/bin/env python3
"""Create a new drama project directory.

  project_init.py <name> [--root .] [--style guofeng-realistic] [--language zh-CN]
                  [--aspect 9:16] [--novel path/to/novel.txt]

Layout created under <root>/projects/<name>/ :
  project.json  style.json  manifest.json  ledger.jsonl
  novel/  bible/{characters,scenes,timeline,foreshadowing}.json  bible/assets/  episodes/
Also drops AGENTS.md / CLAUDE.md into <root> if absent.
"""
import argparse
import shutil
from pathlib import Path

import common as c

REPO = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("name")
    ap.add_argument("--root", default=".")
    ap.add_argument("--style", default="guofeng-realistic")
    ap.add_argument("--language", default="zh-CN")
    ap.add_argument("--aspect", default="9:16", choices=list(c.ASPECT_TO_SIZE))
    ap.add_argument("--novel")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    pdir = root / "projects" / args.name
    if pdir.exists():
        c.die(f"{pdir} already exists")
    style_src = REPO / "styles" / f"{args.style}.json"
    if not style_src.exists():
        avail = ", ".join(p.stem for p in (REPO / "styles").glob("*.json"))
        c.die(f"unknown style '{args.style}'. available: {avail}")

    for sub in ("novel", "bible/assets", "episodes"):
        (pdir / sub).mkdir(parents=True, exist_ok=True)
    c.save_json(pdir / "project.json", {
        "title": args.name, "language": args.language, "aspect_ratio": args.aspect,
        "style": args.style, "models": dict(c.DEFAULT_MODELS), "created_at": c.now(),
    })
    shutil.copy(style_src, pdir / "style.json")
    c.save_json(pdir / "manifest.json", {"stage": "init", "episodes": [], "gates": {}})
    c.save_json(pdir / "bible" / "characters.json", {"characters": []})
    c.save_json(pdir / "bible" / "scenes.json", {"scenes": []})
    c.save_json(pdir / "bible" / "timeline.json", {"events": []})
    c.save_json(pdir / "bible" / "foreshadowing.json", {"items": []})
    (pdir / "ledger.jsonl").touch()

    if args.novel:
        shutil.copy(args.novel, pdir / "novel" / "source.txt")
    for fname in ("AGENTS.md", "CLAUDE.md"):
        dst = root / fname
        if not dst.exists():
            shutil.copy(REPO / "AGENTS.md", dst)
    print(f"OK project created: {pdir}")


if __name__ == "__main__":
    main()
