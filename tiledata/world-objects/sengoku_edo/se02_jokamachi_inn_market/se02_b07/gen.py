#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se02_b07.

World: sengoku_edo / Category: se02_jokamachi_inn_market / Batch: se02_b07
Title: 에도 한방 약방·전당포·환전상(료가에) (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: Strict 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for _p in (OBJGEN_ROOT / "src", OBJGEN_ROOT):
    if _p.exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "sengoku-edo.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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


# ---------------------------------------------------------------------------
# 1. se-w02-med-cab (4x3 = 64x48, Class A)
# 수십 칸 약재 서랍장(야쿠단스)·약봉지
# Dark timber Japanese apothecary drawer cabinet studded with tiny brass ring pulls.
# ---------------------------------------------------------------------------
def make_med_cab() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    ink = R["ink"]
    red = R["red"]
    fol = R["foliage"]
    mid = R["midori"]
    asp = R["asphalt"]

    # Ground contact shadow beneath yakudansu cabinet
    c.rect(2, 45, 61, 46, asp[0])
    c.hline(4, 59, 47, asp[1])

    # --- 1) Main Dark Keyaki Timber Cabinet Carcass (x=2..61, y=4..45) ---
    c.rect(2, 4, 61, 44, dwd[0])
    c.px(2, 4, None)
    c.px(61, 4, None)

    # 3/4 Top Plank Deck (x=3..60, y=5..11)
    c.rect(3, 5, 60, 10, wod[3])
    for ty in range(5, 11):
        for tx in range(3, 61):
            if ty == 5:
                c.px(tx, ty, wod[5] if tx < 48 else wod[4])
            elif ty == 7:
                c.px(tx, ty, dwd[3] if (tx % 11) != 0 else wod[2])
            elif (tx + ty * 3) % 9 == 0:
                c.px(tx, ty, wod[4] if tx < 44 else dwd[3])
    c.vline(3, 5, 10, wod[5])
    c.hline(2, 61, 11, ced[4])       # crisp front cornice arris
    c.hline(2, 61, 12, dwd[0])       # cornice overhang shadow

    # Brass corner kanagu hardware on top deck
    for kx0, ky0 in ((3, 5), (58, 5), (3, 10), (58, 10)):
        c.rect(kx0, ky0, kx0 + 2, ky0, cha[6])
        c.px(kx0, ky0, yel[5] if kx0 == 3 else cha[7])

    # --- 2) Apothecary Props Resting on 3/4 Top Plane (y=2..10) ---
    # Left: Wooden tray holding folded white origami kusuri-bukuro medicine packets (x=7..21, y=4..9)
    c.rect(7, 6, 21, 9, dwd[1])
    c.hline(7, 20, 6, ced[4])
    for px0 in (8, 13, 17):
        # Triangular-folded white paper medicine packets with red apothecary stamp
        c.rect(px0, 4, px0 + 3, 8, whi[6] if px0 < 17 else crm[5])
        c.px(px0, 4, None) if False else None
        c.px(px0 + 3, 4, crm[4])
        c.line(px0, 5, px0 + 3, 7, kin[2])
        c.px(px0 + 1, 6, red[3])     # red hanko seal dot
        c.px(px0 + 2, 5, ink[1])     # brush kanji mark

    # Center-Right: Tied dried herb bundle & brass mortar/pestle (x=35..47, y=2..9)
    # Dried ginseng/cinnamon bundle (x=35..41, y=5..9)
    c.rect(35, 6, 41, 8, cha[5])
    c.hline(36, 40, 5, yel[4])
    c.hline(35, 41, 7, cha[6])
    c.vline(38, 5, 8, red[3])        # crimson tying cord
    # Gleaming brass mortar & pestle (x=43..48, y=2..9)
    c.px(47, 2, yel[5])              # pestle tip angling up-right
    c.px(46, 3, cha[7])
    c.px(46, 4, org[4])
    c.rect(43, 5, 48, 8, org[3])
    c.hline(43, 48, 5, cha[7])
    c.hline(44, 47, 6, org[4])
    c.hline(44, 47, 9, dwd[1])

    # Right: Small celadon ointment jar with crimson cloth lid (x=51..56, y=3..9)
    c.rect(52, 3, 55, 4, red[3])
    c.px(52, 3, red[4])
    c.hline(52, 55, 5, cha[6])
    c.rect(51, 6, 56, 8, mid[5])
    c.vline(52, 6, 8, mid[7])
    c.vline(56, 6, 8, mid[3])
    c.hline(52, 55, 9, dwd[1])

    # --- 3) Front Hyakumi-dansu 32-Drawer Herb Grid (8 cols x 4 rows, y=13..35) ---
    # Structural vertical stiles & central brass-strapped divider post (x=31..32)
    c.vline(2, 12, 44, dwd[2])
    c.vline(3, 13, 43, wod[2])
    c.vline(31, 13, 43, wod[3])
    c.vline(32, 13, 43, dwd[1])
    c.vline(60, 13, 43, dwd[1])
    c.vline(61, 12, 44, dwd[0])
    for ry in (18, 24, 30, 36):
        c.hline(3, 60, ry, dwd[1])
    # Brass reinforcing plates on center post
    for by in (18, 30, 36):
        c.hline(31, 32, by, cha[6])

    col_xs = [4, 11, 18, 25, 33, 40, 47, 54]  # each drawer 6px wide (x0..x0+5)
    row_ys = [13, 19, 25, 31]                 # each drawer 5px tall (y0..y0+4)

    for r_idx, dy0 in enumerate(row_ys):
        for c_idx, dx0 in enumerate(col_xs):
            # Standard flush keyaki herb drawer
            c.rect(dx0, dy0, dx0 + 5, dy0 + 4, wod[2])
            c.hline(dx0, dx0 + 4, dy0, wod[4])      # top-left sunlit drawer bevel
            c.vline(dx0, dy0, dy0 + 3, wod[3])
            c.hline(dx0 + 1, dx0 + 5, dy0 + 4, dwd[1])
            c.vline(dx0 + 5, dy0 + 1, dy0 + 4, dwd[1])

            # Tiny white washi herb-name slip on left side of drawer
            lbl_col = whi[6] if (r_idx + c_idx) % 2 == 0 else kin[5]
            c.px(dx0 + 1, dy0 + 1, lbl_col)
            c.px(dx0 + 1, dy0 + 2, kin[4])
            c.px(dx0 + 1, dy0 + 3, lbl_col)
            c.px(dx0 + 1, dy0 + 2, ink[1])          # tiny ink kanji stroke

            # Gleaming tiny brass ring pull & backing plate on right-center
            c.px(dx0 + 3, dy0 + 2, cha[7])
            c.px(dx0 + 4, dy0 + 2, org[4])
            c.px(dx0 + 3, dy0 + 3, org[3])

    # Two slightly pulled-out drawers in 3/4 view revealing dried herbs inside!
    # Pulled drawer A: row 1, col 1 (x=11..16, y=19..23) -> green mugwort leaves
    ax0, ay0 = col_xs[1], row_ys[1]
    c.rect(ax0, ay0 - 1, ax0 + 5, ay0, dwd[0])
    c.hline(ax0 + 1, ax0 + 4, ay0, fol[5])
    c.px(ax0 + 2, ay0, mid[6])
    c.px(ax0 + 4, ay0, fol[3])
    c.rect(ax0, ay0 + 1, ax0 + 5, ay0 + 5, wod[3])
    c.hline(ax0, ax0 + 5, ay0 + 1, ced[5])
    c.px(ax0 + 1, ay0 + 2, whi[6])
    c.px(ax0 + 1, ay0 + 3, ink[1])
    c.px(ax0 + 3, ay0 + 3, yel[5])
    c.px(ax0 + 4, ay0 + 3, org[4])
    c.hline(ax0 + 1, ax0 + 6, ay0 + 6, dwd[0])      # 3/4 cast shadow below pulled drawer

    # Pulled drawer B: row 2, col 6 (x=47..52, y=25..29) -> sliced golden ginseng & jujube
    bx0, by0 = col_xs[6], row_ys[2]
    c.rect(bx0, by0 - 1, bx0 + 5, by0, dwd[0])
    c.px(bx0 + 1, by0, yel[5])
    c.px(bx0 + 2, by0, org[4])
    c.px(bx0 + 3, by0, red[3])
    c.px(bx0 + 4, by0, yel[4])
    c.rect(bx0, by0 + 1, bx0 + 5, by0 + 5, wod[3])
    c.hline(bx0, bx0 + 5, by0 + 1, ced[5])
    c.px(bx0 + 1, by0 + 2, whi[6])
    c.px(bx0 + 1, by0 + 3, ink[1])
    c.px(bx0 + 3, by0 + 3, yel[5])
    c.px(bx0 + 4, by0 + 3, org[4])
    c.hline(bx0 + 1, bx0 + 6, by0 + 6, dwd[0])

    # --- 4) Bottom Row: 4 Wide Iron-Bound Bulk Root Storage Drawers (y=37..42) ---
    for wx0, wx1 in ((4, 16), (18, 30), (33, 45), (47, 59)):
        c.rect(wx0, 37, wx1, 42, wod[2])
        c.hline(wx0, wx1 - 1, 37, wod[4])
        c.vline(wx0, 37, 41, wod[3])
        c.hline(wx0 + 1, wx1, 42, dwd[1])
        # Paper label slip on left
        c.rect(wx0 + 2, 38, wx0 + 3, 40, kin[5])
        c.px(wx0 + 2, 39, ink[1])
        # Black-iron warabite escutcheon & brass bail handle in center
        cx_w = (wx0 + wx1) // 2
        c.rect(cx_w - 1, 38, cx_w + 2, 40, kur[1])
        c.px(cx_w, 39, cha[7])
        c.px(cx_w + 1, 39, org[5])
        c.hline(cx_w, cx_w + 1, 40, cha[6])

    # --- 5) Base Frame & Bracket Feet (y=43..45) ---
    c.hline(3, 60, 43, dwd[2])
    # Open floor arch cutouts under cabinet leaving 3 sturdy brass-shod bracket feet
    c.rect(10, 44, 26, 45, asp[0])
    c.rect(37, 44, 53, 45, asp[0])
    for fx0, fx1 in ((3, 9), (27, 36), (54, 60)):
        c.rect(fx0, 44, fx1, 45, dwd[1])
        c.hline(fx0 + 1, fx1 - 1, 45, cha[5])

    return c


# ---------------------------------------------------------------------------
# 2. se-w02-med-cnt (4x2 = 64x32, Class A)
# 환전상(료가에) 천칭 저울·고반 금화 카운터
# Edo money-changer desk with tall brass balance scale, stacked oval koban gold coins, and ledger.
# ---------------------------------------------------------------------------
def make_med_cnt() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    nav = R["navy"]
    blu = R["blue"]
    whi = R["white"]
    crm = R["cream"]
    ink = R["ink"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow beneath ryogae money-changer desk
    c.rect(2, 29, 61, 30, asp[0])
    c.hline(4, 59, 31, asp[1])

    # --- 1) Low Edo Ryogae Money-Changer Desk Body (x=2..61, y=9..29) ---
    c.rect(2, 9, 61, 28, dwd[0])

    # 3/4 Wide Polished Zelkova Countertop Plane (x=3..60, y=10..20)
    c.rect(3, 10, 60, 19, wod[4])
    for ty in range(10, 20):
        for tx in range(3, 61):
            if ty == 10:
                c.px(tx, ty, ced[5] if tx < 50 else ced[4])
            elif (ty - 10) % 3 == 2:
                c.px(tx, ty, wod[3] if (tx + ty) % 4 != 0 else wod[4])
            elif (tx * 3 + ty) % 11 == 0:
                c.px(tx, ty, ced[4])
    c.vline(3, 10, 19, ced[5])
    c.hline(2, 61, 20, ced[5])       # sunlit front counter bullnose edge
    c.hline(2, 61, 21, dwd[0])       # crisp overhang shadow

    # Forged black-iron corner clasps with steel rivets on counter corners
    for cx0, cy0 in ((3, 10), (58, 10), (3, 19), (58, 19)):
        c.rect(cx0, cy0, cx0 + 2, cy0 + 1, kur[2])
        c.px(cx0 + 1, cy0, stl[5])

    # Front Counter Apron: Slatted Kura Panels + Central Iron-Bound Coin Vault Drawer (y=22..28)
    c.rect(3, 22, 60, 28, dwd[1])
    for px0, px1 in ((5, 20), (43, 58)):
        c.rect(px0, 23, px1, 27, dwd[0])
        for sx in range(px0 + 1, px1, 2):
            c.vline(sx, 23, 26, wod[3] if sx < 32 else wod[2])
    # Central strongbox cash drawer (x=22..41, y=22..27)
    c.rect(22, 22, 41, 27, wod[2])
    c.hline(22, 40, 22, wod[4])
    c.frame(22, 22, 41, 27, kur[1])
    c.rect(29, 24, 34, 26, kur[2])   # iron lock escutcheon
    c.px(31, 25, yel[5])             # brass ring pull
    c.px(32, 25, org[4])
    # Recessed floor cutouts leaving sturdy corner & center block feet at y=28..29
    c.rect(9, 28, 21, 29, asp[0])
    c.rect(42, 28, 54, 29, asp[0])
    for fx0, fx1 in ((3, 8), (22, 41), (55, 60)):
        c.rect(fx0, 28, fx1, 29, dwd[1])

    # --- 2) Left Countertop: Indigo Coin Mat & Stacked Oval Koban Gold Coins (x=5..21, y=11..19) ---
    c.rect(5, 12, 20, 18, nav[1])
    c.frame(5, 12, 20, 18, nav[2])
    c.hline(5, 19, 12, blu[2])

    # Three neat stacks of gleaming oval Edo Koban gold coins
    def draw_koban_stack(kx: int, ky_base: int, count: int) -> None:
        for i in range(count):
            yy = ky_base - i
            # Coin edge rim + sunlit stamped gold face on top coin
            c.hline(kx, kx + 3, yy, org[3] if i < count - 1 else yel[5])
            if i == count - 1:
                c.hline(kx, kx + 3, yy - 1, yel[5])
                c.px(kx + 1, yy - 1, cha[7])
                c.px(kx + 2, yy, org[5])
                c.px(kx + 1, yy, org[4])  # stamped Tokugawa kiri mark

    draw_koban_stack(7, 17, 4)
    draw_koban_stack(12, 17, 3)
    draw_koban_stack(10, 14, 2)

    # Two rectangular silver Ichibuban ingots on right side of indigo mat (x=16..19, y=14..17)
    c.rect(16, 14, 18, 15, stl[6])
    c.px(18, 15, stl[4])
    c.rect(17, 16, 19, 17, whi[5])
    c.px(19, 17, stl[4])

    # --- 3) Center Countertop: Tall Brass Ryogae Balance Scale (Tenbin, x=21..41, y=1..19) ---
    # Heavy dark-wood scale pedestal box (x=27..35, y=15..19)
    c.rect(27, 15, 35, 19, dwd[0])
    c.rect(28, 15, 34, 16, wod[4])
    c.hline(28, 33, 15, ced[5])
    c.rect(28, 17, 34, 18, dwd[2])
    c.px(31, 18, cha[7])             # tiny drawer brass knob

    # Tall central brass pillar & finial (x=31, y=1..15)
    c.px(31, 1, yel[5])
    c.hline(30, 32, 2, cha[7])
    for py in range(3, 16):
        c.px(31, py, yel[5] if py % 3 == 0 else cha[7])
        c.px(32, py, org[3])         # shaded right side of brass post
    # Central balance pointer housing (x=30..32, y=4..7)
    c.rect(30, 4, 32, 6, org[4])
    c.px(31, 5, yel[5])
    c.px(31, 7, whi[5])              # silver balance indicator needle

    # Sculpted horizontal brass balance beam (x=23..39, y=3..4)
    c.hline(23, 39, 3, yel[5])
    c.hline(24, 38, 4, org[4])
    c.px(23, 4, cha[7])
    c.px(39, 4, cha[7])

    # Left suspended brass weighing pan (cx=24, y=5..13) holding a golden koban coin
    c.line(23, 5, 21, 11, cha[5])
    c.line(24, 5, 27, 11, cha[4])
    c.hline(21, 27, 12, cha[7])
    c.hline(22, 26, 13, org[4])
    c.hline(23, 25, 11, yel[5])      # gleaming gold koban being weighed!
    c.px(24, 11, org[5])
    c.hline(22, 26, 15, wod[2])      # subtle pan shadow on counter

    # Right suspended brass weighing pan (cx=38, y=5..13) holding bronze fundo weights
    c.line(38, 5, 35, 11, cha[5])
    c.line(39, 5, 41, 11, cha[4])
    c.hline(35, 41, 12, cha[7])
    c.hline(36, 40, 13, org[4])
    c.rect(37, 10, 38, 11, kur[4])   # heavy bronze bell-weight (fundo)
    c.px(37, 10, stl[5])
    c.px(39, 11, kur[3])
    c.hline(36, 40, 15, wod[2])

    # --- 4) Right Countertop: Soroban Abacus, Bound Daifukucho Ledger & Inkstone (x=43..58) ---
    # Open white thread-bound Edo ledger (x=47..57, y=10..15)
    c.rect(47, 10, 57, 15, nav[1])
    c.rect(48, 11, 52, 14, whi[6])   # left page
    c.rect(53, 11, 56, 14, crm[5])   # right page
    c.vline(52, 11, 14, crm[3])      # center binding crease
    for lx in (49, 51, 54):
        c.vline(lx, 11, 13, ink[1])  # vertical brush entry columns
    c.px(55, 13, red[3])             # red merchant seal stamp

    # Wooden soroban abacus in foreground (x=43..50, y=15..18)
    c.rect(43, 15, 50, 18, dwd[1])
    for ax in range(44, 50):
        c.px(ax, 16, yel[5] if ax % 2 == 0 else cha[6])
        c.px(ax, 17, cha[7] if ax % 3 != 0 else dwd[2])

    # Black suzuri inkstone & sumi brush on far right (x=52..58, y=16..18)
    c.rect(52, 16, 55, 18, kur[1])
    c.px(53, 17, kur[0])
    c.px(54, 16, kur[4])
    c.line(56, 15, 58, 18, cha[6])   # bamboo calligraphy brush
    c.px(56, 15, ink[0])             # inked brush tip

    return c


# ---------------------------------------------------------------------------
# 3. se-w02-med-grnd (2x2 = 32x32, Class A)
# 약재 빻는 배 모양 무쇠 약갈이(야겐)
# Cast-iron boat-shaped herbal grinder with rolling wheel resting on a low timber table.
# ---------------------------------------------------------------------------
def make_med_grnd() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    fol = R["foliage"]
    mid = R["midori"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath low timber work table
    c.rect(3, 29, 28, 30, asp[0])
    c.hline(5, 26, 31, asp[1])

    # --- 1) Low Sturdy Cedar Work Table (x=3..28, y=14..29) ---
    # Four stout timber legs & side stretcher bars (y=22..29)
    for lx0 in (4, 25):
        c.rect(lx0, 22, lx0 + 2, 29, dwd[0])
        c.vline(lx0, 23, 28, wod[4] if lx0 == 4 else wod[2])
        c.vline(lx0 + 1, 23, 28, wod[3] if lx0 == 4 else dwd[2])
    # Rear inner leg glimpses for 3/4 depth
    c.rect(7, 23, 8, 26, dwd[1])
    c.rect(22, 23, 23, 26, dwd[1])
    c.hline(6, 25, 25, dwd[2])       # lower horizontal stretcher rail

    # 3/4 Cedar Tabletop Slab (x=3..28, y=14..22)
    c.rect(3, 14, 28, 22, dwd[0])
    c.rect(4, 15, 27, 20, ced[4])
    c.hline(4, 24, 15, ced[6])       # sunlit top-left table edge
    c.vline(4, 15, 20, ced[5])
    for tx in range(5, 27):
        if (tx % 5) == 0:
            c.px(tx, 17, ced[3])
            c.px(tx, 19, wod[4])
    c.hline(4, 27, 20, ced[5])       # crisp front top arris
    c.hline(4, 27, 21, wod[3])       # front apron plank thickness

    # Small folded white herb-dosing paper with green powder pinch on right corner (x=20..26, y=16..19)
    c.rect(21, 16, 26, 19, crm[4])
    c.rect(21, 16, 25, 18, whi[6])
    c.px(23, 17, fol[5])             # bright crushed green herbal powder
    c.px(24, 17, mid[5])
    c.px(23, 18, cha[6])             # tiny golden root pinch

    # --- 2) Boat-Shaped Cast-Iron Yagen Trough (x=4..24, y=9..19) ---
    # Shadow cast by iron yagen onto tabletop
    c.hline(7, 21, 19, wod[1])
    # Twin cast-iron pedestal feet anchoring the boat trough (x=9..11, x=17..19, y=17..18)
    c.rect(9, 17, 11, 18, kur[1])
    c.rect(17, 17, 19, 18, kur[1])
    c.px(9, 18, stl[3])
    c.px(17, 18, stl[2])

    # Sweeping crescent boat-shaped cast-iron trough body (x=4..24, y=9..17)
    # Upturned prow (left x=4..7) & stern (right x=21..24), deep belly (x=8..20)
    boat_rows = [
        (9, 4, 6, stl[4]),
        (9, 22, 24, stl[3]),
        (10, 4, 8, kur[3]),
        (10, 20, 24, kur[2]),
        (11, 5, 23, kur[1]),
        (12, 6, 22, kur[2]),
        (13, 6, 22, kur[2]),
        (14, 7, 21, kur[2]),
        (15, 8, 20, kur[1]),
        (16, 9, 19, kur[1]),
        (17, 10, 18, kur[0]),
    ]
    for by, bx0, bx1, bcol in boat_rows:
        c.hline(bx0, bx1, by, bcol)

    # Crisp dark iron outer contour & top-left metallic rim highlight
    c.px(4, 9, stl[5])
    c.px(5, 9, stl[5])
    c.hline(6, 9, 10, stl[4])
    c.hline(20, 23, 10, stl[3])
    c.px(5, 11, kur[0])
    c.px(23, 11, kur[0])
    c.hline(8, 20, 16, kur[0])

    # 3/4 Hollow V-trough interior (x=7..21, y=11..14) filled with crushed green & golden herbs!
    c.hline(7, 21, 11, kur[0])
    c.hline(8, 20, 12, kur[1])
    for hx in range(8, 21):
        hcol = fol[5] if hx % 3 == 0 else (cha[6] if hx % 4 == 1 else mid[4])
        c.px(hx, 13, hcol)
    for hx in range(9, 20):
        c.px(hx, 14, fol[3] if hx % 2 == 0 else org[4])
    c.hline(8, 20, 15, stl[3])       # front iron trough rim bevel

    # --- 3) Circular Lenticular Cast-Iron Grinding Wheel & Turned Axle Handle (cx=14, cy=9.5) ---
    # Rear-left wooden axle grip peeking out behind wheel (x=10..12, y=4..6)
    c.px(10, 4, ced[6])
    c.px(11, 4, ced[5])
    c.px(11, 5, wod[4])
    c.px(12, 5, wod[3])

    # Heavy circular cast-iron grinding disc seated inside trough (x=10..18, y=4..13)
    c.ellipse(14.0, 9.0, 4.3, 4.3, kur[0])
    c.ellipse(14.0, 9.0, 3.4, 3.4, stl[2])
    # Top-left metallic specular rim gleam on iron wheel
    for wx, wy, wc in (
        (12, 5, stl[6]), (13, 5, stl[6]), (14, 5, stl[5]),
        (11, 6, stl[6]), (12, 6, stl[5]), (11, 7, stl[5]),
        (11, 8, stl[4]), (15, 6, stl[4]), (13, 7, stl[3]),
    ):
        c.px(wx, wy, wc)
    # Clip bottom 1px of wheel into front trough lip at y=15 so wheel sits *inside* the boat groove
    c.hline(11, 17, 14, fol[4])
    c.px(13, 14, cha[6])
    c.px(15, 14, mid[5])
    c.hline(9, 19, 15, stl[4])

    # Brass hub collar & front-right turned hardwood handle jutting forward-right in 3/4 view
    c.rect(13, 8, 15, 10, cha[6])
    c.px(14, 8, yel[5])
    handle_fg = [
        (15, 9, ced[6]), (16, 9, ced[5]),
        (15, 10, wod[4]), (16, 10, ced[6]), (17, 10, ced[5]),
        (16, 11, wod[3]), (17, 11, ced[6]), (18, 11, yel[5]),
        (17, 12, dwd[2]), (18, 12, wod[4]),
    ]
    for hx, hy, hc in handle_fg:
        c.px(hx, hy, hc)

    return c


# ---------------------------------------------------------------------------
# 4. se-w02-med-dry (3x2 = 48x32, Class A)
# 약초·인삼·버섯 말리는 대나무 채반 랙
# Wooden trestle holding round woven bamboo trays of drying roots and green medicinal herbs.
# ---------------------------------------------------------------------------
def make_med_dry() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]
    whi = R["white"]
    fol = R["foliage"]
    mid = R["midori"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    asp = R["asphalt"]

    # Ground contact shadow beneath wooden drying trestle
    c.rect(2, 29, 45, 30, asp[0])
    c.hline(4, 43, 31, asp[1])

    # --- 1) Slanted Cedar & Bamboo Trestle Rack Frame (x=2..45, y=5..29) ---
    # Rear upper horizontal rail (y=6..7) & lower rack shelf rail (y=24..25)
    c.hline(3, 44, 6, ced[5])
    c.hline(3, 44, 7, wod[2])
    c.hline(4, 43, 24, ced[4])
    c.hline(4, 43, 25, dwd[2])

    # Left & right A-frame cedar trestle legs (x=3..5 and x=42..44) + center support post (x=23..24)
    for lx in (3, 43):
        # Rear taller post (y=5..27) & sloped front leg (y=17..29)
        c.vline(lx, 5, 27, wod[3])
        c.vline(lx + 1, 5, 27, dwd[1])
        c.px(lx, 5, ced[5])
        c.vline(lx, 18, 29, ced[5] if lx == 3 else wod[4])
        c.vline(lx + 1, 18, 29, wod[2] if lx == 3 else dwd[1])
    c.vline(23, 20, 28, wod[3])
    c.vline(24, 20, 28, dwd[1])

    # Lower trestle shelf props: tied green herb bundles & earthenware bowl (y=22..26)
    c.rect(9, 22, 16, 24, mid[3])
    c.hline(10, 15, 22, fol[5])
    c.vline(12, 22, 24, red[3])      # crimson twine tie
    c.rect(31, 22, 37, 24, cha[4])
    c.hline(32, 36, 22, yel[4])
    c.vline(34, 22, 24, red[3])

    # Front slanted cradle rail supporting the 3 woven bamboo trays (y=19..20)
    c.hline(2, 45, 19, ced[5])
    c.hline(2, 45, 20, dwd[1])

    # --- 2) Three Round Woven Golden-Bamboo Zaru Sieve Trays in 3/4 View ---
    def draw_zaru_tray(cx: float, cy: float) -> None:
        rx, ry = 6.8, 6.2
        # Front woven basket rim thickness (cy+1)
        c.ellipse(cx, cy + 1.0, rx, ry, dwd[1])
        c.ellipse(cx, cy + 0.5, rx - 0.3, ry - 0.3, cha[4])
        # Sunlit braided golden-bamboo rim
        c.ellipse(cx, cy, rx - 0.3, ry - 0.4, cha[7])
        # Recessed cross-hatched woven bamboo mesh floor
        ix0, ix1 = int(cx - rx + 1.5), int(cx + rx - 1.5)
        iy0, iy1 = int(cy - ry + 1.5), int(cy + ry - 1.5)
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                dx = (x - cx) / (rx - 1.3)
                dy = (y - cy) / (ry - 1.3)
                if dx * dx + dy * dy <= 1.0:
                    wcol = yel[4] if (x + y) % 2 == 0 else cha[5]
                    if (x - y) % 4 == 0:
                        wcol = cha[6]
                    c.px(x, y, wcol)
        # Top-left bright bamboo rim arc
        for x in range(int(cx - 4), int(cx + 3)):
            c.px(x, int(cy - ry + 1), yel[5])

    # Tray 1 (Left, cx=10.5, cy=13.0): Forked Pale-Gold Ginseng Roots (Ninjin) & Jujubes
    draw_zaru_tray(10.5, 13.0)
    ginseng_px = [
        # Left forked ginseng root
        (8, 10, yel[5]), (8, 11, crm[6]), (9, 12, crm[5]), (9, 13, yel[4]),
        (8, 14, crm[5]), (10, 14, yel[4]), (8, 15, cha[6]),
        # Center plump ginseng root
        (11, 10, crm[6]), (11, 11, crm[6]), (12, 11, yel[5]), (11, 12, crm[5]),
        (12, 13, yel[4]), (11, 14, crm[5]), (13, 14, cha[6]),
        # Crimson dried jujube dates (daechu/natsume)
        (13, 10, red[4]), (14, 11, red[3]), (7, 12, red[4]), (13, 15, red[3]),
    ]
    for gx, gy, gc in ginseng_px:
        c.px(gx, gy, gc)

    # Tray 2 (Center, cx=24.0, cy=13.0): Lush Medicinal Mugwort/Perilla Leaves & White Chamomile
    draw_zaru_tray(24.0, 13.0)
    herb_px = [
        (21, 10, fol[5]), (22, 10, fol[6]), (23, 11, fol[4]), (20, 12, mid[5]),
        (21, 12, fol[5]), (22, 13, fol[3]), (24, 10, mid[6]), (25, 11, fol[5]),
        (26, 11, fol[4]), (27, 12, mid[4]), (25, 13, fol[6]), (26, 14, fol[4]),
        (21, 14, fol[4]), (22, 15, mid[5]), (23, 14, fol[5]), (24, 15, fol[3]),
        (25, 15, mid[4]), (27, 13, fol[3]),
        # Tiny white/gold medicinal chrysanthemum blooms
        (23, 10, whi[6]), (24, 12, yel[5]), (22, 14, whi[6]), (26, 12, whi[6]),
    ]
    for hx, hy, hc in herb_px:
        c.px(hx, hy, hc)

    # Tray 3 (Right, cx=37.5, cy=13.0): Glossy Red-Brown Reishi Mushrooms & Cinnamon Bark Quills
    draw_zaru_tray(37.5, 13.0)
    reishi_px = [
        # Glossy kidney-shaped reishi mushroom caps with pale gold margin
        (35, 10, yel[5]), (36, 10, aka[5]), (37, 10, mapl[3]),
        (35, 11, aka[4]), (36, 11, mapl[2]), (37, 11, mapl[1]),
        (39, 11, yel[5]), (40, 11, aka[5]), (39, 12, mapl[3]), (40, 12, mapl[2]),
        (34, 13, yel[5]), (35, 13, aka[5]), (35, 14, mapl[2]), (36, 14, mapl[1]),
        # Rolled dark-amber cinnamon bark sticks (keihi)
        (37, 13, cha[6]), (38, 14, cha[4]), (39, 15, cha[3]),
        (38, 13, org[4]), (39, 14, cha[5]), (40, 14, dwd[2]),
    ]
    for rx_p, ry_p, rc in reishi_px:
        c.px(rx_p, ry_p, rc)

    return c


# ---------------------------------------------------------------------------
# 5. se-w02-med-cage (4x3 = 64x48, Class A)
# 전당포(시치야) 굵은 목재 창살 감정 창구
# Sturdy vertical-barred Edo pawnshop counter with abacus and tagged collateral bundles.
# ---------------------------------------------------------------------------
def make_med_cage() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    ink = R["ink"]
    nav = R["navy"]
    blu = R["blue"]
    tea = R["teal"]
    red = R["red"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath shichiya counter
    c.rect(2, 45, 61, 46, asp[0])
    c.hline(4, 59, 47, asp[1])

    # --- 1) Upper Timber Lintel, Corner Pillars & Shadowed Pawnshop Interior (y=2..26) ---
    # Deep kura interior backdrop behind the lattice bars (x=6..57, y=7..26)
    c.rect(6, 7, 57, 26, ink[0])
    # Two interior collateral storage shelves visible behind the bars (y=15 and y=21)
    c.hline(7, 56, 15, dwd[3])
    c.hline(7, 56, 21, dwd[3])

    # Pawned collateral bundles (furoshiki & lacquer box) with white hanging shichifuda tags inside!
    # Left interior shelf bundles
    c.rect(9, 12, 16, 14, nav[3])
    c.px(12, 11, nav[4])
    c.vline(13, 13, 15, whi[6])      # hanging white pawn tag
    c.rect(11, 18, 19, 20, red[2])
    c.hline(12, 17, 18, red[3])
    c.vline(16, 19, 21, whi[6])
    # Right interior shelf bundles & black-gold lacquer box
    c.rect(44, 12, 50, 14, kur[2])
    c.hline(45, 49, 12, cha[6])
    c.vline(47, 13, 15, whi[6])
    c.rect(45, 18, 53, 20, tea[2])
    c.hline(46, 51, 18, tea[4])
    c.vline(50, 19, 21, whi[6])

    # Short indigo shichiya valance noren hanging under top lintel (x=7..56, y=7..11)
    for flap in range(5):
        fx0 = 7 + flap * 10
        fx1 = fx0 + 8
        c.rect(fx0, 7, fx1, 11, nav[1] if flap % 2 == 1 else nav[2])
        c.hline(fx0, fx1, 7, nav[0])
        # Crisp white pawnshop crest ring on each indigo flap
        cx_f = (fx0 + fx1) // 2
        c.px(cx_f - 1, 9, whi[6])
        c.px(cx_f + 1, 9, whi[5])
        c.px(cx_f, 8, whi[6])
        c.px(cx_f, 10, crm[4])

    # Top heavy timber lintel beam (x=2..61, y=2..7) with 3/4 top plane
    c.rect(2, 2, 61, 6, dwd[0])
    c.rect(3, 3, 60, 4, wod[4])
    c.hline(3, 55, 3, ced[5])        # top-left sunlit lintel top
    c.hline(3, 60, 5, wod[3])        # lintel front face
    c.hline(3, 60, 6, dwd[2])

    # Heavy left & right corner pillars (x=3..6 and x=57..60, y=5..26)
    for px0 in (3, 57):
        c.rect(px0, 5, px0 + 3, 26, dwd[0])
        c.vline(px0 + 1, 6, 25, wod[4] if px0 == 3 else wod[3])
        c.vline(px0 + 2, 6, 25, wod[2] if px0 == 3 else dwd[2])
        # Brass corner kanagu bracket at lintel joint
        c.rect(px0 + 1, 5, px0 + 2, 6, cha[6])
        c.px(px0 + 1, 5, yel[5])

    # --- 2) Sturdy Vertical Renji-Goshi Wooden Cage Bars & Central Appraisal Window ---
    # Mid-height horizontal tie rail on left & right wings + arched window header in center
    c.hline(7, 22, 16, wod[3])
    c.hline(7, 22, 17, dwd[1])
    c.hline(41, 56, 16, wod[3])
    c.hline(41, 56, 17, dwd[1])
    c.hline(22, 41, 14, wod[4])      # central pass-through window lintel
    c.hline(22, 41, 15, dwd[1])

    # Full-height vertical cage bars on left (x=9, 13, 17) & right (x=45, 49, 53), plus window posts (x=21..22, x=41..42)
    for bx in (9, 13, 17, 45, 49, 53):
        c.vline(bx, 7, 26, wod[4])
        c.vline(bx + 1, 7, 26, dwd[2])
    for wx in (21, 41):
        c.vline(wx, 7, 26, ced[4])
        c.vline(wx + 1, 7, 26, dwd[2])
        c.px(wx, 14, cha[6])         # brass pin at pass-through frame

    # Short upper vertical cage bars above the central pass-through opening (x=25, 29, 33, 37, y=7..14)
    for sbx in (25, 29, 33, 37):
        c.vline(sbx, 7, 14, wod[4])
        c.vline(sbx + 1, 7, 14, dwd[2])

    # --- 3) Wide 3/4 Polished Appraisal Countertop & Pawn Props (x=2..61, y=26..32) ---
    c.rect(2, 26, 61, 32, dwd[0])
    c.rect(3, 26, 60, 30, wod[4])
    c.hline(3, 56, 26, ced[5])
    c.hline(2, 61, 31, ced[5])       # bright front counter edge
    c.hline(2, 61, 32, dwd[0])

    # Left on counter: Wooden soroban abacus (x=8..16, y=27..30)
    c.rect(8, 27, 16, 30, dwd[1])
    for ax in range(9, 16):
        c.px(ax, 28, yel[5] if ax % 2 == 1 else cha[6])
        c.px(ax, 29, cha[7] if ax % 3 != 0 else dwd[2])

    # Center pass-through window: Tied teal furoshiki collateral bundle with white pawn tag & gold coins (x=25..38)
    c.rect(26, 24, 33, 29, tea[2])
    c.rect(27, 24, 32, 27, tea[4])
    c.px(29, 23, tea[5])             # tied cloth ears at top of bundle
    c.px(30, 23, tea[4])
    c.rect(31, 26, 32, 29, whi[6])   # crisp white shichifuda pawn ticket
    c.px(31, 27, ink[1])
    # Two oval koban gold coins paid out beside the bundle (x=35..38, y=28..29)
    c.rect(35, 28, 37, 29, yel[5])
    c.px(37, 29, org[4])

    # Right on counter: Open shichiya pawn ledger & red seal stamp (x=45..55, y=26..30)
    c.rect(45, 26, 54, 30, nav[1])
    c.rect(46, 27, 49, 29, whi[6])
    c.rect(50, 27, 53, 29, crm[5])
    c.vline(47, 27, 29, ink[1])
    c.vline(51, 27, 29, ink[1])
    c.px(52, 29, red[3])

    # --- 4) Heavy Paneled Keyaki Counter Front & Base Feet (x=3..60, y=33..45) ---
    c.rect(3, 33, 60, 44, dwd[1])
    for px0, px1 in ((6, 17), (20, 30), (33, 43), (46, 57)):
        c.rect(px0, 34, px1, 41, dwd[0])
        c.rect(px0 + 1, 35, px1 - 1, 40, wod[2])
        c.hline(px0 + 1, px1 - 2, 35, wod[3])
        for vx in range(px0 + 3, px1 - 1, 3):
            c.vline(vx, 35, 40, dwd[2])
    c.hline(3, 60, 43, dwd[2])
    # Base floor cutouts leaving corner & center feet
    c.rect(10, 44, 26, 45, asp[0])
    c.rect(37, 44, 53, 45, asp[0])
    for fx0, fx1 in ((3, 9), (27, 36), (54, 60)):
        c.rect(fx0, 44, fx1, 45, dwd[1])
        c.hline(fx0 + 1, fx1 - 1, 45, kur[3])

    return c


# ---------------------------------------------------------------------------
# 6. se-w02-med-safe (3x2 = 48x32, Class A)
# 전당포 철판 보강 대형 보물 창고 궤짝
# Iron-plated dark oak merchant vault chest secured by heavy brass clasp and padlock.
# ---------------------------------------------------------------------------
def make_med_safe() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    asp = R["asphalt"]

    # Ground contact shadow beneath heavy merchant vault chest
    c.rect(3, 29, 44, 30, asp[0])
    c.hline(5, 42, 31, asp[1])

    # Forged iron side carrying bail handles on left (x=2..4) and right (x=43..45)
    c.rect(2, 17, 4, 22, kur[0])
    c.vline(2, 18, 21, stl[4])
    c.rect(43, 17, 45, 22, kur[0])
    c.vline(45, 18, 21, kur[3])

    # --- 1) Heavy Dark Oak Vault Chest Body (x=4..43, y=5..29) ---
    c.rect(4, 5, 43, 28, kur[0])

    # 3/4 Top Lid Plane (x=5..42, y=6..14)
    c.rect(5, 6, 42, 13, wod[2])
    for ty in range(6, 14):
        for tx in range(5, 43):
            if ty == 7:
                c.px(tx, ty, wod[4] if tx < 34 else wod[3])
            elif (tx + ty * 2) % 7 == 0:
                c.px(tx, ty, dwd[3])

    # Perimeter & transverse riveted black-iron armor bands across 3/4 top lid
    c.rect(5, 6, 42, 7, kur[2])
    c.hline(5, 38, 6, stl[4])        # sunlit top-left iron strap bevel
    c.rect(5, 13, 42, 14, kur[3])
    c.hline(5, 42, 14, stl[5])       # crisp front iron lid rim
    c.rect(5, 6, 7, 14, kur[2])
    c.vline(5, 6, 13, stl[4])
    c.rect(40, 6, 42, 14, kur[1])
    for sx0 in (14, 31):
        c.rect(sx0, 6, sx0 + 2, 14, kur[2])
        c.vline(sx0, 6, 13, kur[4])
        for ry in (7, 10, 13):
            c.px(sx0 + 1, ry, stl[6])  # bright steel rivets on top straps

    # Corner brass/steel rivets on lid corners
    for rx, ry in ((6, 7), (41, 7), (6, 13), (41, 13)):
        c.px(rx, ry, cha[7] if rx == 6 else cha[6])

    # --- 2) Front Iron-Bound Vault Face (x=5..42, y=15..28) ---
    c.hline(5, 42, 15, kur[0])       # deep lid overhang seam
    c.rect(5, 16, 42, 26, dwd[2])
    for fy in (18, 22, 25):
        c.hline(8, 39, fy, dwd[1])   # thick oak plank seams

    # Heavy iron front corner brackets, bottom skid plate & vertical strap bands
    c.rect(5, 16, 7, 28, kur[1])
    c.vline(5, 16, 27, kur[3])
    c.rect(40, 16, 42, 28, kur[1])
    c.rect(5, 26, 42, 28, kur[1])
    c.hline(5, 42, 26, kur[3])
    for sx0 in (14, 31):
        c.rect(sx0, 16, sx0 + 2, 28, kur[1])
        c.vline(sx0, 16, 27, kur[3])
        for ry in (17, 21, 25, 27):
            c.px(sx0 + 1, ry, stl[5])
    for ry in (17, 22, 27):
        c.px(6, ry, stl[5])
        c.px(41, ry, stl[4])

    # Recessed iron-shod block feet clearance at y=28..29
    c.rect(11, 28, 36, 29, asp[0])
    c.rect(4, 28, 10, 29, kur[1])
    c.hline(5, 9, 28, cha[6])
    c.rect(37, 28, 43, 29, kur[1])
    c.hline(38, 42, 28, cha[5])

    # --- 3) Central Ornate Engraved Brass Lock-Plate, Hinged Hasp & Heavy Edo Padlock ---
    # Sculpted golden-brass shield escutcheon (x=19..28, y=16..24)
    c.rect(19, 16, 28, 24, org[3])
    c.px(19, 24, dwd[2])
    c.px(28, 24, dwd[2])
    c.rect(20, 17, 27, 23, cha[6])
    c.hline(20, 26, 17, yel[5])
    c.vline(20, 17, 22, cha[7])
    # Four corner brass studs on escutcheon
    for bx, by in ((20, 17), (27, 17), (20, 23), (27, 23)):
        c.px(bx, by, yel[5] if bx == 20 else org[4])

    # Hinged vertical brass hasp strap descending from top lid (x=23..24, y=12..20)
    c.rect(23, 12, 24, 20, org[5])
    c.vline(23, 12, 19, yel[5])

    # Chunky horizontal Edo T-bar iron-and-brass padlock (x=21..26, y=21..25)
    c.rect(21, 21, 26, 25, kur[0])
    c.rect(22, 22, 25, 24, kur[3])
    c.hline(22, 25, 22, stl[5])      # top specular gleam on padlock cylinder
    c.rect(25, 22, 26, 24, yel[5])   # gleaming brass keyhole end-cap
    c.px(26, 23, org[4])

    return c


# ---------------------------------------------------------------------------
# 7. se-w02-med-jar (3x3 = 48x48, Class A)
# 약술·환약 보관 도자기·유리병 선반
# Apothecary timber shelf neatly lined with labeled ceramic medicine jars and tonic flasks.
# ---------------------------------------------------------------------------
def make_med_jar() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    whi = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    mid = R["midori"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    brk = R["brick"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow beneath apothecary bottle shelf
    c.rect(3, 45, 44, 46, asp[0])
    c.hline(5, 42, 47, asp[1])

    # --- 1) Tall 3-Tier Cedar & Keyaki Apothecary Shelf Frame (x=3..44, y=4..45) ---
    c.rect(4, 5, 43, 44, dwd[0])

    # 3/4 Top Crown Plank (x=3..44, y=4..8)
    c.rect(3, 4, 44, 8, dwd[0])
    c.rect(4, 5, 43, 7, wod[4])
    c.hline(4, 39, 5, ced[5])
    c.hline(3, 44, 8, ced[5])

    # Small blue-and-white ginger jar & rolled herbal scroll atop crown shelf (y=1..6)
    c.rect(14, 2, 18, 5, whi[6])
    c.hline(15, 17, 1, red[3])
    c.hline(14, 18, 3, blu[3])
    c.px(18, 4, crm[4])
    c.rect(24, 4, 32, 6, yel[4])
    c.hline(24, 31, 4, crm[6])
    c.vline(28, 4, 6, red[3])        # red scroll ribbon

    # Shadowed vertical-planked timber backboard (x=7..40, y=9..42)
    c.rect(7, 9, 40, 42, dwd[1])
    for bx in range(12, 40, 6):
        c.vline(bx, 9, 42, dwd[0])

    # Left & right upright posts (x=4..6 and x=41..43, y=8..45)
    for px0 in (4, 41):
        c.rect(px0, 8, px0 + 2, 45, dwd[0])
        c.vline(px0 + 1, 9, 44, wod[4] if px0 == 4 else wod[3])
        c.vline(px0, 9, 44, ced[4] if px0 == 4 else dwd[2])

    # Three 3/4 wooden shelf ledges (y=18..20, y=30..32, y=42..44)
    for sy in (18, 30, 42):
        c.hline(7, 40, sy, ced[4])       # visible 3/4 shelf top strip
        c.hline(5, 42, sy + 1, wod[4])   # front shelf bullnose
        c.hline(5, 42, sy + 2, dwd[0])   # under-shelf shadow
    # Open floor arch under bottom rail (x=9..38, y=45)
    c.rect(9, 45, 38, 45, asp[0])

    # --- 2) Upper Shelf (y=10..18): 4 Blue-and-White Porcelain Pill Jars (Yakuko) ---
    for j_idx, jx in enumerate((8, 16, 25, 33)):
        # Crimson cloth-wrapped cork stopper
        c.rect(jx + 1, 10, jx + 4, 11, red[4] if j_idx % 2 == 0 else red[3])
        c.hline(jx + 1, jx + 4, 12, cha[6])
        # Plump glazed white porcelain body with cobalt-blue karakusa band
        c.rect(jx, 13, jx + 5, 17, whi[6])
        c.vline(jx + 5, 13, 17, crm[4])
        c.hline(jx, jx + 5, 13, blu[3])
        c.hline(jx, jx + 5, 17, blu[2])
        c.px(jx + 1, 14, whi[6])
        # Vertical paper pill-name label with ink kanji mark
        c.rect(jx + 2, 14, jx + 3, 16, kin[5])
        c.px(jx + 2, 15, ink[1])

    # --- 3) Middle Shelf (y=21..30): Edo Biidoro Blown-Glass Tonic Flasks & Stoneware Bottles ---
    # Two translucent cyan-glass biidoro flasks glowing with golden ginseng & ruby viper tonic (x=8..14, x=16..22)
    for f_idx, fx in enumerate((8, 16)):
        liq_hi = org[5] if f_idx == 0 else red[4]
        liq_md = org[4] if f_idx == 0 else red[3]
        liq_lo = cha[4] if f_idx == 0 else red[1]
        # Cork & narrow glass neck (y=21..24)
        c.hline(fx + 2, fx + 3, 21, cha[6])
        c.rect(fx + 2, 22, fx + 3, 24, gls[5])
        c.px(fx + 1, 23, whi[6])     # tied neck tag
        # Globular blown-glass flask belly (x=fx..fx+5, y=25..29)
        c.rect(fx, 25, fx + 5, 29, gls[3])
        c.hline(fx + 1, fx + 4, 25, gls[5])
        c.px(fx + 1, 25, whi[6])     # crisp glass specular highlight
        # Glowing medicinal tonic inside lower belly (y=27..29)
        c.rect(fx + 1, 27, fx + 4, 29, liq_md)
        c.px(fx + 1, 27, liq_hi)
        c.vline(fx + 4, 27, 29, liq_lo)

    # Two square-shouldered dark glazed stoneware apothecary jugs (x=25..31, x=33..39)
    for sx in (25, 33):
        c.hline(sx + 2, sx + 3, 21, yel[4])  # wooden stopper
        c.hline(sx + 1, sx + 4, 22, brk[3])
        c.rect(sx, 23, sx + 5, 29, brk[2] if sx == 25 else cha[3])
        c.vline(sx, 23, 29, brk[4] if sx == 25 else cha[5])
        c.vline(sx + 5, 23, 29, dwd[1])
        # Crisp white diamond/square paper apothecary label
        c.rect(sx + 1, 25, sx + 4, 28, whi[6])
        c.px(sx + 2, 26, ink[0])
        c.px(sx + 3, 27, red[3])

    # --- 4) Bottom Shelf (y=33..42): 3 Large Glazed Tsubo Medicinal Liquor Crocks ---
    crocks = [
        (8, mid[6], mid[4], mid[2]),     # Celadon-green glaze crock
        (19, crm[6], crm[5], kin[2]),    # Shigaraki cream-ash stoneware crock
        (31, blu[4], blu[2], nav[1]),    # Deep Arita indigo glaze crock
    ]
    for cx0, c_hi, c_md, c_lo in crocks:
        # Tied oil-paper lid cover & crimson cord (y=33..35)
        c.hline(cx0 + 2, cx0 + 6, 33, yel[5])
        c.hline(cx0 + 1, cx0 + 7, 34, cha[6])
        c.hline(cx0 + 1, cx0 + 7, 35, red[3])
        # Wide-shouldered ceramic tsubo crock body (x=cx0..cx0+8, y=36..41)
        c.rect(cx0, 36, cx0 + 8, 41, c_md)
        c.rect(cx0 + 1, 36, cx0 + 3, 40, c_hi)
        c.px(cx0 + 1, 36, whi[6])
        c.vline(cx0 + 7, 36, 41, c_lo)
        c.vline(cx0 + 8, 37, 41, dwd[1])
        c.px(cx0, 36, dwd[1])
        c.px(cx0 + 8, 36, dwd[1])
        # Bold vertical white paper label with ink characters
        c.rect(cx0 + 3, 37, cx0 + 5, 40, whi[6])
        c.vline(cx0 + 4, 37, 39, ink[0])
        c.px(cx0 + 4, 40, red[3])

    return c


# ---------------------------------------------------------------------------
# 8. se-w02-med-pot (2x2 = 32x32, Class A)
# 탕약 달이는 흙 화덕·도자기 약탕기
# Small clay charcoal brazier simmering a spouted earthenware herbal medicine kettle.
# ---------------------------------------------------------------------------
def make_med_pot() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    kur = R["kuro"]
    stl = R["steel"]
    stn = R["stone"]
    ear = R["earth"]
    sol = R["soil"]
    brk = R["brick"]
    aka = R["aka"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    crm = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow beneath fireproof stone hearth tile
    c.rect(3, 29, 28, 30, asp[0])
    c.hline(5, 26, 31, asp[1])

    # --- 1) 3/4 Fireproof Granite Hearth Base Slab & Iron Hibashi Tongs (x=4..27, y=23..29) ---
    c.rect(4, 23, 27, 29, stn[0])
    c.rect(5, 24, 26, 27, stn[3])
    c.hline(5, 24, 24, stn[5])       # sunlit top-left stone bevel
    c.vline(5, 24, 27, stn[4])
    c.hline(5, 26, 28, stn[1])       # stone slab front thickness

    # Pair of slender iron hibashi charcoal tongs resting on right edge of stone slab (x=23..26, y=24..27)
    c.line(23, 24, 26, 27, stl[4])
    c.line(24, 24, 26, 26, kur[2])

    # --- 2) Clay Shichirin / Konro Charcoal Brazier (x=8..22, y=16..27) ---
    # Brazier contact shadow on stone slab
    c.hline(9, 22, 27, stn[1])
    # Tapered buff-clay shichirin stove body
    c.rect(8, 16, 22, 25, sol[1])
    c.rect(9, 17, 21, 26, ear[3])
    c.rect(9, 17, 13, 25, ear[5])    # top-left sunlit warm clay curvature
    c.vline(10, 18, 25, crm[4])
    c.rect(19, 17, 21, 25, ear[1])   # right shaded clay side
    # Black-iron reinforcing hoop bands & side lug handles
    c.hline(8, 22, 17, kur[2])
    c.px(7, 19, kur[2])
    c.px(23, 19, kur[1])
    c.hline(9, 21, 26, kur[1])

    # Glowing charcoal firebed glimpsed at top grate under the kettle (x=10..20, y=15..16)
    c.hline(9, 21, 16, kur[1])
    for gx in range(11, 20):
        c.px(gx, 16, org[5] if gx % 2 == 0 else red[3])

    # Front rectangular air-draft window glowing vividly with live burning coals (x=13..18, y=21..25)
    c.rect(13, 21, 18, 25, kur[0])
    c.rect(14, 22, 17, 24, red[3])
    c.px(15, 23, yel[5])             # white-hot amber charcoal core
    c.px(16, 23, org[5])
    c.px(14, 24, org[4])
    c.px(17, 22, org[4])

    # --- 3) Simmering Spouted Earthenware Herbal Medicine Kettle (Yakutogi, x=4..23, y=2..16) ---
    # Arched woven rattan/bamboo bail handle rising above lid (x=10..20, y=3..9)
    handle_arc = [
        (13, 3, yel[5]), (14, 3, yel[5]), (15, 3, cha[7]), (16, 3, cha[7]), (17, 3, cha[6]),
        (11, 4, cha[7]), (12, 4, yel[5]), (18, 4, cha[6]), (19, 4, cha[5]),
        (11, 5, cha[6]), (19, 5, cha[5]),
        (10, 6, cha[6]), (20, 6, cha[4]),
        (10, 7, dwd[1]), (20, 7, dwd[1]),  # dark rattan tie wraps at clay lugs
        (10, 8, brk[3]), (20, 8, brk[2]),
    ]
    for hx, hy, hc in handle_arc:
        c.px(hx, hy, hc)

    # Squat rounded glazed terracotta-brown herbal kettle body (x=9..21, y=8..15)
    c.ellipse(15.0, 12.0, 6.2, 3.8, dwd[0])
    c.ellipse(15.0, 12.0, 5.3, 3.0, brk[2])
    # Warm glazed top-left highlight sheen on rounded pot belly
    c.rect(11, 10, 15, 13, brk[4])
    c.px(11, 10, aka[6])
    c.px(12, 10, aka[5])
    c.px(11, 11, aka[5])
    c.vline(19, 10, 14, brk[1])

    # 3/4 Circular inset ceramic lid & central knob (x=12..18, y=7..9)
    c.hline(12, 18, 8, cha[5])
    c.hline(12, 18, 9, dwd[1])
    c.hline(13, 17, 8, aka[5])
    c.rect(14, 6, 16, 7, cha[7])     # round ceramic lid knob
    c.px(16, 7, org[4])

    # Left-angled tapered earthenware pouring spout (x=5..10, y=9..13)
    spout_px = [
        (5, 9, dwd[0]), (6, 9, aka[5]), (7, 10, aka[5]), (8, 10, brk[4]),
        (6, 10, brk[4]), (7, 11, brk[3]), (8, 11, brk[3]), (9, 11, brk[3]),
        (7, 12, dwd[1]), (8, 12, brk[1]), (9, 12, brk[2]), (10, 12, brk[2]),
    ]
    for sx, sy, sc in spout_px:
        c.px(sx, sy, sc)

    # Crisp binary-alpha white herbal steam puffs rising from simmering spout (x=3..6, y=2..7)
    for wx, wy, wc in (
        (4, 7, whi[6]), (5, 7, cwh[4]),
        (3, 5, whi[6]), (4, 5, whi[5]),
        (5, 3, whi[6]), (4, 2, cwh[4]),
    ):
        c.px(wx, wy, wc)

    return c


# ---------------------------------------------------------------------------
# 9. se-w02-med-sign (2x3 = 32x48, Class A)
# 약방·환전상 나무 간판(약봉지 모양 조형)
# Carved Edo apothecary hanging wooden signboard with bold black calligraphy.
# ---------------------------------------------------------------------------
def make_med_sign() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    stl = R["steel"]
    stn = R["stone"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]
    kin = R["kinari"]
    whi = R["white"]
    red = R["red"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow beneath freestanding kanban post & beneath hanging sign
    c.rect(15, 45, 29, 46, asp[0])
    c.hline(17, 27, 47, asp[1])
    c.hline(6, 18, 45, asp[1])

    # --- 1) Weighted Stone-and-Timber Post Base & Upright Keyaki Pillar (x=16..28, y=4..45) ---
    # Heavy 3/4 timber sleeper foot & grey granite ballast stone on right (x=16..28, y=39..45)
    c.rect(16, 41, 28, 45, dwd[0])
    c.rect(17, 42, 27, 44, wod[3])
    c.hline(17, 26, 42, ced[4])
    # Granite ballast block resting across base foot (x=17..21, y=39..42)
    c.rect(17, 39, 21, 42, stn[1])
    c.rect(18, 39, 20, 41, stn[4])
    c.px(18, 39, stn[5])

    # Diagonal mortised timber knee-brace (x=19..22, y=35..41)
    c.line(22, 35, 19, 41, wod[3])
    c.line(22, 36, 20, 41, dwd[2])

    # Tall upright keyaki post (x=22..25, y=5..44)
    c.rect(22, 5, 25, 44, dwd[0])
    c.vline(23, 6, 43, ced[4])       # sunlit left post face
    c.vline(24, 6, 43, wod[2])       # front-right post face
    for iy in (15, 28, 38):
        c.hline(22, 25, iy, kur[2])  # iron post bands

    # --- 2) Cantilever Cross-Arm & Pitched Ibushi-Kawara Rain Rooflet (x=3..28, y=2..9) ---
    # Horizontal cantilever hanging arm (x=4..26, y=6..8) + iron scroll brace
    c.rect(4, 6, 26, 8, dwd[0])
    c.hline(5, 25, 7, wod[3])
    c.line(19, 8, 22, 12, kur[2])
    c.px(20, 10, kur[4])

    # Pitched 3/4 mini kawara tile rooflet protecting the signboard (x=3..28, y=2..6)
    c.hline(5, 26, 2, kaw[1])
    c.hline(5, 25, 3, ibu[6])        # gleaming ridge tile
    for rx in range(4, 28):
        rib = (rx % 3 == 0)
        c.px(rx, 4, ibu[5] if rib else kaw[3])
        c.px(rx, 5, ibu[4] if rib else kaw[2])
    c.px(4, 3, whi[6])               # white shikkui ridge end-cap dot
    c.hline(3, 28, 6, kaw[1])

    # Twin iron hanging chains suspending the carved signboard (x=8 and x=16, y=8..11)
    for cx_h in (8, 16):
        c.vline(cx_h, 8, 11, stl[4])
        c.px(cx_h + 1, 9, kur[1])

    # --- 3) Carved 3D Medicine-Pouch Wooden Kanban Signboard (x=4..20, y=11..35) ---
    # Iconic Edo apothecary folded kusuri-bukuro (pentagonal origami pouch) carved wood plaque
    # Top tapered folded peak (y=11..15)
    peak_spans = [(11, 9, 15), (12, 7, 17), (13, 6, 18), (14, 5, 19), (15, 4, 20)]
    for py, px0, px1 in peak_spans:
        c.hline(px0, px1, py, dwd[0])
        if py >= 12:
            c.hline(px0 + 1, px1 - 2, py, crm[6] if py < 14 else kin[5])
            c.px(px1 - 1, py, wod[2])  # 3/4 right plank thickness!

    # Lower rectangular carved hinoki signboard body (x=4..20, y=16..35)
    c.rect(4, 16, 20, 35, dwd[0])
    # 3/4 Right vertical plank thickness edge (x=19..20)
    c.vline(19, 15, 34, wod[2])
    c.vline(20, 15, 34, dwd[0])
    # Warm carved hinoki wood face (x=5..18, y=16..34)
    c.rect(5, 16, 18, 34, kin[5])
    c.vline(5, 15, 34, whi[6])       # sunlit left carved bevel
    c.vline(18, 16, 34, kin[3])

    # Brass kanagu corner fittings on signboard corners
    for bx, by in ((4, 15), (18, 15), (4, 34), (18, 34)):
        c.px(bx, by, cha[7])
        c.px(bx + 1, by, org[4])

    # Sculpted origami medicine-packet diagonal fold creases & red apothecary hanko seal (y=14..19)
    c.line(5, 15, 11, 18, kin[2])
    c.line(18, 15, 12, 18, kin[2])
    c.rect(11, 16, 12, 18, red[3])   # crimson apothecary crest seal
    c.px(11, 16, red[4])

    # Bold black sumi-ink calligraphy strokes ("Kusuri" / 薬 motif) down center (x=8..15, y=20..32)
    calligraphy_px = [
        # Top grass-crown stroke (艹)
        (8, 21, ink[0]), (9, 21, ink[0]), (10, 21, ink[0]), (11, 21, ink[0]),
        (12, 21, ink[0]), (13, 21, ink[0]), (14, 21, ink[0]), (15, 21, ink[0]),
        (9, 20, ink[0]), (14, 20, ink[0]), (9, 22, ink[1]), (14, 22, ink[1]),
        # Middle central character box & side strokes
        (10, 24, ink[0]), (11, 24, ink[0]), (12, 24, ink[0]), (13, 24, ink[0]),
        (10, 25, ink[0]), (13, 25, ink[0]),
        (10, 26, ink[0]), (11, 26, ink[0]), (12, 26, ink[0]), (13, 26, ink[0]),
        (8, 25, ink[0]), (15, 25, ink[0]),
        # Lower tree-radical cross & sweeping brushstrokes (木)
        (8, 28, ink[0]), (9, 28, ink[0]), (10, 28, ink[0]), (11, 28, ink[0]),
        (12, 28, ink[0]), (13, 28, ink[0]), (14, 28, ink[0]), (15, 28, ink[0]),
        (11, 27, ink[0]), (12, 27, ink[1]),
        (11, 29, ink[0]), (11, 30, ink[0]), (11, 31, ink[0]), (11, 32, ink[0]),
        (10, 30, ink[0]), (9, 31, ink[0]), (8, 32, ink[1]),
        (13, 30, ink[0]), (14, 31, ink[0]), (15, 32, ink[1]),
    ]
    for kx, ky, kc in calligraphy_px:
        c.px(kx, ky, kc)

    # --- 4) Suspended Oval Golden Koban Ryogae Tag Underneath Signboard (x=8..15, y=36..41) ---
    c.px(9, 36, cha[6])
    c.px(14, 36, cha[6])
    c.rect(8, 37, 15, 41, org[3])
    c.px(8, 37, None)
    c.px(15, 37, None)
    c.px(8, 41, None)
    c.px(15, 41, None)
    c.rect(9, 38, 14, 40, yel[5])
    c.hline(9, 14, 39, cha[7])
    c.px(11, 39, ink[0])             # stamped ryo crest on suspended gold koban plaque
    c.px(12, 39, org[4])

    return c


# ---------------------------------------------------------------------------
# 10. se-w02-med-mat (3x2 = 48x32, Class C, decal=True)
# 점포 앞 닳은 마루·고자 돗자리(바닥)
# Walkable worn golden woven rush shop mat bordered with dark indigo trim.
# ---------------------------------------------------------------------------
def make_med_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    nav = R["navy"]
    blu = R["blue"]
    yel = R["yellow"]
    cha = R["cha"]
    ear = R["earth"]

    # Class C flat walkable floor decal: NO external drop shadow, calm figure-ground contrast!
    # Outer dark-indigo cotton cloth border (heri) inside x=1..46, y=1..30
    c.rect(1, 1, 46, 30, nav[1])
    c.px(1, 1, None)
    c.px(46, 1, None)
    c.px(1, 30, None)
    c.px(46, 30, None)

    # --- 1) Worn Golden Woven Igusa Rush Field (Goza, x=4..43, y=4..27) ---
    for y in range(4, 28):
        for x in range(4, 44):
            # Subtle central customer foot-traffic wear zone (x=15..32, y=11..24)
            dx_c = abs(x - 23.5) / 11.0
            dy_c = abs(y - 18.0) / 8.5
            in_worn = (dx_c * dx_c + dy_c * dy_c) <= 1.0

            # Vertical warp-thread stitch lines every 10px (x=13, 23, 33)
            if x in (13, 23, 33):
                col = ear[3] if y % 2 == 0 else cha[5]
            elif in_worn:
                # Gently sun-faded & foot-polished golden-buff rush weave
                if y % 2 == 0:
                    col = yel[4] if (x + y) % 5 != 0 else cha[7]
                else:
                    col = cha[6] if (x * 3 + y) % 4 != 0 else ear[5]
            else:
                # Rich golden woven rush reed courses
                if y == 4:
                    col = yel[4] if x % 3 != 0 else cha[6]
                elif y == 27:
                    col = cha[5]
                elif y % 2 == 0:
                    col = cha[6] if (x + y * 2) % 4 != 0 else yel[3]
                else:
                    col = yel[3] if (x * 2 + y) % 5 != 0 else ear[4]
            c.px(x, y, col)

    # Two subtle frayed reed-wear spots near the front entrance edge (calm 1-step tone shift)
    for fx, fy in ((20, 26), (21, 27), (26, 27), (27, 26)):
        c.px(fx, fy, yel[4])

    # --- 2) Dark Indigo Woven Cotton Trim Borders (Heri, 3px wide all around) ---
    # Top (y=1..3) and Bottom (y=28..30) horizontal indigo cloth hems
    for y_top, y_bot in ((1, 3), (28, 30)):
        is_front = (y_top == 28)
        for x in range(2, 46):
            worn_front = is_front and (17 <= x <= 30)
            base_nav = nav[2] if worn_front else nav[1]
            mid_nav = nav[3] if worn_front else nav[2]
            for yy in range(y_top, y_bot + 1):
                if yy in (y_top, y_bot):
                    c.px(x, yy, base_nav)
                else:
                    # Subtle repeating merchant geometric stitch motif along indigo ribbon
                    m = (x - 3) % 6
                    if m == 2:
                        c.px(x, yy, cha[5] if not worn_front else yel[3])
                    elif m in (1, 3):
                        c.px(x, yy, blu[2] if not worn_front else nav[3])
                    else:
                        c.px(x, yy, mid_nav)

    # Left (x=1..3) and Right (x=44..46) vertical indigo cloth hems
    for y in range(2, 30):
        m = (y - 3) % 6
        stitch_col = cha[5] if m == 2 else (blu[2] if m in (1, 3) else nav[2])
        c.px(1, y, nav[1])
        c.px(2, y, stitch_col)
        c.px(3, y, nav[1])
        c.px(44, y, nav[1])
        c.px(45, y, stitch_col)
        c.px(46, y, nav[1])

    # Mitered indigo corner squares
    for cx0, cy0 in ((2, 2), (44, 2), (2, 28), (44, 28)):
        c.px(cx0, cy0, cha[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w02-med-cab", 4, 3, "Class A", make_med_cab),
    ("se-w02-med-cnt", 4, 2, "Class A", make_med_cnt),
    ("se-w02-med-grnd", 2, 2, "Class A", make_med_grnd),
    ("se-w02-med-dry", 3, 2, "Class A", make_med_dry),
    ("se-w02-med-cage", 4, 3, "Class A", make_med_cage),
    ("se-w02-med-safe", 3, 2, "Class A", make_med_safe),
    ("se-w02-med-jar", 3, 3, "Class A", make_med_jar),
    ("se-w02-med-pot", 2, 2, "Class A", make_med_pot),
    ("se-w02-med-sign", 2, 3, "Class A", make_med_sign),
    ("se-w02-med-mat", 3, 2, "Class C (decal)", make_med_mat),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se02_jokamachi_inn_market - Batch se02_b07 Edo Apothecary, Pawnshop & Ryogae (4x QA + 1x | sengoku-edo.json)",
        fill=(238, 234, 228, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 28, 38, 255),
            outline=(76, 66, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (48, 44, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 54, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(78, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(78, 72, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(108, 96, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 40, 54, 255),
            outline=(104, 94, 118, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(242, 238, 232, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(176, 166, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verification: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
