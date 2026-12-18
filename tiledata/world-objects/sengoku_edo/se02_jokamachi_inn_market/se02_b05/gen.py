#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se02_b05.

World: sengoku_edo / Category: se02_jokamachi_inn_market / Batch: se02_b05
Title: 에도 여관(하타고)·고급 료칸 객실·접수처 (10)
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
# 1. se-w02-inn-desk (4x2 = 64x32, Class A)
# 여관 접수 카운터(초바)·객실 나무 열쇠판
# Traditional Edo inn reception desk with lattice divider, guest ledger, and hanging wooden room keys.
# ---------------------------------------------------------------------------
def make_inn_desk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    kur = R["kuro"]
    ink = R["ink"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    nav = R["navy"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath choba reception counter
    c.rect(3, 29, 60, 30, asp[0])
    c.hline(6, 57, 31, asp[1])

    # --- 1) Rear Raised Wooden Room-Key Pegboard (x=33..59, y=1..14) ---
    # Twin upright posts holding key board above counter back
    c.rect(34, 2, 36, 15, dwd[1])
    c.rect(56, 2, 58, 15, dwd[0])
    # Framed dark-cedar pegboard panel (x=33..59, y=1..13)
    c.rect(33, 1, 59, 13, dwd[0])
    c.hline(34, 58, 1, cha[4])       # 3/4 top edge bevel of key-rack board
    c.hline(34, 58, 2, dwd[3])
    c.rect(35, 3, 57, 12, dwd[2])
    c.vline(35, 3, 12, dwd[1])
    c.hline(35, 57, 3, dwd[1])

    # Two neat horizontal rows of hanging pale hinoki room-key tags (kifuda)
    # Row 1 (y=3..7) and Row 2 (y=8..12), 5 pegs per row (one peg occupied/checked-out for realism)
    peg_xs = (37, 41, 45, 49, 53)
    for r_idx, py in enumerate((3, 8)):
        for p_idx, px0 in enumerate(peg_xs):
            # Brass peg hook
            c.px(px0 + 1, py, org[5])
            if (r_idx, p_idx) == (1, 2):
                # Checked-out room slot: empty brass peg + dark key shadow imprint
                c.rect(px0, py + 1, px0 + 2, py + 3, dwd[1])
                continue
            # Red braided cord loop + pale hinoki wooden room plaque (3x4 px)
            c.px(px0 + 1, py + 1, red[3])
            c.rect(px0, py + 1, px0 + 2, py + 4, cha[7] if p_idx % 2 == 0 else yel[5])
            c.px(px0, py + 1, yel[5])
            c.px(px0 + 2, py + 4, cha[5])
            # Tiny dark ink kanji room character on wooden tag
            c.px(px0 + 1, py + 2, ink[0])
            c.px(px0 + 1, py + 3, ink[1] if (p_idx + r_idx) % 2 == 0 else red[2])

    # --- 2) Left Choba-Goshi Lattice Divider Screen (x=4..31, y=4..15) ---
    # L-shaped protective choba lattice rail along rear-left & left wing of counter
    c.rect(4, 4, 31, 6, dwd[1])
    c.hline(5, 30, 4, cha[6])        # sunlit top cap rail of choba lattice
    c.hline(5, 30, 5, cha[4])
    c.rect(4, 12, 31, 13, dwd[2])    # lower lattice sill
    # Crisp vertical cedar lattice bars with dark interior shadow gaps
    c.rect(5, 6, 30, 11, dwd[0])
    for lx in range(6, 30, 3):
        c.vline(lx, 6, 11, cha[5] if lx < 20 else cha[4])
        c.vline(lx + 1, 6, 11, wod[3])
    # Left end corner post & side return wing (x=4..6, y=4..18)
    c.rect(4, 5, 6, 18, dwd[1])
    c.vline(5, 5, 17, cha[5])

    # --- 3) Broad 3/4 Polished Hinoki/Cedar Reception Counter Top Plane (x=3..60, y=13..20) ---
    c.rect(3, 13, 60, 20, dwd[1])
    c.rect(4, 13, 59, 19, cha[5])
    # Sunlit top-left counter arris & warm cedar woodgrain streaks
    c.hline(4, 58, 13, cha[7])
    c.vline(4, 13, 19, cha[6])
    for gy in (15, 17):
        for gx in range(6, 58):
            if (gx + gy * 3) % 7 in (0, 1):
                c.px(gx, gy, cha[6])
            elif (gx * 2 + gy) % 11 == 0:
                c.px(gx, gy, cha[4])
    # Crisp sunlit front lip bevel of counter top (y=19..20)
    c.hline(4, 59, 19, cha[7])
    c.hline(3, 60, 20, dwd[2])

    # --- 4) Desktop Props: Open Yadocho Guest Ledger, Suzuri Ink Box, Soroban & Key Tag ---
    # Open Edo thread-bound guest register (yadocho, x=11..23, y=14..18)
    c.rect(11, 14, 23, 18, nav[1])   # dark indigo cloth cover rim
    c.rect(12, 14, 16, 17, whi[6])   # left open washi page
    c.rect(18, 14, 22, 17, crm[6])   # right open washi page
    c.vline(17, 14, 18, nav[2])      # center spine crease
    # Vertical brush ink entries & red hanko inn stamp
    for bx in (13, 15, 19, 21):
        c.vline(bx, 15, 16, ink[1])
    c.px(14, 16, red[3])             # vermilion guest seal

    # Black-lacquer suzuri-bako inkstone tray & upright brush (x=25..30, y=14..18)
    c.rect(25, 15, 29, 18, kur[0])
    c.rect(26, 15, 28, 17, kur[2])
    c.px(27, 16, kur[0])             # wet sumi ink well
    # Upright bamboo calligraphy brush in small porcelain stand (x=30, y=11..17)
    c.px(30, 17, whi[5])
    c.vline(30, 12, 16, cha[6])
    c.px(30, 11, ink[0])

    # Wooden Soroban Abacus (x=34..43, y=15..18)
    c.rect(34, 15, 43, 18, dwd[1])
    for ax in range(35, 43):
        c.px(ax, 16, yel[5] if ax % 2 == 1 else org[4])
        c.px(ax, 17, cha[6] if ax % 2 == 0 else yel[4])

    # Fresh room-key plaque & small brass call bell ready for arriving guest (x=47..55, y=15..18)
    c.rect(47, 15, 50, 17, cha[7])
    c.px(48, 16, ink[0])
    c.px(46, 16, red[3])             # red key cord
    # Brass counter bell (x=53..55, y=15..17)
    c.rect(53, 16, 55, 17, org[4])
    c.px(54, 15, yel[5])
    c.px(54, 16, cha[7])

    # --- 5) Front 3/4 Architectural Cedar Panel & Lattice Skirt (x=4..59, y=21..29) ---
    c.rect(4, 21, 59, 29, dwd[0])
    # Heavy corner & center stiles
    for sx in (4, 5, 21, 22, 41, 42, 58, 59):
        c.vline(sx, 21, 29, dwd[2] if sx % 2 == 0 else dwd[1])
    # Three recessed warm hinoki wainscot bays with vertical fluted slats
    for bx0, bx1 in ((6, 20), (23, 40), (43, 57)):
        c.rect(bx0, 22, bx1, 27, wod[3])
        c.hline(bx0, bx1, 22, dwd[1])  # top overhang cast shadow under counter lip
        for vx in range(bx0 + 1, bx1, 2):
            c.vline(vx, 23, 27, cha[4] if vx < 40 else wod[4])
        c.hline(bx0, bx1, 28, dwd[2])  # bottom base rail
    # Brass corner reinforcement plates
    for kx, ky in ((5, 21), (58, 21), (5, 28), (58, 28)):
        c.px(kx, ky, cha[6])

    return c


# ---------------------------------------------------------------------------
# 2. se-w02-inn-shoe (3x3 = 48x48, Class A)
# 여관 현관 나막신·짚신 보관 목재 신발장
# Wooden inn genkan shoe cubby neatly lined with wooden geta sandals and cloth slippers.
# ---------------------------------------------------------------------------
def make_inn_shoe() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    nav = R["navy"]
    blu = R["blue"]
    mid = R["midori"]
    fol = R["foliage"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath genkan shoe cubby cabinet
    c.rect(3, 44, 44, 46, asp[0])
    c.hline(5, 42, 47, asp[1])

    # --- 1) 3/4 Top Plane of Getabako Cabinet (x=4..43, y=8..14) ---
    c.rect(4, 8, 43, 44, dwd[0])
    c.rect(5, 8, 42, 13, cha[5])
    c.hline(5, 41, 8, cha[7])        # sunlit top-left rear edge
    c.vline(5, 8, 13, cha[6])
    for gx in range(7, 41, 4):
        c.hline(gx, gx + 2, 10, cha[6])
        c.hline(gx + 1, gx + 3, 12, cha[4])
    c.hline(4, 43, 13, cha[7])       # crisp front top edge arris
    c.hline(4, 43, 14, dwd[2])

    # Welcoming Genkan Top Props: Folded Guest Towel Tray (left) & Celadon Plum Vase (right)
    # Bamboo tray with rolled white & indigo foot-towels (oshibori/ashi-fuki, x=8..19, y=5..11)
    c.rect(8, 8, 19, 11, dwd[2])
    c.rect(9, 8, 18, 10, cha[4])
    # Rolled clean white & indigo towels
    c.rect(10, 6, 13, 9, whi[6])
    c.hline(10, 13, 9, crm[4])
    c.rect(14, 6, 17, 9, nav[3])
    c.hline(14, 17, 6, blu[4])

    # Small celadon green porcelain vase with red winter-plum sprig (x=32..38, y=2..11)
    c.ellipse(34.5, 9.0, 2.5, 2.2, mid[4])
    c.px(33, 8, mid[6])
    c.rect(34, 6, 35, 7, mid[5])
    # Branch & red ume plum blossoms
    c.line(34, 5, 32, 2, dwd[2])
    c.line(35, 5, 38, 3, dwd[2])
    for bx, by, bc in ((32, 2, red[4]), (33, 3, red[3]), (37, 2, red[5]), (38, 3, red[3]), (35, 3, fol[4])):
        c.px(bx, by, bc)

    # --- 2) Front 4x3 Open Wooden Shoe Cubby Grid (x=4..43, y=15..42) ---
    # Outer vertical stiles & horizontal shelf planks
    c.rect(4, 15, 5, 43, dwd[2])
    c.rect(42, 15, 43, 43, dwd[1])
    c.vline(4, 15, 43, cha[4])

    col_ranges = ((6, 13), (15, 22), (24, 31), (33, 41))
    row_ranges = ((15, 22), (24, 31), (33, 40))

    # Vertical wooden dividers between the 4 columns
    for vx in (14, 23, 32):
        c.vline(vx, 15, 41, cha[4])
    # Horizontal shelf planks between the 3 tiers + bottom sill
    for hy in (23, 32, 41):
        c.hline(5, 42, hy, cha[5])
        c.hline(6, 41, hy, cha[6])   # sunlit front edge of each shelf plank!
    c.hline(4, 43, 42, dwd[1])

    # Cutout arched toe-kick space at bottom center leaving sturdy corner & center feet (y=43..44)
    for gx0, gx1 in ((9, 20), (27, 38)):
        c.rect(gx0, 43, gx1, 44, asp[0])

    # --- 3) Populate Cubbies with Numbered Wooden Plaques, Slippers, Geta & Straw Waraji ---
    for r_i, (ry0, ry1) in enumerate(row_ranges):
        for c_i, (cx0, cx1) in enumerate(col_ranges):
            # Deep shadowed cubby interior
            c.rect(cx0, ry0, cx1, ry1, dwd[0])
            c.hline(cx0, cx1, ry0, dwd[1])
            c.hline(cx0, cx1, ry1, wod[2])  # lit floor inside cubby

            # Tiny pale wooden room-number label centered on top rim of each cubby
            mid_x = (cx0 + cx1) // 2
            c.hline(mid_x - 1, mid_x, ry0, cha[7])

            # Leave 1 cubby empty (row 1, col 2) to highlight crisp architectural cubby depth
            if (r_i, c_i) == (1, 2):
                continue

            if r_i == 0:
                # Tier 1: Cozy cloth ryokan guest slippers (crimson & indigo pairs)
                sc_hi = red[4] if c_i % 2 == 0 else blu[4]
                sc_lo = red[2] if c_i % 2 == 0 else nav[2]
                for sx in (cx0 + 1, cx0 + 4):
                    c.rect(sx, ry1 - 3, sx + 2, ry1 - 1, sc_lo)
                    c.hline(sx, sx + 2, ry1 - 3, sc_hi)
                    c.px(sx + 1, ry1 - 2, whi[5])  # inner slipper insole glimpse
            elif r_i == 1:
                # Tier 2: Traditional wooden two-tooth Edo geta clogs with V-shaped hanao straps
                strap_c = red[3] if c_i == 0 else (nav[3] if c_i == 1 else org[4])
                for sx in (cx0 + 1, cx0 + 4):
                    # Wooden geta platform + two little teeth beneath
                    c.hline(sx, sx + 2, ry1 - 2, cha[6])
                    c.px(sx, ry1 - 1, cha[4])
                    c.px(sx + 2, ry1 - 1, cha[4])
                    # V-strap hanao on top
                    c.px(sx + 1, ry1 - 3, strap_c)
                    c.px(sx, ry1 - 2, strap_c)
            else:
                # Tier 3: Woven golden straw waraji / zori sandals & tall rain-geta
                if c_i < 3:
                    for sx in (cx0 + 1, cx0 + 4):
                        c.rect(sx, ry1 - 2, sx + 2, ry1 - 1, yel[4])
                        c.px(sx + 1, ry1 - 2, yel[5])
                        c.px(sx + 1, ry1 - 3, red[3] if c_i == 1 else nav[2])
                else:
                    # Tall rain-geta (ashida) pair in bottom-right cubby
                    for sx in (cx0 + 1, cx0 + 5):
                        c.hline(sx, sx + 2, ry1 - 3, cha[6])
                        c.vline(sx, ry1 - 2, ry1, cha[4])
                        c.vline(sx + 2, ry1 - 2, ry1, cha[3])
                        c.px(sx + 1, ry1 - 4, red[3])

    return c


# ---------------------------------------------------------------------------
# 3. se-w02-inn-tbl (3x2 = 48x32, Class A)
# 객실 2인 화로 찻상·화과자·다기 세트
# Low varnished ryokan guest table set with ceramic teapot, sweets dish, and two cushions.
# ---------------------------------------------------------------------------
def make_inn_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mapl = R["maple"]
    nav = R["navy"]
    blu = R["blue"]
    mid = R["midori"]
    org = R["orange"]
    yel = R["yellow"]
    pnk = R["pink"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # --- 1) Left & Right Plump Indigo Silk Zabuton Floor Cushions (2-guest seating) ---
    for side, zx0, zx1 in (("L", 2, 13), ("R", 34, 45)):
        # Contact shadow on tatami/floor
        c.rect(zx0, 23, zx1, 25, asp[0])
        # Plump 3/4 square indigo brocade zabuton (y=12..23)
        c.rect(zx0, 12, zx1, 23, nav[0])
        c.rect(zx0 + 1, 13, zx1 - 1, 20, nav[2])
        # Top-left lit fabric highlight
        c.hline(zx0 + 1, zx1 - 2, 13, blu[3] if side == "L" else nav[3])
        c.vline(zx0 + 1, 13, 20, blu[3] if side == "L" else nav[3])
        # Subtle woven diamond brocade & crisp white/gold center tuft knot
        for cy in range(14, 20):
            for cx in range(zx0 + 2, zx1 - 1):
                if (cx + cy) % 4 == 0:
                    c.px(cx, cy, nav[3])
        mid_zx = (zx0 + zx1) // 2
        c.px(mid_zx, 16, whi[6])
        c.px(mid_zx + 1, 16, cha[7])
        # Front cushion loft thickness & golden corner tassels
        c.hline(zx0 + 1, zx1 - 1, 21, nav[3])
        c.hline(zx0 + 1, zx1 - 1, 22, nav[1])
        for tx, ty in ((zx0, 12), (zx1, 12), (zx0, 22), (zx1, 22)):
            c.px(tx, ty, cha[6])

    # --- 2) Low Varnished Red-Brown Urushi/Keyaki Ryokan Guest Table (x=11..36, y=6..27) ---
    # Under-table floor shadow & leg contact shadows
    c.rect(12, 24, 35, 27, asp[0])
    c.hline(14, 33, 28, asp[1])

    # Four sculpted curved warabi legs (front legs at x=12..14, x=33..35, y=21..27)
    c.rect(12, 21, 14, 27, dwd[0])
    c.vline(13, 21, 26, mapl[2])
    c.px(12, 26, cha[5])
    c.rect(33, 21, 35, 27, dwd[0])
    c.vline(34, 21, 26, mapl[1])
    c.px(35, 26, cha[4])
    # Rear legs glimpsed slightly inset
    c.rect(15, 21, 16, 24, dwd[1])
    c.rect(31, 21, 32, 24, dwd[1])

    # Broad 3/4 Glossy Varnished Tabletop (x=11..36, y=6..20)
    c.rect(11, 6, 36, 20, dwd[0])
    # Outer mitered urushi frame rim
    c.rect(12, 7, 35, 18, mapl[2])
    c.hline(12, 34, 7, aka[5])       # sunlit top-left lacquer gleam
    c.vline(12, 7, 18, aka[4])
    # Warm polished inner keyaki/urushi field (x=14..33, y=8..17)
    c.rect(14, 8, 33, 17, cha[3])
    for ty in range(8, 18):
        for tx in range(14, 34):
            if tx + ty < 30 and (tx + ty) % 3 == 0:
                c.px(tx, ty, cha[4])
            elif (tx * 2 + ty) % 9 == 0:
                c.px(tx, ty, aka[3])
    # Crisp front tabletop bevel & carved apron (y=19..21)
    c.hline(12, 35, 19, aka[5])
    c.hline(11, 36, 20, mapl[1])
    c.hline(14, 33, 21, dwd[1])
    c.hline(21, 26, 21, cha[5])      # subtle brass/gold center apron accent

    # --- 3) Tabletop Service: Charcoal Tea Brazier + Kyusu Teapot, 2 Yunomi Cups & Wagashi Dish ---
    # Mini round ceramic/bronze tabletop tea-warmer brazier & dark glazed kyusu teapot (x=16..22, y=8..14)
    c.ellipse(19.0, 12.0, 3.0, 2.2, kur[1])
    c.ellipse(19.0, 11.2, 2.4, 1.6, kur[3])
    c.px(19, 12, org[5])             # warm glowing charcoal ember inside warmer slot!
    # Glazed dark-green/iron kyusu teapot resting atop warmer
    c.ellipse(19.0, 10.0, 2.2, 1.7, mid[2])
    c.px(18, 9, mid[5])              # lid highlight
    c.px(19, 8, cha[7])              # tiny gold/bamboo lid finial
    c.hline(15, 16, 10, cha[6])      # side wooden kyusu handle
    c.px(21, 9, mid[4])              # teapot spout

    # Left guest's pale celadon yunomi teacup (x=15..17, y=15..17)
    c.rect(15, 15, 17, 17, mid[5])
    c.px(16, 15, mid[3])             # hot green sencha tea surface
    c.px(15, 16, mid[7])

    # Right guest's pale celadon yunomi teacup (x=30..32, y=9..11)
    c.rect(30, 9, 32, 11, mid[5])
    c.px(31, 9, mid[3])
    c.px(30, 10, mid[7])

    # Black-lacquered square sweet tray (kashizara) with colorful seasonal wagashi (x=24..31, y=13..17)
    c.rect(24, 13, 31, 17, kur[0])
    c.rect(25, 13, 30, 16, kur[2])
    c.hline(25, 30, 17, red[3])      # vermilion lacquer rim accent
    # White kaishi folded paper napkin + 3 jewel-like wagashi sweets (sakura pink, matcha green, golden chestnut)
    c.rect(25, 14, 29, 16, whi[5])
    c.rect(25, 14, 26, 15, pnk[4])   # pink sakura nerikiri
    c.px(25, 14, pnk[5])
    c.rect(28, 14, 29, 15, mid[5])   # green matcha wagashi
    c.px(28, 14, mid[6])
    c.px(27, 15, org[5])             # golden kuri-kinton sweet

    return c


# ---------------------------------------------------------------------------
# 4. se-w02-inn-bed (3x3 = 48x48, Class A)
# 손님용 깔끔히 깔린 온돌식 이불(후톤)·베개
# Laid-out plush crimson-and-white guest futon mattress with neatly folded quilt and pillow.
# ---------------------------------------------------------------------------
def make_inn_bed() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    whi = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    nav = R["navy"]
    dwd = R["darkwood"]
    asp = R["asphalt"]

    # Soft floor contact shadow around laid-out shikibuton mattress
    c.rect(8, 43, 40, 45, asp[0])
    c.hline(10, 38, 46, asp[1])
    c.vline(40, 8, 44, asp[0])

    # --- 1) Plump Cream-White Cotton Shikibuton Bottom Mattress (x=8..39, y=4..43) ---
    c.rect(8, 4, 39, 43, crm[1])
    c.px(8, 4, None)
    c.px(39, 4, None)
    c.px(8, 43, None)
    c.px(39, 43, None)

    # Exposed upper sheet & head of shikibuton (x=9..38, y=5..16)
    c.rect(9, 5, 38, 16, whi[6])
    c.hline(9, 37, 5, whi[6])
    c.vline(9, 5, 16, whi[6])
    c.vline(38, 6, 16, crm[4])
    # Subtle clean cotton quilting dimples on head sheet
    for qx in (13, 34):
        c.px(qx, 9, crm[4])
        c.px(qx, 12, crm[4])

    # Exposed plump cotton shikibuton front toe edge peeking beneath quilt at bottom (y=41..43)
    c.rect(9, 41, 38, 42, crm[5])
    c.hline(9, 38, 43, crm[2])

    # --- 2) Traditional Ryokan Sobagara Pillow (Makura) Centered at Head (x=17..30, y=6..11) ---
    # Soft pillow shadow on white bottom sheet
    c.hline(18, 30, 12, crm[3])
    c.vline(31, 7, 11, crm[3])
    # Plump crimson/indigo brocade pillow roll with crisp white linen belly-band wrap
    c.rect(17, 6, 30, 11, mapl[1])
    c.rect(18, 6, 29, 10, red[3])
    c.hline(18, 28, 6, red[4])       # top-left lit pillow crown
    # Crisp clean white cotton cover band wrapped around center of pillow (x=21..26)
    c.rect(21, 6, 26, 10, whi[6])
    c.hline(21, 26, 10, crm[4])
    c.vline(21, 6, 10, crm[4])

    # --- 3) Folded-Back Pure White Cotton Eri-Kaba Collar Sheet (x=8..39, y=14..19) ---
    c.rect(8, 14, 39, 19, crm[2])
    c.rect(9, 14, 38, 18, whi[6])
    c.hline(9, 38, 14, crm[4])       # crisp upper fold seam
    c.hline(9, 37, 15, whi[6])
    c.hline(9, 38, 18, crm[5])
    c.hline(8, 39, 19, crm[2])       # shadow cast by white turnover collar onto crimson quilt

    # --- 4) Plush Crimson-and-Gold Edo Brocade Kakebuton Quilt (x=7..40, y=19..41) ---
    # Quilt slightly overhangs mattress by 1px on left/right for rich plush volume
    c.rect(7, 19, 40, 41, mapl[0])
    c.px(7, 19, None)
    c.px(40, 19, None)
    c.px(7, 41, None)
    c.px(40, 41, None)

    # Outer deep crimson silk border frame (x=8..39, y=20..38)
    c.rect(8, 20, 39, 38, red[2])
    c.hline(8, 37, 20, red[4])       # sunlit top-left quilt edge
    c.vline(8, 20, 38, red[4])       # sunlit left quilt roll
    c.vline(39, 20, 38, mapl[2])     # shaded right quilt roll

    # Ornate golden brocade inner border frame (x=11..36, y=22..36)
    c.frame(11, 22, 36, 36, cha[6])
    c.hline(11, 35, 22, cha[7])
    c.vline(11, 22, 35, cha[7])

    # Central ryokan quilt pattern: warm crimson-and-gold Edo floral/asanoha silk field (x=12..35, y=23..35)
    c.rect(12, 23, 35, 35, red[3])
    for qy in range(23, 36):
        for qx in range(12, 36):
            # Subtle diagonal quilted loft shading (brighter top-left, deeper bottom-right)
            if qx + qy < 43:
                base_c = red[4] if (qx + qy) % 2 == 0 else red[3]
            elif qx + qy > 58:
                base_c = red[1] if (qx + qy) % 2 == 0 else red[2]
            else:
                base_c = red[2] if (qx + qy) % 3 == 0 else red[3]
            c.px(qx, qy, base_c)

    # Woven golden Edo shippo/floral medallions across the brocade quilt
    for mx, my in ((16, 26), (24, 26), (31, 26), (20, 30), (28, 30), (16, 33), (24, 33), (31, 33)):
        c.px(mx, my, yel[5])
        c.px(mx - 1, my, cha[7])
        c.px(mx + 1, my, org[4])
        c.px(mx, my - 1, cha[7])
        c.px(mx, my + 1, org[4])

    # Traditional small central white linen diamond/square window accent (kagami) in luxury Edo kakebuton
    c.rect(21, 27, 26, 31, cha[6])
    c.rect(22, 28, 25, 30, whi[6])
    c.px(25, 30, crm[5])

    # Plump 3/4 Rounded Front Thickness Roll of Quilt at Foot of Bed (y=38..41)
    c.hline(8, 39, 38, red[4])       # sunlit top of rounded foot roll
    c.hline(8, 39, 39, red[2])
    c.hline(8, 39, 40, mapl[1])
    c.hline(11, 36, 39, cha[6])      # gold piping thread along front edge

    return c


# ---------------------------------------------------------------------------
# 5. se-w02-inn-van (2x2 = 32x32, Class A)
# 거울·빗 놓인 흑칠 좌식 화장대(교다이)
# Compact black-lacquered Japanese floor vanity stand with oval bronze mirror and comb drawer.
# ---------------------------------------------------------------------------
def make_inn_van() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    dwd = R["darkwood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    gls = R["glass"]
    whi = R["white"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow beneath kyodai floor vanity chest
    c.rect(5, 28, 26, 29, asp[0])
    c.hline(7, 24, 30, asp[1])

    # --- 1) Lower 3/4 Glossy Black-Lacquer Cosmetic Drawer Chest (x=6..25, y=16..28) ---
    c.rect(6, 16, 25, 28, kur[0])
    # 3/4 Top counter deck of vanity chest (y=16..20)
    c.rect(7, 16, 24, 19, kur[2])
    c.hline(7, 23, 16, kur[4])       # top-left urushi highlight
    c.vline(7, 16, 19, kur[4])
    c.hline(7, 24, 19, kur[5])       # crisp front counter edge gleam
    c.hline(6, 25, 20, kur[1])

    # Front two-tier cosmetic drawers (y=21..27) + bracket feet cutout (y=28)
    # Upper split drawers: left (x=7..15, y=21..23) & right (x=16..24, y=21..23)
    c.rect(7, 21, 14, 23, kur[1])
    c.frame(7, 21, 14, 23, kur[2])
    c.px(11, 22, cha[7])             # left brass ring pull
    c.rect(17, 21, 24, 23, kur[1])
    c.frame(17, 21, 24, 23, kur[2])
    c.px(20, 22, cha[7])             # right brass ring pull

    # Lower full-width comb & cosmetic drawer (x=7..24, y=24..27)
    c.rect(7, 25, 24, 27, kur[1])
    c.frame(7, 25, 24, 27, kur[2])
    c.hline(14, 17, 26, org[5])      # central brass drop-pull plate
    c.px(15, 26, yel[5])
    # Gold maki-e corner accents & open cutout under center apron (y=28)
    c.px(7, 27, cha[6])
    c.px(24, 27, cha[5])
    c.rect(10, 28, 21, 28, asp[0])

    # --- 2) Vanity Top Accessories: Boxwood Tsuge-Gushi Comb & Crimson Beni Rouge Cup ---
    # Traditional Japanese boxwood half-moon comb on left (x=8..11, y=17..18)
    c.hline(8, 11, 17, yel[5])
    c.hline(8, 11, 18, cha[6])
    # Tiny white porcelain lip-rouge dish (beni-choko) & red kanzashi pin on right (x=20..23, y=17..18)
    c.px(21, 17, whi[6])
    c.px(22, 17, red[4])
    c.px(20, 18, red[3])
    c.px(21, 18, cha[7])

    # --- 3) Sculpted Black-Lacquer Cradle Posts & Round/Oval Edo Bronze Mirror (y=2..17) ---
    # Twin upright lacquer cradle arms rising behind chest center (x=11..12 and x=19..20, y=9..17)
    c.rect(11, 9, 12, 17, kur[1])
    c.vline(11, 9, 16, kur[3])
    c.px(11, 9, cha[7])              # golden finial cap
    c.rect(19, 9, 20, 17, kur[0])
    c.vline(19, 9, 16, kur[2])
    c.px(20, 9, cha[6])
    # Horizontal cross-support bar cradling mirror bottom (x=12..19, y=14..15)
    c.hline(12, 19, 15, kur[3])

    # Tilted Round/Oval Polished Silvered-Bronze Edo Kagami Mirror (cx=15.5, cy=8.5, rx=5.5, ry=6.0)
    # Outer dark-lacquer & gilded bronze rim
    c.ellipse(15.5, 8.5, 5.6, 6.0, kur[0])
    c.ellipse(15.5, 8.5, 4.8, 5.2, cha[6])
    # Top-left gilded rim highlight
    for rx, ry in ((12, 4), (13, 3), (14, 3), (15, 3), (11, 6), (11, 7)):
        c.px(rx, ry, yel[5])
    # Reflective silvered-bronze mirror face
    c.ellipse(15.5, 8.5, 3.8, 4.2, gls[5])
    # Crisp diagonal mirror sheen & bright specular reflection streak
    for my in range(5, 13):
        for mx in range(12, 20):
            dx = (mx - 15.5) / 3.8
            dy = (my - 8.5) / 4.2
            if dx * dx + dy * dy <= 1.0:
                s = mx + my
                if s in (20, 21):
                    c.px(mx, my, whi[6])
                elif s in (19, 22, 23):
                    c.px(mx, my, gls[6])
                elif s > 25:
                    c.px(mx, my, stl[4])

    return c


# ---------------------------------------------------------------------------
# 6. se-w02-inn-shoj (4x3 = 64x48, Class A)
# 따뜻한 빛 비치는 전통 격자 쇼지 미닫이문
# Crisp cedar-framed translucent white paper shoji sliding screen panels.
# ---------------------------------------------------------------------------
def make_inn_shoj() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    whi = R["white"]
    crm = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    aka = R["aka"]
    asp = R["asphalt"]

    # Ground contact shadow along full width of sliding threshold
    c.rect(2, 45, 61, 46, asp[0])
    c.hline(4, 59, 47, asp[1])

    # --- 1) 3/4 Hinoki Timber Outer Door Frame: Kamoi Top Lintel, Hashira Posts & Shikii Sill ---
    # Heavy 3/4 Top Kamoi Lintel Beam (x=2..61, y=3..8) with unmistakable top plane (y=3..6) + front face (y=7..8)
    c.rect(2, 3, 61, 8, dwd[1])
    c.rect(3, 3, 60, 6, cha[6])
    c.hline(3, 59, 3, cha[7])        # sunlit top rear edge
    c.hline(3, 60, 6, yel[5])        # crisp front arris of top timber beam
    c.hline(3, 60, 7, cha[5])        # front face of kamoi lintel
    c.hline(2, 61, 8, dwd[2])        # recessed track soffit shadow

    # Twin sturdy vertical Hashira frame posts on left (x=2..5) & right (x=58..61)
    c.rect(2, 7, 5, 44, dwd[1])
    c.rect(3, 7, 4, 43, cha[5])
    c.vline(3, 7, 43, cha[6])        # sunlit left post face

    c.rect(58, 7, 61, 44, dwd[0])
    c.rect(59, 7, 60, 43, cha[4])
    c.vline(59, 7, 43, cha[5])

    # Bottom 3/4 Double-Grooved Shikii Sliding Track Threshold (x=2..61, y=41..44)
    c.rect(2, 41, 61, 44, dwd[1])
    c.hline(5, 58, 41, cha[6])       # lit front track rail
    c.hline(5, 58, 42, dwd[2])       # twin sliding groove shadow line
    c.hline(3, 60, 43, cha[5])       # front threshold step face
    c.hline(2, 61, 44, dwd[0])

    # --- 2) Helper to Paint One Translucent Akari-Shoji Sliding Leaf ---
    def draw_shoji_leaf(x0: int, x1: int, recessed: bool) -> None:
        # Outer cedar stile/rail frame of sliding door leaf (y=9..41)
        frame_hi = cha[5] if recessed else cha[6]
        frame_sh = wod[3] if recessed else cha[4]
        c.rect(x0, 9, x1, 41, dwd[2])
        c.rect(x0 + 1, 9, x1 - 1, 40, frame_hi)
        c.vline(x1 - 1, 9, 40, frame_sh)

        # Upper Translucent Washi Paper Lattice Zone (x0+2 .. x1-2, y=11..33)
        px0, px1 = x0 + 2, x1 - 2
        py0, py1 = 11, 33
        # Paint warm radial indoor room lantern glow diffusing softly through crisp white washi paper!
        # Center of warm room glow sits near x=31.5, y=25.0 across the pair of doors
        for y in range(py0, py1 + 1):
            for x in range(px0, px1 + 1):
                dx = (x - 31.5) / 22.0
                dy = (y - 25.0) / 12.0
                dist2 = dx * dx + dy * dy
                if dist2 < 0.16:
                    wcol = yel[5]
                elif dist2 < 0.36:
                    wcol = aka[7]
                elif dist2 < 0.62:
                    wcol = whi[6]
                elif dist2 < 0.92:
                    wcol = crm[6] if not recessed else crm[5]
                else:
                    wcol = whi[5] if not recessed else crm[4]
                c.px(x, y, wcol)

        # Crisp 1px Kumiko Cedar Lattice Muntin Grid (3 vertical mullions -> 4 columns; 3 horizontal bars -> 4 rows)
        span_w = px1 - px0 + 1
        mullions = [px0 + (span_w * k) // 4 for k in (1, 2, 3)]
        transoms = [16, 22, 28]
        kumiko_v = cha[4] if recessed else cha[5]
        kumiko_h = cha[5] if recessed else cha[6]
        for mx in mullions:
            c.vline(mx, py0, py1, kumiko_v)
        for ty in transoms:
            c.hline(px0, px1, ty, kumiko_h)
        # Subtle top-inner shadow right under lintel overhang (y=11)
        c.hline(px0, px1, py0, crm[3] if recessed else crm[4])

        # Lower Solid Cedar Koshita Kick-Board Panel (y=34..40)
        c.hline(x0 + 1, x1 - 1, 34, frame_hi)
        c.hline(x0 + 1, x1 - 1, 35, dwd[2])
        c.rect(px0, 36, px1, 39, cha[4] if recessed else cha[5])
        for gx in range(px0 + 1, px1, 4):
            c.hline(gx, min(px1, gx + 2), 37, cha[5] if recessed else cha[6])
            c.hline(gx, min(px1, gx + 1), 39, wod[3] if recessed else cha[4])

    # Paint Right Rear-Track Leaf first (x=30..57), then Left Front-Track Leaf (x=6..34) overlapping middle!
    draw_shoji_leaf(30, 57, recessed=True)
    # Crisp 1px vertical depth shadow cast by overlapping front leaf onto rear leaf at x=35
    c.vline(35, 9, 41, dwd[1])
    draw_shoji_leaf(6, 34, recessed=False)

    # Recessed Darkwood Hikite Finger-Pull Cups on outer edge of each sliding door
    # Left leaf pull at x=8, y=24..26; Right leaf pull at x=55, y=24..26
    for hx in (8, 55):
        c.rect(hx, 24, hx + 1, 26, dwd[0])
        c.px(hx + 1, 25, cha[4])

    return c


# ---------------------------------------------------------------------------
# 7. se-w02-inn-lamp (1x2 = 16x32, Class A)
# 객실 침대 옆 작은 사각 아리아케 안돈 등
# Small portable wooden bedside night lantern glowing softly behind warm paper.
# ---------------------------------------------------------------------------
def make_inn_lamp() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    kur = R["kuro"]
    yel = R["yellow"]
    org = R["orange"]
    aka = R["aka"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath bedside ariake-andon
    c.rect(2, 28, 13, 29, asp[0])
    c.hline(4, 11, 30, asp[1])

    # --- 1) Portable Wooden Top Carrying Handle Arch (x=5..10, y=2..6) ---
    c.hline(6, 9, 2, dwd[1])
    c.hline(6, 9, 3, cha[6])         # sunlit top wood handle bar
    c.vline(5, 3, 6, cha[5])
    c.vline(10, 3, 6, dwd[2])

    # --- 2) 3/4 Square Cedar Lantern Hood / Open Top Rim (x=3..12, y=6..9) ---
    c.rect(3, 6, 12, 9, dwd[0])
    c.hline(4, 11, 6, cha[6])        # sunlit back top rim
    # Warm upward amber glow escaping open top of paper shade (x=5..10, y=7..8)
    c.rect(5, 7, 10, 8, org[4])
    c.hline(6, 9, 7, yel[5])
    c.px(4, 7, cha[5])
    c.px(11, 7, wod[3])
    c.hline(3, 12, 9, cha[7])        # crisp front top frame bar

    # --- 3) Glowing Washi Paper Lamp Box & Cedar Corner Posts (x=3..12, y=10..23) ---
    c.rect(3, 10, 12, 23, dwd[0])
    # Left & right vertical cedar corner posts
    c.vline(3, 10, 23, cha[5])       # top-left lit left post
    c.vline(12, 10, 23, dwd[2])      # shaded right post

    # Luminous warm washi paper front panel (x=4..11, y=10..22)
    for y in range(10, 23):
        for x in range(4, 12):
            dx = x - 7.5
            dy = y - 16.5
            d2 = dx * dx + dy * dy
            if d2 <= 2.5:
                pcol = whi[6]        # bright oil-wick flame core glow
            elif d2 <= 6.5:
                pcol = yel[5]
            elif d2 <= 13.0:
                pcol = org[5]
            elif d2 <= 21.0:
                pcol = aka[7]
            else:
                pcol = org[4]
            c.px(x, y, pcol)

    # Delicate horizontal cedar kumiko crossbars across paper face (y=14, y=19)
    c.hline(4, 11, 14, cha[5])
    c.hline(4, 11, 19, cha[4])
    # Iconic Ariake crescent-moon lattice medallion silhouette at upper pane (y=11..13)
    c.px(7, 11, org[5])
    c.px(8, 12, yel[5])
    c.px(7, 13, org[5])

    # --- 4) Flared Wooden Base Drawer Box & Corner Feet (x=2..13, y=23..28) ---
    # Small oil-dish & wick-tweezer drawer base
    c.rect(2, 23, 13, 28, dwd[0])
    c.hline(2, 13, 23, cha[6])       # lit 3/4 base ledge
    c.rect(3, 24, 12, 26, dwd[2])
    c.frame(4, 24, 11, 26, cha[4])   # mini front drawer face
    c.px(7, 25, cha[7])              # tiny brass drawer knob
    c.px(8, 25, org[5])
    # Open floor gap between left & right bracket feet at y=28
    c.rect(5, 28, 10, 28, asp[0])

    return c


# ---------------------------------------------------------------------------
# 8. se-w02-inn-rack (2x2 = 32x32, Class A)
# 손님용 유카타·수건 걸린 낮은 대나무 걸이
# Light jointed bamboo guest towel and yukata robe stand.
# ---------------------------------------------------------------------------
def make_inn_rack() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    kur = R["kuro"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    mapl = R["maple"]
    nav = R["navy"]
    blu = R["blue"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow under twin splayed bamboo sled feet
    c.rect(3, 28, 10, 29, asp[0])
    c.rect(21, 28, 28, 29, asp[0])
    c.hline(8, 23, 29, asp[1])

    # --- 1) Splayed 3/4 Jointed Seasoned-Bamboo Stand Frame ---
    # Left & right 3/4 bamboo sled feet (y=24..28) angling forward-downward
    for fx0 in (3, 22):
        # Diagonal 3/4 bamboo foot bar from rear (fx0+1, 24) to front (fx0+5, 28)
        for step in range(6):
            bx = fx0 + step
            by = 24 + (step * 4) // 5
            c.px(bx, by, yel[5] if step % 2 == 0 else cha[7])
            c.px(bx, by + 1, cha[5])
            c.px(bx + 1, by, cha[6])
        # Dark hemp cord lashing at base T-joint
        c.rect(fx0 + 2, 25, fx0 + 3, 26, kur[1])

    # Lower horizontal bamboo stretcher rail (x=7..24, y=25..26)
    c.hline(7, 24, 25, cha[6])
    c.hline(7, 24, 26, dwd[2])
    for nx in (11, 16, 21):
        c.vline(nx, 25, 26, wod[2])  # bamboo culm node rings

    # Twin upright jointed bamboo posts: Left (x=6..7, y=4..26) & Right (x=24..25, y=4..26)
    for px0, is_left in ((6, True), (24, False)):
        c.vline(px0, 4, 26, yel[5] if is_left else cha[6])
        c.vline(px0 + 1, 4, 26, cha[5] if is_left else wod[3])
        # Top cut bamboo node cap
        c.hline(px0, px0 + 1, 3, dwd[2])
        c.px(px0, 4, yel[5])
        # Authentic bamboo node rings every 6px
        for ny in (9, 15, 21):
            c.hline(px0, px0 + 1, ny, wod[2])

    # Stepped mid-height horizontal bamboo towel rail (x=7..24, y=12..13)
    c.hline(7, 24, 12, yel[4])
    c.hline(7, 24, 13, cha[5])
    c.rect(6, 12, 7, 13, kur[1])     # blackuro palm-fiber lashing knot (shuro-nawa)
    c.rect(24, 12, 25, 13, kur[1])

    # Top overhanging bamboo yukata crossbar (x=3..28, y=5..6)
    c.hline(3, 28, 5, yel[5])
    c.hline(3, 28, 6, cha[5])
    c.vline(3, 5, 6, dwd[2])
    c.vline(28, 5, 6, dwd[2])
    for nx in (10, 16, 21):
        c.vline(nx, 5, 6, wod[2])
    # Black shuro-nawa cord knots binding top bar to uprights
    c.rect(6, 5, 7, 6, kur[1])
    c.rect(24, 5, 25, 6, kur[1])

    # --- 2) Draped Crisp Indigo-and-White Ryokan Guest Yukata & Crimson Obi (x=8..16, y=5..24) ---
    # Folded cotton yukata hanging smoothly over upper bar
    c.rect(8, 5, 15, 23, nav[0])
    c.rect(9, 5, 14, 22, whi[6])
    # Top rounded fold over the bamboo bar (y=5..6)
    c.hline(9, 14, 5, whi[6])
    c.hline(9, 14, 6, crm[5])
    # Classic Edo blue-and-white stencil pattern (asanoha / wave dots in indigo & sky blue)
    for yy in range(7, 23):
        for yx in range(9, 15):
            if (yx + yy) % 3 == 0:
                c.px(yx, yy, nav[3] if yx < 13 else nav[2])
            elif (yx * 2 - yy) % 4 == 0:
                c.px(yx, yy, blu[4])
            elif yx == 14:
                c.px(yx, yy, crm[4])  # right fold shading
    # Vertical navy collar band & dangling sleeve edge
    c.vline(11, 7, 22, nav[2])
    c.hline(9, 14, 23, nav[1])       # neat bottom hem shadow

    # Folded crimson woven ryokan obi sash draped alongside yukata (x=15..17, y=5..19)
    c.rect(15, 5, 17, 19, mapl[1])
    c.vline(15, 5, 18, red[4])
    c.vline(16, 5, 18, red[3])
    c.hline(15, 16, 18, cha[7])      # gold thread fringe stripe near obi tip

    # --- 3) Soft White Cotton Tenugui Hand Towel on Right Mid-Bar (x=18..23, y=12..22) ---
    c.rect(18, 12, 23, 22, crm[2])
    c.rect(19, 12, 22, 21, whi[6])
    c.vline(22, 13, 21, crm[4])
    # Stamped blue inn crest & horizontal stripe near towel bottom hem
    c.hline(19, 22, 19, blu[3])
    c.px(20, 17, nav[2])
    c.px(21, 17, nav[3])

    return c


# ---------------------------------------------------------------------------
# 9. se-w02-inn-sign (2x3 = 32x48, Class A)
# 여관 입구 상호 적힌 대형 목재 간판·초롱
# Freestanding timber inn signboard paired with a glowing white paper entryway lantern.
# ---------------------------------------------------------------------------
def make_inn_sign() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    kur = R["kuro"]
    ink = R["ink"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    stn = R["stone"]
    yel = R["yellow"]
    org = R["orange"]
    aka = R["aka"]
    red = R["red"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath freestanding signpost & lantern projection
    c.rect(3, 44, 24, 46, asp[0])
    c.hline(5, 27, 47, asp[1])

    # --- 1) Heavy Cross-Timber Base & Granite Weight Stones (x=3..23, y=38..45) ---
    # 3/4 Sled base cross-feet & horizontal tie-beam
    c.rect(4, 41, 22, 44, dwd[0])
    c.rect(5, 41, 21, 43, dwd[2])
    c.hline(5, 20, 41, cha[4])
    # Front-projecting left & right stabilizer feet (x=3..9 and x=17..23, y=40..45)
    for fx0 in (4, 17):
        c.rect(fx0, 40, fx0 + 4, 45, dwd[1])
        c.hline(fx0, fx0 + 3, 40, cha[5])
        c.vline(fx0, 40, 44, cha[4])
    # Carved grey granite ballast stones resting across base timbers (x=9..17, y=39..43)
    c.rect(10, 39, 16, 43, stn[1])
    c.rect(10, 39, 15, 41, stn[4])
    c.hline(10, 14, 39, stn[5])

    # --- 2) Twin Sturdy Upright Timber Posts & Right Lantern Arm (y=8..42) ---
    # Left primary post (x=5..7, y=8..42) & Right post (x=18..20, y=8..42)
    c.rect(5, 8, 7, 42, dwd[1])
    c.vline(5, 8, 41, cha[5])
    c.vline(6, 8, 41, wod[4])

    c.rect(18, 8, 20, 42, dwd[0])
    c.vline(18, 8, 41, wod[4])
    c.vline(19, 8, 41, dwd[2])

    # Projecting Horizontal Lantern Bracket Arm & Diagonal Knee Brace on Right (x=20..28, y=10..15)
    c.rect(20, 10, 28, 12, dwd[1])
    c.hline(20, 28, 10, cha[5])      # lit top edge of arm
    c.line(20, 15, 24, 12, wod[3])   # wooden diagonal brace
    c.vline(26, 12, 14, kur[1])      # iron suspension hook & chain

    # --- 3) Mini 3/4 Kawara Grey-Tiled Shelter Rooflet Over Signpost (x=2..23, y=2..9) ---
    # Hipped ibushi-kawara rooflet sloping down toward front
    c.hline(6, 19, 2, whi[5])        # white shikkui plaster main ridge cap
    c.hline(5, 20, 3, kaw[2])
    for ry, rx0, rx1 in ((4, 4, 21), (5, 3, 22), (6, 2, 23), (7, 2, 23)):
        for rx in range(rx0, rx1 + 1):
            # Ribbed vertical kawara roof tile flutes with top-left sunlit ridges
            if rx % 3 == 0:
                tcol = ibu[5] if rx < 15 else ibu[4]
            elif rx % 3 == 1:
                tcol = kaw[3] if rx < 15 else kaw[2]
            else:
                tcol = kaw[1]
            c.px(rx, ry, tcol)
    # Scalloped front eave drip-tiles (nokigawara) & dark under-eave shadow (y=8..9)
    for rx in range(2, 24):
        c.px(rx, 8, ibu[6] if rx % 3 == 0 else kaw[2])
    c.hline(4, 21, 9, dwd[0])

    # --- 4) Vertical Carved Hinoki Wood Inn Signboard Plaque (Kanban, x=8..17, y=11..36) ---
    c.rect(8, 11, 17, 36, dwd[0])
    c.rect(9, 12, 16, 35, cha[6])
    # Top-left lit golden wood bevel & vertical hinoki grain
    c.hline(9, 15, 12, yel[5])
    c.vline(9, 12, 34, yel[5])
    c.vline(16, 12, 35, cha[5])
    for gy in range(13, 35):
        if gy % 4 == 0:
            c.px(10, gy, cha[7])
            c.px(15, gy, cha[5])
    # Black iron corner strap brackets securing plaque
    for bx, by in ((8, 12), (17, 12), (8, 35), (17, 35)):
        c.px(bx, by, kur[2])

    # Bold vertical Edo brush calligraphy down the plaque ("旅籠" / Hatago Inn) + vermilion hanko seal!
    kanji_pts = [
        # Top character (y=14..20)
        (12, 14), (10, 15), (11, 15), (12, 15), (13, 15), (14, 15),
        (11, 16), (13, 16), (10, 17), (12, 17), (14, 17),
        (11, 18), (13, 18), (14, 19), (11, 19), (13, 20),
        # Middle character (y=22..28)
        (11, 22), (14, 22), (10, 23), (12, 23), (13, 23), (15, 23),
        (12, 24), (11, 25), (12, 25), (13, 25), (14, 25),
        (11, 26), (14, 26), (11, 27), (12, 27), (13, 27), (14, 27),
        # Lower character stroke (y=29..31)
        (12, 29), (13, 29), (11, 30), (14, 30), (12, 31),
    ]
    for kx, ky in kanji_pts:
        c.px(kx, ky, ink[0])
    # Vermilion square inn seal at lower-right of plaque (x=13..14, y=32..33)
    c.rect(13, 32, 14, 33, red[3])

    # --- 5) Glowing White-Paper Entryway Chochin Lantern Hanging on Right (x=22..30, y=14..28) ---
    # Black lacquer top collar cap (x=24..28, y=14..15)
    c.hline(24, 28, 14, kur[2])
    c.hline(23, 29, 15, kur[0])

    # Plump oval ribbed glowing white-and-amber paper lantern body (x=22..30, y=16..25)
    for ly in range(16, 26):
        w_trim = 1 if ly in (16, 25) else 0
        lx0, lx1 = 22 + w_trim, 30 - w_trim
        for lx in range(lx0, lx1 + 1):
            dx = lx - 26.0
            dy = (ly - 20.5) * 0.85
            d2 = dx * dx + dy * dy
            if ly % 3 == 1:
                # Subtle horizontal bamboo rib line inside paper lantern
                lcol = yel[4] if abs(dx) < 2.5 else crm[4]
            elif d2 <= 2.2:
                lcol = yel[5]        # warm candle core
            elif d2 <= 5.5:
                lcol = aka[7]
            elif lx < 26:
                lcol = whi[6]
            else:
                lcol = crm[5]
            c.px(lx, ly, lcol)

    # Red upper/lower paper crest bands & dark ink inn character on front of lantern
    c.hline(23, 29, 16, red[3])
    c.hline(23, 29, 25, red[3])
    for lx, ly in ((26, 18), (25, 19), (27, 19), (26, 20), (25, 21), (27, 21), (26, 22)):
        c.px(lx, ly, ink[0])

    # Black lacquer bottom ring & small crimson silk tassel (y=26..28)
    c.hline(24, 28, 26, kur[0])
    c.px(26, 27, red[4])
    c.px(26, 28, red[3])

    return c


# ---------------------------------------------------------------------------
# 10. se-w02-inn-mat (3x2 = 48x32, Class C - walkable floor decal)
# 여관 현관 밟고 올라서는 디딤돌(구쓰누기)(바닥)
# Walkable flat smooth granite entryway shoe-removal stone flanked by dark pebbles.
# ---------------------------------------------------------------------------
def make_inn_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    con = R["concrete"]
    flg = R["flagstone"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    pav = R["pavement"]
    mos = R["moss"]
    mid = R["midori"]
    cha = R["cha"]
    red = R["red"]

    # --- 1) Organic Rounded Bed of Wet Dark Nachi-Guro Genkan River Pebbles (x=2..45, y=3..29) ---
    # Walkable organic ellipse-rectangle border so decal sits naturally on doma earth/stone floors
    for y in range(3, 30):
        for x in range(2, 46):
            # Rounded corner falloff
            dx = max(0.0, abs(x - 23.5) - 15.5) / 6.5
            dy = max(0.0, abs(y - 16.0) - 7.5) / 6.0
            if dx * dx + dy * dy > 1.0:
                continue
            # Tessellated wet black river pebbles (2x2 / 3x2 rounded pebble clusters, calm walkable contrast)
            px_id = (x + (y % 2)) // 3
            py_id = y // 2
            hval = (px_id * 17 + py_id * 31) % 11
            is_seam = ((x + (y % 2)) % 3 == 0) or (y % 2 == 1 and (x + py_id) % 4 == 0)
            if is_seam:
                col = kur[1]
            elif hval in (0, 1):
                col = ibu[3]         # subtle wet water-sprinkled stone sheen
            elif hval in (2, 3, 4):
                col = kur[3]
            elif hval in (5, 6, 7):
                col = pav[1]
            else:
                col = kur[2]
            c.px(x, y, col)

    # Small tucked tufts of damp green garden moss along upper-left & lower-right stone crevices
    moss_clusters = [
        (7, 7, mos[3]), (8, 6, mos[4]), (9, 6, mid[4]), (7, 8, mos[2]), (6, 7, mid[3]),
        (39, 23, mos[3]), (40, 23, mos[4]), (40, 24, mos[2]), (38, 24, mid[3]), (41, 22, mos[3]),
        (9, 24, mos[2]), (10, 25, mos[3]),
    ]
    for mx, my, mc in moss_clusters:
        c.px(mx, my, mc)

    # --- 2) Broad Flat Dressed Kurama/Inada Granite Kutsunugi-Ishi Stepping Stone (x=8..39, y=6..25) ---
    # Recessed dark pebble shadow socket immediately cradling the stone slab
    for y in range(7, 26):
        for x in range(7, 41):
            dx = max(0.0, abs(x - 23.5) - 12.5) / 4.2
            dy = max(0.0, abs(y - 16.5) - 6.0) / 3.8
            if dx * dx + dy * dy <= 1.0:
                c.px(x, y, kur[0] if y >= 23 else kur[1])

    # Main walkable flat granite slab: Top smooth plane (y=6..21) + Low 3px dressed front thickness (y=22..24)
    for y in range(6, 25):
        for x in range(8, 40):
            dx = max(0.0, abs(x - 23.5) - 12.0) / 4.0
            dy = max(0.0, abs(y - 15.0) - 5.8) / 3.5
            if dx * dx + dy * dy > 1.0:
                continue

            if y >= 22:
                # Low 2-3px vertical chiseled granite front step face (walkable threshold height)
                if y == 22:
                    scol = stn[4] if x < 28 else stn[3]
                elif y == 23:
                    scol = stn[2] if (x + y) % 3 != 0 else flg[2]
                else:
                    scol = flg[1]
            else:
                # Calm, smooth bush-hammered pale grey granite top surface!
                # Check if pixel is on the top/left sunlit chamfer rim
                dx_in = max(0.0, abs((x + 1) - 23.5) - 12.0) / 4.0
                dy_in = max(0.0, abs((y + 1) - 15.0) - 5.8) / 3.5
                on_tl_bevel = (y == 6) or (y == 7 and 10 <= x <= 36) or (x <= 9 and y < 20) or (dx_in * dx_in + dy_in * dy_in > 0.92 and x + y < 34)
                if on_tl_bevel:
                    scol = stn[6]
                elif y == 21:
                    # Crisp sunlit front top arris before step-down
                    scol = con[5] if x < 32 else stn[5]
                else:
                    # Fine low-contrast natural granite mineral flecks
                    g_hash = (x * 13 + y * 29 + (x ^ y) * 7) % 17
                    if g_hash in (0, 1):
                        scol = con[5]
                    elif g_hash in (2, 3):
                        scol = stn[4]
                    else:
                        scol = stn[5]
            c.px(x, y, scol)

    # --- 3) Neatly Aligned Pair of Guest Wooden Geta Sandals on Right of Stepping Stone (x=29..36, y=12..18) ---
    # Classic ryokan hospitality detail (kutsu-narabe: guest shoes turned neatly side-by-side)
    for gx0 in (29, 33):
        # Soft contact shadow on granite slab
        c.hline(gx0, gx0 + 2, 18, stn[3])
        # Warm hinoki/paulownia wooden geta block (3x5 px)
        c.rect(gx0, 12, gx0 + 2, 17, cha[5])
        c.hline(gx0, gx0 + 2, 12, cha[7])
        c.vline(gx0, 12, 16, cha[6])
        # Crimson velvet V-shaped hanao thong straps pointing neatly toward street (downward)
        c.px(gx0 + 1, 16, red[4])    # front maetsubo toe knot
        c.px(gx0, 14, red[3])        # left strap wing
        c.px(gx0 + 2, 14, red[2])    # right strap wing
        c.px(gx0, 15, red[3])
        c.px(gx0 + 2, 15, red[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w02-inn-desk", 4, 2, "Class A", make_inn_desk),
    ("se-w02-inn-shoe", 3, 3, "Class A", make_inn_shoe),
    ("se-w02-inn-tbl", 3, 2, "Class A", make_inn_tbl),
    ("se-w02-inn-bed", 3, 3, "Class A", make_inn_bed),
    ("se-w02-inn-van", 2, 2, "Class A", make_inn_van),
    ("se-w02-inn-shoj", 4, 3, "Class A", make_inn_shoj),
    ("se-w02-inn-lamp", 1, 2, "Class A", make_inn_lamp),
    ("se-w02-inn-rack", 2, 2, "Class A", make_inn_rack),
    ("se-w02-inn-sign", 2, 3, "Class A", make_inn_sign),
    ("se-w02-inn-mat", 3, 2, "Class C (decal)", make_inn_mat),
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
        "Sengoku/Edo se02_jokamachi_inn_market - Batch se02_b05 Edo Hatago Inn & Luxury Ryokan (4x QA + 1x | sengoku-edo.json)",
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
