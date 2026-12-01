---
name: gen-image
description: 用 qwen-image-3.0-pro 为镜头生成首帧图（带参考图保持一致），也可生成任意设定图。
---

# 出图

镜头首帧：
`python3 "$AI_DRAMA_HOME/scripts/gen_image.py" --project projects/<name> --shot episodes/ep01/shots/003.json`

脚本会：拼接画风前缀 + `image_prompt` + 语言提示；最多带 3 张 `reference_images`；按 `aspect_ratio` 选尺寸；下载到 `episodes/ep01/assets/frames/<shot_id>.png`；更新 shot 的 `assets.first_frame` 和 `status=frame_generated`；写入 `ledger.jsonl`。

- **选模型**：`--model <key>` ＞ 镜头 `image_model` ＞ 项目默认。`--list-models` 查看可用模型（见 `config/models.json`）。换模型后先单镜头验证一致性；参考图数量超出该模型上限会被自动截断并警告。
- 先 `--dry-run` 看请求体；首次先跑 1 个镜头。
- 需要定制时可加 `--seed`、`--negative`、`--ref`。
- 生成后用 `qa-review` 看图；通过的镜头 `status` 设为 `frame_approved`。每集抽检首帧交用户（G4）。
- 失败或不合格最多重试 2 次（可换 seed，或微调提示词），再不行汇报。
- 图像链接只保留 24 小时，脚本已自动下载，不要依赖远程 URL。
