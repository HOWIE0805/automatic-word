"""提供中文工程/算法论文全流程写作、公式、网络、表格、双轨插图与 Word 排版规范查询。

数据来源直接指向本仓库内置目录 `skills/cn-tech-paper-workflow/`，彻底便携，无任何本机硬编码路径，
可直接开源至 GitHub 供任意机器、任意 Agent 克隆复用。
"""
from __future__ import annotations

import os

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_ROOT = os.path.join(REPO_ROOT, "skills", "cn-tech-paper-workflow")
REF_DIR = os.path.join(SKILL_ROOT, "references")

TOPIC_MAP = {
    "workflow": ("端到端论文生成与直出排版工作流总纲", os.path.join(SKILL_ROOT, "SKILL.md")),
    "structure": ("内容布局、章节骨架与学术语言风格", os.path.join(REF_DIR, "01-content-layout-and-style.md")),
    "language": ("内容布局、章节骨架与学术语言风格", os.path.join(REF_DIR, "01-content-layout-and-style.md")),
    "formula": ("公式引入时机、描述规范与网络结构介绍范式", os.path.join(REF_DIR, "02-formulas-and-network-description.md")),
    "network": ("公式引入时机、描述规范与网络结构介绍范式", os.path.join(REF_DIR, "02-formulas-and-network-description.md")),
    "table": ("三线表设计、实验表格体系与文字分析规范", os.path.join(REF_DIR, "03-tables-and-experimental-analysis.md")),
    "figure": ("插图生成双轨规范与 MCP/脚本路由", os.path.join(REF_DIR, "04-figure-generation-and-mcp-routing.md")),
    "format": ("Word 排版规范与全自动直出终稿流程（cn_tech_paper）", os.path.join(REF_DIR, "05-word-formatting-spec.md")),
}


def get_style_guide(topic: str = "all") -> dict:
    """读取仓库内置的中文工程/算法论文全流程规范。

    topic 可选：all / workflow / structure / language / formula / network / table / figure / format。
    """
    t = (topic or "all").strip().lower()
    if t == "all":
        return {
            "preset_id": "cn_tech_paper",
            "skill_root": SKILL_ROOT,
            "available_topics": list(TOPIC_MAP.keys()),
            "workflow_overview": _read_file(os.path.join(SKILL_ROOT, "SKILL.md")),
            "hint": "按需调用 word_style_guide(topic='structure'|'formula'|'network'|'table'|'figure'|'format') 获取各模块细则。",
        }
    if t not in TOPIC_MAP:
        return {
            "error": f"未知 topic: {topic}",
            "available_topics": ["all", *TOPIC_MAP.keys()],
        }
    title, path = TOPIC_MAP[t]
    return {
        "preset_id": "cn_tech_paper",
        "topic": t,
        "title": title,
        "source_file": path,
        "content": _read_file(path),
    }


def _read_file(path: str) -> str:
    if not os.path.isfile(path):
        return f"[未找到规范文件：{path}]"
    with open(path, encoding="utf-8") as fh:
        return fh.read()
