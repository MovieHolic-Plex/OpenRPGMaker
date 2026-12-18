#!/usr/bin/env python3
"""
Blank-slate 1-Pass Pixel-Art Generator for Japanese Rural Objects J02 Batch j02_b03:
시골 버스정류장 (バス停) Full Variation 10 Sprites.

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in ramp {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


P = load_palette()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, c)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(path, "PNG")


def draw_ground_shadow(cv: Canvas, x0: int, y0: int, x1: int, y1: int, dark=None, soft=None) -> None:
    """Opaque top-left-lit grounded drop shadow shifted bottom-right."""
    dark = dark or P["asphalt"][0]
    soft = soft or P["asphalt"][1]
    cv.rect(x0 + 1, y0, x1 - 1, y1, soft)
    cv.hline(x0, x1, y0 + (y1 - y0) // 2, soft)
    cv.rect(x0 + 2, y0 + 1, x1 - 2, y1 - 1, dark)


# ==============================================================================
# 1. jp-j02-busstop-rust-pole (1x3 = 16x48 px, Form-Class C)
# ==============================================================================
def gen_rust_pole() -> Canvas:
    cv = Canvas(16, 48)
    st = P["stone"]
    ms = P["moss"]
    fl = P["foliage"]
    rt = P["rooftile"]
    br = P["brick"]
    sl = P["steel"]
    cr = P["cream"]
    wd = P["wood"]
    rd = P["red"]
    tl = P["tile"]
    ink = P["ink"]

    # Grounded bottom-right shadow
    cv.rect(4, 43, 14, 46, P["asphalt"][1])
    cv.rect(5, 44, 13, 45, P["asphalt"][0])
    cv.set(3, 44, P["asphalt"][1])

    # Mossy weathered cylindrical stone anchor drum (x=3..12, y=35..44)
    # 3/4 elliptical top cap (y=35..38, 4px deep ellipse)
    cv.hline(5, 10, 35, st[1])
    cv.hline(4, 11, 36, st[4])
    cv.hline(5, 9, 36, st[5])
    cv.hline(3, 12, 37, st[3])
    cv.hline(4, 9, 37, st[4])
    cv.hline(4, 11, 38, st[2])
    cv.set(3, 36, st[1])
    cv.set(12, 36, st[1])

    # Cylindrical stone body (y=39..44)
    for y in range(39, 44):
        cv.set(3, y, st[0])
        cv.set(4, y, st[4])
        cv.set(5, y, st[3])
        cv.set(6, y, st[3])
        cv.set(7, y, st[2])
        cv.set(8, y, st[2])
        cv.set(9, y, st[2])
        cv.set(10, y, st[1])
        cv.set(11, y, st[1])
        cv.set(12, y, st[0])
    cv.hline(4, 11, 44, st[0])
    cv.hline(5, 9, 43, st[1])
    # Stone cracks & rust drip at socket
    cv.set(7, 37, rt[2])
    cv.set(8, 38, br[2])
    cv.set(8, 39, rt[2])
    cv.set(6, 41, st[1])
    cv.set(7, 42, st[0])

    # Moss clusters creeping on stone anchor
    for mx, my, mc in [
        (4, 37, ms[3]), (5, 37, ms[4]), (4, 38, ms[2]), (5, 39, fl[3]),
        (4, 40, ms[2]), (4, 41, fl[2]), (5, 42, ms[1]), (6, 43, fl[2]),
        (10, 38, ms[2]), (11, 39, ms[1]), (10, 42, ms[2]), (9, 43, ms[1]),
    ]:
        cv.set(mx, my, mc)

    # Weathered rusty-white round steel pole (x=6..9, y=15..37)
    for y in range(15, 38):
        cv.set(6, y, sl[1])
        cv.set(7, y, cr[4])   # chipped off-white highlight
        cv.set(8, y, cr[2])   # aged midtone
        cv.set(9, y, wd[1])   # dark rusty right edge
    # Organic clustered rust patches near collar & base socket (no candy-cane striping)
    for ry, rx, rc in [
        (15, 7, rt[3]), (15, 8, br[2]), (16, 7, rt[4]), (16, 8, rt[2]), (17, 8, rt[3]),
        (30, 8, rt[2]), (31, 7, rt[3]), (31, 8, br[2]),
        (35, 7, rt[3]), (35, 8, rt[2]), (36, 7, br[3]), (36, 8, rt[2]), (37, 7, rt[2]),
    ]:
        cv.set(rx, ry, rc)

    # Tiny weathered timetable glass box (x=4..11, y=20..30)
    # Rusty angled tin visor hood (y=20..21)
    cv.hline(4, 11, 20, wd[0])
    cv.hline(4, 11, 21, rt[3])
    cv.set(5, 21, rt[4])
    cv.set(6, 21, rt[4])
    cv.set(11, 21, br[1])
    # Wooden/metal box frame (y=22..29)
    cv.box_outline(4, 22, 11, 29, wd[1])
    cv.vline(11, 22, 29, wd[0])
    cv.hline(4, 11, 30, ink[0])  # under-box cast shadow on pole
    # Aged yellowed paper schedule + glass glint inside (x=5..10, y=23..28)
    cv.rect(5, 23, 10, 28, cr[4])
    cv.hline(5, 10, 23, rd[2])   # faded red timetable header
    cv.set(6, 25, sl[2])
    cv.set(8, 25, sl[2])
    cv.set(9, 25, rt[3])
    cv.set(6, 27, sl[2])
    cv.set(8, 27, sl[2])
    # Diagonal glass reflection
    cv.set(9, 24, P["glass"][5])
    cv.set(8, 25, P["glass"][5])
    cv.set(7, 26, cr[6])
    # Rust corner stain on glass box
    cv.set(5, 28, rt[3])
    cv.set(10, 28, cr[2])

    # Nostalgic round Daruma-style bus-stop disc (x=2..13, y=2..14)
    # 1px 3/4 side rim thickness on right (x=13) + dark rusty hoop
    disc_rows = [
        (2, 5, 10),
        (3, 4, 11),
        (4, 3, 12),
        (5, 2, 12),
        (6, 2, 12),
        (7, 2, 12),
        (8, 2, 12),
        (9, 2, 12),
        (10, 2, 12),
        (11, 3, 12),
        (12, 4, 11),
        (13, 5, 10),
    ]
    # 3/4 right edge thickness
    for y, x0, x1 in disc_rows:
        cv.set(x1 + 1, y, wd[0])
    cv.hline(6, 9, 14, wd[0])

    for y, x0, x1 in disc_rows:
        for x in range(x0, x1 + 1):
            is_border = (y in (2, 13)) or (x == x0) or (x == x1)
            if is_border:
                col = rt[2] if (x + y) % 3 == 0 else wd[1]
                if y == 2 and x in (6, 7):
                    col = rt[4]  # top-left rim highlight
                cv.set(x, y, col)
            else:
                if y <= 6:
                    # Faded nostalgic red-orange upper semicircle
                    col = rd[3] if x < 8 else rd[2]
                    if (x, y) in ((5, 4), (9, 5)):
                        col = rt[3]  # rust patch
                    cv.set(x, y, col)
                elif y <= 9:
                    # Weathered off-white center station name band
                    col = cr[5] if x < 8 else cr[4]
                    cv.set(x, y, col)
                else:
                    # Faded dusty blue lower semicircle
                    col = tl[3] if x < 8 else tl[2]
                    if (x, y) == (8, 11):
                        col = rt[3]
                    cv.set(x, y, col)

    # Tiny bus / kanji markings on disc + rust drips from center bolts
    cv.hline(6, 8, 4, cr[5])
    cv.hline(6, 9, 5, cr[4])
    cv.set(5, 8, ink[1])
    cv.set(7, 8, ink[1])
    cv.set(9, 8, ink[1])
    cv.set(10, 8, rt[3])  # rust streak
    cv.set(10, 9, rt[4])
    cv.set(6, 11, cr[4])
    cv.set(8, 11, cr[3])
    # Neck clamp collar at y=14..15
    cv.rect(6, 14, 9, 15, rt[2])
    cv.set(7, 14, rt[4])

    return cv


# ==============================================================================
# 2. jp-j02-busstop-new-pole (1x3 = 16x48 px, Form-Class C)
# ==============================================================================
def gen_new_pole() -> Canvas:
    cv = Canvas(16, 48)
    cn = P["concrete"]
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    gr = P["green"]
    tl = P["teal"]
    bl = P["blue"]
    rd = P["red"]
    nv = P["navy"]
    gl = P["glass"]

    # Grounded bottom-right shadow
    cv.rect(5, 44, 14, 46, P["asphalt"][1])
    cv.rect(6, 44, 13, 45, P["asphalt"][0])

    # Crisp modern chamfered precast concrete plinth (x=3..12, y=36..44)
    # 4px deep 3/4 top face (y=36..39)
    cv.hline(4, 11, 36, cn[2])
    cv.rect(4, 37, 11, 38, cn[5])
    cv.hline(4, 8, 37, cn[6])
    cv.hline(3, 12, 39, wh[5])  # crisp front chamfer edge highlight
    cv.set(3, 37, cn[2])
    cv.set(3, 38, cn[2])
    cv.set(12, 37, cn[1])
    cv.set(12, 38, cn[1])
    cv.set(12, 39, cn[3])

    # Plinth vertical front face (y=40..44)
    for y in range(40, 44):
        cv.set(3, y, cn[1])
        cv.set(4, y, cn[4])
        for x in range(5, 10):
            cv.set(x, y, cn[3])
        cv.set(10, y, cn[2])
        cv.set(11, y, cn[2])
        cv.set(12, y, cn[0])
    cv.hline(3, 12, 44, cn[0])

    # Clean bolted steel base flange on concrete top (x=6..9, y=37..38)
    cv.rect(6, 37, 9, 38, sl[4])
    cv.set(6, 38, sl[5])
    cv.set(9, 38, sl[2])

    # Crisp painted white-silver cylindrical steel pole (x=6..9, y=15..37)
    for y in range(15, 37):
        cv.set(6, y, sl[2])
        cv.set(7, y, wh[6])
        cv.set(8, y, cw[4])
        cv.set(9, y, sl[1])

    # Clean silver-framed printed schedule case (x=3..12, y=19..30)
    # Emerald top cap hood (y=19..20)
    cv.hline(3, 12, 19, gr[1])
    cv.hline(3, 12, 20, gr[3])
    cv.hline(4, 9, 20, gr[4])
    # Crisp aluminum frame (y=21..29)
    cv.box_outline(3, 21, 12, 29, sl[4])
    cv.vline(12, 21, 29, sl[1])
    cv.hline(3, 12, 29, sl[1])
    cv.hline(6, 9, 30, sl[0])  # neat shadow on pole
    # Bright printed timetable paper (x=4..11, y=22..28)
    cv.rect(4, 22, 11, 28, wh[6])
    cv.hline(4, 11, 22, gr[3])  # emerald header bar
    # Weekday / Sat(blue) / Sun(red) color-coded columns
    for y in (24, 26, 27):
        cv.set(5, y, sl[2])
        cv.set(6, y, sl[3])
        cv.set(8, y, bl[3])
        cv.set(10, y, rd[3])
    # Clean diagonal glass highlight
    cv.set(10, 23, gl[6])
    cv.set(9, 24, gl[6])
    cv.set(8, 25, gl[5])

    # Clean emerald-and-white round signpost head (x=2..13, y=1..12) + sub-badge (y=13..15)
    disc_rows = [
        (1, 5, 10),
        (2, 4, 11),
        (3, 3, 12),
        (4, 2, 12),
        (5, 2, 12),
        (6, 2, 12),
        (7, 2, 12),
        (8, 2, 12),
        (9, 2, 12),
        (10, 3, 12),
        (11, 4, 11),
        (12, 5, 10),
    ]
    for y, x0, x1 in disc_rows:
        cv.set(x1 + 1, y, sl[1])  # 3/4 metal disc edge

    for y, x0, x1 in disc_rows:
        for x in range(x0, x1 + 1):
            is_border = (y in (1, 12)) or (x == x0) or (x == x1)
            if is_border:
                col = sl[5] if (x + y < 12) else sl[2]
                if x == x0 and y in (4, 5, 6):
                    col = wh[6]
                cv.set(x, y, col)
            else:
                if y <= 5:
                    col = gr[4] if x < 7 else gr[3]
                    if y == 2 and x in (5, 6):
                        col = gr[5]
                    cv.set(x, y, col)
                elif y <= 8:
                    cv.set(x, y, wh[6] if x < 9 else cw[4])
                else:
                    cv.set(x, y, tl[3] if x < 8 else gr[2])

    # Mini white bus icon in top emerald arch
    cv.rect(5, 3, 9, 4, wh[6])
    cv.set(6, 3, gl[3])
    cv.set(8, 3, gl[3])
    # Crisp dark emerald/navy station text pixels in white center band
    for tx in (4, 6, 7, 9, 10):
        cv.set(tx, 7, gr[0])
    cv.set(5, 10, wh[6])
    cv.set(7, 10, wh[6])
    cv.set(9, 10, wh[5])

    # Rectangular route-number collar plate below disc (x=4..11, y=13..15)
    cv.box_outline(4, 13, 11, 15, sl[2])
    cv.hline(5, 10, 14, wh[6])
    cv.set(5, 14, gr[3])
    cv.set(6, 14, gr[3])
    cv.set(8, 14, nv[2])
    cv.set(9, 14, nv[2])

    return cv


# ==============================================================================
# Helper: Wooden / Plastic Bench inside 3x3 Shelters
# ==============================================================================
def draw_wooden_bench(
    cv: Canvas,
    x0: int,
    x1: int,
    y_back: int,
    top_cols: list,
    leg_col: tuple,
    shadow_col: tuple,
) -> None:
    """3/4 wooden bench with 2-slat backrest, 4px flat seat top + 1px front lip, and recessed/front legs."""
    # Backrest posts
    cv.vline(x0 + 1, y_back, y_back + 4, leg_col)
    cv.vline(x1 - 1, y_back, y_back + 4, leg_col)
    # Upper & lower backrest slats
    cv.hline(x0, x1, y_back, top_cols[2])
    cv.hline(x0, x1, y_back + 1, top_cols[1])
    cv.hline(x0, x1, y_back + 3, top_cols[1])
    # 4px deep 3/4 horizontal seat top (y_seat .. y_seat+3) + 1px front edge (y_seat+4)
    ys = y_back + 5
    cv.hline(x0, x1, ys, top_cols[1])
    cv.hline(x0, x1, ys + 1, top_cols[2])
    cv.hline(x0, x1, ys + 2, top_cols[2])
    cv.hline(x0 + 1, x1 - 1, ys + 3, top_cols[3])  # bright front bevel highlight
    cv.set(x0, ys + 3, top_cols[2])
    cv.set(x1, ys + 3, top_cols[1])
    cv.hline(x0, x1, ys + 4, top_cols[0])  # 1px front vertical thickness lip
    # Under-bench cast shadow
    cv.rect(x0 + 1, ys + 5, x1 - 1, ys + 8, shadow_col)
    # Back legs (offset 1px higher & darker) + Front legs (lower & lit)
    for lx in (x0 + 2, x1 - 3):
        cv.vline(lx + 1, ys + 5, ys + 7, top_cols[0])       # back leg
        cv.vline(lx, ys + 5, ys + 8, leg_col)               # front leg left lit
        cv.vline(lx + 1, ys + 7, ys + 8, P["darkwood"][0])  # front leg right edge


# ==============================================================================
# 3. jp-j02-busstop-totoro-hut (3x3 = 48x48 px, Form-Class A)
# ==============================================================================
def gen_totoro_hut() -> Canvas:
    cv = Canvas(48, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    ms = P["moss"]
    fl = P["foliage"]
    st = P["stone"]
    cr = P["cream"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    tl = P["tile"]
    sl = P["steel"]

    # Grounded shadows for shelter (x=3..38, y=42..46) & side pole (x=39..47, y=43..46)
    draw_ground_shadow(cv, 3, 42, 38, 46)
    draw_ground_shadow(cv, 39, 43, 47, 46)

    # Shelter stone/earth foundation threshold (x=3..36, y=38..44)
    cv.rect(4, 38, 35, 43, st[2])
    cv.hline(4, 35, 38, st[1])
    cv.hline(4, 35, 43, st[3])
    cv.hline(3, 36, 44, st[0])
    # Flagstone joints on floor
    for sx in (10, 17, 24, 30):
        cv.vline(sx, 39, 43, st[1])

    # Recessed cozy timber clapboard back wall (x=6..33, y=17..37)
    for y in range(17, 38):
        plank_band = (y - 17) % 3
        for x in range(6, 34):
            # Warm radial glow around bulb at (20, 18)
            dist = abs(x - 20) + abs(y - 20) * 1.3
            if plank_band == 0:
                col = dw[2] if dist > 9 else wd[2]
            elif plank_band == 1:
                if dist < 5:
                    col = cd[4]
                elif dist < 9:
                    col = wd[4]
                elif dist < 14:
                    col = wd[3]
                else:
                    col = dw[3]
            else:
                col = wd[3] if dist < 8 else dw[2]
            cv.set(x, y, col)

    # Side half-wall windows / open timber lattice (x=5..7 and x=32..34, y=20..30)
    for sx in (6, 33):
        cv.rect(sx, 21, sx + 1, 28, P["glass"][2])
        cv.set(sx, 22, P["glass"][4])
        cv.hline(sx, sx + 1, 25, dw[2])

    # Vintage framed timetable board on left inner wall (x=8..14, y=21..28)
    cv.box_outline(8, 21, 14, 28, dw[1])
    cv.rect(9, 22, 13, 27, cr[4])
    cv.hline(9, 13, 22, rd[2])
    cv.set(10, 24, wd[2])
    cv.set(12, 24, wd[2])
    cv.set(10, 26, wd[2])
    cv.set(12, 26, wd[2])

    # Wooden waiting bench inside shelter (x=11..30, y=29..41)
    draw_wooden_bench(
        cv, 11, 30, 29,
        top_cols=[wd[2], cd[3], cd[4], cd[5]],
        leg_col=wd[3],
        shadow_col=dw[1],
    )

    # Front timber corner posts + knee braces + stone footing blocks
    for px in (4, 33):
        # Diagonal knee braces
        if px == 4:
            cv.line(6, 21, 9, 18, wd[3])
            cv.line(6, 22, 10, 18, dw[2])
        else:
            cv.line(33, 21, 30, 18, wd[3])
            cv.line(33, 22, 29, 18, dw[2])
        # Post (3px wide: outline/lit/shade)
        for y in range(17, 43):
            cv.set(px, y, dw[0])
            cv.set(px + 1, y, cd[3] if px == 4 else wd[4])
            cv.set(px + 2, y, wd[2])
            cv.set(px + 3 if px == 4 else px + 2, y, dw[1])
        # Corner footing stone block (y=42..44)
        cv.rect(px, 42, px + 2, 44, st[3])
        cv.set(px, 42, st[4])
        cv.hline(px, px + 2, 44, st[0])

    # Glowing warm naked light bulb hanging from center eave (x=18..22, y=16..20)
    cv.hline(18, 22, 17, sl[3])  # tiny enamel shade
    cv.hline(19, 21, 16, sl[2])
    cv.set(19, 17, sl[5])
    cv.rect(19, 18, 21, 19, yl[4])
    cv.set(20, 18, yl[5])  # bright filament core
    cv.set(20, 19, yl[5])
    cv.set(20, 20, og[4])
    cv.set(18, 18, og[4])
    cv.set(22, 18, og[3])

    # 3/4 Sloped Weathered Timber & Moss Roof (x=2..37, y=3..16 — 14px deep 3/4 roof!)
    # Outer vertical outline (strict parallel vertical sides, zero trapezoid!)
    cv.box_outline(2, 3, 37, 15, dw[0])
    # Ridge timber cap (y=3..4)
    cv.hline(3, 36, 3, dw[1])
    cv.hline(3, 36, 4, cd[4])
    cv.hline(4, 24, 4, cd[5])

    # Sloped cedar planks with vertical battens (y=5..14)
    for y in range(5, 15):
        base = cd[3] if y < 9 else (wd[4] if y < 13 else wd[3])
        for x in range(3, 37):
            col = base
            if x % 5 == 0:
                col = wd[2]      # batten shadow
            elif x % 5 == 1:
                col = cd[4] if y < 11 else wd[5]  # batten lit rib
            elif (x + y * 3) % 11 == 0:
                col = wd[3]      # wood grain variation
            cv.set(x, y, col)
    # Horizontal roof purlin seam across middle of roof
    for x in range(3, 37):
        if x % 5 != 1:
            cv.set(x, 9, wd[2])

    # Front eave highlight edge (y=15) & eave soffit shadow (y=16)
    cv.hline(3, 36, 15, cd[4])
    cv.hline(4, 25, 15, cd[5])
    cv.hline(3, 36, 16, dw[1])
    cv.hline(17, 23, 16, wd[3])  # warmed by bulb underneath

    # Velvety green forest moss clusters growing on roof ridge, left slope, and lower eave
    moss_patches = [
        # Upper-left lush moss patch
        (4, 4, ms[4]), (5, 4, ms[5]), (6, 4, ms[4]), (7, 4, ms[3]),
        (4, 5, ms[3]), (5, 5, ms[4]), (6, 5, fl[4]), (7, 5, ms[3]), (8, 5, ms[2]),
        (3, 6, ms[2]), (4, 6, fl[3]), (5, 6, ms[3]), (6, 6, ms[2]),
        (4, 7, ms[2]), (5, 7, fl[2]),
        # Mid-right moss cluster
        (26, 5, ms[3]), (27, 5, ms[4]), (28, 5, ms[3]),
        (25, 6, ms[2]), (26, 6, fl[4]), (27, 6, ms[4]), (28, 6, fl[3]), (29, 6, ms[2]),
        (26, 7, ms[2]), (27, 7, fl[3]), (28, 7, ms[2]),
        # Lower eave moss tufts
        (9, 13, ms[3]), (10, 13, ms[4]), (11, 13, fl[3]),
        (8, 14, ms[2]), (9, 14, fl[3]), (10, 14, ms[3]), (11, 14, ms[2]), (12, 14, ms[2]),
        (9, 15, ms[4]), (10, 15, ms[4]),
        (30, 12, ms[3]), (31, 12, ms[4]),
        (29, 13, ms[2]), (30, 13, fl[4]), (31, 13, ms[3]), (32, 13, ms[2]),
        (30, 14, ms[3]), (31, 14, fl[3]), (32, 14, ms[2]), (33, 14, ms[1]),
        (31, 15, ms[3]), (32, 15, ms[3]),
    ]
    for mx, my, mc in moss_patches:
        cv.set(mx, my, mc)

    # Companion nostalgic round Bus-Stop Pole on right (x=38..46, y=11..44)
    # Mossy stone drum base (x=39..45, y=39..44)
    cv.hline(40, 44, 39, st[4])
    cv.hline(39, 45, 40, st[3])
    cv.rect(39, 41, 45, 43, st[2])
    cv.vline(39, 40, 43, st[1])
    cv.vline(40, 40, 43, st[4])
    cv.vline(45, 40, 43, st[0])
    cv.hline(39, 45, 44, st[0])
    cv.set(40, 41, ms[3])
    cv.set(41, 42, fl[3])
    cv.set(40, 43, ms[2])

    # Slender painted pole (x=41..43, y=20..39)
    for y in range(20, 40):
        cv.set(41, y, sl[1])
        cv.set(42, y, cr[5])
        cv.set(43, y, wd[1])

    # Small schedule plate on pole (x=40..44, y=25..30)
    cv.box_outline(40, 25, 44, 30, wd[1])
    cv.rect(41, 26, 43, 29, cr[5])
    cv.hline(41, 43, 26, rd[3])
    cv.set(42, 28, sl[2])

    # Round nostalgic red/cream/blue bus-stop disc (x=38..46, y=11..19)
    for y in range(11, 20):
        dx = 1 if y in (11, 19) else (0 if 13 <= y <= 17 else 1)
        if y in (11, 19):
            x0, x1 = 40, 44
        elif y in (12, 18):
            x0, x1 = 39, 45
        else:
            x0, x1 = 38, 46
        for x in range(x0, x1 + 1):
            border = (y in (11, 19)) or x in (x0, x1)
            if border:
                cv.set(x, y, dw[1] if x > 41 else wd[3])
            elif y <= 14:
                cv.set(x, y, rd[3] if x < 43 else rd[2])
            elif y <= 16:
                cv.set(x, y, cr[5])
            else:
                cv.set(x, y, tl[3])
    cv.hline(41, 43, 13, cr[5])
    cv.set(40, 15, dw[1])
    cv.set(42, 15, dw[1])
    cv.set(44, 15, dw[1])

    return cv


# ==============================================================================
# 4. jp-j02-busstop-tin-bench (3x3 = 48x48 px, Form-Class A)
# ==============================================================================
def gen_tin_bench() -> Canvas:
    cv = Canvas(48, 48)
    sl = P["steel"]
    tl = P["tile"]
    cn = P["concrete"]
    rt = P["rooftile"]
    br = P["brick"]
    bl = P["blue"]
    nv = P["navy"]
    wh = P["white"]
    yl = P["yellow"]
    pk = P["pink"]
    cd = P["cedar"]
    wd = P["wood"]
    gl = P["glass"]

    # Grounded shadows
    draw_ground_shadow(cv, 3, 42, 39, 46)
    draw_ground_shadow(cv, 40, 43, 47, 46)

    # Concrete pad base (x=3..38, y=38..44)
    cv.rect(4, 38, 37, 43, cn[3])
    cv.hline(4, 37, 38, cn[2])
    cv.hline(4, 37, 43, cn[4])
    cv.hline(3, 38, 44, cn[0])

    # Recessed corrugated galvanized tin back & side walls (x=5..36, y=16..38)
    for y in range(16, 38):
        for x in range(5, 37):
            rib = x % 3
            if rib == 0:
                col = sl[1]
            elif rib == 1:
                col = tl[2] if y < 32 else sl[2]
            else:
                col = sl[2]
            # Rusty bottom skirt (y=34..37)
            if y >= 35 and (x + y) % 4 in (0, 1):
                col = br[1] if rib == 0 else rt[2]
            cv.set(x, y, col)

    # Dusty translucent corrugated skylight window panel in upper-right back wall (x=21..34, y=19..25)
    cv.box_outline(21, 19, 34, 25, sl[1])
    for y in range(20, 25):
        for x in range(22, 34):
            rib = x % 2
            col = gl[4] if rib == 0 else gl[3]
            if x + y in (44, 45, 50):
                col = gl[5]  # daylight diagonal sheen
            cv.set(x, y, col)

    # Community Flyer / Town Bulletin Board (回覧板・掲示板, x=6..18, y=19..28)
    cv.box_outline(6, 19, 18, 28, wd[1])
    cv.rect(7, 20, 17, 27, cd[3])  # corkboard backing
    # Colorful overlapping town flyers
    cv.rect(8, 21, 11, 24, wh[5])     # town hall notice
    cv.hline(8, 11, 21, bl[3])
    cv.set(9, 23, sl[2])
    cv.set(10, 23, sl[2])
    cv.rect(13, 20, 16, 23, pk[4])    # festival flyer
    cv.set(14, 21, wh[6])
    cv.set(15, 22, pk[2])
    cv.rect(12, 24, 15, 27, yl[4])    # caution / garbage schedule
    cv.hline(12, 15, 24, rt[3])
    cv.rect(8, 25, 10, 27, gl[5])     # pale blue bus notice

    # Faded Blue Molded-Plastic 4-Bucket Bench on Steel Frame (x=9..35, y=30..42)
    # Steel support crossbar & legs
    cv.hline(10, 34, 37, sl[2])
    cv.rect(11, 38, 33, 41, cn[1])  # under-bench floor shadow
    for lx in (12, 22, 32):
        cv.vline(lx, 38, 42, sl[4])
        cv.vline(lx + 1, 38, 42, sl[1])
    # 4 individual faded blue molded plastic bucket seats (5px each + 1px gap)
    for sx in (10, 16, 22, 28):
        # Curved backrest shell (y=30..33)
        cv.hline(sx + 1, sx + 3, 30, bl[5])  # sun-faded top rim
        cv.rect(sx, 31, sx + 4, 33, bl[3])
        cv.vline(sx, 31, 33, bl[4])
        cv.vline(sx + 4, 31, 33, nv[2])
        # 4px deep 3/4 scooped plastic seat pan (y=34..37)
        cv.rect(sx, 34, sx + 4, 36, bl[4])
        cv.rect(sx + 1, 34, sx + 3, 35, bl[3])  # scooped inner dish
        cv.hline(sx + 1, sx + 3, 36, bl[5])     # front curved plastic highlight
        cv.hline(sx, sx + 4, 37, nv[1])         # 1px front seat lip

    # Exposed painted angle-iron steel frame posts (x=3..4 and x=37..38, y=16..43)
    for px in (3, 37):
        for y in range(16, 44):
            cv.set(px, y, sl[0] if px == 3 else tl[3])
            cv.set(px + 1, y, tl[4] if px == 3 else sl[0])
        # Rust spots at post base
        cv.set(px + 1, 41, rt[3])
        cv.set(px, 42, br[2])

    # 3/4 Sloped Corrugated Galvanized-Tin Roof (x=2..39, y=4..15 — 12px deep 3/4 roof!)
    cv.vline(2, 4, 15, sl[0])
    cv.vline(39, 4, 15, sl[0])
    cv.hline(2, 39, 4, sl[1])
    for y in range(5, 14):
        for x in range(3, 39):
            rib = x % 3
            if rib == 0:
                col = sl[5] if y < 10 else sl[4]  # corrugated ridge highlight
            elif rib == 1:
                col = tl[5] if y < 8 else tl[4]   # galvanized mid slope
            else:
                col = sl[2]                       # corrugated trough shadow
            cv.set(x, y, col)
    # Horizontal overlap seam across tin roof sheets at y=9
    for x in range(3, 39):
        cv.set(x, 9, sl[1] if x % 3 == 2 else sl[3])

    # Authentic weathered rust patches on tin roof seams & corners
    rust_pixels = [
        (5, 5, rt[3]), (6, 5, rt[4]), (6, 6, br[3]), (7, 6, rt[3]),
        (14, 8, rt[3]), (15, 9, br[3]), (16, 9, rt[4]), (15, 10, rt[3]),
        (27, 9, rt[2]), (28, 9, rt[3]), (29, 9, rt[4]), (28, 10, br[3]), (29, 10, rt[3]),
        (34, 11, rt[3]), (35, 12, br[3]), (36, 12, rt[4]), (35, 13, rt[2]), (36, 13, br[2]),
    ]
    for rx, ry, rc in rust_pixels:
        cv.set(rx, ry, rc)

    # Wavy corrugated front eave lip (y=14) + C-channel steel fascia & soffit shadow (y=15..16)
    for x in range(3, 39):
        rib = x % 3
        cv.set(x, 14, sl[6] if rib == 0 else (tl[5] if rib == 1 else sl[3]))
        cv.set(x, 15, sl[2] if rib == 0 else sl[1])
        if 5 <= x <= 36:
            cv.set(x, 16, sl[0])

    # Local roadside bus-stop pole on right (x=40..46, y=13..44)
    # Concrete block base (x=40..45, y=39..44)
    cv.hline(41, 44, 39, cn[5])
    cv.hline(40, 45, 40, cn[4])
    cv.rect(40, 41, 45, 43, cn[3])
    cv.vline(45, 40, 43, cn[1])
    cv.hline(40, 45, 44, cn[0])
    # Galvanized pole (x=42..43, y=22..39)
    for y in range(22, 40):
        cv.set(42, y, sl[5])
        cv.set(43, y, sl[1])
    # Rectangular regional bus sign head (x=40..46, y=12..21)
    cv.box_outline(40, 12, 46, 21, nv[1])
    cv.rect(41, 13, 45, 15, bl[3])
    cv.set(42, 14, wh[6])
    cv.set(43, 14, wh[6])
    cv.rect(41, 16, 45, 19, wh[5])
    cv.set(42, 17, nv[1])
    cv.set(44, 17, nv[1])
    cv.set(43, 18, bl[3])
    cv.hline(41, 45, 20, bl[4])

    return cv


# ==============================================================================
# 5. jp-j02-busstop-rainy-umb (3x3 = 48x48 px, Form-Class A)
# ==============================================================================
def gen_rainy_umb() -> Canvas:
    cv = Canvas(48, 48)
    kw = P["kawara"]
    tl = P["tile"]
    gl = P["glass"]
    bl = P["blue"]
    cw = P["coolwhite"]
    wh = P["white"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    pv = P["pavement"]
    yl = P["yellow"]
    gr = P["teal"]

    # Wet rain-darkened threshold & ground apron (x=2..45, y=38..46)
    cv.rect(4, 38, 38, 42, pv[2])
    cv.hline(4, 38, 38, pv[1])
    cv.rect(3, 42, 44, 45, pv[1])
    cv.hline(4, 43, 46, pv[0])

    # Two wet sky-reflecting roadside puddles at front threshold (y=41..46)
    # Left puddle (x=4..19, y=42..46)
    puddle_l = [
        (42, 6, 17),
        (43, 4, 19),
        (44, 4, 19),
        (45, 5, 18),
        (46, 8, 15),
    ]
    for y, x0, x1 in puddle_l:
        for x in range(x0, x1 + 1):
            rim = (y in (42, 46)) or (x in (x0, x1))
            if rim:
                cv.set(x, y, tl[1])
            else:
                cv.set(x, y, gl[5] if (x + y) % 5 != 0 else bl[4])
    # Sky specular reflection + raindrop ripple ring in left puddle
    cv.hline(8, 13, 44, gl[6])
    cv.set(10, 43, cw[5])
    cv.set(12, 43, cw[5])
    cv.set(11, 44, bl[5])
    cv.set(10, 45, cw[5])
    cv.set(12, 45, cw[5])

    # Right puddle (x=25..43, y=42..46)
    puddle_r = [
        (42, 27, 40),
        (43, 25, 42),
        (44, 25, 43),
        (45, 26, 42),
        (46, 29, 39),
    ]
    for y, x0, x1 in puddle_r:
        for x in range(x0, x1 + 1):
            rim = (y in (42, 46)) or (x in (x0, x1))
            if rim:
                cv.set(x, y, tl[1])
            else:
                cv.set(x, y, bl[4] if x > 36 else gl[5])
    cv.hline(29, 35, 44, gl[6])
    cv.set(33, 43, cw[5])
    cv.set(35, 44, wh[6])
    cv.set(33, 45, gl[6])

    # Recessed dry inner timber back wall (x=6..36, y=16..37)
    for y in range(16, 38):
        col = dw[3] if (y % 3 != 0) else dw[2]
        cv.hline(6, 36, y, col)
    # Framed route notice & rain-shelter map inside (x=8..17, y=20..27)
    cv.box_outline(8, 20, 17, 27, dw[1])
    cv.rect(9, 21, 16, 26, cw[4])
    cv.hline(9, 16, 21, gr[3])
    cv.line(10, 25, 13, 23, bl[3])
    cv.line(13, 23, 15, 25, gr[3])
    cv.set(13, 23, P["red"][3])

    # Dry warm wooden bench on left-center of shelter (x=8..26, y=29..41)
    draw_wooden_bench(
        cv, 8, 26, 29,
        top_cols=[wd[2], wd[4], cd[4], cd[5]],
        leg_col=wd[3],
        shadow_col=pv[0],
    )

    # Front rain-darkened wet timber posts (x=4..5 and x=36..37, y=16..42)
    for px in (4, 36):
        for y in range(16, 43):
            # Wet specular edge on left side of post catching grey-blue rainy sky
            cv.set(px, y, kw[4] if y % 4 != 0 else kw[5])
            cv.set(px + 1, y, dw[2])
            cv.set(px + 2 if px == 4 else px + 1, y, dw[0])
    # Horizontal side hand-rail on right where umbrellas lean (x=28..36, y=31)
    cv.hline(28, 36, 31, dw[3])
    cv.hline(28, 36, 32, dw[1])

    # Umbrella 1: Vibrant Yellow Folded Umbrella leaning beside bench (x=27..31, y=26..41)
    # Curved wooden/yellow J-hook handle at top (y=26..28)
    cv.set(27, 27, yl[5])
    cv.set(27, 26, yl[5])
    cv.set(28, 26, yl[4])
    cv.set(29, 27, wd[4])
    cv.set(29, 28, P["steel"][4])
    # Slim furled diagonal yellow canopy body (y=29..39)
    for dy, (ux0, ux1) in enumerate([
        (29, 30), (29, 30), (29, 31), (29, 31), (29, 31),
        (30, 31), (30, 32), (30, 32), (30, 31), (31, 31),
    ]):
        yy = 29 + dy
        for ux in range(ux0, ux1 + 1):
            if ux == ux0:
                cv.set(ux, yy, yl[5])  # bright yellow lit fold
            elif ux == ux1 and ux1 > ux0:
                cv.set(ux, yy, yl[2])  # shaded fold crease
            else:
                cv.set(ux, yy, yl[4])
    # Snap strap & metal ferrule tip + tiny water drip puddle
    cv.hline(29, 31, 34, yl[5])
    cv.set(31, 39, P["steel"][4])
    cv.set(31, 40, P["steel"][3])
    cv.hline(30, 32, 41, gl[5])

    # Umbrella 2: Clear Vinyl Umbrella (ビニール傘) leaning right beside yellow one (x=32..36, y=25..41)
    # Crisp white plastic J-handle (y=25..27)
    cv.set(32, 26, wh[6])
    cv.set(32, 25, wh[6])
    cv.set(33, 25, cw[5])
    cv.set(34, 26, cw[4])
    cv.set(34, 27, P["steel"][5])
    # Slim translucent icy-blue/white vinyl canopy folds (y=28..39)
    for dy, (ux0, ux1) in enumerate([
        (34, 35), (34, 35), (34, 36), (34, 36), (34, 36),
        (34, 36), (35, 36), (35, 36), (35, 36), (35, 35),
    ]):
        yy = 28 + dy
        for ux in range(ux0, ux1 + 1):
            if ux == ux0:
                cv.set(ux, yy, wh[6] if dy % 2 == 0 else gl[6])
            elif ux == ux1 and ux1 > ux0:
                cv.set(ux, yy, tl[3])
            else:
                cv.set(ux, yy, gl[5])
    cv.hline(34, 36, 33, wh[6])  # clear vinyl snap band
    cv.set(35, 40, P["steel"][4])
    cv.hline(34, 36, 41, gl[5])

    # 3/4 Sloped Wet Rain-Slicked Slate/Kawara Shingle Roof (x=2..40, y=3..15 — 13px deep 3/4 roof!)
    cv.box_outline(2, 3, 40, 14, kw[0])
    cv.hline(3, 39, 3, kw[2])
    cv.hline(3, 39, 4, kw[4])
    for y in range(5, 14):
        for x in range(3, 40):
            # Shingle courses + wet diagonal rain sheen streaks
            course = ((x // 4) + (y // 3)) % 2
            col = kw[2] if course == 0 else kw[1]
            if y % 3 == 0:
                col = kw[3]
            # Diagonal wet sky-reflecting streaks across roof
            diag = (x + y * 2) % 13
            if diag in (0, 1):
                col = kw[5] if diag == 0 else kw[4]
            elif diag == 2 and y < 11:
                col = gl[5]
            cv.set(x, y, col)

    # Wet glistening front eave edge (y=14) + dripping water beads (y=15..16)
    cv.hline(3, 39, 14, kw[4])
    for bx in (6, 12, 19, 26, 33, 38):
        cv.set(bx, 14, gl[6])
    cv.hline(3, 39, 15, kw[0])
    # Silvery raindrops beading & dripping from eave
    for dx, dy, dc in [
        (7, 15, gl[6]), (7, 16, cw[5]),
        (15, 15, gl[5]), (15, 17, gl[6]),
        (23, 15, cw[5]), (23, 16, gl[5]),
        (31, 15, gl[6]), (31, 18, gl[6]),
        (38, 15, cw[5]), (38, 16, gl[6]),
    ]:
        cv.set(dx, dy, dc)

    # Bracket-mounted rural bus-stop round sign attached to right post (x=38..46, y=17..26)
    cv.hline(37, 39, 21, kw[1])  # iron bracket arm
    cv.hline(37, 39, 23, kw[1])
    for y in range(18, 26):
        if y in (18, 25):
            x0, x1 = 41, 44
        elif y in (19, 24):
            x0, x1 = 40, 45
        else:
            x0, x1 = 39, 46
        for x in range(x0, x1 + 1):
            if y in (18, 25) or x in (x0, x1):
                cv.set(x, y, kw[1])
            elif y <= 20:
                cv.set(x, y, gr[3])
            elif y <= 22:
                cv.set(x, y, cw[5])
            else:
                cv.set(x, y, bl[3])
    cv.set(41, 21, kw[0])
    cv.set(43, 21, kw[0])
    cv.set(42, 26, gl[6])  # raindrop hanging off bottom of sign disc!

    return cv


# ==============================================================================
# 6. jp-j02-busstop-snow-hut (3x3 = 48x48 px, Form-Class A)
# ==============================================================================
def gen_snow_hut() -> Canvas:
    cv = Canvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    bl = P["blue"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    rd = P["red"]
    cr = P["cream"]

    # Grounded cool winter shadow under snowdrifts & shelter threshold (y=43..46)
    cv.rect(3, 43, 46, 46, cw[0])
    cv.rect(12, 44, 36, 45, P["tile"][1])

    # Shelter timber threshold floor (x=10..29, y=38..43)
    cv.rect(10, 38, 29, 43, dw[3])
    cv.hline(10, 29, 43, wd[3])

    # Recessed snow-country enclosed cedar waiting room interior (x=10..29, y=16..38)
    for y in range(16, 38):
        cv.hline(10, 29, y, dw[2] if y % 3 == 0 else wd[2])
    # Warm interior schedule poster inside back wall (x=17..23, y=20..26)
    cv.box_outline(17, 20, 23, 26, dw[1])
    cv.rect(18, 21, 22, 25, cr[5])
    cv.hline(18, 22, 21, rd[3])
    cv.set(19, 23, wd[2])
    cv.set(21, 23, wd[2])

    # Cozy wooden bench inside central doorway (x=12..27, y=29..41)
    draw_wooden_bench(
        cv, 12, 27, 29,
        top_cols=[wd[2], cd[3], cd[4], cd[5]],
        leg_col=wd[3],
        shadow_col=dw[1],
    )

    # Yukiguni blizzard-shield front windbreak side walls (x=4..11 and x=28..35, y=16..42)
    for wx0, wx1 in ((4, 11), (28, 35)):
        cv.rect(wx0, 16, wx1, 42, cd[2])
        cv.vline(wx0, 16, 42, dw[0])
        cv.vline(wx1, 16, 42, dw[1])
        # Vertical cedar board seams
        for bx in range(wx0 + 2, wx1, 2):
            cv.vline(bx, 17, 41, wd[2])
        # Frosted wooden-mullion window in upper windbreak panel (y=20..28)
        cv.box_outline(wx0 + 2, 20, wx1 - 2, 28, dw[1])
        cv.rect(wx0 + 3, 21, wx1 - 3, 27, gl[4])
        # Frost crystals in window corners
        cv.set(wx0 + 3, 21, wh[6])
        cv.set(wx0 + 3, 26, gl[6])
        cv.set(wx1 - 3, 27, wh[6])
        cv.hline(wx0 + 3, wx1 - 3, 24, dw[2])  # window muntin bar

    # Pillowed white snowbanks piled at left, right, and pole bases (y=38..45)
    for sx0, sx1 in ((1, 12), (27, 38), (38, 46)):
        cv.rect(sx0 + 1, 40, sx1 - 1, 43, cw[4])
        cv.hline(sx0 + 2, sx1 - 2, 39, wh[6])
        cv.hline(sx0 + 1, sx1 - 2, 40, wh[6])
        cv.hline(sx0, sx1, 43, cw[2])
        cv.hline(sx0 + 1, sx1 - 1, 44, cw[1])
        cv.set(sx0, 41, cw[3])
        cv.set(sx1, 42, cw[2])

    # Thick Crisp White 3/4 Snow Pillow capping the Shelter Roof (x=1..38, y=2..15 — 14px deep!)
    # Underlying dark timber roof fascia peeking at y=15..16
    cv.hline(3, 36, 15, dw[1])
    cv.hline(4, 35, 16, dw[0])

    # Rounded puffy 3/4 snow pillow silhouette (parallel horizontal block with soft pillowed corners)
    for y in range(2, 15):
        if y == 2:
            x0, x1 = 4, 35
        elif y == 3:
            x0, x1 = 2, 37
        elif y <= 12:
            x0, x1 = 1, 38
        elif y == 13:
            x0, x1 = 2, 37
        else:
            x0, x1 = 3, 36

        for x in range(x0, x1 + 1):
            border_l_t = (y == 2) or (x == x0 and y <= 11)
            border_r = (x == x1)
            if y == 2:
                col = cw[2]
            elif border_r:
                col = cw[1]
            elif x == x0:
                col = cw[2]
            elif y <= 9:
                # Sunlit crisp pure-white top snowdrift plane
                col = wh[6] if (x + y * 2) % 11 != 0 else cw[5]
                if y == 3:
                    col = wh[6]
            elif y <= 11:
                # Soft rounded front pillow roll
                col = cw[5] if x < 28 else cw[4]
            elif y == 12:
                col = cw[4] if (x % 6 != 0) else cw[5]
            elif y == 13:
                col = cw[3]
            else:
                # Cool blue-shaded snow overhang lip (y=14)
                col = cw[2] if x % 3 != 0 else gl[5]
            cv.set(x, y, col)

    # Subtle wind-sculpted snowdrift contour ridge across roof pillow
    for x in range(6, 32):
        wy = 7 + (1 if 14 <= x <= 25 else 0)
        cv.set(x, wy, cw[4])
        cv.set(x, wy + 1, wh[6])

    # Sparkling Icicle Eaves (つらら) hanging from y=15..20 across front overhang
    icicles = [
        (5, 3), (8, 5), (11, 2), (14, 4), (17, 3), (20, 5),
        (23, 2), (26, 4), (29, 3), (32, 5), (35, 3),
    ]
    for ix, ilen in icicles:
        for dy in range(ilen):
            yy = 15 + dy
            if dy == 0:
                cv.set(ix, yy, wh[6])
                cv.set(ix + 1, yy, cw[3])
            elif dy < ilen - 1:
                cv.set(ix, yy, gl[6])
            else:
                cv.set(ix, yy, gl[5])

    # Tall Snow-Country Bus-Stop Sign with Red-and-White Snow-Marker Pole (x=38..46, y=5..40)
    # Alternating red & white snow-depth bands along shaft (x=41..43, y=16..39)
    for y in range(16, 40):
        is_red = ((y - 16) // 3) % 2 == 0
        if is_red:
            cv.set(41, y, rd[4])
            cv.set(42, y, rd[3])
            cv.set(43, y, rd[1])
        else:
            cv.set(41, y, wh[6])
            cv.set(42, y, cw[4])
            cv.set(43, y, cw[1])

    # Round bus-stop sign disc (x=38..46, y=7..15) + red snow-marker stripe + mini snow cap (y=5..7)
    for y in range(7, 16):
        x0 = 40 if y in (7, 15) else (39 if y in (8, 14) else 38)
        x1 = 44 if y in (7, 15) else (45 if y in (8, 14) else 46)
        for x in range(x0, x1 + 1):
            if y in (7, 15) or x in (x0, x1):
                cv.set(x, y, cw[1])
            elif y <= 9:
                cv.set(x, y, rd[3])   # red snow-marker header band
            elif y <= 12:
                cv.set(x, y, wh[6])
            else:
                cv.set(x, y, bl[3])
    cv.set(40, 11, P["navy"][1])
    cv.set(42, 11, P["navy"][1])
    cv.set(44, 11, P["navy"][1])
    # Cute puffy 2px snow cap perched on top of the round sign disc!
    cv.hline(40, 44, 5, wh[6])
    cv.hline(39, 45, 6, wh[6])
    cv.hline(39, 45, 7, cw[4])
    cv.set(39, 8, gl[6])  # tiny icicle on sign disc

    return cv


# ==============================================================================
# 7. jp-j02-busstop-bent-dead (2x3 = 32x48 px, Form-Class C)
# ==============================================================================
def gen_bent_dead() -> Canvas:
    cv = Canvas(32, 48)
    st = P["stone"]
    fl = P["foliage"]
    ms = P["moss"]
    sw = P["straw"]
    rt = P["rooftile"]
    br = P["brick"]
    sl = P["steel"]
    wd = P["wood"]
    cr = P["cream"]
    yl = P["yellow"]
    ink = P["ink"]
    kr = P["kuro"]

    # Grounded shadow spanning weed clump & diagonally leaning pole shadow
    draw_ground_shadow(cv, 4, 43, 27, 46)

    # Background wild weeds & dry dead stalks behind stone base (y=29..43)
    weed_blades_back = [
        (5, 43, 3, 33, fl[2]), (7, 43, 6, 30, fl[1]), (9, 42, 8, 28, sw[2]),
        (17, 43, 19, 31, fl[1]), (19, 43, 22, 29, fl[2]), (21, 44, 25, 33, sw[2]),
        (23, 44, 27, 36, fl[1]),
    ]
    for x0, y0, x1, y1, wc in weed_blades_back:
        cv.line(x0, y0, x1, y1, wc)

    # Cracked, sunken, tilted concrete anchor base (x=7..17, y=36..44)
    # Tilted 3/4 elliptical top face
    cv.hline(8, 14, 36, st[4])
    cv.hline(7, 16, 37, st[3])
    cv.hline(8, 17, 38, st[2])
    for y in range(39, 44):
        cv.hline(7, 17, y, st[2])
        cv.set(7, y, st[0])
        cv.set(8, y, st[3])
        cv.set(16, y, st[1])
        cv.set(17, y, st[0])
    cv.hline(7, 17, 44, st[0])
    # Diagonal fracture crack splitting the stone anchor
    cv.line(11, 37, 13, 43, st[0])
    cv.set(12, 38, st[4])
    # Moss creeping over broken base
    for mx, my, mc in [(8, 38, ms[3]), (9, 39, ms[2]), (8, 41, fl[2]), (15, 40, ms[2]), (15, 42, ms[1])]:
        cv.set(mx, my, mc)

    # Small rusted fence stake on left for caution tape anchor (x=4..5, y=30..43)
    cv.vline(4, 30, 43, rt[3])
    cv.vline(5, 30, 43, wd[0])

    # Bent Rusted Steel Pole: rises from (11..13, 37) -> kinks at (13..15, 27) -> leans right to (20..22, 15)
    # Lower shaft segment (y=27..37)
    for y in range(27, 38):
        shift = (37 - y) // 5
        px = 11 + shift
        cv.set(px, y, sl[1])
        cv.set(px + 1, y, cr[2] if y % 3 != 0 else rt[3])
        cv.set(px + 2, y, br[1])
    # Upper bent diagonal shaft segment (y=15..27) leaning sharply right
    for y in range(15, 28):
        px = 13 + int((27 - y) * 0.6)
        cv.set(px, y, sl[3] if y % 3 != 0 else rt[3])
        cv.set(px + 1, y, cr[3] if y % 2 == 0 else rt[2])
        cv.set(px + 2, y, wd[0])

    # Broken crooked timetable frame dangling by one corner at (x=15..21, y=20..27)
    cv.line(16, 20, 21, 22, wd[2])
    cv.line(21, 22, 19, 27, wd[0])
    cv.line(19, 27, 15, 25, wd[0])
    cv.line(15, 25, 16, 20, wd[2])
    # Torn yellowed paper remnant inside broken frame
    cv.set(17, 22, cr[4])
    cv.set(18, 22, cr[3])
    cv.set(17, 23, cr[3])
    cv.set(19, 24, P["glass"][4])  # jagged glass shard

    # Rusted Illegible Tilted Disc at upper-right (center ~23, 10, x=17..29, y=4..16)
    for y in range(4, 17):
        for x in range(17, 30):
            dx = x - 23.0
            dy = y - 10.0
            dist2 = (dx / 6.2) ** 2 + (dy / 6.2) ** 2
            if dist2 <= 1.0:
                # Missing corroded bite notch on upper-right rim!
                if x >= 27 and y <= 7:
                    continue
                is_rim = dist2 >= 0.74 or (x == 26 and y <= 7)
                if is_rim:
                    cv.set(x, y, wd[0] if dx > 0 else rt[3])
                else:
                    # Tilted band plane: band_y tilts slightly down-right with the bent pole!
                    band_y = y - (x - 23) * 0.25
                    if 8.6 <= band_y <= 11.4:
                        # Peeling ghost off-white center band eaten by rust blotches
                        col = P["kinari"][3] if (x + y) % 4 != 0 else rt[3]
                        if (x, y) in ((21, 10), (24, 10)):
                            col = wd[1]  # faded illegible kanji smudge
                    elif band_y < 8.6:
                        # Corroded faded rust-red upper half
                        col = br[3] if (x * 2 + y) % 3 != 0 else rt[2]
                    else:
                        # Rusted faded slate-blue lower half
                        col = P["tile"][2] if (x + y) % 3 == 0 else rt[2]
                    cv.set(x, y, col)
    # 1px 3/4 rusty disc edge on right
    for ry in range(8, 14):
        cv.set(29, ry, wd[0])

    # Tattered Yellow-and-Dark Keep-Out Caution Tape (立入禁止テープ)
    # Stretched from left stake (5, 31) across kinked pole (14, 27) + fluttering torn tails!
    tape_pts = [
        (5, 31), (6, 31), (7, 31), (8, 30), (9, 30), (10, 30),
        (11, 29), (12, 29), (13, 28), (14, 27), (15, 27), (16, 28),
        # Wrapping band on pole
        (13, 27), (14, 28), (15, 28),
        # Torn fluttering right tail
        (17, 29), (18, 30), (18, 31), (19, 32), (19, 33), (20, 34), (20, 35),
        # Torn fluttering left tail
        (5, 32), (6, 33), (6, 34), (5, 35),
    ]
    for idx, (tx, ty) in enumerate(tape_pts):
        stripe = ((tx + ty) % 3 == 0)
        cv.set(tx, ty, kr[0] if stripe else yl[4])
        if not stripe and idx % 4 == 0:
            cv.set(tx, ty, yl[5])

    # Foreground tall unruly weeds & dry seed stalks overlapping base & lower pole
    weed_blades_front = [
        (4, 44, 2, 36, fl[3]), (6, 44, 5, 34, fl[4]), (9, 44, 10, 33, ms[3]),
        (11, 44, 12, 32, fl[3]), (13, 44, 15, 34, sw[4]), (15, 44, 14, 35, fl[4]),
        (18, 44, 20, 34, fl[3]), (20, 44, 23, 32, ms[4]), (22, 45, 25, 37, sw[3]),
    ]
    for x0, y0, x1, y1, wc in weed_blades_front:
        cv.line(x0, y0, x1, y1, wc)
    # Golden weed seed heads
    for sx, sy in [(8, 28), (15, 34), (22, 29), (25, 33)]:
        cv.set(sx, sy, sw[4])
        cv.set(sx, sy + 1, sw[3])

    return cv


# ==============================================================================
# 8. jp-j02-busstop-overgrown (3x3 = 48x48 px, Form-Class A)
# ==============================================================================
def gen_overgrown() -> Canvas:
    cv = Canvas(48, 48)
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    fg = P["flagstone"]
    st = P["stone"]
    fl = P["foliage"]
    lw = P["lawn"]
    ms = P["moss"]
    rt = P["rooftile"]
    cr = P["cream"]

    # Grounded shadow & mossy cracked stone base (x=3..45, y=38..46)
    draw_ground_shadow(cv, 3, 42, 45, 46)
    cv.rect(4, 38, 41, 43, fg[2])
    cv.hline(4, 41, 38, fg[1])
    cv.hline(3, 42, 44, fg[0])
    # Cracks & moss patches across stone floor
    cv.line(15, 39, 18, 43, fg[0])
    cv.line(29, 39, 27, 43, fg[0])
    for mx, my, mc in [
        (6, 42, ms[3]), (7, 43, fl[3]), (16, 42, ms[2]), (17, 43, fl[2]),
        (26, 41, ms[3]), (27, 42, fl[3]), (36, 42, ms[3]), (37, 43, fl[2]),
    ]:
        cv.set(mx, my, mc)

    # Recessed decaying timber back wall (x=6..39, y=16..38)
    for y in range(16, 38):
        for x in range(6, 40):
            col = dw[2] if (y % 3 == 0) else fg[1]
            if (x + y) % 7 == 0:
                col = dw[3]
            cv.set(x, y, col)
    # Missing broken plank gap in back wall revealing lush green foliage behind (x=22..29, y=21..24)
    cv.rect(22, 21, 29, 24, fl[1])
    cv.set(24, 22, fl[3])
    cv.set(25, 23, lw[3])
    cv.set(27, 22, ms[3])

    # Broken Slat Wooden Bench (x=10..34, y=30..42): left half standing, right half collapsed!
    # Left upright leg & support
    cv.vline(12, 35, 42, wd[2])
    cv.vline(13, 35, 42, dw[0])
    # Backrest: left intact, right snapped downward
    cv.line(10, 30, 22, 30, wd[3])
    cv.line(23, 31, 33, 34, wd[2])
    cv.line(10, 32, 20, 32, dw[3])
    # Seat top: left 4px 3/4 horizontal plane (x=10..21, y=34..37), right half snapped diagonally to floor!
    cv.rect(10, 34, 21, 37, fg[3])
    cv.hline(10, 21, 36, cd[3])
    cv.hline(10, 21, 37, dw[2])
    # Snapped right bench planks & collapsed right leg (x=22..34, y=35..42)
    cv.line(22, 35, 33, 40, cd[3])
    cv.line(22, 36, 33, 41, wd[3])
    cv.line(21, 37, 31, 42, dw[2])
    cv.rect(31, 40, 33, 42, dw[1])
    # Wild weeds sprouting right through the broken bench gap!
    for wx0, wy0, wx1, wy1, wc in [
        (21, 42, 20, 35, fl[3]), (22, 42, 23, 33, lw[4]),
        (24, 42, 26, 36, ms[4]), (34, 43, 36, 36, fl[3]),
    ]:
        cv.line(wx0, wy0, wx1, wy1, wc)

    # Weathered front timber posts (x=4..5 and x=39..40, y=16..43)
    for px in (4, 39):
        for y in range(16, 44):
            cv.set(px, y, dw[0])
            cv.set(px + 1, y, fg[2] if y % 4 != 0 else wd[2])
            cv.set(px + 2 if px == 4 else px + 1, y, dw[1])

    # Crooked rusted bus-stop sign hanging by one bolt on right post (x=38..46, y=19..28)
    for y in range(20, 28):
        x0 = 40 if y in (20, 27) else 39
        x1 = 45 if y in (20, 27) else 46
        for x in range(x0, x1 + 1):
            if y in (20, 27) or x in (x0, x1):
                cv.set(x, y, dw[1])
            elif y <= 22:
                cv.set(x, y, rt[2])
            elif y <= 24:
                cv.set(x, y, cr[2])
            else:
                cv.set(x, y, fg[2])
    cv.set(41, 20, ms[3])
    cv.set(42, 21, fl[3])

    # 3/4 Decaying Sagging Wooden Plank Roof with Missing Panels (x=2..43, y=4..16 — 13px deep!)
    cv.vline(2, 4, 15, dw[0])
    cv.vline(43, 4, 15, dw[0])
    for x in range(2, 44):
        sag = 1 if 15 <= x <= 30 else 0
        cv.set(x, 4 + sag, dw[1])
        for y in range(5 + sag, 15 + sag):
            plank = (x // 4) % 3
            col = fg[2] if plank == 0 else (wd[2] if plank == 1 else st[2])
            if x % 4 == 0:
                col = dw[1]
            cv.set(x, y, col)
        cv.set(x, 14 + sag, fg[3])  # 1px front eave edge
        cv.set(x, 15 + sag, dw[0])  # soffit shadow

    # Two Gaping Missing Roof Panel Holes revealing exposed rafters & splintered plank ends!
    # Hole 1: irregular missing plank cavity x=13..18, y=6..13
    cv.rect(14, 6, 17, 12, P["ink"][0])
    cv.vline(13, 7, 11, P["ink"][0])
    cv.vline(18, 8, 12, P["ink"][0])
    cv.hline(13, 18, 9, dw[2])   # exposed horizontal purlin rafter across hole!
    cv.hline(13, 18, 10, dw[1])
    cv.set(14, 6, wd[3])         # jagged splintered plank ends
    cv.set(16, 6, fg[3])
    cv.set(15, 12, fg[3])
    cv.set(17, 13, wd[2])
    # Hole 2: irregular missing plank cavity x=29..33, y=8..14
    cv.rect(30, 8, 32, 13, P["ink"][0])
    cv.vline(29, 9, 12, P["ink"][0])
    cv.vline(33, 9, 13, P["ink"][0])
    cv.hline(29, 33, 11, dw[2])  # exposed rafter
    cv.set(30, 8, fg[3])
    cv.set(32, 13, wd[3])

    # Lush Creeping Green Ivy (ツタ) blanketing roof & cascading in tendrils over front eaves & posts!
    def ivy_cluster(cx: int, cy: int, r: int) -> None:
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy <= r * r + 1:
                    xx, yy = cx + dx, cy + dy
                    if dx + dy < -1:
                        c = lw[4] if (xx + yy) % 2 == 0 else fl[5]
                    elif dx + dy <= 1:
                        c = fl[3] if (xx % 2 == 0) else lw[2]
                    else:
                        c = fl[1]
                    cv.set(xx, yy, c)

    # Thick ivy mat sprawling over left roof, ridge, and right corner
    for icx, icy, ir in [
        (5, 5, 2), (8, 6, 3), (6, 9, 3), (10, 10, 2), (5, 13, 2), (9, 14, 2),
        (21, 5, 2), (24, 6, 2), (36, 5, 2), (39, 7, 3), (38, 11, 3), (41, 13, 2),
    ]:
        ivy_cluster(icx, icy, ir)

    # Hanging ivy vine tendrils draping down front eave & wrapping left/right posts
    vines = [
        [(4, 15), (4, 17), (5, 19), (5, 21), (4, 23), (5, 25), (6, 27), (5, 29)],
        [(9, 15), (9, 17), (10, 19), (9, 21), (9, 22)],
        [(11, 16), (11, 18), (12, 19)],
        [(23, 16), (23, 18), (24, 20), (23, 21)],
        [(37, 15), (37, 17), (36, 19), (37, 21)],
        [(40, 15), (40, 17), (39, 19), (40, 21), (40, 23), (39, 25), (40, 27)],
    ]
    for vpath in vines:
        for idx, (vx, vy) in enumerate(vpath):
            cv.set(vx, vy, fl[3] if idx % 2 == 0 else lw[3])
            cv.set(vx + 1, vy, fl[1])
            if idx % 2 == 0:
                cv.set(vx - 1, vy, lw[4] if idx < 3 else fl[2])

    return cv


# ==============================================================================
# 9. jp-j02-busstop-night-lit (3x3 = 48x48 px, Form-Class A)
# ==============================================================================
def gen_night_lit() -> Canvas:
    cv = Canvas(48, 48)
    nv = P["navy"]
    kw = P["kawara"]
    tl = P["tile"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    kn = P["kinari"]
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    teal = P["teal"]

    # Deep midnight grounded shadow & lit front concrete apron (y=38..46)
    draw_ground_shadow(cv, 3, 42, 38, 46, dark=nv[0], soft=kr[1])
    draw_ground_shadow(cv, 39, 43, 47, 46, dark=nv[0], soft=kr[1])

    # Concrete floor slab bathed in cool fluorescent light cone in center, night-blue at edges
    for y in range(38, 44):
        for x in range(4, 36):
            dx = abs(x - 20)
            if dx < 9:
                col = tl[5] if y < 42 else tl[4]
            elif dx < 13:
                col = tl[3]
            else:
                col = kw[2]
            cv.set(x, y, col)
    cv.hline(3, 36, 44, nv[0])

    # Recessed back wall with cool pale fluorescent light cone falloff from tube at (13..27, 17)
    for y in range(17, 38):
        for x in range(6, 34):
            dist = abs(x - 20) * 0.85 + (y - 17) * 0.75
            plank_seam = (y % 3 == 0)
            if dist < 5.5:
                col = cw[4] if not plank_seam else tl[5]
            elif dist < 9.5:
                col = gl[5] if not plank_seam else tl[4]
            elif dist < 13.5:
                col = tl[4] if not plank_seam else tl[3]
            elif dist < 17.5:
                col = tl[2] if not plank_seam else kw[2]
            else:
                col = nv[1] if not plank_seam else nv[0]
            cv.set(x, y, col)

    # Self-illuminated Glowing Timetable Lightbox on left inner wall (x=7..13, y=21..28)
    # Soft outer cyan glow halo on wall
    cv.box_outline(6, 20, 14, 29, gl[4])
    cv.box_outline(7, 21, 13, 28, tl[2])
    cv.rect(8, 22, 12, 27, wh[6])
    cv.hline(8, 12, 22, teal[4])
    cv.set(9, 24, P["blue"][3])
    cv.set(11, 24, P["orange"][4])
    cv.set(9, 26, tl[3])
    cv.set(11, 26, tl[3])
    cv.set(12, 23, gl[6])

    # Empty Wooden Bench illuminated from directly above by cool fluorescent light (x=13..31, y=30..41)
    # Sharp dark shadow cast directly underneath bench onto the bright floor
    cv.rect(14, 38, 30, 42, nv[0])
    cv.hline(13, 31, 42, kr[1])
    # Backrest catching cool top-edge rim highlight
    cv.vline(14, 30, 34, wd[2])
    cv.vline(30, 30, 34, wd[2])
    cv.hline(13, 31, 30, cw[4])   # cool fluorescent specular edge on top of backrest!
    cv.hline(13, 31, 31, kn[4])
    cv.hline(13, 31, 33, cd[3])
    # 4px deep 3/4 flat bench seat top (y=34..37) brightly lit in cool-warm contrast
    cv.hline(13, 31, 34, kn[3])
    cv.hline(13, 31, 35, kn[4])
    cv.hline(13, 31, 36, cr[5])
    cv.hline(14, 30, 37, cw[5])   # cool bright front bevel highlight
    cv.hline(13, 31, 38, kw[1])   # 1px shaded front lip
    for lx in (15, 28):
        cv.vline(lx, 39, 42, kw[3])
        cv.vline(lx + 1, 39, 42, nv[0])

    # Front shelter posts: dark midnight exterior with crisp cyan inner rim-light facing tube!
    for px in (4, 33):
        for y in range(16, 43):
            if px == 4:
                cv.set(4, y, nv[0])
                cv.set(5, y, kw[1])
                cv.set(6, y, gl[5] if y < 32 else tl[4])  # inner edge lit by tube!
            else:
                cv.set(33, y, gl[5] if y < 32 else tl[4])  # inner edge lit by tube!
                cv.set(34, y, kw[1])
                cv.set(35, y, nv[0])

    # Cool Pale Fluorescent Tube Fixture mounted under center eave (x=12..28, y=16..18)
    cv.hline(12, 28, 16, kw[3])        # metal reflector channel
    cv.hline(13, 27, 17, wh[6])        # blazing white fluorescent tube core!
    cv.set(12, 17, gl[6])
    cv.set(28, 17, gl[6])
    cv.hline(13, 27, 18, gl[6])        # pale cyan-white tube glow halo
    cv.hline(15, 25, 18, teal[5])

    # Moonlit 3/4 Sloped Night Roof (x=2..37, y=4..15 — 12px deep 3/4 roof!)
    cv.box_outline(2, 4, 37, 15, nv[0])
    cv.hline(3, 36, 4, kw[3])          # cool silver-blue moonlight on top ridge!
    cv.hline(4, 22, 4, kw[4])
    for y in range(5, 15):
        for x in range(3, 37):
            rib = x % 4
            if rib == 0:
                col = kw[2] if y < 10 else nv[2]
            elif rib == 1:
                col = kw[3] if (y < 8 and x < 24) else kw[1]
            else:
                col = nv[1]
            cv.set(x, y, col)
    # Front eave edge catching faint moonlight on top + upward fluorescent bounce at center
    cv.hline(3, 36, 15, kw[2])
    cv.hline(13, 27, 15, tl[4])

    # Night-silhouetted Bus-Stop Pole on right with cyan spill-light rim on its left edge (x=38..46, y=11..44)
    # Dark stone base
    cv.hline(40, 44, 39, kw[2])
    cv.rect(39, 40, 45, 43, nv[1])
    cv.vline(39, 40, 43, tl[4])  # spill-light from shelter!
    cv.vline(45, 40, 43, nv[0])
    cv.hline(39, 45, 44, nv[0])
    # Pole shaft
    for y in range(20, 40):
        cv.set(41, y, gl[4] if y < 34 else tl[3])  # cool spill light on left side
        cv.set(42, y, kw[1])
        cv.set(43, y, nv[0])
    # Reflective schedule mini-case
    cv.box_outline(40, 25, 44, 30, nv[1])
    cv.rect(41, 26, 43, 29, tl[3])
    cv.set(41, 26, gl[5])
    cv.set(42, 27, P["yellow"][4])  # tiny reflective sticker glint
    # Round sign silhouette with cyan left rim highlight
    for y in range(11, 20):
        x0 = 40 if y in (11, 19) else (39 if y in (12, 18) else 38)
        x1 = 44 if y in (11, 19) else (45 if y in (12, 18) else 46)
        for x in range(x0, x1 + 1):
            if x == x0:
                cv.set(x, y, gl[5] if 13 <= y <= 17 else tl[4])
            elif y in (11, 19) or x == x1:
                cv.set(x, y, nv[0])
            elif 14 <= y <= 16:
                cv.set(x, y, kw[4] if x < 42 else kw[2])
            else:
                cv.set(x, y, nv[2] if x < 42 else nv[1])
    cv.set(41, 15, nv[0])
    cv.set(43, 15, nv[0])

    return cv


# ==============================================================================
# 10. jp-j02-busstop-timetable (3x2 = 48x32 px, Form-Class B)
# ==============================================================================
def gen_timetable() -> Canvas:
    cv = Canvas(48, 32)
    kw = P["kawara"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    st = P["stone"]
    wh = P["white"]
    cr = P["cream"]
    gl = P["glass"]
    gr = P["green"]
    bl = P["blue"]
    rd = P["red"]
    og = P["orange"]
    fl = P["foliage"]
    sl = P["steel"]

    # Grounded bottom-right shadow (x=4..45, y=28..31)
    draw_ground_shadow(cv, 4, 28, 45, 31)

    # Heavy timber main side posts (x=5..7 and x=40..42, y=7..29) + stone plinth footings
    for px in (5, 40):
        for y in range(7, 28):
            cv.set(px, y, dw[0])
            cv.set(px + 1, y, cd[3])
            cv.set(px + 2, y, wd[2])
        # Stone plinth block (y=27..29)
        cv.hline(px, px + 2, 27, st[4])
        cv.rect(px, 28, px + 2, 29, st[3])
        cv.set(px + 2, 28, st[1])
        cv.hline(px, px + 2, 29, st[0])

    # Form-Class B Slim Glass-Enclosed Display Cabinet (x=7..40, y=8..22)
    cv.box_outline(7, 8, 40, 22, dw[1])
    cv.hline(7, 40, 22, dw[0])
    cv.vline(23, 8, 22, wd[2])  # center timber mullion
    cv.vline(24, 8, 22, dw[1])

    # Left Glass Pane (x=8..22, y=9..21): Master Bus Timetable (時刻表)
    cv.rect(8, 9, 22, 21, wh[6])
    cv.rect(8, 9, 22, 10, gr[2])  # dark emerald header bar
    for hx in (10, 12, 15, 17, 19):
        cv.set(hx, 9, wh[6])
    # Weekday (dark), Saturday (blue), Holiday (red) sub-header & hourly grid rows
    cv.hline(9, 13, 12, sl[3])
    cv.hline(15, 17, 12, bl[3])
    cv.hline(19, 21, 12, rd[3])
    for ry in (14, 16, 18, 20):
        cv.set(9, ry, sl[2])
        cv.set(11, ry, sl[3])
        cv.set(12, ry, sl[2])
        cv.set(15, ry, bl[3])
        cv.set(16, ry, bl[4])
        cv.set(19, ry, rd[3])
        cv.set(20, ry, rd[4])
    # Crisp diagonal glass reflection across left pane
    cv.line(18, 11, 13, 16, gl[6])
    cv.line(19, 11, 14, 16, wh[6])

    # Right Glass Pane (x=25..39, y=9..21): Regional Countryside Route Map (路線図)
    cv.rect(25, 9, 39, 21, cr[6])
    cv.rect(25, 9, 39, 10, bl[2])  # navy-blue route-map header bar
    for hx in (27, 30, 33, 36):
        cv.set(hx, 9, wh[6])
    # Green mountain hills & winding blue river on map background
    cv.rect(26, 11, 30, 13, fl[5])
    cv.set(28, 11, fl[4])
    cv.line(26, 19, 38, 13, bl[5])  # river
    # Branching colored bus route lines + transfer hub nodes
    cv.line(26, 17, 32, 16, rd[3])   # Red main trunk line
    cv.line(32, 16, 38, 18, rd[3])
    cv.line(32, 16, 35, 12, gr[3])   # Emerald mountain branch
    cv.line(29, 16, 31, 20, og[3])   # Orange village loop
    # Station dots & central terminal hub
    for nx, ny in [(27, 17), (35, 12), (38, 18), (31, 20)]:
        cv.set(nx, ny, wh[6])
    cv.rect(31, 15, 32, 16, P["navy"][1])
    cv.set(32, 16, wh[6])
    # Glass reflection glint on right pane
    cv.line(37, 11, 34, 14, gl[6])

    # Small Integrated Wooden Waiting Bench Underneath (x=12..35, y=23..30)
    # 3/4 horizontal wooden seat plank (y=23..26, 4px deep flat seat top + 1px front lip at y=27)
    cv.hline(12, 35, 23, wd[3])
    cv.hline(12, 35, 24, cd[4])
    cv.hline(12, 35, 25, cd[4])
    cv.hline(13, 34, 26, cd[5])  # front edge highlight
    cv.set(12, 26, cd[3])
    cv.set(35, 26, wd[3])
    cv.hline(12, 35, 27, wd[1])  # 1px front vertical thickness lip
    # Under-bench cast shadow & short sturdy legs
    cv.rect(14, 28, 33, 29, P["asphalt"][0])
    for lx in (15, 31):
        cv.vline(lx, 28, 30, cd[3])
        cv.vline(lx + 1, 28, 30, dw[0])

    # Form-Class B Top 3/4 Pitched Kawara/Copper Canopy Roof (x=2..45, y=1..7 — 7px deep 3/4 top!)
    cv.box_outline(2, 1, 45, 6, kw[0])
    # Ridge cap beam (y=1..2)
    cv.hline(3, 44, 1, kw[2])
    cv.hline(3, 44, 2, cd[4])    # warm copper/cedar ridge flashing!
    cv.hline(4, 28, 2, cd[5])
    # Sloped standing-seam slate/kawara roof plane (y=3..5)
    for y in range(3, 6):
        for x in range(3, 45):
            rib = x % 4
            if rib == 0:
                col = kw[5] if y == 3 else kw[4]
            elif rib == 1:
                col = kw[3]
            else:
                col = kw[2]
            cv.set(x, y, col)
    # Crisp 1px front eave lip (y=6) + 1px under-eave cast shadow across cabinet top (y=7)
    cv.hline(3, 44, 6, kw[4])
    cv.hline(4, 26, 6, kw[5])
    cv.hline(4, 43, 7, dw[0])

    return cv


SPRITES = [
    ("jp-j02-busstop-rust-pole", "1x3 (16x48) C", gen_rust_pole),
    ("jp-j02-busstop-new-pole", "1x3 (16x48) C", gen_new_pole),
    ("jp-j02-busstop-totoro-hut", "3x3 (48x48) A", gen_totoro_hut),
    ("jp-j02-busstop-tin-bench", "3x3 (48x48) A", gen_tin_bench),
    ("jp-j02-busstop-rainy-umb", "3x3 (48x48) A", gen_rainy_umb),
    ("jp-j02-busstop-snow-hut", "3x3 (48x48) A", gen_snow_hut),
    ("jp-j02-busstop-bent-dead", "2x3 (32x48) C", gen_bent_dead),
    ("jp-j02-busstop-overgrown", "3x3 (48x48) A", gen_overgrown),
    ("jp-j02-busstop-night-lit", "3x3 (48x48) A", gen_night_lit),
    ("jp-j02-busstop-timetable", "3x2 (48x32) B", gen_timetable),
]


def build_preview_4x(rendered: list[tuple[str, str, Image.Image]]) -> None:
    """Create a labeled 4x nearest-neighbor QA contact sheet on a neutral dark checkerboard."""
    cols = 5
    rows = 2
    cell_w = 240
    cell_h = 256
    pad = 16
    header_h = 40
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 32, 42, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 12),
        "J02 j02_b03 - Japanese Rural Bus Stops (Basutei 10 Variants) - 4x Nearest-Neighbor QA",
        fill=(235, 238, 245, 255),
        font=font,
    )

    for idx, (name, meta, img) in enumerate(rendered):
        c = idx % cols
        r = idx // cols
        cx0 = pad + c * cell_w
        cy0 = header_h + pad + r * cell_h

        # Card box
        draw.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 5, cy0 + cell_h - 5],
            fill=(42, 45, 58, 255),
            outline=(76, 82, 102, 255),
        )

        # Checkerboard stage for 4x sprite
        up_w, up_h = img.width * 4, img.height * 4
        sx0 = cx0 + (cell_w - up_w) // 2
        sy0 = cy0 + 14 + (192 - up_h) // 2

        chk = 8
        for yy in range(0, up_h, chk):
            for xx in range(0, up_w, chk):
                cc = (56, 60, 74, 255) if ((xx // chk + yy // chk) % 2 == 0) else (48, 52, 66, 255)
                draw.rectangle(
                    [sx0 + xx, sy0 + yy, min(sx0 + up_w - 1, sx0 + xx + chk - 1), min(sy0 + up_h - 1, sy0 + yy + chk - 1)],
                    fill=cc,
                )

        # 16px*4 = 64px tile grid overlay border
        up_img = img.resize((up_w, up_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(up_img, (sx0, sy0))
        draw.rectangle([sx0 - 1, sy0 - 1, sx0 + up_w, sy0 + up_h], outline=(98, 106, 130, 255))

        # Labels
        short_name = name.replace("jp-j02-busstop-", "")
        draw.text((cx0 + 12, cy0 + cell_h - 40), f"{idx + 1}. {short_name}", fill=(242, 244, 250, 255), font=font)
        draw.text((cx0 + 12, cy0 + cell_h - 24), f"{name} [{meta}]", fill=(168, 178, 200, 255), font=font)

    sheet.save(PREVIEW_PATH, "PNG")


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {
        (c[0], c[1], c[2])
        for cols in P.values()
        for c in cols
    }

    rendered: list[tuple[str, str, Image.Image]] = []
    for name, meta, fn in SPRITES:
        cv = fn()
        # Self-audit palette, binary alpha, pure black before writing
        for y in range(cv.h):
            for x in range(cv.w):
                r, g, b, a = cv.get(x, y)
                assert a in (0, 255), f"{name}: non-binary alpha {a} at ({x},{y})"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"{name}: pure black at ({x},{y})"
                    assert (r, g, b) in allowed_rgbs, f"{name}: off-palette RGB {(r,g,b)} at ({x},{y})"
        out_path = PIECES_DIR / f"{name}.png"
        cv.save(out_path)
        rendered.append((name, meta, cv.img))
        print(f"Wrote {out_path.name} ({cv.w}x{cv.h})")

    build_preview_4x(rendered)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
