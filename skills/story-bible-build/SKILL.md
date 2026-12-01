---
name: story-bible-build
description: 根据小说摘要建立故事圣经（人物、场景、时间线、伏笔），作为全程一致性的唯一事实来源。
---

# 故事圣经

读取 `novel/summaries/` 与 `novel/story_outline.md`，写入 `bible/`：
- `characters.json`（schema：`schemas/characters.schema.json`）：每个角色固定的**外貌描述**（脸型、发型发色、体态、标志性配饰）、不同阶段服装、性格、声线描述（用于视频提示词）、关系。外貌描述要具体、可复用、无歧义。
- `scenes.json`：反复出现的场景（地点、时代、空间布局、光线与色调、标志性物件）。
- `timeline.json`：按故事时间排列的事件，字段 `id, when, what, characters, source_chapter`。
- `foreshadowing.json`：`id, planted_in, payoff_in, description, status`。

之后每集剧本完成，用 `continuity-check` 把新事实追加进 `timeline.json`。校验：`validate.py characters bible/characters.json`。
