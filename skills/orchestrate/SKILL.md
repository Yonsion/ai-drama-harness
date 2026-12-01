---
name: orchestrate
description: AI漫剧流水线总编排：把小说变成完整短剧时首先使用。定义阶段顺序、人工确认点、断点续跑、重试与成本规则，并指明每个阶段该调用哪个 skill。
---

# 总编排

用户给出小说或说“做漫剧/短剧”时，从这里开始。**文件系统即状态**：每次恢复工作先读 `projects/<name>/manifest.json` 和各镜头 JSON 的 `status`，从中断处继续。

## 阶段与对应 skill

| # | 阶段 | skill | 产物 | 人工确认 |
|---|---|---|---|---|
| 0 | 初始化 | 本 skill | `project_init.py` 创建项目；询问画风/语言/比例 | 选画风 |
| 1 | 小说解析 | `novel-analyze` | `novel/summaries/*`、`novel/story_outline.md` | |
| 2 | 故事圣经 | `story-bible-build` | `bible/*.json` | |
| 3 | 分集规划 | `episode-planner` → `coverage-check` → `cost-estimate` | `plan/episode_plan.json`、预估报告 | **G1：大纲+成本** |
| 4 | 设定图 | `style-select` → `character-design` → `scene-design` | `bible/assets/*` | **G2：定妆图/场景图** |
| 5 | 每集剧本 | `script-write` | `episodes/epNN/script.json` | **G3：每集剧本（可批量）** |
| 6 | 分镜 | `storyboard` | `episodes/epNN/shots/*.json` | |
| 7 | 首帧 | `gen-image` | `assets/frames/*.png` | **G4：每集首帧抽检** |
| 8 | 视频 | `gen-video` | `assets/videos/*.mp4` | |
| 9 | 质检 | `qa-review`、`continuity-check` | shot.qa、报告 | |
| 10 | 成片 | `edit-assemble` | `final/epNN.mp4` | 成片验收 |

确认点（G1–G4）必须停下，把要审的文件路径和摘要给用户，等明确“通过/修改意见”后再继续；通过后在 `manifest.json` 的 `gates` 写入 `{"G1": "approved_at"}`。

## 规则
- **不预设集数/预算**：由 `episode-planner` 按剧情节拍决定，G1 前必须给出成本预估。
- **先小后大**：首次生成先做 1 个镜头走通 出图→出视频→质检，再批量。
- **重试**：每镜头最多自动重试 2 次；仍失败就标记 `failed` 并汇报，不要无限重试。
- **软预警**：某集重试总数超过镜头数的 30%，或累计用量异常，暂停询问。用 `cost.py report` 查看用量。
- **并行**：镜头之间相互独立，可交给 subagent 分批执行；但同一镜头 JSON 只能有一个写入者。
- **上下文**：每步只读需要的文件；每集完成后把关键事实写回 `bible/timeline.json`。
- **语言**：台词、字幕、画面文字用 `project.json` 的 `language`。

## 常用命令
- 初始化：`python3 "$AI_DRAMA_HOME/scripts/project_init.py" <name> --novel <小说.txt> --style <预设>`
- 查看预设：`ls "$AI_DRAMA_HOME/styles"`
- 成本：`python3 "$AI_DRAMA_HOME/scripts/cost.py" report --project projects/<name>`
