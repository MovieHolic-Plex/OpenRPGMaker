#!/usr/bin/env python3
"""
Worker V12 — farm-valley 3/4 Farm Yard, Garden, Creek Pier & Roadside Shrine (11 Gold Standard Sprites)
Locked palette: harness/object-gen-v2/palettes/farm-valley.json (pv=0, av=0, #000000=0)

Reference anchors matched:
  - tiledata/farm-valley/ogv2-w12/pieces/fm-prop-doghouse-bowl.png (warm cedar/terracotta/water 3/4 bevels & ground shadow)
  - tiledata/farm-valley/ogv2-w12/pieces/fm-prop-scarecrow.png (burlap, straw tufts, stitched plaid, grounded mound)

Sprites authored (16px grid):
  1.  fm-f18-prop-creek-fishing-pier    (3x4 = 48x64 px, structure) — 시냇가 나무 낚시 잔교
  2.  fm-f18-prop-irrigation-flume-h    (3x1 = 48x16 px, structure) — 목재 수로 물길(가로)
  3.  fm-f18-prop-birdbath-sundial      (2x2 = 32x32 px, prop)      — 돌 새물통·해시계
  4.  fm-f18-prop-flowerpot-bench       (3x2 = 48x32 px, prop)      — 테라코타 화분 나무 벤치
  5.  fm-f18-prop-tool-rack-boots       (2x2 = 32x32 px, prop)      — 농기구 걸이·장화 받침
  6.  fm-f18-prop-grain-sack-stack      (2x2 = 32x32 px, prop)      — 밀가루·씨앗 마대 더미
  7.  fm-f18-prop-farm-bell-post        (1x3 = 16x48 px, prop)      — 무쇠 농장 종 기둥
  8.  fm-f18-prop-picnic-umbrella-table (3x3 = 48x48 px, prop)      — 시골 파라솔 피크닉 테이블
  9.  fm-f18-prop-quilt-clothesline     (3x2 = 48x32 px, prop)      — 패치워크 이불 빨랫줄
  10. fm-f18-prop-autumn-scarecrow      (2x3 = 32x48 px, prop)      — 가을 마녀모자 허수아비
  11. fm-f18-prop-mossy-wayshrine       (2x3 = 32x48 px, prop)      — 이끼 돌담 풍년 지장사당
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
DEFAULT_META_PATH = REPO_ROOT / "tiledata/farm-valley/ogv2-f180/meta_v12.json"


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
    """Deterministic spatial hash in 0..255 for wood grain, burlap weave & stone moss."""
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

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x0 = int(math.floor(cx - rx))
        x1 = int(math.ceil(cx + rx))
        y0 = int(math.floor(cy - ry))
        y1 = int(math.ceil(cy + ry))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.put(x, y, col)


def draw_ground_shadow(
    c: PixelCanvas, x0: int, x1: int, y0: int, y1: int, pal: Palette
) -> None:
    """Two-step grounded binary-alpha shadow shifted slightly bottom-right (top-left sun)."""
    outer = pal["asphalt"][1]
    inner = pal["ink"][0]
    cx = (x0 + x1) * 0.5 + 0.5
    cy = (y0 + y1) * 0.5
    rx = max(2.0, (x1 - x0) * 0.52)
    ry = max(1.2, (y1 - y0) * 0.52)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 0.62:
                c.put_if_empty(x, y, inner)
            elif d2 <= 1.0:
                c.put_if_empty(x, y, outer)


def draw_terracotta_pot(
    c: PixelCanvas, cx: int, top_y: int, w_rim: int, h_pot: int, pal: Palette
) -> None:
    """Sculpted 3/4 terracotta garden pot with flared collar rim & warm sunlit highlight."""
    brick = pal["brick"]
    aka = pal["aka"]
    soil = pal["soil"]
    half_r = w_rim // 2
    # Rim collar (2px tall) + dark potting soil top plane
    c.hline(cx - half_r, cx + half_r, top_y, aka[1])
    c.hline(cx - half_r + 1, cx + half_r - 1, top_y, aka[6])
    c.put(cx - half_r + 1, top_y, aka[7])
    c.hline(cx - half_r + 1, cx + half_r - 1, top_y + 1, soil[1])
    c.put(cx - half_r, top_y + 1, aka[2])
    c.put(cx + half_r, top_y + 1, aka[0])
    c.hline(cx - half_r, cx + half_r, top_y + 2, aka[4])
    c.put(cx - half_r + 1, top_y + 2, aka[6])
    c.put(cx + half_r, top_y + 2, aka[1])

    # Tapered terracotta body
    for dy in range(3, h_pot):
        y = top_y + dy
        taper = (dy - 2) // 3
        hw = max(2, half_r - 1 - taper)
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if dx == -hw:
                col = aka[1]
            elif dx == hw:
                col = aka[0]
            elif dy == h_pot - 1:
                col = aka[1]
            elif dx <= -hw + 1:
                col = aka[6]
            elif dx <= 0:
                col = aka[5] if dy < h_pot - 2 else brick[4]
            else:
                col = aka[3] if dx < hw - 1 else brick[2]
            c.put(x, y, col)


# =============================================================================
# 1. fm-f18-prop-creek-fishing-pier (3x4 = 48x64 px, structure)
#    시냇가 나무 낚시 잔교 — weathered plank pier on timber pilings with propped
#    bamboo fishing rod, wicker creel & lantern.
# =============================================================================


def build_creek_fishing_pier(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 64)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    stone = pal["stone"]
    moss = pal["moss"]
    straw = pal["straw"]
    yel = pal["yellow"]
    ora = pal["orange"]
    aka = pal["aka"]
    red = pal["red"]
    teal = pal["teal"]
    glass = pal["glass"]
    blue = pal["blue"]
    cwhite = pal["coolwhite"]
    white = pal["white"]
    steel = pal["steel"]
    foliage = pal["foliage"]

    # 1) Shimmering Creek Water Footprints & Ripples Around Submerged Pilings (y=47..61)
    # Piling water rings (left x=4..13, right x=33..42) + bobber ripples at (x=38..46, y=51..60)
    for cx_w, cy_w, rx_w, ry_w in ((8.5, 56.0, 5.5, 2.8), (37.5, 56.0, 5.5, 2.8), (42.0, 55.5, 4.8, 2.6)):
        c.fill_ellipse(cx_w, cy_w, rx_w, ry_w, glass[2])
        c.fill_ellipse(cx_w, cy_w, rx_w - 1.0, ry_w - 0.7, teal[3])
        c.hline(int(cx_w - rx_w + 1), int(cx_w + rx_w - 1), int(cy_w - ry_w + 1), glass[5])
        c.hline(int(cx_w - rx_w + 2), int(cx_w + rx_w - 2), int(cy_w + ry_w - 1), glass[5])
    # Under-pier water shadow band (x=10..36, y=49..56)
    for y in range(49, 57):
        for x in range(10, 37):
            if (x + y) % 5 == 0 and y >= 53:
                c.put_if_empty(x, y, glass[3])
            elif y <= 54:
                c.put_if_empty(x, y, glass[0] if y <= 51 else glass[1])
    # Crisp white-foam water highlights around pilings
    for wx, wy in ((5, 55), (6, 57), (11, 56), (34, 56), (39, 57), (40, 54), (39, 55), (45, 56)):
        c.put(wx, wy, cwhite[5])

    # 2) North Creek-Bank Mossy Cobblestone Abutment & Reed Tuft (x=5..41, y=2..9)
    for bx, by, brx, bry, shade in (
        (10, 5, 4.0, 2.5, 4),
        (17, 4, 4.2, 2.4, 5),
        (24, 4, 4.5, 2.5, 5),
        (31, 4, 4.2, 2.4, 4),
        (37, 5, 3.8, 2.5, 3),
    ):
        c.fill_ellipse(bx, by, brx + 0.8, bry + 0.7, stone[0])
        c.fill_ellipse(bx, by, brx, bry, stone[shade])
        c.hline(bx - 2, bx + 1, by - 1, stone[min(6, shade + 1)])
        c.hline(bx - 2, bx + 2, by + 1, stone[max(1, shade - 2)])
    # Velvety green moss & small creek reed tuft on left bank
    for mx, my, mc in (
        (7, 5, moss[3]), (8, 4, moss[4]), (9, 6, moss[2]), (14, 3, moss[4]),
        (20, 3, moss[3]), (28, 3, moss[4]), (35, 4, moss[3]), (39, 6, moss[2]),
    ):
        c.put(mx, my, mc)
    # Creekside reed blades on far top-left (x=4..7, y=2..10)
    c.line(5, 9, 4, 3, foliage[3])
    c.line(6, 9, 6, 2, foliage[4])
    c.line(7, 9, 8, 4, moss[4])
    c.vline(6, 2, 4, cha[3])  # cattail seed head

    # 3) Six Heavy Weathered Timber Pilings (North, Mid, South pairs)
    def draw_piling(px0: int, y_top: int, y_bot: int, rope_y: int) -> None:
        # Round 4px-wide oak piling with darkwood contour, sunlit left, mossy wet base
        c.hline(px0 + 1, px0 + 3, y_top - 1, dwood[0])
        c.hline(px0 + 1, px0 + 3, y_top, cedar[6])
        c.put(px0, y_top, dwood[0])
        c.put(px0 + 4, y_top, dwood[0])
        c.hline(px0 + 1, px0 + 3, y_top + 1, cedar[4])
        for y in range(y_top + 1, y_bot + 1):
            c.put(px0, y, dwood[0])
            c.put(px0 + 4, y, dwood[0])
            wet = y >= y_bot - 3
            if wet:
                c.put(px0 + 1, y, moss[2] if y == y_bot - 2 else wood[2])
                c.put(px0 + 2, y, moss[1] if y == y_bot - 1 else wood[1])
                c.put(px0 + 3, y, dwood[1])
            else:
                c.put(px0 + 1, y, cedar[5] if y % 4 != 0 else cedar[4])
                c.put(px0 + 2, y, wood[4] if y % 3 != 0 else wood[3])
                c.put(px0 + 3, y, wood[2])
        # Coiled hemp rope lashing around piling
        for ry in (rope_y, rope_y + 1):
            c.put(px0, ry, straw[1])
            c.put(px0 + 1, ry, yel[4] if ry == rope_y else straw[4])
            c.put(px0 + 2, ry, straw[4] if ry == rope_y else straw[3])
            c.put(px0 + 3, ry, straw[2])
            c.put(px0 + 4, ry, dwood[1])

    # North & Mid pilings flanking deck (drawn before deck so deck overlaps cleanly)
    draw_piling(5, 7, 19, 10)
    draw_piling(36, 7, 19, 10)
    draw_piling(5, 23, 36, 26)
    draw_piling(36, 23, 36, 26)

    # 4) Longitudinal Stringer Beams & Weathered 3/4 Horizontal Plank Deck (x=9..37, y=6..47)
    # Side stringer shadow rails under plank ends
    c.fill_rect(9, 7, 11, 50, dwood[1])
    c.fill_rect(35, 7, 37, 50, dwood[1])

    # 13 weathered horizontal timber planks (each 3px tall: top sunlit bevel, mid grain, seam)
    plank_idx = 0
    for py in range(6, 46, 3):
        plank_idx += 1
        # Authentic hand-sawn slight plank-end variation (x=8..9 on left, x=37..38 on right)
        lx = 8 if (plank_idx % 3 != 0) else 9
        rx = 38 if (plank_idx % 4 != 1) else 37
        c.put(lx - 1, py, dwood[0])
        c.put(lx - 1, py + 1, dwood[0])
        c.put(rx + 1, py, dwood[0])
        c.put(rx + 1, py + 1, dwood[0])

        for x in range(lx, rx + 1):
            hn = hnoise(x, plank_idx, 901)
            # Subtle mossy dampness on outer plank tips
            near_edge = (x <= lx + 1) or (x >= rx - 1)
            if near_edge and (plank_idx in (2, 6, 11)) and hn > 140:
                c.put(x, py, moss[3])
                c.put(x, py + 1, moss[2])
            else:
                # Top sunlit plank bevel
                top_c = cedar[5] if x < 24 else cedar[4]
                if hn < 55:
                    top_c = fwood[4]
                elif hn > 210:
                    top_c = cedar[6] if x < 28 else cedar[5]
                # Plank body with grain streaks & occasional board joint
                mid_c = cedar[4] if (plank_idx % 2 == 0) else fwood[3]
                if hn < 65:
                    mid_c = wood[4]
                elif hn > 200:
                    mid_c = cedar[5]
                c.put(x, py, top_c)
                c.put(x, py + 1, mid_c)

            # Dark 1px plank gap / weathered groove at py + 2
            c.put(x, py + 2, dwood[1] if (x != 18 or plank_idx % 3 != 0) else dwood[0])

        # Iron nail heads along the left & right stringer lines (x=11, x=35)
        c.put(11, py + 1, steel[2])
        c.put(35, py + 1, steel[2])
        # Staggered center butt-joint seam on select planks
        if plank_idx in (3, 7, 10, 13):
            jx = 20 + (plank_idx * 3) % 9
            c.vline(jx, py, py + 1, dwood[2])
            c.put(jx - 1, py + 1, steel[2])
            c.put(jx + 1, py + 1, steel[2])

    # 5) South Front 3/4 Apron Thickness & Cross-Joist Beam (x=8..38, y=45..50)
    c.hline(8, 38, 45, cedar[6])  # bright sunlit front nosing of last plank
    c.hline(8, 38, 46, cha[5])    # end-grain plank fascia
    for x in range(8, 39):
        if x in (13, 23, 33):
            c.put(x, 46, dwood[2])  # vertical plank end joints
    c.hline(9, 37, 47, dwood[1])  # overhang shadow under front plank
    c.hline(10, 36, 48, wood[3])  # heavy timber cross-beam header
    c.hline(10, 36, 49, wood[1])
    c.hline(10, 36, 50, dwood[0])

    # South foreground corner pilings rising proudly above pier deck (y=39..56)
    draw_piling(5, 39, 56, 43)
    draw_piling(36, 39, 56, 43)
    # Extra coiled mooring rope loop on front-left piling & deck corner (x=9..13, y=41..44)
    c.line(9, 43, 12, 44, straw[4])
    c.line(10, 44, 13, 44, yel[3])
    c.put(12, 43, yel[4])

    # 6) Warm Pier Lantern on Front-Right Deck & Warm Glow Cast on Planks (x=29..35, y=35..44)
    # Subtle warm golden lantern glow on surrounding cedar planks first!
    for gy in range(38, 45):
        for gx in range(27, 36):
            dist = abs(gx - 32) + abs(gy - 41)
            if dist <= 4 and c.get(gx, gy) != dwood[1]:
                c.put(gx, gy, cha[6] if dist >= 3 else cha[7])
    # Cast-iron & brass storm lantern sitting at (x=30..34, y=35..43)
    c.hline(31, 33, 35, steel[1])   # top ring handle
    c.put(32, 34, steel[4])
    c.hline(30, 34, 36, aka[2])     # brass/iron chimney cap
    c.hline(31, 33, 36, aka[5])
    # Glowing amber glass globe (y=37..41)
    for ly in range(37, 42):
        c.put(30, ly, steel[1])
        c.put(34, ly, steel[0])
        c.put(31, ly, ora[4] if ly in (37, 41) else yel[5])
        c.put(32, ly, yel[5] if ly in (38, 39, 40) else ora[5])
        c.put(33, ly, ora[3] if ly == 41 else yel[4])
    c.put(32, 39, white[6])         # bright lantern wick core!
    c.hline(30, 34, 42, aka[3])     # brass oil font base
    c.hline(30, 34, 43, dwood[0])

    # 7) Woven Wicker Fishing Creel Basket with Leather Strap (x=11..21, y=26..36)
    # Contact shadow on deck
    c.hline(12, 21, 36, dwood[0])
    c.hline(13, 21, 35, dwood[1])
    # Rounded woven willow creel body (x=11..20, y=29..35)
    for cy in range(29, 36):
        x0_b = 12 if cy in (29, 35) else 11
        x1_b = 19 if cy in (29, 35) else 20
        c.put(x0_b, cy, cha[1])
        c.put(x1_b, cy, dwood[0])
        for cx_b in range(x0_b + 1, x1_b):
            weave = (cx_b + cy) % 2 == 0
            if cy == 35:
                col = cha[2]
            elif cx_b <= 14:
                col = straw[4] if weave else cha[6]
            elif cx_b <= 17:
                col = cha[5] if weave else straw[3]
            else:
                col = cha[3] if weave else cha[2]
            c.put(cx_b, cy, col)
    # Hinged wicker creel lid with center fish-drop slot (x=11..20, y=26..29)
    c.hline(12, 19, 26, cha[1])
    c.hline(12, 19, 27, straw[5])
    c.hline(11, 20, 28, cha[6])
    c.put(11, 28, cha[1])
    c.put(20, 28, cha[0])
    c.hline(14, 17, 27, dwood[0])   # dark rectangular fish slot in lid!
    # Red-brown leather shoulder strap & brass buckle draped across creel & planks
    c.line(13, 26, 13, 34, aka[3])
    c.line(18, 26, 18, 34, aka[2])
    c.put(13, 31, yel[5])           # brass buckle glint
    c.put(18, 31, yel[4])
    c.line(10, 33, 12, 36, aka[2])  # leather strap loop resting on deck

    # 8) Propped Segmented Bamboo Fishing Rod, Brass Reel & Floating Red-White Bobber!
    # Rod butt wrapped in red cord resting at (x=15, y=40) -> propped over right edge (36, 28) -> tip (44, 21)
    c.line(15, 41, 35, 29, dwood[1])  # shadow of rod across deck planks
    # Red cord handle grip (x=15..19, y=38..40)
    c.line(15, 40, 19, 38, red[3])
    c.line(15, 39, 18, 37, red[4])
    c.put(14, 40, cha[6])             # cork butt cap
    # Small gleaming brass fishing reel under rod at (x=19..21, y=38..40)
    c.fill_rect(19, 38, 21, 39, yel[4])
    c.put(20, 38, yel[5])
    c.put(21, 39, cha[2])
    # Tapering golden bamboo shaft from (20, 37) out to (44, 21)
    c.line(20, 37, 34, 28, straw[4])
    c.line(20, 36, 33, 28, yel[5])
    c.line(34, 28, 44, 21, yel[4])
    # Dark bamboo joint nodes along shaft
    for nx, ny in ((23, 35), (28, 32), (33, 29), (38, 25), (42, 22)):
        c.put(nx, ny, cha[3])
    c.put(44, 21, yel[5])             # fine bamboo rod tip

    # Taught translucent-blue/silver monofilament fishing line from tip (44, 22) down to bobber (42, 54)
    for ly in range(22, 53):
        lx = 44 - (ly - 22) // 15
        if ly % 2 == 0:
            c.put(lx, ly, cwhite[4] if ly < 40 else glass[5])
    # Classic red-and-white round fishing bobber floating in creek at (x=41..43, y=52..55)!
    c.put(42, 52, red[4])
    c.hline(41, 43, 53, red[3])
    c.put(41, 53, red[5])
    c.hline(41, 43, 54, white[6])
    c.put(43, 54, cwhite[3])
    c.hline(41, 43, 55, glass[2])

    return c


# =============================================================================
# 2. fm-f18-prop-irrigation-flume-h (3x1 = 48x16 px, structure)
#    목재 수로 물길(가로) — raised cedar trough carrying sparkling blue
#    irrigation water on short trestle legs.
# =============================================================================


def build_irrigation_flume_h(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 16)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    stone = pal["stone"]
    moss = pal["moss"]
    steel = pal["steel"]
    glass = pal["glass"]
    blue = pal["blue"]
    teal = pal["teal"]
    cwhite = pal["coolwhite"]
    white = pal["white"]

    # 1) Three Short Cedar Trestle Legs & Stone Pads with Ground Contact Shadow (y=10..15)
    for tx in (7, 23, 39):
        # Ground shadow & flat river stone pad
        draw_ground_shadow(c, tx - 4, tx + 5, 13, 15, pal)
        c.hline(tx - 3, tx + 3, 14, stone[1])
        c.hline(tx - 3, tx + 2, 13, stone[4])
        c.put(tx - 2, 13, stone[5])
        c.put(tx + 3, 13, moss[2])
        # Splayed A-frame cedar trestle legs (y=10..13)
        c.vline(tx - 3, 10, 13, dwood[0])
        c.vline(tx - 2, 10, 13, cedar[5])
        c.vline(tx - 1, 10, 12, wood[3])
        c.hline(tx - 1, tx + 1, 11, wood[2])  # horizontal trestle cross-cleat
        c.hline(tx - 1, tx + 1, 12, dwood[0])
        c.vline(tx + 1, 10, 12, cedar[4])
        c.vline(tx + 2, 10, 13, wood[2])
        c.vline(tx + 3, 10, 13, dwood[0])

    # 2) Raised Horizontal Cedar Trough Spanning Full Width x=0..47 (tile-connectable!)
    # Far north rim (y=1..2)
    c.hline(0, 47, 1, dwood[0])
    for x in range(48):
        c.put(x, 2, cedar[6] if hnoise(x, 2, 202) > 50 else cedar[5])
    # Shaded interior north plank wall just above water surface (y=3)
    for x in range(48):
        c.put(x, 3, moss[2] if (x % 11 in (3, 4)) else wood[2])

    # 3) Sparkling Blue Flowing Irrigation Water Channel (y=3..6, x=0..47)
    for x in range(48):
        hn = hnoise(x, 4, 211)
        # Deep cool water edge along north wall (y=3..4) + bright sky reflection & ripples
        w3 = glass[3] if (x + 2) % 6 != 0 else teal[3]
        w4 = blue[4] if (x % 7 not in (1, 2)) else glass[5]
        w5 = glass[4] if hn < 150 else teal[4]
        w6 = blue[3] if hn < 170 else glass[3]
        c.put(x, 3, w3)
        c.put(x, 4, w4)
        c.put(x, 5, w5)
        c.put(x, 6, w6)

    # Crisp horizontal flow streaks & sparkling white sunlit water crests!
    for sx, sy, wlen, col in (
        (2, 4, 5, cwhite[5]),
        (3, 4, 2, white[6]),
        (11, 5, 6, glass[6]),
        (13, 5, 2, white[6]),
        (19, 4, 5, cwhite[5]),
        (26, 5, 6, glass[6]),
        (28, 5, 2, white[6]),
        (34, 4, 5, cwhite[5]),
        (35, 4, 2, white[6]),
        (42, 5, 5, glass[6]),
    ):
        c.hline(sx, min(47, sx + wlen - 1), sy, col)

    # 4) Near South Rim & 3/4 Cedar Side Plank Facade (y=7..10, x=0..47)
    for x in range(48):
        hn = hnoise(x, 8, 223)
        # Bright sunlit south lip of cedar trough (y=7)
        c.put(x, 7, cedar[6] if hn > 65 else cha[6])
        # Upper front cedar board (y=8)
        c.put(x, 8, cedar[4] if hn > 80 else cha[4])
        # Board seam & damp lower board with subtle mossy patina (y=9)
        if x % 16 in (5, 6) and hn > 90:
            c.put(x, 9, moss[2])
        else:
            c.put(x, 9, wood[3] if hn > 90 else wood[2])
        # Bottom contour of trough box (y=10)
        c.put(x, 10, dwood[0])

    # Vertical plank butt-seams on front wall at x=15, 31
    for jx in (15, 31):
        c.vline(jx, 8, 9, dwood[1])

    # 5) Three Wrought-Iron U-Clamp Tie Brackets & Overhead Spreader Bars (x=7, 23, 39)
    for bx in (7, 23, 39):
        # Overhead iron tie-rod spanning north-to-south across trough top (y=1..7)
        c.put(bx, 1, steel[1])
        c.put(bx + 1, 1, steel[0])
        c.put(bx, 2, steel[5])
        c.put(bx + 1, 2, steel[2])
        # Tie rod crossing above water with tiny dark cast shadow on water at bx+2
        c.vline(bx, 3, 6, steel[4])
        c.put(bx + 1, 4, glass[1])
        c.put(bx + 1, 5, glass[1])
        # Front vertical iron clamping strap & bright bolt rivet (y=7..10)
        c.put(bx, 7, steel[6])
        c.put(bx + 1, 7, steel[3])
        c.vline(bx, 8, 9, steel[4])
        c.vline(bx + 1, 8, 9, steel[1])
        c.put(bx, 8, steel[6])       # iron bolt highlight
        c.hline(bx, bx + 1, 10, steel[0])

    return c


# =============================================================================
# 3. fm-f18-prop-birdbath-sundial (2x2 = 32x32 px, prop)
#    돌 새물통·해시계 — carved sandstone garden birdbath basin paired with a
#    brass gnomon sundial pedestal & flower tuft.
# =============================================================================


def build_birdbath_sundial(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 32)
    stone = pal["stone"]
    kinari = pal["kinari"]
    cream = pal["cream"]
    moss = pal["moss"]
    foliage = pal["foliage"]
    green = pal["green"]
    glass = pal["glass"]
    teal = pal["teal"]
    white = pal["white"]
    yel = pal["yellow"]
    ora = pal["orange"]
    cha = pal["cha"]
    pink = pal["pink"]

    # 1) Grounded Contact Shadow Under Both Pedestals & Flower Tuft (y=24..30)
    draw_ground_shadow(c, 3, 29, 24, 30, pal)

    # 2) Left: Carved Sandstone Garden Birdbath (cx=10, x=2..18, y=4..28)
    # Stepped octagonal sandstone base plinth (x=4..16, y=23..27)
    c.hline(5, 15, 23, stone[1])
    c.hline(5, 15, 24, kinari[4])
    c.put(5, 24, stone[1])
    c.put(15, 24, stone[0])
    c.hline(4, 16, 25, kinari[3])
    c.put(5, 25, cream[5])
    c.put(4, 25, stone[1])
    c.put(16, 25, stone[0])
    c.hline(4, 16, 26, stone[2])
    c.put(6, 26, moss[3])           # mossy garden patina on base!
    c.put(7, 26, moss[2])
    c.hline(4, 16, 27, stone[0])

    # Fluted sandstone baluster column with carved center ring (x=7..13, y=14..23)
    for y in range(14, 24):
        w_half = 3 if y in (14, 18, 19, 23) else 2
        c.put(10 - w_half, y, stone[1])
        c.put(10 + w_half, y, stone[0])
        for dx in range(-w_half + 1, w_half):
            if y == 14:
                col = stone[1]      # crisp dark cast shadow directly under wide basin!
            elif y == 18:
                col = cream[5] if dx <= 0 else kinari[3]  # carved ring collar highlight
            elif dx < 0:
                col = cream[5]
            elif dx == 0:
                col = kinari[4] if y % 2 == 0 else kinari[3]
            else:
                col = stone[3]
            c.put(10 + dx, y, col)

    # Wide scalloped 3/4 sandstone basin (x=2..18, y=4..14)
    c.fill_ellipse(10.0, 9.0, 8.2, 4.6, stone[0])      # outer stone contour
    c.fill_ellipse(10.0, 8.7, 7.3, 3.8, kinari[4])     # carved sandstone rim
    # Sunlit top-left scalloped rim highlights & shaded bottom-right rim bevel
    c.hline(5, 13, 5, cream[6])
    c.hline(3, 6, 7, cream[5])
    for rx in range(5, 16):
        c.put(rx, 12, kinari[3] if rx < 11 else stone[3])
        if 6 <= rx <= 14:
            c.put(rx, 13, stone[2])
    # Sparkling sky-blue birdbath water pool inside basin (x=4..16, y=6..10)
    c.fill_ellipse(10.0, 8.4, 5.6, 2.3, glass[3])
    c.fill_ellipse(10.2, 8.6, 4.5, 1.7, teal[4])
    c.hline(6, 13, 7, glass[2])     # inner north rim shadow on water
    c.hline(7, 11, 8, glass[6])     # shimmering water ripple
    c.put(8, 8, white[6])           # crisp sun glint
    c.put(12, 9, pink[4])           # tiny floating pink garden petal!
    c.put(13, 9, pink[5])

    # 3) Right: Carved Pedestal Sundial with Brass Gnomon (cx=24, x=18..30, y=9..28)
    # Stepped sandstone sundial base & mossy shaft (x=19..29, y=17..28)
    c.hline(19, 29, 26, kinari[3])
    c.put(19, 26, stone[1])
    c.put(29, 26, stone[0])
    c.hline(19, 29, 27, stone[2])
    c.put(26, 27, moss[3])
    c.put(27, 27, moss[2])
    c.hline(19, 29, 28, stone[0])

    for y in range(17, 26):
        wh = 3 if y in (17, 25) else 2
        c.put(24 - wh, y, stone[1])
        c.put(24 + wh, y, stone[0])
        for dx in range(-wh + 1, wh):
            if y == 17:
                col = stone[1]
            elif dx < 0:
                col = cream[5]
            elif dx == 0:
                col = kinari[3]
            else:
                col = stone[3] if y != 22 else moss[2]
            c.put(24 + dx, y, col)

    # Octagonal stone cap + engraved bronze/brass sundial plate (x=18..30, y=11..16)
    c.fill_ellipse(24.0, 14.2, 6.0, 2.8, stone[0])
    c.hline(20, 28, 16, kinari[3])  # stone plinth lip under brass dial
    c.fill_ellipse(24.0, 13.6, 5.0, 2.1, yel[2])
    c.fill_ellipse(24.0, 13.5, 4.2, 1.6, yel[4])
    # Engraved hour tick marks around dial perimeter & diagonal gnomon shadow wedge!
    for tx, ty in ((20, 13), (22, 12), (26, 12), (28, 13), (21, 15), (27, 15)):
        c.put(tx, ty, cha[2])
    c.line(24, 13, 27, 14, cha[1])  # crisp diagonal sundial shadow cast to the right!

    # Gleaming triangular brass gnomon fin rising above dial (x=23..26, y=9..14)
    c.vline(23, 10, 13, cha[1])
    c.vline(24, 9, 13, yel[5])      # sunlit vertical leading edge of brass gnomon
    c.vline(25, 11, 13, ora[4])
    c.put(25, 10, cha[1])
    c.put(26, 12, cha[1])
    c.put(24, 9, white[6])          # bright specular glint at gnomon tip!

    # 4) Lush Blooming Garden Flower Tuft Nestled Between Both Pedestals (x=11..22, y=22..29)
    for fx, fy, frx, fry, fcol in (
        (16.5, 26.5, 5.2, 2.5, foliage[0]),
        (14.5, 25.8, 3.0, 2.0, foliage[2]),
        (18.5, 26.0, 3.2, 2.0, foliage[1]),
        (16.5, 25.0, 3.2, 1.8, foliage[3]),
    ):
        c.fill_ellipse(fx, fy, frx, fry, fcol)
    # Crisp leaf clusters
    for lx, ly, lc in (
        (13, 25, green[3]), (14, 24, foliage[4]), (15, 26, green[4]),
        (17, 24, foliage[4]), (18, 25, green[3]), (20, 26, foliage[3]),
        (12, 27, foliage[3]), (19, 27, green[2]),
    ):
        c.put(lx, ly, lc)
    # Three jewel-like blossoms (pink rosebud, sunny buttercup, white daisy)
    c.put(14, 23, pink[4]); c.put(15, 23, pink[5]); c.put(14, 24, pink[3])
    c.put(17, 23, yel[5]); c.put(18, 23, ora[4])
    c.put(16, 26, white[6]); c.put(17, 26, yel[4])

    return c


# =============================================================================
# 4. fm-f18-prop-flowerpot-bench (3x2 = 48x32 px, prop)
#    테라코타 화분 나무 벤치 — rustic garden potting bench surrounded by
#    terracotta pots, watering can & blooming geraniums.
# =============================================================================


def build_flowerpot_bench(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    soil = pal["soil"]
    straw = pal["straw"]
    aka = pal["aka"]
    red = pal["red"]
    maple = pal["maple"]
    pink = pal["pink"]
    foliage = pal["foliage"]
    green = pal["green"]
    teal = pal["teal"]
    yel = pal["yellow"]
    steel = pal["steel"]
    white = pal["white"]

    # 1) Ground Contact Shadow Across Full Vignette (x=2..46, y=25..30)
    draw_ground_shadow(c, 2, 46, 25, 30, pal)

    def draw_geranium_bush(cx: int, cy: int, spread: int, pink_variant: bool = False) -> None:
        """Lush scalloped geranium foliage cluster topped with bright crimson/coral blooms."""
        c.fill_ellipse(cx, cy, spread + 0.8, 2.6, foliage[0])
        c.fill_ellipse(cx, cy - 0.3, spread, 2.0, foliage[2])
        for dx in range(-spread + 1, spread):
            c.put(cx + dx, cy - 1, green[3] if (dx + cx) % 2 == 0 else foliage[4])
            if abs(dx) < spread - 1:
                c.put(cx + dx, cy, foliage[3] if dx <= 0 else foliage[2])
        # Vivid geranium umbel flower clusters rising above leaves
        b_hi = pink[5] if pink_variant else red[5]
        b_mid = pink[3] if pink_variant else red[3]
        b_sh = pink[1] if pink_variant else maple[2]
        for bx, by in ((cx - 2, cy - 2), (cx + 1, cy - 3), (cx + 2, cy - 1)):
            if abs(bx - cx) <= spread:
                c.put(bx, by - 1, b_hi)
                c.put(bx - 1, by, b_mid)
                c.put(bx, by, red[4] if not pink_variant else pink[4])
                c.put(bx + 1, by, b_sh)

    # 2) Rustic Cedar Potting Bench Backboard Hutch & Upper Ledge (x=10..35, y=3..12)
    # Upright hutch side posts (x=10..11, x=34..35)
    for px in (10, 34):
        c.vline(px, 4, 12, dwood[0])
        c.vline(px + 1, 4, 12, cedar[5] if px == 10 else wood[3])
    # Narrow top hutch shelf (x=9..36, y=3..5)
    c.hline(9, 36, 3, dwood[0])
    c.hline(10, 35, 4, cedar[6])
    c.hline(9, 36, 5, wood[2])
    # Slatted wooden backsplash rails (y=7..8, y=10)
    for ry in (7, 10):
        c.hline(12, 33, ry, cedar[4])
        c.hline(12, 33, ry + 1, wood[2])
    # Tiny clay seedling pots & twine spool on top hutch ledge (y=1..4)
    # Mini pot 1 (x=13..16) with sprout
    c.fill_rect(13, 2, 15, 3, aka[5]); c.put(13, 2, aka[6]); c.put(14, 1, green[4]); c.put(15, 1, foliage[4])
    # Mini pot 2 (x=18..20) with sprout
    c.fill_rect(18, 2, 20, 3, aka[4]); c.put(18, 2, aka[6]); c.put(19, 1, green[5])
    # Hemp twine ball & seed packet at (x=28..32, y=1..3)
    c.fill_rect(29, 2, 31, 3, straw[4]); c.put(29, 2, yel[4])
    # Hanging steel hand-trowel on hutch rail at (x=24..25, y=6..10)
    c.put(24, 6, red[4]); c.put(24, 7, red[3])  # red wooden handle
    c.vline(24, 8, 10, steel[5]); c.put(25, 9, steel[3])

    # 3) Bench Legs & Lower Slatted Pot Storage Rack (x=9..36, y=17..28)
    # Back legs (x=11..12, x=33..34)
    c.fill_rect(11, 18, 12, 26, wood[1])
    c.fill_rect(33, 18, 34, 26, wood[1])
    # Lower slatted shelf (x=11..34, y=22..24)
    c.hline(11, 34, 22, cedar[4])
    c.hline(11, 34, 23, wood[3])
    c.hline(11, 34, 24, dwood[0])
    # Stacked nested terracotta pots & burlap peat bag on lower shelf (y=18..22)
    draw_terracotta_pot(c, 16, 18, 5, 5, pal)
    draw_terracotta_pot(c, 22, 19, 5, 4, pal)
    # Small burlap compost sack under right side (x=26..32, y=19..22)
    c.fill_rect(26, 19, 31, 22, straw[3])
    c.hline(27, 30, 19, straw[5])
    c.vline(26, 19, 22, cha[1])
    c.vline(31, 19, 22, dwood[0])

    # Front cedar bench legs (x=9..11, x=34..36, y=17..28)
    for lx in (9, 34):
        c.vline(lx, 17, 28, dwood[0])
        c.vline(lx + 1, 17, 28, cedar[5])
        c.vline(lx + 2, 17, 28, wood[2])
        c.hline(lx, lx + 2, 28, dwood[0])

    # 4) Wide 3/4 Planked Cedar Tabletop with Potting Soil & Potted Geraniums (x=8..37, y=11..18)
    c.hline(8, 37, 11, dwood[0])
    for y in range(12, 16):
        c.put(8, y, dwood[0])
        c.put(37, y, dwood[0])
        for x in range(9, 37):
            hn = hnoise(x, y, 405)
            if y == 14:
                col = wood[2]       # horizontal plank seam across tabletop
            elif y == 12:
                col = cedar[6] if hn > 70 else cedar[5]
            else:
                col = fwood[4] if hn > 90 else cedar[4]
            c.put(x, y, col)
    # Raised wooden side curbs on tabletop ends
    c.vline(9, 11, 15, cedar[6])
    c.vline(36, 11, 15, cedar[4])
    # Front 3/4 tabletop apron skirt (y=16..17)
    c.hline(8, 37, 16, cedar[5])
    c.put(8, 16, dwood[0]); c.put(37, 16, dwood[0])
    c.hline(9, 36, 17, wood[2])
    c.hline(9, 36, 18, dwood[0])

    # Rich dark potting soil mound & clay pot right on the workbench!
    # Loose soil mound in center of bench (x=19..26, y=12..15)
    c.fill_ellipse(22.5, 14.0, 3.8, 1.5, soil[0])
    c.fill_ellipse(22.5, 13.6, 2.8, 1.1, soil[2])
    c.put(21, 13, soil[3]); c.put(23, 14, soil[1])
    # Blooming red geranium pot on left of tabletop (cx=14, top_y=10)
    draw_terracotta_pot(c, 14, 10, 6, 5, pal)
    draw_geranium_bush(14, 9, 4, pink_variant=False)
    # Blooming coral-pink geranium pot on right of tabletop (cx=31, top_y=10)
    draw_terracotta_pot(c, 31, 10, 6, 5, pal)
    draw_geranium_bush(31, 9, 3, pink_variant=True)

    # 5) Foreground Left: Large Terracotta Planter Overflowing with Red Geraniums (cx=5, y=15..28)
    draw_terracotta_pot(c, 5, 20, 8, 9, pal)
    draw_geranium_bush(5, 18, 4, pink_variant=False)

    # 6) Foreground Right: Painted Sage-Teal Garden Watering Can with Brass Rose & Small Pot (x=37..46, y=18..29)
    # Small empty terracotta pot next to bench leg (cx=38, y=24..28)
    draw_terracotta_pot(c, 38, 24, 5, 5, pal)

    # Classic cylindrical sage-teal watering can (body x=40..45, y=21..28; spout pointing left x=36..40)
    # Arched top carry handle & rear grip handle
    c.hline(41, 44, 18, teal[0])
    c.put(40, 19, teal[3]); c.put(45, 19, teal[2])
    c.put(40, 20, teal[1]); c.put(45, 20, teal[1])
    c.vline(46, 22, 26, teal[2])    # rear D-handle
    c.put(46, 21, teal[0]); c.put(46, 27, teal[0])
    # Can cylindrical body & 3/4 dark opening + sunlit rim (x=40..45, y=20..28)
    c.hline(40, 45, 20, teal[5])
    c.hline(41, 43, 21, teal[0])    # half-covered top opening
    c.hline(43, 45, 21, teal[4])
    for wy in range(22, 29):
        c.put(40, wy, teal[0])
        c.put(45, wy, teal[0])
        if wy == 28:
            c.hline(41, 44, wy, teal[0])
        else:
            c.put(41, wy, teal[5])
            c.put(42, wy, teal[4])
            c.put(43, wy, teal[3])
            c.put(44, wy, teal[1])
    # Angled watering spout & gleaming brass sprinkler rose (x=36..40, y=19..26)
    c.line(40, 26, 37, 21, teal[4])
    c.line(40, 27, 37, 22, teal[1])
    # Brass sprinkler rose head at (x=36..37, y=19..21)
    c.fill_rect(36, 19, 37, 21, yel[4])
    c.put(36, 19, yel[5])
    c.put(35, 19, cha[2])

    return c


# =============================================================================
# 5. fm-f18-prop-tool-rack-boots (2x2 = 32x32 px, prop)
#    농기구 걸이·장화 받침 — timber rack holding pitchfork, hoe & rake with
#    yellow rainboots & straw hat below/beside.
# =============================================================================


def build_tool_rack_boots(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 32)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    straw = pal["straw"]
    yel = pal["yellow"]
    ora = pal["orange"]
    red = pal["red"]
    soil = pal["soil"]
    ink = pal["ink"]
    white = pal["white"]

    # 1) Ground Contact Shadow & Slatted 3/4 Cedar Boot Tray Base (x=3..29, y=22..30)
    draw_ground_shadow(c, 3, 29, 25, 30, pal)

    # Slatted 3/4 wooden duckboard base platform (x=4..27, y=22..28)
    c.hline(5, 26, 22, dwood[0])
    for sy in range(23, 27):
        c.put(4, sy, dwood[0])
        c.put(27, sy, dwood[0])
        for sx in range(5, 27):
            if sy == 25:
                col = dwood[1]      # drainage gap between duckboard slats
            elif sy == 23:
                col = cedar[5] if sx % 4 != 0 else cedar[4]
            else:
                col = fwood[3] if sx % 4 != 0 else wood[3]
            c.put(sx, sy, col)
    # Front 3/4 thickness of boot tray
    c.hline(4, 27, 27, wood[2])
    c.put(5, 27, cedar[4])
    c.hline(4, 27, 28, dwood[0])

    # 2) Sturdy Timber Tool-Rack Uprights & Pegged Crossbars (x=5..26, y=4..26)
    for px in (5, 24):
        c.vline(px, 5, 26, dwood[0])
        c.vline(px + 1, 5, 26, cedar[5])
        c.vline(px + 2, 5, 26, wood[2])
        c.hline(px, px + 2, 4, cedar[6])
    # Upper pegged tool crossbar (y=8..10) & mid brace rail (y=17..18)
    c.hline(5, 26, 8, dwood[0])
    c.hline(6, 25, 9, cedar[5])
    c.hline(6, 25, 10, wood[2])
    c.hline(6, 25, 17, cedar[4])
    c.hline(6, 25, 18, wood[1])

    # 3) Three Crisp Classic Farm Tools Mounted on Rack:
    # (A) Left-Center: 3-Prong Steel Pitchfork (x=10..14, y=3..24)
    c.vline(12, 9, 24, cedar[5])    # ash wood shaft
    c.vline(13, 9, 24, wood[2])
    # Curved steel fork shoulder & 3 gleaming tines pointing up (y=3..9)
    c.hline(10, 14, 8, steel[2])
    c.hline(10, 14, 7, steel[5])
    for tx in (10, 12, 14):
        c.vline(tx, 3, 7, steel[5] if tx < 14 else steel[4])
        c.put(tx, 3, steel[6])      # sharp polished tine tips!
    c.put(12, 9, steel[3])          # iron ferrule socket

    # (B) Center: Forged Garden Hoe (x=16..19, y=4..24)
    c.vline(17, 8, 24, cha[6])      # warm varnished hickory handle
    c.vline(18, 8, 24, cha[3])
    # Rectangular 3/4 angled iron hoe blade at top (x=15..19, y=4..7)
    c.hline(15, 19, 4, steel[1])
    c.hline(15, 19, 5, steel[6])    # gleaming sharpened top bevel!
    c.fill_rect(15, 6, 19, 7, ibushi[4])
    c.vline(15, 5, 7, steel[1])
    c.vline(19, 5, 7, steel[0])
    c.put(17, 8, steel[4])          # gooseneck collar

    # (C) Right: Comb-Toothed Iron Garden Rake (x=20..26, y=4..22)
    c.vline(22, 7, 21, fwood[4])
    c.vline(23, 7, 21, wood[2])
    # Wide horizontal iron rake bar (x=19..26, y=4..7) with distinct comb teeth!
    c.hline(19, 26, 4, steel[1])
    c.hline(19, 26, 5, steel[6])
    for rx in range(19, 27):
        if rx % 2 == 1:
            c.vline(rx, 6, 7, steel[4])
        else:
            c.put(rx, 6, steel[1])

    # 4) Woven Straw Sun Hat Hung on Left Post Finial / Lower Left Hook!
    # Prompt says: "with yellow rainboots & straw hat below" -> let's place the woven straw sun hat
    # resting tilted at the lower-left of the rack/boot-tray (x=3..12, y=18..26) so BOTH boots and straw hat sit clearly below!
    # Also hang a small coiled garden twine loop on the top-left post peg (x=5..8, y=5..9) for upper balance!
    c.line(5, 6, 4, 9, straw[4])
    c.put(4, 10, yel[4])

    # Woven golden straw sun hat propped against left post on the boot rack (x=3..12, y=18..26)
    c.fill_ellipse(7.5, 22.5, 4.8, 3.4, cha[1])     # straw brim dark contour
    c.fill_ellipse(7.5, 22.3, 4.0, 2.7, straw[4])   # sunlit woven straw brim
    c.hline(5, 10, 20, yel[5])                      # top brim highlight
    # Red ribbon hatband & rounded straw crown (x=5..10, y=20..24)
    c.fill_ellipse(7.5, 21.8, 2.4, 1.8, red[3])     # red ribbon band
    c.fill_ellipse(7.5, 21.4, 1.9, 1.3, straw[5])   # straw crown dome
    c.put(7, 21, yel[5])
    c.put(10, 23, red[4])                           # ribbon tail

    # 5) Pair of Glossy Sunny-Yellow Rainboots on Right of Boot Tray (x=15..25, y=19..27)
    # Left boot (x=15..19, y=19..27) & Right boot (x=20..24, y=19..27)
    for bx in (15, 20):
        # Dark rubber cuff opening at top (y=19..20)
        c.hline(bx, bx + 3, 19, ink[0])
        c.hline(bx + 1, bx + 2, 20, ink[1])
        c.put(bx, 20, yel[4]); c.put(bx + 3, 20, cha[4])
        # Glossy yellow boot shaft (y=21..24)
        for by in range(21, 25):
            c.put(bx, by, cha[1])
            c.put(bx + 1, by, yel[5])       # bright yellow highlight
            c.put(bx + 2, by, yel[4])
            c.put(bx + 3, by, ora[3])
        c.put(bx + 1, 22, white[6])         # crisp rubber gloss glint!
        # Rounded boot toe extending 1px forward-left/right (x=bx..bx+4, y=24..26)
        c.hline(bx, bx + 4, 25, yel[4])
        c.put(bx + 1, 25, yel[5])
        c.put(bx + 4, 25, ora[3])
        c.put(bx, 25, cha[1])
        # Thick lugged dark rubber sole (y=26)
        c.hline(bx, bx + 4, 26, soil[0])
        c.put(bx + 2, 26, soil[2])

    return c


# =============================================================================
# 6. fm-f18-prop-grain-sack-stack (2x2 = 32x32 px, prop)
#    밀가루·씨앗 마대 더미 — 4 plump tied burlap grain sacks on a wooden pallet
#    with brass scoop.
# =============================================================================


def build_grain_sack_stack(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 32)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    straw = pal["straw"]
    cha = pal["cha"]
    earth = pal["earth"]
    kinari = pal["kinari"]
    yel = pal["yellow"]
    ora = pal["orange"]
    aka = pal["aka"]
    red = pal["red"]
    green = pal["green"]
    white = pal["white"]

    # 1) Ground Contact Shadow & 3/4 Slatted Wooden Pallet (x=2..29, y=22..30)
    draw_ground_shadow(c, 2, 30, 25, 30, pal)

    # Pallet top deck slats visible around sack bases (x=3..28, y=22..25)
    c.hline(3, 28, 22, dwood[0])
    for py in range(23, 26):
        c.put(2, py, dwood[0])
        c.put(29, py, dwood[0])
        for px in range(3, 29):
            c.put(px, py, cedar[5] if (px + py) % 3 != 0 else cedar[4])
    # Pallet front 3/4 runner blocks & dark fork-lift openings (y=26..28)
    c.hline(2, 29, 26, cedar[4])
    c.hline(2, 29, 28, dwood[0])
    for px in range(2, 30):
        if px in (2, 29):
            c.put(px, 27, dwood[0])
        elif px in (3, 4, 5, 14, 15, 16, 25, 26, 27, 28):
            # Solid oak pallet stringer blocks
            c.put(px, 27, cedar[5] if px in (3, 14, 25) else wood[3])
        else:
            # Dark fork tunnel slots!
            c.put(px, 27, dwood[0])

    def draw_plump_sack_body(
        cx: float, cy: float, rx: float, ry: float, warm_shift: bool = False, seed: int = 1
    ) -> None:
        x0, x1 = int(cx - rx - 1), int(cx + rx + 1)
        y0, y1 = int(cy - ry - 1), int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    if d2 >= 0.78:
                        col = cha[1] if nx > 0 or ny > 0.2 else straw[1]
                    else:
                        weave = (x + y) % 2 == 0
                        light = -0.55 * nx - 0.45 * ny
                        if warm_shift:
                            if light > 0.22:
                                col = cha[7] if weave else straw[5]
                            elif light > -0.15:
                                col = cha[6] if weave else straw[4]
                            else:
                                col = cha[4] if weave else straw[2]
                        else:
                            if light > 0.22:
                                col = straw[5] if weave else kinari[4]
                            elif light > -0.15:
                                col = straw[4] if weave else straw[3]
                            else:
                                col = straw[2] if weave else earth[2]
                    c.put(x, y, col)

    # 2) Sack 1 (Back-Left): Tall Plump Tied Flour Sack (cx=10, cy=14, rx=5.5, ry=6.8)
    draw_plump_sack_body(10.0, 14.2, 5.4, 6.6, warm_shift=False, seed=11)
    # Cinched red twine neck at y=7..8 + flared burlap ears at y=4..6!
    c.hline(8, 12, 7, red[3]); c.put(9, 7, red[5]); c.put(12, 7, red[1])
    c.hline(7, 13, 5, straw[4]); c.put(7, 4, straw[5]); c.put(13, 4, straw[3])
    c.hline(8, 12, 6, straw[3]); c.put(10, 5, straw[1])  # crease in top ruffle
    c.put(6, 5, cha[1]); c.put(14, 5, cha[1]); c.hline(8, 12, 4, cha[1])
    # Clean farm stripe band across belly (NO text — simple red/green woven sack band)
    c.hline(6, 13, 12, red[3]); c.hline(7, 12, 13, green[3])

    # 3) Sack 2 (Back-Right): Open Rolled-Cuff Golden Grain Sack + Gleaming Brass Scoop!
    draw_plump_sack_body(21.0, 14.5, 5.6, 6.4, warm_shift=True, seed=22)
    # Rolled burlap cuff rim around open mouth (x=16..26, y=7..11)
    c.fill_ellipse(21.0, 9.0, 5.2, 2.5, cha[1])
    c.fill_ellipse(21.0, 9.0, 4.4, 1.9, straw[4])
    # Mound of golden wheat grain brimming inside open sack (x=17..25, y=7..10)!
    c.fill_ellipse(21.0, 8.6, 3.6, 1.5, yel[4])
    c.hline(19, 23, 8, yel[5])
    c.put(20, 9, ora[4]); c.put(22, 9, yel[3])
    # Polished Brass Grain Scoop nestled diagonally into the golden grain (x=20..27, y=4..9)!
    c.line(25, 5, 27, 4, aka[2])    # turned wooden handle
    c.put(26, 4, aka[5])
    # Curved brass scoop bowl (x=20..25, y=5..9)
    c.fill_rect(21, 6, 24, 8, yel[4])
    c.hline(21, 24, 5, cha[1])
    c.hline(21, 24, 6, yel[5])
    c.put(22, 6, white[6])          # bright brass specular highlight!
    c.put(20, 7, yel[3]); c.put(20, 8, ora[3])
    c.hline(21, 24, 8, ora[3])
    c.put(25, 7, cha[1])

    # 4) Sack 3 (Front-Left): Plump Horizontal Seed Sack Lying on Pallet (cx=9.5, cy=20.2)
    draw_plump_sack_body(9.5, 20.2, 6.2, 4.4, warm_shift=True, seed=33)
    # Tied left corner ear knot at (x=3..5, y=18..21)
    c.vline(5, 18, 21, red[3])      # twine tie
    c.fill_rect(3, 18, 4, 20, straw[4])
    c.put(3, 18, cha[7]); c.put(2, 19, cha[1]); c.put(3, 21, cha[1])
    #Diagonal belly crease line
    c.line(8, 19, 12, 21, straw[2])

    # 5) Sack 4 (Front-Right): Plump Leaning Grain Sack with Stitched Patch (cx=20.5, cy=20.0)
    draw_plump_sack_body(20.5, 20.0, 5.6, 4.8, warm_shift=False, seed=44)
    # Top tied neck & ears at (x=19..23, y=13..16)
    c.hline(19, 22, 15, yel[3])     # hemp cord tie
    c.hline(19, 22, 14, straw[5])
    c.put(18, 14, cha[1]); c.put(23, 14, cha[1]); c.hline(19, 22, 13, cha[1])
    # Cute stitched orange-tan square patch on front-right sack (x=20..23, y=19..21)
    c.fill_rect(20, 19, 22, 21, ora[4])
    c.put(20, 19, ora[5]); c.put(22, 21, ora[2])

    # Spilled golden grain kernels on pallet corner (x=14..17, y=24..25)
    c.put(14, 25, yel[5]); c.put(15, 24, yel[4]); c.put(16, 25, yel[5])

    return c


# =============================================================================
# 7. fm-f18-prop-farm-bell-post (1x3 = 16x48 px, prop)
#    무쇠 농장 종 기둥 — tall cedar post with wrought-iron bracket,
#    cast-iron dinner bell & pull rope.
# =============================================================================


def build_farm_bell_post(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(16, 48)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    aka = pal["aka"]
    stone = pal["stone"]
    moss = pal["moss"]
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    kuro = pal["kuro"]
    straw = pal["straw"]
    yel = pal["yellow"]
    white = pal["white"]

    # 1) Ground Contact Shadow & Mossy Carved Stone Plinth Collar (x=1..14, y=38..46)
    draw_ground_shadow(c, 1, 14, 42, 46, pal)

    # Stepped river-stone footing collar around post base (x=1..10, y=38..44)
    c.hline(2, 9, 38, stone[1])
    c.hline(2, 9, 39, stone[5])
    c.put(2, 39, stone[6]); c.put(9, 39, stone[2])
    for sy in range(40, 44):
        c.put(1, sy, stone[0])
        c.put(10, sy, stone[0])
        for sx in range(2, 10):
            if sy == 43:
                col = stone[1]
            elif sx in (7, 8) and sy >= 41:
                col = moss[3] if sy == 41 else moss[2]
            elif sx <= 4:
                col = stone[5] if sy == 40 else stone[4]
            else:
                col = stone[3] if sx <= 7 else stone[2]
            c.put(sx, sy, col)
    c.hline(2, 9, 44, stone[0])

    # 2) Tall 3/4 Chamfered Cedar Post & Copper Cap Finial (x=3..8, y=2..40)
    # Pyramid copper/terracotta weather cap & finial ball (x=2..9, y=2..6)
    c.hline(5, 6, 2, aka[6])
    c.hline(4, 7, 3, aka[5]); c.put(4, 3, aka[7])
    c.hline(3, 8, 4, aka[4]); c.put(3, 4, aka[6]); c.put(8, 4, aka[1])
    c.hline(2, 9, 5, aka[2]); c.put(2, 5, aka[0]); c.put(9, 5, aka[0])
    c.hline(3, 8, 6, dwood[0])      # crisp eave shadow under post cap

    # Cedar post shaft (x=3..8, y=7..40)
    for y in range(7, 41):
        hn = hnoise(5, y, 707)
        c.put(3, y, dwood[0])
        c.put(4, y, cedar[6] if hn > 70 else cedar[5])  # sunlit left bevel
        c.put(5, y, cedar[5] if hn > 100 else cha[5])   # warm front grain
        c.put(6, y, cedar[3] if y != 24 else wood[1])   # subtle wood knot at y=24
        c.put(7, y, wood[2])                            # shaded right face
        c.put(8, y, dwood[0])
    # Iron base strap & bolts clamping post into stone plinth (y=36..38)
    c.hline(3, 8, 37, steel[3])
    c.put(4, 37, steel[6]); c.put(7, 37, steel[1])

    # 3) Ornate Wrought-Iron Scroll Bracket & Yoke (x=8..15, y=8..18)
    # Horizontal top iron arm extending right (x=8..14, y=8..9)
    c.hline(8, 14, 8, steel[5])
    c.hline(8, 14, 9, kuro[1])
    c.put(14, 7, steel[4])          # decorative upward scroll curl at tip!
    c.put(15, 8, steel[2])
    # Graceful curved S-scroll iron under-brace (x=8..12, y=10..16)
    c.line(8, 15, 11, 10, steel[3])
    c.line(8, 16, 11, 11, kuro[0])
    c.put(9, 13, steel[5])
    # Iron mounting plate & bolts on cedar post (x=7..8, y=8..17)
    c.vline(8, 8, 17, kuro[1])
    c.put(8, 9, steel[6]); c.put(8, 16, steel[5])

    # 4) Cast-Iron Farm Dinner Bell & Clapper (x=8..15, y=10..22)
    # Bell yoke & rocker arm at (x=10..15, y=10..13)
    c.hline(10, 13, 11, steel[4])
    c.put(14, 11, steel[5])         # rocker lever arm to the right for pull rope!
    c.put(15, 12, steel[3])
    # Sculpted flared cast-iron bell dome (cx=11.5, y=12..20)
    # Crown (y=12..13)
    c.hline(10, 13, 12, kuro[0])
    c.hline(10, 13, 13, ibushi[5]); c.put(10, 13, steel[6]); c.put(13, 13, kuro[1])
    # Waist (y=14..16)
    for by in range(14, 17):
        c.put(9, by, kuro[0])
        c.put(10, by, steel[6] if by == 15 else ibushi[6])  # bright metallic vertical highlight!
        c.put(11, by, ibushi[4])
        c.put(12, by, ibushi[2])
        c.put(13, by, kuro[1])
        c.put(14, by, kuro[0])
    # Flared sound bow & wide bell lip (x=8..15, y=17..19)
    c.hline(9, 14, 17, ibushi[3]); c.put(10, 17, steel[6]); c.put(8, 17, kuro[0]); c.put(15, 17, kuro[0])
    c.hline(8, 15, 18, ibushi[5]); c.put(9, 18, white[6]); c.put(8, 18, kuro[1]); c.put(15, 18, kuro[0])
    # Dark concave bell underside & gleaming iron clapper ball (y=19..21)!
    c.hline(8, 15, 19, kuro[0])
    c.put(11, 20, steel[6])         # clapper ball highlight
    c.put(12, 20, ibushi[3])
    c.hline(11, 12, 21, kuro[0])

    # 5) Twisted Hemp Pull Rope & Wooden Grip Toggle Hanging Down (x=12..15, y=13..37)
    # Rope drops from rocker lever (14, 12) gently inward to x=12..13
    c.put(14, 13, straw[4])
    c.put(14, 14, yel[4])
    for ry in range(15, 34):
        rx = 13 if ry < 22 else 12
        # Twisted rope strand shading + dark outline pixel on shadow side when clear of bell
        if ry >= 21:
            c.put_if_empty(rx + 1, ry, cha[1])
        c.put(rx, ry, yel[4] if ry % 2 == 0 else straw[3])
    # Turned red-cedar pull handle toggle & knotted tassel at bottom (x=11..13, y=33..37)
    c.hline(11, 13, 34, aka[5]); c.put(11, 34, aka[6])
    c.hline(11, 13, 35, aka[3])
    c.put(12, 36, yel[5])           # rope knot tassel below wooden grip
    c.put(12, 37, straw[3])

    return c


# =============================================================================
# 8. fm-f18-prop-picnic-umbrella-table (3x3 = 48x48 px, prop)
#    시골 파라솔 피크닉 테이블 — A-frame timber picnic table shaded by a
#    red-and-cream striped garden umbrella with picnic basket.
# =============================================================================


def build_picnic_umbrella_table(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 48)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    straw = pal["straw"]
    red = pal["red"]
    maple = pal["maple"]
    cream = pal["cream"]
    kinari = pal["kinari"]
    yel = pal["yellow"]
    green = pal["green"]
    white = pal["white"]

    # 1) Wide Grounded Contact Shadow Under Picnic Table & Umbrella Shade (x=4..44, y=38..45)
    draw_ground_shadow(c, 4, 44, 38, 45, pal)

    # 2) A-Frame Timber Picnic Table (x=4..43, y=24..43)
    # Far bench peeking behind tabletop (x=9..38, y=24..26)
    c.hline(9, 38, 24, dwood[0])
    c.hline(10, 37, 25, cedar[4])
    c.hline(10, 37, 26, wood[1])

    # Back A-frame legs & under-table shadow (y=31..41)
    c.line(15, 31, 11, 41, wood[1])
    c.line(16, 31, 12, 41, dwood[0])
    c.line(31, 31, 35, 41, wood[1])
    c.line(32, 31, 36, 41, dwood[0])
    # Center umbrella pole lower section under table (x=23..24, y=33..42)
    c.vline(23, 33, 42, cedar[3])
    c.vline(24, 33, 42, dwood[1])

    # 3/4 Planked Cedar Tabletop (x=7..40, y=26..33)
    c.hline(7, 40, 26, dwood[0])
    for ty in range(27, 33):
        c.put(7, ty, dwood[0])
        c.put(40, ty, dwood[0])
        for tx in range(8, 40):
            # Subtle cool-warm umbrella cast shadow in center (x=15..32) vs sunlit plank ends!
            shaded = (15 <= tx <= 31) and (ty <= 31)
            if ty in (29, 31):
                col = dwood[2] if shaded else wood[2]  # plank grooves
            elif shaded:
                col = cedar[3] if (tx + ty) % 3 != 0 else cedar[2]
            else:
                col = cedar[6] if ty == 27 else (cedar[5] if tx < 24 else fwood[4])
            c.put(tx, ty, col)
    # Tabletop front 3/4 fascia edge (y=33..34)
    c.hline(7, 40, 33, cedar[4])
    c.hline(8, 39, 34, dwood[0])

    # Center umbrella pole rising from tabletop hole (x=23..24, y=20..30)
    c.vline(23, 20, 30, cedar[5])
    c.vline(24, 20, 30, wood[2])
    c.hline(22, 25, 30, dwood[1])   # pole collar ring on tabletop

    # Wicker Picnic Basket, Red-Gingham Cloth & Glossy Red Apple on Right Tabletop (x=28..38, y=23..31)
    # Red-and-white gingham picnic napkin draped under basket (x=26..38, y=28..33)
    for ny in range(28, 34):
        for nx in range(26, 38):
            if ny <= 32 or (28 <= nx <= 35):
                chk = (nx + ny) % 2 == 0
                c.put(nx, ny, white[6] if chk else red[4])
    # Glossy red apple resting on napkin at (x=26..28, y=27..29)
    c.fill_rect(26, 27, 28, 29, red[3])
    c.put(26, 27, red[5]); c.put(27, 26, green[4])
    # Woven willow picnic hamper (x=30..38, y=23..30)
    c.hline(30, 38, 30, dwood[0])
    for by in range(25, 30):
        c.put(30, by, cha[1]); c.put(38, by, dwood[0])
        for bx in range(31, 38):
            wv = (bx + by) % 2 == 0
            c.put(bx, by, straw[4] if (wv and bx <= 34) else (cha[6] if bx <= 34 else cha[4]))
    # Split double-hinged wicker lid & arched handle (y=22..25)
    c.hline(30, 38, 24, cha[7]); c.put(34, 24, cha[2]); c.put(30, 24, cha[1]); c.put(38, 24, cha[1])
    c.hline(33, 35, 22, cha[1])
    c.put(33, 23, cha[6]); c.put(35, 23, cha[4])

    # Diagonal Front A-Frame Legs & Horizontal Cross-Brace (Left x=8..16, Right x=31..39, y=32..43)
    # Cross-beams connecting front & back legs (y=36..37)
    c.hline(7, 16, 36, wood[3]); c.hline(7, 16, 37, dwood[0])
    c.hline(31, 40, 36, wood[3]); c.hline(31, 40, 37, dwood[0])

    # Foreground Full-Width Sunlit Bench Seat (x=4..43, y=35..39)
    c.hline(4, 43, 35, dwood[0])
    for tx in range(5, 43):
        c.put(tx, 36, cedar[6] if tx < 32 else cedar[5])
        c.put(tx, 37, fwood[4] if tx % 5 != 0 else cedar[4])
    c.put(4, 36, dwood[0]); c.put(43, 36, dwood[0])
    c.put(4, 37, dwood[0]); c.put(43, 37, dwood[0])
    c.hline(4, 43, 38, wood[2])
    c.hline(5, 42, 39, dwood[0])

    # Sturdy splayed A-frame legs emerging below front bench to ground (y=38..43)
    for lx_top, lx_bot in ((11, 8), (36, 39)):
        step = -1 if lx_bot < lx_top else 1
        for i, ly in enumerate(range(38, 44)):
            lx = lx_top + (i * step) // 2
            c.put(lx - 1, ly, dwood[0])
            c.put(lx, ly, cedar[5])
            c.put(lx + 1, ly, wood[3])
            c.put(lx + 2, ly, dwood[0])

    # 3) Iconic Red-and-Cream Striped 8-Gore 3/4 Octagonal Garden Umbrella (x=3..44, y=2..22)
    apex_x, apex_y = 23.5, 4.5
    cx_u, cy_u = 23.5, 11.8
    rx_u, ry_u = 20.2, 7.6

    # Umbrella canopy dome (y=4..19) partitioned into 8 radial gores around apex!
    for y in range(4, 20):
        for x in range(3, 45):
            nx = (x - cx_u) / rx_u
            ny = (y - cy_u) / ry_u
            # Slight octagonal facet modulation so ribs look taut like real fabric!
            ang_c = math.atan2(ny, nx)
            oct_mod = 0.96 + 0.04 * math.cos(8.0 * ang_c)
            d2 = (nx * nx + ny * ny) / (oct_mod * oct_mod)
            if d2 <= 1.0:
                # Radial gore index from apex (23.5, 5.5)
                ang = math.atan2((y - 5.8) * 1.65, x - apex_x)
                sector = int(math.floor((ang + math.pi) / (math.pi / 4.0))) % 8
                is_red = (sector % 2 == 0)
                # Directional sunlight: top-left bright, bottom-right shaded
                illum = -0.55 * nx - 0.50 * ny
                if d2 >= 0.88:
                    col = maple[0] if is_red else cream[0]
                elif is_red:
                    if illum > 0.25:
                        col = red[5]
                    elif illum > -0.05:
                        col = red[4]
                    elif illum > -0.32:
                        col = red[3]
                    else:
                        col = maple[2]
                else:
                    if illum > 0.25:
                        col = white[6]
                    elif illum > -0.05:
                        col = cream[6]
                    elif illum > -0.32:
                        col = cream[5]
                    else:
                        col = kinari[3]
                c.put(x, y, col)

    # Scalloped Hanging Front Valance Fringe Along Southern Canopy Rim (x=4..43, y=15..21)
    for x in range(4, 44):
        nx = (x - cx_u) / rx_u
        if abs(nx) <= 0.97:
            y_rim = int(round(cy_u + ry_u * math.sqrt(max(0.0, 1.0 - nx * nx))))
            # Scallop wave every 5px
            scallop = 1 if ((x - 4) % 5 in (1, 2, 3)) else 0
            ang = math.atan2((y_rim - 5.8) * 1.65, x - apex_x)
            sector = int(math.floor((ang + math.pi) / (math.pi / 4.0))) % 8
            is_red = (sector % 2 == 0)
            # Crisp cream piping line along top of valance + 2..3px hanging flap
            c.put(x, y_rim - 1, cream[6] if is_red else red[4])
            for vy in range(y_rim, y_rim + 2 + scallop):
                if vy == y_rim + 1 + scallop:
                    c.put(x, vy, maple[0] if is_red else cream[0])
                else:
                    c.put(x, vy, (red[3] if x < 24 else red[2]) if is_red else (cream[5] if x < 24 else kinari[3]))

    # Turned wooden finial acorn at umbrella apex (x=22..25, y=2..5)
    c.hline(23, 24, 2, cha[1])
    c.hline(23, 24, 3, cha[7])
    c.hline(22, 25, 4, cha[5]); c.put(22, 4, cha[7]); c.put(25, 4, cha[2])
    c.hline(23, 24, 5, yel[5])      # brass collar ring at apex

    return c


# =============================================================================
# 9. fm-f18-prop-quilt-clothesline (3x2 = 48x32 px, prop)
#    패치워크 이불 빨랫줄 — twin wooden T-posts strung with a colorful
#    patchwork country quilt fluttering in the breeze & wicker laundry basket.
# =============================================================================


def build_quilt_clothesline(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    straw = pal["straw"]
    yel = pal["yellow"]
    red = pal["red"]
    maple = pal["maple"]
    blue = pal["blue"]
    teal = pal["teal"]
    green = pal["green"]
    pink = pal["pink"]
    cream = pal["cream"]
    cwhite = pal["coolwhite"]
    white = pal["white"]
    moss = pal["moss"]
    foliage = pal["foliage"]

    # 1) Ground Shadows Under Both T-Posts, Billowing Quilt Shade & Wicker Basket
    draw_ground_shadow(c, 2, 10, 26, 30, pal)
    draw_ground_shadow(c, 12, 34, 26, 29, pal)
    draw_ground_shadow(c, 28, 45, 25, 30, pal)

    # 2) Twin Cedar T-Posts (Left cx=5, Right cx=42) with 3/4 Angled Cross-Arms (y=2..28)
    for px in (5, 41):
        # Vertical timber post (px..px+2, y=4..28)
        c.vline(px, 4, 28, dwood[0])
        c.vline(px + 1, 4, 28, cedar[5])
        c.vline(px + 2, 4, 28, wood[2])
        c.hline(px, px + 2, 28, dwood[0])
        # Moss & grass tuft around post base (y=26..28)
        c.put(px - 1, 27, foliage[3]); c.put(px + 3, 27, moss[3])
        c.put(px - 1, 28, moss[1]); c.put(px + 3, 28, moss[1])
        # 3/4 angled top T-crossbar (slanted from top-left (px-3, 3) to bottom-right (px+4, 6))
        c.line(px - 3, 3, px + 4, 6, cedar[6])
        c.line(px - 3, 4, px + 4, 7, wood[3])
        c.line(px - 3, 2, px + 4, 5, dwood[0])
        c.put(px - 4, 3, dwood[0]); c.put(px + 5, 6, dwood[0])
        # Diagonal knee brace supporting T-arm
        c.line(px - 2, 5, px, 8, wood[3])
        c.line(px + 3, 7, px + 2, 10, wood[2])

    # 3) Back & Front Clothesline Ropes Strung Between T-Posts!
    # Back secondary line (y=4..5) with a small fluttering white hand-towel on far left (x=7..10, y=5..11)
    for rx in range(3, 40):
        ry_b = 4 + (1 if 14 <= rx <= 30 else 0)
        c.put(rx, ry_b, straw[3])
    # Main front taut hemp clothesline (from (8, 6) to (44, 6) with slight catenary sag to y=7)
    def rope_y(x: int) -> int:
        return 7 if 15 <= x <= 35 else 6

    for rx in range(8, 45):
        c.put(rx, rope_y(rx), straw[5] if rx % 2 == 0 else yel[4])

    # 4) Colorful Country Patchwork Quilt Fluttering in the Breeze (x=10..36, y=6..24)!
    # Quilt hangs from rope at x=10..35, billowing gently right & forward in an S-wave at bottom!
    # 5 columns x 3 rows of vibrant country quilt blocks (red, gold, sky-blue, sage-teal, cream, pink)
    block_ramps = [
        [pal["red"], pal["cream"], pal["blue"], pal["yellow"], pal["pink"]],
        [pal["yellow"], pal["teal"], pal["red"], pal["cream"], pal["blue"]],
        [pal["blue"], pal["pink"], pal["yellow"], pal["red"], pal["teal"]],
    ]

    for col_x in range(10, 36):
        u = (col_x - 10) / 25.0
        y_top = rope_y(col_x)
        # Billowing breeze wave: bottom hem waves from y=22..24 and shifts 1..2px right near bottom!
        wave = int(round(1.4 * math.sin(u * math.pi * 2.2 - 0.4)))
        y_bot = 22 + (1 if wave >= 0 else 0) + (1 if 0.35 <= u <= 0.72 else 0)

        for y in range(y_top, y_bot + 1):
            v = (y - y_top) / max(1.0, (y_bot - y_top))
            # Wind billow horizontal offset (bottom swings gently to the right!)
            wind_dx = int(round(v * v * (1.8 + 0.8 * math.sin(u * math.pi * 2.0))))
            px = col_x + wind_dx

            # Crimson quilted border binding around all 4 edges of the quilt!
            is_top_edge = (y == y_top)
            is_bot_edge = (y == y_bot)
            is_left_edge = (col_x == 10)
            is_right_edge = (col_x == 35)

            if is_left_edge or is_right_edge or is_bot_edge:
                if is_bot_edge:
                    c.put(px, y, maple[1])
                    # Peek of light sky-blue quilt backing curl along lifted wave crest!
                    if wave < 0 and 12 <= col_x <= 33:
                        c.put(px, y + 1, blue[4])
                        c.put(px, y + 2, blue[1])
                else:
                    c.put(px, y, red[1] if is_right_edge else red[2])
            elif is_top_edge:
                c.put(px, y, red[4])
            elif col_x == 11 or col_x == 34 or y == y_top + 1 or y == y_bot - 1:
                # Inner 1px red quilted border frame
                c.put(px, y, red[4] if (col_x < 26 and y < y_bot - 1) else red[2])
            else:
                # Interior 5x3 patchwork blocks (each ~4.6px wide x ~4.5px tall)
                bx_idx = min(4, (col_x - 12) * 5 // 22)
                by_idx = min(2, (y - (y_top + 2)) * 3 // max(3, (y_bot - y_top - 3)))
                lx_in = (col_x - 12) % 4
                ly_in = (y - (y_top + 2)) % 4

                ramp = block_ramps[by_idx][bx_idx]
                # Half-square triangle / star motif inside alternate quilt blocks!
                if (bx_idx + by_idx) % 2 == 1 and (lx_in + ly_in >= 4):
                    ramp = pal["cream"] if ramp is not pal["cream"] else pal["pink"]

                # Cloth fold lighting from breeze ripple
                fold_shade = 0
                if col_x in (17, 18, 28, 29):
                    fold_shade = -1
                elif col_x in (14, 15, 23, 24):
                    fold_shade = 1

                hi_i = min(len(ramp) - 1, 5 + fold_shade)
                mid_i = max(1, min(len(ramp) - 1, 4 + fold_shade))
                # Subtle quilted stitch dimple at block seam
                if lx_in == 0 or ly_in == 0:
                    col = ramp[max(1, mid_i - 1)]
                else:
                    col = ramp[hi_i] if (lx_in + ly_in) <= 2 else ramp[mid_i]
                c.put(px, y, col)

    # Four wooden clothespins clipping quilt along top rope (x=11, 18, 26, 34)
    for cpx in (11, 18, 26, 34):
        cpy = rope_y(cpx)
        c.vline(cpx, cpy - 2, cpy + 1, cha[7] if cpx < 28 else cha[6])
        c.put(cpx + 1, cpy - 1, cha[2])

    # 5) Woven Wicker Laundry Basket Filled with Folded Linens Below Right (x=29..40, y=19..29)
    # Folded crisp white & pink laundry mound peeking out of basket top (x=30..39, y=18..22)
    c.fill_ellipse(34.5, 20.5, 4.5, 2.2, cwhite[1])
    c.fill_ellipse(34.2, 20.3, 3.8, 1.6, white[6])
    c.hline(34, 38, 20, pink[4]); c.put(35, 19, pink[5])  # folded pink gingham towel on top
    c.hline(31, 34, 21, cwhite[4])

    # Oval woven willow laundry basket body (x=29..40, y=21..28)
    c.hline(29, 40, 21, cha[1])
    c.hline(29, 40, 22, straw[5]); c.put(29, 22, cha[1]); c.put(40, 22, cha[0])
    # Side carry handles at x=29, 40
    c.put(29, 21, straw[5]); c.put(40, 21, cha[5])
    for by in range(23, 29):
        x0_b = 30 if by >= 27 else 29
        x1_b = 39 if by >= 27 else 40
        c.put(x0_b, by, cha[1])
        c.put(x1_b, by, dwood[0])
        for bx in range(x0_b + 1, x1_b):
            if by == 28:
                col = dwood[0]
            else:
                wv = (bx + by) % 2 == 0
                if bx <= 33:
                    col = straw[4] if wv else cha[6]
                elif bx <= 36:
                    col = cha[5] if wv else straw[3]
                else:
                    col = cha[3] if wv else cha[2]
            c.put(bx, by, col)

    return c


# =============================================================================
# 10. fm-f18-prop-autumn-scarecrow (2x3 = 32x48 px, prop)
#     가을 마녀모자 허수아비 — crooked wood cross-post scarecrow in patched
#     plaid coat, pointed harvest hat & jack-o'-lantern base.
# =============================================================================


def build_autumn_scarecrow(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 48)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    soil = pal["soil"]
    straw = pal["straw"]
    kinari = pal["kinari"]
    yel = pal["yellow"]
    ora = pal["orange"]
    aka = pal["aka"]
    maple = pal["maple"]
    red = pal["red"]
    blue = pal["blue"]
    navy = pal["navy"]
    kuro = pal["kuro"]
    green = pal["green"]
    foliage = pal["foliage"]
    cream = pal["cream"]
    white = pal["white"]
    ink = pal["ink"]

    # 1) Grounded Contact Shadow & Harvest Soil Mound with Fallen Maple Leaves (x=4..28, y=40..46)
    draw_ground_shadow(c, 4, 28, 41, 46, pal)
    c.fill_ellipse(15.0, 42.5, 8.5, 2.6, soil[0])
    c.fill_ellipse(14.5, 42.0, 6.8, 2.0, soil[2])
    c.hline(10, 17, 41, soil[3])
    # Scattered fallen crimson & golden autumn leaves on mound
    c.put(8, 43, maple[4]); c.put(9, 43, ora[4])
    c.put(12, 44, yel[4]); c.put(18, 44, maple[5])
    c.put(7, 41, green[3])          # tiny sprout like reference scarecrow!

    # 2) Central Crooked Cedar Stake Post (x=13..16, y=32..43)
    for py in range(32, 44):
        shift = 1 if py >= 38 else 0
        px = 13 + shift
        c.put(px, py, dwood[0])
        c.put(px + 1, py, cedar[5])
        c.put(px + 2, py, wood[3])
        c.put(px + 3, py, dwood[0])

    # Small golden harvest gourd resting on left of post base (x=8..13, y=38..43)
    c.fill_ellipse(10.5, 41.0, 2.6, 2.0, cha_col := pal["cha"][1])
    c.fill_ellipse(10.5, 40.8, 1.9, 1.4, yel[4])
    c.put(10, 40, yel[5]); c.put(10, 38, green[3]); c.put(11, 39, green[2])

    # 3) Glowing Carved Jack-o'-Lantern Pumpkin at Base Right (x=16..26, y=34..44)!
    # Curled green pumpkin vine stem at top (x=20..22, y=33..35)
    c.put(22, 33, foliage[2])
    c.put(21, 34, green[4]); c.put(22, 34, foliage[3])
    c.put(21, 35, green[2])
    # Plump ribbed orange pumpkin body (cx=21, cy=39.5, rx=5.2, ry=4.2)
    for y in range(35, 45):
        for x in range(16, 27):
            nx = (x - 21.0) / 5.2
            ny = (y - 39.6) / 4.2
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.78:
                    col = aka[0] if nx > -0.2 else ora[0]
                else:
                    # Vertical pumpkin ribs at x=19, 23
                    is_rib = x in (19, 23)
                    if is_rib:
                        col = aka[3] if y >= 39 else ora[2]
                    elif nx < -0.25 and ny < 0.2:
                        col = ora[5]
                    elif nx < 0.2:
                        col = ora[3] if y < 42 else aka[4]
                    else:
                        col = aka[3] if y < 41 else aka[2]
                c.put(x, y, col)
    # Glowing golden-yellow jack-o'-lantern eyes, nose & toothy grin!
    c.put(19, 38, yel[5]); c.put(18, 39, yel[4])    # left triangle eye
    c.put(23, 38, yel[5]); c.put(24, 39, yel[4])    # right triangle eye
    c.put(21, 39, white[6])                         # bright candle nose glint
    for gx in range(18, 25):                        # carved toothy grin (y=41..42)
        if gx in (19, 22):
            c.put(gx, 41, ora[3])                   # pumpkin teeth!
            c.put(gx, 42, yel[5])
        else:
            c.put(gx, 41, yel[5] if gx in (20, 21) else ora[4])
            if 19 <= gx <= 23:
                c.put(gx, 42, yel[4])

    # 4) Crooked Horizontal Wood Cross-Beam & Bursting Golden Straw Cuffs/Hem!
    # Cross-post arms (tilted slightly: left y=21..23, right y=22..24)
    c.fill_rect(1, 21, 5, 23, wood[3]); c.hline(1, 5, 21, cedar[5]); c.hline(1, 5, 23, dwood[0]); c.put(1, 22, dwood[0])
    c.fill_rect(26, 22, 30, 24, wood[3]); c.hline(26, 30, 22, cedar[5]); c.hline(26, 30, 24, dwood[0]); c.put(30, 23, dwood[0])
    # Golden straw tufts bursting from left cuff, right cuff & coat hem!
    for sx, sy, sc in (
        (3, 19, yel[5]), (4, 20, straw[4]), (2, 24, yel[4]), (4, 25, straw[5]), (5, 26, straw[3]),
        (27, 20, yel[5]), (26, 21, straw[4]), (28, 25, yel[4]), (26, 26, straw[5]), (27, 27, straw[3]),
        (11, 34, yel[5]), (12, 35, straw[4]), (17, 34, yel[4]), (18, 35, straw[5]),
    ):
        c.put(sx, sy, sc)

    # 5) Patched Autumn Plaid Coat with Rope Belt & Denim Patch (x=5..26, y=19..34)
    # Outstretched coat sleeves (left x=5..10, y=19..25; right x=21..26, y=20..26)
    for y in range(19, 26):
        for x in range(5, 11):
            if y == 19 or y == 25 or x == 5:
                c.put(x, y, maple[0])
            else:
                plaid = ((x % 3 == 0) ^ (y % 3 == 0))
                c.put(x, y, ora[4] if plaid else maple[4])
    for y in range(20, 27):
        for x in range(21, 27):
            if y == 20 or y == 26 or x == 26:
                c.put(x, y, maple[0])
            else:
                plaid = ((x % 3 == 0) ^ (y % 3 == 0))
                c.put(x, y, ora[3] if plaid else maple[3])

    # Coat torso & ragged coattails (x=9..21, y=19..34)
    for y in range(19, 34):
        # Slight waist taper at y=28, flared coattails at y=30..33
        x0_c = 10 if y in (27, 28) else 9
        x1_c = 20 if y in (27, 28) else 21
        if y == 33:
            # Notched ragged hem
            for x in range(x0_c, x1_c + 1):
                if x not in (14, 15):
                    c.put(x, y, maple[0])
            continue
        c.put(x0_c, y, maple[0])
        c.put(x1_c, y, maple[0])
        for x in range(x0_c + 1, x1_c):
            if x == 15:
                # Center coat lapel seam & wooden buttons!
                c.put(x, y, yel[5] if y in (22, 25, 30) else maple[1])
            else:
                is_x = (x % 3 == 1)
                is_y = (y % 3 == 1)
                lit = x < 15
                if is_x and is_y:
                    col = yel[4] if lit else ora[3]
                elif is_x or is_y:
                    col = ora[4] if lit else maple[3]
                else:
                    col = maple[4] if lit else maple[2]
                c.put(x, y, col)

    # Stitched Indigo-Blue Square Patch on Left Coat Hip (x=10..13, y=29..32)
    c.fill_rect(10, 29, 13, 32, blue[3])
    c.put(10, 29, blue[5]); c.put(13, 29, cream[5])
    c.put(10, 32, cream[5]); c.put(13, 32, blue[1])
    # Cinched twisted hemp rope belt at waist (x=10..20, y=27..28)
    c.hline(10, 20, 27, straw[5])
    c.hline(10, 20, 28, straw[2])
    c.put(16, 28, yel[5]); c.put(17, 29, straw[4]); c.put(17, 30, yel[4])  # hanging rope knot

    # 6) Plump Stitched Burlap Head (x=10..20, y=12..19)
    c.fill_ellipse(15.0, 15.8, 5.2, 4.0, dwood[0])
    c.fill_ellipse(15.0, 15.8, 4.2, 3.2, straw[4])
    c.hline(12, 16, 14, kinari[4])
    c.hline(12, 18, 18, straw[2])
    # Golden straw bangs peeking under hat brim (x=9..11, 19..21, y=13..15)
    c.put(9, 14, yel[5]); c.put(10, 13, straw[5])
    c.put(20, 14, yel[4]); c.put(21, 15, straw[4])
    # Button eyes, orange triangle nose & stitched smile!
    c.put(13, 15, ink[0]); c.put(17, 15, ink[0])
    c.put(15, 16, ora[4]); c.put(16, 16, ora[3])    # carrot/patch nose
    for sx in range(13, 18):
        c.put(sx, 17, dwood[1] if sx % 2 == 1 else straw[2])  # cross-stitched grin

    # 7) Pointed Crooked Harvest Witch Hat with Gold Buckle Hatband (x=5..25, y=1..14)!
    # Wide wavy felt brim curving across (x=5..25, y=10..13)
    for bx in range(5, 26):
        by_mid = 12 if 9 <= bx <= 21 else (11 if bx < 9 else 13)
        c.put(bx, by_mid - 1, kuro[0])
        c.put(bx, by_mid, navy[3] if bx < 16 else kuro[3])
        c.put(bx, by_mid + 1, kuro[1] if 8 <= bx <= 22 else kuro[0])

    # Conical hat crown curving crookedly to a bent tip at right (x=10..23, y=2..10)
    crown_rows = [
        (9,  10, 19),
        (8,  11, 19),
        (7,  11, 18),
        (6,  12, 18),
        (5,  13, 18),
        (4,  14, 19),
        (3,  15, 21),   # bent witch-hat tip sweeping right!
        (2,  17, 22),
    ]
    for cy, lx, rx in crown_rows:
        c.put(lx - 1, cy, kuro[0])
        c.put(rx + 1, cy, kuro[0])
        for cx_h in range(lx, rx + 1):
            if cy <= 3:
                col = navy[3] if cx_h <= lx + 1 else kuro[2]
            elif cx_h == lx:
                col = navy[4]       # crisp cool moonlight/sunlight felt highlight
            elif cx_h <= lx + 2:
                col = kuro[4]
            else:
                col = kuro[2] if cx_h < rx else kuro[1]
            c.put(cx_h, cy, col)
    c.hline(17, 22, 1, kuro[0])
    c.put(23, 3, kuro[0]); c.put(22, 4, kuro[1])    # drooping tip point!

    # Autumn harvest orange ribbon band & gleaming brass square buckle (y=9..10)!
    c.hline(10, 19, 9, ora[4])
    c.hline(10, 19, 10, aka[3])
    # Square gold buckle in front (x=14..16, y=9..10)
    c.fill_rect(14, 9, 16, 10, yel[5])
    c.put(15, 9, ora[2]); c.put(15, 10, yel[4])

    return c


# =============================================================================
# 11. fm-f18-prop-mossy-wayshrine (2x3 = 32x48 px, prop)
#     이끼 돌담 풍년 지장사당 — miniature mossy stone gable roadside shrine with
#     fresh apple & wheat offerings and warm candle glow.
# =============================================================================


def build_mossy_wayshrine(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 48)
    stone = pal["stone"]
    fstone = pal["flagstone"]
    ibushi = pal["ibushi"]
    kinari = pal["kinari"]
    cream = pal["cream"]
    moss = pal["moss"]
    foliage = pal["foliage"]
    midori = pal["midori"]
    green = pal["green"]
    cha = pal["cha"]
    yel = pal["yellow"]
    ora = pal["orange"]
    red = pal["red"]
    straw = pal["straw"]
    ink = pal["ink"]
    white = pal["white"]

    # 1) Ground Contact Shadow & Two-Tier Mossy Dry-Stone Masonry Plinth (x=2..29, y=31..46)
    draw_ground_shadow(c, 2, 29, 41, 46, pal)

    # Lower wide dry-stone course (x=3..28, y=37..44)
    c.hline(4, 27, 44, stone[0])
    for sy in range(37, 44):
        c.put(3, sy, stone[0])
        c.put(28, sy, stone[0])
        for sx in range(4, 28):
            # Mortar joints forming rounded river-boulder masonry blocks!
            is_h_joint = (sy == 40)
            is_v_joint = (sx in (9, 16, 22) and sy < 40) or (sx in (7, 13, 20, 25) and sy > 40)
            if is_h_joint or is_v_joint:
                col = stone[1]
            elif sy == 37:
                col = stone[5] if sx < 18 else stone[4]
            elif sy == 43:
                col = stone[1]
            else:
                hn = hnoise(sx, sy, 1105)
                col = stone[4] if (sx < 16 and hn > 80) else (fstone[3] if hn > 70 else stone[2])
            c.put(sx, sy, col)

    # Upper plinth altar ledge (x=4..27, y=31..37)
    c.hline(5, 26, 31, stone[1])
    for sy in range(32, 37):
        c.put(4, sy, stone[0])
        c.put(27, sy, stone[0])
        for sx in range(5, 27):
            if sy == 32:
                # Warm candlelight spill in center of altar sill (x=11..21)!
                if 11 <= sx <= 21:
                    col = cha[6] if 14 <= sx <= 19 else kinari[4]
                else:
                    col = stone[5] if sx < 16 else stone[4]
            elif sy == 33:
                col = cha[5] if 13 <= sx <= 20 else stone[4]
            elif sy == 36:
                col = stone[1]
            else:
                col = stone[3] if sx not in (11, 19) else stone[1]
            c.put(sx, sy, col)

    # Small front stone offering step (x=10..21, y=42..45)
    c.hline(10, 21, 42, stone[5])
    c.hline(10, 21, 43, stone[3]); c.put(10, 43, stone[0]); c.put(21, 43, stone[0])
    c.hline(10, 21, 44, stone[1])
    c.hline(10, 21, 45, stone[0])

    # Lush cushiony moss patches draped over stone plinth corners!
    for mx, my, mcol in (
        (4, 32, moss[4]), (5, 32, moss[5]), (6, 33, moss[3]), (5, 34, foliage[2]),
        (25, 32, moss[4]), (26, 33, moss[3]), (26, 34, moss[2]),
        (4, 37, moss[4]), (5, 37, moss[3]), (6, 38, moss[2]),
        (24, 37, moss[3]), (25, 37, moss[4]), (26, 38, moss[2]), (27, 39, foliage[2]),
        (9, 43, moss[3]), (22, 43, moss[2]),
    ):
        c.put(mx, my, mcol)

    # 2) Carved Granite Shrine Chamber Walls & Arched Sanctuary Alcove (x=6..25, y=16..31)
    for y in range(16, 32):
        c.put(6, y, stone[0])
        c.put(25, y, stone[0])
        for x in range(7, 25):
            # Left granite pillar (x=7..9) & Right granite pillar (x=22..24)
            if x <= 9:
                col = stone[5] if x == 7 else (stone[4] if y % 4 != 0 else stone[2])
            elif x >= 22:
                col = stone[3] if x == 22 else (stone[2] if y % 4 != 0 else stone[1])
            else:
                # Arched sanctuary recess (x=10..21, y=17..31)
                arch_top = 18 + (1 if x in (10, 21) else 0) + (1 if x in (10, 11, 20, 21) and y == 18 else 0)
                if y < arch_top:
                    col = stone[3]
                else:
                    # Warm radial amber candle glow inside dark sanctuary!
                    dist_c = math.hypot(x - 19.0, y - 25.0)
                    if dist_c <= 3.2:
                        col = cha[4]
                    elif dist_c <= 5.5:
                        col = cha[2]
                    else:
                        col = ink[0] if y < 29 else stone[0]
            c.put(x, y, col)

    # 3) Miniature Carved Stone Guardian Statue (Jizo) with Red Votive Bib & Glowing Candle!
    # Little round-headed stone guardian in center of alcove (x=12..17, y=20..30)
    # Head (x=13..16, y=20..23)
    c.hline(14, 15, 20, kinari[4])
    c.hline(13, 16, 21, stone[5]); c.put(16, 21, cha[6])  # warm candlelight on right cheek!
    c.hline(13, 16, 22, stone[4]); c.put(14, 22, stone[2]); c.put(15, 22, stone[2])  # serene closed eyes
    c.hline(14, 15, 23, cha[5])
    # Red votive cloth bib (x=12..17, y=24..26)
    c.hline(13, 16, 24, red[4]); c.put(16, 24, red[5])
    c.hline(12, 17, 25, red[3]); c.put(16, 25, ora[4])
    c.hline(13, 16, 26, red[2])
    # Robed stone body base (x=12..17, y=27..30)
    for gy in range(27, 31):
        c.hline(12, 17, gy, stone[4] if gy < 29 else stone[2])
        c.put(16, gy, cha[5] if gy < 30 else cha[3])      # warm candle rim light!

    # Glowing Votive Wax Candle at Right of Alcove (x=19..20, y=24..30)
    c.vline(19, 27, 30, cream[6])
    c.vline(20, 27, 30, cha[6])
    # Bright golden-amber teardrop flame (y=24..26)!
    c.put(19, 24, ora[5])
    c.put(19, 25, white[6]); c.put(20, 25, yel[5])
    c.put(19, 26, yel[5]); c.put(20, 26, ora[4])

    # 4) Fresh Red Harvest Apples & Bound Golden Wheat Sheaf Offerings on Altar Sill (y=28..33)
    # Left offering: Ceramic saucer + two glossy red apples (x=8..14, y=29..33)
    c.hline(8, 14, 32, cream[5]); c.hline(9, 13, 33, stone[2])
    # Apple 1 (x=9..11, y=29..31) & Apple 2 (x=12..14, y=30..32)
    c.fill_rect(9, 29, 11, 31, red[3]); c.put(9, 29, red[5]); c.put(10, 28, green[4])
    c.fill_rect(12, 30, 14, 31, red[4]); c.put(12, 30, white[6])

    # Right offering: Golden ripe wheat sheaf tied with red ribbon laid across sill (x=15..24, y=29..33)!
    c.line(15, 32, 23, 30, straw[4])
    c.line(15, 31, 22, 29, yel[5])
    c.line(16, 33, 24, 31, yel[4])
    # Plump wheat grain heads fanning right (x=21..25, y=29..32)
    c.put(23, 29, yel[5]); c.put(24, 30, yel[5]); c.put(25, 31, yel[4]); c.put(22, 32, ora[4])
    # Red cord tie in middle of wheat bundle (x=18..19, y=30..32)
    c.vline(19, 30, 32, red[4])

    # 5) Mossy Carved-Stone 3/4 Pitched Gable Roof & Lotus Finial (x=2..29, y=2..18)!
    # Carved stone lotus/orb finial crest at peak (x=14..17, y=2..6)
    c.hline(15, 16, 2, stone[1])
    c.hline(14, 17, 3, stone[5]); c.put(14, 3, stone[6]); c.put(17, 3, stone[1])
    c.hline(14, 17, 4, stone[3]); c.put(15, 4, moss[4])
    c.hline(13, 18, 5, stone[4]); c.put(13, 5, stone[0]); c.put(18, 5, stone[0])

    # 3/4 sloped stone roof slabs & triangular front gable bargeboards (y=6..17)
    for ry in range(6, 18):
        half_w = min(13, 3 + (ry - 6))
        lx = 15 - half_w
        rx = 16 + half_w
        c.put(lx, ry, stone[0])
        c.put(rx, ry, stone[0])
        for rx_i in range(lx + 1, rx):
            # Inner gable ceiling recess triangle at y=11..17
            in_gable_hollow = (ry >= 11) and (abs(rx_i - 15.5) <= (ry - 10) * 0.85)
            if in_gable_hollow:
                if ry == 17:
                    col = stone[0]  # deep eave shadow cast onto shrine lintel!
                elif abs(rx_i - 15.5) >= (ry - 10) * 0.85 - 1.2:
                    col = stone[5] if rx_i < 16 else stone[3]  # carved stone bargeboard trim
                else:
                    col = stone[2] if ry < 15 else stone[1]    # recessed stone tympanum with carved sun/grain mark
                    if ry in (13, 14) and rx_i in (15, 16):
                        col = yel[4]  # tiny gold harvest emblem carved in gable!
            else:
                # Upper sloped 3/4 stone roof face with stone slab courses
                if ry in (9, 13):
                    col = stone[2]
                elif rx_i < 16:
                    col = ibushi[6] if ry <= 8 else stone[5]
                else:
                    col = stone[4] if ry <= 9 else ibushi[3]
            c.put(rx_i, ry, col)

    # Thick velvety emerald & sage moss cushions blanketing the stone roof slopes!
    moss_clusters = [
        (11, 8, 2), (9, 10, 3), (6, 13, 2), (5, 15, 2),
        (19, 8, 2), (21, 11, 3), (24, 14, 2),
    ]
    for mcx, mcy, mr in moss_clusters:
        for dy in range(-1, 2):
            for dx in range(-mr, mr + 1):
                px, py = mcx + dx, mcy + dy
                if abs(dx) + abs(dy) <= mr and c.get(px, py)[3] == 255:
                    if dy < 0:
                        c.put(px, py, midori[5] if dx <= 0 else moss[4])
                    elif dy == 0:
                        c.put(px, py, moss[4] if dx <= 0 else moss[3])
                    else:
                        c.put(px, py, foliage[2])

    return c


# =============================================================================
# Metadata Specification & Verification Runner
# =============================================================================


SPRITE_SPECS: List[
    Tuple[str, Tuple[int, int], Callable[[Palette], PixelCanvas], Dict[str, object]]
] = [
    (
        "fm-f18-prop-creek-fishing-pier",
        (48, 64),
        build_creek_fishing_pier,
        {
            "id": "fm-f18-prop-creek-fishing-pier",
            "name": "시냇가 나무 낚시 잔교",
            "type": "structure",
            "w": 3,
            "h": 4,
            "tags": [
                "farm-valley",
                "structure",
                "pier",
                "dock",
                "fishing",
                "creek",
                "creel",
                "lantern",
            ],
            "description": "이끼 낀 강돌 기단과 밧줄 감긴 통나무 말뚝 위에 낡은 삼나무 널빤지를 깔고 대나무 낚싯대·버들 어망 바구니·따뜻한 남포등을 놓은 3/4 시냇가 나무 낚시 잔교.",
        },
    ),
    (
        "fm-f18-prop-irrigation-flume-h",
        (48, 16),
        build_irrigation_flume_h,
        {
            "id": "fm-f18-prop-irrigation-flume-h",
            "name": "목재 수로 물길(가로)",
            "type": "structure",
            "w": 3,
            "h": 1,
            "tags": [
                "farm-valley",
                "structure",
                "flume",
                "irrigation",
                "aqueduct",
                "water",
                "cedar",
                "farm",
            ],
            "description": "낮은 A자형 목재 받침 다리와 연철 조임쇠로 지탱된 삼나무 수로 홈통 위로 맑게 반짝이는 푸른 농업용수가 흐르는 가로형 목재 수로 물길.",
        },
    ),
    (
        "fm-f18-prop-birdbath-sundial",
        (32, 32),
        build_birdbath_sundial,
        {
            "id": "fm-f18-prop-birdbath-sundial",
            "name": "돌 새물통·해시계",
            "type": "prop",
            "w": 2,
            "h": 2,
            "tags": [
                "farm-valley",
                "prop",
                "garden",
                "birdbath",
                "sundial",
                "sandstone",
                "brass",
                "flowers",
            ],
            "description": "맑은 물과 꽃잎이 담긴 조각 사암 정원 새물통 수반과 황동 영침(gnomon)이 달린 석조 해시계 기단, 야생화 수풀이 어우러진 정원 장식 소품.",
        },
    ),
    (
        "fm-f18-prop-flowerpot-bench",
        (48, 32),
        build_flowerpot_bench,
        {
            "id": "fm-f18-prop-flowerpot-bench",
            "name": "테라코타 화분 나무 벤치",
            "type": "prop",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "prop",
                "gardening",
                "potting-bench",
                "terracotta",
                "flowerpot",
                "watering-can",
                "geranium",
            ],
            "description": "상단 모종 선반과 하단 수납 살대를 갖춘 소박한 삼나무 분갈이 작업대 주변에 테라코타 화분 더미와 황동 물뿌리개, 만개한 붉은 제라늄이 놓인 정원 벤치.",
        },
    ),
    (
        "fm-f18-prop-tool-rack-boots",
        (32, 32),
        build_tool_rack_boots,
        {
            "id": "fm-f18-prop-tool-rack-boots",
            "name": "농기구 걸이·장화 받침",
            "type": "prop",
            "w": 2,
            "h": 2,
            "tags": [
                "farm-valley",
                "prop",
                "tools",
                "pitchfork",
                "hoe",
                "rake",
                "rainboots",
                "straw-hat",
            ],
            "description": "쇠스랑·호미괭이·갈퀴가 나란히 거치된 목재 농기구 걸이 아래 살대 받침판 위에 노란 고무 장화 한 켤레와 밀짚모자가 놓인 농장 기물.",
        },
    ),
    (
        "fm-f18-prop-grain-sack-stack",
        (32, 32),
        build_grain_sack_stack,
        {
            "id": "fm-f18-prop-grain-sack-stack",
            "name": "밀가루·씨앗 마대 더미",
            "type": "prop",
            "w": 2,
            "h": 2,
            "tags": [
                "farm-valley",
                "prop",
                "grain",
                "flour",
                "sacks",
                "burlap",
                "pallet",
                "harvest",
            ],
            "description": "목재 팔레트 위에 노끈으로 묶은 도톰한 삼베 곡물·밀가루 마대 네 자루를 쌓고 열린 마대 입구의 황금 곡식 속에 황동 스쿱을 꽂아 둔 마대 더미.",
        },
    ),
    (
        "fm-f18-prop-farm-bell-post",
        (16, 48),
        build_farm_bell_post,
        {
            "id": "fm-f18-prop-farm-bell-post",
            "name": "무쇠 농장 종 기둥",
            "type": "prop",
            "w": 1,
            "h": 3,
            "tags": [
                "farm-valley",
                "prop",
                "bell",
                "dinner-bell",
                "cast-iron",
                "post",
                "cedar",
                "ranch",
            ],
            "description": "이끼 낀 돌 받침 위의 높은 삼나무 기둥 상단에 연철 당초문 브래킷으로 무쇠 농장 식사 종과 당김 밧줄을 매단 농장 종 기둥.",
        },
    ),
    (
        "fm-f18-prop-picnic-umbrella-table",
        (48, 48),
        build_picnic_umbrella_table,
        {
            "id": "fm-f18-prop-picnic-umbrella-table",
            "name": "시골 파라솔 피크닉 테이블",
            "type": "prop",
            "w": 3,
            "h": 3,
            "tags": [
                "farm-valley",
                "prop",
                "picnic-table",
                "umbrella",
                "parasol",
                "picnic-basket",
                "garden",
                "yard",
            ],
            "description": "빨강·크림 줄무늬 8각 정원 파라솔 그늘 아래 버들 피크닉 바구니와 깅엄 체크 냅킨·사과가 놓인 A자형 통나무 피크닉 테이블.",
        },
    ),
    (
        "fm-f18-prop-quilt-clothesline",
        (48, 32),
        build_quilt_clothesline,
        {
            "id": "fm-f18-prop-quilt-clothesline",
            "name": "패치워크 이불 빨랫줄",
            "type": "prop",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "prop",
                "clothesline",
                "quilt",
                "patchwork",
                "laundry",
                "basket",
                "yard",
            ],
            "description": "두 개의 목재 T자 기둥 사이 빨랫줄에 나무 집게로 널어 봄바람에 나부끼는 알록달록한 시골 패치워크 퀼트 이불과 버들 빨래 바구니.",
        },
    ),
    (
        "fm-f18-prop-autumn-scarecrow",
        (32, 48),
        build_autumn_scarecrow,
        {
            "id": "fm-f18-prop-autumn-scarecrow",
            "name": "가을 마녀모자 허수아비",
            "type": "prop",
            "w": 2,
            "h": 3,
            "tags": [
                "farm-valley",
                "prop",
                "scarecrow",
                "autumn",
                "harvest",
                "pumpkin",
                "jack-o-lantern",
                "field",
            ],
            "description": "삐딱한 십자 나무 기둥에 기운 자국이 있는 체크무늬 외투와 뾰족한 수확 마녀모자를 씌우고 발밑에 등불 호박(잭오랜턴)을 둔 가을 허수아비.",
        },
    ),
    (
        "fm-f18-prop-mossy-wayshrine",
        (32, 48),
        build_mossy_wayshrine,
        {
            "id": "fm-f18-prop-mossy-wayshrine",
            "name": "이끼 돌담 풍년 지장사당",
            "type": "prop",
            "w": 2,
            "h": 3,
            "tags": [
                "farm-valley",
                "prop",
                "wayshrine",
                "shrine",
                "mossy",
                "stone",
                "harvest",
                "offerings",
            ],
            "description": "이끼 덮인 돌 박공지붕과 강돌 기단 감실 안에 따뜻한 촛불이 켜진 작은 수호 석상과 햇사과·밀이삭 공물이 놓인 시골 길가 풍년 사당.",
        },
    ),
]


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate V12 farm-valley 3/4 farm yard, garden & wayshrine (11 Gold Standard sprites)."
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

    with tempfile.TemporaryDirectory(prefix="ogv2_v12_farm_yard_garden_") as tmp_dir:
        stage_dir = Path(tmp_dir)
        staged: List[Tuple[str, Path, object]] = []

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
            staged.append((sprite_id, stage_png, report))
            meta_entries.append(dict(meta_dict))

        for sprite_id, stage_png, _ in staged:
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
