---
name: scene-design
description: 为反复出现的场景生成场景母图（空镜），锁定环境一致性。
---

# 场景设定图

对 `bible/scenes.json` 中每个场景：
`python3 "$AI_DRAMA_HOME/scripts/gen_image.py" --project projects/<name> --prompt "<场景描述>，无人物，空镜，<光线与色调>" --out bible/assets/scene_<id>.png`

多个角度（全景/中景）各出一张。审核通过后（G2）把路径写回 `scenes.json`。后续镜头把场景图作为 `reference_images` 之一（总共最多 3 张：通常是 1–2 个角色 + 1 个场景）。
