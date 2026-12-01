#!/usr/bin/env python3
"""Assemble an episode: concat shot videos in order and burn Chinese subtitles (needs ffmpeg).

  assemble.py --project projects/demo --episode ep01 [--only-approved] [--no-subtitles]

Output: episodes/<ep>/final/<ep>.mp4 and <ep>.srt
Subtitle text comes from each shot's "subtitle" field. Set SUBTITLE_FONT if the
default "Noto Sans CJK SC" is not installed.
"""
import argparse
import os
import shutil
import subprocess
from pathlib import Path

import common as c

USABLE = {"video_generated", "qa_passed", "approved"}


def probe_duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return float(out)


def ts(sec):
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--episode", required=True)
    ap.add_argument("--only-approved", action="store_true")
    ap.add_argument("--no-subtitles", action="store_true")
    args = ap.parse_args()

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        c.die("ffmpeg/ffprobe not found in PATH")
    pdir = c.project_dir(args.project)
    ep_dir = pdir / "episodes" / args.episode
    shots = []
    for sp in sorted((ep_dir / "shots").glob("*.json")):
        shot = c.load_json(sp)
        ok = {"approved"} if args.only_approved else USABLE
        vid = shot.get("assets", {}).get("video")
        if shot.get("status") in ok and vid and (pdir / vid).exists():
            shots.append((shot, pdir / vid))
        else:
            print(f"SKIP {sp.name}: status={shot.get('status')}")
    if not shots:
        c.die("no usable shots")

    final = ep_dir / "final"
    final.mkdir(parents=True, exist_ok=True)
    list_file = final / "concat.txt"
    list_file.write_text("".join(f"file '{v}'\n" for _, v in shots), encoding="utf-8")

    srt_lines, t, idx = [], 0.0, 1
    for shot, vid in shots:
        d = probe_duration(vid)
        text = (shot.get("subtitle") or "").strip()
        if text:
            srt_lines += [str(idx), f"{ts(t)} --> {ts(t + d)}", text, ""]
            idx += 1
        t += d
    srt = final / f"{args.episode}.srt"
    srt.write_text("\n".join(srt_lines), encoding="utf-8")

    out_name = f"{args.episode}.mp4"
    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "concat.txt"]
    if not args.no_subtitles and srt_lines:
        font = os.environ.get("SUBTITLE_FONT", "Noto Sans CJK SC")
        style = f"FontName={font},FontSize=18,Outline=2,MarginV=60,Alignment=2"
        cmd += ["-vf", f"subtitles={srt.name}:force_style='{style}'"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", out_name]
    subprocess.run(cmd, cwd=final, check=True)
    print(f"OK {len(shots)} shots -> {final / out_name}")


if __name__ == "__main__":
    main()
