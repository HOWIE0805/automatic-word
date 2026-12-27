# 05 Word 排版规范与全自动直出终稿流程（`cn_tech_paper` 唯一预设）

本规范与仓库内 `presets/cn_tech_paper.yaml` 严格同步。目标：**结合完整项目全自动直接生成、精排、体检并保存干净的终稿 `.docx`，不开修订模式、不留批注气泡、无需人工敲版确认。**

---

## 一、精确排版参数对照表（`presets/cn_tech_paper.yaml`）

| 语义角色（`role`） | 中文字体 | 西文/数字字体 | 字号 | 加粗 | 对齐 | 缩进 | 行距 | 段前 / 段后 | 备注 |
|---|---|---|---|---|---|---|---|---|---|
| **页面设置** | — | — | — | — | A4 单栏 | 上/下 25.4 mm；左/右 31.75 mm | — | 页眉 15 / 页脚 17.5 mm | 版心宽 146.5 mm |
| **页码** | 宋体 | Times New Roman | 小五（9 pt） | 否 | 居中 | — | — | 页脚 `{PAGE}` | — |
| `title`（中文题目） | 黑体 | Times New Roman | 小三（15 pt） | 是 | 居中 | 无 | 1.25 倍 | 0 / 8 pt | — |
| `subtitle`（英文题目） | 黑体 | Times New Roman | 四号（14 pt） | 是 | 居中 | 无 | 1.25 倍 | 6 / 6 pt | 完整投稿版选用 |
| `abstract_body` / `keywords` | 宋体 | Times New Roman | 五号（10.5 pt） | 导语加粗 | 两端 | 无 | 1.25 倍 | 2 / 2–4 pt | `摘 要：`/`关键词：` 自动黑体加粗 |
| `chapter` / `heading1`（`0 引 言`、`1 本文算法框架`、`2 算法具体描述`、`3 实验与算法性能描述`、`4 总 结`、`参考文献`） | 黑体 | Times New Roman | 四号（14 pt） | 是 | 左对齐 | 无 | 1.25 倍 | 12 / 5 pt | 大纲 1 级，与下段同页 |
| `heading2`（`2.1`、`3.1`） | 黑体 | Times New Roman | 小四（12 pt） | 是 | 左对齐 | 无 | 1.25 倍 | 9 / 4 pt | 大纲 2 级，与下段同页 |
| `heading3`（`2.1.1`、`2.2.1`） | 黑体 | Times New Roman | 五号（10.5 pt） | 是 | 左对齐 | 无 | 1.25 倍 | 4 / 2 pt | 大纲 3 级，与下段同页 |
| `heading4`（`(1)` / `（1）` 短标题） | 黑体 | Times New Roman | 五号（10.5 pt） | 是 | 左对齐 | 无 | 1.25 倍 | 2 / 0 pt | 大纲 4 级，与下段同页 |
| `body`（正文段落） | 宋体 | Times New Roman | 五号（10.5 pt） | 保留原样 | 两端 | 首行 2 字 | 1.25 倍 | 0 / 0 pt | 不清空局部加粗、斜体与上下标 |
| `figure`（图片段） | — | — | — | — | 居中 | 无 | 单倍 | 6 / 2 pt | 超出版心等比缩小，与图题同页 |
| `figure_caption`（图题，图下） | 黑体 | Times New Roman | 9.5 pt | 否 | 居中 | 无 | 1.15 倍 | 2 / 8 pt | 格式 `图 1  标题` |
| `table_caption`（表题，表上） | 黑体 | Times New Roman | 9.5 pt | 是 | 居中 | 无 | 1.15 倍 | 8 / 2 pt | 格式 `表 1  标题`，与表同页 |
| `table.header`（表头行） | 黑体 | Times New Roman | 小五（9 pt） | 是 | 居中 | 无 | 单倍 | 0 / 0 pt | 跨页重复表头 |
| `table.cell`（表内数据） | 宋体 | Times New Roman | 小五（9 pt） | 保留最优加粗 | 居中 | 无 | 单倍 | 0 / 0 pt | 三线表：顶/底 1.5 pt，表头下 0.75 pt |
| `note`（表注 `注：...` / 分类号） | 宋体 | Times New Roman | 8.5 pt | 否 | 左对齐 | 无 | 1.15 倍 | 2 / 6 pt | — |
| `reference_item`（参考文献） | 宋体 | Times New Roman | 小五（9 pt） | 否 | 左对齐 | 悬挂 6 mm | 1.15 倍 | 0 / 2 pt | GB/T 7714 顺序编码 `[1]` |

---

## 二、全自动直出干净 Word 终稿流程（两步无缝闭环）

### Step A：脚本装配结构化 `.docx` 初稿
由项目内构建脚本（Python + `python-docx`）生成结构完整的 `.docx`：
1. **数学公式**：全部采用 Word 原生 **OMML**（`<m:oMathPara>` / `<m:oMath>`），独立公式带统一右对齐编号 `(1)`，严禁低清截图或裸文本。
2. **插图嵌入**：
   - A 轨原理框图：同步归档可编辑 `.vsdx`（彩色+黑白）至项目 `outputs/figures/`，初稿嵌入对应高分辨率渲染图（1:1 版心宽）；
   - B 轨实验数据图：嵌入 `300 DPI .png`（同步归档矢量 `.pdf`）。
3. **表格写入**：直接写入完整实测数据，最优指标单元格加粗，表题放表上方、表注 `注：...` 放表下方。

### Step B：`automatic-word` MCP 全自动精排、复核、体检并保存
初稿生成后，**连续无中断调用 `automatic-word` MCP（默认干净直出模式，不开修订、不加批注、自动保存）**：
1. `word_open(path="<docx绝对路径>")` — 打开目标文档。
2. `word_extract(scheme="cn_tech_paper")` — 识别全篇段落与表格角色，获得 `file`（`paras.json`）。
3. **自动纠偏**：检查 `review_rows`，如发现标题层级、图题、表题、表注、公式或表格表头行数识别偏差，立即调用 `word_set_roles` / `word_set_tables` 修正。
4. `word_apply(paras=<file>, preset="cn_tech_paper", steps="all", delay=0.0, track=False, comments=False, auto_save=True)` — 全自动套用样式、统一三线表、校准图片尺寸与页码，**直接写入干净文档并自动保存**（零修订红线、零批注气泡、零人工确认等待）。
5. `word_check(paras=<file>, preset="cn_tech_paper")` — 逐段与逐表复核合规性；如有残余不合规项，自动修正后重跑并重保存。
6. `word_lint(paras=<file>, comment=False)` — 内容体检（图表编号与引用、参考文献连续性、标点与单位空格）；发现真实错误直接修正后再次保存，最终向用户汇报干净终稿路径及体检结果。

> **说明**：仅当用户明确提出“我要在原文档上开修订模式逐条审阅格式修改”时，才在 `word_apply` 中显式传 `track=True, comments=True, auto_save=False`。
