"""Alibaba Cloud Model Studio (百炼 / DashScope) provider.

Protocols: qwen_image (image), happyhorse (video), kling (video via Model Studio).
All share one API key (DASHSCOPE_API_KEY) and the async video-synthesis endpoint.
"""
import common as c


def _api(path):
    return f"{c.base_url()}{path}"


# ---------------------------------------------------------------- image
def build_image_body(entry, key, prompt, refs, size, negative, seed, prompt_extend):
    content = [{"image": r} for r in refs] + [{"text": prompt}]
    params = {"n": 1, "size": size, "watermark": False, "prompt_extend": prompt_extend}
    if negative and entry.get("negative_prompt"):
        params["negative_prompt"] = negative
    if seed is not None:
        params["seed"] = seed
    return {
        "model": entry.get("model", key),
        "input": {"messages": [{"role": "user", "content": content}]},
        "parameters": params,
    }


def generate_image(entry, body):
    resp = c.http_json("POST", _api("/api/v1/services/aigc/multimodal-generation/generation"), body, timeout=600)
    try:
        url = resp["output"]["choices"][0]["message"]["content"][0]["image"]
    except (KeyError, IndexError, TypeError):
        c.die(f"unexpected image response: {str(resp)[:800]}")
    return {"url": url, "request_id": resp.get("request_id"),
            "count": resp.get("usage", {}).get("output_image_count", 1)}


# ---------------------------------------------------------------- video
def build_video_body(entry, key, mode, prompt, first_frame, duration, tier, aspect, seed, with_audio):
    proto = entry["protocol"]
    inp = {"prompt": prompt}
    if mode == "i2v":
        inp["media"] = [{"type": "first_frame", "url": first_frame}]

    if proto == "happyhorse":
        model = entry["i2v_model"] if mode == "i2v" else entry["t2v_model"]
        params = {"resolution": tier, "duration": duration, "watermark": False}
        if mode == "t2v":
            params["ratio"] = aspect
    elif proto == "kling":
        model = entry["model"]
        params = {"mode": tier, "duration": duration, "watermark": False}
        if mode == "t2v":
            params["aspect_ratio"] = aspect
        if entry.get("audio") == "optional":
            params["audio"] = bool(with_audio)
    else:
        c.die(f"unknown dashscope video protocol: {proto}")
    if seed is not None and entry.get("seed"):
        params["seed"] = seed
    return {"model": model, "input": inp, "parameters": params}


def submit_video(entry, body):
    resp = c.http_json(
        "POST", _api("/api/v1/services/aigc/video-generation/video-synthesis"), body,
        headers={"X-DashScope-Async": "enable"}, timeout=120, retries=0,
    )
    task_id = resp.get("output", {}).get("task_id")
    if not task_id:
        c.die(f"submit failed: {str(resp)[:800]}")
    return task_id


def poll_video(entry, task_id):
    resp = c.http_json("GET", _api(f"/api/v1/tasks/{task_id}"), timeout=60)
    out = resp.get("output", {})
    raw = out.get("task_status")
    status = {"PENDING": "pending", "RUNNING": "running", "SUCCEEDED": "succeeded"}.get(raw, "failed")
    return {
        "status": status, "video_url": out.get("video_url"),
        "seconds": resp.get("usage", {}).get("duration"),
        "code": out.get("code") or (raw if status == "failed" else None),
        "message": out.get("message"), "request_id": resp.get("request_id"),
    }
