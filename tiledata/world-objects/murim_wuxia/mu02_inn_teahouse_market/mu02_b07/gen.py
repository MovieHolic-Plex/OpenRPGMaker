#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu02_b07.

World: murim_wuxia / Wave: mu02_inn_teahouse_market / Batch: mu02_b07
Title: 도박장·투계장·주사위 방·전당포 (10)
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_sycee(c: Canvas, x: int, y: int) -> None:
    """Draw a miniature 5x3 boat-shaped silver ingot (은자/원보) with top-left gleam."""
    stl = R["steel"]
    cwh = R["coolwhite"]
    whi = R["white"]
    # Boat ears & central dome
    c.hline(x + 1, x + 3, y + 2, stl[2])
    c.hline(x, x + 4, y + 1, stl[4])
    c.px(x, y, whi[6])        # left upturned wing gleam
    c.px(x + 4, y, cwh[4])    # right upturned wing
    c.px(x + 2, y, whi[5])    # central belly bump
    c.px(x + 1, y + 1, cwh[5])
    c.px(x + 2, y + 1, whi[6])


# ---------------------------------------------------------------------------
# 1. mu-w02-gam-dice — 64x32px (4x2, Class A)
# 대소(大小) 주사위·은자 도박 긴 탁자 — Busy red-cloth gambling table painted
# with big/small squares, dice cup, and silver ingots.
# ---------------------------------------------------------------------------
def make_gam_dice() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    brk = R["brick"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    crm = R["cream"]
    whi = R["white"]
    kur = R["kuro"]
    ink = R["ink"]

    # Ground contact shadow beneath 4-tile table legs & stretcher rails
    c.rect(3, 28, 60, 29, kur[0])
    c.hline(5, 58, 30, kur[1])

    # --- Back/Side Table Legs & Lower Stretcher Bars (y=21..29) ---
    # Back leg tips peeking slightly inside front legs + front corner legs
    for lx in (4, 56):
        c.rect(lx, 20, lx + 3, 29, dwd[0])
        c.vline(lx + 1, 21, 28, brk[3])
        c.vline(lx + 2, 21, 28, dwd[3])
        # Brass foot ferrule
        c.hline(lx + 1, lx + 2, 28, org[4])
    # Center support leg pair for long 4-tile gambling table
    c.rect(30, 23, 33, 29, dwd[0])
    c.vline(31, 24, 28, brk[2])
    c.vline(32, 24, 28, dwd[2])
    # Carved wooden lower stretcher rail connecting legs (y=25..26)
    c.rect(7, 25, 56, 26, dwd[0])
    c.hline(8, 29, 25, dwd[3])
    c.hline(34, 55, 25, dwd[3])

    # --- Table Body: Rosewood Frame + Crimson Baize Top (x=2..61, y=3..24) ---
    c.rect(2, 3, 61, 20, dwd[0])
    c.px(2, 3, None)
    c.px(61, 3, None)

    # Outer carved rosewood tabletop molding (x=3..60, y=4..19)
    c.rect(3, 4, 60, 19, brk[2])
    c.hline(4, 59, 4, cha[5])     # top-left lit wooden rail highlight
    c.vline(3, 5, 18, cha[4])
    c.vline(60, 5, 18, dwd[2])
    c.hline(4, 59, 19, brk[3])    # front wooden lip catching top light

    # Brass corner reinforcement brackets on tabletop corners
    for cx0, cy0 in ((3, 4), (58, 4), (3, 18), (58, 18)):
        c.rect(cx0, cy0, cx0 + 2, cy0 + 1, org[4])
        c.px(cx0, cy0, org[5])

    # --- Recessed Crimson Gambling Baize Cloth (x=5..58, y=5..18) ---
    for y in range(5, 19):
        for x in range(5, 59):
            # Subtle brushed wool felt texture with warm top-left to bottom-right falloff
            if y == 5 or x == 5:
                col = mpl[1]  # inner recess shadow under wooden rail
            else:
                base = red[2] if (x + y < 44) else mpl[3]
                if (x * 3 + y * 5) % 11 == 0:
                    col = red[3]
                elif (x * 7 + y * 3) % 13 == 0:
                    col = mpl[2]
                else:
                    col = base
            c.px(x, y, col)

    # --- Front Draped Crimson Table Valance & Rosewood Apron (x=3..60, y=20..24) ---
    c.rect(3, 20, 60, 24, dwd[0])
    # Rosewood under-apron beam at sides, draped gold-trimmed crimson cloth across front
    for x in range(4, 60):
        fold = (x % 6)
        if x < 8 or x > 55:
            c.px(x, 20, brk[2])
            c.px(x, 21, dwd[3])
            c.px(x, 22, dwd[2])
            c.px(x, 23, dwd[0])
        else:
            # Pleated crimson cloth overhang
            c.px(x, 20, red[3] if fold in (1, 2) else red[2])
            c.px(x, 21, red[2] if fold in (1, 2) else mpl[2])
            c.px(x, 22, mpl[2] if fold in (1, 2) else mpl[1])
            # Gold brocade trim hem + scalloped bottom edge
            c.px(x, 23, org[5] if fold in (1, 2) else org[3])
            c.px(x, 24, dwd[0] if fold not in (0, 5) else None)

    # --- Painted Gold Betting Zones on the Red Cloth ---
    # 1) Left Betting Square: '大' (Big) at x=7..23, y=6..17
    c.frame(7, 6, 23, 17, org[4])
    c.px(7, 6, org[5])
    c.px(23, 6, org[5])
    c.px(7, 17, org[5])
    c.px(23, 17, org[5])
    # Crisp pixel character '大' centered around (15, 11)
    c.hline(12, 18, 9, org[5])      # horizontal bar
    c.vline(15, 7, 11, org[5])      # upper/center stem
    c.px(14, 12, org[5])            # left leg sweep
    c.px(13, 13, org[5])
    c.px(12, 14, crm[5])
    c.px(16, 12, org[5])            # right leg sweep
    c.px(17, 13, org[5])
    c.px(18, 14, org[4])

    # 2) Center Dealer Zone Divider Frame (x=25..38, y=6..17)
    c.vline(25, 6, 17, org[3])
    c.vline(38, 6, 17, org[3])
    c.hline(26, 37, 6, org[3])

    # 3) Right Betting Square: '小' (Small) at x=40..56, y=6..17
    c.frame(40, 6, 56, 17, org[4])
    c.px(40, 6, org[5])
    c.px(56, 6, org[5])
    c.px(40, 17, org[5])
    c.px(56, 17, org[5])
    # Crisp pixel character '小' centered around (48, 11)
    c.vline(48, 8, 14, org[5])      # center vertical hook
    c.px(47, 14, org[5])
    c.px(45, 10, org[5])            # left dot stroke
    c.px(44, 11, crm[5])
    c.px(44, 12, org[4])
    c.px(51, 10, org[5])            # right dot stroke
    c.px(52, 11, org[5])
    c.px(52, 12, org[4])

    # --- Center Dealer Equipment: Lacquered Dice Cup, Saucer & 3 Ivory Dice ---
    # Wooden dice saucer tray (cx=33, cy=13, rx=4.2, ry=2.6)
    c.ellipse(33.0, 13.5, 4.3, 2.6, dwd[0])
    c.ellipse(33.0, 13.2, 3.4, 1.9, cha[3])
    c.hline(31, 34, 12, cha[5])
    # Three tiny 2x2 ivory dice resting on/beside the saucer showing pips!
    for dx0, dy0, pip_col in ((31, 12, red[2]), (34, 13, ink[1]), (32, 15, red[2])):
        c.rect(dx0, dy0, dx0 + 1, dy0 + 1, whi[6])
        c.px(dx0 + 1, dy0 + 1, crm[4])
        c.px(dx0, dy0, pip_col)

    # Lifted/tilted bamboo-and-lacquer dice shaker cup (주사위 컵, x=26..31, y=7..13)
    c.rect(26, 7, 31, 13, dwd[0])
    c.rect(27, 8, 30, 12, cha[4])
    c.vline(27, 8, 12, cha[6])      # cylindrical highlight
    c.vline(30, 8, 12, cha[2])      # right shadow
    c.hline(27, 30, 7, cha[7])      # top dome rim
    c.hline(27, 30, 10, org[4])     # brass hoop band around dice cup

    # --- Wagers Scattered Across '大' and '小' Squares (Silver Sycee, Coins & Chips) ---
    # Heavy silver sycee ingots stacked on '大' (left)
    draw_sycee(c, 8, 7)
    draw_sycee(c, 9, 13)
    draw_sycee(c, 18, 14)
    # Copper coin stack on '大' (x=19..21, y=7..10)
    c.rect(19, 8, 21, 10, dwd[0])
    c.hline(19, 21, 7, org[5])
    c.hline(19, 21, 8, org[4])
    c.hline(19, 21, 9, org[3])

    # Silver sycee ingots & strung copper coins + bamboo tallies on '小' (right)
    draw_sycee(c, 42, 13)
    draw_sycee(c, 50, 7)
    # Strung copper cash loop on '小' (x=49..54, y=13..16)
    c.line(49, 15, 53, 14, org[4])
    c.line(50, 16, 54, 15, org[3])
    c.px(51, 14, org[5])
    c.px(52, 15, red[3])  # red coin string knot
    # Two bamboo betting tally sticks near front rail (x=27..30, y=16..17)
    c.hline(26, 29, 16, cha[7])
    c.px(27, 16, red[3])
    c.hline(27, 30, 17, cha[6])
    c.px(28, 17, red[3])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w02-gam-mahj — 48x48px (3x3, Class A)
# 사각 마작·골패 탁자·의자 4개 — Square rosewood table tiled with ivory mahjong
# walls and flanked by four stools.
# ---------------------------------------------------------------------------
def make_gam_mahj() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    brk = R["brick"]
    aka = R["aka"]
    cha = R["cha"]
    mid = R["midori"]
    grn = R["green"]
    crm = R["cream"]
    whi = R["white"]
    org = R["orange"]
    red = R["red"]
    kur = R["kuro"]

    def draw_rosewood_stool(sx: int, sy: int, w: int, h_top: int, h_legs: int) -> None:
        """Draw a carved 3/4 square rosewood gambling stool with woven seat pad."""
        y_bot = sy + h_top + h_legs
        # Ground contact shadow
        c.hline(sx + 1, sx + w - 2, y_bot, kur[0])
        c.hline(sx + 2, sx + w - 3, y_bot + 1, kur[1])
        # Four legs + horizontal stretcher bar
        c.rect(sx + 1, sy + h_top, sx + 2, y_bot - 1, dwd[0])
        c.vline(sx + 1, sy + h_top, y_bot - 2, brk[2])
        c.rect(sx + w - 3, sy + h_top, sx + w - 2, y_bot - 1, dwd[0])
        c.vline(sx + w - 2, sy + h_top, y_bot - 2, dwd[2])
        # Stretcher rail between stool legs
        st_y = sy + h_top + max(2, h_legs // 2)
        c.hline(sx + 2, sx + w - 3, st_y, dwd[1])
        c.hline(sx + 2, sx + w - 3, st_y - 1, brk[2])
        # Seat frame (3/4 top + 2px front apron)
        c.rect(sx, sy, sx + w - 1, sy + h_top, dwd[0])
        c.px(sx, sy, None)
        c.px(sx + w - 1, sy, None)
        # Rosewood frame top rim
        c.rect(sx + 1, sy + 1, sx + w - 2, sy + h_top - 2, brk[3])
        c.hline(sx + 1, sx + w - 2, sy + 1, aka[5])
        # Woven rattan/cane seat inset
        if w >= 8 and h_top >= 5:
            c.rect(sx + 2, sy + 2, sx + w - 3, sy + h_top - 3, cha[5])
            for yy in range(sy + 2, sy + h_top - 2):
                for xx in range(sx + 2, sx + w - 2):
                    if (xx + yy) % 2 == 0:
                        c.px(xx, yy, cha[6])
        # Front stool apron
        c.hline(sx + 1, sx + w - 2, sy + h_top - 1, brk[1])

    # --- 1) Back Stool (behind table, x=19..28, y=2..12) ---
    draw_rosewood_stool(sx=19, sy=2, w=10, h_top=6, h_legs=4)

    # --- 2) Left & Right Stools (x=1..9, y=18..32 and x=38..46, y=18..32) ---
    draw_rosewood_stool(sx=1, sy=18, w=9, h_top=7, h_legs=7)
    draw_rosewood_stool(sx=38, sy=18, w=9, h_top=7, h_legs=7)

    # --- 3) Center Square Rosewood Mahjong Table (x=10..37, y=8..38) ---
    # Table ground shadow
    c.rect(11, 36, 36, 38, kur[0])

    # Back table legs peeking in depth (x=13..14, x=33..34, y=31..35)
    c.rect(13, 31, 14, 35, dwd[1])
    c.rect(33, 31, 34, 35, dwd[1])

    # Front left & front right carved rosewood legs (x=10..13, x=34..37, y=29..38)
    for lx, is_l in ((10, True), (34, False)):
        c.rect(lx, 29, lx + 3, 38, dwd[0])
        c.vline(lx + 1, 30, 37, aka[4] if is_l else brk[3])
        c.vline(lx + 2, 30, 37, brk[2] if is_l else dwd[2])
        c.hline(lx + 1, lx + 2, 37, org[4])  # brass leg cap

    # Front carved rosewood table apron with tile-money drawer (x=11..36, y=28..32)
    c.rect(11, 28, 36, 32, dwd[0])
    c.rect(12, 29, 35, 31, brk[1])
    c.hline(12, 35, 29, brk[2])
    # Center player drawer seam + tiny brass ring pull
    c.frame(19, 29, 28, 31, dwd[1])
    c.px(23, 30, org[5])
    c.px(24, 30, org[4])

    # Square Tabletop Raised Rosewood Rim (x=10..37, y=8..28)
    c.rect(10, 8, 37, 28, dwd[0])
    c.px(10, 8, None)
    c.px(37, 8, None)
    c.rect(11, 9, 36, 27, brk[3])
    c.hline(12, 35, 9, aka[5])     # top-left bevel highlight
    c.vline(11, 10, 26, aka[4])
    c.vline(36, 10, 26, brk[1])
    c.hline(12, 35, 27, aka[4])    # raised front lip catching light
    # Brass corner inlays on mahjong table corners
    for bx, by in ((11, 9), (35, 9), (11, 27), (35, 27)):
        c.px(bx, by, org[5])
        c.px(bx + (1 if bx < 24 else -1), by, org[4])

    # Recessed Jade-Green Felt/Baize Playing Surface (x=13..34, y=11..25)
    c.rect(13, 11, 34, 25, mid[1])
    for yy in range(12, 26):
        for xx in range(14, 35):
            col = mid[3] if (xx + yy < 46) else mid[2]
            if (xx * 5 + yy * 3) % 9 == 0:
                col = mid[4] if (xx + yy < 46) else mid[3]
            c.px(xx, yy, col)
    # Subtle recess shadow along top & left inner baize edge
    c.hline(13, 34, 11, mid[0])
    c.vline(13, 11, 25, mid[1])

    # --- Four Walls of Ivory-and-Bamboo Mahjong Tiles on the Green Baize ---
    # North wall (face-down 2-tier stack at x=18..29, y=13..14: green bamboo top, ivory front seam!)
    for tx in range(18, 30, 2):
        c.px(tx, 13, grn[4])
        c.px(tx + 1, 13, grn[3])
        c.px(tx, 14, whi[6])
        c.px(tx + 1, 14, crm[4])

    # South wall / player hand rack (x=18..29, y=23..24: standing ivory faces angled up!)
    for tx in range(18, 30, 2):
        c.px(tx, 23, whi[6])
        c.px(tx + 1, 23, crm[5])
        c.px(tx, 24, red[3] if tx in (20, 26) else grn[3])  # red dragon / bamboo glyph dot!
        c.px(tx + 1, 24, crm[4])

    # West wall (x=15..16, y=15..22: vertical column of stacked tiles)
    for ty in range(15, 23, 2):
        c.px(15, ty, grn[4])
        c.px(16, ty, whi[6])
        c.px(15, ty + 1, grn[2])
        c.px(16, ty + 1, crm[4])

    # East wall (x=31..32, y=15..22: vertical column of stacked tiles + melded chow)
    for ty in range(15, 23, 2):
        c.px(31, ty, whi[6])
        c.px(32, ty, grn[3])
        c.px(31, ty + 1, red[3] if ty == 17 else crm[5])
        c.px(32, ty + 1, grn[2])

    # Discarded ivory tiles & pair of bone dice in the center river (x=20..27, y=17..20)
    for dx0, dy0, glyph in ((20, 17, red[3]), (23, 17, grn[3]), (26, 18, R["blue"][3]), (21, 19, grn[3])):
        c.px(dx0, dy0, whi[6])
        c.px(dx0 + 1, dy0, crm[5])
        c.px(dx0, dy0 + 1, glyph)
        c.px(dx0 + 1, dy0 + 1, crm[4])
    # Tiny bone dice at (24, 20)
    c.px(24, 20, whi[6])
    c.px(25, 19, crm[6])

    # --- 4) Front Stool (drawn LAST so it overlaps front table apron in 3/4 depth! x=19..28, y=33..45) ---
    draw_rosewood_stool(sx=19, sy=33, w=10, h_top=6, h_legs=6)

    return c


# ---------------------------------------------------------------------------
# 3. mu-w02-gam-cage — 64x48px (4x3, Class A)
# 전당포 높은 목재 창살 감정 창구 — Elevated barred dark-wood pawnshop counter
# with '당(當)' plaque and brass scale.
# ---------------------------------------------------------------------------
def make_gam_cage() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    wod = R["wood"]
    brk = R["brick"]
    aka = R["aka"]
    cha = R["cha"]
    ced = R["cedar"]
    stn = R["stone"]
    kaw = R["kawara"]
    kur = R["kuro"]
    stl = R["steel"]
    org = R["orange"]
    red = R["red"]
    crm = R["cream"]
    blu = R["blue"]
    tel = R["teal"]
    ink = R["ink"]

    # Ground contact shadow across full 4-tile fortress pawn counter
    c.rect(2, 44, 61, 45, kur[0])
    c.hline(4, 59, 46, kur[1])

    # --- 1) Upper Grill Interior Backdrop (dim pawnshop interior behind bars, x=5..58, y=7..24) ---
    c.rect(5, 7, 58, 24, ink[0])
    # Subtle interior back-shelf silhouette in dim shadow
    c.hline(7, 56, 15, ink[1])
    c.rect(9, 10, 14, 14, dwd[1])   # dim ledger stack in back
    c.rect(49, 10, 53, 14, kaw[1])  # dim porcelain jar in back

    # Interior Account Desk Props visible right behind the bars (y=17..24):
    # Left: Pawnbroker blue-cloth ledger book & wooden abacus (x=11..21, y=19..23)
    c.rect(11, 20, 17, 23, blu[2])
    c.hline(12, 16, 20, blu[3])
    c.vline(13, 20, 22, crm[5])     # white title strip on ledger
    c.rect(18, 20, 22, 23, dwd[2])  # abacus frame
    c.hline(19, 21, 21, org[4])     # brass abacus beads
    c.hline(19, 21, 22, cha[6])

    # Right-Center (visible inside/beside pass-through window!): Gleaming Brass Balance Scale (황동 천칭, x=39..49, y=13..24)
    c.vline(44, 13, 24, org[4])     # central brass pillar
    c.hline(42, 46, 24, org[5])     # brass pedestal foot
    c.hline(40, 48, 15, org[5])     # horizontal balance beam
    c.px(44, 14, crm[6])            # apex pivot gleam
    # Left & right suspended scale chains and brass weighing pans
    for px_c in (40, 48):
        c.vline(px_c, 16, 19, cha[6])
        c.hline(px_c - 2, px_c + 2, 20, org[5])
        c.hline(px_c - 1, px_c + 1, 21, org[3])

    # --- 2) Upper Carved Darkwood Cornice Header Beam (x=2..61, y=2..8) ---
    c.rect(2, 2, 61, 8, dwd[0])
    c.px(2, 2, None)
    c.px(61, 2, None)
    # 3/4 top face of upper lintel beam (y=3..4)
    c.hline(3, 60, 3, wod[5])
    c.hline(3, 60, 4, wod[3])
    # Carved front cornice frieze (y=5..7) with brass studs
    c.rect(3, 5, 60, 7, dwd[2])
    c.hline(4, 59, 6, brk[2])
    for sx in range(7, 58, 8):
        if not (24 <= sx <= 39):
            c.px(sx, 6, org[5])
            c.px(sx + 1, 6, org[3])

    # --- 3) Heavy Dark-Wood & Iron Vertical Security Bars (x=3..60, y=8..24) ---
    # Thick outer corner pillars (x=3..7 and x=56..60) + inner window jamb posts (x=23..25, x=38..40)
    for px0, pw in ((3, 4), (23, 2), (39, 2), (57, 4)):
        c.rect(px0, 8, px0 + pw - 1, 24, dwd[0])
        c.vline(px0 + 1, 8, 24, wod[3])
        if pw >= 4:
            c.vline(px0 + 2, 8, 24, dwd[3])

    # Horizontal wrought-iron crossbar securing vertical bars at y=13..14
    c.rect(7, 13, 22, 14, kur[0])
    c.hline(7, 22, 13, stl[3])
    c.rect(41, 13, 56, 14, kur[0])
    c.hline(41, 56, 13, stl[3])

    # Vertical iron-reinforced darkwood grill bars (spaced every 3px)
    for bx in (9, 12, 15, 18, 21, 42, 45, 48, 51, 54):
        c.vline(bx, 8, 24, dwd[0])
        c.vline(bx + 1, 8, 24, kur[3] if bx % 2 == 0 else wod[3])
        c.px(bx + 1, 13, stl[5])  # iron rivet where bar crosses horizontal rail

    # Center Arched Pass-Through Appraisal Window (x=25..38, y=15..24)
    # Upper short bars above arch (y=14..17) + curved carved arch lintel at y=17..18
    c.rect(25, 16, 38, 17, dwd[0])
    c.hline(25, 38, 16, brk[3])
    c.px(25, 18, brk[2])
    c.px(26, 18, dwd[0])
    c.px(38, 18, brk[2])
    c.px(37, 18, dwd[0])

    # --- 4) Central Hanging '當' (Pawn) Lacquered Plaque (x=24..39, y=4..15) ---
    c.rect(24, 4, 39, 15, dwd[0])
    c.frame(25, 5, 38, 14, org[4])
    c.px(25, 5, org[5])
    c.px(38, 5, org[5])
    c.rect(26, 6, 37, 13, brk[0])  # deep crimson-black lacquer plaque ground
    # Red silk hanging tassels on left & right ears of plaque
    c.vline(23, 6, 10, red[3])
    c.px(23, 5, org[5])
    c.vline(40, 6, 10, red[2])
    c.px(40, 5, org[4])
    # Crisp legible golden pixel character '當' (x=28..35, y=6..13)
    c.vline(31, 6, 8, org[5])       # top center vertical ray
    c.px(29, 7, org[5])             # top-left ray
    c.px(34, 7, org[5])             # top-right ray
    c.hline(28, 35, 8, org[5])      # crown horizontal cover (冖)
    c.px(28, 9, org[4])
    c.px(35, 9, org[4])
    c.hline(30, 33, 9, cha[7])      # inner mouth bar (口)
    c.frame(29, 10, 34, 13, org[5]) # lower field box (田)
    c.vline(31, 10, 13, cha[7])
    c.hline(29, 34, 11, cha[7])

    # --- 5) Protruding Elevated Counter Ledge (3/4 Top Plane, x=2..61, y=24..29) ---
    c.rect(2, 24, 61, 29, dwd[0])
    # Polished thick hardwood/slab top surface (y=25..27)
    c.rect(3, 25, 60, 27, cha[4])
    c.hline(3, 60, 25, ced[5])      # crisp top-left counter highlight edge
    c.hline(3, 60, 26, cha[5])
    # Front bullnose lip of counter ledge (y=28)
    c.hline(3, 60, 28, brk[2])

    # Appraisal velvet pad, jade bangle & stamped paper pawn ticket in the pass-through zone!
    c.rect(26, 25, 37, 27, red[2])  # crimson appraisal cloth mat
    c.hline(26, 37, 25, red[3])
    c.px(29, 26, tel[5])            # celadon jade ring/bangle being appraised
    c.px(30, 26, tel[4])
    c.rect(33, 25, 35, 26, crm[6])  # white pawn ticket
    c.px(34, 26, red[3])            # red cinnabar thumb seal

    # --- 6) Tall Fortified Chest-High Front Counter Wall & Stone Plinth (x=3..60, y=29..44) ---
    c.rect(3, 29, 60, 41, dwd[0])
    # Darkwood stile-and-rail framing with 4 recessed carved panels
    c.rect(4, 30, 59, 40, wod[2])
    c.hline(4, 59, 30, dwd[1])      # cast shadow directly under overhanging counter ledge!
    for px0 in (6, 19, 33, 46):
        c.rect(px0, 32, px0 + 10, 39, dwd[1])
        c.rect(px0 + 1, 33, px0 + 9, 38, brk[1])
        c.hline(px0 + 1, px0 + 9, 33, brk[2])
        c.vline(px0 + 1, 33, 38, brk[2])
        # Brass diamond boss in center of each wainscot panel
        c.px(px0 + 5, 35, org[5])
        c.px(px0 + 5, 36, org[3])

    # Wrought-iron corner straps reinforcing counter front
    for ix in (4, 5, 58, 59):
        c.vline(ix, 31, 40, kur[2])
        c.px(ix, 32, stl[4])
        c.px(ix, 39, stl[4])

    # Chiseled Bluestone Base Plinth (x=2..61, y=41..44)
    c.rect(2, 41, 61, 44, kaw[0])
    c.hline(3, 60, 42, kaw[4])
    c.hline(3, 60, 43, kaw[2])
    for jx in (16, 31, 46):
        c.vline(jx, 42, 43, kaw[1])  # masonry block joints

    return c


# ---------------------------------------------------------------------------
# 4. mu-w02-gam-rack — 48x48px (3x3, Class A)
# 전당 잡힌 칼·비단·도자기 창고 선반 — Crowded pawnshop backroom rack holding
# tagged swords, rolls of silk, and antiques.
# ---------------------------------------------------------------------------
def make_gam_rack() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    brk = R["brick"]
    cha = R["cha"]
    ced = R["cedar"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    whi = R["white"]
    crm = R["cream"]
    org = R["orange"]
    red = R["red"]
    blu = R["blue"]
    tel = R["teal"]
    grn = R["green"]
    ink = R["ink"]

    # Ground contact shadow beneath heavy storage rack
    c.rect(3, 44, 44, 45, kur[0])
    c.hline(5, 42, 46, kur[1])

    # --- Main 3/4 Dark-Timber Shelving Frame (x=3..44, y=6..45) ---
    # Dark interior back-panel recess shadow (x=5..42, y=8..41)
    c.rect(5, 8, 42, 41, ink[0])
    # Back slats / dim rear uprights visible inside bays
    c.vline(8, 9, 40, dwd[1])
    c.vline(23, 9, 40, dwd[1])
    c.vline(39, 9, 40, dwd[1])

    def draw_shelf_plank(y_top: int) -> None:
        """Draw a 3/4 horizontal timber shelf plank (2px top plane + 2px front lip)."""
        c.rect(4, y_top, 43, y_top + 3, dwd[0])
        c.hline(5, 42, y_top + 1, flw[4])  # 3/4 top shelf surface
        c.hline(5, 42, y_top + 2, cha[3])  # front shelf edge

    def draw_pawn_tag(tx: int, ty: int) -> None:
        """Draw a dangling white paper pawnshop tag (전당표) with a red ink seal."""
        c.px(tx, ty - 1, red[2])           # red string tie
        c.rect(tx, ty, tx + 1, ty + 2, crm[6])
        c.px(tx + 1, ty + 2, crm[4])
        c.px(tx, ty + 1, red[3])           # tiny cinnabar stamp mark

    # Four horizontal shelf decks: top crown (y=11), mid-upper (y=22), mid-lower (y=32), bottom deck (y=40)
    draw_shelf_plank(11)
    draw_shelf_plank(22)
    draw_shelf_plank(32)
    draw_shelf_plank(40)

    # --- TIER 1 (Top Crown Deck, y=2..12): Pawned Antiques, Porcelain & Bronze Censer ---
    # 1) Left: Blue-and-white Ming/Jianghu porcelain vase (청화백자 병, x=8..14, y=2..11)
    c.rect(9, 6, 13, 11, blu[1])
    c.rect(10, 3, 12, 6, blu[1])
    c.hline(9, 13, 2, whi[6])       # flared porcelain lip
    c.rect(10, 6, 12, 10, whi[5])
    c.px(10, 7, whi[6])             # glazed specular highlight
    c.px(11, 8, blu[3])             # cobalt floral motif
    c.px(10, 9, blu[4])
    c.px(12, 7, blu[3])
    c.vline(11, 3, 5, whi[5])
    draw_pawn_tag(13, 11)

    # 2) Center: Antique 3-legged bronze incense censer / ding (청동 향로, x=19..26, y=4..11)
    c.rect(20, 6, 25, 10, dwd[0])
    c.rect(21, 6, 24, 9, org[4])
    c.hline(21, 24, 5, org[5])      # domed pierced lid
    c.px(22, 4, cha[7])             # finial knob
    c.px(19, 6, org[4])             # left loop ear
    c.px(26, 6, org[3])             # right loop ear
    c.px(21, 10, org[3])            # tripod legs
    c.px(24, 10, org[3])

    # 3) Right: Celadon jade wine ewer + lacquer gift box (청자 주전자·칠기함, x=30..40, y=3..11)
    c.rect(30, 5, 34, 11, tel[1])
    c.rect(31, 6, 33, 10, tel[4])
    c.px(31, 7, tel[5])
    c.px(32, 4, tel[5])             # spout/lid
    c.px(29, 7, tel[3])             # spout tip
    c.px(35, 7, tel[2])             # handle
    # Small red lacquer seal box beside ewer (x=36..40, y=8..11)
    c.rect(36, 8, 40, 11, dwd[0])
    c.rect(37, 8, 39, 10, brk[3])
    c.hline(37, 39, 8, aka_col := R["aka"][5])
    draw_pawn_tag(38, 11)

    # --- TIER 2 (Upper-Mid Bay, y=14..22): Stacked Bolts & Rolls of Dyed Brocade Silk ---
    # Rolled silk bolts angled slightly forward showing 3/4 spiral cloth end-faces!
    silk_bolts = [
        # (x0, x1, y0, body_ramp, spiral_hi)
        (7, 14, 18, red, crm[6]),     # bottom-left crimson brocade roll
        (15, 22, 18, blu, crm[5]),    # bottom-mid indigo silk roll
        (10, 18, 15, org, crm[6]),    # stacked golden-amber silk roll on top!
        (24, 32, 18, grn, crm[5]),    # bottom-right emerald jade silk roll
        (33, 40, 18, R["pink"], crm[6]),  # plum-rose silk bolt
        (27, 36, 15, tel, crm[6]),    # stacked teal-cyan silk bolt on top!
    ]
    for x0, x1, y0, sramp, sp_col in silk_bolts:
        c.rect(x0, y0, x1, y0 + 3, dwd[0])
        c.hline(x0 + 1, x1 - 2, y0 + 1, sramp[4])  # lit top cylinder of cloth bolt
        c.hline(x0 + 1, x1 - 2, y0 + 2, sramp[2])  # shaded lower half
        # Circular spiral cloth end on right face of bolt
        c.rect(x1 - 2, y0 + 1, x1 - 1, y0 + 2, sp_col)
        c.px(x1 - 2, y0 + 2, sramp[3])
        # Gold/white paper belly-band wrapper around middle of bolt
        mid_x = (x0 + x1) // 2
        c.vline(mid_x, y0 + 1, y0 + 2, crm[5])

    draw_pawn_tag(12, 22)
    draw_pawn_tag(30, 22)

    # --- TIER 3 (Lower-Mid Bay, y=25..32): Pawned Wuxia Swords & Dadao ---
    # Upper bracket sword: Jade-scabbarded noble Jian lying horizontally (x=8..38, y=26..28)
    c.hline(9, 37, 27, dwd[0])
    c.hline(14, 36, 26, tel[3])     # celadon scabbard body
    for fx in (15, 25, 35):
        c.px(fx, 26, org[5])        # brass scabbard mounts
    c.hline(12, 13, 26, org[5])     # brass lotus guard
    c.hline(8, 11, 26, cha[5])      # cord-wrapped hilt
    c.px(7, 27, red[3])             # dangling red sword tassel
    c.px(7, 28, red[4])

    # Lower resting blade: Heavy pawned Wuxia Dadao broadsword + bare steel gleam (x=9..39, y=29..32)
    c.rect(16, 29, 37, 31, stl[1])
    c.hline(17, 36, 29, cwh[5])     # razor cutting-edge gleam!
    c.hline(17, 35, 30, stl[4])
    c.px(38, 29, cwh[5])            # swept dadao point
    c.vline(15, 28, 31, org[5])     # heavy brass S-guard
    c.hline(10, 14, 30, brk[3])     # wrapped grip
    c.rect(8, 29, 9, 31, org[4])    # brass ring pommel

    draw_pawn_tag(21, 31)
    draw_pawn_tag(33, 31)

    # --- TIER 4 (Bottom Bay, y=35..40): Lacquered Pawn Lockboxes & Scroll Bundle ---
    # Left: Brass-strapped dark crimson jewelry chest (x=7..18, y=35..40)
    c.rect(7, 35, 18, 40, dwd[0])
    c.rect(8, 36, 17, 39, brk[2])
    c.hline(8, 17, 36, aka_col)
    c.px(12, 37, org[5])            # brass front clasp
    c.px(13, 37, org[4])
    draw_pawn_tag(16, 39)

    # Center: Tied bundle of calligraphy/martial-arts scrolls (x=20..30, y=36..40)
    for sy_off, sx_off in ((38, 0), (38, 4), (36, 2)):
        c.rect(20 + sx_off, sy_off, 25 + sx_off, sy_off + 1, crm[5])
        c.px(22 + sx_off, sy_off, red[3])  # red ribbon tie
        c.px(25 + sx_off, sy_off, org[4])  # wooden scroll roller knob

    # Right: Heavy iron-bound strongbox / silverware coffer (x=32..40, y=35..40)
    c.rect(32, 35, 40, 40, kur[0])
    c.rect(33, 36, 39, 39, kur[3])
    c.hline(33, 39, 36, stl[4])
    c.px(36, 38, org[5])            # brass padlock

    # --- Foreground Left & Right Upright Corner Posts (x=3..6 and x=41..44, y=6..45) ---
    for ux, is_l in ((3, True), (41, False)):
        c.rect(ux, 6, ux + 3, 45, dwd[0])
        # 3/4 post top cap (y=6..7)
        c.hline(ux + 1, ux + 2, 7, ced[5] if is_l else ced[4])
        # Vertical post face
        c.vline(ux + 1, 8, 44, flw[3] if is_l else cha[3])
        c.vline(ux + 2, 8, 44, wod[2] if is_l else dwd[2])
        # Iron peg joints at shelf levels
        for jy in (12, 23, 33, 41):
            c.px(ux + 1, jy, org[4])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w02-gam-chip — 48x32px (3x2, Class A)
# 죽패·동전·은자 산더미 환전 탁자 — Gambling house cashier desk stacked with
# bamboo tally chips and strung copper coins.
# ---------------------------------------------------------------------------
def make_gam_chip() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    brk = R["brick"]
    cha = R["cha"]
    ced = R["cedar"]
    mid = R["midori"]
    org = R["orange"]
    red = R["red"]
    kur = R["kuro"]
    stl = R["steel"]

    # Ground contact shadow beneath 3-tile cashier desk
    c.rect(3, 28, 44, 29, kur[0])
    c.hline(5, 42, 30, kur[1])

    # --- Desk Legs & Twin Lockable Cash Drawers (y=19..29) ---
    for lx, is_l in ((4, True), (40, False)):
        c.rect(lx, 19, lx + 3, 29, dwd[0])
        c.vline(lx + 1, 20, 28, cha[4] if is_l else cha[3])
        c.vline(lx + 2, 20, 28, wod[2])
        c.hline(lx + 1, lx + 2, 28, org[4])

    # Lower side/front stretcher rail at y=26..27
    c.rect(7, 26, 40, 27, dwd[0])
    c.hline(8, 39, 26, wod[2])

    # Twin Front Lockable Cash Drawers (x=7..40, y=19..25)
    c.rect(7, 19, 40, 25, dwd[0])
    for dx0, dx1 in ((8, 22), (25, 39)):
        c.rect(dx0, 20, dx1, 24, brk[1])
        c.hline(dx0, dx1, 20, brk[2])
        c.vline(dx0, 20, 24, brk[2])
        # Brass escutcheon plate + ring handle
        mx = (dx0 + dx1) // 2
        c.rect(mx - 1, 21, mx + 1, 23, org[4])
        c.px(mx, 21, org[5])
        c.px(mx, 22, dwd[0])
    # Center vertical stile between drawers
    c.vline(23, 20, 24, wod[3])
    c.vline(24, 20, 24, dwd[2])

    # --- 3/4 Cashier Desk Top & Three-Sided Raised Coin-Guard Gallery Rim (x=2..45, y=4..19) ---
    c.rect(2, 6, 45, 19, dwd[0])
    c.px(2, 6, None)
    c.px(45, 6, None)
    # Warm polished hardwood tabletop surface (x=4..43, y=7..17)
    c.rect(4, 7, 43, 17, flw[3])
    for y in range(8, 17):
        for x in range(5, 43):
            if (x + y * 3) % 7 == 0:
                c.px(x, y, flw[4])
            elif (x * 2 + y) % 11 == 0:
                c.px(x, y, cha[3])
    # Front beveled desk lip (y=18)
    c.hline(3, 44, 18, cha[5])
    # Iron corner plates on desk front corners
    c.rect(3, 17, 5, 18, kur[3])
    c.px(3, 17, stl[5])
    c.rect(42, 17, 44, 18, kur[3])

    # Three-sided raised wooden coin-guard gallery rail along back & sides (y=4..8)
    c.rect(3, 4, 44, 7, dwd[0])
    c.hline(4, 43, 5, ced[5])       # top edge highlight of back guard
    c.hline(4, 43, 6, cha[3])
    c.rect(3, 5, 5, 16, dwd[0])     # left side coin guard
    c.vline(4, 5, 15, ced[4])
    c.rect(42, 5, 44, 16, dwd[0])   # right side coin guard
    c.vline(43, 5, 15, cha[3])

    # Dark cloth counting mat in desk center (x=17..30, y=8..16)
    c.rect(17, 8, 30, 16, kur[1])
    c.frame(17, 8, 30, 16, kur[2])

    # --- LEFT ZONE (x=6..16): Wooden Caddy & Stacked Bamboo Tally Chips (죽패/籌碼) ---
    # Wooden chip rack caddy (x=6..14, y=6..13) holding vertical painted bamboo tallies
    c.rect(6, 8, 14, 13, dwd[0])
    c.rect(7, 9, 13, 12, brk[2])
    # Standing bamboo tally sticks sticking out of caddy (x=7..13, y=3..10)
    for tx, is_jade in ((7, True), (9, False), (11, True), (13, False)):
        c.vline(tx, 3, 10, mid[5] if is_jade else cha[7])
        c.px(tx, 3, mid[6] if is_jade else R["cream"][6])
        c.px(tx, 5, red[3])         # vermilion denomination band on bamboo chip!
        c.px(tx, 7, dwd[0] if not is_jade else red[2])
        c.vline(tx + 1, 4, 10, dwd[0])
    # Flat horizontal bundles of bamboo tally chips on front-left tabletop (x=7..15, y=14..17)
    c.rect(7, 14, 15, 16, dwd[0])
    c.hline(8, 14, 14, cha[7])
    c.hline(8, 14, 15, mid[5])
    c.vline(11, 14, 15, red[3])     # red cord tying chip bundle

    # --- CENTER ZONE (x=18..30): Cashier Abacus & Pyramid of Silver Sycee Ingots (은자) ---
    # Brass-beaded wooden abacus at back-center (x=18..25, y=8..11)
    c.rect(18, 8, 25, 11, dwd[0])
    for ax in range(19, 25):
        c.px(ax, 9, org[5] if ax % 2 == 0 else cha[6])
        c.px(ax, 10, cha[6] if ax % 2 == 0 else org[4])
    # Gleaming pyramid of 4 boat-shaped silver sycee ingots (x=18..29, y=11..16)
    draw_sycee(c, 18, 13)
    draw_sycee(c, 24, 13)
    draw_sycee(c, 21, 11)           # top stacked silver ingot!
    draw_sycee(c, 26, 9)            # side silver ingot

    # --- RIGHT ZONE (x=31..41): Mountain of Strung Copper Cash Coins (엽전 꾸러미) ---
    # Coiled heaps of copper coins threaded on crimson string
    coin_centers = [
        (33, 10), (37, 9), (39, 11),
        (32, 13), (36, 12), (40, 13),
        (33, 15), (37, 15), (39, 16),
    ]
    for cx_p, cy_p in coin_centers:
        c.rect(cx_p - 1, cy_p - 1, cx_p + 1, cy_p + 1, dwd[0])
        c.hline(cx_p - 1, cx_p + 1, cy_p - 1, org[5])
        c.hline(cx_p - 1, cx_p + 1, cy_p, org[3])
        c.px(cx_p, cy_p, dwd[1])    # square center hole of copper coin!
    # Crimson coin-string cords threading through the heap & draping over the front edge!
    c.line(33, 10, 39, 15, red[3])
    c.px(35, 11, red[4])
    # Dangling copper coin string hanging over front desk edge at x=36..37, y=17..22!
    c.vline(36, 17, 22, red[3])
    for cy_d in (18, 20, 21):
        c.px(35, cy_d, org[5])
        c.px(37, cy_d, org[3])
    c.px(36, 23, red[2])            # tassel knot tip

    return c


# ---------------------------------------------------------------------------
# 6. mu-w02-gam-ring — 64x48px (4x3, Class A)
# 대나무 울타리 원형 투계·내기의 장 — Circular woven-bamboo gambling pit
# scattered with packed earth and betting slips.
# ---------------------------------------------------------------------------
def make_gam_ring() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    soi = R["soil"]
    ear = R["earth"]
    cha = R["cha"]
    mid = R["midori"]
    crm = R["cream"]
    kin = R["kinari"]
    whi = R["white"]
    brk = R["brick"]
    org = R["orange"]
    red = R["red"]
    kur = R["kuro"]

    cx, cy = 31.5, 23.0
    rx, ry = 27.5, 14.5
    wall_h = 8  # vertical height of woven bamboo pit wall

    # --- 1) Outer Ground Contact Shadow around the Bamboo Fence Footprint ---
    c.ellipse(cx, cy + wall_h + 1.2, rx + 2.2, ry + 1.8, kur[0])
    c.ellipse(cx, cy + wall_h + 0.5, rx + 1.4, ry + 1.2, soi[0])

    # --- 2) Back Half of Woven-Bamboo Fence Wall (angles -pi .. 0, y <= cy) ---
    # Draw interior face of the rear curved wattle wall from top rim down to pit floor
    for x in range(3, 61):
        dx_n = (x - cx) / rx
        if abs(dx_n) <= 1.0:
            y_rim = int(round(cy - ry * math.sqrt(max(0.0, 1.0 - dx_n * dx_n))))
            y_floor = y_rim + wall_h
            c.px(x, y_rim - 1, dwd[0])  # top outer darkwood outline
            # Top horizontal bamboo rail along rear rim
            c.px(x, y_rim, cha[7] if x < 34 else cha[6])
            c.px(x, y_rim + 1, mid[5] if (x // 4) % 2 == 0 else cha[5])
            # 3 interwoven split-bamboo wattle courses on interior rear wall
            for wy in range(y_rim + 2, y_floor + 1):
                course = (wy - y_rim) % 3
                weave_hi = ((x // 3) + course) % 2 == 0
                if course == 0:
                    c.px(x, wy, dwd[1])  # horizontal weave shadow seam
                else:
                    if x < 28:
                        c.px(x, wy, cha[5] if weave_hi else mid[3])
                    else:
                        c.px(x, wy, cha[6] if weave_hi else cha[4])

    # Rear upright bamboo stake posts driven along the back arc + red cloth stake pennants
    back_stakes = [-2.75, -2.25, -1.75, -1.25, -0.75, -0.35]
    for ang in back_stakes:
        sx = int(round(cx + rx * math.cos(ang)))
        sy = int(round(cy + ry * math.sin(ang)))
        c.rect(sx - 1, sy - 3, sx + 1, sy + wall_h, dwd[0])
        c.vline(sx, sy - 2, sy + wall_h - 1, mid[5] if sx < 32 else cha[6])
        c.px(sx, sy - 2, cha[7])    # cut bamboo node top
        c.px(sx, sy + 1, dwd[1])    # hemp rope lashing knot
        c.px(sx, sy + 5, dwd[1])
        # Red cloth betting-corner pennants tied to cardinal stakes
        if ang in (-2.25, -0.75):
            c.px(sx + 2, sy - 2, red[3])
            c.px(sx + 3, sy - 1, red[4])
            c.px(sx + 2, sy - 1, red[2])

    # --- 3) Sunken Packed-Earth Pit Floor (centered at cy + wall_h - 1) ---
    pit_cy = cy + wall_h - 1.5
    pit_rx, pit_ry = rx - 1.5, ry - 1.5
    for y in range(int(pit_cy - pit_ry - 1), int(pit_cy + pit_ry + 2)):
        for x in range(int(cx - pit_rx - 1), int(cx + pit_rx + 2)):
            dx = (x - cx) / pit_rx
            dy = (y - pit_cy) / pit_ry
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                # Shadow cast by rear/left fence onto dirt rim
                if r2 > 0.84 and (dy < 0 or dx < -0.5):
                    col = soi[1]
                # Chalked white-lime combat circle inside the pit (0.46 <= r2 <= 0.55)
                elif 0.45 <= r2 <= 0.54 and (x + y) % 3 != 0:
                    col = crm[4] if dy < 0 else kin[2]
                else:
                    # Tamped ochre earth with subtle scuffed arena texture
                    hval = (x * 7 + y * 13) % 17
                    if r2 < 0.25:
                        col = ear[3] if hval > 5 else ear[2]
                    elif hval == 0:
                        col = soi[2]
                    elif hval in (1, 2):
                        col = ear[4]
                    else:
                        col = soi[4] if (dx + dy < 0.1) else soi[3]
                c.px(x, y, col)

    # Center lime starting cross-mark & scuffed claw scratches on the dirt floor
    c.hline(30, 33, int(pit_cy), crm[4])
    c.vline(31, int(pit_cy) - 1, int(pit_cy) + 1, crm[4])
    c.line(24, int(pit_cy) - 2, 27, int(pit_cy) - 1, soi[1])
    c.line(35, int(pit_cy) + 2, 38, int(pit_cy) + 1, soi[1])

    # Storytelling Arena Props (NO live animals/people):
    # Two stray combat feathers (one white plume, one glossy rust-red tail feather)
    c.line(26, int(pit_cy) - 3, 28, int(pit_cy) - 4, whi[6])
    c.px(25, int(pit_cy) - 3, crm[4])
    c.line(35, int(pit_cy) - 1, 37, int(pit_cy), brk[4])
    c.px(36, int(pit_cy) - 1, red[3])

    # Scattered white paper betting slips (내깃돈 전표) with red cinnabar marks + dropped copper coins
    slips = [(17, int(pit_cy) - 2), (22, int(pit_cy) + 4), (41, int(pit_cy) - 3), (44, int(pit_cy) + 2)]
    for sx_p, sy_p in slips:
        c.rect(sx_p, sy_p, sx_p + 2, sy_p + 1, crm[6])
        c.px(sx_p + 1, sy_p, red[3])
    # Dropped gleaming copper coins on dirt
    c.px(29, int(pit_cy) + 4, org[5])
    c.px(30, int(pit_cy) + 4, org[3])
    c.px(39, int(pit_cy) + 3, org[5])

    # --- 4) Front Half of Woven-Bamboo Fence Wall (angles 0 .. pi, overlapping pit floor in 3/4!) ---
    for x in range(3, 61):
        dx_n = (x - cx) / rx
        if abs(dx_n) <= 1.0:
            y_rim = int(round(cy + ry * math.sqrt(max(0.0, 1.0 - dx_n * dx_n))))
            y_base = y_rim + wall_h
            # Upper outline of front bamboo rail (separating rail clearly from dirt pit behind)
            c.px(x, y_rim - 1, dwd[0])
            # 3/4 Top surface of thick front bamboo handrail (2px bright bamboo!)
            c.px(x, y_rim, cha[7] if x < 36 else cha[6])
            c.px(x, y_rim + 1, mid[5] if (x // 5) % 2 == 0 else cha[5])
            # Exterior front vertical woven-bamboo wattle wall
            for wy in range(y_rim + 2, y_base):
                course = (wy - y_rim) % 3
                weave_hi = ((x // 3) + course) % 2 == 0
                if course == 0:
                    c.px(x, wy, dwd[0] if wy == y_base - 1 else dwd[1])
                else:
                    if x < 34:
                        c.px(x, wy, cha[5] if weave_hi else mid[3])
                    else:
                        c.px(x, wy, cha[4] if weave_hi else mid[2])
            # Grounded bottom darkwood outline
            c.px(x, y_base, dwd[0])

    # Left/right rim sidewalls connecting back arc to front arc cleanly at x=3..5 and x=58..60
    for sx_edge, is_l in ((4, True), (59, False)):
        c.rect(sx_edge - 1, int(cy) - 3, sx_edge + 1, int(cy) + wall_h + 1, dwd[0])
        c.vline(sx_edge, int(cy) - 2, int(cy) + wall_h, cha[6] if is_l else cha[4])
        c.px(sx_edge, int(cy) - 2, cha[7])

    # Foreground upright bamboo stake posts along front arc + hemp bindings & tucked betting slip
    front_stakes = [0.32, 0.78, 1.28, 1.86, 2.36, 2.82]
    for ang in front_stakes:
        sx = int(round(cx + rx * math.cos(ang)))
        sy = int(round(cy + ry * math.sin(ang)))
        c.rect(sx - 1, sy - 3, sx + 1, sy + wall_h, dwd[0])
        c.vline(sx, sy - 2, sy + wall_h - 1, cha[6] if sx < 34 else mid[4])
        c.px(sx, sy - 2, crm[5])    # bright cut bamboo top ring
        c.px(sx, sy + 1, red[2] if ang in (1.28, 1.86) else dwd[1])  # red cord lashing on front gate posts!
        c.px(sx, sy + 5, dwd[1])

    # Paper betting tally slip tucked into exterior front bamboo weave
    c.rect(25, 39, 26, 41, crm[6])
    c.px(25, 40, red[3])

    return c


# ---------------------------------------------------------------------------
# 7. mu-w02-gam-lamp — 32x48px (2x3, Class A)
# 도박장 천장·기둥 붉은 8각 초롱 — Ornate red-and-gold wooden pillar lantern
# illuminating dim gambling rooms.
# ---------------------------------------------------------------------------
def make_gam_lamp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    brk = R["brick"]
    aka = R["aka"]
    cha = R["cha"]
    kaw = R["kawara"]
    kur = R["kuro"]
    org = R["orange"]
    red = R["red"]
    mpl = R["maple"]
    crm = R["cream"]

    # Ground contact shadow beneath octagonal stone-and-wood pillar base
    c.ellipse(15.5, 44.5, 10.5, 2.5, kur[0])
    c.hline(7, 24, 46, kur[1])

    # --- 1) Carved Bluestone & Rosewood Octagonal Floor Pedestal (x=7..24, y=38..45) ---
    c.rect(7, 41, 24, 45, kaw[0])
    c.px(7, 41, None)
    c.px(24, 41, None)
    # 3/4 stone plinth top & chiseled front facets
    c.hline(8, 23, 41, kaw[5])
    c.rect(8, 42, 23, 44, kaw[3])
    c.vline(8, 42, 44, kaw[4])
    c.vline(23, 42, 44, kaw[1])
    # Carved rosewood lotus collar sitting on stone plinth (x=10..21, y=38..41)
    c.rect(10, 38, 21, 41, dwd[0])
    c.hline(11, 20, 39, aka[5])
    c.hline(11, 20, 40, brk[2])

    # --- 2) Lacquered Vermilion Pillar Shaft (x=13..18, y=26..38) ---
    c.rect(13, 26, 18, 38, dwd[0])
    for py in range(27, 38):
        c.px(14, py, aka[5])        # left lit lacquer edge
        c.px(15, py, brk[3])
        c.px(16, py, brk[2])
        c.px(17, py, dwd[2])        # right shadow
    # Golden brass collar rings on pillar shaft
    c.hline(14, 17, 33, org[5])
    c.hline(14, 17, 34, org[3])

    # Swaying central crimson silk tassel hanging in front of upper pillar (x=14..17, y=26..32)
    c.px(15, 26, org[5])
    c.px(16, 26, org[4])
    c.rect(14, 27, 17, 31, red[0])
    c.vline(15, 27, 31, red[4])
    c.vline(16, 27, 31, red[3])
    c.px(14, 32, red[3])
    c.px(17, 32, red[2])

    # --- 3) Lower Octagonal Carved Gallery Tray & Gold Bead Fringe (x=6..25, y=23..26) ---
    c.rect(6, 23, 25, 26, dwd[0])
    c.px(6, 23, None)
    c.px(25, 23, None)
    c.hline(7, 24, 24, org[5])      # gilded lower lantern rim
    c.hline(7, 24, 25, brk[2])
    # Tiny golden corner tassels hanging from octagonal corners (x=6, 11, 20, 25)
    for tx in (6, 11, 20, 25):
        c.px(tx, 26, org[5])
        c.px(tx, 27, red[3])
        c.px(tx, 28, red[2])

    # --- 4) Main Glowing Crimson Octagonal Silk Lantern Body (3 visible facets, x=5..26, y=10..23) ---
    # Three 3/4 facets: Left angled facet (x=6..10), Wide center facet (x=11..20), Right angled facet (x=21..25)
    c.rect(5, 10, 26, 23, dwd[0])

    # Fill warm radial candlelit crimson-scarlet silk glow across all 3 facets
    for y in range(11, 23):
        for x in range(6, 26):
            # Radial distance from internal candle flame at (15.5, 16.5)
            dist = math.hypot((x - 15.5) / 5.2, (y - 16.5) / 4.8)
            if dist < 0.38:
                col = crm[6] if dist < 0.2 else org[5]   # white-gold candle core
            elif dist < 0.68:
                col = org[4]
            elif dist < 0.98:
                col = red[4]
            elif dist < 1.32:
                col = red[3]
            elif dist < 1.65:
                col = red[2]
            else:
                col = mpl[2]
            c.px(x, y, col)

    # Vertical darkwood octagonal structural ribs dividing the 3 facets (x=5, 10, 21, 26)
    for rx_p in (5, 10, 21, 26):
        c.vline(rx_p, 10, 23, dwd[0])
    c.vline(11, 11, 22, brk[2])     # subtle inner bevel on center frame
    c.vline(20, 11, 22, brk[1])

    # Delicate gold-and-crimson Chinese fretwork corner brackets inside front silk panel
    for cx_f, cy_f in ((12, 11), (19, 11), (12, 22), (19, 22)):
        c.px(cx_f, cy_f, org[4])
    # Subtle auspicious diamond lattice / coin emblem silhouette in center of glowing silk
    c.px(15, 13, red[2])
    c.px(16, 13, red[2])
    c.px(13, 16, red[2])
    c.px(18, 16, red[2])
    c.px(15, 20, red[2])
    c.px(16, 20, red[2])

    # Side angled facets upper/lower fret bars
    c.hline(6, 9, 12, brk[1])
    c.hline(6, 9, 21, brk[1])
    c.hline(22, 25, 12, dwd[2])
    c.hline(22, 25, 21, dwd[2])

    # --- 5) Swept 8-Ribbed Pagoda Canopy Roof & Brass Finial (x=3..28, y=2..10) ---
    # Top brass suspension ring & lotus finial (x=14..17, y=2..4)
    c.rect(14, 2, 17, 4, dwd[0])
    c.px(15, 2, org[5])
    c.px(16, 2, org[4])
    c.hline(14, 17, 4, org[5])

    # Stepped darkwood & crimson-gold pitched octagonal roof (y=5..10)
    roof_spans = [
        (11, 20, 5, dwd[3], org[5]),
        (9, 22, 6, wod[3], org[4]),
        (7, 24, 7, wod[2], org[4]),
        (5, 26, 8, dwd[2], org[5]),
        (3, 28, 9, dwd[0], org[5]),
    ]
    for x0, x1, ry_p, fill_c, rib_c in roof_spans:
        c.hline(x0, x1, ry_p, dwd[0])
        if x1 - x0 >= 4:
            c.hline(x0 + 1, x1 - 1, ry_p, fill_c)
        # Upturned gold-tipped eave horns & octagonal ridge ribs
        c.px(x0, ry_p, rib_c if ry_p >= 8 else dwd[0])
        c.px(x1, ry_p, org[4] if ry_p >= 8 else dwd[0])
    # Upturned flying eave tips at y=8 (x=3, x=28) + red eave bells at y=10
    c.px(3, 8, org[5])
    c.px(28, 8, org[4])
    c.hline(4, 27, 10, dwd[0])
    c.hline(6, 25, 9, org[4])       # golden eave trim band
    c.px(4, 10, red[3])
    c.px(27, 10, red[2])

    return c


# ---------------------------------------------------------------------------
# 8. mu-w02-gam-safe — 32x32px (2x2, Class A)
# 쇠테 두른 대형 이중 자물쇠 금고궤 — Heavy iron-strapped hardwood vault chest
# secured with twin brass padlocks.
# ---------------------------------------------------------------------------
def make_gam_safe() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    brk = R["brick"]
    cha = R["cha"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    org = R["orange"]

    # Ground contact shadow beneath heavy bullion vault chest
    c.rect(2, 28, 29, 29, kur[0])
    c.hline(4, 27, 30, kur[1])

    # --- Iron-Shod Corner Block Feet (x=3..7 and x=24..28, y=26..29) ---
    for fx in (3, 24):
        c.rect(fx, 26, fx + 4, 29, kur[0])
        c.rect(fx + 1, 27, fx + 3, 28, kur[2])
        c.px(fx + 1, 27, stl[4])

    # --- Side Wrought-Iron Haul Rings (x=1..3 and x=28..30, y=18..22) ---
    c.rect(1, 18, 2, 22, kur[0])
    c.vline(1, 19, 21, stl[4])
    c.rect(29, 18, 30, 22, kur[0])
    c.vline(30, 19, 21, kur[3])

    # --- Main Chest Body: 3/4 Top Lid (y=5..15) + Front Vertical Face (y=16..27) ---
    c.rect(3, 5, 28, 27, kur[0])
    c.px(3, 5, None)
    c.px(28, 5, None)

    # 1) 3/4 Top Lid Hardwood Panels (x=4..27, y=6..14)
    for y in range(6, 15):
        for x in range(4, 28):
            col = brk[2] if (x + y < 26) else dwd[3]
            if y == 6:
                col = cha[4]        # back-top bevel highlight
            elif y == 10:
                col = dwd[1]        # plank join seam across lid top
            elif y == 11:
                col = brk[3]
            c.px(x, y, col)

    # Heavy overhanging iron-rimmed lid lip at y=14..15
    c.hline(3, 28, 14, stl[4])
    c.hline(3, 28, 15, kur[0])      # deep lid closure seam

    # 2) Front Vertical Hardwood Face (x=4..27, y=16..26)
    for y in range(16, 27):
        for x in range(4, 28):
            if y == 16:
                col = dwd[0]        # shadow directly beneath overhanging lid
            elif y == 21:
                col = dwd[1]        # horizontal plank seam
            else:
                col = dwd[3] if x < 18 else dwd[2]
            c.px(x, y, col)

    # --- Heavy Riveted Wrought-Iron Perimeter Frame & 3 Vertical Straps ---
    # Iron corner plates & perimeter angle-iron edging (x=4..5 and x=26..27)
    for ix, is_l in ((4, True), (26, False)):
        c.rect(ix, 6, ix + 1, 26, kur[2] if not is_l else kur[3])
        c.vline(ix, 6, 14, stl[4] if is_l else stl[3])
        c.vline(ix, 16, 26, stl[3] if is_l else kur[2])

    # Top & bottom horizontal iron frame bands on front face
    c.hline(4, 27, 6, stl[4])
    c.hline(4, 27, 26, kur[2])

    # Three wide riveted iron vault straps wrapping across top lid AND down front face!
    # Placed at x=9..11 (left lock strap), x=15..16 (center spine strap), x=20..22 (right lock strap)
    for sx0, sx1 in ((9, 11), (15, 16), (20, 22)):
        # Across 3/4 top lid (y=6..14)
        c.rect(sx0, 6, sx1, 14, kur[3])
        c.vline(sx0, 6, 14, stl[4])
        c.px(sx0, 7, cwh[4])        # top-left steel rivet gleam
        c.px(sx0, 12, stl[5])
        # Down vertical front face (y=16..26)
        c.rect(sx0, 16, sx1, 26, kur[2])
        c.vline(sx0, 16, 26, stl[3])
        c.px(sx0, 24, stl[5])       # lower front steel rivet

    # Corner steel rivets
    for rx_p, ry_p in ((4, 7), (27, 7), (4, 13), (27, 13), (4, 18), (27, 18), (4, 25), (27, 25)):
        c.px(rx_p, ry_p, cwh[4] if rx_p < 16 else stl[4])

    # --- Twin Heavy Rectangular Chinese Brass Padlocks (이중 황동 자물쇠) ---
    # Mounted over left strap (x=8..12, y=16..22) and right strap (x=19..23, y=16..22)
    for lx0 in (8, 19):
        # Iron staple & shackle loop at y=15..17
        c.rect(lx0 + 1, 15, lx0 + 3, 17, kur[0])
        c.px(lx0 + 1, 16, org[5])
        c.px(lx0 + 3, 16, org[3])
        # Gleaming transverse brass padlock body (y=18..21)
        c.rect(lx0, 17, lx0 + 4, 22, dwd[0])
        c.rect(lx0 + 1, 18, lx0 + 3, 21, org[4])
        c.hline(lx0 + 1, lx0 + 3, 18, org[5])   # bright brass top edge
        c.px(lx0 + 1, 19, R["cream"][6])        # specular gold glint
        c.px(lx0 + 2, 20, dwd[0])               # dark keyhole slot!

    return c


# ---------------------------------------------------------------------------
# 9. mu-w02-gam-sign — 32x48px (2x3, Class A)
# 입구 '당(當)'·'도(賭)' 목재 입간판 — Freestanding lacquered signboard framed
# with carved clouds and red tassels.
# ---------------------------------------------------------------------------
def make_gam_sign() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    brk = R["brick"]
    aka = R["aka"]
    cha = R["cha"]
    kaw = R["kawara"]
    stn = R["stone"]
    kur = R["kuro"]
    org = R["orange"]
    red = R["red"]
    crm = R["cream"]
    ink = R["ink"]

    # Ground contact shadow beneath freestanding H-trestle feet
    c.rect(3, 44, 28, 45, kur[0])
    c.hline(5, 26, 46, kur[1])

    # --- 1) Weighted Bluestone & Timber Trestle Shoes (x=3..9 and x=22..28, y=38..45) ---
    for sx0, is_l in ((3, True), (22, False)):
        c.rect(sx0, 38, sx0 + 6, 45, dwd[0])
        c.px(sx0, 38, None)
        c.px(sx0 + 6, 38, None)
        # 3/4 top face of carved stone counterweight block (y=39..40)
        c.rect(sx0 + 1, 39, sx0 + 5, 40, stn[4] if is_l else stn[3])
        c.hline(sx0 + 1, sx0 + 4, 39, stn[5])
        # Front face of timber-and-stone trestle shoe (y=41..44)
        c.rect(sx0 + 1, 41, sx0 + 5, 44, brk[2])
        c.hline(sx0 + 1, sx0 + 5, 41, aka[4])
        c.px(sx0 + 3, 42, org[4])   # brass pin

    # Lower carved lattice apron rail connecting posts (x=8..23, y=37..41)
    c.rect(8, 37, 23, 41, dwd[0])
    c.hline(9, 22, 38, aka[4])
    c.hline(9, 22, 40, brk[2])
    for lx in range(10, 22, 3):
        c.px(lx, 39, org[4])        # gilded fretwork openings

    # --- 2) Lacquered Upright Pillars & Carved Cloud-Scroll Side Wings (y=7..41) ---
    for px0, is_l in ((5, True), (24, False)):
        c.rect(px0, 7, px0 + 2, 41, dwd[0])
        c.vline(px0 + 1, 8, 40, aka[5] if is_l else brk[3])

    # Carved auspicious cloud-scroll (운문/雲紋) brackets & dangling red silk tassels on left & right!
    for wx, dir_s in ((3, -1), (28, 1)):
        # Upper carved gold-and-lacquer cloud ear (y=9..14)
        c.rect(min(wx, wx - dir_s), 9, max(wx, wx - dir_s), 14, dwd[0])
        c.px(wx, 10, org[5])
        c.px(wx, 11, aka[4])
        c.px(wx, 13, org[4])
        # Swaying crimson silk tassel hanging from cloud ear (y=15..22)
        c.px(wx, 15, org[5])        # gold bead knot
        c.vline(wx, 16, 21, red[3] if dir_s < 0 else red[2])
        c.px(wx, 17, red[4])
        c.px(wx + (0 if dir_s < 0 else 0), 22, red[2])
        # Mid-lower cloud scroll flourish (y=28..32)
        c.rect(min(wx, wx - dir_s), 28, max(wx, wx - dir_s), 32, dwd[0])
        c.px(wx, 29, org[4])
        c.px(wx, 30, brk[3])

    # --- 3) Small Pitched Dark-Tile Canopy Crest Roof (x=2..29, y=2..8) ---
    # Golden ridge finial ornament at top center (x=14..17, y=1..3)
    c.rect(14, 1, 17, 3, dwd[0])
    c.hline(15, 16, 2, org[5])
    # Pitched blue-grey tile roof courses (y=3..7)
    for ry_p, x0, x1 in ((3, 8, 23), (4, 6, 25), (5, 4, 27), (6, 2, 29)):
        c.hline(x0, x1, ry_p, kaw[0])
        c.hline(x0 + 1, x1 - 1, ry_p, kaw[5] if ry_p <= 4 else kaw[3])
        # Vertical tile rib striations
        for tx in range(x0 + 2, x1 - 1, 3):
            c.px(tx, ry_p, kaw[1])
    # Upturned golden eave tips & crimson fascia beam (y=5..8)
    c.px(2, 5, org[5])
    c.px(29, 5, org[4])
    c.hline(3, 28, 7, dwd[0])
    c.hline(5, 26, 7, org[4])

    # --- 4) Dual-Emblem Lacquered Signboard Panel ('當' Top + '賭' Bottom, x=7..24, y=8..37) ---
    c.rect(7, 8, 24, 37, dwd[0])
    c.frame(8, 9, 23, 36, org[4])
    c.px(8, 9, org[5])
    c.px(23, 9, org[5])
    # Deep ebony-lacquer inner signboard ground
    c.rect(9, 10, 22, 35, ink[0])

    # --- Upper Plaque Section (y=10..21): Crisp Golden '當' (전당포 당) ---
    c.px(10, 10, red[2])            # crimson corner lacquer accents
    c.px(21, 10, red[2])
    # Character '當' (x=12..19, y=11..20)
    c.vline(15, 11, 13, org[5])     # center top stroke
    c.px(13, 12, org[5])            # top-left dot
    c.px(18, 12, org[5])            # top-right dot
    c.hline(12, 19, 13, org[5])     # crown cover (冖)
    c.px(12, 14, org[4])
    c.px(19, 14, org[4])
    c.hline(14, 17, 15, crm[6])     # middle mouth bar (口)
    c.frame(13, 17, 18, 20, org[5]) # bottom field box (田)
    c.vline(15, 17, 20, cha[7])
    c.hline(13, 18, 18, cha[7])

    # Carved Brass Cloud Divider Bar at y=22
    c.hline(9, 22, 22, org[4])
    c.hline(13, 18, 22, org[5])

    # --- Lower Plaque Section (y=23..35): Crimson Ground + Crisp Golden '賭' (도박 도) ---
    c.rect(10, 24, 21, 34, brk[0])
    # Character '賭' (Left radical 貝 at x=11..14, Right component 者 at x=16..20, y=25..33)
    # Left: '貝' (shell/money radical)
    c.frame(11, 25, 14, 31, org[5])
    c.hline(11, 14, 27, cha[7])
    c.hline(11, 14, 29, cha[7])
    c.px(11, 32, org[5])            # left foot of 貝
    c.px(14, 32, org[4])            # right foot of 貝
    # Right: '者' (土 top + diagonal slash + 日 bottom)
    c.hline(16, 19, 26, org[5])     # upper 土 bar
    c.vline(17, 25, 28, org[5])     # 土 vertical
    c.hline(15, 20, 28, crm[6])     # wide middle bar
    c.line(20, 25, 15, 30, org[5])  # signature diagonal slash of 者!
    c.frame(16, 30, 20, 33, org[5]) # lower 日 box
    c.hline(16, 20, 31, cha[7])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w02-gam-rug — 48x32px (3x2, Class C, decal)
# 낡은 붉은 도박장 멍석 카펫(바닥) — Walkable scuffed deep-red wool gambling
# hall floor rug.
# ---------------------------------------------------------------------------
def make_gam_rug() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    stw = R["straw"]
    red = R["red"]
    mpl = R["maple"]
    brk = R["brick"]
    org = R["orange"]

    # Strict Class C floor decal: completely flat walkable rug, ZERO vertical block wall or drop shadow!
    # --- 1) Frayed Woven Hemp/Wool End Fringes on Left (x=1..3) and Right (x=44..46) ---
    missing_left = {6, 15, 23}
    missing_right = {8, 19, 24}
    for y in range(3, 29):
        if y not in missing_left:
            flen = 3 if (y % 3 != 0) else 2
            for dx in range(flen):
                c.px(3 - dx, y, ced[5] if (y + dx) % 2 == 0 else stw[3])
        if y not in missing_right:
            flen = 3 if (y % 4 != 0) else 2
            for dx in range(flen):
                c.px(44 + dx, y, ced[4] if (y + dx) % 2 == 0 else stw[2])

    # --- 2) Main Woven Deep-Crimson Wool Rug Body (x=4..43, y=2..29) ---
    # 1px dark maroon-brown selvedge edge binding (flat woven hem, not an elevated wall)
    c.rect(4, 2, 43, 29, mpl[0])
    c.px(4, 2, None)
    c.px(43, 2, None)
    c.px(4, 29, None)
    c.px(43, 29, None)

    # Fill base deep-red wool weave across x=5..42, y=3..28
    for y in range(3, 29):
        for x in range(5, 43):
            # Subtle flat woven wool cross-thread texture
            weave = (x + y) % 2 == 0
            if (x * 5 + y * 7) % 19 == 0:
                col = red[2]
            else:
                col = mpl[3] if weave else mpl[2]
            c.px(x, y, col)

    # --- 3) Gold-Ochre & Dark-Maroon Chinese Fretwork Border (회문/回紋, inset 2px from edge) ---
    # Outer & inner gold border lines (x=6..41, y=4..27 and x=9..38, y=7..24)
    c.frame(6, 4, 41, 27, cha[6])
    c.frame(7, 5, 40, 26, mpl[1])
    c.frame(9, 7, 38, 24, org[3])

    # Repeating Greek-key / Chinese meander teeth inside the border band
    for x in range(8, 40, 4):
        c.px(x, 5, cha[6])
        c.px(x + 1, 5, org[4])
        c.px(x + 2, 6, cha[5])
        c.px(x, 26, cha[5])
        c.px(x + 1, 25, org[3])
        c.px(x + 2, 26, cha[6])
    for y in range(6, 26, 4):
        c.px(7, y, cha[6])
        c.px(8, y + 1, org[4])
        c.px(40, y, cha[5])
        c.px(39, y + 1, org[3])

    # Four auspicious golden corner knot squares
    for kx, ky in ((6, 4), (39, 4), (6, 25), (39, 25)):
        c.frame(kx, ky, kx + 2, ky + 2, org[4])
        c.px(kx + 1, ky + 1, mpl[1])

    # --- 4) Central Auspicious Coin & Diamond Medallion (동전·방승 문양, cx=23.5, cy=15.5) ---
    # Outer diamond lattice frame around center
    for d in range(8):
        c.px(23 - d, 8 + d, org[3])
        c.px(24 + d, 8 + d, org[3])
        c.px(23 - d, 23 - d, org[3])
        c.px(24 + d, 23 - d, org[3])

    # Woven golden copper-cash coin ring (rx=5.5, ry=4.5) with square center hole!
    for y in range(11, 21):
        for x in range(18, 30):
            dx = (x - 23.5) / 5.5
            dy = (y - 15.5) / 4.5
            r2 = dx * dx + dy * dy
            if 0.35 <= r2 <= 1.0:
                c.px(x, y, cha[6] if (x + y) % 2 == 0 else org[3])
            elif r2 < 0.35:
                c.px(x, y, red[2])
    # Crisp square coin hole frame in center (x=22..25, y=14..17)
    c.frame(22, 14, 25, 17, cha[7])
    c.rect(23, 15, 24, 16, mpl[1])

    # Small side blossom motifs at (13, 15) and (34, 15)
    for mx in (13, 34):
        c.px(mx, 15, org[4])
        c.px(mx - 1, 15, cha[5])
        c.px(mx + 1, 15, cha[5])
        c.px(mx, 14, cha[5])
        c.px(mx, 16, cha[5])

    # --- 5) Lived-In Gambling Den Scuffs, Threadbare Warp Patches & Wine Stain ---
    # Worn threadbare hemp-warp patches where boots pivot (upper-left & lower-right field)
    threadbare = [
        (12, 9), (13, 9), (14, 9), (12, 10), (13, 10),
        (31, 20), (32, 20), (33, 20), (32, 21), (34, 21),
        (20, 22), (21, 22),
    ]
    for tx, ty in threadbare:
        c.px(tx, ty, flw[2] if (tx + ty) % 2 == 0 else ced[2])

    # Darkened spilled Shaoxing wine / soot stain patch near bottom-left corner (x=10..15, y=19..23)
    stain = [
        (10, 20), (11, 19), (11, 20), (12, 20), (13, 20),
        (10, 21), (11, 21), (12, 21), (13, 21), (14, 21),
        (11, 22), (12, 22), (13, 22),
    ]
    for sx_p, sy_p in stain:
        c.px(sx_p, sy_p, dwd[2] if (sx_p + sy_p) % 2 == 0 else mpl[0])

    # Small nicked edge wear along bottom selvedge at x=18..19 and top selvedge at x=29
    c.px(18, 29, mpl[1])
    c.px(19, 28, flw[2])
    c.px(29, 2, mpl[1])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w02-gam-dice", 4, 2, "Class A", make_gam_dice),
    ("mu-w02-gam-mahj", 3, 3, "Class A", make_gam_mahj),
    ("mu-w02-gam-cage", 4, 3, "Class A", make_gam_cage),
    ("mu-w02-gam-rack", 3, 3, "Class A", make_gam_rack),
    ("mu-w02-gam-chip", 3, 2, "Class A", make_gam_chip),
    ("mu-w02-gam-ring", 4, 3, "Class A", make_gam_ring),
    ("mu-w02-gam-lamp", 2, 3, "Class A", make_gam_lamp),
    ("mu-w02-gam-safe", 2, 2, "Class A", make_gam_safe),
    ("mu-w02-gam-sign", 2, 3, "Class A", make_gam_sign),
    ("mu-w02-gam-rug", 3, 2, "Class C (decal)", make_gam_rug),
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
        "Murim Wuxia mu02_inn_teahouse_market - Batch mu02_b07 Gambling Den, Cockfight Pit & Pawnshop (4x QA + 1x | murim-wuxia.json)",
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

        short_id = item_id.replace("mu-w02-", "")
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
