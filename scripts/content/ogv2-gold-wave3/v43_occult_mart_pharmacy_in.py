#!/usr/bin/env python3
"""
Worker V43 — occult_zombie 3/4 Looted Mart, 24h Convenience Store & Sealed Pharmacy Interiors (12 Gold Standard Sprites)
Locked palette: harness/object-gen-v2/palettes/occult-zombie.json (pv=0, av=0, #000000=0)

Reference anchors matched:
  - harness/object-gen-v2/references/mc-c-campus-aid-counter.png
  - harness/object-gen-v2/references/mc-c-campus-carrel.png
  - harness/object-gen-v2/references/mc-c-campus-bus-shelter.png

Sprites authored (16px grid, ZERO text/letters/Hangul/Hanja/numbers, emerald-green medical cross):
  1.  oz-f18-in-dairy-beverage-cooler      (4x3 = 64x48 px, tall_furniture) — 유리 금간 마트 음료 냉장 진열장
  2.  oz-f18-in-ransacked-gondola-shelf    (4x2 = 64x32 px, low_furniture)  — 약탈당한 마트 매대 선반
  3.  oz-f18-in-toppled-shopping-carts     (3x2 = 48x32 px, low_furniture)  — 뒤엉킨 마트 쇼핑카트·바구니
  4.  oz-f18-in-mart-checkout-lane         (4x2 = 64x32 px, low_furniture)  — 방치된 마트 계산대 컨베이어
  5.  oz-f18-in-pharmacy-pill-counter      (3x2 = 48x32 px, low_furniture)  — 약국 조제실 유리 카운터
  6.  oz-f18-in-convenience-cup-noodle-bar (3x2 = 48x32 px, low_furniture)  — 편의점 컵라면 온수기·전자레인지 바
  7.  oz-f18-in-cardboard-box-pallet       (3x2 = 48x32 px, container)      — 창고 구호물자 박스 팔레트
  8.  oz-f18-in-pharmacy-herb-cabinet      (3x3 = 48x48 px, tall_furniture) — 약국 전문의약품·한약장 선반
  9.  oz-f18-in-ice-cream-chest-freezer    (3x2 = 48x32 px, low_furniture)  — 성애 낀 아이스크림 평대 냉동고
  10. oz-f18-in-atm-kiosk-smashed          (2x3 = 32x48 px, tall_furniture) — 방치된 편의점 현금인출기 단말기
  11. oz-f18-in-mart-security-shutter-in   (4x3 = 64x48 px, structure)      — 마트 내부 철제 방화 셔터
  12. oz-f18-in-spilled-rice-sack-pile     (2x2 = 32x32 px, container)      — 비축 쌀포대·생수통 더미
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import load_palette as load_allowed_rgb, verify_sprite  # noqa: E402

RGBA = Tuple[int, int, int, int]
Palette = Dict[str, List[RGBA]]

DEFAULT_PALETTE = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = REPO_ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "meta_v43.json"


# =============================================================================
# Locked Palette Loader & Crisp 1x Binary-Alpha Pixel Canvas
# =============================================================================


def load_ramps(path: Path) -> Palette:
    raw = json.loads(path.read_text(encoding="utf-8"))
    pal: Palette = {}
    for ramp_name, hex_list in raw["ramps"].items():
        cols: List[RGBA] = []
        for hx in hex_list:
            h = hx.strip().lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black #000000 forbidden in {ramp_name}")
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        pal[ramp_name] = cols
    return pal


def hnoise(x: int, y: int, seed: int = 0) -> int:
    """Deterministic spatial hash in 0..255."""
    n = ((x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)) & 0xFFFFFFFF
    n = (((n >> 13) ^ n) * 1274126177) & 0xFFFFFFFF
    return ((n >> 16) ^ n) & 0xFF


class PixelCanvas:
    """Integer-grid RGBA canvas guaranteeing strict binary alpha (0 or 255)."""

    def __init__(self, width: int, height: int) -> None:
        if width <= 0 or height <= 0 or width % 16 != 0 or height % 16 != 0:
            raise ValueError(f"Dimensions {width}x{height} must be multiples of 16")
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()

    def put(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def put_under(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        lo_x, hi_x = (x0, x1) if x0 <= x1 else (x1, x0)
        lo_y, hi_y = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, lo_y), min(self.h, hi_y + 1)):
            for x in range(max(0, lo_x), min(self.w, hi_x + 1)):
                self.px[x, y] = col

    def rect_outline(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        lo, hi = (x0, x1) if x0 <= x1 else (x1, x0)
        if 0 <= y < self.h:
            for x in range(max(0, lo), min(self.w, hi + 1)):
                self.px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        lo, hi = (y0, y1) if y0 <= y1 else (y1, y0)
        if 0 <= x < self.w:
            for y in range(max(0, lo), min(self.h, hi + 1)):
                self.px[x, y] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def drop_shadow_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        core_col: RGBA,
        rim_col: RGBA,
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                edge = (x == x0 or x == x1 or y == y0 or y == y1)
                self.put_under(x, y, rim_col if edge else core_col)


def draw_box_34(
    c: PixelCanvas,
    x0: int,
    y_top: int,
    x1: int,
    y_split: int,
    y_bot: int,
    *,
    outline: RGBA,
    top_light: RGBA,
    top_mid: RGBA,
    top_edge: RGBA,
    front_light: RGBA,
    front_mid: RGBA,
    front_dark: RGBA,
    seed: int = 11,
) -> None:
    """Crisp 3/4 box with visible top plane (y_top..y_split) and front face (y_split..y_bot)."""
    # Top plane
    c.fill_rect(x0, y_top, x1, y_split, top_mid)
    c.hline(x0 + 1, x1 - 1, y_top + 1, top_light)
    c.vline(x0 + 1, y_top + 1, y_split - 1, top_light)
    for y in range(y_top + 2, y_split):
        for x in range(x0 + 2, x1):
            n = hnoise(x, y, seed)
            if n < 36:
                c.put(x, y, top_light)
            elif n > 224:
                c.put(x, y, top_edge)
    c.hline(x0 + 1, x1 - 1, y_split, top_edge)

    # Front face
    c.fill_rect(x0, y_split + 1, x1, y_bot, front_mid)
    c.hline(x0 + 1, x1 - 1, y_split + 1, front_light)
    c.vline(x0 + 1, y_split + 1, y_bot - 1, front_light)
    c.vline(x1 - 1, y_split + 1, y_bot - 1, front_dark)
    c.hline(x0 + 1, x1 - 1, y_bot - 1, front_dark)
    for y in range(y_split + 2, y_bot - 1):
        for x in range(x0 + 2, x1 - 1):
            n = hnoise(x, y, seed + 29)
            if y > (y_split + y_bot) // 2 and n > 175:
                c.put(x, y, front_dark)
            elif y <= (y_split + y_bot) // 2 and n < 35:
                c.put(x, y, front_light)

    # Crisp non-black outline with rounded top corners
    c.hline(x0 + 1, x1 - 1, y_top, outline)
    c.hline(x0, x1, y_bot, outline)
    c.vline(x0, y_top + 1, y_bot, outline)
    c.vline(x1, y_top + 1, y_bot, outline)
    c.hline(x0, x1, y_split + 1, top_light if y_bot - y_split > 4 else front_light)
    c.put(x0, y_split + 1, outline)
    c.put(x1, y_split + 1, outline)


def draw_water_bottle_mini(
    c: PixelCanvas, x: int, y: int, pal: Palette, horizontal: bool = False
) -> None:
    """Tiny 2L PET water bottle (upright 3x6 or horizontal 6x3)."""
    gl = pal["glass"]
    bl = pal["blue"]
    wh = pal["white"]
    if not horizontal:
        c.put(x + 1, y, bl[3])  # blue cap
        c.fill_rect(x, y + 1, x + 2, y + 5, gl[3])
        c.vline(x, y + 1, y + 4, gl[5])
        c.put(x + 1, y + 2, wh[5])
        c.vline(x + 2, y + 2, y + 5, gl[1])
        c.hline(x, x + 2, y + 5, gl[0])
    else:
        c.put(x, y + 1, bl[3])
        c.fill_rect(x + 1, y, x + 5, y + 2, gl[3])
        c.hline(x + 1, x + 4, y, gl[5])
        c.put(x + 2, y + 1, wh[5])
        c.hline(x + 1, x + 5, y + 2, gl[1])


# =============================================================================
# 1. oz-f18-in-dairy-beverage-cooler (64x48, tall_furniture)
#    유리 금간 마트 음료 냉장 진열장
# =============================================================================


def build_dairy_beverage_cooler(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 48)
    st = pal["steel"]
    cw = pal["coolwhite"]
    wh = pal["white"]
    gl = pal["glass"]
    tl = pal["teal"]
    bl = pal["blue"]
    gr = pal["green"]
    yl = pal["yellow"]
    og = pal["orange"]
    rd = pal["red"]
    kr = pal["kuro"]
    ink = pal["ink"]

    # Ground contact shadow (bottom-right offset for top-left light)
    c.drop_shadow_box(3, 43, 62, 46, ink[0], kr[1])

    # Main 3/4 commercial chiller cabinet shell:
    # Top roof slab y=2..11 (10px deep 3/4 top!), body y=12..44
    draw_box_34(
        c,
        2,
        2,
        60,
        11,
        44,
        outline=st[0],
        top_light=cw[4],
        top_mid=cw[2],
        top_edge=st[3],
        front_light=cw[3],
        front_mid=st[3],
        front_dark=st[1],
        seed=101,
    )

    # Rooftop dual condenser evaporator housings & copper/steel refrigerant line
    for vx in (7, 35):
        c.fill_rect(vx, 4, vx + 17, 9, st[2])
        c.rect_outline(vx, 4, vx + 17, 9, st[0])
        c.hline(vx + 1, vx + 16, 5, st[4])
        for lx in range(vx + 2, vx + 16, 2):
            c.vline(lx, 6, 8, ink[0])
            c.vline(lx + 1, 6, 8, st[3])
    # Top-right refrigerant conduit & junction box
    c.fill_rect(54, 4, 58, 8, st[1])
    c.put(55, 5, st[4])
    c.hline(25, 34, 6, og[3])  # insulated copper line
    c.hline(25, 34, 7, st[1])

    # Header light-canopy fascia (y=12..15, ZERO text — geometric mint/teal bar)
    c.fill_rect(3, 12, 59, 15, tl[1])
    c.hline(3, 59, 12, cw[5])
    c.hline(4, 30, 13, tl[4])
    c.hline(4, 28, 14, wh[5])  # lit LED strip on left bays
    # Flickering / dead LED strip over bay 3-4
    c.hline(32, 43, 13, tl[2])
    c.hline(45, 57, 13, tl[3])
    c.hline(47, 55, 14, cw[4])
    c.hline(3, 59, 15, st[0])

    # Lower compressor intake louver grille (y=40..44)
    c.fill_rect(3, 40, 59, 44, st[1])
    c.hline(3, 59, 40, st[0])
    for gy in (41, 43):
        for gx in range(5, 57, 4):
            c.hline(gx, gx + 2, gy, ink[0])
    # Leveling feet
    for fx in (5, 20, 41, 56):
        c.fill_rect(fx, 44, fx + 2, 45, kr[0])
    # Digital thermostat LED dot (geometric, no digits) on bottom-left grille
    c.fill_rect(52, 41, 56, 43, ink[0])
    c.put(53, 42, gr[4])
    c.put(55, 42, tl[4])

    # 4 vertical refrigerated display bays (y=16..39)
    bays = [(4, 16), (18, 30), (32, 44), (46, 58)]
    shelf_ys = [22, 28, 34, 39]

    for idx, (bx0, bx1) in enumerate(bays):
        # Aluminium mullion frame
        c.rect_outline(bx0 - 1, 16, bx1 + 1, 39, st[0])
        if idx != 2:
            c.vline(bx0, 16, 39, st[4])
            c.vline(bx1, 16, 39, st[2])

        # Chiller interior backwall (dim LED blue-slate glow, darker in bay 2/3)
        lit_col = gl[2] if idx in (0, 3) else gl[1]
        deep_col = gl[1] if idx in (0, 3) else gl[0]
        c.fill_rect(bx0 + 1, 17, bx1 - 1, 38, lit_col)
        # Vertical interior LED tube on left edge of bay
        if idx in (0, 1, 3):
            c.vline(bx0 + 1, 17, 37, gl[5] if idx != 1 else gl[4])
        for sy in shelf_ys[:-1]:
            c.hline(bx0 + 1, bx1 - 1, sy, st[4])
            c.hline(bx0 + 1, bx1 - 1, sy + 1, deep_col)

        # Populate dairy cartons, milk jugs, beverage cans & water bottles per bay
        if idx == 0:
            # Top shelf: gabled white/mint milk cartons
            for mx, col_b in ((6, gr[3]), (9, bl[3]), (12, tl[3])):
                c.put(mx + 1, 18, wh[6])
                c.fill_rect(mx, 19, mx + 2, 21, wh[5])
                c.hline(mx, mx + 2, 20, col_b)
            # Mid shelf: beverage cans (half looted)
            for cx, cc in ((6, rd[3]), (8, bl[4]), (13, gr[3])):
                c.fill_rect(cx, 25, cx + 1, 27, cc)
                c.put(cx, 25, wh[5])
            # Bottom shelf: large 1.8L milk & juice jugs
            c.fill_rect(6, 30, 8, 33, wh[5])
            c.put(7, 29, bl[4])
            c.fill_rect(10, 30, 12, 33, yl[4])
            c.put(11, 29, og[3])
            # Well base: yogurt multipacks
            c.fill_rect(6, 36, 10, 38, cw[4])
            c.hline(6, 10, 36, rd[3])
            c.fill_rect(12, 36, 14, 38, bl[3])
        elif idx == 1:
            # Cracked closed door bay — sparser looted stock
            c.fill_rect(20, 19, 22, 21, wh[5])
            c.hline(20, 22, 20, gr[4])
            # Tipped bottle on mid shelf
            c.fill_rect(22, 26, 27, 27, gl[5])
            c.put(21, 26, bl[3])
            # Bottom shelf: 2 PET bottles
            for px in (20, 26):
                c.fill_rect(px, 30, px + 1, 33, gl[4])
                c.put(px, 29, bl[4])
            c.fill_rect(23, 36, 27, 38, tl[3])
        elif idx == 2:
            # OPEN / AJAR RANSACKED BAY — dark interior cavity exposed!
            c.fill_rect(bx0, 17, bx1, 38, ink[0])
            for sy in shelf_ys[:-1]:
                c.hline(bx0 + 1, bx1 - 1, sy, st[3])
            # One lonely tipped carton & spilled milk puddle on shelf
            c.fill_rect(34, 20, 37, 21, wh[4])
            c.put(35, 20, gr[3])
            c.hline(35, 39, 22, wh[5])  # milk drip
            c.vline(37, 23, 25, wh[4])
            c.fill_rect(39, 31, 41, 33, og[3])
            c.fill_rect(34, 36, 36, 38, gl[4])
        else:
            # Bay 4: bottled water & canned coffee rows
            for px in (48, 51, 54):
                c.fill_rect(px, 18, px + 1, 21, gl[5])
                c.put(px, 17, bl[3])
            for cx, cc in ((48, yl[3]), (50, yl[3]), (54, rd[2])):
                c.fill_rect(cx, 25, cx + 1, 27, cc)
            c.fill_rect(48, 30, 51, 33, wh[5])
            c.hline(48, 51, 31, tl[3])
            c.fill_rect(53, 31, 56, 33, gr[3])
            c.fill_rect(49, 36, 55, 38, bl[3])
            c.hline(49, 55, 36, wh[5])

        # Closed glass door sheen + vertical chrome handle for bays 0, 1, 3
        if idx in (0, 1, 3):
            # Diagonal specular glass reflection streaks
            c.line(bx0 + 2, 21, bx0 + 6, 17, gl[6])
            c.line(bx0 + 3, 28, bx0 + 9, 22, gl[5])
            c.line(bx0 + 5, 36, bx0 + 10, 31, gl[5])
            # Chrome vertical handle on left side of door
            hx = bx1 - 1 if idx == 0 else bx0 + 1
            c.vline(hx, 24, 31, st[6])
            c.put(hx, 23, st[2])
            c.put(hx, 32, st[2])

        # Spiderweb fracture on closed door bay 1
        if idx == 1:
            cx, cy = 24, 25
            c.put(cx, cy, ink[0])
            c.line(cx, cy, cx - 4, cy - 4, wh[6])
            c.line(cx, cy, cx + 4, cy - 3, gl[6])
            c.line(cx, cy, cx - 3, cy + 5, gl[6])
            c.line(cx, cy, cx + 4, cy + 6, wh[5])
            c.line(cx + 1, cy, cx + 4, cy + 1, ink[0])

    # Bay 2 swinging AJAR cracked glass door leaf (angled forward-right x=40..48, y=15..43)
    # Hinged at right mullion x=45, jutting forward to y=43
    for dy in range(0, 25):
        y = 16 + dy
        # Slanted top/bottom parallax of open glass door leaf
        c.vline(45, y, y + 3, st[3])
        for dx in range(0, 6):
            x = 40 + dx
            yy = y + (5 - dx) // 2
            if dx in (0, 5) or dy in (0, 24):
                c.put(x, yy, st[4] if dx == 0 else st[1])
            else:
                # Cracked translucent-look dithered glass over frame
                if (x + yy) % 2 == 0:
                    c.put(x, yy, gl[5] if dx < 3 else gl[3])
    # Jagged shattered hole & crack lines in the ajar door leaf
    c.line(41, 24, 44, 21, wh[6])
    c.line(41, 25, 44, 29, wh[6])
    c.fill_rect(42, 25, 43, 27, ink[0])
    # Door handle on swinging edge x=40
    c.vline(39, 26, 33, st[6])
    c.vline(40, 26, 33, st[1])

    # Shattered glass shards & spilled milk/water puddle in front of open bay 2 (y=44..47)
    for sx, sy, scol in (
        (33, 45, gl[6]),
        (35, 46, wh[6]),
        (38, 45, gl[5]),
        (39, 46, gl[6]),
        (42, 46, wh[5]),
        (31, 46, gl[4]),
    ):
        c.put(sx, sy, scol)

    return c


# =============================================================================
# 2. oz-f18-in-ransacked-gondola-shelf (64x32, low_furniture)
#    약탈당한 마트 매대 선반
# =============================================================================


def build_ransacked_gondola_shelf(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 32)
    st = pal["steel"]
    cw = pal["coolwhite"]
    wh = pal["white"]
    kr = pal["kuro"]
    ink = pal["ink"]
    rd = pal["red"]
    og = pal["orange"]
    yl = pal["yellow"]
    bl = pal["blue"]
    gr = pal["green"]
    tl = pal["teal"]
    ch = pal["cha"]

    # Contact shadow under gondola + spilled floor loot
    c.drop_shadow_box(4, 24, 60, 29, ink[0], kr[1])

    # Rear-side top merchandise peeking behind central gondola spine (3/4 double-sided cue, y=2..6)
    c.fill_rect(6, 4, 57, 7, cw[1])
    c.hline(6, 57, 3, st[1])
    # Rear carton tops peeking over spine
    c.fill_rect(9, 2, 14, 5, ch[4])
    c.hline(9, 14, 2, ch[6])
    c.fill_rect(16, 3, 20, 5, bl[3])
    c.fill_rect(29, 2, 34, 5, og[3])
    c.hline(29, 34, 2, og[5])
    c.fill_rect(45, 3, 51, 5, gr[3])

    # Central double-sided steel spine top cap (y=5..8, clear 3/4 top bar)
    c.fill_rect(4, 5, 59, 7, cw[4])
    c.hline(4, 59, 5, wh[6])
    c.hline(4, 59, 7, st[2])
    c.rect_outline(4, 5, 59, 26, st[0])

    # Perforated white steel pegboard backing (y=8..24) divided into 3 bays by steel uprights
    c.fill_rect(5, 8, 58, 24, cw[3])
    for py in range(9, 23, 2):
        for px in range(7, 57, 3):
            c.put(px, py, cw[1])

    uprights = [5, 22, 40, 58]
    for ux in uprights:
        c.vline(ux, 5, 26, st[1])
        c.vline(ux + 1 if ux < 58 else ux - 1, 6, 25, st[4])

    # 3 bays: (6..21), (23..39), (41..57)
    # Upper shelf y=12..14, middle shelf y=18..20 (tilted/collapsed right end in bay 2!), base deck y=23..26
    # Bay 1 & Bay 3 intact shelves
    for bx0, bx1 in ((6, 21), (41, 57)):
        for sy in (12, 18):
            c.fill_rect(bx0, sy, bx1, sy + 1, cw[5])
            c.hline(bx0, bx1, sy + 2, tl[2])  # green/teal price rail strip (ZERO text)
            # Tiny blank white price tag slips (2x1 px, zero digits)
            for tx in range(bx0 + 2, bx1 - 2, 5):
                c.hline(tx, tx + 1, sy + 2, wh[5])

    # Bay 2 (x=23..39): ransacked — upper shelf half-empty, middle shelf unhooked & sagging!
    c.fill_rect(23, 12, 39, 13, cw[5])
    c.hline(23, 39, 14, tl[2])
    # Tilted sagging middle shelf from (23,17) down to (39,21)
    for dx in range(17):
        sx = 23 + dx
        sy = 17 + (dx * 3) // 16
        c.put(sx, sy, cw[5])
        c.put(sx, sy + 1, st[2])

    # Deep 3/4 bottom gondola base deck (y=23..26, protrudes 2px forward to x=4..59)
    c.fill_rect(4, 23, 59, 25, cw[4])
    c.hline(4, 59, 23, wh[6])
    c.hline(4, 59, 25, tl[2])
    c.hline(4, 59, 26, st[0])
    for tx in (8, 16, 27, 35, 45, 53):
        c.hline(tx, tx + 2, 25, wh[5])

    # Merchandise on shelves (half-stripped with ransacked empty gaps):
    # Bay 1 upper: canned tuna/corn stacks
    for cx, cc in ((7, yl[4]), (9, yl[4]), (12, bl[4])):
        c.fill_rect(cx, 9, cx + 1, 11, cc)
        c.put(cx, 9, st[6])
    # Bay 1 mid: orange/red 5-pack ramyeon bundles
    c.fill_rect(7, 15, 12, 17, rd[3])
    c.hline(7, 12, 15, rd[5])
    c.put(9, 16, yl[4])
    c.fill_rect(15, 16, 19, 17, og[3])  # knocked flat pack
    # Bay 1 base: cereal box & bottled oil
    c.fill_rect(7, 20, 10, 23, yl[3])
    c.hline(7, 10, 20, yl[5])
    c.put(8, 21, gr[3])
    c.fill_rect(17, 21, 19, 23, yl[4])

    # Bay 2 upper: single tipped box & empty hooks
    c.fill_rect(25, 9, 28, 11, bl[3])
    c.hline(25, 28, 9, bl[5])
    # Bay 2 sagging shelf: sliding tin cans
    c.fill_rect(26, 15, 27, 17, st[5])
    c.fill_rect(32, 17, 34, 18, rd[3])
    # Bay 2 base: torn cardboard carton
    c.fill_rect(24, 21, 29, 23, ch[4])
    c.hline(24, 28, 21, ch[6])

    # Bay 3 upper: green/white snack & tissue boxes
    c.fill_rect(43, 8, 47, 11, wh[5])
    c.hline(43, 47, 9, tl[3])
    c.fill_rect(52, 9, 55, 11, gr[3])
    c.hline(52, 55, 9, gr[5])
    # Bay 3 mid: red spicy ramyeon pack + gap
    c.fill_rect(49, 15, 55, 17, rd[2])
    c.hline(49, 55, 15, og[4])
    # Bay 3 base: bottled water & canned goods
    c.fill_rect(42, 20, 45, 23, bl[3])
    c.hline(42, 45, 20, wh[5])
    c.fill_rect(47, 21, 49, 23, st[5])

    # Spilled loot scattered on floor in front of gondola (y=26..30)
    # Fallen brown ration box (x=13..20, y=26..30)
    draw_box_34(
        c,
        13,
        25,
        20,
        27,
        30,
        outline=ch[1],
        top_light=ch[6],
        top_mid=ch[5],
        top_edge=ch[3],
        front_light=ch[4],
        front_mid=ch[3],
        front_dark=ch[2],
        seed=205,
    )
    c.hline(15, 18, 26, yl[4])  # packing tape strip
    # Spilled orange ramyeon packets & rolling tin cans around bay 2-3 floor
    c.fill_rect(31, 27, 36, 29, og[3])
    c.rect_outline(31, 27, 36, 29, rd[1])
    c.put(33, 28, yl[4])
    # Rolling tin can
    c.fill_rect(25, 28, 28, 29, st[5])
    c.put(26, 28, bl[3])
    c.put(25, 29, st[1])
    # Fallen red snack pack on right
    c.fill_rect(46, 27, 51, 29, rd[3])
    c.hline(47, 50, 27, rd[5])
    c.put(49, 28, wh[5])
    draw_water_bottle_mini(c, 53, 27, pal, horizontal=True)

    return c


# =============================================================================
# 3. oz-f18-in-toppled-shopping-carts (48x32, low_furniture)
#    뒤엉킨 마트 쇼핑카트·바구니
# =============================================================================


def build_toppled_shopping_carts(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    st = pal["steel"]
    wh = pal["white"]
    rd = pal["red"]
    bl = pal["blue"]
    gl = pal["glass"]
    ch = pal["cha"]
    kr = pal["kuro"]
    ink = pal["ink"]

    # Ground contact shadows for upright cart, tipped cart & spilled baskets
    c.drop_shadow_box(3, 23, 24, 27, ink[0], kr[1])
    c.drop_shadow_box(16, 25, 45, 30, ink[0], kr[1])

    # --- A. Upright 3/4 Supermarket Wire Shopping Cart (left: x=2..23, y=2..26) ---
    # Lower tubular chassis & 4 swivel caster wheels
    for wx, wy in ((5, 24), (19, 24), (8, 22), (21, 22)):
        c.fill_rect(wx, wy, wx + 2, wy + 2, kr[0])
        c.put(wx + 1, wy, st[4])
    c.hline(5, 20, 22, st[2])
    c.hline(6, 21, 23, st[4])
    c.line(5, 22, 6, 16, st[3])

    # Supplies sitting INSIDE upright wire basket (drawn before front mesh!)
    # Cardboard box + blue water 6-pack inside basket
    c.fill_rect(8, 10, 14, 16, ch[4])
    c.hline(8, 14, 10, ch[6])
    c.fill_rect(15, 11, 20, 16, bl[3])
    c.hline(15, 20, 11, gl[5])

    # Rear basket mesh & red child-seat flap (x=5..21, y=5..16)
    c.rect_outline(5, 5, 22, 17, st[1])
    # Red child seat back inside rear of cart
    c.fill_rect(6, 6, 8, 12, rd[3])
    c.vline(6, 6, 12, rd[4])
    # Red push-handle bar at top-left (x=2..6, y=3..6)
    c.fill_rect(2, 3, 5, 5, rd[3])
    c.hline(2, 5, 3, rd[5])
    c.put(2, 4, rd[1])
    c.line(4, 5, 6, 8, st[4])

    # 3/4 Wire basket upper rim oval/rectangle (y=5..8)
    c.hline(5, 22, 5, st[5])
    c.hline(6, 21, 8, st[6])
    c.vline(5, 5, 17, st[4])
    c.vline(22, 5, 16, st[3])
    # Red plastic corner bumpers
    for bx, by in ((5, 5), (22, 5), (5, 8), (22, 8)):
        c.put(bx, by, rd[3])

    # Open chrome wire grid across front face of basket (x=6..21, y=9..17)
    for gx in range(7, 22, 3):
        c.vline(gx, 8, 17, st[5] if gx < 15 else st[3])
    for gy in (11, 14, 17):
        c.hline(5, 22, gy, st[4] if gy < 17 else st[2])

    # --- B. Upside-down Red Plastic Hand-Basket behind tipped cart (x=31..42, y=6..13) ---
    draw_box_34(
        c,
        31,
        6,
        42,
        8,
        13,
        outline=rd[0],
        top_light=rd[4],
        top_mid=rd[3],
        top_edge=rd[2],
        front_light=rd[3],
        front_mid=rd[2],
        front_dark=rd[1],
        seed=307,
    )
    for gx in range(33, 41, 2):
        c.vline(gx, 9, 11, ink[0])
    c.hline(33, 40, 13, wh[4])  # folded white plastic handle

    # --- C. Tipped-Over Wire Shopping Cart on its side (right: x=22..45, y=12..27) ---
    # Mouth of basket facing left-front (x=22..27, y=13..25), tapered base & splayed wheels on right (x=39..45)
    c.rect_outline(23, 13, 39, 25, st[1])
    # Open mouth rim on left (3/4 ellipse/rectangle x=22..26, y=13..25)
    c.rect_outline(22, 13, 26, 25, st[5])
    c.fill_rect(23, 14, 25, 24, ink[0])  # dark open interior mouth
    for bx, by in ((22, 13), (26, 13), (22, 25), (26, 25)):
        c.put(bx, by, rd[3])
    # Side wire lattice of toppled cart (x=27..39, y=13..25)
    c.hline(26, 39, 13, st[6])
    c.hline(26, 39, 16, st[4])
    c.hline(26, 39, 19, st[4])
    c.hline(26, 39, 22, st[3])
    c.hline(26, 39, 25, st[1])
    for gx in range(28, 39, 3):
        c.vline(gx, 14, 24, st[4] if gx < 34 else st[3])
    # Red handle bar sticking up-back on toppled cart
    c.fill_rect(24, 10, 27, 12, rd[3])
    c.put(25, 10, rd[5])
    # Splayed undercarriage & 4 caster wheels sticking out on right (x=39..45, y=14..26)
    c.vline(40, 14, 25, st[3])
    c.vline(41, 15, 24, st[1])
    for wy in (14, 18, 22, 25):
        wx = 42 if wy in (14, 22) else 43
        c.fill_rect(wx, wy, wx + 2, wy + 1, kr[0])
        c.put(wx, wy, st[4])

    # --- D. Front Red Plastic Hand-Basket tilted in foreground (x=14..25, y=20..28) ---
    c.fill_rect(14, 20, 24, 22, rd[4])  # rim
    c.fill_rect(15, 21, 23, 22, ink[0])  # open basket interior
    # Water bottle inside red hand-basket
    c.fill_rect(17, 20, 21, 22, gl[4])
    c.put(16, 21, bl[4])
    c.fill_rect(15, 23, 23, 27, rd[3])
    c.rect_outline(14, 20, 24, 28, rd[0])
    c.hline(14, 24, 20, rd[5])
    for gx in (16, 18, 20, 22):
        c.vline(gx, 24, 26, rd[0])
    # White wire/plastic carry handles flopped open
    c.hline(16, 22, 19, wh[5])
    c.put(15, 20, wh[4])
    c.put(23, 20, wh[4])

    # --- E. Spilled Bottled Water on Floor (y=26..30) ---
    draw_water_bottle_mini(c, 28, 27, pal, horizontal=True)
    draw_water_bottle_mini(c, 35, 26, pal, horizontal=True)
    draw_water_bottle_mini(c, 9, 26, pal, horizontal=True)

    return c


# =============================================================================
# 4. oz-f18-in-mart-checkout-lane (64x32, low_furniture)
#    방치된 마트 계산대 컨베이어
# =============================================================================


def build_mart_checkout_lane(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 32)
    st = pal["steel"]
    cw = pal["coolwhite"]
    wh = pal["white"]
    asp = pal["asphalt"]
    kr = pal["kuro"]
    ink = pal["ink"]
    tl = pal["teal"]
    gl = pal["glass"]
    bl = pal["blue"]
    gr = pal["green"]
    yl = pal["yellow"]
    og = pal["orange"]
    rd = pal["red"]

    # Floor contact shadow
    c.drop_shadow_box(3, 25, 62, 30, ink[0], kr[1])

    # Main checkout lane counter body:
    # 3/4 top deck y=9..17 (9px deep!), front body y=18..28
    draw_box_34(
        c,
        2,
        9,
        60,
        17,
        28,
        outline=st[0],
        top_light=st[6],
        top_mid=st[4],
        top_edge=st[2],
        front_light=cw[4],
        front_mid=cw[3],
        front_dark=cw[1],
        seed=401,
    )

    # Supermarket teal/emerald front trim band & black rubber cart-bumper rail (ZERO text)
    c.fill_rect(3, 19, 59, 21, tl[2])
    c.hline(3, 59, 19, tl[4])
    c.hline(3, 59, 24, kr[1])  # rubber bumper guard
    c.hline(3, 59, 25, st[3])
    c.fill_rect(3, 27, 59, 28, kr[0])  # recessed kickplate

    # --- Left Section: Black Motorized Conveyor Belt (x=4..34, y=10..16) ---
    c.fill_rect(4, 10, 34, 16, asp[1])
    c.rect_outline(4, 10, 34, 16, kr[0])
    c.hline(4, 34, 9, st[5])  # top stainless rail
    c.hline(4, 34, 17, st[5])  # front stainless rail
    # Subtle rubber belt texture & roller seam
    for bx in range(7, 33, 6):
        c.vline(bx, 11, 15, asp[0])
        c.vline(bx + 1, 11, 15, asp[2])
    # Yellow/black next-customer divider bar on belt (x=15..16, y=10..16, ZERO text)
    c.vline(15, 10, 16, yl[4])
    c.vline(16, 10, 16, kr[1])
    # Abandoned items left mid-scan on belt: milk carton (x=8..11) & orange snack box (x=22..26)
    c.fill_rect(8, 8, 11, 13, wh[5])
    c.rect_outline(8, 8, 11, 13, cw[0])
    c.hline(8, 11, 9, gr[3])
    c.fill_rect(22, 10, 26, 14, og[3])
    c.hline(22, 26, 10, og[5])
    c.put(24, 12, yl[4])
    # Optical belt sensor eye at end of belt
    c.put(34, 11, rd[4])

    # --- Center Section: Bi-Optic Flatbed Barcode Scanner + Dual-Screen POS (x=35..48) ---
    # Flush stainless scanner bed with glowing cyan/green scan window (x=36..43, y=11..15)
    c.fill_rect(35, 10, 46, 16, st[4])
    c.rect_outline(35, 10, 46, 16, st[1])
    c.fill_rect(37, 11, 42, 15, gl[2])
    c.line(38, 14, 41, 11, gl[6])
    c.hline(38, 41, 13, tl[4])  # active laser scan line

    # Dual-screen POS terminal rising behind scanner (x=36..47, y=1..10, ZERO letters/numbers!)
    # Pole mount
    c.fill_rect(40, 8, 42, 10, kr[1])
    # Rear customer-facing display (tilted up-left x=35..41, y=2..7)
    c.fill_rect(35, 2, 41, 7, kr[1])
    c.rect_outline(35, 2, 41, 7, kr[0])
    c.fill_rect(36, 3, 40, 6, bl[2])
    c.hline(37, 39, 4, tl[4])
    c.put(37, 5, wh[5])
    # Main cashier touchscreen monitor (x=40..48, y=2..9)
    c.fill_rect(40, 2, 48, 9, kr[2])
    c.rect_outline(40, 2, 48, 9, kr[0])
    c.hline(41, 47, 2, st[4])
    c.fill_rect(41, 3, 47, 8, gl[2])
    # Crisp geometric POS grid blocks (strictly non-text UI tiles)
    c.fill_rect(42, 4, 43, 5, gr[4])
    c.fill_rect(45, 4, 46, 5, yl[4])
    c.fill_rect(42, 6, 44, 7, wh[5])
    c.put(46, 7, tl[4])
    # Handheld barcode gun lying on counter beside POS
    c.fill_rect(45, 13, 48, 15, kr[1])
    c.put(45, 13, rd[4])

    # --- Pried-Open Cash Drawer jutting forward out of front apron! (x=36..48, y=16..24) ---
    c.drop_shadow_box(36, 22, 49, 26, ink[0], kr[1])
    # Drawer tray 3/4 interior (y=16..21) & front face (y=21..24)
    c.fill_rect(36, 16, 48, 21, kr[0])
    c.rect_outline(36, 16, 48, 24, kr[0])
    c.vline(36, 16, 23, st[4])
    c.vline(48, 16, 23, st[2])
    # Cash slot dividers inside pried drawer
    for dx in (39, 42, 45):
        c.vline(dx, 17, 20, kr[2])
    c.hline(37, 47, 19, kr[2])
    # One stray green paper bill & brass coin left in ransacked tray
    c.fill_rect(37, 17, 38, 18, gr[3])
    c.put(43, 20, yl[4])
    # Drawer front face with bent lock cylinder
    c.fill_rect(37, 21, 47, 23, st[3])
    c.hline(37, 47, 21, st[5])
    c.put(42, 22, ink[0])  # pried keyhole
    # Stray green bill & coins spilled onto floor below drawer
    c.fill_rect(39, 28, 42, 29, gr[3])
    c.put(40, 28, gr[5])
    c.put(45, 29, yl[4])
    c.put(36, 29, yl[3])

    # --- Right Section: Stainless Bagging Well & Crumpled Plastic Bag (x=49..59, y=10..16) ---
    c.fill_rect(49, 10, 59, 16, st[2])
    c.rect_outline(49, 10, 59, 16, st[0])
    c.hline(50, 58, 11, st[1])
    c.vline(50, 11, 15, st[1])
    # Crumpled white plastic mart bag left in bagging well
    c.fill_rect(52, 11, 57, 15, wh[4])
    c.hline(53, 56, 11, wh[6])
    c.put(52, 10, wh[5])  # bag handle ear
    c.put(57, 10, wh[5])
    c.put(54, 13, cw[2])

    return c


# =============================================================================
# 5. oz-f18-in-pharmacy-pill-counter (48x32, low_furniture)
#    약국 조제실 유리 카운터
#    CRITICAL: Crisp emerald green cross (`green[4]`), STRICTLY ZERO RED PIXELS!
# =============================================================================


def build_pharmacy_pill_counter(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    wh = pal["white"]
    cw = pal["coolwhite"]
    st = pal["steel"]
    gl = pal["glass"]
    gr = pal["green"]
    tl = pal["teal"]
    bl = pal["blue"]
    yl = pal["yellow"]
    ch = pal["cha"]
    kr = pal["kuro"]
    ink = pal["ink"]

    # Ground contact shadow
    c.drop_shadow_box(3, 26, 46, 30, ink[0], kr[1])

    # Main 3/4 Korean pharmacy counter body:
    # Wide clean white/mint 3/4 countertop y=8..14, front body y=15..28
    draw_box_34(
        c,
        2,
        8,
        45,
        14,
        28,
        outline=cw[0],
        top_light=wh[6],
        top_mid=wh[5],
        top_edge=cw[3],
        front_light=wh[6],
        front_mid=wh[4],
        front_dark=cw[2],
        seed=503,
    )

    # Mint-emerald pharmacy header accent molding under counter lip (y=15..16) & stainless kickplate (y=27..28)
    c.fill_rect(3, 15, 44, 16, tl[3])
    c.hline(3, 44, 15, gr[4])
    c.fill_rect(3, 27, 44, 28, st[2])
    c.hline(3, 44, 28, st[0])

    # --- Left Half (x=4..22): Glazed OTC Medicine Display Showcase ---
    # Top glass window inset in countertop (x=5..21, y=9..13)
    c.fill_rect(5, 9, 21, 13, gl[3])
    c.rect_outline(5, 9, 21, 13, st[2])
    c.line(7, 12, 10, 9, gl[6])
    c.line(14, 12, 17, 9, wh[6])

    # Front glass display window (x=4..22, y=17..26) with 2 shelves of non-red OTC medicines
    c.fill_rect(4, 17, 22, 26, gl[1])
    c.rect_outline(4, 17, 22, 26, st[1])
    c.hline(5, 21, 21, gl[5])  # internal glass shelf
    # Upper showcase shelf (y=18..20): green/blue/yellow/mint medicine boxes
    c.fill_rect(6, 18, 8, 20, gr[4])
    c.hline(6, 8, 18, wh[6])
    c.fill_rect(10, 18, 12, 20, bl[4])
    c.hline(10, 12, 18, bl[5])
    c.fill_rect(14, 18, 16, 20, yl[4])
    c.fill_rect(18, 18, 20, 20, tl[4])
    # Lower showcase shelf (y=22..25): brown/amber vitamin jars (cha/yellow, ZERO red!) & white pill boxes
    c.fill_rect(6, 23, 7, 25, ch[4])
    c.put(6, 22, wh[5])
    c.fill_rect(9, 23, 10, 25, ch[4])
    c.put(9, 22, yl[4])
    c.fill_rect(12, 22, 15, 25, wh[5])
    c.hline(12, 15, 23, gr[4])
    c.fill_rect(17, 23, 20, 25, bl[3])
    c.hline(17, 20, 23, wh[5])
    # Diagonal specular sheen across front showcase glass
    c.line(6, 25, 13, 18, gl[6])
    c.line(15, 25, 19, 21, gl[5])

    # --- Right Half Front Panel (x=23..44, y=17..26): Crisp Emerald Green Pharmacy Cross ---
    c.vline(23, 15, 27, cw[1])
    c.fill_rect(24, 17, 43, 26, wh[5])
    c.rect_outline(25, 17, 42, 26, cw[3])

    # Bold symmetrical 9x9 Emerald Green Cross centered at (cx=33, cy=21):
    # Vertical bar x=32..34, y=17..25; Horizontal bar x=29..37, y=20..22
    # Outer crisp dark-emerald border so it pops unmistakably at 1x!
    c.fill_rect(31, 17, 35, 25, gr[1])
    c.fill_rect(29, 19, 37, 23, gr[1])
    # Core emerald fill (`green[4]`)
    c.fill_rect(32, 18, 34, 24, gr[4])
    c.fill_rect(30, 20, 36, 22, gr[4])
    # Top-left bright emerald highlight (`green[5]`) & bottom-right rich shade (`green[3]`)
    c.hline(32, 34, 18, gr[5])
    c.vline(32, 18, 20, gr[5])
    c.hline(30, 31, 20, gr[5])
    c.hline(32, 34, 24, gr[3])
    c.hline(35, 36, 22, gr[3])
    c.put(33, 21, gr[5])  # crisp center highlight

    # --- Countertop Pharmacy Dispensing Props (y=2..13) ---
    # 1. White porcelain mortar & pestle on left countertop (x=7..12, y=5..11)
    c.fill_rect(7, 7, 11, 10, wh[5])
    c.hline(7, 11, 7, cw[2])  # bowl hollow
    c.hline(8, 10, 6, wh[6])
    c.hline(8, 10, 11, cw[2])
    c.vline(7, 7, 10, wh[6])
    c.vline(11, 8, 10, cw[1])
    c.line(10, 7, 12, 4, wh[6])  # angled porcelain pestle
    c.put(12, 5, cw[2])

    # 2. Blue/stainless triangular pill-counting tray & spatula (x=14..20, y=9..12)
    c.fill_rect(14, 9, 19, 12, bl[4])
    c.rect_outline(14, 9, 19, 12, bl[1])
    c.put(16, 10, wh[6])  # tiny white pills
    c.put(18, 11, gr[5])  # green capsule
    c.put(15, 11, yl[5])

    # 3. Clear acrylic prescription sneeze-guard / pass-through screen (x=24..37, y=2..10)
    c.vline(24, 3, 10, st[3])
    c.vline(37, 3, 10, st[2])
    c.hline(24, 37, 2, st[5])
    # Semi-framed glass barrier with bottom pass-through slot (y=9..10 open)
    c.rect_outline(25, 3, 36, 8, gl[5])
    c.fill_rect(26, 4, 35, 7, gl[4])
    c.line(27, 7, 30, 4, wh[6])
    c.line(32, 7, 34, 5, gl[6])
    # Paper prescription envelope slipped under pass-through slot
    c.fill_rect(28, 10, 33, 12, wh[6])
    c.hline(29, 32, 11, tl[4])

    # 4. Small reagent/medicine vial rack on right end (x=39..43, y=5..11)
    c.fill_rect(39, 8, 43, 11, st[3])
    c.rect_outline(39, 8, 43, 11, st[0])
    # 2 vials (emerald & cobalt caps)
    c.fill_rect(40, 6, 40, 8, ch[4])
    c.put(40, 5, gr[4])
    c.fill_rect(42, 6, 42, 8, gl[5])
    c.put(42, 5, bl[4])

    return c


# =============================================================================
# 6. oz-f18-in-convenience-cup-noodle-bar (48x32, low_furniture)
#    편의점 컵라면 온수기·전자레인지 바
# =============================================================================


def build_convenience_cup_noodle_bar(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    st = pal["steel"]
    wh = pal["white"]
    cw = pal["coolwhite"]
    cd = pal["cedar"]
    fw = pal["floorwood"]
    dw = pal["darkwood"]
    gl = pal["glass"]
    tl = pal["teal"]
    gr = pal["green"]
    bl = pal["blue"]
    yl = pal["yellow"]
    og = pal["orange"]
    rd = pal["red"]
    kr = pal["kuro"]
    ink = pal["ink"]

    # Ground contact shadow for bar frame, trash unit & barstools
    c.drop_shadow_box(3, 25, 45, 30, ink[0], kr[1])

    # --- Eating Bar Counter Structure (x=2..45, top y=11..16, underframe y=17..28) ---
    # Left under-counter convenience-store trash & leftover-broth bin cabinet (x=3..14, y=17..28)
    c.fill_rect(3, 17, 14, 28, cw[2])
    c.rect_outline(3, 17, 14, 28, st[0])
    c.vline(4, 17, 27, cw[4])
    # Round cup/broth chute hole & swing flap
    c.fill_rect(6, 19, 11, 22, ink[0])
    c.hline(6, 11, 19, st[4])
    c.put(8, 20, og[3])  # discarded cup rim peeking inside bin
    c.hline(5, 12, 24, tl[3])  # green recycling accent stripe (ZERO text)

    # Open leg bay under right side of eating counter (x=15..44, y=17..28)
    # Dark rear modesty panel (y=17..23) + steel tubular legs at x=43..44
    c.fill_rect(15, 17, 42, 23, kr[1])
    c.hline(15, 42, 23, kr[0])
    c.fill_rect(43, 17, 44, 28, st[2])
    c.vline(43, 17, 28, st[4])
    c.vline(44, 17, 28, st[0])
    c.hline(15, 43, 25, st[3])  # footrest bar

    # Laminated birch/cedar 3/4 bar countertop slab (x=2..45, y=11..16)
    draw_box_34(
        c,
        2,
        11,
        45,
        15,
        17,
        outline=dw[1],
        top_light=cd[6],
        top_mid=cd[5],
        top_edge=fw[3],
        front_light=fw[4],
        front_mid=fw[2],
        front_dark=dw[2],
        seed=607,
    )

    # --- Appliance 1 (Left): Korean Electric Hot-Water Dispenser (x=4..13, y=2..13) ---
    draw_box_34(
        c,
        4,
        2,
        13,
        4,
        13,
        outline=st[0],
        top_light=wh[6],
        top_mid=cw[4],
        top_edge=st[3],
        front_light=wh[5],
        front_mid=cw[4],
        front_dark=cw[2],
        seed=611,
    )
    c.hline(5, 12, 5, st[3])
    # Vertical glowing blue water-level sight gauge (x=6, y=6..10)
    c.vline(6, 6, 10, gl[2])
    c.vline(6, 7, 10, gl[5])
    # Red hot-water & blue warm-water dispense spigots + drip recess
    c.fill_rect(8, 8, 11, 11, kr[1])
    c.put(9, 7, rd[4])
    c.put(11, 7, bl[4])
    c.put(9, 6, gr[4])  # power indicator dot
    c.hline(7, 12, 12, kr[0])  # black drip tray grate

    # --- Appliance 2 (Center): Convenience Store Microwave Oven (x=15..28, y=4..13) ---
    draw_box_34(
        c,
        15,
        4,
        28,
        6,
        13,
        outline=kr[0],
        top_light=wh[6],
        top_mid=cw[4],
        top_edge=st[3],
        front_light=wh[5],
        front_mid=cw[3],
        front_dark=st[2],
        seed=619,
    )
    # Dark microwave door window with warm amber interior glow (x=16..24, y=7..12)
    c.fill_rect(16, 7, 24, 12, kr[0])
    c.fill_rect(17, 8, 22, 11, gl[0])
    c.fill_rect(18, 9, 21, 10, yl[4])  # warm turntable glow
    c.put(19, 9, og[4])  # bento/cup warming inside
    c.vline(24, 7, 12, st[5])  # door pull handle
    # Right control pad (geometric buttons ONLY, zero digits)
    c.fill_rect(26, 7, 27, 12, kr[1])
    c.put(26, 7, tl[4])
    c.put(26, 9, cw[4])
    c.put(27, 9, cw[4])
    c.put(26, 11, gr[4])

    # --- Right Countertop: Stacked Cup-Noodle Pyramid + Chopsticks + Open Cup (x=30..44) ---
    def draw_cup_noodle(cx: int, cy: int, stripe_col: RGBA) -> None:
        # 4x4 tapered paper noodle cup (white rim, colored band, crisp dark outline)
        c.hline(cx, cx + 3, cy, wh[6])
        c.hline(cx, cx + 3, cy + 1, stripe_col)
        c.hline(cx + 1, cx + 2, cy + 2, wh[4])
        c.hline(cx + 1, cx + 2, cy + 3, cw[2])

    # Bottom row of 3 stacked noodle cups (y=9..12)
    draw_cup_noodle(34, 9, rd[3])
    draw_cup_noodle(38, 9, og[3])
    draw_cup_noodle(41, 9, rd[4])
    # Second tier of 2 cups (y=5..8)
    draw_cup_noodle(36, 5, og[4])
    draw_cup_noodle(39, 5, rd[3])
    # Top apex cup (y=2..5)
    draw_cup_noodle(37, 2, rd[3])

    # Wooden disposable chopstick cup holder (x=30..32, y=8..12)
    c.fill_rect(30, 9, 32, 12, st[2])
    c.vline(30, 6, 9, cd[6])
    c.vline(31, 7, 9, yl[4])
    c.vline(32, 6, 9, cd[5])

    # Half-eaten opened cup noodle + wooden chopsticks resting on front counter (x=29..34, y=12..15)
    c.fill_rect(29, 12, 32, 14, wh[5])
    c.hline(29, 32, 13, rd[3])
    c.hline(30, 31, 12, og[4])  # broth/noodles inside
    c.line(28, 12, 34, 13, yl[5])  # wooden chopsticks laid across rim

    # --- Two Round Chrome Barstools under the eating bar (y=19..29) ---
    # Stool 1 (x=18..24, tucked neatly)
    c.fill_rect(18, 19, 24, 21, kr[2])
    c.hline(19, 23, 19, kr[4])
    c.hline(18, 24, 21, kr[0])
    c.vline(21, 22, 28, st[4])
    c.vline(19, 22, 28, st[2])
    c.vline(23, 22, 28, st[1])
    c.hline(19, 23, 26, st[3])

    # Stool 2 (x=29..36, pulled slightly forward & askew)
    c.fill_rect(29, 21, 36, 23, kr[2])
    c.hline(30, 35, 21, kr[4])
    c.hline(29, 36, 23, kr[0])
    c.vline(32, 24, 29, st[5])
    c.vline(30, 24, 29, st[2])
    c.vline(35, 24, 29, st[1])
    c.hline(30, 35, 27, st[3])

    return c


# =============================================================================
# 7. oz-f18-in-cardboard-box-pallet (48x32, container)
#    창고 구호물자 박스 팔레트
# =============================================================================


def build_cardboard_box_pallet(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    bl = pal["blue"]
    nv = pal["navy"]
    ch = pal["cha"]
    cd = pal["cedar"]
    wd = pal["wood"]
    yl = pal["yellow"]
    gr = pal["green"]
    gl = pal["glass"]
    wh = pal["white"]
    st = pal["steel"]
    kr = pal["kuro"]
    ink = pal["ink"]

    # Ground contact shadow
    c.drop_shadow_box(3, 25, 46, 30, ink[0], kr[1])

    # --- Heavy-Duty Blue Plastic Korean Warehouse Pallet (x=2..45, y=22..29) ---
    draw_box_34(
        c,
        2,
        22,
        45,
        24,
        29,
        outline=nv[0],
        top_light=bl[4],
        top_mid=bl[3],
        top_edge=bl[2],
        front_light=bl[3],
        front_mid=bl[2],
        front_dark=bl[1],
        seed=701,
    )
    # Pallet gridded top vents (visible at corners) & 2 dark forklift fork-entry tunnels
    for px in range(4, 44, 3):
        c.put(px, 23, bl[1])
    c.fill_rect(8, 26, 19, 28, ink[0])   # left fork pocket
    c.hline(8, 19, 28, nv[1])
    c.fill_rect(28, 26, 39, 28, ink[0])  # right fork pocket
    c.hline(28, 39, 28, nv[1])

    # --- Lower-Left Large Corrugated Supply Cartons (x=4..28, y=13..23) ---
    # Box A (front-left: x=4..16, y=12..23)
    draw_box_34(
        c,
        4,
        12,
        16,
        15,
        23,
        outline=wd[0],
        top_light=ch[6],
        top_mid=ch[5],
        top_edge=ch[4],
        front_light=ch[5],
        front_mid=ch[4],
        front_dark=ch[3],
        seed=709,
    )
    # Beige H-tape across top seam & down front flap
    c.hline(5, 15, 13, yl[4])
    c.vline(10, 13, 17, yl[4])
    # Geometric emerald relief cross emblem on front (ZERO text, ZERO red!)
    c.hline(8, 10, 20, gr[4])
    c.vline(9, 19, 21, gr[4])

    # Box B (front-center: x=17..29, y=13..23, slightly darker kraft cardboard)
    draw_box_34(
        c,
        17,
        13,
        29,
        16,
        23,
        outline=wd[0],
        top_light=cd[5],
        top_mid=cd[4],
        top_edge=cd[3],
        front_light=cd[4],
        front_mid=cd[3],
        front_dark=cd[2],
        seed=719,
    )
    c.hline(18, 28, 14, yl[4])
    c.vline(23, 14, 18, yl[4])
    # Geometric double up-arrow handling icon (non-text)
    c.put(20, 19, wd[1])
    c.vline(20, 19, 21, wd[1])
    c.put(22, 19, wd[1])
    c.vline(22, 19, 21, wd[1])
    c.hline(19, 23, 22, wd[1])

    # --- Upper-Back Stacked Boxes (y=3..14) ---
    # Box C (top-back-center: x=13..25, y=3..13)
    draw_box_34(
        c,
        13,
        3,
        25,
        6,
        13,
        outline=wd[0],
        top_light=ch[7],
        top_mid=ch[6],
        top_edge=ch[4],
        front_light=ch[5],
        front_mid=ch[4],
        front_dark=ch[3],
        seed=727,
    )
    c.hline(14, 24, 4, yl[5])
    c.vline(19, 4, 8, yl[4])
    # Blank white shipping barcode-stripe patch (pure horizontal lines, zero letters)
    c.fill_rect(21, 9, 23, 11, wh[5])
    c.hline(21, 23, 10, wd[2])

    # Box D (top-left pried-open ration carton: x=5..14, y=6..13)
    draw_box_34(
        c,
        5,
        6,
        13,
        9,
        13,
        outline=wd[0],
        top_light=cd[5],
        top_mid=wd[1],
        top_edge=cd[3],
        front_light=cd[4],
        front_mid=cd[3],
        front_dark=wd[2],
        seed=733,
    )
    # Open dark interior showing silver tin cans inside + splayed cardboard flaps
    c.fill_rect(6, 7, 12, 8, wd[0])
    c.put(7, 7, st[5])
    c.put(9, 7, st[6])
    c.put(11, 8, yl[4])
    c.line(4, 6, 6, 5, ch[6])   # left open flap
    c.line(12, 5, 14, 6, ch[5])  # right open flap

    # --- Right Pallet Section: Shrink-Wrapped Bottled Water Packs (x=30..43, y=8..23) ---
    # Lower 12-pack shrink-wrapped water bundle (x=30..43, y=15..23)
    draw_box_34(
        c,
        30,
        15,
        43,
        17,
        23,
        outline=bl[0],
        top_light=gl[6],
        top_mid=gl[4],
        top_edge=bl[3],
        front_light=gl[5],
        front_mid=gl[3],
        front_dark=gl[1],
        seed=739,
    )
    # Individual bottle silhouettes & blue caps under clear shrink film
    for bx in range(31, 43, 3):
        c.put(bx + 1, 15, bl[4])
        c.vline(bx + 1, 18, 22, gl[5])
        c.vline(bx + 2, 18, 22, bl[2])
    c.line(32, 22, 36, 18, wh[6])  # glossy plastic wrap sheen

    # Upper 6-pack water bundle stacked on top (x=31..41, y=8..15)
    draw_box_34(
        c,
        31,
        8,
        41,
        10,
        15,
        outline=bl[0],
        top_light=wh[6],
        top_mid=gl[5],
        top_edge=bl[3],
        front_light=gl[5],
        front_mid=gl[3],
        front_dark=gl[2],
        seed=743,
    )
    for bx in (32, 35, 38):
        c.put(bx + 1, 8, bl[4])
        c.vline(bx + 1, 11, 14, gl[6])
    # Yellow polypropylene pallet strapping band cinching the stack!
    c.vline(36, 8, 24, yl[4])
    c.vline(21, 3, 24, yl[4])

    return c


# =============================================================================
# 8. oz-f18-in-pharmacy-herb-cabinet (48x48, tall_furniture)
#    약국 전문의약품·한약장 선반
#    (ZERO text/Hanja/Hangul, ZERO red pixels — crisp white drug bays + darkwood 백안장)
# =============================================================================


def build_pharmacy_herb_cabinet(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 48)
    wh = pal["white"]
    cw = pal["coolwhite"]
    st = pal["steel"]
    dw = pal["darkwood"]
    wd = pal["wood"]
    ch = pal["cha"]
    kn = pal["kinari"]
    sw = pal["straw"]
    ms = pal["moss"]
    gr = pal["green"]
    tl = pal["teal"]
    bl = pal["blue"]
    nv = pal["navy"]
    yl = pal["yellow"]
    gl = pal["glass"]
    kr = pal["kuro"]
    ink = pal["ink"]

    # Ground contact shadow
    c.drop_shadow_box(3, 43, 46, 46, ink[0], kr[1])

    # =========================================================================
    # Left 2 Bays (x=2..29, y=3..45): White Prescription Drug Shelving Unit
    # =========================================================================
    draw_box_34(
        c,
        2,
        3,
        29,
        10,
        45,
        outline=cw[0],
        top_light=wh[6],
        top_mid=cw[4],
        top_edge=cw[2],
        front_light=wh[5],
        front_mid=cw[3],
        front_dark=cw[1],
        seed=809,
    )
    # Storage box & green binder sitting on 3/4 top roof of white cabinet (y=2..8)
    c.fill_rect(6, 2, 13, 7, ch[5])
    c.rect_outline(6, 2, 13, 7, wd[1])
    c.hline(7, 12, 3, ch[6])
    c.hline(8, 11, 5, yl[4])
    c.fill_rect(17, 4, 24, 8, tl[3])
    c.hline(17, 24, 4, tl[5])

    # Emerald green header band across prescription bays (y=11..12, ZERO text)
    c.fill_rect(3, 11, 28, 12, gr[3])
    c.hline(3, 28, 11, gr[4])
    # Tiny emerald/white cross badge at x=5..7, y=10..12
    c.put(6, 11, wh[6])
    c.put(5, 11, wh[5])
    c.put(7, 11, wh[5])

    # Two recessed shelf bays: Bay L (x=4..15), Bay M (x=17..27), y=14..36
    for bx0, bx1 in ((4, 15), (17, 27)):
        c.fill_rect(bx0, 14, bx1, 36, cw[1])
        c.vline(bx0, 14, 36, cw[0])
        for sy in (19, 25, 31, 36):
            c.hline(bx0, bx1, sy, wh[6])

    # Populate prescription drug boxes & brown reagent jars (strictly ZERO red)
    # Row 1 (y=15..18)
    c.fill_rect(5, 15, 7, 18, wh[6])
    c.hline(5, 7, 16, gr[4])
    c.fill_rect(8, 16, 10, 18, bl[4])
    c.fill_rect(12, 15, 14, 18, tl[4])
    c.hline(12, 14, 15, wh[6])
    c.fill_rect(18, 15, 21, 18, wh[5])
    c.hline(18, 21, 17, nv[4])
    c.fill_rect(23, 16, 26, 18, gr[3])
    # Row 2 (y=21..24): amber apothecary jars & boxes
    for jx in (5, 8, 11):
        c.fill_rect(jx, 22, jx + 1, 24, ch[4])
        c.put(jx, 21, wh[5])
    c.fill_rect(18, 21, 20, 24, bl[3])
    c.hline(18, 20, 21, wh[6])
    c.fill_rect(21, 22, 23, 24, yl[4])
    c.fill_rect(24, 21, 26, 24, tl[3])
    # Row 3 (y=27..30)
    c.fill_rect(5, 27, 9, 30, wh[5])
    c.hline(5, 9, 28, bl[4])
    c.fill_rect(11, 28, 14, 30, gr[4])
    c.fill_rect(18, 27, 22, 30, yl[4])
    c.hline(18, 22, 27, wh[6])
    c.fill_rect(24, 27, 26, 30, gl[4])
    # Row 4 (y=32..35)
    c.fill_rect(5, 33, 8, 35, tl[4])
    c.fill_rect(10, 32, 14, 35, wh[6])
    c.hline(10, 14, 33, gr[3])
    c.fill_rect(18, 32, 21, 35, nv[4])
    c.fill_rect(23, 33, 26, 35, ch[4])

    # Lower sliding cabinet doors on white unit (y=38..44)
    c.rect_outline(4, 38, 15, 43, cw[1])
    c.fill_rect(5, 39, 14, 42, wh[4])
    c.vline(13, 40, 41, st[3])
    c.rect_outline(17, 38, 27, 43, cw[1])
    c.fill_rect(18, 39, 26, 42, wh[4])
    c.vline(19, 40, 41, st[3])

    # =========================================================================
    # Right Bay (x=30..45, y=2..45): Traditional Darkwood Herbal Chest (백안장)
    # =========================================================================
    draw_box_34(
        c,
        30,
        3,
        45,
        10,
        45,
        outline=dw[0],
        top_light=wd[5],
        top_mid=wd[3],
        top_edge=dw[3],
        front_light=dw[4],
        front_mid=dw[2],
        front_dark=dw[1],
        seed=821,
    )
    # Carved cornice lip at y=10..11
    c.hline(30, 45, 10, wd[5])
    c.hline(30, 45, 11, dw[0])

    # Ceramic herbal decoction jar (옹기 약탕기) + wrapped herb bundle on 3/4 top (y=1..8)
    c.fill_rect(34, 3, 38, 7, ch[3])
    c.rect_outline(34, 3, 38, 7, dw[0])
    c.hline(35, 37, 2, ch[5])  # lid knob
    c.put(35, 4, ch[6])        # ceramic glaze highlight
    c.fill_rect(40, 5, 43, 8, kn[4])  # hanji-wrapped herb packet
    c.put(41, 6, yl[3])

    # 3 columns x 6 rows = 18 traditional herbal medicine drawers (백안장 격자, y=12..36)
    # Columns: x=31..34, 36..39, 41..44 (each 4px wide x 3px tall, separated by 1px darkwood rails)
    col_xs = [31, 36, 41]
    row_ys = [12, 16, 20, 24, 28, 32]
    for r_i, ry in enumerate(row_ys):
        c.hline(31, 44, ry + 3, dw[0])
        for c_i, cx in enumerate(col_xs):
            if (r_i, c_i) == (2, 1):
                # Pulled-open drawer jutting forward with dried ginseng/roots inside!
                c.fill_rect(cx, ry, cx + 3, ry + 2, dw[0])
                c.fill_rect(cx, ry + 1, cx + 3, ry + 4, wd[3])
                c.hline(cx + 1, cx + 2, ry + 1, sw[4])  # pale dried roots peeking
                c.put(cx + 2, ry + 2, ms[3])            # dried herbs
                c.put(cx + 1, ry + 3, yl[4])            # brass pull ring
            elif (r_i, c_i) == (4, 0):
                # Slightly ajar drawer
                c.fill_rect(cx, ry, cx + 3, ry + 2, wd[3])
                c.put(cx + 1, ry, sw[3])
                c.put(cx + 2, ry + 1, yl[4])
            else:
                c.fill_rect(cx, ry, cx + 3, ry + 2, wd[2])
                c.hline(cx, cx + 3, ry, wd[4])
                # Blank pale hanji tag dot (1x1 or 2x1, ZERO characters!) + brass pull dot
                c.put(cx + 1, ry + 1, kn[4])
                c.put(cx + 2, ry + 2, yl[4])

    # Bottom double doors of herbal chest with round brass Turtle/Moon lockplate (y=37..44)
    c.rect_outline(31, 37, 44, 44, dw[0])
    c.fill_rect(32, 38, 43, 43, dw[2])
    c.vline(37, 38, 43, dw[0])
    c.vline(38, 38, 43, wd[3])
    # Round brass lockplate (`석쇠 경첩`)
    c.fill_rect(36, 40, 39, 41, yl[4])
    c.put(37, 40, yl[5])
    c.put(38, 41, ch[4])
    # Brass corner brackets
    for bx in (31, 44):
        c.put(bx, 12, yl[3])
        c.put(bx, 44, yl[3])

    return c


# =============================================================================
# 9. oz-f18-in-ice-cream-chest-freezer (48x32, low_furniture)
#    성애 낀 아이스크림 평대 냉동고
# =============================================================================


def build_ice_cream_chest_freezer(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    wh = pal["white"]
    cw = pal["coolwhite"]
    st = pal["steel"]
    gl = pal["glass"]
    bl = pal["blue"]
    tl = pal["teal"]
    pk = pal["pink"]
    gr = pal["green"]
    yl = pal["yellow"]
    ch = pal["cha"]
    kr = pal["kuro"]
    ink = pal["ink"]

    # Ground contact shadow (with small meltwater puddle glint on left)
    c.drop_shadow_box(3, 25, 46, 30, ink[0], kr[1])
    c.hline(7, 12, 29, gl[1])
    c.put(9, 29, gl[3])

    # Horizontal commercial chest freezer body:
    # Wide 3/4 sloped sliding-glass top y=4..15 (12px deep!), white steel body y=16..28
    draw_box_34(
        c,
        2,
        4,
        45,
        15,
        28,
        outline=st[0],
        top_light=bl[4],
        top_mid=bl[3],
        top_edge=bl[2],
        front_light=wh[6],
        front_mid=cw[4],
        front_dark=cw[2],
        seed=907,
    )

    # Rounded blue-grey Korean ice-cream freezer bumper molding around top rim (y=4..15)
    c.rect_outline(3, 5, 44, 14, bl[3])
    c.hline(4, 43, 4, bl[5])
    c.hline(3, 44, 15, bl[1])

    # Twin recessed sliding glass lids: Left lid (x=5..23, y=6..13), Right lid (x=24..42, y=6..13)
    for lx0, lx1 in ((5, 23), (24, 42)):
        c.fill_rect(lx0, 6, lx1, 13, gl[2])
        c.rect_outline(lx0, 6, lx1, 13, st[3])

    # Colorful ice-cream tubs & bars dimly visible beneath clear central patches of glass
    c.fill_rect(10, 9, 13, 11, pk[3])   # strawberry tub
    c.fill_rect(15, 8, 17, 11, gr[4])   # melon bar pack
    c.fill_rect(28, 9, 31, 11, yl[4])   # vanilla/banana bars
    c.fill_rect(33, 8, 36, 10, ch[4])   # chocolate cone box
    c.fill_rect(37, 10, 39, 12, tl[4])  # mint soda bar

    # Heavy crystalline frost / rime buildup around glass edges & corners (`white[5..6]`, `coolwhite[4..5]`, `glass[5..6]`)
    for y in range(6, 14):
        for x in range(5, 43):
            if x in (23, 24):
                continue
            dist_edge = min(x - 5 if x < 23 else x - 24, 22 - x if x < 23 else 42 - x, y - 6, 13 - y)
            n = hnoise(x, y, 919)
            if dist_edge == 0 and n > 45:
                c.put(x, y, wh[6] if n > 150 else cw[5])
            elif dist_edge == 1 and n > 95:
                c.put(x, y, gl[6] if n > 170 else cw[4])
            elif dist_edge == 2 and n > 175:
                c.put(x, y, gl[5])
    # Diagonal specular ice glints
    c.line(11, 12, 15, 8, wh[6])
    c.line(30, 12, 34, 8, wh[6])

    # --- Survivor Chain, Steel Hasp Bar & Heavy Brass Padlock sealing lids shut! ---
    # Steel flat bar clamped vertically over center seam (x=22..25, y=4..19)
    c.vline(23, 5, 16, st[2])
    c.vline(24, 5, 16, st[4])
    # Linked steel chain wrapped across top middle (x=19..28, y=9..16)
    for cx, cy in ((19, 10), (21, 10), (26, 10), (28, 10), (22, 15), (25, 15)):
        c.put(cx, cy, st[1])
        c.put(cx, cy + 1, st[5])
    # Brass padlock hanging on front upper apron (x=22..25, y=16..21)
    c.rect_outline(22, 16, 25, 18, st[3])  # shackle
    c.fill_rect(22, 18, 25, 21, yl[4])     # brass lock body
    c.hline(22, 25, 18, yl[5])
    c.put(23, 20, kr[0])                   # keyhole dot
    c.put(25, 21, ch[3])

    # Front cabinet details: decorative blue wave stripe (non-text), compressor louver & thermostat
    c.hline(4, 20, 19, bl[4])
    c.hline(27, 43, 19, bl[4])
    c.hline(4, 20, 20, tl[4])
    c.hline(27, 43, 20, tl[4])
    # Frost drip streaks down front white panel
    c.vline(12, 16, 20, cw[5])
    c.vline(36, 16, 19, cw[5])

    # Right-bottom recessed compressor louver vent & dial (x=32..43, y=22..27)
    c.fill_rect(32, 22, 43, 27, cw[2])
    c.rect_outline(32, 22, 43, 27, st[1])
    for vx in range(34, 41, 2):
        c.vline(vx, 23, 26, ink[0])
    c.put(41, 24, gr[4])  # power LED dot
    # Caster wheels peeking under bottom
    for wx in (5, 41):
        c.fill_rect(wx, 28, wx + 2, 29, kr[0])

    return c


# =============================================================================
# 10. oz-f18-in-atm-kiosk-smashed (32x48, tall_furniture)
#     방치된 편의점 현금인출기 단말기 (ZERO text/digits!)
# =============================================================================


def build_atm_kiosk_smashed(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 48)
    st = pal["steel"]
    pv = pal["pavement"]
    cw = pal["coolwhite"]
    wh = pal["white"]
    bl = pal["blue"]
    nv = pal["navy"]
    tl = pal["teal"]
    gl = pal["glass"]
    gr = pal["green"]
    yl = pal["yellow"]
    rd = pal["red"]
    kr = pal["kuro"]
    ink = pal["ink"]

    # Ground contact shadow
    c.drop_shadow_box(5, 42, 29, 46, ink[0], kr[1])

    # --- Upper 3/4 Lightbox Hood & Steel Cabinet Shell (x=4..27, y=2..44) ---
    # 3/4 Top cap y=2..8, Upper fascia y=9..25, Keypad shelf y=25..29, Heavy steel vault y=30..44
    draw_box_34(
        c,
        4,
        2,
        27,
        8,
        44,
        outline=st[0],
        top_light=st[5],
        top_mid=st[3],
        top_edge=st[2],
        front_light=st[4],
        front_mid=st[3],
        front_dark=st[1],
        seed=1009,
    )

    # Top security dome camera mounted on ATM roof (x=21..24, y=1..5)
    c.fill_rect(21, 3, 24, 5, cw[4])
    c.fill_rect(22, 2, 23, 4, kr[0])
    c.put(22, 3, gl[5])

    # Illuminated Blue/Teal Bank Header Signbox (x=5..26, y=8..12, STRICTLY ZERO LETTERS!)
    c.fill_rect(5, 8, 26, 12, bl[2])
    c.rect_outline(5, 8, 26, 12, nv[0])
    c.fill_rect(6, 9, 20, 11, bl[4])
    c.hline(7, 18, 9, bl[5])
    # Geometric diamond emblem on left of lightbox (non-text)
    c.put(9, 9, wh[6])
    c.hline(8, 10, 10, tl[5])
    c.put(9, 11, wh[5])
    c.hline(12, 18, 10, tl[4])
    # Right end of lightbox smashed dark with jagged crack
    c.fill_rect(21, 9, 25, 11, ink[0])
    c.put(20, 10, gl[6])
    c.put(22, 9, bl[3])

    # --- Recessed Monitor Cavity (x=6..25, y=13..24) ---
    c.fill_rect(6, 13, 25, 24, kr[1])
    c.vline(6, 13, 24, st[1])
    c.vline(25, 13, 24, st[4])

    # Smashed Glowing Blue LCD Screen (x=7..20, y=14..22)
    c.fill_rect(7, 14, 20, 22, bl[3])
    c.rect_outline(7, 14, 20, 22, kr[0])
    c.fill_rect(8, 15, 19, 21, gl[3])
    c.hline(8, 13, 15, gl[5])
    # Dead black impact crater at (14, 18) + radiating white/cyan spiderweb cracks!
    c.fill_rect(13, 17, 15, 19, ink[0])
    c.line(13, 17, 9, 14, wh[6])
    c.line(15, 17, 19, 15, gl[6])
    c.line(13, 19, 8, 21, gl[6])
    c.line(15, 19, 19, 22, wh[6])
    c.put(12, 18, rd[3])  # glitching horizontal scanline artifact
    c.hline(9, 11, 20, tl[4])

    # Card reader bezel & receipt slot on right of screen (x=21..24, y=15..22)
    c.fill_rect(21, 15, 24, 22, st[2])
    c.hline(22, 23, 16, cw[4])   # receipt slot
    c.fill_rect(21, 19, 24, 21, kr[0])
    c.hline(22, 23, 20, gr[4])   # glowing green card-throat LED

    # --- Protruding 3/4 Angled Keypad Shelf & Pried Cash Dispenser (x=4..27, y=24..31) ---
    c.fill_rect(4, 24, 27, 27, st[4])
    c.hline(5, 26, 24, cw[4])
    c.rect_outline(4, 24, 27, 28, st[0])
    # Recessed metallic PIN pad (1px dot matrix, ZERO numbers)
    c.fill_rect(10, 25, 16, 27, st[1])
    for px in (11, 13, 15):
        c.put(px, 25, st[5])
        c.put(px, 26, st[4])
    c.put(17, 26, gr[4])
    c.put(18, 26, rd[3])

    # Pried-open cash dispenser shutter (x=8..21, y=29..32)
    c.fill_rect(8, 29, 21, 31, ink[0])
    c.hline(8, 21, 28, st[2])
    c.line(9, 29, 14, 30, st[5])  # bent metal shutter lip
    c.fill_rect(15, 30, 18, 31, gr[3])  # torn banknote jammed in slot!

    # --- Heavy Reinforced Steel Vault Base (x=4..27, y=32..44) ---
    c.fill_rect(5, 32, 26, 43, pv[2])
    c.rect_outline(5, 32, 26, 43, st[0])
    # Vault safe door seam, heavy barrel hinges & crowbar pry-scars
    c.rect_outline(7, 34, 24, 42, kr[0])
    c.vline(8, 35, 41, pv[4])
    # Hinges on right
    c.fill_rect(24, 35, 25, 36, st[5])
    c.fill_rect(24, 40, 25, 41, st[5])
    # Combination dial wheel (knocked crooked) & crowbar gouges on left seam
    c.fill_rect(14, 37, 16, 39, st[5])
    c.put(15, 38, kr[0])
    c.line(6, 36, 9, 38, st[6])   # bright metal gouge
    c.line(6, 39, 8, 40, ink[0])  # deep pry dent

    # Debris & crumpled ATM receipt slips on floor in front of vault
    c.fill_rect(9, 44, 11, 45, wh[5])
    c.put(10, 45, cw[3])
    c.put(19, 45, gl[5])  # screen glass shard
    c.put(22, 44, wh[4])

    return c


# =============================================================================
# 11. oz-f18-in-mart-security-shutter-in (64x48, structure)
#     마트 내부 철제 방화 셔터 (ZERO text, yellow hazard chevrons at bottom bar)
# =============================================================================


def build_mart_security_shutter_in(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 48)
    st = pal["steel"]
    cn = pal["concrete"]
    pv = pal["pavement"]
    yl = pal["yellow"]
    gr = pal["green"]
    sl = pal["soil"]
    ch = pal["cha"]
    kr = pal["kuro"]
    ink = pal["ink"]

    # Ground contact shadow along full threshold
    c.drop_shadow_box(2, 43, 62, 46, ink[0], kr[1])

    # --- Left & Right Structural Concrete/Steel Guide Pilasters (x=1..6 and x=57..62, y=2..45) ---
    for px0, px1 in ((1, 6), (57, 62)):
        draw_box_34(
            c,
            px0,
            2,
            px1,
            9,
            45,
            outline=kr[0],
            top_light=cn[5],
            top_mid=cn[4],
            top_edge=cn[2],
            front_light=cn[4],
            front_mid=cn[2],
            front_dark=cn[0],
            seed=1103 + px0,
        )
    # Inner steel U-channel tracks gripping shutter curtain (x=5..7 and x=56..58, y=11..45)
    c.fill_rect(5, 11, 7, 45, st[1])
    c.vline(5, 11, 45, st[4])
    c.vline(7, 11, 45, ink[0])
    c.fill_rect(56, 11, 58, 45, st[1])
    c.vline(56, 11, 45, ink[0])
    c.vline(58, 11, 45, st[3])

    # --- Overhead Rolled-Shutter Drum Housing Hood (x=2..61, y=1..12, deep 3/4 top y=1..7!) ---
    draw_box_34(
        c,
        2,
        1,
        61,
        7,
        12,
        outline=st[0],
        top_light=st[6],
        top_mid=st[4],
        top_edge=st[2],
        front_light=st[5],
        front_mid=st[3],
        front_dark=st[1],
        seed=1117,
    )
    # Inspection panel seams & bolts across hood
    for sx in (16, 32, 48):
        c.vline(sx, 2, 11, st[1])
        c.vline(sx + 1, 2, 11, st[5])
    for bx in (5, 19, 35, 51, 58):
        c.put(bx, 9, st[5])
        c.put(bx, 10, st[0])
    # Fire-shutter release control box & glowing indicator lamp on left pilaster (ZERO text)
    c.fill_rect(2, 22, 5, 27, st[2])
    c.rect_outline(2, 22, 5, 27, kr[0])
    c.put(3, 23, gr[4])
    c.put(4, 25, yl[4])

    # Manual emergency chain-hoist gearbox & hanging looped steel chain on right (x=54..60, y=7..31)
    c.fill_rect(54, 7, 59, 13, st[2])
    c.rect_outline(54, 7, 59, 13, kr[0])
    c.put(56, 9, st[5])
    # Dangling looped hand chain
    for cy in range(13, 29, 2):
        c.put(55, cy, st[5])
        c.put(55, cy + 1, st[1])
        c.put(57, cy, st[4])
        c.put(57, cy + 1, st[1])
    c.hline(55, 57, 29, st[3])

    # --- Corrugated Horizontal Grey Steel Curtain Slats (x=8..55, y=13..40) ---
    for y in range(13, 41):
        phase = (y - 13) % 3
        for x in range(8, 56):
            n = hnoise(x, y, 1129)
            # Subtle lateral shading: brighter left-center, slightly darker near side tracks
            edge_shade = -1 if (x < 11 or x > 52) else 0
            if phase == 0:
                idx = max(2, min(5, 4 + edge_shade + (1 if n < 45 and x < 36 else 0)))
                col = st[idx]
            elif phase == 1:
                idx = max(1, min(4, 3 + edge_shade - (1 if n > 215 else 0)))
                col = pv[idx]
            else:
                col = st[1] if (x < 10 or x > 53 or n > 190) else st[2]
            c.put(x, y, col)

    # Vertical wind-lock seam lines every 16px
    for vx in (23, 39):
        for vy in range(14, 40, 3):
            c.put(vx, vy, st[2])

    # Rust streaks & survivor/zombie impact dents on lower slats (y=26..39)
    for rx, ry0, ry1 in ((14, 13, 19), (44, 13, 21), (29, 28, 35)):
        for ry in range(ry0, ry1):
            if (ry + rx) % 2 == 0:
                c.put(rx, ry, sl[2] if ry > ry0 + 2 else ch[3])
    # Dented inward buckle & diagonal scratch claw marks near center-bottom (x=25..36, y=30..38)
    c.line(26, 31, 30, 36, st[6])
    c.line(27, 31, 31, 36, st[0])
    c.line(29, 30, 33, 35, st[5])
    c.line(30, 30, 34, 35, st[0])
    c.line(32, 32, 35, 36, st[5])

    # Dual slide-bolt lock boxes on slat curtain (x=15..20 and x=43..48, y=33..36)
    for lx in (15, 43):
        c.fill_rect(lx, 33, lx + 5, 36, st[3])
        c.rect_outline(lx, 33, lx + 5, 36, kr[0])
        c.hline(lx - 6 if lx == 15 else lx + 5, lx if lx == 15 else lx + 11, 34, st[4])
        c.put(lx + 2, 34, yl[4])  # brass cylinder

    # --- Heavy Bottom T-Bar with Yellow/Dark-Slate Hazard Chevrons (x=7..56, y=41..44, ZERO text!) ---
    c.hline(7, 56, 40, st[0])
    for y in range(41, 44):
        for x in range(8, 56):
            # Crisp 45-degree diagonal hazard stripes (period 6px)
            stripe = ((x + (y - 41)) % 6) < 3
            if stripe:
                c.put(x, y, yl[5] if y == 41 else yl[4])
            else:
                c.put(x, y, kr[1] if y < 43 else kr[0])
    c.hline(7, 56, 44, kr[0])  # rubber floor weather-seal gasket
    # Heavy floor padlock anchors at x=21 and x=42
    for px in (21, 42):
        c.fill_rect(px, 43, px + 2, 45, yl[3])
        c.put(px + 1, 43, yl[5])

    return c


# =============================================================================
# 12. oz-f18-in-spilled-rice-sack-pile (32x32, container)
#     비축 쌀포대·생수통 더미 (ZERO text!)
# =============================================================================


def build_spilled_rice_sack_pile(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 32)
    cr = pal["cream"]
    sw = pal["straw"]
    kn = pal["kinari"]
    yl = pal["yellow"]
    ch = pal["cha"]
    gr = pal["green"]
    gl = pal["glass"]
    bl = pal["blue"]
    tl = pal["teal"]
    wh = pal["white"]
    wd = pal["wood"]
    kr = pal["kuro"]
    ink = pal["ink"]

    # Ground contact shadow
    c.drop_shadow_box(3, 24, 30, 30, ink[0], kr[1])

    def draw_rice_sack(
        x0: int, y0: int, x1: int, y1: int, band_col: RGBA, seed: int
    ) -> None:
        """Plump pillowy 3/4 20kg woven Korean rice sack with stitched ends & geometric grain band."""
        mid_y = y0 + (y1 - y0) * 2 // 5
        # Soft rounded sack silhouette
        c.fill_rect(x0 + 1, y0, x1 - 1, y1, cr[4])
        c.fill_rect(x0, y0 + 1, x1, y1 - 1, cr[4])
        # Top-lit 3/4 belly & woven crosshatch texture
        for y in range(y0 + 1, y1):
            for x in range(x0 + 1, x1):
                n = hnoise(x, y, seed)
                if y <= mid_y:
                    col = cr[6] if (x + y) % 2 == 0 and n < 170 else cr[5]
                elif y < y1 - 1:
                    col = cr[4] if (x + y) % 2 == 0 else sw[4]
                else:
                    col = sw[2]
                c.put(x, y, col)
        # Decorative Korean rice-sack geometric band (diamond grain motif, ZERO letters/Hangul!)
        cx = (x0 + x1) // 2
        c.hline(x0 + 3, x1 - 3, mid_y - 1, band_col)
        c.hline(x0 + 3, x1 - 3, mid_y + 1, band_col)
        c.put(cx, mid_y, yl[4])
        c.put(cx - 1, mid_y, gr[4])
        c.put(cx + 1, mid_y, gr[4])
        # Stitched Kraft seam & pinched sack ears at left/right ends
        for ex in (x0, x1):
            c.put(ex, y0, ch[4])
            c.put(ex, y1, sw[1])
            c.vline(ex, y0 + 1, y1 - 1, sw[1] if ex == x1 else sw[2])
        c.hline(x0 + 1, x1 - 1, y0, sw[2])
        c.hline(x0 + 1, x1 - 1, y1, wd[1])

    # --- 3 Stacked 20kg Woven Rice Sacks (left/back: x=2..21, y=4..27) ---
    # Bottom-back sack
    draw_rice_sack(4, 15, 20, 22, gr[3], 1201)
    # Bottom-front sack (x=2..19, y=19..27 — lower-left corner torn open!)
    draw_rice_sack(2, 19, 19, 27, ch[4], 1213)
    # Top sack nested across the two lower sacks (x=3..19, y=9..17)
    draw_rice_sack(3, 9, 19, 17, gr[3], 1223)
    # Extra small 10kg yellow grain pouch perched on very top-left (x=5..13, y=5..10)
    draw_rice_sack(5, 5, 14, 10, ch[5], 1231)

    # Torn corner on bottom-front sack (x=4..8, y=24..26) + spilled mound of white rice grains!
    c.fill_rect(4, 24, 6, 26, wd[1])
    c.fill_rect(5, 25, 7, 26, wh[6])
    # Spilled white rice mound on floor (x=3..12, y=26..29)
    for rx, ry, rcol in (
        (5, 27, wh[6]), (6, 27, wh[6]), (7, 27, cr[5]), (8, 27, wh[6]),
        (4, 28, cr[5]), (5, 28, wh[6]), (6, 28, wh[5]), (7, 28, wh[6]),
        (8, 28, cr[4]), (9, 28, wh[5]), (6, 29, wh[6]), (8, 29, cr[5]),
        (11, 29, wh[6]), (3, 29, wh[5]),
    ):
        c.put(rx, ry, rcol)

    # --- Right Cluster: Stacked 2L Bottled Water 6-Packs (x=18..29, y=10..28) ---
    # Lower 6-pack shrink-wrapped water bundle (x=18..29, y=19..27)
    draw_box_34(
        c,
        18,
        19,
        29,
        21,
        27,
        outline=bl[0],
        top_light=gl[6],
        top_mid=gl[4],
        top_edge=bl[3],
        front_light=gl[5],
        front_mid=gl[3],
        front_dark=gl[1],
        seed=1249,
    )
    for bx in (19, 22, 26):
        c.put(bx + 1, 19, bl[4])
        c.vline(bx + 1, 22, 26, gl[6])
    c.hline(19, 28, 24, wh[5])  # shrink-wrap band

    # Upper 6-pack water bundle set slightly askew on top (x=19..28, y=11..19)
    draw_box_34(
        c,
        19,
        11,
        28,
        13,
        19,
        outline=bl[0],
        top_light=wh[6],
        top_mid=gl[5],
        top_edge=bl[3],
        front_light=gl[5],
        front_mid=gl[3],
        front_dark=gl[2],
        seed=1259,
    )
    for bx in (20, 23, 26):
        c.put(bx, 11, tl[4])
        c.vline(bx, 14, 18, gl[6])

    # Loose 2L water bottle lying on floor in front (x=14..19, y=27..29)
    draw_water_bottle_mini(c, 14, 27, pal, horizontal=True)

    return c


# =============================================================================
# Registry & Atomic Staging / Verification Entrypoint
# =============================================================================

SpriteSpec = Tuple[str, Tuple[int, int], bool, Callable[[Palette], PixelCanvas], Dict[str, object]]

SPRITE_SPECS: List[SpriteSpec] = [
    (
        "oz-f18-in-dairy-beverage-cooler",
        (64, 48),
        False,
        build_dairy_beverage_cooler,
        {
            "id": "oz-f18-in-dairy-beverage-cooler",
            "name": "유리 금간 마트 음료 냉장 진열장",
            "type": "tall_furniture",
            "w": 4,
            "h": 3,
            "tags": [
                "occult-zombie",
                "indoor",
                "mart",
                "supermarket",
                "cooler",
                "refrigerator",
                "tall-furniture",
            ],
            "description": "창백한 청백색 LED 조명이 깜빡이고 문짝 하나가 금간 채 반쯤 열려 바닥에 유리 파편이 흩어진 4도어 마트 유제품·음료 냉장 진열장.",
        },
    ),
    (
        "oz-f18-in-ransacked-gondola-shelf",
        (64, 32),
        False,
        build_ransacked_gondola_shelf,
        {
            "id": "oz-f18-in-ransacked-gondola-shelf",
            "name": "약탈당한 마트 매대 선반",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "mart",
                "supermarket",
                "gondola",
                "shelf",
                "ransacked",
            ],
            "description": "통조림과 라면 묶음이 반쯤 약탈되어 선반 하나가 내려앉고 바닥에 상자와 캔이 쏟아진 양면 백색 철제 마트 매대 선반.",
        },
    ),
    (
        "oz-f18-in-toppled-shopping-carts",
        (48, 32),
        False,
        build_toppled_shopping_carts,
        {
            "id": "oz-f18-in-toppled-shopping-carts",
            "name": "뒤엉킨 마트 쇼핑카트·바구니",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "mart",
                "supermarket",
                "shopping-cart",
                "basket",
                "clutter",
            ],
            "description": "서 있는 철망 쇼핑카트와 옆으로 전도된 카트에 붉은 손바구니 2개와 굴러다니는 생수병이 뒤엉킨 약탈 마트 통로 장애물.",
        },
    ),
    (
        "oz-f18-in-mart-checkout-lane",
        (64, 32),
        False,
        build_mart_checkout_lane,
        {
            "id": "oz-f18-in-mart-checkout-lane",
            "name": "방치된 마트 계산대 컨베이어",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "mart",
                "supermarket",
                "checkout",
                "conveyor",
                "pos",
            ],
            "description": "검은 고무 컨베이어 벨트와 매립형 바코드 스캐너, 듀얼 POS 모니터, 강제로 뜯겨 열린 현금 서랍을 갖춘 한국형 마트 계산대.",
        },
    ),
    (
        "oz-f18-in-pharmacy-pill-counter",
        (48, 32),
        True,  # enforce strict zero-red check
        build_pharmacy_pill_counter,
        {
            "id": "oz-f18-in-pharmacy-pill-counter",
            "name": "약국 조제실 유리 카운터",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "pharmacy",
                "medical",
                "counter",
                "dispensary",
                "emerald-cross",
            ],
            "description": "선명한 에메랄드 그린 약국 십자 마크(적색 화소 0개)와 일반의약품 유리 쇼케이스, 아크릴 투약구, 유발·약제 계수 트레이가 놓인 약국 조제 카운터.",
        },
    ),
    (
        "oz-f18-in-convenience-cup-noodle-bar",
        (48, 32),
        False,
        build_convenience_cup_noodle_bar,
        {
            "id": "oz-f18-in-convenience-cup-noodle-bar",
            "name": "편의점 컵라면 온수기·전자레인지 바",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "convenience-store",
                "cup-noodle",
                "microwave",
                "water-dispenser",
                "counter",
            ],
            "description": "전기 온수기와 상업용 전자레인지, 피라미드로 쌓인 컵라면 용기·나무젓가락 꽃이, 하단 분리수거함과 원형 스툴 2개를 갖춘 편의점 창가 취식 바.",
        },
    ),
    (
        "oz-f18-in-cardboard-box-pallet",
        (48, 32),
        True,  # enforce strict zero-red check on green relief cross too
        build_cardboard_box_pallet,
        {
            "id": "oz-f18-in-cardboard-box-pallet",
            "name": "창고 구호물자 박스 팔레트",
            "type": "container",
            "w": 3,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "warehouse",
                "mart",
                "pallet",
                "cardboard-box",
                "supplies",
            ],
            "description": "청색 플라스틱 물류 팔레트 위에 노란 밴드로 결박된 테이프 밀봉 구호물자 골판지 상자들과 수축필름 포장 생수 묶음.",
        },
    ),
    (
        "oz-f18-in-pharmacy-herb-cabinet",
        (48, 48),
        True,  # enforce strict zero-red check
        build_pharmacy_herb_cabinet,
        {
            "id": "oz-f18-in-pharmacy-herb-cabinet",
            "name": "약국 전문의약품·한약장 선반",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": [
                "occult-zombie",
                "indoor",
                "pharmacy",
                "medicine-shelf",
                "herbal-cabinet",
                "baekanjang",
                "tall-furniture",
            ],
            "description": "좌측 백색 전문의약품·갈색 시약병 진열 선반과 우측 옹기 약탕기가 얹힌 전통 흑단 한약 서랍장(백안장)이 결합된 한국 약국 후면 벽장.",
        },
    ),
    (
        "oz-f18-in-ice-cream-chest-freezer",
        (48, 32),
        False,
        build_ice_cream_chest_freezer,
        {
            "id": "oz-f18-in-ice-cream-chest-freezer",
            "name": "성애 낀 아이스크림 평대 냉동고",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "convenience-store",
                "mart",
                "freezer",
                "ice-cream",
                "padlocked",
            ],
            "description": "하얀 성애가 두껍게 낀 슬라이딩 유리 덮개 위로 생존자가 쇠사슬과 황동 자물쇠를 걸어 잠근 편의점·마트 아이스크림 평대 냉동고.",
        },
    ),
    (
        "oz-f18-in-atm-kiosk-smashed",
        (32, 48),
        False,
        build_atm_kiosk_smashed,
        {
            "id": "oz-f18-in-atm-kiosk-smashed",
            "name": "방치된 편의점 현금인출기 단말기",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": [
                "occult-zombie",
                "indoor",
                "convenience-store",
                "mart",
                "atm",
                "kiosk",
                "smashed",
            ],
            "description": "거미줄처럼 박살 난 청색 액정 화면과 지렛대로 뜯긴 현금 토출구·강철 금고 하단부를 지닌 무문자 편의점 코너 ATM 단말기.",
        },
    ),
    (
        "oz-f18-in-mart-security-shutter-in",
        (64, 48),
        False,
        build_mart_security_shutter_in,
        {
            "id": "oz-f18-in-mart-security-shutter-in",
            "name": "마트 내부 철제 방화 셔터",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": [
                "occult-zombie",
                "indoor",
                "mart",
                "mall",
                "security-shutter",
                "fire-shutter",
                "structure",
            ],
            "description": "상부 드럼 하우징과 우측 수동 체인 호이스트, 긁힌 자국이 남은 회색 골철 슬랫 커튼 및 하단 황흑 사선 안전바를 갖춘 마트 내부 철제 방화 셔터.",
        },
    ),
    (
        "oz-f18-in-spilled-rice-sack-pile",
        (32, 32),
        False,
        build_spilled_rice_sack_pile,
        {
            "id": "oz-f18-in-spilled-rice-sack-pile",
            "name": "비축 쌀포대·생수통 더미",
            "type": "container",
            "w": 2,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "mart",
                "shelter",
                "rice-sack",
                "bottled-water",
                "stockpile",
            ],
            "description": "한쪽 귀퉁이가 찢어져 흰 쌀알이 쏟아진 20kg 마대 쌀포대 적층 더미와 청색 수축포장 2L 생수 묶음 비축물.",
        },
    ),
]


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate V43 occult_zombie looted mart, convenience store & pharmacy interiors (12 Gold Standard sprites)."
    )
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--meta-out", type=Path, default=DEFAULT_META_PATH)
    args = parser.parse_args(argv)

    pal = load_ramps(args.palette)
    allowed_rgb = load_allowed_rgb(args.palette)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    args.meta_out.parent.mkdir(parents=True, exist_ok=True)

    meta_entries: List[Dict[str, object]] = []
    forbidden_red = (
        set(pal["red"])
        | set(pal["brick"])
        | set(pal["maple"])
        | set(pal["aka"])
        | set(pal["pink"])
        | set(pal["orange"])
    )

    with tempfile.TemporaryDirectory(
        prefix=".tmp_ogv2_v43_", dir=str(args.out_dir.parent)
    ) as tmp_dir:
        stage_dir = Path(tmp_dir)
        staged: List[Tuple[str, Path]] = []

        for sprite_id, expected_dim, zero_red_check, builder_fn, meta_dict in SPRITE_SPECS:
            canvas = builder_fn(pal)
            if (canvas.w, canvas.h) != expected_dim:
                raise RuntimeError(
                    f"{sprite_id}: expected {expected_dim}, got {(canvas.w, canvas.h)}"
                )

            if zero_red_check:
                for y in range(canvas.h):
                    for x in range(canvas.w):
                        if canvas.get(x, y) in forbidden_red:
                            raise RuntimeError(
                                f"{sprite_id}: forbidden red-family pixel at ({x},{y})"
                            )

            stage_png = stage_dir / f"{sprite_id}.png"
            canvas.img.save(stage_png, format="PNG")

            report = verify_sprite(
                stage_png,
                allowed_rgb,
                forbid_pure_black=True,
            )
            if not report.ok:
                raise RuntimeError(f"{sprite_id} failed verify_sprite: {report.errors}")
            if (
                report.palette_violations != 0
                or report.alpha_violations != 0
                or report.pure_black_pixels != 0
            ):
                raise RuntimeError(
                    f"{sprite_id}: pv={report.palette_violations} "
                    f"av={report.alpha_violations} pb={report.pure_black_pixels}"
                )

            staged.append((sprite_id, stage_png))
            meta_entries.append(dict(meta_dict))

        stage_meta = stage_dir / "meta_v43.json"
        stage_meta.write_text(
            json.dumps(meta_entries, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        # Atomically os.replace all 12 staged PNGs and meta_v43.json
        for sprite_id, stage_png in staged:
            dest_png = args.out_dir / f"{sprite_id}.png"
            os.replace(stage_png, dest_png)
            final_rep = verify_sprite(dest_png, allowed_rgb, forbid_pure_black=True)
            if not final_rep.ok:
                raise RuntimeError(f"{sprite_id} post-replace verify failed: {final_rep.errors}")
            fill_pct = 100.0 * final_rep.opaque_pixels / (final_rep.width * final_rep.height)
            print(
                f"[OK] {sprite_id}.png ({final_rep.width}x{final_rep.height}) "
                f"opaque={final_rep.opaque_pixels} ({fill_pct:.1f}%) "
                f"colors={final_rep.unique_colors} "
                f"pv={final_rep.palette_violations} av={final_rep.alpha_violations} "
                f"pb={final_rep.pure_black_pixels} sha256={final_rep.pixel_sha256[:16]}"
            )

        os.replace(stage_meta, args.meta_out)
        print(f"[OK] Atomically wrote metadata ({len(meta_entries)} entries) -> {args.meta_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
