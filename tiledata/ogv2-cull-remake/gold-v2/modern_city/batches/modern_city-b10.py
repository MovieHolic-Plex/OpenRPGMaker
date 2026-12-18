#!/usr/bin/env python3
"""Bespoke 1-pass pixel-art generator for modern_city-b10 (10 modern_city items).

Locked palette: harness/object-gen-v2/palettes/hunter-gate.json
Craft rules:
- Zero shared box34 / framed_rect templates; every sprite has bespoke pixel geometry
  and a distinct non-boxy silhouette.
- Authentic 3/4 top-down orthographic projection (visible top planes + front faces +
  upper-left directional lighting + grounded opaque contact shadows).
- Strict hunter-gate.json palette (pv=0), binary alpha 0/255 (av=0), zero #000000.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b10_out"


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


def new_canvas(w: int, h: int) -> Image.Image:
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


def line(img: Image.Image, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        px(img, x, y, c)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


# ---------------------------------------------------------------------------
# 1. mc-in-opus-train-longseat-n (48x32)
#    전동차 롱시트(남쪽·북향): 객차 남쪽 벽을 따라 놓는 초록 모켓 긴 좌석 -
#    등받이가 보이고 북쪽 통로를 본다. 양 끝 스테인리스 칸막이.
# ---------------------------------------------------------------------------
def build_train_longseat_n() -> Image.Image:
    img = new_canvas(48, 32)
    ink = P["ink"]
    kuro = P["kuro"]
    st = P["steel"]
    ib = P["ibushi"]
    gr = P["green"]
    fo = P["foliage"]
    mi = P["midori"]
    gl = P["glass"]
    wh = P["white"]

    # Grounded floor contact shadow under bench & stainless side partitions
    hspan(img, 3, 45, 29, ink[0])
    hspan(img, 4, 45, 30, ink[0])
    px(img, 46, 29, ink[0])

    # North-side under-seat heater box & recessed stainless kickplate (visible below north seat lip)
    fill(img, 6, 13, 41, 17, kuro[1])
    hspan(img, 6, 41, 13, kuro[0])

    # 6-passenger ergonomic green moquette seat cushion jutting NORTH (y=6..15)
    # Scalloped individual front knee bolsters along y=6 for non-boxy contour
    seat_dividers = (13, 19, 24, 29, 35)
    for sx in range(7, 41):
        is_seam = sx in seat_dividers
        # Front knee bolster curve
        y_top = 7 if is_seam else 6
        px(img, sx, y_top, fo[1])
        px(img, sx, y_top + 1, gr[4] if sx < 32 and not is_seam else gr[3])
        for sy in range(y_top + 2, 15):
            if is_seam:
                c = fo[1] if sy < 13 else fo[0]
            else:
                # Subtle moquette woven dither & bucket contour
                rel = (sx - 7) % 6
                if sy == 8:
                    c = gr[4] if rel in (1, 2, 3) else gr[3]
                elif sy in (9, 10):
                    c = gr[3] if (sx + sy) % 3 != 0 else fo[4]
                elif sy in (11, 12):
                    c = fo[3] if rel in (0, 5) else gr[2]
                else:
                    c = fo[2]  # deep crease where cushion meets backrest
            px(img, sx, sy, c)

    # Left & Right curved stainless-steel end partitions + upper glass windscreens + grab poles
    # Left partition (x=2..7): curves forward to north seat edge (y=5..28)
    for py in range(3, 29):
        if py < 12:
            # Tempered glass splash baffle curving north + stainless vertical pole at x=4
            if py >= 5:
                px(img, 2, py, st[2])
                px(img, 3, py, gl[4] if py < 9 else gl[3])
                px(img, 5, py, gl[5] if py == 6 else gl[3])
                px(img, 6, py, st[3])
        else:
            # Lower solid brushed-stainless armrest Cheek panel
            px(img, 2, py, st[1])
            px(img, 3, py, st[5] if py < 22 else st[4])
            px(img, 4, py, st[6] if py < 19 else st[5])
            px(img, 5, py, st[4] if py < 23 else st[3])
            px(img, 6, py, st[2])
    # Left vertical grab pole extending to top (x=4..5, y=1..28)
    vspan(img, 3, 1, 4, st[2])
    vspan(img, 4, 1, 13, wh[5])
    vspan(img, 5, 1, 13, st[3])
    hspan(img, 3, 6, 12, st[5])  # armrest top cap
    hspan(img, 3, 6, 13, st[2])

    # Right partition (x=41..45): curves forward to north seat edge (y=5..28)
    for py in range(3, 29):
        if py < 12:
            if py >= 5:
                px(img, 41, py, st[2])
                px(img, 42, py, gl[4] if py == 6 else gl[2])
                px(img, 44, py, gl[3])
                px(img, 45, py, st[1])
        else:
            px(img, 41, py, st[2])
            px(img, 42, py, st[4] if py < 20 else st[3])
            px(img, 43, py, st[5] if py < 18 else st[3])
            px(img, 44, py, st[2])
            px(img, 45, py, st[0])
    vspan(img, 42, 1, 4, st[2])
    vspan(img, 43, 1, 13, st[6])
    vspan(img, 44, 1, 13, st[2])
    hspan(img, 41, 44, 12, st[4])
    hspan(img, 41, 44, 13, st[1])

    # South-side backrest (visible in 3/4 view: deep lumbar tuck shadow + 4px padded top crest + rear shell)
    # 2px deep lumbar crease where north-facing seat cushions tuck under the raised south backrest
    hspan(img, 6, 41, 13, fo[0])
    hspan(img, 6, 41, 14, fo[1])
    for sx in range(6, 42):
        is_seam = sx in seat_dividers
        px(img, sx, 15, fo[2] if is_seam else gr[5])  # bright upper-left highlight on backrest crest
        px(img, sx, 16, fo[1] if is_seam else gr[4])
        px(img, sx, 17, fo[0] if is_seam else fo[3])  # rounded south roll turn

    # Brushed stainless top trim rail & rear wall-side backrest casing (y=18..28)
    hspan(img, 5, 42, 18, st[6])
    hspan(img, 5, 42, 19, st[3])
    fill(img, 6, 20, 41, 24, ib[4])
    hspan(img, 6, 41, 20, ib[2])  # overhang shadow under stainless rail
    # Recessed structural ribs & moquette rear insert panels on backrest back
    for bx0, bx1 in ((8, 17), (19, 28), (30, 39)):
        fill(img, bx0, 21, bx1, 23, mi[2])
        hspan(img, bx0, bx1, 21, mi[1])
        hspan(img, bx0, bx1, 23, mi[3])

    # Lower under-seat heater housing & stainless base plinth (y=25..28)
    hspan(img, 5, 42, 25, st[2])
    fill(img, 5, 26, 42, 27, kuro[2])
    # Heater louver slots
    for gx in range(9, 40, 6):
        hspan(img, gx, gx + 3, 26, kuro[0])
        hspan(img, gx, gx + 3, 27, st[3])
    hspan(img, 3, 44, 28, st[0])

    return img


# ---------------------------------------------------------------------------
# 2. mc-in-opus-dept-atrium-fountain (48x48)
#    아트리움 분수: 대리석 둥근 수반, 가운데 기둥 분수와 물결 4프레임, 네 귀퉁이 화분.
# ---------------------------------------------------------------------------
def build_dept_atrium_fountain() -> Image.Image:
    img = new_canvas(48, 48)
    ink = P["ink"]
    st = P["stone"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    gl = P["glass"]
    tl = P["teal"]
    fo = P["foliage"]
    gr = P["green"]
    pk = P["pink"]
    so = P["soil"]
    or_ = P["orange"]

    cx, cy = 23.5, 25.0

    # Helper to draw a sculpted marble corner planter with lush topiary shrub & flowers
    def draw_planter(px0: int, py0: int, is_south: bool) -> None:
        # Contact shadow
        fill(img, px0 + 1, py0 + 8, px0 + 8, py0 + 10, ink[0])
        px(img, px0 + 9, py0 + 9, ink[0])
        # Octagonal marble pot cylinder (width 8, height 6)
        for dy in range(4, 10):
            x_l = px0 + (1 if dy in (4, 9) else 0)
            x_r = px0 + (7 if dy in (4, 9) else 8)
            for x in range(x_l, x_r + 1):
                if dy == 4:
                    c = cw[4] if x < px0 + 5 else cw[2]
                elif dy == 9:
                    c = st[1]
                elif x <= x_l + 1:
                    c = cw[4]
                elif x <= px0 + 5:
                    c = cr[4] if dy < 8 else cr[3]
                else:
                    c = st[3] if dy < 8 else st[2]
                px(img, x, py0 + dy, c)
        # Soil ellipse inside rim
        hspan(img, px0 + 2, px0 + 6, py0 + 4, so[1])
        # Lush multi-cluster foliage dome + blossoms (non-spherical pixel clusters)
        clusters = [
            (px0 + 2, py0 + 2, gr[4]), (px0 + 3, py0 + 1, gr[5]), (px0 + 4, py0 + 1, gr[4]),
            (px0 + 5, py0 + 1, fo[4]), (px0 + 6, py0 + 2, fo[3]),
            (px0 + 1, py0 + 3, gr[3]), (px0 + 2, py0 + 3, gr[4]), (px0 + 3, py0 + 2, gr[5]),
            (px0 + 4, py0 + 2, gr[4]), (px0 + 5, py0 + 2, fo[4]), (px0 + 6, py0 + 3, fo[3]),
            (px0 + 7, py0 + 3, fo[2]),
            (px0 + 2, py0 + 4, fo[3]), (px0 + 3, py0 + 3, fo[4]), (px0 + 4, py0 + 3, fo[3]),
            (px0 + 5, py0 + 3, fo[2]), (px0 + 6, py0 + 4, fo[1]),
            (px0 + 3, py0 + 0, gr[4]), (px0 + 4, py0 + 0, fo[4]),
        ]
        for fx, fy, fc in clusters:
            px(img, fx, fy, fc)
        # Tiny floral accents
        px(img, px0 + 3, py0 + 2, pk[5])
        px(img, px0 + 5, py0 + 1, wh[6])
        if is_south:
            px(img, px0 + 2, py0 + 3, or_[5])

    # North-West and North-East corner planters (tucked neatly around basin perimeter)
    draw_planter(2, 3, False)
    draw_planter(37, 3, False)

    # Fountain circular marble basin shadow
    for y in range(13, 46):
        for x in range(6, 44):
            nx = (x - (cx + 1.0)) / 18.5
            ny = (y - (cy + 4.5)) / 15.0
            if nx * nx + ny * ny <= 1.0:
                px(img, x, y, ink[0])

    # Sculpted curved exterior front wall of the marble basin (visible below rim ellipse)
    # Rim ellipse centered at (23.5, 24.0), rx=18.0, ry=13.5; base sits 6px lower (cy_base=30.0)
    for y in range(11, 44):
        for x in range(5, 43):
            nx_top = (x - cx) / 18.0
            ny_top = (y - 24.0) / 13.5
            d_top = nx_top * nx_top + ny_top * ny_top

            nx_bot = (x - cx) / 17.5
            ny_bot = (y - 30.0) / 13.2
            d_bot = nx_bot * nx_bot + ny_bot * ny_bot

            # Exterior front marble cylinder skirt (south half below rim)
            if y > 24 and d_top > 1.0 and d_bot <= 1.0:
                if d_bot > 0.88:
                    c = st[1]  # grounded bottom stone lip
                else:
                    # Fluted vertical marble panels lit from NW
                    flute = (x % 4 == 0)
                    if x < 16:
                        c = cw[3] if flute else wh[5]
                    elif x < 27:
                        c = cw[2] if flute else cw[4]
                    elif x < 35:
                        c = st[3] if flute else cw[2]
                    else:
                        c = st[1] if flute else st[2]
                px(img, x, y, c)

    # Top marble coping bench rim + recessed inner basin wall + sparkling water pool
    for y in range(10, 39):
        for x in range(5, 43):
            nx = (x - cx) / 18.0
            ny = (y - 24.0) / 13.5
            d_outer = nx * nx + ny * ny
            if d_outer > 1.0:
                continue

            nx_in = (x - cx) / 14.5
            ny_in = (y - 24.0) / 10.3
            d_inner = nx_in * nx_in + ny_in * ny_in

            if d_inner > 1.0:
                # Wide sculpted marble coping rim (3.5px radial width)
                if d_outer > 0.90:
                    c = cw[5] if (x + y < 46) else st[2]
                elif d_inner < 1.16:
                    c = st[3] if y < 24 else wh[6]  # crisp inner bevel
                else:
                    # Subtle radial marble masonry joints & veining
                    vein = ((x * 3 + y * 5) % 17 == 0)
                    if x + y < 44:
                        c = cw[3] if vein else wh[5]
                    elif x + y < 54:
                        c = st[4] if vein else cw[4]
                    else:
                        c = st[3] if vein else cw[3]
                px(img, x, y, c)
            else:
                # Inside basin: visible 3px inner north marble wall above water plane!
                nx_wat = (x - cx) / 14.2
                ny_wat = (y - 26.2) / 9.6
                d_wat = nx_wat * nx_wat + ny_wat * ny_wat
                if y < 25 and d_wat > 0.92:
                    # Inner curved marble drop wall (key 3/4 depth cue)
                    c = st[2] if x > 24 else st[3]
                    if y <= 15:
                        c = st[1]
                    px(img, x, y, c)
                else:
                    # Sapphire-cyan atrium water with 4-ring concentric wave ripples
                    r_w = math.sqrt((nx_wat * nx_wat) + (ny_wat * ny_wat))
                    if r_w < 0.28:
                        c = wh[5] if (x + y) % 2 == 0 else gl[6]
                    elif 0.36 <= r_w <= 0.43:
                        c = gl[6] if y < 26 else wh[5]  # ripple ring 1
                    elif 0.57 <= r_w <= 0.64:
                        c = gl[5] if (x + y) % 2 == 0 else tl[4]  # ripple ring 2
                    elif 0.78 <= r_w <= 0.85:
                        c = gl[5] if x < 26 else gl[4]  # ripple ring 3
                    else:
                        c = gl[3] if y < 24 else (tl[3] if (x + y) % 3 == 0 else gl[4])
                    px(img, x, y, c)

    # Warm submerged LED uplights glowing in 4 cardinal spots in the pool
    for lx, ly in ((16, 25), (31, 25), (20, 30), (27, 30)):
        px(img, lx, ly, or_[5])
        px(img, lx + 1, ly, tl[5])

    # 4 arched side water jets curving from outer brass nozzles toward center
    for sx, dir_x in ((12, 1), (35, -1)):
        px(img, sx, 24, or_[4])  # brass nozzle
        px(img, sx + dir_x, 22, wh[6])
        px(img, sx + 2 * dir_x, 21, gl[6])
        px(img, sx + 3 * dir_x, 21, wh[5])
        px(img, sx + 4 * dir_x, 22, gl[5])
    # Diagonal jets
    for sx, sy, dx in ((15, 19, 1), (32, 19, -1), (15, 29, 1), (32, 29, -1)):
        px(img, sx, sy, gl[6])
        px(img, sx + dx, sy - 1, wh[6])
        px(img, sx + 2 * dx, sy - 1, gl[5])

    # Central 2-tier sculpted marble & bronze column fountain (x=18..29, y=3..27)
    # Lower fluted column rising out of foaming splash ring
    hspan(img, 20, 27, 26, wh[6])
    hspan(img, 19, 28, 25, gl[6])
    for py in range(18, 26):
        px(img, 21, py, cw[4])
        px(img, 22, py, wh[5])
        px(img, 23, py, cw[4])
        px(img, 24, py, cw[3])
        px(img, 25, py, st[3])
        px(img, 26, py, st[2])

    # Upper catch-bowl (3/4 ellipse at y=13..18, x=17..30)
    hspan(img, 19, 28, 18, st[2])
    hspan(img, 18, 29, 17, cw[3])
    hspan(img, 17, 30, 16, cw[4])
    hspan(img, 17, 30, 15, wh[5])
    hspan(img, 18, 29, 14, gl[5])  # water brimming in upper bowl
    hspan(img, 19, 28, 13, cw[4])
    # Cascading water ribbons falling from upper bowl into main pool
    for wx in (18, 20, 23, 26, 29):
        for wy in range(17, 25):
            px(img, wx, wy, wh[6] if (wx + wy) % 2 == 0 else gl[6])

    # Top marble finial neck & bronze nozzle tip + foaming crown water plume (y=3..13)
    for py in range(10, 14):
        px(img, 22, py, cw[4])
        px(img, 23, py, wh[5])
        px(img, 24, py, cw[3])
        px(img, 25, py, st[3])
    hspan(img, 23, 24, 8, or_[5])
    hspan(img, 22, 25, 9, or_[4])
    # Crown water spray + cascading upper droplets into bowl
    plume = [
        (23, 3, wh[6]), (24, 3, wh[6]),
        (22, 4, wh[6]), (23, 4, gl[6]), (24, 4, wh[6]), (25, 4, gl[6]),
        (21, 5, gl[6]), (22, 5, wh[5]), (23, 5, wh[6]), (24, 5, gl[6]), (25, 5, wh[5]), (26, 5, gl[5]),
        (20, 6, wh[6]), (21, 6, gl[5]), (23, 6, wh[6]), (24, 6, wh[5]), (26, 6, gl[5]), (27, 6, wh[6]),
        (19, 7, gl[6]), (21, 8, wh[5]), (23, 7, wh[6]), (24, 7, gl[6]), (26, 8, wh[5]), (28, 7, gl[6]),
        (19, 9, wh[5]), (20, 11, gl[6]), (27, 11, gl[6]), (28, 9, gl[5]),
        (20, 12, wh[5]), (27, 12, wh[5]),
    ]
    for fx, fy, fc in plume:
        px(img, fx, fy, fc)

    # South-West and South-East corner planters (drawn in front of basin edges)
    draw_planter(2, 33, True)
    draw_planter(37, 33, True)

    return img


# ---------------------------------------------------------------------------
# 3 & 4. Escalators: mc-in-opus-escalator-pair-down & mc-in-opus-escalator-pair-up (48x48)
#   Bespoke portals recessed into the north wall with brushed stainless portal frame,
#   3/4 top soffit cap, directional LED lightbox sign (orange ▼ vs green ▲),
#   tempered glass balustrades + black rubber handrails, and distinct step geometry:
#   - DOWN: grooved step treads descending northward into a dark lower stairwell void.
#   - UP:   tall ribbed step risers & treads climbing northward to a bright upper mezzanine.
# ---------------------------------------------------------------------------
def _draw_escalator_arrow(
    img: Image.Image, cx: int, top_y: int, down: bool, bright: tuple[int, int, int, int], mid: tuple[int, int, int, int]
) -> None:
    if down:
        # Crisp 4-row ▼ arrow centered on cx
        hspan(img, cx - 2, cx + 2, top_y, bright)
        hspan(img, cx - 1, cx + 1, top_y + 1, bright)
        hspan(img, cx - 1, cx + 1, top_y + 2, mid)
        px(img, cx, top_y + 3, bright)
    else:
        # Crisp 4-row ▲ arrow centered on cx
        px(img, cx, top_y, bright)
        hspan(img, cx - 1, cx + 1, top_y + 1, bright)
        hspan(img, cx - 1, cx + 1, top_y + 2, mid)
        hspan(img, cx - 2, cx + 2, top_y + 3, bright)


def build_escalator_pair_down() -> Image.Image:
    img = new_canvas(48, 48)
    ink = P["ink"]
    kuro = P["kuro"]
    st = P["steel"]
    ib = P["ibushi"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    or_ = P["orange"]

    # Grounded shadow around jutting front comb plate & balustrade newels (non-boxy stepped footprint)
    hspan(img, 5, 43, 45, ink[0])
    hspan(img, 7, 42, 46, ink[0])
    vspan(img, 45, 7, 36, ink[0])

    # North wall architectural portal header (3/4 top plane y=1..5 + front stainless lintel y=6..14)
    # 5px 3/4 top plane of wall portal casing (x=3..44, y=1..5)
    hspan(img, 4, 43, 1, st[2])
    fill(img, 3, 2, 44, 4, cw[4])
    hspan(img, 3, 44, 2, wh[5])
    hspan(img, 3, 44, 5, wh[6])  # crisp front upper edge
    hspan(img, 3, 44, 6, st[2])  # eave shadow

    # Portal side stainless columns (x=3..8 and x=39..44, y=6..36)
    for py in range(6, 36):
        # Left pillar
        px(img, 3, py, st[1])
        px(img, 4, py, st[5])
        px(img, 5, py, cw[4])
        px(img, 6, py, st[4])
        px(img, 7, py, st[3])
        px(img, 8, py, st[1])
        # Right pillar
        px(img, 39, py, st[1])
        px(img, 40, py, st[4])
        px(img, 41, py, st[5])
        px(img, 42, py, st[3])
        px(img, 43, py, st[2])
        px(img, 44, py, st[0])

    # Overhead fascia directional lightbox sign (x=9..38, y=7..13)
    fill(img, 9, 7, 38, 13, kuro[0])
    hspan(img, 9, 38, 7, st[4])
    hspan(img, 9, 38, 13, st[2])
    fill(img, 11, 8, 36, 12, ink[1])
    # Glowing orange ▼ indicator + side amber guide bars
    _draw_escalator_arrow(img, 24, 8, down=True, bright=or_[5], mid=or_[4])
    hspan(img, 14, 18, 10, or_[3])
    hspan(img, 29, 33, 10, or_[3])

    # Deep dark lower-floor stairwell void inside portal (y=14..23, x=9..38)
    fill(img, 9, 14, 38, 23, ink[0])
    # Recessed ceiling soffit perspective lines fading down into dark lower floor
    hspan(img, 10, 37, 14, kuro[2])
    hspan(img, 11, 36, 15, kuro[1])
    # Faint warm amber lower-level ceiling reflection deep in pit
    hspan(img, 16, 31, 17, or_[0])

    # Descending escalator step treads (y=19..38, x=13..34):
    # Coming from south floor (y=38) and dropping DOWN away toward north void (y=19).
    # We see mostly flat grooved horizontal treads getting progressively darker northward!
    tread_bands = [
        (36, 38, st[5], st[4], or_[4]),  # top threshold step at south comb
        (33, 35, st[4], st[3], or_[4]),
        (30, 32, st[4], st[2], or_[3]),
        (27, 29, st[3], st[2], or_[2]),
        (24, 26, st[2], st[1], or_[1]),
        (21, 23, st[1], kuro[1], kuro[2]),
        (19, 20, kuro[1], ink[0], ink[0]),
    ]
    for y0, y1, c_main, c_groove, c_demarc in tread_bands:
        for ty in range(y0, y1 + 1):
            for tx in range(13, 35):
                if tx in (13, 34):
                    c = c_demarc  # orange safety step border
                elif ty == y0:
                    # North drop edge of tread
                    c = kuro[0] if y0 < 30 else st[1]
                else:
                    c = c_main if (tx % 2 == 0) else c_groove
                px(img, tx, ty, c)

    # Sloped stainless inner skirt decking flanking steps (x=11..12 and x=35..36)
    for py in range(18, 40):
        px(img, 11, py, st[3] if py > 26 else st[1])
        px(img, 12, py, st[2] if py > 26 else kuro[1])
        px(img, 35, py, st[2] if py > 26 else kuro[1])
        px(img, 36, py, st[4] if py > 26 else st[2])

    # Tempered glass balustrades & black rubber handrails curving forward & sloping DOWN northward
    # Left balustrade (x=7..10, y=16..43), Right balustrade (x=37..40, y=16..43)
    for py in range(17, 43):
        # Glass side panels below handrail
        if py >= 21:
            px(img, 8, py, gl[4] if (py % 4 != 0) else gl[5])
            px(img, 9, py, gl[3])
            px(img, 10, py, st[4])
            px(img, 37, py, st[3])
            px(img, 38, py, gl[3])
            px(img, 39, py, gl[4] if (py % 4 != 1) else gl[5])

    # Black rubber handrail loops: higher at south newel (y=29..42), sloping down into north void (y=16..28)
    for py in range(16, 33):
        # Sloping down toward north
        hx_l = 8 if py < 23 else 7
        hx_r = 39 if py < 23 else 40
        px(img, hx_l, py, kuro[2])
        px(img, hx_l + 1, py, kuro[4] if py > 22 else kuro[2])
        px(img, hx_l + 2, py, kuro[0])
        px(img, hx_r - 1, py, kuro[3] if py > 22 else kuro[1])
        px(img, hx_r, py, kuro[1])
        px(img, hx_r + 1, py, kuro[0])

    # Prominent rounded front handrail newel turnarounds jutting onto south floor (y=31..43)
    for bx0 in (6, 37):
        # Curved dark rubber belt loop (top 3px + rounded front nose)
        fill(img, bx0, 31, bx0 + 4, 33, kuro[1])
        hspan(img, bx0 + 1, bx0 + 3, 31, kuro[5])  # glossy rubber top highlight
        hspan(img, bx0, bx0 + 4, 32, kuro[3])
        # Tempered glass cheek + stainless newel base & glowing orange ▼ LED bollard dot
        fill(img, bx0 + 1, 34, bx0 + 3, 40, gl[4])
        vspan(img, bx0 + 2, 35, 39, gl[6])
        vspan(img, bx0, 33, 42, kuro[0])
        vspan(img, bx0 + 4, 33, 42, kuro[1])
        fill(img, bx0, 41, bx0 + 4, 43, st[4])
        hspan(img, bx0, bx0 + 4, 43, st[1])
        px(img, bx0 + 2, 38, or_[5])  # orange entry LED

    # South floor stainless comb landing plate with yellow-amber safety teeth & orange ▼ decal (y=39..44)
    fill(img, 11, 39, 36, 44, st[5])
    hspan(img, 11, 36, 39, or_[5])  # safety comb teeth line
    for cx_t in range(12, 36, 2):
        px(img, cx_t, 39, or_[3])
    # brushed metal ribs on landing plate
    for lx in range(12, 36, 3):
        vspan(img, lx, 40, 43, st[4])
    hspan(img, 11, 36, 44, st[2])
    # Dark badge inlay on floor plate with centered orange ▼ arrow
    fill(img, 20, 40, 28, 43, kuro[0])
    _draw_escalator_arrow(img, 24, 40, down=True, bright=or_[5], mid=or_[4])

    return img


def build_escalator_pair_up() -> Image.Image:
    img = new_canvas(48, 48)
    ink = P["ink"]
    kuro = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    gr = P["green"]
    or_ = P["orange"]

    # Grounded shadow matching paired portal footprint
    hspan(img, 5, 43, 45, ink[0])
    hspan(img, 7, 42, 46, ink[0])
    vspan(img, 45, 7, 36, ink[0])

    # Shared architectural portal header (5px 3/4 top plane y=1..5 + stainless pillars y=6..36)
    hspan(img, 4, 43, 1, st[2])
    fill(img, 3, 2, 44, 4, cw[4])
    hspan(img, 3, 44, 2, wh[5])
    hspan(img, 3, 44, 5, wh[6])
    hspan(img, 3, 44, 6, st[2])

    for py in range(6, 36):
        px(img, 3, py, st[1])
        px(img, 4, py, st[5])
        px(img, 5, py, cw[4])
        px(img, 6, py, st[4])
        px(img, 7, py, st[3])
        px(img, 8, py, st[1])

        px(img, 39, py, st[1])
        px(img, 40, py, st[4])
        px(img, 41, py, st[5])
        px(img, 42, py, st[3])
        px(img, 43, py, st[2])
        px(img, 44, py, st[0])

    # Overhead fascia directional lightbox sign (x=9..38, y=7..13) with glowing emerald ▲
    fill(img, 9, 7, 38, 13, kuro[0])
    hspan(img, 9, 38, 7, st[4])
    hspan(img, 9, 38, 13, st[2])
    fill(img, 11, 8, 36, 12, ink[1])
    _draw_escalator_arrow(img, 24, 8, down=False, bright=gr[5], mid=gr[4])
    hspan(img, 14, 18, 10, gr[3])
    hspan(img, 29, 33, 10, gr[3])

    # Brightly illuminated upper-floor mezzanine opening at top of ascending stairs (y=14..18, x=9..38)
    fill(img, 9, 14, 38, 18, cw[4])
    hspan(img, 10, 37, 14, wh[6])  # bright upper ceiling light strip
    hspan(img, 11, 36, 15, wh[5])
    hspan(img, 12, 35, 16, cw[5])
    hspan(img, 13, 34, 17, or_[5])  # upper comb plate safety edge

    # Ascending escalator steps (y=18..38, x=13..34):
    # Steps climb UPWARD toward the bright north landing, so each step presents a crisp
    # bright horizontal tread top (1px) + tall vertical ribbed riser facing us (3px)!
    steps = [
        (18, wh[5], st[4], st[3]),
        (22, cw[4], st[3], st[2]),
        (26, st[6], st[3], st[2]),
        (30, st[5], st[2], st[1]),
        (34, st[5], st[2], kuro[2]),
    ]
    for y_top, c_tread, c_riser_hi, c_riser_lo in steps:
        # 1px lit horizontal step tread + green safety edge dots
        for tx in range(13, 35):
            if tx in (13, 34):
                px(img, tx, y_top, gr[4])
            else:
                px(img, tx, y_top, c_tread if tx % 2 == 0 else st[4])
        # 3px vertical grooved riser facing the south viewer!
        for ry in range(y_top + 1, min(39, y_top + 4)):
            for tx in range(13, 35):
                if tx in (13, 34):
                    c = gr[2] if ry < y_top + 3 else kuro[1]
                elif ry == y_top + 3:
                    c = kuro[1]  # deep step crease shadow at base of riser
                else:
                    c = c_riser_hi if (tx % 2 == 0) else c_riser_lo
                px(img, tx, ry, c)

    # Ascending stainless inner skirt decking
    for py in range(16, 40):
        px(img, 11, py, st[5] if py < 26 else st[3])
        px(img, 12, py, st[3])
        px(img, 35, py, st[3])
        px(img, 36, py, st[5] if py < 26 else st[4])

    # Tempered glass balustrades & black rubber handrails climbing HIGH toward north upper floor (y=14..42)
    for py in range(14, 42):
        if py >= 16:
            px(img, 8, py, gl[5] if (py % 4 != 0) else gl[6])
            px(img, 9, py, gl[4])
            px(img, 10, py, st[5])
            px(img, 37, py, st[4])
            px(img, 38, py, gl[4])
            px(img, 39, py, gl[5] if (py % 4 != 2) else gl[6])

    # Steeply ascending black rubber handrail belt reaching up into upper mezzanine at y=14!
    for py in range(14, 33):
        hx_l = 9 if py < 20 else (8 if py < 27 else 7)
        hx_r = 38 if py < 20 else (39 if py < 27 else 40)
        px(img, hx_l, py, kuro[2])
        px(img, hx_l + 1, py, kuro[5] if py < 24 else kuro[4])
        px(img, hx_l + 2, py, kuro[0])
        px(img, hx_r - 1, py, kuro[4] if py < 24 else kuro[3])
        px(img, hx_r, py, kuro[1])
        px(img, hx_r + 1, py, kuro[0])

    # Rounded front handrail newel turnarounds with glowing green ▲ entry LED
    for bx0 in (6, 37):
        fill(img, bx0, 31, bx0 + 4, 33, kuro[1])
        hspan(img, bx0 + 1, bx0 + 3, 31, kuro[5])
        hspan(img, bx0, bx0 + 4, 32, kuro[3])
        fill(img, bx0 + 1, 34, bx0 + 3, 40, gl[4])
        vspan(img, bx0 + 2, 35, 39, gl[6])
        vspan(img, bx0, 33, 42, kuro[0])
        vspan(img, bx0 + 4, 33, 42, kuro[1])
        fill(img, bx0, 41, bx0 + 4, 43, st[4])
        hspan(img, bx0, bx0 + 4, 43, st[1])
        px(img, bx0 + 2, 38, gr[5])  # green entry LED

    # South floor stainless comb landing plate with safety teeth & green ▲ decal (y=39..44)
    fill(img, 11, 39, 36, 44, st[5])
    hspan(img, 11, 36, 39, or_[5])
    for cx_t in range(12, 36, 2):
        px(img, cx_t, 39, gr[4])
    for lx in range(12, 36, 3):
        vspan(img, lx, 40, 43, st[4])
    hspan(img, 11, 36, 44, st[2])
    fill(img, 20, 40, 28, 43, kuro[0])
    _draw_escalator_arrow(img, 24, 40, down=False, bright=gr[5], mid=gr[3])

    return img


# ---------------------------------------------------------------------------
# 5. mc-in-opus-gym-center-circle (48x48)
#    코트 센터 서클: 마루 코트의 흰 센터 서클과 하프 라인.
#    Non-boxy circular + vertical-line floor emblem silhouette so it overlays
#    cleanly on any gymnasium floor while showcasing rich maple parquet & varsity blue ring.
# ---------------------------------------------------------------------------
def _maple_plank_color(x: int, y: int) -> tuple[int, int, int, int]:
    cha = P["cha"]
    aka = P["aka"]
    row = y // 3
    butt_x = ((row * 17) + 9) % 23
    if y % 3 == 0:
        return cha[4]  # subtle plank seam
    if (x % 23) == butt_x:
        return cha[3]  # plank butt joint
    band = (row * 5 + (x // 23) * 3) % 4
    if band == 0:
        return cha[6] if (x + y) % 5 != 0 else cha[7]
    if band == 1:
        return aka[6]
    if band == 2:
        return cha[5]
    return cha[6]


def build_gym_center_circle() -> Image.Image:
    img = new_canvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    cha = P["cha"]

    cx, cy = 23.5, 23.5
    rx_out, ry_out = 20.0, 17.5  # 3/4 foreshortened outer center circle

    # 1) Vertical half-court line spanning y=0..47 (crisp 2px white line + 1px varnished wood border)
    for y in range(48):
        px(img, 22, y, cha[4])
        px(img, 23, y, wh[6])
        px(img, 24, y, wh[5])
        px(img, 25, y, cha[4])

    # 2) 3/4 Center circle with outer white ring, royal-blue varsity ring, white jump circle,
    #    and polished honey-maple inner parquet core
    for y in range(4, 44):
        for x in range(2, 46):
            nx = (x - cx) / rx_out
            ny = (y - ry_out if False else (y - cy) / ry_out)
            r = math.sqrt(nx * nx + ny * ny)
            if r > 1.04:
                continue
            if r > 0.99:
                # Subtle dark varnish outer edge bevel so white paint pops on bright floors too
                px(img, x, y, cha[3])
            elif r >= 0.90:
                # Crisp 2px outer white circle line matching 3-point arc weight
                px(img, x, y, wh[6] if (x + y < 48) else wh[5])
            elif r >= 0.48:
                # Royal blue painted team ring with subtle horizontal woodgrain sheen showing through
                seam = (y % 3 == 0)
                sheen = (x + y * 2) in range(36, 46)
                if seam:
                    c = bl[2]
                elif sheen:
                    c = bl[4]
                else:
                    c = bl[3]
                px(img, x, y, c)
            elif r >= 0.39:
                # Crisp inner white jump-ball circle
                px(img, x, y, wh[6] if y < 24 else cw[5])
            else:
                # Polished honey-maple parquet center core
                px(img, x, y, _maple_plank_color(x, y))

    # Re-stamp crisp continuous white half-court line right across the circle + center tip-off dot
    for y in range(6, 42):
        px(img, 23, y, wh[6])
        px(img, 24, y, wh[5])
    fill(img, 22, 23, 25, 24, wh[6])

    return img


# ---------------------------------------------------------------------------
# 6. mc-in-opus-mart-produce-island (48x48)
#    청과 진열 섬: 나무 상자 섬 위 경사 진열판 —
#    사과·오렌지·청사과·바나나·가지·토마토 칸과 가격표 꽂이.
# ---------------------------------------------------------------------------
def build_mart_produce_island() -> Image.Image:
    img = new_canvas(48, 48)
    ink = P["ink"]
    kuro = P["kuro"]
    st = P["steel"]
    ea = P["earth"]
    so = P["soil"]
    cha = P["cha"]
    wd = P["wood"]
    wh = P["white"]
    or_ = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    gr = P["green"]
    fo = P["foliage"]
    nv = P["navy"]
    br = P["brick"]
    pk = P["pink"]

    # Stepped grounded contact shadow (non-boxy island with corner wicker basket protrusion)
    hspan(img, 5, 44, 44, ink[0])
    hspan(img, 6, 43, 45, ink[0])
    vspan(img, 44, 16, 44, ink[0])

    # Overhead iron T-frame sign rail & hanging market price-board banners (y=2..10, x=8..39)
    vspan(img, 11, 4, 12, kuro[1])
    vspan(img, 12, 4, 12, st[3])
    vspan(img, 35, 4, 12, kuro[1])
    vspan(img, 36, 4, 12, st[3])
    hspan(img, 8, 39, 3, st[4])
    hspan(img, 8, 39, 4, kuro[1])
    # Three hanging chalkboard / kraft promo signs along top bar
    for sx0, accent in ((9, rd[4]), (19, gr[4]), (29, or_[4])):
        vspan(img, sx0 + 2, 4, 5, st[4])
        vspan(img, sx0 + 6, 4, 5, st[4])
        fill(img, sx0, 5, sx0 + 8, 9, kuro[0])
        fill(img, sx0 + 1, 6, sx0 + 7, 8, kuro[2])
        hspan(img, sx0 + 2, sx0 + 6, 6, accent)
        hspan(img, sx0 + 2, sx0 + 5, 8, wh[5])

    # Wooden pitched crate tray frame (3/4 stepped silhouette: 4px top ridge shelf y=9..12, wider front y=30)
    hspan(img, 6, 41, 9, so[1])
    hspan(img, 5, 42, 10, ea[5])
    hspan(img, 5, 42, 11, ea[4])
    hspan(img, 5, 42, 12, so[2])

    # Angled side cheeks stepping outward from x=5..42 (y=12) to x=3..44 (y=29)
    for py in range(12, 30):
        xl = 4 if py < 20 else 3
        xr = 43 if py < 20 else 44
        fill(img, xl, py, xr, py, so[1])
        px(img, xl, py, so[0])
        px(img, xl + 1, py, ea[4] if py < 21 else ea[5])
        px(img, xr - 1, py, ea[2])
        px(img, xr, py, so[0])

    # Internal cedar wood dividers creating 6 distinct produce bins (3 cols x 2 tiered rows)
    # Upper tier: y=13..19; middle divider + price rail: y=20..21; Lower tier: y=22..28
    hspan(img, 5, 42, 20, ea[5])
    hspan(img, 5, 42, 21, so[2])
    for dx in (17, 30):
        vspan(img, dx, 12, 29, ea[4])
        vspan(img, dx + 1, 12, 29, so[2])

    # --- BIN 1 (Top-Left x=6..16, y=13..19): Glossy Red Apples (사과) ---
    fill(img, 6, 13, 16, 19, rd[0])
    apples_red = [(7, 14), (10, 13), (13, 14), (15, 14), (8, 16), (11, 16), (14, 16), (7, 18), (10, 18), (13, 18), (15, 18)]
    for ax, ay in apples_red:
        fill(img, ax, ay, ax + 1, ay + 1, rd[3])
        px(img, ax, ay, rd[4])
        px(img, ax, ay, wh[5] if (ax + ay) % 3 == 0 else rd[5])
        px(img, ax + 1, ay + 1, rd[2])

    # --- BIN 2 (Top-Mid x=19..29, y=13..19): Bright Citrus Oranges (오렌지) ---
    fill(img, 19, 13, 29, 19, or_[0])
    oranges = [(20, 14), (23, 13), (26, 14), (28, 14), (21, 16), (24, 15), (27, 16), (20, 18), (23, 18), (26, 18), (28, 18)]
    for ox, oy in oranges:
        fill(img, ox, oy, ox + 1, oy + 1, or_[3])
        px(img, ox, oy, or_[5])
        px(img, ox + 1, oy, or_[4])
    px(img, 24, 13, gr[4])  # citrus leaf sprig
    px(img, 27, 15, gr[4])

    # --- BIN 3 (Top-Right x=32..41, y=13..19): Crisp Green Apples (청사과) ---
    fill(img, 32, 13, 41, 19, gr[0])
    apples_gr = [(33, 14), (36, 13), (39, 14), (34, 16), (37, 16), (40, 16), (33, 18), (36, 18), (39, 18)]
    for gx, gy in apples_gr:
        fill(img, gx, gy, gx + 1, gy + 1, gr[3])
        px(img, gx, gy, gr[5])
        px(img, gx + 1, gy, gr[4])
        px(img, gx + 1, gy + 1, gr[2])

    # --- BIN 4 (Bottom-Left x=5..16, y=22..28): Curved Golden Banana Bunches (바나나) ---
    fill(img, 5, 22, 16, 28, so[1])
    # Crescent banana hands
    for bx, by in ((6, 23), (11, 22), (6, 26), (11, 25)):
        px(img, bx, by, cha[2])  # stem crown
        px(img, bx + 1, by, or_[5])
        px(img, bx + 2, by + 1, or_[5])
        px(img, bx + 3, by + 1, cha[7])
        px(img, bx + 4, by, or_[4])
        px(img, bx + 1, by + 1, or_[4])
        px(img, bx + 2, by + 2, cha[7])
        px(img, bx + 3, by + 2, or_[4])

    # --- BIN 5 (Bottom-Mid x=19..29, y=22..28): Glossy Purple Eggplants (가지) ---
    fill(img, 19, 22, 29, 28, nv[0])
    for ex, ey in ((20, 23), (24, 22), (26, 23), (20, 26), (25, 25)):
        px(img, ex, ey, gr[4])  # bright green calyx cap
        px(img, ex + 1, ey, nv[4])
        px(img, ex + 1, ey + 1, pk[4])  # glossy plum highlight
        px(img, ex + 2, ey + 1, nv[3])
        px(img, ex + 2, ey + 2, br[2])
        px(img, ex + 1, ey + 2, nv[2])

    # --- BIN 6 (Bottom-Right x=32..42, y=22..28): Vine-Ripe Tomatoes (토마토) ---
    fill(img, 32, 22, 42, 28, mp[0])
    tomatoes = [(33, 23), (36, 23), (39, 23), (41, 24), (34, 26), (37, 26), (40, 26)]
    for idx_t, (tx, ty) in enumerate(tomatoes):
        fill(img, tx, ty, tx + 1, ty + 1, rd[3])
        px(img, tx, ty, or_[4] if idx_t % 2 == 0 else rd[4])  # plump scarlet-vermilion shine
        px(img, tx + 1, ty, gr[4])  # crisp green star stem
        px(img, tx + 1, ty + 1, mp[3])

    # Upper & Front wooden lip rails + 6 clip-on price tag holders ("가격표 꽂이")
    # Upper tier clip tags along y=20..21
    for px_tag in (10, 23, 35):
        fill(img, px_tag, 19, px_tag + 3, 21, kuro[1])
        hspan(img, px_tag + 1, px_tag + 2, 20, wh[6])

    # Prominent front bevel lip of display deck (y=29..31, x=3..44)
    hspan(img, 3, 44, 29, ea[5])
    hspan(img, 3, 44, 30, ea[3])
    hspan(img, 3, 44, 31, so[1])
    # Lower tier clip-on price tag holders sticking out along front rail (y=29..32)
    for px_tag in (9, 22, 35):
        fill(img, px_tag, 29, px_tag + 4, 32, kuro[0])
        fill(img, px_tag + 1, 30, px_tag + 3, 31, wh[6])
        px(img, px_tag + 1, 30, or_[4])  # red/orange price sticker corner

    # Slatted wooden crate base island (y=32..43, x=4..43) with center open storage cubby
    for py in range(32, 42):
        for x in range(4, 44):
            if x in (4, 43):
                c = so[0]
            elif x in (5, 6, 41, 42):
                # Corner wood posts with dark iron corner brackets
                c = st[2] if py in (33, 40) else (ea[4] if x < 10 else ea[2])
            elif 19 <= x <= 28 and 34 <= py <= 41:
                # Open under-shelf cubby holding spare wicker/wood fruit crates!
                if py == 34:
                    c = ink[0]
                elif x in (20, 27) or py == 37:
                    c = cha[5]
                else:
                    c = cha[3] if (x + py) % 2 == 0 else so[2]
            else:
                # Vertical slatted oak crate boards
                plank = (x - 7) % 4
                if plank == 0:
                    c = so[1]  # dark slat gap
                elif plank == 1:
                    c = ea[4] if x < 24 else ea[3]
                else:
                    c = ea[3] if py < 39 else so[2]
            px(img, x, py, c)

    # Recessed dark kick-plinth at base (y=42..43, x=6..41)
    fill(img, 6, 42, 41, 43, wd[0])
    hspan(img, 6, 41, 42, so[0])

    # Small round woven produce basket tucked against front-left corner (x=1..6, y=37..43) for organic silhouette!
    fill(img, 2, 38, 6, 43, cha[3])
    hspan(img, 2, 6, 37, or_[4])  # extra oranges overflowing basket
    px(img, 3, 37, or_[5])
    px(img, 5, 37, gr[4])
    hspan(img, 1, 6, 38, cha[6])  # woven basket rim
    for by in range(39, 43):
        for bx in range(2, 7):
            px(img, bx, by, cha[5] if (bx + by) % 2 == 0 else cha[2])
    hspan(img, 2, 6, 44, ink[0])

    return img


# ---------------------------------------------------------------------------
# 7. mc-in-opus-subway-track-pit (64x32)
#    지하철 선로 구덩이: 윗줄 노란 점자블록 승강장 끝, 그 아래 깊은 그림자,
#    자갈·콘크리트 침목·강철 레일 2줄. 통행 막음.
# ---------------------------------------------------------------------------
def build_subway_track_pit() -> Image.Image:
    img = new_canvas(64, 32)
    ink = P["ink"]
    asp = P["asphalt"]
    con = P["concrete"]
    stn = P["stone"]
    st = P["steel"]
    or_ = P["orange"]
    cha = P["cha"]

    # 1) Platform top edge & bright yellow tactile paving blocks (y=0..7)
    # y=0..1: Platform granite floor edge with 16px slab joints
    for x in range(64):
        joint = (x % 16 == 15)
        px(img, x, 0, con[2] if joint else con[4])
        px(img, x, 1, con[1] if joint else con[5])

    # y=2..5: Bright warm-yellow tactile blister blocks (8px modular square tiles)
    for y in range(2, 6):
        for x in range(64):
            tile_x = x % 8
            if tile_x == 7:
                c = or_[2]  # tactile tile seam
            elif y == 2:
                c = or_[5]  # upper sunlit edge of yellow block
            elif y in (3, 4) and tile_x in (1, 3, 5):
                c = cha[7] if y == 3 else or_[3]  # raised tactile blister dots!
            else:
                c = or_[4]
            px(img, x, y, c)

    # y=6..7: Heavy granite platform bullnose overhang coping + black/amber safety markers
    for x in range(64):
        hazard = (x % 16) in (1, 2)
        px(img, x, 6, or_[4] if hazard else stn[6])
        px(img, x, 7, asp[0] if hazard else stn[3])

    # 2) Vertical concrete pit drop wall & deep overhang shadow (y=8..13)
    fill(img, 0, 8, 63, 11, ink[0])
    # Faint dark recessed refuge wall seams & signal cable conduit pipe under overhang
    for x in range(64):
        if x % 16 == 0:
            vspan(img, x, 9, 12, asp[1])
        px(img, x, 10, asp[2] if (x % 8 != 4) else st[2])  # conduit & clamp
        px(img, x, 12, ink[0] if (x + 1) % 3 != 0 else asp[0])
        px(img, x, 13, asp[0] if (x % 2 == 0) else asp[1])

    # 3) Crushed gravel ballast bed (y=14..30, with ragged natural stone edge along y=31!)
    for y in range(14, 31):
        for x in range(64):
            # Deterministic organic multi-pixel gravel clusters (no 1px random TV static)
            h = ((x // 2) * 13 + (y // 2) * 29 + (x % 2) * 7 + (y % 2) * 3) % 11
            if y < 16:
                c = asp[1] if h < 6 else asp[2]
            elif h in (0, 1):
                c = asp[1]
            elif h in (2, 3, 4, 5):
                c = asp[2]
            elif h in (6, 7, 8):
                c = asp[3]
            else:
                c = stn[2]
            px(img, x, y, c)

    # Ragged bottom ballast stones & sleeper shadow along y=31 (avoids 100% solid 64x32 box fill
    # while keeping x=0..63 horizontal tiling 100% seamless!)
    for x in range(64):
        if ((x // 2) * 7 + 3) % 5 != 0:
            px(img, x, 31, asp[0] if (x % 3 == 0) else asp[1])

    # Subtle recessed center drainage channel between rails (y=21..22)
    for x in range(64):
        px(img, x, 21, asp[0])
        px(img, x, 22, asp[1])

    # 4) 8 Solid 3/4 Concrete sleepers / ties (8px period across 64px width -> x=2..5, 10..13, ..., 58..61)
    for sx0 in range(2, 64, 8):
        for sy in range(15, 30):
            if sy == 21:
                # Subtle center waist groove across concrete tie
                px(img, sx0, sy, con[1])
                px(img, sx0 + 1, sy, con[2])
                px(img, sx0 + 2, sy, con[2])
                px(img, sx0 + 3, sy, asp[0])
            else:
                px(img, sx0, sy, con[3] if sy > 15 else con[1])      # lit left concrete edge
                px(img, sx0 + 1, sy, con[4] if sy > 15 else con[2])  # sleeper top face
                px(img, sx0 + 2, sy, con[3] if sy > 15 else con[1])
                px(img, sx0 + 3, sy, asp[1])                         # right shadow bevel
        # Sleeper 3/4 front vertical thickness face at y=30 + bottom shadow at y=31
        hspan(img, sx0, sx0 + 3, 30, con[1])
        hspan(img, sx0, sx0 + 3, 31, ink[0])

    # 5) Two continuous heavy steel I-rails (North rail y=16..18, South rail y=25..27) + Pandrol clips
    for ry in (16, 25):
        # Dark cast-iron fastener clips on each sleeper flanking the rail
        for sx0 in range(2, 64, 8):
            hspan(img, sx0, sx0 + 3, ry - 1, st[1])
            px(img, sx0 + 1, ry - 1, st[3])
            hspan(img, sx0, sx0 + 3, ry + 3, ink[0])
        # Continuous brushed steel rail head (bright top + metallic sheen + dark under-web shadow)
        for x in range(64):
            glint = (x % 16) in (4, 5, 6)
            px(img, x, ry, st[6] if glint else st[5])      # gleaming rail crown
            px(img, x, ry + 1, st[4] if glint else st[3])  # rail side head
            px(img, x, ry + 2, ink[0])                     # deep rail web shadow

    # Third-rail insulator brackets & high-voltage yellow/orange safety cover strip along y=14..15
    for x in range(64):
        px(img, x, 14, or_[3] if (x % 8 != 7) else asp[1])
        if x % 8 == 3:
            px(img, x, 15, st[4])

    return img


# ---------------------------------------------------------------------------
# 8. mc-in-opus-restaurant-piano-stage (64x48)
#    그랜드 피아노 무대: 나무 단상 위 콘서트 그랜드 피아노 — 곡선 몸체, 받침대로 연 뚜껑 아래
#    금빛 향판·현, 흑백 건반과 악보대, 피아노 의자, 세 다리, 스탠드 마이크·조명 원,
#    금술 붉은 벨벳 무대 치마.
# ---------------------------------------------------------------------------
def build_restaurant_piano_stage() -> Image.Image:
    img = new_canvas(64, 48)
    ink = P["ink"]
    kuro = P["kuro"]
    st = P["steel"]
    fw = P["floorwood"]
    cha = P["cha"]
    aka = P["aka"]
    rd = P["red"]
    or_ = P["orange"]
    wh = P["white"]
    cw = P["coolwhite"]

    # 1) Rounded-corner wooden lounge stage platform (top deck y=18..37, velvet skirt y=38..45)
    # Stage floor contact shadow (chamfered rounded front silhouette)
    for y in range(22, 47):
        inset = 0
        if y < 25:
            inset = 25 - y
        elif y > 43:
            inset = (y - 43) * 2
        hspan(img, 3 + inset, 61 - inset, y, ink[0])

    # Polished walnut/mahogany stage deck planks (y=18..37) + warm circular spotlight pools ("조명 원")
    for y in range(18, 38):
        inset = max(0, 23 - y) + (2 if y == 37 else (1 if y == 36 else 0))
        xl, xr = 3 + inset, 60 - inset
        for x in range(xl, xr + 1):
            # Two overlapping warm stage spotlight ellipses (under grand piano & under vocalist mic)
            d_piano = ((x - 27.0) / 17.0) ** 2 + ((y - 28.0) / 7.5) ** 2
            d_mic = ((x - 51.0) / 7.0) ** 2 + ((y - 29.5) / 5.0) ** 2
            in_spot = min(d_piano, d_mic)
            plank_seam = (y % 3 == 0)
            if x in (xl, xr) or y == 18:
                c = cha[5] if y == 18 else fw[1]
            elif plank_seam:
                c = cha[4] if in_spot < 0.85 else fw[1]
            elif in_spot < 0.45:
                c = cha[7] if (x + y) % 4 == 0 else aka[6]  # bright golden spotlight center
            elif in_spot < 0.95:
                c = cha[5] if (x % 11 != 0) else cha[4]      # warm lit wood ring
            else:
                c = fw[3] if ((x // 9 + y) % 2 == 0) else fw[2]
            px(img, x, y, c)

    # Golden brass stage bullnose molding along curved front rim (y=37..38)
    hspan(img, 5, 58, 37, or_[5])
    px(img, 4, 36, or_[4])
    px(img, 59, 36, or_[4])
    hspan(img, 5, 58, 38, or_[3])

    # Pleated crimson-red velvet stage skirt ("금술 붉은 벨벳 무대 치마", y=39..44) + gold fringe tassels!
    for x in range(4, 60):
        y_top = 38 if x in (4, 59) else 39
        y_bot = 43 if x in (4, 59) else 44
        pleat = x % 4
        for y in range(y_top, y_bot):
            if pleat == 0:
                c = rd[0]  # deep velvet fold
            elif pleat == 1:
                c = rd[3] if y < 42 else rd[2]  # velvet highlight rib
            elif pleat == 2:
                c = rd[2]
            else:
                c = rd[1]
            px(img, x, y, c)
        # Golden fringe tassels ("금술") along bottom hem
        px(img, x, y_bot, or_[5] if (x % 2 == 0) else or_[3])
        if x % 2 == 0 and 6 <= x <= 57:
            px(img, x, y_bot + 1, or_[4])

    # 2) Cast shadows of piano bench, 3 piano legs, pedal lyre, and mic stand on stage wood
    fill(img, 7, 29, 13, 31, fw[0])     # bench shadow
    hspan(img, 16, 20, 33, fw[0])       # front-left leg shadow
    hspan(img, 21, 25, 32, fw[0])       # pedal lyre shadow
    hspan(img, 28, 32, 33, fw[0])       # center bentside leg shadow
    hspan(img, 41, 45, 30, fw[0])       # rear tail leg shadow
    fill(img, 49, 32, 55, 34, fw[0])    # mic base shadow

    # 3) Three turned Concert Grand Piano legs with brass casters + golden 3-pedal lyre ("세 다리")
    def draw_piano_leg(lx: int, y_top: int, y_bot: int) -> None:
        for ly in range(y_top, y_bot):
            px(img, lx, ly, kuro[3] if ly < y_top + 3 else kuro[2])
            px(img, lx + 1, ly, kuro[0])
        # Turned capital collar & gleaming brass caster wheel
        hspan(img, lx - 1, lx + 1, y_top, kuro[2])
        px(img, lx, y_bot, or_[5])
        px(img, lx + 1, y_bot, or_[3])

    draw_piano_leg(17, 25, 33)  # Leg 1: keyboard front leg
    draw_piano_leg(29, 25, 33)  # Leg 2: bentside front leg
    draw_piano_leg(42, 22, 30)  # Leg 3: curved tail leg

    # Golden pedal lyre assembly between front legs (x=22..24, y=24..32)
    vspan(img, 22, 24, 31, kuro[1])
    vspan(img, 23, 24, 31, kuro[2])
    hspan(img, 21, 24, 31, or_[5])  # three brass pedals gleaming
    px(img, 22, 32, or_[4])

    # 4) Tufted Piano Bench ("피아노 의자", x=7..12, y=21..30) facing keyboard on left
    fill(img, 7, 21, 12, 25, kuro[2])   # 5px 3/4 padded leather cushion top
    hspan(img, 7, 12, 21, kuro[4])      # upper-left leather sheen
    px(img, 9, 23, kuro[0])             # upholstery tuft button 1
    px(img, 11, 23, kuro[0])            # upholstery tuft button 2
    fill(img, 7, 26, 12, 27, kuro[0])   # bench apron
    vspan(img, 7, 28, 30, kuro[1])      # bench legs
    vspan(img, 12, 28, 30, kuro[0])
    vspan(img, 8, 28, 29, kuro[2])

    # 5) Concert Grand Piano Body — sweeping S-curved bentside rim + golden harp & strings!
    # Helper defining the S-curve bentside south boundary for x=15..45
    def bentside_y(x: int) -> int:
        if x <= 29:
            return 22  # wide left bass/keyboard cheek & front bentside swell
        if x <= 35:
            return 22 - ((x - 29) * 2) // 3  # sweeping inward S-curve waist (22 -> 18)
        if x <= 42:
            return 18
        if x <= 44:
            return 17
        return 16

    # Draw golden soundboard & diagonal steel strings inside open rim (x=18..44, y=13..21)
    for x in range(17, 45):
        yb = bentside_y(x)
        yt = 13 if x < 41 else (14 if x < 44 else 15)
        for y in range(yt, yb + 1):
            # Cast-iron gold harp plate + diagonal shimmering silver/gold strings
            diag = (x + y * 2) % 4
            if y == yt:
                c = kuro[0]  # north inner rim shadow
            elif diag == 0:
                c = st[5] if x > 24 else or_[5]  # gleaming diagonal steel/copper bass strings!
            elif (x - 21) % 6 == 0 and y < yb - 1:
                c = or_[5]  # golden harp strut bars
            else:
                c = or_[4] if y < 17 else cha[6]  # warm golden spruce soundboard
            px(img, x, y, c)

    # Glossy black S-curved exterior piano case wall (4px vertical front rim below bentside_y(x))
    for x in range(15, 46):
        yb = bentside_y(x)
        # Top edge bevel of curved piano rim
        px(img, x, yb, kuro[5] if x < 31 else kuro[4])
        for dy in range(1, 5):
            if dy == 4:
                c = kuro[0]
            elif dy == 1:
                c = kuro[2] if x < 34 else kuro[1]
            elif dy == 2 and (20 <= x <= 27 or 37 <= x <= 41):
                c = kuro[3]  # sleek lacquer reflection band along curved case!
            else:
                c = kuro[1] if x < 38 else kuro[0]
            px(img, x, yb + dy, c)
    # Brass rim hinge & lock accent
    px(img, 30, 24, or_[4])

    # 6) Left Keyboard Bed ("흑백 건반"), 3/4 Pinblock Fallboard Housing, & Open Sheet Music Stand ("악보대")
    # 3/4 glossy black pinblock/fallboard top housing overhanging the keyboard (x=14..19, y=13..16)
    fill(img, 14, 13, 19, 16, kuro[2])
    hspan(img, 14, 19, 13, kuro[4])
    hspan(img, 14, 19, 16, kuro[0])
    # Keyboard bed jutting out on left (x=13..18, y=16..25) facing the piano bench!
    fill(img, 13, 16, 18, 25, kuro[1])
    hspan(img, 13, 17, 16, kuro[4])  # north cheek arm top
    # Bright white ivory keys (x=14..15, y=17..23) + black ebony key clusters (x=16..17)!
    for ky in range(17, 24):
        px(img, 14, ky, wh[6] if ky % 2 == 1 else cw[4])
        px(img, 15, ky, wh[5])
        is_black = ky in (17, 19, 21, 22)
        px(img, 16, ky, kuro[0] if is_black else wh[5])
        px(img, 17, ky, kuro[1] if is_black else cw[3])
    # Front cheek arm (y=24..26, x=13..18)
    fill(img, 13, 24, 18, 26, kuro[2])
    hspan(img, 13, 18, 24, kuro[5])
    hspan(img, 13, 18, 26, kuro[0])

    # Sheet-music stand ("악보대") with dark lacquer frame & open 2-page white musical score (x=18..24, y=10..15)
    fill(img, 18, 10, 24, 15, kuro[0])
    hspan(img, 18, 24, 10, kuro[3])
    fill(img, 19, 11, 20, 14, wh[6])
    fill(img, 22, 11, 23, 14, cw[4])
    vspan(img, 21, 11, 14, cw[2])  # center page spine crease
    px(img, 19, 12, kuro[3])
    px(img, 20, 13, kuro[3])
    px(img, 22, 12, kuro[3])
    px(img, 23, 13, kuro[3])
    hspan(img, 18, 24, 15, or_[4])  # brass page ledge

    # 7) Soaring Propped-Open Concert Grand Lid ("받침대로 연 뚜껑", y=2..14, x=16..45)
    # Hinged along the north spine (y=12..13) and tilted high open toward the audience!
    for x in range(16, 45):
        # Wing-shaped lid top contour mirrors the grand piano S-curve!
        if x <= 28:
            y_top = 2 + (x - 16) // 6  # high wide bass wing (y=2..4)
            y_hinge = 12
        elif x <= 36:
            y_top = 4 + ((x - 28) * 3) // 4  # curved S-bentside cutout on raised lid (y=4..10)
            y_hinge = 12
        else:
            y_top = 9 + (x - 36) // 3  # rounded tail wing (y=9..11)
            y_hinge = 13 + (x - 39) // 3

        for y in range(y_top, y_hinge + 1):
            if 18 <= x <= 24 and y >= 10:
                continue  # keep open sheet music stand crisp in front!
            if y == y_top:
                c = kuro[6] if x < 32 else kuro[4]  # crisp gleaming top edge of raised black lid
            elif y == y_hinge:
                c = kuro[0]
            elif (x + y * 2) in (28, 29, 30, 41, 42):
                c = kuro[3]  # diagonal glossy stage-light reflection across open black lid
            elif y == y_top + 1:
                c = kuro[2]
            else:
                c = kuro[1]
            px(img, x, y, c)
    # Left angled edge of open lid + polished lacquer specular glint (not chalky full white)
    line(img, 16, 2, 16, 12, kuro[5])
    line(img, 17, 2, 28, 4, kuro[6])
    hspan(img, 19, 22, 3, wh[5])

    # Gleaming diagonal brass lid prop-stick ("받침대") holding the open lid from the rim!
    line(img, 34, 8, 37, 17, or_[5])
    line(img, 35, 9, 38, 17, or_[3])

    # 8) Vocalist Chrome Stand Microphone ("스탠드 마이크", x=49..54, y=13..33) on right stage
    # Weighted round chrome base in spotlight
    hspan(img, 50, 53, 32, st[5])
    hspan(img, 49, 54, 33, st[3])
    # Vertical chrome stand shaft
    vspan(img, 51, 16, 32, st[6])
    vspan(img, 52, 16, 32, st[2])
    # Angled boom arm & silver condenser microphone head facing singer/piano
    line(img, 49, 14, 53, 17, st[5])
    fill(img, 48, 13, 49, 14, wh[6])  # chrome mesh mic capsule
    px(img, 50, 14, kuro[1])          # mic clip collar

    return img


# ---------------------------------------------------------------------------
# 9 & 10. Basketball Court Keys:
#   mc-in-opus-gym-court-key-e (64x80) — 동쪽 골대 앞 칠한 제한구역·자유투 원·3점 호 바닥 선
#   mc-in-opus-gym-court-key-w (64x80) — 서쪽 골대 앞 칠한 제한구역·자유투 원·3점 호 바닥 선
#   Bespoke D-shaped 3-point court zone silhouette (transparent outside the 3-point arc &
#   baseline so it is never a solid rectangular stamp!), rich varnished honey-maple parquet,
#   varsity blue painted key, rebound lane hash marks, dashed inner / solid outer free-throw
#   circle, restricted no-charge semicircle, and consistent NW lighting on BOTH ends.
# ---------------------------------------------------------------------------
def _build_gym_court_key(east: bool) -> Image.Image:
    w, h = 64, 80
    img = new_canvas(w, h)
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    rd = P["red"]
    cha = P["cha"]

    # Geometry anchor:
    # Hoop center is near the baseline (x_hoop = 56.0 for East, 7.0 for West), cy = 39.5.
    # Baseline is at x = 60..61 (East) or x = 2..3 (West).
    # 3-point arc consists of straight corner-three lines near baseline + sweeping elliptic arc
    # reaching x = 3 (East) or x = 60 (West), spanning y = 2..77.
    cy = 39.5
    x_base_in = 60 if east else 3     # inner edge of 2px white baseline
    x_hoop = 55.5 if east else 7.5
    rx_3pt = 52.5
    ry_3pt = 36.5

    # Key (painted restricted lane) spans 34px from baseline:
    # East: x = 26..60 (free-throw line at x=26..27), y = 24..55
    # West: x = 3..37  (free-throw line at x=36..37), y = 24..55
    key_x0, key_x1 = (26, 60) if east else (3, 37)
    ft_cx = 26.5 if east else 36.5
    key_y0, key_y1 = 24, 55

    def dist_3pt(x: int, y: int) -> float:
        # Straight corner-3 sidelines near baseline (within 12px of baseline)
        if (east and x >= 49) or ((not east) and x <= 14):
            return abs(y - cy) / ry_3pt
        nx = (x - (49.0 if east else 14.0)) / (46.0)
        ny = (y - cy) / ry_3pt
        return math.sqrt(nx * nx + ny * ny)

    # 1) Fill D-shaped 3-point zone with warm varnished gymnasium maple parquet + 2px white 3-point arc
    for y in range(1, 79):
        if east and (x_lim_check := True):
            pass
        for x in range(1, 63):
            # Outside baseline -> transparent (with 1px varnish bevel just outside baseline)
            if east and x > 62:
                continue
            if (not east) and x < 1:
                continue
            if (east and x == 62) or ((not east) and x == 1):
                if 2 <= y <= 77:
                    px(img, x, y, cha[3])
                continue

            d3 = dist_3pt(x, y)
            if d3 > 1.035:
                continue
            if d3 > 1.00:
                # Outer varnish edge bevel along curved 3-point silhouette
                px(img, x, y, cha[3])
            elif d3 >= 0.945:
                # Crisp 2px white 3-point line (straight corner-3 + sweeping arc!)
                px(img, x, y, wh[6] if (x + y < 70) else wh[5])
            else:
                # Honey-maple parquet floor planks inside the 3-point arc
                px(img, x, y, _maple_plank_color(x, y))

    # 2) Royal-blue painted restricted area ("칠한 제한구역" — The Key / Paint)
    for y in range(key_y0 + 2, key_y1 - 1):
        for x in range(key_x0 + 2, key_x1):
            seam = (y % 3 == 0)
            # Consistent NW -> SE gymnasium ceiling sheen (NOT mirrored!)
            sheen = ((x + y) % 19 in (0, 1, 2))
            if seam:
                c = bl[2]
            elif sheen:
                c = bl[4]
            else:
                c = bl[3]
            px(img, x, y, c)

    # Varsity red inner trim accent along baseline end of key
    trim_x0, trim_x1 = (58, 59) if east else (4, 5)
    fill(img, trim_x0, key_y0 + 2, trim_x1, key_y1 - 2, rd[3])

    # 3) No-charge restricted semicircle + hoop ring target mark in front of basket
    for y in range(30, 50):
        for x in range(2, 62):
            if east and x > 56:
                continue
            if (not east) and x < 7:
                continue
            rn = math.sqrt(((x - x_hoop) / 8.0) ** 2 + ((y - cy) / 8.5) ** 2)
            if 0.84 <= rn <= 1.02:
                px(img, x, y, wh[5])
    # Painted basket alignment tee & hoop marker
    hx_i = int(round(x_hoop))
    vspan(img, hx_i, 38, 41, wh[6])
    px(img, hx_i + (2 if east else -2), 39, rd[4])
    px(img, hx_i + (2 if east else -2), 40, rd[4])

    # 4) Crisp 2px white key lane boundaries, free-throw line, and rebound lane hash ticks!
    # North & south lane lines
    fill(img, key_x0, key_y0, key_x1, key_y0 + 1, wh[6])
    fill(img, key_x0, key_y1 - 1, key_x1, key_y1, wh[5])
    # Free-throw line
    if east:
        fill(img, key_x0, key_y0, key_x0 + 1, key_y1, wh[6])
        hash_xs = [34, 41, 48, 52]
    else:
        fill(img, key_x1 - 1, key_y0, key_x1, key_y1, wh[6])
        hash_xs = [11, 15, 22, 29]

    # Rebound block & lane hash marks outside north/south key borders
    for idx, hx in enumerate(hash_xs):
        w_tick = 2 if idx == 3 else 1  # wider low-post neutral-zone block near basket!
        fill(img, hx, key_y0 - 2, hx + w_tick - 1, key_y0 - 1, wh[6])
        fill(img, hx, key_y1 + 1, hx + w_tick - 1, key_y1 + 2, wh[5])

    # 5) Free-throw circle ("자유투 원"):
    #    Solid white semicircle extending toward center court; dashed white semicircle inside the painted key!
    rx_ft, ry_ft = 12.5, 13.5
    for y in range(24, 56):
        for x in range(8, 56):
            ang = math.atan2(y - cy, x - ft_cx)
            rf = math.sqrt(((x - ft_cx) / rx_ft) ** 2 + ((y - cy) / ry_ft) ** 2)
            if 0.88 <= rf <= 1.03:
                in_key = (x > ft_cx) if east else (x < ft_cx)
                if not in_key:
                    px(img, x, y, wh[6] if y < 40 else cw[5])
                else:
                    # Authentic dashed semicircle inside the key
                    deg = int((ang + math.pi) * 180.0 / math.pi)
                    if (deg // 16) % 2 == 0:
                        px(img, x, y, wh[5])

    # 6) Crisp 2px white Baseline spanning flush with corner-3 lines (y=3..76)
    bx0 = 60 if east else 2
    for y in range(3, 77):
        px(img, bx0, y, wh[6])
        px(img, bx0 + 1, y, wh[5])

    return img


def build_gym_court_key_e() -> Image.Image:
    return _build_gym_court_key(east=True)


def build_gym_court_key_w() -> Image.Image:
    return _build_gym_court_key(east=False)


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------
BUILDERS = {
    "mc-in-opus-train-longseat-n": (48, 32, build_train_longseat_n),
    "mc-in-opus-dept-atrium-fountain": (48, 48, build_dept_atrium_fountain),
    "mc-in-opus-escalator-pair-down": (48, 48, build_escalator_pair_down),
    "mc-in-opus-escalator-pair-up": (48, 48, build_escalator_pair_up),
    "mc-in-opus-gym-center-circle": (48, 48, build_gym_center_circle),
    "mc-in-opus-mart-produce-island": (48, 48, build_mart_produce_island),
    "mc-in-opus-subway-track-pit": (64, 32, build_subway_track_pit),
    "mc-in-opus-restaurant-piano-stage": (64, 48, build_restaurant_piano_stage),
    "mc-in-opus-gym-court-key-e": (64, 80, build_gym_court_key_e),
    "mc-in-opus-gym-court-key-w": (64, 80, build_gym_court_key_w),
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for item_id, (exp_w, exp_h, fn) in BUILDERS.items():
        img = fn()
        assert img.size == (exp_w, exp_h), f"{item_id}: expected {(exp_w, exp_h)}, got {img.size}"
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path, format="PNG")
        print(f"Wrote {out_path.name} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
