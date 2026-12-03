#!/usr/bin/env python3
"""
Worker V13 — farm-valley 3/4 Interior Walls & General Store Fixtures (9 Gold Standard Sprites)
Locked palette: harness/object-gen-v2/palettes/farm-valley.json (pv=0, av=0, #000000=0)

Reference anchors matched:
  - tiledata/farm-valley/ogv2-w12/pieces/fm-in-wall-cottage.png (interior north wall cornice, plaster, wainscot & baseboard)
  - tiledata/farm-valley/ogv2-w12/pieces/fm-in-seed-apron-cupboard.png (pictorial seed packets, watering can, country carpentry)

Sprites authored (16px grid, ZERO text/letters):
  1. fm-f18-in-wall-store          (3x2 = 48x32 px, structure)      — 시골 잡화점 초록 웨인스코팅 내벽
  2. fm-f18-in-wall-tavern         (3x2 = 48x32 px, structure)      — 사과주 주점 참나무 반목조 내벽
  3. fm-f18-in-wall-winery         (3x2 = 48x32 px, structure)      — 와이너리 지하 아치 석조 내벽
  4. fm-f18-in-wall-smithy         (3x2 = 48x32 px, structure)      — 시골 대장간 그을린 화강석 내벽
  5. fm-f18-in-wall-creamery       (3x2 = 48x32 px, structure)      — 유제품 공방 청결 백타일 내벽
  6. fm-f18-in-seed-packet-rack    (3x3 = 48x48 px, tall_furniture) — 종자 봉투 회전·계단 진열대
  7. fm-f18-in-general-cash-counter(4x2 = 64x32 px, low_furniture)  — 잡화점 황동 금전등록기 카운터
  8. fm-f18-in-bulk-grain-bins     (3x2 = 48x32 px, low_furniture)  — 곡물·사료 벌크 나무통 진열대
  9. fm-f18-in-farm-tool-wall      (3x2 = 48x32 px, wall_mounted)   — 농기구·밀짚모자 벽걸이 판 (hang=True)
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
DEFAULT_META_PATH = REPO_ROOT / "tiledata/farm-valley/ogv2-f180/meta_v13.json"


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
    """Deterministic spatial hash in 0..255 for wood grain, plaster, stone & kernels."""
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
    return ((n >> 16) ^ n) & 0xFF


def pnoise(x: int, y: int, period_x: int, seed: int = 0) -> int:
    """Horizontally periodic deterministic hash in 0..255 for seamless wall tiling."""
    return hnoise(x % period_x, y, seed)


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

    def put_wrap_x(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= y < self.h:
            self.px[x % self.w, y] = col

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


# =============================================================================
# 1. fm-f18-in-wall-store (48x32, structure)
#    시골 잡화점 초록 웨인스코팅 내벽 — 48px periodic horizontal seam, sage-green
#    beadboard wainscot, cream upper plaster, oak chair-rail & top cornice.
# =============================================================================


def build_wall_store(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    cream = pal["cream"]
    kinari = pal["kinari"]
    white = pal["white"]
    midori = pal["midori"]
    moss = pal["moss"]
    yel = pal["yellow"]
    red = pal["red"]
    pink = pal["pink"]

    # 1) Top Oak Ceiling Cornice & Dentil Crown Molding (y=0..3, 16px periodic -> 48px seamless)
    for x in range(48):
        xm16 = x % 16
        xm8 = x % 8
        c.put(x, 0, dwood[1] if xm16 not in (7, 8) else cha[2])
        # Sunlit top bevel of oak cornice with wood grain modulation
        n1 = pnoise(x, 1, 48, 101)
        c.put(x, 1, cha[7] if xm16 in (3, 4, 11, 12) else (cha[6] if n1 < 170 else cedar[5]))
        # Carved dentil blocks every 4px under cornice lip
        is_dentil = (x % 4) in (1, 2)
        c.put(x, 2, cha[5] if is_dentil else wood[3])
        c.put(x, 3, dwood[2] if xm8 != 0 else dwood[1])

    # 2) Cream Upper Limewash Plaster with Subtle Country Wallpaper Stripe & Botanical Frieze (y=4..15)
    for y in range(4, 16):
        for x in range(48):
            pn = pnoise(x, y, 48, 102)
            # Soft cast shadow immediately under top cornice
            if y == 4:
                col = cream[3] if (x % 4) in (1, 2) else cream[2]
            elif y == 15:
                # Subtle ambient crease above projecting oak chair-rail
                col = kinari[3] if pn < 150 else cream[4]
            else:
                # Subtle vertical country cream-on-ivory stripe every 6px (48 % 6 == 0)
                stripe = (x % 6) in (0, 1)
                if stripe:
                    col = cream[6] if pn < 180 else white[5]
                else:
                    col = kinari[5] if pn < 145 else (cream[5] if pn < 225 else kinari[4])
            c.put(x, y, col)

    # Delicate country-store botanical stenciled frieze band (y=6..8, 12px period -> 4 repeats in 48px, ZERO text)
    for rep in range(4):
        bx = rep * 12
        # Horizontal fine sage vine stem waves
        c.put_wrap_x(bx + 1, 7, moss[4])
        c.put_wrap_x(bx + 2, 6, midori[5])
        c.put_wrap_x(bx + 3, 7, midori[4])
        c.put_wrap_x(bx + 4, 7, moss[4])
        # Tiny 3-petal berry/flower floret at bx+6 (purely pictorial dots)
        c.put_wrap_x(bx + 5, 6, midori[5])
        c.put_wrap_x(bx + 6, 6, red[4] if rep % 2 == 0 else yel[4])
        c.put_wrap_x(bx + 6, 7, pink[4] if rep % 2 == 0 else cha[6])
        c.put_wrap_x(bx + 7, 6, midori[5])
        # Trailing sage leaf pair
        c.put_wrap_x(bx + 8, 7, moss[4])
        c.put_wrap_x(bx + 9, 7, midori[4])
        c.put_wrap_x(bx + 10, 6, midori[5])
        c.put_wrap_x(bx + 11, 7, moss[4])

    # Three charming country store wall accents across the 48px span (centered in 16px bays so seams stay clean!)
    # Bay 0 (x=4..11, y=9..14): Small oval gilt-oak botanical herb plaque
    for dy in range(-2, 3):
        for dx in range(-3, 4):
            dist = dx * dx + 2 * dy * dy
            px_x, px_y = 8 + dx, 11 + dy
            if 6 <= dist <= 10:
                c.put(px_x, px_y, cha[5] if dy <= 0 else wood[2])
            elif dist < 6:
                c.put(px_x, px_y, white[6])
    c.put(8, 10, red[4])
    c.put(8, 11, midori[3])
    c.put(7, 11, midori[5])
    c.put(9, 12, midori[4])

    # Bay 1 (x=20..27, y=9..14): Warm brass store bell / hanging decorative plate
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            d = abs(dx) + abs(dy)
            px_x, px_y = 24 + dx, 11 + dy
            if d == 3:
                c.put(px_x, px_y, yel[2])
            elif d == 2:
                c.put(px_x, px_y, yel[5] if (dx + dy) <= 0 else cha[5])
            elif d <= 1:
                c.put(px_x, px_y, white[6] if (dx == 0 and dy == -1) else yel[4])
    c.put(24, 8, cha[4])  # tiny brass hanging nail

    # Bay 2 (x=36..43, y=9..14): Blue-and-white country porcelain saucer plate
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            r2 = dx * dx + dy * dy
            px_x, px_y = 40 + dx, 11 + dy
            if 4 <= r2 <= 6:
                c.put(px_x, px_y, pal["blue"][3] if dy >= 0 else pal["blue"][4])
            elif r2 < 4:
                c.put(px_x, px_y, white[6] if r2 > 0 else yel[4])

    # 3) Projecting 3/4 Oak Chair-Rail Molding (y=16..18, seamless horizontal oak grain)
    for x in range(48):
        gn = pnoise(x, 16, 48, 103)
        # 3/4 sunlit top ledge of oak chair-rail
        c.put(x, 16, cha[7] if gn < 150 else cedar[6])
        # Warm bullnose front face of oak chair-rail with periodic peg highlights
        c.put(x, 17, cha[5] if (x % 16) not in (0, 15) else cha[4])
        # Crisp underside shadow molding
        c.put(x, 18, dwood[1])

    # 4) Sage-Green Beadboard Wainscot (y=19..28) — 3 recessed 16px coffers (48px seamless!)
    for y in range(19, 29):
        for x in range(48):
            bx = x % 16
            gn = pnoise(x, y, 48, 104)
            # Outer stiles of each 16px wainscot bay (bx in 0, 1, 14, 15) and top/bottom rails (y=19, y=28)
            if y == 19:
                col = midori[2] if bx in (2, 13) else midori[4]
            elif y == 28:
                col = midori[5] if 2 <= bx <= 13 else midori[3]
            elif bx == 0:
                col = midori[5] if gn < 190 else midori[6]  # left sunlit stile bevel
            elif bx == 1:
                col = midori[4]
            elif bx == 14:
                col = midori[3]
            elif bx == 15:
                col = midori[2]  # right stile seam shadow -> wraps cleanly into bx=0 highlight!
            elif bx == 2:
                col = midori[1]  # inner left frame shadow
            elif bx == 13:
                col = midori[5]  # inner right frame catch-light
            elif y == 20:
                col = midori[1]  # inner top frame shadow
            elif y == 27:
                col = midori[6] if (bx % 2 == 1) else midori[4]  # sunlit bottom bevel of panel
            else:
                # Vertical tongue-and-groove sage beadboard slats inside recessed panel (bx=3..12, y=21..26)
                if bx % 2 == 1:
                    # Raised sage-green slat face
                    col = midori[5] if gn < 165 else (midori[6] if y <= 22 else moss[4])
                else:
                    # Crisp vertical beadboard V-groove
                    col = midori[2] if gn < 180 else moss[1]
            c.put(x, y, col)

    # 5) Oak Baseboard & Floor-Junction Molding (y=29..31, seamless)
    for x in range(48):
        gn = pnoise(x, 29, 48, 105)
        c.put(x, 29, cedar[5] if gn < 160 else cha[6])
        c.put(x, 30, wood[4] if (x % 16) != 8 else wood[3])
        c.put(x, 31, dwood[1] if (x % 8) != 0 else dwood[0])

    return c


# =============================================================================
# 2. fm-f18-in-wall-tavern (48x32, structure)
#    사과주 주점 참나무 반목조 내벽 — warm timber-framed plaster pub wall
#    with dark-oak dado paneling & brass sconce trim (48px periodic seam).
# =============================================================================


def build_wall_tavern(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    kinari = pal["kinari"]
    cream = pal["cream"]
    yel = pal["yellow"]
    ora = pal["orange"]
    aka = pal["aka"]
    red = pal["red"]
    steel = pal["steel"]

    # 1) Heavy Dark-Oak Pub Ceiling Beam & Iron Strap Joints (y=0..3, 24px period -> 48px seamless)
    for x in range(48):
        bx = x % 24
        gn = pnoise(x, 1, 48, 201)
        is_strap = bx in (0, 2)
        c.put(x, 0, dwood[0] if not is_strap else steel[1])
        c.put(x, 1, steel[4] if bx == 1 else (cha[5] if gn < 150 else wood[5]))
        c.put(x, 2, steel[2] if bx == 1 else (wood[3] if gn < 170 else dwood[4]))
        c.put(x, 3, dwood[1])

    # 2) Half-Timbered Warm Ochre-Cream Plaster Upper Wall (y=4..17)
    # Two 24px bays: vertical dark-oak posts at bx in (0, 1, 2), plaster bay at bx=3..23 -> 100% seamless!
    for y in range(4, 18):
        for x in range(48):
            bx = x % 24
            pn = pnoise(x, y, 48, 202)
            if bx in (0, 1, 2):
                # Heavy vertical dark-oak post
                if bx == 0:
                    col = wood[4] if pn < 170 else cha[4]  # left lit chamfer
                elif bx == 1:
                    col = wood[3] if pn < 150 else dwood[4]
                else:
                    col = dwood[1]  # right shadow edge into plaster bay
                # Oak dowel pegs near top & bottom of post
                if bx == 1 and y in (5, 16):
                    col = cha[6]
            else:
                # Warm tavern lime-ochre plaster inside bay (bx=3..23)
                if y == 4 or bx == 3:
                    col = kinari[2]  # subtle inset shadow beside timber
                elif y == 17:
                    col = kinari[3]
                else:
                    col = cream[6] if pn < 135 else (kinari[5] if pn < 215 else cream[5])
            c.put(x, y, col)

    # Diagonal Dark-Oak Corner Braces in Both 24px Bays (bx=3..8 and bx=18..23, y=4..9)
    for bay in range(2):
        ox = bay * 24
        for i in range(6):
            # Left 2px-thick oak brace angling from post (bx=3, y=9) up to beam (bx=8, y=4)
            lx, ly = ox + 3 + i, 9 - i
            c.put(lx, ly, cha[4])
            if lx + 1 <= ox + 9:
                c.put(lx + 1, ly, wood[3])
            if ly + 1 <= 17:
                c.put(lx, ly + 1, dwood[1])
            # Right 2px-thick oak brace angling from post (bx=23, y=9) up to beam (bx=18, y=4)
            rx, ry = ox + 23 - i, 9 - i
            c.put(rx, ry, wood[4])
            if rx - 1 >= ox + 17:
                c.put(rx - 1, ry, cha[4])
            if ry + 1 <= 17:
                c.put(rx, ry + 1, dwood[1])

    # Warm Glowing Brass Wall Sconces Centered in Each Bay (x=13 and x=37, y=6..15)
    for scx in (13, 37):
        # Tight smooth golden candle-glow halo around twin flames (y=6..10, x=scx-3..scx+3)
        for hx in range(scx - 3, scx + 4):
            for hy in range(6, 11):
                if abs(hx - scx) <= 3 and hy in (7, 8, 9):
                    c.put(hx, hy, yel[5])
        # Ornate dark-rimmed brass shield backplate (x=scx-1..scx+1, y=9..14)
        c.stroke_rect(scx - 1, 9, scx + 1, 14, dwood[1])
        c.vline(scx, 10, 13, yel[5])
        c.put(scx, 12, cha[6])
        # Curved forged-brass sconce arms & drip cups (x=scx-3..scx+3, y=10..12)
        c.hline(scx - 3, scx + 3, 11, cha[4])
        c.hline(scx - 2, scx + 2, 12, dwood[1])
        c.put(scx - 3, 10, yel[4])
        c.put(scx + 3, 10, yel[4])
        c.put(scx, 15, dwood[2])
        # Twin beeswax candles & warm amber flames at scx-2 and scx+2 (y=6..10)
        for fx in (scx - 2, scx + 2):
            c.put(fx, 10, yel[4])     # brass candle cup
            c.put(fx, 9, cream[6])    # beeswax candle stem
            c.put(fx, 8, yel[5])      # bright flame core
            c.put(fx, 7, ora[4])      # warm amber flame tip
            c.put(fx, 6, ora[5])      # soft top glow

    # Small Brass Cider-Barrel Stud Trim Along Mid-Rail (y=18..19)
    for x in range(48):
        # 3/4 projecting dark-oak dado cap with gleaming brass inlay bead
        is_stud = (x % 8) == 4
        c.put(x, 18, yel[5] if is_stud else cha[5])
        c.put(x, 19, yel[3] if is_stud else dwood[2])

    # 3) Rich Dark-Oak Raised-Panel Dado Wainscoting (y=20..29, 4 coffers x 12px = 48px seamless)
    for y in range(20, 30):
        for x in range(48):
            cx = x % 12
            gn = pnoise(x, y, 48, 203)
            if y == 20:
                col = dwood[1]
            elif y == 29:
                col = wood[3] if 2 <= cx <= 9 else dwood[2]
            elif cx == 0:
                col = wood[4]  # left stile bevel
            elif cx == 1:
                col = dwood[4]
            elif cx == 10:
                col = dwood[3]
            elif cx == 11:
                col = dwood[1]  # right stile crease -> wraps cleanly to cx=0
            elif cx == 2 or y == 21:
                # Deep recessed groove around raised oak coffer
                col = dwood[0]
            elif cx == 9 or y == 28:
                col = dwood[1]
            elif cx == 3 or y == 22:
                # Sunlit top/left bevel of raised oak panel
                col = cha[4] if y == 22 else wood[4]
            else:
                # Rich dark cider-oak center panel grain (cx=4..8, y=23..27)
                col = wood[2] if gn < 140 else (dwood[4] if gn < 215 else aka[2])
            c.put(x, y, col)

    # 4) Heavy Tavern Oak Skirting Plinth (y=30..31)
    for x in range(48):
        c.put(x, 30, wood[3] if (x % 12) not in (0, 11) else dwood[3])
        c.put(x, 31, dwood[0])

    return c


# =============================================================================
# 3. fm-f18-in-wall-winery (48x32, structure)
#    와이너리 지하 아치 석조 내벽 — cool dressed cellar stone & brick arch wall
#    with iron torch bracket trim (48px periodic horizontal seam).
# =============================================================================


def build_wall_winery(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    stone = pal["stone"]
    flag = pal["flagstone"]
    ibushi = pal["ibushi"]
    brick = pal["brick"]
    rooftile = pal["rooftile"]
    steel = pal["steel"]
    yel = pal["yellow"]
    ora = pal["orange"]
    red = pal["red"]
    cha = pal["cha"]
    dwood = pal["darkwood"]

    # 1) Vaulted Cellar Dressed-Stone Cornice & Corbel Course (y=0..3, 48px seamless)
    for x in range(48):
        sn = pnoise(x, 1, 48, 301)
        c.put(x, 0, ibushi[0])
        c.put(x, 1, stone[5] if (x % 12) != 0 else stone[2])
        # Stone corbel dentils every 6px
        is_corbel = (x % 6) in (1, 2, 3)
        c.put(x, 2, ibushi[4] if is_corbel else stone[2])
        c.put(x, 3, stone[1] if (x % 6) != 0 else ibushi[0])

    # 2) Base Dressed Cool Cellar Ashlar Stonework Across Entire Wall (y=4..27, seamless modulo 12/48!)
    # Course height = 4px (y=4..7, 8..11, 12..15, 16..19, 20..23, 24..27)
    for y in range(4, 28):
        course = (y - 4) // 4
        cy = (y - 4) % 4
        x_shift = (course % 2) * 6  # 6px running-bond stagger (48 % 12 == 0 -> 100% seamless at x=47|0!)
        for x in range(48):
            bx = (x + x_shift) % 12
            sn = pnoise(x, y, 48, 302)
            if cy == 0:
                # Horizontal mortar joint + top block highlight below it
                col = stone[1] if bx != 0 else ibushi[0]
            elif bx == 0:
                # Vertical mortar joint
                col = stone[1]
            elif cy == 1 and bx >= 2:
                # Dressed limestone top bevel
                col = ibushi[5] if sn < 150 else stone[4]
            elif cy == 3:
                col = flag[2] if sn < 160 else ibushi[2]
            else:
                col = stone[3] if sn < 140 else (ibushi[3] if sn < 215 else flag[3])
            c.put(x, y, col)

    # 3) Recessed Cellar Brick-Voussoir Blind Arch Centered at x=11..36, y=5..27
    # Leaving x=0..10 and x=37..47 as seamless dressed-stone piers holding iron torch brackets!
    arch_cx = 23.5
    arch_rx_out = 12.8
    arch_rx_in = 9.6
    arch_spring_y = 16

    for y in range(5, 28):
        for x in range(11, 37):
            dx = x - arch_cx
            if y <= arch_spring_y:
                dy = (arch_spring_y - y) * 1.18
                r = math.hypot(dx, dy)
                in_outer = r <= arch_rx_out
                in_inner = r <= arch_rx_in
            else:
                in_outer = abs(dx) <= 12.5
                in_inner = abs(dx) <= 9.5

            if not in_outer:
                continue

            if not in_inner:
                # Radial Brick Voussoirs & Keystone Ring!
                if y <= 9 and abs(dx) <= 1.6:
                    # Carved limestone keystone at crown of arch (x=22..25, y=5..9)
                    if abs(dx) >= 1.2 or y in (5, 9):
                        c.put(x, y, stone[1])
                    elif y == 6:
                        c.put(x, y, stone[6])
                    else:
                        c.put(x, y, ibushi[5])
                else:
                    # Warm wine-cellar kiln brick voussoirs / jamb bricks
                    if y <= arch_spring_y:
                        ang = math.atan2(arch_spring_y - y, dx)
                        wedge = int(round(ang * 10.0 / math.pi))
                        is_mortar = (abs(r - arch_rx_out) < 0.65) or (
                            int(round(ang * 20.0 / math.pi)) % 2 == 0 and abs(r - (arch_rx_in + 1.4)) < 0.5
                        )
                        if is_mortar:
                            col = brick[0]
                        else:
                            col = brick[4] if (wedge % 2 == 0) else (rooftile[3] if r > arch_rx_in + 1.2 else brick[2])
                    else:
                        # Vertical brick arch jambs (y=17..27)
                        j_course = (y - 17) // 3
                        if (y - 17) % 3 == 0:
                            col = brick[0]
                        elif abs(dx) > 11.4:
                            col = stone[1]
                        else:
                            col = brick[4] if (j_course % 2 == 0) else brick[3]
                    c.put(x, y, col)
            else:
                # Recessed Cellar Arch Niche Interior (3/4 intrados shadow + herringbone brick & cool cellar dado)
                bn = pnoise(x, y, 48, 303)
                # Deep 2px 3/4 overhead arch intrados shadow at top/left of upper brick recess
                is_intrados = False
                if y <= arch_spring_y:
                    dy_up = (arch_spring_y - (y - 2)) * 1.18
                    if math.hypot(dx, dy_up) > arch_rx_in:
                        is_intrados = True
                elif y < 20 and dx < -8.2:
                    is_intrados = True

                if y == 20:
                    # Continuous carved stone sill / barrel-niche ledge across arch recess
                    c.put(x, y, stone[5] if dx < 7.0 else ibushi[4])
                elif y == 21:
                    c.put(x, y, stone[1])
                elif is_intrados:
                    c.put(x, y, brick[0])
                elif y < 20:
                    # Warm cellar running/herringbone brick tympanum inside arch
                    b_row = y % 3
                    b_col = (x + (y // 3) * 2) % 4
                    if b_row == 0 or b_col == 0:
                        c.put(x, y, brick[1])
                    else:
                        c.put(x, y, brick[3] if bn < 150 else rooftile[2])
                else:
                    # Lower recessed cool dressed cellar stone dado (y=22..27)
                    if dx < -8.2:
                        c.put(x, y, ibushi[0])  # subtle 1px left jamb shadow below sill
                    elif y == 24 or ((x + (y // 3) * 3) % 6 == 0):
                        c.put(x, y, ibushi[1])
                    else:
                        c.put(x, y, ibushi[3] if bn < 165 else flag[2])

    # 4) Twin Wrought-Iron Wall Torch Brackets on Flanking Stone Piers (x=5 and x=42, y=7..20)
    for tx in (5, 42):
        # Warm torchlight bounce on stone pier around flame (y=6..13)
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                d2 = dx * dx + dy * dy
                px_x, px_y = tx + dx, 9 + dy
                if 3 <= d2 <= 10 and 0 <= px_x < 48 and 5 <= px_y <= 14:
                    if (dx + dy) % 2 == 0:
                        c.put(px_x, px_y, cha[5] if d2 <= 5 else ibushi[5])

        # Vertical wrought-iron backplate bolted to stone pier (y=11..19)
        c.vline(tx, 11, 19, steel[1])
        c.vline(tx + 1, 12, 18, ibushi[0])  # cast shadow on stone
        c.put(tx, 11, steel[4])             # top iron rivet
        c.put(tx, 18, steel[3])             # bottom iron rivet
        # Diagonal iron bracket strut & iron ring cresset basket (y=11..15)
        c.put(tx - 1, 13, steel[3])
        c.put(tx + 1, 13, steel[3])
        c.hline(tx - 1, tx + 1, 12, steel[4])  # iron torch cup rim
        # Pitch-soaked wooden torch shaft & warm flickering cellar flame (y=7..16)
        c.vline(tx, 13, 16, dwood[3])
        c.put(tx, 11, red[3])
        c.put(tx - 1, 10, ora[4])
        c.put(tx, 10, yel[5])
        c.put(tx + 1, 10, ora[3])
        c.put(tx, 9, yel[5])
        c.put(tx + 1, 9, ora[4])
        c.put(tx, 8, ora[4])
        c.put(tx, 7, red[3])

    # 5) Heavy Dressed Cellar Stone Plinth / Damp-Course Base (y=28..31, 48px seamless)
    for x in range(48):
        sn = pnoise(x, 29, 48, 304)
        c.put(x, 28, stone[5] if (x % 12) != 0 else stone[2])
        c.put(x, 29, flag[3] if sn < 165 else ibushi[3])
        c.put(x, 30, flag[1] if (x % 12) != 0 else ibushi[0])
        c.put(x, 31, stone[0])

    return c


# =============================================================================
# 4. fm-f18-in-wall-smithy (48x32, structure)
#    시골 대장간 그을린 화강석 내벽 — rugged fieldstone & soot-warmed brick
#    workshop wall with iron tool rail (48px periodic horizontal seam).
# =============================================================================


def build_wall_smithy(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    brick = pal["brick"]
    aka = pal["aka"]
    cha = pal["cha"]
    soil = pal["soil"]
    tarmac = pal["tarmac"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    flag = pal["flagstone"]
    concrete = pal["concrete"]
    dwood = pal["darkwood"]
    ora = pal["orange"]
    yel = pal["yellow"]

    # 1) Charred Heavy Timber & Riveted Forged-Iron Workshop Header Beam (y=0..3, 16px period)
    for x in range(48):
        xm = x % 16
        is_plate = xm in (0, 1, 15)
        c.put(x, 0, kuro[0])
        if is_plate:
            c.put(x, 1, steel[4] if xm == 0 else steel[2])
            c.put(x, 2, steel[5] if xm == 0 else steel[1])
        else:
            gn = pnoise(x, 1, 48, 401)
            c.put(x, 1, dwood[5] if gn < 140 else soil[2])
            c.put(x, 2, dwood[3] if gn < 165 else dwood[2])
        c.put(x, 3, dwood[0])

    # 2) Soot-Warmed Kiln Brick Upper Workshop Wall (y=4..18, 8px brick width -> 48 % 8 == 0 seamless!)
    for y in range(4, 19):
        course = (y - 4) // 3
        cy = (y - 4) % 3
        shift = (course % 2) * 4
        for x in range(48):
            bx = (x + shift) % 8
            bn = pnoise(x, y, 48, 402)
            # Forge-soot gradient: smokier near ceiling (y=4..6) and ledge, forge-warmed russet in mid-wall
            soot_heavy = (y <= 5) or (bn > 212)
            if cy == 0 or bx == 0:
                # Sooty lime-ash mortar joint
                col = tarmac[1] if soot_heavy else soil[1]
            elif soot_heavy:
                col = tarmac[3] if cy == 1 else soil[2]
            else:
                if cy == 1:
                    col = aka[4] if bn < 110 else (brick[3] if bn < 180 else soil[3])
                else:
                    col = aka[2] if bn < 120 else (brick[1] if bn < 190 else dwood[4])
            c.put(x, y, col)

    # 3) Continuous Forged-Iron Workshop Tool Rail & Hanging Smithy Hand Tools (y=7..18)
    # Iron flat-bar rail spanning x=0..47 seamlessly at y=7..8 with wall brackets at x=2, 18, 34
    for x in range(48):
        c.put(x, 7, steel[4] if (x % 16) != 2 else steel[6])
        c.put(x, 8, steel[1])
        if (x % 16) == 2:
            c.put(x, 6, steel[3])
            c.put(x, 9, kuro[0])

    # Tool A (x=5..9, y=8..17): Forged Blacksmith Tongs on S-hook
    c.put(7, 8, steel[5])
    c.put(7, 9, steel[4])
    c.line(6, 10, 5, 16, steel[3])
    c.line(8, 10, 9, 16, steel[4])
    c.put(7, 11, yel[4])  # hot-riveted pivot pin
    c.put(6, 17, steel[2])
    c.put(8, 17, steel[2])
    c.vline(10, 11, 16, dwood[0])  # crisp drop shadow on brick

    # Tool B (x=13..17, y=8..17): Cross-Peen Blacksmith Hammer (head down / hung on twin pegs)
    c.put(14, 8, steel[5])
    c.put(16, 8, steel[5])
    # Heavy forged steel hammer head resting on twin rail hooks (x=13..17, y=9..11)
    c.fill_rect(13, 9, 17, 11, steel[3])
    c.hline(13, 16, 9, steel[5])
    c.put(13, 10, steel[6])
    c.hline(14, 18, 11, kuro[1])
    # Turned hickory wood handle hanging vertically (x=15, y=12..17)
    for hy in range(12, 18):
        c.put(15, hy, cha[6] if hy < 16 else cha[4])
        c.put(16, hy, dwood[0])

    # Tool C (x=22..27, y=8..15): Lucky Forged-Iron Horseshoe
    c.put(24, 8, steel[5])
    for dy in range(0, 6):
        c.put(22, 9 + dy, steel[4] if dy < 4 else steel[5])
        c.put(26, 9 + dy, steel[3] if dy < 4 else steel[5])
        c.put(27, 10 + dy, dwood[0])
    c.hline(23, 25, 14, steel[4])
    c.hline(23, 25, 15, dwood[0])

    # Tool D (x=31..35, y=8..17): Flat Metal Rasp / File with Copper-Ferruled Handle
    c.put(33, 8, steel[5])
    c.vline(33, 9, 11, aka[5])   # turned red-ash handle
    c.put(33, 11, yel[4])        # brass ferrule
    for fy in range(12, 18):
        c.put(32, fy, steel[4] if fy % 2 == 0 else steel[3])
        c.put(33, fy, steel[5] if fy % 2 == 1 else steel[2])
        c.put(34, fy, dwood[0])

    # Tool E (x=39..44, y=8..16): Forged Iron Calipers & Cold Chisel
    c.put(41, 8, steel[5])
    c.put(41, 9, yel[4])
    c.line(40, 10, 39, 14, steel[4])
    c.line(42, 10, 43, 14, steel[3])
    c.put(40, 15, steel[5])
    c.put(42, 15, steel[4])
    c.vline(44, 11, 15, dwood[0])

    # 4) Heavy Soot-Darkened Granite Mid-Ledge (y=19..20)
    for x in range(48):
        sn = pnoise(x, 19, 48, 403)
        c.put(x, 19, concrete[3] if (x % 12) != 0 else tarmac[1])
        c.put(x, 20, kuro[1] if sn < 180 else tarmac[0])

    # 5) Rugged Fieldstone & Soot-Warmed Granite Lower Wall (y=21..29)
    # Toroidal Voronoi granite boulders across period_x=48 -> 100% seamless organic stones at x=47|0!
    stone_seeds = [
        (3, 23, 0), (11, 22, 1), (19, 23, 2), (27, 22, 0), (35, 23, 1), (43, 22, 2),
        (7, 27, 2), (15, 27, 0), (23, 27, 1), (31, 27, 2), (39, 27, 0), (47, 27, 1),
    ]
    for y in range(21, 30):
        for x in range(48):
            # Find 1st and 2nd nearest stone seed using toroidal X distance mod 48
            d1, d2 = 999.0, 999.0
            s1_cx, s1_cy, s1_tone = 0, 0, 0
            wobble = (pnoise(x, y, 48, 404) - 128) / 220.0
            for scx, scy, tone in stone_seeds:
                adx = abs(x - scx)
                dx = min(adx, 48 - adx)
                dy = (y - scy) * 1.35
                dist = math.hypot(dx, dy) + wobble
                if dist < d1:
                    d2 = d1
                    d1 = dist
                    s1_cx, s1_cy, s1_tone = scx, scy, tone
                elif dist < d2:
                    d2 = dist

            if (d2 - d1) < 0.85:
                # Deep soot-darkened mortar crevice between granite boulders
                c.put(x, y, kuro[0] if y >= 26 else tarmac[0])
            else:
                # Signed toroidal dx from boulder center for top-left 3/4 granite lighting
                raw_dx = x - s1_cx
                if raw_dx > 24:
                    raw_dx -= 48
                elif raw_dx < -24:
                    raw_dx += 48
                raw_dy = y - s1_cy
                lit = (-raw_dx * 0.4 - raw_dy * 0.8)
                if s1_tone == 0:
                    # Cool grey granite boulder
                    col = flag[4] if lit > 0.8 else (flag[3] if lit > -0.4 else flag[1])
                elif s1_tone == 1:
                    # Soot-warmed hearthstone boulder (warm earth/amber patina)
                    col = soil[4] if lit > 0.8 else (soil[2] if lit > -0.4 else soil[1])
                else:
                    # Dark basalt / ironstone boulder
                    col = concrete[3] if lit > 0.8 else (tarmac[3] if lit > -0.4 else tarmac[1])
                c.put(x, y, col)

    # 6) Heavy Workshop Granite Plinth Curb (y=30..31, 48px seamless)
    for x in range(48):
        c.put(x, 30, flag[2] if (x % 8) != 0 else tarmac[1])
        c.put(x, 31, kuro[0])

    return c


# =============================================================================
# 5. fm-f18-in-wall-creamery (48x32, structure)
#    유제품 공방 청결 백타일 내벽 — clean sky-trimmed white ceramic subway tile
#    lower wall with warm pine upper frieze (48px periodic horizontal seam).
# =============================================================================


def build_wall_creamery(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    cha = pal["cha"]
    cedar = pal["cedar"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    yel = pal["yellow"]
    ora = pal["orange"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    blue = pal["blue"]
    glass = pal["glass"]
    tile = pal["tile"]

    # 1) Warm Honey-Pine Ceiling Cornice (y=0..3, 48px seamless)
    for x in range(48):
        gn = pnoise(x, 1, 48, 501)
        c.put(x, 0, wood[2])
        c.put(x, 1, yel[5] if (x % 12) in (5, 6) else (cha[7] if gn < 170 else cedar[6]))
        c.put(x, 2, cha[5] if gn < 160 else ora[4])
        c.put(x, 3, cha[3])

    # 2) Warm Golden-Pine Tongue-and-Groove Upper Frieze (y=4..12, 4px board width -> 48 % 4 == 0 seamless!)
    for y in range(4, 13):
        for x in range(48):
            bx = x % 4
            gn = pnoise(x, y, 48, 502)
            if y == 4:
                col = cha[4] if bx != 0 else cha[2]
            elif bx == 0:
                # Vertical V-groove between honey-pine boards
                col = cha[3] if gn < 180 else wood[3]
            elif bx == 1:
                # Sunlit left edge of vertical pine slat
                col = cha[7] if gn < 185 else yel[4]
            else:
                # Warm honey-pine board grain with occasional tiny amber wood knot
                if gn > 246 and 6 <= y <= 10:
                    col = cha[4]
                else:
                    col = cha[6] if gn < 155 else (ora[5] if gn < 215 else yel[4])
            c.put(x, y, col)

    # Dainty Sky-Blue & White Glazed Ceramic Diamond Medallions Set Into Pine Frieze (x=8, 24, 40, y=7..10)
    for mx in (8, 24, 40):
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                d = abs(dx) + abs(dy)
                if d == 2:
                    c.put(mx + dx, 8 + dy, blue[3] if dy >= 0 else blue[4])
                elif d == 1:
                    c.put(mx + dx, 8 + dy, white[6])
                elif d == 0:
                    c.put(mx, 8, glass[5])

    # 3) Sky-Blue Glazed Ceramic Bullnose Rail & Delft Checker Border (y=13..15, 48px seamless)
    for x in range(48):
        c.put(x, 13, cha[2])  # crisp pine under-lip above tile rail
        # Gleaming sky-blue glazed bullnose tile trim (6px tile joints -> 48 % 6 == 0)
        if x % 6 == 0:
            c.put(x, 14, blue[3])
        elif x % 6 in (1, 2):
            c.put(x, 14, glass[6])  # bright ceramic glaze specular
        else:
            c.put(x, 14, blue[5])
        # Crisp cobalt-sky & pure-white 2px dairy checkerboard accent band at y=15 (48 % 4 == 0)
        c.put(x, 15, blue[4] if ((x // 2) % 2 == 0) else white[6])

    # 4) Clean White Ceramic Subway Tile Lower Wall (y=16..28, 6x3 running bond -> 48 % 6 == 0 seamless!)
    for y in range(16, 29):
        if y == 27:
            # Lower sky-blue glazed ceramic pencil-liner stripe
            for x in range(48):
                c.put(x, y, blue[3] if (x % 6 == 0) else (glass[5] if (x % 6 == 1) else blue[5]))
            continue

        t_course = (y - 16) // 3
        ty = (y - 16) % 3
        shift = (t_course % 2) * 3  # 3px half-brick stagger -> seamless across 48px!
        for x in range(48):
            tx = (x + shift) % 6
            tn = pnoise(x, y, 48, 503)
            if ty == 0 or tx == 0:
                # Crisp hygienic cool-silver ceramic grout line
                col = cwhite[2] if ty == 0 else cwhite[3]
            elif ty == 1 and tx in (1, 2):
                # High-gloss ceramic specular highlight at top-left of subway tile
                col = white[6]
            elif ty == 2 and tx == 5:
                # Subtle cool glaze bevel at bottom-right of subway tile
                col = cwhite[4]
            else:
                col = white[6] if tn < 165 else (white[5] if tn < 225 else cwhite[5])
            c.put(x, y, col)

    # 5) Sanitary Glazed Slate-Sky Ceramic Cove Baseboard (y=29..31, 48px seamless)
    for x in range(48):
        c.put(x, 29, glass[6] if (x % 8) != 0 else blue[4])
        c.put(x, 30, tile[5] if (x % 8) != 0 else tile[3])
        c.put(x, 31, tile[1])

    return c


# =============================================================================
# 6. fm-f18-in-seed-packet-rack (48x48, tall_furniture)
#    종자 봉투 회전·계단 진열대 — 4-tier wooden store display rack bursting with
#    colorful red/yellow/green/blue seed packets (pictorial dots, zero letters).
# =============================================================================


def draw_seed_packet(
    c: PixelCanvas,
    x0: int,
    y0: int,
    band_col: RGBA,
    icon_kind: str,
    pal: Palette,
) -> None:
    """Draw a 5x6 crisp paper seed packet with purely pictorial crop icon (ZERO text/letters)."""
    white = pal["white"]
    cream = pal["cream"]
    dwood = pal["darkwood"]
    red = pal["red"]
    yel = pal["yellow"]
    ora = pal["orange"]
    green = pal["green"]
    blue = pal["blue"]
    pink = pal["pink"]
    fol = pal["foliage"]

    # Crisp subtle packet side/top border & white/cream envelope face (x0..x0+4, y0..y0+5)
    for dy in range(6):
        for dx in range(5):
            if dy == 0:
                col = band_col
            elif dy == 1:
                col = white[6] if dx in (1, 2, 3) else cream[5]
            else:
                col = white[6] if dx < 4 else cream[4]
            c.put(x0 + dx, y0 + dy, col)
    # Subtle vertical shadow separator on right side of packet
    c.vline(x0 + 5, y0 + 1, y0 + 5, dwood[1])

    # Purely pictorial 3x3 botanical crop motif centered at (x0+1..x0+3, y0+2..y0+4)
    if icon_kind == "tomato":
        c.put(x0 + 2, y0 + 2, green[3])
        c.hline(x0 + 1, x0 + 3, y0 + 3, red[3])
        c.put(x0 + 1, y0 + 3, red[4])
        c.put(x0 + 2, y0 + 4, red[2])
    elif icon_kind == "sunflower":
        c.put(x0 + 1, y0 + 2, yel[4])
        c.put(x0 + 3, y0 + 2, yel[4])
        c.put(x0 + 2, y0 + 2, yel[5])
        c.put(x0 + 2, y0 + 3, dwood[2])  # dark seed center dot
        c.put(x0 + 1, y0 + 3, yel[4])
        c.put(x0 + 3, y0 + 3, yel[4])
        c.put(x0 + 2, y0 + 4, green[3])
    elif icon_kind == "lettuce":
        c.put(x0 + 2, y0 + 2, green[4])
        c.put(x0 + 1, y0 + 3, green[4])
        c.put(x0 + 2, y0 + 3, green[3])
        c.put(x0 + 3, y0 + 3, fol[5])
        c.put(x0 + 2, y0 + 4, fol[3])
    elif icon_kind == "blueberry":
        c.put(x0 + 2, y0 + 2, green[3])
        c.put(x0 + 1, y0 + 3, blue[3])
        c.put(x0 + 3, y0 + 3, blue[4])
        c.put(x0 + 2, y0 + 4, blue[2])
    elif icon_kind == "carrot":
        c.put(x0 + 2, y0 + 2, green[3])
        c.put(x0 + 1, y0 + 3, ora[4])
        c.put(x0 + 2, y0 + 3, ora[3])
        c.put(x0 + 2, y0 + 4, ora[2])
    elif icon_kind == "radish":
        c.put(x0 + 2, y0 + 2, green[3])
        c.put(x0 + 1, y0 + 3, pink[4])
        c.put(x0 + 2, y0 + 3, red[4])
        c.put(x0 + 3, y0 + 3, pink[3])
        c.put(x0 + 2, y0 + 4, white[5])
    elif icon_kind == "corn":
        c.put(x0 + 2, y0 + 2, yel[5])
        c.put(x0 + 2, y0 + 3, yel[4])
        c.put(x0 + 1, y0 + 4, green[3])
        c.put(x0 + 3, y0 + 4, green[3])
        c.put(x0 + 2, y0 + 4, yel[3])
    else:  # morning_glory / blue flower
        c.put(x0 + 1, y0 + 2, blue[4])
        c.put(x0 + 3, y0 + 2, blue[4])
        c.put(x0 + 2, y0 + 3, yel[5])
        c.put(x0 + 2, y0 + 2, blue[3])
        c.put(x0 + 2, y0 + 4, green[3])


def build_seed_packet_rack(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 48)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    midori = pal["midori"]
    red = pal["red"]
    yel = pal["yellow"]
    ora = pal["orange"]
    green = pal["green"]
    blue = pal["blue"]
    pink = pal["pink"]
    white = pal["white"]

    # 1) Ground Contact Shadow (x=4..43, y=43..46)
    draw_ground_shadow(c, 4, 43, 43, 46, pal)

    # 2) Arched Country-Store Wooden Crest Header (x=9..38, y=2..8) — Pictorial Sun & Sprout Emblem (ZERO text!)
    for y in range(2, 9):
        # Gentle arch inset at y=2..4
        inset = 4 if y == 2 else (2 if y == 3 else (1 if y == 4 else 0))
        x0, x1 = 9 + inset, 38 - inset
        for x in range(x0, x1 + 1):
            if y == 2 or x in (x0, x1):
                c.put(x, y, dwood[0])
            elif y == 3 or (y == 4 and x in (x0 + 1, x1 - 1)):
                c.put(x, y, cha[7])  # sunlit carved crest rim
            else:
                c.put(x, y, midori[3] if 13 <= x <= 34 else cha[5])
    # Pictorial golden sun + twin green sprout leaves on crest (centered at x=23..24, y=4..7, ZERO letters!)
    c.fill_rect(22, 4, 25, 6, yel[5])
    c.put(21, 5, ora[4])
    c.put(26, 5, ora[4])
    c.put(23, 5, ora[3])
    # Flanking symmetrical sprout leaves on header (purely botanical dots)
    for sx in (16, 17, 30, 31):
        c.put(sx, 5, green[4])
        c.put(sx, 6, midori[6])
    c.put(19, 6, green[3])
    c.put(28, 6, green[3])

    # 3) Stepped 4-Tier Wooden Display Rack Body & Side Cheeks (y=8..36)
    # Each tier steps outward slightly in 3/4 view:
    #   Tier 0: y=8..14  (frame x=7..40)
    #   Tier 1: y=15..21 (frame x=6..41)
    #   Tier 2: y=22..28 (frame x=5..42)
    #   Tier 3: y=29..35 (frame x=4..43)
    tier_packets = [
        # Tier 0 (6 packets: red, yellow, green, blue, orange, pink)
        [
            (red[3], "tomato"),
            (yel[4], "sunflower"),
            (green[3], "lettuce"),
            (blue[3], "blueberry"),
            (ora[3], "carrot"),
            (pink[3], "radish"),
        ],
        # Tier 1
        [
            (yel[3], "corn"),
            (blue[4], "flower"),
            (red[4], "tomato"),
            (green[4], "lettuce"),
            (pink[4], "radish"),
            (yel[4], "sunflower"),
        ],
        # Tier 2
        [
            (green[3], "lettuce"),
            (ora[4], "carrot"),
            (blue[3], "blueberry"),
            (yel[4], "corn"),
            (red[3], "tomato"),
            (blue[4], "flower"),
        ],
        # Tier 3
        [
            (pink[3], "radish"),
            (red[3], "tomato"),
            (yel[4], "sunflower"),
            (ora[3], "carrot"),
            (green[3], "lettuce"),
            (blue[3], "blueberry"),
        ],
    ]

    for t_idx in range(4):
        ty0 = 8 + t_idx * 7
        ty1 = ty0 + 6
        # Stepped 3/4 side cheek outer frame:
        #   Tiers 0..1: x=5..42 (5 packets centered at x=9..37, ZERO empty slots!)
        #   Tiers 2..3: x=4..43 (6 packets symmetrically split 3 + oak spine + 3 across x=6..41!)
        if t_idx < 2:
            fx0, fx1 = 6 if t_idx == 0 else 5, 41 if t_idx == 0 else 42
            c.fill_rect(fx0 + 1, ty0, fx1 - 1, ty1, dwood[1])
            for y in range(ty0, ty1 + 1):
                c.put(fx0, y, dwood[0])
                c.put(fx0 + 1, y, cha[7] if y == ty0 else cha[5])
                if t_idx == 1:
                    c.put(fx0 + 2, y, wood[4])
                    c.put(fx1 - 2, y, wood[3])
                c.put(fx1 - 1, y, cha[6] if y == ty0 else wood[3])
                c.put(fx1, y, dwood[0])
            # 5 symmetrical seed packets across x=9..37 (9, 15, 21, 27, 33 -> ends at 37, symmetric around 23!)
            for p_i in range(5):
                band_col, icon_kind = tier_packets[t_idx][p_i]
                draw_seed_packet(c, 9 + p_i * 6, ty0, band_col, icon_kind, pal)
            # Clean right border on 5th packet
            c.vline(38, ty0 + 1, ty0 + 5, dwood[1])
        else:
            fx0, fx1 = 4, 43
            c.fill_rect(fx0 + 1, ty0, fx1 - 1, ty1, dwood[1])
            for y in range(ty0, ty1 + 1):
                c.put(fx0, y, dwood[0])
                c.put(fx0 + 1, y, cha[7] if y == ty0 else cha[5])
                c.put(fx1 - 1, y, cha[6] if y == ty0 else wood[3])
                c.put(fx1, y, dwood[0])
            # Central vertical oak spine divider at x=23..24 (rotary/compartmented rack detail!)
            c.vline(23, ty0, ty1 - 1, cha[5])
            c.vline(24, ty0, ty1 - 1, wood[3])
            # Left 3 packets (x=6, 12, 18) & Right 3 packets (x=25, 31, 37 -> 37+4=41, 100% symmetric!)
            x_slots = [6, 12, 18, 25, 31, 37]
            for p_i, px0 in enumerate(x_slots):
                band_col, icon_kind = tier_packets[t_idx][p_i]
                draw_seed_packet(c, px0, ty0, band_col, icon_kind, pal)
            # Restore central spine over x=23 divider
            c.vline(23, ty0, ty1 - 1, cha[6])
            c.vline(24, ty0, ty1 - 1, wood[3])

        # Warm oak retaining lip rail across bottom of tier (ty1-1..ty1) holding packets in place!
        c.hline(fx0 + 1, fx1 - 1, ty1 - 1, cha[7])  # sunlit 3/4 top edge of wooden retaining bar
        c.hline(fx0 + 1, fx1 - 1, ty1, cha[4] if t_idx < 3 else wood[3])
        # Tiny brass corner screws on retaining rail
        c.put(fx0 + 2, ty1, yel[5])
        c.put(fx1 - 2, ty1, yel[5])

    # 4) Sturdy Country-Store Sage & Oak Seed Drawer Base Cabinet (x=5..42, y=36..44)
    # 3/4 projecting oak counter ledge above base drawers (y=36..37, x=4..43)
    c.hline(4, 43, 36, dwood[0])
    c.hline(5, 42, 36, cedar[6])
    c.hline(4, 43, 37, wood[3])
    c.put(4, 37, dwood[0])
    c.put(43, 37, dwood[0])

    # Sage-green cabinet body with twin recessed seed-storage drawers (y=38..42, x=5..42)
    c.fill_rect(5, 38, 42, 42, midori[3])
    c.vline(5, 38, 44, dwood[0])
    c.vline(42, 38, 44, dwood[0])
    c.vline(6, 38, 42, midori[5])   # sunlit left corner stile
    c.vline(41, 38, 42, midori[1])  # shaded right corner stile

    # Left & Right Seed Storage Drawers (x=8..22 and x=25..39, y=38..41)
    for dx0, dx1 in ((8, 22), (25, 39)):
        c.hline(dx0, dx1, 38, midori[5])
        c.hline(dx0, dx1, 41, dwood[1])
        c.vline(dx0, 38, 41, midori[5])
        c.vline(dx1, 38, 41, dwood[1])
        c.fill_rect(dx0 + 1, 39, dx1 - 1, 40, midori[4])
        # Gleaming brass cup pull in center of drawer + tiny pictorial white label card (no text!)
        mid_x = (dx0 + dx1) // 2
        c.hline(mid_x - 1, mid_x + 1, 39, white[5])
        c.hline(mid_x - 1, mid_x + 1, 40, yel[4])
        c.put(mid_x, 40, yel[5])

    # Bottom skirt & carved oak bracket feet (y=43..44)
    c.hline(6, 41, 43, midori[2])
    c.hline(10, 37, 44, dwood[0])
    # Left foot (x=5..9, y=43..45) & Right foot (x=38..42, y=43..45)
    for fx0, fx1 in ((5, 9), (38, 42)):
        c.fill_rect(fx0 + 1, 43, fx1 - 1, 44, wood[3])
        c.vline(fx0, 43, 45, dwood[0])
        c.vline(fx1, 43, 45, dwood[0])
        c.hline(fx0 + 1, fx1 - 1, 45, dwood[0])

    return c


# =============================================================================
# 7. fm-f18-in-general-cash-counter (64x32, low_furniture)
#    잡화점 황동 금전등록기 카운터 — 3/4 oak shop counter with vintage brass
#    cash register, brass balance scale, twine spool & jar of candies (ZERO text).
# =============================================================================


def build_general_cash_counter(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 32)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    midori = pal["midori"]
    yel = pal["yellow"]
    ora = pal["orange"]
    red = pal["red"]
    green = pal["green"]
    blue = pal["blue"]
    pink = pal["pink"]
    glass = pal["glass"]
    white = pal["white"]
    steel = pal["steel"]
    straw = pal["straw"]

    # 1) Ground Contact Shadow (x=2..61, y=28..30)
    draw_ground_shadow(c, 2, 61, 28, 30, pal)

    # 2) 3/4 Oak Shop Counter Body & Recessed Wainscot Front Facade (x=2..61, y=11..29)
    # Generous 3/4 horizontal oak plank countertop (x=2..61, y=11..16)
    c.hline(3, 60, 11, dwood[0])  # crisp rear edge contour
    for y in range(12, 16):
        for x in range(3, 61):
            gn = hnoise(x, y, 701)
            if y == 15:
                # Bright sunlit front bullnose bevel of oak counter
                col = cha[7] if gn < 185 else cedar[6]
            elif y == 13 and (x % 19) != 0:
                # Subtle horizontal plank seam across counter depth
                col = cedar[4] if gn < 160 else cha[5]
            else:
                col = cedar[5] if gn < 150 else (fwood[4] if gn < 215 else cha[6])
            c.put(x, y, col)
    # Countertop left & right overhang end-caps
    c.vline(2, 12, 16, dwood[0])
    c.vline(61, 12, 16, dwood[0])
    c.hline(3, 60, 16, cha[4])   # warm oak front overhang lip
    c.hline(3, 60, 17, dwood[0]) # crisp shadow under counter overhang

    # Counter Front Cabinet Apron & 3 Recessed Country Sage/Oak Panels (x=3..60, y=18..28)
    c.fill_rect(4, 18, 59, 27, cha[4])
    c.vline(3, 17, 29, dwood[0])
    c.vline(60, 17, 29, dwood[0])
    c.vline(4, 18, 27, cha[6])   # sunlit left corner post
    c.vline(59, 18, 27, wood[2]) # shaded right corner post

    # Three recessed sage-green beadboard panels (x=7..21, x=24..39, x=42..56, y=19..26)
    for px0, px1 in ((7, 21), (24, 39), (42, 56)):
        c.hline(px0, px1, 19, dwood[1])
        c.vline(px0, 19, 26, dwood[1])
        c.hline(px0, px1, 26, cha[6])
        c.vline(px1, 19, 26, cha[5])
        for py in range(20, 26):
            for px in range(px0 + 1, px1):
                if (px - px0) % 2 == 0:
                    c.put(px, py, midori[4] if py < 24 else midori[3])
                else:
                    c.put(px, py, midori[2])
        # Tiny brass corner escutcheon dots on oak stiles
        c.put(px0 - 1, 19, yel[5])
        c.put(px1 + 1, 19, yel[4])

    # Heavy oak plinth & corner feet (y=27..29)
    c.hline(4, 59, 27, wood[4])
    c.hline(4, 59, 28, dwood[1])
    c.hline(4, 9, 29, dwood[0])
    c.hline(54, 59, 29, dwood[0])

    # =========================================================================
    # 3) Countertop Props (Left -> Right, Crisp Cast Shadows, ZERO Text/Digits!)
    # =========================================================================

    # --- Prop A: Vintage Ornate Brass Cash Register (x=6..20, y=2..14) ---
    # Cast shadow on oak countertop
    c.hline(7, 21, 14, wood[2])
    # Mahogany & brass cash drawer base (x=6..19, y=11..13)
    c.stroke_rect(6, 11, 19, 14, dwood[0])
    c.fill_rect(7, 11, 18, 13, cha[5])
    c.hline(7, 18, 11, yel[5])   # gleaming brass drawer top trim
    c.put(12, 12, yel[5])        # central brass drawer pull knob
    c.put(13, 12, yel[4])
    # Stepped angled brass keybank housing (x=7..18, y=7..10)
    c.stroke_rect(7, 7, 18, 10, dwood[0])
    c.fill_rect(8, 8, 17, 10, yel[3])
    c.vline(8, 8, 10, yel[5])
    # Miniature pictorial color-coded register key buttons (white/red/green/gold dots — zero digits!)
    for kx, kcol in ((9, white[6]), (11, yel[5]), (13, white[6]), (15, green[4]), (16, red[4])):
        c.put(kx, 8, kcol)
        c.put(kx, 9, white[5] if kcol != red[4] else yel[5])
    # Side hand-crank on right of register (x=19..21, y=7..9)
    c.put(19, 8, steel[3])
    c.put(20, 8, steel[5])
    c.put(20, 7, cha[6])  # wooden crank handle knob
    c.put(20, 6, dwood[0])
    # Ornate curved upper brass hood & glass indicator window (x=8..17, y=2..7)
    c.stroke_rect(8, 3, 17, 7, dwood[0])
    c.hline(9, 16, 2, dwood[0])
    c.hline(9, 16, 3, yel[5])    # ornate brass crest highlight
    c.fill_rect(9, 4, 16, 6, glass[5])
    c.put(10, 4, glass[6])       # glass specular
    # Pictorial twin golden coin dots inside glass window (strictly non-glyph!)
    c.put(11, 5, yel[5])
    c.put(14, 5, yel[5])
    c.hline(9, 16, 6, yel[3])

    # --- Prop B: Cast-Iron Holder & Hemp Twine Spool (x=24..30, y=7..14) ---
    c.hline(25, 31, 14, wood[2])  # counter contact shadow
    # Dark cast-iron cradle base (x=24..29, y=12..13)
    c.fill_rect(24, 12, 29, 13, steel[1])
    c.hline(25, 28, 12, steel[4])
    # Wound natural hemp twine cylinder/cone (x=25..28, y=8..11)
    for ty in range(8, 12):
        c.put(24, ty, dwood[0])
        c.put(29, ty, dwood[0])
        for tx in range(25, 29):
            c.put(tx, ty, straw[5] if tx == 25 else (straw[4] if (tx + ty) % 2 == 0 else yel[3]))
    c.hline(25, 28, 7, dwood[0])
    c.put(26, 7, steel[4])  # top spindle pin
    c.put(27, 7, steel[2])
    # Little trailing twine tail resting on oak counter + miniature scissors!
    c.put(30, 13, straw[5])
    c.put(31, 13, straw[4])

    # --- Prop C: Gleaming Brass Two-Pan Balance Scale (x=33..47, y=2..14) ---
    c.hline(37, 44, 14, wood[2])  # base shadow on counter
    # Stepped brass pedestal base (x=37..43, y=12..13)
    c.stroke_rect(37, 12, 43, 13, dwood[0])
    c.hline(38, 42, 12, yel[5])
    c.hline(38, 42, 13, cha[5])
    # Central turned brass column & top pointer finial (x=40, y=1..11) with crisp dark outline!
    c.vline(39, 1, 11, dwood[0])
    c.vline(40, 2, 11, yel[5])
    c.vline(41, 1, 11, dwood[0])
    c.put(40, 1, dwood[0])
    # Horizontal balance beam tilted 1px for lively realism (x=34..46, y=3..6) — dark-outlined top & bottom!
    c.line(34, 4, 46, 3, dwood[0])
    c.line(34, 5, 46, 4, yel[5])
    c.line(34, 6, 46, 5, dwood[1])
    c.put(33, 5, dwood[0])
    c.put(47, 4, dwood[0])
    # Left pan chains & brass pan (x=33..37, y=6..11) holding brass cylinder weights
    c.vline(34, 6, 9, cha[3])
    c.vline(36, 6, 9, steel[3])
    c.put(35, 9, steel[5])       # shiny brass/steel weight on left pan
    c.put(35, 8, steel[2])
    c.hline(33, 37, 10, yel[5])  # gleaming left brass pan rim
    c.put(32, 10, dwood[0])
    c.put(38, 10, dwood[0])
    c.hline(33, 37, 11, dwood[0])
    c.hline(34, 36, 12, wood[2]) # subtle shadow on counter under low pan
    # Right pan chains & brass pan (x=43..47, y=5..10) holding two red apples/plums
    c.vline(44, 5, 8, cha[3])
    c.vline(46, 5, 8, steel[3])
    c.put(44, 8, red[4])         # bright red apple/produce being weighed!
    c.put(45, 8, red[3])
    c.put(45, 7, dwood[0])
    c.put(44, 7, dwood[0])
    c.hline(43, 47, 9, yel[5])   # gleaming right brass pan rim
    c.put(42, 9, dwood[0])
    c.put(48, 9, dwood[0])
    c.hline(43, 47, 10, dwood[0])

    # --- Prop D: Clear Glass Apothecary Jar Filled with Jewel Candies (x=50..58, y=3..14) ---
    c.hline(51, 59, 14, wood[2])  # counter contact shadow
    # Glass knobbed lid (x=52..56, y=3..5)
    c.hline(53, 55, 2, glass[1])
    c.hline(53, 55, 3, glass[6])  # round glass finial knob
    c.stroke_rect(51, 4, 57, 5, glass[1])
    c.hline(52, 56, 5, white[6])  # brass/ground-glass neck collar
    # Bulbous clear glass jar outline (x=50..58, y=6..13)
    c.vline(50, 6, 13, glass[1])
    c.vline(58, 6, 13, glass[1])
    c.hline(51, 57, 13, glass[1])
    # Upper glass air-space inside jar (y=6..7)
    c.fill_rect(51, 6, 57, 7, glass[5])
    c.put(51, 6, white[6])
    c.put(51, 7, white[6])
    # Multi-colored hard candies brimming inside jar (x=51..57, y=8..12)
    candy_rows = [
        [red[4], yel[5], green[4], pink[4], blue[4], ora[4], red[3]],
        [yel[4], red[3], white[6], blue[5], yel[5], green[3], pink[3]],
        [green[4], pink[4], ora[4], red[4], green[4], blue[4], yel[4]],
        [blue[4], yel[5], red[3], green[3], pink[4], red[4], ora[3]],
        [red[2], ora[3], blue[3], yel[3], red[2], green[2], blue[2]],
    ]
    for ry, row_cols in enumerate(candy_rows):
        for rx, ccol in enumerate(row_cols):
            c.put(51 + rx, 8 + ry, ccol)
    # Crisp vertical white glass specular reflection down left front of candy jar!
    c.vline(51, 8, 11, white[6])
    c.put(52, 7, glass[6])

    return c


# =============================================================================
# 8. fm-f18-in-bulk-grain-bins (48x32, low_furniture)
#    곡물·사료 벌크 나무통 진열대 — slanted glass-lid wooden scoop bins
#    filled with golden corn, oats, wheat & red beans (ZERO text).
# =============================================================================


def build_bulk_grain_bins(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    yel = pal["yellow"]
    ora = pal["orange"]
    aka = pal["aka"]
    red = pal["red"]
    maple = pal["maple"]
    pink = pal["pink"]
    straw = pal["straw"]
    cream = pal["cream"]
    kinari = pal["kinari"]
    glass = pal["glass"]
    white = pal["white"]
    steel = pal["steel"]

    # 1) Ground Contact Shadow (x=2..45, y=28..30)
    draw_ground_shadow(c, 2, 45, 28, 30, pal)

    # 2) Flat 3/4 Top Oak Shelf Ledge at Rear of Bin Unit (x=3..43, y=5..8)
    c.hline(4, 42, 5, dwood[0])
    for y in range(6, 9):
        for x in range(4, 43):
            gn = hnoise(x, y, 801)
            c.put(x, y, cha[7] if y == 8 else (cedar[5] if gn < 165 else cha[6]))
    c.vline(3, 6, 9, dwood[0])
    c.vline(43, 6, 9, dwood[0])

    # Gleaming Tin/Steel Hand Grain Scoop & Sample Burlap Pouch Resting on Top Ledge!
    # Metal grain scoop at x=15..24, y=2..7
    c.hline(16, 22, 7, wood[3])  # scoop shadow on oak ledge
    c.stroke_rect(15, 3, 21, 6, dwood[0])
    c.fill_rect(16, 4, 20, 5, steel[5])
    c.hline(16, 20, 4, white[6])  # bright tin scoop highlight
    c.put(15, 4, steel[2])        # open scoop mouth at left
    c.put(15, 5, yel[4])          # golden grain kernels inside scoop mouth!
    # Turned red-oak scoop handle at right (x=22..24, y=4..5)
    c.hline(22, 24, 4, aka[5])
    c.hline(22, 24, 5, dwood[0])
    c.put(24, 3, dwood[0])

    # Small brass scale weight & tied sample sack on right of top ledge (x=33..39, y=2..7)
    c.stroke_rect(34, 3, 38, 6, dwood[0])
    c.fill_rect(35, 4, 37, 6, straw[4])
    c.put(35, 4, straw[5])
    c.put(36, 2, red[3])  # red string tie at top of sample pouch
    c.put(31, 5, yel[5])  # tiny brass weight beside pouch
    c.put(31, 6, cha[4])

    # 3) Four Slanted Glass-Lid Wooden Scoop Bins (x=3..43, y=9..20)
    # Outer slanted side cheeks stepping forward from x=3..43 at y=9 to x=2..44 at y=20!
    c.fill_rect(3, 9, 43, 20, cha[5])
    c.vline(2, 13, 28, dwood[0])
    c.vline(3, 9, 13, dwood[0])
    c.vline(43, 9, 13, dwood[0])
    c.vline(44, 13, 28, dwood[0])
    c.vline(3, 14, 27, cha[7])    # sunlit left oak cheek
    c.vline(43, 14, 27, wood[3])  # shaded right oak cheek

    # 4 Compartments across x=4..42:
    #   Bin 0 (x=5..12):  Golden Corn
    #   Bin 1 (x=15..22): Rolled Oats
    #   Bin 2 (x=25..32): Amber Wheat
    #   Bin 3 (x=35..42): Glossy Red Beans
    bins = [
        (5, 12, "corn"),
        (15, 22, "oats"),
        (25, 32, "wheat"),
        (35, 41, "beans"),
    ]

    for b_idx, (bx0, bx1, grain_kind) in enumerate(bins):
        # Oak frame around slanted glass lid (bx0-1..bx1+1, y=9..19)
        c.hline(bx0, bx1, 9, dwood[1])
        c.hline(bx0, bx1, 19, dwood[0])
        c.vline(bx0 - 1, 9, 19, cha[6] if b_idx > 0 else cha[7])
        if bx1 + 1 < 43:
            c.vline(bx1 + 1, 9, 19, wood[3])

        # Brass top hinges at y=9 & front brass lift-handle at y=19..20
        c.put(bx0 + 1, 9, yel[5])
        c.put(bx1 - 1, 9, yel[5])
        mid_bx = (bx0 + bx1) // 2
        c.hline(mid_bx - 1, mid_bx + 1, 20, yel[5])

        # Fill slanted glass window (bx0..bx1, y=10..18) with rich textured grain + glass sheen!
        for gy in range(10, 19):
            for gx in range(bx0, bx1 + 1):
                kn = hnoise(gx, gy, 810 + b_idx * 17)
                if gy == 10:
                    # Shadow under upper wooden frame inside bin
                    col = glass[2] if gx in (bx0, bx1) else glass[3]
                elif grain_kind == "corn":
                    # Plump golden-yellow & warm orange corn kernels
                    col = yel[5] if kn < 110 else (yel[4] if kn < 195 else ora[4])
                elif grain_kind == "oats":
                    # Creamy ivory & pale straw rolled oats
                    col = cream[6] if kn < 95 else (straw[5] if kn < 185 else kinari[3])
                elif grain_kind == "wheat":
                    # Warm amber-russet & honey wheat berries
                    col = cha[7] if kn < 95 else (cha[5] if kn < 185 else aka[5])
                else:
                    # Glossy crimson-burgundy red kidney/adzuki beans
                    col = pink[4] if kn < 45 else (red[3] if kn < 155 else maple[2])

                # Crisp diagonal glass reflection streak across upper-left of each pane!
                diag = (gx - bx0) + (gy - 11)
                if diag == 2 and 11 <= gy <= 15:
                    col = white[6]
                elif diag == 3 and 11 <= gy <= 14:
                    col = glass[6]
                c.put(gx, gy, col)

    # 4) Lower Vertical Oak Bin Apron, Pictorial Grain Color Medallions & Legs (y=20..29)
    c.hline(3, 43, 20, cha[7])  # sunlit projecting oak chute-lip nose
    for b_idx, (bx0, bx1, _) in enumerate(bins):
        mid_bx = (bx0 + bx1) // 2
        c.hline(mid_bx - 1, mid_bx + 1, 20, yel[5])  # brass lid pull tab

    c.hline(3, 43, 21, dwood[1])
    for y in range(22, 28):
        for x in range(4, 43):
            gn = hnoise(x, y, 820)
            if x in (13, 14, 23, 24, 33, 34):
                # Vertical oak stiles between the 4 lower bin panels
                c.put(x, y, cha[6] if x in (14, 24, 34) else wood[2])
            elif y == 27:
                c.put(x, y, wood[3])
            else:
                c.put(x, y, cha[5] if gn < 165 else cedar[4])

    # Tiny recessed oak panel grooves & pictorial grain-color enamel dot badges (ZERO text!)
    badge_cols = [yel[5], cream[6], cha[6], red[3]]
    for b_idx, (bx0, bx1, _) in enumerate(bins):
        c.stroke_rect(bx0, 22, bx1, 26, wood[2])
        mid_bx = (bx0 + bx1) // 2
        c.put(mid_bx, 24, badge_cols[b_idx])
        c.put(mid_bx + 1, 24, badge_cols[b_idx])

    # Spare Metal Grain Scoop Hanging on Side Hook at Right Cheek (x=44..46, y=14..22)
    c.put(44, 14, steel[5])  # iron side hook
    c.vline(45, 15, 17, aka[4])
    c.fill_rect(44, 18, 46, 21, steel[4])
    c.vline(45, 18, 20, white[6])
    c.vline(46, 18, 22, dwood[0])
    c.hline(44, 46, 22, dwood[0])

    # Sturdy Oak Cabinet Feet (y=28..29)
    c.hline(3, 43, 28, dwood[0])
    c.hline(3, 7, 29, dwood[0])
    c.hline(39, 43, 29, dwood[0])

    return c


# =============================================================================
# 9. fm-f18-in-farm-tool-wall (48x32, wall_mounted, hang=True)
#    농기구·밀짚모자 벽걸이 판 — pegboard mounting copper watering can,
#    pruning shears, hand trowels & braided straw sunhat (transparent outside).
# =============================================================================


def build_farm_tool_wall(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    steel = pal["steel"]
    ora = pal["orange"]
    aka = pal["aka"]
    yel = pal["yellow"]
    red = pal["red"]
    pink = pal["pink"]
    green = pal["green"]
    straw = pal["straw"]
    white = pal["white"]

    # 1) Twin Wrought-Iron Wall-Mounting Tabs at Top (x=9..11 and x=36..38, y=1..3)
    for mx in (10, 37):
        c.stroke_rect(mx - 1, 1, mx + 1, 3, dwood[0])
        c.put(mx, 2, steel[5])  # shiny screw/eyelet head

    # 2) Chamfered Oak Frame & Honey-Cedar Perforated Pegboard (x=3..43, y=3..27)
    # Subtle drop shadow along bottom & right edge so it pops cleanly on any wall
    c.hline(5, 44, 28, dwood[0])
    c.vline(44, 5, 27, dwood[0])

    c.stroke_rect(3, 3, 43, 27, dwood[0])
    # Oak frame bevels (x=4..42, y=4..26)
    c.hline(4, 42, 4, cha[7])    # sunlit top oak frame
    c.hline(4, 42, 26, wood[3])  # shaded bottom oak frame
    c.vline(4, 4, 26, cha[6])    # sunlit left oak frame
    c.vline(42, 4, 26, wood[3])  # shaded right oak frame
    c.stroke_rect(5, 5, 41, 25, wood[2])

    # Recessed honey-birch/cedar pegboard interior (x=6..40, y=6..24) with regular 3x3 peg holes!
    for y in range(6, 25):
        for x in range(6, 41):
            gn = hnoise(x, y, 901)
            if (x % 3 == 1) and (y % 3 == 1):
                # Crisp dark pegboard hole
                col = dwood[2]
            else:
                col = cedar[5] if gn < 155 else (fwood[4] if gn < 220 else cedar[6])
            c.put(x, y, col)

    # =========================================================================
    # 3) Hanging Garden Tools & Braided Straw Sunhat (Left -> Right)
    # =========================================================================

    # --- Item A: Burnished Copper Watering Can (x=2..16, y=7..22) ---
    # Long angled spout jutting slightly past left oak frame at x=2..8 for lively 3/4 silhouette!
    c.put(12, 7, steel[5])  # iron peg on board
    # Arched tubular copper top handle (x=9..15, y=8..11)
    c.hline(10, 14, 8, dwood[0])
    c.hline(10, 14, 9, ora[5])
    c.put(9, 9, dwood[0])
    c.put(15, 9, dwood[0])
    c.vline(9, 10, 12, ora[4])
    c.vline(15, 10, 14, aka[3])
    c.vline(16, 11, 15, dwood[0])  # loop rear handle + shadow

    # Spout & Brass Rose Sprinkler Head angling solidly from lower-left body (x=8, y=17..19) up-left to (x=2..5, y=10..13)
    for step in range(5):
        sx = 8 - step
        sy = 18 - step
        c.put(sx, sy - 2, dwood[0])
        c.put(sx, sy - 1, ora[5])
        c.put(sx, sy, aka[4])
        c.put(sx, sy + 1, dwood[0])
    # Round brass sprinkler rose head at tip (x=1..4, y=10..13)
    c.stroke_rect(1, 10, 4, 13, dwood[0])
    c.fill_rect(2, 11, 3, 12, yel[5])
    c.put(2, 12, yel[4])

    # Cylindrical burnished copper watering-can body (x=8..15, y=12..21)
    c.stroke_rect(8, 12, 15, 21, dwood[0])
    c.vline(16, 13, 22, wood[1])  # crisp drop shadow on pegboard!
    c.hline(9, 15, 22, wood[1])
    for wy in range(13, 21):
        for wx in range(9, 15):
            if wy == 16:
                # Raised brass reinforcing rib around middle of copper can
                col = yel[5] if wx <= 11 else yel[3]
            elif wx in (9, 10):
                col = ora[5] if wx == 10 else ora[4]  # bright burnished copper specular
            elif wx in (11, 12):
                col = aka[5]
            else:
                col = aka[3] if wx == 13 else aka[2]
            c.put(wx, wy, col)
    c.put(10, 14, white[6])  # gleaming copper glint!

    # --- Item B: Bypass Pruning Shears / Secateurs (x=18..23, y=6..19) ---
    c.put(20, 6, steel[5])  # peg hook
    # Curved polished steel bypass blades pointing upward (x=19..22, y=7..11)
    c.put(20, 7, dwood[0])
    c.put(19, 8, dwood[0])
    c.put(20, 8, steel[6])
    c.put(21, 8, steel[4])
    c.put(22, 8, dwood[0])
    c.put(19, 9, steel[5])
    c.put(20, 9, white[6])
    c.put(21, 9, steel[3])
    c.put(19, 10, steel[4])
    c.put(20, 10, steel[5])
    c.put(21, 10, steel[2])
    # Brass pivot bolt & spring at y=11..12
    c.put(20, 11, yel[5])
    c.put(21, 11, dwood[0])
    c.put(20, 12, steel[3])
    # Twin barn-red vinyl-dipped handles curving apart (x=18..22, y=12..18)
    for hy in range(12, 19):
        lx = 19 if hy < 15 else 18
        rx = 21 if hy < 15 else 22
        c.put(lx, hy, red[4] if hy < 17 else red[3])
        c.put(lx - 1, hy, dwood[0])
        c.put(rx, hy, red[3] if hy < 17 else red[2])
        c.put(rx + 1, hy, wood[1])  # shadow on pegboard
    c.put(18, 19, dwood[0])
    c.put(22, 19, dwood[0])

    # Small Wooden Peg Shelf at Bottom-Center Holding Coiled Garden Raffia (x=17..23, y=21..24)
    c.hline(17, 23, 24, wood[2])
    c.hline(17, 23, 23, cha[6])
    c.fill_rect(18, 21, 22, 22, straw[4])
    c.put(19, 21, straw[5])
    c.put(20, 22, red[3])  # red band around raffia bundle

    # --- Item C: Pair of Hanging Hand Trowels (x=25..32, y=7..23) ---
    # 1) Pointed Polished-Steel Garden Trowel (x=25..28, y=7..23)
    c.put(26, 7, steel[5])  # leather lanyard / peg
    c.vline(26, 8, 12, cha[6])   # turned ash wood handle
    c.vline(27, 8, 12, wood[2])  # handle shadow
    c.put(26, 13, yel[5])        # brass ferrule collar
    # Scoop trowel blade (x=25..27, y=14..21, tapering to point at y=22)
    for ty in range(14, 21):
        c.put(24, ty, dwood[0])
        c.put(25, ty, white[6] if ty < 18 else steel[5])
        c.put(26, ty, steel[4])
        c.put(27, ty, steel[2])
        c.put(28, ty, wood[1])
    c.put(25, 21, dwood[0])
    c.put(26, 21, steel[5])
    c.put(27, 21, dwood[0])
    c.put(26, 22, dwood[0])

    # 2) Three-Tine Hand Cultivator Fork (x=29..32, y=8..22)
    c.put(30, 8, steel[5])
    c.vline(30, 9, 13, green[4])  # sage/emerald painted wooden handle
    c.vline(31, 9, 13, dwood[1])
    c.put(30, 14, yel[4])         # brass ferrule
    c.hline(29, 31, 15, steel[4]) # fork shoulder bar
    for fy in range(16, 21):
        c.put(29, fy, steel[5])
        c.put(30, fy, steel[4] if fy < 19 else dwood[2])
        c.put(31, fy, steel[3])
    c.put(29, 21, steel[6])
    c.put(31, 21, steel[5])

    # --- Item D: Braided Golden-Straw Sunhat with Red Country Ribbon (x=33..46, y=8..25) ---
    # Tilted sunhat hanging on right peg, overlapping right oak frame onto x=44..46!
    hcx, hcy = 39.0, 15.5
    # Cast shadow of sunhat onto pegboard & oak frame (shifted +1, +1)
    for y in range(9, 25):
        for x in range(33, 46):
            dx = (x - (hcx + 1.0)) / 6.2
            dy = (y - (hcy + 1.2)) / 6.8
            if dx * dx + dy * dy <= 1.0 and c.get(x, y)[3] > 0:
                c.put(x, y, dwood[1])

    # Wide oval braided straw brim (rx=6.2, ry=6.8 -> x=33..45, y=9..22)
    for y in range(8, 24):
        for x in range(32, 47):
            dx = (x - hcx) / 6.2
            dy = (y - hcy) / 6.8
            r = math.hypot(dx, dy)
            if r > 1.05:
                continue
            if r >= 0.88:
                # Crisp dark outer straw brim contour (darkwood[0], never pure black!)
                c.put(x, y, dwood[0])
            else:
                # Concentric braided straw weave rings
                ring = int(r * 7.0)
                weave = (x + y) % 2
                lit = (dx * -0.5 + dy * -0.7)
                if lit > 0.15:
                    col = yel[5] if (ring + weave) % 2 == 0 else straw[5]
                elif lit > -0.25:
                    col = straw[4] if weave == 0 else yel[4]
                else:
                    col = cha[5] if weave == 0 else straw[2]
                c.put(x, y, col)

    # Crimson/Rose Country Ribbon Band & Raised Straw Crown Centered at (39, 15)
    for y in range(11, 20):
        for x in range(35, 44):
            dx = (x - hcx) / 3.5
            dy = (y - (hcy - 0.3)) / 3.8
            cr = math.hypot(dx, dy)
            if 0.76 <= cr <= 1.05:
                # Charming red gingham/satin hatband encircling crown base!
                c.put(x, y, red[4] if (x + y) % 2 == 0 else red[2])
            elif cr < 0.76:
                # Domed woven straw crown with bright top-left highlight
                lit = -dx * 0.5 - dy * 0.7
                if lit > 0.25:
                    c.put(x, y, yel[5])
                elif lit > -0.2:
                    c.put(x, y, straw[5] if (x + y) % 2 == 0 else yel[4])
                else:
                    c.put(x, y, straw[3])

    # Trailing Twin Red Ribbon Tails Fluttering Below Hatband (x=38..42, y=19..25)
    c.line(39, 19, 38, 24, red[3])
    c.line(40, 19, 42, 24, red[4])
    c.put(38, 25, dwood[0])
    c.put(42, 25, dwood[0])
    c.put(39, 18, pink[4])  # ribbon bow knot highlight

    return c


# =============================================================================
# Metadata Specification & Strict Staging Verification Runner
# =============================================================================


SPRITE_SPECS: List[Tuple[str, Tuple[int, int], bool, Callable[[Palette], PixelCanvas], Dict[str, object]]] = [
    (
        "fm-f18-in-wall-store",
        (48, 32),
        True,
        build_wall_store,
        {
            "id": "fm-f18-in-wall-store",
            "name": "시골 잡화점 초록 웨인스코팅 내벽",
            "type": "structure",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "wall",
                "general-store",
                "wainscoting",
                "beadboard",
                "sage-green",
                "plaster",
            ],
            "description": "48px 수평 주기 이음매를 갖춘 세이지 그린 비드보드 웨인스코팅과 크림 회벽, 참나무 허리몰딩·천장 코니스 구조의 시골 잡화점 2단 내벽.",
        },
    ),
    (
        "fm-f18-in-wall-tavern",
        (48, 32),
        True,
        build_wall_tavern,
        {
            "id": "fm-f18-in-wall-tavern",
            "name": "사과주 주점 참나무 반목조 내벽",
            "type": "structure",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "wall",
                "tavern",
                "pub",
                "half-timber",
                "oak",
                "sconce",
            ],
            "description": "따스한 황토빛 회벽과 참나무 반목조 기둥·대각 가새, 어두운 참나무 다도 패널링과 황동 벽등 장식이 어우러진 48px 연속 주기 사과주 주점 내벽.",
        },
    ),
    (
        "fm-f18-in-wall-winery",
        (48, 32),
        True,
        build_wall_winery,
        {
            "id": "fm-f18-in-wall-winery",
            "name": "와이너리 지하 아치 석조 내벽",
            "type": "structure",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "wall",
                "winery",
                "cellar",
                "stone-arch",
                "brick",
                "torch",
            ],
            "description": "차분하게 다듬은 지하 저장고 회청색 마름돌 기둥과 붉은 벽돌 부수아르(voussoir) 매입 아치, 단조 쇠 횃불 브래킷을 갖춘 와이너리 셀러 내벽.",
        },
    ),
    (
        "fm-f18-in-wall-smithy",
        (48, 32),
        True,
        build_wall_smithy,
        {
            "id": "fm-f18-in-wall-smithy",
            "name": "시골 대장간 그을린 화강석 내벽",
            "type": "structure",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "wall",
                "smithy",
                "forge",
                "fieldstone",
                "granite",
                "tool-rail",
            ],
            "description": "화덕 연기에 그을린 적벽돌 상부 벽면과 집게·망치·말편자·줄이 걸린 쇠 공구 걸이대, 거친 화강암 자연석 하부 기초로 이루어진 시골 대장간 내벽.",
        },
    ),
    (
        "fm-f18-in-wall-creamery",
        (48, 32),
        True,
        build_wall_creamery,
        {
            "id": "fm-f18-in-wall-creamery",
            "name": "유제품 공방 청결 백타일 내벽",
            "type": "structure",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "wall",
                "creamery",
                "dairy",
                "subway-tile",
                "ceramic",
                "pine",
            ],
            "description": "따뜻한 꿀빛 소나무 상부 프리즈와 스카이블루 유약 테두리·체크 띠장, 청결한 순백 서브웨이 세라믹 타일 하부로 마감한 유제품 공방 내벽.",
        },
    ),
    (
        "fm-f18-in-seed-packet-rack",
        (48, 48),
        False,
        build_seed_packet_rack,
        {
            "id": "fm-f18-in-seed-packet-rack",
            "name": "종자 봉투 회전·계단 진열대",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": [
                "farm-valley",
                "indoor",
                "general-store",
                "seed-rack",
                "seeds",
                "display",
                "gardening",
                "tall-furniture",
            ],
            "description": "무문자(ZERO text) 작물 그림 아이콘이 그려진 빨강·노랑·초록·파랑 씨앗 봉투들이 4단 계단식 원목 선반에 가득 꽂히고 하단 씨앗 서랍장을 갖춘 잡화점 종자 진열대.",
        },
    ),
    (
        "fm-f18-in-general-cash-counter",
        (64, 32),
        False,
        build_general_cash_counter,
        {
            "id": "fm-f18-in-general-cash-counter",
            "name": "잡화점 황동 금전등록기 카운터",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "general-store",
                "counter",
                "cash-register",
                "scale",
                "candy-jar",
                "shop",
            ],
            "description": "빈티지 황동 금전등록기와 노끈 실패, 황동 양팔 접시저울, 알록달록한 사탕 유리병이 참나무 상판 위에 정갈히 놓인 3/4 시점 시골 잡화점 계산 카운터.",
        },
    ),
    (
        "fm-f18-in-bulk-grain-bins",
        (48, 32),
        False,
        build_bulk_grain_bins,
        {
            "id": "fm-f18-in-bulk-grain-bins",
            "name": "곡물·사료 벌크 나무통 진열대",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "general-store",
                "grain-bins",
                "corn",
                "oats",
                "wheat",
                "beans",
            ],
            "description": "경사진 유리 덮개 너머로 황금 옥수수·압착 귀리·호박빛 통밀·붉은 팥이 가득 담긴 네 칸의 원목 벌크 통에 양철 곡물 스쿱을 곁들인 곡물·사료 진열대.",
        },
    ),
    (
        "fm-f18-in-farm-tool-wall",
        (48, 32),
        False,
        build_farm_tool_wall,
        {
            "id": "fm-f18-in-farm-tool-wall",
            "name": "농기구·밀짚모자 벽걸이 판",
            "type": "wall_mounted",
            "w": 3,
            "h": 2,
            "hang": True,
            "tags": [
                "farm-valley",
                "indoor",
                "wall-mounted",
                "hanging",
                "pegboard",
                "watering-can",
                "straw-hat",
                "tools",
            ],
            "description": "참나무 테두리 타공 보드 위에 구리 물뿌리개와 붉은 손잡이 전정가위, 모종삽·삼지창 호미 한 쌍, 붉은 리본 밀짚모자가 나란히 걸린 벽걸이 수납판.",
        },
    ),
]


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate V13 farm-valley interior walls & general store fixtures (9 Gold Standard sprites)."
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

    with tempfile.TemporaryDirectory(prefix="ogv2_v13_farm_walls_store_in_") as tmp_dir:
        stage_dir = Path(tmp_dir)
        staged: List[Tuple[str, Path, object]] = []

        for sprite_id, expected_dim, full_opaque_wall, builder_fn, meta_dict in SPRITE_SPECS:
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
            if full_opaque_wall and report.opaque_pixels != expected_dim[0] * expected_dim[1]:
                raise RuntimeError(
                    f"{sprite_id}: interior north wall must be 100% opaque "
                    f"({expected_dim[0] * expected_dim[1]} px), got {report.opaque_pixels}"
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
