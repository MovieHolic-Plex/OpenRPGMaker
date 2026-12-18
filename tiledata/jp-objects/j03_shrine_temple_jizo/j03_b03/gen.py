#!/usr/bin/env python3
"""
J03 (j03_shrine_temple_jizo) — Batch j03_b03
Japanese Shrine Core Worship Objects (신사 참배 핵심 기물: 새전함·에마·오미쿠지·수여소·봉납 술통 10종)
1-Pass pure pixel-art generator locked 100% to harness/object-gen-v2/palettes/fable-city.json.

Rules enforced:
- 100% locked to fable-city.json (pv = 0)
- Binary alpha only: 0 or 255 (av = 0)
- Zero pure black #000000 (0px)
- Form-Class 3/4 top-down orthographic RPG perspective (zero trapezoid narrowing, zero isometric side face)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

CLEAR = (0, 0, 0, 0)


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in raw["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette ramp {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


P, ALLOWED_RGB = load_palette()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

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

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.001)
                dy = (y - cy) / max(ry, 0.001)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, col)

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"{name}: binary alpha violation at ({x},{y}) a={a}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"{name}: pure black pixel at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"{name}: palette violation at ({x},{y}) rgb={(r,g,b)}"
        self.img.save(PIECES_DIR / f"{name}.png")


# ==============================================================================
# 1. jp-j03-saisen-box-lg (48x48, 3x3, Form-Class A)
# Grand cedar Japanese shrine offertory coin box (saisenbako) with slatted top
# grate, gold emblem, and thick red-white braided bell rope (suzuo) + brass bell
# ==============================================================================
def gen_saisen_box_lg() -> None:
    c = Canvas(48, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    kr = P["kuro"]
    yl = P["yellow"]
    orng = P["orange"]
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["stone"]
    strw = P["straw"]
    asp = P["asphalt"]

    # Ground contact shadow (top-left light -> bottom-right cast shadow)
    c.rect(5, 44, 45, 45, asp[0])
    c.hline(7, 44, 46, asp[0])

    # Carved granite threshold plinth blocks under left & right box feet
    for bx0, bx1 in ((4, 13), (34, 43)):
        c.rect(bx0, 41, bx1, 44, st[3])
        c.hline(bx0, bx1, 41, st[5])
        c.hline(bx0, bx1, 44, st[1])
        c.vline(bx0, 41, 44, st[1])
        c.vline(bx1, 41, 44, st[1])

    # Heavy carved zelkova/cedar base skirt & sled feet (y=40..43)
    c.rect(5, 40, 42, 42, dw[2])
    c.hline(5, 42, 40, wd[2])
    c.rect(5, 41, 12, 43, dw[3])
    c.hline(6, 11, 41, wd[3])
    c.rect(35, 41, 42, 43, dw[3])
    c.hline(36, 41, 41, wd[3])

    # Main Class-A chest body: parallel vertical sides (x=4..43, y=16..40)
    # 1) 3/4 Top Slatted Coin Grate Face (x=3..44, y=16..25 -> 10px deep!)
    c.rect(3, 16, 44, 25, wd[3])
    c.frame(3, 16, 44, 25, dw[1])
    # Inner recessed coin well (x=5..42, y=17..24)
    c.rect(5, 17, 42, 24, dw[0])

    # Crisp horizontal cedar jousan coin bars across the recessed top well
    for sy in (18, 20, 22, 24):
        for x in range(5, 43):
            grain = cd[5] if (x + sy) % 5 != 0 else cd[4]
            c.set(x, sy, grain)
            # Warm wood bevel on bar underside where room allows
            if sy < 24:
                c.set(x, sy + 1, dw[0] if x not in (23, 24) else wd[2])

    # Central longitudinal wooden spine & inner side cheeks of top grate
    c.rect(23, 17, 24, 24, cd[3])
    c.vline(23, 17, 24, cd[4])
    c.vline(4, 17, 24, cd[4])
    c.vline(43, 17, 24, cd[2])
    c.hline(4, 43, 16, cd[4])
    c.hline(3, 44, 16, dw[1])
    c.hline(4, 43, 17, cd[5])

    # Front top lip highlight (y=25) + 1px under-lip eave shadow (y=26)
    c.hline(3, 44, 25, cd[5])
    c.set(3, 25, dw[1])
    c.set(44, 25, dw[1])
    c.hline(4, 43, 26, dw[1])

    # Gleaming engraved gold/brass corner kanagu brackets on the 3/4 top rim
    for kx0, kx1 in ((3, 7), (40, 44)):
        c.hline(kx0, kx1, 16, yl[3])
        c.hline(kx0, kx1, 17, yl[4])
        c.hline(kx0, kx1, 24, yl[3])
        c.hline(kx0, kx1, 25, yl[4])
    c.vline(3, 16, 19, yl[3])
    c.vline(4, 16, 18, yl[5])
    c.vline(3, 22, 25, yl[3])
    c.vline(4, 23, 25, yl[5])
    c.vline(44, 16, 19, yl[2])
    c.vline(43, 16, 18, yl[4])
    c.vline(44, 22, 25, yl[2])
    c.vline(43, 23, 25, yl[4])

    # Tiny gleaming 5-yen coin resting on a grate bar!
    c.set(14, 20, yl[5])
    c.set(15, 20, yl[3])

    # 2) Front Vertical Chest Face (x=4..43, y=27..40)
    c.rect(4, 27, 43, 40, wd[4])
    c.vline(4, 26, 40, dw[1])
    c.vline(43, 26, 40, dw[1])
    c.hline(4, 43, 40, dw[1])

    # Rich horizontal cedar wood grain across front rails & stiles
    for y in range(27, 40):
        for x in range(5, 43):
            col = cd[3] if (y % 3 == 0) else (wd[4] if (x + y) % 7 != 0 else wd[5])
            if x >= 39:
                col = wd[3]
            c.set(x, y, col)

    # Thick timber stiles (left x=5..7, mid-left x=15..16, mid-right x=31..32, right x=40..42)
    for sx0, sx1 in ((5, 7), (15, 16), (31, 32), (40, 42)):
        for y in range(27, 40):
            c.hline(sx0, sx1, y, cd[4] if sx0 < 35 else cd[3])
        c.vline(sx0, 27, 39, cd[5] if sx0 < 35 else cd[3])

    # Three recessed wood panels: left (8..14), wide center crest panel (17..30), right (33..39)
    for px0, px1 in ((8, 14), (17, 30), (33, 39)):
        c.rect(px0, 29, px1, 38, wd[3])
        c.hline(px0, px1, 29, dw[2])
        c.vline(px0, 29, 38, dw[2])
        c.hline(px0 + 1, px1, 38, cd[4])
        c.vline(px1, 30, 38, cd[4])
        # Subtle warm wood plank lines inside panel
        for py in (32, 35):
            c.hline(px0 + 1, px1 - 1, py, wd[2])

    # Dark iron & gold-studded corner reinforcement straps on front chest
    for sx in (5, 6, 41, 42):
        for sy in (27, 28, 38, 39):
            c.set(sx, sy, kr[1])
    for stud_x, stud_y in ((6, 28), (6, 38), (41, 28), (41, 38), (15, 28), (32, 28), (15, 38), (32, 38)):
        c.set(stud_x, stud_y, yl[4])

    # Left & Right side panels: gold vertical calligraphy '奉' (left) & '納' (right)
    # Left panel '奉' (x=10..12, y=31..36)
    c.hline(10, 12, 31, yl[4])
    c.hline(9, 13, 33, yl[5])
    c.vline(11, 30, 36, yl[5])
    c.set(10, 35, yl[3])
    c.set(12, 35, yl[3])
    # Right panel '納' (x=35..37, y=31..36)
    c.vline(35, 31, 36, yl[4])
    c.set(35, 33, yl[5])
    c.frame(36, 31, 38, 36, yl[4])
    c.set(37, 33, yl[5])

    # Center recessed panel: Iconic gleaming Golden Shrine Kamon Crest (Mitsudomoe / Floral Medallion)
    cx, cy = 23.5, 33.5
    c.ellipse_fill(cx, cy, 3.6, 3.6, orng[2])
    c.ellipse_fill(cx, cy, 3.0, 3.0, yl[4])
    c.ellipse_fill(cx - 0.3, cy - 0.3, 2.2, 2.2, yl[5])
    # Swirling mitsudomoe comma triad dark accents inside golden crest
    for gx, gy in ((23, 32), (25, 33), (22, 34), (24, 35)):
        c.set(gx, gy, orng[2])
    for gx, gy in ((23, 31), (22, 33), (25, 32), (24, 34), (23, 35)):
        c.set(gx, gy, yl[5])

    # 3) Overhead Shrine Eave Beam + Large Brass Hon-Suzu Bell + Thick Red-White Braided Suzuo Rope!
    # Top dark cedar shrine lintel beam (y=0..2, x=14..33)
    c.rect(15, 0, 32, 1, dw[2])
    c.hline(16, 31, 2, dw[1])
    c.rect(22, 1, 25, 2, kr[2])  # iron suspension ring

    # Gleaming spherical brass shrine bell (hon-suzu) at x=19..28, y=2..9
    c.ellipse_fill(23.5, 5.5, 4.4, 3.6, yl[1])
    c.ellipse_fill(23.5, 5.5, 3.6, 2.9, yl[3])
    c.ellipse_fill(22.7, 4.7, 2.2, 1.8, yl[4])
    c.set(21, 4, yl[5])
    c.set(22, 4, yl[5])
    c.set(22, 3, yl[5])
    # Horizontal equatorial waist flange on brass suzu bell + dark sound slit at bottom
    c.hline(19, 28, 6, yl[4])
    c.set(19, 6, yl[2])
    c.set(28, 6, yl[2])
    c.hline(22, 25, 8, dw[0])
    c.set(23, 7, dw[1])
    c.set(24, 7, dw[1])

    # Thick Red-and-White Helical Braided Bell Rope (Suzuo) hanging y=9..26
    # Shadow of rope falling onto slatted grate (1px to the right)
    for ry in range(17, 25):
        c.set(27, ry, dw[0])

    # Golden decorative collar ring below bell (y=9..10)
    c.rect(21, 9, 26, 10, yl[3])
    c.hline(22, 25, 9, yl[5])

    # Thick 4px braided red & white diagonal twists (x=22..25, y=11..22)
    for ry in range(11, 23):
        c.set(21, ry, dw[1])
        c.set(26, ry, dw[1])
        for rx in range(22, 26):
            # Diagonal barber-pole twist of crimson & pure white hemp strands
            band = ((rx - 22) + ry) % 4
            if band in (0, 1):
                col = rd[4] if rx in (22, 23) else rd[3]
                if band == 0 and rx == 22:
                    col = rd[5]
            else:
                col = wh[6] if rx in (22, 23) else wh[4]
                if rx == 25:
                    col = cw[3]
            c.set(rx, ry, col)

    # Lower gold/crimson binding knot at y=22..23 & splayed sacred hemp/red-white tassel at y=23..27
    c.rect(21, 22, 26, 23, yl[4])
    c.set(21, 22, yl[2])
    c.set(26, 23, yl[2])
    tassel_rows = [
        (24, [rd[3], wh[5], strw[4], rd[4], wh[6], strw[3]]),
        (25, [rd[2], wh[5], strw[5], rd[3], wh[4], strw[3], rd[2]]),
        (26, [strw[3], wh[4], strw[4], rd[3], strw[5], wh[3], strw[2]]),
        (27, [CLEAR, strw[3], CLEAR, strw[4], r_col := rd[2], strw[3], CLEAR]),
    ]
    for ty, cols in tassel_rows:
        start_x = 24 - len(cols) // 2
        for i, tc in enumerate(cols):
            if tc != CLEAR:
                c.set(start_x + i, ty, tc)

    c.save("jp-j03-saisen-box-lg")


# ==============================================================================
# 2. jp-j03-saisen-box-sm (32x32, 2x2, Form-Class A)
# Modest weathered wooden rural shrine offertory box with dark iron straps,
# iron padlock, mossy stone feet, and 8px 3/4 slatted coin top
# ==============================================================================
def gen_saisen_box_sm() -> None:
    c = Canvas(32, 32)
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    ch = P["cha"]
    st = P["stone"]
    ib = P["ibushi"]
    kr = P["kuro"]
    ms = P["moss"]
    yl = P["yellow"]
    crm = P["cream"]
    asp = P["asphalt"]

    # Ground contact shadow
    c.rect(5, 28, 29, 29, asp[0])
    c.hline(6, 28, 30, asp[0])

    # Weathered mossy granite support stones (left x=4..10, right x=21..27, y=26..28)
    for bx0, bx1 in ((4, 10), (21, 27)):
        c.rect(bx0, 26, bx1, 28, st[3])
        c.hline(bx0, bx1, 26, st[4])
        c.hline(bx0, bx1, 28, st[1])
        c.vline(bx0, 26, 28, st[1])
        c.vline(bx1, 26, 28, st[1])
    # Touch of damp forest moss on the left stone foot & lower box corner
    c.set(5, 26, ms[3])
    c.set(6, 27, ms[2])
    c.set(5, 27, ms[1])
    c.set(25, 27, ms[2])

    # Class-A 3/4 Top Slatted Coin Grate Face (x=3..28, y=7..14 -> 8px deep!)
    c.rect(3, 7, 28, 14, wd[3])
    c.frame(3, 7, 28, 14, dw[1])
    c.hline(4, 27, 8, cd[4])
    # Recessed slatted well (x=5..26, y=8..13)
    c.rect(5, 8, 26, 13, dw[0])
    for sy in (9, 11, 13):
        for x in range(5, 27):
            # Weathered grey-brown cedar slats
            col = st[3] if (x * 3 + sy) % 7 == 0 else (cd[4] if x < 22 else cd[3])
            c.set(x, sy, col)
    # Center divider bar on grate
    c.vline(15, 8, 13, wd[3])
    c.vline(16, 8, 13, wd[2])
    # Tiny 5-yen brass coin sitting by the coin slot
    c.set(11, 11, yl[4])

    # Front lip (y=14) + 1px under-lip eave shadow (y=15)
    c.hline(4, 27, 14, cd[4])
    c.hline(4, 27, 15, dw[1])

    # Dark wrought-iron corner straps on the 3/4 top rim
    for ix0, ix1 in ((3, 6), (25, 28)):
        c.hline(ix0, ix1, 7, kr[1])
        c.hline(ix0, ix1, 8, kr[3])
        c.hline(ix0, ix1, 14, kr[2])
    c.set(5, 8, ib[5])
    c.set(26, 8, ib[5])
    c.set(5, 14, ib[5])
    c.set(26, 14, ib[5])

    # Front Vertical Weathered Plank Body (x=4..27, y=16..26)
    for y in range(16, 27):
        for x in range(4, 28):
            if x in (4, 27) or y == 26:
                c.set(x, y, dw[1])
            elif y in (19, 23):
                # Plank seam lines
                c.set(x, y, dw[2])
            else:
                # Weathered rural cedar planks with subtle grain & lichen age
                if (x + y * 2) % 9 == 0:
                    col = st[2]
                elif x >= 23:
                    col = wd[2]
                elif (x * 5 + y) % 6 == 0:
                    col = ch[4]
                else:
                    col = wd[3] if y > 20 else cd[3]
                c.set(x, y, col)

    # Heavy black wrought-iron vertical corner straps & rivets on front body
    for sx0, sx1 in ((5, 6), (25, 26)):
        c.rect(sx0, 15, sx1, 26, kr[1])
        c.vline(sx0, 16, 25, kr[2])
        for ry in (17, 21, 25):
            c.set(sx0, ry, ib[4])

    # Faded vertical wooden calligraphy plaque in center ("賽銭") + iron lock hasp
    c.rect(13, 17, 18, 24, crm[3])
    c.frame(13, 17, 18, 24, dw[2])
    c.rect(14, 18, 17, 23, crm[4])
    # Tiny dark ink kanji strokes
    c.hline(15, 16, 19, dw[1])
    c.set(15, 20, dw[2])
    c.hline(15, 16, 22, dw[1])

    # Iron hasp & small weathered padlock at top-center (x=15..16, y=15..18)
    c.rect(15, 14, 16, 16, kr[2])
    c.rect(15, 17, 16, 18, kr[1])
    c.set(15, 17, ib[4])

    c.save("jp-j03-saisen-box-sm")


# ==============================================================================
# 3. jp-j03-ema-rack-full (48x32, 3x2, Form-Class A)
# Roofed cedar Japanese shrine ema rack densely hung with rows of pentagonal
# pale-wood wish plaques tied with crimson cords
# ==============================================================================
def gen_ema_rack_full() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    kw = P["kawara"]
    ib = P["ibushi"]
    crm = P["cream"]
    rd = P["red"]
    yl = P["yellow"]
    bl = P["blue"]
    fl = P["foliage"]
    st = P["stone"]
    asp = P["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 45, 30, asp[0])
    c.hline(9, 42, 28, asp[0])

    # 3/4 Granite & Cedar Post Footings (left x=3..8, right x=39..44, y=26..29)
    for fx0, fx1 in ((3, 8), (39, 44)):
        c.rect(fx0, 26, fx1, 29, st[3])
        c.hline(fx0, fx1, 26, st[5])  # 3/4 top face of base block
        c.hline(fx0, fx1, 27, st[4])
        c.hline(fx0, fx1, 29, st[1])
        c.vline(fx0, 26, 29, st[1])
        c.vline(fx1, 26, 29, st[1])

    # Main vertical cedar posts (x=4..6 and x=41..43, y=9..27) + bottom tie rail
    for px0, px1 in ((4, 6), (41, 43)):
        c.rect(px0, 9, px1, 27, wd[3])
        c.vline(px0, 10, 26, cd[4])
        c.vline(px0 + 1, 10, 26, cd[3])
        c.vline(px1, 9, 27, dw[1])
    # Lower horizontal structural rail (y=25..26)
    c.rect(6, 25, 41, 26, wd[3])
    c.hline(7, 40, 25, cd[4])
    c.hline(6, 41, 26, dw[1])

    # Recessed dark wood backing frame & 3 horizontal hanging bars inside (x=7..40, y=10..24)
    c.rect(7, 10, 40, 24, dw[1])
    for bar_y in (11, 16, 21):
        c.hline(7, 40, bar_y, wd[4])

    # Helper to draw an iconic 5x5 pentagonal pale-hinoki ema plaque with crimson cord
    def draw_ema(px: int, py: int, motif: int) -> None:
        # 1px drop shadow behind layered plaque
        c.rect(px + 1, py + 2, px + 5, py + 5, dw[0])
        # Pentagonal roof peak + pale-wood body (width 5: px..px+4, height 5: py..py+4)
        c.set(px + 2, py, crm[6])
        c.hline(px + 1, px + 3, py + 1, crm[5])
        c.rect(px, py + 2, px + 4, py + 4, crm[5])
        # Warm hinoki shading on right & bottom edge
        c.vline(px + 4, py + 2, py + 4, crm[3])
        c.hline(px, px + 4, py + 4, cd[5])
        c.set(px, py + 2, crm[6])
        # Crimson hanging cord tied at peak onto bar above
        c.set(px + 2, py - 1, rd[4])
        c.set(px + 2, py, rd[3])
        # Varied miniature painted ema artwork & ink wish strokes!
        if motif == 0:  # Red torii / sun motif + ink line
            c.set(px + 1, py + 2, rd[3])
            c.set(px + 2, py + 2, rd[4])
            c.set(px + 3, py + 3, dw[2])
        elif motif == 1:  # Golden horse / gourd crest
            c.set(px + 1, py + 2, yl[4])
            c.set(px + 2, py + 3, yl[3])
            c.set(px + 3, py + 2, dw[2])
        elif motif == 2:  # Blue wave / Fuji accent
            c.set(px + 1, py + 3, bl[4])
            c.set(px + 2, py + 2, bl[3])
            c.set(px + 3, py + 3, dw[2])
        else:  # Pine green / plum blossom accent
            c.set(px + 1, py + 2, fl[4])
            c.set(px + 3, py + 2, rd[4])
            c.set(px + 2, py + 3, dw[2])

    # Densely hang 3 lush overlapping rows of ema plaques (6 plaques per row = 18 plaques!)
    row_configs = [
        (12, [7, 13, 18, 24, 29, 35]),
        (17, [8, 14, 19, 25, 30, 35]),
        (21, [7, 13, 18, 24, 29, 35]),
    ]
    for r_idx, (ry, xs) in enumerate(row_configs):
        for c_idx, ex in enumerate(xs):
            draw_ema(ex, ry, (r_idx * 3 + c_idx) % 4)

    # Class-A 3/4 Pitched Dark-Tiled & Cedar Canopy Roof (x=2..45, y=1..9 -> 9px deep!)
    # Ridge pole (munagi) at y=1..2 with smoked-silver ibushi cap & gold end crests
    c.rect(2, 1, 45, 2, ib[2])
    c.hline(3, 44, 1, ib[5])
    c.hline(3, 44, 2, kw[3])
    c.set(3, 1, yl[4])
    c.set(3, 2, yl[3])
    c.set(44, 1, yl[4])
    c.set(44, 2, yl[3])

    # Sloped 3/4 front kawara tile roof plane (y=3..7) with vertical tile ribs
    for y in range(3, 8):
        for x in range(2, 46):
            if x in (2, 45):
                c.set(x, y, kw[0])
            else:
                rib = (x % 3 == 0)
                if rib:
                    col = kw[4] if y < 6 else kw[5]
                else:
                    col = kw[1] if (x % 3 == 2) else kw[2]
                    if y == 3:
                        col = kw[1]
                c.set(x, y, col)

    # Scalloped eave tile tips (y=8) + warm cedar fascia beam (y=9) + 1px deep eave shadow (y=10)
    for x in range(2, 46):
        if x in (2, 45):
            c.set(x, 8, kw[0])
        else:
            c.set(x, 8, ib[5] if x % 3 == 0 else kw[1])
    c.hline(3, 44, 9, cd[3])
    c.set(2, 9, dw[1])
    c.set(45, 9, dw[1])
    c.hline(4, 43, 10, dw[0])

    c.save("jp-j03-ema-rack-full")


# ==============================================================================
# 4. jp-j03-ema-rack-heart (32x32, 2x2, Form-Class A)
# Charming matchmaking/Inari shrine ema stand hung with pastel-pink heart and
# cute white fox-face wooden wish plaques
# ==============================================================================
def gen_ema_rack_heart() -> None:
    c = Canvas(32, 32)
    rd = P["red"]
    ak = P["aka"]
    pk = P["pink"]
    wh = P["white"]
    cw = P["coolwhite"]
    kw = P["kawara"]
    ib = P["ibushi"]
    yl = P["yellow"]
    dw = P["darkwood"]
    cd = P["cedar"]
    st = P["stone"]
    asp = P["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 29, 30, asp[0])

    # 3/4 Carved Stone Footings (left x=3..7, right x=24..28, y=26..29)
    for fx0, fx1 in ((3, 7), (24, 28)):
        c.rect(fx0, 26, fx1, 29, st[4])
        c.hline(fx0, fx1, 26, st[6])
        c.hline(fx0, fx1, 29, st[1])
        c.vline(fx0, 26, 29, st[1])
        c.vline(fx1, 26, 29, st[1])

    # Vermilion-lacquered shrine frame posts (x=4..5 and x=26..27, y=9..27) + lower rail
    for px0, px1 in ((4, 5), (26, 27)):
        c.vline(px0, 9, 26, rd[4])
        c.vline(px1, 9, 26, rd[2])
    c.vline(3, 9, 25, rd[0])
    c.vline(28, 9, 25, rd[0])
    c.hline(5, 26, 25, rd[3])
    c.hline(4, 27, 26, rd[1])

    # Open warm dark interior lattice bars (x=6..25, y=9..24)
    c.rect(6, 9, 25, 24, dw[1])
    c.hline(6, 25, 11, cd[4])
    c.hline(6, 25, 18, cd[4])

    # Helper: Pastel-pink heart-shaped enmusubi ema (5x5)
    def draw_heart_ema(hx: int, hy: int) -> None:
        # Crimson tie cord to bar
        c.set(hx + 2, hy - 1, rd[4])
        # Heart lobes: row 0 has (0,1) and (3,4); row 1..2 full 0..4; row 3 is 1..3; row 4 is 2
        c.set(hx + 1, hy, pk[5])
        c.set(hx + 3, hy, pk[4])
        c.hline(hx, hx + 4, hy + 1, pk[4])
        c.set(hx + 1, hy + 1, pk[5])
        c.set(hx, hy + 1, pk[5])
        c.hline(hx, hx + 4, hy + 2, pk[3])
        c.set(hx + 1, hy + 2, pk[4])
        c.set(hx + 2, hy + 2, wh[6])  # tiny ribbon/wish highlight
        c.hline(hx + 1, hx + 3, hy + 3, pk[3])
        c.set(hx + 3, hy + 3, pk[2])
        c.set(hx + 2, hy + 4, pk[2])
        # Drop shadow
        c.set(hx + 4, hy + 3, dw[0])
        c.set(hx + 3, hy + 4, dw[0])

    # Helper: Cute white Inari fox-face (kitsune) ema (5x5)
    def draw_fox_ema(fx: int, fy: int) -> None:
        c.set(fx + 2, fy - 1, rd[4])
        # Pointed fox ears with vermilion inner ear tips!
        c.set(fx, fy, rd[4])
        c.set(fx + 4, fy, rd[4])
        # White fox head tapering down to cute snout
        c.hline(fx, fx + 4, fy + 1, wh[6])
        c.set(fx + 2, fy + 1, wh[5])
        c.hline(fx, fx + 4, fy + 2, wh[6])
        # Curved happy closed fox eyes / brows
        c.set(fx + 1, fy + 2, dw[1])
        c.set(fx + 3, fy + 2, dw[1])
        c.hline(fx + 1, fx + 3, fy + 3, wh[5])
        c.set(fx + 1, fy + 3, rd[4])  # red cheek markings
        c.set(fx + 3, fy + 3, rd[4])
        c.set(fx + 2, fy + 4, cw[4])  # snout tip
        c.set(fx + 2, fy + 3, dw[1])  # tiny nose dot

    # Hang alternating Heart & Inari Fox plaques across 2 rows (3 per row = 6 distinct charms!)
    draw_heart_ema(7, 12)
    draw_fox_ema(13, 12)
    draw_heart_ema(19, 12)

    draw_fox_ema(7, 19)
    draw_heart_ema(13, 19)
    draw_fox_ema(19, 19)

    # Class-A 3/4 Vermilion-Trimmed Dark-Tiled Roof (x=2..29, y=2..8 -> 7px deep!)
    # Golden matchmaking jewel/heart ridge ornament at center top (x=15..16, y=1)
    c.hline(15, 16, 1, yl[5])
    c.rect(2, 2, 29, 3, ib[2])
    c.hline(3, 28, 2, ib[5])
    c.set(3, 2, yl[4])
    c.set(28, 2, yl[4])

    for y in range(3, 7):
        for x in range(2, 30):
            if x in (2, 29):
                c.set(x, y, kw[0])
            else:
                c.set(x, y, kw[4] if x % 3 == 0 else (kw[2] if x % 3 == 1 else kw[1]))

    # Bright vermilion eave fascia (y=7..8) + gold eave studs + 1px shadow (y=9)
    c.hline(2, 29, 7, rd[4])
    c.hline(2, 29, 8, rd[2])
    c.set(2, 7, rd[0])
    c.set(29, 7, rd[0])
    for gx in (6, 12, 19, 25):
        c.set(gx, 7, yl[4])
    c.hline(5, 26, 9, dw[0])

    c.save("jp-j03-ema-rack-heart")


# ==============================================================================
# 5. jp-j03-omikuji-rack (48x32, 3x2, Form-Class C)
# Japanese shrine wooden post rack strung with horizontal wires thickly tied
# with folded white paper omikuji fortune slips
# ==============================================================================
def gen_omikuji_rack() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    stl = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    crm = P["cream"]
    pk = P["pink"]
    st = P["stone"]
    asp = P["asphalt"]

    # Ground contact shadow under T-footings and dappled under paper wires
    c.rect(4, 29, 10, 30, asp[0])
    c.rect(22, 29, 27, 30, asp[0])
    c.rect(39, 29, 45, 30, asp[0])
    for sx in range(10, 40, 2):
        c.set(sx, 29, asp[0])

    # Form-Class C 3/4 T-shaped post base footings (back foot stepped higher/darker, front foot lower/brighter!)
    for px in (5, 23, 41):
        # Back offset footing block (y=25..26)
        c.rect(px - 2, 25, px + 3, 26, st[2])
        c.hline(px - 2, px + 3, 25, st[4])
        # Front footing block (y=27..29)
        c.rect(px - 2, 27, px + 3, 29, st[3])
        c.hline(px - 2, px + 3, 27, st[5])
        c.hline(px - 2, px + 3, 29, st[1])
        c.vline(px - 2, 25, 29, st[1])
        c.vline(px + 3, 25, 29, st[1])

    # Top cedar tie beam (x=4..43, y=5..7) with 2px 3/4 top face + 1px front
    c.hline(4, 43, 5, cd[5])
    c.hline(4, 43, 6, cd[3])
    c.hline(4, 43, 7, dw[1])

    # Three sturdy vertical cedar posts (left x=4..6, center x=23..24, right x=41..43, y=4..27)
    for px0, px1 in ((4, 6), (23, 24), (41, 43)):
        # 3/4 post cap with銅/dark metal weather cap
        c.hline(px0, px1, 3, stl[5])
        c.hline(px0, px1, 4, stl[2])
        for y in range(5, 28):
            c.set(px0, y, cd[5] if px0 != 41 else cd[4])
            if px1 - px0 == 2:
                c.set(px0 + 1, y, cd[3])
            c.set(px1, y, dw[2])
        c.vline(px0 - 1, 4, 26, dw[1])

    # Small traditional wooden header plaque on center post ("みくじ掛" x=19..28, y=1..6)
    c.rect(19, 1, 28, 6, crm[5])
    c.frame(19, 1, 28, 6, dw[2])
    c.hline(20, 27, 2, crm[6])
    for kx in (21, 23, 25, 26):
        c.set(kx, 3, dw[1])
        c.set(kx, 4, dw[2] if kx % 2 else dw[1])

    # 4 horizontal taut stainless wires spanning left bay (7..22) & right bay (25..40)
    wire_ys = [10, 15, 20, 25]
    for wy in wire_ys:
        c.hline(7, 22, wy, stl[3])
        c.hline(25, 40, wy, stl[3])

    # Thickly tied clusters of knotted white omikuji paper slips along every wire!
    # Distinct 2px bowtie knots separated by 1px wire/shadow gaps so every slip pops individually
    for w_idx, wy in enumerate(wire_ys):
        for bay_x0, bay_x1 in ((7, 22), (25, 40)):
            offset = (w_idx % 2)
            x = bay_x0 + offset
            while x <= bay_x1:
                slot = ((x - bay_x0) // 3 + w_idx * 5) % 9
                is_sakura = (slot == 7)  # occasional lucky pale-pink sakura omikuji knot
                c_hi = pk[5] if is_sakura else wh[6]
                c_mid = pk[4] if is_sakura else wh[5]
                c_sh = pk[3] if is_sakura else cw[3]

                # Left half of knotted folded paper slip
                c.set(x, wy, c_hi)
                c.set(x, wy - 1, c_hi if (slot % 2 == 0) else crm[6])
                c.set(x, wy + 1, c_mid)
                if slot in (0, 2, 4, 6, 8):
                    c.set(x, wy + 2, c_sh)

                # Right half of knot (2px wide bow/tail) + 1px wire breathing gap after it
                if x + 1 <= bay_x1 and slot != 3:
                    c.set(x + 1, wy, c_mid)
                    if slot % 3 == 1:
                        c.set(x + 1, wy - 1, c_mid)
                    c.set(x + 1, wy + 1, c_sh)
                    x += 3
                else:
                    x += 2

    c.save("jp-j03-omikuji-rack")


# ==============================================================================
# 6. jp-j03-omikuji-booth (32x32, 2x2, Form-Class A)
# Vermilion-draped shrine fortune table holding hexagonal wooden omikuji shaker
# cylinders, '100円' coin box, and folded fortune drawers
# ==============================================================================
def gen_omikuji_booth() -> None:
    c = Canvas(32, 32)
    rd = P["red"]
    mp = P["maple"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    crm = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    kr = P["kuro"]
    asp = P["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 29, 29, asp[0])
    c.hline(5, 28, 30, asp[0])

    # Class-A Vermilion-Draped Shrine Fortune Table (x=3..28, y=11..28)
    # 1) 3/4 Rectangular Vermilion Felt Table Top (x=3..28, y=11..18 -> 8px deep!)
    c.rect(3, 11, 28, 18, rd[3])
    c.hline(3, 28, 11, mp[1])
    c.vline(3, 11, 28, mp[0])
    c.vline(28, 11, 28, mp[0])
    # Subtle woven felt sheen on top plane
    for y in range(12, 18):
        for x in range(4, 28):
            c.set(x, y, rd[4] if (y <= 14 and (x + y) % 5 != 0) else rd[3])
    # Crisp 1px bright front table edge fold (y=18) + 1px under-fold shadow (y=19)
    c.hline(4, 27, 18, rd[5])
    c.hline(4, 27, 19, mp[2])

    # 2) Front Vertical Vermilion Table Skirt (x=4..27, y=20..28) with vertical fabric pleats
    for y in range(20, 28):
        for x in range(4, 28):
            pleat = (x % 4 == 0)
            col = mp[2] if pleat else (rd[2] if y > 24 else rd[3])
            if x % 4 == 1 and y < 26:
                col = rd[4]
            c.set(x, y, col)
    c.hline(3, 28, 28, mp[0])
    # Golden trim fringe / crest band along lower skirt + white ceremonial paper apron sign ("おみくじ")
    c.hline(4, 27, 26, yl[3])
    c.rect(12, 20, 19, 26, wh[6])
    c.frame(12, 20, 19, 26, cw[2])
    # Red top header & vertical dark brush characters on front apron
    c.hline(13, 18, 21, rd[4])
    for ay in (23, 24, 25):
        c.set(14, ay, kr[1])
        c.set(17, ay, kr[1])
    c.set(15, 22, yl[4])
    c.set(16, 22, yl[4])

    # --- Props Arranged Cleanly in 3/4 on the Table Top ---

    # A) Right-back: Cedar Wooden Omikuji Fortune Drawer Cabinet (x=18..27, y=3..14)
    # 3/4 Cabinet Top (y=3..6, 4px deep mini-cabinet top)
    c.rect(18, 3, 27, 6, cd[4])
    c.frame(18, 3, 27, 6, dw[1])
    c.hline(19, 26, 4, cd[5])
    c.hline(19, 26, 6, cd[6])
    # Front grid of 2x3 numbered wooden drawers (y=7..14)
    c.rect(18, 7, 27, 14, wd[2])
    c.vline(18, 6, 14, dw[1])
    c.vline(27, 6, 14, dw[1])
    c.hline(18, 27, 14, dw[1])
    for dy in (7, 10, 12):
        for dx0, dx1 in ((19, 22), (23, 26)):
            c.rect(dx0, dy, dx1, dy + 1, cd[4])
            c.set(dx0 + 1, dy, yl[4])  # tiny brass drawer pull
            c.set(dx0 + 2, dy + 1, wh[5])  # tiny white slip peeking
    # Shadow cast by cabinet on red felt
    c.hline(19, 27, 15, mp[1])

    # B) Center: Pale Hinoki '100円' Coin Offering Box (x=12..17, y=10..17)
    # 3/4 top with dark coin drop slot (y=10..12)
    c.rect(12, 10, 17, 12, crm[5])
    c.frame(12, 10, 17, 12, dw[2])
    c.hline(13, 16, 11, dw[0])  # dark coin slot!
    c.set(14, 10, yl[5])  # gleaming 100-yen coin entering slot
    # Front face of coin box (y=13..17) with tiny white '100' label
    c.rect(12, 13, 17, 17, cd[4])
    c.frame(12, 13, 17, 17, dw[1])
    c.rect(13, 14, 16, 16, wh[6])
    c.set(13, 15, rd[3])  # '1'
    c.set(15, 15, kr[1])  # '00'
    c.set(16, 15, kr[1])

    # C) Left: Pair of Hexagonal Cedar Omikuji Shaker Cylinders (x=4..11, y=6..16)
    # Back-left tall standing hexagonal shaker cylinder (x=4..7, y=6..14)
    c.rect(4, 7, 7, 14, cd[3])
    c.hline(4, 7, 6, crm[5])   # hexagonal 3/4 top cap
    c.hline(4, 7, 7, crm[6])
    c.set(5, 6, dw[0])         # stick hole
    c.set(5, 5, crm[6])        # bamboo fortune stick tip peeking out!
    c.vline(4, 8, 13, cd[5])   # bright left facet
    c.vline(5, 8, 13, cd[4])   # mid facet
    c.vline(6, 8, 13, wd[3])   # shaded right facet
    c.vline(7, 7, 14, dw[1])
    c.hline(4, 6, 9, kr[2])    # dark metal hoop band
    c.hline(4, 6, 13, kr[2])
    c.hline(4, 7, 14, dw[1])

    # Front-left second hexagonal wooden omikuji shaker cylinder (x=8..11, y=9..16)
    c.rect(8, 10, 11, 16, cd[3])
    c.hline(8, 11, 9, crm[5])  # hexagonal 3/4 top cap
    c.hline(8, 11, 10, crm[6])
    c.set(9, 9, dw[0])         # center stick hole
    c.vline(8, 11, 15, cd[5])  # bright left facet
    c.vline(9, 11, 15, cd[4])  # mid facet
    c.vline(10, 11, 15, wd[3]) # shaded right facet
    c.vline(11, 10, 16, dw[1])
    c.hline(8, 10, 12, kr[2])  # dark metal hoop band
    c.hline(8, 10, 15, kr[2])
    c.hline(8, 11, 16, dw[1])
    c.hline(5, 11, 17, mp[1])

    c.save("jp-j03-omikuji-booth")


# ==============================================================================
# 7. jp-j03-juyosho-booth (64x48, 4x3, Form-Class A)
# Elegant Japanese shrine charm counter pavilion (juyosho) with dark-tiled roof,
# crimson/gold omamori amulet displays, and warm interior glow
# ==============================================================================
def gen_juyosho_booth() -> None:
    c = Canvas(64, 48)
    kw = P["kawara"]
    ib = P["ibushi"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    crm = P["cream"]
    wh = P["white"]
    yl = P["yellow"]
    orng = P["orange"]
    rd = P["red"]
    nv = P["navy"]
    bl = P["blue"]
    pk = P["pink"]
    tl = P["teal"]
    st = P["stone"]
    kr = P["kuro"]
    asp = P["asphalt"]

    # Ground contact shadow
    c.rect(5, 45, 61, 46, asp[0])
    c.hline(7, 60, 47, asp[0])

    # Granite foundation plinth (x=4..59, y=43..44)
    c.rect(4, 43, 59, 44, st[4])
    c.hline(4, 59, 43, st[5])
    c.hline(4, 59, 44, st[2])
    c.set(4, 43, st[1])
    c.set(59, 43, st[1])
    c.set(4, 44, st[1])
    c.set(59, 44, st[1])

    # Front Cedar Lattice Counter Wainscoting (koshi-ita: x=5..58, y=35..42)
    c.rect(5, 35, 58, 42, wd[3])
    c.vline(5, 35, 42, dw[1])
    c.vline(58, 35, 42, dw[1])
    c.hline(5, 58, 42, dw[1])
    # Vertical hinoki lattice ribs across the counter front, divided into 3 bays
    for x in range(7, 57):
        if x in (22, 23, 40, 41):
            c.vline(x, 35, 41, cd[4] if x % 2 == 0 else wd[2])
        else:
            col = cd[4] if x % 2 == 0 else wd[2]
            c.vline(x, 36, 41, col)
    c.hline(6, 57, 36, dw[2])  # shadow directly beneath counter overhang

    # Warm Glowing Shrine Pavilion Interior Window (x=6..57, y=16..28)
    # Back shoji & golden lantern-lit cedar interior wall
    for y in range(16, 29):
        for x in range(8, 56):
            # Warm radial lantern glow warmer near center & upper lamps
            dist = abs(x - 32)
            if y < 22 and dist < 18:
                col = yl[5] if (x + y) % 5 != 0 else crm[6]
            elif dist < 21:
                col = crm[5] if y < 25 else crm[4]
            else:
                col = cd[5] if y < 24 else cd[4]
            c.set(x, y, col)

    # Delicate back-wall cedar shoji lattice & wooden amulet shelf inside
    for gx in (16, 24, 39, 47):
        c.vline(gx, 19, 28, cd[3])
    c.hline(9, 54, 24, cd[3])

    # Two warm hanging interior paper lanterns (x=20 and x=43, y=19..22)
    for lx in (20, 43):
        c.rect(lx - 1, 20, lx + 1, 22, yl[5])
        c.hline(lx - 1, lx + 1, 19, dw[2])
        c.hline(lx - 1, lx + 1, 22, orng[3])

    # Back-wall tiered wooden amulet & calligraphy plaque display behind center counter (no baked-in NPC)
    c.rect(27, 21, 36, 28, cd[3])
    c.frame(27, 21, 36, 28, dw[2])
    c.rect(28, 22, 35, 27, wd[2])
    c.hline(28, 35, 24, cd[5])
    c.hline(28, 35, 26, cd[5])
    for ax, col in ((29, rd[4]), (31, wh[6]), (33, yl[5]), (34, bl[4])):
        c.set(ax, 23, col)
    for ax, col in ((29, pk[4]), (31, rd[4]), (33, wh[6]), (34, yl[4])):
        c.set(ax, 25, col)
    c.rect(30, 27, 33, 28, crm[6])  # stacked fortune paper box on rear counter

    # Back-wall Hamaya arrow & Ofuda display stand on right interior (x=48..54, y=21..27)
    c.rect(49, 23, 53, 27, wd[3])
    for ax in (50, 52):
        c.vline(ax, 20, 24, wh[6])
        c.set(ax, 22, rd[4])

    # Sturdy Cedar Pavilion Corner & Bay Pillars (x=5..7, x=22..23, x=56..58, y=16..34)
    for px0, px1 in ((5, 7), (56, 58)):
        c.rect(px0, 16, px1, 34, cd[3])
        c.vline(px0, 16, 34, cd[5])
        c.vline(px1, 16, 34, dw[1])
    c.vline(4, 16, 34, dw[1])
    c.vline(59, 16, 34, dw[1])

    # Ceremonial Deep-Indigo / Royal Shrine Curtain Valance (Manmaku) under Eave (x=8..55, y=16..19)
    for x in range(8, 56):
        c.set(x, 16, nv[0])
        c.set(x, 17, nv[2] if (x % 4 != 0) else nv[1])
        c.set(x, 18, nv[3] if (x % 4 != 0) else nv[1])
        if (x // 4) % 2 == 0:
            c.set(x, 19, wh[5] if x % 4 == 2 else nv[2])
    # Tiny white shrine crests along the indigo valance
    for cx_m in (13, 25, 38, 50):
        c.set(cx_m, 17, wh[6])
        c.set(cx_m + 1, 18, wh[5])

    # Traditional Pale-Hinoki Vertical Signboard '授与所' mounted on Left Pillar (x=3..7, y=19..29)
    c.rect(3, 19, 7, 29, crm[5])
    c.frame(3, 19, 7, 29, dw[1])
    c.set(5, 21, kr[1])
    c.set(4, 22, kr[1])
    c.set(5, 24, kr[1])
    c.set(5, 25, kr[2])
    c.set(5, 27, kr[1])
    c.set(6, 27, kr[2])

    # Class-A 3/4 Wide Hinoki Charm Display Counter Top (x=4..59, y=29..35 -> 7px deep!)
    c.rect(4, 29, 59, 34, cd[5])
    c.hline(4, 59, 29, dw[2])
    c.hline(5, 58, 34, cd[6])  # bright front counter edge
    c.hline(4, 59, 35, cd[3])  # thick counter lip front face
    c.vline(4, 29, 35, dw[1])
    c.vline(59, 29, 35, dw[1])

    # Five Neat Wooden Display Trays filled with Colorful Brocade Omamori, Ofuda & Hamaya!
    # Tray 1 (x=8..16): Crimson & Gold Luck Omamori pouches
    c.rect(8, 30, 16, 33, dw[2])
    for ox in (9, 11, 13, 15):
        c.set(ox, 31, rd[4])
        c.set(ox, 32, rd[3])
        c.set(ox, 30, yl[4])  # gold knot

    # Tray 2 (x=18..26): Indigo & Sky-Blue Academic/Traffic Omamori pouches
    c.rect(18, 30, 26, 33, dw[2])
    for ox in (19, 21, 23, 25):
        c.set(ox, 31, bl[4] if ox % 4 == 3 else nv[3])
        c.set(ox, 32, bl[3])
        c.set(ox, 30, wh[6])

    # Tray 3 (x=28..35): Pink Matchmaking & Jade Health Omamori pouches
    c.rect(28, 30, 35, 33, dw[2])
    for i, ox in enumerate((29, 31, 33, 34)):
        c.set(ox, 31, pk[4] if i < 2 else tl[4])
        c.set(ox, 32, pk[3] if i < 2 else tl[3])
        c.set(ox, 30, yl[5])

    # Tray 4 (x=37..45): Crisp White Paper Ofuda Talismans with Red Seals & Gold Cord
    c.rect(37, 30, 45, 33, dw[2])
    for ox in (38, 41, 44):
        c.rect(ox, 30, ox + 1, 33, wh[6])
        c.set(ox, 31, rd[4])
        c.set(ox + 1, 32, yl[4])

    # Tray 5 (x=47..55): Golden Bell Charms & White Feathered Hamaya Arrow Stand!
    c.rect(47, 30, 55, 33, wd[2])
    for ox in (48, 50):
        c.set(ox, 31, yl[5])
        c.set(ox, 32, orng[3])
    # Upright miniature white-feathered Hamaya lucky arrows at right end of counter (x=52..55, y=25..32)
    c.rect(52, 29, 55, 32, cd[3])
    c.vline(53, 25, 30, wh[6])
    c.set(52, 26, rd[4])
    c.vline(55, 26, 30, wh[6])
    c.set(54, 27, yl[4])

    # Class-A 3/4 Grand Dark-Tiled Japanese Kawara Pavilion Roof (x=2..61, y=1..15 -> 15px deep!)
    # Ornate raised ridge beam (munagi: x=4..59, y=1..3) with silver-grey courses & gold onigawara end crests
    c.rect(4, 1, 59, 3, ib[2])
    c.hline(5, 58, 1, ib[5])
    c.hline(5, 58, 2, ib[3])
    c.hline(5, 58, 3, kw[1])
    for ox in (4, 5, 58, 59):
        c.vline(ox, 1, 3, ib[4])
    c.set(5, 2, yl[4])
    c.set(58, 2, yl[4])
    c.hline(30, 33, 1, yl[4])  # central golden shrine crest on ridge

    # Sloping 3/4 Kawara tile roof surface (x=2..61, y=4..13)
    for y in range(4, 14):
        inset = 1 if y < 6 else 0
        x0, x1 = 2 + inset, 61 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                c.set(x, y, kw[0])
            elif x in (x0 + 1, x1 - 1):
                # Decorative descending gable barge-board / kudari-mune ridge
                c.set(x, y, ib[4] if y % 2 == 0 else kw[3])
            else:
                # Rhythmic vertical rounded kawara tile rolls every 3px + subtle horizontal tile course steps
                mod = x % 3
                if mod == 0:
                    col = kw[5] if y >= 10 else (kw[4] if y >= 6 else kw[3])
                    if y % 3 == 0:
                        col = kw[3]
                elif mod == 1:
                    col = kw[2] if y % 3 != 0 else kw[1]
                else:
                    col = kw[1] if y < 12 else kw[2]
                c.set(x, y, col)

    # Row of round eave-end tiles (nokimaru-gawara: y=14) + golden-white rafter tails (y=15)
    c.set(2, 14, kw[0])
    c.set(61, 14, kw[0])
    for x in range(3, 61):
        c.set(x, 14, ib[6] if x % 3 == 0 else kw[1])
    c.hline(3, 60, 15, dw[2])
    for x in range(5, 59, 3):
        c.set(x, 15, crm[5])  # crisp painted rafter ends (taruki-bana)

    c.save("jp-j03-juyosho-booth")


# ==============================================================================
# 8. jp-j03-sake-barrels-wall (48x32, 3x2, Form-Class A)
# Iconic Meiji-Jingu style stacked display wall of decorative straw-wrapped
# Japanese ceremonial sake barrels (komodaru) under a wooden eave
# ==============================================================================
def gen_sake_barrels_wall() -> None:
    c = Canvas(48, 32)
    kw = P["kawara"]
    ib = P["ibushi"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    strw = P["straw"]
    wh = P["white"]
    crm = P["cream"]
    nv = P["navy"]
    rd = P["red"]
    yl = P["yellow"]
    fl = P["foliage"]
    st = P["stone"]
    kr = P["kuro"]
    asp = P["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 45, 30, asp[0])

    # Stone foundation blocks + dark cedar display platform (x=3..44, y=26..29)
    for bx0, bx1 in ((3, 8), (21, 26), (39, 44)):
        c.rect(bx0, 27, bx1, 29, st[3])
        c.hline(bx0, bx1, 27, st[5])
        c.hline(bx0, bx1, 29, st[1])
    c.rect(3, 26, 44, 27, wd[3])
    c.hline(4, 43, 26, cd[4])
    c.hline(3, 44, 27, dw[1])

    # Cedar side timber posts & dark inner display rack backdrop (x=3..44, y=8..26)
    c.rect(5, 8, 42, 25, dw[0])
    for px0, px1 in ((3, 4), (43, 44)):
        c.rect(px0, 8, px1, 26, wd[3])
        c.vline(px0, 9, 25, cd[4])
        c.vline(px1, 8, 26, dw[1])

    # Helper: Draw one plump straw-wrapped Komodaru sake barrel (7px wide x 5px tall + top rim)
    def draw_komodaru(bx: int, by: int, brand: int, show_top: bool) -> None:
        # Optional 1px 3/4 woven straw top rim so stacked barrels read cylindrical!
        if show_top:
            c.hline(bx + 1, bx + 5, by - 1, strw[4])
            c.set(bx + 1, by - 1, strw[5])
        # Barrel silhouette (rounded corners via darker straw edge at bx, bx+6)
        for dy in range(5):
            y = by + dy
            for dx in range(7):
                x = bx + dx
                if dx == 0:
                    col = strw[3] if dy in (1, 2, 3) else strw[1]
                elif dx == 6:
                    col = strw[1] if dy in (1, 2, 3) else dw[0]
                elif dx == 1:
                    col = strw[5] if dy < 3 else strw[4]
                elif dx == 5:
                    col = strw[2]
                else:
                    col = strw[4]
                c.set(x, y, col)

        # Traditional dark-green/black woven binding ropes at top (by), middle flanks & bottom (by+4)
        for dx in (1, 3, 5):
            c.set(bx + dx, by, kr[1])
            c.set(bx + dx, by + 4, kr[1])
        c.set(bx + 1, by + 2, kr[2])
        c.set(bx + 5, by + 2, kr[1])
        c.set(bx + 2, by, strw[5])
        c.set(bx + 4, by, strw[3])

        # Center 3x3 decorative Japanese brewery label (x=bx+2..bx+4, y=by+1..by+3)
        c.rect(bx + 2, by + 1, bx + 4, by + 3, wh[6] if brand % 2 == 0 else crm[6])
        if brand == 0:  # Bold indigo brewery calligraphy circle
            c.set(bx + 3, by + 1, nv[2])
            c.set(bx + 2, by + 2, nv[3])
            c.set(bx + 4, by + 2, nv[2])
            c.set(bx + 3, by + 3, nv[1])
        elif brand == 1:  # Vermilion rising-sun & gold crest
            c.set(bx + 3, by + 2, rd[4])
            c.set(bx + 3, by + 1, rd[3])
            c.set(bx + 2, by + 3, kr[1])
            c.set(bx + 4, by + 3, yl[4])
        elif brand == 2:  # Sacred green pine & indigo kanji
            c.set(bx + 2, by + 1, fl[3])
            c.set(bx + 3, by + 1, fl[4])
            c.set(bx + 3, by + 2, kr[1])
            c.set(bx + 4, by + 3, rd[3])
        elif brand == 3:  # Golden gourd emblem + crimson seal
            c.set(bx + 3, by + 1, yl[4])
            c.set(bx + 3, by + 2, yl[3])
            c.set(bx + 2, by + 2, kr[1])
            c.set(bx + 4, by + 3, rd[4])
        else:  # Navy vertical brush strokes + red hanko stamp
            c.set(bx + 3, by + 1, kr[1])
            c.set(bx + 3, by + 2, nv[1])
            c.set(bx + 3, by + 3, kr[1])
            c.set(bx + 2, by + 3, rd[4])

    # 3 stacked rows x 5 columns = 15 distinct komodaru barrels!
    # Columns at x = 6, 13, 20, 27, 34 (each 7px wide -> spans x=6..40 cleanly inside x=5..42)
    barrel_xs = [6, 14, 21, 28, 36]
    # Wait: let's space 5 barrels evenly across x=5..42 (width 38px: 5*7=35px + gaps -> 5, 13, 21, 29, 36 or tight 6, 13, 20, 27, 34 -> 6..40, centered if 6,13,20,27,34 has left gap 1 (x=5) and right gap 2 (x=41,42); let's use [6, 13, 21, 28, 35] -> spans 6..41!)
    barrel_xs = [6, 13, 21, 28, 35]
    tier_ys = [(10, True), (15, False), (21, False)]
    # Horizontal cedar shelf battens between tiers (y=15, y=20)
    c.hline(5, 42, 15, wd[2])
    c.hline(5, 42, 20, wd[3])

    for r_i, (ty, top_flag) in enumerate(tier_ys):
        row_y = 9 if r_i == 0 else (15 if r_i == 1 else 21)
        for c_i, bx in enumerate(barrel_xs):
            draw_komodaru(bx, row_y, (r_i * 2 + c_i) % 5, show_top=(r_i == 0))

    # Small white wooden '奉納' dedication plaque centered under the eave (x=21..26, y=7..9)
    # Placed right on the eave beam so all 15 barrels remain crystal clear!
    # Class-A 3/4 Tiled & Cedar Protective Canopy Roof (x=2..45, y=1..8 -> 8px deep!)
    c.rect(2, 1, 45, 2, ib[2])
    c.hline(3, 44, 1, ib[5])
    c.set(3, 1, yl[4])
    c.set(44, 1, yl[4])
    for y in range(3, 7):
        for x in range(2, 46):
            if x in (2, 45):
                c.set(x, y, kw[0])
            else:
                c.set(x, y, kw[4] if x % 3 == 0 else (kw[2] if x % 3 == 1 else kw[1]))
    for x in range(2, 46):
        c.set(x, 7, kw[0] if x in (2, 45) else (ib[5] if x % 3 == 0 else kw[1]))
    c.hline(3, 44, 8, cd[4])
    c.set(2, 8, dw[1])
    c.set(45, 8, dw[1])
    # Small gold-trimmed white '奉納' plaque mounted cleanly on the upper eave ridge center (x=21..26, y=2..4)
    c.rect(20, 2, 27, 5, dw[1])
    c.rect(21, 3, 26, 4, wh[6])
    c.set(22, 3, kr[1])
    c.set(25, 3, kr[1])
    c.set(22, 4, rd[3])
    c.set(25, 4, rd[3])

    c.save("jp-j03-sake-barrels-wall")


# ==============================================================================
# 9. jp-j03-shrine-flags-hono (32x48, 2x3, Form-Class C)
# Pair of tall crisp white and vermilion Japanese shrine dedication nobori
# banners fluttering cleanly from bamboo cross-poles on granite bases
# ==============================================================================
def gen_shrine_flags_hono() -> None:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    crm = P["cream"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    ms = P["moss"]
    fl = P["foliage"]
    st = P["stone"]
    wd = P["wood"]
    dw = P["darkwood"]
    kr = P["kuro"]
    asp = P["asphalt"]

    def draw_nobori(pole_x: int, top_y: int, base_y: int, is_vermilion: bool) -> None:
        # 1) Ground contact shadow + carved 3/4 granite flagstone support block (tsukaishi)
        c.rect(pole_x - 1, base_y, pole_x + 7, base_y + 1, asp[0])
        # Granite plinth block (width 5: pole_x-2..pole_x+2, height 5: base_y-4..base_y)
        bx0, bx1 = pole_x - 2, pole_x + 2
        by0 = base_y - 4
        c.rect(bx0, by0, bx1, base_y, st[4])
        c.hline(bx0, bx1, by0, st[6])      # 3/4 stone top face row 1
        c.hline(bx0, bx1, by0 + 1, st[5])  # 3/4 stone top face row 2
        c.hline(bx0, bx1, base_y, st[1])
        c.vline(bx0, by0, base_y, st[1])
        c.vline(bx1, by0, base_y, st[1])
        # Wooden clamp collar holding bamboo pole
        c.hline(pole_x - 1, pole_x + 1, by0 - 1, wd[4])

        # 2) Green-seasoned vertical bamboo pole (2px wide: pole_x..pole_x+1) + top cross-arm
        for y in range(top_y + 1, by0 + 1):
            is_node = ((y - top_y) % 7 == 0)
            c.set(pole_x, y, ms[5] if is_node else fl[4])
            c.set(pole_x + 1, y, ms[3] if is_node else ms[1])
        # Golden brass finial ball at pole tip
        c.set(pole_x, top_y - 1, yl[5])
        c.set(pole_x + 1, top_y - 1, yl[3])
        c.set(pole_x, top_y, yl[4])
        c.set(pole_x + 1, top_y, yl[2])

        # Top horizontal bamboo cross-arm extending right (x=pole_x..pole_x+10, y=top_y+1)
        arm_y = top_y + 1
        for x in range(pole_x + 1, pole_x + 11):
            c.set(x, arm_y, ms[5] if x % 4 == 0 else fl[4])
        c.set(pole_x + 11, arm_y, yl[4])  # end cap

        # 3) Tall Fluttering Nobori Banner Cloth (width 8px: fx0..fx0+7, height 31px)
        fx0 = pole_x + 3
        fy0 = arm_y + 2
        fy1 = by0 - 3

        # Chichi cloth tie loops connecting banner to top cross-arm and vertical bamboo pole!
        loop_col = wh[6] if not is_vermilion else wh[5]
        for lx in (fx0, fx0 + 3, fx0 + 6):
            c.set(lx, arm_y + 1, loop_col)
        for ly in range(fy0 + 2, fy1 - 1, 5):
            c.set(pole_x + 2, ly, loop_col)

        # Cloth fill with subtle gentle breeze wave on free right edge & bottom hem
        for y in range(fy0, fy1 + 1):
            wave = 1 if ((y - fy0) // 7) % 2 == 1 else 0
            for dx in range(8):
                x = fx0 + dx + (1 if (dx == 7 and wave == 1) else 0)
                if dx == 7 and wave == 0:
                    pass
                if not is_vermilion:
                    # Crisp white dedication banner
                    if dx == 0 or y == fy0:
                        col = wh[6]
                    elif dx >= 6 or y == fy1:
                        col = cw[3]
                    elif (dx + y) % 9 == 0:
                        col = wh[4]
                    else:
                        col = wh[5] if dx > 4 else wh[6]
                else:
                    # Vivid vermilion shrine banner
                    if dx == 0 or y == fy0:
                        col = rd[4]
                    elif dx >= 6 or y == fy1:
                        col = mp[2]
                    elif dx == 1:
                        col = rd[4]
                    else:
                        col = rd[3]
                c.set(x, y, col)

        # Subtle bottom breeze diagonal hem cut
        c.set(fx0, fy1 + 1, wh[4] if not is_vermilion else rd[2])
        c.set(fx0 + 1, fy1 + 1, wh[5] if not is_vermilion else rd[3])
        c.set(fx0 + 5, fy1 + 1, cw[3] if not is_vermilion else mp[2])
        c.set(fx0 + 6, fy1 + 1, cw[2] if not is_vermilion else mp[1])

        # Top Shrine Crest Band on banner (fy0+2 .. fy0+5)
        crest_col = rd[3] if not is_vermilion else yl[5]
        crest_acc = rd[4] if not is_vermilion else wh[6]
        c.hline(fx0 + 1, fx0 + 6, fy0 + 6, crest_col)
        # Circular mitsudomoe crest at (fx0+3..fx0+4, fy0+2..fy0+4)
        c.set(fx0 + 3, fy0 + 2, crest_acc)
        c.set(fx0 + 4, fy0 + 2, crest_col)
        c.set(fx0 + 2, fy0 + 3, crest_col)
        c.set(fx0 + 3, fy0 + 3, crest_acc)
        c.set(fx0 + 5, fy0 + 3, crest_col)
        c.set(fx0 + 3, fy0 + 4, crest_col)
        c.set(fx0 + 4, fy0 + 4, crest_acc)

        # Bold Vertical Shrine Calligraphy ('奉' '納' '神' '社') down center of cloth!
        ink_main = kr[1] if not is_vermilion else wh[6]
        ink_sub = kr[2] if not is_vermilion else crm[5]

        # Glyph 1: '奉' (fy0+8 .. fy0+12)
        gy = fy0 + 8
        c.hline(fx0 + 2, fx0 + 5, gy, ink_main)
        c.hline(fx0 + 1, fx0 + 6, gy + 2, ink_main)
        c.vline(fx0 + 3, gy, gy + 4, ink_main)
        c.set(fx0 + 2, gy + 3, ink_sub)
        c.set(fx0 + 5, gy + 3, ink_sub)

        # Glyph 2: '納' (fy0+14 .. fy0+18)
        gy = fy0 + 14
        c.vline(fx0 + 2, gy, gy + 4, ink_main)
        c.set(fx0 + 1, gy + 2, ink_sub)
        c.frame(fx0 + 4, gy, fx0 + 6, gy + 4, ink_main)
        c.set(fx0 + 5, gy + 2, ink_sub)

        # Glyph 3: '大' / '明' (fy0+20 .. fy0+23)
        gy = fy0 + 20
        c.hline(fx0 + 2, fx0 + 5, gy + 1, ink_main)
        c.set(fx0 + 3, gy, ink_main)
        c.set(fx0 + 3, gy + 2, ink_main)
        c.set(fx0 + 2, gy + 3, ink_main)
        c.set(fx0 + 5, gy + 3, ink_main)

        # Glyph 4: '神' + small red/gold donor seal at bottom (fy0+25 .. fy0+27)
        gy = fy0 + 25
        c.vline(fx0 + 2, gy, gy + 2, ink_sub)
        c.rect(fx0 + 4, gy, fx0 + 5, gy + 2, ink_main)
        c.set(fx0 + 1, gy + 2, rd[3] if not is_vermilion else yl[4])

    # Left White Nobori slightly higher/back (y=2..43), Right Vermilion Nobori slightly forward/down (y=4..45) for crisp 3/4 stagger!
    draw_nobori(pole_x=3, top_y=2, base_y=43, is_vermilion=False)
    draw_nobori(pole_x=17, top_y=4, base_y=45, is_vermilion=True)

    c.save("jp-j03-shrine-flags-hono")


# ==============================================================================
# 10. jp-j03-shrine-history-bd (48x32, 3x2, Form-Class B)
# Traditional dark-shingled roofed cedar shrine historical-origin signboard
# (yuishogaki) with vertical calligraphy lines and golden shrine crest
# ==============================================================================
def gen_shrine_history_bd() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    ch = P["cha"]
    kw = P["kawara"]
    ib = P["ibushi"]
    crm = P["cream"]
    wh = P["white"]
    yl = P["yellow"]
    rd = P["red"]
    st = P["stone"]
    ms = P["moss"]
    kr = P["kuro"]
    asp = P["asphalt"]

    # Ground contact shadows under twin stone plinths & subtle connecting bar shadow
    c.rect(6, 29, 13, 30, asp[0])
    c.rect(36, 29, 43, 30, asp[0])
    c.hline(12, 37, 29, asp[0])

    # Twin Carved 3/4 Granite Plinth Footings (left x=5..11, right x=36..42, y=26..29)
    for fx0, fx1 in ((5, 11), (36, 42)):
        c.rect(fx0, 26, fx1, 29, st[4])
        c.hline(fx0, fx1, 26, st[6])  # 3/4 stone top face
        c.hline(fx0, fx1, 27, st[5])
        c.hline(fx0, fx1, 29, st[1])
        c.vline(fx0, 26, 29, st[1])
        c.vline(fx1, 26, 29, st[1])
    # Subtle touch of shrine moss at stone base corners
    c.set(6, 28, ms[3])
    c.set(41, 28, ms[2])

    # Sturdy Cedar Support Posts (left x=7..9, right x=38..40, y=8..27)
    for px0, px1 in ((7, 9), (38, 40)):
        c.rect(px0, 8, px1, 27, wd[3])
        c.vline(px0, 9, 26, cd[4])
        c.vline(px0 + 1, 9, 26, cd[3])
        c.vline(px1, 8, 27, dw[1])
    c.vline(6, 9, 25, dw[1])
    c.vline(41, 9, 25, dw[1])

    # Form-Class B Slim Framed Signboard Panel (x=9..38, y=9..23)
    # Cedar mortised border frame with dark copper/iron corner brackets
    c.rect(9, 9, 38, 23, cd[3])
    c.hline(9, 38, 9, dw[1])
    c.hline(10, 37, 10, wd[4])
    c.hline(10, 37, 22, cd[5])  # bottom frame bevel catching light
    c.hline(7, 40, 23, dw[1])

    # Iron/copper corner kanagu fittings with gold rivet dots on sign corners
    for cx0, cy0 in ((8, 10), (38, 10), (8, 22), (38, 22)):
        c.set(cx0, cy0, kr[1])
        c.set(cx0 + 1, cy0, yl[4])

    # Bright Hinoki / Aged Washi-White Signboard Face (x=11..36, y=11..21)
    for y in range(11, 22):
        for x in range(11, 37):
            # Subtle warm parchment/hinoki grain + 1px top eave shadow at y=11
            if y == 11:
                col = crm[3]
            elif (x + y * 3) % 11 == 0:
                col = crm[5]
            else:
                col = crm[6] if x < 31 else wh[6]
            c.set(x, y, col)

    # Authentic Japanese Right-to-Left Vertical '御由緒' Calligraphy Layout!
    # Rightmost Title Column (x=34..35): Golden shrine kamon crest + bold dark title kanji
    c.rect(34, 12, 35, 13, yl[4])
    c.set(34, 12, yl[5])
    c.set(35, 13, rd[3])
    for ty in (15, 16, 18, 19, 20):
        c.set(34, ty, kr[1])
        if ty in (15, 18, 20):
            c.set(35, ty, kr[2])

    # Thin vertical divider rule at x=32
    c.vline(32, 12, 20, crm[3])

    # Rhythmic columns of vertical brush calligraphy across x=15..30 (right to left)
    col_lengths = [
        (30, 12, 20),
        (28, 12, 19),
        (26, 12, 20),
        (24, 12, 17),
        (21, 12, 20),
        (19, 12, 19),
        (17, 12, 18),
        (15, 13, 19),
    ]
    for c_i, (cx_col, y_start, y_end) in enumerate(col_lengths):
        for cy_row in range(y_start, y_end + 1):
            # True 1px paper breathing breaks between individual brushed kanji characters
            if (cy_row + c_i) % 3 == 1:
                continue
            tone = kr[1] if ((cy_row + c_i * 2) % 4 == 0) else (kr[3] if (cy_row % 2 == 0) else crm[1])
            c.set(cx_col, cy_row, tone)

    # Vermilion square shrine seal stamp (hanko) + signature column at bottom-left (x=12..13)
    c.vline(13, 14, 17, kr[2])
    c.rect(12, 19, 13, 20, rd[4])
    c.set(13, 20, rd[3])

    # Form-Class B Upper 3/4 Dark-Shingled Cedar-Bark Canopy Roof (hiwadabuki: x=3..44, y=2..8 -> 7px deep!)
    # Copper-clad ridge beam (y=2..3) with central golden shrine kamon crest
    c.rect(4, 2, 43, 3, ch[3])
    c.hline(5, 42, 2, ch[6])
    c.set(4, 2, yl[4])
    c.set(43, 2, yl[4])
    c.rect(23, 1, 24, 2, yl[4])
    c.set(23, 1, yl[5])

    # Dark weathered cedar-shingle / slate 3/4 roof slope (y=3..7)
    for y in range(3, 8):
        inset = 1 if y == 3 else 0
        for x in range(3 + inset, 45 - inset):
            if x in (3 + inset, 44 - inset):
                c.set(x, y, dw[0])
            else:
                # Layered dark cedar shingle texture
                if y == 7:
                    col = ib[4] if x % 3 == 0 else dw[2]
                elif (x + y) % 4 == 0:
                    col = kw[2]
                elif x % 2 == 0:
                    col = dw[3] if y < 6 else cd[2]
                else:
                    col = dw[2]
                c.set(x, y, col)

    # Crisp cedar eave fascia beam (y=8)
    c.hline(3, 44, 8, cd[4])
    c.set(3, 8, dw[1])
    c.set(44, 8, dw[1])

    c.save("jp-j03-shrine-history-bd")


# ==============================================================================
# Labeled 4x Nearest-Neighbor QA Contact Sheet Generator
# ==============================================================================
ITEMS = [
    ("jp-j03-saisen-box-lg", 3, 3, "A"),
    ("jp-j03-saisen-box-sm", 2, 2, "A"),
    ("jp-j03-ema-rack-full", 3, 2, "A"),
    ("jp-j03-ema-rack-heart", 2, 2, "A"),
    ("jp-j03-omikuji-rack", 3, 2, "C"),
    ("jp-j03-omikuji-booth", 2, 2, "A"),
    ("jp-j03-juyosho-booth", 4, 3, "A"),
    ("jp-j03-sake-barrels-wall", 3, 2, "A"),
    ("jp-j03-shrine-flags-hono", 2, 3, "C"),
    ("jp-j03-shrine-history-bd", 3, 2, "B"),
]


def build_preview_4x() -> None:
    scale = 4
    cols = 5
    cell_w = 320
    cell_h = 308
    pad = 16
    header_h = 44
    rows = math.ceil(len(ITEMS) / cols)
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 34, 42, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J03 (j03_shrine_temple_jizo) / Batch j03_b03 - 4x Nearest-Neighbor QA Contact Sheet (fable-city locked)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, tw, th, fclass) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * cell_w
        y0 = header_h + pad + row * cell_h

        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4], fill=(44, 50, 60, 255), outline=(74, 84, 98, 255))

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 62 + (196 - up.height) // 2

        # Shrine gravel/moss subtle checkerboard 16px tile grid stage
        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (74, 88, 72, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (64, 78, 62, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(98, 118, 94, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(98, 118, 94, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(136, 156, 144, 255))

        # 1x corner thumbnail
        thumb_x = x0 + cell_w - sprite.width - 10
        thumb_y = y0 + 8
        sheet.paste(stage.resize(sprite.size, Image.Resampling.NEAREST), (thumb_x, thumb_y))
        sheet.alpha_composite(sprite, (thumb_x, thumb_y))

        short_label = name.replace("jp-j03-", "")
        draw.text((x0 + 10, y0 + cell_h - 34), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 10, y0 + cell_h - 19),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fclass}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_saisen_box_lg()
    gen_saisen_box_sm()
    gen_ema_rack_full()
    gen_ema_rack_heart()
    gen_omikuji_rack()
    gen_omikuji_booth()
    gen_juyosho_booth()
    gen_sake_barrels_wall()
    gen_shrine_flags_hono()
    gen_shrine_history_bd()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
