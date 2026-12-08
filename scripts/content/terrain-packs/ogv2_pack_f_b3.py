#!/usr/bin/env python3
"""1-Pass object-gen-v2 Remake — Pack F Batch 3 (Badlands Industrial & Structural Props).

Generates and verifies 4 gold-standard 3/4 pixel-art props locked 100% to
`harness/object-gen-v2/palettes/fable-city.json` (binary alpha, zero #000000,
25-50 colors per sprite):
  1. rusted-container (64x32, 4x2)
  2. rusty-water-tank (32x48, 2x3)
  3. scrap-leanto     (48x32, 3x2)
  4. tire-stack       (32x32, 2x2)

Also renders a 4x nearest-neighbor QA contact sheet to:
  tiledata/modern-city/global2000/terrain_packs/pack_f_props/_qa_b3_4x.png
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[3]
OGV2_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
PACK_F_DIR = REPO_ROOT / "tiledata" / "modern-city" / "global2000" / "terrain_packs" / "pack_f_props"
QA_SHEET_PATH = PACK_F_DIR / "_qa_b3_4x.png"

RGBA = tuple[int, int, int, int]
ColorFn = Callable[[str, int], RGBA]


def make_color_lookup(palette_json: Path) -> ColorFn:
    data = json.loads(palette_json.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        parsed: list[RGBA] = []
        for hx in hex_list:
            s = hx.strip()
            parsed.append((int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255))
        ramps[name] = parsed

    def c(ramp: str, idx: int) -> RGBA:
        arr = ramps[ramp]
        clamped = 0 if idx < 0 else (len(arr) - 1 if idx >= len(arr) else idx)
        return arr[clamped]

    return c


def put(im: Image.Image, x: int, y: int, col: RGBA) -> None:
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), col)


def hline(im: Image.Image, x0: int, x1: int, y: int, col: RGBA) -> None:
    for x in range(x0, x1 + 1):
        put(im, x, y, col)


def vline(im: Image.Image, x: int, y0: int, y1: int, col: RGBA) -> None:
    for y in range(y0, y1 + 1):
        put(im, x, y, col)


def fill_rect(im: Image.Image, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(im, x, y, col)


# ---------------------------------------------------------------------------
# 1. rusted-container (64x32, 4x2)
# ---------------------------------------------------------------------------
def build_rusted_container(C: ColorFn) -> Image.Image:
    im = Image.new("RGBA", (64, 32), (0, 0, 0, 0))

    # Grounded 3/4 opaque cast shadow (bottom + angled right drop)
    hline(im, 4, 60, 28, C("kuro", 0))
    hline(im, 4, 61, 29, C("asphalt", 0))
    hline(im, 6, 60, 30, C("asphalt", 1))
    for dx in (5, 14, 15, 27, 28, 42, 43, 55, 61):
        put(im, dx, 30, C("soil", 0))
    for dx in (16, 29, 54):
        put(im, dx, 30, C("earth", 0))
    for y in range(15, 30):
        put(im, 60, y, C("kuro", 0) if y < 27 else C("asphalt", 0))
        if y >= 17:
            put(im, 61, y, C("asphalt", 1) if y < 28 else C("soil", 0))
        if 21 <= y <= 29:
            put(im, 62, y, C("soil", 0) if y < 27 else C("earth", 0))

    # --- Sunlit ribbed 3/4 roof plane (y=3..10, ~31% of container height) ---
    for x in range(3, 59):
        put(im, x, 3, C("brick", 2) if x < 28 else C("brick", 1))
    for x in range(5, 56):
        put(im, x, 4, C("aka", 5) if x < 34 else C("brick", 4))
        put(im, x, 10, C("aka", 6) if x < 26 else (C("brick", 5) if x < 46 else C("brick", 4)))

    # Transverse roof corrugation ribs (y=5..9, x=5..56)
    for y in range(5, 10):
        for x in range(5, 56):
            phase = (x - 5) % 3
            lit_bias = 1 if (x < 24 and y <= 7) else 0
            if phase == 0:
                col = C("aka", 5 + lit_bias) if x < 42 else C("brick", 5)
            elif phase == 1:
                col = C("brick", 4 + lit_bias) if x < 38 else C("brick", 3)
            else:
                col = C("brick", 2) if y < 8 else C("brick", 3)
            if 10 <= x <= 20 and 5 <= y <= 8 and (x + y) % 2 == 0 and phase != 2:
                col = C("kinari", 3) if phase == 0 else C("aka", 6)
            if phase == 2 and y in (8, 9) and (x % 6 in (2, 5)):
                col = C("earth", 2)
            put(im, x, y, col)

    # Welded galvanized scrap repair patch on right-center roof (x=38..44, y=5..8)
    for y in range(5, 9):
        for x in range(38, 45):
            if x in (38, 44) or y in (5, 8):
                put(im, x, y, C("cha", 2) if (x + y) % 2 == 0 else C("steel", 2))
            else:
                put(im, x, y, C("steel", 5) if (x + y) < 46 else C("kawara", 4))

    # Peeling red-oxide & brown rust scabs on roof
    roof_rust = [
        (25, 5, 4), (26, 5, 3), (27, 5, 2), (28, 6, 3), (26, 6, 2), (27, 6, 1),
        (29, 6, 4), (27, 7, 2), (28, 7, 3), (29, 7, 4), (30, 8, 3), (28, 8, 2),
        (48, 6, 3), (49, 6, 2), (50, 7, 2), (51, 7, 3), (49, 7, 1), (50, 8, 3),
        (13, 8, 3), (14, 8, 2), (15, 9, 3),
    ]
    for rx, ry, rtone in roof_rust:
        put(im, rx, ry, C("cha", rtone) if rtone <= 2 else C("rooftile", rtone))
    put(im, 27, 5, C("steel", 4))

    # --- Front vertical container wall (y=11..27, x=2..59) ---
    for y in range(4, 28):
        put(im, 2, y, C("brick", 1) if y < 18 else C("cha", 1))
        put(im, 3, y, C("aka", 5) if y < 16 else C("brick", 4))
        put(im, 4, y, C("brick", 2))

        put(im, 57, y, C("brick", 2))
        put(im, 58, y, C("brick", 3) if y < 15 else C("cha", 2))
        put(im, 59, y, C("cha", 0) if y >= 11 else C("brick", 1))

    # Overhang shadow beneath front roof header (y=11..12)
    for x in range(5, 57):
        put(im, x, 11, C("brick", 0) if (x - 5) % 3 == 2 else C("brick", 1))
        put(im, x, 12, C("brick", 1) if (x - 5) % 3 == 2 else C("brick", 2))

    # Deep alternating vertical corrugation flutes on main cargo wall (x=5..42, y=13..26)
    for y in range(13, 27):
        for x in range(5, 43):
            flute = (x - 5) % 3
            if flute == 0:
                if y <= 16:
                    col = C("aka", 5) if x < 28 else C("brick", 5)
                elif y <= 22:
                    col = C("brick", 4) if x < 34 else C("aka", 4)
                else:
                    col = C("aka", 3)
            elif flute == 1:
                if y <= 17:
                    col = C("brick", 4) if x < 24 else C("brick", 3)
                elif y <= 23:
                    col = C("brick", 3)
                else:
                    col = C("aka", 2)
            else:
                col = C("brick", 1) if y < 23 else C("brick", 0)
            put(im, x, y, col)

    # Organic peeling red-oxide rust patches & vertical seam corrosion (creeping up from sill & welds)
    # Sill corrosion rise table (per column x=6..42)
    sill_rise = {
        7: 2, 8: 3, 9: 2,
        13: 2, 14: 4, 15: 5, 16: 4, 17: 3, 18: 2,
        25: 1, 26: 2,
        31: 2, 32: 4, 33: 6, 34: 7, 35: 5, 36: 4, 37: 3, 38: 2, 40: 2,
    }
    for rx, h_rust in sill_rise.items():
        flute = (rx - 5) % 3
        y_top_rust = 27 - h_rust
        for ry in range(y_top_rust, 27):
            depth = 26 - ry
            if depth <= 1:
                put(im, rx, ry, C("darkwood", 1) if flute == 2 else C("cha", 1))
            elif ry == y_top_rust:
                put(im, rx, ry, C("orange", 2) if flute != 2 else C("rooftile", 3))
            else:
                put(im, rx, ry, C("rooftile", 3) if flute != 2 else C("cha", 2))
        # Subtle 1px peeling paint highlight only on sunlit ridges above rust edge
        if flute == 0 and h_rust >= 4 and y_top_rust - 1 >= 14:
            put(im, rx, y_top_rust - 1, C("aka", 6))

    # Upper weld rust drips streaming down corrugation troughs
    for wx, wy0, wlen in ((26, 12, 5), (27, 12, 3), (38, 12, 6), (39, 12, 3)):
        for dy in range(wlen):
            put(im, wx, wy0 + dy, C("cha", 1) if dy == 0 else (C("rooftile", 3) if dy < wlen - 1 else C("orange", 2)))
    # Exposed bare steel scratches inside deep rust scabs
    for sx, sy in ((15, 24), (16, 24), (33, 23), (34, 22), (34, 23)):
        put(im, sx, sy, C("steel", 4))

    # Faded white stenciled cargo code ("OP-42" + vertical shipping stripe + ISO mark)
    def paint_stencil(px: int, py: int, bright: bool = True) -> None:
        flute = (px - 5) % 3
        if flute == 2:
            put(im, px, py, C("white", 1) if bright else C("kinari", 1))
        elif flute == 0:
            put(im, px, py, C("cream", 5) if bright else C("cream", 3))
        else:
            put(im, px, py, C("white", 4) if bright else C("kinari", 2))

    for sy in range(14, 23):
        if sy != 19:
            paint_stencil(7, sy, bright=(sy < 20))

    glyphs = {
        "O": ["111", "101", "101", "101", "111"],
        "P": ["111", "101", "111", "100", "100"],
        "-": ["000", "000", "110", "000", "000"],
        "4": ["101", "101", "111", "001", "001"],
        "2": ["111", "001", "111", "100", "111"],
    }
    cursor_x = 10
    for ch in ("O", "P", "-", "4", "2"):
        rows = glyphs[ch]
        for gy, row in enumerate(rows):
            for gx, bit in enumerate(row):
                if bit == "1":
                    px, py = cursor_x + gx, 14 + gy
                    if (px, py) not in ((15, 17), (23, 18)):
                        paint_stencil(px, py, bright=(gy < 3))
        cursor_x += 4 if ch != "-" else 3

    for sx in (10, 11, 13, 15, 16, 18):
        paint_stencil(sx, 20, bright=False)

    # --- Right cargo double-door bay with locking bars & hinges (x=43..56, y=12..26) ---
    vline(im, 43, 11, 27, C("cha", 1))
    for y in range(12, 27):
        for x in range(44, 57):
            if x == 50:
                put(im, x, y, C("kuro", 0) if y > 12 else C("kuro", 1))
            else:
                base = C("brick", 3) if y < 19 else C("brick", 2)
                if y in (15, 23):
                    base = C("aka", 4) if y == 15 else C("cha", 2)
                if y == 12:
                    base = C("brick", 1)
                if y >= 24 and (x + y) % 3 == 0:
                    base = C("cha", 2)
                put(im, x, y, base)

    fill_rect(im, 52, 14, 54, 16, C("yellow", 3))
    put(im, 52, 14, C("yellow", 5))
    put(im, 53, 15, C("kuro", 1))
    put(im, 54, 16, C("orange", 3))

    for bx in (45, 48, 52, 55):
        for y in range(12, 27):
            if y in (12, 26):
                put(im, bx, y, C("steel", 3))
            elif y in (16, 22):
                put(im, bx, y, C("steel", 4))
            else:
                put(im, bx, y, C("steel", 6) if y < 18 else C("steel", 5))
            if bx + 1 != 50 and bx + 1 <= 56 and y not in (20, 21):
                put(im, bx + 1, y, C("brick", 1) if y < 22 else C("brick", 0))
        put(im, bx + 1 if bx < 55 else bx - 1, 20, C("steel", 5))
        put(im, bx, 21, C("yellow", 4) if bx in (48, 52) else C("steel", 3))

    for hy in (14, 19, 24):
        put(im, 43, hy, C("steel", 2))
        put(im, 44, hy, C("steel", 4))
        put(im, 44, hy + 1, C("rooftile", 3))
        put(im, 56, hy, C("steel", 4))
        put(im, 57, hy, C("steel", 2))
        put(im, 56, hy + 1, C("cha", 2))

    # --- Heavy bottom chassis sill rail & forklift pockets (y=27, x=5..56) ---
    for x in range(5, 57):
        put(im, x, 27, C("cha", 2) if x % 4 != 0 else C("steel", 2))
    for fx0, fx1 in ((19, 23), (32, 36)):
        hline(im, fx0, fx1, 26, C("steel", 2))
        hline(im, fx0, fx1, 27, C("kuro", 0))
        put(im, fx0, 27, C("steel", 1))
        put(im, fx1, 27, C("steel", 1))

    # --- 6 ISO Corner Steel Casting Blocks with twist-lock apertures ---
    def draw_casting(x0: int, y0: int, lit_top: bool) -> None:
        fill_rect(im, x0, y0, x0 + 3, y0 + 2, C("steel", 3))
        hline(im, x0, x0 + 3, y0, C("steel", 5) if lit_top else C("steel", 4))
        vline(im, x0, y0, y0 + 2, C("steel", 4))
        hline(im, x0, x0 + 3, y0 + 2, C("steel", 1))
        put(im, x0 + 3, y0 + 1, C("steel", 2))
        put(im, x0 + 1, y0 + 1, C("kuro", 0))
        put(im, x0 + 2, y0 + 1, C("steel", 0))

    draw_casting(2, 3, True)
    draw_casting(56, 3, True)
    draw_casting(2, 9, True)
    draw_casting(56, 9, True)
    draw_casting(2, 25, False)
    draw_casting(56, 25, False)

    put(im, 2, 3, (0, 0, 0, 0))
    put(im, 59, 3, (0, 0, 0, 0))

    return im


# ---------------------------------------------------------------------------
# 2. rusty-water-tank (32x48, 2x3)
# ---------------------------------------------------------------------------
def build_rusty_water_tank(C: ColorFn) -> Image.Image:
    im = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # --- 1. Damp ground shadow & leaking standpipe puddle (y=41..46) ---
    for y in range(41, 47):
        for x in range(4, 31):
            dx = (x - 16.5) / 12.5
            dy = (y - 44.0) / 2.6
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d <= 0.36:
                    col = C("glass", 0) if (x + y) % 2 == 0 else C("glass", 1)
                elif d <= 0.68:
                    col = C("kuro", 0) if y <= 44 else C("asphalt", 0)
                else:
                    col = C("soil", 0) if (x + y) % 2 == 0 else C("asphalt", 1)
                put(im, x, y, col)
    put(im, 13, 44, C("glass", 4))
    put(im, 14, 44, C("glass", 2))
    put(im, 17, 45, C("glass", 2))

    # --- 2. Rear trestle legs, rear bracing & concrete footings ---
    fill_rect(im, 9, 41, 11, 43, C("concrete", 2))
    put(im, 9, 41, C("concrete", 4))
    fill_rect(im, 19, 41, 21, 43, C("concrete", 1))
    put(im, 19, 41, C("concrete", 3))

    for y in range(31, 42):
        put(im, 9, y, C("darkwood", 2))
        put(im, 10, y, C("darkwood", 1))
        put(im, 19, y, C("darkwood", 2))
        put(im, 20, y, C("darkwood", 0))
    hline(im, 10, 19, 35, C("darkwood", 1))

    # Central vertical cast-iron standpipe / riser pipe (x=14..16, y=30..44)
    for y in range(30, 45):
        put(im, 14, y, C("steel", 4) if y % 5 != 0 else C("cha", 3))
        put(im, 15, y, C("steel", 2) if y % 4 != 0 else C("cha", 2))
        put(im, 16, y, C("kuro", 1))
    for fy in (33, 40):
        hline(im, 13, 17, fy, C("steel", 3))
        put(im, 13, fy, C("steel", 5))
        put(im, 17, fy, C("kuro", 1))

    # Diagonal X-brace struts between front trestle legs (y=32..42, x=7..23)
    for step in range(11):
        y = 32 + step
        xa = 7 + round(step * 15 / 10)
        xb = 23 - round(step * 15 / 10)
        put(im, xa, y, C("wood", 4) if step < 6 else C("wood", 3))
        put(im, xa, y + 1, C("darkwood", 1))
        put(im, xb, y, C("wood", 3) if step < 5 else C("wood", 2))
        put(im, xb, y + 1, C("darkwood", 1))
    fill_rect(im, 14, 36, 16, 38, C("steel", 2))
    put(im, 14, 36, C("steel", 5))
    put(im, 16, 38, C("kuro", 1))

    # Red/orange gate-valve handwheel on riser pipe (x=11..13, y=37..39)
    put(im, 12, 37, C("red", 4))
    put(im, 11, 38, C("red", 4))
    put(im, 12, 38, C("rooftile", 5))
    put(im, 13, 38, C("red", 2))
    put(im, 12, 39, C("red", 2))

    # Front trestle timber legs
    for y in range(31, 44):
        lx = 6 if y < 38 else 5
        rx = 22 if y < 38 else 23
        put(im, lx, y, C("wood", 5) if y > 32 else C("wood", 2))
        put(im, lx + 1, y, C("wood", 4) if y % 3 != 0 else C("wood", 3))
        put(im, lx + 2, y, C("darkwood", 1))
        put(im, rx, y, C("wood", 4) if y > 32 else C("wood", 2))
        put(im, rx + 1, y, C("wood", 2))
        put(im, rx + 2, y, C("darkwood", 0))

    for gy in (31, 32, 37):
        put(im, 6, gy, C("steel", 4))
        put(im, 7, gy, C("steel", 2))
        put(im, 22, gy, C("steel", 3))
        put(im, 23, gy, C("steel", 1))

    # Front concrete pier footings (y=43..45)
    for fx0 in (4, 22):
        fill_rect(im, fx0, 43, fx0 + 4, 45, C("concrete", 3))
        hline(im, fx0, fx0 + 4, 43, C("concrete", 5) if fx0 == 4 else C("concrete", 4))
        hline(im, fx0, fx0 + 4, 45, C("concrete", 1))
        put(im, fx0 + 4, 44, C("concrete", 1))

    # Heavy horizontal timber platform deck collar (x=4..26, y=29..30)
    for x in range(4, 27):
        lit = x < 11
        mid = 11 <= x <= 19
        put(im, x, 29, C("wood", 5) if lit else (C("darkwood", 2) if mid else C("wood", 3)))
        put(im, x, 30, C("wood", 3) if lit else (C("darkwood", 0) if mid else C("darkwood", 1)))
    put(im, 4, 29, C("steel", 4))
    put(im, 4, 30, C("steel", 2))
    put(im, 26, 29, C("steel", 2))
    put(im, 26, 30, C("kuro", 1))

    # --- 3. Cylindrical galvanized cistern body (x=5..25, y=8..28) ---
    def cyl_curve(x: int) -> int:
        nx = max(-1.0, min(1.0, (x - 15.0) / 10.0))
        return round(2.3 * math.sqrt(max(0.0, 1.0 - nx * nx)))

    cyl_tones: list[tuple[str, int]] = [
        ("steel", 1),      # 5
        ("kawara", 4),     # 6
        ("steel", 5),      # 7
        ("coolwhite", 4),  # 8
        ("coolwhite", 5),  # 9
        ("steel", 6),      # 10
        ("coolwhite", 4),  # 11
        ("steel", 5),      # 12
        ("kawara", 5),     # 13
        ("kawara", 5),     # 14
        ("steel", 4),      # 15
        ("kawara", 4),     # 16
        ("steel", 3),      # 17
        ("kawara", 3),     # 18
        ("kawara", 2),     # 19
        ("kawara", 2),     # 20
        ("steel", 2),      # 21
        ("kawara", 2),     # 22
        ("cha", 2),        # 23
        ("steel", 2),      # 24
        ("kuro", 1),       # 25
    ]

    for x in range(5, 26):
        c_off = cyl_curve(x)
        y_top = 8 + c_off
        y_bot = 26 + c_off
        r_name, r_idx = cyl_tones[x - 5]
        for y in range(y_top, y_bot + 1):
            col = C(r_name, r_idx)
            if 7 <= x <= 23:
                if (x * 3 + y * 5) % 11 == 0 and r_idx > 1:
                    col = C(r_name, r_idx - 1)
                elif (x * 5 + y * 2) % 13 == 0:
                    col = C(r_name, r_idx + 1)
            if (y < 17 and x == 12) or (17 <= y < 23 and x == 17) or (y >= 23 and x == 11):
                col = C("steel", max(1, min(5, r_idx - 1)))
            if y == y_top:
                col = C("steel", 2) if x < 15 else C("kuro", 1)
            elif y == y_bot:
                col = C("kuro", 1) if x >= 11 else C("steel", 2)
            put(im, x, y, col)

    for x in range(6, 25):
        yb = 26 + cyl_curve(x) + 1
        if yb <= 30:
            put(im, x, yb, C("kuro", 0))

    # --- 3 curved riveted horizontal steel hoop bands ---
    for base_y in (12, 17, 22):
        for x in range(5, 26):
            yb = base_y + cyl_curve(x)
            if x in (5, 25):
                put(im, x, yb, C("kuro", 1))
                continue
            if x <= 11:
                strap = C("steel", 5) if x in (8, 9) else C("cha", 4)
            elif x <= 17:
                strap = C("cha", 3) if (x + base_y) % 2 == 0 else C("steel", 3)
            else:
                strap = C("cha", 1) if x >= 21 else C("steel", 2)
            put(im, x, yb, strap)
            put(im, x, yb + 1, C("cha", 1) if x < 14 else C("kuro", 1))

            if x in (7, 10, 13, 16, 19, 22):
                riv = C("coolwhite", 5) if x <= 10 else (C("steel", 5) if x <= 16 else C("cha", 4))
                put(im, x, yb, riv)
            if x == 15:
                put(im, x, yb, C("steel", 5))
                put(im, x, yb + 1, C("cha", 2))

    # Vertical water-level gauge board on front-left (x=8..9, y=13..24)
    for y in range(13, 25):
        put(im, 8, y, C("wood", 2))
        put(im, 9, y, C("glass", 4) if y < 18 else C("glass", 2))
    put(im, 8, 18, C("red", 4))
    put(im, 9, 18, C("rooftile", 5))

    # Weeping rust streaks dripping from rivets & seams
    for sx, sy0, length in ((13, 15, 4), (19, 14, 5), (16, 20, 5), (10, 24, 3), (21, 19, 6)):
        for dy in range(length):
            ry = sy0 + dy
            if ry <= 25 + cyl_curve(sx):
                tone = C("rooftile", 4) if dy == 0 else (C("rooftile", 3) if dy == 1 else C("cha", 2))
                put(im, sx, ry, tone)
    for rx, ry, col in (
        (18, 21, C("rooftile", 3)), (19, 21, C("cha", 2)), (20, 22, C("rooftile", 3)),
        (18, 22, C("rooftile", 4)), (19, 22, C("cha", 1)), (19, 23, C("rooftile", 3)),
    ):
        put(im, rx, ry, col)

    # --- 4. Domed 3/4 elliptical galvanized roof, inspection hatch & vent pipe ---
    for y in range(4, 12):
        for x in range(5, 26):
            nx = (x - 15.0) / 10.3
            ny = (y - 7.8) / 3.5
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d >= 0.80 and y >= 8:
                    col = C("coolwhite", 5) if x < 14 else (C("steel", 5) if x < 20 else C("steel", 3))
                elif d >= 0.82 and y < 8:
                    col = C("steel", 2) if x >= 15 else C("steel", 4)
                else:
                    light = -0.65 * nx - 0.55 * ny
                    if light > 0.35:
                        col = C("coolwhite", 5) if (x + y) % 3 != 0 else C("steel", 6)
                    elif light > 0.05:
                        col = C("steel", 5) if x < 15 else C("kawara", 5)
                    elif light > -0.28:
                        col = C("steel", 4)
                    else:
                        col = C("kawara", 3) if x < 22 else C("kawara", 2)
                    if (x == 15 and y <= 9) or (y == 7 and 7 <= x <= 23):
                        col = C("steel", 3) if x >= 15 else C("steel", 5)
                put(im, x, y, col)

    # Raised top inspection hatch / manhole (x=10..15, y=2..5)
    fill_rect(im, 10, 3, 15, 5, C("steel", 4))
    hline(im, 11, 14, 2, C("coolwhite", 5))
    hline(im, 10, 15, 3, C("steel", 6))
    put(im, 10, 4, C("steel", 5))
    put(im, 15, 4, C("steel", 2))
    hline(im, 10, 15, 5, C("cha", 2))
    put(im, 11, 5, C("rooftile", 4))

    # Curved breather gooseneck vent pipe (x=19..22, y=2..6)
    vline(im, 19, 2, 6, C("steel", 5))
    vline(im, 20, 2, 6, C("steel", 2))
    put(im, 20, 2, C("coolwhite", 4))
    put(im, 21, 2, C("steel", 4))
    put(im, 22, 3, C("steel", 2))
    put(im, 22, 4, C("kuro", 1))

    # --- 5. Side iron access ladder (x=25..28, y=7..44) ---
    put(im, 24, 7, C("steel", 5))
    put(im, 25, 7, C("steel", 5))
    put(im, 26, 7, C("steel", 4))
    put(im, 27, 8, C("steel", 3))
    for by in (12, 22, 33):
        hline(im, 24, 26, by, C("cha", 2))
    for y in range(8, 45):
        put(im, 26, y, C("steel", 4) if y % 4 != 0 else C("cha", 3))
        put(im, 28, y, C("steel", 2) if y < 34 else C("kuro", 1))
    for ry in range(10, 44, 3):
        put(im, 27, ry, C("steel", 5) if ry < 28 else C("steel", 4))
        put(im, 27, ry + 1, C("kuro", 1))

    return im


# ---------------------------------------------------------------------------
# 3. scrap-leanto (48x32, 3x2)
# ---------------------------------------------------------------------------
def build_scrap_leanto(C: ColorFn) -> Image.Image:
    im = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # --- 1. Grounded opaque cast shadow & trampled dirt base (y=24..30, x=4..46) ---
    for y in range(24, 31):
        x_left = 4 + max(0, y - 28)
        x_right = 43 + min(3, max(0, y - 24))
        for x in range(x_left, x_right + 1):
            if y == 30 or x >= 44:
                col = C("soil", 0) if (x + y) % 2 == 0 else C("asphalt", 1)
            elif y >= 28 or x <= 5 or x >= 42:
                col = C("asphalt", 0) if (x + y) % 3 != 0 else C("soil", 1)
            else:
                col = C("kuro", 0) if y <= 26 else C("darkwood", 0)
            put(im, x, y, col)
    for px, py in ((4, 29), (5, 30), (45, 29)):
        put(im, px, py, C("soil", 1))

    # --- 2. Shaded rear windbreak plank/tin wall & rear posts (x=8..38, y=13..24) ---
    for y in range(13, 25):
        for x in range(8, 39):
            if x in (8, 9, 37, 38):
                put(im, x, y, C("darkwood", 2) if x in (8, 37) else C("darkwood", 0))
            elif y in (17, 21) and 11 <= x <= 35 and x % 5 != 0:
                put(im, x, y, C("wood", 3) if x < 24 else C("soil", 1))
            else:
                if x < 25:
                    col = C("darkwood", 2) if (y // 2) % 2 == 0 else C("darkwood", 1)
                else:
                    col = C("kuro", 1) if (x % 2 == 0) else C("kuro", 2)
                if y <= 14:
                    col = C("kuro", 0)
                put(im, x, y, col)

    # --- 3. Shaded interior crates, fuel can, oil drum & workbench (y=16..27) ---
    # Back-right dented blue-steel oil drum (x=33..37, y=19..27)
    for y in range(19, 28):
        for x in range(33, 38):
            if y == 19:
                put(im, x, y, C("tile", 4) if x < 36 else C("tile", 2))
            elif y in (22, 25):
                put(im, x, y, C("cha", 3) if x < 35 else C("cha", 1))
            else:
                tone = 3 if x == 33 else (4 if x == 34 else (2 if x == 35 else 1))
                put(im, x, y, C("tile", tone))

    # Left wooden supply crate (x=8..15, y=19..27)
    fill_rect(im, 8, 19, 15, 20, C("wood", 4))
    hline(im, 8, 15, 19, C("cedar", 4))
    for y in range(21, 28):
        for x in range(8, 16):
            if x in (8, 15) or y in (21, 27):
                put(im, x, y, C("wood", 3) if (x == 8 or y == 21) else C("darkwood", 1))
            elif x - 8 == y - 21:
                put(im, x, y, C("cedar", 4))
            else:
                put(im, x, y, C("wood", 2) if y % 2 == 0 else C("darkwood", 2))
    put(im, 11, 23, C("straw", 5))
    put(im, 12, 23, C("straw", 4))

    # Small red-oxide fuel jerrycan tucked beside crate (x=15..18, y=22..27)
    fill_rect(im, 15, 23, 18, 27, C("brick", 3))
    hline(im, 15, 17, 22, C("brick", 5))
    put(im, 18, 22, C("yellow", 4))
    vline(im, 15, 23, 27, C("brick", 4))
    put(im, 16, 25, C("aka", 5))
    vline(im, 18, 23, 27, C("brick", 1))

    # Center makeshift wasteland workbench (x=19..33, y=20..27)
    hline(im, 19, 33, 20, C("wood", 3))
    hline(im, 19, 33, 21, C("cedar", 4))
    put(im, 28, 21, C("cedar", 5))
    put(im, 29, 21, C("orange", 3))
    put(im, 30, 21, C("cedar", 5))
    hline(im, 19, 33, 22, C("darkwood", 1))
    for lx in (20, 32):
        vline(im, lx, 22, 27, C("wood", 3))
        vline(im, lx + 1, 22, 27, C("darkwood", 1))
    hline(im, 21, 31, 25, C("wood", 2))
    fill_rect(im, 23, 23, 26, 24, C("straw", 2))
    put(im, 24, 23, C("straw", 4))
    put(im, 28, 24, C("steel", 3))
    put(im, 29, 24, C("steel", 4))

    # Props atop workbench: toolbox, steel wrench, glowing amber lantern
    fill_rect(im, 20, 18, 23, 19, C("brick", 4))
    hline(im, 20, 22, 18, C("aka", 5))
    put(im, 21, 18, C("steel", 5))
    put(im, 25, 19, C("steel", 6))
    put(im, 26, 19, C("steel", 4))
    put(im, 30, 16, C("steel", 3))
    put(im, 29, 17, C("orange", 3))
    put(im, 30, 17, C("yellow", 5))
    put(im, 31, 17, C("orange", 2))
    put(im, 29, 18, C("orange", 4))
    put(im, 30, 18, C("yellow", 5))
    put(im, 31, 18, C("orange", 3))
    hline(im, 29, 31, 19, C("cha", 2))

    # --- 4. Sturdy front weathered timber & salvaged pipe support posts ---
    for i in range(4):
        put(im, 7 + i, 16 - i, C("wood", 4))
        put(im, 7 + i, 17 - i, C("darkwood", 2))

    for y in range(12, 29):
        put(im, 5, y, C("cedar", 5) if y < 22 else C("cedar", 4))
        put(im, 6, y, C("wood", 4) if y % 4 != 0 else C("wood", 3))
        put(im, 7, y, C("darkwood", 1))
    hline(im, 5, 7, 13, C("straw", 4))
    hline(im, 5, 7, 14, C("straw", 2))
    put(im, 5, 13, C("straw", 5))

    for y in range(12, 29):
        put(im, 39, y, C("steel", 5) if y % 5 != 0 else C("cha", 3))
        put(im, 40, y, C("steel", 3) if y % 3 != 0 else C("cha", 2))
        put(im, 41, y, C("kuro", 1))
    hline(im, 39, 41, 19, C("steel", 4))
    hline(im, 39, 41, 20, C("cha", 2))

    for step in range(12):
        rx = 42 + (step * 3) // 11
        ry = 14 + step
        put(im, rx, ry, C("straw", 4) if step % 2 == 0 else C("straw", 2))
    vline(im, 45, 24, 27, C("wood", 4))
    vline(im, 46, 25, 27, C("darkwood", 1))
    put(im, 45, 24, C("cedar", 5))

    # --- 5. Slanted multi-sheet corrugated tin & patched tarp roof (x=3..44, y=2..14) ---
    for rx in (6, 14, 22, 30, 38):
        put(im, rx, 2, C("cedar", 4))
        put(im, rx + 1, 2, C("wood", 2))

    for x in range(6, 41):
        put(im, x, 13, C("kuro", 0))
        if 8 <= x <= 38:
            put(im, x, 14, C("kuro", 0) if x % 2 == 0 else C("darkwood", 0))

    # Sheet A (left: x=3..17, y=3..13) — Galvanized corrugated zinc sheet with rust spots
    for x in range(3, 18):
        rib = (x - 3) % 3
        y_end = 13 if rib != 2 else 12
        for y in range(3, y_end + 1):
            if y == 3:
                col = C("steel", 6) if rib != 2 else C("steel", 4)
            elif y == y_end:
                col = C("steel", 5) if rib == 0 else (C("cha", 3) if rib == 1 else C("steel", 2))
            else:
                if rib == 0:
                    col = C("steel", 6) if y < 8 else C("steel", 5)
                elif rib == 1:
                    col = C("steel", 4) if y < 9 else C("steel", 3)
                else:
                    col = C("steel", 2)
            put(im, x, y, col)
    vline(im, 3, 4, 12, C("steel", 2))
    for rx, ry, rc in (
        (6, 5, C("cha", 2)), (11, 5, C("rooftile", 4)), (12, 6, C("cha", 3)),
        (8, 10, C("rooftile", 3)), (9, 11, C("orange", 2)), (10, 11, C("cha", 2)),
        (14, 9, C("rooftile", 4)), (15, 10, C("cha", 2)), (15, 11, C("brick", 2)),
    ):
        put(im, rx, ry, rc)

    vline(im, 16, 3, 12, C("kuro", 1))

    # Sheet B (center: x=17..30, y=2..13) — Overlapping red-oxide corrugated sheet + riveted patch
    for x in range(17, 31):
        rib = (x - 17) % 3
        y_end = 13 if rib == 1 else 12
        for y in range(2, y_end + 1):
            if y == 2:
                col = C("aka", 6) if rib != 2 else C("brick", 3)
            elif y == y_end:
                col = C("rooftile", 4) if rib != 2 else C("brick", 1)
            else:
                if rib == 0:
                    col = C("aka", 5) if y < 8 else C("brick", 4)
                elif rib == 1:
                    col = C("brick", 4) if y < 8 else C("brick", 3)
                else:
                    col = C("brick", 1) if y > 7 else C("brick", 2)
                if y in (6, 7) and 18 <= x <= 29 and (x, y) not in ((21, 7), (26, 6)):
                    col = C("yellow", 4) if rib == 0 else (C("yellow", 3) if rib == 1 else C("orange", 2))
            put(im, x, y, col)
    for y in range(4, 9):
        for x in range(22, 28):
            if x in (22, 27) or y in (4, 8):
                put(im, x, y, C("steel", 2) if (x + y) % 2 == 1 else C("steel", 5))
            else:
                put(im, x, y, C("tile", 4) if x + y < 30 else C("tile", 3))

    # Sheet C (right: x=30..44, y=3..15) — Lashed olive/khaki canvas tarp + stitched blue-slate patch
    vline(im, 30, 3, 12, C("cha", 1))
    for x in range(31, 45):
        sag = 1 if x in (34, 35, 36, 41, 42) else (2 if x in (43, 44) else 0)
        y_top = 3 + (1 if x >= 42 else 0)
        y_bot = 12 + sag
        for y in range(y_top, y_bot + 1):
            fold = ((x - 31) + (y - 3) // 2) % 4
            if y == y_top:
                col = C("straw", 5) if x < 39 else C("straw", 4)
            elif y == y_bot:
                col = C("straw", 1)
            else:
                if fold == 0:
                    col = C("straw", 4) if y < 9 else C("straw", 3)
                elif fold == 1:
                    col = C("moss", 3) if y < 8 else C("moss", 2)
                elif fold == 2:
                    col = C("straw", 3) if y < 9 else C("straw", 2)
                else:
                    col = C("moss", 2)
            put(im, x, y, col)

    for y in range(5, 10):
        for x in range(34, 40):
            if x in (34, 39) or y in (5, 9):
                put(im, x, y, C("straw", 5) if (x + y) % 2 == 0 else C("tile", 1))
            else:
                put(im, x, y, C("tile", 4) if (x + y) < 43 else C("tile", 2))

    for gx, gy in ((32, 12), (38, 12), (43, 13)):
        put(im, gx, gy, C("yellow", 5))
    for lx, ly in ((41, 12), (42, 13), (40, 13), (41, 14), (42, 14), (43, 14)):
        put(im, lx, ly, C("straw", 5) if (lx + ly) % 2 == 0 else C("cedar", 4))

    return im


# ---------------------------------------------------------------------------
# 4. tire-stack (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_tire_stack(C: ColorFn) -> Image.Image:
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # --- 1. Dusty ochre badlands ground shadow (y=21..30, x=2..30) ---
    for y in range(21, 31):
        for x in range(2, 31):
            d1 = ((x - 12.0) / 10.5) ** 2 + ((y - 26.2) / 3.8) ** 2
            d2 = ((x - 22.5) / 7.8) ** 2 + ((y - 26.8) / 3.2) ** 2
            d = min(d1, d2)
            if d <= 1.05:
                if d <= 0.48:
                    col = C("kuro", 0) if y <= 27 else C("darkwood", 0)
                elif d <= 0.76:
                    col = C("soil", 0) if (x + y) % 2 == 0 else C("cha", 1)
                else:
                    col = C("earth", 1) if (x + y) % 3 != 0 else C("soil", 2)
                put(im, x, y, col)
    for px, py, pc in (
        (3, 28, C("earth", 2)), (4, 28, C("earth", 3)), (9, 30, C("soil", 2)),
        (10, 30, C("earth", 1)), (26, 29, C("earth", 2)), (27, 29, C("earth", 3)),
        (28, 28, C("straw", 1)), (16, 29, C("earth", 2)),
    ):
        put(im, px, py, pc)

    def draw_flat_tire(
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        thick: float,
        *,
        dusty_bottom: bool = False,
        tilt: float = 0.0,
        chalk_mark: bool = False,
    ) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(31, int(math.ceil(cx + rx + 1)))
        hole_rx = rx * 0.47
        hole_ry = ry * 0.45

        for x in range(x_min, x_max + 1):
            dx = x - cx
            nx = dx / rx
            if abs(nx) > 1.0:
                continue
            y_tilt = tilt * dx
            half_y = ry * math.sqrt(max(0.0, 1.0 - nx * nx))
            top_edge = cy + y_tilt - half_y
            front_lip = cy + y_tilt + half_y
            lug_phase = (x + int(round(cy))) % 3
            notch = 0.35 if (lug_phase == 1 and abs(nx) < 0.82) else 0.0
            bot_edge = front_lip + thick - notch

            yi0 = max(0, int(math.ceil(top_edge - 0.35)))
            yi1 = min(31, int(math.floor(bot_edge + 0.35)))

            for y in range(yi0, yi1 + 1):
                dy_top = (y - (cy + y_tilt)) / ry
                d_top = nx * nx + dy_top * dy_top

                if y <= front_lip + 0.35 and d_top <= 1.08:
                    hd = (dx / hole_rx) ** 2 + ((y - (cy + y_tilt + 0.25)) / hole_ry) ** 2
                    if hd < 0.88:
                        if dx > 0.6 and (y - (cy + y_tilt)) > 0.2:
                            col = C("kuro", 2) if hd > 0.55 else C("kuro", 1)
                        elif hd < 0.45:
                            col = C("darkwood", 0)
                        else:
                            col = C("kuro", 0) if (x + y) % 2 == 0 else C("ink", 0)
                    elif hd < 1.18:
                        col = C("kuro", 1) if (dx < 0 and dy_top < 0) else C("kuro", 4)
                    elif d_top >= 0.82:
                        if nx < 0.25 and dy_top < 0.15:
                            col = C("kuro", 2)
                        elif dy_top > 0.55:
                            col = C("kuro", 6) if nx < -0.1 else (C("kuro", 5) if nx < 0.45 else C("kuro", 3))
                        else:
                            col = C("kuro", 1)
                    else:
                        light = -0.60 * nx - 0.50 * dy_top
                        if light > 0.28:
                            col = C("kuro", 6) if light > 0.48 else C("asphalt", 5)
                        elif light > -0.05:
                            col = C("kuro", 4) if (x + y) % 2 == 0 else C("asphalt", 4)
                        elif light > -0.35:
                            col = C("kuro", 3)
                        else:
                            col = C("kuro", 2)
                else:
                    v_pos = (y - front_lip) / max(1.0, thick)
                    sipe = ((x + (y // 2)) % 3 == 1) and (0.15 <= v_pos <= 0.88)
                    if y >= yi1:
                        if dusty_bottom and abs(nx) < 0.75 and lug_phase != 1:
                            col = C("soil", 1) if nx > 0.1 else C("earth", 0)
                        else:
                            col = C("kuro", 0)
                    elif abs(nx) > 0.88:
                        col = C("kuro", 2) if nx < 0 else C("kuro", 0)
                    elif sipe:
                        if dusty_bottom and v_pos > 0.52:
                            col = C("soil", 2) if nx < 0.15 else C("soil", 1)
                        else:
                            col = C("kuro", 1) if nx < -0.15 else C("kuro", 0)
                    else:
                        if nx < -0.45:
                            col = C("kuro", 3)
                        elif nx < 0.05:
                            col = C("kuro", 5) if v_pos < 0.35 else C("asphalt", 4)
                        elif nx < 0.45:
                            col = C("kuro", 3) if v_pos < 0.5 else C("asphalt", 2)
                        else:
                            col = C("kuro", 2) if v_pos < 0.35 else C("kuro", 1)
                        if dusty_bottom and v_pos > 0.68 and (x + y) % 2 == 0:
                            col = C("earth", 1) if nx < 0.1 else C("soil", 1)
                put(im, x, y, col)

        if chalk_mark:
            put(im, int(round(cx - 3)), int(round(cy + ry + 1)), C("coolwhite", 2))
            put(im, int(round(cx - 2)), int(round(cy + ry + 1)), C("kuro", 6))

    draw_flat_tire(19.0, 17.5, 7.2, 3.8, 4.3, dusty_bottom=True)
    draw_flat_tire(10.2, 19.8, 7.8, 4.2, 4.8, dusty_bottom=True)
    for sx in range(5, 19):
        put(im, sx, 19 if sx < 15 else 18, C("kuro", 0))

    draw_flat_tire(12.6, 13.8, 7.5, 4.0, 4.4, dusty_bottom=False, tilt=0.05)
    for sx in range(5, 18):
        put(im, sx, 13, C("kuro", 0))

    draw_flat_tire(10.8, 7.8, 7.3, 3.9, 4.3, dusty_bottom=False, tilt=-0.06, chalk_mark=True)

    # --- Leaning tire with exposed rusty stamped-steel 5-lug wheel rim ---
    for sy in range(12, 26):
        put(im, 16 + (1 if sy > 20 else 0), sy, C("kuro", 0))
        if sy >= 15:
            put(im, 17, sy, C("darkwood", 0))

    lcx, lcy = 23.2, 19.6
    ca, sa = math.cos(0.32), math.sin(0.32)

    for y in range(10, 29):
        for x in range(16, 30):
            dx, dy = x - lcx, y - lcy
            u = (dx * ca + dy * sa) / 5.4
            v = (-dx * sa + dy * ca) / 8.0
            d_front = u * u + v * v

            dx_b, dy_b = (x + 2.1) - lcx, (y + 0.7) - lcy
            ub = (dx_b * ca + dy_b * sa) / 5.5
            vb = (-dx_b * sa + dy_b * ca) / 8.1
            d_back = ub * ub + vb * vb

            if d_front <= 1.0:
                d_rim = (u / 0.60) ** 2 + (v / 0.60) ** 2
                if d_rim <= 1.0:
                    d_hub = (u / 0.19) ** 2 + (v / 0.19) ** 2
                    if d_hub <= 1.0:
                        col = C("kuro", 0)
                    elif d_rim >= 0.72 and (u < -0.15 or v < -0.18):
                        col = C("cha", 1) if (x + y) % 2 == 0 else C("steel", 1)
                    else:
                        rust_hash = (x * 7 + y * 11) % 7
                        if rust_hash in (0, 3):
                            col = C("rooftile", 4) if (u + v) > 0 else C("brick", 3)
                        elif rust_hash == 1:
                            col = C("cha", 3) if (u + v) > -0.1 else C("cha", 2)
                        elif rust_hash == 5:
                            col = C("orange", 3) if v > 0 else C("rooftile", 3)
                        else:
                            col = C("steel", 5) if (u + v) > 0.15 else (C("ibushi", 4) if v > -0.2 else C("steel", 3))
                elif d_rim <= 1.24:
                    col = C("steel", 6) if (u < 0.1 and v < 0.1) else C("cha", 3)
                elif d_front >= 0.80:
                    col = C("kuro", 4) if (u < 0 and v < 0.1) else C("kuro", 1)
                else:
                    if y >= 26:
                        col = C("soil", 2) if (x + y) % 2 == 0 else C("kuro", 2)
                    elif u + v < -0.25:
                        col = C("kuro", 5) if (x + y) % 2 == 0 else C("asphalt", 4)
                    elif u + v < 0.35:
                        col = C("kuro", 3)
                    else:
                        col = C("kuro", 1) if y > 23 else C("kuro", 2)
                put(im, x, y, col)
            elif d_back <= 1.0 and (dx < 1.5 and dy < 5.5):
                lug = (x + y) % 3
                if d_back >= 0.82:
                    col = C("kuro", 2) if y < 18 else C("kuro", 1)
                elif lug == 0:
                    col = C("kuro", 1)
                else:
                    col = C("kuro", 6) if y < 15 else (C("asphalt", 4) if y < 21 else C("kuro", 3))
                put(im, x, y, col)

    put(im, 23, 20, C("kuro", 0))
    for lx, ly, lcol in (
        (22, 18, C("cream", 4)),
        (24, 18, C("steel", 6)),
        (25, 20, C("rooftile", 5)),
        (24, 22, C("steel", 5)),
        (22, 21, C("cha", 4)),
    ):
        put(im, lx, ly, lcol)
    for vx, vy in ((21, 17), (25, 17), (25, 23), (22, 23)):
        put(im, vx, vy, C("kuro", 0))

    return im


# ---------------------------------------------------------------------------
# 4x QA Contact Sheet Builder
# ---------------------------------------------------------------------------
def build_qa_sheet_4x(
    items: list[tuple[str, Path, int, str]], out_path: Path, C: ColorFn
) -> None:
    scale = 4
    cols = 2
    rows = 2
    cell_w, cell_h = 300, 240
    canvas = Image.new("RGBA", (cols * cell_w, rows * cell_h), C("kuro", 1))
    draw = ImageDraw.Draw(canvas)

    for idx, (slug, png_path, n_colors, status) in enumerate(items):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        draw.rectangle(
            [x0 + 8, y0 + 26, x0 + cell_w - 8, y0 + cell_h - 8],
            fill=C("asphalt", 2),
            outline=C("steel", 3),
        )
        st_x0, st_y0, st_x1, st_y1 = x0 + 10, y0 + 28, x0 + cell_w - 10, y0 + cell_h - 10
        step = 16
        for cy in range(st_y0, st_y1, step):
            for cx in range(st_x0, st_x1, step):
                if ((cx - st_x0) // step + (cy - st_y0) // step) % 2 == 1:
                    draw.rectangle(
                        [cx, cy, min(st_x1 - 1, cx + step - 1), min(st_y1 - 1, cy + step - 1)],
                        fill=C("asphalt", 1),
                    )

        sp = Image.open(png_path).convert("RGBA")
        w, h = sp.size
        header = f"{idx + 1}. {slug} ({w}x{h}) | {n_colors}c | {status}"
        draw.text((x0 + 10, y0 + 7), header, fill=C("white", 6))

        up = sp.resize((w * scale, h * scale), Image.NEAREST)
        px = x0 + (cell_w - up.width) // 2
        py = y0 + 26 + ((cell_h - 34) - up.height) // 2
        canvas.alpha_composite(up, (px, py))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)


def main() -> int:
    C = make_color_lookup(PALETTE_PATH)
    allowed = load_palette(PALETTE_PATH)

    builders: list[tuple[str, Callable[[ColorFn], Image.Image]]] = [
        ("rusted-container", build_rusted_container),
        ("rusty-water-tank", build_rusty_water_tank),
        ("scrap-leanto", build_scrap_leanto),
        ("tire-stack", build_tire_stack),
    ]

    qa_entries: list[tuple[str, Path, int, str]] = []
    all_ok = True

    for slug, fn in builders:
        out_png = PACK_F_DIR / slug / f"{slug}.png"
        out_png.parent.mkdir(parents=True, exist_ok=True)
        img = fn(C)
        img.save(out_png)

        rep = verify_sprite(out_png, allowed, forbid_pure_black=True)
        color_range_ok = 25 <= rep.unique_colors <= 50
        passed = rep.ok and color_range_ok
        status = "PASS" if passed else "FAIL"
        if not passed:
            all_ok = False

        print(
            f"[{status}] {slug}: size={rep.width}x{rep.height} "
            f"opaque={rep.opaque_pixels} colors={rep.unique_colors} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"black={rep.pure_black_pixels} sha256={rep.pixel_sha256[:12]}"
        )
        if rep.errors:
            for err in rep.errors:
                print(f"   error: {err}", file=sys.stderr)
        if not color_range_ok:
            print(
                f"   error: unique_colors={rep.unique_colors} outside target 25..50",
                file=sys.stderr,
            )

        qa_entries.append((slug, out_png, rep.unique_colors, status))

    build_qa_sheet_4x(qa_entries, QA_SHEET_PATH, C)
    print(f"[SHEET] {QA_SHEET_PATH}")

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
