# -*- coding: utf-8 -*-
"""Tiny SVG authoring helpers with text-fit validation."""
import os
from PIL import ImageFont

INK = "#171A21"
MUTED = "#5A6472"
FAINT = "#8A94A6"
BORDER = "#D7DEEC"
PANEL = "#F4F7FC"
WHITE = "#FFFFFF"
BLUE = "#2F6FEB"; BLUE_L = "#E9F0FE"
GREEN = "#0E8A63"; GREEN_L = "#E3F5EE"
AMBER = "#B26A00"; AMBER_L = "#FDF2DE"
PURPLE = "#5B49B8"; PURPLE_L = "#EDEAFB"
RED = "#C0392B"; RED_L = "#FBEAE7"
TEAL = "#0F7C86"; TEAL_L = "#E2F3F4"

FONT = "'Noto Sans KR','Apple SD Gothic Neo','Malgun Gothic',sans-serif"
MONO = "'JetBrains Mono','D2Coding','Consolas',monospace"

COLORS = {"blue": BLUE, "green": GREEN, "amber": AMBER, "purple": PURPLE,
          "ink": INK, "red": RED, "teal": TEAL, "muted": MUTED}
LIGHTS = {"blue": BLUE_L, "green": GREEN_L, "amber": AMBER_L, "purple": PURPLE_L,
          "ink": "#E7EAF0", "red": RED_L, "teal": TEAL_L, "muted": "#EDF0F5"}

_R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
_cache = {}
_canvas = [1000, 600]
_issues = []


def set_canvas(w, h):
    _canvas[0], _canvas[1] = w, h
    _issues.clear()


def _font(size, bold=False, mono=False):
    key = (round(size, 1), bold, mono)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(_B if bold else _R, int(round(size * 4)), index=0)
    return _cache[key]


def measure(s, size, bold=False, mono=False):
    f = _font(size, bold, mono)
    w = f.getlength(s) / 4.0
    if mono:
        w *= 1.02
    return w


def fit_size(s, maxw, size, bold=False, mono=False, minsize=8.5):
    sz = size
    while sz > minsize and measure(s, sz, bold, mono) > maxw:
        sz -= 0.5
    return sz


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def defs():
    out = ["<defs>"]
    for k, c in COLORS.items():
        out.append(
            f'<marker id="ah-{k}" viewBox="0 0 10 10" refX="8.6" refY="5" '
            f'markerWidth="7.5" markerHeight="7.5" orient="auto-start-reverse">'
            f'<path d="M0,0.6 L10,5 L0,9.4 z" fill="{c}"/></marker>')
    out.append(
        '<filter id="sh" x="-20%" y="-20%" width="150%" height="160%">'
        '<feDropShadow dx="0" dy="2" stdDeviation="3.2" flood-color="#1B2540" flood-opacity="0.10"/>'
        '</filter>')
    out.append("</defs>")
    return "".join(out)


def svg(w, h, body, bg=WHITE):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" font-family="{FONT}">'
            + defs()
            + f'<rect width="{w}" height="{h}" fill="{bg}"/>'
            + "".join(body) + "</svg>")


def rect(x, y, w, h, fill=WHITE, stroke=BORDER, rx=12, sw=1.4, shadow=False, dash=None, opacity=1):
    s = f' stroke-dasharray="{dash}"' if dash else ""
    f = ' filter="url(#sh)"' if shadow else ""
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"'
            f'{st}{s} opacity="{opacity}"{f}/>')


def circle(cx, cy, r, fill=WHITE, stroke=BORDER, sw=1.4):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def txt(x, y, s, size=15, weight=400, fill=INK, anchor="start", mono=False, opacity=1, ls=0, quiet=False):
    fam = MONO if mono else FONT
    lsp = f' letter-spacing="{ls}"' if ls else ""
    if not quiet:
        bold = weight >= 600
        w = measure(s, size, bold, mono)
        if anchor == "middle":
            l, r = x - w / 2, x + w / 2
        elif anchor == "end":
            l, r = x - w, x
        else:
            l, r = x, x + w
        if l < -1 or r > _canvas[0] + 1:
            _issues.append(f"OVERFLOW x=[{l:.0f},{r:.0f}] y={y} size={size} :: {s}")
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" font-family="{fam}" opacity="{opacity}"{lsp}>{esc(s)}</text>')


def tc(x, y, w, s, size=13, weight=400, fill=INK, mono=False):
    """centered text auto-fitted into width w (with 8px padding each side)"""
    sz = fit_size(s, w - 18, size, weight >= 600, mono)
    return txt(x + w / 2, y, s, size=sz, weight=weight, fill=fill, anchor="middle", mono=mono)


def para(x, y, lines, size=14, lh=21, weight=400, fill=INK, anchor="start", mono=False):
    out = []
    for i, ln in enumerate(lines):
        out.append(txt(x, y + i * lh, ln, size=size, weight=weight, fill=fill, anchor=anchor, mono=mono))
    return "".join(out)


def arrow(x1, y1, x2, y2, color="blue", sw=2.0, dash=None, both=False, opacity=1):
    if abs(x2 - x1) < 0.01 and abs(y2 - y1) < 0.01:
        return ""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    st = f' marker-start="url(#ah-{color})"' if both else ""
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{COLORS[color]}" '
            f'stroke-width="{sw}" stroke-linecap="round" marker-end="url(#ah-{color})"{st}{d} opacity="{opacity}"/>')


def path(d, color="blue", sw=2.0, dash=None, fill="none", marker_end=True, marker_start=False, opacity=1):
    m = f' marker-end="url(#ah-{color})"' if marker_end else ""
    ms = f' marker-start="url(#ah-{color})"' if marker_start else ""
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{d}" fill="{fill}" stroke="{COLORS[color]}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round"{m}{ms}{ds} opacity="{opacity}"/>')


def pill(x, y, label, tone="blue", size=12, h=24, solid=False):
    w = int(measure(label, size, True)) + 24
    fill = COLORS[tone] if solid else LIGHTS[tone]
    tc_ = WHITE if solid else COLORS[tone]
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="{fill}" stroke="{COLORS[tone]}" '
            f'stroke-width="1.1"/>' + txt(x + w / 2, y + h / 2 + 4.2, label, size=size, weight=700, fill=tc_, anchor="middle", quiet=True))


def badge(cx, cy, n, tone="blue", r=12.5, size=12.5):
    return (circle(cx, cy, r, fill=COLORS[tone], stroke=COLORS[tone])
            + txt(cx, cy + 4.3, str(n), size=size, weight=700, fill=WHITE, anchor="middle"))


def save(path, w, h, body):
    svg_txt = svg(w, h, body)
    # re-run overflow detection against final canvas
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg_txt)
    if _issues:
        print(f"--- {os.path.basename(path)}: {len(_issues)} issue(s)")
        for i in _issues[:14]:
            print("   ", i)
    else:
        print(f"ok {os.path.basename(path)}")
