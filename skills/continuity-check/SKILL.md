---
name: continuity-check
description: 跨镜头与跨集的连贯性检查，并把本集新事实写回故事圣经。
---

# 连贯性检查

每集全部镜头通过后：
1. 对照 `bible/*` 与上一集，检查：人物服装/伤势/道具延续、时间与地点逻辑、人物称谓、伏笔是否按计划埋设/回收。
2. 把本集新发生的事实追加到 `bible/timeline.json`，更新 `bible/foreshadowing.json` 的状态。
3. 发现矛盾：标出镜头编号，回到 `storyboard`/`gen-image` 修正，不要硬拼。
4. 输出 `episodes/epNN/continuity_report.md`。
