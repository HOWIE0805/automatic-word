---
name: automatic-word
description: Use when generating, drafting, revising, illustrating, or formatting Chinese engineering, signal-processing, time-series forecasting, physical-simulation optimization, wireless-sensing, or deep-learning research reports into Word (.docx) from a code project and experiment artifacts, or when applying clean automatic cn_tech_paper formatting, three-line tables, Visio/Matplotlib dual-track figures, and lint checks via automatic-word MCP.
---

# Automatic Word · 中文工程与算法研究论文全自动生成与精排

本技能与 `automatic-word` MCP（唯一内置预设 **`cn_tech_paper`**）合二为一，覆盖**多变量时序预测、图神经网络与数据增强、信号分解与强化学习修正、物理仿真与无监督约束优化、跨领域/跨人员感知泛化**等任务类型：从**读取项目代码与真实实验产物**出发，端到端全自动完成**结构规划 → 公式与网络建模描述 → 双轨插图（Visio 原理框图 + Matplotlib 实验图）→ 三线表与量化机理分析 → Word 初稿装配 → `automatic-word` 按 `cn_tech_paper` 规范直接精排、体检并自动保存干净终稿 `.docx`**。

## 四条不可违背的工程铁律（Hard Gates）

1. **代码与实验产物单一真源**：文中全部网络层数、张量形状、窗口长度、卷积/分块/构图参数、损失权重、训练超参、数据集规模、对比基线与实测指标**必须直接读取自当前项目的代码与日志（`.py` / `.yaml` / `.json` / `.csv` / `.npz` / `.pt`）**；缺失实验结果时显式标明 `[待补充实测]` 或先补跑脚本，**严禁编造数据或凭印象复用旧版参数**。
2. **先识别任务原型，再套用对应方法与实验模块**：不要把某一特定领域的模板生搬硬套到所有项目。在 Stage 1 盘点项目后，从下表匹配任务原型（可组合），按对应模块的章节、公式、网络与实验结构组织全文。
3. **插图严格双轨分流**：
   - **A 轨（原理框图 / 算法流程图 / 标准与改进网络结构图 / 子模块拆解图 / 空间或物理几何布局图）** → 输出**真实可编辑 `.vsdx` 矢量图**（彩色主版 + 黑白备选版），1:1 印刷尺度设计，经版面预检与预览 PNG 目检无溢出/压线后交付；禁止用 Matplotlib/Mermaid 截图冒充原理框图。
   - **B 轨（实验数据图：损失收敛、预测曲线跟踪、特征重要性、邻接矩阵热力图、信号分解示例、消融/对比柱线图、CDF、混淆矩阵、t-SNE、切面/3D 方向图）** → 项目内 Python + Matplotlib 脚本读取真实日志输出 `300 DPI .png` + 矢量 `.pdf`，脚本留存可复现。
4. **全自动直出干净终稿 `.docx`（不走修订模式、不等人工敲版确认）**：
   - 新稿由 Python（`python-docx` + 原生 OMML 数学对象）生成结构化 `.docx` 初稿；
   - 随即自动调用 `automatic-word` MCP（`preset="cn_tech_paper", track=False, comments=False, auto_save=True`）一次性完成样式精排、三线表与表题统一、图片自适应与内容体检并**自动保存最终干净的 `.docx`**——不留红线修订、不留批注气泡、不需要用户中途敲版或手动点击“接受全部修订/保存”（仅当用户明确要求“开修订模式看修改痕迹”时才传 `track=True, comments=True, auto_save=False`）。

## 四大常见项目任务原型路由

| 任务原型 | 典型技术栈 | 第 2 节核心展开重心 | 第 3 节核心实验与图表组合 |
|---|---|---|---|
| **原型 A：多变量时序预测 + 图神经网络 / 数据增强** | 特征筛选（RF/相关性）+ 周期编码 + 滑动窗口 + 频域/希尔伯特相位增强 + 图构建（链式/双向/聚类邻接矩阵）+ GCN/LSTM 串联或并行注意力融合 | 特征重要性公式与图 → 周期编码/增强原理 → **图数据构建三步法（节点/特征矩阵/邻接矩阵热力图）** → 标准网络介绍+本文设计 → 融合机制与训练参数 | 训练损失曲线 + 连续多步真实/预测对比图 + 窗口长度/增强概率灵敏度表 + 单一/融合模型对比表 + 不同增强方法/融合方式对比表 |
| **原型 B：信号分解 + 序列编码 + 二阶段策略修正** | 工况清洗 + 相关性筛选 + 差值参数化 + 非参数分解（SSA/VMD/小波）+ Patch/Transformer + 冻结主干的 RL（PPO）有界修正 | 清洗与筛选 → 差值重构公式 → 分解数学原理与方差解释示例图 → 分词与注意力编码 → **二阶段状态因果性、有界动作缩放、混合奖励、Actor-Critic 与 PPO 损失** | 基础模型收敛图 + 不重叠块长时预测对比图 + 基础模型逐模块消融表/图 + RL 配置对比与修正前后曲线 + 统计/机器学习/深度三大类全面基线表 |
| **原型 C：物理仿真 + 条件网络 + 无监督多物理约束优化** | 电磁/力学/物理场仿真数据 + 分级物理加噪 + 条件残差/物理引导网络 + 确定性物理约束映射层 + 多项物理损失与渐进罚参数 | 仿真物理说明与校验误差表 → 两组/多档物理加噪公式与能量守恒校验 → 条件网络架构与零初始化 → 物理降维输入与输出复原 → **逐项物理损失原理/公式/文献依据 + 正常/混合训练策略** | 同口径 NFE/算力对照表 + 正常模型多工况多数据集对比表/图 + 混合模型对比表/图 + 正常 vs 混合提升图 + 物理场切面/包络/3D 俯视图 + 物理自由度机理剖析 |
| **原型 D：跨领域 / 跨人员 / 跨场景泛化表征学习** | 硬件信号采集与滤波净化 + 无泄漏跨源标准化 + 共享/私有表征解耦（DSN/DANN/对抗）+ 推理期轻量剪枝 | 采集与布局图 → 物理畸变建模与滤波去偏 → **标准域适应框架原理 → 本文多源泛化改造 → 子模块逐一拆解（含张量流与参数量）→ 联合损失与渐进对抗调度** | 样本规模演化表/图 + 上界/下界/无对抗/本文机理对照 + 域距离曲线（PAD）与 t-SNE 流形 + 通道/模块消融 + 多随机种子留一交叉（LOSO）与 CDF + 零重调跨场景泛化 |

> 若新项目同时具备多种特征（如“物理仿真 + 频域增强 + 跨域泛化”），直接组合对应原型的第 2 节模块与第 3 节实验表即可。

## 端到端六阶段执行流程（SOP）

| 阶段 | 核心动作 | 必读细则 |
|---|---|---|
| **Stage 1：项目盘点与事实锁定** | 扫描源码（预处理、构图/分解、模型 `forward`、损失、训练/评估脚本）与实测日志，产出事实账本（任务原型、全部符号、张量维度流、参数量、超参、实测数值、缺失项列表） | — |
| **Stage 2：章节骨架与图表/公式清单规划** | 确定报告形态（**技术报告版**：`1`–`4` 节；**完整投稿版**：加中英文摘要与 `0 引 言`、`参考文献`），锁定全篇目录、连续图号（标明 A/B 轨）、表号与公式编号 | [01-content-layout-and-style.md](./references/01-content-layout-and-style.md) |
| **Stage 3：双轨插图批量生产与目检** | ① **A 轨原理框图**：用 [scripts/tukit.py](./scripts/tukit.py) 生成 JSON 计划 → 版面预检 → Visio COM 后台出图与后处理 → 预览 PNG 目检（或 `visio-local` MCP）；输出彩色 + 黑白双版 `.vsdx`；② **B 轨实验数据图**：写可复现 Python 脚本读取真实结果输出 `300 DPI .png` + `.pdf` | [04-figure-generation-and-mcp-routing.md](./references/04-figure-generation-and-mcp-routing.md) |
| **Stage 4：正文、公式与表格撰稿** | 按跨领域统一规范逐节成文：框架节写“步骤一/二/三 + 图 1”；方法节严格对齐代码与公式三段式；实验节落实“表前协议 → 三线表 → 表后总-分量化差值与物理机理剖析” | [02-formulas-and-network-description.md](./references/02-formulas-and-network-description.md)<br>[03-tables-and-experimental-analysis.md](./references/03-tables-and-experimental-analysis.md) |
| **Stage 5：结构化 `.docx` 初稿装配** | 用 Python 装配 `.docx`（原生 Word OMML 公式、图题置图下、表题置表上、表注 `注：` 置表下、表中最优值加粗、高清插图按版心宽插入） | [05-word-formatting-spec.md](./references/05-word-formatting-spec.md) |
| **Stage 6：`automatic-word` 全自动精排、体检与保存** | 连续调用 `word_open` → `word_extract(scheme="cn_tech_paper")` → 自动修正 `word_set_roles` / `word_set_tables` → `word_apply(preset="cn_tech_paper", steps="all", delay=0.0, track=False, comments=False, auto_save=True)` → `word_check` → `word_lint`，如有遗漏立即修复并重保存，直接交付干净终稿 `.docx` | [05-word-formatting-spec.md](./references/05-word-formatting-spec.md) |

## 工具与 MCP 路由速查表

| 任务类型 | 首选路径 | 备选路径 | 禁止做法 |
|---|---|---|---|
| 原理框图 / 网络结构图 / 子模块图 / 几何布局图 | Visio 脚本管线（`scripts/tukit.py` + `validate_plan_layout.py` + `visio_draw_from_plan.ps1`） | `visio-local` MCP（`render_scientific_diagram` → `inspect_layout` → `apply_diagram_patch` → `export_png`） | 用 Matplotlib/Mermaid 截图代替可编辑 `.vsdx`；超大画布缩小 |
| 实验曲线 / 对比图 / 热力图 / 混淆矩阵 / t-SNE / 3D 场图 | 项目内 Python + Matplotlib 脚本（300 DPI `.png` + `.pdf`） | — | 硬编码估算数值；未设中文字体与 `axes.unicode_minus=False` |
| Word 语义识别、样式排版、三线表统一、体检与自动保存 | `automatic-word` MCP（默认 `preset="cn_tech_paper", track=False, comments=False, auto_save=True`） | `python scripts/agent_call.py <命令>` | 排完留一堆修订红线/批注要用户手工敲版 |
| 纯 MCP 环境拉取本规范 | `automatic-word` MCP 的 `word_style_guide(topic=...)` | 直接读取本目录 `references/*.md` | 凭印象猜测字号、字体或章节写法 |

## 交付前六项自检闸门

- [ ] **事实闭环**：正文、公式、Visio 框图、实验表格中的维度、层数、超参、样本数与项目源码/日志 100% 一致（无拷贝残留错字）。
- [ ] **编号闭环**：全文图号（`图 1`…）、表号（`表 1`…）、式号（`式 (1)`…，统一不混用 `⑴`/`（1）`）、参考文献 `[1]`… 连续递增且正文全部准确引用，无错引、无悬空图表。
- [ ] **符号闭环**：每个独立公式后紧跟 `式中，` / `其中，` 逐一解释新符号；同一变量在正文、公式、Visio 图中符号、上下标、斜体一致。
- [ ] **图表规范**：A 轨均为 1:1 印刷尺度双版本 `.vsdx` 且目检无文字溢出/压线；B 轨均为 300 DPI 且带单位、图例、网格与清晰对比色；全部数据表均为三线表且最优值加粗。
- [ ] **客观严谨**：不仅报最优成绩，对性能退化/失效边界、参数敏感性回落、自由度限制等均给出坦诚的物理或算法机理解释。
- [ ] **直出终稿复核**：`word_check(preset="cn_tech_paper")` 段落与表格全部合规，`word_lint` 关键项已修复，终稿 `.docx` 无修订痕迹、无残留批注且已自动保存落盘。
