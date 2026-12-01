---
name: style-select
description: 选择或自定义画风并锁定到 style.json；换画风时重新生成设定图。
---

# 画风选择

1. 列出 `styles/*.json` 预设（`name` + `prompt_prefix` 摘要）让用户选，或根据用户描述新建预设。
2. 把选定内容写入 `projects/<name>/style.json`（字段：`id, name, prompt_prefix, negative_prompt, video_resolution, prompt_extend`），同步 `project.json` 的 `style`。
3. 画幅在 `project.json` 的 `aspect_ratio`（默认 9:16）。
4. **换画风 = 重做设定图与此后所有镜头**，换前要明确告知用户已生成内容会作废。
