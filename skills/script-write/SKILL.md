---
name: script-write
description: 把某一集对应的小说章节改编为短剧剧本：去心理描写、转对白与动作，加钩子，输出 script.json。
---

# 分集剧本

输入：`plan/episode_plan.json` 中该集条目、对应 `novel/chapters/` 原文、`bible/*`、上一集 `script.json` 末尾。输出：`episodes/epNN/script.json`：

```json
{"episode":"ep01","title":"…","scenes":[{"scene_id":"ep01_s01","location":"…","time":"夜","characters":["林晚"],
 "beats":[{"type":"action|dialogue|narration","speaker":"林晚","text":"…","note":"情绪/动作"}]}]}
```

规则：
- 心理描写转成**可拍的**动作、表情、对白或少量旁白；对白口语化、短句。
- 开头 3 秒抓人（冲突、悬念或强画面），结尾留钩子。
- 控制体量：单集约 1–3 分钟成片，对白+旁白约 300–600 字。
- 忠于原著主线与人物设定，所有人名、称谓与 `bible` 一致。
- 台词用 `project.json` 的语言。
- 写完交用户审核（G3），通过后再分镜。
