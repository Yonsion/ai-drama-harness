---
name: novel-analyze
description: 把长篇小说切章并逐章摘要，输出全书故事骨架（主线、支线、人物弧光、转折、伏笔）。用于漫剧流水线第1步。
---

# 小说解析

1. 切章：`python3 "$AI_DRAMA_HOME/scripts/split_novel.py" --project projects/<name>`，得到 `novel/chapters/NNN.txt` 与 `novel/index.json`。
2. **逐章读取**（长章先读前后部分），为每章写 `novel/summaries/NNN.md`：发生了什么、出场人物、地点、关键对白/名场面、情绪走向、新埋伏笔/回收伏笔、300 字内。
3. 全部章节完成后写 `novel/story_outline.md`，包含：
   - 一句话梗概、题材与基调
   - 主线（起因→发展→高潮→结局）与关键转折点（标注所在章节）
   - 支线及与主线的关系
   - 主要人物弧光（起点→变化→终点）
   - 伏笔清单（埋设章节、回收章节；未回收的要标注）
   - 适合短剧的**爽点/钩子**候选
4. 保持忠于原著；不要在此阶段改编。
