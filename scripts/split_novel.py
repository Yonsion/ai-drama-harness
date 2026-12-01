#!/usr/bin/env python3
"""Split a novel into chapter files so agents can read it piece by piece.

  split_novel.py --project projects/demo [--input novel/source.txt] [--chunk-chars 3000]

Writes novel/chapters/NNN.txt and novel/index.json
(title, chars, file). If no chapter headings are found, splits on paragraph
boundaries into ~chunk-chars pieces.
"""
import argparse
import re
from pathlib import Path

import common as c

HEADING = re.compile(
    r"^[ \t　]*(第[零〇一二三四五六七八九十百千万两0-9]+[章节回卷集][^\n]{0,40}|Chapter\s+\d+[^\n]{0,40})[ \t]*$",
    re.M | re.I,
)


def split_by_chars(text, size):
    chunks, buf = [], ""
    for para in text.split("\n"):
        if len(buf) + len(para) > size and buf:
            chunks.append(buf)
            buf = ""
        buf += para + "\n"
    if buf.strip():
        chunks.append(buf)
    return [(f"片段{i + 1}", t) for i, t in enumerate(chunks)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--input", default="novel/source.txt")
    ap.add_argument("--chunk-chars", type=int, default=3000)
    args = ap.parse_args()

    pdir = c.project_dir(args.project)
    src = pdir / args.input
    if not src.exists():
        c.die(f"input not found: {src}")
    text = src.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")

    matches = list(HEADING.finditer(text))
    if len(matches) >= 2:
        parts = []
        if matches[0].start() > 200:
            parts.append(("序章", text[: matches[0].start()]))
        for i, m in enumerate(matches):
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            parts.append((m.group(1).strip(), text[m.start():end]))
    else:
        parts = split_by_chars(text, args.chunk_chars)

    out = pdir / "novel" / "chapters"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.txt"):
        old.unlink()
    index = []
    for i, (title, body) in enumerate(parts, 1):
        name = f"{i:03d}.txt"
        (out / name).write_text(body.strip() + "\n", encoding="utf-8")
        index.append({"no": i, "title": title, "chars": len(body), "file": f"novel/chapters/{name}"})
    c.save_json(pdir / "novel" / "index.json", {"total_chars": len(text), "chapters": index})
    print(f"OK {len(index)} parts, {len(text)} chars -> {out}")


if __name__ == "__main__":
    main()
