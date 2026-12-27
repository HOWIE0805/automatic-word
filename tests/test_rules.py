"""不需要 Word 的规则测试：python tests/test_rules.py"""
import os
import sys
import tempfile
import time
import tomllib
from types import SimpleNamespace as N

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from autoword import api  # noqa: E402
from autoword import apply as AP  # noqa: E402
from autoword import cursors as CU  # noqa: E402
from autoword import spec as S  # noqa: E402
from autoword import state as ST  # noqa: E402
from autoword.apply import lead_end  # noqa: E402
from autoword.classify import classify, detect_scheme  # noqa: E402
from autoword.classify_en import caption_kind  # noqa: E402
from autoword.extract import merged_header as mh  # noqa: E402
from autoword.lint import _expand  # noqa: E402
from autoword.order import build_steps, items  # noqa: E402
from scripts.connect import allow_long_calls  # noqa: E402

# 1. 仅保留用户专属唯一预设 cn_tech_paper
presets = S.list_presets()
assert [p["id"] for p in presets] == ["cn_tech_paper"], presets
pr = S.load_preset("cn_tech_paper")
assert pr["roles"]["body"]["font_cn"] == "宋体" and pr["roles"]["body"]["size"] == 10.5
assert pr["roles"]["chapter"]["font_cn"] == "黑体" and pr["roles"]["chapter"]["size"] == 14.0
assert pr["roles"]["heading2"]["size"] == 12.0 and pr["roles"]["heading3"]["size"] == 10.5
assert pr["table"]["style"] == "three_line" and pr["table"]["header"]["bold"] is True
assert "bold" not in pr["table"]["cell"], "table.cell 不应覆盖 bold，以保留最优指标加粗"
assert S.role_format(pr, "figure")["keep_with_next"] is True
assert all(S.role_format(pr, h)["keep_with_next"] for h in ("chapter", "heading1", "heading2", "heading3", "heading4"))

# 2. 中文工程/算法论文结构识别测试（涵盖无空格一级标题、长图表题、表注、摘要与参考文献）
def P(*rows):
    out = []
    for i, r in enumerate(rows, 1):
        t, kw = (r, {}) if isinstance(r, str) else r
        out.append({"i": i, "text": t[:120], "len": len(t.strip()), "start": i * 10, "end": i * 10 + 9, "in_table": False, "in_toc": False, **kw})
    return out


cn_body = "如图 1 所示，本文提出的算法框架可分为数据预处理、核心网络学习以及前向推理映射三个关键步骤。" * 2
cn_ps = P(
    "PatchDSN：融合通道独立分块 Transformer 与域分离网络的跨人员 WiFi CSI 室内定位方法",
    "摘 要：针对跨人员定位中的域偏移问题，本文提出了一种融合通道独立分块与域分离网络的定位方法。",
    "关键词：WiFi CSI；室内定位；域分离网络；Transformer",
    "中图分类号：TP391  文献标志码：A",
    "0引 言",
    cn_body,
    "1本文算法框架",
    cn_body,
    ("", {"image_only": True, "has_image": True, "len": 1}),
    "图 1 PatchDSN 整体算法流程图",
    "2算法具体描述",
    "2.1 CSI 数据预处理",
    cn_body,
    ("A = sqrt(I^2 + Q^2) (1)", {"display_math": True}),
    "2.2.1 标准域分离网络（DSN）",
    "(1) 共享编码器",
    cn_body,
    "3实验与算法性能描述",
    "3.1 实验环境与对比结果",
    "表 1 参数量对齐的经典基线及域对抗算法在室外与室内跨人员定位任务（c + y → z）中的性能对比",
    "注：表中各随机模型结果均为三组随机种子下留一三折跨人员测试的均值 ± 标准差。",
    "图 3 给出了某测试窗口的分解示例，窗口长度为 12 小时。",
    "4总 结",
    cn_body,
    "参考文献",
    "[1] LEBRET H, BOYD S. Antenna array pattern synthesis via convex optimization[J]. IEEE TSP, 1997, 45(3): 526-532.",
)
assert detect_scheme(cn_ps) == "cn_tech_paper"
classify(cn_ps)
cn_want = [
    "title", "abstract_body", "keywords", "note",
    "chapter", "body", "chapter", "body", "figure", "figure_caption",
    "chapter", "heading2", "body", "equation", "heading3", "heading4", "body",
    "chapter", "heading2", "table_caption", "note", "body",
    "chapter", "body", "references_heading", "reference_item",
]
cn_got = [p["role"] for p in cn_ps]
assert cn_got == cn_want, [(p["text"][:28], g, w) for p, g, w in zip(cn_ps, cn_got, cn_want) if g != w]

# 3. 顺序构建：从题目往下，页面页码在最后；不漏段、不重复
for p in cn_ps:
    p["start"], p["end"] = p["i"] * 10, p["i"] * 10 + 10
tb = [{"t": 1, "role": "data", "start": 205}]
st = build_steps(cn_ps, tb, pr)
flat = [p["i"] for x in st for p in x["ps"]]
kinds = [p["i"] for x in build_steps(cn_ps, tb, pr, "kind") for p in x["ps"]]
assert flat == sorted(flat) and len(set(flat)) == len(flat) and sorted(kinds) == flat
assert any(x["ts"] for x in st)

# 4. word_style_guide 规范接口校验（指向仓库内部 skills/，彻底便携）
sg_all = api.style_guide("all")
assert sg_all["preset_id"] == "cn_tech_paper" and "六阶段" in sg_all["workflow_overview"]
assert os.path.normcase(sg_all["skill_root"]).startswith(os.path.normcase(S.HERE)), sg_all["skill_root"]
for topic in ("workflow", "structure", "language", "formula", "network", "table", "figure", "format"):
    sg = api.style_guide(topic)
    assert "error" not in sg and len(sg["content"]) > 300, (topic, sg)

# 4b. 默认直出干净终稿参数校验（不开修订、不加批注、自动保存）
import inspect
sig = inspect.signature(api.apply)
assert sig.parameters["preset"].default == "cn_tech_paper"
assert sig.parameters["track"].default is False
assert sig.parameters["comments"].default is False
assert sig.parameters["auto_save"].default is True

# 4c. 开源便携性检查：仓库文本中不得硬编码个人本机路径
for root_dir, dirs, files in os.walk(S.HERE):
    dirs[:] = [d for d in dirs if d not in (".git", ".venv", "__pycache__")]
    for fn in files:
        if fn.endswith((".py", ".md", ".yaml", ".yml", ".ps1")):
            fp = os.path.join(root_dir, fn)
            if os.path.basename(fp) == "test_rules.py":
                continue
            txt = open(fp, encoding="utf-8", errors="ignore").read()
            assert "C:\\Users\\HAO" not in txt and "C:/Users/HAO" not in txt, f"硬编码本机路径残留：{fp}"

# 4d. DeepSeek Harness cordis.patch.yml 无损补丁与撤回测试
from scripts.connect import patch_dsh_yaml_text
sample_dsh = (
    "# user comment\n"
    "- id: ui-theme\n"
    "  config:\n"
    "    preference: light\n"
    "- id: mcp-manager\n"
    '  name: "@deepseek-ai/dsh-mcp-manager"\n'
    "  config:\n"
    "    servers:\n"
    "      visio-local:\n"
    "        transport: stdio\n"
    "        command: pwsh\n"
)
patched = patch_dsh_yaml_text(sample_dsh, r"X:\py.exe", r"X:\srv.py", r"X:\repo", remove=False)
assert "visio-local:" in patched and "automatic-word:" in patched and "# user comment" in patched
import yaml
parsed = yaml.safe_load(patched)
mcp_entries = [x for x in parsed if x.get("id") == "mcp-manager"]
assert len(mcp_entries) == 1 and set(mcp_entries[0]["config"]["servers"]) == {"visio-local", "automatic-word"}
removed = patch_dsh_yaml_text(patched, r"X:\py.exe", r"X:\srv.py", r"X:\repo", remove=True)
assert "visio-local:" in removed and "automatic-word:" not in removed
fresh = patch_dsh_yaml_text("# empty\n[]\n", r"X:\py.exe", r"X:\srv.py", r"X:\repo", remove=False)
assert yaml.safe_load(fresh)[0]["config"]["servers"]["automatic-word"]["enabled"] is True

# 5. 基础工具函数回归测试
for t, want in {
    "Figure 1. Study area": "figure", "Fig. 2 Study area": "figure", "Table 1": "table",
    "Figure 1 shows that the area grew.": None, "Table 2 lists the data.": None,
}.items():
    assert caption_kind(t) == want, (t, caption_kind(t))
assert _expand("1,3–5") == [1, 3, 4, 5]
assert "Figure 1. A map"[:lead_end("Figure 1. A map", {"lead_at": "caption"})] == "Figure 1."

# 6. 多鼠标、状态与 Word 2016 样式应用回归测试
assert all(r in CU.OWNER for r in S.ROLES if r not in S.NO_TOUCH and r not in ("cover", "blank", "skip"))
with tempfile.TemporaryDirectory() as tmp:
    old_env, old_file, old_docs = os.environ.get("LOCALAPPDATA"), ST.SETTINGS, AP.open_documents
    os.environ["LOCALAPPDATA"], ST.SETTINGS = tmp, os.path.join(tmp, "s.json")
    try:
        assert ST.settings()["cursors"] is False and ST.settings(cursors=True)["cursors"]
        assert ST.settings(cursors=False)["cursors"] is False
        ST.remember("D:\\a\\One.docx")
        one, two, mine = N(FullName="D:\\A\\one.docx"), N(FullName="D:\\a\\two.docx"), N(FullName="D:\\我的稿子.docx")
        AP.open_documents = lambda: [(0, 0, one), (0, 0, two)]
        assert AP.only_document(two)
        AP.open_documents = lambda: [(0, 0, one), (0, 0, two), (0, 0, mine)]
        assert not AP.only_document(two)
        f = os.path.join(tmp, "c.toml")
        open(f, "w", encoding="utf-8").write('a = 1\n[mcp_servers.automatic-word]\ncommand = "p"\n')
        allow_long_calls(f), allow_long_calls(f)
        c = tomllib.load(open(f, "rb"))
        assert c["mcp_servers"]["automatic-word"]["tool_timeout_sec"] == 900
    finally:
        os.environ["LOCALAPPDATA"], ST.SETTINGS, AP.open_documents = old_env, old_file, old_docs

assert mh([(1, 1, "a"), (1, 2, "b"), (1, 3, "c"), (2, 2, "d"), (2, 3, "e"), (3, 1, "f")]) == 2
assert AP.same_text({"fp": "a", "deleted": True}, {"fp": ""}) and AP.same_text({"fp": "a"}, {"fp": "a"})

calls = []


class Rec:
    def __init__(self, path=""):
        self.__dict__["path"] = path

    def __getattr__(self, name):
        return Rec(f"{self.path}.{name}")

    def __setattr__(self, name, value):
        calls.append(f"{self.path}.{name}")

    def __call__(self, *a):
        calls.append(f"{self.path}()")
        return Rec(self.path)


ready = {AP.style_name(pr, r): 1 for r in ("body", "table_text")}
AP.apply_role(None, Rec(), "body", S.role_format(pr, "body"), pr, AP.Log(), "style", ready)
assert calls.index(".ParagraphFormat.Reset()") < calls.index(".Style"), calls
calls.clear()
AP.format_table(None, Rec(), {"t": 1, "header_rows": 0}, {"cell": pr["table"]["cell"]}, AP.Log(), pr, "style", ready)
assert ".Range.Style" in calls and ".Range.ParagraphFormat.Alignment" in calls and not [c for c in calls if "Reset" in c], calls
print("ok")
