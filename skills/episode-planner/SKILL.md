---
name: episode-planner
description: 按剧情节拍（而非字数）把整个故事切分成短剧分集，输出 plan/episode_plan.json。要把故事讲清楚讲完整。
---

# 分集规划

输入：`novel/story_outline.md`、`bible/*`。输出：`plan/episode_plan.json`（schema：`schemas/episode_plan.schema.json`）。

原则：
- **集数由故事决定**。目标是把主线、重要支线、人物弧光、结局讲完整，不为凑数灌水，也不压缩到丢情节。
- 每集：一个小目标/冲突、至少一个反转或情绪高点、**结尾钩子**、开头 3 秒抓人的画面或台词。
- 单集成片约 1–3 分钟；据此估算 `est_shots`（平均镜头 5–8 秒）与 `est_seconds`。
- 每个伏笔必须在某集 `payoffs` 回收；主线节点都要落到具体集。
- 标注每集对应的 `source_chapters`，便于改编时回查原文。

完成后依次执行 `coverage-check`、`cost-estimate`，再交 G1 审核。
