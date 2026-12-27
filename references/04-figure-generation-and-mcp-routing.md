# 04 插图生成双轨规范与 MCP / 脚本路由

综合提炼自跨领域论文插图实践与 `绘图风格规范.md` / `tukit.py` / Matplotlib 规范，将论文全部图件严格划分为 **A 轨（Visio 原理框图）** 与 **B 轨（Python Matplotlib 实验数据图）**。本文档全程使用相对/通用路径，可在任意 Windows 开发机复用。

---

## 一、全领域插图类型与工具 / MCP 路由表

| 论文图件类型 | 常见应用场景 | 轨道 | 首选工具 / MCP | 交付产物 |
|---|---|---|---|---|
| **整体算法流程图 / 框架图（`图 1`）** | 全部论文必选 | **A 轨：Visio 矢量** | **首选**：Visio COM 脚本管线（`scripts/tukit.py` → `validate_plan_layout.py` → `visio_draw_from_plan.ps1`）<br>**备选（纯 MCP）**：`visio-local` MCP（`render_scientific_diagram` → `inspect_layout` → `apply_diagram_patch`） | 彩色 `.vsdx`（主）+ 黑白 `.vsdx`（备）+ 预览 `.png`（自检/插入） |
| **经典网络结构图** | 标准 GCN、LSTM、Transformer、DSN、Actor-Critic | **A 轨：Visio 矢量** | 同上 | 同上 |
| **本文网络总架构与子模块拆解图** | 双分支 GCN-LSTM、特征级注意力融合、孪生网络、条件 2D ResNet、MSSA-Transformer、共享/私有编码器与输出头 | **A 轨：Visio 矢量** | 同上 | 同上 |
| **信号处理 / 增强 / 滑动窗口 / 物理布局示意图** | 滑动窗口样本构造、FFT/希尔伯特相位扰动流程、球面 42 物理扇区划分、室内外采集点位布局 | **A 轨：Visio 矢量** | 同上（精确几何坐标由 Python 计算写入 JSON 计划） | 同上 |
| **特征筛选与构图可视化** | 随机森林特征重要性柱图、皮尔逊相关柱图、链式/双向/K-Means 邻接矩阵热力图 | **B 轨：Matplotlib** | 项目内 Python + Matplotlib 脚本（读取真实数据） | `300 DPI .png` + 矢量 `.pdf` + 绘图脚本 `.py` |
| **预处理与分解效果示例** | Hampel 滤波前后对比、奇异谱分解（SSA）各分量波形与原序列对比 | **B 轨：Matplotlib** | 同上 | 同上 |
| **训练收敛与机制演化曲线** | 训练/验证 Loss 与指标曲线、代理 A-距离（PAD）演化、t-SNE 流形散点对比 | **B 轨：Matplotlib** | 同上 | 同上 |
| **预测跟踪与性能对比图** | 连续 300/600 点真实 vs 预测曲线、RL 修正前后对比、消融/样本规模/多方法柱线图（含误差棒）、误差 CDF、混淆矩阵 | **B 轨：Matplotlib** | 同上 | 同上 |
| **物理场可视化** | 天线 E/H 主切面与全方位角最大旁瓣包络曲线、3D 方向图 u-v 平面俯视热力图 | **B 轨：Matplotlib** | 同上 | 同上 |

---

## 二、A 轨：Visio 原理框图规范（1:1 印刷尺度 + 双版可编辑矢量）

### 1. 两条标准执行管线
- **管线 A1（脚本驱动，100% 可复现，推荐）**：
  1. 导入本工作流附带的 [scripts/tukit.py](../scripts/tukit.py) 编写项目内 `tools/make_figX.py`，分别用 `palette="color"` 与 `palette="mono"` 生成 `figX_color.json` / `figX_mono.json`（及 `.post.json`）。
  2. **版面预检**：运行 `visio-template-drawing` 的 `validate_plan_layout.py` 检查溢出、重叠与越界，直到 findings 为空。
  3. **后台 COM 出图**：运行 `visio_draw_from_plan.ps1` 在无界面 Visio COM 中生成 `.vsdx`，如有内边距或数学上划线（Overline）再执行后处理脚本。
  4. **预览目检**：导出高分辨率预览 PNG 放大目检，无文字截断/压线/重叠后再插入 Word，并同步归档彩色与黑白 `.vsdx` 源文件。
- **管线 A2（`visio-local` MCP 驱动，无脚本环境首选）**：
  1. 调用 `render_scientific_diagram(style_theme="nature", auto_fit_text=true, ...)` 生成彩色 `.vsdx` + PNG 预览，再以 `style_theme="grayscale"` 生成黑白备选 `.vsdx`；
  2. 调用 `inspect_layout(composite_aware=true)` 验证重叠数、文字压线数、连线穿块数均为 0；
  3. 若需微调，使用 `apply_diagram_patch(dry_run=true)` 预演后再正式提交，必要时调用 `repair_connector_routes`。

### 2. 视觉骨架、线型与配色语义
- **三层线框骨架**：外层圆角容器（阶段/子图）→ 中层方框（模块/处理单元）→ 内层精炼文字（模块名 + 关键符号/维度）+ 原生带箭头连接线。
- **线型语义**：
  - **实线框 / 实线箭头**：主流程、推理部署保留路径；
  - **虚线框 / 虚线箭头**：可选模块、仅训练期存在分支（如数据增强支路、私有编码器、判别器/重建器、RL 训练环境）、共享权重约束。
- **配色语义（浅色填充 + 深色描边，一种颜色 = 一种角色）**：
  - 核心/共享主干：`#1F3864` / `#DCE6F1`（深蓝/浅蓝灰）
  - 分支 A / 源域 / 强调模块：`#C55A11` / `#FBE5D6`（深橙/浅橙）
  - 分支 B / 目标域 / 辅助支路：`#548235` / `#E2EFDA`（深绿/浅绿）
  - 对抗 / 梯度反转 / 约束惩罚 / 异常：`#C00000` / `#F8D7DA`（深红/浅红）
  - 双物理通道区分：通道 1 `#1F4E79` / `#DCE9F5`（蓝）、通道 2 `#0F7B78` / `#D6F0EE`（青绿）、融合/输出头 `#4A4677` / `#E6E4F0`（蓝灰紫）
  - 黑白版（`mono`）：纯黑线框 + 白色/浅灰填充（`#D9D9D9`、`#BFBFBF`），依靠虚线、粗线与文字标签区分角色。

### 3. 印刷尺度、字体与密度红线
- **1:1 印刷尺度**：画布宽度直接取论文版心宽（A4 默认 31.75 mm 边距对应 **`14.65 cm ≈ 5.77 in`**；宽图上限 `17.0 cm ≈ 6.69 in`），**禁止先画大画布再缩放**。
- **字号层级**：图题 `10–11 pt`，分区标题 `8.5–9 pt`，方框正文 `7–8.5 pt`，脚注 `6.5–7 pt`。
- **字体与数学记号**：中文一律 **宋体（SimSun）**，英文/数字/数学符号一律 **Times New Roman**；变量斜体、上下标、上划线（如 $\bar{H}$、$\tilde{A}$、$\hat{x}$、$\mathbb{R}$）保留为可编辑富文本，与正文公式 100% 一致。
- **防拥挤规则**：宽流程优先改为**自上而下多带 / 蛇形折返**；每框只放 1–3 行短句（模块名 + 关键张量形状），长篇解释留在正文；复杂子模块拆入子图并用 `见图 X` 交叉引用。

---

## 三、B 轨：Python Matplotlib 实验数据图统一规范

```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],  # 或 SimSun + Times New Roman
    "axes.unicode_minus": False,
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 8.6,
    "axes.grid": True,
    "grid.linestyle": "--",
    "grid.alpha": 0.32,
    "savefig.dpi": 300,
})
```

### 数据图五项硬性标准
1. **真实日志驱动**：脚本直接读取项目保存的 `.csv` / `.json` / `.npz` / `.pt` 产物，严禁手填估算数组。
2. **双格式归档**：每幅图同时输出 `300 DPI .png`（直接插入 Word）与矢量 `.pdf`（投稿高清底稿），均带 `bbox_inches="tight", facecolor="white"`。
3. **视觉清晰度**：
   - 本文方法突出显示（深红 `#C00000` / `#E60026` 或深蓝 `#1B4F72` / `#0047FF`，线宽 `2.0–2.4`）；对比基线使用低饱和度配色 + 差异化线型/标记，兼顾黑白打印可读性；
   - 坐标轴必须带完整中文/英文名称与物理单位（如 `时间步 (h)`、`功率 (MW)`、`离轴角 θ (°)`、`误差阈值 (m)`）；
   - 多场景/多指标并排使用 `1×2` 或 `2×2` 子图，以 `(a)`、`(b)` 编号。
4. **热力图与矩阵类图件**：邻接矩阵/混淆矩阵/3D 俯视热力图须配清晰 colorbar（标明数值含义与单位），关键边界（如主瓣边界圆）用高对比度虚线标出。
5. **正文图文呼应**：每张实验图插在对应分析段前后，正文明确解读曲线颜色/线型含义、关键拐点或阈值数据，并给出物理解释。
