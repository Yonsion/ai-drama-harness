---
name: storyboard
description: 把一集剧本拆成镜头级分镜 JSON：景别、运镜、时长、首帧提示词、视频提示词、台词与字幕。
---

# 分镜

输入：`episodes/epNN/script.json`、`bible/*`、`style.json`。输出：`episodes/epNN/shots/001.json …`，每个文件符合 `schemas/shot.schema.json`，`status: planned`。校验：`validate.py shot <file>`。

规则：
- 每镜 **3–15 秒**（`duration_sec`），一般 4–8 秒；一个镜头一个动作，不要塞多件事。台词多的镜头时长要给足（约 4 字/秒中文）。
- `shot_size` 景别、`camera` 运镜要有变化，避免连续相同。
- `image_prompt`（首帧）：**逐字复用**出场角色的 `appearance` 与当前服装 + 场景描述 + 构图 + 光线。不加画风前缀（脚本自动加）。
- `video_prompt`：只写**动作、表情、运镜、环境动态**；**不要重复台词**（`gen_video.py` 会根据 `dialogue` 自动追加“某某说：…”和语言指令）。
- `dialogue[]`：`speaker/text/emotion`；`subtitle`：该镜头字幕（通常与台词一致，可精简）。
- `reference_images`：最多 3 张，路径相对项目，优先角色定妆图 + 场景图。
- `mode`：默认 `i2v`；人物多、动作大或首帧难以静态表达的镜头可用 `t2v`（此时无首帧）。
- 可选字段：`image_model`、`video_model`、`video_tier`，仅在个别镜头需要换模型/档位时填写，默认留空走项目配置。
- 镜头间保持视线方向、位置、服装连续。
