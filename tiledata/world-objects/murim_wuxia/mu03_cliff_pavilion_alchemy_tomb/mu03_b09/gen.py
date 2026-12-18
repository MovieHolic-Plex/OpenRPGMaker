#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu03_b09.

World: murim_wuxia / Wave: mu03_cliff_pavilion_alchemy_tomb / Batch: mu03_b09
Title: 무림맹 군영·전장·공성 방벽·지휘 막사 (10)
Palette: harness/object-gen-v2/palettes/murim-wuxia.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic East Asian wuxia RPG top-down (distinct top plane + front face, top-left directional light)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def polygon(self, pts: list[tuple[float, float]], col: RGBA | None) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                for x in range(xa, xb + 1):
                    self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. mu-w03-war-tent — 64x48px (4x3, Class A)
# 무림맹주 지휘 군막 입구·깃발 — Large white-and-red martial-alliance command
# tent flanked by tall embroidered flags.
# ---------------------------------------------------------------------------
def make_war_tent() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    stn = R["stone"]
    stl = R["steel"]
    wht = R["white"]
    cwt = R["coolwhite"]
    crm = R["cream"]
    kin = R["kinari"]
    red = R["red"]
    mapl = R["maple"]
    brk = R["brick"]
    org = R["orange"]

    # Ground contact shadow under command pavilion & flag plinths
    c.ellipse(31.5, 43.0, 24.5, 3.5, kur[0])
    c.ellipse(5.5, 44.0, 4.5, 2.2, kur[0])
    c.ellipse(58.5, 44.0, 4.5, 2.2, kur[0])
    c.hline(10, 53, 45, kur[1])

    # --- Side Tent Canvas Walls (x=10..53, y=23..43) ---
    # Outer dark outline of tent walls
    c.polygon([(11, 22), (52, 22), (54, 43), (9, 43)], dwd[0])
    # Left wall (lit by top-left sun)
    c.polygon([(12, 23), (22, 23), (21, 42), (10, 42)], crm[4])
    c.polygon([(12, 23), (17, 23), (16, 42), (10, 42)], wht[5])
    c.line(14, 24, 13, 41, cwt[2])  # canvas stitch seam
    # Crimson reinforced bottom skirt along walls
    c.polygon([(10, 39), (21, 39), (21, 42), (10, 42)], red[2])
    c.hline(10, 20, 39, org[4])

    # Right wall (cooler 3/4 shade)
    c.polygon([(41, 23), (51, 23), (53, 42), (42, 42)], cwt[2])
    c.polygon([(41, 23), (47, 23), (48, 42), (42, 42)], crm[3])
    c.line(49, 24, 50, 41, cwt[1])
    c.polygon([(42, 39), (53, 39), (53, 42), (42, 42)], red[1])
    c.hline(43, 53, 39, org[3])

    # Guy-ropes and wooden tent pegs at left & right flanks
    c.line(11, 22, 8, 41, cha[5])
    c.line(52, 22, 55, 41, cha[4])
    for px_s in (8, 55):
        c.vline(px_s, 40, 43, dwd[0])
        c.px(px_s, 40, cha[6])
        c.px(px_s, 41, cha[4])

    # --- Deep Command Entrance Interior (x=20..43, y=23..43) ---
    c.rect(20, 23, 43, 43, ink[0])
    c.rect(22, 25, 41, 38, kur[1])
    c.rect(24, 26, 39, 34, ink[0])

    # Crimson & gold threshold carpet extending out the entrance
    c.polygon([(24, 38), (39, 38), (41, 44), (22, 44)], red[0])
    c.polygon([(25, 38), (38, 38), (40, 43), (23, 43)], red[2])
    c.hline(25, 38, 39, red[3])
    c.vline(24, 39, 43, org[4])
    c.vline(39, 39, 43, org[3])
    c.hline(23, 40, 43, org[4])

    # Hint of alliance commander's war desk & glowing brass lantern inside tent
    c.rect(26, 32, 37, 37, dwd[0])
    c.rect(27, 32, 36, 34, cha[4])  # lit tabletop inside
    c.rect(27, 35, 36, 37, wod[2])  # desk front
    c.rect(29, 32, 33, 33, crm[5])  # open command scroll
    c.px(35, 31, org[5])            # warm command candle/lantern glow
    c.px(35, 32, org[4])
    c.px(34, 32, org[3])

    # --- Tied-Back Crimson & White Brocade Entrance Curtains ---
    # Left draped curtain (x=17..25, y=23..43)
    c.polygon([(18, 23), (26, 23), (23, 34), (24, 43), (18, 43), (17, 34)], red[0])
    c.polygon([(19, 24), (25, 24), (22, 34), (23, 42), (19, 42), (18, 34)], red[2])
    c.line(19, 24, 18, 33, red[4])
    c.line(21, 24, 20, 33, crm[5])  # inner white silk lining fold
    c.line(22, 24, 21, 33, crm[4])
    c.line(19, 35, 20, 42, red[3])
    c.line(21, 35, 22, 42, crm[4])
    # Gold cinch cord & tassel at y=34
    c.rect(17, 33, 23, 34, org[4])
    c.px(18, 33, org[5])
    c.vline(22, 35, 38, org[4])
    c.px(22, 38, org[5])

    # Right draped curtain (x=38..46, y=23..43)
    c.polygon([(37, 23), (45, 23), (46, 34), (45, 43), (39, 43), (40, 34)], red[0])
    c.polygon([(38, 24), (44, 24), (45, 34), (44, 42), (40, 42), (41, 34)], red[1])
    c.line(43, 24, 44, 33, red[3])
    c.line(41, 24, 42, 33, crm[4])
    c.line(40, 24, 41, 33, cwt[2])
    c.line(43, 35, 43, 42, red[2])
    c.line(41, 35, 41, 42, cwt[3])
    c.rect(40, 33, 46, 34, org[3])
    c.px(41, 33, org[5])
    c.vline(41, 35, 38, org[3])
    c.px(41, 38, org[4])

    # --- 3/4 Sloped Command Pavilion Roof (x=9..54, y=5..24) ---
    # Roof silhouette
    c.polygon([(23, 6), (40, 6), (54, 20), (9, 20)], dwd[0])
    # Left-front sunlit canvas slope
    c.polygon([(23, 7), (31, 7), (31, 19), (11, 19)], wht[5])
    c.polygon([(23, 7), (27, 7), (22, 19), (11, 19)], wht[6])
    # Right-front canvas slope
    c.polygon([(32, 7), (40, 7), (52, 19), (32, 19)], crm[4])
    c.polygon([(37, 7), (40, 7), (52, 19), (43, 19)], cwt[3])

    # Taut radial canvas ribs & subtle sag shading
    for rx_top, rx_bot, col_rib, col_hi in (
        (24, 15, cwt[3], wht[6]),
        (27, 21, cwt[3], wht[6]),
        (30, 27, crm[3], wht[5]),
        (33, 36, cwt[2], crm[5]),
        (36, 42, cwt[2], crm[4]),
        (39, 48, cwt[1], crm[3]),
    ):
        c.line(rx_top, 8, rx_bot, 19, col_rib)
        c.line(rx_top + 1, 8, rx_bot + 1, 19, col_hi)

    # Crimson & gold brocade hip borders and central martial crest on roof front
    c.line(23, 7, 10, 19, red[2])
    c.line(24, 7, 11, 19, red[3])
    c.line(40, 7, 53, 19, red[1])
    c.line(39, 7, 52, 19, red[2])

    # Central crimson & gold diamond command crest woven onto front roof slope
    c.polygon([(31, 9), (36, 14), (31, 18), (27, 14)], red[0])
    c.polygon([(31, 10), (35, 14), (31, 17), (28, 14)], red[2])
    c.px(31, 12, org[5])
    c.hline(30, 32, 13, org[4])
    c.vline(31, 11, 16, org[5])
    c.hline(29, 33, 14, org[5])

    # Ridge beam & gilded finials (y=2..7)
    c.rect(22, 5, 41, 7, red[0])
    c.hline(23, 40, 6, red[3])
    c.hline(23, 33, 5, org[5])
    c.hline(34, 40, 5, org[4])
    # Left & right ridge dragon-horn finials
    for fx in (22, 41):
        c.vline(fx, 4, 6, org[4])
        c.px(fx, 3, org[5])
    # Central martial-alliance spire finial
    c.rect(30, 4, 33, 6, org[3])
    c.rect(31, 2, 32, 5, org[5])
    c.px(31, 1, cha[7])

    # Scalloped Crimson & Gold Eaves Valance (x=9..54, y=20..25)
    c.rect(9, 20, 54, 21, org[4])
    c.hline(10, 34, 20, org[5])
    for sx in range(10, 52, 6):
        sw = min(5, 53 - sx)
        c.rect(sx, 21, sx + sw, 23, red[0])
        c.rect(sx + 1, 21, sx + sw - 1, 23, red[3] if sx < 32 else red[2])
        c.hline(sx + 1, sx + sw - 1, 21, red[4] if sx < 32 else red[3])
        c.hline(sx + 1, sx + sw - 1, 24, red[0])
        c.hline(sx + 1, sx + sw - 1, 24, org[4] if sx < 32 else org[3])
        c.px(sx + sw // 2, 25, org[5] if sx < 32 else org[4])

    # --- Flanking Tall Embroidered Martial-Alliance War Flags ---
    for is_left, pole_x in ((True, 6), (False, 57)):
        bx0 = 2 if is_left else 55
        bx1 = 8 if is_left else 61

        # Stone flag-stand block (y=39..45)
        c.rect(bx0, 39, bx1, 45, kur[0])
        c.rect(bx0 + 1, 40, bx1 - 1, 41, stn[5] if is_left else stn[4])
        c.rect(bx0 + 1, 42, bx1 - 1, 44, stn[3] if is_left else stn[2])
        c.px(bx0 + 1, 40, stn[6])

        # Vertical embroidered crimson war banner hanging from top crossbar (y=7..36)
        fx0 = 1 if is_left else 56
        fx1 = 6 if is_left else 61
        c.rect(fx0, 7, fx1, 34, red[0])
        c.rect(fx0 + 1, 8, fx1 - 1, 33, red[2] if is_left else mapl[3])
        # Gold brocade border & swallowtail bottom tails
        c.vline(fx0 + 1 if is_left else fx1 - 1, 8, 33, org[4])
        c.hline(fx0 + 1, fx1 - 1, 8, org[5])
        # Swallowtail V-cut at bottom (y=34..37)
        c.vline(fx0, 34, 36, red[0])
        c.vline(fx0 + 1, 34, 37, org[4])
        c.vline(fx1, 34, 36, red[0])
        c.vline(fx1 - 1, 34, 37, org[3])
        c.px((fx0 + fx1) // 2, 33, kur[0])
        # Embroidered golden/white martial calligraphy strokes on banner
        mx = (fx0 + fx1) // 2
        for gy in (11, 15, 20, 25, 29):
            c.hline(mx - 1, mx + 1, gy, wht[5] if gy in (15, 25) else org[5])
            c.px(mx, gy + 1, org[4])

        # Horizontal banner arm at y=7
        c.hline(fx0, fx1 + (1 if is_left else 0), 7, dwd[0])
        c.hline(fx0 + 1, fx1, 7, org[4])

        # Tall darkwood flagpole & forged steel spear finial (y=1..40)
        c.vline(pole_x, 5, 40, dwd[0])
        c.vline(pole_x + (1 if is_left else -1), 6, 40, cha[4])
        # Steel spearhead tip
        c.vline(pole_x, 1, 5, stl[5])
        c.px(pole_x, 1, wht[6])
        c.px(pole_x - 1, 3, stl[3])
        c.px(pole_x + 1, 3, stl[2])
        # Red horsehair throat plume under spearhead
        c.px(pole_x - 1, 5, red[3])
        c.px(pole_x + 1, 5, red[4])
        c.px(pole_x + (2 if not is_left else -2), 6, red[3])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w03-war-map — 64x48px (4x3, Class A)
# 전장 지형 모래판(사반) 전략 탁자 — Framed timber war-table filled with
# sculpted terrain sand and miniature red/blue flags.
# ---------------------------------------------------------------------------
def make_war_map() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    ear = R["earth"]
    soi = R["soil"]
    stn = R["stone"]
    stl = R["steel"]
    crm = R["cream"]
    wht = R["white"]
    red = R["red"]
    blu = R["blue"]
    gls = R["glass"]
    fol = R["foliage"]
    org = R["orange"]

    # Ground contact shadow beneath heavy war table
    c.ellipse(31.5, 42.5, 27.5, 4.0, kur[0])
    c.rect(8, 41, 55, 45, kur[0])
    c.hline(10, 53, 45, kur[1])

    # --- Lower Stretcher Shelf & Rolled Battle Map Scrolls (y=35..41) ---
    c.rect(10, 36, 53, 40, dwd[0])
    c.rect(11, 37, 52, 38, flw[2])
    c.hline(11, 52, 39, wod[1])

    # Rolled paper war scrolls resting on lower shelf
    for sx0, sx1 in ((15, 27), (30, 41), (43, 49)):
        c.rect(sx0, 35, sx1, 37, dwd[0])
        c.hline(sx0 + 1, sx1 - 1, 35, crm[5])
        c.hline(sx0 + 1, sx1 - 1, 36, crm[3])
        c.px((sx0 + sx1) // 2, 35, red[3])
        c.px((sx0 + sx1) // 2, 36, red[2])

    # --- Four Heavy Corner Timber Legs with Brass Foot Caps (y=29..44) ---
    # Rear legs peeking behind shelf
    for rx in (11, 49):
        c.rect(rx, 31, rx + 3, 41, dwd[0])
        c.vline(rx + 1, 32, 40, wod[2])
    # Front legs
    for lx, is_left in ((6, True), (53, False)):
        c.rect(lx, 29, lx + 4, 44, dwd[0])
        c.vline(lx + 1, 30, 41, cha[4] if is_left else cha[3])
        c.vline(lx + 2, 30, 41, cha[3] if is_left else wod[3])
        c.vline(lx + 3, 30, 41, wod[2])
        # Brass foot ferrule
        c.rect(lx + 1, 42, lx + 3, 43, org[4] if is_left else org[3])
        c.px(lx + 1, 42, org[5])

    # --- Front Vertical Carved Timber Apron (x=5..58, y=27..33) ---
    c.rect(5, 27, 58, 33, dwd[0])
    c.rect(6, 28, 57, 32, wod[2])
    c.hline(6, 57, 28, cha[4])
    c.hline(6, 57, 32, dwd[2])
    # Carved recessed apron panels
    c.rect(12, 29, 25, 31, dwd[1])
    c.hline(13, 24, 30, wod[3])
    c.rect(38, 29, 51, 31, dwd[1])
    c.hline(39, 50, 30, wod[3])
    # Brass corner & center martial plaques
    for bx in (6, 55):
        c.rect(bx, 28, bx + 2, 31, org[3])
        c.px(bx, 28, org[5])
    c.rect(28, 28, 35, 32, org[2])
    c.rect(29, 29, 34, 31, org[4])
    c.hline(30, 33, 29, org[5])
    c.px(31, 30, red[2])
    c.px(32, 30, red[2])

    # --- 3/4 Raised Hardwood Table Rim (x=4..59, y=8..27) ---
    c.rect(4, 8, 59, 27, dwd[0])
    # Top wooden frame planes
    c.rect(5, 9, 58, 11, cha[5])     # back top rail
    c.hline(5, 42, 9, cha[6])
    c.rect(5, 24, 58, 26, cha[4])    # front top rail
    c.hline(5, 45, 24, cha[6])
    c.rect(5, 9, 8, 26, cha[5])      # left top rail
    c.vline(5, 9, 25, cha[6])
    c.rect(55, 9, 58, 26, cha[3])    # right top rail
    c.vline(55, 10, 24, cha[4])

    # Brass corner reinforcement brackets on top rim
    for cx0, cy0 in ((5, 9), (56, 9), (5, 24), (56, 24)):
        c.rect(cx0, cy0, cx0 + 1, cy0 + 1, org[4])
        c.px(cx0, cy0, org[5])

    # --- Recessed Sand-Table Terrain Basin (x=8..55, y=11..23) ---
    c.frame(8, 11, 55, 23, dwd[1])
    # Base golden sculpted terrain sand
    c.rect(9, 12, 54, 22, ear[3])
    #Inner tray wall shadow at top and left
    c.hline(9, 54, 12, soi[2])
    c.vline(9, 12, 22, soi[2])

    # Undulating desert/valley sand dunes & contour terraces
    c.ellipse(22, 18, 11, 4.5, ear[4])
    c.ellipse(20, 17, 8, 3.2, cha[6])
    c.ellipse(42, 18, 10, 4.0, ear[4])
    c.ellipse(40, 17, 6, 2.5, ear[5])
    for dx, dy in ((13, 21), (26, 21), (36, 14), (51, 20), (47, 22)):
        c.px(dx, dy, soi[3])
        c.px(dx + 1, dy, ear[5])

    # Winding Jade River cutting diagonally across battlefield (x=25..36, y=12..22)
    river_pts = [
        (26, 12), (27, 13), (27, 14), (28, 15), (29, 16),
        (30, 17), (30, 18), (31, 19), (32, 20), (33, 21), (34, 22),
    ]
    for rx, ry in river_pts:
        c.hline(rx - 2, rx + 2, ry, soi[2])   # riverbanks
        c.hline(rx - 1, rx + 1, ry, gls[3])   # deep water
        c.px(rx, ry, gls[5])                  # water shimmer
        if ry % 2 == 0:
            c.px(rx - 1, ry, blu[3])
    # Miniature wooden crossing bridge over the river at y=16..17
    c.rect(27, 16, 32, 17, dwd[1])
    c.hline(27, 32, 16, cha[6])
    c.hline(28, 31, 17, cha[4])

    # Sculpted Mountain Ridge & Cliff Defile on Left (rising slightly above rim! x=11..24, y=8..20)
    # Main craggy mountain peak #1 (x=12..20, y=8..18)
    c.polygon([(16, 8), (21, 16), (19, 18), (11, 17), (12, 12)], soi[1])
    c.polygon([(16, 8), (17, 16), (12, 16), (13, 12)], ear[5])     # sunlit NW slope
    c.polygon([(16, 9), (16, 14), (13, 14)], cha[7])                # ridge crest highlight
    c.polygon([(16, 9), (20, 16), (17, 17)], soi[2])                # shaded SE slope
    c.px(15, 8, stn[5])
    c.px(16, 8, stn[4])
    # Secondary peak #2 (x=18..25, y=10..16)
    c.polygon([(21, 10), (25, 15), (19, 16)], soi[2])
    c.polygon([(21, 10), (22, 15), (19, 15)], ear[4])
    c.px(21, 10, cha[6])
    # Miniature pine/forest foliage clusters along foothills
    for fx, fy in ((11, 18), (13, 19), (21, 18), (23, 14), (34, 13)):
        c.px(fx, fy, fol[2])
        c.px(fx + 1, fy, fol[3])
        c.px(fx, fy - 1, fol[5])

    # Miniature Walled Fortress Stronghold on Right (x=42..51, y=12..19)
    c.rect(42, 12, 51, 19, kur[1])
    c.frame(43, 13, 50, 18, stn[4])
    c.hline(43, 50, 13, stn[5])  # north wall top
    c.hline(43, 50, 18, stn[3])  # south wall front
    c.rect(44, 14, 49, 17, ear[3])
    # Tiny crimson fortress keep roof inside stronghold
    c.rect(45, 13, 48, 15, red[1])
    c.hline(46, 47, 13, red[4])
    c.px(46, 12, org[5])

    # Miniature Tactical Pin-Flags: Crimson Alliance (West) vs Blue Enemy (East)
    crimson_flags = [(16, 20), (22, 19), (25, 15), (32, 14)]
    for fx, fy in crimson_flags:
        c.px(fx, fy + 1, soi[1])        # pin shadow
        c.vline(fx, fy - 3, fy, cha[6]) # bamboo pin
        c.hline(fx + 1, fx + 3, fy - 3, red[3])
        c.hline(fx + 1, fx + 2, fy - 2, red[4])
        c.px(fx + 1, fy - 3, red[5])

    blue_flags = [(35, 19), (38, 16), (40, 21), (47, 11)]
    for fx, fy in blue_flags:
        c.px(fx, fy + 1, soi[1])
        c.vline(fx, fy - 3, fy, stl[5])
        c.hline(fx - 3, fx - 1, fy - 3, blu[3])
        c.hline(fx - 2, fx - 1, fy - 2, blu[4])
        c.px(fx - 1, fy - 3, blu[5])

    # Commander's brass tokens & bamboo tactical pointer resting on front wooden rail
    c.px(12, 25, org[5])
    c.px(13, 25, red[3])
    c.px(15, 25, org[5])
    c.line(35, 25, 46, 23, cha[7])
    c.px(35, 25, red[3])

    return c


# ---------------------------------------------------------------------------
# 3. mu-w03-war-bar — 64x32px (4x2, Class A)
# 전장 뾰족 목책(녹각)·방패 방벽 — Sharpened timber battlefield palisade
# barricade backed by painted round shields.
# ---------------------------------------------------------------------------
def make_war_bar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    ced = R["cedar"]
    stl = R["steel"]
    kaw = R["kawara"]
    red = R["red"]
    brk = R["brick"]
    org = R["orange"]
    wht = R["white"]

    # Ground contact shadow across full barricade footprint
    c.ellipse(31.5, 27.0, 29.5, 3.2, kur[0])
    c.hline(4, 59, 29, kur[1])

    def draw_stake(x0: int, y0: int, x1: int, y1: int, bright: bool = True) -> None:
        """Draw a thick sharpened log stake from base (x0,y0) to cone tip (x1,y1)."""
        dx = x1 - x0
        dy = y1 - y0
        length = max(1.0, math.hypot(dx, dy))
        nx, ny = -dy / length, dx / length
        # Outer darkwood outline
        for off in (-2.0, -1.2, 1.2, 2.0):
            c.line(
                int(round(x0 + nx * off)),
                int(round(y0 + ny * off)),
                int(round(x1 + nx * off * 0.2)),
                int(round(y1 + ny * off * 0.2)),
                dwd[0],
            )
        # Log bark body (first 72% of stake)
        xm = int(round(x0 + dx * 0.68))
        ym = int(round(y0 + dy * 0.68))
        c.line(int(round(x0 - nx * 0.8)), int(round(y0 - ny * 0.8)), int(round(xm - nx * 0.6)), int(round(ym - ny * 0.6)), flw[3] if bright else wod[3])
        c.line(x0, y0, xm, ym, wod[3] if bright else wod[2])
        c.line(int(round(x0 + nx * 0.8)), int(round(y0 + ny * 0.8)), int(round(xm + nx * 0.6)), int(round(ym + ny * 0.6)), wod[1])
        # Freshly hewn sharpened wood cone tip (top 32% of stake)
        c.line(int(round(xm - nx * 0.5)), int(round(ym - ny * 0.5)), x1, y1, cha[7] if bright else cha[6])
        c.line(xm, ym, x1, y1, cha[5])
        c.px(x1, y1, ced[6] if bright else cha[6])

    # --- Rear Bracing Legs & Backward-Slanted Counter-Stakes ---
    for bx in (9, 21, 32, 43, 54):
        draw_stake(bx, 26, bx + 3, 6, bright=False)

    # --- Main Upward-Forward Pointing Palisade Stakes (8 fierce pikes) ---
    pike_specs = [
        (7, 26, 4, 4),
        (14, 26, 12, 2),
        (22, 26, 20, 3),
        (29, 26, 28, 2),
        (36, 26, 37, 2),
        (43, 26, 45, 3),
        (50, 26, 52, 2),
        (57, 26, 60, 4),
    ]
    for x0, y0, x1, y1 in pike_specs:
        draw_stake(x0, y0, x1, y1, bright=True)

    # --- Heavy Horizontal Timber Spine Beam (x=4..59, y=15..20) ---
    c.rect(4, 15, 59, 20, dwd[0])
    c.rect(5, 16, 58, 17, flw[4])   # 3/4 top log surface
    c.hline(5, 42, 16, cha[5])
    c.rect(5, 18, 58, 19, wod[2])   # front log face
    # Iron clamping bands & cross-ropes along beam
    for lx in (8, 23, 39, 54):
        c.rect(lx, 15, lx + 2, 20, kur[1])
        c.vline(lx + 1, 16, 19, cha[6])
        c.px(lx, 16, cha[7])

    # --- Lower Forward-Jutting Chevaux-de-Frise Spikes (pointing down-front, y=18..29) ---
    for fx0, fx1 in ((8, 5), (19, 17), (27, 26), (37, 38), (45, 47), (55, 58)):
        draw_stake(fx0, 19, fx1, 28, bright=True)

    # --- Three Painted Martial Round Shields Mounted Along Front ---
    shield_specs = [
        (15.5, 17.5, False),  # left crimson rattan/iron shield
        (31.5, 17.0, True),   # center dark-iron alliance command shield
        (47.5, 17.5, False),  # right crimson rattan/iron shield
    ]
    for scx, scy, is_center in shield_specs:
        r_out = 7.0 if is_center else 6.4
        # Outer dark outline & riveted steel rim
        c.ellipse(scx, scy, r_out, r_out, kur[0])
        c.ellipse(scx, scy, r_out - 0.9, r_out - 0.9, stl[3])
        c.ellipse(scx - 0.3, scy - 0.3, r_out - 1.1, r_out - 1.1, stl[4])
        # Painted shield face
        if is_center:
            c.ellipse(scx, scy, r_out - 2.0, r_out - 2.0, kaw[1])
            c.ellipse(scx - 0.4, scy - 0.4, r_out - 2.3, r_out - 2.3, kaw[2])
            # Crimson inner war-ring
            c.ellipse(scx, scy, 3.6, 3.6, red[2])
            c.ellipse(scx - 0.3, scy - 0.3, 3.3, 3.3, red[3])
        else:
            c.ellipse(scx, scy, r_out - 1.9, r_out - 1.9, red[1])
            c.ellipse(scx - 0.5, scy - 0.5, r_out - 2.2, r_out - 2.2, red[2])
            c.ellipse(scx - 1.0, scy - 1.0, r_out - 3.0, r_out - 3.0, red[3])

        # Rim steel rivets
        icx, icy = int(round(scx)), int(round(scy))
        rr = int(round(r_out - 1.3))
        for rx_off, ry_off in ((-rr, 0), (rr, 0), (0, -rr), (0, rr)):
            c.px(icx + rx_off, icy + ry_off, stl[6])

        # Central raised gilded brass shield boss
        c.ellipse(scx, scy, 2.1, 2.1, dwd[0])
        c.ellipse(scx, scy, 1.5, 1.5, org[4])
        c.px(icx - 1, icy - 1, org[5])
        c.px(icx, icy - 1, cha[7])
        if is_center:
            # Diagonal battle sword-slash scar across center shield
            c.line(icx + 2, icy - 3, icx + 4, icy - 1, stl[5])

    return c


# ---------------------------------------------------------------------------
# 4. mu-w03-war-ball — 48x48px (3x3, Class A)
# 거대 목재 연노(쇠뇌) 공성 발사기 — Heavy wheeled wooden repeating siege
# crossbow loaded with iron-tipped bolts.
# ---------------------------------------------------------------------------
def make_war_ball() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    stl = R["steel"]
    crm = R["cream"]
    wht = R["white"]
    red = R["red"]
    org = R["orange"]

    # Ground contact shadow under wheels & rear anchor tail
    c.ellipse(23.5, 41.5, 19.0, 4.2, kur[0])
    c.hline(8, 39, 45, kur[1])

    # --- Heavy Timber Axle & Rear Stabilizer Trail Spade (y=26..45) ---
    # Horizontal axle beam
    c.rect(9, 32, 38, 36, dwd[0])
    c.hline(10, 37, 33, flw[3])
    c.hline(10, 37, 34, wod[2])
    c.hline(10, 37, 35, dwd[2])

    # Rear ground- braced trail beam & iron recoil spade (x=19..28, y=32..45)
    c.polygon([(19, 32), (28, 32), (27, 44), (20, 44)], dwd[0])
    c.polygon([(20, 32), (27, 32), (26, 42), (21, 42)], flw[3])
    c.vline(21, 33, 41, cha[5])
    # Forged steel recoil spade driven into ground
    c.rect(19, 42, 28, 45, kur[0])
    c.hline(20, 27, 43, stl[4])
    c.hline(20, 27, 44, stl[2])

    # --- Left & Right Heavy Spoked Iron-Rimmed Siege Wheels ---
    for wx0, is_left in ((5, True), (34, False)):
        # Foreshortened 3/4 upright heavy cart wheel (9px wide x 17px tall)
        wcx = wx0 + 4.0
        wcy = 34.5
        c.ellipse(wcx, wcy, 4.5, 8.2, kur[0])
        # Iron outer tire rim
        c.ellipse(wcx, wcy, 3.6, 7.2, stl[4] if is_left else stl[3])
        # Oak wheel felloe
        c.ellipse(wcx, wcy, 2.8, 5.8, cha[4] if is_left else wod[3])
        # Hollow dark interior gaps between spokes
        c.ellipse(wcx, wcy, 1.9, 4.3, kur[1])
        ix = int(round(wcx))
        iy = int(round(wcy))
        # Wooden cross & diagonal spokes
        c.vline(ix, iy - 5, iy + 5, cha[5])
        c.hline(ix - 2, ix + 2, iy, cha[5])
        c.line(ix - 2, iy - 3, ix + 2, iy + 3, cha[4])
        c.line(ix - 2, iy + 3, ix + 2, iy - 3, cha[4])
        # Protruding brass-capped axle hub
        hub_x = ix - 1 if is_left else ix + 1
        c.rect(hub_x - 1, iy - 2, hub_x + 1, iy + 2, dwd[0])
        c.rect(hub_x - 1, iy - 1, hub_x + 1, iy + 1, org[4])
        c.px(hub_x - 1, iy - 1, org[5])

    # --- Elevation Trestle & Iron Ratchet Winch (x=15..32, y=18..35) ---
    # Timber A-frame cheeks supporting stock
    c.polygon([(16, 33), (19, 20), (28, 20), (31, 33)], dwd[0])
    c.polygon([(17, 32), (20, 21), (27, 21), (30, 32)], wod[2])
    c.line(18, 32, 20, 21, cha[4])

    # Rear winch drum, steel ratchets & crank handles (y=26..31)
    c.rect(13, 27, 34, 30, kur[0])
    c.rect(18, 27, 29, 30, cha[5])  # braided hemp tension rope wound on drum
    for rx in range(19, 29, 2):
        c.vline(rx, 27, 29, cha[3])
    # Steel ratchet gears
    c.rect(16, 26, 18, 31, stl[3])
    c.px(17, 26, stl[5])
    c.rect(29, 26, 31, 31, stl[2])
    c.px(30, 26, stl[4])
    # Twin iron crank handles on sides
    c.vline(13, 25, 31, stl[4])
    c.px(12, 25, cha[5])
    c.vline(34, 26, 32, stl[3])
    c.px(35, 32, cha[4])

    # --- Taut Drawn Bowstring (from wingtips (4, 20) & (43, 20) to trigger nut (23, 26)) ---
    c.line(4, 20, 22, 26, dwd[1])
    c.line(43, 20, 25, 26, dwd[1])
    c.line(4, 19, 22, 25, crm[5])
    c.line(43, 19, 25, 25, crm[4])

    # --- Heavy Grooved Crossbow Stock / Flight Bed (x=17..30, y=6..27) ---
    c.rect(17, 7, 30, 26, dwd[0])
    c.rect(18, 8, 29, 25, flw[3])
    c.vline(18, 8, 24, cha[5])
    c.vline(29, 8, 24, wod[2])

    # --- Three Loaded Iron-Tipped Siege Bolts Protruding Forward-Up (y=1..10) ---
    for bx in (19, 23, 27):
        # Bolt shaft in flight groove
        c.vline(bx, 4, 10, cha[5])
        c.vline(bx + 1, 5, 10, dwd[1])
        # Forged broadhead steel war-tip (y=1..5)
        c.px(bx, 1, wht[6])
        c.px(bx, 2, stl[5])
        c.hline(bx - 1, bx + 1, 3, stl[4])
        c.px(bx - 1, 4, stl[5])
        c.px(bx, 4, stl[3])
        c.px(bx + 1, 4, kur[1])

    # --- Sweeping Laminated Steel & Horn Siege Prod (Bow Limbs x=2..45, y=10..21) ---
    # Heavy forged iron prod collar & braided sinew lashing at front of stock (x=15..32, y=10..15)
    c.rect(15, 10, 32, 15, kur[0])
    c.rect(16, 11, 31, 14, stl[3])
    c.hline(16, 31, 11, stl[5])
    # Brass lashing bands
    for bx in (17, 18, 29, 30):
        c.vline(bx, 11, 14, org[4])
        c.px(bx, 11, org[5])

    # Left composite limb curving out & back from (15, 12) -> (3, 19)
    left_top = [(15, 11), (10, 11), (6, 13), (3, 17), (3, 20), (6, 18), (10, 15), (15, 14)]
    c.polygon(left_top, kur[0])
    c.line(15, 12, 10, 12, stl[5])
    c.line(10, 12, 6, 14, stl[5])
    c.line(6, 14, 4, 18, stl[4])
    c.line(15, 13, 10, 13, stl[3])
    c.line(10, 13, 6, 16, cha[4])  # horn/wood inner belly
    c.px(3, 19, org[5])            # brass nock tip

    # Right composite limb curving out & back from (32, 12) -> (44, 19)
    right_top = [(32, 11), (37, 11), (41, 13), (44, 17), (44, 20), (41, 18), (37, 15), (32, 14)]
    c.polygon(right_top, kur[0])
    c.line(32, 12, 37, 12, stl[4])
    c.line(37, 12, 41, 14, stl[4])
    c.line(41, 14, 43, 18, stl[3])
    c.line(32, 13, 37, 13, stl[2])
    c.line(37, 13, 41, 16, wod[3])
    c.px(44, 19, org[4])

    # --- Top Repeating Magazine Hopper (연노 탄창, x=19..28, y=9..24) ---
    c.rect(19, 9, 28, 24, dwd[0])
    # 3/4 top crimson-lacquered magazine lid (y=10..14)
    c.rect(20, 10, 27, 14, red[3])
    c.hline(20, 27, 10, red[4])
    c.px(20, 10, org[5])
    c.px(27, 10, org[4])
    c.px(20, 14, org[5])
    c.px(27, 14, org[4])
    # Front/side magazine body (y=15..23)
    c.rect(20, 15, 27, 23, red[1])
    c.vline(20, 15, 23, red[2])
    c.hline(20, 27, 15, dwd[0])
    c.rect(22, 18, 25, 20, org[4])  # brass alliance plate on hopper
    c.px(23, 18, org[5])

    # Cocking lever arm attached to right side of magazine (x=28..34, y=15..23)
    c.line(28, 21, 33, 15, dwd[0])
    c.line(28, 22, 34, 16, cha[5])
    c.px(34, 15, red[3])  # red lacquered grip knob

    # Bolt crimson/white feather fletchings peeking out behind hopper (y=24..26)
    for fx in (20, 23, 26):
        c.px(fx, 25, wht[5])
        c.px(fx + 1, 25, red[3])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w03-war-drum — 48x48px (3x3, Class A)
# 출진 대형 전고(전쟁 북) 수레 — Massive crimson battle drum mounted on a
# heavy iron-rimmed wooden war cart.
# ---------------------------------------------------------------------------
def make_war_drum() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    stl = R["steel"]
    crm = R["cream"]
    wht = R["white"]
    red = R["red"]
    brk = R["brick"]
    org = R["orange"]

    # Ground contact shadow under war-drum carriage
    c.ellipse(23.5, 42.0, 20.5, 4.0, kur[0])
    c.hline(7, 40, 45, kur[1])

    # --- Heavy Iron-Rimmed Cart Wheels on Left & Right (y=27..43) ---
    for wx0, is_left in ((3, True), (37, False)):
        wcx = wx0 + 3.5
        wcy = 35.0
        c.ellipse(wcx, wcy, 3.8, 8.0, kur[0])
        c.ellipse(wcx, wcy, 3.0, 7.0, stl[4] if is_left else stl[3])
        c.ellipse(wcx, wcy, 2.2, 5.6, cha[4] if is_left else wod[3])
        c.ellipse(wcx, wcy, 1.4, 3.8, kur[1])
        ix = int(round(wcx))
        iy = int(round(wcy))
        c.vline(ix, iy - 5, iy + 5, cha[5])
        c.hline(ix - 2, ix + 2, iy, cha[5])
        hub_x = ix - 1 if is_left else ix + 1
        c.rect(hub_x - 1, iy - 2, hub_x + 1, iy + 2, dwd[0])
        c.px(hub_x, iy - 1, org[5])
        c.px(hub_x, iy, org[4])

    # --- Heavy Timber War-Cart Platform & Front Pull Shafts (y=29..44) ---
    c.rect(8, 29, 39, 37, dwd[0])
    c.rect(9, 30, 38, 33, flw[3])    # 3/4 top plank deck
    c.hline(9, 30, 30, cha[5])
    c.rect(9, 34, 38, 36, wod[2])    # front apron beam
    c.hline(9, 38, 34, cha[3])
    for rx in (11, 18, 24, 29, 36):
        c.px(rx, 35, org[4])         # brass cart studs

    # Forward-extending cart shafts & rest props (x=12..15 & x=32..35, y=36..44)
    for sx, is_left in ((12, True), (33, False)):
        c.rect(sx, 36, sx + 2, 44, dwd[0])
        c.vline(sx + 1, 36, 42, cha[5] if is_left else cha[4])
        c.rect(sx, 42, sx + 2, 43, org[4])  # brass shaft tip

    # --- Upright Carved Lacquer Drum Cradle Posts (x=9..38, y=16..32) ---
    for px0, is_left in ((9, True), (35, False)):
        c.rect(px0, 16, px0 + 3, 32, dwd[0])
        c.vline(px0 + 1, 17, 31, red[2] if is_left else red[1])
        c.vline(px0 + 2, 17, 31, dwd[2])
        # Gilded post finial cap
        c.rect(px0, 15, px0 + 3, 17, org[3])
        c.hline(px0 + 1, px0 + 2, 15, org[5])

    # Curved timber cradle bolster supporting drum belly
    c.rect(13, 27, 34, 31, dwd[0])
    c.hline(14, 33, 28, red[2])
    c.hline(14, 33, 29, dwd[2])

    # --- Massive 3/4 Crimson Battle Drum (전고, x=11..36, y=4..29) ---
    # 3/4 Barrel Body: shifted slightly upper-left (cx=22.5, cy=15.0) while taut ox-hide
    # front drumhead sits slightly lower-right/front (cx=24.5, cy=18.0) for unmistakable 3/4 depth!
    c.ellipse(23.0, 15.0, 12.2, 10.6, red[0])
    c.ellipse(23.5, 16.5, 12.0, 10.8, red[0])

    # Crimson-lacquered curved barrel staves visible across top & left side
    c.ellipse(23.0, 15.0, 11.2, 9.6, red[2])
    c.ellipse(21.5, 13.0, 9.5, 7.5, red[3])
    c.ellipse(20.0, 11.0, 6.8, 4.5, brk[4])  # warm glossy lacquer highlight on upper-left curve
    c.hline(18, 25, 7, brk[5])

    # Stave seam lines & golden tack band on crimson barrel top
    for sx in (15, 19, 23, 27, 31):
        c.line(sx, 6, sx + 1, 11, red[1])
    for tx in range(14, 33, 3):
        ty = 8 if 18 <= tx <= 28 else 10
        c.px(tx, ty, org[5])

    # Ornate gilded brass flame/sun canopy ornament atop battle drum (x=21..26, y=1..6)
    c.rect(21, 5, 26, 6, dwd[0])
    c.hline(22, 25, 5, org[4])
    c.polygon([(23, 1), (26, 4), (21, 4)], org[4])
    c.vline(23, 1, 4, org[5])
    c.px(23, 1, cha[7])
    c.px(21, 3, red[3])
    c.px(26, 3, red[3])

    # --- Taut Front Ox-Hide Drumhead (cx=24.5, cy=18.5, rx=10.5, ry=9.8) ---
    c.ellipse(24.5, 18.5, 10.6, 9.9, red[0])
    c.ellipse(24.5, 18.5, 9.7, 9.0, red[2])    # crimson rim collar
    c.ellipse(24.5, 18.5, 8.7, 8.0, crm[4])    # taut ox-hide base
    c.ellipse(23.8, 17.8, 7.6, 6.9, crm[5])    # top-left sunlit hide plane
    c.ellipse(22.5, 16.5, 4.8, 4.2, crm[6])    # specular hide sheen

    # Ring of brass tack studs around drumhead perimeter
    for deg in range(0, 360, 30):
        rad = math.radians(deg)
        tx = int(round(24.5 + 9.1 * math.cos(rad)))
        ty = int(round(18.5 + 8.4 * math.sin(rad)))
        c.px(tx, ty, org[5] if deg < 210 else org[4])

    # Painted Crimson Martial-Alliance Swirling Tomoe Crest on Drumhead (center 24, 18)
    c.ellipse(24.5, 18.5, 4.8, 4.4, red[3])
    c.ellipse(24.5, 18.5, 3.8, 3.4, crm[5])
    # Three swirling crimson comma-flames inside center ring
    c.rect(23, 16, 25, 17, red[2])
    c.px(26, 17, red[3])
    c.rect(25, 19, 26, 20, red[2])
    c.px(24, 21, red[3])
    c.rect(22, 18, 23, 20, red[2])
    c.px(24, 18, org[5])  # golden center eye

    # --- Two Heavy Padded War-Drum Mallets (북채) Slotted on Sides ---
    # Left mallet (x=5..9, y=18..28)
    c.line(6, 20, 9, 28, dwd[0])
    c.line(7, 20, 10, 28, cha[6])
    c.ellipse(6.5, 19.5, 2.0, 2.0, dwd[0])
    c.ellipse(6.5, 19.5, 1.3, 1.3, crm[6])
    c.px(9, 28, red[3])
    c.px(9, 29, red[4])

    # Right mallet (x=38..42, y=18..28)
    c.line(41, 20, 38, 28, dwd[0])
    c.line(40, 20, 37, 28, cha[5])
    c.ellipse(41.0, 19.5, 2.0, 2.0, dwd[0])
    c.ellipse(41.0, 19.5, 1.3, 1.3, crm[5])
    c.px(38, 28, red[3])
    c.px(38, 29, red[4])

    return c


# ---------------------------------------------------------------------------
# 6. mu-w03-war-rack — 48x32px (3x2, Class A)
# 전장 화살통·창·대형 궁시 보급 랙 — Field supply rack packed with bundled
# spears, recurve bows, and full quivers.
# ---------------------------------------------------------------------------
def make_war_rack() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    stl = R["steel"]
    crm = R["cream"]
    wht = R["white"]
    red = R["red"]
    org = R["orange"]

    # Ground contact shadow
    c.ellipse(23.5, 27.5, 21.0, 3.0, kur[0])
    c.hline(5, 42, 29, kur[1])

    # --- Heavy 3/4 Timber Field Supply Rack Frame (x=3..44, y=8..29) ---
    # Lower plank trough base (y=22..28)
    c.rect(3, 22, 44, 28, dwd[0])
    c.rect(4, 23, 43, 25, flw[3])    # 3/4 top trough deck
    c.hline(4, 34, 23, flw[4])
    c.rect(4, 26, 43, 27, wod[2])    # front plank fascia
    for bx in (5, 23, 42):
        c.rect(bx, 26, bx + 1, 27, stl[3])

    # Side A-frame timber posts (x=4..7 and x=40..43, y=8..28)
    for px0, is_left in ((4, True), (40, False)):
        c.rect(px0, 8, px0 + 3, 28, dwd[0])
        c.rect(px0 + 1, 8, px0 + 2, 9, cha[6] if is_left else cha[5])
        c.vline(px0 + 1, 10, 27, cha[4] if is_left else cha[3])
        c.vline(px0 + 2, 10, 27, wod[2])

    # Upper horizontal notched rack crossbar (x=6..41, y=12..15)
    c.rect(6, 12, 41, 15, dwd[0])
    c.hline(7, 40, 13, cha[5])
    c.hline(7, 40, 14, wod[2])

    # --- Left Section: Bundled War Spears & Crescent Halberd (x=8..19, y=1..25) ---
    spear_xs = [9, 11, 14, 16, 18]
    for idx_s, sx in enumerate(spear_xs):
        top_y = 2 if idx_s in (1, 2, 3) else 3
        # Hardwood shaft
        c.vline(sx, top_y + 5, 25, cha[5] if idx_s % 2 == 0 else cha[4])
        c.vline(sx + 1, top_y + 5, 25, dwd[1])
        # Forged steel spearhead (y=top_y..top_y+4)
        c.vline(sx, top_y, top_y + 4, stl[5])
        c.px(sx, top_y, wht[6])
        c.px(sx - 1, top_y + 2, stl[4])
        c.px(sx + 1, top_y + 2, stl[2])
        c.px(sx - 1, top_y + 3, stl[3])
        c.px(sx + 1, top_y + 3, kur[1])
        # Crescent side-blade on halberd (#2 at sx=14)
        if idx_s == 2:
            c.px(sx - 2, top_y + 2, stl[5])
            c.px(sx - 2, top_y + 3, stl[6])
            c.px(sx - 2, top_y + 4, stl[4])
        # Red horsehair throat tassel below blade
        c.px(sx - 1, top_y + 5, red[3])
        c.px(sx, top_y + 5, red[4])
        c.px(sx + 1, top_y + 6, red[2])

    # Crimson cord binding bundling the spear shafts together at y=18..19
    c.rect(9, 18, 19, 19, red[1])
    c.hline(9, 18, 18, red[3])
    c.px(13, 18, org[5])

    # --- Center Section: Two Composite Recurve War Bows (각궁, x=19..31, y=6..23) ---
    for by_off, bright in ((0, True), (6, False)):
        gy = 10 + by_off
        # Taut bowstring behind/below recurve limbs
        c.hline(20, 30, gy + 3, crm[4] if bright else crm[2])
        # Double-curved horn-and-sinew M-profile bow limbs
        bow_pts = [
            (19, gy + 3), (20, gy + 1), (22, gy - 1), (24, gy),
            (25, gy + 1), (26, gy), (28, gy - 1), (30, gy + 1), (31, gy + 3),
        ]
        for bx, by in bow_pts:
            c.px(bx, by + 1, dwd[0])
            c.px(bx, by, cha[6] if bright else cha[4])
        # Crimson leather center grip & horn siyah tips
        c.hline(24, 26, gy + 1, red[3] if bright else red[2])
        c.px(19, gy + 3, crm[6])
        c.px(31, gy + 3, crm[5])

    # --- Right Section: Three Brimming Leather & Bamboo Field Quivers (x=30..41, y=5..26) ---
    quiver_specs = [(31, 13), (35, 14), (38, 13)]
    for q_idx, (qx, qy) in enumerate(quiver_specs):
        # Dense bundle of arrows protruding from quiver mouth (y=qy-7..qy)
        for ax_off, ay_top, f_col in ((-1, qy - 6, wht[6]), (1, qy - 7, red[4]), (2, qy - 5, wht[5])):
            ax = qx + 1 + ax_off
            c.vline(ax, ay_top + 2, qy, cha[5])
            c.px(ax, ay_top, f_col)
            c.px(ax, ay_top + 1, red[3] if f_col == wht[6] else wht[5])
            c.px(ax - 1, ay_top + 1, f_col)

        # Cylindrical quiver body (4px wide, y=qy..25)
        c.rect(qx, qy, qx + 3, 25, dwd[0])
        c.vline(qx + 1, qy + 1, 24, cha[5] if q_idx != 1 else cha[4])
        c.vline(qx + 2, qy + 1, 24, wod[3])
        # Crimson lacquered rim & mid-band with brass buckle
        c.hline(qx + 1, qx + 2, qy + 1, red[3])
        c.hline(qx + 1, qx + 2, qy + 6, red[2])
        c.px(qx + 1, qy + 6, org[5])

    return c


# ---------------------------------------------------------------------------
# 7. mu-w03-war-braz — 32x48px (2x3, Class A)
# 군영 야간 경계 대형 쇠화로 봉화대 — Elevated stone-and-iron signal beacon
# blazing bright orange with rising smoke.
# ---------------------------------------------------------------------------
def make_war_braz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    stl = R["steel"]
    kaw = R["kawara"]
    red = R["red"]
    org = R["orange"]
    cha = R["cha"]
    aka = R["aka"]
    wht = R["white"]

    # Ground contact shadow beneath granite plinth
    c.ellipse(15.5, 43.5, 12.5, 3.0, kur[0])
    c.hline(6, 25, 45, kur[1])

    # --- Stepped Cut-Granite Signal Plinth (x=5..26, y=31..45) ---
    # Lower wider stone step (x=5..26, y=39..44)
    c.rect(5, 39, 26, 44, kur[0])
    c.rect(6, 40, 25, 41, stn[4])    # 3/4 top step ledge
    c.hline(6, 18, 40, stn[5])
    c.rect(6, 42, 25, 43, stn[2])    # front stone masonry
    c.vline(12, 42, 43, kur[1])
    c.vline(19, 42, 43, kur[1])

    # Upper tapered stone pedestal (x=7..24, y=31..40)
    c.rect(7, 31, 24, 40, kur[0])
    # 3/4 top granite table warmed in center by downward firelight!
    c.rect(8, 32, 23, 34, stn[4])
    c.hline(8, 17, 32, stn[5])
    c.rect(11, 32, 20, 34, aka[5])   # warm amber firelight cast on stone top
    c.rect(13, 33, 18, 34, org[4])
    # Front ashlar masonry wall (y=35..39)
    c.rect(8, 35, 23, 39, stn[3])
    c.rect(17, 35, 23, 39, flg[2])   # right side cooler shadow
    c.hline(8, 23, 37, kur[1])       # horizontal mortar joint
    c.vline(15, 35, 36, kur[1])
    c.vline(11, 38, 39, kur[1])
    c.vline(19, 38, 39, kur[1])

    # --- Heavy Wrought-Iron Tripod Legs (y=26..34) ---
    # Left leg
    c.polygon([(8, 26), (11, 26), (10, 33), (8, 33)], kur[0])
    c.vline(9, 27, 32, stl[3])
    c.px(9, 32, org[3])
    # Right leg
    c.polygon([(20, 26), (23, 26), (23, 33), (21, 33)], kur[0])
    c.vline(22, 27, 32, stl[2])
    # Center-front leg
    c.rect(14, 27, 17, 34, kur[0])
    c.vline(15, 28, 33, stl[4])
    c.px(15, 28, org[4])

    # --- Flared Wrought-Iron Signal Fire Basket (x=6..25, y=18..27) ---
    c.polygon([(6, 19), (25, 19), (23, 27), (8, 27)], kur[0])
    # Glowing bed of burning pitch-logs & incandescent red/gold embers inside cage
    c.polygon([(8, 20), (23, 20), (21, 26), (10, 26)], red[2])
    c.polygon([(9, 20), (22, 20), (20, 25), (11, 25)], org[3])
    c.ellipse(15.5, 22.0, 5.0, 2.2, org[5])
    c.hline(13, 18, 22, cha[7])

    # Forged vertical iron cage ribs & riveted bands wrapping in front of embers
    c.hline(7, 24, 26, stl[2])       # lower iron ring
    c.hline(8, 16, 26, stl[3])
    for rx in (8, 12, 16, 19, 23):
        c.vline(rx, 20, 26, kur[0])
        if rx in (8, 12, 16):
            c.vline(rx, 21, 25, stl[3])
            c.px(rx, 21, org[4])     # hot rim reflection on iron bars
    # Upper flared iron rim ring (y=18..20)
    c.hline(6, 25, 19, kur[0])
    c.hline(7, 24, 20, stl[3])
    c.hline(7, 15, 19, stl[4])
    c.px(6, 18, stl[4])
    c.px(25, 18, stl[3])

    # --- Roaring Blazing Signal Bonfire (x=7..24, y=8..19) ---
    # Outer crimson/deep-orange flame tongues
    c.polygon([(8, 19), (7, 14), (11, 10), (15, 7), (19, 9), (24, 14), (23, 19)], red[2])
    c.polygon([(9, 19), (9, 14), (12, 10), (15, 7), (19, 10), (22, 15), (22, 19)], org[2])
    # Separate lively side flame licks
    c.polygon([(8, 16), (7, 12), (10, 14)], org[3])
    c.polygon([(23, 16), (24, 11), (21, 14)], org[2])
    c.px(15, 6, red[3])

    # Mid bright orange blaze
    c.polygon([(10, 19), (10, 14), (13, 10), (15, 8), (18, 11), (21, 15), (21, 19)], org[4])
    c.px(11, 11, org[4])
    c.px(20, 12, org[4])

    # Brilliant golden-yellow & incandescent white-hot heart
    c.polygon([(12, 19), (12, 15), (15, 10), (18, 15), (19, 19)], org[5])
    c.polygon([(13, 19), (14, 14), (15, 12), (17, 15), (17, 19)], cha[7])
    c.rect(14, 16, 16, 18, wht[6])
    c.px(15, 15, wht[6])

    # Rising glowing fire sparks
    c.px(9, 9, org[5])
    c.px(22, 9, org[4])
    c.px(13, 6, org[5])

    # --- Billowing Night-Watch Signal Smoke Plumes (y=1..8, drifting up-right) ---
    c.ellipse(16.5, 6.5, 3.2, 1.8, kur[2])
    c.ellipse(16.0, 7.0, 2.2, 1.2, aka[4])   # warm fire-lit underside of smoke
    c.ellipse(19.0, 4.2, 4.0, 2.0, kur[3])
    c.ellipse(18.2, 3.8, 2.8, 1.3, kaw[4])
    c.ellipse(22.0, 2.2, 3.5, 1.6, kur[4])
    c.hline(20, 23, 1, stn[4])

    return c


# ---------------------------------------------------------------------------
# 8. mu-w03-war-med — 48x32px (3x2, Class A)
# 야전 군의관 들것·붕대·약상자 — Canvas field stretcher resting beside
# red-crossed herbal poultice chests.
# ---------------------------------------------------------------------------
def make_war_med() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    crm = R["cream"]
    kin = R["kinari"]
    wht = R["white"]
    red = R["red"]
    mid = R["midori"]
    org = R["orange"]

    # Ground contact shadow beneath stretcher, chests & poultice jar
    c.ellipse(16.5, 27.5, 14.5, 2.8, kur[0])
    c.ellipse(36.5, 26.5, 9.5, 3.2, kur[0])

    # --- 3/4 Stacked Red-Crossed Herbal Medicine Chests (x=30..45, y=4..27) ---
    # Lower large hardwood medicine chest (x=30..45, y=13..27)
    c.rect(30, 13, 45, 27, dwd[0])
    c.rect(31, 14, 44, 17, flw[4])   # 3/4 top lid
    c.hline(31, 41, 14, cha[5])
    c.rect(31, 18, 44, 26, wod[2])   # front chest face
    c.hline(31, 44, 18, cha[3])
    # Brass corner fittings & clasp
    for bx, by in ((31, 18), (43, 18), (31, 25), (43, 25)):
        c.px(bx, by, org[4])
    c.rect(37, 17, 38, 18, org[5])
    # Crisp white square medical plaque with crimson cross on lower chest front
    c.rect(35, 20, 41, 26, dwd[1])
    c.rect(35, 20, 41, 25, wht[5])
    c.hline(35, 40, 20, wht[6])
    c.vline(38, 21, 24, red[2])
    c.hline(36, 40, 22, red[2])
    c.px(38, 22, red[3])

    # Upper portable field-surgeon medicine box (x=32..43, y=5..15)
    c.rect(32, 5, 43, 15, dwd[0])
    c.rect(33, 6, 42, 8, cha[5])     # 3/4 top lid
    c.hline(33, 40, 6, cha[6])
    # Brass carrying handle on top lid
    c.hline(36, 39, 4, org[5])
    c.px(36, 5, org[4])
    c.px(39, 5, org[4])
    # Front of upper medic box
    c.rect(33, 9, 42, 14, wod[3])
    c.rect(36, 9, 40, 13, wht[6])
    c.vline(38, 10, 12, red[3])
    c.hline(37, 39, 11, red[3])

    # --- Field Bamboo-and-Canvas Stretcher (들것, x=2..31, y=14..29) ---
    # Short wooden stretcher support feet (y=25..29)
    for fx in (6, 25):
        c.rect(fx, 25, fx + 2, 29, dwd[0])
        c.vline(fx + 1, 25, 28, wod[3])

    # Rear bamboo carrying pole (x=3..30, y=14..16)
    c.rect(3, 14, 30, 16, dwd[0])
    c.hline(4, 29, 15, cha[6])
    for nx in (8, 14, 20, 26):
        c.px(nx, 15, wod[3])  # bamboo node rings

    # Taut laced canvas litter bed (x=6..27, y=16..24)
    c.rect(6, 16, 27, 24, dwd[0])
    c.rect(7, 16, 26, 23, kin[4])
    c.hline(7, 25, 16, crm[5])
    c.rect(11, 18, 24, 21, kin[3])   # subtle canvas sag depression
    # Rope lacing grommets along top & bottom poles
    for gx in range(8, 26, 3):
        c.px(gx, 16, cha[4])
        c.px(gx, 23, cha[4])

    # Rolled white cloth head-bolster pillow on left of stretcher (x=7..11, y=17..22)
    c.rect(7, 17, 11, 22, kin[1])
    c.rect(8, 17, 11, 21, wht[5])
    c.vline(8, 17, 21, wht[6])
    c.px(10, 19, red[3])             # tiny crimson cord tie

    # Folded green medicinal herb compress & rolled white bandages on stretcher
    c.rect(13, 18, 17, 21, mid[2])
    c.rect(13, 18, 16, 20, mid[5])   # green herbal poultice wrap
    c.px(14, 18, mid[6])

    # Two clean rolled linen bandages sitting ready (x=19..24, y=18..22)
    for bx, by in ((19, 18), (22, 19)):
        c.rect(bx, by, bx + 2, by + 2, crm[2])
        c.rect(bx, by, bx + 1, by + 1, wht[6])
        c.px(bx + 2, by + 1, crm[4])
    # Trailing loose bandage strip
    c.hline(17, 21, 22, wht[5])

    # Front bamboo carrying pole (x=2..31, y=23..25)
    c.rect(2, 23, 31, 25, dwd[0])
    c.hline(3, 30, 24, cha[6])
    c.px(3, 24, cha[7])
    c.px(30, 24, cha[5])
    for nx in (7, 13, 19, 25):
        c.px(nx, 24, wod[2])

    # --- Celadon Herbal Poultice Jar (청자 약단지) in Foreground Right (x=27..33, y=19..29) ---
    c.ellipse(30.0, 24.5, 3.4, 4.0, dwd[0])
    c.ellipse(30.0, 24.5, 2.5, 3.1, mid[4])
    c.ellipse(29.3, 23.8, 1.6, 2.1, mid[5])
    c.px(29, 23, mid[6])             # celadon glaze specular highlight
    # Cloth lid cover cinched with crimson string
    c.rect(28, 19, 32, 21, dwd[0])
    c.hline(29, 31, 19, crm[6])
    c.hline(28, 32, 20, crm[4])
    c.hline(29, 31, 21, red[3])

    return c


# ---------------------------------------------------------------------------
# 9. mu-w03-war-supp — 48x32px (3x2, Class A)
# 군량미 가마니·건초 더미 보급소 — Stacked military grain sacks and water
# casks under a small canvas tarp.
# ---------------------------------------------------------------------------
def make_war_supp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    ear = R["earth"]
    aka = R["aka"]
    stl = R["steel"]
    crm = R["cream"]
    kin = R["kinari"]
    wht = R["white"]
    red = R["red"]

    # Ground contact shadow across supply depot
    c.ellipse(23.5, 27.5, 21.0, 3.2, kur[0])
    c.hline(5, 42, 29, kur[1])

    # --- Slatted Wooden Quartermaster Pallet (x=4..43, y=24..28) ---
    c.rect(4, 24, 43, 28, dwd[0])
    c.rect(5, 25, 42, 26, flw[3])
    c.hline(5, 42, 27, wod[2])
    for sx in range(8, 41, 6):
        c.vline(sx, 25, 27, dwd[1])

    # --- Golden Hay / Fodder Mound at Back-Left (건초 더미, x=4..16, y=10..24) ---
    c.ellipse(10.0, 18.0, 6.0, 6.2, dwd[0])
    c.ellipse(10.0, 18.0, 5.1, 5.2, cha[5])
    c.ellipse(9.2, 16.8, 3.8, 3.8, cha[6])
    # Textured straw wisps & binding twine
    for wx, wy, wcol in ((7, 13, cha[7]), (9, 12, aka[7]), (11, 14, cha[7]), (6, 17, aka[6]), (8, 19, cha[4]), (12, 17, cha[4])):
        c.px(wx, wy, wcol)
        c.px(wx + 1, wy + 1, wcol)
    c.hline(6, 14, 18, wod[2])  # hemp bale cord

    # --- Stacked Burlap/Straw Military Grain Sacks (군량미 가마니, x=8..31, y=9..26) ---
    def draw_grain_sack(cx_s: float, cy_s: float, rx_s: float, ry_s: float, neck_left: bool = True) -> None:
        c.ellipse(cx_s, cy_s, rx_s, ry_s, dwd[0])
        c.ellipse(cx_s, cy_s, rx_s - 0.9, ry_s - 0.9, ear[2])
        c.ellipse(cx_s - 0.5, cy_s - 0.6, rx_s - 1.3, ry_s - 1.3, cha[5])
        c.ellipse(cx_s - 1.2, cy_s - 1.2, rx_s - 2.3, ry_s - 2.2, cha[6])
        # Woven straw cross-hatch texture
        icx, icy = int(round(cx_s)), int(round(cy_s))
        for ty in range(icy - 2, icy + 3, 2):
            for tx in range(icx - 3, icx + 3, 2):
                c.px(tx, ty, ear[3] if (tx + ty) % 4 == 0 else cha[7])
        # Cinched sack ear & crimson military tie cord
        nx = int(round(cx_s - rx_s + 0.5)) if neck_left else int(round(cx_s + rx_s - 1.5))
        ny = int(round(cy_s - 1))
        c.rect(nx, ny, nx + 1, ny + 2, red[2])
        c.px(nx, ny, red[4])
        c.px(nx - 1 if neck_left else nx + 2, ny, cha[6])

    # Bottom row of 3 plump grain sacks
    draw_grain_sack(13.0, 21.5, 5.2, 4.2, neck_left=True)
    draw_grain_sack(27.0, 21.5, 5.0, 4.2, neck_left=False)
    draw_grain_sack(20.0, 22.0, 5.4, 4.3, neck_left=True)
    # Second tier of grain sacks
    draw_grain_sack(16.5, 16.0, 5.0, 3.8, neck_left=True)
    draw_grain_sack(24.0, 16.5, 4.8, 3.8, neck_left=False)

    # White military ration tally tag pinned on front-center sack
    c.rect(19, 21, 21, 24, wht[5])
    c.px(20, 22, kur[1])
    c.px(20, 23, red[3])

    # --- Two Iron-Hooped Wooden Water Casks on Right (물통, x=30..43, y=10..27) ---
    def draw_water_cask(x0: int, y0: int, w_c: int, h_c: int) -> None:
        c.rect(x0, y0 + 2, x0 + w_c - 1, y0 + h_c - 2, dwd[0])
        c.ellipse(x0 + (w_c - 1) / 2.0, y0 + 2.5, w_c / 2.0, 2.5, dwd[0])
        c.ellipse(x0 + (w_c - 1) / 2.0, y0 + h_c - 2.5, w_c / 2.0, 2.2, dwd[0])
        # Stave vertical shading
        for vx in range(x0 + 1, x0 + w_c - 1):
            frac = (vx - x0) / max(1, w_c - 1)
            scol = cha[5] if frac < 0.35 else (flw[3] if frac < 0.7 else wod[2])
            c.vline(vx, y0 + 3, y0 + h_c - 3, scol)
        # Iron barrel hoops
        for hy in (y0 + 5, y0 + h_c - 4):
            c.hline(x0 + 1, x0 + w_c - 2, hy, stl[2])
            c.hline(x0 + 1, x0 + w_c // 2, hy, stl[4])
        # 3/4 elliptical oak top head & wooden bung stopper
        c.ellipse(x0 + (w_c - 1) / 2.0, y0 + 2.5, w_c / 2.0 - 1.0, 1.6, flw[4])
        c.px(x0 + w_c // 2 - 1, y0 + 2, cha[6])
        c.px(x0 + w_c // 2 + 1, y0 + 2, dwd[2])  # bung plug

    draw_water_cask(30, 10, 9, 13)
    draw_water_cask(34, 14, 9, 13)

    # --- Angled Oiled-Canvas Shelter Tarp Overhead (천막 덮개, x=10..36, y=3..14) ---
    tarp_poly = [(15, 3), (33, 4), (36, 12), (10, 13)]
    c.polygon(tarp_poly, dwd[0])
    c.polygon([(15, 4), (32, 5), (35, 11), (11, 12)], kin[4])
    c.polygon([(15, 4), (25, 4), (23, 11), (11, 12)], crm[5])
    c.line(16, 4, 28, 4, wht[5])
    # Canvas fold creases
    c.line(19, 5, 16, 11, kin[2])
    c.line(26, 5, 25, 11, kin[2])
    c.line(20, 5, 17, 11, crm[6])
    # Crimson alliance border stripe along front tarp hem
    c.line(11, 11, 35, 10, red[3])
    c.line(11, 12, 35, 11, red[2])

    # Corner guy-ropes anchoring tarp down to depot pallet corners
    c.line(10, 13, 6, 25, cha[5])
    c.line(36, 12, 42, 25, cha[4])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w03-war-crtr — 48x32px (3x2, Class C, decal)
# 화약·장풍 맞은 전장 흙구덩이(바닥) — Walkable scorched battlefield blast
# crater with cracked soil and broken arrows.
# ---------------------------------------------------------------------------
def make_war_crtr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    ink = R["ink"]
    asp = R["asphalt"]
    dwd = R["darkwood"]
    soi = R["soil"]
    ear = R["earth"]
    cha = R["cha"]
    stn = R["stone"]
    stl = R["steel"]
    crm = R["cream"]
    wht = R["white"]
    red = R["red"]
    org = R["orange"]

    cx, cy = 23.5, 15.5

    # --- Organic Irregular Blast Crater Field (no rectangular edge, pure ground decal) ---
    for y in range(1, 31):
        for x in range(2, 46):
            dx = (x - cx) / 19.0
            dy = (y - cy) / 11.8
            ang = math.atan2(dy, dx)
            # Multi-harmonic angular perturbation for natural jagged blast rim
            wobble = (
                0.10 * math.sin(3.0 * ang + 0.7)
                + 0.07 * math.cos(5.0 * ang - 1.1)
                + 0.05 * math.sin(8.0 * ang + 2.0)
            )
            dist = math.hypot(dx, dy) + wobble

            if dist > 1.02:
                continue

            # Directional factor: <0 means upper-left quadrant, >0 means lower-right quadrant
            light_dot = (dx * 0.72 + dy * 0.69)

            if dist > 0.76:
                # Outer ejected dirt apron & scorched dust lip (lit on NW, shaded on SE)
                if dist > 0.93:
                    # Feathered irregular clod perimeter
                    if ((x * 7 + y * 13) % 5) in (0, 1):
                        continue
                    c.px(x, y, soi[2] if light_dot < 0 else soi[1])
                else:
                    if light_dot < -0.15:
                        c.px(x, y, ear[4] if ((x + y) % 3 != 0) else ear[5])
                    elif light_dot < 0.25:
                        c.px(x, y, ear[2])
                    else:
                        c.px(x, y, soi[2])
            elif dist > 0.50:
                # Steep inner crater slope (INVERTED lighting: NW cliff casts deep undercut shadow,
                # SE inner wall catches top-left sunlight!)
                if light_dot < -0.18:
                    c.px(x, y, dwd[0] if dist > 0.64 else soi[0])
                elif light_dot < 0.15:
                    c.px(x, y, soi[1])
                else:
                    c.px(x, y, ear[3] if dist > 0.62 else soi[3])
            else:
                # Deep scorched gunpowder / palm-strike blast pit floor
                nval = (x * 11 + y * 17) % 7
                if dist < 0.26:
                    c.px(x, y, kur[0] if nval < 4 else ink[1])
                else:
                    c.px(x, y, asp[1] if nval < 4 else kur[1])

    # --- Radiating Blast Fracture Cracks & Scorch Streaks ---
    cracks = [
        [(14, 12), (9, 9), (5, 7), (3, 5)],
        [(18, 10), (16, 6), (14, 3)],
        [(28, 10), (31, 6), (35, 3)],
        [(33, 13), (39, 10), (44, 8)],
        [(34, 18), (40, 21), (44, 24)],
        [(27, 21), (30, 26), (33, 29)],
        [(18, 21), (14, 26), (10, 28)],
        [(12, 17), (6, 19), (2, 21)],
    ]
    for pts in cracks:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            c.line(x0, y0, x1, y1, soi[0] if i == 0 else soi[1])
            c.px(x1, y1 + (1 if y1 < 30 else -1), ear[3])

    # Smoldering ember fissures inside the blackened blast center
    c.line(19, 15, 24, 16, red[1])
    c.line(24, 16, 28, 14, red[2])
    c.line(22, 17, 26, 18, red[1])
    c.px(23, 15, org[4])
    c.px(24, 16, org[5])
    c.px(26, 15, org[3])
    c.px(21, 16, red[3])

    # Scattered scorched rock clods around crater lip
    for rx, ry, rcol in ((9, 14, stn[3]), (16, 8, stn[4]), (35, 21, stn[2]), (29, 24, stn[3]), (38, 14, ear[4])):
        c.px(rx, ry, kur[0])
        c.px(rx, ry - 1, rcol)

    # --- Walkable Low-Profile Broken Arrows Lying in/around Crater ---
    # Broken arrow #1 embedded obliquely in lower-left rim ((10, 23) -> (16, 18))
    c.line(10, 24, 16, 19, dwd[0])
    c.line(10, 23, 16, 18, cha[6])
    c.px(10, 23, wht[5])             # white feather fletching
    c.px(11, 22, red[3])             # crimson fletching band
    c.px(9, 24, wht[4])

    # Snapped arrow #2 lying flat across upper-right rim ((31, 13) -> (39, 11))
    c.line(31, 14, 39, 12, dwd[0])
    c.line(31, 13, 38, 11, cha[5])
    c.px(30, 13, stl[5])             # iron arrowhead pointing into pit
    c.px(31, 14, stl[3])
    c.px(38, 11, crm[5])             # tail fletching
    c.px(39, 11, red[3])

    # Splintered half-shaft #3 on lower-right floor ((26, 19) -> (31, 21))
    c.line(26, 19, 31, 21, cha[4])
    c.px(31, 21, red[3])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w03-war-tent", 4, 3, "Class A", make_war_tent),
    ("mu-w03-war-map", 4, 3, "Class A", make_war_map),
    ("mu-w03-war-bar", 4, 2, "Class A", make_war_bar),
    ("mu-w03-war-ball", 3, 3, "Class A", make_war_ball),
    ("mu-w03-war-drum", 3, 3, "Class A", make_war_drum),
    ("mu-w03-war-rack", 3, 2, "Class A", make_war_rack),
    ("mu-w03-war-braz", 2, 3, "Class A", make_war_braz),
    ("mu-w03-war-med", 3, 2, "Class A", make_war_med),
    ("mu-w03-war-supp", 3, 2, "Class A", make_war_supp),
    ("mu-w03-war-crtr", 3, 2, "Class C (decal)", make_war_crtr),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu03_cliff_pavilion_alchemy_tomb - Batch mu03_b09 War Camp & Siege Barricade (4x QA + 1x | murim-wuxia.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(30, 34, 46, 255), outline=(66, 74, 94, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 60, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 80, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 80, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(94, 104, 130, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 46, 60, 255), outline=(96, 106, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
