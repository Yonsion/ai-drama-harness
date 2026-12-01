---
name: edit-assemble
description: 把一集的镜头视频按顺序拼接并烧录中文字幕，输出成片 mp4 与 srt（FFmpeg）。
---

# 成片合成

`python3 "$AI_DRAMA_HOME/scripts/assemble.py" --project projects/<name> --episode ep01 [--only-approved] [--no-subtitles]`

- 只拼接状态为 `video_generated/qa_passed/approved` 且视频存在的镜头，按镜头文件名排序；缺失镜头会打印 SKIP，**先补齐再合成**。
- 字幕取各镜头 `subtitle`，时间按视频实际时长累计；字体用环境变量 `SUBTITLE_FONT`（默认 Noto Sans CJK SC，需已安装）。
- 输出 `episodes/ep01/final/ep01.mp4` 与 `ep01.srt`。
- 依赖 `ffmpeg`/`ffprobe`。

成片交用户验收；全部集完成后更新 `manifest.json` 的 `stage`。
