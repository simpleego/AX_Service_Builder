# -*- coding: utf-8 -*-
"""Report text overlaps and out-of-canvas text for generated SVGs."""
import re, sys, glob, os, html
from svgkit import measure

pat = re.compile(r'<text x="([-\d.]+)" y="([-\d.]+)" font-size="([\d.]+)" font-weight="(\d+)" fill="([^"]*)" '
                 r'text-anchor="(\w+)" font-family="([^"]*)"[^>]*>(.*?)</text>', re.S)

for f in sorted(glob.glob(sys.argv[1] if len(sys.argv) > 1 else "../assets/*.svg")):
    src = open(f, encoding="utf-8").read()
    W = float(re.search(r'width="(\d+)"', src).group(1))
    items = []
    for m in pat.finditer(src):
        x, y, sz, wt, fill, anc, fam, s = m.groups()
        s = html.unescape(s)
        sz = float(sz); x = float(x); y = float(y)
        mono = "JetBrains" in fam
        w = measure(s, sz, int(wt) >= 600, mono)
        if anc == "middle": l = x - w/2
        elif anc == "end": l = x - w
        else: l = x
        items.append((l, l + w, y - sz*0.78, y + sz*0.22, s, fill))
    bad = []
    for i in range(len(items)):
        for j in range(i+1, len(items)):
            a, b2 = items[i], items[j]
            if a[0] < b2[1] - 2 and b2[0] < a[1] - 2 and a[2] < b2[3] - 3 and b2[2] < a[3] - 3:
                bad.append(f"OVERLAP y={a[2]:.0f}/{b2[2]:.0f} :: '{a[4][:34]}' <-> '{b2[4][:34]}'")
    out = [f"OUT x={a[0]:.0f}-{a[1]:.0f} :: {a[4][:40]}" for a in items if a[0] < -2 or a[1] > W + 2]
    print(f"== {os.path.basename(f)}  texts={len(items)}  overlaps={len(bad)}  out={len(out)}")
    for s in (bad + out)[:12]:
        print("   ", s)

# rect partial-overlap check
rpat = re.compile(r'<rect x="([-\d.]+)" y="([-\d.]+)" width="([-\d.]+)" height="([-\d.]+)"')
for f in sorted(glob.glob("../assets/*.svg")):
    src = open(f, encoding="utf-8").read()
    rs = []
    for m in rpat.finditer(src):
        x, y, w, h = map(float, m.groups())
        if w < 3 or h < 3: continue
        rs.append((x, y, w, h))
    bad = []
    for i in range(len(rs)):
        for j in range(i+1, len(rs)):
            ax, ay, aw, ah = rs[i]; bx, by, bw, bh = rs[j]
            ix = max(0, min(ax+aw, bx+bw) - max(ax, bx))
            iy = max(0, min(ay+ah, by+bh) - max(ay, by))
            inter = ix*iy
            if inter <= 4: continue
            if inter >= 0.9*aw*ah or inter >= 0.9*bw*bh: continue
            bad.append(f"RECT partial overlap {rs[i]} <-> {rs[j]} area={inter:.0f}")
    if bad:
        print(f"--rects {os.path.basename(f)}: {len(bad)}")
        for s in bad[:8]: print("   ", s)
