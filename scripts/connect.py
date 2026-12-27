"""把 Automatic Word（含 cn-tech-paper-workflow 论文工作流技能）接到本机各家 AI 客户端。

  python scripts/connect.py                      查看本机有哪些 AI、接没接上（不改任何文件）
  python scripts/connect.py dsh antigravity      只接到 DeepSeek Harness 与 Antigravity
  python scripts/connect.py auto                 接到本机检测到的全部 AI
  python scripts/connect.py dsh --remove         撤掉

技能用目录联接指向本仓库目录（改一处处处生效）：
  1) automatic-word          -> <repo>
  2) cn-tech-paper-workflow  -> <repo>/skills/cn-tech-paper-workflow
修改任何外部配置文件前均自动备份为 .bak-automatic-word，且保留用户原有其他 MCP 服务与注释。
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = os.path.join(ROOT, ".venv", "Scripts", "python.exe")
SERVER = os.path.join(ROOT, "autoword", "mcp_server.py")
WORKFLOW_NAME = "cn-tech-paper-workflow"
WORKFLOW_DIR = os.path.join(ROOT, "skills", WORKFLOW_NAME)
HOME = os.path.expanduser("~")
APPDATA = os.environ.get("APPDATA", "")
LOCAL = os.environ.get("LOCALAPPDATA", "")
NAME = "automatic-word"
DOUBAO = os.path.join(LOCAL, "Doubao", "User Data", "Default", ".doubao", "agent_mode", "workspace")
MARK = ".automatic-word-stub"
FORWARD = '''"""转发到 Automatic Word 本体（由 connect.py 生成，不要改）。"""
import subprocess
import sys

sys.exit(subprocess.call([{py!r}, {target!r}, *sys.argv[1:]]))
'''


def h(*p):
    return os.path.join(HOME, *p)


# skill=技能目录；mcp=(配置文件, 顶层键) | "codex" | "dsh"；has=判断装没装的路径
TARGETS = {
    "antigravity": dict(label="Antigravity（Gemini）", has=[h(".gemini", "antigravity"), h(".gemini", "antigravity-ide")],
                        skill=h(".gemini", "config", "skills"),
                        mcp=(h(".gemini", "config", "mcp_config.json"), "mcpServers")),
    "dsh": dict(label="DeepSeek Harness（Desktop / Web）", has=[h(".dsh")],
                skill=h(".dsh", "skills"), mcp="dsh"),
    "codex": dict(label="Codex（桌面版 / CLI）", has=[h(".codex")], skill=h(".agents", "skills"), mcp="codex"),
    "claude": dict(label="Claude Code（含桌面版 Code 页）", has=[h(".claude")], skill=h(".claude", "skills")),
    "workbuddy": dict(label="WorkBuddy", has=[h(".workbuddy")], skill=h(".workbuddy", "skills"),
                      mcp=(h(".workbuddy", "mcp.json"), "mcpServers")),
    "doubao": dict(label="豆包桌面版", has=[DOUBAO], skill=os.path.join(DOUBAO, ".user_skills"), stub=True),
    "gemini": dict(label="Gemini CLI", has=[h(".gemini", "settings.json")],
                   mcp=(h(".gemini", "settings.json"), "mcpServers")),
    "cursor": dict(label="Cursor", has=[h(".cursor")], mcp=(h(".cursor", "mcp.json"), "mcpServers")),
    "trae": dict(label="Trae 国内版", has=[h(".trae-cn")], skill=h(".trae-cn", "skills")),
    "kimi": dict(label="Kimi CLI", has=[h(".kimi")], skill=h(".kimi", "skills")),
    "opencode": dict(label="OpenCode", has=[h(".config", "opencode")], skill=h(".config", "opencode", "skills")),
    "claude-desktop": dict(label="Claude 桌面版聊天页（先退出 Claude 再接；只点名时才改）", manual=True,
                           has=[os.path.join(APPDATA, "Claude", "claude_desktop_config.json")],
                           mcp=(os.path.join(APPDATA, "Claude", "claude_desktop_config.json"), "mcpServers")),
}


def is_link(p):
    try:
        return os.path.islink(p) or bool(os.readlink(p))
    except (OSError, ValueError):
        return False


def codex_exe():
    c = glob.glob(os.path.join(LOCAL, "OpenAI", "Codex", "bin", "*", "codex.exe"))
    return max(c, key=os.path.getmtime) if c else shutil.which("codex")


def codex_has():
    p = h(".codex", "config.toml")
    return os.path.exists(p) and f"[mcp_servers.{NAME}]" in open(p, encoding="utf-8-sig").read()


def dsh_patch_files():
    out = []
    for prof in ("desktop", "web"):
        p = h(".dsh", "profiles", prof, "cordis.patch.yml")
        if os.path.exists(p):
            out.append(p)
    return out


def dsh_has():
    files = dsh_patch_files()
    if not files:
        return False
    return any(re.search(rf"^\s+{re.escape(NAME)}\s*:", open(p, encoding="utf-8-sig").read(), re.M) for p in files)


def backup(p):
    if os.path.exists(p) and os.path.getsize(p):
        shutil.copy2(p, p + ".bak-" + NAME)


def read_json(p):
    if not os.path.exists(p) or not os.path.getsize(p):
        return {}
    with open(p, encoding="utf-8-sig") as f:
        return json.load(f)


def skill_pairs():
    pairs = [(NAME, ROOT)]
    if os.path.isdir(WORKFLOW_DIR):
        pairs.append((WORKFLOW_NAME, WORKFLOW_DIR))
    return pairs


def state(t):
    out = {}
    if t.get("skill"):
        out["skill"] = all(os.path.exists(os.path.join(t["skill"], n, "SKILL.md")) for n, _ in skill_pairs())
    if t.get("mcp") == "codex":
        out["mcp"] = codex_has()
    elif t.get("mcp") == "dsh":
        out["mcp"] = dsh_has()
    elif t.get("mcp"):
        try:
            out["mcp"] = NAME in read_json(t["mcp"][0]).get(t["mcp"][1], {})
        except ValueError:
            out["mcp"] = "配置文件不是合法 JSON"
    return out


def _link_one(base, name, src, remove):
    d = os.path.join(base, name)
    if is_link(d):
        os.rmdir(d)
    elif os.path.exists(d):
        return f"{d} 是真实文件夹（非联接），未动"
    if remove:
        return f"{name} 已撤"
    os.makedirs(base, exist_ok=True)
    r = subprocess.run(["cmd", "/c", "mklink", "/J", d, src], capture_output=True)
    return f"{name} → {d}" if r.returncode == 0 else f"{name} 联接失败：" + r.stderr.decode("gbk", "replace").strip()


def link_skill(base, remove):
    return "，".join(_link_one(base, n, src, remove) for n, src in skill_pairs())


def stub_skill(base, remove):
    """放真实小文件夹（适配豆包等不支持目录联接的软件）。"""
    msgs = []
    d = os.path.join(base, NAME)
    if os.path.exists(d):
        if is_link(d) or not os.path.exists(os.path.join(d, MARK)):
            msgs.append(f"{d} 不是本工具建的，没动它")
        else:
            shutil.rmtree(d)
            if remove:
                msgs.append("automatic-word 技能已撤掉")
    if not remove and not os.path.exists(d):
        os.makedirs(os.path.join(d, "scripts"))
        with open(os.path.join(ROOT, "SKILL.md"), encoding="utf-8") as f:
            _, head, body = f.read().split("---\n", 2)
        note = (f"\n> 本技能的程序在 `{ROOT}`，这里的 `scripts\\agent_call.py` 会转发过去。"
                f"当前环境没有 python 命令时，用 `{PY}` 代替 `python`。\n")
        with open(os.path.join(d, "SKILL.md"), "w", encoding="utf-8", newline="\n") as f:
            f.write("---\n" + head + "---\n" + note + body)
        with open(os.path.join(d, "scripts", "agent_call.py"), "w", encoding="utf-8", newline="\n") as f:
            f.write(FORWARD.format(py=PY, target=os.path.join(ROOT, "scripts", "agent_call.py")))
        open(os.path.join(d, MARK), "w").close()
        msgs.append(f"技能 → {d}")

    wd = os.path.join(base, WORKFLOW_NAME)
    if os.path.exists(wd):
        if is_link(wd) or not os.path.exists(os.path.join(wd, MARK)):
            msgs.append(f"{wd} 不是本工具建的，没动它")
        else:
            shutil.rmtree(wd)
            if remove:
                msgs.append(f"{WORKFLOW_NAME} 技能已撤掉")
    if not remove and os.path.isdir(WORKFLOW_DIR) and not os.path.exists(wd):
        shutil.copytree(WORKFLOW_DIR, wd)
        open(os.path.join(wd, MARK), "w").close()
        msgs.append(f"工作流技能 → {wd}")
    return "，".join(msgs) or "无改动"


def allow_long_calls(path):
    """Codex 默认一次工具调用最多等 60 秒，放宽到 15 分钟。"""
    with open(path, encoding="utf-8") as f:
        s = f.read()
    head = f"[mcp_servers.{NAME}]\n"
    i = s.find(head)
    if i < 0 or "tool_timeout_sec" in s[i + len(head):].split("\n[", 1)[0]:
        return
    i += len(head)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(s[:i] + "tool_timeout_sec = 900\n" + s[i:])


def _dsh_server_yaml(indent: int, py: str, server: str, root: str) -> str:
    sp = " " * indent
    return (
        f"{sp}{NAME}:\n"
        f"{sp}  transport: stdio\n"
        f"{sp}  command: '{py}'\n"
        f"{sp}  args:\n"
        f"{sp}    - '{server}'\n"
        f"{sp}  cwd: '{root}'\n"
        f"{sp}  enabled: true\n"
        f"{sp}  startupTimeoutMs: 60000\n"
        f"{sp}  toolCallTimeoutMs: 900000\n"
    )


def patch_dsh_yaml_text(text: str, py: str, server: str, root: str, remove: bool = False) -> str:
    """无损修改 DeepSeek Harness 的 cordis.patch.yml（保留全部注释、!!js 表达式与其他 MCP 服务）。"""
    lines = text.splitlines(keepends=True)
    # 1. 先移除已有的 automatic-word 服务器块（若存在）
    out = []
    i = 0
    found_block = False
    while i < len(lines):
        m = re.match(rf"^(\s+){re.escape(NAME)}\s*:\s*$", lines[i])
        if m:
            found_block = True
            base_indent = len(m.group(1))
            i += 1
            while i < len(lines):
                ln = lines[i]
                if ln.strip() == "":
                    i += 1
                    continue
                cur_indent = len(ln) - len(ln.lstrip(" "))
                if cur_indent > base_indent:
                    i += 1
                else:
                    break
            continue
        out.append(lines[i])
        i += 1

    if remove:
        return "".join(out)

    # 2. 若文件中已有 mcp-manager 的 servers:，将 automatic-word 注入该 servers: 下
    body = "".join(out)
    out_lines = body.splitlines(keepends=True)
    in_mcp = False
    mcp_indent = 0
    for idx, ln in enumerate(out_lines):
        m_id = re.match(r"^(\s*)-\s+id:\s*mcp-manager\s*$", ln)
        if m_id:
            in_mcp = True
            mcp_indent = len(m_id.group(1))
            continue
        if in_mcp:
            if ln.strip() and not ln.lstrip().startswith("#"):
                cur_ind = len(ln) - len(ln.lstrip(" "))
                if cur_ind <= mcp_indent and ln.lstrip().startswith("- "):
                    in_mcp = False
                    continue
            m_srv = re.match(r"^(\s+)servers:\s*(\{\}\s*)?$", ln)
            if m_srv:
                srv_indent = len(m_srv.group(1))
                out_lines[idx] = " " * srv_indent + "servers:\n"
                out_lines.insert(idx + 1, _dsh_server_yaml(srv_indent + 2, py, server, root))
                return "".join(out_lines)

    # 3. 否则追加标准 id: mcp-manager patch 条目（若文件仅含 [] 则替换）
    stripped_noncomment = "\n".join(
        ln for ln in out_lines if ln.strip() and not ln.lstrip().startswith("#")
    ).strip()
    block = (
        "- id: mcp-manager\n"
        '  name: "@deepseek-ai/dsh-mcp-manager"\n'
        "  config:\n"
        "    servers:\n"
        + _dsh_server_yaml(6, py, server, root)
    )
    if stripped_noncomment in ("", "[]"):
        comments = [ln for ln in out_lines if ln.lstrip().startswith("#")]
        return "".join(comments) + block
    if body and not body.endswith("\n"):
        body += "\n"
    return body + block


def set_dsh_mcp(remove):
    files = dsh_patch_files()
    if not files:
        return "未找到 ~/.dsh/profiles/(desktop|web)/cordis.patch.yml"
    touched = []
    for p in files:
        orig = open(p, encoding="utf-8-sig").read()
        new = patch_dsh_yaml_text(orig, PY, SERVER, ROOT, remove=remove)
        if new != orig:
            backup(p)
            tmp = p + ".tmp"
            with open(tmp, "w", encoding="utf-8", newline="\n") as f:
                f.write(new)
            os.replace(tmp, p)
        touched.append(os.path.basename(os.path.dirname(p)))
    return ("MCP 已撤掉：" if remove else "MCP → ") + "/".join(touched) + " cordis.patch.yml"


def set_mcp(t, remove):
    if t["mcp"] == "codex":
        exe = codex_exe()
        if not exe:
            return "没找到 codex.exe，请在 Codex 设置里手动加 MCP：命令 " + PY + "，参数 " + SERVER
        backup(h(".codex", "config.toml"))
        if codex_has():
            subprocess.run([exe, "mcp", "remove", NAME], capture_output=True)
        if remove:
            return "MCP 已撤掉"
        r = subprocess.run([exe, "mcp", "add", NAME, "--", PY, SERVER], capture_output=True)
        allow_long_calls(h(".codex", "config.toml"))
        return "MCP 已写入 ~/.codex/config.toml" if codex_has() else "MCP 写入失败：" + r.stderr.decode("utf-8", "replace")
    if t["mcp"] == "dsh":
        return set_dsh_mcp(remove)
    p, key = t["mcp"]
    d = read_json(p)
    sv = d.setdefault(key, {})
    if remove:
        if sv.pop(NAME, None) is None:
            return "MCP 本来就没有"
    else:
        sv[NAME] = {"command": PY, "args": [SERVER]}
    backup(p)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    os.replace(tmp, p)
    return ("MCP 已撤掉：" if remove else "MCP → ") + p


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    remove = "--remove" in sys.argv
    found = {k: any(os.path.exists(x) for x in t["has"]) for k, t in TARGETS.items()}
    if not args:
        for k, t in TARGETS.items():
            s = "，".join(f"{'技能' if a == 'skill' else 'MCP'}{'已接' if b is True else '未接' if b is False else b}" for a, b in state(t).items())
            print(f"{k:15}{t['label']}：{s if found[k] else '本机没装'}")
        print("\n其他支持 MCP 的软件（Cherry Studio、Chatbox、VS Code 等），把这段加进它的 MCP 配置：")
        print(json.dumps({"mcpServers": {NAME: {"command": PY, "args": [SERVER]}}}, ensure_ascii=False, indent=2))
        return 0
    if not remove and not os.path.exists(PY):
        print("还没装依赖，先运行 install.ps1")
        return 1
    names = [k for k in TARGETS if found[k] and not TARGETS[k].get("manual")] if "auto" in args or "all" in args else args
    code = 0
    for k in names:
        t = TARGETS.get(k)
        if not t:
            print(f"不认识 {k}；可选：{', '.join(TARGETS)}")
            code = 1
            continue
        msg = []
        try:
            if t.get("skill"):
                msg.append((stub_skill if t.get("stub") else link_skill)(t["skill"], remove))
            if t.get("mcp"):
                msg.append(set_mcp(t, remove))
        except (OSError, ValueError) as e:
            msg.append(f"失败，配置未改：{e}")
            code = 1
        print(f"{t['label']}：" + "；".join(msg))
    if names:
        print("重启对应的 AI 软件（或新开一个对话）后生效。")
    return code


if __name__ == "__main__":
    sys.exit(main())
