#!/usr/bin/env python3
"""
Worker V42 — occult_zombie 3/4 Quarantined Korean High-School Classroom, Science Room & School Infirmary Interiors (12 Gold Standard Sprites)
Locked palette: harness/object-gen-v2/palettes/occult-zombie.json (pv=0, av=0, #000000=0)

Reference anchors matched:
  - harness/object-gen-v2/references/mc-c-campus-aid-counter.png
  - harness/object-gen-v2/references/mc-c-campus-carrel.png
  - tiledata/occult-zombie/ogv2-f180/pieces/oz-f18-in-icu-curtain-bed.png
  - tiledata/occult-zombie/ogv2-f180/pieces/oz-f18-in-vaccine-centrifuge-bench.png

Sprites authored (16px grid, ZERO text/letters/Hanja/Hangul/numbers, emerald-green medical cross):
  1.  oz-f18-in-chalkboard-podium    (4x2 = 64x32 px, tall_furniture) — 교실 칠판·교탁 세트
  2.  oz-f18-in-school-steel-lockers (3x3 = 48x48 px, tall_furniture) — 교실 뒤편 철제 사물함장
  3.  oz-f18-in-student-desk-cluster (3x2 = 48x32 px, low_furniture)  — 어질러진 학생 책걸상 묶음
  4.  oz-f18-in-desk-chair-barricade (3x2 = 48x32 px, low_furniture)  — 교실 문 바리케이드 책걸상 더미
  5.  oz-f18-in-anatomy-model-cabinet(3x3 = 48x48 px, tall_furniture) — 과학실 인체모형·표본 진열장
  6.  oz-f18-in-pa-broadcast-console (3x2 = 48x32 px, low_furniture)  — 학교 방송실 믹서·마이크 콘솔
  7.  oz-f18-in-occult-circle-rug    (3x3 = 48x48 px, ground_deco)    — 분필·촛불 분신사바 주술진 (place="ground")
  8.  oz-f18-in-infirmary-cot-screen (3x2 = 48x32 px, low_furniture)  — 보건실 침대·커튼 가림막 (emerald green cross!)
  9.  oz-f18-in-cleaning-broom-locker(2x3 = 32x48 px, tall_furniture) — 교실 청소도구함
  10. oz-f18-in-music-room-piano-bust(3x2 = 48x32 px, tall_furniture) — 음악실 검은 피아노·석고상
  11. oz-f18-in-science-sink-burners (3x2 = 48x32 px, low_furniture)  — 과학실 흑색 실험대·알코올램프
  12. oz-f18-in-trophy-shield-case   (3x3 = 48x48 px, tall_furniture) — 본관 복도 우승기·트로피 진열장
"""

from __future__ import annotations

import argparse
import json
import math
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
DEFAULT_META_PATH = REPO_ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "meta_v42.json"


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

    def stroke_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        lo_x, hi_x = (x0, x1) if x0 <= x1 else (x1, x0)
        lo_y, hi_y = (y0, y1) if y0 <= y1 else (y1, y0)
        for x in range(lo_x, hi_x + 1):
            self.put(x, lo_y, col)
            self.put(x, hi_y, col)
        for y in range(lo_y, hi_y + 1):
            self.put(lo_x, y, col)
            self.put(hi_x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        lo, hi = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(lo, hi + 1):
            self.put(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        lo, hi = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(lo, hi + 1):
            self.put(x, y, col)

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

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        if rx <= 0 or ry <= 0:
            return
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.px[x, y] = col

    def ground_shadow_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        """Grounded bottom-right rounded shadow under furniture."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                self.put_under(x, y, col)


# =============================================================================
# 1. oz-f18-in-chalkboard-podium (64x32, tall_furniture)
# =============================================================================


def build_chalkboard_podium(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 32)
    ink = pal["ink"]
    wood = pal["wood"]
    darkwood = pal["darkwood"]
    floorwood = pal["floorwood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    midori = pal["midori"]
    foliage = pal["foliage"]
    moss = pal["moss"]
    steel = pal["steel"]
    white = pal["white"]
    coolwhite = pal["coolwhite"]
    yellow = pal["yellow"]
    pink = pal["pink"]
    teal = pal["teal"]
    navy = pal["navy"]
    red = pal["red"]

    # Ground shadow beneath raised platform (gyodan) and podium
    c.ground_shadow_rect(7, 25, 58, 31, ink[0])
    c.ground_shadow_rect(20, 29, 45, 31, ink[0])

    # --- Top center classroom PA speaker box (x=27..36, y=0..4, ZERO text) ---
    c.fill_rect(27, 0, 36, 4, steel[1])
    c.hline(28, 35, 0, steel[4])
    c.fill_rect(28, 1, 35, 3, steel[3])
    for gx in range(29, 35, 2):
        c.put(gx, 2, ink[0])
        c.put(gx + 1, 2, steel[2])
    c.put(35, 1, red[3])  # power indicator dot

    # --- Wide Korean classroom dark-green chalkboard (x=2..61, y=3..19) ---
    # 3/4 upper frame bevel (y=3..4)
    c.fill_rect(2, 3, 61, 19, darkwood[1])
    c.hline(3, 60, 3, cedar[5])
    c.hline(3, 60, 4, cedar[3])
    c.vline(2, 4, 18, darkwood[1])
    c.vline(3, 4, 18, cedar[4])
    c.vline(60, 4, 18, cedar[2])
    c.vline(61, 4, 19, darkwood[0])

    # Dark green slate surface (x=4..59, y=5..16) with top-left light & chalk-dust haze
    for y in range(5, 17):
        for x in range(4, 60):
            h = hnoise(x, y, 4201)
            dist_tl = (x - 4) * 0.35 + (y - 5) * 1.1
            if dist_tl < 14:
                col = midori[3] if h > 90 else midori[2]
            elif dist_tl < 28:
                col = midori[2] if h > 70 else foliage[1]
            else:
                col = midori[1] if h > 80 else foliage[0]
            # Wiped chalk dust streaks in middle zones
            if 9 <= x <= 24 and 7 <= y <= 14 and (h % 9 == 0):
                col = midori[3]
            if 40 <= x <= 55 and 7 <= y <= 14 and (h % 11 == 0):
                col = moss[2]
            c.put(x, y, col)

    # Side sliding auxiliary board vertical divider seams (classic Korean 3-panel board)
    c.vline(15, 5, 16, midori[0])
    c.vline(16, 5, 16, midori[3])
    c.vline(47, 5, 16, midori[0])
    c.vline(48, 5, 16, midori[3])

    # Left panel: pure geometric circle + tangent line diagram (ZERO letters/numbers)
    for ang in range(0, 360, 18):
        rad = math.radians(ang)
        cx = int(round(9.5 + 3.2 * math.cos(rad)))
        cy = int(round(10.5 + 3.0 * math.sin(rad)))
        c.put(cx, cy, coolwhite[4])
    c.line(6, 13, 13, 8, yellow[4])
    c.hline(6, 13, 13, white[4])

    # Center-left: geometric right-triangle & altitude line
    c.line(18, 14, 24, 7, white[5])
    c.hline(18, 25, 14, white[4])
    c.vline(24, 7, 14, coolwhite[4])
    c.put(23, 13, yellow[4])

    # Center-right: sine/wave oscillation curve & bar ticks (pure geometry, ZERO text)
    for wx in range(38, 46):
        wy = 10 + int(round(2.2 * math.sin((wx - 38) * 0.9)))
        c.put(wx, wy, yellow[4])
    c.hline(38, 45, 14, coolwhite[3])

    # Right panel: bulleted horizontal rule bars + yellow paper talisman corner
    c.hline(50, 57, 7, white[4])
    c.hline(50, 55, 9, coolwhite[3])
    c.hline(50, 56, 11, coolwhite[3])
    # Small yellow talisman stuck on right chalkboard frame
    c.fill_rect(56, 11, 58, 15, yellow[4])
    c.put(57, 12, red[3])
    c.put(57, 14, red[2])

    # Aluminum chalk tray protruding in 3/4 (x=3..60, y=17..19)
    c.hline(3, 60, 17, steel[5])
    c.hline(3, 60, 18, steel[3])
    c.hline(3, 60, 19, steel[1])
    # Chalk sticks & felt chalkboard eraser on tray
    c.hline(10, 12, 17, white[6])
    c.hline(14, 15, 17, yellow[5])
    c.hline(44, 45, 17, pink[4])
    # Classic green/blue chalkboard eraser (칠판지우개) at x=49..53, y=16..18
    c.fill_rect(49, 16, 53, 17, teal[3])
    c.hline(49, 53, 16, teal[4])
    c.hline(49, 53, 18, wood[2])

    # --- Raised wooden classroom platform (교단, x=6..57, y=21..29) ---
    c.stroke_rect(6, 21, 57, 29, darkwood[0])
    # Top plank surface (y=22..26)
    for y in range(22, 27):
        for x in range(7, 57):
            h = hnoise(x, y, 4202)
            plank = floorwood[3] if ((y - 22) % 2 == 0) else floorwood[2]
            if x < 16 and h > 130:
                plank = floorwood[4]
            elif x > 46 and h > 120:
                plank = floorwood[1]
            if (x % 11 == 0) and y in (23, 25):
                plank = wood[2]
            c.put(x, y, plank)
    c.hline(7, 56, 22, floorwood[4])
    # Front step riser (y=27..28)
    c.hline(7, 56, 27, wood[2])
    c.hline(7, 56, 28, darkwood[2])
    c.vline(57, 22, 29, darkwood[0])

    # --- Wooden Teacher's Lectern / Podium (교탁, x=22..41, y=12..30) ---
    # Shadow cast by podium onto platform
    c.fill_rect(21, 25, 43, 29, darkwood[1])
    # Outer podium silhouette
    c.fill_rect(22, 12, 41, 30, darkwood[0])
    # 3/4 sloped top desk surface + raised lip (y=12..18)
    c.hline(23, 40, 12, cha[6])
    for y in range(13, 18):
        for x in range(23, 41):
            col = cha[5] if (x + y < 50) else cha[4]
            if y == 17:
                col = cha[6]  # front lectura lip highlight
            c.put(x, y, col)
    # Side wings of podium top
    c.vline(23, 13, 18, cha[6])
    c.vline(40, 13, 18, cha[3])

    # Open attendance binder & wooden pointer on lectern top
    c.fill_rect(26, 13, 33, 16, navy[2])
    c.fill_rect(27, 13, 29, 15, white[5])
    c.fill_rect(30, 13, 32, 15, coolwhite[4])
    c.put(28, 14, steel[3])
    c.put(31, 14, red[3])
    # Pointer stick lying diagonally
    c.line(34, 16, 39, 13, yellow[5])

    # Front vertical paneled body of podium (y=18..29)
    c.hline(23, 40, 18, wood[1])
    for y in range(19, 30):
        for x in range(23, 41):
            col = wood[3] if x < 33 else wood[2]
            c.put(x, y, col)
    # Recessed decorative front rectangular panel (x=25..38, y=20..27)
    c.stroke_rect(25, 20, 38, 27, darkwood[2])
    for y in range(21, 27):
        for x in range(26, 38):
            c.put(x, y, cha[4] if (x < 32 and y < 25) else wood[3])
    c.hline(26, 37, 27, cha[5])
    # School brass crest emblem (geometric shield, ZERO text)
    c.fill_rect(31, 22, 32, 24, yellow[4])
    c.put(31, 22, yellow[5])
    # Bottom plinth
    c.hline(22, 41, 29, darkwood[2])
    c.hline(22, 41, 30, darkwood[0])

    return c


# =============================================================================
# 2. oz-f18-in-school-steel-lockers (48x48, tall_furniture)
# =============================================================================


def build_school_steel_lockers(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 48)
    ink = pal["ink"]
    tile = pal["tile"]
    steel = pal["steel"]
    white = pal["white"]
    coolwhite = pal["coolwhite"]
    cedar = pal["cedar"]
    wood = pal["wood"]
    navy = pal["navy"]
    orange = pal["orange"]
    yellow = pal["yellow"]
    red = pal["red"]
    brick = pal["brick"]
    teal = pal["teal"]

    # Ground shadow (bottom-right offset)
    c.ground_shadow_rect(4, 42, 46, 46, ink[0])

    # --- Locker cabinet outer box (x=3..43, y=5..44) ---
    c.fill_rect(3, 5, 43, 44, steel[0])

    # --- 3/4 Top Plane (x=4..42, y=6..12) ---
    for y in range(6, 13):
        for x in range(4, 43):
            h = hnoise(x, y, 4210)
            if y == 6:
                col = tile[6]
            elif x < 24 and y < 10:
                col = tile[5] if h > 85 else steel[5]
            else:
                col = tile[4] if h > 95 else steel[4]
            c.put(x, y, col)
    c.hline(4, 42, 12, tile[6])  # front top rim highlight
    c.hline(4, 42, 13, steel[1])  # shadow crease under rim

    # Clutter on top of lockers (cardboard art supply box + rolled tube + indoor slipper)
    # Cardboard box (x=7..18, y=2..9)
    c.fill_rect(7, 2, 18, 9, wood[1])
    c.fill_rect(8, 3, 17, 5, cedar[5])  # box 3/4 top
    c.hline(8, 17, 4, cedar[3])  # tape seam
    c.fill_rect(8, 6, 17, 8, cedar[3])  # box front
    c.vline(17, 3, 8, cedar[2])
    # Rolled blue poster tube sticking out (x=19..28, y=4..8)
    c.fill_rect(19, 5, 27, 7, teal[3])
    c.hline(19, 27, 5, teal[5])
    c.put(28, 6, white[5])
    # Forgotten white school slipper on right top (x=32..38, y=6..9)
    c.fill_rect(32, 7, 37, 9, coolwhite[4])
    c.hline(33, 36, 7, white[6])
    c.vline(34, 7, 9, navy[3])

    # --- Front 4x3 Steel Student Locker Grid (x=4..42, y=14..42) ---
    # 4 columns: [5..13], [14..22], [24..32], [33..41]
    # 3 tiers:   [14..22], [23..31], [32..40]
    c.fill_rect(4, 14, 42, 43, tile[2])
    c.vline(4, 6, 43, tile[5])
    c.vline(42, 6, 43, steel[2])

    col_ranges = [(5, 13), (14, 22), (24, 32), (33, 41)]
    row_ranges = [(14, 22), (23, 31), (32, 40)]

    for r_idx, (ry0, ry1) in enumerate(row_ranges):
        for c_idx, (cx0, cx1) in enumerate(col_ranges):
            # Skip col 1, row 1 (ajar dented door rendered right after)
            if r_idx == 1 and c_idx == 1:
                continue
            # Door border
            c.stroke_rect(cx0, ry0, cx1, ry1, steel[1])
            # Door face with top-left enamel sheen
            for y in range(ry0 + 1, ry1):
                for x in range(cx0 + 1, cx1):
                    base = tile[4] if (x - cx0 + y - ry0 < 7 and c_idx < 3) else tile[3]
                    if r_idx == 2 and y > 36:
                        base = tile[2]
                    c.put(x, y, base)
            c.hline(cx0 + 1, cx1 - 1, ry0 + 1, tile[5])
            c.vline(cx0 + 1, ry0 + 1, ry1 - 1, tile[5])
            # Blank white mini label slot (2x1 px, ZERO text) + louver vents
            c.hline(cx0 + 3, cx0 + 5, ry0 + 2, coolwhite[4])
            c.hline(cx0 + 2, cx1 - 2, ry0 + 4, steel[1])
            c.hline(cx0 + 2, cx1 - 2, ry0 + 6, steel[1])
            # Chrome recessed handle on right of door
            c.put(cx1 - 2, ry0 + 5, steel[6])
            c.put(cx1 - 2, ry0 + 6, steel[2])

    # Center vertical frame mullion
    c.vline(23, 14, 42, steel[1])

    # --- Dented / Ajar Locker Compartment (col 1, row 1: x=14..22, y=23..31) ---
    # Dark interior cavity
    c.fill_rect(14, 23, 22, 31, ink[0])
    c.fill_rect(15, 24, 19, 30, ink[1])
    # Stuffed navy/orange student backpack inside
    c.fill_rect(15, 25, 19, 30, navy[2])
    c.fill_rect(15, 26, 18, 29, navy[3])
    c.hline(16, 18, 26, orange[4])
    # Dangling orange/navy backpack strap hanging out down across row 2!
    c.line(16, 30, 15, 36, orange[3])
    c.line(17, 30, 16, 35, orange[4])
    c.put(15, 37, steel[5])  # strap buckle

    # Pried-open dented steel door swinging out in 3/4 (x=19..25, y=22..32)
    c.fill_rect(19, 23, 24, 32, steel[0])
    for y in range(24, 32):
        for x in range(20, 24):
            col = tile[5] if x == 20 else (tile[4] if x < 23 else tile[2])
            # Dent crease across middle
            if y == 28:
                col = steel[2]
            elif y == 29 and x in (21, 22):
                col = tile[6]
            c.put(x, y, col)
    c.vline(20, 23, 31, white[4])  # exposed door edge catchlight

    # --- Crooked Yellow Paper Talisman Strip sealing adjacent locker (x=25..27, y=20..26) ---
    c.fill_rect(25, 20, 27, 26, yellow[4])
    c.vline(25, 20, 25, yellow[5])
    c.put(26, 21, red[3])
    c.put(26, 23, red[2])
    c.put(26, 25, red[3])

    # Eerie dried rust/blood smudge near bottom right kickplate
    c.fill_rect(34, 39, 37, 41, brick[1])
    c.put(35, 40, red[1])

    # Bottom recessed steel plinth & corner legs (y=41..44)
    c.hline(4, 42, 41, steel[1])
    c.hline(4, 42, 42, steel[2])
    c.hline(3, 43, 43, steel[0])
    c.fill_rect(4, 43, 6, 44, steel[1])
    c.fill_rect(40, 43, 42, 44, steel[1])

    return c


# =============================================================================
# 3. oz-f18-in-student-desk-cluster (48x32, low_furniture)
# =============================================================================


def build_student_desk_cluster(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    wood = pal["wood"]
    darkwood = pal["darkwood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    steel = pal["steel"]
    white = pal["white"]
    coolwhite = pal["coolwhite"]
    teal = pal["teal"]
    blue = pal["blue"]
    yellow = pal["yellow"]
    red = pal["red"]
    brick = pal["brick"]

    # Ground shadows under left chair/desk, right desk, and knocked-over chair
    c.ground_shadow_rect(4, 22, 24, 29, ink[0])
    c.ground_shadow_rect(22, 21, 41, 28, ink[0])
    c.ground_shadow_rect(27, 23, 46, 30, ink[0])

    # --- Back-left tucked student chair peeking behind left desk (x=7..17, y=2..9) ---
    c.stroke_rect(8, 2, 16, 6, darkwood[1])
    c.fill_rect(9, 3, 15, 5, cha[4])
    c.hline(9, 15, 3, cha[6])
    c.vline(9, 6, 8, steel[2])
    c.vline(15, 6, 8, steel[2])

    # --- Left Student Desk (x=3..22, y=7..26) ---
    # Tubular steel legs & under-desk book box
    c.vline(4, 15, 25, steel[1])
    c.vline(5, 15, 25, steel[4])
    c.vline(20, 15, 25, steel[3])
    c.vline(21, 15, 25, steel[1])
    c.vline(7, 16, 22, steel[2])
    c.vline(18, 16, 22, steel[1])
    # Grey steel book-box tray under desktop (x=5..20, y=15..18)
    c.fill_rect(5, 15, 20, 18, steel[1])
    c.fill_rect(6, 16, 19, 17, steel[3])
    # Textbook corner sticking out of tray
    c.fill_rect(8, 16, 13, 17, white[5])
    c.hline(8, 12, 16, blue[3])

    # 3/4 laminated wooden desktop (x=3..22, y=7..15)
    c.stroke_rect(3, 7, 22, 15, darkwood[1])
    for y in range(8, 14):
        for x in range(4, 22):
            col = cha[6] if (x + y < 22) else (cha[5] if x < 18 else cedar[4])
            c.put(x, y, col)
    c.hline(4, 21, 14, cha[3])  # desktop thickness edge

    # Open textbook + teal zipper pencil case on left desk
    c.fill_rect(6, 9, 13, 13, blue[2])
    c.fill_rect(7, 9, 9, 12, white[6])
    c.fill_rect(10, 9, 12, 12, coolwhite[4])
    c.put(8, 10, steel[3])
    c.put(11, 10, steel[3])
    # Teal pencil case & yellow pencil
    c.fill_rect(15, 9, 19, 11, teal[3])
    c.hline(15, 19, 9, teal[5])
    c.hline(15, 18, 13, yellow[5])

    # Front-left pulled-out chair seat in front/under left desk (x=7..18, y=19..28)
    c.fill_rect(7, 19, 18, 23, darkwood[1])
    c.fill_rect(8, 20, 17, 22, cha[5])
    c.hline(8, 17, 20, cha[6])
    c.vline(8, 23, 28, steel[3])
    c.vline(9, 23, 28, steel[1])
    c.vline(16, 23, 28, steel[3])
    c.vline(17, 23, 28, steel[1])

    # --- Right Student Desk slightly askew/shifted (x=22..40, y=6..24) ---
    c.vline(23, 14, 23, steel[2])
    c.vline(24, 14, 23, steel[4])
    c.vline(38, 14, 23, steel[3])
    c.vline(39, 14, 23, steel[1])
    # Under-desk steel book box
    c.fill_rect(24, 14, 38, 17, steel[1])
    c.fill_rect(25, 15, 37, 16, steel[2])
    c.fill_rect(31, 15, 35, 16, yellow[4])

    # 3/4 wooden desktop (x=22..40, y=6..14)
    c.stroke_rect(22, 6, 40, 14, darkwood[1])
    for y in range(7, 13):
        for x in range(23, 40):
            col = cedar[5] if (x + y < 38) else cedar[4]
            c.put(x, y, col)
    c.hline(23, 39, 13, wood[3])

    # Torn notebook page & dark bloodstain on right desktop
    c.fill_rect(25, 8, 30, 11, white[5])
    c.put(25, 11, coolwhite[3])
    c.fill_rect(33, 9, 36, 11, brick[2])
    c.put(34, 10, red[2])

    # --- Knocked-over Student Chair lying sideways on floor (x=28..45, y=18..29) ---
    # Sideways wooden backrest slab on right (x=39..45, y=19..27)
    c.fill_rect(39, 19, 45, 27, darkwood[1])
    c.fill_rect(40, 20, 44, 26, cha[4])
    c.vline(40, 20, 26, cha[6])
    # Sideways wooden seat slab (x=33..37, y=19..27)
    c.fill_rect(33, 19, 37, 27, darkwood[1])
    c.fill_rect(34, 20, 36, 26, cha[5])
    c.vline(34, 20, 26, cha[6])
    # Horizontal tubular steel legs jutting left toward viewer (x=27..39)
    c.hline(27, 33, 20, steel[5])
    c.hline(27, 33, 21, steel[1])
    c.hline(27, 33, 25, steel[4])
    c.hline(27, 33, 26, steel[1])
    # Connecting frame bars to backrest
    c.hline(37, 39, 21, steel[4])
    c.hline(37, 39, 25, steel[3])
    # Rubber leg caps
    c.put(27, 20, ink[1])
    c.put(27, 25, ink[1])

    return c


# =============================================================================
# 4. oz-f18-in-desk-chair-barricade (48x32, low_furniture)
# =============================================================================


def build_desk_chair_barricade(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    wood = pal["wood"]
    darkwood = pal["darkwood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    floorwood = pal["floorwood"]
    steel = pal["steel"]
    green = pal["green"]
    foliage = pal["foliage"]
    yellow = pal["yellow"]
    white = pal["white"]
    red = pal["red"]
    brick = pal["brick"]

    # Heavy grounded barricade shadow
    c.ground_shadow_rect(3, 23, 46, 30, ink[0])

    # --- Base Left: Heavy student desk wedged upright at angle (x=4..24, y=12..28) ---
    c.vline(5, 19, 28, steel[1])
    c.vline(6, 19, 28, steel[4])
    c.vline(22, 19, 28, steel[3])
    c.vline(23, 19, 28, steel[1])
    c.fill_rect(6, 19, 22, 22, steel[2])
    c.hline(6, 22, 22, steel[0])
    # Desktop slab
    c.stroke_rect(4, 12, 24, 19, darkwood[0])
    for y in range(13, 18):
        for x in range(5, 24):
            c.put(x, y, cha[5] if (x + y < 29) else cha[4])
    c.hline(5, 23, 18, wood[2])

    # --- Base Right: Upended student desk turned on its side as shield wall (x=23..44, y=10..29) ---
    # Steel legs pointing right/back
    c.hline(36, 44, 13, steel[4])
    c.hline(36, 44, 14, steel[1])
    c.hline(36, 44, 24, steel[3])
    c.hline(36, 44, 25, steel[1])
    c.vline(41, 14, 24, steel[2])
    # Vertical wood desktop shield facing front-left (x=23..37, y=10..28)
    c.stroke_rect(23, 10, 37, 28, darkwood[0])
    for y in range(11, 28):
        for x in range(24, 37):
            h = hnoise(x, y, 4240)
            col = cedar[4] if (x < 31 and y < 20) else cedar[3]
            if x == 24 or y == 11:
                col = cedar[5]
            if h > 220:
                col = wood[3]
            c.put(x, y, col)
    # Blood handprint/splatter smear on shield desk
    c.fill_rect(28, 17, 31, 20, brick[2])
    c.put(29, 18, red[2])
    c.put(30, 21, brick[1])

    # --- Upper Tier: Inverted & stacked classroom chairs + mop handles (y=2..16) ---
    # Left upturned chair with steel legs pointing skyward (x=7..19, y=2..14)
    c.fill_rect(8, 8, 18, 13, darkwood[1])
    c.fill_rect(9, 9, 17, 12, cha[5])
    c.hline(9, 17, 9, cha[6])
    # Four upturned steel chair legs jutting upward!
    for lx in (9, 12, 15, 17):
        top_y = 2 if lx in (9, 15) else 4
        c.vline(lx, top_y, 8, steel[5] if lx in (9, 15) else steel[3])
        c.vline(lx + 1, top_y + 1, 8, steel[1])
        c.put(lx, top_y, ink[1])  # rubber foot cap at top

    # Right-center wedged chair on top of shield desk (x=25..38, y=3..12)
    c.stroke_rect(26, 5, 35, 10, darkwood[1])
    c.fill_rect(27, 6, 34, 9, cha[4])
    c.hline(27, 34, 6, cha[6])
    c.line(26, 5, 22, 2, steel[5])
    c.line(34, 5, 39, 2, steel[4])
    c.line(35, 9, 41, 7, steel[3])

    # Diagonal wooden mop & broom handles jammed across barricade (x=6..42)
    c.line(6, 24, 37, 4, yellow[4])
    c.line(6, 25, 37, 5, floorwood[3])
    # Cotton mop head at bottom-left of pole
    c.fill_rect(4, 23, 8, 27, white[3])
    c.fill_rect(5, 24, 7, 26, white[5])

    # --- Green classroom garden/fire hose lashed tightly around center (All of Us Are Dead signature!) ---
    for hx, hy in [
        (18, 11), (19, 12), (20, 13), (21, 14), (22, 15), (23, 16), (24, 17),
        (19, 15), (20, 16), (21, 17), (22, 18), (23, 19), (24, 20), (25, 21),
        (20, 19), (21, 20), (22, 21), (23, 22), (24, 23), (25, 24),
    ]:
        c.put(hx, hy, green[4] if (hx + hy) % 2 == 0 else green[3])
        c.put(hx, hy + 1, foliage[1])
    # Trailing hose coil on floor front
    c.hline(15, 22, 27, green[3])
    c.hline(15, 22, 28, foliage[1])

    return c


# =============================================================================
# 5. oz-f18-in-anatomy-model-cabinet (48x48, tall_furniture)
# =============================================================================


def build_anatomy_model_cabinet(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 48)
    ink = pal["ink"]
    wood = pal["wood"]
    darkwood = pal["darkwood"]
    cha = pal["cha"]
    glass = pal["glass"]
    cream = pal["cream"]
    kinari = pal["kinari"]
    white = pal["white"]
    brick = pal["brick"]
    red = pal["red"]
    pink = pal["pink"]
    teal = pal["teal"]
    green = pal["green"]
    yellow = pal["yellow"]
    steel = pal["steel"]

    # Ground shadow
    c.ground_shadow_rect(4, 42, 45, 46, ink[0])

    # --- Tall Science Wooden Display Cabinet Body (x=4..43, y=4..44) ---
    c.fill_rect(4, 4, 43, 44, darkwood[0])

    # 3/4 Top Crown & Roof Plane (x=4..43, y=4..10)
    c.hline(4, 43, 4, cha[5])
    for y in range(5, 10):
        for x in range(5, 43):
            col = wood[4] if (x + y < 30) else wood[3]
            if y == 9:
                col = cha[4]  # front cornice molding highlight
            c.put(x, y, col)
    c.hline(4, 43, 10, darkwood[1])

    # Dusty specimen bell-jar & skull sitting on top of cabinet (x=10..17, y=1..6 & x=31..37, y=2..6)
    c.fill_rect(11, 2, 15, 6, glass[2])
    c.vline(12, 2, 5, glass[5])
    c.fill_rect(12, 4, 14, 5, cream[5])
    c.hline(10, 16, 6, darkwood[2])
    # Small animal skull on right top
    c.fill_rect(32, 3, 35, 6, cream[5])
    c.put(32, 3, white[6])
    c.put(33, 5, ink[1])
    c.put(35, 5, ink[1])

    # Wood side stiles & center divider mullion (y=11..43)
    c.vline(5, 11, 43, wood[4])
    c.vline(6, 11, 33, wood[2])
    c.vline(41, 11, 33, wood[2])
    c.vline(42, 11, 43, darkwood[2])
    c.vline(23, 11, 43, darkwood[1])
    c.vline(24, 11, 43, wood[3])

    # --- Upper Glass Display Bays (y=11..33) ---
    # Left Bay (x=7..22, y=11..33): Eerie Anatomical Human Torso & Ribcage Model!
    c.fill_rect(7, 11, 22, 33, ink[0])
    c.fill_rect(8, 12, 21, 32, glass[0])

    # Metal stand base & rod at bottom of left bay
    c.hline(11, 18, 31, steel[4])
    c.hline(11, 18, 32, steel[2])
    c.vline(14, 28, 31, steel[5])
    c.vline(15, 28, 31, steel[2])

    # Head & skull half-section (x=12..17, y=13..18)
    c.fill_rect(12, 13, 17, 17, cream[5])
    c.fill_rect(12, 13, 14, 16, white[6])  # left skull bone highlight
    c.fill_rect(15, 14, 17, 16, brick[4])  # exposed muscle hemisphere
    c.put(13, 15, ink[1])  # dark eye socket
    c.put(16, 15, white[5])  # anatomical eyeball
    c.hline(13, 16, 17, kinari[3])  # jaw/teeth ridge
    c.fill_rect(14, 18, 15, 19, brick[3])  # neck trachea

    # Shoulders, ribcage & exposed viscera torso (x=10..19, y=19..28)
    c.fill_rect(10, 19, 19, 27, brick[3])
    c.hline(10, 19, 19, cream[5])  # clavicles
    # Left half: pale ivory ribcage bars (x=10..14, y=20..24)
    for ry in (20, 22, 24):
        c.hline(11, 14, ry, cream[6])
        c.hline(11, 14, ry + 1, brick[2])
    c.vline(14, 19, 25, kinari[5])  # sternum
    # Right half & abdomen: lungs, heart, liver & coiled viscera
    c.fill_rect(15, 20, 18, 23, pink[3])  # lung lobe
    c.put(15, 22, red[3])  # heart
    c.fill_rect(12, 25, 15, 26, red[2])  # liver
    c.fill_rect(13, 26, 17, 28, pink[4])  # intestines
    c.put(15, 27, brick[2])
    # Pelvis bone bowl
    c.hline(11, 18, 28, cream[4])

    # Subtle glass specular diagonal streaks over left pane
    c.line(8, 15, 12, 11, glass[4])
    c.line(17, 31, 21, 27, glass[3])
    c.stroke_rect(7, 11, 22, 33, wood[2])

    # Right Bay (x=25..40, y=11..33): Preserved Specimen Jars on 3 Tiers!
    c.fill_rect(25, 11, 40, 33, ink[0])
    c.fill_rect(26, 12, 39, 32, glass[0])
    # Wooden shelves at y=19 and y=26
    c.hline(26, 39, 19, wood[4])
    c.hline(26, 39, 26, wood[4])

    # Top shelf jars (y=13..18): emerald brain/organ jar + amber specimen jar
    c.fill_rect(27, 14, 31, 18, teal[2])
    c.hline(28, 30, 13, steel[4])
    c.fill_rect(28, 15, 30, 17, green[4])
    c.put(29, 16, cream[5])
    c.vline(27, 14, 18, glass[5])

    c.fill_rect(34, 13, 38, 18, yellow[2])
    c.hline(35, 37, 12, steel[4])
    c.fill_rect(35, 14, 37, 17, yellow[4])
    c.put(36, 15, brick[3])
    c.vline(34, 14, 18, glass[5])

    # Middle shelf jars (y=20..25): 3 slim formaldehyde vials
    for jx, fcol, scol in [(27, glass[3], pink[4]), (32, teal[3], cream[5]), (36, green[2], yellow[5])]:
        c.fill_rect(jx, 21, jx + 2, 25, fcol)
        c.hline(jx, jx + 2, 20, cream[3])
        c.put(jx + 1, 23, scol)
        c.put(jx, 22, glass[6])

    # Bottom shelf jars (y=27..32): wide coiled snake/amphibian jar + dark crimson jar
    c.fill_rect(27, 28, 32, 32, teal[2])
    c.hline(28, 31, 27, steel[5])
    c.hline(28, 31, 30, cream[4])
    c.hline(28, 30, 31, moss_col := pal["moss"][4])
    c.vline(27, 28, 32, glass[6])

    c.fill_rect(34, 28, 38, 32, brick[2])
    c.hline(35, 37, 27, steel[4])
    c.fill_rect(35, 29, 37, 31, red[3])
    c.put(36, 30, pink[4])
    c.vline(34, 28, 32, glass[5])

    c.line(26, 16, 30, 12, glass[4])
    c.stroke_rect(25, 11, 40, 33, wood[2])

    # Brass door handles on glass doors
    c.vline(21, 22, 24, yellow[5])
    c.vline(26, 22, 24, yellow[5])

    # --- Lower Solid Wooden Cupboard Doors (y=34..43) ---
    c.hline(5, 42, 34, cha[4])
    for lx0, lx1 in [(7, 22), (25, 40)]:
        c.stroke_rect(lx0, 35, lx1, 42, darkwood[1])
        for y in range(36, 42):
            for x in range(lx0 + 1, lx1):
                c.put(x, y, wood[3] if (x < lx0 + 8 and y < 40) else wood[2])
        c.hline(lx0 + 2, lx1 - 2, 36, cha[4])
    c.put(20, 38, yellow[4])
    c.put(27, 38, yellow[4])
    c.hline(4, 43, 43, darkwood[2])
    c.hline(4, 43, 44, darkwood[0])

    return c


# =============================================================================
# 6. oz-f18-in-pa-broadcast-console (48x32, low_furniture)
# =============================================================================


def build_pa_broadcast_console(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    kuro = pal["kuro"]
    ibushi = pal["ibushi"]
    steel = pal["steel"]
    wood = pal["wood"]
    darkwood = pal["darkwood"]
    cha = pal["cha"]
    yellow = pal["yellow"]
    orange = pal["orange"]
    red = pal["red"]
    pink = pal["pink"]
    blue = pal["blue"]
    teal = pal["teal"]
    green = pal["green"]
    glass = pal["glass"]
    white = pal["white"]

    # Ground shadow
    c.ground_shadow_rect(4, 24, 45, 30, ink[0])

    # --- Studio Broadcast Desk Body (x=3..44, y=8..29) ---
    c.fill_rect(3, 8, 44, 29, kuro[0])
    # Wooden side cheek trims (classic studio console wood cheeks)
    c.fill_rect(3, 8, 5, 29, darkwood[1])
    c.vline(4, 8, 28, cha[4])
    c.fill_rect(42, 8, 44, 29, darkwood[1])
    c.vline(42, 8, 28, wood[3])

    # 3/4 Top Desk Surface (x=5..41, y=8..18)
    for y in range(8, 19):
        for x in range(5, 42):
            col = ibushi[3] if (x + y < 34) else ibushi[2]
            if y == 8:
                col = ibushi[5]
            if y == 18:
                col = cha[5]  # padded front wrist-rest trim
            c.put(x, y, col)

    # --- Left-Center: 6-Channel Analog Audio Mixer Board (x=6..24, y=6..17) ---
    c.fill_rect(6, 6, 24, 17, kuro[1])
    c.stroke_rect(6, 6, 24, 17, kuro[3])
    c.hline(7, 23, 6, steel[5])

    # Dual warm backlit Analog VU Meters at top of mixer (x=8..14 & x=16..22, y=7..9, ZERO text)
    for vx0, vx1 in [(8, 14), (16, 22)]:
        c.fill_rect(vx0, 7, vx1, 9, yellow[4])
        c.hline(vx0 + 1, vx1 - 1, 7, yellow[5])
        c.put(vx1 - 1, 8, red[3])  # peak zone dot
        # Analog needle line
        c.line(vx0 + 3, 9, vx0 + 4, 7, ink[0])

    # EQ rotary knob rows (y=11..12)
    knob_cols = [blue[4], teal[4], yellow[4], orange[4], blue[4], white[5]]
    for idx, kx in enumerate(range(8, 20, 2)):
        c.put(kx, 11, knob_cols[idx])
        c.put(kx, 12, steel[4])

    # Vertical fader tracks & white/red fader caps (y=13..16)
    for idx, fx in enumerate(range(8, 23, 2)):
        c.vline(fx, 13, 16, ink[0])
        cap_y = 14 if idx % 2 == 0 else 15
        cap_col = red[4] if fx >= 20 else white[6]  # master stereo faders in red
        c.put(fx, cap_y, cap_col)

    # --- Center: Gooseneck PA Desk Microphone with Glowing Red ON-AIR Lamp (x=26..32, y=2..17) ---
    # Weighted trapezoidal desk mic stand base (x=26..32, y=13..17)
    c.fill_rect(26, 13, 32, 17, kuro[1])
    c.fill_rect(27, 13, 31, 15, kuro[3])
    c.hline(27, 31, 13, steel[4])
    # Glowing red ON-AIR indicator dot on base (ZERO text!)
    c.put(28, 15, red[4])
    c.put(29, 15, pink[4])
    c.put(28, 14, red[2])  # subtle red halo on base
    # Curved gooseneck stem rising and arching forward (y=2..13)
    c.vline(29, 6, 12, kuro[2])
    c.put(29, 5, steel[4])
    c.put(28, 4, kuro[3])
    c.put(27, 3, steel[5])
    # Silver mesh microphone capsule head at (25..27, 2..4)
    c.fill_rect(25, 2, 27, 4, steel[5])
    c.put(25, 2, white[6])
    c.put(26, 4, kuro[2])

    # --- Right: Stacked Broadcast Cassette/CD Deck & Studio Headphones (x=33..41, y=5..17) ---
    # Rackmount cassette/chime deck (x=33..41, y=5..13)
    c.fill_rect(33, 5, 41, 13, kuro[1])
    c.hline(33, 41, 5, steel[5])
    c.fill_rect(34, 6, 40, 8, kuro[2])
    # Cyan/green fluorescent level bar & cassette window (ZERO text)
    c.hline(34, 37, 7, glass[5])
    c.put(38, 7, green[4])
    c.fill_rect(34, 9, 37, 11, ibushi[1])
    c.put(35, 10, orange[4])  # tape reel dot
    c.put(39, 10, steel[5])
    c.put(39, 11, red[3])

    # Studio headphones resting at front-right corner (x=34..40, y=14..17)
    c.hline(35, 39, 14, kuro[2])
    c.fill_rect(34, 15, 35, 17, blue[3])
    c.fill_rect(39, 15, 40, 17, blue[3])
    c.put(34, 15, blue[5])

    # --- Lower Front Under-Desk 19-inch Equipment Rack & Knee Bay (y=19..28) ---
    c.hline(5, 41, 19, darkwood[0])
    # Left rack bay (x=6..23, y=20..27): patchbay & power conditioner
    c.fill_rect(6, 20, 23, 27, kuro[1])
    c.hline(7, 22, 21, steel[3])
    for px in range(8, 21, 2):
        c.put(px, 22, ink[0])
        c.put(px, 25, steel[4])
    c.put(21, 25, green[4])  # rack power LED
    # Dangling patch cable loop
    c.line(12, 22, 14, 26, orange[3])
    c.line(14, 26, 16, 22, orange[4])

    # Right knee-space recess & PA chime amplifier box (x=24..41, y=20..27)
    c.fill_rect(24, 20, 41, 27, ink[0])
    c.fill_rect(27, 21, 39, 26, ibushi[1])
    c.hline(27, 39, 21, ibushi[3])
    for gx in range(29, 38, 2):
        c.vline(gx, 23, 25, ink[0])

    c.hline(3, 44, 28, kuro[1])
    c.hline(3, 44, 29, ink[0])

    return c


# =============================================================================
# 7. oz-f18-in-occult-circle-rug (48x48, ground_deco, place="ground")
# =============================================================================


def build_occult_circle_rug(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 48)
    asphalt = pal["asphalt"]
    pavement = pal["pavement"]
    stone = pal["stone"]
    white = pal["white"]
    coolwhite = pal["coolwhite"]
    cream = pal["cream"]
    yellow = pal["yellow"]
    orange = pal["orange"]
    red = pal["red"]
    maple = pal["maple"]
    brick = pal["brick"]

    cx, cy = 23.5, 24.0
    rx_outer, ry_outer = 20.5, 18.5

    # --- Flat Walkable Scorched/Ashy Floor Zone under the Chalk Séance Circle ---
    # Low-contrast dark slate/ash stain (asphalt[1..3], pavement[1..2]) so white chalk pops on any floor!
    for y in range(3, 45):
        for x in range(2, 46):
            nx = (x - cx) / (rx_outer + 1.2)
            ny = (y - cy) / (ry_outer + 1.2)
            d2 = nx * nx + ny * ny
            h = hnoise(x, y, 4270)
            if d2 <= 1.02:
                if d2 > 0.90 and h < 95:
                    continue  # organic ragged chalk-dust outer edge
                if d2 < 0.35:
                    col = asphalt[1] if h > 90 else pavement[0]
                elif d2 < 0.78:
                    col = asphalt[2] if h > 110 else asphalt[1]
                else:
                    col = pavement[1] if h > 120 else asphalt[2]
                # Subtle horizontal classroom floorboard seam lines showing through
                if y % 6 == 0 and d2 < 0.88:
                    col = asphalt[0] if d2 < 0.5 else asphalt[1]
                c.put(x, y, col)

    # --- Chalk Double Concentric Séance Rings (3/4 foreshortened ellipse, ZERO text) ---
    for y in range(4, 44):
        for x in range(3, 45):
            nx = (x - cx) / rx_outer
            ny = (y - cy) / ry_outer
            r = math.sqrt(nx * nx + ny * ny)
            h = hnoise(x, y, 4271)
            # Outer chalk ring (r ~ 0.90..0.96)
            if 0.89 <= r <= 0.96:
                col = white[4] if h > 110 else coolwhite[3]
                if h < 25:
                    col = stone[3]  # chalk skip texture
                c.put(x, y, col)
            # Inner chalk ring (r ~ 0.68..0.74)
            elif 0.68 <= r <= 0.74:
                col = white[3] if h > 100 else coolwhite[2]
                c.put(x, y, col)
            # Center bullseye ritual ring (r ~ 0.16..0.23)
            elif 0.16 <= r <= 0.23:
                c.put(x, y, cream[4] if h > 90 else coolwhite[2])

    # --- Pure Geometric Inscribed Hexagram (6-pointed Star, ZERO letters/characters) ---
    r_vx, r_vy = 14.2, 12.8
    tri_a: List[Tuple[int, int]] = []
    tri_b: List[Tuple[int, int]] = []
    for k in range(3):
        a1 = math.radians(-90 + k * 120)
        a2 = math.radians(90 + k * 120)
        tri_a.append((int(round(cx + r_vx * math.cos(a1))), int(round(cy + r_vy * math.sin(a1)))))
        tri_b.append((int(round(cx + r_vx * math.cos(a2))), int(round(cy + r_vy * math.sin(a2)))))

    for i in range(3):
        p0, p1 = tri_a[i], tri_a[(i + 1) % 3]
        c.line(p0[0], p0[1], p1[0], p1[1], coolwhite[4])
        q0, q1 = tri_b[i], tri_b[(i + 1) % 3]
        c.line(q0[0], q0[1], q1[0], q1[1], white[3])

    # Geometric radial compass ticks between inner & outer chalk rings (8 directions, pure lines/dots)
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        x0 = int(round(cx + 15.2 * math.cos(rad)))
        y0 = int(round(cy + 13.7 * math.sin(rad)))
        x1 = int(round(cx + 17.6 * math.cos(rad)))
        y1 = int(round(cy + 15.8 * math.sin(rad)))
        c.line(x0, y0, x1, y1, cream[3])

    # Center ritual red-chalk / cinnabar bunshinsaba pointer cross & broken pencil in center
    c.hline(22, 25, 24, brick[4])
    c.vline(24, 22, 26, brick[4])
    # Red-barreled Bunshinsaba pencil lying across center!
    c.line(20, 26, 27, 22, red[3])
    c.put(20, 26, yellow[5])
    c.put(28, 22, cream[5])

    # --- Four Red Paper Charm Strips at Diagonal Points (pure geometric dots, ZERO text) ---
    charm_coords = [
        (10, 10, 13, 12),  # NW
        (34, 10, 37, 12),  # NE
        (9, 34, 12, 36),   # SW
        (35, 34, 38, 36),  # SE
    ]
    for x0, y0, x1, y1 in charm_coords:
        c.fill_rect(x0, y0, x1, y1, red[2])
        c.hline(x0, x1, y0, red[3])
        c.put(x0 + 1, y0 + 1, yellow[4])
        c.put(x1 - 1, y0 + 1, maple[5])

    # --- Four Lit Stubby Melted Candles at N, S, W, E Cardinal Points ---
    # Each candle is compact (3-5px tall) with melted wax pool & warm amber flame
    candles = [
        (23, 5),   # North
        (23, 40),  # South
        (5, 23),   # West
        (41, 23),  # East
    ]
    for kx, ky in candles:
        # Warm subtle glow ring on dark floor around candle base
        c.fill_ellipse(kx + 0.5, ky + 2.5, 3.2, 2.2, pavement[2])
        # Melted wax puddle
        c.fill_rect(kx - 1, ky + 2, kx + 2, ky + 3, cream[3])
        c.put(kx, ky + 3, cream[5])
        # Stubby wax body
        c.fill_rect(kx, ky, kx + 1, ky + 2, cream[5])
        c.put(kx, ky, white[6])
        # Tiny bright candle flame (2px)
        c.put(kx, ky - 2, orange[4])
        c.put(kx, ky - 1, yellow[5])
        c.put(kx + 1, ky - 1, orange[3])

    # Scattered white salt grains around inner circle
    for sx, sy in [(17, 18), (29, 17), (16, 29), (30, 30), (20, 14), (27, 33)]:
        c.put(sx, sy, white[5])

    return c


# =============================================================================
# 8. oz-f18-in-infirmary-cot-screen (48x32, low_furniture — EMERALD GREEN CROSS!)
# =============================================================================


def build_infirmary_cot_screen(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    steel = pal["steel"]
    white = pal["white"]
    coolwhite = pal["coolwhite"]
    cream = pal["cream"]
    moss = pal["moss"]
    teal = pal["teal"]
    green = pal["green"]
    foliage = pal["foliage"]

    # Ground shadows under privacy screen and iron cot + first-aid box
    c.ground_shadow_rect(2, 18, 31, 23, ink[0])
    c.ground_shadow_rect(7, 24, 46, 30, ink[0])

    # --- Back-Left: 3-Panel Folding Korean School Infirmary Privacy Screen (x=2..30, y=1..21) ---
    # Panel 1 (x=3..11, y=2..19), Panel 2 angled back (x=12..20, y=1..18), Panel 3 (x=21..29, y=2..19)
    panels = [
        (3, 2, 11, 19, True),
        (12, 1, 20, 18, False),
        (21, 2, 29, 19, True),
    ]
    for px0, py0, px1, py1, forward in panels:
        # White/chrome tubular steel frame
        c.stroke_rect(px0, py0, px1, py1, steel[2])
        c.hline(px0 + 1, px1 - 1, py0, coolwhite[5] if forward else coolwhite[3])
        c.vline(px0, py0 + 1, py1 - 1, coolwhite[4] if forward else steel[3])
        # Pale mint/celadon pleated privacy curtain fabric inside frame
        for y in range(py0 + 2, py1 - 1):
            for x in range(px0 + 1, px1):
                pleat = (x - px0) % 3
                if forward:
                    col = moss[5] if pleat == 0 else (moss[4] if pleat == 1 else moss[3])
                else:
                    col = moss[4] if pleat == 0 else (moss[3] if pleat == 1 else moss[2])
                c.put(x, y, col)
        # Caster legs at bottom of screen
        c.vline(px0 + 1, py1, py1 + 2, steel[3])
        c.put(px0 + 1, py1 + 2, ink[1])
    c.vline(28, 19, 21, steel[3])
    c.put(28, 21, ink[1])

    # --- Foreground: White Iron School Nurse's Cot with Mint Blanket (x=7..40, y=10..29) ---
    # Headboard arch on left (x=7..10, y=10..28)
    c.vline(7, 11, 28, steel[2])
    c.vline(8, 10, 28, white[6])
    c.hline(8, 10, 10, white[5])
    c.vline(10, 11, 16, coolwhite[3])

    # Mattress & bedding 3/4 top + front skirt (x=9..38, y=14..24)
    c.stroke_rect(9, 14, 38, 24, steel[2])
    # Crisp white bottom sheet & fluffy pillow on left (x=10..20, y=15..22)
    c.fill_rect(10, 15, 37, 22, white[5])
    c.hline(10, 37, 15, white[6])
    # Pillow (x=10..16, y=15..20)
    c.fill_rect(10, 15, 16, 20, coolwhite[4])
    c.fill_rect(11, 15, 15, 19, white[6])
    c.hline(11, 15, 20, coolwhite[2])

    # Folded Mint/Teal Infirmary Blanket draped over right two-thirds (x=18..37, y=15..23)
    for y in range(15, 24):
        for x in range(18, 38):
            fold = (x + y) % 5
            if x in (18, 19):
                col = white[6] if x == 18 else coolwhite[4]  # turned-back white sheet collar
            elif y < 21:
                col = teal[5] if fold == 0 else (teal[4] if fold < 3 else teal[3])
            else:
                col = teal[3] if fold < 2 else teal[2]  # front overhang shadow
            c.put(x, y, col)

    # White enameled iron bed rail & legs underneath (y=23..28)
    c.hline(8, 39, 23, coolwhite[4])
    c.hline(8, 39, 24, steel[2])
    # Footboard arch on right (x=38..40, y=12..28)
    c.vline(38, 13, 28, coolwhite[4])
    c.vline(39, 12, 28, white[6])
    c.vline(40, 13, 28, steel[2])
    c.hline(38, 39, 12, white[6])
    # Under-bed crossbar & caster wheels
    c.hline(9, 38, 26, steel[3])
    c.put(8, 29, ink[1])
    c.put(39, 29, ink[1])

    # --- Front-Right: Hard-Case School First-Aid Kit with EMERALD GREEN CROSS (x=34..45, y=18..29) ---
    # ZERO red pixels anywhere! Cross uses green[3..5].
    c.fill_rect(34, 19, 45, 29, steel[1])
    # Handle on top
    c.hline(38, 41, 18, steel[3])
    c.put(38, 19, steel[5])
    c.put(41, 19, steel[5])
    # 3/4 Box lid top (y=19..21)
    c.fill_rect(35, 19, 44, 21, white[6])
    c.hline(35, 44, 21, coolwhite[3])
    c.put(37, 21, steel[5])  # silver latch
    c.put(42, 21, steel[5])
    # Box front face (x=35..44, y=22..28)
    c.fill_rect(35, 22, 44, 28, coolwhite[4])
    c.fill_rect(35, 22, 43, 27, white[5])
    # Crisp 5x5 Emerald Green Medical Cross centered at (39..40, 25):
    # Vertical bar x=39..40, y=23..27; Horizontal bar x=38..41, y=24..26 -> clean symmetrical 3x5 / 5x3 cross:
    # Let's make exact 5x5 crisp pixel cross at center (39, 25):
    c.vline(39, 23, 27, green[4])
    c.hline(37, 41, 25, green[4])
    c.put(39, 23, green[5])  # top-left lit tip
    c.put(37, 25, green[5])  # left lit tip
    c.put(39, 25, green[4])  # core emerald green[4]
    c.put(41, 25, green[3])  # right shaded tip
    c.put(39, 27, foliage[3])  # bottom shaded tip

    return c


# =============================================================================
# 9. oz-f18-in-cleaning-broom-locker (32x48, tall_furniture)
# =============================================================================


def build_cleaning_broom_locker(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 48)
    ink = pal["ink"]
    tile = pal["tile"]
    steel = pal["steel"]
    wood = pal["wood"]
    cha = pal["cha"]
    straw = pal["straw"]
    white = pal["white"]
    coolwhite = pal["coolwhite"]
    cream = pal["cream"]
    blue = pal["blue"]
    teal = pal["teal"]
    green = pal["green"]
    yellow = pal["yellow"]

    # Ground shadow
    c.ground_shadow_rect(4, 42, 29, 46, ink[0])

    # --- Tall Classroom Cleaning Closet Body (x=4..25, y=5..44) ---
    c.fill_rect(4, 5, 25, 44, steel[0])

    # 3/4 Top Plane (x=5..24, y=6..11)
    for y in range(6, 12):
        for x in range(5, 25):
            col = tile[5] if (x + y < 22) else tile[4]
            if y == 6:
                col = tile[6]
            c.put(x, y, col)
    c.hline(5, 24, 11, tile[6])
    c.hline(5, 24, 12, steel[1])

    # Top clutter: green trigger spray bottle + folded yellow dust cloth (y=1..9)
    # Green spray bottle (x=8..11, y=1..8)
    c.fill_rect(8, 4, 11, 8, green[3])
    c.vline(8, 4, 8, green[5])
    c.fill_rect(9, 2, 10, 3, white[6])
    c.hline(8, 11, 1, white[5])  # nozzle trigger
    # Folded yellow rag (x=14..21, y=6..9)
    c.fill_rect(14, 6, 21, 9, yellow[4])
    c.hline(14, 20, 6, yellow[5])
    c.hline(14, 21, 9, yellow[2])

    # Cabinet side stiles
    c.vline(5, 13, 43, tile[5])
    c.vline(24, 13, 43, steel[2])

    # --- Left Closed Steel Door (x=6..14, y=13..41) ---
    c.stroke_rect(6, 13, 14, 41, steel[1])
    for y in range(14, 41):
        for x in range(7, 14):
            col = tile[4] if (x < 11 and y < 30) else tile[3]
            if y > 36:
                col = tile[2]
            c.put(x, y, col)
    c.vline(7, 14, 40, tile[5])
    # Top & bottom louver vents (ZERO text)
    for vy in (16, 18, 20, 36, 38):
        c.hline(8, 12, vy, steel[1])
        c.hline(8, 12, vy + 1, tile[5])
    # Vertical chrome handle
    c.vline(13, 25, 28, steel[6])

    # --- Right Half: Dark Open Closet Interior Packed with Broom, Mop, Bucket & Dustpan (x=15..23, y=13..42) ---
    c.fill_rect(15, 13, 23, 42, ink[0])
    c.fill_rect(16, 14, 22, 41, ink[1])
    # Top interior shelf holding extra white rags (y=14..18)
    c.hline(16, 22, 18, wood[3])
    c.fill_rect(17, 15, 21, 17, coolwhite[4])
    c.hline(17, 20, 15, white[6])

    # Wooden broom leaning inside (x=16..19, y=19..40) — bristles at bottom!
    c.line(18, 19, 17, 34, cha[5])
    c.fill_rect(16, 34, 19, 36, green[3])  # green plastic broom cap
    c.fill_rect(15, 37, 19, 41, straw[4])  # broom bristles
    c.vline(16, 37, 41, straw[5])
    c.vline(18, 37, 41, straw[2])

    # Metal mop stick & cotton mop head leaning beside it (x=20..22, y=20..36)
    c.vline(21, 20, 35, steel[5])
    c.put(21, 20, teal[4])  # hanging cap

    # Blue plastic mop bucket & teal metal dustpan at bottom right (x=18..24, y=34..42)
    c.fill_rect(18, 35, 23, 41, blue[3])
    c.hline(18, 23, 35, blue[5])
    c.vline(18, 35, 41, blue[4])
    c.vline(23, 35, 41, blue[1])
    # White mop strands stuffed in bucket
    c.fill_rect(19, 33, 22, 35, cream[5])
    c.put(20, 33, white[6])
    # Teal dustpan peeking out on floor front (x=14..18, y=41..44)
    c.fill_rect(14, 41, 18, 44, teal[3])
    c.hline(14, 18, 41, teal[5])

    # --- Right Steel Door Swung Open in 3/4 Perspective (x=23..28, y=11..44) ---
    c.fill_rect(23, 12, 28, 44, steel[0])
    for y in range(13, 43):
        for x in range(24, 28):
            col = tile[5] if x == 24 else (tile[3] if x < 27 else tile[2])
            c.put(x, y, col)
    c.vline(24, 12, 43, white[4])  # door inner edge catchlight
    c.vline(26, 25, 28, steel[6])  # exterior door handle on angled face

    # Cabinet bottom kickplate
    c.hline(5, 23, 42, steel[2])
    c.hline(4, 23, 43, steel[0])

    return c


# =============================================================================
# 10. oz-f18-in-music-room-piano-bust (48x32, tall_furniture)
# =============================================================================


def build_music_room_piano_bust(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    kuro = pal["kuro"]
    navy = pal["navy"]
    steel = pal["steel"]
    white = pal["white"]
    coolwhite = pal["coolwhite"]
    cream = pal["cream"]
    wood = pal["wood"]
    cha = pal["cha"]
    yellow = pal["yellow"]
    red = pal["red"]
    brick = pal["brick"]

    # Ground shadow
    c.ground_shadow_rect(4, 25, 45, 31, ink[0])

    # --- Glossy Ebony Upright Piano Body (x=4..43, y=7..30) ---
    c.fill_rect(4, 7, 43, 29, ink[0])

    # 3/4 Piano Top Lid (x=5..42, y=7..11) with cool lacquer specular sheen
    for y in range(7, 12):
        for x in range(5, 43):
            col = kuro[2] if (x + y < 32) else kuro[1]
            # Diagonal glossy reflection across ebony lid
            if 16 <= x + y <= 19 or 38 <= x + y <= 40:
                col = kuro[4]
            if y == 7:
                col = kuro[4]
            if y == 11:
                col = kuro[5]  # front lid bevel catchlight
            c.put(x, y, col)

    # White embroidered lace runner strip across right half of lid (x=25..40, y=8..11)
    c.fill_rect(26, 8, 39, 10, cream[4])
    for lx in range(26, 40, 2):
        c.put(lx, 11, white[5])  # lace fringe

    # --- Classical White Plaster Bust (석고상 — Agrippa/Beethoven) on Left of Piano Top (x=9..18, y=0..10) ---
    # Pedestal socle base (x=11..16, y=8..10)
    c.fill_rect(11, 8, 16, 10, coolwhite[2])
    c.hline(11, 15, 8, white[5])
    c.vline(13, 7, 8, coolwhite[3])
    # Draped plaster shoulders/chest (x=9..18, y=5..8)
    c.fill_rect(9, 6, 18, 8, coolwhite[3])
    c.fill_rect(10, 5, 15, 7, white[5])
    c.put(10, 6, white[6])
    c.vline(17, 6, 8, coolwhite[1])
    # Sculpted curly classical head & brow (x=11..16, y=0..5)
    c.fill_rect(11, 1, 16, 5, coolwhite[3])
    c.fill_rect(11, 0, 15, 2, white[6])  # lit curly hair crown
    c.put(16, 1, coolwhite[2])
    c.fill_rect(12, 2, 14, 5, white[5])  # lit cheek & nose bridge
    # Deep chiaroscuro eye hollows & chin shadow
    c.put(12, 3, coolwhite[1])
    c.put(14, 3, coolwhite[1])
    c.put(13, 4, white[6])  # nose highlight
    c.hline(12, 15, 5, coolwhite[2])

    # --- Wooden Pyramidal Mechanical Metronome on Right of Piano Top (x=30..36, y=2..9) ---
    c.line(33, 2, 30, 9, dark_m := wood[1])
    c.line(33, 2, 36, 9, dark_m)
    for my in range(3, 10):
        half = (my - 2) // 2
        for mx in range(33 - half, 33 + half + 1):
            c.put(mx, my, cha[5] if mx <= 33 else wood[3])
    # Recessed brass scale & angled silver pendulum needle
    c.vline(33, 4, 8, yellow[3])
    c.line(33, 8, 35, 3, steel[6])
    c.put(34, 5, yellow[5])  # sliding weight

    # --- Upper Piano Front Panel & Blank Sheet Music Stand (y=12..16) ---
    for y in range(12, 17):
        for x in range(5, 43):
            col = kuro[1]
            if x in (5, 42):
                col = kuro[3]
            elif 12 <= x + y <= 15:
                col = kuro[3]  # subtle lacquer sheen
            c.put(x, y, col)
    c.stroke_rect(7, 13, 40, 16, ink[1])

    # Open blank sheet music pages in center (x=19..28, y=11..16 — faint staff lines ONLY, ZERO text)
    c.fill_rect(19, 11, 23, 16, white[5])
    c.fill_rect(24, 11, 28, 16, coolwhite[4])
    c.hline(20, 22, 13, coolwhite[2])
    c.hline(20, 22, 15, coolwhite[2])
    c.hline(25, 27, 13, coolwhite[2])
    c.put(26, 14, brick[3])  # eerie dried blood smudge on music sheet

    # --- Protruding Keyboard Bed (x=3..44, y=17..22) ---
    # Side cheek blocks (x=3..5 and x=42..44)
    c.fill_rect(3, 16, 6, 23, ink[0])
    c.vline(4, 16, 22, kuro[4])
    c.fill_rect(41, 16, 44, 23, ink[0])
    c.vline(42, 16, 22, kuro[3])

    # Red felt strip at back of keys
    c.hline(6, 41, 17, red[2])
    # Ivory white keys (x=6..41, y=18..20)
    for kx in range(6, 42):
        c.vline(kx, 18, 20, white[6] if kx % 2 == 0 else cream[4])
    # Ebony black sharp keys in 2-3 piano grouping pattern (y=18..19)
    for kx in range(7, 40):
        mod = (kx - 7) % 7
        if mod in (0, 2, 4, 5):
            c.vline(kx, 18, 19, ink[0])
    # Eerie crimson bloodstain on high treble keys!
    c.put(37, 19, red[3])
    c.put(38, 20, brick[3])

    # Keybed front rail (y=21..22)
    c.hline(4, 43, 21, kuro[3])
    c.hline(4, 43, 22, ink[0])

    # --- Lower Soundboard Front Panel, Toe Blocks & 3 Brass Pedals (y=23..30) ---
    for y in range(23, 29):
        for x in range(6, 42):
            c.put(x, y, kuro[1] if x < 26 else ink[1])
    c.stroke_rect(9, 24, 38, 27, ink[2])
    # Front support legs / toe blocks on left & right
    c.fill_rect(5, 23, 7, 30, ink[0])
    c.vline(5, 23, 29, kuro[4])
    c.fill_rect(40, 23, 42, 30, ink[0])
    c.vline(41, 23, 29, kuro[3])
    # Three gleaming brass pedals at bottom center (x=21..26, y=28..29)
    for px in (21, 23, 25):
        c.put(px, 28, yellow[4])
        c.put(px, 29, yellow[5])
    c.hline(6, 41, 29, ink[0])

    return c


# =============================================================================
# 11. oz-f18-in-science-sink-burners (48x32, low_furniture)
# =============================================================================


def build_science_sink_burners(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    asphalt = pal["asphalt"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    wood = pal["wood"]
    darkwood = pal["darkwood"]
    cha = pal["cha"]
    glass = pal["glass"]
    blue = pal["blue"]
    teal = pal["teal"]
    orange = pal["orange"]
    yellow = pal["yellow"]
    white = pal["white"]
    coolwhite = pal["coolwhite"]

    # Ground shadow
    c.ground_shadow_rect(4, 24, 45, 30, ink[0])

    # --- Heavy Black Slate Korean School Science Table Base (x=3..44, y=9..29) ---
    # Wooden cabinet base underneath (x=4..43, y=18..29)
    c.fill_rect(4, 18, 43, 29, darkwood[0])
    c.vline(5, 18, 28, cha[4])
    c.vline(42, 18, 28, wood[2])

    # Left plumbing cupboard door (x=6..17, y=19..27)
    c.stroke_rect(6, 19, 17, 27, darkwood[1])
    for y in range(20, 27):
        for x in range(7, 17):
            c.put(x, y, wood[3] if x < 13 else wood[2])
    c.put(15, 23, steel[5])

    # Center & right lab drawers + knee/stool recess (x=19..41, y=19..27)
    for dx0, dx1 in [(19, 29), (31, 41)]:
        # Top drawer
        c.stroke_rect(dx0, 19, dx1, 22, darkwood[1])
        c.fill_rect(dx0 + 1, 20, dx1 - 1, 21, cha[4])
        c.hline(dx0 + 4, dx1 - 4, 20, steel[5])
        # Lower cabinet panel
        c.stroke_rect(dx0, 23, dx1, 27, darkwood[1])
        c.fill_rect(dx0 + 1, 24, dx1 - 1, 26, wood[2])
    c.hline(4, 43, 28, darkwood[2])
    c.hline(4, 43, 29, darkwood[0])

    # --- 3/4 Acid-Resistant Black Slate Tabletop (x=3..44, y=9..18) ---
    c.stroke_rect(3, 9, 44, 18, ink[0])
    for y in range(10, 17):
        for x in range(4, 44):
            h = hnoise(x, y, 4311)
            if x + y < 26:
                col = asphalt[3] if h > 110 else asphalt[2]
            else:
                col = asphalt[2] if h > 130 else asphalt[1]
            c.put(x, y, col)
    c.hline(4, 43, 9, kuro[4])   # back slate bevel
    c.hline(4, 43, 16, kuro[4])  # front slate edge highlight
    c.hline(4, 43, 17, ink[1])   # thick slate slab front edge

    # --- Left: Recessed Lab Sink Basin & Chrome Gooseneck Water Tap (x=6..16, y=2..15) ---
    # Sink basin (x=6..15, y=11..15)
    c.stroke_rect(6, 11, 15, 15, kuro[3])
    c.fill_rect(7, 12, 14, 14, ink[0])
    c.hline(7, 14, 12, ink[1])
    c.put(11, 14, steel[3])  # drain hole
    # Tall curved chrome swan-neck lab faucet (x=9..13, y=2..11)
    c.vline(10, 4, 11, steel[5])
    c.vline(11, 4, 11, steel[2])
    c.hline(8, 12, 10, steel[4])  # cross valve handles
    c.hline(10, 13, 3, steel[6])
    c.put(11, 2, white[6])  # top arc specular
    c.vline(13, 4, 6, steel[5])
    c.put(13, 8, teal[5])   # turquoise chemical water droplet!

    # --- Center: Iron Tripod Stand + Glass Beakers with Colored Reagents (x=18..31, y=5..15) ---
    # Glass beaker 1 (left-center, emerald-teal reagent, x=18..22, y=9..14)
    c.fill_rect(18, 9, 22, 14, glass[3])
    c.fill_rect(19, 11, 21, 13, teal[4])
    c.hline(18, 22, 9, white[5])
    c.vline(18, 9, 14, glass[6])

    # Wire-gauze iron tripod & round boiling flask (x=24..30, y=5..15)
    c.vline(24, 11, 15, kuro[2])
    c.vline(29, 11, 15, kuro[2])
    c.vline(27, 12, 15, ink[1])
    c.hline(24, 29, 11, steel[5])  # ceramic wire gauze pad
    # Boiling Erlenmeyer / round flask on tripod (x=25..28, y=5..10)
    c.vline(26, 5, 7, glass[5])
    c.vline(27, 5, 7, glass[3])
    c.fill_rect(25, 8, 28, 10, orange[4])  # warm amber reagent
    c.put(25, 8, white[6])
    c.put(26, 9, yellow[5])

    # --- Right: Faceted Glass Alcohol Lamp with Glowing Blue Flame (x=33..40, y=5..15) ---
    # Faceted glass alcohol reservoir bulb (x=34..39, y=11..15)
    c.fill_rect(34, 12, 39, 15, glass[4])
    c.fill_rect(35, 11, 38, 14, coolwhite[4])
    c.put(35, 12, white[6])
    c.hline(34, 39, 15, glass[2])
    # Brass wick holder neck (x=36..37, y=10)
    c.hline(36, 37, 10, yellow[4])
    # Glass snuffer cap resting beside lamp (x=40..42, y=13..15)
    c.fill_rect(40, 13, 42, 15, glass[5])
    c.put(40, 13, white[6])

    # Vivid glowing blue-cyan alcohol flame (x=35..38, y=5..9)!
    c.fill_ellipse(36.5, 7.5, 2.2, 2.4, blue[3])
    c.vline(36, 5, 9, blue[5])
    c.vline(37, 6, 9, glass[5])
    c.put(36, 7, glass[6])
    c.put(36, 8, white[6])  # bright hot inner core

    return c


# =============================================================================
# 12. oz-f18-in-trophy-shield-case (48x48, tall_furniture)
# =============================================================================


def build_trophy_shield_case(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 48)
    ink = pal["ink"]
    wood = pal["wood"]
    darkwood = pal["darkwood"]
    cha = pal["cha"]
    navy = pal["navy"]
    glass = pal["glass"]
    yellow = pal["yellow"]
    orange = pal["orange"]
    red = pal["red"]
    blue = pal["blue"]
    steel = pal["steel"]
    white = pal["white"]

    # Ground shadow
    c.ground_shadow_rect(4, 42, 45, 46, ink[0])

    # --- Tall School Hallway Trophy & Banner Case Body (x=3..44, y=4..44) ---
    c.fill_rect(3, 4, 44, 44, darkwood[0])

    # Top decorative brass eagle/laurel finial at center crown (x=21..26, y=1..4)
    c.hline(21, 26, 2, yellow[4])
    c.hline(22, 25, 1, yellow[5])
    c.fill_rect(23, 2, 24, 4, orange[4])

    # 3/4 Polished Wood Crown Cornice & Top Plane (x=3..44, y=4..10)
    c.hline(3, 44, 4, cha[6])
    for y in range(5, 10):
        for x in range(4, 44):
            col = cha[4] if (x + y < 30) else wood[3]
            if y == 9:
                col = cha[5]
            c.put(x, y, col)
    c.hline(3, 44, 10, darkwood[1])

    # Wood side stiles & center divider (y=11..43)
    c.vline(4, 11, 43, cha[4])
    c.vline(5, 11, 35, wood[2])
    c.vline(42, 11, 35, wood[2])
    c.vline(43, 11, 43, darkwood[2])
    c.vline(20, 11, 35, darkwood[1])
    c.vline(21, 11, 35, wood[3])

    # --- Left Glass Bay (x=6..19, y=11..35): Crimson & Royal-Blue Championship Pennant Banner (우승기) ---
    c.fill_rect(6, 11, 19, 35, navy[0])
    c.fill_rect(7, 12, 18, 34, ink[0])

    # Horizontal brass crossbar & suspension cords (y=13..15)
    c.hline(8, 17, 14, yellow[5])
    c.put(12, 12, yellow[4])
    c.line(12, 12, 9, 14, yellow[3])
    c.line(13, 12, 16, 14, yellow[3])

    # Crimson velvet championship banner with royal-blue border & golden fringe (x=9..16, y=15..30, ZERO text!)
    c.fill_rect(9, 15, 16, 29, red[2])
    c.stroke_rect(9, 15, 16, 29, blue[3])
    c.fill_rect(10, 16, 15, 28, red[3])
    # Pure geometric golden laurel diamond crest in center (x=11..14, y=19..24, ZERO letters)
    c.hline(12, 13, 19, yellow[5])
    c.vline(11, 20, 22, yellow[4])
    c.vline(14, 20, 22, yellow[4])
    c.hline(12, 13, 23, yellow[4])
    c.put(12, 21, white[6])
    # Golden bottom tassels/fringe (y=30..31)
    for fx in range(9, 17):
        c.put(fx, 30, yellow[5] if fx % 2 == 0 else orange[4])
    c.vline(12, 31, 33, steel[4])  # flagpole stand base
    c.hline(10, 14, 33, yellow[4])

    # Subtle intact glass reflection on left bay
    c.line(7, 17, 12, 12, glass[4])
    c.stroke_rect(6, 11, 19, 35, wood[2])

    # --- Right Wide Glass Bay (x=22..41, y=11..35): Trophies, Shields, Medals & Cracked Glass! ---
    c.fill_rect(22, 11, 41, 35, navy[0])
    c.fill_rect(23, 12, 40, 34, ink[0])
    # Glass display shelves at y=20 and y=28
    c.hline(23, 40, 20, glass[5])
    c.hline(23, 40, 28, glass[5])

    # Top shelf (y=13..19): Tall Gold Championship Cup + Silver Cup + Shield Plaque
    # Tall gold cup (x=25..29, y=13..19)
    c.fill_rect(26, 13, 28, 16, yellow[4])
    c.put(26, 13, white[6])
    c.put(25, 14, yellow[5])  # left ear handle
    c.put(29, 14, orange[4])  # right ear handle
    c.vline(27, 17, 18, orange[4])
    c.hline(26, 28, 19, wood[3])
    # Silver cup (x=31..34, y=14..19)
    c.fill_rect(32, 14, 33, 17, steel[6])
    c.put(31, 15, steel[5])
    c.put(34, 15, steel[4])
    c.hline(32, 33, 19, wood[2])
    # Wooden shield plaque with blank brass medallion (x=36..39, y=14..19)
    c.fill_rect(36, 14, 39, 18, cha[3])
    c.fill_rect(37, 15, 38, 17, yellow[4])

    # Middle shelf (y=21..27): Wide two-handled gold chalice + 2 ribboned medals
    c.fill_rect(25, 22, 29, 25, yellow[5])
    c.put(24, 23, yellow[4])
    c.put(30, 23, orange[4])
    c.hline(26, 28, 26, orange[3])
    c.hline(25, 29, 27, wood[3])
    # Ribboned medals on stands (x=33..35 & x=37..39, ZERO numbers)
    for mx, rcol, mcol in [(33, red[3], yellow[5]), (37, blue[4], steel[6])]:
        c.line(mx, 22, mx + 1, 24, rcol)
        c.line(mx + 2, 22, mx + 1, 24, rcol)
        c.fill_rect(mx, 25, mx + 1, 26, mcol)

    # Bottom shelf (y=29..34): Tilted/fallen trophy cup + wooden shield
    c.fill_rect(25, 30, 28, 33, cha[4])
    c.fill_rect(26, 31, 27, 32, yellow[5])
    # Fallen brass cup lying on its side (x=31..37, y=31..33)
    c.fill_rect(33, 31, 37, 33, yellow[4])
    c.hline(33, 36, 31, yellow[5])
    c.hline(31, 32, 32, wood[3])

    # --- Dramatic Spiderweb Crack Across Right Glass Pane (centered around (34, 21)) ---
    c.line(34, 21, 29, 16, glass[6])
    c.line(34, 21, 39, 15, white[6])
    c.line(34, 21, 40, 24, glass[6])
    c.line(34, 21, 31, 29, white[5])
    c.line(34, 21, 38, 31, glass[5])
    # Tiny dark jagged missing glass hole at impact center
    c.fill_rect(33, 20, 34, 21, ink[0])
    c.put(35, 20, white[6])

    c.stroke_rect(22, 11, 41, 35, wood[2])

    # --- Lower Wooden Base Cabinets (y=36..43) ---
    c.hline(4, 43, 36, cha[4])
    for lx0, lx1 in [(6, 19), (22, 31), (32, 41)]:
        c.stroke_rect(lx0, 37, lx1, 42, darkwood[1])
        for y in range(38, 42):
            for x in range(lx0 + 1, lx1):
                c.put(x, y, wood[3] if y < 40 else wood[2])
        c.put(lx1 - 2, 39, yellow[4])
    c.hline(3, 44, 43, darkwood[2])
    c.hline(3, 44, 44, darkwood[0])

    return c


# =============================================================================
# Sprite Registry & Exact Metadata (12 Items)
# =============================================================================

SpriteSpec = Tuple[
    str,
    Tuple[int, int],
    Callable[[Palette], PixelCanvas],
    Dict[str, object],
]

SPRITE_SPECS: List[SpriteSpec] = [
    (
        "oz-f18-in-chalkboard-podium",
        (64, 32),
        build_chalkboard_podium,
        {
            "id": "oz-f18-in-chalkboard-podium",
            "name": "교실 칠판·교탁 세트",
            "type": "tall_furniture",
            "w": 4,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "school",
                "classroom",
                "chalkboard",
                "podium",
                "tall-furniture",
            ],
            "description": "상단 방송 스피커와 분필받이·칠판지우개가 달린 진녹색 한국 교실 칠판(순수 기하 도형 판서) 앞에 목재 교단과 출석부 놓인 교탁이 배치된 교실 전면 세트.",
        },
    ),
    (
        "oz-f18-in-school-steel-lockers",
        (48, 48),
        build_school_steel_lockers,
        {
            "id": "oz-f18-in-school-steel-lockers",
            "name": "교실 뒤편 철제 사물함장",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": [
                "occult-zombie",
                "indoor",
                "school",
                "classroom",
                "lockers",
                "talisman",
                "tall-furniture",
            ],
            "description": "청회색 교실 뒤편 12칸 철제 사물함장으로, 찌그러져 반쯤 열린 문틈 사이로 학생 배낭 끈이 늘어져 나오고 옆 칸 이음매에 노란 부적이 붙어 있는 기물.",
        },
    ),
    (
        "oz-f18-in-student-desk-cluster",
        (48, 32),
        build_student_desk_cluster,
        {
            "id": "oz-f18-in-student-desk-cluster",
            "name": "어질러진 학생 책걸상 묶음",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "school",
                "classroom",
                "desk",
                "chair",
                "low-furniture",
            ],
            "description": "펼쳐진 교과서와 필통, 검붉은 얼룩이 남은 목재 상판·철제 프레임 한국식 학생 책상 한 쌍과 바닥에 옆으로 쓰러진 의자 묶음.",
        },
    ),
    (
        "oz-f18-in-desk-chair-barricade",
        (48, 32),
        build_desk_chair_barricade,
        {
            "id": "oz-f18-in-desk-chair-barricade",
            "name": "교실 문 바리케이드 책걸상 더미",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "school",
                "classroom",
                "barricade",
                "survivor",
                "low-furniture",
            ],
            "description": "모로 세운 학생 책상과 뒤집어 얹은 의자 다리들 사이로 대걸레 자루를 꽂고 녹색 호스로 단단히 동여맨 교실 생존자 방어 바리케이드.",
        },
    ),
    (
        "oz-f18-in-anatomy-model-cabinet",
        (48, 48),
        build_anatomy_model_cabinet,
        {
            "id": "oz-f18-in-anatomy-model-cabinet",
            "name": "과학실 인체모형·표본 진열장",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": [
                "occult-zombie",
                "indoor",
                "school",
                "science-room",
                "anatomy",
                "specimen",
                "tall-furniture",
            ],
            "description": "유리문 너머로 반쪽 두개골·늑골·장기가 드러난 해부학 인체모형과 청록·호박색 포르말린 액침 표본병들이 진열된 과학실 목재 유리 진열장.",
        },
    ),
    (
        "oz-f18-in-pa-broadcast-console",
        (48, 32),
        build_pa_broadcast_console,
        {
            "id": "oz-f18-in-pa-broadcast-console",
            "name": "학교 방송실 믹서·마이크 콘솔",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "school",
                "broadcast-room",
                "mixer",
                "microphone",
                "low-furniture",
            ],
            "description": "백라이트 아날로그 VU 미터 믹서 보드와 적색 온에어 표시등이 켜진 구즈넥 방송 마이크, 카세트·CD 데크 및 헤드폰이 놓인 학교 방송실 콘솔 책상.",
        },
    ),
    (
        "oz-f18-in-occult-circle-rug",
        (48, 48),
        build_occult_circle_rug,
        {
            "id": "oz-f18-in-occult-circle-rug",
            "name": "분필·촛불 분신사바 주술진",
            "type": "ground_deco",
            "w": 3,
            "h": 3,
            "place": "ground",
            "tags": [
                "occult-zombie",
                "indoor",
                "school",
                "occult",
                "ritual-circle",
                "candles",
                "ground-deco",
            ],
            "description": "그을린 교실 바닥 위에 흰 분필로 그린 이중 원·육망성 기하 주술진과 네 방향에 타오르는 몽당 촛불, 붉은 부적 조각 및 빨간 연필이 놓인 보행 가능 바닥 장식.",
        },
    ),
    (
        "oz-f18-in-infirmary-cot-screen",
        (48, 32),
        build_infirmary_cot_screen,
        {
            "id": "oz-f18-in-infirmary-cot-screen",
            "name": "보건실 침대·커튼 가림막",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "school",
                "infirmary",
                "cot",
                "emerald-cross",
                "low-furniture",
            ],
            "description": "민트색 접이식 가림막 앞에 배치된 흰 철제 보건실 침대와 민트 담요, 선명한 에메랄드 녹색 십자(적색 0픽셀) 구급상자 세트.",
        },
    ),
    (
        "oz-f18-in-cleaning-broom-locker",
        (32, 48),
        build_cleaning_broom_locker,
        {
            "id": "oz-f18-in-cleaning-broom-locker",
            "name": "교실 청소도구함",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": [
                "occult-zombie",
                "indoor",
                "school",
                "classroom",
                "cleaning-locker",
                "broom",
                "tall-furniture",
            ],
            "description": "반쯤 열린 우측 철문 안으로 빗자루·대걸레·파란 양동이·청록 쓰레받기가 보이고 상단에 분무기와 노란 걸레가 얹힌 한국 교실 청소도구함.",
        },
    ),
    (
        "oz-f18-in-music-room-piano-bust",
        (48, 32),
        build_music_room_piano_bust,
        {
            "id": "oz-f18-in-music-room-piano-bust",
            "name": "음악실 검은 피아노·석고상",
            "type": "tall_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "school",
                "music-room",
                "piano",
                "plaster-bust",
                "tall-furniture",
            ],
            "description": "상판 위에 고전 백색 석고상과 목재 메트로놈이 놓이고 열린 건반과 악보에 핏자국이 스민 유광 흑색 음악실 업라이트 피아노.",
        },
    ),
    (
        "oz-f18-in-science-sink-burners",
        (48, 32),
        build_science_sink_burners,
        {
            "id": "oz-f18-in-science-sink-burners",
            "name": "과학실 흑색 실험대·알코올램프",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "school",
                "science-room",
                "lab-bench",
                "alcohol-lamp",
                "low-furniture",
            ],
            "description": "구즈넥 수전과 개수대, 삼발이 위 시약 플라스크·비커, 푸른 불꽃이 타오르는 유리 알코올램프가 놓인 과학실 내산 흑색 슬레이트 실험대.",
        },
    ),
    (
        "oz-f18-in-trophy-shield-case",
        (48, 48),
        build_trophy_shield_case,
        {
            "id": "oz-f18-in-trophy-shield-case",
            "name": "본관 복도 우승기·트로피 진열장",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": [
                "occult-zombie",
                "indoor",
                "school",
                "hallway",
                "trophy-case",
                "banner",
                "tall-furniture",
            ],
            "description": "금이 간 유리문 안으로 금술 달린 다홍·청색 우승기와 금·은 우승컵, 방패 상패, 메달이 진열된 본관 복도 목재 트로피 진열장.",
        },
    ),
]


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate V42 occult_zombie Korean high-school classroom, science room & infirmary props (12 Gold Standard sprites)."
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

    # Stage inside same filesystem parent directory so os.replace is strictly atomic
    with tempfile.TemporaryDirectory(
        prefix=".tmp_ogv2_v42_", dir=str(args.out_dir.parent)
    ) as tmp_dir:
        stage_dir = Path(tmp_dir)
        staged: List[Tuple[str, Path]] = []

        for sprite_id, expected_dim, builder_fn, meta_dict in SPRITE_SPECS:
            canvas = builder_fn(pal)
            if (canvas.w, canvas.h) != expected_dim:
                raise RuntimeError(
                    f"{sprite_id}: expected {expected_dim}, got {(canvas.w, canvas.h)}"
                )

            # Enforce ZERO red/brick/maple/aka/pink pixels on infirmary item (emerald green cross!)
            if sprite_id == "oz-f18-in-infirmary-cot-screen":
                forbidden_red = (
                    set(pal["red"])
                    | set(pal["brick"])
                    | set(pal["maple"])
                    | set(pal["aka"])
                    | set(pal["pink"])
                )
                for y in range(canvas.h):
                    for x in range(canvas.w):
                        if canvas.get(x, y) in forbidden_red:
                            raise RuntimeError(
                                f"{sprite_id}: forbidden red-family pixel at ({x},{y})"
                            )
                # Also verify green[4] is present on cross
                if pal["green"][4] not in {
                    canvas.get(x, y) for y in range(canvas.h) for x in range(canvas.w)
                }:
                    raise RuntimeError(f"{sprite_id}: emerald green[4] missing on cross")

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

        stage_meta = stage_dir / "meta_v42.json"
        stage_meta.write_text(
            json.dumps(meta_entries, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        # Atomically os.replace all 12 staged PNGs and meta_v42.json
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
