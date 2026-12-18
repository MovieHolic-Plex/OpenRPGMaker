#!/usr/bin/env python3
"""
1-Pass Pixel-Art Generator for J03 (j03_shrine_temple_jizo) — Batch j03_b07:
Shrine Night Lanterns, Chochin Racks, Kagaribi Watchfire, Bonbori, Bamboo Candles & Rest Area (10 sprites)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - Binary alpha only (0 or 255), av = 0
  - Zero pure black (#000000 = 0px), pv = 0
  - Material-native dark outlines from fable-city ramps
  - Authentic 3/4 top-down RPG orthographic perspective (Class A & Class C)
  - Clean transparent alpha=0 center walk-through archway under jp-j03-lantern-string-arch
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent
PIECES_DIR = OUT_DIR / "pieces"
PREVIEW_PATH = OUT_DIR / "preview_4x.png"


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int, int]] = set()
    for k, hex_list in data["ramps"].items():
        cols = [hex_to_rgba(h) for h in hex_list]
        ramps[k] = cols
        for c in cols:
            assert c[:3] != (0, 0, 0), f"Pure black found in ramp {k}"
            allowed.add(c)
    return ramps, allowed


P, ALLOWED_RGBA = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col != TRANSPARENT:
                assert col in ALLOWED_RGBA, f"Color {col} not in fable-city.json!"
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


def hnoise(x: int, y: int, seed: int = 17) -> int:
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return (n & 0x7FFFFFFF) % 1000


# ---------------------------------------------------------------------------
# Shared helper: Chochin paper lantern (7px wide x 9px body + hook/tassel)
# ---------------------------------------------------------------------------

def draw_chochin_7x9(
    cv: Canvas,
    x0: int,
    y_hook: int,
    mode: str,
    variant: int,
) -> None:
    """
    Draws a plump 7px-wide x 9px-tall cylindrical/oval Japanese chochin dedication lantern:
      - y_hook: 1px cord/hook attaching to horizontal crossbar
      - y_hook + 1: 5px black lacquer top rim (kuro)
      - y_hook + 2 .. y_hook + 7: 6px paper body (5px shoulder/bottom, 7px plump middle)
      - y_hook + 8: 5px black lacquer bottom cap
      - y_hook + 9: 1px bottom cord/tassel
    mode: "lit" (warm glowing night paper) or "day" (crisp unlit daytime paper)
    variant: 0 = cream/white dedication lantern, 1 = vermilion dedication lantern
    """
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    cm = P["cream"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    ak = P["aka"]
    ch = P["cha"]

    # Hook to rail
    cv.set(x0 + 3, y_hook, kr[2] if mode == "day" else og[3])

    # Top black-lacquer rim (y_hook + 1)
    cv.hline(x0 + 1, x0 + 5, y_hook + 1, kr[1])
    cv.set(x0 + 2, y_hook + 1, kr[3])
    cv.set(x0 + 5, y_hook + 1, kr[0])

    # Paper body rows dy = 0..5 -> y = y_hook + 2 + dy
    for dy in range(6):
        y = y_hook + 2 + dy
        narrow = dy in (0, 5)
        lx = x0 + 1 if narrow else x0
        rx = x0 + 5 if narrow else x0 + 6

        for x in range(lx, rx + 1):
            dx = x - x0  # 0..6
            if mode == "lit":
                if variant == 0:
                    # Warm glowing cream-gold dedication chochin with red top/bottom shoulder trim
                    if dy in (0, 5):
                        col = rd[4] if dx <= 3 else (rd[3] if dx == 4 else rd[2])
                    else:
                        if dx in (0, 6):
                            col = og[3] if dy != 3 else og[4]
                        elif dx in (1, 5):
                            col = yl[4] if dy == 3 else yl[5]
                        else:
                            # Blazing warm cream-white candle heart
                            col = wh[6] if (dx == 3 and dy in (2, 3)) else cm[6]
                        # Subtle warm bamboo horizontal rib at dy == 3
                        if dy == 3 and dx in (1, 5):
                            col = og[4]
                else:
                    # Glowing vermilion-amber dedication chochin
                    if dx in (0, 6):
                        col = rd[2] if dy in (1, 4) else rd[3]
                    elif dx in (1, 5):
                        col = rd[4] if dy in (0, 5) else og[4]
                    else:
                        # Bright warm orange-gold illuminated core inside red paper
                        if dx == 3 and dy in (2, 3):
                            col = yl[5]
                        elif dy in (0, 5):
                            col = rd[4]
                        else:
                            col = og[5]
            else:
                # Crisp UNLIT daytime paper chochin (top-left sunlight, zero inner glow)
                if variant == 0:
                    # Crisp white washi paper with bold vermilion shoulder bands
                    if dy == 0:
                        col = rd[4] if dx <= 3 else rd[2]
                    elif dy == 5:
                        col = rd[3] if dx <= 3 else rd[1]
                    else:
                        if dx == 0:
                            col = cw[3]
                        elif dx in (1, 2):
                            col = wh[6] if dy != 3 else cw[4]
                        elif dx in (3, 4):
                            col = wh[5] if dy != 3 else cw[3]
                        elif dx == 5:
                            col = cw[3] if dy != 3 else cw[2]
                        else:
                            col = cw[1]
                else:
                    # Crisp unlit vermilion paper chochin
                    if dx == 0:
                        col = rd[2]
                    elif dx in (1, 2):
                        col = ak[5] if dy in (1, 2) else rd[4]
                    elif dx in (3, 4):
                        col = rd[3] if dy != 3 else rd[2]
                    elif dx == 5:
                        col = rd[2]
                    else:
                        col = rd[0]
            cv.set(x, y, col)

    # Calligraphy & shrine crest details down center column (x0 + 3)
    if mode == "lit":
        if variant == 0:
            # Dark sumi-ink dedication kanji ticks silhouetted against warm glow
            cv.set(x0 + 3, y_hook + 3, ch[2])
            cv.set(x0 + 3, y_hook + 4, ch[1])
            cv.set(x0 + 3, y_hook + 6, ch[2])
            cv.set(x0 + 2, y_hook + 4, rd[4])  # tiny red shrine seal
        else:
            # Crisp glowing pale-cream shrine crest / kanji on lit vermilion lantern
            cv.set(x0 + 3, y_hook + 3, cm[6])
            cv.set(x0 + 3, y_hook + 5, cm[6])
            cv.set(x0 + 2, y_hook + 4, yl[5])
            cv.set(x0 + 4, y_hook + 4, yl[5])
    else:
        if variant == 0:
            # Crisp black-ink dedication kanji + red stamp on unlit white paper
            cv.set(x0 + 3, y_hook + 3, kr[1])
            cv.set(x0 + 3, y_hook + 4, kr[2])
            cv.set(x0 + 3, y_hook + 5, kr[1])
            cv.set(x0 + 2, y_hook + 5, rd[3])
        else:
            # Crisp white brush lettering + black crest outline on unlit vermilion paper
            cv.set(x0 + 3, y_hook + 3, wh[6])
            cv.set(x0 + 3, y_hook + 5, wh[5])
            cv.set(x0 + 2, y_hook + 4, wh[6])
            cv.set(x0 + 4, y_hook + 4, cw[4])

    # Bottom black-lacquer cap (y_hook + 8) + hanging cord tassel (y_hook + 9)
    cv.hline(x0 + 1, x0 + 5, y_hook + 8, kr[1])
    cv.set(x0 + 2, y_hook + 8, kr[2])
    cv.set(x0 + 5, y_hook + 8, kr[0])
    cv.set(x0 + 3, y_hook + 9, og[4] if mode == "lit" else rd[3])


# ---------------------------------------------------------------------------
# 1. jp-j03-chochin-rack-lit (48x32, 3x2, Class C)
# ---------------------------------------------------------------------------

def gen_chochin_rack_lit() -> None:
    """
    Festive night-time Japanese shrine timber frame hanging two glowing rows
    of warm cream-and-vermilion paper chochin dedication lanterns (48x32, 3x2, Class C).
    """
    cv = Canvas(48, 32)
    kw = P["kawara"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    og = P["orange"]
    yl = P["yellow"]
    ch = P["cha"]
    ap = P["asphalt"]
    kr = P["kuro"]

    # 1. Ground contact shadows & 3/4 T-sleeper wooden base feet (Class C front/back offset)
    # Left foot: rear projection (x=1..4, y=26..28), front projection (x=3..8, y=28..30)
    cv.hline(2, 9, 31, ap[1])
    cv.hline(39, 46, 31, ap[1])
    # Subtle ground shadow bar under bottom lantern row
    cv.hline(9, 38, 30, ap[1])

    # Rear darker sleeper ends (higher Y = further back in 3/4)
    cv.rect(1, 26, 3, 28, dw[2])
    cv.hline(1, 3, 26, dw[3])
    cv.vline(1, 26, 28, dw[0])

    cv.rect(44, 26, 46, 28, dw[1])
    cv.hline(44, 46, 26, dw[2])
    cv.vline(46, 26, 28, dw[0])

    # 2. Sturdy Dark-Cedar Timber Posts (x=3..6 and x=41..44, y=6..28) warmed by inner lantern glow
    for y in range(6, 29):
        # Left post (lit warmly on right inner face x=6!)
        cv.set(3, y, dw[0])
        cv.set(4, y, wd[2])
        cv.set(5, y, wd[4] if y % 5 != 0 else wd[3])
        cv.set(6, y, cd[5] if (8 <= y <= 26) else wd[3])

        # Right post (lit warmly on left inner face x=41!)
        cv.set(41, y, cd[5] if (8 <= y <= 26) else wd[3])
        cv.set(42, y, wd[3] if y % 5 != 0 else wd[2])
        cv.set(43, y, dw[2])
        cv.set(44, y, dw[0])

    # Iron corner L-brackets at upper joints
    for bx in (5, 6, 41, 42):
        cv.set(bx, 7, kr[2])
        cv.set(bx, 18, kr[2])

    # Front T-sleeper foot blocks (forward & warm-lit on top!)
    for fx0, fx1 in [(3, 8), (39, 44)]:
        cv.hline(fx0, fx1, 27, dw[1])
        cv.hline(fx0, fx1, 28, cd[4])       # warm lantern reflection on sleeper top!
        cv.set((fx0 + fx1) // 2, 28, og[3])
        cv.hline(fx0, fx1, 29, wd[2])
        cv.hline(fx0, fx1, 30, dw[0])
        cv.vline(fx0, 28, 30, dw[1])
        cv.vline(fx1, 28, 30, dw[0])

    # 3. Upper & Middle Horizontal Cedar Crossbars (y=6 and y=17)
    cv.hline(6, 41, 6, cd[4])
    cv.hline(7, 40, 7, dw[2])
    cv.hline(6, 41, 17, cd[4])
    cv.hline(7, 40, 18, dw[2])
    # Warm golden light bounce along middle crossbar top from upper lanterns
    for lx in (10, 11, 18, 19, 26, 27, 34, 35):
        cv.set(lx, 17, yl[4])

    # 4. Slim 3/4 Dark Kawara Pitched Canopy Roof (x=1..46, y=1..5)
    cv.hline(3, 44, 1, kw[0])               # north roof edge
    cv.hline(2, 45, 2, kw[3])               # upper tile slope
    cv.hline(2, 45, 3, kw[5])               # ridge highlight
    cv.hline(1, 46, 4, kw[2])               # lower front slope
    cv.hline(1, 46, 5, kw[0])               # front eave rim
    # Vertical tile seam ticks & warm upward amber glow along front eave rim!
    for tx in range(4, 45, 4):
        cv.set(tx, 2, kw[4])
        cv.set(tx, 4, kw[1])
    for gx in (10, 11, 12, 18, 19, 20, 26, 27, 28, 34, 35, 36):
        cv.set(gx, 5, ch[3])

    # 5. Two Glowing Rows of 4 Chochin Dedication Lanterns (x0 = 8, 16, 24, 32)
    xs = [8, 16, 24, 32]
    for col_idx, lx0 in enumerate(xs):
        # Top row (y_hook = 7 -> y = 7..16)
        draw_chochin_7x9(cv, lx0, 7, mode="lit", variant=(col_idx % 2))
        # Bottom row (y_hook = 18 -> y = 18..27), staggered variant for festive checkerboard!
        draw_chochin_7x9(cv, lx0, 18, mode="lit", variant=((col_idx + 1) % 2))

    cv.save("jp-j03-chochin-rack-lit")


# ---------------------------------------------------------------------------
# 2. jp-j03-chochin-rack-day (48x32, 3x2, Class C)
# ---------------------------------------------------------------------------

def gen_chochin_rack_day() -> None:
    """
    Daytime wooden shrine lantern stand hanging crisp unlit white and vermilion
    paper chochin lanterns under a slim cedar-shingle roof (48x32, 3x2, Class C).
    """
    cv = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    st = P["stone"]
    ib = P["ibushi"]
    wh = P["white"]
    kr = P["kuro"]
    ap = P["asphalt"]
    sw = P["straw"]

    # 1. Ground contact shadow & Carved Grey Granite Plinth Bases (Class C 3/4 blocks)
    cv.hline(2, 8, 31, ap[1])
    cv.hline(40, 46, 31, ap[1])
    cv.hline(9, 39, 30, ap[1])

    # Rear wood brace feet behind granite plinths (y=25..27)
    cv.rect(1, 25, 3, 27, wd[2])
    cv.vline(1, 25, 27, dw[1])
    cv.rect(44, 25, 46, 27, wd[1])
    cv.vline(46, 25, 27, dw[0])

    # 2. Sunlit Natural Cedar Side Posts (x=3..6 and x=41..44, y=6..27)
    for y in range(6, 28):
        # Left post: top-left sunlight hits x=4..5
        cv.set(3, y, dw[1])
        cv.set(4, y, cd[5] if y % 6 != 0 else cd[4])
        cv.set(5, y, cd[4])
        cv.set(6, y, wd[3])

        # Right post
        cv.set(41, y, dw[1])
        cv.set(42, y, cd[4] if y % 6 != 0 else cd[3])
        cv.set(43, y, wd[3])
        cv.set(44, y, dw[0])

    # Carved granite foundation blocks (礎石, x=2..7 and x=40..45, y=27..30)
    for px0, px1 in [(2, 7), (40, 45)]:
        cv.hline(px0, px1, 27, st[1])
        cv.hline(px0, px1, 28, ib[7])       # sunlit 3/4 granite top
        cv.set(px0, 28, st[2])
        cv.set(px1, 28, st[1])
        cv.hline(px0, px1, 29, st[4])       # granite front vertical face
        cv.set(px0 + 1, 29, st[5])
        cv.hline(px0, px1, 30, st[1])

    # 3. Daylight Cedar Crossbars (y=6 and y=17)
    cv.hline(6, 41, 6, cd[5])
    cv.hline(7, 40, 7, wd[2])
    cv.hline(6, 41, 17, cd[5])
    cv.hline(7, 40, 18, wd[3])
    for bx in (6, 41):
        cv.set(bx, 7, kr[2])
        cv.set(bx, 18, kr[2])

    # 4. Slim Weathered Cedar-Shingle Roof (檜皮葺/柿葺, x=1..46, y=1..5)
    cv.hline(3, 44, 1, dw[1])               # north back edge
    cv.hline(2, 45, 2, sw[4])               # sunlit wooden ridge batten
    cv.hline(2, 45, 3, cd[5])               # upper cedar shingle course
    cv.hline(1, 46, 4, cd[3])               # lower shingle course
    cv.hline(1, 46, 5, dw[1])               # crisp shingle eave rim
    # Vertical cedar shingle lap joints & brass ridge pins
    for sx in range(3, 45, 3):
        cv.set(sx, 3, wd[3])
        cv.set(sx + 1, 4, wd[2])
    for rx in (8, 19, 28, 39):
        cv.set(rx, 2, wh[5])

    # 5. Two Crisp Unlit Daytime Rows of White & Vermilion Chochin Lanterns
    xs = [8, 16, 24, 32]
    for col_idx, lx0 in enumerate(xs):
        draw_chochin_7x9(cv, lx0, 7, mode="day", variant=(col_idx % 2))
        draw_chochin_7x9(cv, lx0, 18, mode="day", variant=((col_idx + 1) % 2))

    cv.save("jp-j03-chochin-rack-day")


# ---------------------------------------------------------------------------
# 3. jp-j03-kagaribi-brazier (32x32, 2x2, Class C)
# ---------------------------------------------------------------------------

def gen_kagaribi_brazier() -> None:
    """
    Dramatic tall three-legged black-iron Japanese shrine watchfire brazier basket
    (篝火 kagaribi, 32x32, 2x2, Class C) blazing bright warm-orange firewood flames.
    """
    cv = Canvas(32, 32)
    kr = P["kuro"]
    st = P["stone"]
    pv = P["pavement"]
    dw = P["darkwood"]
    wd = P["wood"]
    ch = P["cha"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    cm = P["cream"]
    wh = P["white"]
    ap = P["asphalt"]

    # 1. Ground contact shadow & Low Stone/Iron Ash Pad beneath tripod (x=7..24, y=26..30)
    cv.hline(6, 25, 30, ap[1])
    cv.hline(8, 23, 29, ap[1])

    # Circular 3/4 ash hearth plate on ground (x=10..21, y=26..29)
    cv.hline(12, 19, 26, pv[1])
    cv.hline(10, 21, 27, pv[3])
    cv.hline(10, 21, 28, pv[2])
    cv.hline(11, 20, 29, pv[0])
    # Warm fallen grey wood-ash & tiny glowing red-orange sparks on the ash plate!
    for ax, ay, ac in [
        (13, 27, st[5]), (14, 27, og[4]), (17, 27, st[4]),
        (12, 28, rd[3]), (16, 28, st[5]), (18, 28, rd[4]),
    ]:
        cv.set(ax, ay, ac)

    # 2. Tripod Wrought-Iron Legs (Class C: rear leg higher/darker, two splayed front legs lower/brighter)
    # Rear center leg (x=15..16, y=20..26 — lands at back of hearth pad)
    for y in range(20, 27):
        cv.set(15, y, kr[2] if y < 23 else kr[1])
        cv.set(16, y, kr[0])

    # Stabilizer horizontal iron ring linking the 3 legs at y=24..25
    cv.hline(10, 21, 24, kr[2])
    cv.hline(11, 20, 25, kr[3])
    cv.set(15, 25, ch[3])                   # warm firelight glint on front iron ring!
    cv.set(16, 25, ch[3])

    # Front-left splayed wrought-iron leg (from x=12..13, y=20 out to scrolled foot x=6..8, y=29..30)
    for step in range(10):
        ly = 20 + step
        lx = 13 - (step * 6) // 9
        cv.set(lx - 1, ly, kr[1])
        cv.set(lx, ly, kr[3] if step < 5 else kr[2])
        if step <= 3:
            cv.set(lx + 1, ly, ch[3])       # warm downward firelight reflection on inner leg edge
        else:
            cv.set(lx + 1, ly, kr[0])
    # Scrolled front-left iron foot
    cv.hline(5, 8, 29, kr[2])
    cv.set(5, 28, kr[3])
    cv.hline(5, 8, 30, kr[0])

    # Front-right splayed wrought-iron leg (from x=18..19, y=20 out to scrolled foot x=23..26, y=29..30)
    for step in range(10):
        ry = 20 + step
        rx = 18 + (step * 6) // 9
        if step <= 3:
            cv.set(rx - 1, ry, ch[3])       # warm inner firelight edge
        else:
            cv.set(rx - 1, ry, kr[2])
        cv.set(rx, ry, kr[2] if step < 5 else kr[1])
        cv.set(rx + 1, ry, kr[0])
    # Scrolled front-right iron foot
    cv.hline(23, 26, 29, kr[2])
    cv.set(26, 28, kr[2])
    cv.hline(23, 26, 30, kr[0])

    # Central heavy forged iron collar hub (x=12..19, y=18..20)
    cv.rect(12, 18, 19, 20, kr[1])
    cv.hline(13, 18, 18, ch[4])             # hot orange-bronze glow from coals right above!
    cv.hline(12, 19, 19, kr[3])
    cv.set(12, 19, kr[1])
    cv.set(19, 19, kr[0])

    # 3. Back Upper Iron Rim of Flared Brazier Basket (x=7..24, y=11..12)
    cv.hline(9, 22, 11, kr[2])
    cv.set(7, 12, kr[2])
    cv.set(8, 12, kr[3])
    cv.set(23, 12, kr[2])
    cv.set(24, 12, kr[1])

    # 4. Criss-Crossed Charred Cedar Firewood Logs & Incandescent Coal Bed (x=8..23, y=11..17)
    for y in range(12, 18):
        indent = (y - 12) // 2
        x0 = 8 + indent
        x1 = 23 - indent
        for x in range(x0, x1 + 1):
            # Glowing coals at heart, charred logs at sides
            dist = abs(x - 15.5)
            if dist < 3.2 and y <= 15:
                col = yl[5] if (x + y) % 2 == 0 else og[5]
            elif dist < 5.2:
                col = og[4] if (x + y) % 3 != 0 else rd[4]
            else:
                col = dw[1] if (x + y) % 2 == 0 else rd[2]
            cv.set(x, y, col)

    # Diagonal protruding charred split-firewood log ends sticking out left & right of basket rim!
    for lx, ly, lc in [
        (7, 11, dw[2]), (8, 11, wd[3]), (8, 12, og[4]), (9, 12, rd[4]),
        (23, 11, wd[2]), (24, 11, dw[1]), (22, 12, og[4]), (23, 12, dw[2]),
        (10, 13, dw[1]), (11, 13, wd[2]), (20, 13, dw[1]), (21, 13, rd[3]),
    ]:
        cv.set(lx, ly, lc)

    # 5. Blazing Multi-Tongued Watchfire Flames (y=1..13, x=8..23)
    # Sculpted pixel-art flame silhouette rows (zero blurry gradients, crisp licking tongues!)
    flame_rows: dict[int, list[tuple[int, tuple[int, int, int, int]]]] = {
        1: [(15, og[4])],
        2: [(15, yl[5]), (16, og[4]), (19, rd[4])],
        3: [(11, rd[4]), (14, og[4]), (15, yl[5]), (16, og[5]), (19, og[4]), (20, rd[3])],
        4: [(11, og[4]), (12, rd[4]), (14, og[5]), (15, yl[5]), (16, yl[4]), (17, rd[4]), (19, og[5]), (20, og[3])],
        5: [
            (10, rd[3]), (11, og[5]), (12, og[4]),
            (14, yl[4]), (15, cm[6]), (16, yl[5]), (17, og[4]),
            (19, yl[4]), (20, og[4]), (21, rd[3]),
        ],
        6: [
            (9, rd[3]), (10, og[4]), (11, yl[4]), (12, og[5]), (13, rd[4]),
            (14, yl[5]), (15, cm[6]), (16, yl[5]), (17, og[5]), (18, og[4]),
            (19, yl[5]), (20, og[4]), (21, rd[4]),
        ],
        7: [
            (9, rd[4]), (10, og[4]), (11, yl[5]), (12, yl[4]), (13, og[5]),
            (14, cm[6]), (15, wh[6]), (16, cm[6]), (17, yl[5]), (18, og[5]),
            (19, yl[5]), (20, og[5]), (21, og[3]), (22, rd[3]),
        ],
        8: [
            (8, rd[3]), (9, og[4]), (10, og[5]), (11, yl[5]), (12, cm[6]), (13, yl[5]),
            (14, cm[6]), (15, wh[6]), (16, wh[6]), (17, cm[6]), (18, yl[5]),
            (19, yl[5]), (20, og[5]), (21, og[4]), (22, rd[3]),
        ],
        9: [
            (8, rd[4]), (9, og[4]), (10, yl[4]), (11, yl[5]), (12, cm[6]), (13, wh[6]),
            (14, wh[6]), (15, wh[6]), (16, cm[6]), (17, cm[6]), (18, yl[5]),
            (19, yl[4]), (20, og[5]), (21, og[4]), (22, rd[4]),
        ],
        10: [
            (8, rd[3]), (9, og[4]), (10, og[5]), (11, yl[5]), (12, cm[6]), (13, wh[6]),
            (14, wh[6]), (15, cm[6]), (16, wh[6]), (17, cm[6]), (18, yl[5]),
            (19, og[5]), (20, og[4]), (21, rd[4]), (22, rd[3]),
        ],
        11: [
            (9, rd[4]), (10, og[4]), (11, yl[4]), (12, yl[5]), (13, cm[6]),
            (14, wh[6]), (15, cm[6]), (16, cm[6]), (17, yl[5]), (18, yl[4]),
            (19, og[5]), (20, og[4]), (21, rd[3]),
        ],
    }
    for fy, pts in flame_rows.items():
        for fx, fc in pts:
            cv.set(fx, fy, fc)

    # Floating bright ember sparks rising around the watchfire
    for sx, sy, sc in [
        (12, 1, og[4]),
        (18, 0, rd[4]),
        (9, 4, og[4]),
        (22, 3, yl[4]),
        (23, 6, rd[4]),
    ]:
        if sy >= 1:
            cv.set(sx, sy, sc)
    cv.set(18, 1, yl[5])

    # 6. Foreground Wrought-Iron Basket Hoop & Tapered Vertical Cage Ribs (in front of coals!)
    # Front curved 3/4 upper basket hoop: y=12 at sides (x=6..7, 24..25), y=13..14 across front!
    cv.set(6, 12, kr[1])
    cv.set(7, 13, kr[2])
    cv.set(8, 13, ch[4])
    cv.set(25, 12, kr[0])
    cv.set(24, 13, kr[1])
    cv.set(23, 13, ch[3])
    for x in range(9, 23):
        cv.set(x, 14, kr[1])
        # Bright hot-metal inner top bevel catching the fire above!
        if x in (10, 11, 14, 15, 16, 17, 20, 21):
            cv.set(x, 13, ch[4] if 13 <= x <= 18 else ch[3])

    # Tapered vertical iron cage bars converging down from front hoop (y=14) to collar (y=18)
    rib_specs = [
        [(6, 13), (7, 14), (8, 15), (9, 16), (11, 17)],
        [(10, 14), (11, 15), (11, 16), (12, 17)],
        [(14, 14), (14, 15), (14, 16), (14, 17)],
        [(17, 14), (17, 15), (17, 16), (17, 17)],
        [(21, 14), (20, 15), (20, 16), (19, 17)],
        [(25, 13), (24, 14), (23, 15), (22, 16), (20, 17)],
    ]
    for rib in rib_specs:
        for rx, ry in rib:
            cv.set(rx, ry, kr[1] if rx < 20 else kr[0])

    # Mid-basket horizontal iron band at y=16
    cv.hline(9, 22, 16, kr[2])
    cv.set(9, 16, kr[1])
    cv.set(22, 16, kr[0])

    cv.save("jp-j03-kagaribi-brazier")


# ---------------------------------------------------------------------------
# 4. jp-j03-andon-wood-lit (16x32, 1x2, Class A)
# ---------------------------------------------------------------------------

def gen_andon_wood_lit() -> None:
    """
    Refined cedar-framed Japanese shrine pathway pedestal lantern (行灯 andon, 16x32, 1x2, Class A)
    glowing warm golden paper panels under a dark mini hip roof.
    - Class A 3/4 geometry: 6px visible 3/4 pitched hip roof top (y=3..8) + 1px front eave rim (y=9)
    - Warm glowing golden-cream shoji lattice paper panels (y=10..20)
    - Cedar shelf collar + wooden pedestal stand + 3/4 carved granite base plinth
    """
    cv = Canvas(16, 32)
    kw = P["kawara"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    st = P["stone"]
    ib = P["ibushi"]
    cm = P["cream"]
    wh = P["white"]
    yl = P["yellow"]
    og = P["orange"]
    ch = P["cha"]
    ap = P["asphalt"]

    # Ground contact shadow (y=31)
    cv.hline(2, 14, 31, ap[1])

    # 1. Carved Granite 3/4 Plinth Base (x=2..13, y=27..30)
    cv.hline(2, 13, 27, st[1])              # back granite edge
    cv.hline(2, 13, 28, ib[6])              # flat 3/4 stone top plane
    # Warm golden candle-glow reflection on center of stone top!
    cv.hline(5, 10, 28, cm[4])
    cv.set(2, 28, st[2])
    cv.set(13, 28, st[1])
    cv.hline(2, 13, 29, st[4])              # vertical stone front face
    cv.hline(3, 8, 29, st[5])
    cv.hline(2, 13, 30, st[0])              # bottom outline

    # 2. Cedar Pedestal Legs & Lower Drip-Shelf Collar (y=21..27)
    cv.hline(2, 13, 21, cd[5])              # sunlit/glow-lit protruding cedar tray lip
    cv.set(2, 21, dw[1])
    cv.set(13, 21, dw[0])
    cv.hline(2, 13, 22, wd[2])              # collar front thickness
    cv.set(2, 22, dw[1])
    cv.set(13, 22, dw[0])

    # Twin stout cedar pedestal legs (x=4..5 and x=10..11, y=23..27) + recessed dark stretcher panel
    for y in range(23, 28):
        cv.set(3, y, dw[1])
        cv.set(4, y, cd[4])
        cv.set(5, y, wd[3])
        cv.set(10, y, wd[3])
        cv.set(11, y, wd[2])
        cv.set(12, y, dw[0])
    # Cross-rail & recessed open space with warm inner reflection
    cv.hline(6, 9, 23, dw[1])
    cv.hline(6, 9, 25, wd[3])
    cv.hline(6, 9, 26, dw[1])

    # 3. Glowing Cedar-Framed Paper Firebox (x=3..12, y=10..20)
    for y in range(10, 21):
        # Outer cedar corner posts (x=3, x=12)
        cv.set(3, y, wd[3] if y > 10 else dw[1])
        cv.set(12, y, dw[1] if y > 10 else dw[0])

    # Warm glowing golden washi paper panel (x=4..11, y=10..19)
    for y in range(10, 20):
        for x in range(4, 12):
            if y == 10:
                # Subtle eave shadow warming into amber at top of paper
                col = og[3] if x in (4, 11) else og[4]
            elif x in (4, 11) or y == 19:
                col = og[4] if y in (11, 19) else yl[4]
            elif 6 <= x <= 9 and 14 <= y <= 17:
                # Blazing inner candle flame core behind paper!
                col = wh[6] if (x in (7, 8) and y in (15, 16)) else cm[6]
            else:
                col = yl[5]
            cv.set(x, y, col)

    # Delicate cedar kumiko lattice crossbars across the glowing paper!
    cv.hline(4, 11, 13, ch[4])
    cv.hline(4, 11, 17, ch[4])
    for y in range(10, 20):
        if y not in (15, 16):
            cv.set(7, y, ch[4])
        else:
            cv.set(7, y, og[4])             # bright candle heart shines warmly over thin wooden mullion!
    cv.hline(3, 12, 20, wd[3])              # bottom firebox sill
    cv.set(12, 20, dw[0])

    # 4. Mini Dark-Kawara 3/4 Hip Roof (x=1..14, y=2..9 — 7px tall 3/4 roof + brass giboshi finial!)
    # Brass finial knob (y=2)
    cv.set(7, 2, wh[6])
    cv.set(8, 2, yl[4])

    # Sculpted 3/4 pyramidal hip roof plane (y=3..8)
    roof_spans = [
        (3, 5, 10),
        (4, 4, 11),
        (5, 3, 12),
        (6, 2, 13),
        (7, 1, 14),
        (8, 1, 14),
    ]
    for ry, rx0, rx1 in roof_spans:
        for x in range(rx0, rx1 + 1):
            if ry == 3:
                col = kw[1] if x in (rx0, rx1) else kw[5]
            elif x == rx0:
                col = kw[1]
            elif x == rx1:
                col = kw[0]
            elif x == rx0 + 1 or x == rx1 - 1:
                # Diagonal hip-ridge tiles catching moonlight!
                col = kw[6] if x < 8 else kw[4]
            else:
                # Left-center roof slope lit, right side shaded, vertical tile ribs
                if x <= 7:
                    col = kw[5] if (x % 2 == 0) else kw[4]
                else:
                    col = kw[3] if (x % 2 == 0) else kw[2]
            cv.set(x, ry, col)

    # Crisp 1px front overhanging eave fascia rim (y=9) catching warm upward lantern bounce!
    cv.hline(1, 14, 9, kw[0])
    cv.hline(4, 11, 9, ch[3])
    cv.hline(6, 9, 9, ch[4])

    cv.save("jp-j03-andon-wood-lit")


# ---------------------------------------------------------------------------
# 5. jp-j03-lantern-string-arch (64x48, 4x3, Class C)
# ---------------------------------------------------------------------------

def draw_arch_mini_chochin(cv: Canvas, cx: int, y_cord: int, is_red: bool) -> None:
    """
    Draws a 5px-wide x 8px-tall glowing festival paper chochin suspended from y_cord:
      - y_cord + 1: 1px hanger thread
      - y_cord + 2: 3px black lacquer top collar
      - y_cord + 3 .. y_cord + 7: 5px plump glowing paper lantern body (width 5px: cx-2..cx+2)
      - y_cord + 8: 3px black lacquer bottom cap
    Note: max y = y_cord + 8. Since max y_cord at arch center is 12, max y <= 20,
    preserving 100% transparent alpha=0 walk-through space across x=11..52, y=21..47!
    """
    kr = P["kuro"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    cm = P["cream"]
    wh = P["white"]
    ch = P["cha"]

    cv.set(cx, y_cord + 1, kr[2])
    cv.hline(cx - 1, cx + 1, y_cord + 2, kr[1])
    cv.set(cx - 1, y_cord + 2, kr[3])

    for dy in range(5):
        y = y_cord + 3 + dy
        narrow = dy in (0, 4)
        x0 = cx - 1 if narrow else cx - 2
        x1 = cx + 1 if narrow else cx + 2
        for x in range(x0, x1 + 1):
            dx = x - cx
            if is_red:
                # Glowing vermilion festival lantern
                if abs(dx) == 2:
                    col = rd[3] if dy == 2 else rd[2]
                elif abs(dx) == 1:
                    col = rd[4] if narrow else og[4]
                else:
                    col = yl[5] if dy in (1, 2, 3) else og[5]
            else:
                # Glowing warm-white & red-trimmed festival lantern
                if dy in (0, 4):
                    col = rd[4] if dx <= 0 else rd[3]
                elif abs(dx) == 2:
                    col = og[4]
                elif abs(dx) == 1:
                    col = yl[5] if dy != 2 else cm[6]
                else:
                    col = wh[6] if dy == 2 else cm[6]
            cv.set(x, y, col)

    # Crisp micro calligraphy / shrine crest dot in center
    if is_red:
        cv.set(cx, y_cord + 5, wh[6])
    else:
        cv.set(cx, y_cord + 5, ch[2])

    cv.hline(cx - 1, cx + 1, y_cord + 8, kr[1])
    cv.set(cx, y_cord + 8, og[4])


def gen_lantern_string_arch() -> None:
    """
    Enchanting shrine festival approach timber posts stringing a sweeping catenary arc
    of glowing red-and-white paper lanterns (64x48, 4x3, Class C).
    - STRICT WALK-THROUGH GUARANTEE: The entire central approach corridor
      x=11..52, y=21..47 (42px wide x 27px tall) is 100% pure TRANSPARENT (alpha=0)!
    """
    cv = Canvas(64, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    kw = P["kawara"]
    kr = P["kuro"]
    st = P["stone"]
    ib = P["ibushi"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    ak = P["aka"]
    og = P["orange"]
    yl = P["yellow"]
    sw = P["straw"]
    ap = P["asphalt"]

    # 1. Left & Right Shrine Approach Timber Pillars (x=4..8 and x=55..59, y=4..45)
    for side, px0, px1, bx0, bx1 in [("L", 4, 8, 2, 10), ("R", 55, 59, 53, 61)]:
        # Ground contact shadow under stone plinth only (never intruding into center!)
        cv.hline(bx0, bx1, 46, ap[1])

        # Copper/Kawara 3/4 pyramidal post cap (y=4..6)
        cv.hline(px0 + 1, px1 - 1, 3, kw[0])
        cv.hline(px0, px1, 4, kw[5])
        cv.set(px0, 4, kw[1])
        cv.set(px1, 4, kw[0])
        cv.hline(px0 - 1, px1 + 1, 5, kw[3])
        cv.set(px0, 5, kw[6])
        cv.hline(px0 - 1, px1 + 1, 6, kw[0])

        # Timber pillar shaft (y=7..39)
        for y in range(7, 40):
            for x in range(px0, px1 + 1):
                dx = x - px0  # 0..4
                if dx == 0:
                    col = cd[4] if (side == "R" and 8 <= y <= 20) else dw[1]
                elif dx == 4:
                    col = cd[5] if (side == "L" and 8 <= y <= 20) else dw[0]
                else:
                    if 8 <= y <= 9:
                        # Braided straw shimenawa tie collar near top!
                        col = sw[5] if ((x + y) % 2 == 0) else sw[3]
                    elif 11 <= y <= 16:
                        # Festive red-and-white kohaku cloth wrap band!
                        band_red = ((y - 11) // 2) % 2 == 0
                        if band_red:
                            col = ak[5] if dx == 1 else (rd[4] if dx == 2 else rd[2])
                        else:
                            col = wh[6] if dx <= 2 else cw[3]
                    else:
                        # Rich grained dark cedar shaft
                        grain = ((x * 3 + y) % 7 == 0)
                        if dx == 1:
                            col = cd[4] if not grain else wd[4]
                        elif dx == 2:
                            col = wd[4] if not grain else wd[3]
                        else:
                            col = wd[2]
                cv.set(x, y, col)

        # Warm golden lantern glow edge tick on inner post face (y=10..18)
        inner_x = px1 if side == "L" else px0
        for gy in (10, 12, 14, 16):
            cv.set(inner_x, gy, og[4])

        # Iron guy-wire ring bolt at y=7
        cv.set(inner_x, 7, kr[3])

        # Carved 3/4 Square Granite Pillar Socket Plinth (礎石, bx0..bx1, y=39..45)
        cv.hline(bx0, bx1, 39, st[1])
        cv.hline(bx0, bx1, 40, st[5])       # 3/4 stone top row 1
        cv.hline(bx0, bx1, 41, ib[6])       # 3/4 stone top row 2
        cv.hline(bx0, bx1, 42, wh[5])       # crisp front bevel
        cv.hline(bx0, bx1, 43, st[4])       # vertical stone front row 1
        cv.hline(bx0, bx1, 44, st[3])       # vertical stone front row 2
        cv.hline(bx0, bx1, 45, st[0])       # bottom border
        cv.vline(bx0, 40, 45, st[1])
        cv.vline(bx1, 40, 45, st[0])
        # Black iron nemaki collar where timber post enters stone top (y=39..41)
        cv.rect(px0, 39, px1, 40, kr[1])
        cv.hline(px0 + 1, px1 - 1, 40, kr[3])

    # 2. Upper Sacred Straw/Cord Guy-Line & Two White Shide Zigzags near Posts (y=5..11)
    # Upper tension cord sagging slightly from (9, 5) to (54, 5) down to y=8 at center
    for x in range(9, 55):
        u = (x - 31.5) / 22.5
        uy = int(round(8.0 - 3.0 * (u * u)))
        cv.set(x, uy, sw[3] if (x % 2 == 0) else sw[2])

    # Tiny sacred white shide paper zigzags flanking the ends (x=10..11 and x=52..53, y=7..11)
    for sx in (10, 52):
        cv.set(sx, 7, wh[6])
        cv.set(sx + 1, 8, wh[6])
        cv.set(sx, 9, cw[4])
        cv.set(sx + 1, 10, wh[6])
        cv.set(sx, 11, wh[5])

    # 3. Main Sweeping Catenary Festival Lantern Cable (x=9..54, y=7 at posts -> y=12 at center)
    def cord_y(x: int) -> int:
        u = (x - 31.5) / 22.5
        return int(round(12.0 - 5.0 * (u * u)))

    prev_y = cord_y(9)
    for x in range(9, 55):
        cy = cord_y(x)
        cv.set(x, cy, kr[1])
        if abs(cy - prev_y) > 0:
            cv.set(x, prev_y, kr[2])
        prev_y = cy

    # 4. Seven Glowing Red-and-White Festival Paper Chochin along the Catenary Arc
    # Centers: 14, 20, 26, 32, 38, 44, 50 -> lowest bottom pixel is at cx=32: y = 12 + 8 = 20!
    lantern_xs = [14, 20, 26, 32, 38, 44, 50]
    for idx, lcx in enumerate(lantern_xs):
        yc = cord_y(lcx)
        draw_arch_mini_chochin(cv, lcx, yc, is_red=(idx % 2 == 0))

    # Sanity assertion guaranteeing clean transparent center walk-through space!
    for ty in range(21, 48):
        for tx in range(11, 53):
            assert cv.get(tx, ty) == TRANSPARENT, f"Center walk-through space violated at ({tx}, {ty})!"

    cv.save("jp-j03-lantern-string-arch")


# ---------------------------------------------------------------------------
# 6. jp-j03-bonbori-pair (32x32, 2x2, Class C)
# ---------------------------------------------------------------------------

def draw_single_bonbori(cv: Canvas, cx: int, blossom_variant: int) -> None:
    """
    Draws one graceful hexagonal white-and-gold shrine bonbori lantern (width 11px: cx-5..cx+5)
    standing on a vermilion-lacquered tripod (Class C 3/4 front/back leg depth).
    """
    kr = P["kuro"]
    rd = P["red"]
    ak = P["aka"]
    yl = P["yellow"]
    og = P["orange"]
    cm = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    pk = P["pink"]
    ch = P["cha"]
    ap = P["asphalt"]

    # Ground contact shadow under tripod feet
    cv.hline(cx - 4, cx + 4, 30, ap[1])
    cv.hline(cx - 2, cx + 2, 28, ap[1])

    # 1. Vermilion-Lacquered Tripod Base (y=24..29, Class C depth)
    # Rear short foot (higher Y = recessed in 3/4, darker vermilion)
    cv.set(cx, 25, rd[1])
    cv.set(cx, 26, rd[1])
    cv.set(cx, 27, kr[0])

    # Horizontal vermilion ring/cross-bar at y=27
    cv.hline(cx - 2, cx + 2, 27, rd[2])

    # Front-left & front-right splayed vermilion legs + black lacquer tips (y=25..29)
    for step, (dlx, drx) in enumerate([(1, 1), (2, 2), (3, 3), (4, 4)]):
        ly = 25 + step
        cv.set(cx - dlx, ly, ak[5] if step < 3 else rd[4])
        cv.set(cx - dlx + 1, ly, rd[3])
        cv.set(cx + drx, ly, rd[2])
        cv.set(cx + drx - 1, ly, rd[3] if step < 2 else rd[1])
    # Black lacquer foot caps with tiny gold trim at y=29
    cv.set(cx - 4, 29, kr[1])
    cv.set(cx - 3, 29, kr[2])
    cv.set(cx + 3, 29, kr[1])
    cv.set(cx + 4, 29, kr[0])

    # 2. Slender Vermilion-and-Gold Lacquered Stand Pole (y=17..25)
    for y in range(17, 26):
        if y in (17, 21, 24):
            # Golden brass ring collars
            cv.set(cx, y, yl[5])
            cv.set(cx + 1, y, og[3])
        else:
            cv.set(cx, y, ak[5])
            cv.set(cx + 1, y, rd[2])

    # Bottom hexagonal black-lacquer shade socket (cx-3..cx+3, y=16)
    cv.hline(cx - 3, cx + 3, 16, kr[1])
    cv.set(cx - 2, 16, yl[4])
    cv.set(cx + 2, 16, yl[3])

    # 3. Flared Hexagonal White-and-Gold Glowing Paper Shade (y=7..15)
    # Classic bonbori hourglass-hex silhouette:
    #   y=7..8:   width 9  (cx-4..cx+4)
    #   y=9..11:  width 11 (cx-5..cx+5)  <- widest hexagonal equator!
    #   y=12..13: width 9  (cx-4..cx+4)
    #   y=14..15: width 7  (cx-3..cx+3)
    half_widths = {7: 4, 8: 4, 9: 5, 10: 5, 11: 5, 12: 4, 13: 4, 14: 3, 15: 3}
    for y in range(7, 16):
        hw = half_widths[y]
        for dx in range(-hw, hw + 1):
            x = cx + dx
            # Outer hexagonal frame contour
            if dx == -hw:
                col = ch[3] if y in (9, 10, 11) else kr[2]
            elif dx == hw:
                col = kr[1]
            # Two internal vertical/angled hexagonal gold-lacquer facet ribs at dx == -2 and dx == +2 (or +-1 at bottom)
            elif (hw >= 4 and dx in (-2, 2)) or (hw == 3 and dx in (-1, 1) and y == 15):
                col = yl[3] if dx < 0 else ch[3]
            else:
                # 3 visible hexagonal glowing paper facets!
                if dx < -1:
                    # Left facet: crisp sunlit warm-white glow
                    col = wh[6] if y <= 11 else cm[6]
                elif dx <= 1:
                    # Front center facet: warmest soft golden candle heart
                    if y in (10, 11) and dx == 0:
                        col = wh[6]
                    elif 9 <= y <= 12:
                        col = yl[5] if (dx == 0 or y == 11) else cm[6]
                    else:
                        col = cm[6] if y < 14 else cm[5]
                else:
                    # Right facet: gentle shaded warm cream
                    col = cm[5] if y <= 11 else kn[3]
            cv.set(x, y, col)

        # Golden horizontal waist cord / brocade accent along the widest hexagonal equator (y=11) edges
        if y == 11:
            cv.set(cx - 5, 11, yl[4])
            cv.set(cx + 5, 11, og[3])

    # Delicate hand-painted seasonal sakura / gold shrine motif on the paper shade!
    if blossom_variant == 0:
        cv.set(cx - 1, 9, pk[4])
        cv.set(cx, 8, pk[3])
        cv.set(cx + 1, 12, pk[4])
    else:
        cv.set(cx + 1, 9, pk[4])
        cv.set(cx, 8, pk[3])
        cv.set(cx - 1, 12, pk[4])

    # 4. Graceful Dark-Lacquer Hexagonal Umbrella Cap & Brass Finial (y=2..6)
    cv.set(cx, 2, cm[6])                    # brass finial top highlight
    cv.set(cx + 1, 2, yl[4])
    cap_spans = [
        (3, 1),
        (4, 3),
        (5, 4),
        (6, 5),
    ]
    for cy, chw in cap_spans:
        for dx in range(-chw, chw + 1):
            x = cx + dx
            if cy == 6:
                # Overhanging hexagonal black-and-gold rim
                col = yl[4] if dx in (-chw, -2, 2, chw) else kr[1]
            elif dx == -chw:
                col = kr[2]
            elif dx == chw:
                col = kr[0]
            elif dx < 0:
                col = kr[4] if dx == -1 else kr[3]
            else:
                col = kr[2] if dx <= 1 else kr[1]
            cv.set(x, cy, col)


def gen_bonbori_pair() -> None:
    """
    Pair of graceful hexagonal white-and-gold shrine bonbori festival lanterns
    standing on vermilion-lacquered tripods glowing softly (32x32, 2x2, Class C).
    """
    cv = Canvas(32, 32)
    draw_single_bonbori(cv, cx=8, blossom_variant=0)
    draw_single_bonbori(cv, cx=23, blossom_variant=1)
    cv.save("jp-j03-bonbori-pair")


# ---------------------------------------------------------------------------
# 7. jp-j03-bamboo-candles (48x16, 3x1, Class C)
# ---------------------------------------------------------------------------

def draw_oblique_bamboo_candle(
    cv: Canvas,
    x0: int,
    y_top: int,
    y_bot: int,
    pinhole_dy: int,
    slant: int,
) -> None:
    """
    Draws one 5px-wide (x0..x0+4) obliquely cut green bamboo candle lantern (竹灯籠 take-doro):
      - slant: -1 (left-high diagonal cut), 0 (back-center scoop cut), +1 (right-high diagonal cut)
      - Upper 5px (y_top .. y_top+4): diagonal scooped hollow opening showing pale bamboo pith wall,
        warm amber-lit inner cavity, white wax candle stub, and bright warm teardrop flame!
      - Lower culm (y_top+5 .. y_bot): fresh green bamboo cylinder with horizontal node ring (fushi)
        and glowing carved pinpoint light holes!
    """
    fl = P["foliage"]
    gr = P["green"]
    ms = P["moss"]
    sw = P["straw"]
    wh = P["white"]
    yl = P["yellow"]
    og = P["orange"]

    # 1. Lower solid cylindrical green bamboo culm (y_top + 4 .. y_bot)
    node_y = max(y_top + 6, y_bot - 3)
    for y in range(y_top + 4, y_bot + 1):
        for dx in range(5):
            x = x0 + dx
            if y == y_bot and dx in (0, 4):
                col = fl[0]
            elif y == node_y:
                # Crisp protruding bamboo node ring (節 fushi)
                if dx == 0:
                    col = fl[1]
                elif dx in (1, 2):
                    col = ms[5]
                elif dx == 3:
                    col = fl[4]
                else:
                    col = fl[0]
            else:
                if dx == 0:
                    col = fl[1]
                elif dx == 1:
                    col = gr[4]
                elif dx == 2:
                    col = fl[4]
                elif dx == 3:
                    col = fl[2]
                else:
                    col = fl[0]
            cv.set(x, y, col)

    # Front bottom curve of the oblique diagonal bamboo slice (y_top + 4..5)
    cv.set(x0 + 1, y_top + (4 if slant <= 0 else 5), sw[5])
    cv.set(x0 + 2, y_top + 5, sw[4])
    cv.set(x0 + 3, y_top + (5 if slant < 0 else 4), sw[3])

    # Carved decorative take-akari light pinholes glowing warmly through green bamboo wall!
    py = min(y_bot - 2, y_top + 6 + pinhole_dy)
    cv.set(x0 + 2, py, yl[5])
    if py + 1 < y_bot:
        cv.set(x0 + (1 if slant > 0 else 3), py + 1, og[4])

    # 2. Obliquely Sliced Upper Hollow Cavity & Glowing Candle Flame (y_top .. y_top + 4)
    if slant < 0:
        # Left-high diagonal hasugiri slice
        cv.set(x0 + 1, y_top, fl[4])
        cv.set(x0 + 2, y_top, sw[5])
        cv.set(x0, y_top + 1, fl[2])
        cv.set(x0 + 3, y_top + 1, sw[4])
    elif slant > 0:
        # Right-high diagonal hasugiri slice
        cv.set(x0 + 2, y_top, sw[5])
        cv.set(x0 + 3, y_top, fl[3])
        cv.set(x0 + 1, y_top + 1, sw[5])
        cv.set(x0 + 4, y_top + 1, fl[1])
    else:
        # Classic front-facing arched scoop slice
        cv.set(x0 + 1, y_top, fl[3])
        cv.set(x0 + 2, y_top, sw[5])
        cv.set(x0 + 3, y_top, fl[2])

    # Diagonal sliced bamboo pith walls framing the glowing hollow scoop (y_top + 1 .. y_top + 3)
    for dy in (1, 2, 3):
        y = y_top + dy
        if dy >= 2 or (dy == 1 and slant < 0):
            cv.set(x0, y, fl[1])
        if dy >= 2 or (dy == 1 and slant > 0):
            cv.set(x0 + 4, y, fl[0])
        cv.set(x0 + 1, y, sw[5] if (dy == 1 and slant >= 0) else og[4])
        cv.set(x0 + 3, y, sw[4] if (dy == 1 and slant <= 0) else og[3])
        cv.set(x0 + 2, y, og[4])

    # Tiny white wax candle base + bright glowing teardrop flame inside the scoop!
    cv.set(x0 + 2, y_top + 4, wh[5])        # tiny white candle wax rim
    cv.set(x0 + 2, y_top + 3, wh[6])        # white-hot flame heart
    cv.set(x0 + 2, y_top + 2, yl[5])        # bright golden flame body
    cv.set(x0 + 2, y_top + 1, og[5])        # warm orange flame tip
    cv.set(x0 + 1, y_top + 3, yl[4])        # warm glow splash on inner left wall


def gen_bamboo_candles() -> None:
    """
    Poetic autumn/summer Japanese shrine night illumination row of obliquely cut
    green bamboo tubes glowing warm candle flame inside (竹灯籠, 48x16, 3x1, Class C).
    """
    cv = Canvas(48, 16)
    st = P["stone"]
    fg = P["flagstone"]
    ms = P["moss"]
    fl = P["foliage"]
    rd = P["red"]
    mp = P["maple"]
    og = P["orange"]
    ap = P["asphalt"]

    # 1. Ground contact shadows & Mossy River-Pebble Pathway Border Cluster (x=2..45, y=12..15)
    cv.hline(2, 45, 14, ap[1])
    for gx in (4, 5, 10, 11, 16, 17, 23, 24, 29, 30, 36, 37, 42, 43):
        cv.set(gx, 15, ap[1])

    # Small smooth grey river pebbles & damp moss cushions stabilizing the bamboo row
    pebbles = [
        (2, 13, st[3]), (7, 13, ms[3]), (8, 14, st[4]), (13, 13, fg[3]),
        (19, 13, ms[4]), (20, 14, st[4]), (20, 13, st[5]),
        (26, 13, ms[3]), (32, 13, st[4]), (33, 14, fg[2]), (33, 13, ms[2]),
        (39, 13, ms[4]), (45, 13, st[3]),
    ]
    for px, py, pc in pebbles:
        cv.set(px, py, pc)

    # Two tiny fallen autumn scarlet maple leaves glowing softly near the bamboo bases!
    cv.set(19, 14, rd[4])
    cv.set(18, 14, og[4])
    cv.set(32, 14, mp[4])
    cv.set(31, 14, rd[4])
    cv.set(7, 14, fl[2])
    cv.set(39, 14, fl[3])

    # 2. Seven Varied-Height & Varied-Angle Obliquely Cut Green Bamboo Candle Tubes (3 + 2 + 2 rhythm)
    tubes = [
        (3, 3, 13, 0, -1),
        (9, 1, 14, 1, 0),
        (15, 3, 13, 0, 1),
        (21, 1, 14, 1, -1),
        (27, 2, 13, 0, 1),
        (34, 1, 14, 1, 0),
        (40, 3, 13, 0, -1),
    ]
    for x0, yt, yb, pdy, slt in tubes:
        draw_oblique_bamboo_candle(cv, x0, yt, yb, pdy, slt)

    cv.save("jp-j03-bamboo-candles")


# ---------------------------------------------------------------------------
# 8. jp-j03-red-bench-tea (48x32, 3x2, Class A)
# ---------------------------------------------------------------------------

def gen_red_bench_tea() -> None:
    """
    Classic Japanese temple/shrine rest bench draped in bright crimson felt cloth (床几 shogi)
    topped with a tray of matcha tea and dango skewers (48x32, 3x2, Class A).
    - Strict Class A orthographic box perspective:
      * Parallel vertical outer edges x=3 and x=44 (ZERO trapezoid taper!)
      * Deep 8px flat 3/4 horizontal crimson-felt seat top (y=9..16)
      * Crisp 1px front seat bevel (y=17) + 6px vertical draped crimson cloth skirt (y=18..23)
      * Recessed dark rear legs (y=24..26) + sturdy front wooden legs & stretchers (y=24..29)
    """
    cv = Canvas(48, 32)
    rd = P["red"]
    ak = P["aka"]
    mp = P["maple"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    pk = P["pink"]
    fl = P["foliage"]
    gr = P["green"]
    yl = P["yellow"]
    og = P["orange"]
    sw = P["straw"]
    nv = P["navy"]
    ap = P["asphalt"]

    # 1. Opaque Ground Contact Shadow beneath bench (x=3..45, y=27..30)
    cv.rect(4, 28, 45, 29, ap[1])
    cv.hline(4, 44, 30, ap[1])
    cv.hline(6, 43, 27, ap[0])

    # 2. Dark-Cedar Shogi Bench Legs & Cross-Stretchers beneath Crimson Skirt (y=24..29)
    # Recessed back legs (ending higher at y=26, darker tone for 3/4 depth)
    for bx in (8, 25, 40):
        cv.vline(bx, 24, 26, dw[1])
        cv.vline(bx + 1, 24, 26, dw[0])

    # Horizontal lower wooden stretcher rail linking front legs (y=26)
    cv.hline(6, 42, 26, dw[2])
    cv.hline(6, 42, 27, dw[0])

    # Three sturdy front wooden legs (x=5..7, x=22..24, x=40..42 -> y=24..29)
    for lx0 in (5, 22, 40):
        for y in range(24, 30):
            cv.set(lx0, y, wd[3] if y > 24 else dw[1])
            cv.set(lx0 + 1, y, wd[2])
            cv.set(lx0 + 2, y, dw[0])
        cv.hline(lx0, lx0 + 2, 29, dw[0])

    # 3. Crimson Wool Felt (緋毛氈 Hi-Mosen) Seat Top & Front Draped Skirt (x=3..44, y=9..23)
    # North back edge (y=9)
    cv.hline(3, 44, 9, rd[0])

    # 8px deep 3/4 flat crimson seat top plane (y=10..16)
    for y in range(10, 17):
        for x in range(4, 44):
            # Subtle felt wool weave & top-left warmth
            weave = ((x * 5 + y * 3) % 11 == 0)
            if y == 10:
                col = rd[4] if x < 34 else rd[3]
            elif weave:
                col = mp[4] if x < 30 else mp[3]
            else:
                col = rd[3] if (x < 36 and y < 16) else mp[3]
            cv.set(x, y, col)

    # Crisp 1px sunlit front seat corner bevel (y=17)
    cv.hline(4, 43, 17, ak[5])
    cv.hline(35, 43, 17, rd[4])

    # Vertical hanging crimson felt valance skirt (y=18..23)
    cv.hline(4, 43, 18, mp[2])              # 1px under-lip fold crease
    for y in range(19, 23):
        for x in range(4, 44):
            # Subtle vertical fabric drape pleats at x=12, 21, 31, 38
            if x in (12, 21, 31, 38):
                col = mp[1]
            elif x in (13, 22, 32, 39):
                col = rd[3]
            else:
                col = rd[2] if x < 35 else mp[2]
            cv.set(x, y, col)
    # Bottom skirt hem border (y=23) + golden teahouse corner crest on right valance
    cv.hline(3, 44, 23, rd[0])
    cv.set(40, 20, yl[4])
    cv.set(39, 21, yl[4])
    cv.set(41, 21, og[3])
    cv.set(40, 22, og[3])

    # Strictly straight vertical left & right bench borders (x=3 and x=44, y=9..23)
    cv.vline(3, 9, 23, rd[1])
    cv.vline(44, 9, 23, rd[0])

    # 4. Black-and-Vermilion Lacquered Serving Tray (お盆, x=7..28, y=7..15) on Bench Top!
    # Contact shadow of tray on red felt
    cv.hline(8, 29, 16, mp[1])
    cv.vline(29, 8, 16, mp[1])

    # Tray rim & glossy dark lacquer bed
    cv.rect(7, 7, 28, 15, kr[1])
    cv.hline(7, 28, 7, kr[3])               # tray back rim highlight
    cv.hline(7, 28, 15, rd[2])              # vermilion front lacquer rim
    cv.vline(7, 7, 15, kr[3])
    cv.vline(28, 7, 15, kr[0])
    cv.rect(8, 8, 27, 14, kr[0])            # glossy dark tray interior

    # (a) Matcha Tea Bowl (茶碗 chawan, x=9..14, y=6..12) with frothy emerald-green matcha!
    # Bowl body
    cv.hline(10, 13, 12, kr[1])
    cv.hline(9, 14, 10, kr[3])
    cv.hline(9, 14, 11, kr[2])
    cv.set(14, 10, kr[1])
    cv.set(14, 11, kr[0])
    # 3/4 oval ceramic rim (y=6..9) + whisked frothy green matcha inside!
    cv.hline(10, 13, 6, kr[4])
    cv.set(9, 7, kr[4])
    cv.set(14, 7, kr[2])
    cv.set(9, 8, kr[3])
    cv.set(14, 8, kr[2])
    cv.hline(10, 13, 9, kr[4])
    # Whisked emerald matcha tea surface (x=10..13, y=7..8)
    cv.set(10, 7, gr[4])
    cv.set(11, 7, gr[5])                    # pale matcha foam highlight!
    cv.set(12, 7, fl[5])
    cv.set(13, 7, fl[4])
    cv.set(10, 8, fl[5])
    cv.set(11, 8, gr[4])
    cv.set(12, 8, fl[4])
    cv.set(13, 8, fl[3])

    # (b) White Ceramic Dish (x=16..26, y=8..13) with Two Festive Dango Skewers!
    cv.rect(16, 8, 26, 13, wh[5])
    cv.hline(16, 26, 8, wh[6])
    cv.vline(16, 8, 13, wh[6])
    cv.hline(16, 26, 13, cw[3])
    cv.vline(26, 8, 13, cw[2])

    # Skewer 1 (y=9..10): Three-color Hanami Dango (pink - white - matcha green) + bamboo pick!
    for dx, dc_top, dc_bot in [
        (17, pk[5], pk[4]),
        (18, pk[4], pk[3]),
        (19, wh[6], cw[4]),
        (20, wh[6], wh[5]),
        (21, fl[6], fl[5]),
        (22, fl[5], fl[4]),
    ]:
        cv.set(dx, 9, dc_top)
        cv.set(dx, 10, dc_bot)
    cv.hline(23, 25, 10, sw[4])             # bamboo skewer stick protruding right

    # Skewer 2 (y=11..12): Glossy Golden Mitarashi Dango (3 amber soy-glazed balls + bamboo pick)
    for dx, mc_top, mc_bot in [
        (17, yl[5], og[4]),
        (18, og[4], og[3]),
        (19, yl[5], og[4]),
        (20, og[4], og[3]),
        (21, yl[5], og[4]),
        (22, og[4], og[3]),
    ]:
        cv.set(dx, 11, mc_top)
        cv.set(dx, 12, mc_bot)
    cv.hline(23, 25, 12, sw[3])

    # 5. Round Woven Straw Sitting Mat / Brocade Cushion (円座 enza, x=33..41, y=10..15) on Right Side
    cv.hline(35, 39, 10, nv[2])
    cv.hline(34, 40, 11, sw[5])
    cv.hline(33, 41, 12, sw[4])
    cv.hline(33, 41, 13, sw[5])
    cv.hline(34, 40, 14, sw[3])
    cv.hline(35, 39, 15, mp[1])             # cushion contact shadow on red cloth
    # Indigo cloth rim & spiral center stitch on cushion
    cv.set(33, 12, nv[3])
    cv.set(41, 12, nv[1])
    cv.set(33, 13, nv[2])
    cv.set(41, 13, nv[1])
    cv.set(37, 12, sw[2])
    cv.set(38, 12, sw[3])

    cv.save("jp-j03-red-bench-tea")


# ---------------------------------------------------------------------------
# 9. jp-j03-shrine-broom-box (32x32, 2x2, Class A)
# ---------------------------------------------------------------------------

def gen_shrine_broom_box() -> None:
    """
    Neat dark-cedar shrine maintenance rack leaning tall bamboo brooms,
    wooden gravel rake, and a galvanized water pail (32x32, 2x2, Class A).
    - Class A dark-cedar chest/rack (x=3..21, y=14..29): 6px flat 3/4 top (y=14..19),
      1px sunlit front lip (y=20), 9px rich dark-cedar vertical planked front (y=21..29)
    - Wooden Zen gravel rake (tonbo/kumade) standing teeth-up in open tool slot (x=11..18)
    - Two tall Japanese bamboo brooms (takeboki): one standing brush-up in back-left slot (x=4..9),
      and one leaning front-left (x=1..8) with crisp golden-cured bamboo twigs contrasting cleanly against dark cedar!
    - Class A cylindrical galvanized steel water pail (x=21..29, y=18..29) with 5px 3/4 oval water rim
    """
    cv = Canvas(32, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    sw = P["straw"]
    cm = P["cream"]
    kr = P["kuro"]
    sl = P["steel"]
    gl = P["glass"]
    tl = P["teal"]
    wh = P["white"]
    rd = P["red"]
    fl = P["foliage"]
    ap = P["asphalt"]

    # Ground contact shadow (y=29..30)
    cv.hline(2, 30, 30, ap[1])
    cv.hline(3, 29, 29, ap[1])

    # 1. Rear Dark-Cedar Tool-Holder Upright Posts & Crossbar (x=4..20, y=9..14)
    for px in (4, 19):
        cv.vline(px, 9, 14, dw[4])
        cv.vline(px + 1, 9, 14, dw[1])
    cv.hline(4, 20, 9, dw[1])
    cv.hline(4, 20, 10, wd[4])               # notched cedar crossbar top
    cv.hline(4, 20, 11, dw[2])

    # 2. Class A Dark-Cedar Maintenance Storage Box (x=3..21, y=14..29)
    # Strictly straight vertical sides x=3 and x=21!
    cv.hline(3, 21, 14, dw[0])               # back box rim
    # 6px flat 3/4 top surface (y=14..19): left half = recessed open dark tool slot, right half = dark-cedar hinged lid!
    for y in range(15, 20):
        for x in range(4, 21):
            if y == 19:
                col = wd[4]                  # front dark-cedar top frame bar
            elif x == 4 or x == 12 or x == 20:
                col = wd[3]                  # top rim & center divider
            elif 5 <= x <= 11:
                # Deep recessed open tool compartment!
                col = dw[0] if y <= 17 else dw[1]
            else:
                # Closed flat dark-cedar plank lid (x=13..19)
                col = wd[3] if y != 17 else dw[3]
            cv.set(x, y, col)

    # Two black iron strap hinges on the right cedar lid (x=14, x=18)
    for hx in (14, 18):
        cv.set(hx, 15, kr[2])
        cv.set(hx, 16, kr[4])

    # Crisp 1px sunlit front box bevel (y=20) + 1px under-lip shadow (y=21)
    cv.hline(4, 20, 20, cd[4])
    cv.hline(4, 20, 21, dw[0])

    # Vertical dark-cedar planked front wall (y=22..28) + dark sill (y=29)
    for y in range(22, 29):
        for x in range(4, 21):
            if (x - 4) % 3 == 0 and x > 4:
                col = dw[1]                  # vertical plank seam
            elif y == 25:
                col = dw[1]                  # horizontal timber batten
            else:
                col = dw[4] if x < 15 else dw[3]
            cv.set(x, y, col)

    # Small crisp white wooden maintenance inventory plaque on right chest front (x=14..17, y=23..26)
    cv.rect(14, 23, 17, 26, wh[5])
    cv.set(15, 24, kr[1])
    cv.set(16, 25, kr[1])

    cv.vline(3, 14, 29, dw[1])
    cv.vline(21, 14, 29, dw[0])
    cv.hline(3, 21, 29, dw[0])

    # 3. Broom #2 (Back-Left Upright Feathery Bamboo Broom in Rack Slot, x=6..10, y=3..18)
    # Inverted feathery bamboo-twig top head (y=3..9) + shaft descending into slot (y=10..18)
    for y in range(10, 19):
        cv.set(8, y, sw[4])
        cv.set(9, y, sw[2])
    for dy, (bx0, bx1) in enumerate([(6, 10), (6, 10), (7, 10), (7, 9), (7, 9), (8, 9), (8, 9)]):
        by = 3 + dy
        for x in range(bx0, bx1 + 1):
            if dy == 0 and x in (7, 9):
                continue                     # feathery serrated twig tips at top!
            if dy == 5:
                col = kr[1]                  # black binding cord
            else:
                col = sw[4] if ((x + dy) % 2 == 0) else cd[3]
            cv.set(x, by, col)

    # 4. Wooden Zen Gravel Rake (木製熊手/トンボ, x=11..18, y=2..18) standing upright in tool slot!
    for y in range(6, 19):
        cv.set(14, y, cm[5])
        cv.set(15, y, cd[4])
    cv.set(13, 6, cd[4])
    cv.set(16, 6, cd[3])
    # Wide T-shaped wooden rake head bar (x=11..18, y=4..5) + 4 crisp upward wooden rake teeth (y=2..3)!
    cv.hline(11, 18, 4, cm[5])
    cv.hline(11, 18, 5, cd[4])
    for tx in (11, 13, 16, 18):
        cv.set(tx, 2, cm[6])
        cv.set(tx, 3, sw[4])

    # 5. Broom #1: Tall Leaning Shrine Bamboo Twig Broom (竹箒, front-left x=1..8, y=2..29)
    # High-contrast cured golden-straw bamboo twigs against the dark-cedar box!
    for y in range(2, 18):
        bx = 5 if y < 10 else 4
        cv.set(bx, y, cm[5] if y % 4 != 0 else sw[4])
        cv.set(bx + 1, y, sw[3])
    cv.set(5, 2, rd[4])                      # red hanging cord loop at tip of broomstick!

    for dy in range(12):
        y = 18 + dy
        if dy <= 2:
            bx0, bx1 = 3, 5
        elif dy <= 5:
            bx0, bx1 = 2, 6
        elif dy <= 8:
            bx0, bx1 = 1, 7
        else:
            bx0, bx1 = 1, 8
        # Crisp 1px dark shadow silhouette separating broom head from dark-cedar chest!
        cv.set(bx1 + 1, y, dw[0])
        for x in range(bx0, bx1 + 1):
            if dy == 1:
                col = rd[4]                  # sacred red binding cord collar
            elif dy in (3, 6):
                col = kr[1]                  # black hemp twine bands holding twigs tight!
            else:
                if dy == 11 and x in (2, 5, 7):
                    continue                 # natural feathery twig tips!
                twig = ((x * 3 + dy) % 3)
                if x == bx0:
                    col = sw[5]
                elif x == bx1:
                    col = sw[2]
                elif twig == 0:
                    col = cm[4]
                elif twig == 1:
                    col = sw[4]
                else:
                    col = cd[4]
            cv.set(x, y, col)

    # 6. Galvanized Zinc-Steel Water Pail (バケツ, x=21..29, y=18..29 — Class A Cylinder!)
    # 5px tall 3/4 elliptical top opening (y=18..22) filled with clear blue water!
    ellipse_rows = [
        (18, 23, 27),
        (19, 22, 28),
        (20, 21, 29),
        (21, 21, 29),
        (22, 22, 28),
    ]
    for ey, ex0, ex1 in ellipse_rows:
        for x in range(ex0, ex1 + 1):
            if ey == 18:
                col = sl[4] if x < 26 else sl[2]
            elif ey == 22:
                col = sl[6] if x <= 25 else sl[4]
            elif x == ex0:
                col = sl[5]
            elif x == ex1:
                col = sl[2]
            else:
                # Shimmering clear blue water inside bucket!
                if ey == 19:
                    col = tl[2]
                elif x in (23, 24) and ey == 20:
                    col = wh[6]             # crisp water specular sparkle
                else:
                    col = gl[4] if x <= 25 else tl[3]
            cv.set(x, ey, col)

    # Tapered cylindrical galvanized steel bucket wall (y=23..29)
    for y in range(23, 30):
        bx0 = 21 if y <= 26 else 22
        bx1 = 29 if y <= 26 else 28
        for x in range(bx0, bx1 + 1):
            if y == 29:
                col = sl[1]
            elif x == bx0:
                col = sl[2]
            elif x == bx1:
                col = sl[0]
            elif y == 25:
                # Rolled horizontal galvanized stiffening rib
                col = sl[5] if x <= 25 else sl[2]
            elif x == bx0 + 1:
                col = sl[6]                 # bright vertical metallic sheen
            elif x <= 25:
                col = sl[4]
            elif x == 26:
                col = sl[3]
            else:
                col = sl[2]
            cv.set(x, y, col)

    # Curved wire bail handle draping across bucket front (y=23..24) + green bamboo ladle handle on rim!
    cv.set(21, 22, sl[1])
    cv.set(29, 22, sl[0])
    cv.hline(23, 27, 24, sl[6])
    cv.set(22, 23, sl[5])
    cv.set(28, 23, sl[3])

    # Small green bamboo water ladle resting diagonally on bucket mouth (x=25..30, y=17..20)
    cv.set(25, 20, sw[5])
    cv.set(26, 19, fl[5])
    cv.set(27, 18, fl[4])
    cv.set(28, 17, fl[5])
    cv.set(29, 17, sw[4])

    cv.save("jp-j03-shrine-broom-box")


# ---------------------------------------------------------------------------
# 10. jp-j03-gravel-rake-pat (48x32, 3x2, Class A)
# ---------------------------------------------------------------------------

def gen_gravel_rake_pat() -> None:
    """
    Zen temple dry-garden (枯山水 karesansui) cluster of pale raked white gravel ripples
    encircling two mossy dark boulders (48x32, 3x2, Class A).
    - Organic river-cobble edged oval Zen white-gravel bed (x=2..45, y=6..29)
    - Serene low-contrast pale raked shirakawa gravel concentric ripples + parallel Zen wave lines
    - Two chiseled 3/4 dark Kyoto boulders (tall left guardian rock + lower flat-topped right companion rock)
      each showing unmistakable 3/4 sunlit upper rock plateaus, craggy vertical cliffs, and lush emerald moss collars
    """
    cv = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["stone"]
    fg = P["flagstone"]
    pv = P["pavement"]
    kr = P["kuro"]
    ms = P["moss"]
    fl = P["foliage"]
    ap = P["asphalt"]

    def bed_dist(x: float, y: float) -> float:
        """Smooth organic peanut/oval Zen dry-garden bed implicit distance (<= 1.0 inside bed)."""
        # Union-blend of larger left-center oval and right companion oval
        d1 = math.hypot((x - 19.0) / 17.5, (y - 17.5) / 11.2)
        d2 = math.hypot((x - 32.0) / 13.5, (y - 18.2) / 10.2)
        # Smooth min
        k = 6.0
        val = -math.log(math.exp(-k * d1) + math.exp(-k * d2)) / k
        return val

    # 1. Raked White Shirakawa Gravel Bed & Smooth Dark River-Cobble Edging (y=6..30)
    for y in range(6, 31):
        for x in range(2, 46):
            bd = bed_dist(float(x), float(y))
            if bd > 1.07:
                # Subtle bottom-right ground contact shadow just outside cobble border
                if bd <= 1.15 and y >= 18 and x >= 8:
                    cv.set(x, y, ap[1])
                continue

            if bd >= 0.94:
                # Neat border ring of smooth grey river trim stones & tiny moss tufts
                cobble_id = (x // 3 + y // 2) % 3
                if (x + y * 2) % 11 == 0 and y >= 16:
                    col = ms[3] if y < 25 else ms[2]
                elif y >= 26:
                    col = fg[1] if cobble_id == 0 else pv[1]
                elif cobble_id == 0:
                    col = fg[3] if x < 30 else fg[2]
                elif cobble_id == 1:
                    col = st[3]
                else:
                    col = pv[2]
                cv.set(x, y, col)
            else:
                # Serene raked white gravel (low-contrast pale ripple rings around the 2 boulder centers!)
                r1 = math.hypot((x - 16.5) / 1.15, (y - 16.0) / 0.82)
                r2 = math.hypot((x - 34.0) / 1.15, (y - 18.5) / 0.82)
                r_min = min(r1, r2)

                if r_min < 13.8:
                    # Concentric circular/elliptical Zen ripple rings around boulders (3px wavelength)
                    phase = int(round(r_min)) % 3
                else:
                    # Smooth transition into parallel horizontal Zen wave furrows in outer bed
                    phase = y % 3

                speck = (hnoise(x, y, 911) > 830)
                if phase == 0:
                    # Sunlit raked gravel ridge crest
                    col = wh[6] if not speck else wh[5]
                elif phase == 1:
                    # Mid gravel slope
                    col = wh[5] if not speck else cw[4]
                else:
                    # Gentle low-contrast raked furrow trough (never dark black!)
                    col = cw[3] if (x < 36 and not speck) else st[5]
                cv.set(x, y, col)

    # 2. Lush Emerald Temple Moss Island Collars (苔島) around Both Boulder Bases
    # Left moss apron (around x=9..24, y=15..22)
    for y in range(15, 23):
        for x in range(8, 26):
            md = math.hypot((x - 16.5) / 7.8, (y - 18.6) / 3.4)
            if md <= 1.0 + (hnoise(x, y, 401) - 500) * 0.00025:
                if y == 22 or x >= 24:
                    col = fl[1]
                elif x <= 14 and y <= 19:
                    col = ms[4] if (x + y) % 2 == 0 else ms[3]
                else:
                    col = ms[3] if (x + y) % 3 != 0 else fl[2]
                cv.set(x, y, col)

    # Right moss apron (around x=28..41, y=18..24)
    for y in range(18, 25):
        for x in range(28, 41):
            md = math.hypot((x - 34.2) / 5.8, (y - 21.0) / 2.8)
            if md <= 1.0 + (hnoise(x, y, 409) - 500) * 0.00025:
                if y >= 23 or x >= 39:
                    col = fl[1]
                elif x <= 33 and y <= 21:
                    col = ms[4] if (x + y) % 2 == 0 else ms[3]
                else:
                    col = ms[2] if (x + y) % 2 == 0 else fl[2]
                cv.set(x, y, col)

    # 3. Left Principal 3/4 Chiseled Dark Kyoto Guardian Boulder (主石, x=10..23, y=3..20)
    # Sculpted with a clear 5px sunlit 3/4 upper rock plateau/shoulder (y=4..9), diagonal ridge crest,
    # and steep craggy dark-charcoal vertical cliff facets (y=10..19)!
    left_rock_spans = {
        3: (14, 18),
        4: (12, 20),
        5: (11, 21),
        6: (11, 22),
        7: (10, 22),
        8: (10, 23),
        9: (10, 23),
        10: (10, 23),
        11: (9, 23),
        12: (9, 24),
        13: (9, 24),
        14: (9, 24),
        15: (9, 24),
        16: (10, 23),
        17: (10, 23),
        18: (11, 22),
        19: (12, 21),
    }
    for y, (rx0, rx1) in left_rock_spans.items():
        for x in range(rx0, rx1 + 1):
            # Organic stepped diagonal crag ridge separating sunlit 3/4 upper plateau from front cliff
            ridge_y = 8 if x <= 12 else (9 if x <= 15 else (8 if x <= 17 else 7))
            if y == 3 or x == rx0:
                col = kr[1]
            elif x == rx1 or y == 19:
                col = kr[0]
            elif y <= ridge_y and x <= 19:
                # 5px 3/4 sunlit upper rock plateau & organic slanted top facet!
                if y == ridge_y and 11 <= x <= 18:
                    col = pv[5]             # crisp organic front crag ridge highlight!
                elif x <= 16:
                    col = pv[4] if (x + y) % 4 != 0 else kr[5]
                else:
                    col = kr[4]
            elif x - y == 4 and 11 <= y <= 16:
                # Deep diagonal chiseled rock cleft shadow splitting the cliff face
                col = kr[0]
            elif x <= 15:
                # Left vertical rock facet (mid-lit)
                col = kr[3] if (x * 3 + y) % 5 != 0 else pv[3]
            elif x <= 19:
                # Center-right craggy facet
                col = kr[2] if (x + y) % 3 != 0 else pv[2]
            else:
                # Deep shaded right cliff face
                col = kr[1]
            cv.set(x, y, col)

    # Secondary lower left shoulder ledge + velvet green moss pocket on rock shelf!
    for mx, my, mc in [
        (11, 10, ms[4]), (12, 10, ms[5]), (13, 10, ms[3]), (12, 11, ms[3]),
        (11, 17, ms[4]), (12, 18, ms[4]), (13, 18, ms[3]), (14, 19, ms[3]),
        (18, 19, ms[2]), (19, 18, fl[2]),
    ]:
        cv.set(mx, my, mc)

    # 4. Right Companion Flat-Topped 3/4 Dark Zen Boulder (副石, x=29..39, y=11..21)
    # Unmistakable 5px 3/4 flat stone top (y=12..16), 1px ridge bevel (y=16), 5px shaded front cliff (y=17..21)
    right_rock_spans = {
        11: (31, 37),
        12: (30, 38),
        13: (29, 39),
        14: (29, 39),
        15: (29, 39),
        16: (29, 39),
        17: (29, 39),
        18: (29, 39),
        19: (30, 39),
        20: (30, 38),
        21: (31, 37),
    }
    for y, (rx0, rx1) in right_rock_spans.items():
        for x in range(rx0, rx1 + 1):
            if y == 11 or x == rx0:
                col = kr[1]
            elif x == rx1 or y == 21:
                col = kr[0]
            elif 12 <= y <= 15:
                # 4px+1px flat 3/4 sunlit boulder top surface
                col = pv[4] if x <= 35 else kr[4]
            elif y == 16:
                # Crisp front top bevel
                col = pv[5] if x <= 35 else pv[3]
            else:
                # Vertical shaded stone front face with natural crag fissure at x == 35
                if x == 35 and y in (17, 18, 19):
                    col = kr[0]
                elif x < 35:
                    col = kr[3] if y == 17 else kr[2]
                else:
                    col = kr[1]
            cv.set(x, y, col)

    # Clinging moss tufts along companion rock base
    for mx, my, mc in [
        (30, 19, ms[4]), (31, 20, ms[4]), (32, 20, ms[3]),
        (33, 21, ms[3]), (36, 20, fl[2]), (37, 20, ms[2]),
    ]:
        cv.set(mx, my, mc)

    cv.save("jp-j03-gravel-rake-pat")


# ---------------------------------------------------------------------------
# QA 4x Contact Sheet Builder
# ---------------------------------------------------------------------------

ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j03-chochin-rack-lit", 3, 2, "C"),
    ("jp-j03-chochin-rack-day", 3, 2, "C"),
    ("jp-j03-kagaribi-brazier", 2, 2, "C"),
    ("jp-j03-andon-wood-lit", 1, 2, "A"),
    ("jp-j03-lantern-string-arch", 4, 3, "C"),
    ("jp-j03-bonbori-pair", 2, 2, "C"),
    ("jp-j03-bamboo-candles", 3, 1, "C"),
    ("jp-j03-red-bench-tea", 3, 2, "A"),
    ("jp-j03-shrine-broom-box", 2, 2, "A"),
    ("jp-j03-gravel-rake-pat", 3, 2, "A"),
]


def build_preview_4x() -> None:
    scale = 4
    cols = 5
    cell_w = 312
    cell_h = 300
    stage_box_h = 212
    pad = 16
    header_h = 44
    rows = math.ceil(len(ITEMS) / cols)
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 32, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J03 (j03_shrine_temple_jizo) / Batch j03_b07 - Night Lanterns, Chochin, Kagaribi & Rest Area 4x QA Sheet (fable-city)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * cell_w
        y0 = header_h + pad + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (stage_box_h - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (58, 78, 56, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (50, 68, 49, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(86, 114, 78, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(86, 114, 78, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        # 1x corner thumbnail cleanly aligned in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 8
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 116, 110, 255))

        short_label = name.replace("jp-j03-", "")
        draw.text((x0 + 12, y0 + cell_h - 48), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 30),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_chochin_rack_lit()
    gen_chochin_rack_day()
    gen_kagaribi_brazier()
    gen_andon_wood_lit()
    gen_lantern_string_arch()
    gen_bonbori_pair()
    gen_bamboo_candles()
    gen_red_bench_tea()
    gen_shrine_broom_box()
    gen_gravel_rake_pat()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
