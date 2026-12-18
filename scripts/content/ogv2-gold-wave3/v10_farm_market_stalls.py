#!/usr/bin/env python3
"""
Worker V10 — farm-valley 3/4 Market Stalls & Harvest Festival Structures (6 Gold Standard Sprites)
Locked palette: harness/object-gen-v2/palettes/farm-valley.json (pv=0, av=0, #000000=0)

Reference anchors matched:
  - tiledata/farm-valley/ogv2-w12/pieces/fm-prop-produce-stand.png (3/4 striped awning, scalloped valance, tilted crates, plank skirt)
  - harness/object-gen-v2/references/mc-bld-kr-cafe.png (warm string lights, architectural trim & showcase richness; ZERO text on banners/awnings here)

Sprites authored (16px grid, ZERO text/letters — pure emblems only):
  1. fm-f18-prop-flower-stall          (3x3 = 48x48 px, prop)      — 생화 화분 장터 노점
  2. fm-f18-prop-cheese-honey-stall    (3x3 = 48x48 px, prop)      — 수제 치즈·꿀 장터 매대
  3. fm-f18-prop-bakery-pie-stall      (3x3 = 48x48 px, prop)      — 화덕 파이·빵 장터 매대
  4. fm-f18-str-harvest-festival-arch  (4x3 = 64x48 px, structure) — 수확제 환영 화환 아치문
  5. fm-f18-prop-giant-pumpkin-podium  (2x2 = 32x32 px, prop)      — 품평회 대왕 호박 전시대
  6. fm-f18-str-country-band-stage     (4x3 = 64x48 px, structure) — 농촌 축제 통나무 무대
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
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

DEFAULT_PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/farm-valley.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata/farm-valley/ogv2-f180/pieces"
DEFAULT_META_PATH = REPO_ROOT / "tiledata/farm-valley/ogv2-f180/meta_v10.json"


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
    """Deterministic spatial hash in 0..255 for wood grain, wicker weave & foliage."""
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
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

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def put_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if 0 <= y < self.h:
            lo, hi = (x0, x1) if x0 <= x1 else (x1, x0)
            for x in range(max(0, lo), min(self.w, hi + 1)):
                self.px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if 0 <= x < self.w:
            lo, hi = (y0, y1) if y0 <= y1 else (y1, y0)
            for y in range(max(0, lo), min(self.h, hi + 1)):
                self.px[x, y] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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


# =============================================================================
# Shared 3/4 Market Stall Architecture Helpers (48x48, matched to produce-stand)
# =============================================================================


def draw_ground_shadow(
    c: PixelCanvas, x0: int, x1: int, y_top: int, y_bot: int, pal: Palette
) -> None:
    """Opaque tapered ground contact shadow."""
    kuro = pal["kuro"]
    asph = pal["asphalt"]
    rows = y_bot - y_top + 1
    for dy in range(rows):
        y = y_top + dy
        inset = 1 if dy == rows - 1 else 0
        col = kuro[0] if dy == 0 else asph[0]
        c.hline(x0 + inset, x1 - inset, y, col)


def draw_stall_chassis_3x3(
    c: PixelCanvas,
    pal: Palette,
    stripe_fn: Callable[[int, int, int, bool], Tuple[RGBA, RGBA]],
    skirt_style: str = "wood",
) -> None:
    """
    Shared 48x48 3/4 market stall frame modeled directly on fm-prop-produce-stand.png:
      - y=2..3:   timber ridge beam
      - y=4..13:  flared 3/4 sloped cloth canopy (x=4..43 -> x=2..45)
      - y=14..16: 8 scalloped cloth valance tabs
      - y=17..32: shaded back-wall & oak posts
      - y=33..35: 3/4 wooden counter slab
      - y=36..44: wooden/brick lower stall skirt
      - y=45..46: opaque ground contact shadow
    """
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cedar = pal["cedar"]
    brick = pal["brick"]
    stone = pal["stone"]

    # 1) Ground shadow
    draw_ground_shadow(c, 3, 44, 45, 46, pal)

    # 2) Interior recessed back wall & timber posts (x=4..43, y=16..33)
    for y in range(16, 34):
        for x in range(4, 44):
            plank_dark = dwood[0] if (y % 4 == 0 or y <= 18) else dwood[1]
            if hnoise(x, y, 11) > 190 and y > 19:
                plank_dark = dwood[2]
            c.put(x, y, plank_dark)

    # Left & right sturdy timber posts (x=4..6 and x=41..43)
    for px0, is_left in ((4, True), (41, False)):
        c.vline(px0, 16, 33, wood[0] if is_left else wood[1])
        c.vline(px0 + 1, 16, 33, cedar[4] if is_left else wood[4])
        c.vline(px0 + 2, 16, 33, wood[3] if is_left else wood[0])

    # Interior vertical dividers for upper shelf & display bays
    for vx in (16, 31):
        c.vline(vx, 17, 32, wood[2])
        c.vline(vx + 1, 17, 32, dwood[0])

    # Horizontal shelf rail at y=23
    c.hline(6, 41, 23, cedar[4])
    c.hline(6, 41, 24, wood[1])

    # 3) 3/4 Countertop Slab (x=3..44, y=33..35)
    c.hline(3, 44, 33, wood[0])
    for x in range(4, 44):
        c.put(x, 34, cedar[6] if (x < 24 and hnoise(x, 34, 19) < 180) else cedar[5])
        c.put(x, 35, wood[4] if x < 28 else wood[3])
    c.put(3, 34, wood[0])
    c.put(44, 34, wood[0])
    c.put(3, 35, wood[0])
    c.put(44, 35, dwood[0])
    c.hline(3, 44, 36, dwood[0])

    # 4) Lower Stall Wainscot Skirt (x=4..43, y=37..44)
    for y in range(37, 45):
        c.put(4, y, wood[0])
        c.put(43, y, dwood[0])
        for x in range(5, 43):
            if y == 44:
                c.put(x, y, dwood[0])
                continue
            if skirt_style == "bakery_brick" and 16 <= x <= 31:
                # Warm brick hearth front with tiny arched iron oven door
                if x in (16, 31):
                    c.put(x, y, stone[2])
                elif 20 <= x <= 27 and y >= 39:
                    # Cast-iron hearth oven door with glowing ember peek
                    if y == 39 and x in (20, 27):
                        c.put(x, y, brick[2])
                    elif x in (20, 27) or y == 39:
                        c.put(x, y, pal["steel"][0])
                    elif y in (41, 42) and 22 <= x <= 25:
                        c.put(x, y, pal["orange"][4] if x in (23, 24) else pal["red"][3])
                    else:
                        c.put(x, y, pal["steel"][1])
                else:
                    row_idx = (y - 37) // 2
                    mortar = (y - 37) % 2 == 1 or ((x + row_idx * 2) % 4 == 0)
                    c.put(x, y, stone[4] if mortar else (brick[4] if hnoise(x, y, 71) < 150 else brick[3]))
            else:
                # Horizontal 3-plank tongue-and-groove timber wainscot
                if x in (23, 24):
                    c.put(x, y, cedar[4] if x == 23 else wood[1])
                elif y in (39, 42):
                    c.put(x, y, dwood[1])
                elif y in (37, 40, 43):
                    c.put(x, y, cedar[4] if x < 23 else wood[4])
                else:
                    c.put(x, y, wood[3] if hnoise(x, y, 29) < 170 else wood[2])

    # 5) Top Timber Ridge Beam (x=4..43, y=2..3)
    c.hline(4, 43, 2, wood[0])
    c.put(3, 3, wood[0])
    c.put(44, 3, wood[0])
    for x in range(4, 44):
        c.put(x, 3, cedar[5] if x < 28 else cedar[4])

    # 6) Sloped 3/4 Cloth Canopy (y=4..13, flaring x=4..43 -> x=2..45)
    for y in range(4, 14):
        dy = y - 4
        inset = 4 if dy < 3 else (3 if dy < 7 else 2)
        xl, xr = inset, 47 - inset
        # Map x linearly into 8 stripes (0..7) across canopy width so stripes flare naturally!
        span = xr - xl + 1
        for x in range(xl, xr + 1):
            rel = (x - xl) * 8 // span
            stripe_idx = min(7, max(0, rel))
            fill_col, edge_col = stripe_fn(stripe_idx, x, y, False)
            if x == xl or x == xr:
                c.put(x, y, edge_col)
            else:
                c.put(x, y, fill_col)

    # 7) Scalloped Cloth Valance Tabs (y=14..16, 8 tabs of 5..6px across x=2..45)
    # 8 tabs spanning x=2..45 (44px total: indices 0..7 -> widths 5,6,5,6,6,5,6,5)
    tab_bounds = [
        (2, 6),
        (7, 12),
        (13, 17),
        (18, 23),
        (24, 29),
        (30, 34),
        (35, 40),
        (41, 45),
    ]
    for s_idx, (tx0, tx1) in enumerate(tab_bounds):
        for y in (14, 15, 16):
            for x in range(tx0, tx1 + 1):
                is_corner = x in (tx0, tx1)
                if y == 16 and is_corner:
                    # Scallop notch reveals dark awning underside shadow
                    c.put(x, y, dwood[0])
                    continue
                fill_col, edge_col = stripe_fn(s_idx, x, y, True)
                if y == 16 or (y == 15 and is_corner) or x in (2, 45):
                    c.put(x, y, edge_col)
                else:
                    c.put(x, y, fill_col)


# =============================================================================
# 1. fm-f18-prop-flower-stall (3x3 = 48x48 px) — 생화 화분 장터 노점
# =============================================================================


def build_flower_stall(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 48)
    fol = pal["foliage"]
    grn = pal["green"]
    white = pal["white"]
    cream = pal["cream"]
    yel = pal["yellow"]
    ora = pal["orange"]
    pink = pal["pink"]
    red = pal["red"]
    aka = pal["aka"]
    brick = pal["brick"]
    cha = pal["cha"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cedar = pal["cedar"]
    steel = pal["steel"]

    def green_cream_stripe(s_idx: int, x: int, y: int, valance: bool) -> Tuple[RGBA, RGBA]:
        is_green = (s_idx % 2) == 0
        sun_bias = 1 if x < 24 else 0
        if is_green:
            edge = fol[0]
            if valance:
                col = fol[2] if y == 14 else fol[1]
            elif y <= 6:
                col = fol[5] if sun_bias else fol[4]
            elif y <= 10:
                col = fol[4] if (hnoise(x, y, 5) < 190) else grn[3]
            else:
                col = fol[3]
            return col, edge
        else:
            edge = cream[0]
            if valance:
                col = cream[4] if y == 14 else cream[3]
            elif y <= 6:
                col = white[6]
            elif y <= 10:
                col = white[5] if sun_bias else cream[5]
            else:
                col = cream[4]
            return col, edge

    draw_stall_chassis_3x3(c, pal, green_cream_stripe, skirt_style="wood")

    # Upper Center Emblem Plaque (x=18..29, y=17..22) — PURE SUNFLOWER EMBLEM (ZERO TEXT)
    c.fill_rect(18, 17, 29, 22, dwood[1])
    c.hline(18, 29, 17, cedar[4])
    c.hline(18, 29, 22, wood[0])
    c.vline(18, 17, 22, cedar[4])
    c.vline(29, 17, 22, wood[0])
    # Pure sunflower blossom + twin leaves emblem centered at (23..24, 19..20)
    for px, py in ((23, 18), (24, 18), (22, 19), (25, 19), (22, 20), (25, 20), (23, 21), (24, 21)):
        c.put(px, py, yel[5] if py <= 19 else ora[4])
    c.put(23, 19, cha[1])
    c.put(24, 19, dwood[1])
    c.put(23, 20, dwood[1])
    c.put(24, 20, cha[2])
    # Flanking green leaves on plaque
    c.put(20, 20, grn[4])
    c.put(21, 19, grn[5])
    c.put(26, 19, grn[4])
    c.put(27, 20, grn[3])

    # Upper-Left Hanging Terracotta Flower Basket (x=8..14, y=17..22)
    c.put(11, 17, straw[3] if (straw := pal["straw"]) else cedar[4])
    c.line(9, 19, 11, 17, straw[3])
    c.line(13, 19, 11, 17, straw[2])
    c.hline(9, 13, 20, aka[5])
    c.hline(10, 12, 21, aka[3])
    # Trailing pink & yellow blooms + cascading ivy
    for bx, by, bc in ((8, 19, grn[4]), (9, 18, pink[5]), (11, 18, yel[5]), (13, 18, pink[4]), (14, 19, grn[3]), (8, 21, fol[4])):
        c.put(bx, by, bc)

    # Upper-Right Hanging Herb & Lavender Bundles + Mini Clay Pots (x=33..39, y=17..22)
    for hx, flower_c in ((34, pal["navy"][5]), (37, pink[4]), (39, yel[4])):
        c.put(hx, 17, straw[4])
        c.vline(hx, 18, 19, fol[4])
        c.put(hx - 1, 20, flower_c)
        c.put(hx, 20, flower_c)
        c.put(hx, 21, flower_c)

    # Lower Display Bay 1 (Left, x=7..15, y=24..32): Galvanized Buckets of Tall Sunflowers!
    for bx0 in (8, 12):
        # Tin flower bucket (y=29..32)
        c.fill_rect(bx0, 29, bx0 + 3, 32, steel[4])
        c.vline(bx0, 29, 32, steel[2])
        c.vline(bx0 + 1, 29, 32, steel[6])
        c.vline(bx0 + 3, 29, 32, steel[1])
        c.hline(bx0, bx0 + 3, 29, steel[5])
    # Lush foliage & sunflower heads (y=24..29)
    for y in range(25, 30):
        for x in range(7, 16):
            if hnoise(x, y, 33) < 170:
                c.put(x, y, grn[3] if (x + y) % 2 == 0 else fol[3])
    for sx, sy in ((9, 25), (13, 25), (11, 27)):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1)):
            c.put(sx + dx, sy + dy, yel[5] if dy <= 0 else ora[4])
        c.put(sx, sy, dwood[1])

    # Lower Display Bay 2 (Center, x=18..30, y=24..32): Wooden Tubs of Pink, Red & Gold Tulips!
    c.fill_rect(18, 30, 30, 32, cedar[4])
    c.hline(18, 30, 30, cedar[5])
    c.hline(18, 30, 32, wood[2])
    # Upright tulip stems & leaves
    for x in range(18, 31):
        c.vline(x, 27, 29, grn[4] if x % 2 == 0 else fol[3])
    tulip_specs = [
        (19, 25, pink[5], pink[3]),
        (21, 26, red[4], red[2]),
        (23, 24, yel[5], ora[4]),
        (25, 26, pink[5], pink[3]),
        (27, 25, red[5], red[3]),
        (29, 26, pal["blue"][5], pal["blue"][3]),
    ]
    for tx, ty, hi_c, lo_c in tulip_specs:
        c.put(tx, ty, hi_c)
        c.put(tx - 1, ty + 1, hi_c)
        c.put(tx, ty + 1, lo_c)
        c.put(tx + 1, ty + 1, lo_c)

    # Lower Display Bay 3 (Right, x=33..40, y=24..32): Crimson Roses & Stacked Terracotta Pots!
    # Rose bush bucket on left half (x=33..36)
    c.fill_rect(33, 29, 36, 32, steel[3])
    c.vline(34, 29, 32, steel[5])
    for y in range(25, 29):
        for x in range(32, 37):
            c.put(x, y, fol[2] if (x + y) % 2 else fol[4])
    for rx, ry in ((33, 25), (35, 26), (34, 28)):
        c.put(rx, ry, red[4])
        c.put(rx + 1, ry, red[2])
        c.put(rx, ry - 1, pink[4])
    # Stacked terracotta pots on right half (x=37..40, y=25..32)
    for py, rim_c, body_c in ((25, aka[6], aka[4]), (28, aka[5], aka[3]), (30, brick[5], brick[3])):
        c.hline(37, 40, py, rim_c)
        c.hline(38, 39, py + 1, body_c)

    # Countertop Props: Copper Watering Can (x=21..26, y=31..34) & Paper-Wrapped Bouquet (x=8..13, y=32..34)
    c.fill_rect(22, 31, 25, 34, aka[5])
    c.vline(22, 31, 34, aka[6])
    c.vline(25, 31, 34, aka[2])
    c.line(20, 31, 22, 33, aka[4])  # spout
    c.put(20, 31, yel[5])  # brass rose sprinkler
    c.put(26, 32, aka[3])  # handle

    # Kraft-paper wrapped flower bouquet lying on counter left
    c.hline(9, 13, 33, straw[5])
    c.hline(10, 13, 34, straw[3])
    c.put(8, 32, pink[5])
    c.put(9, 32, yel[5])
    c.put(8, 33, grn[4])
    c.put(11, 33, red[4])

    # Foreground Left: Large Terracotta Planter Pot with Blooming Marigolds & Daisies (x=2..11, y=35..45)
    # Lush flower crown (y=34..38)
    for y in range(35, 39):
        for x in range(2, 12):
            if (x in (2, 11) and y == 35):
                continue
            c.put(x, y, fol[3] if (x + y) % 2 == 0 else grn[4])
    for fx, fy, fc in ((4, 35, yel[5]), (6, 34, white[6]), (8, 35, pink[5]), (9, 36, yel[5]), (5, 37, ora[4])):
        c.put(fx, fy, fc)
        c.put(fx + 1, fy, fc)
    c.put(6, 35, yel[4])
    # Terracotta pot rim (y=39..40) & tapered pot body (y=41..45)
    c.hline(2, 11, 38, aka[0])
    c.hline(2, 11, 39, aka[6])
    c.put(2, 39, aka[1])
    c.put(11, 39, aka[0])
    c.hline(2, 11, 40, aka[3])
    for y in range(41, 45):
        in_x = 1 if y >= 43 else 0
        xl, xr = 3 + in_x, 10 - in_x
        c.put(xl, y, aka[1])
        c.put(xr, y, aka[0])
        for x in range(xl + 1, xr):
            c.put(x, y, aka[5] if x <= xl + 2 else (aka[4] if x <= xr - 2 else aka[2]))
    c.hline(4, 9, 45, aka[0])

    # Foreground Right: Pair of Terracotta Pots with Tulips & Fern (x=36..45, y=36..45)
    # Tall clay pot at x=36..41, y=39..45 + smaller front pot at x=40..45, y=41..45
    for fx, fy, fc in ((37, 36, grn[4]), (38, 35, red[4]), (39, 36, red[5]), (40, 37, grn[3]), (42, 38, grn[5]), (43, 37, yel[5]), (44, 38, grn[3])):
        c.put(fx, fy, fc)
    c.hline(36, 41, 38, aka[0])
    c.hline(36, 41, 39, aka[5])
    for y in range(40, 45):
        c.put(36, y, aka[1])
        c.put(41, y, aka[0])
        for x in range(37, 41):
            c.put(x, y, aka[4] if x <= 38 else aka[2])
    c.hline(37, 40, 45, aka[0])

    # Smaller front-right pot (x=40..45, y=40..45)
    c.hline(40, 45, 40, brick[1])
    c.hline(40, 45, 41, brick[6])
    for y in range(42, 45):
        c.put(40, y, brick[1])
        c.put(45, y, brick[0])
        for x in range(41, 45):
            c.put(x, y, brick[5] if x <= 42 else brick[3])
    c.hline(41, 44, 45, brick[0])

    return c


# =============================================================================
# 2. fm-f18-prop-cheese-honey-stall (3x3 = 48x48 px) — 수제 치즈·꿀 장터 매대
# =============================================================================


def build_cheese_honey_stall(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 48)
    yel = pal["yellow"]
    cha = pal["cha"]
    ora = pal["orange"]
    aka = pal["aka"]
    red = pal["red"]
    white = pal["white"]
    cream = pal["cream"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cedar = pal["cedar"]
    straw = pal["straw"]
    steel = pal["steel"]
    kuro = pal["kuro"]

    def gold_cream_stripe(s_idx: int, x: int, y: int, valance: bool) -> Tuple[RGBA, RGBA]:
        is_gold = (s_idx % 2) == 0
        sun_bias = 1 if x < 24 else 0
        if is_gold:
            edge = cha[1]
            if valance:
                col = cha[5] if y == 14 else cha[4]
            elif y <= 6:
                col = cha[7] if sun_bias else yel[4]
            elif y <= 10:
                col = cha[6] if hnoise(x, y, 17) < 185 else yel[3]
            else:
                col = cha[5]
            return col, edge
        else:
            edge = cream[0]
            if valance:
                col = yel[5] if y == 14 else cream[4]
            elif y <= 6:
                col = white[6]
            elif y <= 10:
                col = yel[5] if sun_bias else cream[5]
            else:
                col = cream[4]
            return col, edge

    draw_stall_chassis_3x3(c, pal, gold_cream_stripe, skirt_style="wood")

    # Upper Center Emblem Plaque (x=18..29, y=17..22) — PURE HONEYCOMB & BEE EMBLEM (ZERO TEXT)
    c.fill_rect(18, 17, 29, 22, dwood[1])
    c.hline(18, 29, 17, cha[6])
    c.hline(18, 29, 22, wood[0])
    c.vline(18, 17, 22, cha[6])
    c.vline(29, 17, 22, wood[0])
    # Golden hexagonal honeycomb cells + tiny bee wings emblem
    for hx, hy in ((21, 19), (22, 18), (23, 19), (22, 20), (24, 18), (25, 19), (24, 20)):
        c.put(hx, hy, yel[5] if (hx + hy) % 2 == 0 else cha[6])
    # Tiny bee icon at right of comb (x=26..27, y=19..20)
    c.put(26, 18, white[6])  # wing
    c.put(27, 18, white[5])  # wing
    c.put(26, 19, yel[5])
    c.put(27, 19, dwood[0])

    # Upper Left & Right Shelves (y=18..22): Glowing Amber Honey Jars with Cloth Caps!
    for jx in (8, 12, 33, 37):
        # Cloth-tied jar lid (y=18)
        c.hline(jx, jx + 2, 18, white[6] if jx in (8, 33) else yel[5])
        # Amber honey body (y=19..22)
        for jy in range(19, 23):
            c.put(jx, jy, white[6] if jy == 20 else cha[7])
            c.put(jx + 1, jy, ora[4] if jy <= 20 else cha[5])
            c.put(jx + 2, jy, cha[4] if jy <= 20 else cha[3])

    # Lower Display Bay 1 (Left, x=7..15, y=25..32): Stacked Golden Cheese Wheels!
    # Large bottom cheese wheel (x=7..15, y=28..32) with 3/4 flat top & cut wedge
    c.hline(8, 14, 28, yel[5])
    c.hline(7, 15, 29, yel[5])
    c.put(10, 29, cha[5])  # Swiss cheese eye
    c.put(13, 29, cha[5])
    for y in range(30, 33):
        c.put(7, y, cha[4])
        c.put(15, y, cha[2])
        for x in range(8, 15):
            if x >= 12 and y <= 31:
                # Cut wedge interior showing creamy yellow paste
                c.put(x, y, yel[4] if x == 12 else yel[3])
            else:
                c.put(x, y, cha[6] if x <= 10 else cha[5])
    # Smaller top golden wheel perched on left (x=8..13, y=25..27)
    c.hline(9, 12, 25, white[6])
    c.hline(8, 13, 26, yel[5])
    c.hline(8, 13, 27, cha[6])

    # Lower Display Bay 2 (Center, x=18..30, y=25..32): Framed Beeswax Honeycombs!
    for fx0 in (18, 25):
        # Wooden comb frame (6x7 px)
        c.fill_rect(fx0, 25, fx0 + 5, 32, cedar[5])
        c.hline(fx0, fx0 + 5, 32, wood[2])
        c.vline(fx0 + 5, 25, 32, wood[2])
        # Golden hexagonal wax comb texture inside frame
        for y in range(26, 32):
            for x in range(fx0 + 1, fx0 + 5):
                cell = (x + y) % 2 == 0
                c.put(x, y, yel[5] if (cell and y <= 28) else (cha[7] if cell else cha[5]))
                if (x == fx0 + 2 and y == 28) or (x == fx0 + 3 and y == 30):
                    c.put(x, y, ora[3])  # glistening raw honey cell

    # Lower Display Bay 3 (Right, x=33..40, y=25..32): Red-Wax Gouda Wheel & Tall Honey Jars!
    # Red-waxed Edam/Gouda cheese wheel (x=33..37, y=28..32) with golden wedge slice cut out
    c.hline(34, 36, 28, red[4])
    c.hline(33, 37, 29, red[3])
    c.put(35, 29, yel[5])
    c.put(36, 29, yel[4])
    for y in range(30, 33):
        for x in range(33, 38):
            if x in (35, 36) and y <= 31:
                c.put(x, y, yel[4])
            else:
                c.put(x, y, red[3] if x <= 34 else red[1])
    # Tall honey jar + wooden dipper at x=38..40, y=25..32
    c.put(39, 25, cedar[5])  # dipper stick
    c.hline(38, 40, 26, white[6])
    for y in range(27, 33):
        c.put(38, y, white[6] if y == 28 else cha[7])
        c.put(39, y, ora[4])
        c.put(40, y, cha[4])

    # Countertop Props: Cheese Wedge on Cutting Board (x=10..16, y=32..34) & Brass Scale (x=22..26, y=30..34)
    c.hline(10, 16, 34, cedar[3])
    c.hline(11, 15, 33, yel[5])
    c.hline(12, 14, 32, white[6])
    c.put(13, 33, cha[5])
    # Mini brass balance scale at center counter
    c.vline(24, 30, 34, cha[6])
    c.hline(22, 26, 31, yel[5])
    c.hline(23, 25, 34, cha[4])
    c.put(22, 32, yel[4])
    c.put(26, 32, yel[4])

    # Foreground Left: Painted Cream Wooden Langstroth Beehive Box + Honey Jar (x=2..12, y=35..45)
    # Gabled 3/4 tin/wood hive roof (y=35..37)
    c.hline(3, 11, 35, wood[0])
    c.hline(2, 12, 36, white[6])
    c.put(2, 36, cream[1])
    c.put(12, 36, cream[0])
    c.hline(2, 12, 37, cream[4])
    # Two stacked cream hive supers (y=38..44) with recessed handholds & bottom bee entrance
    for y in range(38, 45):
        c.put(3, y, cream[1])
        c.put(11, y, kuro[1])
        for x in range(4, 11):
            if y == 41:
                c.put(x, y, cream[2])  # super seam
            elif y == 44 and 5 <= x <= 9:
                c.put(x, y, dwood[0])  # bee entrance slot
            elif y in (39, 42) and 6 <= x <= 8:
                c.put(x, y, cream[3])  # recessed handle
            else:
                c.put(x, y, white[6] if x <= 6 else cream[5])
    c.hline(3, 11, 45, wood[0])
    # Tiny amber jar perched on hive roof
    c.hline(6, 8, 33, white[6])
    c.hline(6, 8, 34, cha[7])
    c.put(7, 34, ora[4])

    # Foreground Right: Oak Cheese Aging Cask Crowned with Mini Golden Cheese Wheel (x=36..45, y=35..45)
    # Mini cheese wheel on top (x=38..43, y=35..37)
    c.hline(38, 43, 35, cha[2])
    c.hline(38, 43, 36, yel[5])
    c.hline(38, 43, 37, cha[6])
    c.put(38, 36, cha[2])
    c.put(43, 36, cha[1])
    # Oak barrel / aging tub (x=36..45, y=38..45) with dark iron hoops
    c.hline(36, 45, 38, wood[0])
    for y in range(39, 45):
        c.put(36, y, wood[0])
        c.put(45, y, dwood[0])
        is_hoop = y in (40, 43)
        for x in range(37, 45):
            if is_hoop:
                c.put(x, y, steel[3] if x <= 40 else steel[1])
            else:
                stave = (x % 2 == 0)
                c.put(x, y, cedar[5] if (x <= 39 and stave) else (wood[4] if x <= 41 else wood[2]))
    c.hline(37, 44, 45, dwood[0])

    return c


# =============================================================================
# 3. fm-f18-prop-bakery-pie-stall (3x3 = 48x48 px) — 화덕 파이·빵 장터 매대
# =============================================================================


def build_bakery_pie_stall(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 48)
    red = pal["red"]
    pink = pal["pink"]
    maple = pal["maple"]
    rooftile = pal["rooftile"]
    white = pal["white"]
    cream = pal["cream"]
    cha = pal["cha"]
    aka = pal["aka"]
    ora = pal["orange"]
    yel = pal["yellow"]
    straw = pal["straw"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cedar = pal["cedar"]
    glass = pal["glass"]

    def red_gingham_stripe(s_idx: int, x: int, y: int, valance: bool) -> Tuple[RGBA, RGBA]:
        """Authentic 3/4 red-and-cream country gingham check weave!"""
        row_band = ((y - 4) // 3) % 2
        col_odd = (s_idx % 2) == 1
        sun_bias = 1 if x < 24 else 0
        if valance:
            # Alternating crimson & rose-gingham valance tabs
            if col_odd:
                return (red[3] if y == 14 else red[2]), red[0]
            return (pink[5] if y == 14 else cream[4]), red[1]

        if col_odd and row_band == 0:
            # Deep crimson intersection square
            col = red[4] if (y <= 6 and sun_bias) else (red[3] if y <= 10 else red[2])
            return col, red[0]
        elif col_odd or row_band == 0:
            # Mid-pink / rose warp-or-weft gingham square
            weave = (x + y) % 2 == 0
            if weave:
                col = pink[4] if y <= 9 else pink[3]
            else:
                col = red[4] if y <= 7 else pink[4]
            return col, red[1]
        else:
            # Crisp cream-white square
            col = white[6] if y <= 7 else (white[5] if sun_bias else cream[5])
            return col, cream[1]

    draw_stall_chassis_3x3(c, pal, red_gingham_stripe, skirt_style="bakery_brick")

    # Upper Center Emblem Plaque (x=18..29, y=17..22) — PURE GOLDEN PIE & WHEAT EMBLEM (ZERO TEXT)
    c.fill_rect(18, 17, 29, 22, dwood[1])
    c.hline(18, 29, 17, cedar[5])
    c.hline(18, 29, 22, wood[0])
    c.vline(18, 17, 22, cedar[5])
    c.vline(29, 17, 22, wood[0])
    # Golden crescent croissant / wheat-sheaf emblem (pure graphic, zero letters)
    for px, py, pc in (
        (21, 20, cha[6]),
        (22, 19, cha[7]),
        (23, 18, yel[5]),
        (24, 18, yel[5]),
        (25, 19, cha[7]),
        (26, 20, cha[5]),
        (23, 19, aka[5]),
        (24, 19, aka[5]),
        (22, 20, cha[5]),
        (25, 20, cha[4]),
    ):
        c.put(px, py, pc)

    # Upper Left & Right Bread Racks (y=18..22): Scored Artisan Sourdough Boules!
    for lx in (7, 12, 33, 37):
        # Crusty round boule loaf (4x4 px) with pale flour slash
        c.hline(lx + 1, lx + 2, 19, cha[7])
        c.hline(lx, lx + 3, 20, cha[6])
        c.put(lx + 1, 20, white[6])  # flour score slash
        c.hline(lx, lx + 3, 21, cha[5])
        c.hline(lx, lx + 3, 22, cha[3])

    def draw_lattice_pie(cx: int, cy: int, berry_hi: RGBA, berry_lo: RGBA) -> None:
        """Crisp 7x5 3/4 lattice berry pie in crimped ceramic dish."""
        # Ceramic dish rim & base
        c.hline(cx - 2, cx + 2, cy - 2, cha[7])
        c.hline(cx - 3, cx + 3, cy - 1, yel[5])
        c.hline(cx - 3, cx + 3, cy, cha[6])
        c.hline(cx - 3, cx + 3, cy + 1, white[5])
        c.hline(cx - 2, cx + 2, cy + 2, cream[3])
        # Lattice crust vs jewel-like berry filling pockets
        for dy in (-1, 0):
            for dx in range(-2, 3):
                if (dx + dy) % 2 == 0:
                    c.put(cx + dx, cy + dy, cha[7] if dx <= 0 else cha[6])
                else:
                    c.put(cx + dx, cy + dy, berry_hi if dx < 0 else berry_lo)

    # Lower Display Bay 1 (Left, x=7..15, y=25..32): Blueberry & Raspberry Lattice Pies!
    draw_lattice_pie(11, 27, pal["navy"][3], pal["navy"][1])
    draw_lattice_pie(11, 31, red[4], red[2])

    # Lower Display Bay 2 (Center, x=18..30, y=25..32): Cherry Pies & Strawberry Tartlets on Lace Mat!
    c.hline(18, 30, 32, white[6])
    draw_lattice_pie(21, 27, red[4], maple[3])
    draw_lattice_pie(27, 30, maple[5], maple[3])
    # Mini iced cinnamon buns at x=19..22, y=30..31
    for bx in (19, 21):
        c.put(bx, 30, white[6])
        c.put(bx + 1, 30, cha[6])
        c.put(bx, 31, cha[5])
        c.put(bx + 1, 31, cha[4])

    # Lower Display Bay 3 (Right, x=33..40, y=25..32): Wicker Tray of Crusty Loaves & Brioche!
    c.fill_rect(33, 29, 40, 32, straw[3])
    c.hline(33, 40, 29, straw[5])
    # Diagonal scored baguettes / loaves standing in tray
    for bx, col_hi, col_lo in ((34, cha[7], cha[5]), (36, aka[7], aka[5]), (38, cha[7], cha[4])):
        c.put(bx, 25, col_hi)
        c.put(bx, 26, white[6])
        c.put(bx + 1, 26, col_hi)
        c.put(bx, 27, col_hi)
        c.put(bx + 1, 27, col_lo)
        c.put(bx + 1, 28, col_lo)

    # Countertop Glass Cake Cloche with Berry Tart (x=21..26, y=30..34)
    c.hline(21, 26, 34, white[6])  # porcelain cake stand plate
    c.hline(22, 25, 33, cha[6])   # tart crust inside dome
    c.hline(23, 24, 32, red[4])   # berry crown inside dome
    # Translucent-look binary-alpha glass dome rim & highlight (using glass[5..6])
    c.hline(23, 24, 30, glass[6])
    c.put(22, 31, glass[6])
    c.put(25, 31, glass[4])
    c.put(21, 32, glass[6])
    c.put(26, 32, glass[4])
    c.put(21, 33, glass[5])
    c.put(26, 33, glass[3])

    # Foreground Left: Woven Wicker Basket Brimming with Golden Baguettes (x=2..12, y=34..45)
    # Tall crusty baguettes poking up (y=34..38) wrapped in red-check napkin
    for bx, top_y in ((4, 34), (7, 33), (9, 35)):
        for y in range(top_y, 39):
            c.put(bx, y, cha[7] if y % 2 else white[6])
            c.put(bx + 1, y, cha[6] if y < 37 else cha[5])
    # Red gingham cloth napkin liner over basket rim (y=38..39)
    for x in range(2, 13):
        c.put(x, 38, red[4] if x % 2 == 0 else white[6])
        c.put(x, 39, pink[4] if x % 2 == 1 else red[2])
    # Wicker basket weave body (x=2..12, y=40..45)
    for y in range(40, 45):
        in_x = 1 if y == 44 else 0
        xl, xr = 2 + in_x, 12 - in_x
        c.put(xl, y, wood[1])
        c.put(xr, y, wood[0])
        for x in range(xl + 1, xr):
            weave = (x + y) % 2 == 0
            c.put(x, y, straw[5] if (weave and x <= 7) else (cha[6] if weave else straw[2]))
    c.hline(3, 11, 45, wood[0])

    # Foreground Right: Wicker Hamper Crowned by a Fresh Lattice Berry Pie (x=35..45, y=36..45)
    draw_lattice_pie(40, 38, red[4], rooftile[2])
    c.hline(35, 45, 40, wood[1])
    for y in range(41, 45):
        c.put(35, y, wood[1])
        c.put(45, y, wood[0])
        for x in range(36, 45):
            weave = (x + y) % 2 == 0
            c.put(x, y, straw[4] if weave else cha[4])
    c.hline(36, 44, 45, wood[0])

    return c


# =============================================================================
# 4. fm-f18-str-harvest-festival-arch (4x3 = 64x48 px, structure) — 수확제 환영 화환 아치문
# =============================================================================


def build_harvest_festival_arch(pal: Palette) -> PixelCanvas:
    """
    64x48 timber harvest festival arch with strictly OPEN central 2-tile walkway (x=16..47):
      - Squared river-stone plinths & twin timber columns at x=3..15 and x=48..60
      - 3/4 cedar-shingled crossbeam rooflet at y=3..11
      - Ornate sun-wheat medallion crest at top center (ZERO text/letters!)
      - Lush autumn wheat sheaves, maple garlands, colorful pennant buntings & warm lanterns
    """
    c = PixelCanvas(64, 48)
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    stone = pal["stone"]
    flag = pal["flagstone"]
    yel = pal["yellow"]
    straw = pal["straw"]
    ora = pal["orange"]
    aka = pal["aka"]
    maple = pal["maple"]
    red = pal["red"]
    fol = pal["foliage"]
    grn = pal["green"]
    teal = pal["teal"]
    white = pal["white"]
    cream = pal["cream"]
    steel = pal["steel"]

    # 1) Separate Left & Right Ground Shadows ONLY (x=16..47 central 2-tile walkway stays 100% open!)
    draw_ground_shadow(c, 2, 15, 45, 46, pal)
    draw_ground_shadow(c, 48, 61, 45, 46, pal)

    # 2) Squared 3/4 River-Stone Column Plinths (x=4..14 and x=49..59, y=35..44)
    for px0, px1 in ((4, 14), (49, 59)):
        # 3/4 Stone cap top surface (y=35..37)
        c.hline(px0, px1, 35, stone[0])
        for y in (36, 37):
            c.put(px0, y, stone[1])
            c.put(px1, y, stone[0])
            for x in range(px0 + 1, px1):
                c.put(x, y, stone[6] if y == 36 and x < px1 - 2 else stone[5])
        c.hline(px0, px1, 38, stone[1])
        # Coursed ashlar masonry front face (y=39..44)
        for y in range(39, 45):
            c.put(px0, y, stone[0])
            c.put(px1, y, stone[0])
            for x in range(px0 + 1, px1):
                if y == 44:
                    c.put(x, y, stone[0])
                elif y == 41 or ((x + (y // 3) * 3) % 5 == 0):
                    c.put(x, y, flag[1])  # mortar joint
                else:
                    c.put(x, y, stone[4] if x <= px0 + 4 else flag[3])

    # 3) Heavy Squared Timber Columns & Curved Knee-Braces (y=11..35)
    for col_x0, is_left in ((6, True), (51, False)):
        # 7px sturdy timber post (col_x0 .. col_x0+6)
        for y in range(11, 36):
            c.put(col_x0, y, wood[0])
            c.put(col_x0 + 6, y, dwood[0])
            for dx in range(1, 6):
                grain = hnoise(col_x0 + dx, y, 61)
                if dx in (1, 2):
                    col = cedar[5] if grain < 175 else cedar[4]
                elif dx in (3, 4):
                    col = wood[4] if grain < 170 else cha[4]
                else:
                    col = wood[2]
                c.put(col_x0 + dx, y, col)
        # Decorative iron post collar with brass studs at y=33..34
        c.hline(col_x0, col_x0 + 6, 33, steel[2])
        c.hline(col_x0, col_x0 + 6, 34, steel[0])
        c.put(col_x0 + 2, 33, yel[5])
        c.put(col_x0 + 4, 33, yel[4])

        #Spiral autumn vine & golden wheat ribbon wrapping post (y=20..31)
        for step in range(8):
            vy = 21 + step
            vx = col_x0 + 1 + ((step if is_left else (7 - step)) % 5)
            c.put(vx, vy, fol[3] if step % 2 == 0 else grn[4])
            if step in (2, 5):
                c.put(vx + (1 if vx < col_x0 + 5 else -1), vy, maple[5] if step == 2 else yel[5])

    # Diagonal Timber Arch Knee-Braces (x=13..21 left, x=42..50 right, y=13..21 — high clearance!)
    for i in range(8):
        # Left brace sloping from (13, 20) up to (20, 13)
        lx, ly = 13 + i, 20 - i
        c.vline(lx, ly - 1, ly + 1, cedar[4] if i < 4 else wood[4])
        c.put(lx, ly + 2, wood[0])
        # Right brace sloping from (50, 20) up to (43, 13)
        rx, ry = 50 - i, 20 - i
        c.vline(rx, ry - 1, ry + 1, wood[4] if i < 4 else wood[3])
        c.put(rx, ry + 2, dwood[0])

    # 4) 3/4 Sloped Cedar-Shingle Crossbeam Roof & Timber Lintel (x=2..61, y=3..14)
    # Visible 3/4 top shingle slope (y=3..9, flaring x=4..59 -> x=2..61)
    c.hline(5, 58, 3, wood[0])
    for y in range(4, 10):
        inset = 4 if y <= 5 else (3 if y <= 7 else 2)
        xl, xr = inset, 63 - inset
        c.put(xl, y, wood[0])
        c.put(xr, y, dwood[0])
        for x in range(xl + 1, xr):
            shingle_edge = (y in (6, 8)) and ((x + y * 2) % 4 == 0)
            if y == 4:
                c.put(x, y, cedar[6] if x < 36 else cedar[5])
            elif shingle_edge:
                c.put(x, y, wood[2])
            elif y <= 6:
                c.put(x, y, cha[6] if hnoise(x, y, 81) < 160 else cedar[5])
            else:
                c.put(x, y, cha[5] if hnoise(x, y, 82) < 165 else wood[4])
    # Eave fascia & main horizontal arch lintel beam (y=10..13, x=2..61)
    c.hline(2, 61, 10, dwood[0])
    for y in (11, 12):
        c.put(3, y, wood[0])
        c.put(60, y, dwood[0])
        for x in range(4, 60):
            c.put(x, y, cedar[5] if y == 11 else wood[3])
    c.hline(3, 60, 13, dwood[0])

    # 5) Lush Autumn Wheat Sheaves & Maple-Leaf Garlands Draped Across Arch (y=9..18)
    for x in range(5, 59):
        # Swag curve dipping slightly at x=18..25 and x=38..45, rising toward center crest
        dist_l = abs(x - 21)
        dist_r = abs(x - 42)
        dip = 0
        if dist_l <= 7:
            dip = (7 - dist_l) // 2
        elif dist_r <= 7:
            dip = (7 - dist_r) // 2
        gy = 12 + dip
        for dy in (-1, 0, 1):
            n = hnoise(x, gy + dy, 93)
            if n < 75:
                col = yel[5] if dy <= 0 else straw[4]  # golden wheat ears
            elif n < 135:
                col = maple[5] if dy <= 0 else maple[3]  # crimson maple leaves
            elif n < 185:
                col = ora[5] if dy <= 0 else aka[5]  # russet oak leaves
            else:
                col = fol[4] if dy <= 0 else fol[2]  # evergreen fir sprigs
            c.put(x, gy + dy, col)

    # 6) Colorful Triangular Pennant Buntings Under Central Archway (x=16..47, y=15..20)
    # Keeps y >= 21 completely clear across central walkway x=18..45!
    pennant_cols = [
        (red[4], red[2]),
        (yel[5], cha[5]),
        (teal[4], teal[2]),
        (white[6], cream[4]),
        (ora[5], aka[4]),
        (red[4], red[2]),
        (yel[5], cha[5]),
    ]
    c.hline(16, 47, 15, straw[4])  # twine bunting cord
    for idx, (p_hi, p_lo) in enumerate(pennant_cols):
        px = 18 + idx * 4
        py = 16 + (1 if idx in (2, 3, 4) else 0)
        c.hline(px - 1, px + 1, py, p_hi)
        c.hline(px - 1, px, py + 1, p_hi)
        c.put(px + 1, py + 1, p_lo)
        c.put(px, py + 2, p_lo)

    # 7) Warm Glowing Festival Lanterns Hung Under Left & Right Arch Haunches
    for lx in (15, 48):
        c.vline(lx, 14, 16, steel[1])  # iron chain
        c.hline(lx - 1, lx + 1, 17, steel[1])  # lantern cap
        for ly in (18, 19, 20):
            c.put(lx - 1, ly, ora[4])
            c.put(lx, ly, white[6] if ly == 19 else yel[5])
            c.put(lx + 1, ly, ora[3])
        c.hline(lx - 1, lx + 1, 21, steel[0])  # lantern base

    # 8) Central Sun-Wheat Medallion Crest (cx=31..32, cy=8..9 — ZERO TEXT, pure sun + wheat ears!)
    # Circular carved wood shield (r=5..6 around x=31.5, y=8.5)
    for y in range(2, 16):
        for x in range(25, 39):
            dx = x - 31.5
            dy = y - 8.5
            d2 = dx * dx + dy * dy
            if d2 <= 34.0:
                if d2 >= 23.0:
                    c.put(x, y, cha[6] if dy < 0 else wood[1])
                else:
                    c.put(x, y, dwood[1])
    # Golden sunburst rays & sun disk at center of medallion
    for rx, ry in (
        (31, 4), (32, 4), (31, 13), (32, 13),
        (27, 8), (27, 9), (36, 8), (36, 9),
        (28, 5), (35, 5), (28, 12), (35, 12),
    ):
        c.put(rx, ry, yel[4])
    # Crossed wheat stalks flanking sun core
    for step in range(-3, 4):
        c.put(29 + (step // 2), 9 + step, straw[5])
        c.put(34 - (step // 2), 9 + step, straw[5])
    # Glowing golden sun core (4x4 at x=30..33, y=7..10)
    c.fill_rect(30, 7, 33, 10, yel[5])
    c.put(31, 8, white[6])
    c.put(32, 9, ora[4])
    c.put(30, 10, aka[5])
    c.put(33, 10, aka[5])

    # 9) Base Harvest Accents Strictly Outside Central Walkway (x=2..15 left, x=48..61 right)
    # Left base: Golden wheat sheaf + plump orange pumpkin at foot of left stone plinth (x=2..10, y=38..45)
    for wy in range(34, 42):
        c.put(3, wy, yel[5] if wy <= 37 else straw[4])
        c.put(4, wy, straw[5] if wy <= 37 else cha[5])
        c.put(5, wy, yel[4] if wy <= 36 else straw[3])
    c.hline(3, 5, 39, red[3])  # red ribbon tying sheaf
    # Mini pumpkin at x=6..11, y=40..45
    c.put(8, 39, grn[3])
    c.put(9, 40, fol[2])
    for py in range(41, 45):
        c.put(6, py, aka[3])
        c.put(7, py, ora[5] if py <= 42 else aka[5])
        c.put(8, py, aka[6] if py == 41 else aka[4])
        c.put(9, py, ora[4])
        c.put(10, py, aka[3])
        c.put(11, py, aka[1])
    c.hline(7, 10, 45, aka[0])

    # Right base: Terracotta pot of autumn chrysanthemums + gourd (x=53..61, y=36..45)
    for mx, my, mc in ((56, 36, yel[5]), (58, 35, maple[5]), (59, 36, ora[5]), (60, 37, yel[4]), (57, 37, grn[4]), (59, 38, fol[3])):
        c.put(mx, my, mc)
    c.hline(56, 61, 39, aka[5])
    for py in range(40, 45):
        c.put(56, py, aka[2])
        for x in range(57, 61):
            c.put(x, py, aka[4] if x <= 58 else aka[2])
        c.put(61, py, aka[0])
    c.hline(57, 60, 45, aka[0])
    # Striped gourd beside pot at x=52..55, y=41..45
    c.put(53, 40, grn[4])
    for py in range(41, 45):
        c.put(52, py, yel[5] if py <= 42 else cha[6])
        c.put(53, py, grn[4] if py % 2 else yel[4])
        c.put(54, py, cha[5])
        c.put(55, py, wood[2])

    return c


# =============================================================================
# 5. fm-f18-prop-giant-pumpkin-podium (2x2 = 32x32 px) — 품평회 대왕 호박 전시대
# =============================================================================


def build_giant_pumpkin_podium(pal: Palette) -> PixelCanvas:
    """
    32x32 prize-winning colossal ribbed orange pumpkin nested on a straw-cushioned
    3/4 wooden display pedestal adorned with a royal-blue 1st-prize rosette ribbon (ZERO text).
    """
    c = PixelCanvas(32, 32)
    aka = pal["aka"]
    ora = pal["orange"]
    maple = pal["maple"]
    cha = pal["cha"]
    yel = pal["yellow"]
    straw = pal["straw"]
    fol = pal["foliage"]
    grn = pal["green"]
    moss = pal["moss"]
    blue = pal["blue"]
    navy = pal["navy"]
    red = pal["red"]
    white = pal["white"]
    cream = pal["cream"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cedar = pal["cedar"]

    # 1) Opaque Ground Contact Shadow (x=3..28, y=29..30)
    draw_ground_shadow(c, 3, 28, 29, 30, pal)

    # 2) 3/4 Wooden Exhibition Pedestal (x=2..29, y=18..28)
    # Visible 3/4 top rim & golden straw cushion bed (x=3..28, y=18..21)
    c.hline(4, 27, 18, wood[0])
    for y in (19, 20, 21):
        xl, xr = (3, 28) if y >= 20 else (4, 27)
        c.put(xl, y, wood[1])
        c.put(xr, y, dwood[0])
        for x in range(xl + 1, xr):
            if y == 21:
                c.put(x, y, cedar[5] if x < 18 else cedar[4])
            else:
                # Golden straw nest cushioning the giant pumpkin
                c.put(x, y, yel[5] if (x + y) % 3 == 0 else (straw[5] if x < 16 else straw[3]))
    # Straw wisps poking playfully over the front lip
    for sx in (5, 9, 13, 26):
        c.put(sx, 22, yel[4] if sx < 15 else straw[4])

    # Chamfered Wooden Pedestal Front Skirt & Festive Red/Gold Trim (x=2..29, y=22..28)
    c.hline(2, 29, 22, wood[0])
    for y in range(23, 29):
        xl, xr = (2, 29) if y in (23, 28) else (3, 28)
        c.put(xl, y, wood[0])
        c.put(xr, y, dwood[0])
        for x in range(xl + 1, xr):
            if y == 28:
                c.put(x, y, cedar[4] if x < 16 else wood[3])
            elif y == 23:
                # Gold & crimson festival bunting trim along upper molding
                c.put(x, y, yel[5] if (x % 3 == 0) else red[3])
            elif y == 24 and (x % 4 in (1, 2)):
                c.put(x, y, red[2])
            elif x in (4, 27):
                c.put(x, y, wood[2])
            else:
                c.put(x, y, cream[5] if (x < 16 and hnoise(x, y, 44) < 180) else cream[4])
    c.hline(2, 29, 29, dwood[0])

    # 3) Colossal Ribbed Prize Orange Pumpkin (x=4..27, y=4..21 — 24px wide x 18px tall!)
    # Sculpted 7-lobe 3/4 geometry with sunken top stem basin & distinct vertical rib grooves
    cx = 15.5
    cy = 12.8
    rx = 11.4
    ry = 8.4
    rib_xs = (-8.2, -4.4, 0.0, 4.4, 8.2)

    for y in range(4, 22):
        for x in range(4, 28):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            # Slight top dimple near stem & plump flattened bottom resting in straw
            top_indent = 0.14 * math.exp(-((x - cx) / 3.2) ** 2) if y < 9 else 0.0
            rib_bulge = 0.04 * math.cos((x - cx) * 1.35)
            d = dx * dx + (dy - top_indent) ** 2 - rib_bulge
            if d > 1.0:
                continue

            # Material-matched outline on outer rim (aka[0] / maple[1], NEVER #000000)
            if d > 0.84:
                c.put(x, y, aka[1] if (x < 16 and y < 15) else maple[0])
                continue

            # Distance to nearest vertical rib crease (curving slightly inward toward stem & base)
            curve_factor = 0.72 + 0.28 * (1.0 - abs(dy) * 0.65)
            rel_x = (x - cx) / max(0.45, curve_factor)
            min_rib_dist = min(abs(rel_x - rx_pos) for rx_pos in rib_xs)

            # 3/4 Top crown plane (y <= 8) vs sunlit left lobes vs shaded right/bottom belly
            light = -0.48 * dx - 0.58 * dy
            if min_rib_dist < 0.58 and y >= 6:
                # Deep sculpted pumpkin rib groove!
                col = aka[3] if light > 0.1 else (maple[3] if light > -0.2 else maple[1])
            elif y <= 7 and abs(x - cx) < 4.5:
                # Sunken 3/4 stem basin on top crown
                col = aka[4] if x < cx else maple[3]
            elif light > 0.36:
                col = aka[7] if min_rib_dist > 1.1 else ora[5]
            elif light > 0.12:
                col = aka[6] if (x + y) % 4 != 0 else ora[4]
            elif light > -0.16:
                col = aka[5] if hnoise(x, y, 52) < 175 else ora[3]
            elif light > -0.42:
                col = maple[5] if x < 21 else aka[3]
            else:
                col = maple[3] if y < 19 else maple[2]
            c.put(x, y, col)

    # Specular sun gleam on upper-left prime pumpkin lobes
    for gx, gy in ((9, 8), (10, 7), (10, 8), (13, 7), (13, 8)):
        c.put(gx, gy, yel[5] if (gx, gy) in ((10, 7), (13, 7)) else aka[7])

    # Gnarled Woody Green-Brown Stem & Curly Tendril at Top Crown (x=13..21, y=1..7)
    stem_pixels = [
        (17, 1, wood[1]), (18, 1, fol[1]),
        (16, 2, moss[3]), (17, 2, moss[4]), (18, 2, fol[2]),
        (15, 3, grn[4]),  (16, 3, moss[3]), (17, 3, fol[2]),
        (14, 4, grn[4]),  (15, 4, grn[3]),  (16, 4, fol[2]), (17, 4, fol[1]),
        (14, 5, grn[3]),  (15, 5, fol[3]),  (16, 5, fol[2]), (17, 5, fol[1]),
        (14, 6, fol[2]),  (15, 6, fol[2]),  (16, 6, fol[1]),
    ]
    for sx, sy, scol in stem_pixels:
        c.put(sx, sy, scol)
    # Broad pumpkin leaf & curling vine tendril draping right of stem (x=18..23, y=4..7)
    for lx, ly, lcol in (
        (18, 5, grn[4]), (19, 5, grn[5]), (20, 5, grn[3]),
        (18, 6, fol[3]), (19, 6, grn[4]), (20, 6, fol[2]), (21, 6, grn[4]),
        (22, 5, grn[4]), (23, 6, fol[3]), (22, 7, fol[2]),
    ):
        c.put(lx, ly, lcol)

    # 4) Iconic 1st-Prize Royal-Blue Pleated Rosette Ribbon (x=18..26, y=16..27 — ZERO TEXT/NUMBERS!)
    rcx, rcy = 22, 19
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            d2 = dx * dx + dy * dy
            if d2 <= 10:
                if d2 <= 2:
                    # Pure golden medallion button in rosette center (no "1" or letters!)
                    c.put(rcx + dx, rcy + dy, white[6] if (dx <= 0 and dy <= 0) else yel[5])
                elif d2 <= 5:
                    c.put(rcx + dx, rcy + dy, navy[1])
                else:
                    # Pleated royal-blue ruffle petals
                    pleat = (dx + dy) % 2 == 0
                    c.put(rcx + dx, rcy + dy, blue[5] if (pleat and dy <= 0) else (blue[3] if pleat else blue[1]))
    # Twin notched blue satin ribbon tails fluttering down pedestal front (y=22..27)
    for ty in range(22, 28):
        lx = 20 - ((ty - 22) // 3)
        rx = 24 + ((ty - 22) // 3)
        if ty < 27:
            c.put(lx, ty, blue[4])
            c.put(lx + 1, ty, blue[2])
            c.put(rx - 1, ty, blue[3])
            c.put(rx, ty, navy[1])
        else:
            # Swallowtail V-notch tips
            c.put(lx, ty, blue[3])
            c.put(rx, ty, navy[2])

    return c


# =============================================================================
# 6. fm-f18-str-country-band-stage (4x3 = 64x48 px, structure) — 농촌 축제 통나무 무대
# =============================================================================


def build_country_band_stage(pal: Palette) -> PixelCanvas:
    """
    64x48 raised 3/4 plank country festival stage with peeled-log apron, hay-bale corners,
    acoustic guitar on A-frame stand, open velvet-lined fiddle case + fiddle, vintage stand mic,
    and overhead warm festival string lights (ZERO text).
    """
    c = PixelCanvas(64, 48)
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cedar = pal["cedar"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    straw = pal["straw"]
    yel = pal["yellow"]
    ora = pal["orange"]
    aka = pal["aka"]
    red = pal["red"]
    teal = pal["teal"]
    white = pal["white"]
    cream = pal["cream"]
    steel = pal["steel"]
    kuro = pal["kuro"]

    # 1) Opaque Ground Contact Shadow (x=3..60, y=45..46)
    draw_ground_shadow(c, 3, 60, 45, 46, pal)

    # 2) Raised 3/4 Timber Plank Stage Deck (y=23..36, x=5..58 -> x=2..61 — ~30% visible top plane!)
    c.hline(5, 58, 23, wood[0])
    for y in range(24, 37):
        dy = y - 24
        inset = 5 - (dy * 3 // 12)  # flares smoothly from x=5..58 out to x=2..61
        xl, xr = inset, 63 - inset
        # Peeled-log side border beams
        c.put(xl, y, wood[0])
        c.put(xl + 1, y, cedar[5] if dy < 8 else cedar[4])
        c.put(xr - 1, y, wood[3])
        c.put(xr, y, dwood[0])

        plank_row = dy // 3
        is_seam = (dy % 3) == 2
        for x in range(xl + 2, xr - 1):
            butt_joint = ((x + plank_row * 11) % 17) == 0
            if is_seam:
                c.put(x, y, fwood[1])
            elif butt_joint:
                c.put(x, y, fwood[2])
            else:
                sun = (x + y < 62)
                n = hnoise(x, y, 108)
                if sun and n < 150:
                    c.put(x, y, fwood[5] if dy < 6 else fwood[4])
                elif n < 195:
                    c.put(x, y, fwood[4] if sun else fwood[3])
                else:
                    c.put(x, y, cedar[4] if sun else fwood[2])

    # 3) Horizontal Round-Log Stage Front Apron & Center Steps (x=2..61, y=37..44)
    c.hline(2, 61, 37, dwood[0])
    for y in range(38, 45):
        c.put(2, y, wood[0])
        c.put(61, y, dwood[0])
        log_idx = (y - 38) // 3
        log_sub = (y - 38) % 3
        for x in range(3, 61):
            if y == 44:
                c.put(x, y, dwood[0])
            elif x in (3, 4, 59, 60):
                # Circular cut log end-grain rings at stage corners!
                is_ring = log_sub == 1 and x in (4, 59)
                c.put(x, y, cedar[6] if is_ring else cha[5])
            else:
                if log_sub == 0:
                    c.put(x, y, cedar[4] if x < 34 else wood[4])
                elif log_sub == 1:
                    c.put(x, y, wood[3] if (x + log_idx) % 5 != 0 else wood[2])
                else:
                    c.put(x, y, dwood[1])

    # Festive Cloth Bunting Swags on Left & Right Log Apron (x=8..21 and x=42..55, y=38..41 — ZERO TEXT)
    for bx0 in (8, 42):
        for dx in range(14):
            sag = 2 if 4 <= dx <= 9 else (1 if 2 <= dx <= 11 else 0)
            c.put(bx0 + dx, 38 + sag, yel[5] if dx % 3 == 0 else red[4])
            if sag >= 1:
                c.put(bx0 + dx, 38 + sag - 1, red[3] if dx % 2 == 0 else white[5])

    # Center 2-Step Timber Stairs Leading Up to Stage (x=25..38, y=38..45)
    for step_i, (sy0, sy1, sx0, sx1) in enumerate(((38, 41, 26, 37), (42, 45, 25, 38))):
        c.hline(sx0, sx1, sy0, wood[0])
        c.hline(sx0 + 1, sx1 - 1, sy0 + 1, fwood[5] if step_i == 0 else fwood[4])
        c.hline(sx0 + 1, sx1 - 1, sy0 + 2, wood[3])
        c.hline(sx0, sx1, sy1, dwood[0])
        c.vline(sx0, sy0, sy1, wood[0])
        c.vline(sx1, sy0, sy1, dwood[0])

    # 4) Rear & Side Peeled-Log Rigging Posts + Overhead Warm String Lights (y=2..34)
    # Tall rear timber posts at x=6..8 and x=55..57 (y=3..24)
    for px0 in (6, 55):
        for y in range(3, 25):
            c.put(px0, y, wood[0])
            c.put(px0 + 1, y, cedar[5] if px0 == 6 else wood[4])
            c.put(px0 + 2, y, wood[2] if px0 == 6 else dwood[0])
        c.hline(px0, px0 + 2, 3, cedar[6])

    # Shorter front-corner lantern/rigging posts at x=2..4 and x=59..61 (y=9..35)
    for px0 in (2, 59):
        for y in range(9, 36):
            c.put(px0, y, wood[0])
            c.put(px0 + 1, y, cedar[4] if px0 == 2 else wood[3])
            c.put(px0 + 2, y, wood[2] if px0 == 2 else dwood[0])
        c.hline(px0, px0 + 2, 9, cedar[5])

    # Rear timber header beam + Pure Carved Star/Lyre Crest at Top Center (y=3..7, ZERO TEXT!)
    c.hline(6, 57, 4, wood[0])
    c.hline(7, 56, 5, cedar[5])
    c.hline(7, 56, 6, wood[2])
    # Pure wooden musical-lyre / harvest-star medallion at x=28..35, y=2..8 (no letters!)
    c.fill_rect(28, 2, 35, 8, dwood[1])
    c.hline(29, 34, 2, cha[6])
    c.hline(28, 35, 8, wood[0])
    c.vline(28, 3, 7, cha[6])
    c.vline(35, 3, 7, wood[0])
    # Golden lyre / star emblem inside crest
    for lx, ly, lcol in (
        (30, 4, yel[5]), (33, 4, yel[5]),
        (29, 5, cha[7]), (34, 5, cha[6]),
        (30, 6, cha[7]), (33, 6, cha[6]),
        (31, 7, yel[5]), (32, 7, yel[5]),
        (31, 4, white[6]), (32, 5, white[5]),  # gleaming lyre strings
    ):
        c.put(lx, ly, lcol)

    # Catenary Dark Wires & Glowing Warm String Lights (inspired by mc-bld-kr-cafe.png!)
    # Rear twin garlands + left/right forward diagonal string lights
    def hang_string_lights(x0: int, y0: int, x1: int, y1: int, sag_px: float, bulb_step: int) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(steps + 1):
            t = i / max(1, steps)
            wx = int(round(x0 + (x1 - x0) * t))
            wy = int(round(y0 + (y1 - y0) * t + sag_px * 4.0 * t * (1.0 - t)))
            c.put(wx, wy, kuro[1])
            if i > 1 and i < steps - 1 and (i % bulb_step == 0):
                c.put(wx, wy + 1, white[6] if (i // bulb_step) % 2 == 0 else yel[5])
                c.put(wx, wy + 2, yel[5] if (i // bulb_step) % 2 == 0 else ora[4])

    hang_string_lights(8, 6, 28, 5, 3.2, 4)
    hang_string_lights(35, 5, 55, 6, 3.2, 4)
    hang_string_lights(4, 10, 7, 5, 1.2, 3)
    hang_string_lights(56, 5, 59, 10, 1.2, 3)
    # Cross-stage high festival light strand dipping gently at y=9..12
    hang_string_lights(4, 10, 59, 10, 2.5, 5)

    # 5) Bound Golden Hay-Bale Corners on the 3/4 Stage Deck!
    def draw_hay_bale(bx: int, by: int, bw: int, bh: int) -> None:
        """Crisp 3/4 rectangular golden hay bale tied with twin twine bands."""
        # Top 3/4 straw face (3px deep)
        c.hline(bx + 1, bx + bw - 2, by, cha[2])
        for ty in (by + 1, by + 2):
            c.put(bx, ty, cha[2])
            c.put(bx + bw - 1, ty, cha[1])
            for x in range(bx + 1, bx + bw - 1):
                c.put(x, ty, yel[5] if (x + ty) % 2 == 0 else straw[5])
        # Front straw face
        for fy in range(by + 3, by + bh):
            c.put(bx, fy, cha[2])
            c.put(bx + bw - 1, fy, wood[1])
            for x in range(bx + 1, bx + bw - 1):
                if x in (bx + 3, bx + bw - 4):
                    c.put(x, fy, aka[4])  # sisal twine tie!
                else:
                    c.put(x, fy, cha[7] if (hnoise(x, fy, 121) < 120) else (straw[4] if fy < by + bh - 1 else cha[5]))
        c.hline(bx, bx + bw - 1, by + bh, wood[0])
        # Cast shadow on stage planks to the right
        c.vline(bx + bw, by + 3, by + bh, fwood[1])

    # Back-left stacked hay bales (x=8..18, y=18..28) & front-right hay bale (x=48..57, y=27..34)
    draw_hay_bale(8, 21, 10, 7)
    draw_hay_bale(9, 16, 8, 6)  # second bale stacked slightly offset on back-left!
    draw_hay_bale(48, 27, 10, 7)

    # 6) Acoustic Guitar on Wrought-Iron A-Frame Stand (x=20..28, y=12..32)
    # Stage shadow & iron A-frame legs
    c.hline(20, 28, 32, fwood[1])
    c.line(21, 32, 23, 27, steel[1])
    c.line(27, 32, 25, 27, steel[0])
    # Rosewood neck & headstock rising at slight angle (x=24..25, y=12..21)
    c.fill_rect(24, 12, 25, 14, wood[2])
    c.put(23, 12, steel[6])  # chrome tuning pegs
    c.put(26, 12, steel[5])
    c.put(23, 14, steel[6])
    c.put(26, 14, steel[5])
    for ny in range(15, 22):
        c.put(24, ny, dwood[2] if ny % 2 else steel[4])  # fretted fingerboard
        c.put(25, ny, dwood[0])
    # Classic figure-8 honey-spruce guitar body (upper bout y=21..24, waist y=25, lower bout y=26..30)
    bout_widths = {
        21: (22, 26),
        22: (21, 27),
        23: (21, 27),
        24: (22, 26),
        25: (22, 26),
        26: (20, 28),
        27: (20, 28),
        28: (20, 28),
        29: (21, 27),
        30: (22, 26),
    }
    for gy, (gx0, gx1) in bout_widths.items():
        c.put(gx0, gy, wood[1])
        c.put(gx1, gy, dwood[0])
        for gx in range(gx0 + 1, gx1):
            c.put(gx, gy, yel[5] if (gx <= 23 and gy <= 27) else (cha[7] if gx <= 25 else cha[5]))
    # Dark soundhole (x=23..25, y=24..25), rosewood bridge (y=28) & gleaming strings
    c.fill_rect(23, 24, 25, 25, dwood[0])
    c.hline(23, 25, 28, dwood[1])
    c.put(24, 28, white[6])  # bone saddle
    c.vline(24, 22, 27, cream[5])

    # 7) Vintage Chrome Stand Microphone at Center Stage (x=31..34, y=15..33)
    c.hline(31, 34, 33, steel[1])  # round cast-iron base
    c.hline(32, 33, 32, steel[3])
    c.vline(32, 17, 32, steel[5])  # chrome pole
    c.vline(33, 18, 32, fwood[2])  # subtle pole drop shadow
    # Classic silver ribbon mic head (y=15..17)
    c.fill_rect(31, 15, 33, 16, steel[6])
    c.put(33, 16, steel[3])
    c.hline(31, 33, 17, red[3])  # festival red mic collar

    # 8) Open Velvet-Lined Fiddle Case & Country Fiddle + Bow (x=36..46, y=23..33)
    # Open dark-leather case lid tilted behind (x=36..45, y=23..27)
    c.hline(37, 44, 23, dwood[0])
    for y in range(24, 28):
        c.put(36, y, dwood[0])
        c.put(45, y, dwood[0])
        for x in range(37, 45):
            c.put(x, y, red[2] if y >= 25 else dwood[2])  # plush crimson velvet lid lining!
    # Lower open case tray on deck (x=36..46, y=28..33)
    for y in range(28, 33):
        c.put(36, y, dwood[0])
        c.put(46, y, dwood[0])
        for x in range(37, 46):
            c.put(x, y, red[3] if y <= 30 else dwood[1])
    c.hline(36, 46, 33, dwood[0])
    c.put(40, 32, yel[5])  # brass case latch
    c.put(43, 32, yel[5])
    # Gleaming amber country fiddle nestled inside case (x=38..44, y=28..30) + horsehair bow (y=26)
    c.hline(38, 44, 26, cream[5])  # horsehair fiddle bow clipped in lid!
    c.put(38, 26, cha[5])
    c.fill_rect(38, 28, 41, 30, aka[5])  # fiddle body
    c.put(39, 28, aka[7])  # varnish highlight
    c.put(40, 29, dwood[0])  # f-hole & bridge
    c.hline(42, 44, 29, dwood[1])  # fiddle neck & scroll
    c.put(44, 29, aka[6])

    return c


# =============================================================================
# Batch Registry, Staging Verification & Metadata Writer
# =============================================================================


SpriteSpec = Tuple[
    str,
    Tuple[int, int],
    Callable[[Palette], PixelCanvas],
    Dict[str, object],
]

SPRITE_SPECS: List[SpriteSpec] = [
    (
        "fm-f18-prop-flower-stall",
        (48, 48),
        build_flower_stall,
        {
            "id": "fm-f18-prop-flower-stall",
            "name": "생화 화분 장터 노점",
            "type": "prop",
            "w": 3,
            "h": 3,
            "tags": [
                "farm-valley",
                "prop",
                "market",
                "stall",
                "flower-stall",
                "sunflower",
                "tulip",
                "rose",
                "terracotta",
            ],
            "description": "초록·크림색 줄무늬 3/4 천막과 물결 밸런스 아래 해바라기·튤립·장미 양동이와 테라코타 화분, 구리 물뿌리개, 무문자 해바라기 엠블럼 현판을 갖춘 생화 화분 장터 노점.",
        },
    ),
    (
        "fm-f18-prop-cheese-honey-stall",
        (48, 48),
        build_cheese_honey_stall,
        {
            "id": "fm-f18-prop-cheese-honey-stall",
            "name": "수제 치즈·꿀 장터 매대",
            "type": "prop",
            "w": 3,
            "h": 3,
            "tags": [
                "farm-valley",
                "prop",
                "market",
                "stall",
                "cheese",
                "honey",
                "honeycomb",
                "beehive",
                "artisan",
            ],
            "description": "황금·크림 줄무늬 천막 아래 둥근 숙성 치즈 휠과 호박빛 유리 꿀병, 밀랍 벌집 틀, 황동 저울, 전면 크림색 벌통·오크 숙성통 및 벌집·꿀벌 엠블럼 현판을 갖춘 수제 치즈·꿀 장터 매대.",
        },
    ),
    (
        "fm-f18-prop-bakery-pie-stall",
        (48, 48),
        build_bakery_pie_stall,
        {
            "id": "fm-f18-prop-bakery-pie-stall",
            "name": "화덕 파이·빵 장터 매대",
            "type": "prop",
            "w": 3,
            "h": 3,
            "tags": [
                "farm-valley",
                "prop",
                "market",
                "stall",
                "bakery",
                "pie",
                "bread",
                "gingham",
                "wicker-basket",
            ],
            "description": "빨강·크림 깅엄 체크 3/4 천막과 벽돌 화덕 하단부, 격자무늬 베리 파이·사워도우 빵·유리 돔 타르트와 바게트가 가득 담긴 고리버들 바구니를 갖춘 무문자 화덕 파이·빵 장터 매대.",
        },
    ),
    (
        "fm-f18-str-harvest-festival-arch",
        (64, 48),
        build_harvest_festival_arch,
        {
            "id": "fm-f18-str-harvest-festival-arch",
            "name": "수확제 환영 화환 아치문",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": [
                "farm-valley",
                "structure",
                "festival",
                "arch",
                "harvest",
                "wheat-garland",
                "lantern",
                "bunting",
            ],
            "description": "중앙 2타일 보행 통로가 완전히 열린 강돌 기단 목조 아치문 위로 가을 밀이삭·단풍 화환과 삼각 깃발 번팅, 따스한 등불, 무문자 태양·밀이삭 원형 문장을 장식한 수확제 환영 화환 아치문.",
        },
    ),
    (
        "fm-f18-prop-giant-pumpkin-podium",
        (32, 32),
        build_giant_pumpkin_podium,
        {
            "id": "fm-f18-prop-giant-pumpkin-podium",
            "name": "품평회 대왕 호박 전시대",
            "type": "prop",
            "w": 2,
            "h": 2,
            "tags": [
                "farm-valley",
                "prop",
                "festival",
                "pumpkin",
                "giant-pumpkin",
                "podium",
                "blue-ribbon",
                "harvest-fair",
            ],
            "description": "짚단 쿠션을 깐 3/4 목재 품평회 전시대 위에 굵은 골이 진 초대형 주황 대왕 호박을 올리고 무문자 파란 로제트 일등 리본을 단 품평회 대왕 호박 전시대.",
        },
    ),
    (
        "fm-f18-str-country-band-stage",
        (64, 48),
        build_country_band_stage,
        {
            "id": "fm-f18-str-country-band-stage",
            "name": "농촌 축제 통나무 무대",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": [
                "farm-valley",
                "structure",
                "festival",
                "stage",
                "band-stage",
                "guitar",
                "fiddle",
                "string-lights",
            ],
            "description": "통나무 스커트와 전면 계단을 갖춘 3/4 널빤지 야외 무대 위로 모서리 건초 더미, 스탠드 어쿠스틱 기타, 벨벳 안감 피들 케이스와 스탠드 마이크, 따스한 스트링 조명을 설치한 농촌 축제 통나무 무대.",
        },
    ),
]


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate V10 farm-valley 3/4 market stalls & harvest festival structures (6 Gold Standard sprites)."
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

    with tempfile.TemporaryDirectory(prefix="ogv2_v10_farm_market_stalls_") as tmp_dir:
        stage_dir = Path(tmp_dir)
        staged: List[Tuple[str, Path]] = []

        for sprite_id, expected_dim, builder_fn, meta_dict in SPRITE_SPECS:
            canvas = builder_fn(pal)
            if (canvas.w, canvas.h) != expected_dim:
                raise RuntimeError(
                    f"{sprite_id}: expected {expected_dim}, got {(canvas.w, canvas.h)}"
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

        for sprite_id, stage_png in staged:
            dest_png = args.out_dir / f"{sprite_id}.png"
            shutil.copy2(stage_png, dest_png)
            final_rep = verify_sprite(dest_png, allowed_rgb, forbid_pure_black=True)
            if not final_rep.ok:
                raise RuntimeError(f"{sprite_id} post-copy verify failed: {final_rep.errors}")
            fill_pct = 100.0 * final_rep.opaque_pixels / (final_rep.width * final_rep.height)
            print(
                f"[OK] {sprite_id}.png ({final_rep.width}x{final_rep.height}) "
                f"opaque={final_rep.opaque_pixels} ({fill_pct:.1f}%) "
                f"colors={final_rep.unique_colors} "
                f"pv={final_rep.palette_violations} av={final_rep.alpha_violations} "
                f"pb={final_rep.pure_black_pixels} sha256={final_rep.pixel_sha256[:16]}"
            )

    args.meta_out.write_text(
        json.dumps(meta_entries, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[OK] Wrote metadata ({len(meta_entries)} entries) -> {args.meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
