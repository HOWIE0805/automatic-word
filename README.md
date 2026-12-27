# Automatic Word · 中文工程与算法研究论文全自动生成与精排工作流

面向 **Antigravity、DeepSeek Harness（DSH）、Codex、Claude Code、Cursor、Gemini CLI** 等多 Agent 环境的开源 Word 论文生产工具箱。

只需将完整的代码项目交给你常用的 AI Agent，说一句 **“结合这个项目按规范生成 Word 报告”**，Agent 即可按统一 SOP 自动完成：

```text
读取项目源码与真实实验日志
  → 识别任务原型（时序/图网络、信号分解+RL、物理仿真约束优化、跨域感知泛化等）
  → 双轨生成插图（A 轨：Visio 1:1 可编辑矢量原理框图；B 轨：Matplotlib 300 DPI 实验数据图）
  → 撰稿（正文 + Word 原生 OMML 公式 + 三线表与量化机理分析）并装配 .docx 初稿
  → automatic-word MCP 按 cn_tech_paper 预设全自动精排、复核、体检并直接保存干净终稿 .docx
```

> 默认**直出干净终稿 `.docx`**（不开修订模式、不留批注气泡、自动保存，无需人工敲版或手动接受修订）；如需对比审阅历史修改，仍可显式传 `track=True, comments=True, auto_save=False`。

---

## 快速安装（Windows）

环境要求：Windows、Microsoft Word（或 WPS）、Python 3.10+（推荐安装 `uv` 加速建环境）。

```powershell
git clone https://github.com/HOWIE0805/-.git automatic-word
cd automatic-word

# 方式一：自动检测并一键接入本机全部已安装的 AI 客户端（MCP + 双技能）
powershell -ExecutionPolicy Bypass -File .\install.ps1 auto

# 方式二：按需指定接入（例如只接 DeepSeek Harness 与 Antigravity）
powershell -ExecutionPolicy Bypass -File .\install.ps1 dsh antigravity
```

常用接入管理命令：

```powershell
.\install.ps1                       # 仅安装 .venv 依赖，并列出本机检测到的 AI 及接入状态
.\install.ps1 auto                  # 一键接入全部已检测到的客户端
.\install.ps1 dsh antigravity codex # 仅接入指定客户端
.\install.ps1 dsh -Remove           # 撤掉指定客户端的技能联接与 MCP 配置
```

支持的一键接入目标：`antigravity`、`dsh`（DeepSeek Harness Desktop/Web）、`codex`、`claude`、`workbuddy`、`doubao`、`gemini`、`cursor`、`trae`、`kimi`、`opencode`、`claude-desktop`。修改任何外部配置前均会自动备份为 `.bak-automatic-word`，不会覆盖已有其他 MCP 服务（如 `visio-local`）。

---

## 日常使用：给任意 Agent 的直接提示词

装好并重启对应客户端（Antigravity / DeepSeek Harness / Codex / Claude Code 等）后，把任意项目的目录路径发给 Agent，直接复制下面任一句即可：

- **最简一键直出（技术报告版：`1`–`4` 节）**：
  > 请使用 `cn-tech-paper-workflow` 规范和 `automatic-word` MCP（`cn_tech_paper` 预设），基于项目 `<项目绝对路径>` 的真实代码与实验结果，全自动生成 Word 技术报告（原理框图用 Visio 矢量，实验图用 Matplotlib 300 DPI，直接输出干净排版并自动保存终稿 `.docx` 到 `<输出路径>`，不要开修订模式，也不要中途停下来问我确认）。
- **完整中文期刊投稿版（含中英文摘要、`0 引言`、`参考文献`）**：
  > 请使用 `cn-tech-paper-workflow` 规范和 `automatic-word` MCP（`cn_tech_paper` 预设），基于项目 `<项目绝对路径>` 生成**完整中文期刊投稿版** Word 论文（包含中英文摘要、关键词、`0 引言`、`1 本文算法框架`、`2 算法具体描述`、`3 实验与算法性能描述`、`4 总结` 与 GB/T 7714 参考文献），双轨出图后直接精排并自动保存干净终稿 `.docx`。
- **只对已有 `.docx` 精排与体检**：
  > 用 `automatic-word` 按 `cn_tech_paper` 预设把 `<docx路径>` 直接精排（三线表、字体字号、图题表题、页码）并体检保存，不开修订模式。

---

## 仓库结构（完全自包含、零本机路径硬编码）

```text
automatic-word/
├── install.ps1                                   # Windows 一键装依赖与多 Agent 接入入口
├── requirements.txt                              # pywin32 / pyyaml / mcp
├── SKILL.md                                      # automatic-word 基础排版技能
├── presets/
│   └── cn_tech_paper.yaml                        # 唯一内置 Word 排版预设（中文工程/算法论文标准）
├── skills/
│   └── cn-tech-paper-workflow/                   # 跨 Agent 端到端论文生产工作流（单一真源）
│       ├── SKILL.md                              # 4 大任务原型路由 + 6 阶段 SOP + 质检闸门
│       ├── references/
│       │   ├── 01-content-layout-and-style.md    # 章节骨架、完整/报告双形态、语言风格与句式库
│       │   ├── 02-formulas-and-network-description.md  # 7 类必加公式、三段式释义、4 种网络拆解模式
│       │   ├── 03-tables-and-experimental-analysis.md  # 三线表、6 类实验表模板、4 步表后量化机理分析
│       │   ├── 04-figure-generation-and-mcp-routing.md # Visio 矢量 vs Matplotlib 数据图双轨规范与配色
│       │   └── 05-word-formatting-spec.md        # 排版参数对照表与全自动直出终稿闭环
│       └── scripts/
│           └── tukit.py                          # 1:1 印刷尺度 Visio 计划生成工具库（彩/黑白双版）
├── autoword/                                     # Word COM 引擎与 MCP STDIO 服务（17 个 word_* 工具）
├── scripts/
│   ├── agent_call.py                             # 无 MCP 环境的 CLI 入口
│   └── connect.py                                # 多 Agent 技能联接与 MCP 配置器
└── tests/
    ├── test_rules.py                             # 无 Word 依赖规则与工作流单元测试
    └── test_mcp.py                               # MCP STDIO 协议冒烟测试
```

---

## 内置唯一排版预设（`cn_tech_paper`）

| 要素 | 规范参数 |
|---|---|
| **页面与页码** | A4 单栏，上下 `25.4 mm`、左右 `31.75 mm`（版心宽 `146.5 mm`）；页脚居中 `{PAGE}`（宋体/TNR 小五 `9 pt`） |
| **论文题目** | 黑体 + Times New Roman，小三（`15 pt`）加粗居中，段后 `8 pt` |
| **各级标题** | 一级（`0 引言`/`1 本文算法框架`/`2 算法具体描述`/`3 实验与算法性能描述`/`4 总结`/`参考文献`）：黑体四号（`14 pt`）加粗左对齐；二级（`2.1`）：黑体小四（`12 pt`）加粗；三/四级（`2.1.1`/`(1)`）：黑体五号（`10.5 pt`）加粗 |
| **正文段落** | 宋体 + Times New Roman，五号（`10.5 pt`），两端对齐，首行缩进 2 字，1.25 倍行距（保留局部加粗、斜体与上下标） |
| **三线表** | 顶/底线 `1.5 pt`、表头下线 `0.75 pt`、无竖线；表头黑体 `9 pt` 加粗居中、表内宋体 `9 pt` 居中（**自动保留最优指标加粗**）；表题黑体 `9.5 pt` 加粗居表上；表注 `注：...` 宋体 `8.5 pt` 左对齐 |
| **插图与图题** | 图片居中、单倍行距、超出版心等比缩小；图题黑体 `9.5 pt` 居中居图下 |
| **参考文献** | GB/T 7714—2015 顺序编码制，宋体 + Times New Roman 小五（`9 pt`），悬挂缩进 `6 mm` |

---

## MCP 工具清单（17 个）

接入后，任何支持 MCP 的客户端（包括无本地 Skill 目录的纯 MCP 客户端）均可调用：

- **规范与预设**：`word_style_guide(topic="all"|"workflow"|"structure"|"formula"|"network"|"table"|"figure"|"format")`、`word_presets`、`word_spec_template`
- **文档识别与修正**：`word_detect`、`word_open`、`word_extract`、`word_summary`、`word_set_roles`、`word_set_tables`、`word_annotate`、`word_clear_annotations`
- **全自动排版与体检**：`word_plan`、`word_apply`（默认 `preset="cn_tech_paper", track=False, comments=False, auto_save=True`）、`word_check`、`word_lint`、`word_save`、`word_settings`

---

## 测试与校验

```powershell
# 规则、预设、规范文档与 DSH 配置补丁单元测试（无需打开 Word）
.\.venv\Scripts\python.exe tests\test_rules.py

# MCP STDIO 协议冒烟测试
.\.venv\Scripts\python.exe tests\test_mcp.py
```

---

## 致谢

本项目的 Word COM 底层引擎与 MCP 框架基于开源项目 [myzhao0114-del/automatic-word](https://github.com/myzhao0114-del/automatic-word)（MIT License）二次定制与扩展，在此致谢原作者。
