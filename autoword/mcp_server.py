"""MCP 服务（stdio）：给支持 MCP 的客户端用（Claude Desktop、Cursor、Gemini CLI、Codex、Trae、Cherry Studio 等）。

启动：<venv>\\Scripts\\python.exe -m autoword.mcp_server
工具和命令行一一对应，流程见 SKILL.md。
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pythoncom  # noqa: E402
try:  # mcp 2.x 把 FastMCP 改名为 MCPServer
    from mcp.server.mcpserver import MCPServer as _Server  # noqa: E402
except ImportError:  # mcp 1.x
    from mcp.server.fastmcp import FastMCP as _Server  # noqa: E402

from mcp.types import ToolAnnotations  # noqa: E402

from autoword import api  # noqa: E402

mcp = _Server(
    "automatic-word",
    instructions=(
        "中文工程/算法研究论文全自动 Word 报告生成与精排服务（唯一内置预设：cn_tech_paper）。"
        "当用户给出完整项目并要求生成 Word 报告/论文时：先调用 word_style_guide(topic='all') 获取跨领域工作流与写作/公式/网络/表格/双轨插图/排版规范，"
        "直接基于项目源码与真实实验日志完成双轨插图（原理框图走 Visio 矢量，数据图走 Matplotlib 300 DPI）与含原生 OMML 公式的 .docx 初稿，"
        "随后连续调用 word_open → word_extract(scheme='cn_tech_paper') → 自动纠偏 word_set_roles / word_set_tables → "
        "word_apply(preset='cn_tech_paper', steps='all', track=False, comments=False, auto_save=True) → word_check → word_lint，"
        "全程全自动直接产出干净、无修订痕迹、无批注气泡且已保存的终稿 .docx，无需中断等待用户敲版确认（仅当用户明确要求开启修订对比时才传 track=True, comments=True）。"
    ),
)


# 告诉客户端哪些工具只读（可少弹确认）；改文档的都在修订模式下、可撤销，标为非破坏性
READ = ToolAnnotations(readOnlyHint=True, openWorldHint=False)
EDIT = ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=False)
SAVE = ToolAnnotations(readOnlyHint=False, destructiveHint=True, openWorldHint=False)


def _run(fn, *a, **k):
    pythoncom.CoInitialize()
    try:
        r = fn(*a, **k)
    except Exception as e:
        r = {"error": f"{type(e).__name__}: {e}"}
    return json.dumps(r, ensure_ascii=False, indent=1)


@mcp.tool(annotations=READ)
def word_detect() -> str:
    """看本机装了 Word 还是 WPS，以及开着哪些文档。"""
    return _run(api.detect)


@mcp.tool(annotations=READ)
def word_presets() -> str:
    """列出当前唯一内置预设（用户专属中文工程/算法论文规范 cn_tech_paper）及预设目录。"""
    return _run(api.presets)


@mcp.tool(annotations=READ)
def word_style_guide(topic: str = "all") -> str:
    """获取用户定制的中文工程/算法论文全流程规范（基于用户 7 篇示范论文与绘图风格规范提炼）。
    topic 可选：all（总纲与目录）、workflow（端到端工作流）、structure/language（章节骨架与语言风格）、
    formula/network（公式与网络结构写法）、table（三线表与实验分析）、figure（Visio/Matplotlib 双轨插图与 MCP 路由）、format（Word 排版参数）。"""
    return _run(api.style_guide, topic)


@mcp.tool(annotations=READ)
def word_spec_template() -> str:
    """返回全部语义角色和预设 YAML 的写法，用于把学校/单位的格式规范转写成新预设。"""
    return _run(api.spec_template)


@mcp.tool(annotations=EDIT)
def word_open(path: str, app: str = "auto") -> str:
    """在 Word/WPS 中打开文件（app: auto/word/wps）。"""
    return _run(api.open_doc, path, app)


@mcp.tool(annotations=READ)
def word_extract(out: str = "", doc: str = "", scheme: str = "") -> str:
    """读出文档每段的特征并规则预识别，写到 out（JSON 路径，留空自动放到本机 AppData；返回里的 file 就是后面各工具要的 paras）。返回需要核对的段（段号、角色、把握、文字）。
    doc 为空则用当前活动文档；scheme 可填 cn_tech_paper / gongwen / thesis / sci，留空自动判断。"""
    return _run(api.extract, out or None, doc or None, "auto", scheme or None)


@mcp.tool(annotations=READ)
def word_summary(paras: str, show_all: bool = False) -> str:
    """查看识别结果。"""
    return _run(api.summary, paras, "all" if show_all else "review")


@mcp.tool(annotations=EDIT)
def word_set_roles(paras: str, mapping: dict) -> str:
    """改正角色，如 {"12": "heading2", "30-35": "reference_item"}。"""
    return _run(api.set_roles, paras, mapping)


@mcp.tool(annotations=EDIT)
def word_set_tables(paras: str, mapping: dict) -> str:
    """改表格识别：{"1": "skip"} 跳过封面信息栏等布局表；{"2": {"header_rows": 2}} 指定表头行数。"""
    return _run(api.set_tables, paras, mapping)


@mcp.tool(annotations=EDIT)
def word_annotate(paras: str) -> str:
    """把识别结果作为批注标在文档里，让用户在 Word 里核对（不改格式）。"""
    return _run(api.annotate, paras)


@mcp.tool(annotations=EDIT)
def word_clear_annotations(paras: str = "") -> str:
    """删除本工具加的批注。"""
    return _run(api.clear_annotations, paras or None)


@mcp.tool(annotations=READ)
def word_plan(paras: str, preset: str = "cn_tech_paper", order: str = "document") -> str:
    """列出分步计划（默认使用用户专属预设 cn_tech_paper）。order=document（默认）从题目开始、按文档从上到下一节一节排；kind 按类别排。"""
    return _run(api.plan, paras, preset or "cn_tech_paper", order or None)


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=False))
def word_settings(cursors: bool | None = None) -> str:
    """看或改用户的偏好。cursors=true/false：以后排版默认显示/不显示多鼠标效果。只在用户要求时改。"""
    return _run(api.settings, cursors)


@mcp.tool(annotations=EDIT)
def word_apply(paras: str, preset: str = "cn_tech_paper", steps: str = "all", delay: float = 0.0,
               track: bool = False, comments: bool = False, mode: str = "style", order: str = "document",
               cursors: bool | None = None, auto_save: bool = True) -> str:
    """按 cn_tech_paper 预设全自动精排并默认直接保存干净终稿（track=False, comments=False, auto_save=True，无修订痕迹、无批注、无需人工敲版）。
    仅当用户明确要求在修订模式下审阅格式修改时传 track=True, comments=True, auto_save=False。
    steps='all'（默认）或 '1'、'2,3'；mode=style（默认，按角色建样式）或 direct。"""
    return _run(api.apply, paras, preset or "cn_tech_paper", steps, delay, track, comments,
                "auto", mode, order or None, cursors, auto_save)


@mcp.tool(annotations=READ)
def word_check(paras: str, preset: str = "cn_tech_paper") -> str:
    """复核：逐段对照预设（默认 cn_tech_paper），列出仍不合规的地方。"""
    return _run(api.check, paras, preset or "cn_tech_paper")


@mcp.tool(annotations=EDIT)
def word_lint(paras: str, comment: bool = False) -> str:
    """内容体检，只报告不改字：图表编号与引用、参考文献引用、全角标点、单位空格等。comment=True 时把问题标成批注。"""
    return _run(api.lint, paras, comment)


@mcp.tool(annotations=SAVE)
def word_save(paras: str = "", save_as: str = "") -> str:
    """保存文档（仅在用户要求时调用）；save_as 给路径则另存。"""
    return _run(api.save, paras or None, None, save_as or None)


if __name__ == "__main__":
    mcp.run()
