# -*- coding: utf-8 -*-
"""Reusable helper library for building 1:1 print-scale Visio drawing-plan JSON files.

Coordinates are page inches, origin at bottom-left. All text stays editable.

Usage:
    from tukit import Plan, S, M, PALETTES, A4_BODY_WIDTH_IN
    p = Plan("fig1", w=A4_BODY_WIDTH_IN, h=4.2, palette="color")
    p.rect("box1", 0.2, 3.0, 2.0, 0.8, text="数据预处理", role="shared", rounded=True)
    p.save("outputs/visio_plans/fig1_color.json")
"""
from __future__ import annotations

import json
import os

TNR = "Times New Roman"
CN = "SimSun"
MATH = "Cambria Math"

MM_PER_INCH = 25.4
A4_BODY_WIDTH_IN = round(146.5 / MM_PER_INCH, 3)   # 5.768 in (A4, 31.75mm margins)
WIDE_BODY_WIDTH_IN = round(170.0 / MM_PER_INCH, 3)  # 6.693 in (wide figure max)


def mm_to_in(mm: float) -> float:
    return round(float(mm) / MM_PER_INCH, 3)


def cm_to_in(cm: float) -> float:
    return round(float(cm) * 10.0 / MM_PER_INCH, 3)


PALETTES = {
    "color": {
        "shared": ("#1F3864", "#DCE6F1"),   # 共享/核心主干：深蓝描边 / 浅蓝灰填充
        "privA": ("#C55A11", "#FBE5D6"),    # 分支 A / 源域 / 强调：深橙 / 浅橙
        "privB": ("#548235", "#E2EFDA"),    # 分支 B / 目标域 / 辅路：深绿 / 浅绿
        "adv": ("#C00000", "#F8D7DA"),      # 对抗 / 惩罚 / 异常：深红 / 浅红
        "neutral": ("#000000", "#FFFFFF"),  # 中性白底黑框
        "soft": ("#404040", "#F2F2F2"),     # 浅灰分区容器
        "desk": ("#8C8C8C", "#EDEDED"),     # 布局背景/障碍物
        "kept": ("#1F3864", "#1F3864"),     # 保留点位/实心标记
        "skip": ("#A6A6A6", "#FFFFFF"),     # 跳过/未布点
        "amp": ("#1F4E79", "#DCE9F5"),      # 通道 1（如幅度/支路 1）
        "amp2": ("#1F4E79", "#9DC3E6"),
        "amp3": ("#1F4E79", "#EAF2FA"),
        "pha": ("#0F7B78", "#D6F0EE"),      # 通道 2（如相位/支路 2）
        "pha2": ("#0F7B78", "#7FCBC7"),
        "pha3": ("#0F7B78", "#E6F7F5"),
        "hl": ("#C55A11", "#FDEBDC"),       # 共享权重/重点高亮框
        "fuse": ("#4A4677", "#E6E4F0"),     # 融合/输出头模块
        "fuse2": ("#4A4677", "#F1F0F7"),
        "accent_text": "#1F3864",
        "muted_text": "#595959",
    },
    "mono": {
        "shared": ("#000000", "#FFFFFF"),
        "privA": ("#000000", "#FFFFFF"),
        "privB": ("#000000", "#FFFFFF"),
        "adv": ("#000000", "#FFFFFF"),
        "neutral": ("#000000", "#FFFFFF"),
        "soft": ("#000000", "#FFFFFF"),
        "desk": ("#595959", "#FFFFFF"),
        "kept": ("#000000", "#000000"),
        "skip": ("#8C8C8C", "#FFFFFF"),
        "amp": ("#000000", "#FFFFFF"),
        "amp2": ("#000000", "#D9D9D9"),
        "amp3": ("#000000", "#FFFFFF"),
        "pha": ("#000000", "#FFFFFF"),
        "pha2": ("#000000", "#BFBFBF"),
        "pha3": ("#000000", "#FFFFFF"),
        "hl": ("#000000", "#FFFFFF"),
        "fuse": ("#000000", "#FFFFFF"),
        "fuse2": ("#000000", "#FFFFFF"),
        "accent_text": "#000000",
        "muted_text": "#000000",
    },
}


def S(t, f=CN, it=False, sub=False, sup=False, bold=False, fs=None, overline=False):
    """Build one rich-text span (Chinese default SimSun)."""
    d = {"text": t, "fontFamily": f}
    if it:
        d["italic"] = True
    if sub:
        d["subscript"] = True
    if sup:
        d["superscript"] = True
    if bold:
        d["bold"] = True
    if fs:
        d["fontSize"] = fs
    if overline:
        d["overline"] = True
    return d


def M(t, **kw):
    """Build one math/Latin rich-text span in Times New Roman."""
    kw.setdefault("f", TNR)
    return S(t, **kw)


class Plan:
    def __init__(self, name, w=A4_BODY_WIDTH_IN, h=4.0, palette="color"):
        self.name = name
        self.w = w
        self.h = h
        self.pal = PALETTES[palette]
        self.palette_name = palette
        self.shapes = []
        self.conns = []
        self.post = []
        self._ids = set()

    def col(self, role):
        return self.pal[role][0]

    def fillc(self, role):
        return self.pal[role][1]

    def _reg(self, sid):
        if sid in self._ids:
            raise ValueError(f"duplicate id: {sid}")
        self._ids.add(sid)

    def _set_text(self, s, text, rich, fs, bold, italic, font):
        if rich is not None:
            full = ""
            over = []
            rich2 = []
            for sp in rich:
                seg = sp.get("text", "")
                if sp.get("overline"):
                    over.append([len(full), len(full) + len(seg)])
                full += seg
                sp2 = {k: v for k, v in sp.items() if k != "overline"}
                if sp.get("superscript") and not sp.get("fontSize") and fs:
                    sp2["fontSize"] = round(float(fs) * 0.95, 2)
                if sp.get("subscript") and not sp.get("fontSize") and fs:
                    sp2["fontSize"] = round(float(fs) * 0.95, 2)
                rich2.append(sp2)
            s["richText"] = rich2
            s["text"] = full
            if over:
                self.post.append({"name": s["id"], "overline": over})
        elif text is not None:
            s["text"] = text
        if fs:
            s["fontSize"] = fs
        if bold:
            s["bold"] = True
        if italic:
            s["italic"] = True
        if font:
            s["fontFamily"] = font

    def rect(self, sid, x, y, w, h, text=None, rich=None, fs=8.0, lw=1.0, role="neutral",
             fill=None, line=None, bold=False, italic=False, rounded=False, dashed=False,
             intent=None, font=None, text_color=None):
        self._reg(sid)
        lc = line if line is not None else self.col(role)
        fc = fill if fill is not None else self.fillc(role)
        s = {"id": sid, "kind": "rounded-rectangle" if rounded else "rectangle",
             "x": round(x, 3), "y": round(y, 3), "width": round(w, 3), "height": round(h, 3),
             "fill": fc, "line": lc, "lineWeight": lw}
        if intent:
            s["shapeIntent"] = intent
        if text_color:
            s["fontColor"] = text_color
        self._set_text(s, text, rich, fs, bold, italic, font)
        self.shapes.append(s)
        if dashed:
            self.post.append({"name": sid, "cell": "LinePattern", "formula": "2"})
        return sid

    def txt(self, sid, x, y, w, h, text=None, rich=None, fs=8.0, bold=False, italic=False,
            font=None, intent=None, text_color=None):
        self._reg(sid)
        s = {"id": sid, "kind": "text", "x": round(x, 3), "y": round(y, 3),
             "width": round(w, 3), "height": round(h, 3)}
        if intent:
            s["shapeIntent"] = intent
        if text_color:
            s["fontColor"] = text_color
        self._set_text(s, text, rich, fs, bold, italic, font)
        self.shapes.append(s)
        return sid

    def ell(self, sid, x, y, d, text=None, rich=None, fs=8.0, lw=1.0, role="neutral",
            fill=None, line=None, bold=False, dashed=False, h=None, w=None, intent=None,
            text_color=None):
        self._reg(sid)
        lc = line if line is not None else self.col(role)
        fc = fill if fill is not None else self.fillc(role)
        ww = w if w is not None else d
        hh = h if h is not None else d
        s = {"id": sid, "kind": "ellipse", "x": round(x, 3), "y": round(y, 3),
             "width": round(ww, 3), "height": round(hh, 3), "fill": fc, "line": lc, "lineWeight": lw}
        if intent:
            s["shapeIntent"] = intent
        if text_color:
            s["fontColor"] = text_color
        self._set_text(s, text, rich, fs, bold, False, None)
        self.shapes.append(s)
        if dashed:
            self.post.append({"name": sid, "cell": "LinePattern", "formula": "2"})
        return sid

    def helper(self, sid, x, y):
        self._reg(sid)
        self.shapes.append({"id": sid, "kind": "text", "x": round(x, 3), "y": round(y, 3),
                            "width": 0.02, "height": 0.02, "shapeIntent": "route-helper"})
        return sid

    def conn(self, cid, frm, to, pts, arrow=True, dashed=False, lw=1.0, both=False,
             line="#000000", zorder=None):
        flat = []
        for a, b in pts:
            flat.extend([round(a, 3), round(b, 3)])
        c = {"id": cid, "from": frm, "to": to, "kind": "polyline", "points": flat,
             "line": line, "lineWeight": lw, "arrow": arrow, "dashed": dashed}
        if zorder:
            c["zOrder"] = zorder
        self.conns.append(c)
        if both:
            self.post.append({"name": cid, "cell": "BeginArrow", "formula": "4"})
        return cid

    def curve(self, cid, frm, to, pts, arrow=False, dashed=True, lw=1.0, line="#000000"):
        flat = []
        for a, b in pts:
            flat.extend([round(a, 3), round(b, 3)])
        self.conns.append({"id": cid, "from": frm, "to": to, "kind": "curve", "points": flat,
                           "line": line, "lineWeight": lw, "arrow": arrow, "dashed": dashed})
        return cid

    def save(self, path):
        plan = {"page": {"name": self.name, "width": self.w, "height": self.h},
                "shapes": self.shapes, "connectors": self.conns}
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(plan, f, ensure_ascii=False, indent=1)
        post_path = os.path.splitext(path)[0] + ".post.json"
        with open(post_path, "w", encoding="utf-8") as f:
            json.dump(self.post, f, ensure_ascii=False, indent=1)
        return plan, post_path
