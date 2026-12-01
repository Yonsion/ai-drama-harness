---
name: coverage-check
description: 检查分集规划是否完整覆盖故事：主线节点、人物弧光、伏笔回收、结局收束。不通过则回到分集规划修订。
---

# 覆盖检查

对照 `novel/story_outline.md`、`bible/foreshadowing.json` 与 `plan/episode_plan.json`，逐项核对并写 `plan/coverage_report.md`：
- [ ] 每个主线转折点都有对应集
- [ ] 每个主要人物弧光的起点、变化、终点都出现
- [ ] 所有伏笔都被回收（或明确标注为有意保留）
- [ ] 结局收束，没有悬空的核心冲突
- [ ] 没有一集缺少钩子或小目标
- [ ] 无时间线矛盾

有缺口就修订 `episode_plan.json` 并重查；全部通过才可进入 `cost-estimate`。
