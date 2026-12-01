#!/usr/bin/env python3
"""Shared helpers for ai-drama-harness scripts (Python stdlib only)."""
import base64
import datetime
import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

DEFAULT_BASE = "https://dashscope.aliyuncs.com"

# Registry keys from config/models.json. Per-call override order:
#   --model flag  >  shot.image_model / shot.video_model  >  project.json "models"  >  these defaults
DEFAULT_MODELS = {
    "image": "qwen-image-3.0-pro",
    "video": "happyhorse-1.1",
}

# aspect ratio -> image size ("W*H"). Kept <= 2,250,000 px to stay in the 1k billing tier.
ASPECT_TO_SIZE = {
    "9:16": "1080*1920",
    "16:9": "1920*1080",
    "1:1": "1440*1440",
    "3:4": "1296*1728",
    "4:3": "1728*1296",
}

IMAGE_LANG_HINT = {
    "zh-CN": "画面中如出现文字，一律使用简体中文。",
    "en": "Any text visible in the image must be in English.",
}

VIDEO_LANG_HINT = {
    "zh-CN": "角色全程使用普通话说话，咬字清晰；画面中不要出现字幕、水印和英文文字。",
    "en": "Characters speak English clearly; no subtitles or watermarks in the frame.",
}


def die(msg, code=1):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def base_url():
    return os.environ.get("DASHSCOPE_BASE_URL", DEFAULT_BASE).rstrip("/")


def api_key():
    key = os.environ.get("DASHSCOPE_API_KEY")
    if not key:
        die("DASHSCOPE_API_KEY is not set (see .env.example)")
    return key


def load_json(path):
    path = Path(path)
    if not path.exists():
        die(f"file not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def project_dir(arg):
    pdir = Path(arg).resolve()
    if not (pdir / "project.json").exists():
        die(f"{pdir} is not a project directory (project.json missing)")
    return pdir


def load_project(pdir):
    project = load_json(pdir / "project.json")
    style = load_json(pdir / "style.json") if (pdir / "style.json").exists() else {}
    models = dict(DEFAULT_MODELS)
    models.update(project.get("models", {}))
    return project, style, models


def http_json(method, url, body=None, headers=None, timeout=600, retries=3):
    """JSON request with retry on 429/5xx. Use retries=0 for non-idempotent submits."""
    data = json.dumps(body).encode("utf-8") if body is not None else None
    hdrs = {"Authorization": f"Bearer {api_key()}", "Content-Type": "application/json"}
    hdrs.update(headers or {})
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            text = err.read().decode("utf-8", errors="replace")
            if err.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(3 * 2 ** attempt)
                continue
            die(f"HTTP {err.code} from {url}: {text[:800]}")
        except (urllib.error.URLError, TimeoutError) as err:
            if attempt < retries:
                time.sleep(3 * 2 ** attempt)
                continue
            die(f"network error calling {url}: {err}")


def download(url, dest, retries=3):
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(url, timeout=300) as resp, open(dest, "wb") as fh:
                while True:
                    chunk = resp.read(1 << 20)
                    if not chunk:
                        break
                    fh.write(chunk)
            return dest
        except (urllib.error.URLError, TimeoutError) as err:
            if attempt >= retries:
                die(f"download failed for {url}: {err}")
            time.sleep(3 * 2 ** attempt)


def to_media_url(src, pdir=None):
    """Return a public URL as-is, or a base64 data URL for a local file."""
    if src.startswith(("http://", "https://", "data:")):
        return src
    path = Path(src)
    if not path.is_absolute() and pdir is not None:
        path = Path(pdir) / src
    if not path.exists():
        die(f"reference file not found: {path}")
    mime = mimetypes.guess_type(str(path))[0] or "image/png"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def ledger_append(pdir, **entry):
    entry = {"at": now(), **entry}
    with open(Path(pdir) / "ledger.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def redact_json(obj, limit=60):
    """Pretty JSON for --dry-run with long media/base64 strings truncated."""
    def walk(x):
        if isinstance(x, dict):
            return {k: walk(v) for k, v in x.items()}
        if isinstance(x, list):
            return [walk(v) for v in x]
        if isinstance(x, str) and x.startswith("data:") and len(x) > limit:
            return x[:limit] + "...(truncated)"
        return x
    return json.dumps(walk(obj), ensure_ascii=False, indent=2)
