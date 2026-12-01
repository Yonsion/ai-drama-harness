# ai-drama-harness

把一部**小说**自动做成**AI 漫剧/短剧**的 harness：一套与具体 agent 平台无关的 skills + 脚本 + schema。
任何支持 `SKILL.md` 的 agent（Claude Code、Codex、Antigravity、Gemini CLI 及兼容工具）克隆本仓库、运行安装脚本即可使用。

- 出图：`qwen-image-3.0-pro`（阿里云百炼，支持 1–3 张参考图保持角色一致）
- 出视频：`happyhorse-1.1`（默认）；可灵 `kling-v3-turbo / kling-v3 / kling-v3-omni / kling-v4` 也已登记（同在百炼，**共用一个 Key**）
- **模型可选**：`config/models.json` 是模型注册表，生成时用 `--model` 选择，或在镜头/项目里指定；接入新模型见 [docs/ADD_PROVIDER.md](docs/ADD_PROVIDER.md)
- 仓库不含任何密钥

## 流水线

```
小说 → 切章/摘要 → 故事圣经 → 分集规划 → 覆盖检查 → 成本预估 ⟵ G1 人工确认
     → 画风/角色定妆图/场景图 ⟵ G2
     → 每集：剧本 ⟵ G3 → 分镜 → 首帧图 ⟵ G4 → 视频 → 质检/连贯性 → 合成成片
```

集数与预算**不预设**，由故事决定；规划完成后给出预估，确认再生产。画风在项目创建时选择（`styles/`），可自定义。

## 安装

```bash
git clone https://github.com/Yonsion/ai-drama-harness.git
cd ai-drama-harness
./install.sh <claude|codex|antigravity|gemini|agents>      # 软链接，git pull 即更新
./install.sh custom /path/to/harness/skills                 # 其他 harness：指定它的 skills 目录
./install.sh claude --copy                                   # 不用软链接，改为复制
```

> 各 harness 的默认 skills 目录写在 `install.sh` 里，若你的版本目录不同，请用 `custom <目录>`。
> 不支持 `SKILL.md` 的 harness：让它先读 `AGENTS.md`，再按需读取 `skills/<name>/SKILL.md`。

环境变量：

```bash
export AI_DRAMA_HOME="$(pwd)"          # 本仓库路径（skills 里的脚本都从这里调用）
export DASHSCOPE_API_KEY=sk-...        # 百炼 API Key，参见 .env.example
```

依赖：Python 3.9+（仅标准库）、`ffmpeg`/`ffprobe`（合成成片，字幕需 CJK 字体）。

## 使用

在你的工作目录里对 agent 说：

> 用 ai-drama-harness 把 `novel.txt` 做成漫剧，画风用国风写实。

agent 会先读 `orchestrate` skill，创建项目并按阶段推进，在 G1–G4 停下等你确认。也可手动：

```bash
python3 $AI_DRAMA_HOME/scripts/project_init.py mydrama --novel novel.txt --style guofeng-realistic
python3 $AI_DRAMA_HOME/scripts/split_novel.py --project projects/mydrama
```

## 仓库结构

```
AGENTS.md / CLAUDE.md   总指令（铁律、目录约定）
skills/<name>/SKILL.md  16 个细粒度 skills
scripts/                gen_image / gen_video / assemble / cost / split_novel / project_init / validate
scripts/providers/      模型厂商适配层（目前：dashscope = 百炼：千问图像、HappyHorse、可灵）
config/models.json      模型注册表（能力：时长范围、音频、档位、参考图上限）
docs/ADD_PROVIDER.md    如何接入新模型
schemas/                project / shot / episode_plan / characters JSON Schema
styles/                 画风预设（国风写实、日漫赛璐璐、3D国漫、都市写实）
config/pricing.json     单价（自行填写，空则只统计用量）
```

Skills：`orchestrate` `novel-analyze` `story-bible-build` `episode-planner` `coverage-check` `cost-estimate`
`style-select` `character-design` `scene-design` `script-write` `storyboard` `gen-image` `gen-video`
`qa-review` `continuity-check` `edit-assemble`

## 语言

skills 与 README 用中文；脚本与 schema 字段名用英文。字段**值**（台词、字幕、提示词）遵循 `project.json` 的 `language`（默认 `zh-CN`），
脚本会自动向提示词追加“使用普通话/简体中文”等指令，成片字幕由 FFmpeg 根据 `subtitle` 字段烧录，不会变成英文。

## 状态与限制

- 已实现：文生图/图生图、首帧图生视频、文生视频、异步轮询与断点续跑、用量记账、切章、合成、校验。
- 暂未内置：独立 TTS 配音、口型对齐、多图参考视频（HappyHorse reference-to-video、可灵 omni 参考生视频）、背景音乐；非百炼的厂商（可灵官方直连、fal 等）需按 docs/ADD_PROVIDER.md 新增适配文件。视频模型自带音频，音色不稳时再补。
- 成本：单价需自行在 `config/pricing.json` 按“模型→档位”填写（以各平台控制台为准）。
- 版权：改编小说需取得授权；AI 生成内容请按平台要求标注。
