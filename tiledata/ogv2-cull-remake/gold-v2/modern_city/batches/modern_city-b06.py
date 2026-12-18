#!/usr/bin/env python3
"""Bespoke 1-pass pixel-art generator for modern_city-b06 (10 indoor 2x2 props).

Locked palette: harness/object-gen-v2/palettes/hunter-gate.json
Craft rules:
- Zero shared box34 / framed_rect templates; each sprite has bespoke geometry & silhouette.
- Clear 3/4 top-down orthographic depth, upper-left lighting, grounded contact shadow.
- Strict hunter-gate.json palette (pv=0), binary alpha 0/255 (av=0), zero #000000.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b06_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.lstrip("#")
            r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()


def new_canvas(w: int = 32, h: int = 32) -> Image.Image:
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hspan(img: Image.Image, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, c)


def vspan(img: Image.Image, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px(img, x, y, c)


def fill(img: Image.Image, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, c)


# ---------------------------------------------------------------------------
# 1. mc-in-opus-dept-perfume-island (향수 대리석 아일랜드, 32x32)
# ---------------------------------------------------------------------------
def draw_dept_perfume_island() -> Image.Image:
    im = new_canvas(32, 32)
    ink = P["ink"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    og = P["orange"]
    ch = P["cha"]
    pk = P["pink"]
    nv = P["navy"]
    bl = P["blue"]

    # Grounded pill-shaped drop shadow (shifted down-right)
    hspan(im, 5, 28, 29, ink[0])
    hspan(im, 6, 27, 30, ink[0])
    px(im, 29, 28, ink[0])

    # Curved pill-ended boutique marble island body (y=17..28) with crisp closed dark outline
    body_spans = {
        17: (2, 29),
        18: (2, 29),
        19: (2, 29),
        20: (2, 29),
        21: (2, 29),
        22: (2, 29),
        23: (2, 29),
        24: (2, 29),
        25: (2, 29),
        26: (3, 28),
        27: (4, 27),
        28: (5, 26),
    }
    for y, (x0, x1) in body_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c = st[1]
            elif x <= 5:
                c = wh[5]
            elif x <= 11:
                c = wh[4]
            elif x <= 21:
                c = cw[4]
            elif x <= 25:
                c = cw[3]
            else:
                c = cw[2]
            px(im, x, y, c)
    # Seal step transitions along curved bottom-left/right so no bright pixel touches void
    px(im, 3, 25, st[2])
    px(im, 28, 25, st[1])
    px(im, 4, 26, cw[1])
    px(im, 27, 26, st[1])

    # Gold kickplate plinth at bottom of island (y=27..28)
    for x in range(4, 28):
        if x in (4, 27):
            px(im, x, 27, ch[1])
        elif x < 12:
            px(im, x, 27, og[5])
        elif x < 22:
            px(im, x, 27, og[4])
        else:
            px(im, x, 27, og[3])
    for x in range(5, 27):
        px(im, x, 28, ch[1] if x in (5, 26) else og[2])

    # Recessed front luxury gold-inlay panel & boutique crest (y=19..25, x=7..24)
    hspan(im, 7, 24, 19, og[3])
    hspan(im, 7, 24, 25, og[4])
    vspan(im, 7, 19, 25, og[3])
    vspan(im, 24, 19, 25, og[2])
    fill(im, 8, 20, 23, 24, wh[5])
    for vx, vy in [(10, 21), (11, 22), (19, 22), (20, 23), (21, 23)]:
        px(im, vx, vy, cw[3])
    # Gold boutique emblem crest in center of front panel
    hspan(im, 14, 17, 21, og[4])
    hspan(im, 13, 18, 22, og[5])
    px(im, 15, 22, ch[3])
    px(im, 16, 22, ch[3])
    hspan(im, 14, 17, 23, og[3])

    # Deep 3/4 oval-ended Carrara marble countertop (y=8..16, 9px deep!)
    top_spans = {
        8: (6, 25),
        9: (4, 27),
        10: (3, 28),
        11: (2, 29),
        12: (2, 29),
        13: (2, 29),
        14: (3, 28),
        15: (4, 27),
        16: (6, 25),
    }
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            if y == 8 or x == x0 or x == x1:
                px(im, x, y, st[2])
            elif y <= 11 and x < 18:
                px(im, x, y, wh[6])
            elif x < 22:
                px(im, x, y, wh[5])
            else:
                px(im, x, y, cw[4])
    px(im, 5, 9, st[2])
    px(im, 26, 9, st[2])
    px(im, 3, 10, st[2])
    px(im, 28, 10, st[2])

    # Delicate diagonal marble veining across 3/4 top
    for vx, vy in [(7, 10), (8, 11), (9, 11), (10, 12), (20, 10), (21, 11), (22, 12), (14, 13), (15, 14)]:
        px(im, vx, vy, cw[3])

    # Gleaming gold bullnose rim along front curve of marble top (y=14..17)
    px(im, 2, 13, ch[2])
    px(im, 2, 14, og[4])
    px(im, 3, 15, og[4])
    px(im, 4, 16, og[5])
    px(im, 5, 16, og[5])
    hspan(im, 6, 17, 16, og[5])
    hspan(im, 18, 25, 16, og[4])
    px(im, 26, 16, og[3])
    px(im, 27, 16, og[3])
    px(im, 28, 15, og[2])
    px(im, 29, 14, ch[2])
    # Under-rim shadow
    hspan(im, 4, 27, 17, cw[1])

    # Center-back upright oval gold vanity mirror (x=12..19, y=1..11)
    hspan(im, 14, 17, 1, ch[1])
    hspan(im, 13, 18, 2, og[5])
    px(im, 13, 2, ch[1])
    px(im, 18, 2, ch[1])
    for y in range(3, 8):
        px(im, 12, y, ch[1])
        px(im, 13, y, og[5] if y < 6 else og[4])
        px(im, 18, y, og[3])
        px(im, 19, y, ch[1])
        for x in range(14, 18):
            px(im, x, y, gl[4] if (x + y) % 3 else gl[5])
    px(im, 14, 3, wh[6])
    px(im, 15, 4, wh[6])
    px(im, 14, 4, gl[6])
    px(im, 16, 5, gl[6])
    px(im, 16, 6, gl[3])
    px(im, 17, 6, gl[2])
    px(im, 17, 7, gl[2])
    hspan(im, 13, 18, 8, og[3])
    px(im, 13, 8, ch[1])
    px(im, 18, 8, ch[1])
    vspan(im, 15, 9, 10, og[4])
    vspan(im, 16, 9, 10, ch[3])
    hspan(im, 14, 17, 11, og[5])
    px(im, 17, 11, og[3])
    hspan(im, 14, 17, 12, cw[2])

    # Perfume bottle 1: Pink crystal round flacon (left, x=5..8, y=7..12)
    px(im, 6, 7, og[5])
    px(im, 7, 7, ch[2])
    px(im, 6, 8, ch[2])
    px(im, 7, 8, og[4])
    fill(im, 5, 9, 8, 11, pk[3])
    px(im, 5, 9, pk[1])
    px(im, 8, 9, pk[1])
    px(im, 6, 9, pk[5])
    px(im, 5, 10, pk[4])
    px(im, 6, 10, wh[6])
    px(im, 8, 10, pk[1])
    px(im, 8, 11, pk[1])
    hspan(im, 5, 8, 12, pk[1])

    # Perfume bottle 2: Tall violet/indigo bottle (left-back, x=9..11, y=5..10)
    px(im, 10, 5, og[5])
    px(im, 10, 6, ch[2])
    fill(im, 9, 7, 11, 10, nv[3])
    vspan(im, 9, 7, 9, nv[5])
    px(im, 9, 7, wh[6])
    vspan(im, 11, 7, 10, nv[0])
    px(im, 10, 10, nv[1])

    # Perfume bottle 3: Golden-amber square flacon (right-back, x=20..23, y=6..11)
    hspan(im, 21, 22, 6, ink[1])
    px(im, 21, 6, og[5])
    px(im, 21, 7, og[4])
    px(im, 22, 7, ch[2])
    fill(im, 20, 8, 23, 11, og[4])
    px(im, 20, 8, og[5])
    px(im, 21, 8, wh[6])
    px(im, 21, 9, wh[5])
    px(im, 22, 9, wh[4])
    vspan(im, 23, 8, 11, og[1])
    hspan(im, 20, 23, 11, og[1])

    # Perfume bottle 4: Sky-blue crystal bottle (right-front, x=24..27, y=8..13)
    px(im, 25, 8, wh[6])
    px(im, 26, 8, st[2])
    fill(im, 24, 9, 27, 12, gl[4])
    px(im, 24, 9, gl[6])
    px(im, 25, 9, wh[6])
    px(im, 25, 10, bl[4])
    px(im, 26, 10, bl[3])
    vspan(im, 27, 9, 12, gl[1])
    hspan(im, 24, 27, 13, gl[1])

    # Porcelain & gold scent-blotter tray (시향 접시) at front-center (x=12..17, y=12..15)
    hspan(im, 12, 17, 14, og[4])
    hspan(im, 13, 16, 14, wh[5])
    hspan(im, 12, 17, 15, ch[3])
    px(im, 12, 12, wh[6])
    px(im, 13, 13, wh[6])
    px(im, 15, 12, wh[6])
    px(im, 15, 13, wh[6])
    px(im, 17, 12, wh[6])
    px(im, 16, 13, wh[5])

    return im


# ---------------------------------------------------------------------------
# 2. mc-in-opus-hospital-med-cabinet (병원 의약품 유리장, 32x32)
# ---------------------------------------------------------------------------
def draw_hospital_med_cabinet() -> Image.Image:
    im = new_canvas(32, 32)
    ink = P["ink"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    gl = P["glass"]
    gr = P["green"]
    og = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]

    # Grounded shadow & four 3px-tall steel legs with depth-offset rear legs (y=27..30)
    hspan(im, 4, 28, 30, ink[0])
    for lx in (4, 25):
        for ly in range(27, 30):
            px(im, lx, ly, st[0])
            px(im, lx + 1, ly, st[5] if ly == 27 else st[4])
            px(im, lx + 2, ly, st[1])
        hspan(im, lx, lx + 2, 30, ink[0])
    # Subtle rear legs in shadow for 3/4 depth
    vspan(im, 8, 28, 29, st[1])
    vspan(im, 23, 28, 29, st[1])

    # 3/4 Top plane (y=2..7, 6px deep clinical white steel top!)
    hspan(im, 4, 27, 2, st[1])
    for y in range(3, 7):
        px(im, 3, y, st[1])
        px(im, 28, y, st[0])
        for x in range(4, 28):
            if y == 3 and x < 19:
                px(im, x, y, wh[6])
            elif x < 18:
                px(im, x, y, wh[5])
            else:
                px(im, x, y, cw[4])
    # Blue medical chart clipboard resting on top right
    fill(im, 20, 3, 26, 5, bl[3])
    hspan(im, 20, 26, 3, bl[4])
    fill(im, 21, 4, 24, 5, wh[6])
    px(im, 25, 4, st[5])
    hspan(im, 20, 26, 6, cw[2])

    # Crisp front top bevel & eave shadow
    px(im, 3, 7, st[1])
    hspan(im, 4, 27, 7, wh[6])
    px(im, 28, 7, st[0])
    px(im, 3, 8, st[1])
    hspan(im, 4, 27, 8, cw[2])
    px(im, 28, 8, st[0])

    # Outer cabinet body frame (y=9..27, x=3..28)
    for y in range(9, 27):
        px(im, 3, y, st[1])
        px(im, 4, y, wh[5] if y < 23 else wh[4])
        px(im, 27, y, cw[2])
        px(im, 28, y, st[0])
    hspan(im, 3, 28, 27, st[0])

    # Header fascia (y=9..12) + symmetric medical crest badge (x=11..20, y=5..12)
    fill(im, 5, 9, 26, 11, wh[5])
    hspan(im, 5, 26, 12, cw[2])
    hspan(im, 12, 19, 5, st[1])
    fill(im, 11, 6, 20, 12, wh[6])
    vspan(im, 11, 6, 12, cw[1])
    vspan(im, 20, 6, 12, cw[1])
    hspan(im, 11, 20, 12, cw[1])
    # Balanced 6x6 symmetric emerald green cross (x=13..18, y=6..11, 2px arms!)
    fill(im, 15, 6, 16, 11, gr[3])
    fill(im, 13, 8, 18, 9, gr[3])
    hspan(im, 15, 16, 6, gr[5])
    px(im, 15, 7, gr[4])
    hspan(im, 13, 14, 8, gr[5])
    px(im, 15, 8, gr[4])

    # Double glass doors (y=13..22): left pane x=5..14, mullion x=15..16, right pane x=17..26
    fill(im, 5, 13, 14, 22, gl[1])
    fill(im, 17, 13, 26, 22, gl[1])
    hspan(im, 5, 14, 13, gl[0])
    hspan(im, 17, 26, 13, gl[0])
    hspan(im, 5, 14, 17, cw[3])
    hspan(im, 17, 26, 17, cw[3])
    hspan(im, 5, 14, 22, cw[3])
    hspan(im, 17, 26, 22, cw[3])

    # Upper shelf medicine bottles (y=14..16)
    fill(im, 6, 15, 7, 16, og[3])
    px(im, 6, 15, og[4])
    hspan(im, 6, 7, 14, wh[6])

    fill(im, 9, 15, 10, 16, bl[3])
    px(im, 9, 15, bl[5])
    hspan(im, 9, 10, 14, wh[5])

    px(im, 12, 14, wh[6])
    vspan(im, 12, 15, 16, tl[4])

    fill(im, 18, 14, 21, 16, wh[5])
    px(im, 19, 15, rd[3])
    px(im, 20, 15, rd[4])
    px(im, 23, 14, wh[6])
    vspan(im, 23, 15, 16, pk[4])
    px(im, 25, 14, wh[6])
    vspan(im, 25, 15, 16, og[4])

    # Lower shelf stainless surgical kit & jars (y=18..21)
    hspan(im, 6, 10, 19, st[6])
    fill(im, 6, 20, 10, 21, st[4])
    px(im, 8, 20, gr[4])

    hspan(im, 12, 13, 18, tl[4])
    fill(im, 12, 19, 13, 21, gl[5])
    px(im, 12, 20, wh[6])

    fill(im, 18, 19, 21, 21, wh[5])
    hspan(im, 18, 21, 20, tl[3])
    hspan(im, 23, 25, 18, wh[5])
    fill(im, 23, 19, 25, 21, og[2])
    px(im, 23, 19, og[4])
    px(im, 24, 20, wh[5])

    # Diagonal glass sheen
    for gx, gy in [(6, 14), (7, 13), (5, 18), (6, 17), (18, 15), (19, 14), (20, 13), (17, 19), (18, 18)]:
        px(im, gx, gy, gl[6])
    px(im, 5, 14, wh[6])
    px(im, 18, 14, wh[6])

    # Center mullion & chrome door latches
    vspan(im, 15, 13, 22, wh[4])
    vspan(im, 16, 13, 22, cw[2])
    vspan(im, 14, 17, 18, st[6])
    vspan(im, 17, 17, 18, st[5])

    # Lower twin clinical drawers (y=23..26)
    hspan(im, 5, 26, 23, cw[1])
    fill(im, 5, 24, 14, 26, cw[4])
    hspan(im, 8, 11, 25, st[2])
    vspan(im, 15, 24, 26, cw[1])
    vspan(im, 16, 24, 26, cw[2])
    fill(im, 17, 24, 26, 26, cw[3])
    hspan(im, 20, 23, 25, st[2])

    return im


# ---------------------------------------------------------------------------
# 3. mc-in-opus-koban-cell (철창 유치장, 32x32)
# ---------------------------------------------------------------------------
def draw_koban_cell() -> Image.Image:
    im = new_canvas(32, 32)
    ink = P["ink"]
    kr = P["kuro"]
    st = P["steel"]
    pv = P["pavement"]
    wd = P["wood"]
    cd = P["cedar"]
    og = P["orange"]
    rd = P["red"]
    ch = P["cha"]

    # Stepped floor anchor shadow (wider under anchor pilasters x=1..5 and x=26..30)
    hspan(im, 1, 30, 30, ink[0])

    # Cell dark interior (x=4..27, y=8..27) — wide clear bar spacing lets the 3/4 room inside read!
    fill(im, 4, 8, 27, 18, ink[0])
    for by in (11, 15):
        hspan(im, 4, 27, by, ink[1])
    # Small high barred cell vent window on back wall (x=7..11, y=9..11)
    fill(im, 7, 9, 11, 11, ink[2])
    vspan(im, 9, 9, 11, ink[0])

    # Receding 3/4 concrete cell floor inside (y=19..27)
    fill(im, 4, 19, 27, 27, kr[1])
    hspan(im, 4, 27, 19, ink[0])
    fill(im, 6, 21, 25, 26, kr[2])

    # 3/4 wooden detention bench inside right-back of cell (x=15..26, y=16..22)
    hspan(im, 15, 26, 16, wd[0])
    fill(im, 15, 17, 26, 19, cd[3])
    hspan(im, 15, 25, 17, cd[5])  # 3px deep 3/4 bench plank!
    hspan(im, 15, 26, 20, wd[2])  # plank front lip
    vspan(im, 16, 21, 23, wd[1])
    vspan(im, 25, 21, 23, wd[1])

    # 3/4 Overhead cage ceiling bars receding front-to-back (x=4..27, y=3..6)
    hspan(im, 4, 27, 3, st[1])
    fill(im, 4, 4, 27, 6, ink[0])
    for bx in (7, 12, 17, 22):
        vspan(im, bx, 4, 6, st[4])
        vspan(im, bx + 1, 4, 6, st[2])

    # Projecting heavy corner steel anchor pilasters (x=1..4 and x=27..30, y=2..29 — breaks boxy rectangle!)
    for px0, hi, mid in [(1, st[5], st[3]), (27, st[4], st[2])]:
        hspan(im, px0, px0 + 3, 2, st[0])
        hspan(im, px0 + 1, px0 + 2, 3, st[6])  # 3/4 pilaster top cap
        hspan(im, px0 + 1, px0 + 2, 4, mid)
        for y in range(3, 29):
            px(im, px0, y, st[0])
            px(im, px0 + 1, y, hi)
            px(im, px0 + 2, y, mid)
            px(im, px0 + 3, y, st[0] if y > 7 else st[1])
        for ry in (10, 18, 25):
            px(im, px0 + 1, ry, st[6])

    # Jutting sliding-door overhead track I-beam (x=2..29, y=6..8) + red occupancy status beacon on top!
    hspan(im, 4, 27, 6, st[6])
    hspan(im, 4, 27, 7, st[3])
    hspan(im, 4, 27, 8, st[0])
    # Red cell-lock indicator lamp housing mounted above header at x=14..17, y=1..5 (distinct top silhouette!)
    hspan(im, 15, 16, 1, rd[1])
    fill(im, 14, 2, 17, 3, rd[3])
    px(im, 15, 2, rd[5])
    hspan(im, 14, 17, 4, st[4])
    hspan(im, 14, 17, 5, st[2])
    # Sliding door track rollers
    fill(im, 8, 5, 9, 7, st[5])
    fill(im, 20, 5, 21, 7, st[5])

    # Horizontal steel flat cross-bar braces (y=12 and y=24)
    for hy in (12, 24):
        hspan(im, 5, 26, hy, st[4])
        hspan(im, 5, 26, hy + 1, st[1])

    # Well-spaced cylindrical vertical iron bars (x=7, 11, 16, 20, 24) so interior room reads clearly!
    for bx in (7, 11, 16, 20, 24):
        for y in range(9, 28):
            px(im, bx, y, st[5])
            px(im, bx + 1, y, st[1])

    # Central heavy steel lockbox & food/handcuff pass-through hatch (x=10..17, y=14..20)
    fill(im, 10, 14, 17, 20, st[0])
    fill(im, 11, 15, 16, 19, st[4])
    hspan(im, 11, 16, 15, st[5])
    # Recessed pass-through opening + 3/4 shelf lip
    fill(im, 13, 16, 15, 17, ink[0])
    hspan(im, 13, 16, 18, st[6])
    # Gleaming brass padlock on left of lockbox
    px(im, 11, 16, og[5])
    px(im, 12, 16, og[4])
    px(im, 11, 17, og[4])
    px(im, 12, 17, ch[3])

    # Stepped floor threshold sill & bolted pilaster bases (y=28..29)
    hspan(im, 4, 27, 28, pv[5])
    hspan(im, 4, 27, 29, pv[2])
    for bx in (7, 11, 16, 20, 24):
        px(im, bx + 1, 28, pv[2])
    # Wide bolted base plates on left & right pilasters
    fill(im, 0, 28, 4, 29, st[3])
    hspan(im, 1, 4, 28, st[5])
    px(im, 0, 28, st[0])
    px(im, 0, 29, st[0])
    fill(im, 27, 28, 31, 29, st[2])
    hspan(im, 27, 30, 28, st[4])
    px(im, 31, 28, st[0])
    px(im, 31, 29, st[0])

    return im


# ---------------------------------------------------------------------------
# 4. mc-in-opus-koban-wanted-board (수배 게시판, 32x32)
# ---------------------------------------------------------------------------
def draw_koban_wanted_board() -> Image.Image:
    im = new_canvas(32, 32)
    ink = P["ink"]
    st = P["steel"]
    wd = P["wood"]
    fw = P["floorwood"]
    ch = P["cha"]
    sl = P["soil"]
    wh = P["white"]
    cw = P["coolwhite"]
    nv = P["navy"]
    og = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    gr = P["green"]
    tl = P["tile"]
    ak = P["aka"]

    # Freestanding T-stand legs & grounded shadows (open gap in center y=25..30!)
    for lx in (3, 23):
        hspan(im, lx + 1, lx + 4, 27, st[2])
        vspan(im, lx + 2, 24, 29, st[5])
        vspan(im, lx + 3, 24, 29, st[2])
        vspan(im, lx + 1, 25, 28, st[0])
        vspan(im, lx + 4, 25, 28, st[0])
        hspan(im, lx, lx + 5, 29, st[4])
        px(im, lx, 29, st[0])
        px(im, lx + 5, 29, st[0])
        hspan(im, lx, lx + 6, 30, ink[0])

    # 3/4 Top warm oak canopy hood of bulletin board (y=2..6, 5px deep!)
    hspan(im, 3, 28, 2, wd[0])
    for y in range(3, 6):
        px(im, 2, y, wd[0])
        px(im, 29, y, wd[0])
        for x in range(3, 29):
            c = ch[6] if (y == 3 and x < 20) else (ch[5] if (x + y * 2) % 5 else fw[3])
            px(im, x, y, c)
    px(im, 2, 6, wd[0])
    hspan(im, 3, 28, 6, ch[7])
    px(im, 29, 6, wd[0])
    hspan(im, 3, 28, 7, wd[1])

    # Outer warm wooden board stiles (x=3..4 and x=27..28, y=7..23)
    for y in range(7, 23):
        px(im, 3, y, wd[0])
        px(im, 4, y, ch[5])
        px(im, 27, y, fw[2])
        px(im, 28, y, wd[0])

    # Clean police navy header fascia with gold koban emblem & crisp white stripes (y=8..9)
    fill(im, 5, 8, 26, 9, nv[2])
    hspan(im, 5, 26, 8, nv[3])
    hspan(im, 7, 12, 8, wh[5])
    hspan(im, 19, 24, 8, wh[5])
    fill(im, 15, 8, 16, 9, og[5])
    px(im, 14, 9, og[4])
    px(im, 17, 9, og[4])

    # Textured corkboard interior (y=10..22, x=5..26)
    for y in range(10, 23):
        for x in range(5, 27):
            if y == 10 or x == 5:
                c = ch[2]
            else:
                k = (x * 7 + y * 13) % 7
                c = ch[5] if k in (0, 3) else (sl[3] if k == 2 else ch[4])
            px(im, x, y, c)

    # Flyer 1 (left, large WANTED mugshot poster: x=6..12, y=11..19)
    fill(im, 7, 12, 13, 20, ch[2])
    fill(im, 6, 11, 12, 19, wh[5])
    hspan(im, 6, 12, 11, rd[3])
    px(im, 9, 11, og[5])
    fill(im, 7, 13, 11, 16, tl[5])
    px(im, 9, 13, ink[0])           # suspect head crown
    hspan(im, 8, 10, 14, ak[6])     # suspect face
    px(im, 8, 13, ink[1])
    px(im, 10, 13, ink[1])
    hspan(im, 7, 11, 15, ink[1])    # shoulders
    hspan(im, 7, 11, 16, ink[0])
    hspan(im, 7, 11, 18, rd[4])

    # Flyer 2 (center-top amber reward flyer: x=14..19, y=11..17)
    fill(im, 15, 12, 20, 18, ch[2])
    fill(im, 14, 11, 19, 17, ak[7])
    px(im, 16, 11, bl[4])
    fill(im, 15, 13, 18, 15, cw[3])
    hspan(im, 16, 17, 13, ink[0])
    hspan(im, 16, 17, 14, ak[5])
    hspan(im, 15, 18, 15, ink[1])
    hspan(im, 15, 18, 16, ch[3])

    # Flyer 3 (right wanted notice: x=21..25, y=12..20)
    fill(im, 22, 13, 26, 21, ch[2])
    fill(im, 21, 12, 25, 20, wh[6])
    hspan(im, 21, 25, 12, og[4])
    px(im, 23, 12, gr[4])
    fill(im, 22, 14, 24, 16, tl[5])
    px(im, 23, 14, ink[0])
    px(im, 23, 15, ak[6])
    hspan(im, 22, 24, 16, nv[2])
    hspan(im, 22, 24, 18, st[3])
    hspan(im, 22, 23, 19, rd[3])

    # Flyer 4 (bottom-center urgent blue memo: x=13..18, y=18..21)
    fill(im, 13, 18, 18, 21, cw[5])
    hspan(im, 14, 17, 19, st[3])
    fill(im, 16, 20, 17, 21, rd[3])
    px(im, 15, 18, rd[4])

    # Jutting 3/4 lower accessory tray ledge (y=23..24, x=2..29)
    px(im, 2, 23, wd[0])
    hspan(im, 3, 28, 23, ch[6])
    px(im, 29, 23, wd[0])
    hspan(im, 8, 10, 23, wh[6])
    px(im, 19, 23, rd[4])
    px(im, 21, 23, bl[4])
    hspan(im, 2, 29, 24, wd[1])

    return im


# ---------------------------------------------------------------------------
# 5. mc-in-opus-lab-fume-hood (흄후드, 32x32)
# ---------------------------------------------------------------------------
def draw_lab_fume_hood() -> Image.Image:
    im = new_canvas(32, 32)
    ink = P["ink"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    gl = P["glass"]
    tl = P["teal"]
    tp = P["tile"]
    og = P["orange"]
    gr = P["green"]
    pk = P["pink"]
    rd = P["red"]

    # Grounded shadow
    hspan(im, 3, 29, 30, ink[0])

    # 3/4 Upper hood enclosure roof (y=4..8, 5px deep!)
    hspan(im, 4, 27, 3, st[1])
    for y in range(4, 8):
        px(im, 3, y, st[1])
        px(im, 28, y, st[0])
        for x in range(4, 28):
            px(im, x, y, wh[5] if x < 19 else cw[4])
    fill(im, 18, 5, 22, 6, cw[2])
    px(im, 3, 8, st[1])
    hspan(im, 4, 27, 8, wh[6])
    px(im, 28, 8, st[0])

    # Cylindrical exhaust duct collar rising out of top center (x=12..19, y=0..5)
    hspan(im, 13, 18, 0, st[1])
    px(im, 12, 1, st[1])
    hspan(im, 13, 18, 1, st[5])
    px(im, 14, 1, st[6])
    px(im, 19, 1, st[1])
    for y in range(2, 5):
        px(im, 12, y, st[0])
        px(im, 13, y, st[5])
        px(im, 14, y, st[6])
        px(im, 15, y, st[4])
        px(im, 16, y, st[4])
        px(im, 17, y, st[3])
        px(im, 18, y, st[2])
        px(im, 19, y, st[0])
    hspan(im, 11, 20, 5, st[4])
    px(im, 11, 5, st[1])
    px(im, 20, 5, st[1])
    hspan(im, 12, 19, 6, st[2])

    # Hood side pillars & control fascia (y=9..18)
    for y in range(9, 19):
        px(im, 3, y, st[1])
        px(im, 4, y, wh[5])
        px(im, 27, y, cw[3])
        px(im, 28, y, st[0])
    fill(im, 5, 9, 26, 10, st[2])
    fill(im, 6, 9, 9, 10, ink[0])
    px(im, 7, 9, tl[5])
    px(im, 8, 10, tl[4])
    px(im, 12, 9, gr[4])
    px(im, 23, 9, og[4])
    px(im, 24, 9, rd[3])

    # Dark slate-blue interior fume chamber (makes glowing flasks & glass sash POP!)
    fill(im, 5, 11, 26, 17, tp[1])
    hspan(im, 5, 26, 11, gl[0])
    for sy in (13, 15):
        hspan(im, 7, 13, sy, ink[1])
        hspan(im, 18, 24, sy, ink[1])
    fill(im, 5, 18, 26, 18, kr[1])

    # Lab apparatus inside fume hood:
    # 1. Erlenmeyer conical flask with glowing cyan-emerald reagent (x=7..11, y=13..18)
    px(im, 9, 13, wh[6])
    vspan(im, 9, 14, 15, gl[6])
    hspan(im, 8, 10, 16, tl[5])
    hspan(im, 7, 11, 17, tl[4])
    px(im, 8, 17, tl[5])
    hspan(im, 7, 11, 18, tl[2])
    # 2. Round-bottom flask on retort stand + vapor tube (x=14..20, y=12..18)
    vspan(im, 14, 12, 18, st[4])
    hspan(im, 14, 16, 14, st[4])
    fill(im, 16, 14, 19, 16, og[4])
    px(im, 16, 14, og[5])
    px(im, 17, 14, wh[6])
    px(im, 18, 16, rd[3])
    hspan(im, 16, 19, 18, st[5])
    px(im, 18, 12, gl[6])
    px(im, 19, 12, gl[6])
    px(im, 20, 13, gl[5])
    px(im, 21, 14, gl[5])
    # 3. Receiving beaker with magenta reagent (x=21..24, y=15..18)
    vspan(im, 21, 15, 18, gl[6])
    vspan(im, 24, 15, 18, gl[5])
    fill(im, 22, 16, 23, 18, pk[4])
    px(im, 22, 16, pk[5])

    # Raised sliding glass sash (y=11..16): subtle cyan glass sheen + stainless sash bar at y=16
    for gx, gy in [(6, 13), (7, 12), (8, 11), (12, 14), (13, 13), (23, 13), (24, 12)]:
        px(im, gx, gy, wh[6] if (gx + gy) % 2 else gl[6])
    hspan(im, 5, 26, 16, st[5])
    for cx in (6, 9, 22, 25):
        px(im, cx, 16, og[4])

    # Protruding dark epoxy worktop overhang (x=2..29, y=19..21 — 1px wider on both sides!)
    px(im, 2, 19, kr[0])
    px(im, 29, 19, kr[0])
    hspan(im, 3, 28, 19, kr[3])
    px(im, 2, 20, kr[0])
    hspan(im, 3, 28, 20, kr[5])
    px(im, 29, 20, kr[0])
    hspan(im, 2, 29, 21, kr[0])

    # Lower acid-storage base cabinet (x=3..28, y=22..29)
    for y in range(22, 29):
        px(im, 3, y, st[0])
        px(im, 28, y, st[0])
    fill(im, 4, 22, 15, 28, tp[6])
    fill(im, 16, 22, 27, 28, tp[5])
    vspan(im, 15, 22, 28, tp[3])
    vspan(im, 14, 24, 26, st[6])
    vspan(im, 17, 24, 26, st[6])
    # Hazard diamond placard on left door
    px(im, 9, 24, og[5])
    hspan(im, 8, 10, 25, og[4])
    px(im, 9, 25, ink[0])
    px(im, 9, 26, og[3])
    # Vent louvers on right door
    for ly in (24, 26):
        hspan(im, 20, 24, ly, tp[3])
    hspan(im, 4, 27, 29, kr[1])

    return im


# ---------------------------------------------------------------------------
# 6. mc-in-opus-lab-reagent-shelf (시약 선반, 32x32)
# ---------------------------------------------------------------------------
def draw_lab_reagent_shelf() -> Image.Image:
    im = new_canvas(32, 32)
    ink = P["ink"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    gl = P["glass"]
    ch = P["cha"]
    og = P["orange"]
    bl = P["blue"]
    tl = P["teal"]
    gr = P["green"]
    rd = P["red"]
    pk = P["pink"]
    nv = P["navy"]

    # Grounded shadow & 4 steel rack feet (open gap beneath bottom shelf!)
    hspan(im, 3, 29, 30, ink[0])
    for lx in (3, 27):
        vspan(im, lx, 27, 29, st[0])
        vspan(im, lx + 1, 27, 29, st[4])
    px(im, 6, 28, st[1])
    px(im, 25, 28, st[1])

    # Vertical stainless rack corner posts (x=3..4 and x=27..28, y=3..28)
    for y in range(3, 28):
        px(im, 3, y, st[0])
        px(im, 4, y, st[5])
        px(im, 27, y, st[3])
        px(im, 28, y, st[0])

    # Top tier: continuous 5px deep 3/4 stainless shelf deck (y=3..7) + front lip
    hspan(im, 4, 27, 3, st[1])
    fill(im, 5, 4, 26, 6, cw[4])
    hspan(im, 5, 19, 4, wh[5])
    hspan(im, 4, 27, 7, st[6])
    hspan(im, 4, 27, 8, st[2])

    # Chemical containers sitting ON the 3/4 top deck (with visible shelf deck margin around them!)
    # 1. White HDPE solvent jug (x=6..9, y=1..5)
    hspan(im, 7, 8, 1, bl[3])
    fill(im, 6, 2, 9, 5, wh[5])
    vspan(im, 6, 2, 5, cw[1])
    px(im, 7, 2, wh[6])
    fill(im, 7, 3, 8, 4, rd[3])
    # 2. Blue test-tube rack with colorful vials (x=12..17, y=2..5)
    for vx, vc in [(13, tl[5]), (15, og[5]), (16, pk[4])]:
        px(im, vx, 2, wh[6])
        px(im, vx, 3, vc)
    fill(im, 12, 4, 17, 5, bl[3])
    # 3. Dark amber reagent bottle pair (x=20..24, y=1..5)
    hspan(im, 20, 21, 1, rd[3])
    fill(im, 20, 2, 22, 5, ch[3])
    vspan(im, 20, 2, 5, ch[5])
    px(im, 21, 4, wh[5])
    px(im, 24, 2, wh[6])
    fill(im, 23, 3, 24, 5, ch[2])

    # Middle shelf recess & 3/4 shelf floor (y=9..17)
    fill(im, 5, 9, 26, 15, ink[1])
    hspan(im, 5, 26, 9, ink[0])
    hspan(im, 5, 26, 16, cw[4])
    hspan(im, 4, 27, 17, st[2])

    # 5 crisp separated reagent bottles on middle shelf (y=10..15)
    px(im, 7, 10, wh[6])
    fill(im, 6, 11, 8, 15, tl[4])
    vspan(im, 6, 11, 15, gl[6])
    vspan(im, 8, 11, 15, tl[2])
    px(im, 7, 13, wh[5])

    px(im, 11, 10, rd[4])
    fill(im, 10, 11, 12, 15, ch[3])
    vspan(im, 10, 11, 15, ch[5])
    fill(im, 10, 13, 11, 14, wh[5])

    hspan(im, 14, 15, 11, wh[5])
    fill(im, 14, 12, 16, 15, bl[3])
    vspan(im, 14, 12, 15, bl[5])
    px(im, 15, 13, wh[5])

    px(im, 19, 10, wh[6])
    fill(im, 18, 11, 20, 15, gr[3])
    vspan(im, 18, 11, 15, gr[5])
    px(im, 19, 13, wh[5])

    hspan(im, 23, 24, 10, gl[6])
    vspan(im, 23, 11, 12, gl[5])
    fill(im, 22, 13, 25, 15, pk[3])
    px(im, 22, 13, pk[5])
    px(im, 25, 14, pk[1])

    hspan(im, 5, 26, 14, st[5])

    # Bottom shelf recess & 3/4 shelf floor (y=18..27)
    fill(im, 5, 18, 26, 25, ink[1])
    hspan(im, 5, 26, 18, ink[0])
    hspan(im, 5, 26, 26, cw[3])
    hspan(im, 4, 27, 27, st[2])

    # Heavier reagent carboys & bottles on bottom shelf (y=19..25)
    hspan(im, 7, 9, 19, bl[4])
    fill(im, 6, 20, 10, 25, wh[5])
    vspan(im, 10, 20, 25, cw[2])
    px(im, 8, 22, og[5])
    hspan(im, 7, 9, 23, og[4])

    hspan(im, 13, 14, 19, wh[5])
    fill(im, 12, 20, 15, 25, ch[2])
    vspan(im, 12, 20, 25, ch[4])
    fill(im, 13, 22, 14, 23, og[5])

    hspan(im, 18, 19, 20, gl[6])
    fill(im, 17, 21, 20, 25, og[4])
    vspan(im, 17, 21, 25, og[5])
    vspan(im, 20, 21, 25, og[2])

    hspan(im, 23, 24, 19, wh[6])
    fill(im, 22, 20, 25, 25, nv[3])
    vspan(im, 22, 20, 25, nv[5])
    fill(im, 23, 22, 24, 23, wh[5])

    hspan(im, 5, 26, 24, st[5])

    return im


# ---------------------------------------------------------------------------
# 7. mc-in-opus-library-carrel (스터디 램프 열람석, 32x32)
# ---------------------------------------------------------------------------
def draw_library_carrel() -> Image.Image:
    im = new_canvas(32, 32)
    ink = P["ink"]
    wd = P["wood"]
    fw = P["floorwood"]
    ch = P["cha"]
    wh = P["white"]
    cw = P["coolwhite"]
    gr = P["green"]
    og = P["orange"]
    rd = P["red"]
    nv = P["navy"]
    tl = P["teal"]
    bk = P["brick"]

    # Grounded shadow under side panels & stool
    hspan(im, 3, 7, 30, ink[0])
    hspan(im, 25, 29, 30, ink[0])
    hspan(im, 11, 21, 30, ink[0])

    # Dark recessed knee-well under desk (x=6..25, y=21..25)
    fill(im, 6, 21, 25, 25, wd[0])

    # Upper hutch 3/4 oak top (x=5..26, y=2..6 — narrower by 2px each side so wings flare out clearly!)
    hspan(im, 5, 26, 2, wd[0])
    for y in range(3, 6):
        px(im, 4, y, wd[0])
        px(im, 27, y, wd[0])
        for x in range(5, 27):
            c = ch[6] if (y == 3 and x < 18) else (ch[5] if (x + y) % 4 else fw[3])
            px(im, x, y, c)
    px(im, 4, 6, wd[0])
    hspan(im, 5, 26, 6, ch[7])
    px(im, 27, 6, wd[0])

    # Upper hutch cubby shelf (x=4..27, y=7..12)
    for y in range(7, 13):
        px(im, 4, y, wd[0])
        px(im, 5, y, ch[5])
        px(im, 26, y, fw[2])
        px(im, 27, y, wd[0])
    fill(im, 6, 7, 25, 12, wd[1])
    hspan(im, 6, 25, 12, fw[2])

    # Reference books standing on upper left of cubby (x=6..13, y=8..11)
    vspan(im, 6, 8, 11, rd[3])
    vspan(im, 7, 8, 11, rd[4])
    px(im, 7, 9, wh[5])
    vspan(im, 8, 8, 11, nv[3])
    vspan(im, 9, 8, 11, nv[4])
    vspan(im, 10, 9, 11, ch[6])
    vspan(im, 11, 8, 11, tl[3])
    vspan(im, 12, 8, 11, tl[4])
    vspan(im, 13, 10, 11, og[4])

    # Flared side privacy wings stepping outward to x=2..29 at desk height (y=10..29)
    px(im, 3, 10, wd[0])
    px(im, 4, 10, ch[6])
    px(im, 27, 10, ch[5])
    px(im, 28, 10, wd[0])
    for y in range(11, 30):
        px(im, 2, y, wd[0])
        px(im, 3, y, ch[6] if y == 11 else (ch[5] if y < 20 else fw[3]))
        px(im, 4, y, ch[6] if y < 20 else fw[2])
        px(im, 5, y, wd[1] if y >= 21 else fw[3])

        px(im, 26, y, wd[1] if y >= 21 else fw[2])
        px(im, 27, y, ch[5] if y == 11 else (fw[3] if y < 20 else wd[2]))
        px(im, 28, y, fw[2] if y < 20 else wd[1])
        px(im, 29, y, wd[0])

    # Deep 7px 3/4 study desktop (y=13..19, x=5..26) with warm pool of banker's-lamp light
    for y in range(13, 19):
        for x in range(5, 27):
            dist = abs(x - 20) + abs(y - 14) * 2
            if dist <= 5:
                c = ch[7]
            elif dist <= 9:
                c = ch[6]
            else:
                c = fw[3] if (x + y) % 5 else fw[4]
            px(im, x, y, c)
    hspan(im, 4, 27, 19, ch[7])
    hspan(im, 4, 27, 20, fw[2])
    hspan(im, 6, 25, 21, wd[0])

    # Iconic emerald-green glass banker's lamp on right of desk (x=18..24, y=8..15)
    hspan(im, 19, 23, 8, gr[0])
    hspan(im, 18, 24, 9, gr[4])
    px(im, 18, 9, gr[0])
    px(im, 19, 9, gr[5])
    px(im, 20, 9, wh[6])
    px(im, 24, 9, gr[0])
    hspan(im, 18, 24, 10, gr[3])
    px(im, 18, 10, gr[0])
    px(im, 19, 10, gr[4])
    px(im, 24, 10, gr[0])
    hspan(im, 19, 23, 11, og[5])
    vspan(im, 22, 12, 14, og[4])
    vspan(im, 23, 12, 14, ch[4])
    hspan(im, 21, 24, 15, og[5])
    px(im, 24, 15, ch[3])

    # Open hardcover study textbook on left-center of desktop (x=6..15, y=14..18)
    fill(im, 6, 14, 15, 18, nv[2])  # dark navy hardcover border pops against warm wood!
    fill(im, 7, 14, 10, 17, wh[6])
    fill(im, 11, 14, 14, 17, wh[5])
    vspan(im, 10, 14, 17, cw[2])
    px(im, 8, 15, cw[1])
    px(im, 9, 15, cw[1])
    px(im, 8, 16, cw[1])
    px(im, 12, 15, cw[1])
    px(im, 13, 15, cw[1])
    px(im, 12, 16, cw[1])
    vspan(im, 10, 18, 19, rd[3])

    # Tucked-in 3/4 padded study stool below desk (x=11..20, y=22..30)
    hspan(im, 12, 19, 22, bk[1])
    fill(im, 11, 23, 20, 25, bk[4])
    hspan(im, 12, 18, 23, bk[5])
    vspan(im, 11, 23, 25, bk[1])
    vspan(im, 20, 23, 25, bk[1])
    hspan(im, 11, 20, 26, ch[4])
    vspan(im, 12, 27, 29, ch[5])
    vspan(im, 13, 27, 29, fw[1])
    vspan(im, 18, 27, 29, ch[4])
    vspan(im, 19, 27, 29, fw[1])
    vspan(im, 14, 27, 28, wd[1])
    vspan(im, 17, 27, 28, wd[1])

    return im


# ---------------------------------------------------------------------------
# 8. mc-in-opus-manga-shelf (만화 서가, 32x32)
# ---------------------------------------------------------------------------
def draw_manga_shelf() -> Image.Image:
    im = new_canvas(32, 32)
    ink = P["ink"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    og = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    gr = P["green"]
    pk = P["pink"]
    ch = P["cha"]
    bk = P["brick"]

    # Grounded shadow & recessed base plinth (y=29..30)
    hspan(im, 4, 28, 30, ink[0])
    fill(im, 4, 29, 27, 29, cw[2])
    px(im, 4, 29, st[1])
    px(im, 27, 29, st[1])

    # 6px deep 3/4 white bookcase top (y=3..8, x=3..28)
    hspan(im, 4, 27, 3, st[1])
    for y in range(4, 8):
        px(im, 3, y, st[1])
        px(im, 28, y, st[1])
        for x in range(4, 28):
            px(im, x, y, wh[6] if (y <= 5 and x < 19) else (wh[5] if x < 22 else cw[4]))
    px(im, 3, 8, st[1])
    hspan(im, 4, 27, 8, wh[6])
    px(im, 28, 8, st[1])

    # Top-breaking bookstore POP standee sign ("신간/NEW") on left-top (x=5..11, y=1..5)
    fill(im, 5, 1, 11, 5, ink[0])
    hspan(im, 6, 10, 2, rd[4])
    fill(im, 6, 3, 10, 4, og[5])
    px(im, 7, 3, rd[3])
    px(im, 9, 3, ink[0])
    hspan(im, 6, 10, 6, cw[2])

    # Horizontal stack of 2 flat manga volumes on right-top (x=19..25, y=2..6)
    hspan(im, 19, 25, 2, nv[1])
    fill(im, 19, 3, 25, 4, bl[4])
    px(im, 20, 3, wh[6])
    px(im, 22, 3, og[5])
    hspan(im, 19, 25, 5, wh[6])
    hspan(im, 19, 25, 6, rd[3])
    px(im, 18, 3, nv[1])
    px(im, 26, 4, nv[1])

    # White side panels & crisp shelf dividers (y=9..28)
    for y in range(9, 29):
        px(im, 3, y, st[1])
        px(im, 4, y, wh[5])
        px(im, 27, y, cw[3])
        px(im, 28, y, st[1])
    hspan(im, 4, 27, 28, wh[5])

    for y0, y1 in [(9, 14), (16, 21), (23, 27)]:
        fill(im, 5, y0, 26, y1, ink[0])
    hspan(im, 5, 26, 15, wh[6])
    hspan(im, 5, 26, 22, wh[6])

    # Tier 1 (y=10..14): Clean series blocks with volume-number dots
    t1_spines = [
        (5, 10, rd[3], wh[6]), (6, 10, rd[4], wh[6]), (7, 10, rd[3], wh[6]), (8, 10, rd[4], wh[6]),
        (9, 11, ink[1], ink[1]),  # tiny series gap
        (10, 10, bl[4], og[5]), (11, 10, bl[3], og[5]), (12, 10, bl[4], og[5]), (13, 10, bl[3], og[5]),
        (14, 10, og[5], ink[0]), (15, 10, og[4], ink[0]), (16, 10, og[5], ink[0]),
        (17, 11, pk[4], wh[6]), (18, 11, pk[3], wh[6]), (19, 11, pk[4], wh[6]),
        (20, 10, tl[4], wh[6]), (21, 10, tl[3], wh[6]), (22, 10, tl[4], wh[6]),
    ]
    for sx, sy0, body_c, num_c in t1_spines:
        vspan(im, sx, sy0, 14, body_c)
        if body_c != ink[1]:
            px(im, sx, 13, num_c)
    # Leaning green manga volume at right end of Tier 1
    px(im, 24, 10, gr[4])
    px(im, 24, 11, gr[4])
    px(im, 25, 12, gr[3])
    px(im, 25, 13, gr[4])
    px(im, 26, 14, gr[3])

    # Tier 2 (y=17..21): Series runs flanking a face-out featured manga cover!
    t2_left = [
        (5, 17, tl[4], wh[6]), (6, 17, tl[3], wh[6]), (7, 17, tl[4], wh[6]),
        (8, 17, wh[6], rd[3]), (9, 17, wh[5], rd[3]), (10, 17, wh[6], rd[3]),
        (11, 18, nv[4], wh[5]), (12, 18, nv[3], wh[5]), (13, 18, nv[4], wh[5]),
    ]
    for sx, sy0, body_c, num_c in t2_left:
        vspan(im, sx, sy0, 21, body_c)
        px(im, sx, 20, num_c)

    # Face-out featured manga cover on display easel (x=15..18, y=17..21)
    fill(im, 15, 17, 18, 21, wh[6])
    hspan(im, 15, 18, 17, rd[4])
    px(im, 16, 19, bl[4])
    px(im, 17, 19, og[5])
    px(im, 16, 20, ink[1])
    px(im, 17, 20, pk[4])

    t2_right = [
        (20, 17, gr[4], wh[6]), (21, 17, gr[3], wh[6]), (22, 17, gr[4], wh[6]),
        (23, 17, og[4], wh[6]), (24, 17, og[3], wh[6]),
        (25, 18, pk[4], wh[6]), (26, 18, pk[3], wh[6]),
    ]
    for sx, sy0, body_c, num_c in t2_right:
        vspan(im, sx, sy0, 21, body_c)
        px(im, sx, 20, num_c)

    # Tier 3 (y=24..27): 2px deluxe omnibus editions
    omnibus = [
        (5, nv[3], nv[4], og[5]),
        (7, bk[3], bk[4], wh[6]),
        (9, ch[4], ch[5], wh[5]),
        (11, rd[2], rd[3], og[5]),
        (13, wh[4], wh[5], bl[3]),
        (15, wh[5], wh[6], rd[3]),
        (17, tl[2], tl[3], wh[6]),
        (19, bl[2], bl[3], wh[6]),
        (21, og[3], og[4], ink[0]),
        (23, pk[2], pk[3], wh[6]),
        (25, gr[2], gr[3], og[5]),
    ]
    for sx, c1, c2, band in omnibus:
        vspan(im, sx, 24, 27, c1)
        vspan(im, sx + 1, 24, 27, c2)
        px(im, sx, 25, band)
        px(im, sx + 1, 25, band)

    return im


# ---------------------------------------------------------------------------
# 9. mc-in-opus-mart-bakery-counter (베이커리·시식 유리 진열대, 32x32)
# ---------------------------------------------------------------------------
def draw_mart_bakery_counter() -> Image.Image:
    im = new_canvas(32, 32)
    ink = P["ink"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    gl = P["glass"]
    ch = P["cha"]
    ak = P["aka"]
    wd = P["wood"]
    og = P["orange"]
    rd = P["red"]
    pk = P["pink"]

    # Grounded shadow & recessed dark kickboard (y=29..30)
    hspan(im, 3, 29, 30, ink[0])
    fill(im, 3, 29, 28, 29, kr[1])

    # 5px deep 3/4 top glass & brushed-steel serving deck (x=3..28, y=4..8)
    hspan(im, 4, 27, 4, st[1])
    for y in range(5, 8):
        px(im, 3, y, st[1])
        px(im, 28, y, st[1])
        for x in range(4, 28):
            px(im, x, y, gl[6] if (x + y) % 5 == 0 else cw[5])
    px(im, 3, 8, st[1])
    hspan(im, 4, 27, 8, st[6])
    px(im, 28, 8, st[1])

    # Wicker baguette basket on top-left (x=5..11, y=1..6 — two golden baguettes poking diagonally!)
    px(im, 6, 1, og[5])
    px(im, 7, 2, og[4])
    px(im, 6, 2, og[5])
    px(im, 8, 3, og[4])
    px(im, 9, 2, og[5])
    px(im, 10, 3, og[4])
    hspan(im, 5, 11, 4, ch[6])  # wicker rim
    fill(im, 6, 5, 10, 6, ch[4])
    px(im, 7, 5, ch[5])
    px(im, 9, 5, ch[5])
    px(im, 5, 5, ch[2])
    px(im, 11, 5, ch[2])

    # Clear glass tasting cloche dome & wooden sample board on top-right (x=18..26, y=1..6)
    px(im, 22, 1, wh[6])
    hspan(im, 20, 24, 2, gl[6])
    px(im, 19, 3, wh[6])
    hspan(im, 20, 24, 3, gl[5])
    px(im, 25, 3, gl[4])
    px(im, 19, 4, wh[6])
    px(im, 25, 4, gl[4])
    px(im, 20, 4, og[5])
    px(im, 21, 4, og[4])
    px(im, 23, 4, og[5])
    hspan(im, 20, 24, 5, og[3])
    px(im, 22, 5, og[5])
    hspan(im, 18, 26, 6, ch[5])
    px(im, 18, 6, ch[2])
    px(im, 26, 6, ch[2])

    # Sloped-front patisserie glass showcase (y=9..21, widens from x=3..28 to x=2..29 at y=13)
    for y in range(9, 22):
        x0 = 3 if y < 13 else 2
        x1 = 28 if y < 13 else 29
        px(im, x0, y, st[0])
        px(im, x0 + 1, y, st[4])
        px(im, x1 - 1, y, st[2])
        px(im, x1, y, st[0])
        for x in range(x0 + 2, x1 - 1):
            px(im, x, y, wd[1] if y not in (10, 16) else ch[2])

    # Warm golden under-shelf LED strips (y=9 and y=15)
    hspan(im, 5, 26, 9, og[5])
    hspan(im, 4, 27, 15, og[5])

    # Upper pastry shelf (y=10..14): 3 golden crescent croissants & melon-pan buns
    hspan(im, 5, 26, 14, st[4])
    for cx in (5, 11, 17):
        hspan(im, cx, cx + 4, 13, kr[1])
        hspan(im, cx + 1, cx + 3, 11, og[5])
        px(im, cx, 12, og[3])
        px(im, cx + 1, 12, og[4])
        px(im, cx + 2, 12, og[5])
        px(im, cx + 3, 12, og[4])
        px(im, cx + 4, 12, og[2])
    fill(im, 23, 11, 26, 13, ch[6])
    px(im, 23, 11, ch[7])
    px(im, 25, 11, ch[7])
    px(im, 24, 12, ch[4])
    for tx in (7, 13, 19, 24):
        px(im, tx, 14, wh[6])

    # Lower cake shelf (y=16..20): White strawberry shortcakes & dark chocolate tarts
    hspan(im, 4, 27, 20, st[4])
    fill(im, 5, 17, 10, 19, wh[6])
    hspan(im, 5, 10, 18, ak[6])
    hspan(im, 5, 10, 19, wh[5])
    px(im, 6, 16, rd[4])
    px(im, 8, 16, rd[3])
    px(im, 9, 16, rd[4])

    fill(im, 12, 17, 16, 19, wh[6])
    hspan(im, 12, 16, 18, pk[4])
    px(im, 13, 16, rd[4])
    px(im, 15, 16, rd[3])

    fill(im, 18, 17, 22, 19, wd[1])
    hspan(im, 18, 22, 17, ch[3])
    px(im, 19, 16, og[5])
    px(im, 21, 16, rd[4])

    fill(im, 24, 17, 27, 19, ch[4])
    hspan(im, 24, 27, 17, og[4])
    px(im, 25, 16, pk[4])
    for tx in (7, 14, 20, 25):
        px(im, tx, 20, wh[6])

    # Subtle diagonal glass sheen
    for gx, gy in [(6, 11), (7, 10), (5, 17), (6, 16), (22, 15), (23, 14)]:
        px(im, gx, gy, gl[6])

    # Stainless waist trim (y=21) & warm vertical wood-slat base (y=22..28, x=2..29)
    px(im, 2, 21, st[0])
    hspan(im, 3, 28, 21, st[5])
    px(im, 29, 21, st[0])
    for y in range(22, 29):
        px(im, 2, y, wd[0])
        px(im, 29, y, wd[0])
        for x in range(3, 29):
            if x % 3 == 0:
                c = ch[3] if x < 22 else ch[2]
            elif x < 18:
                c = ch[6] if y == 22 else ch[5]
            else:
                c = ch[4]
            px(im, x, y, c)

    return im


# ---------------------------------------------------------------------------
# 10. mc-in-opus-mart-checkout-lane (마트 계산대, 32x32)
# ---------------------------------------------------------------------------
def draw_mart_checkout_lane() -> Image.Image:
    im = new_canvas(32, 32)
    ink = P["ink"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    gl = P["glass"]
    og = P["orange"]
    ch = P["cha"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    gr = P["green"]
    tl = P["teal"]

    # Grounded shadow & dark rubber kickboard (y=28..30)
    hspan(im, 3, 30, 30, ink[0])
    fill(im, 2, 28, 29, 29, kr[1])
    px(im, 2, 28, kr[0])
    px(im, 29, 28, kr[0])

    # Deep 8px 3/4 checkout countertop (y=11..18, x=1..30)
    hspan(im, 2, 29, 11, st[1])
    for y in range(12, 18):
        px(im, 1, y, st[0])
        px(im, 2, y, st[5])
        px(im, 29, y, st[3])
        px(im, 30, y, st[0])
    # Black rubber conveyor belt on left (x=3..16, y=12..17)
    for y in range(12, 18):
        for x in range(3, 17):
            c = kr[2] if (x in (3, 10) or y == 12) else kr[1]
            px(im, x, y, c)
    # Brushed stainless scanner & bagging deck on right (x=17..28, y=12..17)
    for y in range(12, 18):
        for x in range(17, 29):
            px(im, x, y, st[5] if (x + y) % 4 else st[6])
    vspan(im, 17, 12, 17, st[2])
    # Embedded flatbed barcode scanner glass window with red laser glint (x=18..20, y=15..16)
    fill(im, 18, 15, 20, 16, gl[4])
    px(im, 19, 15, rd[4])
    px(im, 1, 18, st[0])
    hspan(im, 2, 29, 18, st[6])
    px(im, 30, 18, st[0])

    # Yellow Lane "3" Lightbox Sign on chrome pole (x=3..11, y=0..11)
    vspan(im, 7, 8, 11, st[5])
    vspan(im, 8, 8, 11, st[1])
    hspan(im, 4, 10, 0, ch[1])
    for y in range(1, 8):
        px(im, 3, y, ch[1])
        px(im, 11, y, ch[1])
    hspan(im, 4, 10, 8, ch[1])
    hspan(im, 4, 10, 1, og[5])
    fill(im, 4, 2, 10, 7, og[5])
    vspan(im, 10, 2, 7, og[4])
    hspan(im, 4, 10, 7, og[4])
    # Bold dark numeral "3"
    hspan(im, 6, 8, 2, ink[0])
    px(im, 8, 3, ink[0])
    hspan(im, 7, 8, 4, ink[0])
    px(im, 8, 5, ink[0])
    hspan(im, 6, 8, 6, ink[0])

    # Groceries on the black conveyor belt:
    # 1. Crisp gable-top blue & white milk carton (x=4..8, y=9..16)
    hspan(im, 5, 7, 9, nv[1])
    px(im, 6, 10, wh[6])
    px(im, 5, 10, bl[4])
    px(im, 7, 10, bl[3])
    fill(im, 5, 11, 7, 15, wh[6])
    vspan(im, 4, 11, 15, cw[1])
    vspan(im, 8, 11, 15, nv[1])
    hspan(im, 5, 7, 11, bl[4])
    hspan(im, 5, 7, 13, bl[4])
    hspan(im, 5, 8, 16, kr[0])
    # 2. Two shiny red apples (x=10..12, y=12..15 and x=13..15, y=13..16)
    fill(im, 10, 13, 12, 15, rd[3])
    px(im, 10, 13, rd[5])
    px(im, 12, 15, rd[1])
    px(im, 11, 12, gr[4])

    fill(im, 13, 14, 15, 16, rd[3])
    px(im, 13, 14, rd[5])
    px(im, 15, 16, rd[1])
    px(im, 14, 13, gr[4])

    # Yellow checkout divider stick (x=16, y=13..16)
    vspan(im, 16, 13, 16, og[5])

    # POS touchscreen monitor, cash register & angled card terminal (x=18..28, y=4..14)
    fill(im, 19, 11, 24, 14, st[3])
    hspan(im, 19, 24, 11, st[5])
    hspan(im, 20, 23, 13, kr[1])
    px(im, 21, 13, og[4])
    # POS monitor with crisp dark outer bezel (x=18..24, y=4..10)
    hspan(im, 19, 23, 4, st[0])
    hspan(im, 19, 23, 5, st[4])
    fill(im, 18, 6, 24, 9, kr[0])
    fill(im, 19, 6, 23, 8, wh[6])
    hspan(im, 19, 23, 6, bl[4])
    px(im, 22, 8, gr[4])
    px(im, 23, 8, gr[3])
    fill(im, 20, 10, 22, 10, st[2])

    # Customer card reader / PIN terminal on right (x=25..28, y=9..14)
    fill(im, 25, 9, 28, 14, kr[0])
    hspan(im, 25, 28, 9, st[3])
    fill(im, 26, 10, 27, 11, tl[5])
    px(im, 26, 12, gr[4])
    px(im, 27, 12, rd[4])
    px(im, 26, 13, wh[5])
    px(im, 27, 13, wh[4])

    # Crisp white checkout front body with bold red horizontal stripe (y=19..27, x=2..29)
    for y in range(19, 28):
        px(im, 2, y, st[0])
        px(im, 3, y, st[5])
        px(im, 28, y, st[3])
        px(im, 29, y, st[0])
        for x in range(4, 28):
            if y == 19:
                c = cw[2]
            elif 22 <= y <= 24:
                c = rd[4] if (y == 22 and x < 20) else (rd[3] if x < 22 else rd[2])
            elif y in (21, 25):
                c = wh[6] if x < 20 else wh[5]
            else:
                c = wh[5] if x < 20 else cw[4]
            px(im, x, y, c)
    vspan(im, 18, 20, 27, cw[2])
    px(im, 18, 23, rd[1])

    return im


BUILDERS = [
    ("mc-in-opus-dept-perfume-island", draw_dept_perfume_island),
    ("mc-in-opus-hospital-med-cabinet", draw_hospital_med_cabinet),
    ("mc-in-opus-koban-cell", draw_koban_cell),
    ("mc-in-opus-koban-wanted-board", draw_koban_wanted_board),
    ("mc-in-opus-lab-fume-hood", draw_lab_fume_hood),
    ("mc-in-opus-lab-reagent-shelf", draw_lab_reagent_shelf),
    ("mc-in-opus-library-carrel", draw_library_carrel),
    ("mc-in-opus-manga-shelf", draw_manga_shelf),
    ("mc-in-opus-mart-bakery-counter", draw_mart_bakery_counter),
    ("mc-in-opus-mart-checkout-lane", draw_mart_checkout_lane),
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for item_id, fn in BUILDERS:
        img = fn()
        assert img.size == (32, 32), f"{item_id}: expected 32x32, got {img.size}"
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path)
        print(f"wrote {out_path.relative_to(ROOT)} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
