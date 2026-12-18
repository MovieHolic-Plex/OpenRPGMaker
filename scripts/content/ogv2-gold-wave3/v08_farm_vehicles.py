#!/usr/bin/env python3
"""
Worker V08 — farm-valley 3/4 Farm Vehicles, Handcarts & Creek Rowboat (6 Gold Standard Sprites)
Locked palette: harness/object-gen-v2/palettes/farm-valley.json (pv=0, av=0, #000000=0)

Reference anchors matched:
  - harness/object-gen-v2/references/mc-prop-kr-porter-blue-r.png (5x2 3/4 vehicle proportions)
  - tiledata/farm-valley/ogv2-w12/pieces/fm-veh-farm-tractor.png (4x2 farm-valley cab glass, lug tires, ground shadow)

Sprites authored (16px grid):
  1. fm-f18-veh-hay-wagon          (5x2 = 80x32 px) — 건초 수레 마차
  2. fm-f18-veh-combine-harvester  (5x3 = 80x48 px) — 붉은 콤바인 수확기
  3. fm-f18-veh-milk-delivery-van  (4x2 = 64x32 px) — 목장 우유 배달 밴 (car-side 4x2, ZERO text)
  4. fm-f18-prop-wood-wheelbarrow  (2x2 = 32x32 px) — 농장 외바퀴 손수레
  5. fm-f18-prop-orchard-ladder-cart (3x2 = 48x32 px) — 과수원 사다리 수확 손수레
  6. fm-f18-veh-creek-rowboat      (4x2 = 64x32 px) — 시냇가 나무 나룻배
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
DEFAULT_META_PATH = REPO_ROOT / "tiledata/farm-valley/ogv2-f180/meta_v08.json"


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
    """Deterministic spatial hash in 0..255 for wood grain, hay straw & compost clods."""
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
        """Crisp integer Bresenham line."""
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


def draw_ground_shadow(
    c: PixelCanvas, x0: int, x1: int, y_top: int, y_bot: int, pal: Palette
) -> None:
    """Opaque tapered ground contact shadow matching fm-veh-farm-tractor & porter truck."""
    kuro = pal["kuro"]
    asph = pal["asphalt"]
    rows = y_bot - y_top + 1
    for dy in range(rows):
        y = y_top + dy
        inset = 2 if (dy == 0 or dy == rows - 1) else (1 if dy == rows - 2 else 0)
        col = kuro[0] if dy in (1, 2) else asph[0]
        c.hline(x0 + inset, x1 - inset, y, col)


def draw_spoked_wheel(
    c: PixelCanvas,
    cx: int,
    cy: int,
    r: int,
    pal: Palette,
    wood_rim: bool = True,
) -> None:
    """Crisp iron-tired spoked wooden farm wheel with top-left lighting."""
    steel = pal["steel"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]

    # Clear circular wheel well interior slightly dark behind spokes (chassis/ground shadow)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d2 = dx * dx + dy * dy
            if d2 <= r * r + 2:
                # Outer iron tire ring
                if d2 >= (r - 1) * (r - 1) - 1:
                    if dy < -1 and dx < 1:
                        c.put(cx + dx, cy + dy, steel[3])
                    elif dy > 1:
                        c.put(cx + dx, cy + dy, steel[0])
                    else:
                        c.put(cx + dx, cy + dy, steel[1])
                elif wood_rim and d2 >= (r - 2) * (r - 2):
                    # Wooden felloe inside iron tire
                    c.put(cx + dx, cy + dy, cha[5] if (dx + dy < 0) else wood[2])

    # 8 radial wooden spokes (horizontal, vertical, diagonal)
    spoke_light = cedar[5]
    spoke_mid = cha[4]
    spoke_dark = wood[2]
    for step in range(1, max(2, r - 1)):
        c.put(cx, cy - step, spoke_light)
        c.put(cx, cy + step, spoke_dark)
        c.put(cx - step, cy, spoke_light)
        c.put(cx + step, cy, spoke_mid)
    diag_max = max(1, int((r - 1.4) * 0.72))
    for step in range(1, diag_max + 1):
        c.put(cx - step, cy - step, spoke_light)
        c.put(cx + step, cy - step, spoke_mid)
        c.put(cx - step, cy + step, spoke_mid)
        c.put(cx + step, cy + step, spoke_dark)

    # Forged-iron & brass axle hub
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if abs(dx) + abs(dy) <= 1:
                c.put(cx + dx, cy + dy, steel[2])
    c.put(cx, cy, steel[6])
    c.put(cx - 1, cy, steel[4])


# =============================================================================
# 1. fm-f18-veh-hay-wagon (5x2 = 80x32 px) — 건초 수레 마차
# =============================================================================


def build_hay_wagon(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(80, 32)
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    yel = pal["yellow"]
    straw = pal["straw"]
    ora = pal["orange"]
    steel = pal["steel"]
    kuro = pal["kuro"]

    # 1) Opaque ground contact shadow (aligned to y=27..30 like fm-veh-harvest-pickup)
    draw_ground_shadow(c, 5, 69, 27, 30, pal)
    # Shadow under drawbar tip at right
    c.hline(70, 77, 29, pal["asphalt"][0])

    # 2) Far-side rear & front wheel bottom arcs peeking behind axle (4-wheel 3/4 depth)
    for fx, fr in ((23, 5), (58, 4)):
        for dy in range(1, fr + 1):
            for dx in range(-fr, fr + 1):
                d2 = dx * dx + dy * dy
                if (fr - 1) * (fr - 1) <= d2 <= fr * fr + 1:
                    c.put(fx + dx, 22 + dy, dwood[0] if dy == fr else dwood[2])
        c.vline(fx, 23, 22 + fr - 1, dwood[3])

    # 3) Heaped Golden Hay Bales in 3/4 Perspective (generous 35% sunlit bale top planes!)
    def draw_hay_bale(bx0: int, by0: int, bw: int, bh: int, top_h: int, seed: int) -> None:
        bx1 = bx0 + bw - 1
        by1 = by0 + bh - 1
        y_split = by0 + top_h
        # Soft hay contour in warm yellow[0] / straw[0]
        c.hline(bx0 + 1, bx1 - 1, by0, yel[1])
        c.hline(bx0 + 1, bx1 - 1, by1, yel[0])
        c.vline(bx0, by0 + 1, by1 - 1, yel[1])
        c.vline(bx1, by0 + 1, by1 - 1, yel[0])

        # 3/4 Sunlit Top Plane of Bale
        for y in range(by0 + 1, y_split):
            for x in range(bx0 + 1, bx1):
                hn = hnoise(x, y, seed)
                if y == by0 + 1:
                    col = yel[5]
                elif hn < 85:
                    col = straw[5]
                elif hn < 185:
                    col = yel[4]
                else:
                    col = yel[5]
                c.put(x, y, col)

        # Crisp front-lip highlight & front vertical straw face
        c.hline(bx0 + 1, bx1 - 1, y_split, yel[5])
        for y in range(y_split + 1, by1):
            for x in range(bx0 + 1, bx1):
                hn = hnoise(x, y, seed + 17)
                if y >= by1 - 1:
                    col = yel[1] if hn < 130 else straw[1]
                elif hn < 70:
                    col = straw[2]
                elif hn < 170:
                    col = yel[3]
                else:
                    col = yel[2]
                c.put(x, y, col)

        # Twin orange/sisal baling twine bands wrapping top AND front face
        for tx in (bx0 + max(2, bw // 4), bx1 - max(2, bw // 4)):
            for y in range(by0 + 1, y_split):
                c.put(tx, y, ora[4])
            for y in range(y_split, by1):
                c.put(tx, y, ora[2] if y > y_split + 1 else ora[3])

    # Back/upper row of hay bales (peeking higher in 3/4 view, y=2..13)
    draw_hay_bale(8, 4, 14, 9, 4, 101)
    draw_hay_bale(21, 2, 15, 10, 4, 102)
    draw_hay_bale(35, 3, 14, 9, 4, 103)

    # Front/lower tier of hay bales resting in wagon bed (y=7..17)
    draw_hay_bale(5, 8, 14, 9, 3, 104)
    draw_hay_bale(18, 7, 15, 10, 4, 105)
    draw_hay_bale(32, 8, 14, 9, 3, 106)
    draw_hay_bale(45, 9, 9, 8, 3, 107)

    # Golden loose straw wisps spilling over racks for organic charm
    for wx, wy in ((4, 11), (11, 16), (17, 15), (27, 16), (39, 15), (48, 15), (20, 2), (36, 2)):
        c.put(wx, wy, yel[5])
        c.put(wx + 1, wy + 1, yel[3])

    # 4) Timber Wagon Bed, Far-Side Rave Rail & Slatted Side Racks (x=4..54, y=12..22)
    # Far-side top rail peeking behind front bales/buckboard at x=47..56
    c.hline(48, 56, 11, dwood[2])
    c.hline(48, 56, 12, cedar[4])

    # Tailgate ladder rack rising at rear left (x=3..5, y=7..21)
    c.vline(3, 7, 21, dwood[0])
    c.vline(4, 7, 21, cha[5])
    c.vline(5, 8, 21, wood[2])
    c.put(4, 7, cedar[6])

    # Near-side horizontal oak side-boards with slatted harvest gap (y=13..21)
    # Top rave rail (y=13..14)
    c.hline(4, 54, 13, dwood[1])
    for x in range(4, 55):
        c.put(x, 14, cedar[5] if hnoise(x, 14, 210) < 175 else cha[6])
    # Slatted gap showing golden hay behind at y=15
    for x in range(5, 54):
        c.put(x, 15, yel[2] if (x % 3 != 0) else straw[1])
    # Middle & lower heavy side planks (y=16..21)
    c.hline(4, 54, 16, dwood[1])
    for x in range(4, 55):
        hn = hnoise(x, 17, 220)
        c.put(x, 17, cha[5] if hn < 150 else cedar[4])
        c.put(x, 18, cha[3] if hn < 150 else wood[3])
    c.hline(4, 54, 19, dwood[1])
    for x in range(4, 55):
        c.put(x, 20, wood[3] if hnoise(x, 20, 230) < 160 else cha[2])
    c.hline(4, 55, 21, dwood[0])

    # Vertical oak rack stakes + iron bolt heads every 11px
    for sx in (6, 17, 28, 39, 50):
        for y in range(12, 22):
            c.put(sx, y, cedar[5] if y == 12 else cha[4])
            c.put(sx + 1, y, dwood[1])
        c.put(sx, 14, steel[5])
        c.put(sx, 18, steel[4])
        c.put(sx, 20, steel[3])

    # 5) Elevated Front Buckboard Driver's Seat & Footboard (x=53..66, y=8..21)
    # Backrest & 3/4 seat cushion top plane
    c.fill_rect(54, 8, 56, 14, wood[2])
    c.vline(54, 8, 14, dwood[0])
    c.vline(55, 8, 13, cha[5])
    # 3/4 top surface of bench seat (x=55..62, y=11..13)
    c.hline(55, 61, 11, dwood[1])
    c.hline(55, 62, 12, cedar[6])
    c.hline(56, 62, 13, cha[5])
    c.hline(56, 62, 14, wood[2])
    # Curved forged-iron elliptical seat spring under bench
    c.line(56, 15, 60, 17, steel[3])
    c.line(61, 15, 57, 17, steel[4])
    # Sloped front buckboard dash & angled footboard (x=55..66, y=15..21)
    c.fill_rect(54, 17, 64, 20, wood[3])
    c.hline(55, 64, 17, cedar[5])
    c.line(63, 14, 66, 19, cha[5])
    c.line(64, 14, 67, 19, dwood[1])
    c.hline(55, 66, 20, dwood[1])
    c.hline(54, 66, 21, dwood[0])

    # Long forged-iron handbrake lever & ratchet quadrant beside seat
    c.line(59, 7, 57, 18, steel[4])
    c.put(59, 6, ora[4])  # wooden grip knob
    c.put(59, 7, steel[6])

    # 6) Heavy Undercarriage Reach Beam, Hound Brackets & Drawbar Tongue (No Horse!)
    c.hline(9, 64, 22, dwood[1])
    c.hline(10, 63, 23, dwood[0])
    # Iron undercarriage truss rod
    c.hline(25, 49, 24, steel[1])
    c.put(37, 23, steel[3])

    # Front Fifth-Wheel Bolster & Long Timber Drawbar Tongue + Singletree (x=64..78, y=20..25)
    c.fill_rect(63, 21, 67, 23, steel[1])
    c.put(65, 22, steel[4])
    # Angled 3/4 drawbar pole tapering slightly forward-down (x=66..78, y=22..24)
    c.hline(66, 73, 21, dwood[1])
    c.hline(66, 77, 22, cha[5])
    c.hline(67, 78, 23, wood[2])
    c.hline(72, 78, 24, dwood[0])
    # Transverse wooden doubletree / whiffletree bar in 3/4 perspective (x=68..71, y=19..25)
    c.line(68, 19, 71, 25, cedar[5])
    c.line(69, 19, 72, 25, dwood[1])
    c.put(68, 19, steel[5])
    c.put(71, 25, steel[4])
    # Iron hitch clevis ring & drop pin at tip of drawbar (x=77..79, y=22..25)
    c.put(78, 22, steel[6])
    c.put(79, 23, steel[4])
    c.put(78, 24, steel[2])
    c.put(77, 25, steel[1])

    # 7) Near-Side Spoked Farm Wheels (Large Rear r=6 at cx=18,cy=23; Front r=5 at cx=55,cy=24)
    draw_spoked_wheel(c, 18, 23, 6, pal, wood_rim=True)
    draw_spoked_wheel(c, 55, 24, 5, pal, wood_rim=True)

    # Rear iron lantern hanging from tailgate corner (x=2..4, y=17..21)
    c.put(3, 17, steel[3])
    c.put(2, 18, ora[4])
    c.put(3, 18, yel[5])
    c.put(2, 19, ora[2])
    c.put(3, 19, steel[1])

    return c


# =============================================================================
# 2. fm-f18-veh-combine-harvester (5x3 = 80x48 px) — 붉은 콤바인 수확기
# =============================================================================


def draw_tractor_lug_tire(
    c: PixelCanvas, cx: int, cy: int, r_outer: int, r_rim: int, pal: Palette
) -> None:
    """Deep-lugged agricultural rubber tire + cream/yellow dish rim matching fm-veh-farm-tractor."""
    kuro = pal["kuro"]
    steel = pal["steel"]
    cream = pal["cream"]
    yel = pal["yellow"]

    for dy in range(-r_outer, r_outer + 1):
        for dx in range(-r_outer, r_outer + 1):
            d2 = dx * dx + dy * dy
            if d2 <= r_outer * r_outer + 2:
                # Outer agricultural tread lugs
                ang_idx = int((math.atan2(dy, dx) + math.pi) * 5.1)
                is_notch = d2 >= (r_outer - 1) * (r_outer - 1) + 2 and (ang_idx % 2 == 0)
                if is_notch:
                    continue
                if d2 <= r_rim * r_rim:
                    # Cream/yellow dish rim
                    if d2 >= (r_rim - 1) * (r_rim - 1):
                        c.put(cx + dx, cy + dy, yel[2] if dy > 0 else cream[5])
                    elif dx + dy < -1:
                        c.put(cx + dx, cy + dy, cream[6])
                    elif dx + dy > 2:
                        c.put(cx + dx, cy + dy, yel[3])
                    else:
                        c.put(cx + dx, cy + dy, yel[4])
                else:
                    # Chunky rubber carcass with top-left chevron lug highlights
                    if d2 >= (r_outer - 1) * (r_outer - 1) - 1:
                        c.put(cx + dx, cy + dy, kuro[2] if (dx + dy < 0 and ang_idx % 2 == 1) else kuro[0])
                    elif dx + dy < -2:
                        c.put(cx + dx, cy + dy, kuro[3] if ((dx - dy) % 3 == 0) else kuro[2])
                    elif dy > 2:
                        c.put(cx + dx, cy + dy, kuro[0])
                    else:
                        c.put(cx + dx, cy + dy, kuro[1])

    # Planetary hub boss & lug nuts
    c.fill_rect(cx - 1, cy - 1, cx + 1, cy + 1, steel[2])
    c.put(cx, cy, steel[5])
    c.put(cx - 1, cy - 1, steel[4])
    c.put(cx + 1, cy + 1, steel[0])


def build_combine_harvester(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(80, 48)
    red = pal["red"]
    brick = pal["brick"]
    cream = pal["cream"]
    white = pal["white"]
    yel = pal["yellow"]
    straw = pal["straw"]
    ora = pal["orange"]
    glass = pal["glass"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    ink = pal["ink"]

    # 1) Ground Contact Shadow (y=42..46, spanning header & main harvester body)
    draw_ground_shadow(c, 5, 75, 42, 46, pal)

    # 2) Feederhouse Inclined Throat Connecting Header to Combine Chassis (x=21..33, y=28..38)
    for y in range(28, 39):
        x_l = 20 + (y - 28) // 3
        c.hline(x_l, 33, y, red[1] if y > 34 else red[2])
    c.line(20, 28, 31, 25, red[4])
    c.line(20, 29, 31, 26, red[0])
    # Hydraulic lift cylinder under feederhouse
    c.line(23, 38, 30, 35, steel[5])
    c.line(23, 39, 30, 36, steel[1])

    # 3) Main Rear Red & Cream Harvester Body + Open 3/4 Grain Hopper & Rear Hood (x=42..77, y=9..37)
    # 3/4 Open Grain Tank / Hopper Top Plane (x=43..64, y=9..18) — rich 3/4 top visibility!
    c.fill_rect(43, 9, 64, 18, red[2])
    c.hline(44, 63, 9, red[0])
    c.vline(43, 10, 18, red[0])
    c.vline(64, 10, 18, red[0])
    # Sunlit red hopper rim bevel
    c.hline(44, 63, 10, red[4])
    # Heaped golden wheat grain filling the 3/4 open hopper interior (x=45..62, y=11..16)
    for y in range(11, 17):
        for x in range(45, 63):
            hn = hnoise(x, y, 310)
            dist_c = abs(x - 53) + abs(y - 13) * 2
            if dist_c <= 5:
                col = yel[5] if hn < 170 else straw[5]
            elif y <= 13:
                col = yel[4] if hn < 165 else yel[5]
            elif y == 16:
                col = yel[2]
            else:
                col = yel[3] if hn < 160 else straw[3]
            c.put(x, y, col)
    # Front hopper lip bevel
    c.hline(44, 63, 17, cream[6])
    c.hline(44, 63, 18, red[1])

    # Rear Engine Deck 3/4 Top Plane (x=64..76, y=14..20)
    c.hline(64, 75, 14, red[0])
    for y in range(15, 20):
        for x in range(64, 76):
            if y == 15:
                c.put(x, y, red[5])
            elif 67 <= x <= 73 and y in (16, 17, 18):
                # Dark top air-intake screen on rear engine hood
                c.put(x, y, kuro[1] if (x + y) % 2 == 0 else kuro[2])
            else:
                c.put(x, y, red[4] if y < 18 else red[3])
    c.vline(76, 15, 34, red[0])

    # Vertical Muffler & Curved Exhaust Pipe Rising from Engine Deck (x=66..69, y=5..15)
    c.put(68, 5, steel[4])
    c.put(69, 5, steel[2])
    c.vline(67, 6, 14, steel[0])
    c.vline(68, 6, 14, steel[5])
    c.vline(69, 7, 14, steel[1])
    # Perforated heat shield on muffler (y=9..13)
    for y in range(9, 14):
        c.put(66, y, steel[2])
        c.put(67, y, steel[5] if y % 2 == 0 else steel[1])

    # Side Body Panels in Rich Red & Vintage Cream Stripe (x=42..76, y=19..36)
    for y in range(19, 36):
        for x in range(42, 76):
            hn = hnoise(x, y, 320)
            if y == 19:
                col = red[4]
            elif y in (20, 21, 22, 23):
                col = red[3] if hn < 180 else red[4]
            elif y == 24:
                col = red[1]
            elif y == 25:
                col = white[6]
            elif y == 26:
                col = cream[5]
            elif y == 27:
                col = yel[4]  # warm harvest gold pinstripe under cream band
            elif y in (28, 29, 30, 31):
                col = red[2] if hn < 175 else brick[3]
            elif y in (32, 33):
                col = red[1]
            else:
                col = red[0]
            c.put(x, y, col)

    # Dark engine radiator louvers & panel seams on rear side body
    for vx in range(62, 73, 2):
        c.vline(vx, 20, 23, red[0])
    c.vline(54, 19, 32, red[1])
    c.vline(61, 19, 33, red[0])
    # Lower dark steel chassis frame rail between tires (x=41..62, y=35..38)
    c.fill_rect(41, 35, 62, 37, kuro[1])
    c.hline(41, 62, 38, kuro[0])
    # Rear straw-chopper hood & tail lamp at x=74..78, y=28..36
    c.fill_rect(75, 29, 78, 34, red[2])
    c.hline(75, 78, 29, red[4])
    c.hline(75, 78, 35, red[0])
    c.put(76, 26, ora[4])
    c.put(76, 27, red[4])

    # 4) Overhead Grain Unloading Auger Chute & Turret (x=46..78, y=3..13)
    # Swivel turret elbow rising out of hopper at x=46..50, y=7..13
    c.fill_rect(46, 8, 50, 13, cream[4])
    c.vline(46, 8, 13, cream[1])
    c.vline(47, 8, 12, white[6])
    c.hline(46, 50, 7, cream[1])
    c.hline(47, 49, 8, white[6])
    # Long angled cylindrical cream auger boom extending right-upward (x=49..76, y=3..9)
    for x in range(49, 76):
        yc = 8 - (x - 49) // 6  # gentle upward 3/4 boom angle from y=8 to y=4
        is_collar = (x - 49) in (7, 15, 22)
        c.put(x, yc - 2, red[1] if is_collar else cream[1])
        c.put(x, yc - 1, red[4] if is_collar else white[6])
        c.put(x, yc, red[2] if is_collar else cream[4])
        c.put(x, yc + 1, red[0] if is_collar else cream[1])
    # Curved black/red rubber discharge spout boot at tip (x=74..78, y=4..11)
    c.fill_rect(75, 4, 77, 7, red[3])
    c.put(76, 4, red[5])
    c.fill_rect(75, 8, 78, 10, kuro[1])
    c.hline(75, 78, 11, kuro[0])
    c.put(76, 9, kuro[3])

    # 5) Panoramic 3/4 Glass Operator Cab & Ribbed Cream Roof (x=25..44, y=6..29)
    # Amber rotating roof beacon (x=34..36, y=6..8)
    c.put(35, 6, yel[5])
    c.put(34, 7, ora[4])
    c.put(35, 7, white[6])
    c.put(36, 7, ora[3])
    c.hline(34, 36, 8, red[0])

    # Wide 3/4 Cream Cab Roof Top Plane (x=25..44, y=9..14)
    c.hline(27, 43, 9, cream[1])
    c.hline(26, 44, 10, white[6])
    for y in range(11, 14):
        for x in range(25, 45):
            if x in (25, 44):
                c.put(x, y, cream[1])
            elif y == 12 and x % 3 == 0:
                c.put(x, y, cream[3])  # subtle pressed steel roof ribs
            else:
                c.put(x, y, cream[5] if y == 13 else white[5])
    # Roof brow with forward stadium halogen worklights (y=14)
    c.hline(25, 44, 14, cream[1])
    for lx in (26, 29, 32):
        c.put(lx, 14, white[6])
        c.put(lx + 1, 14, yel[5])

    # Sloped Tinted Glass Cab (x=26..43, y=15..27) with diagonal sky reflections
    for y in range(15, 28):
        x_front = 26 if y <= 21 else 27
        c.put(x_front, y, ink[0])
        c.put(43, y, ink[0])
        for x in range(x_front + 1, 43):
            if x == 33:
                # Corner cab pillar separating sloped front windshield from side glass
                c.put(x, y, ink[0])
                continue
            # Operator seat & steering column silhouette in lower cab
            if 36 <= x <= 40 and y >= 22:
                c.put(x, y, ora[2] if y <= 24 else kuro[1])
                continue
            if x in (30, 31) and y in (22, 23):
                c.put(x, y, kuro[2])
                continue
            # Crisp diagonal glass reflection bands matching fm-veh-farm-tractor
            diag = x + y
            if diag in (46, 47, 55):
                col = glass[6] if diag == 46 else glass[5]
            elif y <= 17:
                col = glass[3]
            elif y <= 22:
                col = glass[2]
            else:
                col = glass[1]
            c.put(x, y, col)
    c.hline(27, 43, 27, ink[0])
    # Side wing mirror on left cab pillar (x=24..25, y=17..20)
    c.vline(24, 17, 20, kuro[1])
    c.put(25, 17, kuro[2])
    c.put(25, 20, kuro[2])

    # Red Arched Front Fender Over Drive Wheel (x=27..44, y=27..31)
    c.hline(28, 43, 28, white[6])
    c.hline(27, 44, 29, red[4])
    c.hline(27, 44, 30, red[2])

    # 6) Big Front Drive Lug Tire (cx=35, cy=36, r=8) & Rear Steer Tire (cx=66, cy=38, r=6)
    draw_tractor_lug_tire(c, 35, 36, 8, 4, pal)
    # Dark rear wheel well arch before drawing rear steer tire
    for dy in range(-7, 2):
        for dx in range(-7, 8):
            if dx * dx + dy * dy <= 49 and 38 + dy <= 36:
                c.put(66 + dx, 38 + dy, kuro[0])
    draw_tractor_lug_tire(c, 66, 38, 6, 3, pal)

    # Cream Cab Boarding Ladder & Handrail Descending Beside Drive Tire (x=42..45, y=21..40)
    c.vline(42, 21, 40, cream[2])
    c.vline(45, 21, 40, cream[5])
    for ry in (25, 29, 33, 37):
        c.hline(42, 45, ry, white[6])
        c.hline(42, 45, ry + 1, kuro[0])

    # 7) Left Rotary Reel Cutterbar Header in 3/4 View (x=1..25, y=20..43)
    # Far-right crop divider sheet & 3/4 header pan top lip (x=6..25, y=30..34)
    c.hline(7, 24, 30, red[0])
    c.hline(7, 24, 31, red[4])
    c.hline(6, 25, 32, red[3])
    c.hline(5, 25, 33, red[1])

    # Header Auger Trough & Silver Spiral Intake Auger (x=5..24, y=34..41)
    c.fill_rect(5, 34, 24, 41, kuro[1])
    for y in range(35, 40):
        for x in range(6, 24):
            # Diagonal stainless auger flight fins inside header pan
            phase = (x + y) % 4
            if phase == 0:
                c.put(x, y, steel[6])
            elif phase == 1:
                c.put(x, y, steel[4])
            elif y == 36:
                c.put(x, y, steel[3])
            else:
                c.put(x, y, steel[1])

    # Reciprocating Sickle-Bar Cutter Teeth Along Bottom Edge (x=3..24, y=41..43)
    c.hline(3, 24, 41, red[2])
    for x in range(3, 25):
        c.put(x, 42, steel[6] if (x % 2 == 0) else steel[2])
        if x % 2 == 0:
            c.put(x, 43, yel[4])

    # Left & Foreground Red/Cream Snout Crop Divider Cones (3/4 perspective pair!)
    # Far divider cone at x=2..7, y=35..38
    c.line(2, 37, 7, 35, red[4])
    c.line(2, 38, 7, 37, red[2])
    c.put(1, 38, yel[5])
    # Near divider cone at x=1..9, y=39..43
    for y in range(39, 43):
        x_tip = 1 + max(0, 41 - y) * 2
        c.hline(x_tip, 9, y, red[4] if y == 39 else (red[3] if y == 40 else red[1]))
    c.put(1, 41, white[6])
    c.put(2, 41, yel[5])
    c.hline(2, 9, 43, red[0])

    # Near-side red header end-shield cheek plate (x=21..25, y=31..42)
    c.fill_rect(22, 32, 25, 41, red[3])
    c.vline(21, 32, 41, red[0])
    c.vline(25, 32, 41, red[0])
    c.vline(22, 32, 40, red[4])
    c.hline(22, 24, 36, cream[5])

    # Cylindrical 6-Bat Rotary Pickup Reel Above Trough (x=4..24, y=20..32)
    # Reel support arms in bright cream/yellow
    c.line(10, 26, 23, 28, yel[4])
    c.line(22, 26, 26, 30, cream[5])
    # Horizontal reel bats (slats) + tiny vertical pickup tines with see-through sky gaps!
    for by, col_bat in ((20, white[6]), (23, cream[5]), (26, yel[5]), (29, cream[4]), (32, cream[3])):
        c.hline(6, 22, by, col_bat)
        for tx in range(7, 22, 3):
            c.put(tx, by + 1, steel[4])

    # Far-left & near-right 6-spoke hexagonal reel end-spiders in cream/gold
    for rcx in (6, 22):
        rcy = 26
        for dy in range(-6, 7):
            for dx in range(-2, 3):
                d = abs(dx) * 2 + abs(dy)
                if 5 <= d <= 6:
                    c.put(rcx + dx, rcy + dy, white[6] if rcx == 22 and dy < 0 else cream[4])
        c.vline(rcx, rcy - 5, rcy + 5, yel[4])
        c.hline(rcx - 2, rcx + 2, rcy, yel[5])
        c.put(rcx, rcy, red[3])

    return c


# =============================================================================
# 3. fm-f18-veh-milk-delivery-van (4x2 = 64x32 px, car-side) — 목장 우유 배달 밴
# =============================================================================


def build_milk_delivery_van(pal: Palette) -> PixelCanvas:
    """Vintage cream & sky-blue rounded 3/4 panel van (car-side 4x2, ZERO text, milk-bottle emblem)."""
    c = PixelCanvas(64, 32)
    cream = pal["cream"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    blue = pal["blue"]
    navy = pal["navy"]
    glass = pal["glass"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    ink = pal["ink"]
    red = pal["red"]
    ora = pal["orange"]
    yel = pal["yellow"]

    # 1) Opaque Ground Contact Shadow (x=5..59, y=27..30 — car-side body width 57px x=3..59)
    draw_ground_shadow(c, 5, 59, 27, 30, pal)

    # 2) Rounded Vintage 3/4 Cream Roof Crown (x=6..46, y=4..10 — ~32% visible 3/4 roof plane!)
    c.hline(9, 43, 4, cream[0])
    c.hline(7, 45, 5, white[6])
    for y in range(6, 10):
        x_l = 6 if y <= 7 else 5
        x_r = 45 + (y - 5)
        c.put(x_l - 1, y, cream[0])
        c.put(x_r + 1, y, ink[0])
        for x in range(x_l, x_r + 1):
            if y == 6:
                col = white[6]
            elif y == 7 and 11 <= x <= 41 and (x % 4 != 0):
                col = cwhite[4]  # pressed vintage roof flutes
            elif y == 9:
                col = cream[4]
            else:
                col = white[5] if hnoise(x, y, 405) < 185 else cream[5]
            c.put(x, y, col)
    # Small vintage chrome roof ventilator dome at x=24..27, y=3..5
    c.hline(24, 27, 3, cream[1])
    c.hline(24, 27, 4, white[6])
    c.put(25, 4, steel[5])

    # 3) Upper Cream Cargo Panel & Sloped Front Cab Glass (x=4..54, y=10..17)
    for y in range(10, 18):
        x_r = min(54, 49 + (y - 9))
        c.put(4, y, cream[0])
        c.put(x_r, y, ink[0])
        for x in range(5, x_r):
            hn = hnoise(x, y, 410)
            if y == 10:
                col = white[6]
            elif y == 17:
                # Gleaming chrome & sky-blue beltline molding!
                col = white[6] if (x % 5 != 0) else steel[4]
            else:
                col = white[5] if hn < 165 else cream[5]
            c.put(x, y, col)

    # Sloped 3/4 Front Windshield (x=46..53, y=9..15) & Side Cab Window (x=36..44, y=10..16)
    # Side cab door window
    c.hline(36, 44, 10, ink[0])
    c.hline(36, 44, 16, ink[0])
    c.vline(36, 10, 16, ink[0])
    c.vline(44, 10, 16, ink[0])
    for y in range(11, 16):
        for x in range(37, 44):
            diag = x + y
            if diag in (50, 51):
                c.put(x, y, glass[6])
            elif diag == 54:
                c.put(x, y, glass[5])
            else:
                c.put(x, y, glass[2] if y <= 13 else glass[1])

    # Sloped 3/4 panoramic front windshield
    for y in range(9, 16):
        wx0 = 45
        wx1 = min(53, 47 + (y - 8))
        c.put(wx0, y, ink[0])
        c.put(wx1, y, ink[0])
        for x in range(wx0 + 1, wx1):
            if (x + y) in (57, 58):
                c.put(x, y, glass[6])
            elif y <= 11:
                c.put(x, y, glass[4])
            else:
                c.put(x, y, glass[2])

    # Chrome side mirror on cab A-pillar (x=45..46, y=13..15)
    c.put(45, 13, steel[6])
    c.put(45, 14, steel[3])

    # 4) Rounded Sky-Blue Bullnose Hood & Lower Two-Tone Body (x=4..60, y=15..25)
    # 3/4 Bullnose Hood Top Plane (x=52..59, y=15..17)
    c.hline(52, 58, 15, blue[1])
    c.hline(52, 59, 16, blue[5])
    c.hline(52, 59, 17, blue[4])

    # Lower Sky-Blue Body Skirt (x=4..59, y=18..25)
    for y in range(18, 26):
        c.put(4, y, navy[0])
        c.put(59, y, navy[0])
        for x in range(5, 59):
            if y == 18:
                col = blue[2]  # crisp shadow line right under chrome beltline
            elif y == 19:
                col = blue[5]
            elif y in (20, 21, 22):
                col = blue[4] if hnoise(x, y, 420) < 180 else blue[3]
            elif y in (23, 24):
                col = blue[2]
            else:
                col = navy[1]
            c.put(x, y, col)

    # Vertical sliding milk-delivery door seam & chrome latch (x=34..35, y=10..24)
    c.vline(34, 10, 24, cream[2])
    c.vline(45, 16, 24, blue[1])
    c.put(36, 19, white[6])
    c.put(37, 19, steel[3])

    # Front Vintage Chrome Grille, Round Headlamp, Amber Blinker & Chrome Bumpers
    # Front nose face (x=56..60, y=17..25)
    c.vline(60, 17, 24, navy[0])
    # Round vintage chrome-bezel headlamp at x=57..59, y=18..20
    c.put(57, 18, steel[5])
    c.put(58, 18, white[6])
    c.put(59, 18, glass[6])
    c.put(57, 19, white[6])
    c.put(58, 19, yel[5])
    c.put(59, 19, white[6])
    # Horizontal chrome grille slats (x=57..59, y=21..23)
    c.hline(57, 59, 21, steel[6])
    c.hline(57, 59, 22, navy[1])
    c.hline(57, 59, 23, steel[5])
    # Amber front turn indicator
    c.put(55, 21, ora[4])
    c.put(56, 21, yel[5])
    # Front & rear gleaming chrome wraparound bumpers
    c.fill_rect(57, 24, 60, 25, white[6])
    c.hline(57, 60, 26, steel[2])
    c.fill_rect(3, 24, 6, 25, white[6])
    c.hline(3, 6, 26, steel[2])
    # Ruby rear tail lamp at x=4, y=20..22
    c.put(4, 20, red[4])
    c.put(4, 21, red[3])
    c.put(4, 22, ora[4])

    # 5) Iconic Painted Milk-Bottle Emblem on Cargo Side (x=14..26, y=8..21 — ZERO TEXT!)
    # Circular sky-blue & navy emblem medallion with crisp cream border
    ecx, ecy = 20, 14
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            d2 = dx * dx + dy * dy
            if d2 <= 34:
                if d2 >= 24:
                    c.put(ecx + dx, ecy + dy, blue[1] if dy > 0 else blue[3])
                elif d2 >= 18:
                    c.put(ecx + dx, ecy + dy, white[6])
                else:
                    c.put(ecx + dx, ecy + dy, blue[3] if (dx + dy < 0) else blue[2])

    # Crisp upright glass milk bottle silhouette centered inside medallion (x=18..22, y=9..18)
    # Flared foil bottle cap at top (y=9..10)
    c.hline(19, 21, 9, red[3])
    c.put(19, 9, red[4])
    # Narrow bottle neck (y=10..11)
    c.hline(19, 21, 10, glass[6])
    c.hline(19, 21, 11, white[6])
    # Sloped bottle shoulders (y=12)
    c.hline(18, 22, 12, white[6])
    c.put(22, 12, cwhite[3])
    # Full white milk body + sky-glass specular highlight on left edge (y=13..17)
    for by in range(13, 18):
        c.put(18, by, white[6])
        c.put(19, by, white[6])
        c.put(20, by, white[5])
        c.put(21, by, cream[5])
        c.put(22, by, cwhite[2])
    c.hline(19, 21, 18, cwhite[3])

    # 6) Flared Wheel Arches & Vintage Whitewall / Sky-Blue Hubcap Tires
    for wcx in (15, 48):
        wcy = 24
        # Dark wheel well arch cutout
        for dy in range(-6, 2):
            for dx in range(-6, 7):
                if dx * dx + dy * dy <= 34 and wcy + dy <= 25:
                    c.put(wcx + dx, wcy + dy, ink[0])
        # Tire + vintage whitewall + sky-blue & chrome domed moon hubcap (r=5)
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                d2 = dx * dx + dy * dy
                if d2 <= 24:
                    if d2 >= 14:
                        c.put(wcx + dx, wcy + dy, kuro[2] if (dx + dy < -1) else kuro[0])
                    elif d2 >= 7:
                        # Crisp vintage cream whitewall ring
                        c.put(wcx + dx, wcy + dy, white[6] if dy <= 0 else cream[4])
                    else:
                        c.put(wcx + dx, wcy + dy, blue[4] if (dx + dy <= 0) else blue[2])
        c.put(wcx, wcy, white[6])
        c.put(wcx - 1, wcy - 1, glass[6])

    return c


# =============================================================================
# 4. fm-f18-prop-wood-wheelbarrow (2x2 = 32x32 px) — 농장 외바퀴 손수레
# =============================================================================


def build_wood_wheelbarrow(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 32)
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    soil = pal["soil"]
    earth = pal["earth"]
    moss = pal["moss"]
    straw = pal["straw"]
    steel = pal["steel"]
    red = pal["red"]

    # 1) Opaque Ground Contact Shadow (x=4..29, y=26..29)
    draw_ground_shadow(c, 4, 29, 26, 29, pal)

    # 2) Far-Side Handle & Far Support Leg (3/4 background depth)
    c.line(3, 12, 9, 14, wood[3])
    c.line(3, 13, 9, 15, dwood[1])
    c.put(2, 12, cedar[5])
    # Far leg behind near leg
    c.vline(12, 20, 25, dwood[1])
    c.vline(13, 20, 25, wood[2])

    # 3) Oak Wheelbarrow Tray & Rich Heaped Compost Mound (x=6..25, y=6..21)
    # Far-top rim of flared oak tray (x=8..23, y=8..10)
    c.hline(9, 22, 8, dwood[1])
    c.hline(8, 23, 9, cedar[5])

    # Mound of Rich Dark-Brown Compost Soil Heaped Above & Inside 3/4 Open Tray (x=8..23, y=6..14)
    for y in range(6, 15):
        # Rounded organic mound profile
        half_w = {6: 4, 7: 6, 8: 7, 9: 7, 10: 8, 11: 8, 12: 8, 13: 7, 14: 7}[y]
        mx0 = 15 - half_w
        mx1 = 15 + half_w
        for x in range(mx0, mx1 + 1):
            hn = hnoise(x, y, 505)
            if x == mx0 or y == 6:
                col = soil[2] if x < 16 else soil[0]
            elif x == mx1:
                col = dwood[0]
            elif y <= 9 and x <= 16:
                col = soil[4] if hn < 135 else earth[2]
            elif hn < 42:
                # Organic golden straw & green compost flecks
                col = moss[3] if (x + y) % 2 == 0 else straw[3]
            elif hn < 120:
                col = soil[1]
            elif hn < 195:
                col = soil[2]
            else:
                col = soil[3]
            c.put(x, y, col)

    # Polished Steel & Red-Wood Garden Trowel Stuck Diagonally into Compost Heap (x=15..21, y=2..9)
    # Turned crimson-painted wood handle (x=18..21, y=2..5)
    c.put(20, 2, red[4])
    c.put(21, 2, red[2])
    c.put(19, 3, red[5])
    c.put(20, 3, red[3])
    c.put(18, 4, red[4])
    c.put(19, 4, red[1])
    # Brass ferrule & curved steel trowel scoop blade entering soil (x=15..18, y=5..9)
    c.put(18, 5, cha[6])
    c.put(17, 6, steel[6])
    c.put(18, 6, steel[3])
    c.put(16, 7, steel[6])
    c.put(17, 7, steel[4])
    c.put(15, 8, steel[5])
    c.put(16, 8, steel[2])
    c.put(15, 9, soil[0])  # freshly turned dark compost around blade entry

    # Near-Side Flared Oak Tray Rim & Sloped Plank Wall (x=6..24, y=13..20)
    c.hline(6, 24, 13, dwood[1])
    c.hline(6, 24, 14, cedar[6])  # bright sunlit near rim of oak tray
    for y in range(15, 21):
        xl = 6 + (y - 15) // 2
        xr = 24 - (y - 15) // 3
        c.put(xl, y, dwood[1])
        c.put(xr, y, dwood[0])
        for x in range(xl + 1, xr):
            hn = hnoise(x, y, 520)
            if y == 17:
                col = dwood[2]  # horizontal oak plank seam
            elif y < 17:
                col = cha[5] if hn < 165 else cedar[4]
            else:
                col = cha[3] if hn < 165 else wood[3]
            c.put(x, y, col)
    # Forged-iron vertical corner straps & rivets on oak tray
    for sx in (9, 20):
        c.vline(sx, 14, 20, steel[2])
        c.put(sx, 15, steel[5])
        c.put(sx, 19, steel[4])

    # 4) Near-Side Long Oak Shaft Running From Left Grip to Wheel Axle + V-Stand Leg
    # Grip & long shaft (x=1..25, y=16..22)
    c.hline(1, 4, 16, cedar[6])
    c.hline(1, 4, 17, cha[4])
    c.line(4, 17, 25, 22, cha[5])
    c.line(4, 18, 25, 23, dwood[1])
    # Sturdy V-shaped oak & iron rest leg touching ground at x=9..13, y=19..27
    c.line(8, 19, 10, 26, cha[4])
    c.line(9, 19, 11, 26, dwood[0])
    c.line(14, 20, 11, 26, wood[3])
    c.hline(9, 12, 27, steel[1])

    # 5) Iron-Rimmed Spoked Front Wheel at Right (cx=25, cy=22, r=5)
    draw_spoked_wheel(c, 25, 22, 5, pal, wood_rim=True)
    # Iron axle bracket bolting shaft to wheel hub
    c.put(24, 22, steel[5])
    c.put(25, 22, steel[6])

    return c


# =============================================================================
# 5. fm-f18-prop-orchard-ladder-cart (3x2 = 48x32 px) — 과수원 사다리 수확 손수레
# =============================================================================


def build_orchard_ladder_cart(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    yel = pal["yellow"]
    ora = pal["orange"]
    red = pal["red"]
    aka = pal["aka"]
    green = pal["green"]
    steel = pal["steel"]

    # 1) Opaque Ground Contact Shadow (x=4..44, y=27..30)
    draw_ground_shadow(c, 4, 44, 27, 30, pal)

    # 2) Far-Side Wheel Rim Peeking Behind Cart Bed (cx=25, cy=22, r=5)
    for dy in range(2, 6):
        for dx in range(-5, 6):
            d2 = dx * dx + dy * dy
            if 16 <= d2 <= 26:
                c.put(25 + dx, 22 + dy, dwood[0] if dy == 5 else dwood[2])

    # 3) Upright/Angled Wooden A-Frame Picking Ladder Anchored in Left Rack of Cart (x=4..18, y=2..19)
    # Rear A-frame prop leg extending right-back (x=11..18, y=3..18) for unmistakable "A" silhouette!
    c.line(11, 3, 17, 18, wood[3])
    c.line(12, 3, 18, 18, dwood[1])
    # Horizontal folding spreader bar connecting front & rear A-legs at y=11
    c.hline(9, 15, 11, steel[4])

    # Twin tapered front ladder stiles (rails) converging slightly toward top cap (y=2..19)
    # Far stile: (8,3) -> (5,18); Near stile: (13,3) -> (10,19)
    c.line(8, 3, 5, 18, cha[5])
    c.line(9, 3, 6, 18, wood[2])
    # 4 crisp horizontal wooden rungs between front stiles BEFORE near stile overwrites joints cleanly
    for ry, rx0, rx1 in ((6, 8, 12), (9, 7, 12), (13, 6, 11), (16, 6, 10)):
        c.hline(rx0, rx1, ry, cedar[6])
        c.hline(rx0, rx1, ry + 1, dwood[1])
    # Near stile in sunlit warm cedar/oak
    c.line(13, 3, 10, 19, cedar[6])
    c.line(14, 3, 11, 19, dwood[1])

    # Top A-frame picking platform cap & forged-iron hinge bracket (x=8..14, y=2..4)
    c.hline(8, 13, 2, dwood[1])
    c.hline(8, 14, 3, cedar[6])
    c.put(12, 3, steel[6])
    c.put(12, 4, steel[3])

    # 4) Two Slatted Orchard Crates Overflowing with Glossy Red & Golden Apples (x=16..37, y=7..19)
    def draw_apple_cluster(ax0: int, ax1: int, ay0: int, ay1: int, seed: int) -> None:
        # Fill deeper shadowed apples first
        for y in range(ay0 + 1, ay1 + 1):
            for x in range(ax0, ax1 + 1):
                c.put(x, y, red[1] if (x + y) % 2 == 0 else aka[2])
        # Stamp crisp 3x3 individual round apples (crimson + honeycrisp gold + green leaf!)
        centers = [
            (ax0 + 2, ay0 + 2, True),
            (ax0 + 5, ay0 + 1, False),
            (ax0 + 8, ay0 + 2, True),
            (ax0 + 3, ay0 + 4, True),
            (ax0 + 7, ay0 + 4, True),
        ]
        for acx, acy, is_red in centers:
            if acx + 1 > ax1:
                continue
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if abs(dx) + abs(dy) == 2 and dy == -1:
                        continue
                    if is_red:
                        if dx <= 0 and dy <= 0:
                            col = red[4]
                        elif dy == 1:
                            col = red[1]
                        else:
                            col = red[3]
                    else:
                        # Golden honeycrisp apple accent
                        col = yel[5] if (dx <= 0 and dy <= 0) else (ora[4] if dy == 0 else yel[3])
                    c.put(acx + dx, acy + dy, col)
            # Crisp 1px specular shine + tiny green orchard leaf on select apples
            c.put(acx - 1, acy, red[5] if is_red else white_or_yel(pal))
            if (acx + seed) % 2 == 0:
                c.put(acx, acy - 1, green[4])

    def draw_orchard_crate(cx0: int, cy0: int, cw: int, ch: int, seed: int) -> None:
        cx1 = cx0 + cw - 1
        cy1 = cy0 + ch - 1
        # Far rim of 3/4 open crate
        c.hline(cx0, cx1, cy0, dwood[1])
        c.hline(cx0, cx1, cy0 + 1, cedar[4])
        # Brimming apple mound rising out of open crate top (cy0-2 .. cy0+3)
        draw_apple_cluster(cx0 + 1, cx1 - 1, cy0 - 2, cy0 + 3, seed)
        # Near crate rim & slatted pine front wall (cy0+3 .. cy1)
        c.hline(cx0, cx1, cy0 + 3, cedar[6])
        for y in range(cy0 + 4, cy1 + 1):
            for x in range(cx0, cx1 + 1):
                if x in (cx0, cx1) or y == cy1:
                    c.put(x, y, dwood[1] if x == cx0 else dwood[0])
                elif x in (cx0 + 1, cx1 - 1):
                    c.put(x, y, cedar[5])  # vertical corner cleats
                elif y == cy0 + 6:
                    # Slatted ventilation gap showing red apples inside crate!
                    c.put(x, y, red[2] if x % 2 == 0 else dwood[1])
                else:
                    c.put(x, y, cha[5] if y < cy0 + 6 else cha[4])

    draw_orchard_crate(16, 10, 11, 9, 601)
    draw_orchard_crate(27, 9, 11, 10, 602)

    # Hemp rope lashing ladder & crates securely to cart rack
    c.line(8, 15, 17, 16, yel[4])
    c.put(12, 15, ora[4])

    # 5) 2-Wheel Timber Handcart Bed, Pull Handles & Front Prop Stand (x=4..46, y=17..28)
    # Rear upright headboard rack holding the A-frame ladder (x=4..6, y=13..22)
    c.vline(4, 13, 22, dwood[0])
    c.vline(5, 13, 22, cha[5])
    c.put(5, 13, cedar[6])

    # 3/4 Slatted Cart Bed Rim & Side Rail (x=4..39, y=18..22)
    c.hline(4, 39, 18, dwood[1])
    c.hline(4, 39, 19, cedar[6])
    for x in range(4, 40):
        c.put(x, 20, cha[4] if x % 6 != 0 else steel[4])
    c.hline(4, 39, 21, wood[2])
    c.hline(5, 38, 22, dwood[0])

    # Twin Pull Handles & Crossbar Extending Right in 3/4 Perspective (x=38..46, y=16..20)
    # Far shaft + near shaft + wooden crossbar grip at x=45..46
    c.line(38, 17, 45, 16, wood[3])
    c.line(38, 20, 46, 18, cedar[6])
    c.line(38, 21, 46, 19, dwood[1])
    c.line(45, 16, 46, 19, cha[6])
    c.put(46, 18, cedar[6])

    # Sturdy iron/oak front rest stand leg under front of cart bed (x=35..38, y=22..28)
    c.vline(36, 22, 27, steel[3])
    c.vline(37, 22, 27, steel[0])
    c.hline(35, 38, 27, steel[2])

    # 6) Near-Side Spoked Cart Wheel Centered Under Load (cx=22, cy=23, r=6)
    draw_spoked_wheel(c, 22, 23, 6, pal, wood_rim=True)

    return c


def white_or_yel(pal: Palette) -> RGBA:
    return pal["white"][6]


# =============================================================================
# 6. fm-f18-veh-creek-rowboat (4x2 = 64x32 px) — 시냇가 나무 나룻배
# =============================================================================


def build_creek_rowboat(pal: Palette) -> PixelCanvas:
    """Clinker-built varnished cedar rowboat in 3/4 view with thwarts, coiled rope & pair of oars."""
    c = PixelCanvas(64, 32)
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cedar = pal["cedar"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    aka = pal["aka"]
    ora = pal["orange"]
    yel = pal["yellow"]
    straw = pal["straw"]
    steel = pal["steel"]

    # 1) Opaque Ground/Bank Contact Shadow Under Keel & Foreground Oar Blade (y=25..29)
    draw_ground_shadow(c, 7, 55, 25, 29, pal)

    # Helper curves for authentic 3/4 clinker skiff silhouette (stern at left x=4..11, bow at right x=50..60)
    def far_gunwale_y(x: int) -> int:
        # Sweeps from stern (x=6, y=9) gently down midships (x=30, y=8) and up to proud bow (x=59, y=7)
        t = (x - 30) / 28.0
        return int(round(8.2 + 1.6 * (t * t) - 0.8 * t))

    def near_gunwale_y(x: int) -> int:
        # Wide open 3/4 interior midships (y=16 at x=30), sweeping up to stern (y=13) & bow (x=59, y=9)
        if x >= 44:
            u = (x - 44) / 15.0
            return int(round(15.6 - 6.6 * (u ** 1.35)))
        u = (30 - x) / 25.0
        return int(round(16.0 - 2.6 * (u * u)))

    def keel_y(x: int) -> int:
        # Deep curved clinker hull midships (y=25), rising cleanly at stern (y=22) and bow forefoot (x=59, y=13)
        if x >= 45:
            u = (x - 45) / 14.0
            return int(round(24.6 - 11.2 * (u ** 1.45)))
        u = (30 - x) / 25.0
        return int(round(25.2 - 3.2 * (u * u)))

    # 2) Open 3/4 Interior Hull Volume, Curved Oak Ribs & Floor Duckboards (x=6..58)
    for x in range(6, 59):
        yf = far_gunwale_y(x)
        yn = near_gunwale_y(x)
        # Far-side dark timber contour + sunlit varnished cedar gunwale cap
        c.put(x, yf - 1, cha[0])
        c.put(x, yf, cha[7] if x < 52 else cha[6])
        c.put(x, yf + 1, cha[4])
        # Concave interior hull planking & curved steamed-oak ribs every 5px
        is_rib = (x % 5 == 1) and (10 <= x <= 51)
        for y in range(yf + 2, yn):
            if is_rib:
                c.put(x, y, cedar[4] if y <= yf + 4 else wood[3])
            elif y >= yn - 2:
                # Slatted cedar floor duckboards in bilge
                c.put(x, y, fwood[3] if (y % 2 == 0) else dwood[2])
            else:
                c.put(x, y, cha[2] if y <= yf + 4 else wood[1])

    # Angled Transom Stern Board at Left (x=4..8, y=9..22)
    for y in range(9, 23):
        xs = 4 + (y - 9) // 4
        c.hline(xs, xs + 3, y, cha[3] if y < 16 else cha[1])
        c.put(xs, y, cha[0])
    c.line(5, 9, 8, 13, cha[6])  # sunlit top bevel of transom board

    # 3) Three Varnished Thwarts (Cross-Benches) + Bow Breasthook Deck (3/4 perspective)
    # Stern bench (x=8..14), Midship rower's bench (x=26..33), Forward bench (x=41..47)
    for bx0, bw in ((8, 5), (26, 6), (41, 5)):
        yf = far_gunwale_y(bx0 + 1) + 1
        yn = near_gunwale_y(bx0 + 2)
        for y in range(yf, yn):
            shift = (y - yf) // 3  # subtle 3/4 diagonal bench slant
            x0 = bx0 + shift
            x1 = x0 + bw - 1
            c.put(x0 - 1, y, dwood[1])
            for x in range(x0, x1 + 1):
                if x == x0:
                    c.put(x, y, cha[7])
                elif x == x1:
                    c.put(x, y, cha[3])
                else:
                    c.put(x, y, cha[6] if (x + y) % 3 != 0 else cedar[5])
            # Cast shadow onto hull interior to the right of bench
            c.put(x1 + 1, y, dwood[0])

    # Triangular Varnished Bow Breasthook Deck & Coiled Hemp Mooring Rope (x=47..58)
    for x in range(48, 59):
        yf = far_gunwale_y(x)
        yn = near_gunwale_y(x)
        for y in range(yf + 1, yn):
            c.put(x, y, cha[5] if (x + y) % 2 == 0 else aka[5])

    # Neatly coiled golden-hemp rope on forward bench/bow deck (x=45..52, y=9..14)
    rcx, rcy = 49, 11
    for dy in range(-2, 3):
        for dx in range(-3, 4):
            d = abs(dx) + abs(dy)
            if d <= 4:
                if d in (2, 4):
                    c.put(rcx + dx, rcy + dy, yel[5] if dy <= 0 else straw[3])
                else:
                    c.put(rcx + dx, rcy + dy, yel[2] if d == 0 else yel[4])
    # Rope painter trailing over bow stem iron ring
    c.line(52, 10, 58, 8, yel[4])

    # Far Oar Stowed Inside Hull Across Thwarts (x=14..45, y=10..12)
    c.line(15, 11, 44, 10, cedar[5])
    c.line(15, 12, 44, 11, wood[2])
    # Far oar flat paddle blade near stern (x=13..20, y=10..12)
    c.fill_rect(13, 10, 19, 12, cha[6])
    c.hline(13, 19, 12, cha[3])
    c.vline(20, 10, 12, aka[3])  # leather/copper oar collar

    # 4) Clinker-Built (Lapstrake) Varnished Cedar Exterior Hull (x=6..60, y=8..26)
    for x in range(6, 60):
        yn = near_gunwale_y(x)
        yk = keel_y(x)
        # Crisp dark separation above near gunwale + bright sunlit varnished gunwale rail
        c.put(x, yn - 1, dwood[0])
        c.put(x, yn, cha[7])
        if yn + 1 < yk:
            c.put(x, yn + 1, aka[5])

        # 4 overlapping clinker strakes following hull sheer curve!
        span = max(1, yk - (yn + 1))
        for y in range(yn + 2, yk + 1):
            rel = y - (yn + 2)
            hn = hnoise(x, y, 710)
            if y == yk:
                col = cha[0]  # rich dark mahogany/cedar keel contour (zero #000000!)
            elif y == yk - 1:
                col = cha[1] if x < 48 else cha[2]
            else:
                # Every 2px forms a lapstrake plank overlap ridge!
                strake_row = rel % 2
                band = (rel * 3) // max(3, span)
                if strake_row == 0:
                    # Sunlit upper lap bevel of each clinker plank
                    col = cha[6] if band == 0 else (aka[5] if band == 1 else cha[4])
                else:
                    # Warm varnished cedar plank body beneath lap
                    if band == 0:
                        col = aka[4] if hn < 170 else cha[5]
                    elif band == 1:
                        col = cha[3] if hn < 170 else aka[3]
                    else:
                        col = cha[2]
            c.put(x, y, col)

    # Forged-Iron Bow Stem Band & Mooring Ring at Right Tip (x=57..61, y=7..14)
    c.line(59, 7, 56, 16, steel[4])
    c.line(60, 8, 57, 16, steel[1])
    c.put(60, 7, steel[6])
    c.put(61, 9, steel[5])  # iron mooring ring at bow nose
    c.put(61, 10, steel[2])
    c.put(60, 10, steel[4])

    # Twin Iron Rowlocks (Oarlocks) Mounted on Far & Near Gunwales
    c.put(29, far_gunwale_y(29) - 1, steel[5])
    c.put(30, far_gunwale_y(30) - 1, steel[3])
    near_rl_y = near_gunwale_y(30)
    c.put(29, near_rl_y - 1, steel[6])
    c.put(31, near_rl_y - 1, steel[4])

    # 5) Near Wooden Oar Resting Diagonally Through Oarlock Across Foreground Hull!
    # Handle grip inside boat (x=36..39, y=12..13) -> oarlock (30,15) -> blade at (x=14..22, y=22..26)
    c.line(38, 12, 22, 22, cedar[6])
    c.line(38, 13, 22, 23, cha[3])
    c.line(37, 14, 23, 23, dwood[0])
    # Copper/red leather wear collar at oarlock pivot (x=29..31, y=15..17)
    c.put(30, 15, aka[4])
    c.put(29, 16, aka[3])
    # Wide sculpted varnished cedar paddle blade resting in foreground (x=13..22, y=21..27)
    for bx in range(13, 23):
        t = (22 - bx)  # 0..9 from throat to tip
        by_mid = 22 + t // 2
        half_h = 1 if t in (0, 9) else 2
        c.put(bx, by_mid - half_h - 1, dwood[0])
        for dy in range(-half_h, half_h + 1):
            if dy == -half_h:
                col = cha[7]
            elif dy == half_h:
                col = cha[2]
            else:
                col = ora[4] if dy <= 0 else cha[5]
            c.put(bx, by_mid + dy, col)
        c.put(bx, by_mid + half_h + 1, cha[0])

    return c


# =============================================================================
# Metadata Specification & Verification Runner
# =============================================================================


SPRITE_SPECS: List[Tuple[str, Tuple[int, int], Optional[str], Callable[[Palette], PixelCanvas], Dict[str, object]]] = [
    (
        "fm-f18-veh-hay-wagon",
        (80, 32),
        "truck-side",
        build_hay_wagon,
        {
            "id": "fm-f18-veh-hay-wagon",
            "name": "건초 수레 마차",
            "type": "vehicle",
            "w": 5,
            "h": 2,
            "tags": [
                "farm-valley",
                "vehicle",
                "wagon",
                "hay-wagon",
                "cart",
                "harvest",
                "timber",
                "ranch",
            ],
            "description": "네 개의 쇠테 나무 바퀴와 살대 난간 적재함 위에 노끈으로 묶은 황금빛 건초 더미를 가득 쌓고 전면 마부석·손브레이크·멍에 끌채(말 없음)를 갖춘 3/4 시점 목재 건초 수레 마차.",
        },
    ),
    (
        "fm-f18-veh-combine-harvester",
        (80, 48),
        None,
        build_combine_harvester,
        {
            "id": "fm-f18-veh-combine-harvester",
            "name": "붉은 콤바인 수확기",
            "type": "vehicle",
            "w": 5,
            "h": 3,
            "tags": [
                "farm-valley",
                "vehicle",
                "combine",
                "harvester",
                "machinery",
                "grain",
                "wheat",
                "agriculture",
            ],
            "description": "좌측의 회전 릴 커터바 헤더와 파노라마 통유리 운전석 크림색 지붕, 황금 밀알이 가득 담긴 개방형 곡물 호퍼 및 우상단 곡물 배출 오거 슈트를 갖춘 3/4 붉은·크림색 콤바인 수확기.",
        },
    ),
    (
        "fm-f18-veh-milk-delivery-van",
        (64, 32),
        "car-side",
        build_milk_delivery_van,
        {
            "id": "fm-f18-veh-milk-delivery-van",
            "name": "목장 우유 배달 밴",
            "type": "vehicle",
            "w": 4,
            "h": 2,
            "tags": [
                "farm-valley",
                "vehicle",
                "van",
                "milk-van",
                "delivery",
                "dairy",
                "vintage",
                "car-side",
            ],
            "description": "둥근 크림색 지붕과 스카이블루 투톤 차체, 화이트월 타이어와 크롬 범퍼를 갖추고 측면 패널에 무문자(ZERO text) 유리 우유병 엠블럼을 새긴 빈티지 3/4 목장 우유 배달 패널 밴.",
        },
    ),
    (
        "fm-f18-prop-wood-wheelbarrow",
        (32, 32),
        None,
        build_wood_wheelbarrow,
        {
            "id": "fm-f18-prop-wood-wheelbarrow",
            "name": "농장 외바퀴 손수레",
            "type": "vehicle",
            "w": 2,
            "h": 2,
            "tags": [
                "farm-valley",
                "vehicle",
                "wheelbarrow",
                "cart",
                "compost",
                "soil",
                "trowel",
                "gardening",
            ],
            "description": "기름진 퇴비 흙이 수북하게 담기고 붉은 손잡이 원예 모종삽이 꽂힌 참나무 적재함과 단조 쇠테 살대 외바퀴를 갖춘 농장 목재 외바퀴 손수레.",
        },
    ),
    (
        "fm-f18-prop-orchard-ladder-cart",
        (48, 32),
        None,
        build_orchard_ladder_cart,
        {
            "id": "fm-f18-prop-orchard-ladder-cart",
            "name": "과수원 사다리 수확 손수레",
            "type": "vehicle",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "vehicle",
                "handcart",
                "orchard",
                "apple-crate",
                "ladder",
                "harvest",
                "farm",
            ],
            "description": "탐스러운 붉은 사과와 황금 사과가 가득 담긴 나무 수확 상자 두 칸과 접이식 A자형 과수원 수확 사다리를 함께 실은 2륜 목재 손수레.",
        },
    ),
    (
        "fm-f18-veh-creek-rowboat",
        (64, 32),
        None,
        build_creek_rowboat,
        {
            "id": "fm-f18-veh-creek-rowboat",
            "name": "시냇가 나무 나룻배",
            "type": "vehicle",
            "w": 4,
            "h": 2,
            "tags": [
                "farm-valley",
                "vehicle",
                "rowboat",
                "boat",
                "creek",
                "cedar",
                "oars",
                "fishing",
            ],
            "description": "윤기 나는 삼나무 클링커 겹판 선체 내부에 세 개의 가로 의자(thwarts)와 뱃머리에 사려 감은 밧줄, 한 쌍의 나무 노를 갖춘 3/4 시점 시냇가 나무 나룻배.",
        },
    ),
]


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate V08 farm-valley 3/4 vehicles, handcarts & creek rowboat (6 Gold Standard sprites)."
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

    with tempfile.TemporaryDirectory(prefix="ogv2_v08_farm_vehicles_") as tmp_dir:
        stage_dir = Path(tmp_dir)
        staged: List[Tuple[str, Path, object]] = []

        for sprite_id, expected_dim, urban_cls, builder_fn, meta_dict in SPRITE_SPECS:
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
                urban_class=urban_cls,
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
            staged.append((sprite_id, stage_png, report))
            meta_entries.append(dict(meta_dict))

        for sprite_id, stage_png, report in staged:
            dest_png = args.out_dir / f"{sprite_id}.png"
            shutil.copy2(stage_png, dest_png)
            # Re-verify installed file on disk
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
