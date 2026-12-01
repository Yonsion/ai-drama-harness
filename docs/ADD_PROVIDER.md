# 接入新的图像/视频模型

分两种情况。

## A. 模型已在百炼上（最简单）
可灵（Kling）等已上架百炼的模型，**共用 `DASHSCOPE_API_KEY`**，只需在 `config/models.json`（或项目内 `models.json`）加一条记录：

```json
"video": {
  "my-kling": {"provider": "dashscope", "protocol": "kling",
               "model": "kling/kling-v4-video-generation",
               "duration": [3, 30], "audio": "native",
               "tiers": ["std", "pro"], "default_tier": "pro",
               "resolution_map": {"720P": "std", "1080P": "pro"}}
}
```

`protocol` 目前支持：图像 `qwen_image`；视频 `happyhorse`、`kling`。字段含义：
`duration` 时长范围；`audio` 为 `native`（固定有声）/`optional`（可开关）/`none`；`tiers` 档位；`resolution_map` 把 `style.json` 的 720P/1080P 映射到该模型的档位；`max_refs` 图像参考图上限。

## B. 其他厂商（可灵官方直连、fal、即梦、海螺…）
1. 阅读该厂商 API 文档，新建 `scripts/providers/<name>.py`，实现 `scripts/providers/__init__.py` 里约定的函数：
   - 图像：`build_image_body`、`generate_image`
   - 视频：`build_video_body`、`submit_video`、`poll_video`
   - 状态统一为 `pending | running | succeeded | failed`
2. 鉴权用该厂商自己的环境变量（如 `FAL_KEY`），并写进 `.env.example`；**不要提交密钥**。
3. 在 `config/models.json` 登记模型，`"provider": "<name>"`。
4. 在 `config/pricing.json` 加该模型的单价项（可先 null）。
5. 用 `--dry-run` 检查请求体，再用单个镜头真实验证。

## 选择模型
优先级：命令行 `--model` ＞ 镜头 JSON 的 `image_model` / `video_model` ＞ `project.json` 的 `models.image` / `models.video`。
`python3 scripts/gen_video.py --project P --list-models` 可查看当前可用模型及能力。

## 注意模型差异（影响提示词与流程）
- 音频：`native` 的模型直接出带对白的视频；`optional` 的由 `project.json` 的 `audio`（默认 true）控制；`none` 的需另配 TTS（暂未内置）。
- 时长上限不同，脚本会按模型范围自动夹取。
- 换视频模型后，首帧、口型、音色表现都会不同，务必先单镜头验证。
