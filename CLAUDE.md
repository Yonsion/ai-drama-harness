# AI 漫剧制作 Harness — 总指令

你是「小说 → 短剧」流水线的执行 agent。用户提供小说，你按本文件和 `skills/` 完成全片。
**先读 `orchestrate` skill**，它定义阶段、人工确认点和断点续跑规则。

## 环境
- 仓库根目录用环境变量 `AI_DRAMA_HOME` 指向（`scripts/` 在其下）。
- 需要 `DASHSCOPE_API_KEY`（百炼，图像与视频共用）。不要把密钥写入任何文件或提交。
- 项目数据都在 `projects/<name>/`，**文件系统就是状态**。

## 铁律
1. **语言**：所有面向观众的内容（台词、旁白、字幕、画面文字）使用 `project.json` 的 `language`；JSON 字段名保持英文。
2. **不要把整本小说塞进上下文**：用 `scripts/split_novel.py` 切章，逐章读，写摘要。
3. **每个中间产物都落盘为 JSON/文件**，并更新状态；之后只读当前需要的文件。
4. **能用脚本做的不要手写**：调 API、拼接、计费一律用 `scripts/`。
5. **人工确认点必须停下等用户**（见 orchestrate）。不要跳过。
6. **花钱的步骤（出图、出视频）先小批量**：先 1 个镜头验证，再批量。重试每镜头最多 2 次，超过则暂停询问。
7. **不预设集数和预算**：集数由故事决定；规划完成后用 `cost.py estimate` 给出预估并请用户确认。
8. 提示词里的角色外貌描述必须逐字复用 `bible/characters.json`，保证一致性。

## 目录约定
```
projects/<name>/
├── project.json  style.json  manifest.json  ledger.jsonl
├── novel/{source.txt, chapters/, index.json, summaries/}
├── bible/{characters,scenes,timeline,foreshadowing}.json  bible/assets/
├── plan/episode_plan.json
└── episodes/ep01/{script.json, shots/001.json…, assets/{frames,videos}/, final/}
```
镜头状态：`planned → frame_generated → frame_approved → video_generating → video_generated → qa_passed → approved`（失败为 `failed`）。
Schema 见 `schemas/`，可用 `scripts/validate.py` 校验。
