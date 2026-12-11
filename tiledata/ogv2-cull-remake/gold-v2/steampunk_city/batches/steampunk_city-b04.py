#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel-art generator for micro-batch steampunk_city-b04 (8 items).

Craft rules:
- Strictly locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, pure_black=0).
- Zero generic box34 / framed_rect templates; every item has bespoke 3/4 top-down geometry,
  distinct non-boxy silhouette, upper-left directional lighting, and grounded contact shadows.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from PIL import Image


REPO_ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
DEFAULT_OUT_DIR = Path(__file__).resolve().parent / "steampunk_city-b04_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            s = h.lstrip("#")
            r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def clear_px(img: Image.Image, x: int, y: int) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (0, 0, 0, 0))


def hline(img: Image.Image, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, c)


def vline(img: Image.Image, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, c)


# ---------------------------------------------------------------------------
# 1. sp-poster-column (16x32) — Victorian Morris column w/ verdigris dome & faded posters
# ---------------------------------------------------------------------------
def build_sp_poster_column(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    kuro = R["kuro"]
    steel = R["steel"]
    teal = R["teal"]
    yel = R["yellow"]
    cream = R["cream"]
    kin = R["kinari"]
    red = R["red"]
    aka = R["aka"]
    tile = R["tile"]
    blue = R["blue"]

    # Grounded contact shadow (bottom-right offset)
    hline(img, 3, 13, 30, kuro[0])
    hline(img, 5, 14, 29, kuro[0])
    px(img, 14, 28, kuro[0])

    # Stepped cast-iron cylindrical plinth (y=26..29, x=2..13)
    hline(img, 3, 12, 29, kuro[0])
    for x, c in enumerate([kuro[1], steel[3], steel[4], steel[3], steel[2], steel[2], kuro[2], kuro[1], kuro[1], kuro[0]], start=3):
        px(img, x, 28, c)
    px(img, 2, 28, kuro[0])
    px(img, 13, 28, kuro[0])
    for x, c in enumerate([kuro[0], steel[2], steel[4], steel[5], steel[3], steel[2], kuro[2], kuro[2], kuro[1], kuro[0]], start=2):
        px(img, x, 27, c)
    px(img, 12, 27, kuro[1])
    px(img, 13, 27, kuro[0])
    # Plinth upper elliptical bevel + brass anchor bolts
    for x, c in enumerate([kuro[1], steel[3], steel[4], steel[4], steel[3], steel[2], kuro[2], kuro[1]], start=3):
        px(img, x, 26, c)
    px(img, 11, 26, kuro[1])
    px(img, 12, 26, kuro[0])
    px(img, 4, 28, yel[3])
    px(img, 9, 28, yel[2])

    # Lower brass molding ring around cylinder (y=25, x=3..12)
    for x, c in enumerate([kuro[0], yel[2], yel[4], yel[5], yel[3], yel[3], yel[2], yel[1], yel[0], kuro[0]], start=3):
        px(img, x, 25, c)

    # Cylindrical cast-iron poster drum (y=10..24, x=3..12)
    for y in range(10, 25):
        px(img, 3, y, kuro[0])
        px(img, 4, y, steel[2])
        px(img, 5, y, steel[3])
        px(img, 6, y, steel[3])
        px(img, 7, y, steel[2])
        px(img, 8, y, steel[2])
        px(img, 9, y, kuro[2])
        px(img, 10, y, kuro[1])
        px(img, 11, y, kuro[1])
        px(img, 12, y, kuro[0])

    # Poster A (upper-left cream parchment poster, y=12..18, x=4..8 — graphic gear/sunburst, no letters)
    for y in range(12, 19):
        for x in range(4, 9):
            c = cream[5] if x in (5, 6) else (cream[4] if x == 7 else cream[3])
            px(img, x, y, c)
    px(img, 5, 13, red[3])
    px(img, 6, 13, red[4])
    px(img, 5, 14, red[2])
    px(img, 6, 14, yel[4])
    hline(img, 5, 7, 16, cream[2])
    px(img, 8, 18, steel[2])  # peeled corner exposing dark iron cylinder
    px(img, 7, 18, cream[6])  # curled paper flap

    # Poster B (upper-right overlapping faded slate-blue bill, y=13..19, x=8..11)
    for y in range(13, 20):
        px(img, 8, y, tile[5])
        px(img, 9, y, tile[4])
        px(img, 10, y, tile[3])
        px(img, 11, y, tile[1])
    px(img, 9, 15, yel[3])
    px(img, 10, 15, yel[2])
    px(img, 9, 16, blue[2])
    px(img, 10, 16, blue[1])
    px(img, 9, 18, cream[3])

    # Poster C (lower-left faded sepia/rose poster, y=20..23, x=5..9 — leaves iron margin visible!)
    for y in range(20, 24):
        px(img, 5, y, kin[4])
        px(img, 6, y, kin[4])
        px(img, 7, y, kin[3])
        px(img, 8, y, kin[2])
        px(img, 9, y, kin[1])
    hline(img, 5, 8, 20, aka[3])
    px(img, 6, 21, aka[4])
    px(img, 7, 21, yel[3])
    hline(img, 6, 8, 22, aka[2])

    # Deep curved eave shadow cast by wide dome onto top of drum (y=10..11)
    hline(img, 3, 12, 10, kuro[0])
    for x, c in enumerate([kuro[0], kuro[1], kuro[2], kuro[1], kuro[1], kuro[1], kuro[1], kuro[0], kuro[0], kuro[0]], start=3):
        px(img, x, 11, c)

    # Wide overhanging riveted brass cornice band w/ subtle 3/4 forward curve (y=8..10, x=1..14)
    px(img, 1, 8, kuro[0])
    px(img, 2, 8, yel[2])
    px(img, 13, 8, yel[1])
    px(img, 14, 8, kuro[0])
    DomeRim9 = [kuro[0], yel[2], yel[4], yel[5], yel[4], yel[4], yel[3], yel[3], yel[3], yel[2], yel[2], yel[1], yel[0], kuro[0]]
    for i, c in enumerate(DomeRim9):
        px(img, 1 + i, 9, c)
    # Center front arc of brass rim dipping 1px to y=10 for clear 3/4 cylinder curvature
    for x, c in enumerate([yel[3], yel[5], yel[4], yel[4], yel[3], yel[2], yel[2], yel[1]], start=4):
        px(img, x, 10, c)
    for rx in (3, 6, 9, 12):
        px(img, rx, 9, yel[5] if rx < 8 else yel[3])

    # Wide verdigris copper dome (y=3..8, x=1..14) with 3/4 top curvature & crisp standing ribs
    row8 = [kuro[0], teal[2], teal[4], teal[3], teal[4], teal[3], teal[2], teal[3], teal[2], teal[2], teal[1], teal[1], teal[0], kuro[0]]
    for i, c in enumerate(row8):
        px(img, 1 + i, 8, c)
    row7 = [teal[0], teal[3], teal[5], teal[4], teal[5], teal[3], teal[3], teal[4], teal[2], teal[2], teal[2], teal[1], teal[0], kuro[0]]
    for i, c in enumerate(row7):
        px(img, 1 + i, 7, c)
    row6 = [teal[0], teal[3], teal[5], teal[4], teal[5], teal[4], teal[3], teal[3], teal[2], teal[1], teal[1], kuro[0]]
    for i, c in enumerate(row6):
        px(img, 2 + i, 6, c)
    row5 = [teal[0], teal[3], teal[5], teal[5], teal[4], teal[4], teal[3], teal[2], teal[2], teal[1], teal[0], kuro[0]]
    for i, c in enumerate(row5):
        px(img, 2 + i, 5, c)
    row4 = [teal[0], teal[4], teal[5], teal[5], teal[4], teal[4], teal[3], teal[2], teal[1], kuro[0]]
    for i, c in enumerate(row4):
        px(img, 3 + i, 4, c)
    row3 = [teal[1], teal[4], teal[5], teal[4], teal[2], teal[0]]
    for i, c in enumerate(row3):
        px(img, 5 + i, 3, c)

    # Brass finial spire on apex of dome (y=1..3, x=7..8)
    px(img, 7, 3, yel[4])
    px(img, 8, 3, yel[2])
    px(img, 6, 2, kuro[0])
    px(img, 7, 2, yel[5])
    px(img, 8, 2, yel[3])
    px(img, 9, 2, kuro[0])
    px(img, 7, 1, yel[5])
    px(img, 8, 1, kuro[0])

    return img


# ---------------------------------------------------------------------------
# 2. sp-rug (48x32) — Ornate crimson & brass-filigree steampunk clockwork rug
# ---------------------------------------------------------------------------
def build_sp_rug(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    kuro = R["kuro"]
    red = R["red"]
    maple = R["maple"]
    aka = R["aka"]
    yel = R["yellow"]
    straw = R["straw"]
    cream = R["cream"]
    ora = R["orange"]

    # Subtle grounded contact shadow along bottom & right under woven pile
    hline(img, 4, 44, 30, kuro[0])
    vline(img, 44, 4, 29, kuro[0])

    # Main woven body bounds: x=3..43, y=2..29 (with chamfered ornamental corners)
    for y in range(2, 30):
        for x in range(3, 44):
            if (x in (3, 43)) and (y in (2, 29)):
                continue
            # Smooth plush crimson velvet weave w/ upper-left directional warmth
            sheen = x + y * 1.35
            if sheen < 26:
                base = red[3] if (x + y) % 4 != 0 else aka[3]
            elif sheen < 50:
                base = red[2] if (x + y) % 3 != 0 else maple[3]
            else:
                base = maple[3] if (x + y) % 2 == 0 else maple[2]
            px(img, x, y, base)

    # Outer dark crimson selvedge + 3/4 front woven pile thickness (y=28..29)
    hline(img, 4, 42, 2, maple[1])
    hline(img, 4, 42, 28, yel[2])
    hline(img, 4, 42, 29, maple[0])  # tactile 1px front pile thickness
    vline(img, 3, 3, 28, maple[1])
    vline(img, 43, 3, 28, maple[0])

    # Left & right decorative brass-gold fringe tassels (x=1..2 and x=44..46)
    for y in range(4, 28, 2):
        c_hi = cream[4] if y < 18 else straw[4]
        c_mid = yel[3] if y < 18 else straw[3]
        px(img, 1, y, c_hi)
        px(img, 2, y, c_mid)
        px(img, 2, y + 1, straw[1])
        px(img, 44, y, yel[3])
        px(img, 45, y, straw[3])
        px(img, 46, y, straw[2])
        px(img, 45, y + 1, kuro[0])

    # Outer brass filigree frame (x=5..41, y=4..26) & inner border (x=8..38, y=7..23)
    hline(img, 5, 41, 4, yel[4])
    hline(img, 5, 41, 26, yel[3])
    vline(img, 5, 4, 26, yel[4])
    vline(img, 41, 4, 26, yel[2])

    # Dark crimson border channel (between outer & inner brass frames) w/ clean braided gold chain
    for x in range(6, 41):
        for y in (5, 6, 24, 25):
            px(img, x, y, maple[1])
    for y in range(7, 24):
        for x in (6, 7, 39, 40):
            px(img, x, y, maple[1])

    for x in range(6, 40, 2):
        y_off = 0 if (x // 2) % 2 == 0 else 1
        px(img, x, 5 + y_off, yel[3])
        px(img, x + 1, 5 + y_off, ora[3])
        px(img, x, 24 + y_off, yel[2])
        px(img, x + 1, 24 + y_off, ora[2])
    for y in range(7, 23, 2):
        x_off = 0 if (y // 2) % 2 == 0 else 1
        px(img, 6 + x_off, y, yel[3])
        px(img, 6 + x_off, y + 1, ora[3])
        px(img, 39 + x_off, y, yel[2])
        px(img, 39 + x_off, y + 1, ora[2])

    hline(img, 8, 38, 7, yel[3])
    hline(img, 8, 38, 23, yel[2])
    vline(img, 8, 7, 23, yel[3])
    vline(img, 38, 7, 23, yel[2])

    # Four corner Victorian brass gear-scroll brackets inside inner field
    corners = [(9, 8, 1, 1), (37, 8, -1, 1), (9, 22, 1, -1), (37, 22, -1, -1)]
    for cx0, cy0, dx, dy in corners:
        c_b = yel[4] if (dx > 0 and dy > 0) else yel[3]
        px(img, cx0, cy0, yel[5])
        px(img, cx0 + dx, cy0, c_b)
        px(img, cx0 + 2 * dx, cy0, c_b)
        px(img, cx0 + 3 * dx, cy0, ora[3])
        px(img, cx0 + 3 * dx, cy0 + dy, ora[3])
        px(img, cx0, cy0 + dy, c_b)
        px(img, cx0, cy0 + 2 * dy, c_b)
        px(img, cx0 + dx, cy0 + 2 * dy, ora[3])
        px(img, cx0 + dx, cy0 + dy, maple[1])

    # Central foreshortened 3/4 Clockwork Gear & Compass Medallion (center 23.0, 15.0)
    cx, cy = 23.0, 15.0
    for y in range(8, 23):
        for x in range(12, 35):
            nx = (x - cx) / 9.4
            ny = (y - cy) / 5.8
            r = math.hypot(nx, ny)
            ang = math.atan2(ny, nx)
            tooth = 0.14 if math.cos(ang * 10.0) > 0.25 else 0.0
            if 0.72 <= r <= 0.94 + tooth:
                c = yel[5] if (nx + ny) < -0.4 else (yel[4] if (nx + ny) < 0.3 else yel[3])
                px(img, x, y, c)
            elif 0.61 <= r < 0.72:
                px(img, x, y, maple[1])
            elif 0.36 <= r < 0.61:
                px(img, x, y, ora[3] if (x + y) % 2 == 0 else red[3])
            elif r < 0.36:
                px(img, x, y, yel[4] if (nx + ny) < 0 else yel[3])

    # Crisp 4-point brass compass star needles & center jewel
    hline(img, 16, 30, 15, yel[4])
    hline(img, 18, 28, 15, yel[5])
    vline(img, 23, 10, 20, yel[4])
    vline(img, 23, 12, 18, yel[5])
    px(img, 23, 15, cream[6])
    px(img, 22, 15, red[2])
    px(img, 24, 15, red[2])
    px(img, 23, 14, red[2])
    px(img, 23, 16, red[2])

    return img


# ---------------------------------------------------------------------------
# 3. sp-scrap-heap (32x16) — Mound of broken brass gears, bent copper pipe & riveted iron plates
# ---------------------------------------------------------------------------
def build_sp_scrap_heap(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    kuro = R["kuro"]
    steel = R["steel"]
    yel = R["yellow"]
    ora = R["orange"]
    roof = R["rooftile"]
    brick = R["brick"]
    cream = R["cream"]
    red = R["red"]

    # Organic irregular grounded contact shadow
    hline(img, 2, 29, 14, kuro[0])
    hline(img, 5, 27, 15, kuro[0])
    hline(img, 3, 29, 13, kuro[0])

    # Piece 1 (Left-back): Large tilted riveted dark cast-iron hull plate ("철판", x=1..14, y=4..13)
    hull_rows = [
        (4, 5, 11, steel[4], steel[3]),
        (5, 4, 13, steel[5], steel[3]),
        (6, 3, 14, steel[4], steel[3]),
        (7, 2, 14, steel[4], brick[3]),
        (8, 1, 13, steel[3], brick[3]),
        (9, 1, 12, steel[3], kuro[3]),
        (10, 2, 11, kuro[2], kuro[1]),  # 2px slab front thickness
        (11, 3, 10, kuro[1], kuro[0]),
    ]
    for y, x0, x1, cl, cr in hull_rows:
        px(img, x0, y, kuro[0])
        for x in range(x0 + 1, x1):
            px(img, x, y, cl if x < (x0 + x1) // 2 else cr)
        px(img, x1, y, kuro[0])
    # Rivet studs & rust patch on left iron plate
    for rx, ry in ((5, 6), (9, 5), (4, 8), (11, 7)):
        px(img, rx, ry, steel[6] if rx < 9 else steel[5])
    px(img, 8, 8, brick[4])
    px(img, 9, 9, brick[2])

    # Piece 2 (Center prominent crest): Large half-broken spoked brass cogwheel ("부서진 톱니", x=9..22, y=1..12)
    gcx, gcy = 15.0, 7.0
    for y in range(1, 13):
        for x in range(8, 23):
            dx, dy = (x - gcx), (y - gcy) * 1.08
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # Jagged fracture missing lower-right wedge
            if dx > 2.2 and dy > 1.2:
                continue
            tooth = 1.15 if math.cos(ang * 8.0) > 0.15 else 0.0
            if 3.2 <= r <= 5.2 + tooth:
                if r >= 4.55 + tooth:
                    px(img, x, y, kuro[0])
                else:
                    c = yel[5] if (dx + dy) < -2.0 else (yel[4] if (dx + dy) < 1.2 else yel[2])
                    px(img, x, y, c)
            elif 1.2 <= r <= 2.1:
                px(img, x, y, yel[4] if dx < 0 else yel[2])
            elif (abs(dx) <= 0.75 or abs(dy) <= 0.75) and r < 3.4:
                px(img, x, y, yel[3] if (dx + dy) < 0 else yel[1])
    # Hollow center axle bore of brass gear
    px(img, 15, 7, kuro[0])
    px(img, 14, 7, kuro[1])

    # Piece 3 (Right): Bent S-curved copper steam pipe w/ brass coupling & open flange ("관", x=18..30, y=3..13)
    # Upper curved pipe elbow rising at x=19..26, y=3..8
    hline(img, 20, 24, 3, kuro[0])
    hline(img, 19, 25, 4, ora[5])
    hline(img, 19, 26, 5, ora[4])
    hline(img, 19, 27, 6, ora[3])
    hline(img, 20, 24, 7, roof[2])
    hline(img, 20, 23, 8, kuro[0])
    # Brass coupling collar on upper pipe
    vline(img, 22, 3, 7, yel[4])
    px(img, 22, 4, yel[5])
    px(img, 22, 7, yel[2])
    # Pipe curving down-right into elliptical bolted flange (x=24..30, y=6..13)
    for y, (x0, x1) in enumerate([(24, 28), (24, 29), (25, 29), (25, 30)], start=7):
        px(img, x0, y, roof[2])
        for x in range(x0 + 1, x1):
            px(img, x, y, ora[4] if x <= x0 + 2 else ora[2])
        px(img, x1, y, kuro[0])
    for y in range(9, 14):
        for x in range(25, 31):
            if (x in (25, 30)) and (y in (9, 13)):
                continue
            px(img, x, y, kuro[0] if x == 30 or y == 13 else (yel[4] if (x + y) < 38 else roof[2]))
    # Open dark pipe bore inside flange
    px(img, 28, 11, kuro[0])
    px(img, 29, 11, kuro[0])
    px(img, 28, 12, kuro[1])
    px(img, 26, 10, yel[5])

    # Piece 4 (Front-center overlapping tilted iron diamond gusset plate, x=11..22, y=9..14 — non-horizontal!)
    gusset = [
        (9, 14, 18, steel[4], steel[3]),
        (10, 12, 20, steel[5], steel[3]),
        (11, 11, 22, steel[4], steel[2]),
        (12, 12, 21, kuro[3], kuro[2]),
        (13, 14, 19, kuro[1], kuro[0]),
    ]
    for y, x0, x1, cl, cr in gusset:
        px(img, x0, y, kuro[0])
        for x in range(x0 + 1, x1):
            px(img, x, y, cl if x < (x0 + x1) // 2 else cr)
        px(img, x1, y, kuro[0])
    # Rivets & copper bolt on foreground iron plate
    px(img, 14, 10, steel[6])
    px(img, 17, 11, ora[4])
    px(img, 19, 11, steel[5])

    # Piece 5 (Front-left): Cracked round brass pressure gauge nestled against plates (x=5..10, y=9..13)
    for y in range(9, 14):
        for x in range(5, 11):
            if (x in (5, 10)) and (y in (9, 13)):
                continue
            px(img, x, y, kuro[0] if (y == 13 or x == 10) else (yel[4] if (x + y) < 17 else yel[2]))
    px(img, 6, 10, cream[6])
    px(img, 7, 10, cream[5])
    px(img, 8, 10, cream[4])
    px(img, 6, 11, cream[5])
    px(img, 7, 11, red[3])  # red dial needle
    px(img, 8, 11, cream[3])

    return img


# ---------------------------------------------------------------------------
# 4. sp-stall-parts (48x48) — Steampunk spare-parts market stall w/ green awning
# ---------------------------------------------------------------------------
def build_sp_stall_parts(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    kuro = R["kuro"]
    steel = R["steel"]
    grn = R["green"]
    mid = R["midori"]
    teal = R["teal"]
    yel = R["yellow"]
    ora = R["orange"]
    roof = R["rooftile"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    cream = R["cream"]
    glass = R["glass"]
    red = R["red"]

    # Grounded contact shadow (under counter + protruding right parts crate)
    hline(img, 5, 45, 45, kuro[0])
    hline(img, 7, 46, 46, kuro[0])
    hline(img, 37, 46, 44, kuro[0])

    # --- Rear frame & hanging parts rack under awning shadow (y=15..25, x=7..40) ---
    for rx in (7, 39):
        vline(img, rx, 14, 25, kuro[0])
        vline(img, rx + 1, 14, 25, kuro[2])
    # Horizontal iron tool-rail across back (y=18..19)
    hline(img, 9, 38, 18, kuro[1])
    hline(img, 9, 38, 19, steel[2])
    # Hanging spare brass gear #1 on back left (cx=14, cy=20)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if 1 <= abs(dx) + abs(dy) <= 3:
                px(img, 14 + dx, 20 + dy, yel[4] if dx + dy < 0 else yel[2])
    px(img, 14, 20, kuro[0])
    # Hanging steel cogwheel #2 on back right (cx=33, cy=20)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if 1 <= abs(dx) + abs(dy) <= 3:
                px(img, 33 + dx, 20 + dy, steel[4] if dx + dy < 0 else steel[2])
    px(img, 33, 20, kuro[0])

    # --- Display Counter (Class A 3/4 deep tabletop y=25..32 + paneled front y=33..44, x=5..41) ---
    hline(img, 5, 41, 25, dwood[0])
    for y in range(26, 33):
        px(img, 5, y, dwood[0])
        for x in range(6, 41):
            if y in (28, 30):
                c = wood[3] if x < 26 else wood[2]
            else:
                c = cedar[4] if (x < 20 and y < 29) else (wood[4] if x < 32 else wood[3])
            px(img, x, y, c)
        px(img, 41, y, dwood[0])
    for bx in (6, 7, 39, 40):
        px(img, bx, 26, yel[4])
        px(img, bx, 32, yel[4])

    # Counter front lip (y=33), 1px overhang shadow (y=34), recessed walnut & iron front (y=35..44)
    hline(img, 5, 41, 33, cedar[5])
    px(img, 5, 33, yel[4])
    px(img, 6, 33, yel[5])
    px(img, 40, 33, yel[3])
    px(img, 41, 33, kuro[0])
    hline(img, 5, 41, 34, dwood[0])

    for y in range(35, 44):
        px(img, 5, y, kuro[0])
        px(img, 6, y, steel[3])
        px(img, 7, y, kuro[2])
        for x in range(8, 39):
            px(img, x, y, wood[3] if (x % 3 != 0) else dwood[3])
        px(img, 39, y, steel[2])
        px(img, 40, y, kuro[1])
        px(img, 41, y, kuro[0])

    # Three recessed cabinet bays on counter front + central brass gear-merchant plaque
    for x0, x1 in ((9, 17), (19, 27), (29, 37)):
        hline(img, x0, x1, 36, dwood[1])
        hline(img, x0, x1, 42, wood[4])
        vline(img, x0, 36, 42, dwood[1])
        vline(img, x1, 36, 42, dwood[2])
    for y in range(38, 41):
        for x in range(21, 26):
            px(img, x, y, yel[4] if (x + y) < 61 else yel[2])
    px(img, 23, 39, dwood[1])
    hline(img, 6, 40, 43, yel[3])
    for rx in range(8, 40, 4):
        px(img, rx, 43, yel[5])
    hline(img, 5, 41, 44, kuro[0])

    # --- Crisp Steampunk Spare Parts Displayed ON the Countertop (y=21..31) ---
    # 1) Left velvet-lined parts tray w/ interlocking brass & copper cogwheels (x=8..17, y=26..31)
    hline(img, 8, 17, 27, dwood[1])
    hline(img, 8, 17, 31, dwood[0])
    vline(img, 8, 27, 31, dwood[1])
    vline(img, 17, 27, 31, dwood[1])
    for y in range(28, 31):
        for x in range(9, 17):
            px(img, x, y, dwood[2])
    # Brass cogwheel (cx=11, cy=28) + Copper cogwheel (cx=15, cy=29)
    for gx, gy, hi, lo in ((11, 28, yel[5], yel[3]), (15, 29, ora[5], ora[3])):
        px(img, gx, gy - 2, hi)
        px(img, gx - 1, gy - 1, hi)
        px(img, gx, gy - 1, hi)
        px(img, gx + 1, gy - 1, lo)
        px(img, gx - 2, gy, hi)
        px(img, gx - 1, gy, hi)
        px(img, gx, gy, dwood[0])
        px(img, gx + 1, gy, lo)
        px(img, gx + 2, gy, lo)
        px(img, gx - 1, gy + 1, hi)
        px(img, gx, gy + 1, lo)
        px(img, gx + 1, gy + 1, lo)

    # 2) Center-left vacuum glass bell-jar w/ brass cap & glowing filament (x=19..24, y=21..30)
    hline(img, 19, 24, 30, kuro[0])
    hline(img, 19, 24, 29, yel[4])
    px(img, 23, 29, yel[2])
    for y in range(23, 29):
        px(img, 19, y, glass[3])
        px(img, 20, y, glass[5] if y < 27 else glass[4])
        px(img, 21, y, glass[4])
        px(img, 22, y, glass[3])
        px(img, 23, y, glass[2])
        px(img, 24, y, glass[1])
    hline(img, 20, 23, 22, glass[5])
    px(img, 21, 21, yel[5])  # brass terminal cap on top of glass dome
    px(img, 22, 21, yel[3])
    px(img, 20, 24, glass[6])  # glass glint
    px(img, 22, 27, ora[4])    # copper coil inside bell jar
    px(img, 21, 26, yel[5])

    # 3) Center-right upright brass pressure gauge & red valve manifold (x=26..32, y=23..31)
    # Copper manifold base block
    hline(img, 26, 32, 31, dwood[0])
    hline(img, 26, 31, 30, ora[3])
    hline(img, 26, 31, 29, ora[4])
    # Round cream analog pressure dial (x=26..29, y=24..28)
    for y in range(24, 29):
        for x in range(26, 30):
            if (x in (26, 29)) and (y in (24, 28)):
                continue
            px(img, x, y, yel[4] if (x + y) < 53 else yel[2])
    px(img, 27, 25, cream[6])
    px(img, 28, 25, cream[5])
    px(img, 27, 26, cream[5])
    px(img, 28, 26, red[3])  # red needle
    # Red valve wheel attached on right of manifold (x=30..32, y=25..28)
    px(img, 31, 25, red[4])
    px(img, 30, 26, red[4])
    px(img, 31, 26, yel[4])
    px(img, 32, 26, red[2])
    px(img, 31, 27, red[2])

    # 4) Right dark steel piston cylinder w/ brass head (x=34..38, y=23..30)
    hline(img, 35, 37, 23, yel[5])
    hline(img, 34, 38, 24, yel[3])
    for y in range(25, 30):
        px(img, 34, y, steel[3])
        px(img, 35, y, steel[5])
        px(img, 36, y, steel[4])
        px(img, 37, y, steel[2])
        px(img, 38, y, kuro[1])
    hline(img, 34, 38, 30, kuro[0])

    # --- Front Support Poles + Hanging Lantern (left) & Hanging Gear Ring (right) ---
    for lx in (5, 40):
        vline(img, lx, 15, 25, steel[4] if lx == 5 else steel[3])
        vline(img, lx + 1, 15, 25, kuro[1])
        px(img, lx, 19, yel[5])
        px(img, lx + 1, 19, yel[3])
        px(img, lx, 24, yel[4])
        px(img, lx + 1, 24, yel[2])

    # Left wrought-iron bracket + glowing warm amber glass lantern (x=1..4, y=16..23)
    hline(img, 2, 4, 16, kuro[1])
    px(img, 2, 17, yel[3])
    hline(img, 1, 3, 18, kuro[1])
    for y in range(19, 22):
        px(img, 1, y, ora[3])
        px(img, 2, y, yel[5])
        px(img, 3, y, ora[4])
    hline(img, 1, 3, 22, kuro[0])
    px(img, 2, 23, yel[3])

    # Right wrought-iron hook + dangling toothed brass gear (x=42..46, y=16..23)
    hline(img, 42, 44, 16, kuro[1])
    px(img, 44, 17, steel[3])
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            r2 = dx * dx + dy * dy
            if 1 <= r2 <= 4:
                px(img, 44 + dx, 20 + dy, yel[5] if (dx + dy) < 0 else yel[3])
    # Distinct outer gear teeth on hanging gear
    for tx, ty, tc in ((44, 17, yel[5]), (41, 20, yel[5]), (47, 20, yel[2]), (44, 23, yel[2])):
        px(img, tx, ty, tc)
    px(img, 44, 20, kuro[0])

    # --- Protruding Front-Right Wooden Crate & Crisp Toothed Brass Cogwheel ---
    hline(img, 37, 44, 36, dwood[0])
    for y in range(37, 40):
        px(img, 37, y, dwood[0])
        for x in range(38, 44):
            px(img, x, y, cedar[3] if y == 37 else dwood[2])
        px(img, 44, y, dwood[0])
    px(img, 39, 38, yel[4])
    px(img, 40, 38, ora[4])
    px(img, 41, 38, yel[5])
    hline(img, 37, 44, 40, cedar[4])
    for y in range(41, 45):
        px(img, 37, y, dwood[0])
        for x in range(38, 44):
            px(img, x, y, wood[3] if y != 42 else wood[2])
        px(img, 44, y, kuro[0])
    hline(img, 37, 44, 45, kuro[0])

    # Crisp 8-tooth spoked brass gear leaning against front of counter (cx=33, cy=41)
    gx0, gy0 = 33, 41
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            r = math.hypot(dx, dy)
            if 1.4 <= r <= 2.7:
                px(img, gx0 + dx, gy0 + dy, yel[5] if (dx + dy) < 0 else yel[3])
            elif r < 1.4:
                px(img, gx0 + dx, gy0 + dy, dwood[0])
    # 8 explicit gear teeth + dark backing shadow
    teeth_8 = [
        (0, -4, yel[5]), (0, 4, yel[2]), (-4, 0, yel[5]), (4, 0, yel[2]),
        (-3, -3, yel[5]), (3, -3, yel[4]), (-3, 3, yel[3]), (3, 3, yel[2]),
    ]
    for dx, dy, tc in teeth_8:
        px(img, gx0 + dx, gy0 + dy, tc)
    # Cross spokes inside leaning gear
    px(img, gx0, gy0 - 1, yel[4])
    px(img, gx0, gy0 + 1, yel[2])
    px(img, gx0 - 1, gy0, yel[4])
    px(img, gx0 + 1, gy0, yel[2])
    px(img, gx0, gy0, kuro[0])

    # --- Overhead Sloped Green-Striped Market Awning ("초록 차양", y=1..16, x=3..44) ---
    hline(img, 5, 42, 2, kuro[0])
    for x in range(5, 43):
        px(img, x, 3, yel[5] if x < 22 else (yel[4] if x < 35 else yel[3]))
    for fx in (5, 42):
        px(img, fx, 1, yel[5] if fx == 5 else yel[4])
        px(img, fx - 1, 2, kuro[0])
        px(img, fx, 2, yel[4])
        px(img, fx + 1, 2, kuro[0])

    # Deep 3/4 sloped top plane of green awning (y=4..13, 10px deep, straight vertical sides x=3..44!)
    for y in range(4, 14):
        px(img, 3, y, grn[0])
        px(img, 44, y, kuro[0])
        slope_shift = 0 if y < 8 else (1 if y < 12 else 0)
        for x in range(4, 44):
            band = ((x - 4) // 4) % 2
            right_shade = 1 if x > 33 else 0
            if band == 0:
                idx = max(1, 4 - slope_shift - right_shade + (1 if (y < 7 and x < 20) else 0))
                idx = min(idx, 4)
                c = grn[idx]
            else:
                idx = max(2, 5 - slope_shift - right_shade)
                c = mid[idx]
            if (x - 4) % 4 == 0 and x > 4:
                c = grn[1] if y > 9 else teal[2]
            px(img, x, y, c)

    for x in range(4, 44):
        band = ((x - 4) // 4) % 2
        px(img, x, 13, grn[4] if band == 0 else mid[6])

    for x in range(4, 44):
        band = ((x - 4) // 4) % 2
        pos_in_band = (x - 4) % 4
        c_val = grn[2] if band == 0 else mid[4]
        c_dark = grn[1] if band == 0 else mid[2]
        px(img, x, 14, c_val)
        px(img, x, 15, c_dark)
        if pos_in_band in (1, 2):
            px(img, x, 16, grn[0] if band == 0 else mid[1])
            px(img, x, 17, kuro[0])
        else:
            px(img, x, 16, kuro[0])
    px(img, 3, 14, grn[0])
    px(img, 3, 15, kuro[0])
    px(img, 44, 14, kuro[0])
    px(img, 44, 15, kuro[0])

    return img


# ---------------------------------------------------------------------------
# 5. sp-stool (16x16) — Round steampunk tavern/workshop stool w/ overhanging seat & tripod legs
# ---------------------------------------------------------------------------
def build_sp_stool(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    kuro = R["kuro"]
    steel = R["steel"]
    yel = R["yellow"]
    red = R["red"]
    maple = R["maple"]
    wood = R["wood"]
    dwood = R["darkwood"]

    # Grounded contact shadow under tripod feet (y=14..15)
    hline(img, 4, 12, 15, kuro[0])
    px(img, 4, 14, kuro[0])
    px(img, 5, 14, kuro[0])
    px(img, 8, 14, kuro[0])
    px(img, 11, 14, kuro[0])
    px(img, 12, 14, kuro[0])

    # Central threaded cast-iron screw column (x=7..8, y=9..13)
    vline(img, 7, 9, 13, steel[4])
    vline(img, 8, 9, 13, kuro[2])
    # Small brass height-adjuster nut at y=10 (x=7..8)
    px(img, 7, 10, yel[5])
    px(img, 8, 10, yel[3])

    # Slim brass footrest ring connecting legs at y=12 (x=5..10)
    for x, c in enumerate([yel[4], yel[4], yel[5], yel[3], yel[2], yel[2]], start=5):
        px(img, x, 12, c)

    # Inset splayed cast-iron front-left & front-right legs (clear 2px overhang under 12px seat!)
    for ly, lx in ((9, 5), (10, 5), (11, 4), (12, 4), (13, 4)):
        px(img, lx, ly, steel[5] if ly < 12 else steel[4])
        px(img, lx - 1, ly, kuro[0])
    px(img, 4, 14, yel[4])  # front-left brass foot
    px(img, 3, 14, kuro[0])

    for ry, rx in ((9, 10), (10, 10), (11, 11), (12, 11), (13, 11)):
        px(img, rx, ry, steel[3])
        px(img, rx + 1, ry, kuro[0])
    px(img, 11, 14, yel[3])  # front-right brass foot
    px(img, 12, 14, kuro[0])

    # Wide overhanging round 3/4 seat cushion (y=1..8, x=2..13 — 12px wide x 7px tall!)
    hline(img, 5, 10, 1, maple[0])
    row2 = [maple[0], red[3], red[4], red[5], red[5], red[4], red[3], maple[0]]
    for i, c in enumerate(row2):
        px(img, 4 + i, 2, c)
    row3 = [maple[0], red[3], red[4], red[5], red[4], red[4], red[3], red[2], maple[2], maple[0]]
    for i, c in enumerate(row3):
        px(img, 3 + i, 3, c)
    row4 = [maple[0], red[3], red[4], red[4], red[3], yel[5], red[3], red[2], red[2], maple[2], maple[1], maple[0]]
    for i, c in enumerate(row4):
        px(img, 2 + i, 4, c)
    row5 = [maple[0], red[2], red[3], red[3], red[2], red[2], red[2], maple[2], maple[2], maple[1], maple[1], maple[0]]
    for i, c in enumerate(row5):
        px(img, 2 + i, 5, c)
    # Curved walnut & brass-tacked seat apron (y=6..8)
    row6 = [dwood[0], wood[3], yel[5], wood[4], wood[4], yel[4], wood[3], wood[3], yel[3], wood[2], dwood[2], dwood[0]]
    for i, c in enumerate(row6):
        px(img, 2 + i, 6, c)
    row7 = [dwood[0], wood[3], wood[4], wood[3], wood[3], wood[2], wood[2], dwood[2], dwood[1], dwood[0]]
    for i, c in enumerate(row7):
        px(img, 3 + i, 7, c)
    hline(img, 5, 10, 8, dwood[0])

    return img


# ---------------------------------------------------------------------------
# 6. sp-tavern-table (32x32) — Round walnut & brass tavern table w/ tankards & candle
# ---------------------------------------------------------------------------
def build_sp_tavern_table(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kuro = R["kuro"]
    steel = R["steel"]
    yel = R["yellow"]
    ora = R["orange"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    cream = R["cream"]
    glass = R["glass"]

    # Grounded contact shadow beneath pedestal & 4 claw feet (y=26..30)
    for y in range(26, 31):
        for x in range(7, 26):
            if ((x - 16.5) / 9.2) ** 2 + ((y - 28.0) / 2.4) ** 2 <= 1.0:
                px(img, x, y, kuro[0])

    # --- Cast-Iron Pedestal & 4 Splayed Claw Feet (y=19..29) ---
    hline(img, 9, 12, 25, kuro[2])
    hline(img, 19, 22, 25, kuro[1])
    px(img, 9, 26, yel[2])
    px(img, 22, 26, yel[1])

    for y in range(20, 28):
        px(img, 13, y, kuro[0])
        px(img, 14, y, steel[3])
        px(img, 15, y, steel[4])
        px(img, 16, y, steel[2])
        px(img, 17, y, kuro[2])
        px(img, 18, y, kuro[0])
    for x, c in enumerate([kuro[0], yel[3], yel[5], yel[4], yel[3], yel[2], yel[1], kuro[0]], start=12):
        px(img, x, 23, c)
    hline(img, 13, 18, 24, yel[2])
    px(img, 14, 24, yel[3])

    # Front-left curved claw leg
    px(img, 12, 25, steel[4])
    px(img, 11, 26, steel[4])
    px(img, 10, 26, steel[3])
    px(img, 10, 27, steel[4])
    px(img, 9, 27, steel[4])
    px(img, 8, 28, yel[4])
    px(img, 7, 28, yel[3])
    px(img, 8, 29, kuro[0])
    px(img, 9, 28, kuro[1])
    # Front-right curved claw leg
    px(img, 19, 25, steel[2])
    px(img, 20, 26, steel[3])
    px(img, 21, 26, kuro[2])
    px(img, 21, 27, steel[3])
    px(img, 22, 27, kuro[2])
    px(img, 23, 28, yel[3])
    px(img, 24, 28, yel[2])
    px(img, 23, 29, kuro[0])
    px(img, 22, 28, kuro[1])

    # --- Round 3/4 Walnut & Riveted-Brass Tabletop (cx=15.5, cy=12.0, rx=12.5, ry=6.8) ---
    cx, cy, rx, ry = 15.5, 12.0, 12.5, 6.8
    for dy_skirt in (3, 2, 1):
        for y in range(6, 23):
            for x in range(2, 30):
                d = ((x - cx) / rx) ** 2 + ((y - (cy + dy_skirt)) / ry) ** 2
                if d <= 1.0:
                    if dy_skirt == 3:
                        px(img, x, y, dwood[0])
                    elif dy_skirt == 2:
                        c_ap = wood[2] if x < 12 else (dwood[3] if x < 20 else dwood[2])
                        if x in (3, 28) or d > 0.90:
                            c_ap = dwood[0]
                        px(img, x, y, c_ap)
                    else:
                        c_rim = yel[4] if x < 13 else (yel[3] if x < 21 else yel[2])
                        if x % 4 == 0 and 5 < x < 26:
                            c_rim = yel[5] if x < 16 else yel[3]
                        if x in (3, 28):
                            c_rim = dwood[0]
                        px(img, x, y, c_rim)

    for y in range(5, 20):
        for x in range(3, 29):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                if d >= 0.85:
                    c = dwood[0] if (y < 7 or x in (3, 28)) else (yel[4] if (x + y) < 28 else yel[2])
                else:
                    dist_candle = math.hypot((x - 15.0), (y - 10.5) * 1.4)
                    if y in (9, 13, 16):
                        c = dwood[3] if dist_candle > 5.0 else wood[3]
                    elif dist_candle < 3.5:
                        c = cedar[5]
                    elif dist_candle < 6.5 or (x + y) < 24:
                        c = cedar[4] if (x + y) % 5 != 0 else wood[4]
                    else:
                        c = wood[4] if x < 20 else wood[3]
                px(img, x, y, c)

    # --- Tabletop Props: Sleek Glowing Brass Candlestick + Left Frothy Mug + Right Amber Ale Glass ---
    # 1) Sleek 2px wax candle in 4px brass saucer candlestick (x=14..17, y=2..12)
    hline(img, 14, 17, 12, dwood[1])
    px(img, 14, 11, yel[5])
    px(img, 15, 11, yel[4])
    px(img, 16, 11, yel[3])
    px(img, 17, 10, yel[3])  # delicate finger loop
    for y in range(6, 11):
        px(img, 15, y, cream[6])
        px(img, 16, y, cream[4])
    # Warm flickering flame (y=2..5)
    px(img, 15, 5, ora[4])
    px(img, 15, 4, cream[6])
    px(img, 16, 4, yel[5])
    px(img, 15, 3, yel[5])
    px(img, 15, 2, ora[4])

    # 2) Left frothy oak-and-brass tankard (x=6..11, y=7..14)
    hline(img, 8, 12, 14, dwood[1])
    px(img, 7, 9, yel[3])
    px(img, 6, 10, yel[4])
    px(img, 6, 11, yel[3])
    px(img, 7, 12, yel[2])
    for y in range(9, 14):
        if y in (10, 13):
            px(img, 8, y, yel[5])
            px(img, 9, y, yel[4])
            px(img, 10, y, yel[3])
            px(img, 11, y, yel[2])
        else:
            px(img, 8, y, wood[3])
            px(img, 9, y, dwood[4])
            px(img, 10, y, dwood[3])
            px(img, 11, y, dwood[1])
    px(img, 8, 8, cream[6])
    px(img, 9, 8, cream[6])
    px(img, 10, 8, cream[5])
    px(img, 11, 8, cream[4])
    px(img, 9, 7, cream[6])
    px(img, 10, 7, cream[5])

    # 3) Right brass-rimmed amber glass mug/goblet (x=19..23, y=9..15)
    hline(img, 19, 23, 15, dwood[1])
    hline(img, 19, 22, 14, yel[3])
    for y in range(10, 14):
        px(img, 19, y, glass[5] if y == 11 else ora[4])
        px(img, 20, y, yel[5] if y == 10 else ora[4])
        px(img, 21, y, ora[3])
        px(img, 22, y, ora[2])
    hline(img, 19, 22, 9, cream[5])
    px(img, 23, 11, yel[3])
    px(img, 23, 12, yel[2])

    return img


# ---------------------------------------------------------------------------
# 7. sp-tesla-coil (16x48) — Round base + copper-wound tower + wide 3/4 brass donut + sparks
# ---------------------------------------------------------------------------
def build_sp_tesla_coil(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (16, 48), (0, 0, 0, 0))
    kuro = R["kuro"]
    steel = R["steel"]
    yel = R["yellow"]
    ora = R["orange"]
    roof = R["rooftile"]
    glass = R["glass"]
    cwhite = R["coolwhite"]
    blue = R["blue"]
    cream = R["cream"]
    red = R["red"]
    dwood = R["darkwood"]
    wood = R["wood"]

    # Grounded oval contact shadow (y=44..47, x=2..14)
    hline(img, 3, 13, 46, kuro[0])
    hline(img, 5, 12, 47, kuro[0])
    hline(img, 2, 14, 45, kuro[0])

    # --- Heavy Round Cast-Iron & Walnut Base ("둥근 받침", y=35..45, x=2..13) ---
    row45 = [kuro[0], kuro[1], steel[2], steel[3], steel[2], kuro[2], kuro[2], kuro[1], kuro[1], kuro[0], kuro[0], kuro[0]]
    for i, c in enumerate(row45):
        px(img, 2 + i, 45, c)
    row44 = [kuro[0], steel[2], yel[4], steel[4], steel[3], steel[2], yel[3], kuro[2], kuro[1], yel[2], kuro[1], kuro[0]]
    for i, c in enumerate(row44):
        px(img, 2 + i, 44, c)

    for y in range(39, 44):
        px(img, 2, y, kuro[0])
        px(img, 3, y, steel[2])
        px(img, 4, y, steel[3])
        for x in range(5, 11):
            px(img, x, y, kuro[3] if x < 8 else kuro[2])
        px(img, 11, y, kuro[1])
        px(img, 12, y, kuro[1])
        px(img, 13, y, kuro[0])

    # Analog voltmeter dial (x=5..8, y=40..43) + red knife-switch lamp (x=10, y=41)
    for x in (5, 8):
        px(img, x, 40, yel[3])
        px(img, x, 43, yel[2])
    px(img, 6, 40, yel[4])
    px(img, 7, 40, yel[3])
    px(img, 6, 43, yel[2])
    px(img, 7, 43, yel[2])
    px(img, 5, 41, yel[4])
    px(img, 5, 42, yel[3])
    px(img, 8, 41, yel[2])
    px(img, 8, 42, yel[1])
    px(img, 6, 41, cream[6])
    px(img, 7, 41, red[3])
    px(img, 6, 42, cream[5])
    px(img, 7, 42, cream[4])
    px(img, 10, 41, red[4])
    px(img, 10, 42, red[2])

    # 3/4 Elliptical walnut-rimmed top deck of base (y=35..38, x=2..13)
    row35 = [dwood[0], wood[4], steel[4], steel[5], steel[4], steel[3], steel[3], steel[2], wood[2], dwood[0]]
    for i, c in enumerate(row35):
        px(img, 3 + i, 35, c)
    row36 = [dwood[0], wood[4], steel[4], steel[4], steel[3], steel[3], steel[2], steel[2], kuro[2], wood[2], dwood[1], dwood[0]]
    for i, c in enumerate(row36):
        px(img, 2 + i, 36, c)
    row37 = [dwood[0], wood[3], wood[4], steel[3], steel[3], steel[2], steel[2], kuro[2], wood[2], wood[1], dwood[1], dwood[0]]
    for i, c in enumerate(row37):
        px(img, 2 + i, 37, c)
    row38 = [kuro[0], dwood[2], wood[3], wood[4], wood[3], wood[3], wood[2], wood[2], dwood[2], dwood[1], dwood[0], kuro[0]]
    for i, c in enumerate(row38):
        px(img, 2 + i, 38, c)

    # Back half of conical primary copper cage (y=30..34, x=2..13)
    hline(img, 4, 11, 30, roof[2])
    px(img, 3, 31, ora[4])
    px(img, 12, 31, roof[2])
    px(img, 2, 33, ora[5])
    px(img, 13, 33, roof[1])

    # --- Tall Copper-Wound Secondary Tower ("구리 감은 탑", y=12..35, x=5..10) ---
    for y in (34, 35):
        px(img, 5, y, glass[2])
        px(img, 6, y, glass[5])
        px(img, 7, y, glass[4])
        px(img, 8, y, glass[3])
        px(img, 9, y, glass[1])
        px(img, 10, y, kuro[0])

    for y in range(14, 34):
        if y == 23:
            cols = [kuro[0], yel[4], yel[5], yel[3], yel[2], kuro[0]]
        elif y % 2 == 0:
            cols = [roof[1], ora[4], ora[5], ora[4], ora[2], kuro[0]]
        else:
            cols = [kuro[0], roof[3], ora[4], roof[3], roof[1], kuro[0]]
        for i, c in enumerate(cols):
            px(img, 5 + i, y, c)

    # Front arcs of wide conical primary copper cage + brass standoffs (y=32..36, x=2..13)
    hline(img, 4, 11, 32, ora[4])
    px(img, 5, 32, ora[5])
    px(img, 6, 32, ora[5])
    px(img, 10, 32, roof[2])
    hline(img, 3, 12, 34, ora[4])
    px(img, 4, 34, ora[5])
    px(img, 5, 34, ora[5])
    px(img, 11, 34, ora[2])
    px(img, 12, 34, roof[2])
    # 4 porcelain/brass primary coil standoffs mounted on deck
    for sx, sc in ((3, yel[4]), (6, yel[5]), (9, yel[3]), (12, yel[2])):
        px(img, sx, 35, sc)
        px(img, sx, 36, glass[4] if sx < 8 else glass[2])

    # Upper ribbed teal-porcelain insulator neck below toroid (y=12..13, x=5..10)
    for y in (12, 13):
        for i, c in enumerate([glass[1], glass[4], glass[6], glass[4], glass[2], kuro[0]]):
            px(img, 5 + i, y, c)

    # --- Top Brass Toroid Donut ("꼭대기 놋쇠 도넛", y=6..11, x=1..14 — true 14x6 3/4 oval torus!) ---
    torus = [
        (6, 3, [kuro[0], yel[4], yel[5], yel[5], yel[4], yel[4], yel[3], yel[3], yel[2], kuro[0]]),
        (7, 1, [kuro[0], yel[4], yel[5], yel[4], kuro[0], kuro[1], steel[4], steel[3], kuro[1], kuro[0], yel[3], yel[3], yel[2], kuro[0]]),
        (8, 1, [kuro[0], yel[4], yel[5], yel[5], yel[3], steel[3], glass[5], steel[4], kuro[2], yel[2], yel[3], yel[2], yel[1], kuro[0]]),
        (9, 1, [kuro[0], yel[3], yel[4], yel[5], yel[4], yel[4], yel[4], yel[3], yel[3], yel[3], yel[3], yel[2], yel[1], kuro[0]]),
        (10, 2, [kuro[0], yel[2], yel[3], yel[4], yel[3], yel[3], yel[3], yel[2], yel[2], yel[1], yel[0], kuro[0]]),
        (11, 4, [kuro[0], yel[1], yel[2], yel[2], yel[1], yel[1], yel[0], kuro[0]]),
    ]
    for y, x0, cols in torus:
        for i, c in enumerate(cols):
            px(img, x0 + i, y, c)

    # Right-side miniature brass spark-gap terminal rod (x=11..13, y=16..20)
    px(img, 11, 20, steel[3])
    px(img, 12, 20, steel[3])
    px(img, 13, 19, steel[4])
    px(img, 13, 18, yel[4])
    px(img, 13, 17, yel[5])

    # --- Crackling High-Voltage Electric Arcs ("불꽃", binary alpha crisp pixel lightning!) ---
    crown_arc = [
        (6, 5, cwhite[5]), (5, 4, cwhite[5]), (4, 3, glass[6]), (3, 2, glass[5]), (2, 1, blue[4]), (4, 1, blue[5]),
        (8, 5, glass[6]), (9, 4, cwhite[5]), (10, 3, cwhite[5]), (11, 2, glass[6]), (12, 1, blue[5]), (9, 2, glass[5]),
    ]
    for x, y, c in crown_arc:
        px(img, x, y, c)

    left_arc = [
        (1, 7, cwhite[5]), (0, 6, glass[6]), (1, 5, blue[4]),
        (1, 9, cwhite[5]), (0, 10, glass[6]), (1, 11, blue[5]), (0, 12, glass[4]),
    ]
    for x, y, c in left_arc:
        px(img, x, y, c)

    right_arc = [
        (14, 9, cwhite[5]), (15, 10, glass[6]), (14, 11, cwhite[5]),
        (13, 12, glass[6]), (14, 13, cwhite[5]), (15, 14, glass[5]),
        (14, 15, cwhite[5]), (13, 16, glass[6]), (15, 12, blue[4]),
    ]
    for x, y, c in right_arc:
        px(img, x, y, c)

    return img


# ---------------------------------------------------------------------------
# 8. sp-tram-shelter (48x32) — Cast-iron columns + verdigris sheet-metal roof + bench
# ---------------------------------------------------------------------------
def build_sp_tram_shelter(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    kuro = R["kuro"]
    steel = R["steel"]
    teal = R["teal"]
    mid = R["midori"]
    yel = R["yellow"]
    ora = R["orange"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    glass = R["glass"]
    pave = R["pavement"]
    red = R["red"]

    # Grounded contact shadow along bottom curb & column plinths (y=29..30)
    hline(img, 4, 45, 30, kuro[0])
    hline(img, 3, 45, 29, kuro[0])
    px(img, 45, 28, kuro[0])

    # --- Stone & Iron Platform Curb Foundation (x=4..43, y=26..29) ---
    hline(img, 5, 42, 26, pave[4])
    for x in range(5, 43):
        px(img, x, 27, pave[3] if (x % 8 != 0) else pave[1])
        px(img, x, 28, pave[1] if (x % 8 != 0) else kuro[1])

    # --- Rear Glazed Cast-Iron Windscreen Wall (x=7..40, y=13..26) ---
    for y in range(13, 26):
        for x in range(7, 41):
            if x in (7, 18, 29, 40):
                px(img, x, y, kuro[1] if x in (7, 40) else kuro[2])
            elif y <= 14:
                px(img, x, y, glass[0])
            elif y < 21:
                glint = ((x + y) % 11 in (0, 1)) and (y > 15)
                px(img, x, y, glass[4] if glint else (glass[2] if y < 18 else glass[1]))
            elif y == 21:
                px(img, x, y, steel[2])
            else:
                px(img, x, y, kuro[1])

    # --- Waiting Bench Tucked Inside Shelter ("벤치", x=11..36, y=18..27) ---
    for bx in (13, 24, 34):
        vline(img, bx, 18, 27, kuro[0])
        px(img, bx, 18, yel[4])

    # Crisp slatted cedar/walnut backrest (y=19 and y=21, w/ dark 1px gap at y=20 & y=22!)
    hline(img, 12, 35, 19, cedar[4])
    hline(img, 12, 35, 20, dwood[1])
    hline(img, 12, 35, 21, wood[4])
    hline(img, 12, 35, 22, dwood[0])  # backrest-to-seat shadow crease
    for bx in (13, 24, 34):
        px(img, bx, 19, steel[3])
        px(img, bx, 21, steel[2])

    # 3/4 Wooden bench seat plane (y=23..25: 2px seat top + 1px bright front lip, Class C!)
    hline(img, 11, 36, 23, cedar[4])
    hline(img, 11, 36, 24, cedar[5])  # bright 1px front seat edge
    hline(img, 12, 35, 25, dwood[0])  # under-seat shadow

    # Cast-iron bench armrests (x=11..12 and x=35..36, y=20..24) & 3 front legs (y=25..27)
    for ax in (11, 35):
        px(img, ax, 20, yel[4])
        px(img, ax + 1, 20, steel[4])
        vline(img, ax, 21, 24, steel[4] if ax == 11 else steel[3])
        vline(img, ax + 1, 21, 24, kuro[1])
    for lx in (12, 24, 35):
        px(img, lx, 25, steel[4])
        px(img, lx, 26, steel[4])
        px(img, lx + 1, 26, kuro[0])
        px(img, lx, 27, yel[3])  # brass bolt foot on curb

    # --- Foreground Cast-Iron Fluted Columns & Spandrel Brackets ("무쇠 기둥", x=4..6 & x=41..43) ---
    for cx0, is_left in ((4, True), (41, False)):
        for y in range(13, 27):
            px(img, cx0, y, kuro[0] if is_left else steel[3])
            px(img, cx0 + 1, y, steel[4] if is_left else steel[2])
            px(img, cx0 + 2, y, kuro[1] if is_left else kuro[0])
        for cy_ring in (18, 24):
            px(img, cx0, cy_ring, yel[3])
            px(img, cx0 + 1, cy_ring, yel[5] if is_left else yel[4])
            px(img, cx0 + 2, cy_ring, yel[2])
        for y in range(26, 30):
            px(img, cx0 - 1, y, kuro[0])
            px(img, cx0, y, steel[4] if y == 26 else steel[3])
            px(img, cx0 + 1, y, steel[4] if y < 28 else steel[2])
            px(img, cx0 + 2, y, kuro[2])
            px(img, cx0 + 3, y, kuro[0])
        px(img, cx0 + 1, 28, yel[3])

    for dx, y in ((7, 13), (8, 13), (9, 13), (7, 14), (8, 14), (7, 15)):
        px(img, dx, y, steel[3] if (dx + y) % 2 == 0 else kuro[2])
    px(img, 8, 14, yel[3])
    for dx, y in ((40, 13), (39, 13), (38, 13), (40, 14), (39, 14), (40, 15)):
        px(img, dx, y, steel[2] if (dx + y) % 2 == 0 else kuro[1])
    px(img, 39, 14, yel[3])

    # Small glowing warm amber tram-stop lantern hanging under left-center eave (x=13..15, y=13..16)
    px(img, 14, 13, yel[3])
    px(img, 13, 14, ora[3])
    px(img, 14, 14, yel[5])
    px(img, 15, 14, ora[4])
    px(img, 13, 15, ora[3])
    px(img, 14, 15, yel[5])
    px(img, 15, 15, ora[2])
    px(img, 14, 16, kuro[0])

    # --- Verdigris Corrugated Sheet-Metal Roof ("녹청 철판 지붕", y=1..13, x=2..45) ---
    hline(img, 3, 44, 3, teal[0])
    for y in range(4, 12):
        px(img, 2, y, teal[0])
        px(img, 45, y, kuro[0])
        for x in range(3, 45):
            rib_phase = (x - 3) % 5
            zone = 0 if (x < 22 and y < 8) else (1 if x < 35 else 2)
            if y == 4 and rib_phase != 1:
                # Upper pitched ridge highlight strip
                c = teal[5] if x < 28 else teal[4]
            elif y == 7 and rib_phase not in (0, 1):
                # Subtle horizontal sheet-metal lap seam mid-roof
                c = teal[2] if zone < 2 else teal[1]
            elif rib_phase == 0:
                c = teal[5] if zone == 0 else (teal[4] if zone == 1 else teal[3])
            elif rib_phase == 1:
                c = teal[2] if zone == 0 else teal[1]
            else:
                if zone == 0:
                    c = teal[4] if (x + y) % 4 == 0 else teal[3]
                elif zone == 1:
                    c = teal[3] if (x * 2 + y) % 5 != 0 else mid[4]
                else:
                    c = teal[2] if (x + y) % 3 != 0 else teal[1]
            if y == 10 and rib_phase == 3:
                c = teal[5] if x < 28 else teal[3]
            px(img, x, y, c)

    for x in range(2, 46):
        if x in (2, 45):
            px(img, x, 11, kuro[0])
            px(img, x, 12, kuro[0])
        else:
            px(img, x, 11, yel[4] if (x % 5 == 3 and x < 32) else (teal[4] if x < 26 else teal[2]))
            px(img, x, 12, steel[4] if x < 20 else (steel[3] if x < 36 else steel[2]))
    for bx in (3, 4, 43, 44):
        px(img, bx, 12, yel[4] if bx < 10 else yel[3])
    for x in range(6, 42, 2):
        if x not in (13, 14, 15):
            px(img, x, 13, kuro[0])

    # Wrought-iron ridge cresting & central brass Tram-Stop Route Crest on roof ridge (y=0..3)
    for x in range(5, 43, 3):
        px(img, x, 2, steel[3] if x < 26 else steel[2])
    for fx in (4, 43):
        px(img, fx, 1, yel[5] if fx == 4 else yel[3])
        px(img, fx, 2, yel[4] if fx == 4 else yel[2])
    hline(img, 21, 26, 0, kuro[0])
    for i, c in enumerate([kuro[0], yel[4], yel[5], yel[5], yel[4], yel[3], yel[2], kuro[0]]):
        px(img, 20 + i, 1, c)
    for i, c in enumerate([kuro[0], yel[4], red[3], red[4], yel[5], red[3], yel[3], kuro[0]]):
        px(img, 20 + i, 2, c)
    hline(img, 20, 27, 3, yel[3])
    px(img, 22, 3, yel[5])
    px(img, 25, 3, yel[4])

    return img


BUILDERS = [
    ("sp-poster-column", (16, 32), build_sp_poster_column),
    ("sp-rug", (48, 32), build_sp_rug),
    ("sp-scrap-heap", (32, 16), build_sp_scrap_heap),
    ("sp-stall-parts", (48, 48), build_sp_stall_parts),
    ("sp-stool", (16, 16), build_sp_stool),
    ("sp-tavern-table", (32, 32), build_sp_tavern_table),
    ("sp-tesla-coil", (16, 48), build_sp_tesla_coil),
    ("sp-tram-shelter", (48, 32), build_sp_tram_shelter),
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate steampunk_city-b04 sprites.")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT_DIR, help="Output directory")
    args = parser.parse_args()

    ramps = load_ramps()
    out_dir: Path = args.out
    out_dir.mkdir(parents=True, exist_ok=True)

    for item_id, expected_size, fn in BUILDERS:
        img = fn(ramps)
        assert img.size == expected_size, f"{item_id}: size {img.size} != {expected_size}"
        out_path = out_dir / f"{item_id}.png"
        img.save(out_path, format="PNG")
        print(f"wrote {out_path} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
