#!/usr/bin/env python3
"""
Worker V17 — farm-valley 3/4 Grange Hall, Conservatory & Craft Interior Fixtures (10 Gold Standard Sprites)
Locked palette: harness/object-gen-v2/palettes/farm-valley.json (pv=0, av=0, #000000=0)

Reference anchors matched:
  - tiledata/farm-valley/ogv2-w12/pieces/fm-in-harvest-dining-table.png
      (3/4 warm cedar/oak plank tabletop, crisp red-white gingham weave, porcelain dishware, turned legs & binary ground shadow)
  - tiledata/farm-ogv2/pieces/fm-ogv2-seed-potting-bench.png
      (compact 3/4 potting bench density, vivid two-leaf green seedlings in dark propagation cells, terracotta pots & brass/copper glints)

Sprites authored (16px grid, ZERO text/letters):
  1. fm-f18-in-grange-rostrum-desk   (3x2 = 48x32 px, low_furniture)  — 마을회관 촌장 연단 책상
  2. fm-f18-in-harvest-trophy-case   (3x3 = 48x48 px, tall_furniture) — 수확제 황금 트로피 진열장
  3. fm-f18-in-community-banquet-row (4x2 = 64x32 px, low_furniture)  — 마을 잔치 긴 연회 식탁
  4. fm-f18-in-bonsai-orchid-table   (3x2 = 48x32 px, low_furniture)  — 온실 희귀 난초·분재 진열대
  5. fm-f18-in-seedling-heat-lamp    (2x2 = 32x32 px, low_furniture)  — 어린 모종 육묘 트레이·보온등
  6. fm-f18-in-checkered-tea-table   (2x2 = 32x32 px, low_furniture)  — 체크 식탁보 시골 다과상
  7. fm-f18-in-counter-divider       (3x1 = 48x16 px, low_furniture)  — 시골 상점 나무 카운터 칸막이
  8. fm-f18-in-cellar-crate-stack    (2x2 = 32x32 px, container)      — 양조장 와인 나무상자 더미
  9. fm-f18-in-iron-ingot-crate      (2x2 = 32x32 px, container)      — 대장간 무쇠·구리 주괴 상자
 10. fm-f18-in-woven-runner-rug      (4x2 = 64x32 px, low_furniture, place=ground) — 회관 수확문양 긴 복도 러그
"""

from __future__ import annotations

import argparse
import json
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
DEFAULT_META_PATH = REPO_ROOT / "tiledata/farm-valley/ogv2-f180/meta_v17.json"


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
    """Deterministic spatial hash in 0..255 for woodgrain, weave, soil & metal sheen."""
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

    def stroke_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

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


def draw_ground_shadow(c: PixelCanvas, x0: int, x1: int, y0: int, y1: int, pal: Palette) -> None:
    """Crisp binary-alpha rounded ground contact shadow matching farm-valley reference furniture."""
    pav = pal["pavement"]
    ink = pal["ink"]
    for y in range(y0, y1 + 1):
        inset = 2 if y in (y0, y1) else (1 if y == y1 - 1 else 0)
        for x in range(x0 + inset, x1 - inset + 1):
            is_rim = y == y1 or x in (x0 + inset, x1 - inset)
            c.put(x, y, pav[1] if is_rim else ink[1])


def fill_plank_surface(
    c: PixelCanvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: List[RGBA],
    seam_rows: Sequence[int],
    seed: int,
    base_idx: int = 4,
) -> None:
    """Fill a 3/4 horizontal wooden tabletop with subtle plank grain and upper-left warmth."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if y in seam_rows:
                idx = max(1, base_idx - 2) if (x + y) % 5 != 0 else max(2, base_idx - 1)
                c.put(x, y, ramp[idx])
                continue
            n = hnoise(x // 2, y, seed)
            shift = 0
            if x < (x0 + x1) // 2 and y <= (y0 + y1) // 2 and n > 155:
                shift = 1
            elif n < 52:
                shift = -1
            elif n > 212:
                shift = 1
            idx = max(1, min(len(ramp) - 1, base_idx + shift))
            c.put(x, y, ramp[idx])


# =============================================================================
# 1. fm-f18-in-grange-rostrum-desk (3x2 = 48x32 px, low_furniture)
#    마을회관 촌장 연단 책상 — carved oak civic lectern desk with wheat-crest front panel, brass gavel & ledger
# =============================================================================


def build_grange_rostrum_desk(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cedar = pal["cedar"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    yel = pal["yellow"]
    red = pal["red"]
    moss = pal["moss"]
    navy = pal["navy"]
    blue = pal["blue"]
    cream = pal["cream"]
    white = pal["white"]

    # Ground contact shadow (shifted +1px right for upper-left light)
    draw_ground_shadow(c, 3, 45, 28, 30, pal)

    # Stepped carved oak rostrum plinth base (y=26..29, x=4..43)
    c.hline(5, 42, 26, dwood[1])
    for x in range(4, 44):
        c.put(x, 27, cedar[5] if 5 <= x <= 38 else cedar[3])
        c.put(x, 28, fwood[3] if 5 <= x <= 42 else wood[1])
    c.hline(4, 43, 29, dwood[0])
    c.put(4, 27, wood[0])
    c.put(43, 27, wood[0])
    c.put(4, 28, dwood[0])
    c.put(43, 28, dwood[0])
    # Brass plinth corner shoes
    for bx in (5, 6, 41, 42):
        c.put(bx, 28, yel[3] if bx < 20 else yel[2])

    # Front vertical carved oak facade (y=14..26, x=5..42)
    c.fill_rect(5, 14, 42, 26, fwood[2])
    c.vline(5, 14, 26, dwood[0])
    c.vline(42, 14, 26, dwood[0])
    c.hline(5, 42, 14, dwood[1])  # deep shadow directly under desktop overhang
    c.hline(5, 42, 26, dwood[1])

    # Left & right fluted corner pilasters (x=6..9 and x=38..41)
    for px0 in (6, 38):
        c.hline(px0, px0 + 3, 15, cha[6] if px0 < 20 else cha[5])
        for y in range(16, 25):
            c.put(px0, y, cha[5] if px0 < 20 else cha[4])
            c.put(px0 + 1, y, wood[1])  # flute groove 1
            c.put(px0 + 2, y, cha[4])
            c.put(px0 + 3, y, wood[1])  # flute groove 2
        c.hline(px0, px0 + 3, 25, yel[3])  # brass base collar
        c.put(px0 + 1, 15, yel[4])  # brass capital stud

    # Left & right recessed wainscot side panels (x=10..15 and x=32..37)
    for sx0, sx1 in ((10, 15), (32, 37)):
        c.stroke_rect(sx0, 15, sx1, 25, wood[1])
        c.hline(sx0 + 1, sx1 - 1, 16, dwood[2])
        c.vline(sx0 + 1, 16, 24, dwood[2])
        c.hline(sx0 + 1, sx1 - 1, 24, cedar[4])
        c.vline(sx1 - 1, 16, 24, cedar[3])
        for y in range(17, 24):
            for x in range(sx0 + 2, sx1 - 1):
                c.put(x, y, fwood[3] if (x + y) % 3 != 0 else fwood[2])
        # Small carved diamond boss in center of side panel
        mx = (sx0 + sx1) // 2
        c.put(mx, 19, cha[6])
        c.put(mx, 20, cha[5])
        c.put(mx + 1, 20, cha[4])

    # Center civic wheat-crest medallion panel (x=16..31, y=15..25) — ZERO letters!
    c.vline(16, 15, 25, cha[5])
    c.vline(31, 15, 25, wood[2])
    c.hline(16, 31, 15, cha[6])
    c.hline(16, 31, 25, cha[4])
    # Civic forest-green & dark walnut recessed field (x=17..30, y=16..24)
    for y in range(16, 25):
        for x in range(17, 31):
            is_border = x in (17, 30) or y in (16, 24)
            c.put(x, y, moss[1] if is_border else moss[2])
    # Inner golden chamfer corners
    for cx, cy in ((17, 16), (30, 16), (17, 24), (30, 24)):
        c.put(cx, cy, yel[3])

    # Pictorial Golden Wheat-Sheaf Crest (fanning stalks + crimson ribbon tie, ZERO text!)
    # Fanning golden ears at y=17..20
    wheat_ears = [
        (20, 18, yel[4]), (21, 17, yel[5]), (21, 19, cha[6]),
        (23, 17, yel[5]), (23, 18, yel[4]), (22, 18, cha[7]),
        (24, 16, yel[5]), (24, 17, yel[5]), (24, 18, cha[6]),
        (25, 17, yel[5]), (25, 18, yel[4]), (26, 18, cha[6]),
        (27, 17, yel[4]), (27, 19, cha[5]), (28, 18, yel[3]),
    ]
    for wx, wy, wcol in wheat_ears:
        c.put(wx, wy, wcol)
    # Gathered waist & lower fanned stems (y=20..23)
    for wx in range(22, 27):
        c.put(wx, 20, cha[6])
    # Crimson ribbon bow at y=21
    c.put(22, 21, red[3])
    c.put(23, 21, red[4])
    c.put(24, 21, yel[5])  # gold clasp knot
    c.put(25, 21, red[3])
    c.put(26, 21, red[2])
    # Lower cut wheat stems below ribbon (y=22..23)
    for wx, wy, wcol in (
        (21, 23, cha[5]), (22, 22, yel[4]), (23, 23, yel[4]),
        (24, 22, yel[5]), (24, 23, cha[6]), (25, 23, yel[3]), (26, 22, cha[5]), (27, 23, cha[4]),
    ):
        c.put(wx, wy, wcol)

    # Broad 3/4 Oak Desktop & Central Raised Lectern Slope (y=3..13, x=3..44)
    c.hline(5, 42, 3, wood[0])
    c.put(4, 4, wood[0])
    c.put(43, 4, wood[0])
    fill_plank_surface(c, 4, 4, 43, 11, cedar, seam_rows=(7,), seed=1701, base_idx=4)
    # Side edges of 3/4 desktop
    for y in range(4, 13):
        c.put(3, y, wood[0] if y >= 6 else (0, 0, 0, 0))
        c.put(44, y, wood[0] if y >= 6 else (0, 0, 0, 0))
        if y < 6:
            c.put(4, y, wood[0])
            c.put(43, y, wood[0])
        else:
            c.put(4, y, cedar[5])
            c.put(43, y, cedar[2])
    # Crisp bright front tabletop bevel (y=12) & bullnose molding (y=13)
    for x in range(4, 44):
        c.put(x, 12, cedar[6] if x < 34 else cedar[5])
        c.put(x, 13, cha[4] if x < 34 else wood[2])
    c.put(3, 12, wood[0])
    c.put(44, 12, wood[0])
    c.put(3, 13, dwood[0])
    c.put(44, 13, dwood[0])

    # Raised central lectern gallery rail along back edge (x=13..34, y=1..4)
    c.hline(14, 33, 1, cha[6])
    c.put(13, 1, wood[1])
    c.put(34, 1, wood[1])
    for x in range(14, 34):
        c.put(x, 2, yel[4] if x % 3 == 0 else dwood[1])  # turned brass gallery spindles
    c.hline(13, 34, 3, cha[5])
    c.put(13, 2, yel[4])
    c.put(34, 2, yel[3])

    # Slightly raised walnut reading slope in center of desk (x=14..31, y=4..11)
    c.stroke_rect(14, 4, 31, 11, wood[1])
    for y in range(5, 11):
        for x in range(15, 31):
            c.put(x, y, fwood[3])
    c.hline(14, 31, 11, cha[5])  # book-stop lip

    # Open Civic Ledger on slope (x=16..29, y=4..10) — purely pictorial ruled bars, ZERO text!
    c.fill_rect(16, 4, 29, 10, navy[1])  # navy leather cover edge
    # Left page (x=17..22, y=4..9) & Right page (x=23..28, y=4..9)
    c.fill_rect(17, 4, 22, 9, white[6])
    c.fill_rect(23, 4, 28, 9, cream[6])
    c.vline(22, 4, 9, cream[3])  # center spine gutter
    c.hline(17, 28, 9, cream[4])  # page stack thickness
    # Pictorial ruled color bars (NO letters)
    c.hline(18, 21, 5, red[3])
    c.hline(18, 20, 7, blue[3])
    c.hline(24, 27, 5, moss[3])
    c.hline(24, 26, 7, blue[3])
    # Hanging crimson silk bookmark ribbon over the book-stop lip
    c.put(23, 9, red[3])
    c.put(23, 10, red[4])
    c.put(23, 11, red[3])
    c.put(23, 12, red[2])

    # Left Accessory: Blue-glass civic inkwell & angled white feather quill (x=7..12, y=3..9)
    c.fill_rect(7, 7, 9, 9, navy[2])
    c.put(7, 7, blue[4])
    c.put(8, 6, yel[4])  # brass inkwell collar
    # White feather quill arching up-right
    c.put(9, 6, cha[6])
    c.put(10, 5, white[5])
    c.put(11, 4, white[6])
    c.put(12, 3, white[6])
    c.put(11, 5, cream[4])

    # Right Accessory: Polished walnut sound block & gleaming brass gavel (x=33..41, y=5..10)
    # Round walnut sound block (x=33..37, y=7..10)
    c.fill_rect(34, 7, 36, 10, dwood[2])
    c.fill_rect(33, 8, 37, 9, dwood[2])
    c.hline(34, 36, 7, cha[5])
    c.put(35, 8, yel[4])  # brass strike plate center
    # Brass-headed gavel resting diagonally (head at x=36..39, y=5..7; handle to x=41, y=10)
    c.fill_rect(36, 5, 38, 7, cha[5])
    c.put(36, 5, yel[5])
    c.put(37, 5, yel[4])
    c.put(38, 6, yel[3])
    c.put(39, 8, wood[3])
    c.put(40, 9, cha[5])
    c.put(41, 10, wood[2])

    return c


# =============================================================================
# 2. fm-f18-in-harvest-trophy-case (3x3 = 48x48 px, tall_furniture)
#    수확제 황금 트로피 진열장 — glass-door mahogany cabinet displaying golden harvest cups, blue rosettes & preserved giant produce
# =============================================================================


def build_harvest_trophy_case(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 48)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    brick = pal["brick"]
    aka = pal["aka"]
    cha = pal["cha"]
    yel = pal["yellow"]
    blue = pal["blue"]
    red = pal["red"]
    orn = pal["orange"]
    grn = pal["green"]
    fol = pal["foliage"]
    moss = pal["moss"]
    glass = pal["glass"]
    cwhite = pal["coolwhite"]
    white = pal["white"]
    ink = pal["ink"]

    # Ground contact shadow
    draw_ground_shadow(c, 3, 45, 44, 46, pal)

    # 3/4 Top Mahogany Roof Plane & Carved Pediment Crown (y=1..9, x=3..44)
    # Visible 3/4 sloped mahogany cabinet top plane (y=3..6, x=4..43)
    c.hline(5, 42, 2, brick[0])
    for y in range(3, 7):
        for x in range(4, 44):
            n = hnoise(x // 2, y, 1702)
            col = aka[3] if n > 140 else (brick[2] if n > 60 else aka[2])
            if y == 3:
                col = aka[4] if x < 34 else aka[3]
            c.put(x, y, col)
        c.put(4, y, brick[0])
        c.put(43, y, brick[0])

    # Ornate carved harvest pediment crest at top center (x=16..31, y=1..5)
    c.hline(19, 28, 1, brick[0])
    c.fill_rect(18, 2, 29, 4, aka[2])
    c.put(17, 3, brick[0])
    c.put(30, 3, brick[0])
    c.hline(18, 29, 2, aka[4])
    # Golden sun/harvest emblem in pediment (ZERO text!)
    c.fill_rect(22, 2, 25, 4, yel[4])
    c.put(23, 2, yel[5])
    c.put(24, 3, cha[6])
    c.put(21, 3, yel[3])
    c.put(26, 3, yel[3])

    # Overhanging stepped mahogany cornice molding (y=7..9, x=3..44)
    c.hline(3, 44, 7, aka[4])
    c.put(3, 7, brick[0])
    c.put(44, 7, brick[0])
    for x in range(3, 45):
        c.put(x, 8, aka[2] if x % 3 != 0 else brick[1])  # dentil carving
    c.put(3, 8, brick[0])
    c.put(44, 8, brick[0])
    c.hline(4, 43, 9, dwood[0])

    # Main Mahogany Cabinet Body (y=10..42, x=4..43)
    c.fill_rect(4, 10, 43, 42, brick[1])
    c.vline(4, 10, 42, dwood[0])
    c.vline(43, 10, 42, dwood[0])
    # Highlighted mahogany outer stiles (x=5..6 and x=41..42)
    for y in range(10, 42):
        c.put(5, y, aka[3])
        c.put(6, y, brick[2])
        c.put(41, y, brick[2])
        c.put(42, y, brick[1])

    # Double Glass Display Bays: Left (x=7..22, y=11..34) & Right (x=25..40, y=11..34)
    # Deep velvet-green & slate interior backing
    for bx0, bx1 in ((7, 22), (25, 40)):
        for y in range(11, 35):
            for x in range(bx0, bx1 + 1):
                col = moss[0] if (y in (11, 24) or x == bx0) else (moss[1] if (x + y) % 4 == 0 else ink[1])
                c.put(x, y, col)
        # Inner brass/mahogany glass bezel
        c.hline(bx0, bx1, 10, aka[3])
        c.hline(bx0, bx1, 35, aka[3])

    # Center mahogany door mullion (x=23..24, y=10..35) + twin brass knobs
    for y in range(10, 36):
        c.put(23, y, aka[3])
        c.put(24, y, brick[1])
    c.put(22, 22, yel[5])
    c.put(22, 23, cha[5])
    c.put(25, 22, yel[4])
    c.put(25, 23, cha[5])

    # Middle mahogany display shelf (y=22..23 across bays)
    for bx0, bx1 in ((7, 22), (25, 40)):
        c.hline(bx0, bx1, 22, cha[5])
        c.hline(bx0, bx1, 23, brick[1])
    # Re-apply brass door knobs over mullion area cleanly
    c.put(22, 21, yel[5])
    c.put(25, 21, yel[4])

    # --- UPPER SHELF CONTENTS (y=12..21): Golden Harvest Cups & Blue Rosettes ---
    # 1) Grand Two-Handled Golden Harvest Cup (left bay x=8..15, y=12..21)
    c.hline(10, 13, 12, yel[5])  # cup rim
    c.fill_rect(10, 13, 13, 16, cha[6])
    c.vline(10, 13, 16, yel[5])  # bright gold left specular
    c.vline(11, 13, 15, yel[4])
    c.vline(13, 13, 16, cha[4])  # shaded right gold
    # Curved trophy handles (x=8..9 and x=14..15)
    for hy in (13, 14, 15):
        c.put(8 if hy == 14 else 9, hy, yel[4])
        c.put(15 if hy == 14 else 14, hy, cha[5])
    # Stem & stepped marble/mahogany pedestal
    c.fill_rect(11, 17, 12, 18, yel[3])
    c.hline(10, 13, 19, yel[4])
    c.fill_rect(9, 20, 14, 21, dwood[2])
    c.hline(10, 13, 20, yel[3])  # tiny gold plaque dot (no text)

    # 2) First-Place Blue Rosette Ribbon (left bay x=16..21, y=12..20)
    for y in range(13, 17):
        for x in range(17, 21):
            c.put(x, y, blue[4] if (x + y) % 2 == 0 else blue[2])
    c.put(18, 12, blue[4])
    c.put(19, 12, blue[3])
    c.put(16, 14, blue[4])
    c.put(16, 15, blue[3])
    c.put(21, 14, blue[3])
    c.put(21, 15, blue[2])
    # Gold rosette center button
    c.fill_rect(18, 14, 19, 15, yel[5])
    c.put(19, 15, cha[6])
    # Twin blue swallowtail ribbons hanging to y=20
    for ry in range(17, 21):
        c.put(17, ry, blue[3] if ry < 20 else blue[4])
        c.put(20, ry, blue[2] if ry < 20 else blue[3])
    c.put(18, 17, blue[1])
    c.put(19, 17, blue[1])

    # 3) Second Blue Champion Rosette (right bay x=26..30, y=13..20)
    c.fill_rect(27, 13, 29, 16, blue[3])
    c.put(26, 14, blue[4])
    c.put(26, 15, blue[3])
    c.put(30, 14, blue[2])
    c.put(30, 15, blue[2])
    c.put(28, 14, yel[5])
    c.put(28, 15, cha[6])
    c.vline(27, 17, 19, blue[3])
    c.vline(29, 17, 20, blue[2])

    # 4) Tall Silver-and-Gold Harvest Loving Chalice & Wheat Crown (right bay x=32..39, y=12..21)
    c.hline(34, 37, 12, white[6])
    c.fill_rect(33, 13, 38, 16, cwhite[4])
    c.vline(34, 13, 16, white[6])
    c.vline(37, 13, 16, cwhite[2])
    c.hline(33, 38, 14, yel[4])  # gold band around silver cup
    c.put(32, 14, yel[4])
    c.put(39, 14, cha[5])
    c.fill_rect(35, 17, 36, 19, cwhite[3])
    c.hline(34, 37, 19, yel[4])
    c.fill_rect(33, 20, 38, 21, dwood[2])
    c.put(35, 20, yel[5])

    # --- LOWER SHELF CONTENTS (y=25..34): Preserved Giant Harvest Produce ---
    # 1) Giant Ribbed Prize Pumpkin on Brass Ring (left bay x=8..16, y=25..34)
    c.put(12, 25, grn[2])
    c.put(12, 26, grn[4])
    c.put(13, 26, grn[2])  # curly stem
    for y in range(27, 34):
        x_lo = 9 if y in (27, 33) else 8
        x_hi = 15 if y in (27, 33) else 16
        for x in range(x_lo, x_hi + 1):
            # Distinct vertical pumpkin ribs
            if x in (10, 14):
                col = orn[2]
            elif x == 12:
                col = orn[4] if y < 32 else orn[3]
            elif x < 12:
                col = orn[4] if y < 31 else orn[3]
            else:
                col = aka[5] if y < 30 else orn[2]
            c.put(x, y, col)
    c.put(9, 28, orn[5])  # glossy pumpkin highlight
    c.put(12, 28, orn[5])
    c.hline(9, 15, 34, yel[3])  # brass display cushion

    # 2) Golden Peach/Honey Preserve Jar with Gingham Bonnet (left bay x=17..21, y=26..34)
    c.hline(18, 20, 26, red[4])
    c.hline(17, 21, 27, white[5])
    c.put(19, 27, red[3])  # ribbon tie
    c.fill_rect(18, 28, 21, 34, cha[6])
    c.vline(18, 28, 33, yel[5])  # bright amber preserve glow + glass highlight
    c.put(18, 29, white[6])
    c.vline(21, 28, 34, cha[4])
    c.hline(18, 21, 34, glass[3])

    # 3) Giant Emerald Prize Melon / Savoy Cabbage (right bay x=26..33, y=26..34)
    c.put(29, 25, cha[5])  # stem
    c.put(30, 25, grn[4])
    for y in range(26, 34):
        x_lo = 27 if y in (26, 33) else 26
        x_hi = 32 if y in (26, 33) else 33
        for x in range(x_lo, x_hi + 1):
            # Netted/striped prize melon pattern
            if (x - 26) % 2 == 0:
                col = fol[5] if x < 30 and y < 31 else fol[4]
            else:
                col = grn[2] if y > 30 else fol[2]
            c.put(x, y, col)
    c.put(28, 27, fol[6])
    c.put(28, 28, fol[6])
    c.hline(27, 32, 34, yel[3])

    # 4) Tall Ruby Berry Preserve Jar (right bay x=35..39, y=25..34)
    c.hline(36, 38, 25, yel[4])  # brass canning lid
    c.hline(35, 39, 26, cha[5])
    c.fill_rect(35, 27, 39, 34, red[2])
    c.vline(36, 27, 33, red[4])
    c.put(36, 28, white[6])  # glass specular glint
    c.put(36, 29, cwhite[5])
    c.vline(39, 27, 34, red[0])
    c.hline(35, 39, 34, glass[3])

    # Crisp diagonal glass reflection glints on left & right cabinet doors (subtle, non-occluding)
    for step in range(4):
        c.put(8 + step, 12 + step, glass[5] if step < 2 else glass[4])
        c.put(26 + step, 12 + step, glass[5] if step < 2 else glass[4])
        c.put(18 + step, 30 + step, glass[4])

    # Lower Mahogany Drawer Base & Bracket Feet (y=36..44, x=4..43)
    c.hline(5, 42, 36, cha[5])  # waist molding highlight
    for dx0, dx1 in ((7, 22), (25, 40)):
        c.stroke_rect(dx0, 37, dx1, 41, dwood[0])
        c.fill_rect(dx0 + 1, 38, dx1 - 1, 40, aka[2])
        c.hline(dx0 + 1, dx1 - 1, 38, aka[3])
        # Brass bail pull
        mx = (dx0 + dx1) // 2
        c.put(mx - 1, 39, yel[4])
        c.put(mx, 39, yel[5])
        c.put(mx + 1, 39, cha[5])

    # Scalloped mahogany apron & sturdy bracket feet (y=42..44)
    c.hline(4, 43, 42, dwood[1])
    for fx0, fx1 in ((4, 9), (38, 43)):
        c.fill_rect(fx0, 42, fx1, 44, brick[1])
        c.vline(fx0, 42, 44, dwood[0])
        c.vline(fx1, 42, 44, dwood[0])
        c.hline(fx0, fx1, 44, dwood[0])
        c.put(fx0 + 1, 43, aka[3])
    # Open under-cabinet gap shadow between bracket feet
    c.hline(10, 37, 43, ink[1])

    return c


# =============================================================================
# 3. fm-f18-in-community-banquet-row (4x2 = 64x32 px, low_furniture)
#    마을 잔치 긴 연회 식탁 — long trestle banquet table laden with roast platter, corn, cider pitchers & benches
# =============================================================================


def build_community_banquet_row(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 32)
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cedar = pal["cedar"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    aka = pal["aka"]
    orn = pal["orange"]
    yel = pal["yellow"]
    red = pal["red"]
    grn = pal["green"]
    fol = pal["foliage"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    cream = pal["cream"]
    glass = pal["glass"]

    # Ground contact shadow spanning full banquet row & foreground bench
    draw_ground_shadow(c, 2, 61, 27, 30, pal)

    # Back Long Wooden Benches peeking behind north edge of table (y=1..5)
    for bx0, bx1 in ((7, 29), (34, 56)):
        c.hline(bx0 + 1, bx1 - 1, 1, wood[0])
        c.put(bx0, 2, wood[0])
        c.put(bx1, 2, wood[0])
        for x in range(bx0 + 1, bx1):
            c.put(x, 2, cedar[5] if x < (bx0 + bx1) // 2 else cedar[4])
            c.put(x, 3, fwood[3])
            c.put(x, 4, wood[1])
        c.vline(bx0, 2, 4, wood[0])
        c.vline(bx1, 2, 4, wood[0])

    # Long Trestle Banquet Tabletop (y=5..18, x=3..60 — generous 14px 3/4 top face!)
    c.hline(4, 59, 5, wood[0])
    fill_plank_surface(c, 4, 6, 59, 16, cedar, seam_rows=(9, 13), seed=1703, base_idx=4)
    for y in range(6, 18):
        c.put(3, y, wood[0])
        c.put(60, y, wood[0])
        c.put(4, y, cedar[5])
        c.put(59, y, cedar[3])
    # Bright beveled front lip (y=17) & dark oak apron (y=18..19)
    for x in range(4, 60):
        c.put(x, 17, cedar[6] if x < 48 else cedar[5])
        c.put(x, 18, wood[2])
        c.put(x, 19, dwood[1])
    c.put(3, 18, dwood[0])
    c.put(60, 18, dwood[0])

    # Festive Woven Cream & Crimson Table Runner Strip down center (x=4..59, y=9..13)
    for y in range(9, 14):
        for x in range(4, 60):
            if y in (9, 13):
                col = red[2] if (x % 2 == 0) else cream[5]
            elif y == 11:
                col = red[3] if (x % 4 in (0, 1)) else yel[4]
            else:
                col = cream[6] if (x + y) % 3 != 0 else cream[4]
            c.put(x, y, col)
    # Runner end drapes over left (x=3..4) & right (x=59..60) with cream tassels
    for rx in (3, 60):
        for ry in range(10, 16):
            c.put(rx, ry, red[2] if ry % 2 == 0 else cream[5])
        c.put(rx, 16, cream[6])

    # --- BANQUET FEAST SPREAD ACROSS TABLETOP ---
    # 1) Left Amber Apple Cider Pitcher & Twin Mugs (x=6..15, y=6..15)
    # Glass/amber cider pitcher (x=7..11, y=6..13)
    c.hline(8, 10, 6, glass[6])
    c.fill_rect(7, 7, 10, 12, cha[6])
    c.vline(8, 7, 11, yel[5])  # bright golden cider highlight
    c.put(7, 7, white[6])
    c.vline(10, 8, 12, cha[4])
    c.put(11, 8, glass[5])  # handle
    c.put(11, 9, glass[4])
    c.put(11, 10, glass[5])
    c.hline(7, 10, 13, wood[1])
    # Two frothy cider mugs (x=12..14, y=11..14 and x=5..7, y=12..15)
    for mx, my in ((12, 11), (5, 12)):
        c.hline(mx, mx + 1, my, white[6])  # cider foam
        c.fill_rect(mx, my + 1, mx + 1, my + 2, cha[6])
        c.put(mx + 2, my + 1, cha[4])

    # 2) Oval Platter of Golden Corn-on-the-Cob (x=16..24, y=8..15)
    c.fill_rect(16, 10, 24, 14, white[5])
    c.hline(17, 23, 9, white[6])
    c.hline(17, 23, 15, cwhite[2])
    # Three buttered golden corn ears with green husk tips
    for cy_off, cx0 in ((10, 17), (11, 18), (13, 17)):
        c.put(cx0, cy_off, grn[3])  # green husk tail
        for cx in range(cx0 + 1, cx0 + 5):
            c.put(cx, cy_off, yel[5] if (cx + cy_off) % 2 == 0 else cha[6])
        c.put(cx0 + 5, cy_off, grn[4])

    # 3) Centerpiece Glazed Harvest Roast Platter (x=26..38, y=6..15)
    # Silver/porcelain oval carving platter
    c.fill_rect(26, 9, 38, 14, cwhite[4])
    c.hline(27, 37, 8, white[6])
    c.hline(27, 37, 15, cwhite[2])
    c.put(25, 11, white[5])
    c.put(25, 12, cwhite[3])
    c.put(39, 11, white[5])
    c.put(39, 12, cwhite[3])
    # Plump glazed golden-brown roast bird/ham (x=28..36, y=6..13)
    for y in range(6, 14):
        lo = 30 if y == 6 else (29 if y in (7, 13) else 28)
        hi = 34 if y == 6 else (35 if y in (7, 13) else 36)
        for x in range(lo, hi + 1):
            if y <= 8 and x <= 33:
                col = aka[6] if (x + y) % 3 == 0 else aka[5]
            elif y <= 10:
                col = cha[5] if x < 33 else aka[4]
            else:
                col = aka[3] if x > 31 else cha[4]
            c.put(x, y, col)
    c.put(31, 7, aka[7])  # crisp honey-glaze specular highlight
    c.put(32, 7, yel[5])
    c.put(37, 9, white[6])  # paper frill on drumstick
    c.put(37, 10, cha[6])
    # Herb & cranberry garnish ring around platter edge
    for gx, gy, gcol in (
        (27, 10, fol[5]), (27, 13, red[3]), (29, 14, fol[4]),
        (32, 14, red[4]), (35, 14, fol[5]), (37, 13, red[3]), (28, 9, fol[5]),
    ):
        c.put(gx, gy, gcol)

    # 4) Lattice Harvest Pie & Bowl of Crisp Red Apples (x=41..49, y=8..15)
    # Lattice pie (x=41..46, y=9..14)
    c.fill_rect(41, 10, 46, 13, orn[4])
    c.hline(42, 45, 9, yel[5])
    c.hline(42, 45, 14, white[5])  # pie dish rim
    for px in range(42, 46):
        for py in range(10, 13):
            c.put(px, py, yel[4] if (px + py) % 2 == 0 else red[3])
    # Small bowl of red/green apples (x=47..50, y=7..11)
    c.fill_rect(47, 9, 50, 11, cedar[3])
    c.put(47, 8, red[4])
    c.put(48, 7, red[3])
    c.put(49, 8, grn[4])
    c.put(50, 8, red[4])

    # 5) Right Spiced Cider Stoneware Jug & Cups (x=52..58, y=6..14)
    c.hline(53, 55, 6, dwood[2])  # cork/rim
    c.fill_rect(52, 7, 56, 9, cream[5])
    c.fill_rect(52, 10, 56, 13, cha[5])
    c.vline(53, 7, 12, white[6])
    c.put(53, 11, cha[6])
    c.put(57, 8, cream[4])  # jug handle
    c.put(57, 9, cha[4])
    # Goblet next to jug
    c.fill_rect(50, 13, 51, 15, white[5])
    c.put(50, 13, cha[6])

    # --- TRESTLE UNDERFRAME & FOREGROUND BANQUET BENCH (y=20..29) ---
    # Heavy table trestle legs & dark under-table beam
    for lx in (5, 31, 56):
        c.fill_rect(lx, 20, lx + 2, 28, wood[2])
        c.vline(lx, 20, 28, wood[4])
        c.vline(lx + 2, 20, 28, dwood[0])
    c.hline(7, 56, 25, dwood[1])

    # Long Foreground Wooden Banquet Bench (x=9..54, y=21..29)
    # 3/4 Plank seat top (y=21..24)
    c.hline(10, 53, 20, dwood[0])  # crisp separation shadow from table apron
    fill_plank_surface(c, 10, 21, 53, 23, cedar, seam_rows=(), seed=1704, base_idx=5)
    c.hline(10, 53, 24, cedar[6])  # bright front edge of bench seat
    c.hline(10, 53, 25, wood[2])  # bench seat apron
    for y in range(21, 26):
        c.put(9, y, wood[0])
        c.put(54, y, wood[0])
    # Three bench trestle legs reaching y=29
    for blx in (13, 31, 49):
        c.fill_rect(blx, 26, blx + 2, 29, wood[3])
        c.vline(blx, 26, 29, cedar[4])
        c.vline(blx + 2, 26, 29, dwood[0])
        c.hline(blx, blx + 2, 29, dwood[0])

    return c


# =============================================================================
# 4. fm-f18-in-bonsai-orchid-table (3x2 = 48x32 px, low_furniture)
#    온실 희귀 난초·분재 진열대 — slatted cedar greenhouse table displaying blooming pink/blue orchids, bonsai & glass cloches
# =============================================================================


def build_bonsai_orchid_table(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cedar = pal["cedar"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    aka = pal["aka"]
    brick = pal["brick"]
    yel = pal["yellow"]
    straw = pal["straw"]
    fol = pal["foliage"]
    grn = pal["green"]
    moss = pal["moss"]
    pink = pal["pink"]
    red = pal["red"]
    blue = pal["blue"]
    navy = pal["navy"]
    glass = pal["glass"]
    cwhite = pal["coolwhite"]
    white = pal["white"]

    # Ground contact shadow
    draw_ground_shadow(c, 3, 44, 28, 30, pal)

    # Back cedar table legs (x=7..8, x=39..40, y=18..27)
    for blx in (7, 39):
        c.fill_rect(blx, 18, blx + 1, 27, wood[2])
        c.vline(blx + 1, 18, 27, dwood[0])

    # Lower Slatted Cedar Greenhouse Shelf (y=23..26, x=6..41)
    for y in (23, 25):
        for x in range(6, 42):
            c.put(x, y, cedar[4] if (x + y) % 4 != 0 else cedar[3])
    c.hline(6, 41, 24, dwood[1])  # open slat drainage gap
    c.hline(6, 41, 26, wood[2])

    # Lower-shelf greenhouse props (anchored to fm-ogv2-seed-potting-bench.png):
    # a) Bag of orchid bark/sphagnum moss (x=9..16, y=19..25)
    c.hline(10, 15, 19, straw[5])
    c.hline(10, 15, 20, moss[3])  # green tie cord
    for y in range(21, 26):
        for x in range(9, 17):
            c.put(x, y, straw[4] if x < 14 and (x + y) % 2 == 0 else straw[2])
    c.put(12, 22, moss[4])  # small leaf emblem on bag (no text)
    c.put(13, 23, moss[3])
    # b) Stacked terracotta orchid pots (x=20..25, y=19..25)
    for py, col_l, col_r in ((19, aka[5], aka[3]), (21, aka[5], aka[3]), (23, brick[4], brick[2])):
        c.hline(20, 25, py, col_l)
        c.fill_rect(21, py + 1, 24, py + 1, col_r)
        c.put(21, py + 1, aka[5])
    # c) Gleaming copper misting spritzer (x=30..35, y=19..25)
    c.put(32, 19, yel[5])  # brass plunger
    c.hline(30, 33, 20, yel[4])  # nozzle + spout
    c.put(29, 20, yel[5])
    c.fill_rect(31, 21, 34, 25, aka[4])
    c.vline(31, 21, 24, aka[6])  # bright copper highlight
    c.vline(34, 21, 25, brick[2])
    c.put(35, 22, cha[5])  # finger ring

    # Front Cedar Legs (x=4..6 and x=41..43, y=17..29)
    for flx in (4, 41):
        c.vline(flx, 17, 29, wood[0])
        c.vline(flx + 1, 17, 29, cedar[5] if flx < 20 else cedar[4])
        c.vline(flx + 2, 17, 29, wood[2])
        c.hline(flx, flx + 2, 29, dwood[0])

    # 3/4 Slatted Cedar Greenhouse Tabletop (y=11..17, x=2..45)
    c.hline(4, 43, 10, wood[0])
    # 3 horizontal cedar slats (y=11..12, y=13..14, y=15) separated by dark drainage grooves
    for y in range(11, 16):
        x_lo = 3 if y <= 12 else 2
        x_hi = 44 if y <= 12 else 45
        for x in range(x_lo + 1, x_hi):
            if y in (12, 14) and x % 2 == 0:
                c.put(x, y, wood[1])  # slatted bench groove
            else:
                n = hnoise(x // 2, y, 1705)
                c.put(x, y, cedar[5] if n > 150 else (cedar[4] if n > 55 else fwood[3]))
        c.put(x_lo, y, wood[0])
        c.put(x_hi, y, wood[0])
    # Front cedar rail (y=16..17) with brass corner bolts
    for x in range(3, 45):
        c.put(x, 16, cedar[6] if x < 36 else cedar[5])
        c.put(x, 17, fwood[2])
    c.put(2, 16, wood[0])
    c.put(45, 16, wood[0])
    c.put(2, 17, dwood[0])
    c.put(45, 17, dwood[0])
    c.put(5, 17, yel[4])
    c.put(42, 17, yel[4])

    # --- BOTANICAL SPECIMENS ON TABLETOP ---
    # 1) Blooming Pink Phalaenopsis Orchid in Celadon Pot (x=4..14, y=1..14)
    # Celadon glazed pot (x=6..11, y=10..14)
    c.hline(6, 11, 10, moss[5])
    c.fill_rect(7, 11, 10, 14, moss[3])
    c.vline(7, 11, 13, moss[5])
    c.vline(10, 11, 14, moss[1])
    c.hline(7, 10, 14, moss[1])
    # Broad basal orchid leaves (x=4..13, y=8..10)
    for lx, ly, lcol in (
        (4, 9, fol[4]), (5, 8, fol[5]), (6, 9, fol[3]), (7, 9, fol[2]),
        (10, 9, fol[3]), (11, 8, fol[5]), (12, 9, fol[4]), (13, 10, fol[2]),
    ):
        c.put(lx, ly, lcol)
    # Arching flower spike & bamboo stake (y=2..8)
    c.vline(9, 4, 9, straw[3])  # stake
    for sx, sy in ((8, 8), (8, 6), (7, 4), (9, 3), (11, 2)):
        c.put(sx, sy, fol[3])
    # Three lush pink-and-white Phalaenopsis orchid blossoms
    for bx, by in ((6, 4), (9, 2), (12, 4)):
        c.put(bx - 1, by, pink[4])
        c.put(bx + 1, by, pink[3])
        c.put(bx, by - 1, pink[5])
        c.put(bx, by + 1, white[6])
        c.put(bx, by, red[3])  # crimson orchid lip

    # 2) Blooming Rare Azure-Blue Orchid in Terracotta Pot (x=15..22, y=3..14)
    c.hline(16, 21, 10, aka[5])
    c.fill_rect(17, 11, 20, 14, aka[3])
    c.vline(17, 11, 13, aka[5])
    c.hline(17, 20, 14, brick[1])
    # Sword-shaped green leaves
    for lx, ly, lcol in ((15, 9, grn[4]), (16, 8, grn[3]), (18, 9, fol[3]), (21, 8, grn[4]), (22, 9, grn[2])):
        c.put(lx, ly, lcol)
    # Spike of vivid blue Vanda orchid blooms (y=3..8)
    c.vline(18, 5, 9, fol[2])
    for bx, by in ((17, 6), (19, 4), (20, 7)):
        c.put(bx - 1, by, blue[4])
        c.put(bx + 1, by, blue[3])
        c.put(bx, by - 1, blue[5])
        c.put(bx, by, cwhite[5])  # white throat

    # 3) Sculpted Cloud-Pad Pine Bonsai in Shallow Glazed Navy Tray (x=24..35, y=1..14)
    # Rectangular ceramic bonsai tray with tiny corner feet (x=24..34, y=11..14)
    c.hline(24, 34, 11, navy[4])
    c.fill_rect(24, 12, 34, 13, navy[2])
    c.vline(25, 12, 13, navy[3])
    c.hline(25, 33, 12, moss[3])  # green moss carpet inside tray
    c.put(25, 14, navy[0])
    c.put(33, 14, navy[0])
    c.hline(26, 32, 13, navy[1])
    # Gnarled S-curved trunk & branches (cedar/wood)
    trunk_pts = [
        (29, 11, cedar[4]), (30, 11, wood[2]),
        (28, 10, cedar[5]), (29, 10, wood[3]),
        (28, 9, cedar[4]), (29, 9, wood[2]),
        (29, 8, cedar[4]), (30, 8, wood[3]),
        (30, 7, cedar[5]), (31, 7, wood[2]),
        (29, 6, cedar[4]), (30, 6, wood[2]),
        (27, 7, wood[3]), (32, 8, wood[2]),
    ]
    for tx, ty, tcol in trunk_pts:
        c.put(tx, ty, tcol)
    # Three sculpted bonsai foliage cloud pads (lower-left, lower-right, apex)
    pads = [
        (24, 28, 5, 7),  # left pad
        (31, 35, 6, 8),  # right pad
        (27, 32, 2, 5),  # apex crown pad
    ]
    for px0, px1, py0, py1 in pads:
        for py in range(py0, py1 + 1):
            for px in range(px0, px1 + 1):
                if (px in (px0, px1)) and py == py0:
                    continue
                if py == py0:
                    col = fol[5] if px < (px0 + px1) // 2 + 1 else fol[4]
                elif py == py1:
                    col = fol[1] if (px + py) % 2 == 0 else fol[2]
                else:
                    col = fol[4] if (px + py) % 3 != 0 else fol[3]
                c.put(px, py, col)
        c.put(px0 + 1, py0, fol[6])

    # 4) Bell-Shaped Glass Cloche Protecting Rare Jewel Sprout (x=36..43, y=4..14)
    # Wooden cloche coaster base (x=36..43, y=13..14)
    c.hline(36, 43, 13, cha[6])
    c.hline(36, 43, 14, wood[2])
    # Brass finial knob on top of glass dome (x=39..40, y=4)
    c.put(39, 4, yel[5])
    c.put(40, 4, cha[5])
    # Bell glass dome silhouette & interior misty tint (x=37..42, y=5..12)
    for y in range(5, 13):
        lo = 38 if y == 5 else 37
        hi = 41 if y == 5 else 42
        for x in range(lo, hi + 1):
            is_edge = x in (lo, hi) or y == 5
            if x == lo and y <= 9:
                col = white[6] if y <= 7 else glass[6]  # crisp specular arc
            elif is_edge:
                col = glass[4] if x < 41 else glass[2]
            else:
                col = glass[1] if y > 9 else glass[2]
            c.put(x, y, col)
    # Delicate jewel-orchid bud inside cloche
    c.hline(38, 41, 12, moss[2])  # moss bed
    c.put(39, 11, fol[5])
    c.put(40, 11, fol[4])
    c.put(39, 10, fol[4])
    c.put(39, 8, pink[5])
    c.put(40, 8, pink[3])
    c.put(39, 9, pink[4])
    # Re-apply bright glass highlight dot over interior
    c.put(38, 7, white[6])

    return c


# =============================================================================
# 5. fm-f18-in-seedling-heat-lamp (2x2 = 32x32 px, low_furniture)
#    어린 모종 육묘 트레이·보온등 — metal seedling tray of bright green sprouts lit by a warm amber brass grow-lamp arch
# =============================================================================


def build_seedling_heat_lamp(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 32)
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cedar = pal["cedar"]
    soil = pal["soil"]
    cha = pal["cha"]
    aka = pal["aka"]
    orn = pal["orange"]
    yel = pal["yellow"]
    grn = pal["green"]
    fol = pal["foliage"]
    midori = pal["midori"]
    white = pal["white"]

    # Ground contact shadow
    draw_ground_shadow(c, 3, 28, 28, 30, pal)

    # Compact Wooden Propagation Stand & Lower Cross-Shelf (y=21..29, x=4..27)
    c.hline(6, 25, 25, cedar[4])
    c.hline(6, 25, 26, wood[2])
    # Small brass watering can / liquid kelp bottle on lower shelf (x=11..16, y=21..25)
    c.put(13, 21, yel[4])
    c.fill_rect(12, 22, 15, 25, fol[3])
    c.vline(12, 22, 24, fol[5])
    # Terracotta mini pot pair on right of shelf (x=18..21, y=22..25)
    c.hline(18, 21, 22, aka[5])
    c.fill_rect(19, 23, 20, 25, aka[3])

    # Stand legs (x=4..6 and x=25..27, y=20..29)
    for lx in (4, 25):
        c.vline(lx, 20, 29, wood[0])
        c.vline(lx + 1, 20, 29, cedar[5] if lx < 16 else cedar[4])
        c.vline(lx + 2, 20, 29, wood[2])
        c.hline(lx, lx + 2, 29, dwood[0])

    # Galvanized Steel Seedling Propagation Tray (x=3..28, y=12..20 — rich 3/4 tray!)
    # Outer metallic rim & side carry handles
    c.hline(4, 27, 12, steel[1])
    c.stroke_rect(3, 13, 28, 20, steel[0])
    # Front steel tray wall (y=18..20) with metallic sheen & embossed ribs
    for x in range(4, 28):
        c.put(x, 18, steel[6] if x < 22 else steel[5])  # bright front top bevel
        c.put(x, 19, steel[4] if x % 4 != 0 else steel[5])
        c.put(x, 20, steel[2])
    c.vline(4, 13, 18, steel[5])
    c.vline(27, 13, 18, steel[3])
    # Brass side handles at x=2 and x=29
    for hy in (15, 16, 17):
        c.put(2, hy, yel[4] if hy < 17 else cha[4])
        c.put(29, hy, yel[3] if hy < 17 else cha[3])

    # Rich Dark Soil Propagation Cell Matrix (4 cols x 2 rows inside x=5..26, y=13..17)
    c.fill_rect(5, 13, 26, 17, soil[0])
    # Steel cell dividers (vertical at x=10, 15, 21; horizontal at y=15)
    for dx in (10, 15, 21):
        c.vline(dx, 13, 17, steel[2])
    c.hline(5, 26, 15, steel[2])
    # Moist textured soil highlights inside cells
    for sy in (14, 17):
        for sx in range(6, 26):
            if sx not in (10, 15, 21) and (sx + sy) % 2 == 0:
                c.put(sx, sy, soil[1])

    # 8 Vivid Two-Leaf Bright Green Seedlings Sprouting from Cells!
    # Back row centers: x=7, 12, 18, 23 (base y=14)
    # Front row centers: x=8, 13, 18, 24 (base y=17)
    back_sprouts = [7, 12, 18, 23]
    front_sprouts = [8, 13, 18, 24]
    for sx in back_sprouts:
        c.put(sx, 13, grn[3])  # stem
        c.put(sx - 1, 12, grn[5])  # left cotyledon leaf
        c.put(sx + 1, 12, midori[6] if sx in (12, 18) else grn[4])  # lamp-warmed leaf tip!
        c.put(sx, 12, fol[5])
    for sx in front_sprouts:
        c.put(sx, 16, grn[3])  # stem
        c.put(sx - 1, 15, grn[5])
        c.put(sx + 1, 15, yel[5] if sx in (13, 18) else grn[5])  # warm amber highlight under lamp!
        c.put(sx, 15, grn[4])
        c.put(sx - 1, 16, fol[3])

    # Warm Amber Brass Grow-Lamp Arch (y=1..14)
    # Tubular brass uprights rising from left (x=4..5) & right (x=26..27) of tray
    for y in range(4, 14):
        c.put(4, y, cha[2])
        c.put(5, y, yel[4] if y % 3 != 0 else cha[6])
        c.put(26, y, yel[3] if y % 3 != 0 else cha[5])
        c.put(27, y, cha[2])
    # Brass mounting collars on tray corners
    c.fill_rect(4, 12, 5, 13, yel[4])
    c.fill_rect(26, 12, 27, 13, cha[5])

    # Curved overhead brass arch bar (y=1..4, x=5..26)
    c.put(5, 3, yel[4])
    c.put(6, 2, yel[5])
    c.put(25, 2, yel[4])
    c.put(26, 3, cha[5])
    for x in range(7, 25):
        c.put(x, 1, yel[5] if x < 19 else yel[4])
        c.put(x, 2, cha[5] if x not in (15, 16) else cha[3])

    # Domed Hammered Copper-Brass Reflector Shade & Glowing Warm Amber Bulb (x=9..22, y=3..9)
    c.fill_rect(14, 3, 17, 4, cha[4])  # brass lamp socket neck
    c.put(15, 3, yel[5])
    # Flared reflector hood (y=5..8)
    for y, (lo, hi) in ((5, (11, 20)), (6, (10, 21)), (7, (9, 22))):
        for x in range(lo, hi + 1):
            if x == lo:
                col = cha[2]
            elif x == hi:
                col = cha[2]
            elif x <= lo + 3:
                col = yel[5] if y == 5 else aka[6]
            elif x <= (lo + hi) // 2 + 1:
                col = cha[6]
            else:
                col = cha[4]
            c.put(x, y, col)
    # Glowing amber-gold underside of reflector & warm heat bulb (y=8..9)
    c.hline(9, 22, 8, orn[5])
    c.put(9, 8, cha[3])
    c.put(22, 8, cha[3])
    for x in range(11, 21):
        c.put(x, 8, yel[5])
    # Incandescent warm amber bulb core protruding at y=9
    c.fill_rect(14, 8, 17, 9, white[6])
    c.put(13, 9, yel[5])
    c.put(18, 9, yel[5])
    c.put(15, 10, yel[5])
    c.put(16, 10, orn[5])
    # Crisp 1px binary-alpha warm light glints above the seedlings
    c.put(11, 10, yel[4])
    c.put(20, 10, yel[4])

    return c


# =============================================================================
# 6. fm-f18-in-checkered-tea-table (2x2 = 32x32 px, low_furniture)
#    체크 식탁보 시골 다과상 — square parlor table with red-white gingham cloth, porcelain teapot & scones
# =============================================================================


def build_checkered_tea_table(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 32)
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cedar = pal["cedar"]
    red = pal["red"]
    pink = pal["pink"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    cream = pal["cream"]
    blue = pal["blue"]
    cha = pal["cha"]
    yel = pal["yellow"]

    # Ground contact shadow
    draw_ground_shadow(c, 4, 27, 28, 30, pal)

    # Turned Cottage Parlor Table Legs & Cross-Stretcher (y=19..29)
    # Back inner legs (x=9..10 and x=21..22, y=20..26)
    for blx in (9, 21):
        c.vline(blx, 20, 26, wood[2])
        c.vline(blx + 1, 20, 26, dwood[0])
    # Turned wooden cross-stretcher at y=24..25
    c.hline(7, 24, 24, cedar[4])
    c.hline(7, 24, 25, wood[1])
    # Front turned oak/cedar legs (x=5..7 and x=24..26, y=19..29)
    for flx in (5, 24):
        for y in range(19, 29):
            is_bead = y in (22, 26)
            c.put(flx, y, wood[0])
            c.put(flx + 1, y, cedar[6] if is_bead else cedar[4])
            c.put(flx + 2, y, wood[2] if is_bead else wood[1])
        c.hline(flx, flx + 2, 29, dwood[0])

    # Square Parlor Table Draped in Crisp Red-and-White Gingham Cloth (y=6..21, x=3..28)
    # Matched directly to fm-in-harvest-dining-table.png!
    # 3/4 Flat Tabletop Gingham Surface (x=4..27, y=7..16)
    c.hline(5, 26, 6, red[0])
    for y in range(7, 17):
        for x in range(4, 28):
            gx = ((x - 4) // 2) % 2
            gy = ((y - 7) // 2) % 2
            if gx == 0 and gy == 0:
                col = white[6] if x < 23 else white[5]
            elif gx == 1 and gy == 1:
                col = red[2] if (x + y) % 2 == 0 else red[1]
            else:
                col = red[4] if (gx == 1) else pink[4]
            c.put(x, y, col)
        c.put(3, y, red[0] if y >= 8 else (0, 0, 0, 0))
        c.put(28, y, red[0] if y >= 8 else (0, 0, 0, 0))
        if y == 7:
            c.put(4, 7, red[0])
            c.put(27, 7, red[0])

    # Crisp table-edge fold highlight at y=16 so 3/4 top vs vertical skirt reads instantly
    for x in range(4, 28):
        gx = ((x - 4) // 2) % 2
        c.put(x, 16, white[6] if gx == 0 else red[4])

    # Hanging Pleated Gingham Skirt Overhang (x=3..28, y=17..21) — shaded 1-2 steps darker!
    for y in range(17, 21):
        for x in range(4, 28):
            gx = ((x - 4) // 2) % 2
            gy = ((y - 17) // 2) % 2
            if gx == 0 and gy == 0:
                col = cream[4] if y < 20 else cream[3]
            elif gx == 1 and gy == 1:
                col = red[0]
            else:
                col = red[2] if y < 20 else red[1]
            # Soft vertical cloth fold shadow at corners (x=5, 26)
            if x in (4, 27):
                col = red[1] if gx == 1 else cream[2]
            c.put(x, y, col)
        c.put(3, y, red[0])
        c.put(28, y, red[0])

    # Scalloped/fringed gingham hem & white tassel fringe at y=21
    for x in range(4, 28):
        if x % 2 == 0:
            c.put(x, 21, white[5] if (x // 2) % 2 == 0 else red[1])
        else:
            c.put(x, 20, red[0])

    # --- PORCELAIN TEAPOT, TEACUPS & GOLDEN SCONES ON TOP ---
    # 1) Plump Floral Porcelain Teapot (x=6..15, y=3..11)
    # Soft drop shadow on cloth
    c.hline(8, 13, 11, red[1])
    # Lid & gold finial knob
    c.put(10, 3, yel[5])
    c.put(11, 3, cha[5])
    c.hline(9, 12, 4, white[6])
    # Rounded porcelain belly (x=8..13, y=5..10)
    for y in range(5, 11):
        lo = 9 if y in (5, 10) else 8
        hi = 12 if y in (5, 10) else 13
        for x in range(lo, hi + 1):
            if x <= 10 and y <= 8:
                col = white[6]
            elif x >= 12 or y == 10:
                col = cwhite[3]
            else:
                col = white[5]
            c.put(x, y, col)
    # Delicate hand-painted blue cornflower motif on teapot belly (ZERO text!)
    c.put(10, 7, blue[4])
    c.put(11, 7, blue[3])
    c.put(10, 8, blue[3])
    c.put(11, 6, yel[4])
    # Curved spout on left (x=6..7, y=6..8) & arched handle on right (x=14..15, y=6..9)
    c.put(6, 6, white[6])
    c.put(7, 7, white[6])
    c.put(7, 8, cwhite[4])
    c.put(14, 6, white[5])
    c.put(15, 7, cwhite[4])
    c.put(15, 8, cwhite[3])
    c.put(14, 9, cwhite[3])

    # 2) Plate of Golden Scones with Clotted Cream & Berry Jam (x=16..25, y=7..12)
    c.hline(17, 24, 12, red[1])  # plate shadow
    c.fill_rect(16, 9, 25, 11, white[5])
    c.hline(17, 24, 8, white[6])
    c.hline(17, 24, 11, cwhite[3])
    # Three golden scones topped with clotted cream & ruby strawberry jam
    for sx, sy in ((17, 8), (21, 7), (20, 9)):
        c.fill_rect(sx, sy, sx + 2, sy + 1, cha[6])
        c.put(sx, sy, yel[5])  # golden baked top
        c.put(sx + 1, sy, white[6])  # clotted cream dollop
        c.put(sx + 1, sy + 1, red[3])  # strawberry jam ruby dot

    # 3) Two Porcelain Teacups & Saucers with Amber Tea (front-left x=7..11, y=12..15 & front-right x=19..23, y=13..15)
    for tx, ty in ((7, 12), (19, 13)):
        c.hline(tx, tx + 3, ty + 2, cwhite[4])  # saucer
        c.fill_rect(tx + 1, ty, tx + 2, ty + 1, white[6])
        c.put(tx + 1, ty, cha[6])  # warm amber tea surface
        c.put(tx + 3, ty + 1, white[5])  # dainty cup handle

    return c


# =============================================================================
# 7. fm-f18-in-counter-divider (3x1 = 48x16 px, low_furniture)
#    시골 상점 나무 카운터 칸막이 — waist-high paneled pine counter bar with flip-gate hinge
# =============================================================================


def build_counter_divider(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 16)
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cedar = pal["cedar"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    yel = pal["yellow"]
    pav = pal["pavement"]
    ink = pal["ink"]

    # Ground contact shadow under fixed counter & right anchor post (leaving open swing clearance under gate!)
    for x in range(0, 30):
        c.put(x, 14, ink[1])
        c.put(x, 15, pav[1])
    for x in range(30, 44):
        c.put(x, 15, pav[1])  # subtle cast shadow under raised swinging gate
    for x in range(44, 48):
        c.put(x, 14, ink[1])
        c.put(x, 15, pav[1])

    # --- LEFT FIXED PANELED PINE COUNTER SECTION (x=0..29, y=1..14) ---
    # 3/4 Honey-Pine Counter Top Bar (y=1..5, 5px = 31% of height!)
    c.hline(0, 29, 1, wood[0])
    fill_plank_surface(c, 1, 2, 28, 4, cha, seam_rows=(), seed=1707, base_idx=6)
    c.vline(0, 1, 14, wood[0])
    c.vline(29, 1, 14, dwood[0])
    c.hline(1, 28, 2, cha[7])  # sunlit north-left pine sheen
    c.hline(1, 28, 5, yel[5])  # crisp front bullnose highlight
    c.put(0, 5, wood[1])
    c.put(29, 5, wood[1])
    # Under-counter shadow lip (y=6)
    c.hline(1, 28, 6, dwood[1])

    # Waist-high Recessed Pine Wainscot Front (y=7..13, x=1..28)
    c.fill_rect(1, 7, 28, 12, cha[5])
    # Vertical stiles at x=1..2, x=14..15, x=27..28
    for sx in (1, 14, 27):
        c.vline(sx, 7, 12, cha[6])
        c.vline(sx + 1, 7, 12, cha[4])
    # Two recessed vertical-beadboard pine panels: (x=3..13) & (x=16..26)
    for px0, px1 in ((3, 13), (16, 26)):
        c.hline(px0, px1, 7, wood[2])  # top inner shadow
        c.vline(px0, 7, 11, wood[2])   # left inner shadow
        c.hline(px0, px1, 12, cha[6])  # bottom bevel catchlight
        for y in range(8, 12):
            for x in range(px0 + 1, px1 + 1):
                c.put(x, y, cha[4] if x % 2 == 0 else fwood[3])
    # Dark oak kickplate plinth (y=13..14)
    c.hline(1, 28, 13, dwood[2])
    c.hline(0, 29, 14, dwood[0])

    # --- RIGHT ANCHOR NEWEL POST (x=44..47, y=1..14) ---
    c.fill_rect(44, 1, 47, 14, wood[0])
    c.fill_rect(45, 2, 46, 4, cha[6])  # 3/4 post cap top
    c.hline(45, 46, 5, yel[5])
    for y in range(6, 13):
        c.put(45, y, cha[5])
        c.put(46, y, cha[3])
    c.hline(45, 46, 13, dwood[2])

    # --- HINGED FLIP-TOP BAR & SWINGING HALF-GATE (x=30..43) ---
    # 1px hinge seam at x=30 + Recessed flip-up pine counter leaf (x=31..43, y=2..5)
    c.hline(31, 43, 1, wood[0])
    for x in range(31, 44):
        c.put(x, 2, cedar[6] if x < 40 else cedar[5])
        c.put(x, 3, cha[6])
        c.put(x, 4, cha[7])
        c.put(x, 5, cha[4])
    c.vline(30, 2, 5, dwood[0])  # clean flip-joint gap!
    c.vline(43, 2, 5, wood[1])   # resting lip at right post

    # Heavy Brass Piano/Strap Hinge on Flip-Top Joint (x=28..32, y=2..4)
    c.fill_rect(28, 3, 32, 4, cha[5])
    c.put(28, 3, yel[5])
    c.put(30, 3, yel[5])  # brass hinge knuckle
    c.put(32, 3, yel[4])

    # Lower Swinging Saloon/Shop Half-Gate (x=31..43, y=7..12 — 2px floor clearance at y=13..14!)
    c.stroke_rect(31, 7, 43, 12, wood[1])
    c.hline(32, 42, 7, cha[6])
    c.hline(32, 42, 12, cha[5])
    # Open slatted balusters & diagonal Z-brace inside swinging gate
    for x in range(32, 43):
        for y in range(8, 12):
            if x % 2 == 0:
                c.put(x, y, cha[4] if y < 11 else fwood[2])
            else:
                c.put(x, y, ink[1])  # crisp dark gap between balusters
    # Diagonal pine Z-brace across gate (from x=32,y=11 to x=42,y=8)
    c.line(32, 11, 42, 8, cha[6])

    # Lower Brass Strap Hinge (x=28..32, y=9..10) & Right Brass Slide Latch (x=42..45, y=9..10)
    c.fill_rect(28, 9, 32, 10, cha[5])
    c.put(29, 9, yel[5])
    c.put(30, 9, yel[4])
    c.put(31, 9, yel[5])

    c.fill_rect(42, 9, 45, 10, cha[5])
    c.put(43, 9, yel[5])  # brass latch bolt knob
    c.put(44, 9, yel[4])

    return c


# =============================================================================
# 8. fm-f18-in-cellar-crate-stack (2x2 = 32x32 px, container)
#    양조장 와인 나무상자 더미 — stacked straw-lined pine shipping crates holding bottled vintages
# =============================================================================


def build_cellar_crate_stack(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 32)
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cedar = pal["cedar"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    straw = pal["straw"]
    yel = pal["yellow"]
    steel = pal["steel"]
    fol = pal["foliage"]
    grn = pal["green"]
    red = pal["red"]
    brick = pal["brick"]
    rtile = pal["rooftile"]
    glass = pal["glass"]
    cwhite = pal["coolwhite"]
    white = pal["white"]

    # Ground contact shadow
    draw_ground_shadow(c, 2, 29, 28, 30, pal)

    # --- BOTTOM WIDE PINE WINE CRATE (x=2..27, y=15..29) ---
    # Exposed left 3/4 top corner of bottom crate (x=2..6, y=15..17) with golden straw wisps
    c.fill_rect(2, 15, 6, 17, cedar[4])
    c.hline(3, 6, 15, wood[0])
    c.put(2, 16, wood[0])
    c.put(4, 16, straw[5])
    c.put(5, 16, yel[4])

    # Bottom crate front face: corner cleats & 3 horizontal pine slats (y=17..29, x=2..27)
    c.fill_rect(2, 17, 27, 29, dwood[0])
    # Horizontal slats at y=18..20, y=22..24, y=26..28
    for sy0, sy1 in ((18, 20), (22, 24), (26, 28)):
        for y in range(sy0, sy1 + 1):
            for x in range(3, 27):
                n = hnoise(x // 2, y, 1708)
                col = cedar[5] if (y == sy0 and x < 20) else (cedar[4] if n > 100 else fwood[3])
                c.put(x, y, col)
    # Straw wisps peeking through slat gaps (y=21, y=25)
    for sx, sy in ((7, 21), (8, 21), (19, 21), (20, 21), (11, 25), (22, 25)):
        c.put(sx, sy, straw[4] if sx % 2 == 0 else yel[4])

    # Vertical corner pine cleats (x=3..4 and x=25..26) + steel corner brackets
    for cx in (3, 25):
        for y in range(18, 29):
            c.put(cx, y, cha[6] if cx < 15 else cha[5])
            c.put(cx + 1, y, cha[4])
    # Riveted steel corner angles
    for bx in (3, 25):
        for by in (18, 28):
            c.put(bx, by, steel[3])
            c.put(bx + 1, by, steel[5])

    # Pictorial Purple Grape-Cluster Emblem stenciled on middle slat (x=13..16, y=21..25, ZERO text!)
    c.put(14, 21, fol[4])
    c.put(15, 21, grn[3])  # grape leaf
    for gx, gy in ((13, 22), (14, 22), (15, 22), (13, 23), (14, 23), (15, 23), (14, 24)):
        c.put(gx, gy, rtile[2] if (gx + gy) % 2 == 0 else red[1])
    c.put(13, 22, rtile[4])  # grape highlight

    # --- UPPER OFFSET STRAW-LINED VINTAGE CRATE (x=5..29, y=1..17) ---
    # Cast shadow of upper crate onto bottom crate top/front (y=17..18, x=6..27)
    c.hline(6, 27, 17, dwood[0])

    # 3/4 Open Crate Rim & Golden Straw Nest (x=5..29, y=4..11)
    c.stroke_rect(5, 4, 29, 11, wood[0])
    c.hline(6, 28, 5, cedar[4])  # back inner rim
    c.vline(6, 5, 10, cedar[5])  # left rim top
    c.vline(28, 5, 10, cedar[4]) # right rim top
    # Fluffy golden packing straw filling interior (x=7..27, y=6..10)
    for y in range(6, 11):
        for x in range(7, 28):
            n = hnoise(x, y, 1709)
            col = straw[5] if n > 190 else (yel[4] if n > 120 else (straw[3] if n > 50 else straw[2]))
            c.put(x, y, col)
    # Extra straw tufts spilling slightly over front rim (y=11)
    for sx in (8, 13, 18, 24):
        c.put(sx, 11, straw[5])
        c.put(sx + 1, 11, yel[4])

    # Upper Crate Front Face (x=5..29, y=11..16)
    c.fill_rect(5, 11, 29, 16, wood[0])
    for sy0, sy1 in ((12, 13), (15, 16)):
        for y in range(sy0, sy1 + 1):
            for x in range(6, 29):
                c.put(x, y, cedar[5] if y == sy0 and x < 24 else cedar[4])
    # Re-apply straw wisps spilling at y=11..12
    c.put(9, 12, straw[5])
    c.put(23, 12, straw[4])
    # Corner cleats on upper crate (x=6..7 and x=27..28)
    for cx in (6, 27):
        for y in range(11, 17):
            c.put(cx, y, cha[6] if cx < 16 else cha[5])
            c.put(cx + 1, y, cha[4])
    # Pictorial crimson wine-chalice stamp in center of upper crate (x=16..18, y=12..15, ZERO text!)
    c.hline(16, 18, 12, red[2])
    c.put(17, 13, red[2])
    c.vline(17, 14, 15, red[1])
    c.hline(16, 18, 15, red[2])

    # --- 6 GLEAMING BOTTLED VINTAGES IN 2 ROWS (back row + front row, y=1..10) ---
    # Back row bottles at x=9..11 (emerald), x=16..18 (burgundy), x=23..25 (emerald)
    back_bottles = [
        (9, True, red[3]),    # emerald bottle + crimson wax capsule
        (16, False, yel[5]),  # burgundy bottle + gold foil capsule
        (23, True, red[4]),   # emerald bottle + crimson wax capsule
    ]
    for bx, is_green, cap_col in back_bottles:
        c.put(bx + 1, 1, cap_col)
        c.put(bx + 1, 2, cap_col)
        body_dark = fol[0] if is_green else brick[0]
        body_mid = fol[3] if is_green else red[2]
        body_hi = grn[4] if is_green else red[4]
        c.put(bx + 1, 3, body_mid)
        c.fill_rect(bx, 4, bx + 2, 7, body_mid)
        c.vline(bx + 2, 4, 7, body_dark)
        c.vline(bx, 4, 6, body_hi)
        c.put(bx, 4, white[6])  # crisp glass specular glint

    # Front row bottles nestled slightly forward & offset: x=12..14 (burgundy), x=19..21 (emerald), x=25..27 (amber)
    front_bottles = [
        (12, "burgundy", yel[5]),
        (19, "emerald", red[4]),
        (25, "amber", red[3]),
    ]
    for bx, kind, cap_col in front_bottles:
        c.put(bx + 1, 3, cap_col)
        c.put(bx + 1, 4, cap_col)
        if kind == "emerald":
            b_dark, b_mid, b_hi = fol[1], fol[3], grn[5]
        elif kind == "burgundy":
            b_dark, b_mid, b_hi = brick[0], brick[2], red[4]
        else:
            b_dark, b_mid, b_hi = cha[2], cha[5], yel[5]
        c.put(bx + 1, 5, b_mid)
        c.fill_rect(bx, 6, bx + 2, 9, b_mid)
        c.vline(bx + 2, 6, 9, b_dark)
        c.vline(bx, 6, 8, b_hi)
        c.put(bx, 6, white[6])  # bottle shoulder glint
        c.put(bx + 1, 8, straw[5])  # tiny cream pictorial label square (no text)

    return c


# =============================================================================
# 9. fm-f18-in-iron-ingot-crate (2x2 = 32x32 px, container)
#    대장간 무쇠·구리 주괴 상자 — reinforced ironbound crate stacked with gleaming steel & copper ingots
# =============================================================================


def draw_beveled_ingot(
    c: PixelCanvas,
    x0: int,
    y0: int,
    w: int,
    is_copper: bool,
    pal: Palette,
) -> None:
    """Draw a 3D trapezoidal forge ingot (w px wide x 4 px tall) with crisp top facet & specular edge."""
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    aka = pal["aka"]
    cha = pal["cha"]
    yel = pal["yellow"]
    white = pal["white"]

    if is_copper:
        outline = aka[0]
        top_hi = aka[7]
        top_mid = aka[6]
        front_mid = aka[4]
        front_sh = aka[2]
        spec = yel[5]
    else:
        outline = steel[0]
        top_hi = ibushi[7]
        top_mid = steel[5]
        front_mid = steel[3]
        front_sh = steel[1]
        spec = white[6]

    # Row 0: narrowed top back edge
    c.hline(x0 + 1, x0 + w - 2, y0, outline)
    # Row 1: gleaming 3/4 top trapezoidal facet
    c.put(x0, y0 + 1, outline)
    c.put(x0 + w - 1, y0 + 1, outline)
    for x in range(x0 + 1, x0 + w - 1):
        c.put(x, y0 + 1, top_hi if x < x0 + w - 2 else top_mid)
    c.put(x0 + 2, y0 + 1, spec)
    if w >= 7:
        c.put(x0 + 3, y0 + 1, spec)
    # Row 2: sloped front ingot bevel
    c.put(x0, y0 + 2, outline)
    c.put(x0 + w - 1, y0 + 2, outline)
    for x in range(x0 + 1, x0 + w - 1):
        c.put(x, y0 + 2, front_mid if x < x0 + w - 2 else front_sh)
    # Row 3: dark base outline
    c.hline(x0, x0 + w - 1, y0 + 3, outline)


def build_iron_ingot_crate(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 32)
    wood = pal["wood"]
    dwood = pal["darkwood"]
    cedar = pal["cedar"]
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    aka = pal["aka"]
    cha = pal["cha"]
    ink = pal["ink"]

    # Ground contact shadow
    draw_ground_shadow(c, 2, 29, 28, 30, pal)

    # --- HEAVY IRONBOUND OAK CRATE BODY (x=3..28, y=8..29) ---
    # 3/4 Open Crate Top Rim (x=3..28, y=8..15)
    c.stroke_rect(3, 8, 28, 15, steel[0])
    c.hline(4, 27, 9, wood[4])   # back oak rim
    c.vline(4, 9, 14, wood[5])   # left oak rim
    c.vline(27, 9, 14, wood[3])  # right oak rim
    # Deep shadowed forge-charred crate interior (x=5..26, y=10..14)
    c.fill_rect(5, 10, 26, 14, ink[0])
    c.hline(5, 26, 10, dwood[1])

    # Stacked Pyramid of Gleaming Steel (Left) & Copper (Right) Ingots (y=2..14)
    # Back-bottom tier inside crate (y=9..12)
    draw_beveled_ingot(c, 5, 8, 10, is_copper=False, pal=pal)
    draw_beveled_ingot(c, 16, 8, 10, is_copper=True, pal=pal)
    # Front-middle tier inside crate (y=11..14)
    draw_beveled_ingot(c, 6, 11, 10, is_copper=False, pal=pal)
    draw_beveled_ingot(c, 16, 11, 10, is_copper=True, pal=pal)
    # Upper stacked tier rising proudly above crate rim (y=5..8)
    draw_beveled_ingot(c, 6, 5, 9, is_copper=False, pal=pal)
    draw_beveled_ingot(c, 16, 5, 9, is_copper=True, pal=pal)
    # Crown cross-stacked steel & copper ingots at apex (y=2..5)
    draw_beveled_ingot(c, 8, 2, 8, is_copper=False, pal=pal)
    draw_beveled_ingot(c, 16, 2, 8, is_copper=True, pal=pal)

    # Restore front crate rim lip cleanly in front of lower ingot bottoms (y=14..15)
    for x in range(4, 28):
        c.put(x, 14, cedar[5] if x < 22 else cedar[4])
        c.put(x, 15, wood[2])

    # Crate Front Elevation: Heavy Timber Planks + Diagonal X-Brace + Riveted Iron Straps (y=16..29, x=3..28)
    c.fill_rect(3, 16, 28, 29, dwood[0])
    for y in range(16, 28):
        for x in range(6, 26):
            if y in (19, 23):
                col = dwood[1]  # horizontal plank seam
            else:
                n = hnoise(x // 2, y, 1710)
                col = wood[4] if n > 155 else (wood[3] if n > 55 else wood[2])
            c.put(x, y, col)

    # Diagonal heavy oak cross-braces across front panel (x=6..25, y=17..27)
    for step in range(10):
        c.put(7 + step * 2, 17 + step, cedar[3])
        c.put(6 + step * 2, 17 + step, wood[4])
        c.put(24 - step * 2, 17 + step, wood[4])
        c.put(25 - step * 2, 17 + step, dwood[2])

    # Heavy Riveted Wrought-Iron Corner Straps (x=3..5 and x=26..28) & Top/Bottom Iron Bands
    for ix0 in (3, 26):
        for y in range(14, 29):
            c.put(ix0, y, steel[0] if ix0 == 3 else ibushi[3])
            c.put(ix0 + 1, y, ibushi[4] if ix0 == 3 else ibushi[2])
            c.put(ix0 + 2, y, steel[1] if ix0 == 3 else steel[0])
    # Top iron rim band (y=15..16) & bottom iron shoe band (y=27..28)
    for x in range(3, 29):
        if x not in (3, 28):
            c.put(x, 15, ibushi[4] if x < 24 else ibushi[3])
            c.put(x, 16, steel[1])
            c.put(x, 27, ibushi[3])
            c.put(x, 28, steel[1])
    c.hline(3, 28, 29, steel[0])

    # Gleaming steel rivet studs along iron straps
    rivets = [
        (4, 15), (10, 15), (21, 15), (27, 15),
        (4, 19), (27, 19), (4, 23), (27, 23),
        (4, 27), (10, 27), (21, 27), (27, 27),
    ]
    for rx, ry in rivets:
        c.put(rx, ry, steel[6])

    # Central Forged Iron Anvil Emblem Plate at X-brace intersection (x=13..18, y=20..24, ZERO text!)
    c.fill_rect(13, 20, 18, 24, steel[1])
    c.stroke_rect(13, 20, 18, 24, steel[0])
    # Tiny bright anvil silhouette
    c.hline(14, 17, 21, steel[6])  # anvil horn + face
    c.fill_rect(15, 22, 16, 22, steel[4])  # anvil waist
    c.hline(14, 17, 23, ibushi[5])  # anvil foot

    # Forged Iron Drop-Ring Carry Handles on Left (x=1..2) & Right (x=29..30) at y=18..22
    for hx, hi_col in ((1, steel[5]), (29, steel[4])):
        c.put(hx + (1 if hx == 1 else 0), 18, steel[2])
        c.vline(hx, 19, 21, hi_col)
        c.put(hx + 1, 19, steel[1])
        c.put(hx + 1, 21, steel[1])
        c.hline(hx, hx + 1, 22, steel[0])

    return c


# =============================================================================
# 10. fm-f18-in-woven-runner-rug (4x2 = 64x32 px, low_furniture, place=ground)
#     회관 수확문양 긴 복도 러그 — flat walkable woven hall runner carpet in sage-green, cream & warm russet border
# =============================================================================


def build_woven_runner_rug(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 32)
    wood = pal["wood"]
    aka = pal["aka"]
    brick = pal["brick"]
    cha = pal["cha"]
    straw = pal["straw"]
    yel = pal["yellow"]
    midori = pal["midori"]
    moss = pal["moss"]
    cream = pal["cream"]

    # Flat walkable ground runner rug (x=1..62, y=3..28)
    # Soft warm woven-selvedge outline (wood[2] / brick[2], NO harsh #000000 or heavy furniture shadow!)
    # Left & right knotted cream/straw fringe tassels along short ends (x=1..3 and x=60..62, y=5..26)
    for y in range(5, 27):
        if y % 2 == 1:
            # Knotted fringe strand
            c.put(1, y, straw[5])
            c.put(2, y, straw[4])
            c.put(3, y, straw[2])
            c.put(60, y, straw[2])
            c.put(61, y, straw[4])
            c.put(62, y, straw[5])
        else:
            # Shorter recessed knot at root of fringe
            c.put(3, y, wood[2])
            c.put(60, y, wood[2])

    # Main Woven Carpet Rectangle (x=4..59, y=3..28)
    # Outer selvedge binding (y=3 top, y=27..28 1px pile thickness at south, x=4 left, x=59 right)
    c.hline(5, 58, 3, brick[2])
    c.hline(5, 58, 27, brick[2])
    c.hline(5, 58, 28, wood[1])  # subtle 1px flat carpet pile thickness on south edge
    c.vline(4, 4, 27, brick[2])
    c.vline(59, 4, 27, brick[2])

    # 1) Warm Russet Woven Outer Border (x=5..58, y=4..26; thickness 3px top/bottom, 4px left/right)
    for y in range(4, 27):
        for x in range(5, 59):
            # Twill warp/weft stitch cadence in low-to-medium contrast russet tones
            weave = (x + y) % 2
            c.put(x, y, aka[4] if weave == 0 else brick[4])

    # Decorative woven gold-and-russet corner knots & border chevrons inside russet band
    for y in (5, 25):
        for x in range(8, 56, 4):
            c.put(x, y, cha[6])
            c.put(x + 1, y, aka[5])
    for x in (6, 57):
        for y in range(7, 24, 3):
            c.put(x, y, cha[6])

    # 2) Cream Woven Guard Band (x=9..54, y=7..23; 2px wide frame)
    for y in range(7, 24):
        for x in range(9, 55):
            weave = (x + y) % 2
            c.put(x, y, straw[5] if weave == 0 else straw[4])
    # Crisp russet-and-sage geometric running stitch along inner guard edge (x=10..53, y=8 and y=22)
    for x in range(10, 54, 2):
        c.put(x, 8, aka[4] if (x // 2) % 2 == 0 else midori[4])
        c.put(x, 22, aka[4] if (x // 2) % 2 == 0 else midori[4])
    for y in range(9, 22, 2):
        c.put(10, y, aka[4])
        c.put(53, y, aka[4])

    # Corner square rosettes in the cream guard band
    for cx, cy in ((9, 7), (53, 7), (9, 22), (53, 22)):
        c.fill_rect(cx, cy, cx + 1, cy + 1, cha[6])
        c.put(cx, cy, yel[5])

    # 3) Sage-Green Woven Center Field (x=11..52, y=9..21)
    for y in range(9, 22):
        for x in range(11, 53):
            n = hnoise(x // 2, y, 1711)
            weave = (x + y) % 2
            if weave == 0:
                col = midori[5] if n > 90 else moss[4]
            else:
                col = midori[4] if n > 70 else moss[3]
            c.put(x, y, col)

    # Subtle sage vine border inside field (y=10 and y=20)
    for x in range(13, 51):
        if x % 3 != 0:
            c.put(x, 10, midori[6])
            c.put(x, 20, midori[6])

    # 4) Three Symmetric Woven Harvest-Diamond & Wheat Medallions (centers at x=18, 31..32, 45; y=15)
    # Purely geometric/botanical woven motifs — ZERO text/letters!
    medallion_centers = [18, 31, 45]
    for idx, mcx in enumerate(medallion_centers):
        is_center = idx == 1
        w_extra = 1 if is_center else 0  # center medallion is 2px wide at core (x=31..32) so 64px rug is 100% mirror-symmetric!
        for dy in range(-4, 5):
            span = 4 - abs(dy)
            y = 15 + dy
            lo = mcx - span
            hi = mcx + w_extra + span
            for x in range(lo, hi + 1):
                dist_edge = min(x - lo, hi - x)
                if dist_edge == 0:
                    col = straw[5]  # cream diamond outline
                elif dist_edge == 1:
                    col = aka[4] if is_center else cha[5]  # warm russet/gold ring
                elif dy == 0 and mcx <= x <= mcx + w_extra:
                    col = yel[5]  # golden grain heart
                else:
                    col = cha[6] if (x + y) % 2 == 0 else yel[4]
                c.put(x, y, col)
        # Diagonal woven wheat-ear shoots extending left & right from each medallion
        for sx in (mcx - 6, mcx - 5):
            c.put(sx, 14, yel[4])
            c.put(sx, 16, yel[4])
            c.put(sx - 1, 15, straw[5])
        for sx in (mcx + w_extra + 5, mcx + w_extra + 6):
            c.put(sx, 14, yel[4])
            c.put(sx, 16, yel[4])
            c.put(sx + 1, 15, straw[5])

    # Small cream-and-russet linking lozenges between medallions (around x=25 and x=38, y=15)
    for lx in (25, 38):
        c.put(lx, 14, straw[5])
        c.put(lx, 16, straw[5])
        c.put(lx - 1, 15, straw[5])
        c.put(lx + 1, 15, straw[5])
        c.put(lx, 15, aka[4])

    return c


# =============================================================================
# Batch Specification, Verification & Staging Runner
# =============================================================================


SpriteBuilder = Callable[[Palette], PixelCanvas]

SPRITE_SPECS: List[Tuple[str, Tuple[int, int], SpriteBuilder, Dict[str, object]]] = [
    (
        "fm-f18-in-grange-rostrum-desk",
        (48, 32),
        build_grange_rostrum_desk,
        {
            "id": "fm-f18-in-grange-rostrum-desk",
            "name": "마을회관 촌장 연단 책상",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "grange",
                "town-hall",
                "rostrum",
                "lectern",
                "desk",
                "gavel",
            ],
            "description": "붉은 리본으로 묶은 황금 밀다발 문장이 양각된 참나무 전면 패널과 플루팅 기둥을 갖추고, 상판 위에 황동 의사봉·울림판·회의 장부·깃펜이 놓인 마을회관 촌장 연단 책상.",
        },
    ),
    (
        "fm-f18-in-harvest-trophy-case",
        (48, 48),
        build_harvest_trophy_case,
        {
            "id": "fm-f18-in-harvest-trophy-case",
            "name": "수확제 황금 트로피 진열장",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": [
                "farm-valley",
                "indoor",
                "grange",
                "harvest-festival",
                "trophy-case",
                "mahogany",
                "rosette",
                "cabinet",
            ],
            "description": "양개 유리문 마호가니 진열장 상단에 황금·은빛 수확제 우승컵과 파란 로제트 리본이 빛나고, 하단 선반에 특대 호박·에메랄드 멜론·과일 병조림이 전시된 수확제 트로피 진열장.",
        },
    ),
    (
        "fm-f18-in-community-banquet-row",
        (64, 32),
        build_community_banquet_row,
        {
            "id": "fm-f18-in-community-banquet-row",
            "name": "마을 잔치 긴 연회 식탁",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "grange",
                "banquet",
                "feast",
                "dining-table",
                "cider",
                "roast",
            ],
            "description": "긴 나무 벤치가 앞뒤로 놓인 삼나무 트레슬 연회 식탁 위로 윤기 나는 통구이 플래터, 버터 옥수수 접시, 격자 파이, 황금빛 사과주 피처와 잔들이 풍성하게 차려진 마을 잔치 식탁.",
        },
    ),
    (
        "fm-f18-in-bonsai-orchid-table",
        (48, 32),
        build_bonsai_orchid_table,
        {
            "id": "fm-f18-in-bonsai-orchid-table",
            "name": "온실 희귀 난초·분재 진열대",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "conservatory",
                "greenhouse",
                "orchid",
                "bonsai",
                "cloche",
                "plant-table",
            ],
            "description": "배수 살대 구조의 삼나무 온실 작업대 위에 만개한 분홍 호접란·푸른 반다 난초·구름 수관 소나무 분재·유리 클로슈 속 보석란이 진열되고 하단에 구리 분무기와 화분이 놓인 진열대.",
        },
    ),
    (
        "fm-f18-in-seedling-heat-lamp",
        (32, 32),
        build_seedling_heat_lamp,
        {
            "id": "fm-f18-in-seedling-heat-lamp",
            "name": "어린 모종 육묘 트레이·보온등",
            "type": "low_furniture",
            "w": 2,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "conservatory",
                "greenhouse",
                "seedling",
                "grow-lamp",
                "sprouts",
                "tray",
            ],
            "description": "아연도금 강철 육묘 셀 트레이에 파릇파릇하게 돋아난 어린 떡잎 모종들을 황동 아치형 보온등의 따스한 호박빛 전구와 구리 반사갓이 비추는 육묘 트레이·보온등.",
        },
    ),
    (
        "fm-f18-in-checkered-tea-table",
        (32, 32),
        build_checkered_tea_table,
        {
            "id": "fm-f18-in-checkered-tea-table",
            "name": "체크 식탁보 시골 다과상",
            "type": "low_furniture",
            "w": 2,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "parlor",
                "tea-table",
                "gingham",
                "teapot",
                "scones",
                "cottage",
            ],
            "description": "빨강·하양 깅엄 체크 식탁보가 단정히 드리워진 정사각 응접 탁자 위에 푸른 꽃무늬 백자 티포트와 찻잔 한 쌍, 클로티드 크림·딸기잼을 얹은 스콘 접시가 놓인 시골 다과상.",
        },
    ),
    (
        "fm-f18-in-counter-divider",
        (48, 16),
        build_counter_divider,
        {
            "id": "fm-f18-in-counter-divider",
            "name": "시골 상점 나무 카운터 칸막이",
            "type": "low_furniture",
            "w": 3,
            "h": 1,
            "tags": [
                "farm-valley",
                "indoor",
                "shop",
                "counter",
                "divider",
                "flip-gate",
                "pine",
                "partition",
            ],
            "description": "따뜻한 꿀빛 소나무 몰딩 패널 카운터와 황동 경첩·걸쇠로 여닫는 플립 상판 및 살대 반문(half-gate)이 결합된 허리 높이의 시골 상점 카운터 칸막이.",
        },
    ),
    (
        "fm-f18-in-cellar-crate-stack",
        (32, 32),
        build_cellar_crate_stack,
        {
            "id": "fm-f18-in-cellar-crate-stack",
            "name": "양조장 와인 나무상자 더미",
            "type": "container",
            "w": 2,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "winery",
                "cellar",
                "crate",
                "wine-bottles",
                "straw",
                "vintage",
            ],
            "description": "포도송이 문양이 찍힌 소나무 출하 상자 위로 밀짚 완충재를 가득 채운 오픈 나무상자가 비스듬히 포개져, 밀랍·금박 봉인된 에메랄드·버건디 빈티지 와인병들이 담긴 상자 더미.",
        },
    ),
    (
        "fm-f18-in-iron-ingot-crate",
        (32, 32),
        build_iron_ingot_crate,
        {
            "id": "fm-f18-in-iron-ingot-crate",
            "name": "대장간 무쇠·구리 주괴 상자",
            "type": "container",
            "w": 2,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "smithy",
                "forge",
                "crate",
                "ingots",
                "iron",
                "copper",
            ],
            "description": "리벳 박힌 연철 모서리 띠와 쇠고리 손잡이·모루 엠블럼으로 보강된 튼튼한 참나무 상자 안에 서늘하게 빛나는 강철 주괴와 붉은 광택의 구리 주괴가 층층이 쌓인 대장간 주괴 상자.",
        },
    ),
    (
        "fm-f18-in-woven-runner-rug",
        (64, 32),
        build_woven_runner_rug,
        {
            "id": "fm-f18-in-woven-runner-rug",
            "name": "회관 수확문양 긴 복도 러그",
            "type": "low_furniture",
            "place": "ground",
            "w": 4,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "grange",
                "rug",
                "runner",
                "carpet",
                "ground",
                "woven",
            ],
            "description": "차분한 세이지 그린 직조 바탕에 황금 밀이삭 다이아몬드 메달리온 3개와 크림색 가드 띠, 따뜻한 러셋 테두리 및 양끝 매듭 술을 짠 보행 가능한 회관 복도 러그.",
        },
    ),
]


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate V17 farm-valley grange, conservatory & craft interior sprites (10 Gold Standard sprites)."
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

    with tempfile.TemporaryDirectory(prefix="ogv2_v17_farm_grange_conservatory_in_") as tmp_dir:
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
                f"pb={final_rep.pure_black_pixels} "
                f"dl_span={final_rep.oklab_dl_span:.1f} adj_dl={final_rep.adj_oklab_dl:.2f} "
                f"sha256={final_rep.pixel_sha256[:16]}"
            )

    args.meta_out.write_text(
        json.dumps(meta_entries, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[OK] Wrote metadata ({len(meta_entries)} entries) -> {args.meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
