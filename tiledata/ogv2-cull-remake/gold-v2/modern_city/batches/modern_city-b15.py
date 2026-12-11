#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel art generator for micro-batch modern_city-b15 (10 items).

Palette: harness/object-gen-v2/palettes/hunter-gate.json (strictly locked, binary alpha, zero #000000).
All 10 items are individually hand-crafted at 32x32 (2x2 tiles) with distinct 3/4 geometry and zero shared box templates.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b15_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            hs = h.lstrip("#")
            r = int(hs[0:2], 16)
            g = int(hs[2:4], 16)
            b = int(hs[4:6], 16)
            if (r, g, b) == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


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


def slab(img: Image.Image, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, c)


# ---------------------------------------------------------------------------
# 1. mc-in-r10-home-shoe-cabinet (32x32)
# 루버 문 나무 신발장, 위에 열쇠 접시와 작은 화분.
# ---------------------------------------------------------------------------
def draw_home_shoe_cabinet(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    im = new_canvas(32, 32)
    cha = R["cha"]
    dw = R["darkwood"]
    aka = R["aka"]
    fol = R["foliage"]
    grn = R["green"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    org = R["orange"]
    red = R["red"]
    blu = R["blue"]
    asp = R["asphalt"]

    # Ground contact shadow (shifted right-down from upper-left light)
    hspan(im, 4, 29, 29, asp[0])
    hspan(im, 5, 29, 30, asp[1])

    # Open lower shoe alcove & tapered wooden legs (y=25..29)
    slab(im, 5, 25, 26, 28, dw[0])
    hspan(im, 6, 25, 28, cha[2])  # lower shoe rack bar
    # Legs (left & right front + hinted back legs)
    slab(im, 4, 25, 5, 29, cha[3])
    vspan(im, 3, 25, 29, dw[1])
    vspan(im, 6, 26, 29, dw[1])
    slab(im, 26, 25, 27, 29, cha[2])
    vspan(im, 25, 26, 29, dw[1])
    vspan(im, 28, 25, 29, dw[0])

    # Tucked shoes on bottom alcove shelf (red/white sneakers & navy loafers)
    slab(im, 8, 26, 10, 27, red[3])
    hspan(im, 8, 10, 28, wh[5])
    px(im, 9, 26, wh[6])
    slab(im, 11, 26, 13, 27, red[2])
    hspan(im, 11, 13, 28, wh[4])
    px(im, 12, 26, wh[5])

    slab(im, 17, 26, 19, 27, blu[3])
    hspan(im, 17, 19, 28, cha[4])
    px(im, 18, 26, blu[4])
    slab(im, 20, 26, 22, 27, blu[2])
    hspan(im, 20, 22, 28, cha[3])

    # Main wooden cabinet carcass outline & 3/4 top deck (y=7..12 = 6px top plane)
    hspan(im, 3, 28, 6, dw[1])
    slab(im, 3, 7, 28, 11, cha[5])
    hspan(im, 4, 27, 7, cha[6])
    hspan(im, 4, 27, 9, cha[4])
    px(im, 13, 8, cha[6])
    px(im, 14, 8, cha[6])
    px(im, 23, 10, cha[6])
    # Crisp 1px front top bevel & 1px under-lip eave shadow
    hspan(im, 3, 28, 12, cha[7])
    px(im, 3, 12, cha[4])
    px(im, 28, 12, cha[4])
    hspan(im, 3, 28, 13, cha[1])

    # Vertical cabinet outer stiles
    vspan(im, 2, 7, 25, dw[1])
    vspan(im, 3, 13, 25, cha[4])
    vspan(im, 28, 13, 25, cha[2])
    vspan(im, 29, 7, 25, dw[0])
    hspan(im, 3, 28, 25, dw[1])

    # Front face: two louvered doors (left x=4..15, right x=16..27, y=14..24)
    vspan(im, 15, 14, 24, dw[1])
    vspan(im, 16, 14, 24, cha[2])
    slab(im, 4, 14, 14, 24, cha[4])
    slab(im, 17, 14, 27, 24, cha[3])
    hspan(im, 4, 14, 14, cha[5])
    hspan(im, 17, 27, 14, cha[4])
    for sy in (16, 18, 20, 22):
        hspan(im, 6, 12, sy, cha[2])
        hspan(im, 6, 12, sy + 1, cha[6])
        hspan(im, 19, 25, sy, cha[1])
        hspan(im, 19, 25, sy + 1, cha[5])
    for dx in (5, 13, 18, 26):
        vspan(im, dx, 15, 23, cha[2])
    # Brushed steel vertical door pulls
    vspan(im, 13, 17, 20, st[5])
    px(im, 13, 17, st[6])
    vspan(im, 18, 17, 20, st[4])
    px(im, 18, 17, st[6])

    # Top prop 1: Small potted plant on left (x=6..13, y=2..10)
    hspan(im, 8, 13, 10, cha[3])
    # Crisp terracotta pot rim & body (y=6..10)
    px(im, 6, 6, dw[2])
    hspan(im, 7, 12, 6, aka[5])
    px(im, 7, 6, aka[6])
    px(im, 8, 6, aka[6])
    px(im, 12, 6, aka[3])
    px(im, 13, 6, dw[2])
    vspan(im, 7, 7, 9, aka[2])
    slab(im, 8, 7, 11, 9, aka[4])
    vspan(im, 8, 7, 9, aka[5])
    vspan(im, 11, 7, 9, aka[2])
    vspan(im, 12, 7, 9, dw[2])
    hspan(im, 8, 11, 10, aka[1])
    # Clustered leaves sprouting upward (y=2..5)
    px(im, 8, 5, fol[1])
    px(im, 9, 5, fol[2])
    px(im, 10, 5, fol[3])
    px(im, 11, 5, fol[1])
    px(im, 7, 4, fol[4])
    px(im, 8, 4, grn[4])
    px(im, 9, 4, fol[3])
    px(im, 10, 4, fol[5])
    px(im, 11, 4, fol[4])
    px(im, 12, 4, fol[2])
    px(im, 6, 3, grn[4])
    px(im, 7, 3, grn[5])
    px(im, 9, 3, fol[5])
    px(im, 10, 3, fol[6])
    px(im, 12, 3, fol[4])
    px(im, 8, 2, grn[5])
    px(im, 9, 2, fol[6])
    px(im, 11, 2, fol[5])

    # Top prop 2: Ceramic key dish with brass key & red fob on right (x=16..25, y=7..10)
    hspan(im, 17, 25, 11, cha[3])
    hspan(im, 17, 24, 7, wh[5])
    hspan(im, 16, 25, 8, wh[6])
    hspan(im, 16, 25, 9, cw[3])
    hspan(im, 17, 24, 10, cw[1])
    hspan(im, 18, 23, 8, cw[3])
    hspan(im, 18, 23, 9, cw[4])
    px(im, 18, 8, red[3])
    px(im, 19, 8, red[4])
    px(im, 20, 8, org[5])
    px(im, 21, 8, org[4])
    px(im, 22, 8, org[5])
    px(im, 22, 9, org[4])

    return im


# ---------------------------------------------------------------------------
# 2. mc-in-r10-home-sink-counter (32x32)
# 스테인리스 개수대와 수도꼭지, 접시·컵을 세운 식기건조대, 아래 찬장.
# ---------------------------------------------------------------------------
def draw_home_sink_counter(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    im = new_canvas(32, 32)
    st = R["steel"]
    kuro = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    blu = R["blue"]
    teal = R["teal"]
    pnk = R["pink"]
    org = R["orange"]
    grn = R["green"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Ground shadow & recessed toe-kick (y=28..30)
    hspan(im, 3, 29, 30, asp[0])
    slab(im, 3, 28, 28, 29, kuro[1])
    hspan(im, 4, 27, 29, kuro[0])

    # Backsplash lip along back edge (y=4..5)
    hspan(im, 2, 29, 4, st[2])
    hspan(im, 3, 28, 5, cw[5])
    vspan(im, 2, 5, 13, st[1])
    vspan(im, 29, 5, 13, st[0])

    # Deep 3/4 stainless steel countertop (y=6..12 = 7px top plane + y=13 front bullnose)
    slab(im, 3, 6, 28, 12, st[5])
    hspan(im, 3, 28, 6, st[6])
    hspan(im, 4, 14, 11, st[6])
    px(im, 15, 8, st[6])
    px(im, 15, 9, st[6])
    hspan(im, 2, 29, 13, st[6])
    px(im, 2, 13, st[3])
    px(im, 29, 13, st[2])
    hspan(im, 2, 29, 14, st[1])

    # Right side: Recessed stainless sink basin (x=16..26, y=7..12)
    hspan(im, 16, 26, 7, st[1])
    hspan(im, 16, 26, 8, st[2])   # visible 3/4 inner back wall
    hspan(im, 16, 26, 9, st[3])
    slab(im, 16, 10, 26, 11, st[4])
    vspan(im, 16, 7, 11, st[1])
    vspan(im, 26, 7, 11, st[3])
    hspan(im, 16, 26, 12, st[6])  # bright front rim of basin
    px(im, 21, 10, kuro[1])       # drain strainer
    px(im, 22, 10, st[2])
    px(im, 18, 10, gl[5])
    px(im, 19, 11, gl[6])
    # Green/orange sponge at corner of basin
    px(im, 15, 10, grn[3])
    px(im, 15, 11, org[5])

    # Gooseneck chrome faucet arching above sink (x=19..23, y=1..6)
    vspan(im, 22, 2, 6, st[5])
    vspan(im, 23, 3, 6, st[2])
    px(im, 20, 1, st[6])
    px(im, 21, 1, st[6])
    px(im, 22, 1, st[5])
    px(im, 19, 2, st[6])
    px(im, 19, 3, st[4])
    px(im, 19, 4, gl[6])  # water drop
    px(im, 24, 5, st[6])  # mixer lever

    # Dish soap pump bottle on right rear corner (x=26..27, y=3..7)
    px(im, 25, 3, wh[6])
    px(im, 26, 3, wh[6])
    px(im, 27, 3, cw[3])
    slab(im, 26, 4, 27, 6, blu[4])
    vspan(im, 26, 4, 6, blu[5])
    hspan(im, 26, 27, 7, blu[2])

    # Left side: Wire dish-drying rack with curved round plates & mugs (x=4..14, y=3..11)
    slab(im, 4, 8, 14, 11, st[3])
    hspan(im, 4, 14, 11, st[2])
    # Curved upright ceramic plates (staggered disc profiles, not flat sticks!)
    # Plate 1 (white dinner plate, x=5..6, y=3..9)
    vspan(im, 5, 4, 9, wh[6])
    vspan(im, 6, 3, 9, cw[4])
    px(im, 5, 3, wh[5])
    # Plate 2 (blue-rimmed plate, x=7..8, y=3..9)
    vspan(im, 7, 4, 9, wh[6])
    vspan(im, 8, 3, 9, blu[4])
    px(im, 7, 3, blu[5])
    # Plate 3 (smaller side saucer, x=9..10, y=5..9)
    vspan(im, 9, 5, 9, wh[6])
    vspan(im, 10, 5, 9, cw[3])
    # Two inverted cups on drying pegs (x=11..13)
    slab(im, 11, 5, 12, 8, pnk[4])
    px(im, 11, 5, pnk[5])
    slab(im, 12, 7, 13, 10, teal[4])
    px(im, 12, 7, teal[5])
    # Wire basket side rails & lower retainer wire
    vspan(im, 4, 6, 11, st[4])
    vspan(im, 14, 6, 11, st[2])
    hspan(im, 4, 14, 10, st[5])

    # Lower cabinet body (y=15..27)
    vspan(im, 2, 14, 27, st[1])
    vspan(im, 29, 14, 27, st[0])
    slab(im, 3, 15, 15, 26, cw[4])
    slab(im, 16, 15, 28, 26, cw[3])
    vspan(im, 15, 15, 26, st[2])
    slab(im, 5, 18, 13, 24, cw[3])
    hspan(im, 5, 13, 18, cw[2])
    hspan(im, 5, 13, 24, cw[5])
    slab(im, 18, 18, 26, 24, cw[2])
    hspan(im, 18, 26, 18, cw[1])
    hspan(im, 18, 26, 24, cw[4])
    hspan(im, 3, 28, 27, cha[3])
    hspan(im, 10, 13, 16, st[5])
    hspan(im, 18, 21, 16, st[5])
    # Striped teal & white dish towel hanging on left rail (x=5..8, y=16..23)
    hspan(im, 4, 9, 16, st[4])
    slab(im, 5, 17, 8, 22, wh[5])
    vspan(im, 5, 17, 22, wh[6])
    vspan(im, 8, 17, 22, cw[3])
    hspan(im, 5, 8, 19, teal[3])
    hspan(im, 5, 8, 21, teal[3])
    hspan(im, 5, 8, 23, cw[2])

    return im


# ---------------------------------------------------------------------------
# 3. mc-in-r10-home-vanity-sink (32x32)
# 나무 수납장 위 흰 세면기, 선반 달린 거울, 칫솔 컵과 비누.
# ---------------------------------------------------------------------------
def draw_home_vanity_sink(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    im = new_canvas(32, 32)
    cha = R["cha"]
    dw = R["darkwood"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    st = R["steel"]
    blu = R["blue"]
    pnk = R["pink"]
    red = R["red"]
    grn = R["green"]
    asp = R["asphalt"]

    # Ground shadow & short cabinet legs (y=28..30)
    hspan(im, 5, 28, 30, asp[0])
    hspan(im, 6, 27, 29, asp[1])
    slab(im, 5, 27, 6, 29, cha[3])
    vspan(im, 4, 27, 29, dw[1])
    slab(im, 25, 27, 26, 29, cha[2])
    vspan(im, 27, 27, 29, dw[0])

    # Upper wall mirror with wooden frame & integrated shelf (x=7..24, y=1..12)
    slab(im, 7, 1, 24, 11, dw[1])
    hspan(im, 8, 23, 1, cha[5])
    vspan(im, 8, 2, 10, cha[5])
    vspan(im, 23, 2, 10, cha[3])
    slab(im, 9, 2, 22, 10, gl[4])
    hspan(im, 9, 22, 2, gl[2])
    vspan(im, 9, 2, 10, gl[3])
    for d in range(6):
        px(im, 11 + d, 8 - d, gl[6])
        px(im, 12 + d, 8 - d, wh[6])
        if d < 4:
            px(im, 16 + d, 8 - d, gl[5])
    hspan(im, 13, 18, 9, gl[3])
    hspan(im, 14, 17, 10, cw[4])

    # Mirror bottom ledge shelf (x=6..25, y=11..12)
    hspan(im, 6, 25, 11, cha[6])
    hspan(im, 6, 25, 12, cha[3])
    px(im, 6, 11, dw[1])
    px(im, 25, 11, dw[1])

    # Toothbrush cup on left shelf (x=8..10, y=6..10)
    px(im, 8, 6, red[4])
    px(im, 9, 7, wh[6])
    px(im, 11, 6, grn[4])
    px(im, 10, 7, wh[6])
    slab(im, 8, 8, 10, 10, blu[4])
    vspan(im, 8, 8, 10, blu[5])
    vspan(im, 10, 8, 10, blu[2])

    # Small lotion bottle on right shelf (x=21..22, y=7..10)
    px(im, 21, 7, st[5])
    slab(im, 21, 8, 22, 10, wh[5])
    px(im, 21, 9, pnk[4])

    # Lower wooden vanity cabinet 3/4 top plane (x=4..27, y=14..19 = 6px deep counter)
    hspan(im, 4, 27, 13, dw[1])
    slab(im, 4, 14, 27, 19, cha[5])
    hspan(im, 5, 26, 14, cha[6])
    vspan(im, 3, 14, 27, dw[1])
    vspan(im, 28, 14, 27, dw[0])
    hspan(im, 4, 27, 20, cha[7])
    hspan(im, 4, 27, 21, cha[2])

    # Sculpted white porcelain washbasin embedded in 3/4 counter (x=8..22, y=13..20)
    hspan(im, 9, 21, 13, cw[3])
    slab(im, 8, 14, 22, 19, wh[6])
    px(im, 8, 14, cw[3])
    px(im, 22, 14, cw[3])
    px(im, 8, 19, cw[4])
    px(im, 22, 19, cw[4])
    hspan(im, 9, 21, 20, cw[4])
    hspan(im, 10, 20, 15, cw[2])
    hspan(im, 10, 20, 16, cw[3])
    slab(im, 10, 17, 20, 18, wh[5])
    px(im, 15, 17, st[3])
    px(im, 12, 18, gl[6])
    # Curved chrome single-lever basin faucet (x=14..16, y=11..15)
    px(im, 15, 11, st[6])
    px(im, 14, 12, st[6])
    vspan(im, 15, 12, 14, st[5])
    vspan(im, 16, 12, 14, st[3])
    px(im, 15, 15, st[3])

    # Pink soap bar on white dish on right counter corner (x=24..26, y=17..18)
    hspan(im, 24, 26, 18, wh[5])
    hspan(im, 24, 26, 17, pnk[4])
    px(im, 24, 17, pnk[5])

    # Wooden vanity front doors (x=4..27, y=22..27)
    slab(im, 4, 22, 15, 26, cha[4])
    slab(im, 16, 22, 27, 26, cha[3])
    vspan(im, 15, 22, 26, dw[1])
    hspan(im, 4, 27, 27, dw[1])
    for vx in (6, 8, 10, 12):
        vspan(im, vx, 23, 25, cha[5])
        vspan(im, vx + 1, 23, 25, cha[2])
    for vx in (18, 20, 22, 24):
        vspan(im, vx, 23, 25, cha[4])
        vspan(im, vx + 1, 23, 25, cha[1])
    px(im, 13, 23, st[6])
    px(im, 17, 23, st[5])

    return im


# ---------------------------------------------------------------------------
# 4. mc-in-r10-home-wall-ac (32x32)
# 흰 실내기·루버·파란 상태 등. (kind: hang, place: roof)
# ---------------------------------------------------------------------------
def draw_home_wall_ac(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    im = new_canvas(32, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    kuro = R["kuro"]
    blu = R["blue"]
    gl = R["glass"]
    ink = R["ink"]

    # Crisp 1px wall drop shadow beneath unit
    hspan(im, 4, 27, 23, ink[0])

    # Rounded aerodynamic outer contour of split AC unit (x=2..28, y=7..22)
    hspan(im, 4, 26, 6, st[2])
    px(im, 3, 7, st[2])
    px(im, 27, 7, st[2])
    vspan(im, 2, 8, 20, st[2])
    vspan(im, 28, 8, 20, st[1])
    px(im, 3, 21, st[1])
    px(im, 27, 21, st[1])
    hspan(im, 4, 26, 22, st[1])

    # Seamless right-side insulated refrigerant duct cover exiting right end (x=27..30, y=17..20)
    hspan(im, 28, 30, 17, st[2])
    hspan(im, 27, 30, 18, wh[5])
    hspan(im, 27, 30, 19, cw[3])
    hspan(im, 28, 30, 20, st[1])
    vspan(im, 30, 18, 19, cw[2])

    # 3/4 Top intake grille plane (y=7..11 = 5px visible top depth!)
    slab(im, 4, 7, 26, 11, cw[4])
    vspan(im, 3, 8, 11, cw[4])
    vspan(im, 27, 8, 11, cw[2])
    hspan(im, 4, 26, 7, wh[5])
    for gx in range(6, 25, 3):
        hspan(im, gx, gx + 1, 8, cw[2])
        hspan(im, gx, gx + 1, 10, cw[2])

    # Rounded top-front crown highlight ridge (y=12)
    hspan(im, 3, 27, 12, wh[6])
    px(im, 3, 12, wh[5])
    px(im, 27, 12, cw[4])

    # Curved gloss-white front fascia panel (y=13..17)
    slab(im, 3, 13, 27, 16, wh[5])
    hspan(im, 4, 25, 13, wh[6])
    vspan(im, 3, 13, 17, wh[6])
    vspan(im, 27, 13, 17, cw[3])
    hspan(im, 4, 26, 17, cw[3])
    # Center silver brand badge
    hspan(im, 13, 16, 15, st[4])
    # Right digital LED display bezel with glowing blue status light (x=20..25, y=14..16)
    slab(im, 20, 14, 25, 16, kuro[1])
    px(im, 21, 15, blu[5])
    px(im, 22, 15, gl[6])
    px(im, 23, 15, blu[5])
    px(im, 24, 15, blu[4])

    # Bottom motorized air outlet cavity & dual swing louver blades (y=18..21)
    slab(im, 4, 18, 26, 21, kuro[1])
    vspan(im, 3, 18, 20, cw[3])
    vspan(im, 27, 18, 20, cw[2])
    for fx in range(6, 25, 3):
        px(im, fx, 18, st[2])
    hspan(im, 4, 26, 19, wh[5])
    hspan(im, 5, 25, 21, cw[4])

    return im


# ---------------------------------------------------------------------------
# 5. mc-in-r10-konbini-magazine-rack (32x32)
# 창가 기울어진 선반에 색색 잡지 표지와 만화책.
# ---------------------------------------------------------------------------
def draw_konbini_magazine_rack(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    im = new_canvas(32, 32)
    st = R["steel"]
    kuro = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    red = R["red"]
    blu = R["blue"]
    org = R["orange"]
    grn = R["green"]
    pnk = R["pink"]
    cha = R["cha"]
    teal = R["teal"]
    asp = R["asphalt"]

    # Ground shadow & sturdy left/right retail fixture support feet (non-boxy stepped base!)
    hspan(im, 3, 29, 30, asp[0])
    slab(im, 3, 28, 6, 29, kuro[2])
    px(im, 4, 28, st[4])
    slab(im, 25, 28, 28, 29, kuro[1])
    px(im, 26, 28, st[3])
    hspan(im, 7, 24, 29, asp[1])

    # Top konbini POP category signboard ("NEW / MAGAZINE") breaking top silhouette (x=7..24, y=1..5)
    slab(im, 7, 1, 21, 5, kuro[1])
    slab(im, 8, 2, 20, 4, grn[3])
    hspan(im, 8, 20, 2, grn[4])
    for lx in (10, 12, 14, 16, 18):
        px(im, lx, 3, wh[6])
    # Yellow/red "NEW!" promo flag popping up on right (x=22..26, y=2..5)
    slab(im, 22, 2, 26, 5, red[3])
    slab(im, 23, 2, 25, 4, org[5])
    px(im, 24, 3, red[3])

    # 3/4 Top metal shelf canopy (x=3..28, y=5..9 = 5px top plane)
    hspan(im, 3, 28, 5, kuro[1])
    slab(im, 3, 6, 28, 8, st[4])
    hspan(im, 4, 27, 6, st[5])
    # Re-anchor POP signs cleanly onto top plane at y=5..6
    hspan(im, 8, 20, 5, kuro[1])
    hspan(im, 22, 26, 5, red[2])
    # Front lip of top canopy (y=9)
    hspan(im, 3, 28, 9, st[6])

    # Vertical steel side cheek plates (orthographic vertical outer edges x=2..3, x=28..29)
    vspan(im, 2, 6, 28, kuro[1])
    vspan(im, 3, 9, 27, st[4])
    vspan(im, 28, 9, 27, st[2])
    vspan(im, 29, 6, 28, kuro[0])

    # Dark slanted rack interior backing
    slab(im, 4, 10, 27, 25, kuro[1])

    # Tier 1 slanted magazine row (y=10..15): 5 separated covers with 1px dark gaps & varied heights
    mags_t1 = [
        (4, 7, 10, red[3], red[4], wh[6], cha[7]),     # Red fashion weekly
        (9, 12, 11, blu[3], blu[4], org[5], wh[5]),    # Blue sports mag
        (14, 17, 10, org[3], org[4], wh[6], kuro[2]),  # Orange hobby digest
        (19, 22, 11, teal[2], teal[4], wh[6], pnk[4]), # Teal lifestyle mag
        (24, 27, 10, pnk[3], pnk[4], wh[6], wh[5]),    # Pink idol special
    ]
    for x0, x1, y_top, c_dark, c_mid, c_head, c_art in mags_t1:
        slab(im, x0, y_top, x1, 15, c_mid)
        vspan(im, x1, y_top, 15, c_dark)
        hspan(im, x0, x1 - 1, y_top, c_head)
        slab(im, x0 + 1, y_top + 2, x1 - 1, y_top + 3, c_art)
    hspan(im, 4, 27, 14, st[6])  # chrome retainer bar
    hspan(im, 4, 27, 15, kuro[0])

    # Tier 2 slanted comic anthology / manga row (y=16..21)
    mags_t2 = [
        (4, 7, 16, org[4], org[5], red[3]),
        (9, 12, 17, cw[3], wh[5], blu[3]),
        (14, 17, 16, grn[3], grn[4], wh[6]),
        (19, 22, 16, red[2], red[4], org[5]),
        (24, 27, 17, blu[2], blu[4], wh[6]),
    ]
    for x0, x1, y_top, c_dark, c_mid, c_acc in mags_t2:
        slab(im, x0, y_top, x1, 21, c_mid)
        vspan(im, x1, y_top, 21, c_dark)
        hspan(im, x0, x1 - 1, y_top, c_acc)
        px(im, x0 + 1, y_top + 2, wh[6])
        px(im, x0 + 2, y_top + 2, c_acc)
    hspan(im, 4, 27, 20, st[6])
    hspan(im, 4, 27, 21, kuro[0])

    # Tier 3 deep lower 3/4 flat-stack manga & newspaper deck (y=22..26)
    slab(im, 4, 22, 27, 26, st[2])
    stacks = [
        (4, 9, blu[4], wh[5]),
        (10, 15, red[4], wh[6]),
        (16, 21, cha[6], wh[5]),
        (22, 27, teal[4], cw[4]),
    ]
    for x0, x1, cov, pages in stacks:
        slab(im, x0, 22, x1 - 1, 24, cov)
        px(im, x0 + 1, 23, wh[6])
        hspan(im, x0, x1 - 1, 25, pages)
        hspan(im, x0, x1 - 1, 26, cw[3])

    # Front chrome bumper rail (y=27)
    hspan(im, 3, 28, 27, st[5])

    return im


# ---------------------------------------------------------------------------
# 6. mc-in-r10-mart-bread-rack (32x32)
# 철망 선반 세 단에 식빵·번 봉지.
# ---------------------------------------------------------------------------
def draw_mart_bread_rack(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    im = new_canvas(32, 32)
    st = R["steel"]
    kuro = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    soil = R["soil"]
    wh = R["white"]
    gl = R["glass"]
    org = R["orange"]
    red = R["red"]
    blu = R["blue"]
    grn = R["green"]
    asp = R["asphalt"]

    # Ground shadow & 4 caster wheels with open air gap underneath
    hspan(im, 4, 28, 30, asp[0])
    for wx in (4, 26):
        slab(im, wx, 28, wx + 1, 30, kuro[1])
        px(im, wx, 28, st[4])
    px(im, 7, 27, kuro[2])
    px(im, 24, 27, kuro[2])

    # Warm bakery header sign board perched on top (x=6..25, y=1..5)
    slab(im, 6, 1, 25, 5, cha[2])
    hspan(im, 7, 24, 1, cha[5])
    slab(im, 7, 2, 24, 4, cha[3])
    slab(im, 9, 2, 12, 4, org[4])
    px(im, 10, 2, org[5])
    px(im, 11, 2, cha[7])
    for lx in (15, 17, 19, 21, 23):
        px(im, lx, 3, wh[6])

    # Open tubular chrome corner posts
    vspan(im, 5, 5, 26, st[2])
    vspan(im, 26, 5, 26, st[1])
    vspan(im, 3, 5, 28, st[5])
    vspan(im, 4, 5, 28, st[2])
    vspan(im, 27, 5, 28, st[3])
    vspan(im, 28, 5, 28, st[1])

    # Top wire shelf cap in 3/4 perspective (y=6..8)
    slab(im, 4, 6, 27, 8, st[3])
    for gx in range(5, 27, 2):
        vspan(im, gx, 6, 8, kuro[2])
    hspan(im, 3, 28, 8, st[5])

    # --- Shelf 1 (y=8..13): Bagged sliced Pullman bread loaves (식빵) ---
    slab(im, 5, 10, 26, 12, kuro[2])
    loaves = [
        (5, 9, blu[4]),
        (11, 15, red[4]),
        (17, 21, blu[4]),
        (22, 26, grn[4]),
    ]
    for x0, x1, clip_c in loaves:
        px(im, x0 + 1, 7, wh[6])
        px(im, x0 + 3, 7, gl[6])
        px(im, x0 + 2, 8, clip_c)
        hspan(im, x0, x1, 9, cha[6])
        slab(im, x0, 10, x1, 12, wh[5])
        vspan(im, x0, 9, 12, cha[5])
        vspan(im, x1, 9, 12, cha[4])
        px(im, x0 + 2, 11, wh[6])
    hspan(im, 4, 27, 13, st[6])
    for tx in (7, 13, 19, 24):
        px(im, tx, 13, org[5])
        px(im, tx + 1, 13, wh[6])

    # --- Shelf 2 (y=15..19): Packaged round buns, melon-pan & cream rolls ---
    slab(im, 5, 16, 26, 18, kuro[2])
    buns = [
        (5, 9, cha[6], cha[7], red[4]),
        (11, 15, aka[6], aka[7], grn[4]),
        (16, 20, cha[5], org[5], blu[4]),
        (22, 26, cha[6], cha[7], red[3]),
    ]
    for x0, x1, c_base, c_hi, lbl in buns:
        px(im, x0, 15, gl[6])
        px(im, x1, 15, wh[6])
        slab(im, x0, 16, x1, 18, c_base)
        px(im, x0 + 1, 16, c_hi)
        px(im, x1 - 1, 16, c_hi)
        px(im, x0 + 2, 17, lbl)
        px(im, x0 + 2, 18, wh[6])
    hspan(im, 4, 27, 19, st[6])
    for tx in (7, 13, 18, 24):
        px(im, tx, 19, org[5])

    # --- Shelf 3 (y=21..26): Baguettes, chocolate pastries & brioche multipack ---
    slab(im, 5, 22, 26, 25, kuro[2])
    px(im, 6, 20, cha[6])
    px(im, 7, 20, cha[7])
    px(im, 9, 20, cha[5])
    slab(im, 5, 21, 10, 23, cha[6])
    px(im, 7, 22, cha[7])
    slab(im, 5, 24, 10, 25, aka[6])
    px(im, 8, 24, wh[6])

    slab(im, 12, 21, 18, 25, soil[2])
    hspan(im, 13, 17, 21, cha[6])
    px(im, 14, 22, soil[1])
    px(im, 16, 22, soil[1])
    px(im, 15, 23, red[4])
    px(im, 12, 21, gl[6])
    px(im, 18, 24, wh[6])

    px(im, 23, 20, org[5])
    slab(im, 20, 21, 26, 25, org[4])
    hspan(im, 21, 25, 21, org[5])
    slab(im, 21, 23, 25, 24, wh[5])
    px(im, 23, 23, blu[4])

    hspan(im, 4, 27, 26, st[5])
    hspan(im, 4, 27, 27, st[2])

    return im


# ---------------------------------------------------------------------------
# 7. mc-in-r10-mart-cake-showcase (32x32)
# 나무 받침 유리 진열장 두 단에 홀케이크와 조각 케이크.
# ---------------------------------------------------------------------------
def draw_mart_cake_showcase(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    im = new_canvas(32, 32)
    cha = R["cha"]
    dw = R["darkwood"]
    soil = R["soil"]
    st = R["steel"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    red = R["red"]
    pnk = R["pink"]
    org = R["orange"]
    fol = R["foliage"]
    asp = R["asphalt"]

    # Ground shadow & dark plinth base (y=28..30)
    hspan(im, 3, 29, 30, asp[0])
    slab(im, 3, 28, 28, 29, dw[0])

    # 3/4 Glass & brushed-steel vitrine top deck (x=2..29, y=4..9 = 6px top plane!)
    hspan(im, 3, 28, 4, st[2])
    slab(im, 3, 5, 28, 8, gl[4])
    # Top props resting on glass deck: menu stand (left) & ribboned patisserie box (right)
    slab(im, 5, 2, 8, 6, dw[1])
    px(im, 6, 3, org[5])
    px(im, 7, 3, wh[6])
    px(im, 6, 4, wh[5])
    slab(im, 21, 2, 26, 6, wh[5])
    hspan(im, 21, 26, 2, wh[6])
    vspan(im, 23, 2, 6, pnk[4])
    hspan(im, 21, 26, 4, pnk[4])
    px(im, 23, 1, pnk[5])
    # Specular sheen on top glass
    hspan(im, 10, 18, 5, gl[6])
    hspan(im, 12, 16, 7, gl[5])
    # Crisp chrome front top rail (y=9)
    hspan(im, 2, 29, 9, st[6])
    px(im, 2, 9, st[3])
    px(im, 29, 9, st[3])

    # Refrigerated glass vitrine interior (x=3..28, y=10..19)
    vspan(im, 2, 5, 19, st[2])
    vspan(im, 3, 10, 19, st[5])
    vspan(im, 28, 10, 19, st[4])
    vspan(im, 29, 5, 19, st[1])
    slab(im, 4, 10, 27, 19, gl[1])

    # --- Upper shelf (y=10..13): Three clean 3/4 cylindrical whole cakes ---
    # 1. White whipped-cream strawberry shortcake (x=5..10)
    hspan(im, 6, 9, 10, wh[6])
    hspan(im, 5, 10, 11, wh[6])
    slab(im, 5, 12, 10, 13, cw[4])
    vspan(im, 5, 11, 13, wh[5])
    px(im, 7, 10, red[4])
    px(im, 8, 10, red[3])
    # 2. Rich dark chocolate ganache torte (x=13..18)
    hspan(im, 14, 17, 10, soil[3])
    hspan(im, 13, 18, 11, soil[2])
    slab(im, 13, 12, 18, 13, soil[0])
    px(im, 15, 10, org[5])
    px(im, 16, 10, red[4])
    # 3. Pink berry mousse cake (x=21..26)
    hspan(im, 22, 25, 10, pnk[5])
    hspan(im, 21, 26, 11, pnk[4])
    slab(im, 21, 12, 26, 13, pnk[3])
    px(im, 23, 10, red[4])
    px(im, 24, 10, wh[6])

    # Middle glass shelf (y=14)
    hspan(im, 4, 27, 14, gl[5])

    # --- Lower shelf (y=15..18): Four neat patisserie slice cakes on silver boards ---
    # Slice 1: Strawberry cream layer slice (x=5..8)
    slab(im, 5, 16, 8, 18, wh[5])
    hspan(im, 5, 8, 17, red[4])
    px(im, 6, 15, red[4])
    # Slice 2: Golden mango/cheese tart slice (x=10..13)
    slab(im, 10, 16, 13, 18, org[5])
    hspan(im, 10, 13, 18, cha[5])
    px(im, 11, 15, org[4])
    # Slice 3: Matcha green tea gateau slice (x=16..19)
    slab(im, 16, 16, 19, 18, fol[5])
    hspan(im, 16, 19, 17, wh[5])
    px(im, 17, 15, fol[6])
    # Slice 4: Chocolate fudge slice (x=22..25)
    slab(im, 22, 16, 25, 18, soil[2])
    hspan(im, 22, 25, 18, soil[0])
    px(im, 23, 15, org[5])

    # Smooth diagonal front glass sheen
    px(im, 12, 10, gl[6])
    px(im, 11, 11, gl[6])
    px(im, 10, 12, gl[5])
    px(im, 21, 15, gl[6])
    px(im, 20, 16, gl[6])

    # Wooden counter sill & slatted patisserie wood base (y=20..27)
    hspan(im, 2, 29, 20, cha[6])
    hspan(im, 2, 29, 21, cha[3])
    vspan(im, 2, 20, 28, dw[1])
    vspan(im, 29, 20, 28, dw[0])
    for wx in range(3, 29):
        tone = cha[5] if wx % 2 == 1 else cha[3]
        if wx > 20 and wx % 2 == 1:
            tone = cha[4]
        vspan(im, wx, 22, 27, tone)
    hspan(im, 3, 28, 27, cha[2])

    return im


# ---------------------------------------------------------------------------
# 8. mc-in-r10-mart-cart-bay (32x32)
# 빨간 손잡이 스테인리스 카트 넷이 포개진 보관 줄.
# ---------------------------------------------------------------------------
def draw_mart_cart_bay(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    im = new_canvas(32, 32)
    st = R["steel"]
    kuro = R["kuro"]
    red = R["red"]
    mpl = R["maple"]
    blu = R["blue"]
    wh = R["white"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground shadow tracks under corral rails & cart wheels
    vspan(im, 3, 8, 29, asp[1])
    vspan(im, 28, 8, 29, asp[1])
    slab(im, 6, 10, 25, 29, asp[1])
    hspan(im, 7, 25, 30, asp[0])

    # Rear corral arch & blue "CART" sign header (x=3..28, y=1..5)
    hspan(im, 4, 27, 4, st[5])
    hspan(im, 4, 27, 5, st[2])
    slab(im, 10, 1, 21, 5, blu[2])
    hspan(im, 11, 20, 1, blu[4])
    slab(im, 11, 2, 20, 4, blu[3])
    hspan(im, 14, 17, 2, wh[6])
    hspan(im, 14, 17, 3, wh[5])
    px(im, 13, 2, red[4])
    px(im, 14, 4, wh[6])
    px(im, 17, 4, wh[6])

    # Tubular stainless U-shaped side corral guide rails (x=2..4 and x=27..29, y=5..29)
    vspan(im, 2, 5, 28, st[2])
    vspan(im, 3, 5, 28, st[6])
    vspan(im, 4, 6, 28, st[3])
    slab(im, 2, 27, 4, 29, kuro[2])
    px(im, 3, 28, st[4])

    vspan(im, 27, 6, 28, st[3])
    vspan(im, 28, 5, 28, st[5])
    vspan(im, 29, 5, 28, st[1])
    slab(im, 27, 27, 29, 29, kuro[1])
    px(im, 28, 28, st[3])

    # --- Four telescoped stainless wire shopping carts nested front-to-back ---
    # Rearmost basket nose (cart 1 front bumper, y=6..10)
    hspan(im, 8, 23, 6, st[6])
    slab(im, 8, 7, 23, 10, kuro[1])
    for gx in range(9, 23, 2):
        vspan(im, gx, 7, 10, st[4])
    hspan(im, 8, 23, 8, st[4])

    # Draw 4 nested carts with crisp vertical wire ribs & bright red handles (y=11, 15, 19, 23)
    handle_rows = [11, 15, 19, 23]
    for hy in handle_rows:
        by0 = hy - 3
        vspan(im, 7, by0, hy + 2, st[5])
        vspan(im, 24, by0, hy + 2, st[3])
        slab(im, 8, hy - 2, 23, hy - 1, kuro[1])
        hspan(im, 8, 23, hy - 3, st[5])  # stepped wire basket upper rim!
        for mx in range(9, 23, 2):
            vspan(im, mx, hy - 2, hy - 1, st[4])
        # Folded red child-seat flap inside center of basket
        hspan(im, 12, 19, hy - 1, red[2])

        # Bright red horizontal push-handle bar + grey corner brackets + coin lock
        slab(im, 6, hy, 7, hy + 1, kuro[3])
        slab(im, 24, hy, 25, hy + 1, kuro[2])
        hspan(im, 8, 23, hy, mpl[5])
        hspan(im, 8, 23, hy + 1, mpl[3])
        slab(im, 20, hy, 21, hy + 1, st[5])
        px(im, 21, hy, org[5])

        wy = hy + 4
        if wy <= 28:
            slab(im, 6, wy, 7, wy + 1, kuro[0])
            px(im, 6, wy, st[4])
            slab(im, 24, wy, 25, wy + 1, kuro[0])
            px(im, 24, wy, st[3])

    # Frontmost cart (#4) lower wire gate, chassis frame & swivel caster wheels (y=25..29)
    for gx in range(9, 23, 2):
        vspan(im, gx, 25, 26, st[4])
    hspan(im, 7, 24, 27, st[5])
    slab(im, 7, 27, 8, 29, kuro[0])
    px(im, 7, 27, st[5])
    slab(im, 23, 27, 24, 29, kuro[0])
    px(im, 23, 27, st[4])

    return im


# ---------------------------------------------------------------------------
# 9. mc-in-r10-mart-dairy-open (32x32)
# 파란 간판 아래 우유팩·요구르트·치즈가 줄지은 열린 냉장 단.
# ---------------------------------------------------------------------------
def draw_mart_dairy_open(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    im = new_canvas(32, 32)
    blu = R["blue"]
    nav = R["navy"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    kuro = R["kuro"]
    pnk = R["pink"]
    grn = R["green"]
    org = R["orange"]
    red = R["red"]
    cha = R["cha"]
    gl = R["glass"]
    asp = R["asphalt"]

    # Ground shadow & stepped leveling feet at base (breaks bottom boxiness!)
    hspan(im, 4, 29, 30, asp[0])
    slab(im, 4, 28, 7, 29, kuro[2])
    slab(im, 24, 28, 27, 29, kuro[1])
    hspan(im, 8, 23, 29, asp[1])

    # Raised blue "MILK & DAIRY" lightbox sign + condenser on roof (breaks top silhouette, x=7..24, y=1..5)
    slab(im, 7, 1, 24, 5, blu[1])
    slab(im, 8, 2, 23, 4, blu[3])
    hspan(im, 8, 23, 2, blu[4])
    # Tiny white milk bottle silhouette + sign letters on rooftop lightbox
    px(im, 10, 2, wh[6])
    slab(im, 9, 3, 11, 4, wh[6])
    for lx in (14, 16, 18, 20, 22):
        px(im, lx, 3, wh[6])

    # 3/4 Top sheet-metal chiller canopy (x=3..28, y=4..8 = 5px visible roof plane!)
    hspan(im, 3, 28, 4, st[2])
    slab(im, 3, 5, 28, 8, cw[4])
    # Re-anchor rooftop lightbox cleanly onto roof at y=4..5
    slab(im, 7, 2, 24, 5, blu[2])
    slab(im, 8, 2, 23, 4, blu[4])
    px(im, 10, 2, wh[6])
    slab(im, 9, 3, 11, 4, wh[6])
    for lx in (14, 16, 18, 20, 22):
        px(im, lx, 3, wh[6])
    # Condenser vent slots behind/beside sign on roof
    hspan(im, 4, 6, 6, st[2])
    hspan(im, 25, 27, 6, st[2])
    hspan(im, 4, 27, 8, wh[5])

    # Outer chiller side walls + small yellow/blue "FRESH" promo hanger flag on left (x=1..2, y=12..15)
    slab(im, 1, 12, 2, 15, org[5])
    px(im, 1, 13, blu[4])
    vspan(im, 2, 5, 28, st[1])
    vspan(im, 29, 5, 28, kuro[1])

    # Blue illuminated upper canopy fascia (y=9..10) + under-canopy white LED strip (y=11)
    slab(im, 3, 9, 28, 10, blu[3])
    hspan(im, 3, 28, 9, blu[4])
    for lx in (6, 8, 11, 13, 16, 18, 21, 24):
        px(im, lx, 9, wh[6])
    hspan(im, 4, 27, 11, wh[6])

    # Side insulated glass cheek walls (x=3..4 and x=27..28, y=11..24)
    vspan(im, 3, 11, 24, cw[4])
    vspan(im, 4, 11, 24, gl[5])
    vspan(im, 27, 11, 24, gl[4])
    vspan(im, 28, 11, 24, cw[2])

    # Deep chilled dark-navy open cabinet interior (x=5..26, y=12..24)
    slab(im, 5, 12, 26, 24, nav[0])

    # --- Tier 1 (y=12..15): Yogurt cup multipacks & probiotic bottles ---
    yogurts = [
        (5, 8, pnk[4]),
        (10, 13, blu[4]),
        (15, 18, grn[4]),
        (20, 25, org[4]),
    ]
    for x0, x1, foil_c in yogurts:
        hspan(im, x0, x1, 12, foil_c)
        slab(im, x0, 13, x1, 14, wh[5])
        for cx in range(x0, x1 + 1, 2):
            px(im, cx, 13, foil_c)
    hspan(im, 5, 26, 15, st[5])
    px(im, 9, 15, blu[5])
    px(im, 16, 15, blu[5])
    px(im, 22, 15, org[5])

    # --- Tier 2 (y=16..20): Clearly separated gable-top 1L Milk Cartons (우유팩!) ---
    cartons = [
        (5, 7, blu[4], wh[6]),    # Blue fresh milk
        (9, 11, blu[3], wh[6]),   # Blue whole milk
        (13, 15, grn[4], wh[6]),  # Green low-fat milk
        (17, 19, pnk[4], pnk[5]), # Pink strawberry milk
        (21, 23, cha[4], cha[6]), # Brown chocolate milk
        (25, 26, org[4], wh[6]),  # Slim juice carton
    ]
    for x0, x1, band_c, top_c in cartons:
        px(im, x0 + 1 if x1 > x0 else x0, 16, top_c)  # pitched triangular gable peak!
        px(im, x0, 16, band_c)
        slab(im, x0, 17, x1, 19, wh[5])
        hspan(im, x0, x1, 18, band_c)
        vspan(im, x1, 17, 19, cw[3])
    hspan(im, 5, 26, 20, st[5])
    for tx in (7, 13, 19, 24):
        px(im, tx, 20, wh[6])

    # --- Tier 3 (y=21..24): Cheese wheels, wedges & butter bricks ---
    slab(im, 5, 22, 8, 24, org[5])
    hspan(im, 5, 8, 21, red[3])
    slab(im, 10, 22, 13, 24, org[4])
    px(im, 11, 23, org[2])
    px(im, 12, 22, org[5])
    slab(im, 15, 22, 18, 24, cha[7])
    hspan(im, 15, 18, 23, blu[4])
    slab(im, 20, 22, 22, 24, wh[6])
    px(im, 21, 23, red[4])
    slab(im, 23, 21, 26, 24, org[5])
    hspan(im, 23, 26, 22, wh[6])

    # Lower projecting cold-well bumper & air-return grille (y=25..28)
    hspan(im, 3, 28, 25, blu[4])
    hspan(im, 3, 28, 26, blu[2])
    hspan(im, 3, 28, 27, cw[3])
    for gx in range(6, 26, 2):
        px(im, gx, 27, kuro[1])
    hspan(im, 3, 28, 28, kuro[2])

    return im


# ---------------------------------------------------------------------------
# 10. mc-in-r10-mart-donut-case (32x32)
# 기울어진 유리문 속 분홍·초코·설탕 도넛 단.
# ---------------------------------------------------------------------------
def draw_mart_donut_case(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    im = new_canvas(32, 32)
    cha = R["cha"]
    aka = R["aka"]
    dw = R["darkwood"]
    soil = R["soil"]
    st = R["steel"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    pnk = R["pink"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground shadow & short bakery cabinet feet
    hspan(im, 4, 29, 30, asp[0])
    slab(im, 4, 28, 6, 29, dw[0])
    slab(im, 25, 28, 27, 29, dw[0])
    hspan(im, 7, 24, 29, asp[1])

    # Top caddy props breaking the top silhouette (y=1..6):
    px(im, 6, 1, st[6])   # silver tongs prong 1
    px(im, 8, 1, st[5])   # silver tongs prong 2
    px(im, 7, 2, st[6])

    # 3/4 Wooden bakery cabinet top plane (x=3..28, y=4..8 = 5px visible top plane!)
    hspan(im, 3, 28, 3, dw[1])
    slab(im, 3, 4, 28, 7, cha[5])
    hspan(im, 4, 27, 4, cha[6])
    # Tongs holder cup (x=6..8, y=3..6)
    slab(im, 6, 3, 8, 6, st[4])
    vspan(im, 6, 3, 6, st[6])
    # Kraft takeout wax paper bags stack (x=10..14, y=4..6)
    slab(im, 10, 4, 14, 6, aka[6])
    hspan(im, 10, 14, 4, aka[7])
    px(im, 12, 5, pnk[4])
    # Cute pink donut emblem sign stand (x=19..25, y=1..6)
    slab(im, 19, 1, 25, 6, dw[1])
    hspan(im, 21, 23, 2, pnk[5])
    px(im, 20, 3, pnk[4])
    px(im, 24, 3, pnk[4])
    hspan(im, 21, 23, 4, cha[6])

    # Top front wood eave & trim (y=8)
    hspan(im, 3, 28, 8, cha[7])

    # Wooden outer side pillars (x=2..3 and x=28..29, y=4..28)
    vspan(im, 2, 4, 28, dw[0])
    vspan(im, 3, 8, 28, cha[4])
    vspan(im, 28, 8, 28, cha[3])
    vspan(im, 29, 4, 28, dw[0])

    # Helper to stamp a 4x3 plump 3/4 ring donut with dark hole on warm parchment tray
    def ring_donut(
        dx: int,
        dy: int,
        icing_hi: tuple[int, int, int, int],
        icing_mid: tuple[int, int, int, int],
        dough: tuple[int, int, int, int],
    ) -> None:
        hspan(im, dx + 1, dx + 2, dy, icing_hi)
        px(im, dx, dy + 1, icing_hi)
        px(im, dx + 1, dy + 1, dw[1])      # visible ring hole
        px(im, dx + 2, dy + 1, icing_mid)
        px(im, dx + 3, dy + 1, icing_mid)
        hspan(im, dx + 1, dx + 2, dy + 2, dough)
        px(im, dx, dy + 2, icing_mid)
        px(im, dx + 3, dy + 2, dough)

    # --- Three stacked flip-up acrylic/glass self-serve doors & parchment-lined trays ---
    # Door 1 (y=9..13): Strawberry pink frosted ring donuts
    slab(im, 4, 9, 27, 13, gl[1])
    slab(im, 5, 10, 26, 12, cha[4])  # warm tan parchment liner so donuts pop cleanly!
    for dx in (5, 10, 17, 22):
        ring_donut(dx, 10, pnk[5], pnk[3], cha[6])
        px(im, dx + 2, 10, wh[6])
    hspan(im, 4, 27, 9, gl[5])
    px(im, 14, 10, gl[6])
    px(im, 13, 11, gl[6])
    hspan(im, 15, 16, 13, st[6])
    hspan(im, 4, 27, 14, cha[4])

    # Door 2 (y=15..19): Dark chocolate glazed donuts (high contrast against warm parchment!)
    slab(im, 4, 15, 27, 19, gl[1])
    slab(im, 5, 16, 26, 18, cha[5])
    for dx in (5, 10, 17, 22):
        ring_donut(dx, 16, soil[2], dw[1], cha[6])
        px(im, dx + 1, 16, org[5])
    hspan(im, 4, 27, 15, gl[5])
    px(im, 20, 16, gl[6])
    px(im, 19, 17, gl[6])
    hspan(im, 15, 16, 19, st[6])
    hspan(im, 4, 27, 20, cha[4])

    # Door 3 (y=21..25): White powdered-sugar & golden honey-glazed donuts
    slab(im, 4, 21, 27, 25, gl[1])
    slab(im, 5, 22, 26, 24, cha[3])
    ring_donut(5, 22, wh[6], cw[4], wh[5])
    ring_donut(10, 22, wh[6], cw[4], wh[5])
    ring_donut(17, 22, org[5], org[4], cha[6])
    ring_donut(22, 22, org[5], org[4], cha[6])
    hspan(im, 4, 27, 21, gl[5])
    px(im, 8, 22, gl[6])
    hspan(im, 15, 16, 25, st[6])

    # Lower bakery wood base with tray return slot (y=26..28)
    slab(im, 3, 26, 28, 28, aka[2])
    hspan(im, 4, 27, 26, cha[5])
    slab(im, 9, 27, 22, 28, dw[0])
    hspan(im, 10, 21, 27, wh[5])

    return im


BUILDERS = {
    "mc-in-r10-home-shoe-cabinet": draw_home_shoe_cabinet,
    "mc-in-r10-home-sink-counter": draw_home_sink_counter,
    "mc-in-r10-home-vanity-sink": draw_home_vanity_sink,
    "mc-in-r10-home-wall-ac": draw_home_wall_ac,
    "mc-in-r10-konbini-magazine-rack": draw_konbini_magazine_rack,
    "mc-in-r10-mart-bread-rack": draw_mart_bread_rack,
    "mc-in-r10-mart-cake-showcase": draw_mart_cake_showcase,
    "mc-in-r10-mart-cart-bay": draw_mart_cart_bay,
    "mc-in-r10-mart-dairy-open": draw_mart_dairy_open,
    "mc-in-r10-mart-donut-case": draw_mart_donut_case,
}


def main() -> None:
    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for item_id, fn in BUILDERS.items():
        img = fn(ramps)
        assert img.size == (32, 32), f"{item_id}: expected 32x32, got {img.size}"
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path, format="PNG")
        print(f"wrote {out_path.name} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
