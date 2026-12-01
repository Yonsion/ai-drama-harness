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
- **选模型**：`--model <key>`（如 `happyhorse-1.1`、`kling-v3-turbo`、`kling-v4`）＞ 镜头 `video_model` ＞ 项目默认；`--list-models` 查看各模型的时长范围、音频能力、档位。
- **档位**：`--tier`（HappyHorse 为 480P/720P/1080P，可灵为 std/pro；默认取 `style.json` 的 `video_resolution` 并按模型自动映射）。时长按模型范围自动夹取。
- 其他参数：`--seed`、`--force`（忽略旧 task 重提）、`--dry-run`。
- 续查：恢复中的任务始终使用**提交时的那个模型**。
- 视频链接仅 24 小时有效，脚本已自动下载。
- 多个镜头可并行调用；每镜头失败最多重试 2 次。首次先单镜头验证口型、音色、画面。

不同模型对首帧的遵循度、口型、音色都不同：**换模型后先单镜头验证**，同一集尽量用同一个视频模型以保持音色和画面风格一致；个别难镜头可在该镜头 JSON 设置 `video_model` 单独指定。

提示：音色在不同镜头间可能不稳定；在 `characters[i].voice` 写明声线描述，并在 `video_prompt` 里复用。若仍不稳定再考虑独立 TTS（目前未内置）。
