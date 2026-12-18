#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for micro-batch atlas_biome_interior-b01.

Produces 6 hand-crafted 3/4 top-down fantasy-interior sprites strictly locked
to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, pure_black=0):
  1. hand-interior-altar.png           (32x32, 2x2) - Marble altar with purple cloth & candlesticks
  2. hand-interior-control-console.png (32x32, 2x2) - Magitek 2-tile control console with blinking buttons
  3. hand-interior-gauge-panel.png     (16x32, 1x2) - Wall-mounted twin-needle brass pressure gauge panel
  4. hand-interior-round-rug.png       (32x32, 2x2) - Walkable woven burgundy & gold medallion round rug
  5. hand-interior-runner.png          (16x48, 1x3) - Walkable gold-bordered red checkered corridor runner
  6. hand-interior-telescope.png       (16x16, 1x1) - Angled brass telescope on depth-offset wooden tripod
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "atlas_biome_interior-b01_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hspan(img: Image.Image, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, c)


def vspan(img: Image.Image, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px(img, x, y, c)


# ---------------------------------------------------------------------------
# 1. hand-interior-altar (32x32) — 보라 천을 두른 대리석 제단(2칸)
# ---------------------------------------------------------------------------
def build_altar(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = R["ink"]
    stone = R["stone"]
    cream = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    roof = R["rooftile"]
    pink = R["pink"]
    conc = R["concrete"]
    wht = R["white"]
    navy = R["navy"]

    # True royal violet-purple velvet ramp (strictly from fable-city ramps)
    p_out = ink[0]       # #1a1226
    p_deep = ink[1]      # #2b203f
    p_fold = roof[1]     # #562945 (warm plum fold)
    p_mid = ink[2]       # #3d2f52 (royal violet core)
    p_lit = conc[1]      # #544c68 (lit violet velvet)
    p_sheen = wht[0]     # #6e6a84 (upper-left velvet sheen)
    p_edge = navy[4]     # #5a68a8 / lavender-indigo accent

    # Grounded drop shadow at bottom-right
    hspan(img, 3, 29, 31, ink[0])
    px(img, 30, 30, ink[0])
    px(img, 30, 29, ink[0])
    vspan(img, 28, 17, 27, ink[0])

    # --- Stepped Plinth Base (y=27..30, x=2..29) ---
    hspan(img, 3, 28, 27, stone[1])
    px(img, 2, 28, stone[0])
    px(img, 29, 28, stone[0])
    hspan(img, 3, 28, 28, stone[5])
    hspan(img, 4, 15, 28, cream[5])  # upper-left light on plinth ledge
    px(img, 2, 29, stone[0])
    px(img, 29, 29, stone[0])
    for x in range(3, 29):
        c = stone[4] if x < 16 else stone[3]
        if x in (8, 23):
            c = stone[2]
        px(img, x, 29, c)
    hspan(img, 2, 29, 30, stone[0])

    # --- Sculpted Front Marble Body (y=16..27, x=4..27) ---
    for y in range(16, 28):
        px(img, 4, y, stone[0])
        px(img, 27, y, stone[0])
        for x in range(5, 27):
            if y == 16:
                c = stone[1]  # deep overhang shadow under mensa slab
            elif y == 17:
                c = stone[2]
            else:
                c = stone[4] if x < 15 else stone[3]
            px(img, x, y, c)

    # Fluted Left & Right Marble Pilasters (x=5..8 and x=23..26, y=17..26)
    for px0, lit_side in ((5, True), (23, False)):
        hspan(img, px0, px0 + 3, 17, stone[2])
        hspan(img, px0, px0 + 3, 18, stone[5] if lit_side else stone[4])
        for y in range(19, 26):
            px(img, px0, y, cream[5] if lit_side else stone[4])
            px(img, px0 + 1, y, stone[3] if lit_side else stone[2])  # flute groove
            px(img, px0 + 2, y, stone[5] if lit_side else stone[4])
            px(img, px0 + 3, y, stone[2] if lit_side else stone[1])
        hspan(img, px0, px0 + 3, 26, stone[5] if lit_side else stone[4])

    # Subtle carved recess lines adjacent to cloth (x=9 and x=22)
    vspan(img, 9, 17, 26, stone[2])
    vspan(img, 22, 17, 26, stone[1])

    # --- Stepped Overhanging Marble Mensa Slab (3/4 Top Plane y=6..14 + Lip y=15) ---
    hspan(img, 2, 29, 6, stone[0])
    for y in range(7, 14):
        px(img, 1, y, stone[0])
        px(img, 30, y, stone[0])
        for x in range(2, 30):
            if y == 7:
                c = cream[5] if x < 18 else stone[5]
            elif x == 2:
                c = cream[6]
            elif x == 29:
                c = stone[3]
            else:
                c = stone[6] if (x + y < 26) else stone[5]
            px(img, x, y, c)

    # Recessed inner carved frame on left & right wings of the top slab
    for x in range(3, 10):
        px(img, x, 8, stone[4])
        px(img, x, 12, cream[5])
    for x in range(22, 29):
        px(img, x, 8, stone[3])
        px(img, x, 12, stone[5])
    for vx, vy in ((4, 9), (5, 10), (6, 10), (25, 9), (26, 10), (24, 11)):
        px(img, vx, vy, stone[4])

    # Crisp 1px front marble lip (y=14) & 1px molded cornice edge (y=15)
    px(img, 1, 14, stone[0])
    px(img, 30, 14, stone[0])
    for x in range(2, 30):
        px(img, x, 14, cream[6] if x < 18 else cream[5])
    px(img, 1, 15, stone[1])
    px(img, 30, 15, stone[0])
    for x in range(2, 30):
        px(img, x, 15, stone[4] if x < 16 else stone[3])

    # --- Royal Purple Altar Cloth (Smooth Draped Folds on Top y=6..14 + Front y=15..27) ---
    hspan(img, 10, 21, 6, p_out)
    # Continuous vertical fold profile across x=11..20
    top_fold_cols = {
        11: p_deep,
        12: p_lit,
        13: p_sheen,
        14: p_lit,
        15: p_mid,
        16: p_fold,
        17: p_lit,
        18: p_mid,
        19: p_fold,
        20: p_deep,
    }
    front_fold_cols = {
        11: p_lit,
        12: p_mid,
        13: p_lit,
        14: p_mid,
        15: p_fold,
        16: p_mid,
        17: p_fold,
        18: p_deep,
        19: p_fold,
        20: p_out,
    }
    for y in range(7, 15):
        px(img, 10, y, yel[3] if y < 14 else yel[4])
        px(img, 21, y, yel[2] if y < 14 else yel[3])
        for x in range(11, 21):
            c = top_fold_cols[x]
            if y == 14 and x not in (11, 20):
                # Bright crease catching top light along front marble lip
                c = p_sheen if x < 17 else p_lit
            px(img, x, y, c)
            if x == 12 and y in (8, 9, 10):
                px(img, x, y, p_edge)

    # Front hanging purple antependium (x=10..21, y=15..24)
    for y in range(15, 25):
        px(img, 10, y, yel[3] if y % 2 == 0 else yel[2])
        px(img, 21, y, yel[2] if y % 2 == 0 else yel[1])
        for x in range(11, 21):
            if y == 15:
                c = p_deep  # sharp fold turn below front lip
            else:
                c = front_fold_cols[x]
                if x == 12 and y in (17, 18, 19, 20):
                    c = p_sheen
            px(img, x, y, c)
        px(img, 22, y, stone[1])  # cloth shadow on marble

    # Gold embroidered sacred cross emblem on front purple cloth (x=13..18, y=17..22)
    vspan(img, 15, 17, 22, yel[4])
    vspan(img, 16, 17, 22, yel[2])
    hspan(img, 13, 18, 19, yel[4])
    px(img, 18, 19, yel[2])
    px(img, 15, 19, yel[5])
    px(img, 14, 18, pink[1])  # warm gem glow around cross center
    px(img, 17, 20, p_out)

    # Scalloped gold bottom hem & fringe tassels (y=24..27)
    hspan(img, 10, 21, 24, yel[3])
    px(img, 10, 24, yel[4])
    px(img, 21, 24, yel[2])
    for x in range(10, 22):
        if x % 2 == 0:
            px(img, x, 25, yel[4] if x < 16 else yel[3])
            px(img, x, 26, yel[2])
            px(img, x, 27, stone[1])
        else:
            px(img, x, 25, p_out)
            px(img, x, 26, stone[2])

    # --- Silhouette-Breaking Sacred Props on Top Slab ---
    # 1. Left & Right Brass Candlesticks with Tapered Lit Wax Candles (cx=5, 24)
    for cx in (5, 24):
        hspan(img, cx, cx + 3, 11, stone[3])
        # Brass circular foot (y=9..10)
        hspan(img, cx - 1, cx + 2, 10, yel[1])
        px(img, cx, 10, yel[3])
        px(img, cx - 1, 10, yel[2])
        hspan(img, cx, cx + 1, 9, yel[2])
        px(img, cx, 9, yel[4])
        # Brass drip pan (y=8)
        hspan(img, cx - 1, cx + 2, 8, yel[2])
        px(img, cx - 1, 8, yel[4])
        px(img, cx, 8, yel[3])
        # Ivory wax candle cylinder (y=4..7) with tapered top shoulder
        vspan(img, cx - 1, 5, 7, stone[1])
        vspan(img, cx, 4, 7, cream[6])
        vspan(img, cx + 1, 4, 7, cream[4])
        vspan(img, cx + 2, 5, 7, stone[1])
        px(img, cx - 1, 4, stone[2])
        px(img, cx + 2, 4, stone[1])
        # Warm glowing teardrop flame (y=1..3)
        px(img, cx, 1, org[4])
        px(img, cx, 2, yel[5])
        px(img, cx + 1, 2, org[4])
        px(img, cx, 3, yel[5])
        px(img, cx + 1, 3, org[3])

    # 2. Center Golden Sacred Chalice on Purple Runner (x=13..18, y=2..11)
    hspan(img, 14, 18, 11, p_out)
    hspan(img, 13, 18, 10, yel[1])
    px(img, 14, 10, yel[4])
    px(img, 15, 10, yel[3])
    hspan(img, 14, 17, 9, yel[3])
    px(img, 14, 9, yel[4])
    px(img, 15, 8, yel[4]); px(img, 16, 8, yel[1])
    px(img, 15, 7, yel[3]); px(img, 16, 7, yel[1])
    # Chalice cup bowl with 3/4 elliptical top opening (y=2..6)
    hspan(img, 14, 17, 2, yel[1])
    px(img, 13, 3, yel[1]); px(img, 18, 3, yel[0])
    px(img, 14, 3, yel[5])
    px(img, 15, 3, red[2]); px(img, 16, 3, red[1])
    px(img, 17, 3, yel[3])
    for y in (4, 5):
        px(img, 13, y, yel[1])
        px(img, 14, y, yel[5] if y == 4 else yel[4])
        px(img, 15, y, yel[4] if y == 4 else red[4])
        px(img, 16, y, yel[3])
        px(img, 17, y, yel[2])
        px(img, 18, y, yel[0])
    hspan(img, 14, 17, 6, yel[2])
    px(img, 14, 6, yel[3]); px(img, 17, 6, yel[0])

    return img


# ---------------------------------------------------------------------------
# 2. hand-interior-control-console (32x32) — 제어반(움직임, 2칸)
# ---------------------------------------------------------------------------
def build_control_console(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    kaw = R["kawara"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    grn = R["green"]
    teal = R["teal"]
    blu = R["blue"]
    glass = R["glass"]
    roof = R["rooftile"]

    # Grounded drop shadow
    hspan(img, 2, 30, 31, ink[0])
    px(img, 30, 30, ink[0])
    vspan(img, 29, 20, 30, ink[0])

    # --- Right-flank Curved Copper Conduit Pipe (x=28..30, y=6..15) ---
    px(img, 28, 6, roof[0]); px(img, 29, 6, roof[0])
    px(img, 28, 7, org[4]); px(img, 29, 7, org[2]); px(img, 30, 7, roof[0])
    for y in range(8, 14):
        px(img, 29, y, org[3] if y < 11 else org[2])
        px(img, 30, y, roof[0])
        if y == 10:
            px(img, 28, y, yel[3]); px(img, 29, y, yel[2])
    px(img, 28, 14, org[2]); px(img, 29, 14, roof[0])

    # --- Lower Riveted Iron & Brass Cabinet Elevation (x=2..28, y=18..30) ---
    for y in range(18, 30):
        px(img, 2, y, kuro[0])
        px(img, 28, y, kuro[0])
        for x in range(3, 28):
            if y in (18, 19):
                c = kuro[0] if y == 18 else kuro[1]
            else:
                c = kaw[2] if x < 16 else kaw[1]
            px(img, x, y, c)

    # Flared bolted corner feet (x=1..5 and x=25..29, y=28..30) & recessed toe-kick
    hspan(img, 6, 24, 29, kuro[1])
    hspan(img, 6, 24, 30, kuro[0])
    for fx in (1, 25):
        hspan(img, fx, fx + 4, 28, kuro[0])
        px(img, fx, 29, kuro[0]); px(img, fx + 4, 29, kuro[0])
        px(img, fx + 1, 29, yel[3])
        px(img, fx + 2, 29, steel[4])
        px(img, fx + 3, 29, yel[1])
        hspan(img, fx, fx + 4, 30, kuro[0])

    # Left service bay (x=4..11, y=20..27)
    hspan(img, 4, 11, 20, kuro[1]); hspan(img, 4, 11, 27, steel[3])
    vspan(img, 4, 20, 27, kuro[1]); vspan(img, 11, 20, 27, steel[2])
    for y in range(21, 27):
        for x in range(5, 11):
            px(img, x, y, kuro[1] if y % 2 == 0 else steel[2])
    px(img, 5, 21, yel[3]); px(img, 10, 21, yel[2])

    # Right service bay (x=19..26, y=20..27)
    hspan(img, 19, 26, 20, kuro[1]); hspan(img, 19, 26, 27, steel[2])
    vspan(img, 19, 20, 27, kuro[1]); vspan(img, 26, 20, 27, steel[2])
    for y in range(21, 27):
        for x in range(20, 26):
            px(img, x, y, kuro[1] if y % 2 == 0 else kuro[2])
    px(img, 20, 21, yel[3]); px(img, 25, 21, yel[2])
    px(img, 21, 23, grn[4]); px(img, 23, 23, org[4]); px(img, 24, 23, red[4])

    # Central Brass-Ringed Arcane Power Core Window (x=13..17, y=20..26)
    hspan(img, 14, 16, 20, yel[3]); hspan(img, 14, 16, 26, yel[1])
    vspan(img, 13, 21, 25, yel[3]); vspan(img, 17, 21, 25, yel[1])
    for y in range(21, 26):
        for x in range(14, 17):
            px(img, x, y, org[3])
    px(img, 15, 23, yel[5]); px(img, 14, 22, yel[4])
    px(img, 15, 22, org[5]); px(img, 16, 24, org[2])

    # --- Main 3/4 Control Desk Top Plane (y=9..16, 8px deep!) + Bullnose Front Lip (y=17) ---
    hspan(img, 2, 28, 9, kuro[0])
    for y in range(10, 17):
        px(img, 1, y, kuro[0]); px(img, 29, y, kuro[0])
        px(img, 2, y, yel[3] if y < 15 else yel[4])
        px(img, 28, y, yel[2] if y < 15 else yel[1])
        for x in range(3, 28):
            c = kaw[4] if (x + y < 26) else kaw[3]
            if y == 10:
                c = steel[4]
            px(img, x, y, c)

    # Crisp 1px front brass/steel bullnose lip (y=17)
    px(img, 1, 17, kuro[0]); px(img, 29, 17, kuro[0])
    for x in range(2, 29):
        if x in (2, 3, 19, 27, 28):
            px(img, x, 17, yel[4] if x < 20 else yel[3])
        else:
            px(img, x, 17, steel[5] if x < 19 else steel[4])

    # Brass divider bar between button matrix (left) and lever quadrant (right)
    vspan(img, 19, 10, 16, yel[3])

    # Illuminated Blinking Button Matrix on 3/4 Top Plane (x=4..17, y=11..15)
    for y in range(11, 16):
        for x in range(4, 18):
            px(img, x, y, kuro[2] if (x + y) % 2 == 0 else kuro[1])

    buttons = [
        (5, 11, red[5], red[3]),
        (8, 11, grn[5], grn[3]),
        (11, 11, yel[5], org[4]),
        (14, 11, teal[5], teal[3]),
        (16, 11, red[2], red[1]),
        (5, 14, teal[5], blu[3]),
        (8, 14, org[5], org[3]),
        (11, 14, grn[2], grn[1]),
        (13, 14, red[5], red[3]),
        (16, 14, yel[5], yel[3]),
    ]
    for bx, by, c_hi, c_lo in buttons:
        px(img, bx, by, c_hi)
        px(img, bx + 1, by, c_lo)
        px(img, bx, by + 1, c_lo)
        px(img, bx + 1, by + 1, kuro[0])

    # Recessed Dark Throttle Quadrant Bed + High-Contrast Levers (x=21..26, y=11..15)
    for y in range(11, 16):
        for x in range(21, 27):
            px(img, x, y, kuro[1])
    for lx, knob_hi, knob_lo, ky in ((22, red[5], red[3], 10), (25, yel[5], yel[3], 11)):
        vspan(img, lx, 11, 15, kuro[0])            # dark lever slot
        vspan(img, lx, ky + 1, 14, steel[6])       # bright polished steel shaft
        px(img, lx, ky, knob_hi)                   # spherical lever knob
        px(img, lx + 1, ky, knob_lo)
        px(img, lx + 1, ky + 1, kuro[0])

    # --- Upper-Left Raised Arcane Monitor Hood (x=3..18, y=2..10) ---
    hspan(img, 4, 17, 2, kuro[0])
    for y in range(3, 6):
        px(img, 3, y, kuro[0]); px(img, 18, y, kuro[0])
        for x in range(4, 18):
            c = steel[5] if y == 3 else (kaw[4] if x < 12 else kaw[3])
            px(img, x, y, c)
    px(img, 4, 3, yel[4]); px(img, 5, 3, yel[3])
    px(img, 16, 3, yel[3]); px(img, 17, 3, yel[2])
    px(img, 3, 6, kuro[0]); px(img, 18, 6, kuro[0])
    hspan(img, 4, 17, 6, yel[3]); px(img, 4, 6, yel[4])
    for y in range(7, 11):
        px(img, 3, y, kuro[0]); px(img, 18, y, kuro[0])
        px(img, 4, y, steel[2]); px(img, 17, y, steel[1])
        for x in range(5, 17):
            px(img, x, y, glass[0] if y == 7 else glass[1])
    hspan(img, 4, 17, 10, kuro[1])
    wave = [(6, 9, teal[4]), (7, 8, teal[5]), (8, 8, grn[5]), (9, 9, teal[4]),
            (10, 8, grn[5]), (11, 7, teal[5]), (12, 9, teal[4]), (13, 8, teal[5]),
            (14, 8, yel[4]), (15, 9, org[4])]
    for wx, wy, wc in wave:
        px(img, wx, wy, wc)

    # --- Upper-Right Twin Glowing Aether Vacuum Tubes (x=20..23 and x=24..27, y=1..9) ---
    for tx, glow_hi, glow_mid, glow_lo in (
        (20, glass[6], teal[4], glass[3]),
        (24, yel[5], org[4], org[2]),
    ):
        hspan(img, tx + 1, tx + 2, 1, kuro[0])
        px(img, tx, 2, kuro[0]); px(img, tx + 3, 2, kuro[0])
        px(img, tx + 1, 2, yel[4]); px(img, tx + 2, 2, yel[2])
        for y in range(3, 9):
            px(img, tx, y, kuro[0]); px(img, tx + 3, y, kuro[0])
            if y == 6:
                # Brass middle calibration ring
                px(img, tx + 1, y, yel[3]); px(img, tx + 2, y, yel[1])
            else:
                px(img, tx + 1, y, glow_hi if y in (4, 5, 7) else glow_mid)
                px(img, tx + 2, y, glow_mid if y in (4, 5) else glow_lo)
        px(img, tx, 9, kuro[0]); px(img, tx + 3, 9, kuro[0])
        px(img, tx + 1, 9, yel[4]); px(img, tx + 2, 9, yel[2])

    return img


# ---------------------------------------------------------------------------
# 3. hand-interior-gauge-panel (16x32) — 계기판(움직임)
# ---------------------------------------------------------------------------
def build_gauge_panel(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    cream = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    teal = R["teal"]
    roof = R["rooftile"]

    # --- Top Twin Steam/Aether Conduit Pipes (y=0..4) ---
    for px0, hi, mid, lo in ((4, yel[4], yel[3], yel[1]), (9, org[4], org[3], roof[2])):
        hspan(img, px0, px0 + 2, 0, kuro[0])
        px(img, px0 - 1, 1, kuro[0]); px(img, px0 + 3, 1, kuro[0])
        px(img, px0, 1, hi); px(img, px0 + 1, 1, mid); px(img, px0 + 2, 1, lo)
        for y in range(2, 5):
            px(img, px0 - 1, y, kuro[0])
            px(img, px0, y, hi)
            px(img, px0 + 1, y, mid)
            px(img, px0 + 2, y, kuro[0])

    # Side Red Cast-Iron Valve Handwheel protruding left (x=0..2, y=2..6)
    vspan(img, 0, 3, 5, red[0])
    px(img, 1, 2, red[0]); px(img, 1, 6, red[0])
    px(img, 1, 3, red[4]); px(img, 1, 4, red[3]); px(img, 1, 5, red[2])
    px(img, 2, 3, red[3]); px(img, 2, 4, yel[4]); px(img, 2, 5, red[1])

    # --- Riveted Narrow Iron Mounting Backplate (x=3..12, y=4..28) ---
    # Narrower 10px backplate so the 12px round brass dials bulge cleanly on left & right!
    hspan(img, 4, 11, 4, kuro[0])
    px(img, 3, 5, kuro[0]); px(img, 12, 5, kuro[0])
    hspan(img, 4, 11, 5, steel[4])  # 3/4 top rim of backplate
    for y in range(6, 28):
        px(img, 3, y, kuro[0])
        px(img, 12, y, kuro[0])
        for x in range(4, 12):
            px(img, x, y, kuro[2] if x < 8 else kuro[1])
        px(img, 13, y, ink[0])

    # True Euclidean 12x12 pixel-circle brass pressure dial (x=2..13, y=y0..y0+11)
    circle_spans = [
        (0,  6,  9),   # 4px
        (1,  4, 11),   # 8px
        (2,  3, 12),   # 10px
        (3,  3, 12),   # 10px
        (4,  2, 13),   # 12px (bulges outside x=3..12 backplate!)
        (5,  2, 13),   # 12px
        (6,  2, 13),   # 12px
        (7,  2, 13),   # 12px
        (8,  3, 12),   # 10px
        (9,  3, 12),   # 10px
        (10, 4, 11),   # 8px
        (11, 6,  9),   # 4px
    ]

    def draw_round_dial(y0: int, needle: list[tuple[int, int]], high_alert: bool) -> None:
        span_map = {ry: (x0, x1) for ry, x0, x1 in circle_spans}
        for ry, x0, x1 in circle_spans:
            y = y0 + ry
            prev_span = span_map.get(ry - 1)
            next_span = span_map.get(ry + 1)
            for x in range(x0, x1 + 1):
                # Exact 1px boundary check for true circle outline
                on_outline = (
                    ry in (0, 11) or
                    x in (x0, x1) or
                    (prev_span is not None and (x < prev_span[0] or x > prev_span[1])) or
                    (next_span is not None and (x < next_span[0] or x > next_span[1]))
                )
                if on_outline:
                    px(img, x, y, yel[0] if (x + ry < 11) else kuro[0])
                    continue

                # 1px inner brass bezel ring
                p_in = span_map.get(ry - 1, (99, -1))
                n_in = span_map.get(ry + 1, (99, -1))
                on_bezel = (
                    ry in (1, 10) or
                    x in (x0 + 1, x1 - 1) or
                    (x <= p_in[0] or x >= p_in[1]) or
                    (x <= n_in[0] or x >= n_in[1])
                )
                if on_bezel:
                    if ry <= 3 and x <= 8:
                        c = yel[5] if (ry <= 2 and x <= 7) else yel[4]
                    elif ry >= 8 and x >= 8:
                        c = yel[1]
                    else:
                        c = yel[3] if x < 9 else yel[2]
                    px(img, x, y, c)
                else:
                    # Clean warm ivory dial face (6x6 / 8x8 clear center!)
                    c = cream[4] if (ry == 2 and x <= 9) else (cream[6] if (x + ry < 13) else cream[5])
                    px(img, x, y, c)

            # Wall shadow to the right of bulging bezel
            if x1 + 1 < 16 and ry >= 3:
                px(img, x1 + 1, y, ink[0])

        # Clean scale ticks & right-side red danger zone inside ivory face
        px(img, 5, y0 + 4, kuro[3])                        # left scale tick
        px(img, 7, y0 + 3, kuro[3])                        # 12 o'clock scale tick
        px(img, 10, y0 + 4, red[4])                        # 2 o'clock danger arc
        px(img, 10, y0 + 5, red[4] if high_alert else red[3])  # 3 o'clock danger arc

        # Crisp dark/crimson indicator needle + center pivot
        for nx, ny in needle:
            px(img, nx, y0 + ny, red[2])
        px(img, 7, y0 + 6, kuro[0])
        px(img, 8, y0 + 6, kuro[2])

    # Upper dial (y=5..16): needle angled upper-left (~10:30)
    draw_round_dial(5, [(5, 4), (6, 5)], high_alert=False)
    # 1px shadow gap & brass separator between upper and lower dials (y=17)
    hspan(img, 5, 10, 16, kuro[0])

    # Lower dial (y=16..27): needle angled upper-right (~2:00 high pressure!)
    draw_round_dial(16, [(9, 4), (8, 5)], high_alert=True)

    # --- Bottom Sight-Glass Manifold & Wall Shadow (y=28..31) ---
    px(img, 3, 28, kuro[0]); px(img, 12, 28, kuro[0])
    hspan(img, 4, 11, 28, yel[2]); px(img, 4, 28, yel[4]); px(img, 5, 28, yel[3])
    px(img, 3, 29, kuro[0]); px(img, 12, 29, kuro[0])
    px(img, 4, 29, yel[3]); px(img, 11, 29, yel[1])
    px(img, 5, 29, teal[3]); px(img, 6, 29, teal[5]); px(img, 7, 29, teal[5])
    px(img, 8, 29, teal[4]); px(img, 9, 29, teal[3]); px(img, 10, 29, teal[1])
    hspan(img, 4, 11, 30, kuro[0])
    hspan(img, 5, 12, 31, ink[0])

    return img


# ---------------------------------------------------------------------------
# 4. hand-interior-round-rug (32x32) — 둥근 양탄자(2x2, 밟을 수 있음)
# ---------------------------------------------------------------------------
def build_round_rug(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    aka = R["aka"]
    brick = R["brick"]
    straw = R["straw"]
    cream = R["cream"]
    mid = R["midori"]

    # Clean, symmetric 3/4 foreshortened circular medallion rug (30x27 oval + 1px front pile rim)
    cx, cy = 15.5, 15.0
    rx, ry = 14.1, 12.6

    for y in range(32):
        for x in range(32):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = math.hypot(dx, dy)

            if d <= 1.0:
                ax = abs(x - cx)
                ay = abs(y - cy)
                ang = math.atan2(ay, ax)  # 4-quadrant symmetric angle for crisp pixel motifs!
                deg_q = math.degrees(ang)
                weave = ((x // 2) + y) % 2
                lit_bias = dx + dy

                if d > 0.90:
                    # Smooth braided outer burgundy wool binding (zero stray jaggy tufts)
                    c = brick[2] if lit_bias < -0.15 else (brick[1] if lit_bias < 0.45 else aka[1])
                elif d > 0.73:
                    # Symmetric antique-gold Greek/diamond border band
                    sector = int(round(deg_q / 18.0))
                    is_diamond = (abs(d - 0.815) < 0.045) and (sector % 2 == 1)
                    if is_diamond:
                        c = brick[3] if lit_bias < 0.25 else aka[2]
                    else:
                        c = straw[3] if (weave == 0 and lit_bias < 0.35) else straw[2]
                elif d > 0.66:
                    # Inner sage & dark-wine beaded guard ring
                    sector = int(round(deg_q / 11.25))
                    c = mid[2] if (sector % 2 == 0) else brick[1]
                elif d > 0.39:
                    # Plush crimson wool field with symmetric 8-way botanical spandrels
                    cardinal_leaf = (
                        (ax < 1.2 and 5.2 <= ay <= 7.4) or
                        (ay < 1.2 and 5.8 <= ax <= 8.2) or
                        (abs(ax - ay * 1.12) < 0.95 and 4.0 <= ax <= 6.1)
                    )
                    if cardinal_leaf:
                        c = straw[3] if (ax < 0.7 or ay < 0.7) else mid[3]
                    else:
                        if lit_bias < -0.25:
                            c = brick[4] if weave == 0 else brick[3]
                        elif lit_bias > 0.45:
                            c = aka[2] if weave == 0 else brick[2]
                        else:
                            c = brick[3] if weave == 0 else aka[3]
                elif d > 0.30:
                    # Medallion antique-gold outer ring
                    c = straw[4] if lit_bias < 0.1 else straw[2]
                elif d > 0.14:
                    # Symmetric 8-point scholar's star rosette
                    on_star = (ax < 1.15 or ay < 1.15 or abs(ax - ay) < 0.95)
                    c = cream[3] if on_star else mid[3]
                else:
                    # Warm crimson & gold jewel heart
                    c = straw[4] if (ax < 0.7 and ay < 0.7) else brick[4]

                px(img, x, y, c)

    # 1px 3/4 southern wool pile thickness edge along the front curve
    for x in range(2, 30):
        for y in range(30, 15, -1):
            if img.getpixel((x, y))[3] == 255:
                if y + 1 < 32 and img.getpixel((x, y + 1))[3] == 0:
                    px(img, x, y + 1, aka[0] if x >= 14 else brick[0])
                break

    return img


# ---------------------------------------------------------------------------
# 5. hand-interior-runner (16x48) — 금테 두른 붉은 체크 긴 양탄자(1x3, 밟음)
# ---------------------------------------------------------------------------
def build_runner(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (16, 48), (0, 0, 0, 0))
    aka = R["aka"]
    brick = R["brick"]
    red = R["red"]
    yel = R["yellow"]
    straw = R["straw"]
    cream = R["cream"]

    # Top knotted antique-gold fringe tassels (y=0..1, x=2..13)
    for x in range(2, 14):
        if x % 2 == 0:
            px(img, x, 0, cream[3])
            px(img, x, 1, straw[3])
        else:
            px(img, x, 1, straw[2])

    # Main woven runner body (x=1..14, y=2..45)
    for y in range(2, 46):
        for x in range(1, 15):
            # Outer dark burgundy wool binding (1px top y=2, sides x=1/14, 1px 3/4 bottom pile y=45)
            if x == 1 or x == 14 or y == 2 or y == 45:
                if y == 45:
                    c = aka[0]  # 3/4 southern pile thickness directly above bottom fringe
                elif x == 1 and y < 32:
                    c = brick[2]
                elif x == 14:
                    c = aka[0]
                else:
                    c = aka[1]
                px(img, x, y, c)
                continue

            # Ornate 2px braided gold border (금테: x=2..3, x=12..13, y=3..4, y=43..44)
            in_gold_border = (x in (2, 3, 12, 13) or y in (3, 4, 43, 44))
            if in_gold_border:
                in_corner = (x in (2, 3, 12, 13) and y in (3, 4, 43, 44))
                if in_corner:
                    c = yel[4] if ((x + y) % 2 == 0) else yel[2]
                elif x in (2, 13) or y in (3, 44):
                    twist = (x + y) % 4
                    if twist == 0:
                        c = yel[4] if x < 11 else straw[3]
                    elif twist in (1, 2):
                        c = yel[3] if x < 12 else straw[2]
                    else:
                        c = yel[2]
                else:
                    # Inner beaded gold/burgundy trim line
                    c = brick[1] if ((x + y) % 2 == 1) else straw[3]
                px(img, x, y, c)
                continue

            # Inner Symmetric Red Checkered Field (붉은 체크: x=4..11, y=5..42 -> 8x38 px)
            # Clean 4x4 crimson & deep-burgundy checks with symmetric gold intersection dots
            cx_idx = (x - 4) // 4          # 0 (x=4..7) or 1 (x=8..11)
            cy_idx = ((y - 5) // 4) % 2    # alternating every 4px vertically
            lx = (x - 4) % 4
            ly = (y - 5) % 4
            weave = (x + y) % 2

            # Subtle golden cross-stitch pin dot at center of check intersections
            is_center_stitch = (x in (7, 8) and (y - 5) % 8 in (3, 4) and ((x + y) % 2 == 0))

            if is_center_stitch:
                c = straw[3]
            elif (cx_idx + cy_idx) % 2 == 0:
                # Warm crimson check square
                c = red[4] if (lx in (0, 1) and ly == 0 and weave == 0) else (red[3] if weave == 0 else brick[4])
            else:
                # Deep wine check square
                c = brick[2] if weave == 0 else aka[1]
            px(img, x, y, c)

    # Bottom knotted antique-gold fringe tassels (y=46..47, x=2..13) — flush under y=45 pile!
    for x in range(2, 14):
        if x % 2 == 1:
            px(img, x, 46, straw[3])
            px(img, x, 47, straw[1])
        else:
            px(img, x, 46, cream[2])

    return img


# ---------------------------------------------------------------------------
# 6. hand-interior-telescope (16x16) — 나무 삼각대에 놋쇠 경통을 비스듬히 올린 망원경
# ---------------------------------------------------------------------------
def build_telescope(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    ink = R["ink"]
    kuro = R["kuro"]
    wood = R["wood"]
    cedar = R["cedar"]
    yel = R["yellow"]
    org = R["orange"]
    glass = R["glass"]

    # Crisp per-foot grounded floor contact shadows (keeps open arch under tripod legs!)
    hspan(img, 2, 5, 15, ink[0])     # left foot shadow pad
    hspan(img, 8, 10, 14, ink[0])    # rear foot shadow pad (depth-offset higher!)
    hspan(img, 11, 14, 15, ink[0])   # right foot shadow pad

    # --- Wooden Tripod (Class C depth-offset 3 legs, y=8..14) ---
    # 1. Rear center-right leg (further back -> darker wood[1..2], terminates at y=13)
    px(img, 8, 10, wood[2])
    px(img, 8, 11, wood[2]); px(img, 9, 11, wood[0])
    px(img, 8, 12, wood[0]); px(img, 9, 12, wood[1])
    px(img, 9, 13, yel[1]); px(img, 10, 13, wood[0])

    # 2. Front-left wooden leg (closer -> lit upper-left walnut edge, splays to x=3, y=14)
    left_leg = [
        (5, 9, wood[0]), (6, 9, wood[4]),
        (4, 10, wood[0]), (5, 10, cedar[4]), (6, 10, wood[2]),
        (3, 11, wood[0]), (4, 11, cedar[4]), (5, 11, wood[3]), (6, 11, wood[0]),
        (3, 12, wood[0]), (4, 12, wood[4]), (5, 12, wood[1]),
        (2, 13, wood[0]), (3, 13, cedar[4]), (4, 13, wood[2]), (5, 13, wood[0]),
        (2, 14, wood[0]), (3, 14, yel[3]), (4, 14, wood[0]),
    ]
    for lx, ly, lc in left_leg:
        px(img, lx, ly, lc)

    # 3. Front-right wooden leg (splays to x=12, y=14)
    right_leg = [
        (9, 9, wood[3]), (10, 9, wood[0]),
        (9, 10, wood[4]), (10, 10, wood[2]), (11, 10, wood[0]),
        (9, 11, wood[0]), (10, 11, wood[4]), (11, 11, wood[2]), (12, 11, wood[0]),
        (10, 12, wood[0]), (11, 12, wood[3]), (12, 12, wood[0]),
        (10, 13, wood[0]), (11, 13, wood[3]), (12, 13, wood[1]), (13, 13, wood[0]),
        (11, 14, wood[0]), (12, 14, yel[2]), (13, 14, wood[0]),
    ]
    for rx_p, ry_p, rc in right_leg:
        px(img, rx_p, ry_p, rc)

    # Brass tripod head & cradle yoke (x=6..9, y=7..9)
    px(img, 7, 9, yel[3]); px(img, 8, 9, yel[1])
    px(img, 6, 8, wood[0]); px(img, 7, 8, yel[4]); px(img, 8, 8, yel[2]); px(img, 9, 8, wood[0])
    px(img, 7, 7, yel[3]); px(img, 8, 7, yel[1])

    # --- Diagonal Polished Brass Optical Tube (eyepiece lower-left -> objective bell upper-right) ---
    tube_outline = [
        (11, 0), (12, 0), (13, 0),
        (9, 1), (10, 1), (14, 1),
        (7, 2), (8, 2), (15, 2),
        (6, 3), (15, 3),
        (4, 4), (5, 4), (14, 4), (15, 4),
        (3, 5), (12, 5), (13, 5),
        (1, 6), (2, 6), (10, 6), (11, 6),
        (0, 7), (9, 7),
        (0, 8), (5, 8), (6, 8),
        (1, 9), (2, 9), (3, 9), (4, 9),
    ]
    for ox, oy in tube_outline:
        px(img, ox, oy, wood[0] if ox < 11 else kuro[0])

    # Narrow Eyepiece & Drawtube (x=1..5, y=6..8)
    px(img, 1, 7, glass[5])
    px(img, 1, 8, kuro[2])
    px(img, 2, 7, yel[4]); px(img, 2, 8, yel[1])
    px(img, 3, 6, yel[5]); px(img, 3, 7, yel[3]); px(img, 3, 8, yel[1])
    px(img, 4, 5, yel[4]); px(img, 4, 6, yel[3]); px(img, 4, 7, org[2]); px(img, 4, 8, yel[1])

    # Mid Brass Barrel + Clamping Ring (x=5..10, y=3..7)
    px(img, 5, 5, yel[5]); px(img, 5, 6, yel[3]); px(img, 5, 7, yel[1])
    px(img, 6, 4, yel[5]); px(img, 6, 5, yel[3]); px(img, 6, 6, org[2]); px(img, 6, 7, yel[1])
    px(img, 7, 3, yel[5]); px(img, 7, 4, yel[4]); px(img, 7, 5, yel[2]); px(img, 7, 6, yel[1])
    px(img, 8, 3, yel[5]); px(img, 8, 4, yel[3]); px(img, 8, 5, org[2]); px(img, 8, 6, yel[1])
    px(img, 9, 2, yel[5]); px(img, 9, 3, yel[4]); px(img, 9, 4, yel[3]); px(img, 9, 5, yel[1])
    px(img, 10, 2, yel[5]); px(img, 10, 3, yel[3]); px(img, 10, 4, org[2]); px(img, 10, 5, yel[1])

    # Flared Brass Objective Bell & Gleaming Cyan Glass Lens (x=11..14, y=1..4)
    px(img, 11, 1, yel[5]); px(img, 11, 2, yel[4]); px(img, 11, 3, yel[3]); px(img, 11, 4, yel[1])
    px(img, 12, 1, yel[4])
    px(img, 12, 2, glass[6])
    px(img, 13, 1, glass[5])
    px(img, 13, 2, glass[4])
    px(img, 12, 3, glass[4])
    px(img, 13, 3, glass[3])
    px(img, 14, 2, glass[3])
    px(img, 14, 3, glass[2])
    px(img, 13, 4, yel[2])
    px(img, 12, 4, yel[2])

    return img


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = load_ramps()

    sprites = {
        "hand-interior-altar.png": build_altar(ramps),
        "hand-interior-control-console.png": build_control_console(ramps),
        "hand-interior-gauge-panel.png": build_gauge_panel(ramps),
        "hand-interior-round-rug.png": build_round_rug(ramps),
        "hand-interior-runner.png": build_runner(ramps),
        "hand-interior-telescope.png": build_telescope(ramps),
    }

    expected_sizes = {
        "hand-interior-altar.png": (32, 32),
        "hand-interior-control-console.png": (32, 32),
        "hand-interior-gauge-panel.png": (16, 32),
        "hand-interior-round-rug.png": (32, 32),
        "hand-interior-runner.png": (16, 48),
        "hand-interior-telescope.png": (16, 16),
    }

    for fname, im in sprites.items():
        assert im.size == expected_sizes[fname], f"Size mismatch for {fname}: {im.size}"
        out_path = OUT_DIR / fname
        im.save(out_path)
        print(f"Generated {out_path.name} ({im.width}x{im.height})")


if __name__ == "__main__":
    main()
