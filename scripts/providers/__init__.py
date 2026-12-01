"""Provider adapters.

A provider module `providers/<name>.py` must implement:

  Image models
    build_image_body(entry, key, prompt, refs, size, negative, seed, prompt_extend) -> dict   # request body
    generate_image(entry, body) -> {"url": str, "request_id": str|None, "count": int}

  Video models
    build_video_body(entry, key, mode, prompt, first_frame, duration, tier, aspect, seed, with_audio) -> dict
    submit_video(entry, body) -> task_id: str
    poll_video(entry, task_id) -> {"status": "pending|running|succeeded|failed",
                                   "video_url": str|None, "seconds": number|None,
                                   "code": str|None, "message": str|None, "request_id": str|None}

`entry` is the model's record from config/models.json. See docs/ADD_PROVIDER.md.
"""
import importlib
from pathlib import Path

import common as c

REPO = Path(__file__).resolve().parent.parent.parent


def load_registry(pdir=None):
    reg = c.load_json(REPO / "config" / "models.json")
    if pdir and (Path(pdir) / "models.json").exists():
        extra = c.load_json(Path(pdir) / "models.json")
        for kind in ("image", "video"):
            reg.setdefault(kind, {}).update(extra.get(kind, {}))
    return reg


def resolve(kind, key, pdir=None):
    """Return (key, entry, provider_module) for a registered model."""
    reg = load_registry(pdir).get(kind, {})
    entry = reg.get(key)
    if entry is None:
        avail = ", ".join(k for k in reg if not k.startswith("_"))
        c.die(f"unknown {kind} model '{key}'. available: {avail}")
    module = importlib.import_module(f"providers.{entry['provider']}")
    return key, entry, module
