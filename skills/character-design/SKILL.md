---
name: character-design
description: 为每个主要角色生成定妆图（设定图）并锁定，作为后续所有镜头的参考图，保证人物一致。
---

# 角色设定图

对 `bible/characters.json` 中每个出镜角色：
1. 用 `characters[i].appearance`（逐字）+ 服装 + 画风生成**三视图/全身定妆图**：
   `python3 "$AI_DRAMA_HOME/scripts/gen_image.py" --project projects/<name> --prompt "<外貌描述>，全身，正面/侧面/背面三视图，纯色背景" --out bible/assets/<id>_sheet.png`
2. 再生成一张**半身正脸特写**（`--ref` 带上定妆图）`bible/assets/<id>_face.png`，供近景镜头参考。
3. 有多套服装时每套各一张。
4. 展示给用户审核（G2）；通过后把路径写回 `characters[i].sheet_image`。不满意则调整描述重生成，不要换掉已通过的外貌文字。
