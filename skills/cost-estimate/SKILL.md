---
name: cost-estimate
description: 根据分集规划估算镜头数、视频秒数与费用，生成成本预估报告供用户在G1确认。
---

# 成本预估

1. 汇总 `plan/episode_plan.json` 的 `est_shots`、`est_seconds`。估算图像张数 ≈ 镜头数 × (1 + 平均重试 0.5) + 设定图数量；视频秒数同理按 1.3 倍重试系数估算。
2. 运行：`python3 "$AI_DRAMA_HOME/scripts/cost.py" estimate --images N --video-seconds S --res 720P --project projects/<name>`
3. 单价来自 `config/pricing.json`（或项目内 `pricing.json`）。若价格为 null，**提醒用户先按百炼控制台当前价格填写**，不要自己编价格。
4. 写 `plan/cost_estimate.md`：集数、总镜头、总秒数、图/视频用量、预估费用（含重试系数说明）、可降本选项（480P/720P、减少视频长度、动态漫模式）。
5. 把报告连同分集大纲交给用户（G1）。
