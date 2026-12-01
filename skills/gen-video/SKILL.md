---
name: gen-video
description: 用 HappyHorse 1.1 把首帧图生成带同步音频的镜头视频（异步提交+轮询+下载）。
---

# 出视频

`python3 "$AI_DRAMA_HOME/scripts/gen_video.py" --project projects/<name> --shot episodes/ep01/shots/003.json`

行为：
- `mode=i2v`：用 `assets.first_frame` 作首帧，画幅跟随首帧图；`mode=t2v`：文生视频，用项目画幅。
- 提示词 = `video_prompt` + 自动追加的台词（“角色（情绪）说：“…””）+ 语言指令（中文：普通话、不出现字幕和水印）。模型**自带同步音频**，所以对白直接由视频产出。
- 异步：提交后立即把 `task_id` 写入 shot JSON；再次运行会**续查而不是重新提交**（避免重复计费）。每 15 秒轮询，超时 30 分钟。
- 成功后下载到 `assets/videos/<shot_id>.mp4`，`status=video_generated`，并写入 `ledger.jsonl`。
- 参数：`--resolution 480P|720P|1080P`（默认取 `style.json` 的 `video_resolution`）、`--seed`、`--force`（忽略旧 task 重提）、`--dry-run`。
- 视频链接仅 24 小时有效，脚本已自动下载。
- 多个镜头可并行调用；每镜头失败最多重试 2 次。首次先单镜头验证口型、音色、画面。

提示：音色在不同镜头间可能不稳定；在 `characters[i].voice` 写明声线描述，并在 `video_prompt` 里复用。若仍不稳定再考虑独立 TTS（目前未内置）。
