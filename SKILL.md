---
name: automatic-word
description: Use when generating, formatting, or inspecting Chinese engineering/algorithm Word (.docx) research reports with the built-in cn_tech_paper preset and word_style_guide workflow (sections, formulas, network architectures, three-line tables, Visio/Matplotlib dual-track figures, and automatic clean final .docx output without revision marks).
---

# Automatic Word（中文工程/算法论文全自动生成与精排）

本仓库内置唯一排版预设 **`cn_tech_paper`** 与跨领域全流程规范（`skills/cn-tech-paper-workflow/`，可通过 `word_style_guide` MCP 工具实时读取），默认**全自动直接输出干净、已保存的终稿 `.docx`**（不开修订模式、不留批注气泡、无需人工敲版确认）。

## 一、从完整代码项目全自动生成 Word 报告

当用户给出完整项目并要求“生成 Word 报告 / 论文”时，连续执行以下闭环（中间不停顿等待敲版）：
1. 调用 **`word_style_guide(topic="all")`**，按需读取 `structure`、`formula`、`network`、`table`、`figure`、`format` 细则；
2. 盘点项目真实代码与实验产物，匹配任务原型（时序预测/图网络、信号分解+RL、物理仿真无监督优化、跨域表征泛化或组合），严禁编造任何数值或超参；
3. 按双轨插图规范产出全部插图：
   - **A 轨（原理框图 / 整体框架 / 网络结构 / 几何布局）** → Visio 矢量 `.vsdx`（彩色主版 + 黑白备选版，1:1 印刷尺度，使用 `skills/cn-tech-paper-workflow/scripts/tukit.py` 或 `visio-local` MCP）；
   - **B 轨（实验数据图：损失曲线、预测跟踪、特征重要性、邻接矩阵、消融/对比图、CDF、混淆矩阵、t-SNE、3D 方向图）** → Python Matplotlib 脚本（300 DPI `.png` + 矢量 `.pdf`）；
4. 按规范撰稿并装配含 Word 原生 OMML 公式、三线表与高清插图的 `.docx` 初稿；
5. 自动执行下方精排与体检闭环并保存终稿。

## 二、Word 全自动精排与体检闭环（优先调用 `word_*` MCP 工具）

1. `word_open(path="<docx路径>")`：打开目标文档。
2. `word_extract(scheme="cn_tech_paper")`：提取全部段落与表格，返回 `file`（`paras.json`）和 `review_rows`。
3. 自动核对并修正角色与表格：检查 `review_rows`，有误立即调用 `word_set_roles` / `word_set_tables`。
4. `word_apply(paras=<file>, preset="cn_tech_paper", steps="all", delay=0.0, track=False, comments=False, auto_save=True)`：一次性完成样式统一、三线表与表头精排、表题归位表上、图片自适应与页码设置，**直接保存干净终稿 `.docx`**（仅在用户明确要求审阅修改痕迹时才传 `track=True, comments=True, auto_save=False`）。
5. `word_check(paras=<file>, preset="cn_tech_paper")`：逐段与逐表复核合规性，如有残余偏差立刻修复并重保存。
6. `word_lint(paras=<file>, comment=False)`：内容体检（图表编号与引用、文献引用、全角标点与单位空格），直接修复可自动纠正的问题后交付终稿路径。

无 MCP 环境时，在本仓库目录下执行等效命令：
```powershell
python scripts\agent_call.py <命令> [参数]
```
