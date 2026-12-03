#!/usr/bin/env python3
"""
Worker V14 — farm-valley 3/4 Winery, Cider Tavern & Country Bakery Interiors (11 Gold Standard Sprites)
Locked palette: harness/object-gen-v2/palettes/farm-valley.json (pv=0, av=0, #000000=0)

Reference anchors matched:
  - tiledata/farm-ogv2/pieces/fm-ogv2-artisan-kegs.png (3/4 coopered oak barrel staves, riveted iron hoops, brass tap)
  - tiledata/farm-valley/ogv2-w12/pieces/fm-in-hearth-kitchen.png (country cabinetry, gingham towel, bread loaf, copper kettle)
  - tiledata/farm-valley/ogv2-w12/pieces/fm-in-brick-fireplace.png (arched masonry hearth, oak mantel, candlesticks, fire)
  - tiledata/farm-valley/ogv2-w12/pieces/fm-in-harvest-dining-table.png (red-white gingham cloth, pie, Country oak furniture)

Sprites authored (16px grid, ZERO text/letters):
  1.  fm-f18-in-giant-oak-cask        (3x3 = 48x48 px, tall_furniture) — 와이너리 대형 숙성 참나무 통
  2.  fm-f18-in-wine-bottle-wall      (3x3 = 48x48 px, tall_furniture) — 와인병 격자 지하 벽장
  3.  fm-f18-in-tasting-bar-counter   (4x2 = 64x32 px, low_furniture)  — 시음회 참나무 바 카운터
  4.  fm-f18-in-grape-crusher-vat     (3x2 = 48x32 px, low_furniture)  — 포도 으깸 발효 나무통
  5.  fm-f18-in-copper-alembic-still  (2x3 = 32x48 px, tall_furniture) — 구리 증류기 알렘빅
  6.  fm-f18-in-tavern-tap-bar        (4x2 = 64x32 px, low_furniture)  — 사과주 주점 생맥주 탭 카운터
  7.  fm-f18-in-bakery-glass-case     (3x2 = 48x32 px, low_furniture)  — 시골 빵집 유리 진열장
  8.  fm-f18-in-country-booth-table   (3x2 = 48x32 px, low_furniture)  — 주점 체크무늬 부스 식탁
  9.  fm-f18-in-hearth-stew-cauldron  (3x3 = 48x48 px, tall_furniture) — 주점 무쇠 솥 벽난로 화덕
  10. fm-f18-in-bread-cooling-rack    (2x3 = 32x48 px, tall_furniture) — 갓 구운 식빵 식힘 선반
  11. fm-f18-in-upright-country-piano (3x2 = 48x32 px, tall_furniture) — 시골 주점 업라이트 피아노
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
DEFAULT_META_PATH = REPO_ROOT / "tiledata/farm-valley/ogv2-f180/meta_v14.json"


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
    """Deterministic spatial hash in 0..255 for wood grain, stone, pastry & grapes."""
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


# =============================================================================
# 1. fm-f18-in-giant-oak-cask (48x48, tall_furniture)
#    와이너리 대형 숙성 참나무 통 — monumental horizontal iron-hooped oak tun barrel
#    on heavy cradle chocks with brass tap, drip tub & tasting goblet.
# =============================================================================


def build_giant_oak_cask(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 48)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    yel = pal["yellow"]
    ora = pal["orange"]
    aka = pal["aka"]
    red = pal["red"]
    pink = pal["pink"]
    roof = pal["rooftile"]
    green = pal["green"]
    fol = pal["foliage"]
    glass = pal["glass"]
    white = pal["white"]

    # 1) Ground Contact Shadow (shifted slightly bottom-right from top-left key light)
    draw_ground_shadow(c, 3, 45, 43, 46, pal)

    # 2) Heavy Carved Timber Cradle Chocks & Cross-Beam Frame (y=32..45)
    # Rear cross-stretcher beam joining left & right chocks
    c.fill_rect(8, 37, 37, 41, dwood[2])
    c.hline(8, 37, 37, wood[3])
    c.hline(8, 37, 41, dwood[0])

    # Left & Right Sculpted Saddle Chock Legs (x=6..14 and x=31..39)
    for lx0, lx1, is_left in ((6, 14, True), (31, 39, False)):
        c.stroke_rect(lx0, 33, lx1, 44, dwood[0])
        for y in range(34, 44):
            for x in range(lx0 + 1, lx1):
                gn = hnoise(x, y, 101)
                if x == lx0 + 1:
                    col = cha[6] if is_left else cha[5]
                elif x == lx1 - 1:
                    col = wood[2]
                else:
                    col = cha[5] if gn < 150 else cedar[4]
                c.put(x, y, col)
        # Flared foot pad at bottom (y=43..45)
        c.stroke_rect(lx0 - 1, 43, lx1 + 1, 45, dwood[0])
        c.hline(lx0, lx1, 44, cha[6] if is_left else cha[4])
        # Heavy forged iron corner strap & bolt on chock front
        c.fill_rect(lx0 + 2, 38, lx1 - 2, 40, steel[2])
        c.put(lx0 + 3, 39, steel[5])
        c.put(lx1 - 3, 39, steel[4])

    # 3) Monumental Horizontal 3/4 Oak Tun Barrel Body (x=4..41, y=5..36)
    # Upper 3/4 arched cylinder dome (y=5..20) + circular/oval front chime & head (y=13..36)
    # First sculpt the 3/4 barrel drum silhouette (bilge widest in middle y=13..24)
    cx_barrel = 22.5
    for y in range(5, 36):
        if y <= 16:
            # Upper arched coopered back/top surface curving forward
            t = (16 - y) / 11.0
            half_w = int(round(18.5 - 5.5 * (t * t)))
        else:
            # Lower circular front chime taper
            dy = (y - 22.0) / 13.5
            half_w = int(round(18.5 * math.sqrt(max(0.0, 1.0 - 0.62 * dy * dy))))
        x_lo = int(round(cx_barrel - half_w))
        x_hi = int(round(cx_barrel + half_w))

        for x in range(x_lo, x_hi + 1):
            gn = hnoise(x, y, 112)
            # Outer silhouette outline in deep darkwood/kuro
            if x in (x_lo, x_hi) or y == 5 or (y == 35 and x_lo <= x <= x_hi):
                c.put(x, y, dwood[0])
                continue

            # Horizontal lighting gradient (sunlit upper-left, shaded right)
            nx = (x - cx_barrel) / max(1.0, half_w)
            # Stave grooves along the upper cylinder (y=6..15)
            is_stave_seam = y in (8, 12) and (gn > 40)

            # Two thick riveted wrought-iron bilge hoops wrapping the upper 3/4 cylinder!
            # Rear hoop at y=6..7, Front bilge hoop at y=10..12, Side hoop ears at y=16..28
            in_upper_hoop = y in (6, 7)
            in_front_hoop = y in (10, 11, 12)
            in_side_hoop = (x in (x_lo + 1, x_lo + 2, x_hi - 2, x_hi - 1)) and (13 <= y <= 29)

            if in_upper_hoop or in_front_hoop or in_side_hoop:
                if nx < -0.35:
                    hcol = steel[5] if y != 12 else steel[3]
                elif nx < 0.25:
                    hcol = steel[4] if y in (6, 10) else steel[3]
                else:
                    hcol = steel[2] if nx < 0.65 else kuro[1]
                # Rivet studs along the front iron hoop (y=11)
                if y == 11 and (x - x_lo) % 5 == 2 and x_lo + 2 < x < x_hi - 2:
                    hcol = white[5] if nx < 0.1 else steel[5]
                c.put(x, y, hcol)
            else:
                if is_stave_seam:
                    col = wood[2] if nx > 0.1 else wood[3]
                elif y <= 9:
                    col = cha[7] if nx < -0.15 else (cha[6] if nx < 0.35 else cha[5])
                elif y <= 15:
                    col = cha[7] if nx < -0.3 else (cha[6] if nx < 0.2 else (cha[4] if gn < 160 else wood[3]))
                else:
                    col = cha[6] if nx < -0.2 else (cha[5] if nx < 0.3 else wood[2])
                c.put(x, y, col)

    # Clean dark outline along curved upper shoulders so silhouette is razor-crisp
    for y in range(6, 35):
        row_opaque = [x for x in range(c.w) if c.get(x, y)[3] > 0 and y <= 34]
        if row_opaque and y <= 33:
            c.put(min(row_opaque), y, dwood[0])
            c.put(max(row_opaque), y, dwood[0])

    # 4) Top Red-Wax Bung Plug & Glass Fermentation Airlock Bubbler (x=20..25, y=1..6)
    c.stroke_rect(20, 4, 25, 6, dwood[0])
    c.hline(21, 24, 5, red[3])      # crimson sealing wax bung collar
    c.put(21, 4, pink[4])
    # Twisting glass S-bubbler airlock at y=1..4
    c.put(22, 3, glass[3])
    c.put(23, 3, glass[6])
    c.put(22, 2, glass[5])
    c.put(23, 2, white[6])
    c.put(23, 1, glass[4])
    c.put(24, 2, glass[2])

    # 5) Circular/Elliptical Recessed Front Oak Cask Head & Chime Rim (cx=22.5, cy=24.5)
    hcx, hcy = 22.5, 24.5
    rx_outer, ry_outer = 15.2, 10.8
    rx_inner, ry_inner = 12.8, 8.6

    for y in range(13, 36):
        for x in range(6, 40):
            dx = x - hcx
            dy = y - hcy
            d_out = (dx / rx_outer) ** 2 + (dy / ry_outer) ** 2
            d_in = (dx / rx_inner) ** 2 + (dy / ry_inner) ** 2
            if d_out <= 1.0:
                gn = hnoise(x, y, 125)
                if d_out >= 0.84:
                    # Outer iron chime ring & darkwood groove
                    c.put(x, y, dwood[0] if dy > 0 else steel[2])
                elif d_in > 1.0:
                    # Protruding beveled oak chime rim (lit on bottom-right inner bevel & top-left outer lip)
                    if dx + dy < -2.0:
                        c.put(x, y, cha[7])
                    elif dx + dy > 4.0:
                        c.put(x, y, wood[3])
                    else:
                        c.put(x, y, cha[6] if gn < 160 else cedar[5])
                else:
                    # Recessed flat coopered oak cask head!
                    # Deep shadow tucked right under upper chime overhang (dy < -5.5)
                    if d_in >= 0.82 and (dx + dy < 0):
                        c.put(x, y, dwood[1])
                    elif (y - 16) % 4 == 0:
                        # Crisp horizontal head-plank join seam
                        c.put(x, y, wood[2] if dx > 0 else wood[3])
                    else:
                        if dx < -3:
                            col = cha[6] if gn < 170 else cedar[5]
                        elif dx < 4:
                            col = cha[5] if gn < 165 else cha[6]
                        else:
                            col = cha[4] if gn < 165 else wood[3]
                        c.put(x, y, col)

    # Transverse oak head-bar brace across middle of cask head (y=23..25) with brass studs
    c.fill_rect(11, 23, 34, 25, wood[3])
    c.hline(11, 34, 23, cha[6])
    c.hline(11, 34, 25, dwood[1])
    for bx in (13, 17, 28, 32):
        c.put(bx, 24, yel[5])

    # Pictorial Carved Grape-Cluster & Vine-Leaf Emblem in Upper Head (x=19..26, y=17..22, ZERO text!)
    # Green vine leaves at y=17..18
    c.hline(19, 21, 18, fol[4])
    c.hline(24, 26, 18, green[4])
    c.put(22, 17, wood[2])  # stem
    c.put(23, 17, fol[5])
    # Plump purple-ruby grape cluster pyramid (y=18..22)
    grape_pts = [
        (21, 19, roof[2]), (22, 19, pink[4]), (23, 19, red[2]), (24, 19, roof[1]),
        (20, 20, roof[3]), (21, 20, red[3]),  (22, 20, roof[2]), (23, 20, pink[3]), (24, 20, roof[1]),
        (21, 21, red[2]),  (22, 21, pink[4]), (23, 21, roof[2]),
        (22, 22, roof[1]),
    ]
    for gx, gy, gcol in grape_pts:
        c.put(gx, gy, gcol)

    # 6) Heavy Oversized Brass T-Handle Tap / Spigot (x=20..25, y=27..35)
    # Brass mounting escutcheon plate on lower head
    c.stroke_rect(20, 27, 25, 31, dwood[0])
    c.fill_rect(21, 28, 24, 30, ora[4])
    c.put(21, 28, yel[5])
    # T-bar brass turn handle at y=26..27
    c.hline(19, 26, 26, dwood[0])
    c.hline(20, 25, 27, yel[5])
    c.put(20, 26, yel[5])
    c.put(25, 26, ora[4])
    # Projecting curved brass spout nozzle (x=22..23, y=31..35)
    c.fill_rect(22, 31, 23, 34, yel[5])
    c.put(23, 33, ora[3])
    c.put(21, 32, dwood[0])
    c.put(24, 32, dwood[0])
    # Glistening ruby wine droplet falling from brass tap into catch tub!
    c.put(22, 35, red[3])
    c.put(22, 36, pink[4])
    c.put(22, 37, red[4])

    # 7) Small Coopered Oak Drip Catch-Tub Under Spigot (x=18..27, y=38..45)
    c.stroke_rect(18, 39, 27, 45, dwood[0])
    # Ruby wine surface inside elliptical tub mouth (y=38..40)
    c.hline(19, 26, 38, dwood[0])
    c.hline(19, 26, 39, red[2])
    c.hline(20, 25, 40, red[3])
    c.put(21, 39, pink[4])  # specular ripple around falling drop
    # Oak staves & iron hoop on catch-tub
    for x in range(19, 27):
        col = cha[6] if x < 22 else (cha[5] if x < 25 else wood[3])
        c.put(x, 41, col)
        c.put(x, 42, steel[4] if x < 23 else steel[2])  # iron hoop
        c.put(x, 43, col)
        c.put(x, 44, wood[2])

    # 8) Oak Tasting Pedestal Block & Stemmed Ruby Wine Goblet on Right (x=39..45, y=31..45)
    # Pedestal barrel/stump table at x=39..45, y=36..45
    c.stroke_rect(39, 36, 45, 45, dwood[0])
    c.hline(40, 44, 36, cha[7])  # sunlit pedestal top
    c.hline(40, 44, 37, cedar[5])
    c.hline(40, 44, 38, dwood[1])
    for y in range(39, 45):
        for x in range(40, 45):
            if y == 41:
                c.put(x, y, steel[4] if x < 43 else steel[2])
            else:
                c.put(x, y, cha[5] if x < 43 else wood[3])

    # Stemmed Crystal Tasting Goblet filled with glowing Ruby Wine (x=40..44, y=30..36)
    c.hline(41, 43, 30, glass[6])  # crystal rim
    c.put(40, 31, glass[5])
    c.put(44, 31, glass[3])
    c.hline(41, 43, 31, pink[4])   # ruby meniscus
    c.hline(41, 43, 32, red[3])    # deep ruby wine bowl
    c.put(41, 32, white[6])        # crystal glint!
    c.put(40, 32, glass[4])
    c.put(44, 32, glass[2])
    c.hline(41, 43, 33, red[1])
    c.put(42, 34, glass[5])        # crystal stem
    c.put(42, 35, glass[6])
    c.hline(41, 43, 36, white[6])  # crystal foot resting on pedestal

    return c


# =============================================================================
# 2. fm-f18-in-wine-bottle-wall (48x48, tall_furniture)
#    와인병 격자 지하 벽장 — dark-wood diamond-lattice cellar rack packed with
#    ruby & emerald glass wine necks, top reserve magnum & tasting glasses.
# =============================================================================


def build_wine_bottle_wall(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 48)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    ink = pal["ink"]
    yel = pal["yellow"]
    ora = pal["orange"]
    red = pal["red"]
    pink = pal["pink"]
    roof = pal["rooftile"]
    fol = pal["foliage"]
    green = pal["green"]
    glass = pal["glass"]
    white = pal["white"]
    cream = pal["cream"]

    # 1) Ground Contact Shadow
    draw_ground_shadow(c, 2, 45, 44, 47, pal)

    # 2) 3/4 Top Walnut Cornice & Cellar Cabinet Deck (x=2..45, y=4..11)
    # Visible 3/4 top deck (y=4..9) + molded front cornice nose (y=10..11)
    c.hline(4, 43, 4, dwood[0])
    c.hline(3, 44, 5, dwood[0])
    for y in range(5, 10):
        x0 = 4 if y == 5 else 3
        x1 = 43 if y == 5 else 44
        c.put(x0 - 1, y, dwood[0])
        c.put(x1 + 1, y, dwood[0])
        for x in range(x0, x1 + 1):
            gn = hnoise(x, y, 205)
            if y == 5:
                col = wood[5]
            elif y == 9:
                col = cha[6]  # sunlit front cornice bevel
            else:
                col = wood[4] if gn < 150 else (dwood[4] if gn < 215 else cedar[4])
            c.put(x, y, col)

    # Overhanging walnut crown molding at y=10..11
    c.stroke_rect(2, 10, 45, 11, dwood[0])
    c.hline(3, 44, 10, cha[5])
    c.hline(3, 44, 11, dwood[2])

    # Props on Top Cellar Deck:
    # Left: Horizontal Reserve Emerald Magnum Bottle on Wooden Cradle (x=7..19, y=2..8)
    c.hline(8, 17, 7, dwood[1])  # cradle shadow
    c.stroke_rect(7, 3, 15, 7, fol[0])
    c.fill_rect(8, 4, 14, 6, fol[3])
    c.hline(8, 14, 4, green[4])  # emerald glass highlight
    c.put(9, 4, white[6])
    c.fill_rect(10, 5, 12, 6, cream[5])  # pictorial vintage band (no letters!)
    c.put(11, 5, red[3])                 # tiny wax crest dot
    # Bottle neck & crimson wax seal pointing right (x=16..19, y=4..6)
    c.hline(16, 17, 4, green[3])
    c.hline(16, 17, 5, fol[2])
    c.hline(18, 19, 4, red[3])
    c.hline(18, 19, 5, red[2])

    # Center-Right: Brass Cellar Candle Holder + Two Stemmed Glasses (x=26..40, y=1..8)
    # Lit brass cellar taper at x=27..30, y=1..8
    c.hline(27, 30, 7, yel[5])
    c.put(28, 6, ora[4])
    c.vline(28, 3, 5, cream[6])
    c.put(28, 1, white[6])
    c.put(28, 2, yel[5])
    c.put(29, 2, ora[4])
    # Two crystal glasses at x=33..35 and x=37..39
    for gx in (33, 37):
        c.hline(gx, gx + 2, 3, glass[6])
        c.hline(gx, gx + 2, 4, red[3] if gx == 33 else yel[5])
        c.put(gx, 4, white[6])
        c.put(gx + 1, 5, glass[5])
        c.put(gx + 1, 6, glass[4])
        c.hline(gx, gx + 2, 7, white[6])

    # 3) Main Walnut Cabinet Frame & Two Tall Diamond-Lattice Cellar Bays (y=12..38)
    c.fill_rect(2, 12, 45, 44, dwood[0])

    # Left stile (x=3..4), Center divider pilaster (x=23..24), Right stile (x=43..44)
    for y in range(12, 39):
        c.put(3, y, wood[4])
        c.put(4, y, dwood[3])
        c.put(23, y, wood[4])
        c.put(24, y, dwood[2])
        c.put(43, y, wood[3])
        c.put(44, y, dwood[2])

    # Brass corner reinforcement plates on top & bottom of outer pilasters
    for py in (13, 37):
        c.put(3, py, yel[5])
        c.put(4, py, ora[4])
        c.put(23, py, yel[5])
        c.put(43, py, yel[4])

    # Deep dark cellar shadow inside Left Bay (x=5..22, y=12..38) & Right Bay (x=25..42, y=12..38)
    c.fill_rect(5, 12, 22, 38, ink[0])
    c.fill_rect(25, 12, 42, 38, ink[0])

    # Helper to draw a crisp diagonal diamond X-lattice with tucked wine bottle necks!
    # Pitch = 6px! Within an 18px-wide bay (x=5..22 -> 18px; x=25..42 -> 18px) and height 27px (y=12..38):
    # Diagonal slats occur where ((x - bx0) + (y - 12)) % 6 == 0 or ((x - bx0) - (y - 12)) % 6 == 0!
    for bay_idx, bx0 in enumerate((5, 25)):
        bx1 = bx0 + 17
        # First draw the diagonal walnut X-lattice slats
        for y in range(12, 39):
            for x in range(bx0, bx1 + 1):
                u = x - bx0
                v = y - 12
                d1 = (u + v) % 6
                d2 = (u - v) % 6
                if d1 == 0 or d2 == 0:
                    if d1 == 0 and d2 == 0:
                        # Slats crossing joint with tiny brass pin highlight on alternate nodes
                        c.put(x, y, cha[5] if (u + v) % 12 == 0 else wood[4])
                    elif d1 == 0:
                        # Top-left facing diagonal slat edge (sunlit)
                        c.put(x, y, wood[4] if u < 12 else dwood[4])
                    else:
                        # Shaded diagonal slat
                        c.put(x, y, dwood[3])

        # Now pack glowing Ruby, Emerald & Amber Wine Bottle Shoulders + Foil Necks
        # into every diamond cell center!
        # Diamond centers occur where (u + v) % 6 == 3 and (u - v) % 6 == 3
        for y in range(14, 37):
            for x in range(bx0 + 2, bx1 - 1):
                u = x - bx0
                v = y - 12
                if (u + v) % 6 == 3 and (u - v) % 6 == 3:
                    cell_hash = hnoise(x, y, 240 + bay_idx * 31)
                    # Choose vintage bottle glass & capsule foil:
                    # Bay 0 (Left): Predominantly Ruby Burgundy & Rosé Reserve + a few Emerald
                    # Bay 1 (Right): Predominantly Emerald Riesling & Golden Ice-Wine + Ruby accents
                    if bay_idx == 0:
                        if cell_hash < 155:
                            shoulder_dk, shoulder_lt, foil = roof[1], red[3], red[4]
                        elif cell_hash < 215:
                            shoulder_dk, shoulder_lt, foil = red[1], pink[3], yel[5]
                        else:
                            shoulder_dk, shoulder_lt, foil = fol[1], green[3], cream[6]
                    else:
                        if cell_hash < 150:
                            shoulder_dk, shoulder_lt, foil = fol[1], green[4], yel[5]
                        elif cell_hash < 210:
                            shoulder_dk, shoulder_lt, foil = cha[2], ora[4], cream[6]
                        else:
                            shoulder_dk, shoulder_lt, foil = roof[1], red[3], pink[4]

                    # 3x3 rounded bottle shoulder + bright 1px glass glint + central neck capsule!
                    c.put(x - 1, y, shoulder_lt)
                    c.put(x + 1, y, shoulder_dk)
                    c.put(x, y - 1, shoulder_lt)
                    c.put(x, y + 1, shoulder_dk)
                    c.put(x - 1, y - 1, white[6])  # crisp glass shoulder specular!
                    c.put(x, y, foil)               # gleaming cork/foil capsule neck pointing out!

    # Horizontal walnut rail dividing diamond rack from lower cellar crate drawers (y=38..39)
    c.hline(3, 44, 38, cha[5])
    c.hline(3, 44, 39, dwood[1])

    # 4) Lower Wooden Wine-Crate Drawers & Bracket Plinth (y=40..45)
    for bx0, bx1 in ((5, 22), (25, 42)):
        c.stroke_rect(bx0, 40, bx1, 43, dwood[1])
        for x in range(bx0 + 1, bx1):
            c.put(x, 41, cha[5] if x % 3 != 0 else cedar[4])
            c.put(x, 42, wood[3])
        # Brass bin-pull handle in middle
        mid_x = (bx0 + bx1) // 2
        c.hline(mid_x - 1, mid_x + 1, 41, yel[5])
        c.put(mid_x, 42, dwood[0])

    # Heavy cellar bracket feet (y=44..45)
    c.hline(2, 45, 44, dwood[0])
    c.fill_rect(3, 44, 8, 45, dwood[2])
    c.fill_rect(21, 44, 26, 45, dwood[2])
    c.fill_rect(39, 44, 44, 45, dwood[2])
    c.hline(2, 8, 45, dwood[0])
    c.hline(21, 26, 45, dwood[0])
    c.hline(39, 45, 45, dwood[0])

    return c


# =============================================================================
# 3. fm-f18-in-tasting-bar-counter (64x32, low_furniture)
#    시음회 참나무 바 카운터 — polished oak wine/cider tasting bar with crystal
#    decanter, stemmed glasses, cheese platter & grape bunch.
# =============================================================================


def build_tasting_bar_counter(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 32)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    yel = pal["yellow"]
    ora = pal["orange"]
    aka = pal["aka"]
    red = pal["red"]
    pink = pal["pink"]
    roof = pal["rooftile"]
    fol = pal["foliage"]
    green = pal["green"]
    glass = pal["glass"]
    white = pal["white"]
    cream = pal["cream"]

    # 1) Ground Contact Shadow
    draw_ground_shadow(c, 2, 61, 28, 31, pal)

    # 2) Polished Honey-Oak Bar Top (x=2..61, y=10..17, 7px 3/4 top + 2px beveled bullnose)
    c.hline(3, 60, 10, dwood[0])
    for y in range(11, 16):
        c.put(2, y, dwood[0])
        c.put(61, y, dwood[0])
        for x in range(3, 61):
            gn = hnoise(x, y, 305)
            # Subtle polished plank varnish streaks running horizontally
            if y == 15:
                col = cha[7] if (x + gn) % 7 != 0 else white[5]
            elif (x + y * 5) % 19 in (0, 1):
                col = cha[7]
            elif gn < 145:
                col = cha[6]
            elif gn < 215:
                col = cedar[5]
            else:
                col = cha[5]
            c.put(x, y, col)

    # Molded oak bullnose edge (y=16..17)
    c.put(2, 16, dwood[0])
    c.put(61, 16, dwood[0])
    c.hline(3, 60, 16, aka[5])
    c.hline(2, 61, 17, dwood[0])

    # 3) Architectural 3-Bay Oak & Walnut Recessed Tasting Bar Front + Brass Foot Rail (y=18..29)
    c.fill_rect(3, 18, 60, 29, dwood[0])
    for y in range(18, 28):
        c.put(4, y, cha[6])   # sunlit left corner pilaster
        c.put(5, y, cha[5])
        c.put(58, y, cha[4])  # shaded right corner pilaster
        c.put(59, y, wood[2])
        for x in range(6, 58):
            if y == 18:
                c.put(x, y, wood[2])  # shadow directly under overhanging bullnose
            elif y in (19, 26):
                c.put(x, y, cha[5] if y == 19 else wood[3])
            else:
                c.put(x, y, cha[4])

    # Three recessed burgundy-stained cellar-arch panels (x=8..21, 25..38, 42..55, y=20..25)
    for px0, px1 in ((8, 21), (25, 38), (42, 55)):
        # Pilaster stiles between bays
        if px0 > 8:
            c.vline(px0 - 3, 19, 26, wood[2])
            c.vline(px0 - 2, 19, 26, cha[6])
            c.put(px0 - 2, 19, yel[5])  # brass rosette stud
        c.stroke_rect(px0, 20, px1, 25, dwood[1])
        for py in range(21, 25):
            for px in range(px0 + 1, px1):
                gn = hnoise(px, py, 321)
                c.put(px, py, roof[1] if py == 21 else (wood[2] if gn < 160 else dwood[3]))
        # Raised diamond walnut medallion in middle of each panel
        mid_p = (px0 + px1) // 2
        c.hline(mid_p - 2, mid_p + 2, 22, cha[5])
        c.hline(mid_p - 2, mid_p + 2, 23, wood[4])
        c.put(mid_p, 22, yel[4])

    # Gleaming Full-Length Brass Foot-Rail & Brackets (y=26..28)
    c.hline(5, 58, 27, yel[5])
    c.hline(5, 58, 28, dwood[1])
    for bx in (9, 23, 40, 54):
        c.put(bx, 26, ora[4])
        c.put(bx, 27, white[6])  # specular ring on brass bracket
        c.put(bx, 28, cha[4])

    # 4) Rich Winery Tasting Countertop Props (y=1..15)

    # (A) Left: Wide-Bellied Crystal Wine Decanter (x=6..15, y=2..14)
    c.hline(7, 14, 14, wood[3])  # contact shadow on bar top
    # Faceted crystal stopper (x=9..12, y=1..3)
    c.hline(10, 11, 1, white[6])
    c.hline(9, 12, 2, glass[6])
    c.hline(10, 11, 3, glass[4])
    # Slender crystal neck (x=9..12, y=4..7)
    c.vline(9, 4, 7, glass[3])
    c.vline(10, 4, 7, white[6])
    c.vline(11, 4, 7, glass[6])
    c.vline(12, 4, 7, glass[2])
    # Broad curved crystal decanter belly filled with glowing ruby-garnet wine (x=6..15, y=8..13)
    for dy, (lx, rx) in enumerate(((8, 13), (7, 14), (6, 15), (6, 15), (7, 14), (8, 13))):
        y = 8 + dy
        c.put(lx, y, glass[2])
        c.put(rx, y, glass[1])
        for x in range(lx + 1, rx):
            if dy == 0:
                col = glass[6] if x < 11 else glass[4]
            elif dy == 1:
                col = pink[4] if x < 11 else red[3]  # bright ruby wine meniscus
            elif dy <= 4:
                col = red[3] if x < 11 else (red[2] if x < 13 else roof[1])
            else:
                col = roof[1]
            c.put(x, y, col)
    # Crisp curved crystal specular reflection on decanter left shoulder!
    c.put(8, 9, white[6])
    c.put(7, 10, white[6])
    c.put(7, 11, pink[5])

    # (B) Center-Left: Dark-Walnut Flight Paddle with 3 Stemmed Tasting Glasses (x=18..34, y=5..14)
    # Tasting paddle board at y=13..14
    c.fill_rect(18, 13, 34, 14, dwood[2])
    c.hline(19, 33, 13, wood[4])
    # 3 Stemmed Tasting Glasses: Ruby Red (x=19..22), Golden Cider/Chardonnay (x=24..27), Rosé (x=29..32)
    flights = [
        (19, red[3], pink[4], roof[1]),
        (24, yel[5], white[6], ora[4]),
        (29, pink[4], pink[5], red[3]),
    ]
    for gx, col_main, col_hi, col_sh in flights:
        # Delicate rim & bowl (y=5..9)
        c.hline(gx, gx + 3, 5, glass[6])
        c.put(gx, 6, glass[5])
        c.put(gx + 3, 6, glass[3])
        c.hline(gx + 1, gx + 2, 6, glass[4])
        # Wine fill inside bowl (y=7..9)
        c.put(gx, 7, glass[4])
        c.put(gx + 1, 7, col_hi)
        c.put(gx + 2, 7, col_main)
        c.put(gx + 3, 7, glass[2])
        c.put(gx, 8, glass[3])
        c.put(gx + 1, 8, col_main)
        c.put(gx + 2, 8, col_sh)
        c.put(gx + 3, 8, glass[2])
        c.hline(gx + 1, gx + 2, 9, glass[3])
        # Slender crystal stem (y=10..12) & base foot (y=13)
        c.put(gx + 1, 10, white[6])
        c.put(gx + 1, 11, glass[5])
        c.put(gx + 1, 12, glass[5])
        c.hline(gx, gx + 2, 13, white[6])

    # (C) Center-Right: Artisan Oak Cheese Platter with Cheddar Wedge & Brie Wheel (x=36..49, y=8..15)
    c.hline(37, 48, 15, wood[3])
    c.stroke_rect(36, 11, 49, 14, dwood[1])
    c.fill_rect(37, 12, 48, 13, cedar[5])
    # Golden aged cheddar wedge on left of board (x=37..42, y=8..12)
    c.hline(38, 41, 8, yel[5])
    c.fill_rect(37, 9, 42, 11, yel[5])
    c.hline(37, 42, 11, ora[4])  # cheddar rind/side
    c.put(39, 10, ora[4])        # cheese eye dimple
    c.put(41, 9, white[6])
    # Creamy white brie wedge & red berries on right of board (x=43..48, y=9..12)
    c.fill_rect(43, 9, 47, 11, cream[6])
    c.hline(43, 47, 11, yel[4])  # soft golden interior
    c.put(47, 12, red[3])        # crimson cranberry/strawberry garnish
    c.put(48, 11, red[4])

    # (D) Right: Dark-Green Reserve Wine Bottle & Lush Purple Grape Bunch (x=50..59, y=2..15)
    # Standing emerald reserve wine bottle (x=54..58, y=2..14)
    c.hline(55, 57, 2, yel[5])   # gold foil capsule top
    c.hline(55, 57, 3, ora[4])
    c.vline(55, 4, 6, green[4])
    c.vline(56, 4, 6, fol[3])
    c.vline(57, 4, 6, fol[1])
    c.stroke_rect(54, 7, 58, 14, fol[0])
    c.fill_rect(55, 8, 57, 13, fol[3])
    c.vline(55, 8, 13, green[4])
    c.put(55, 8, white[6])
    # Cream pictorial medallion label (no text!)
    c.fill_rect(55, 10, 57, 12, cream[6])
    c.put(56, 11, red[3])

    # Plump Cascading Purple Grape Cluster spilling across front-right (x=49..55, y=9..15)
    c.hline(50, 52, 9, green[4])  # fresh green vine leaf
    c.put(51, 8, fol[4])
    grape_cluster = [
        (50, 10, roof[2]), (51, 10, pink[4]), (52, 10, red[2]), (53, 10, roof[1]),
        (49, 11, red[3]),  (50, 11, roof[2]), (51, 11, red[3]), (52, 11, pink[3]), (53, 11, roof[1]),
        (50, 12, pink[4]), (51, 12, roof[2]), (52, 12, red[2]), (53, 12, roof[1]),
        (51, 13, red[3]),  (52, 13, roof[2]), (53, 13, pink[4]),
        (52, 14, roof[1]),
    ]
    for gx, gy, gcol in grape_cluster:
        c.put(gx, gy, gcol)

    return c


# =============================================================================
# 4. fm-f18-in-grape-crusher-vat (48x32, low_furniture)
#    포도 으깸 발효 나무통 — wide open-top stave vat filled with crushed purple
#    grapes, leaning wooden mash paddle & juice catch bucket.
# =============================================================================


def build_grape_crusher_vat(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    yel = pal["yellow"]
    ora = pal["orange"]
    red = pal["red"]
    pink = pal["pink"]
    roof = pal["rooftile"]
    navy = pal["navy"]
    green = pal["green"]
    fol = pal["foliage"]
    white = pal["white"]

    # 1) Ground Contact Shadow covering main stave vat + right juice bucket
    draw_ground_shadow(c, 2, 46, 27, 30, pal)

    # 2) Wide Open-Top Coopered Oak Stave Vat Body (cx=18.5, x=3..34, y=6..29)
    vcx, vcy_top = 18.5, 12.0
    rx_top, ry_top = 15.5, 5.8

    # First draw the slightly tapered lower coopered stave wall (y=12..28)
    for y in range(12, 29):
        t = (y - 12) / 16.0
        half_w = 15.3 - 1.1 * t
        # Curved bottom elliptical arc at y=25..28
        x_lo = int(round(vcx - half_w))
        x_hi = int(round(vcx + half_w))
        for x in range(x_lo, x_hi + 1):
            dx = (x - vcx) / half_w
            # Curve the bottom edge cleanly!
            bot_y = int(round(26.2 + 2.3 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            if y > bot_y:
                continue
            if y == bot_y or x in (x_lo, x_hi):
                c.put(x, y, dwood[0])
                continue

            gn = hnoise(x, y, 408)
            # Two riveted forged-iron hoops following the elliptical barrel curve!
            hoop_curve = int(round(1.6 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            in_hoop1 = y in (17 + hoop_curve, 18 + hoop_curve)
            in_hoop2 = y in (23 + hoop_curve, 24 + hoop_curve)

            if in_hoop1 or in_hoop2:
                if dx < -0.35:
                    hcol = steel[5]
                elif dx < 0.25:
                    hcol = steel[4] if y in (17 + hoop_curve, 23 + hoop_curve) else steel[3]
                else:
                    hcol = steel[2] if dx < 0.7 else kuro[1]
                # Rivet highlights
                if (x - x_lo) % 5 == 2 and y in (17 + hoop_curve, 23 + hoop_curve):
                    hcol = white[5] if dx < 0.2 else steel[5]
                c.put(x, y, hcol)
            else:
                # Vertical coopered oak staves (every 3px a stave seam)
                is_seam = (x - 4) % 3 == 0
                if is_seam:
                    col = wood[2] if dx > 0 else wood[3]
                elif dx < -0.35:
                    col = cha[7] if gn < 170 else cha[6]
                elif dx < 0.25:
                    col = cha[6] if gn < 140 else (cha[5] if gn < 210 else cedar[4])
                else:
                    col = cha[4] if gn < 150 else wood[3]
                # Subtle purple grape-juice stain drip near right spout!
                if x in (31, 32) and 16 <= y <= 22 and gn < 130:
                    col = roof[2]
                c.put(x, y, col)

    # 3) Elliptical 3/4 Open Rim & Crushed Purple Grape Must Interior (y=6..18)
    for y in range(6, 19):
        for x in range(2, 36):
            dx = (x - vcx) / rx_top
            dy = (y - vcy_top) / ry_top
            d2 = dx * dx + dy * dy
            if d2 <= 1.05:
                gn = hnoise(x, y, 422)
                if d2 >= 0.86:
                    # Outer darkwood rim outline
                    c.put(x, y, dwood[0])
                elif d2 >= 0.66:
                    # Thick coopered oak stave lip (bright sunlit top-left, warm mid-tone front)
                    c.put(x, y, cha[7] if (dx + dy < 0.2) else cha[5])
                else:
                    # Inside vat: top inner stave wall stained violet (y=8..9) + bubbling crushed purple grapes!
                    if y <= 9 and dy < -0.35:
                        c.put(x, y, roof[1] if gn < 140 else wood[2])
                    else:
                        # Rich crushed purple-ruby grape must, whole berries, pink foam & green stems!
                        if gn < 45:
                            col = pink[4]      # frothy pink fermentation foam / berry highlight
                        elif gn < 105:
                            col = red[3]       # ruby crushed juice pool
                        elif gn < 165:
                            col = roof[2]      # deep purple grape skin
                        elif gn < 215:
                            col = navy[1]      # dark Concord grape shadow
                        elif gn < 242:
                            col = roof[3]      # violet berry
                        else:
                            col = green[4]     # occasional fresh green grape stem
                        c.put(x, y, col)

    # Add a few unmistakable plump 2x2 grape berry clusters & white foam ring on the must surface
    for gx, gy in ((11, 12), (15, 11), (20, 13), (25, 12), (17, 14)):
        c.put(gx, gy, roof[2])
        c.put(gx + 1, gy, red[2])
        c.put(gx, gy - 1, pink[4])
    c.put(13, 13, pink[5])
    c.put(22, 11, white[5])

    # 4) Long Wooden Mash Paddle Leaning Out of the Crushed Grapes (x=21..33, y=1..14)
    # Submerged mash blade stained purple-violet at (x=20..24, y=11..14)
    c.fill_rect(21, 11, 24, 13, roof[3])
    c.hline(21, 24, 11, cha[5])
    # Diagonal turned oak shaft rising from (23, 11) up-right to T-grip at (31, 2)
    for step in range(10):
        px = 23 + (step * 8) // 9
        py = 11 - step
        c.put(px - 1, py, dwood[0])
        c.put(px, py, cha[7])
        c.put(px + 1, py, cha[5])
        c.put(px + 2, py, dwood[0])
    # T-handle grip at upper right (x=29..34, y=1..3)
    c.hline(29, 33, 1, dwood[0])
    c.hline(29, 33, 2, cha[7])
    c.hline(30, 34, 3, dwood[0])

    # 5) Brass Drain Spigot Streaming Fresh Ruby-Purple Juice into Small Coopered Bucket (x=32..45, y=19..29)
    # Brass spigot mounted on lower right stave (x=32..37, y=19..22)
    c.put(32, 20, dwood[0])
    c.hline(33, 36, 20, yel[5])
    c.hline(34, 35, 19, yel[5])  # turn key
    c.put(36, 21, ora[4])
    # Flowing ruby-violet juice stream (x=36..37, y=22..24)
    c.vline(36, 22, 24, red[3])
    c.put(37, 23, pink[4])

    # Small Iron-Hooped Oak Juice Bucket (x=34..45, y=21..29)
    c.stroke_rect(34, 22, 45, 29, dwood[0])
    # Elliptical open mouth filled with glossy ruby-purple juice!
    c.hline(35, 44, 21, dwood[0])
    c.hline(35, 44, 22, cha[7])
    c.hline(36, 43, 23, red[3])
    c.hline(36, 43, 24, roof[2])
    c.put(37, 23, pink[5])  # bright splash ripple where stream enters!
    # Bucket staves & iron hoop (y=25..28)
    for y in range(25, 29):
        for x in range(35, 45):
            if y == 26:
                c.put(x, y, steel[5] if x < 39 else steel[2])
            else:
                c.put(x, y, cha[6] if x < 39 else (cha[5] if x < 42 else wood[3]))
    # Arched iron wire bail handle resting at right side
    c.put(45, 24, steel[4])
    c.put(46, 25, steel[3])

    return c


# =============================================================================
# 5. fm-f18-in-copper-alembic-still (32x48, tall_furniture)
#    구리 증류기 알렘빅 — gleaming copper onion-dome pot still with swan-neck
#    lyne arm, condenser worm tub & glowing brick heater base.
# =============================================================================


def build_copper_alembic_still(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 48)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cha = pal["cha"]
    brick = pal["brick"]
    stone = pal["stone"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    ora = pal["orange"]
    aka = pal["aka"]
    maple = pal["maple"]
    yel = pal["yellow"]
    red = pal["red"]
    glass = pal["glass"]
    white = pal["white"]

    # 1) Ground Contact Shadow
    draw_ground_shadow(c, 1, 30, 44, 47, pal)

    # 2) Brick Heater Furnace Base on Left-Center (x=2..19, y=29..45)
    # Cast-iron furnace top plate (3/4 top rim y=29..31)
    c.hline(3, 18, 29, kuro[0])
    c.hline(2, 19, 30, steel[4])
    c.hline(2, 19, 31, kuro[1])
    c.put(2, 30, kuro[0])
    c.put(19, 30, kuro[0])

    # Staggered red-brick furnace body (x=2..19, y=32..45)
    c.stroke_rect(2, 32, 19, 45, brick[0])
    for y in range(32, 45):
        course = (y - 32) // 3
        is_mortar_h = (y - 32) % 3 == 2
        offset = 3 if (course % 2 == 1) else 0
        for x in range(3, 19):
            gn = hnoise(x, y, 505)
            is_mortar_v = ((x + offset) % 5 == 0)
            if is_mortar_h or is_mortar_v:
                col = stone[3] if x < 14 else stone[2]
            elif x < 8:
                col = brick[5] if gn < 110 else brick[4]
            elif x < 15:
                col = brick[4] if gn < 140 else aka[4]
            else:
                col = brick[2] if gn < 160 else brick[3]
            c.put(x, y, col)

    # Stepped stone ash-hearth lip at bottom (y=44..45)
    c.hline(2, 19, 44, stone[4])
    c.hline(1, 20, 45, stone[1])

    # Glowing Arched Cast-Iron Firebox Door (x=6..14, y=36..43)
    for y in range(36, 44):
        for x in range(6, 15):
            if y == 36 and x in (6, 14):
                continue
            if y == 36 or x in (6, 14) or y == 43:
                c.put(x, y, kuro[0] if y == 43 else steel[2])
            else:
                # Crackling orange-gold coals & vertical grate bars!
                if x in (8, 10, 12) and y >= 39:
                    c.put(x, y, kuro[1])
                elif y >= 41:
                    c.put(x, y, yel[5] if x in (9, 11) else ora[5])
                elif y >= 39:
                    c.put(x, y, white[6] if x == 10 and y == 40 else (yel[5] if (x + y) % 2 == 0 else red[3]))
                else:
                    c.put(x, y, red[2] if y == 38 else brick[0])

    # 3) Gleaming Hammered Copper Boiler Belly & Onion-Dome Helmet (x=3..18, y=9..29)
    # Broad copper pot belly sitting into the iron collar (y=19..29, cx=10.5)
    for y in range(19, 30):
        dy = (y - 24.0) / 5.8
        half_w = int(round(7.6 * math.sqrt(max(0.15, 1.0 - 0.45 * dy * dy))))
        x_lo = int(round(10.5 - half_w))
        x_hi = int(round(10.5 + half_w))
        for x in range(x_lo, x_hi + 1):
            if x in (x_lo, x_hi) or y == 19:
                c.put(x, y, maple[0])
                continue
            nx = (x - 10.5) / max(1.0, half_w)
            # Riveted horizontal copper flange seam at y=23
            if y == 23:
                col = yel[5] if (x % 2 == 0 and nx < 0.4) else aka[3]
            elif nx < -0.45:
                col = ora[5]
            elif nx < -0.1:
                col = white[6] if y in (20, 21) and nx < -0.2 else aka[6]
            elif nx < 0.35:
                col = aka[5] if (x + y) % 3 != 0 else ora[4]
            elif nx < 0.7:
                col = aka[3]
            else:
                col = maple[2]
            c.put(x, y, col)

    # Brass Pressure Gauge Mounted on Boiler Belly (x=9..13, y=24..28)
    c.stroke_rect(9, 24, 13, 28, maple[0])
    c.stroke_rect(9, 24, 13, 28, yel[4])
    c.put(9, 24, maple[0])
    c.put(13, 24, maple[0])
    c.put(9, 28, maple[0])
    c.put(13, 28, maple[0])
    c.fill_rect(10, 25, 12, 27, white[6])
    c.put(11, 26, red[3])  # red pressure indicator needle
    c.put(12, 25, red[4])

    # Brass collar neck ring joining pot & onion helmet (x=6..15, y=17..19)
    c.stroke_rect(6, 17, 15, 19, maple[0])
    c.hline(7, 14, 18, yel[5])
    c.put(8, 18, white[6])
    c.put(13, 18, ora[4])

    # Sculpted Copper Onion-Dome (Moor's Head) Cap (y=9..17, cx=10.5)
    onion_widths = {
        9: 2.5,
        10: 4.2,
        11: 5.6,
        12: 6.5,
        13: 6.8,
        14: 6.5,
        15: 5.6,
        16: 4.5,
        17: 3.8,
    }
    for y, hw in onion_widths.items():
        x_lo = int(round(10.5 - hw))
        x_hi = int(round(10.5 + hw))
        for x in range(x_lo, x_hi + 1):
            if x in (x_lo, x_hi) or y == 9:
                c.put(x, y, maple[0])
                continue
            nx = (x - 10.5) / max(1.0, hw)
            if nx < -0.35 and y in (11, 12, 13):
                col = white[6]  # brilliant burnished copper specular!
            elif nx < 0.0:
                col = aka[7] if y <= 13 else aka[6]
            elif nx < 0.4:
                col = aka[5]
            else:
                col = aka[3] if nx < 0.7 else maple[2]
            c.put(x, y, col)

    # 4) Graceful Arched Copper Swan-Neck Pipe (Lyne Arm) (x=9..25, y=2..15)
    swan_pts = [
        (10, 8), (10, 7), (11, 6), (11, 5), (12, 4), (13, 3), (14, 3),
        (15, 3), (16, 3), (17, 3), (18, 4), (19, 4), (20, 5), (21, 6),
        (22, 7), (23, 8), (24, 9), (24, 10), (24, 11), (25, 12), (25, 13), (25, 14),
    ]
    # Outline pass first
    for sx, sy in swan_pts:
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                c.put_if_empty(sx + ox, sy + oy, maple[0])
    # Bright copper tube core pass
    for idx, (sx, sy) in enumerate(swan_pts):
        c.put(sx, sy, white[6] if 4 <= idx <= 10 else aka[6])
        if sy >= 5:
            c.put(sx + 1 if sx < 16 else sx - 1, sy, aka[4])

    # 5) Condenser Worm Cooling Tub, Visible Copper Coil & Glass Spirit Receiver (x=20..30, y=14..45)
    # Sturdy oak stand supporting condenser tub (x=20..29, y=31..45)
    c.vline(20, 31, 45, dwood[0])
    c.vline(21, 31, 45, cha[6])
    c.vline(28, 31, 45, wood[3])
    c.vline(29, 31, 45, dwood[0])
    c.hline(20, 29, 32, dwood[0])
    c.hline(20, 29, 43, cha[5])
    c.hline(20, 29, 44, dwood[0])

    # Cylindrical Coopered/Copper Condenser Tub (x=20..29, y=14..31)
    c.stroke_rect(20, 14, 29, 31, dwood[0])
    # Cool blue-teal water surface at top of worm tub (y=15..16) with submerged copper coil glint!
    c.hline(21, 28, 15, glass[5])
    c.hline(21, 28, 16, glass[4])
    c.put(24, 15, aka[6])  # copper coil entering cooling water
    c.put(22, 15, white[6])
    # Tub body with brass hoops & cutaway copper coil indicator
    for y in range(17, 31):
        for x in range(21, 29):
            if y in (19, 27):
                col = yel[5] if x < 25 else ora[4]  # gleaming brass bands
            else:
                col = cha[6] if x < 24 else (cha[5] if x < 27 else wood[3])
            c.put(x, y, col)
    # Small copper distillate outlet spout poking through right/bottom of tub (x=24..25, y=32..35)
    c.put(24, 32, yel[5])
    c.put(24, 33, aka[5])
    c.put(24, 34, white[6])  # crystal brandy droplet!

    # Glass Spirit Receiver Carboy / Flask sitting on lower stand shelf (x=22..27, y=35..43)
    c.hline(24, 25, 35, glass[6])  # narrow carboy neck
    c.hline(24, 25, 36, glass[5])
    c.stroke_rect(22, 37, 27, 42, glass[1])
    c.fill_rect(23, 38, 26, 41, glass[5])
    c.hline(23, 26, 40, yel[5])    # golden aged apple-brandy / eau-de-vie spirit level!
    c.hline(23, 26, 41, ora[4])
    c.put(23, 38, white[6])        # crisp glass flask glint

    return c


# =============================================================================
# 6. fm-f18-in-tavern-tap-bar (64x32, low_furniture)
#    사과주 주점 생맥주 탭 카운터 — 3/4 tavern counter with 4 brass cider/ale
#    pull taps, foaming tankard mugs & striped bar towel.
# =============================================================================


def build_tavern_tap_bar(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 32)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    yel = pal["yellow"]
    ora = pal["orange"]
    aka = pal["aka"]
    red = pal["red"]
    pink = pal["pink"]
    green = pal["green"]
    fol = pal["foliage"]
    glass = pal["glass"]
    white = pal["white"]
    cream = pal["cream"]

    # 1) Ground Contact Shadow
    draw_ground_shadow(c, 2, 61, 28, 31, pal)

    # 2) Stout Tavern Dark-Oak Bar Top & Perforated Drip Tray (x=2..61, y=11..18)
    c.hline(3, 60, 11, dwood[0])
    for y in range(12, 17):
        c.put(2, y, dwood[0])
        c.put(61, y, dwood[0])
        for x in range(3, 61):
            gn = hnoise(x, y, 608)
            if y == 16:
                col = cha[6]
            elif gn < 140:
                col = cha[5]
            elif gn < 210:
                col = wood[4]
            else:
                col = cha[6]
            c.put(x, y, col)

    # Heavy tavern bullnose & iron-studded edge (y=17..18)
    c.put(2, 17, dwood[0])
    c.put(61, 17, dwood[0])
    c.hline(3, 60, 17, wood[3])
    c.hline(2, 61, 18, dwood[0])

    # Inset Stainless/Brass Perforated Drip Tray under the 4 taps (x=15..39, y=13..15)
    c.stroke_rect(15, 13, 39, 15, kuro[1])
    for x in range(16, 39):
        c.put(x, 14, steel[5] if x % 2 == 0 else steel[2])

    # 3) Tavern Front Wainscoting (Forest-Green Beadboard + Heavy Oak Timber Framing, y=19..29)
    c.fill_rect(3, 19, 60, 29, dwood[0])
    for y in range(19, 28):
        c.put(4, y, cha[5])
        c.put(5, y, wood[4])
        c.put(58, y, wood[3])
        c.put(59, y, dwood[2])
        for x in range(6, 58):
            if y == 19:
                c.put(x, y, dwood[1])
            elif y == 26:
                c.put(x, y, wood[3])
            else:
                c.put(x, y, wood[4])

    # Three tavern beadboard bays (x=8..21, 24..39, 42..55, y=20..25)
    for bx0, bx1 in ((8, 21), (24, 39), (42, 55)):
        if bx0 > 8:
            c.vline(bx0 - 2, 19, 26, cha[5])
            c.vline(bx0 - 1, 19, 26, dwood[2])
        c.stroke_rect(bx0, 20, bx1, 25, dwood[0])
        for py in range(21, 25):
            for px in range(bx0 + 1, bx1):
                if px % 2 == 0:
                    c.put(px, py, fol[3] if py < 24 else fol[2])
                else:
                    c.put(px, py, fol[1])
        # Forged iron corner L-straps
        c.put(bx0 + 1, 21, steel[4])
        c.put(bx1 - 1, 21, steel[4])

    # Wrought-iron & brass tavern foot-rail (y=27..28)
    c.hline(5, 58, 27, steel[4])
    c.hline(5, 58, 28, dwood[1])
    for rx in (10, 23, 40, 53):
        c.put(rx, 27, yel[5])
        c.put(rx, 28, steel[2])

    # 4) Four Gleaming Brass Cider/Ale Pull Taps on Raised Brass Bridge Font (x=16..38, y=1..13)
    # Left & Right brass bridge columns rising from counter (x=17..19 and x=35..37, y=8..13)
    for cx0 in (17, 35):
        c.stroke_rect(cx0, 8, cx0 + 2, 13, dwood[0])
        c.vline(cx0 + 1, 8, 12, yel[5])
    # Horizontal polished brass tap manifold bar (x=16..38, y=7..9)
    c.stroke_rect(16, 7, 38, 9, dwood[0])
    c.hline(17, 37, 8, yel[5])
    for x in (19, 24, 30, 35):
        c.put(x, 8, white[6])  # bright brass highlights

    # 4 Distinct Country Tavern Pull Handles + Curved Brass Spouts!
    #   Tap 1 (x=20): Crisp Red Apple Cider
    #   Tap 2 (x=25): Golden Honey Mead/Cider
    #   Tap 3 (x=30): Orchard Pear Perry (Emerald)
    #   Tap 4 (x=34): Dark Roasted Malt Stout
    tap_specs = [
        (20, red[3], pink[4]),
        (25, yel[5], white[6]),
        (30, green[4], green[5]),
        (34, cha[4], cha[6]),
    ]
    for tx, h_main, h_hi in tap_specs:
        # Tall turned pull handle leaning slightly forward (y=1..7)
        c.stroke_rect(tx - 1, 1, tx + 1, 5, dwood[0])
        c.vline(tx, 2, 4, h_main)
        c.put(tx, 2, h_hi)      # glossy ceramic/wood handle top glint
        c.put(tx, 5, yel[5])    # brass ferrule ring
        c.put(tx, 6, ora[4])    # pivot joint
        # Downward curved brass spout nozzle below manifold (y=9..12)
        c.put(tx, 9, ora[4])
        c.put(tx, 10, yel[5])
        c.put(tx, 11, dwood[0])

    # 5) Overflowing Foaming Cider & Ale Mugs on Countertop!
    # Mug 1 on Left (x=6..12, y=6..15): Dimpled glass pint tankard of golden cider
    # Mug 2 on Right-Center (x=42..48, y=6..15): Amber ale mug
    # Mug 3 partially filled under right tap or beside Mug 2 (x=49..53, y=9..15): Small cider tumbler
    for mx, liquid_hi, liquid_lo in ((6, yel[5], ora[4]), (42, ora[4], aka[4])):
        c.hline(mx + 1, mx + 5, 15, dwood[1])  # mug shadow
        # Glass mug body (x=mx..mx+5, y=8..14) + side handle at mx+6 (or mx-1)
        c.stroke_rect(mx, 8, mx + 5, 14, dwood[0])
        # Billowing snowy foam head overflowing rim (y=6..9)!
        c.hline(mx + 1, mx + 4, 6, white[6])
        c.hline(mx, mx + 5, 7, white[6])
        c.put(mx + 4, 7, cream[5])
        c.hline(mx + 1, mx + 4, 8, cream[6])
        c.put(mx + 1, 9, white[6])  # foam drip down front left!
        # Glowing golden/amber cider inside mug (y=9..13)
        for my in range(9, 14):
            for gx in range(mx + 1, mx + 5):
                if gx == mx + 1 and my <= 11:
                    c.put(gx, my, white[6] if my == 9 else liquid_hi)
                elif gx < mx + 3:
                    c.put(gx, my, liquid_hi)
                else:
                    c.put(gx, my, liquid_lo)
        c.hline(mx + 1, mx + 4, 13, glass[5])  # thick glass mug bottom
        # Sturdy glass D-handle on right side (mx+5..mx+6, y=9..13)
        c.vline(mx + 6, 9, 13, glass[5])
        c.put(mx + 6, 9, white[6])
        c.put(mx + 5, 10, glass[4])
        c.put(mx + 5, 12, glass[4])

    # Small bowl of bar pretzels / roasted nuts at x=49..53, y=11..15
    c.stroke_rect(49, 12, 53, 14, dwood[0])
    c.hline(50, 52, 11, cha[6])
    c.put(51, 11, yel[5])
    c.hline(50, 52, 13, aka[5])

    # 6) Crisp Red-Striped Cotton Bar Towel Draped Over Right Bullnose Edge (x=52..58, y=13..24)
    c.stroke_rect(52, 13, 58, 17, cream[2])
    c.fill_rect(53, 14, 57, 16, white[6])
    c.hline(53, 57, 15, red[3])  # woven red stripe on counter top fold
    # Hanging vertical fold down the front apron (x=52..58, y=17..23)
    c.stroke_rect(52, 17, 58, 23, dwood[0])
    for ty in range(17, 23):
        for tx in range(53, 58):
            if ty in (19, 21):
                col = red[3] if tx < 56 else red[2]
            else:
                col = white[6] if tx < 56 else cream[4]
            c.put(tx, ty, col)
    # Fringed hem at y=23
    for tx in range(53, 58, 2):
        c.put(tx, 23, cream[5])

    return c


# =============================================================================
# 7. fm-f18-in-bakery-glass-case (48x32, low_furniture)
#    시골 빵집 유리 진열장 — slanted glass pastry showcase displaying golden
#    croissants, berry tarts & braided loaves.
# =============================================================================


def build_bakery_glass_case(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    yel = pal["yellow"]
    ora = pal["orange"]
    aka = pal["aka"]
    red = pal["red"]
    pink = pal["pink"]
    blue = pal["blue"]
    green = pal["green"]
    glass = pal["glass"]
    white = pal["white"]
    cream = pal["cream"]

    # 1) Ground Contact Shadow
    draw_ground_shadow(c, 2, 45, 28, 31, pal)

    # 2) Top Narrow Honey-Oak & Marble Service Ledge (x=4..43, y=5..8)
    c.stroke_rect(4, 5, 43, 8, dwood[0])
    for x in range(5, 43):
        c.put(x, 6, white[6] if (x % 6 != 0) else cream[5])  # clean white marble top slab
        c.put(x, 7, cha[7] if x < 30 else cha[6])            # honey-oak molding edge

    # Cute Pink-Tied Bakery Box & Brass Service Bell on Top Service Ledge (y=1..6)
    # Bakery pastry box on left-center (x=8..16, y=1..6)
    c.stroke_rect(8, 2, 16, 6, cream[1])
    c.fill_rect(9, 3, 15, 5, white[6])
    c.hline(9, 15, 4, pink[4])  # pink baker's ribbon
    c.vline(12, 2, 5, red[3])
    c.put(11, 1, pink[4])       # dainty bow loops
    c.put(13, 1, pink[4])
    # Brass service tap-bell & tongs on right (x=34..40, y=2..6)
    c.put(37, 2, white[6])
    c.hline(36, 38, 3, yel[5])
    c.hline(35, 39, 4, yel[5])
    c.put(39, 4, ora[4])
    c.hline(35, 39, 5, dwood[1])
    # Silver pastry tongs lying at x=23..29, y=4..5
    c.hline(23, 29, 5, glass[6])
    c.put(23, 4, white[6])

    # 3) Slanted 3/4 Glass Pastry Showcase Window (stepping forward from x=4..43 at y=8 to x=2..45 at y=21!)
    for y in range(8, 22):
        step = 0 if y < 12 else (1 if y < 17 else 2)
        xl = 4 - step
        xr = 43 + step
        c.put(xl, y, dwood[0])
        c.put(xr, y, dwood[0])
        # Brass-trimmed honey-oak side mullions
        c.put(xl + 1, y, yel[5] if y in (9, 20) else cha[7])
        c.put(xr - 1, y, yel[4] if y in (9, 20) else cha[5])
        # Cool dark-blue glass showcase interior backdrop
        for x in range(xl + 2, xr - 1):
            c.put(x, y, glass[1] if y < 15 else glass[0])

    # Center vertical brass showcase mullion (x=23..24, y=9..21)
    c.vline(23, 9, 21, yel[5])
    c.vline(24, 9, 21, ora[3])

    # --- UPPER PASTRY SHELF (y=14, pastries y=9..13) ---
    c.hline(5, 22, 14, cream[5])
    c.hline(25, 42, 14, cream[5])

    # Upper-Left (x=6..21, y=10..13): 3 Flaky Golden Crescent Croissants!
    for cx in (6, 11, 16):
        c.hline(cx + 1, cx + 3, 10, yel[5])
        c.hline(cx, cx + 4, 11, cha[7])
        c.put(cx + 2, 11, white[6])       # flaky butter glaze glint
        c.hline(cx, cx + 4, 12, aka[5])
        c.put(cx, 13, cha[6])             # curved crescent horns!
        c.put(cx + 4, 13, cha[5])
        c.hline(cx + 1, cx + 3, 13, white[6])  # white paper tray liner peeking

    # Upper-Right (x=26..41, y=9..13): 3 Jewel-Topped Strawberry & Blueberry Fruit Tarts!
    tart_specs = [
        (26, red[3], pink[4]),    # strawberry tart
        (31, blue[3], blue[5]),   # blueberry tart
        (36, red[3], pink[5]),    # raspberry/strawberry tart
    ]
    for tx, berry_main, berry_hi in tart_specs:
        # Scalloped golden pastry crust shell (y=12..13)
        c.hline(tx, tx + 4, 12, cha[7])
        c.hline(tx + 1, tx + 3, 13, cha[5])
        # Vanilla pastry cream & glossy fruit mound (y=9..11)
        c.hline(tx + 1, tx + 3, 11, cream[6])
        c.hline(tx + 1, tx + 3, 10, berry_main)
        c.put(tx + 2, 9, berry_hi)
        c.put(tx + 1, 10, white[6])  # fruit glaze shine
        c.put(tx + 3, 9, green[4])   # tiny fresh mint leaf!

    # --- LOWER PASTRY SHELF (y=21, loaves y=16..20) ---
    c.hline(4, 22, 21, cream[4])
    c.hline(25, 43, 21, cream[4])

    # Lower-Left (x=5..22, y=16..20): 2 Plump Braided Golden Challah / Brioche Loaves!
    for lx in (5, 14):
        c.hline(lx + 1, lx + 6, 16, cha[7])
        for bx in range(lx, lx + 8):
            # Interlocking diagonal braided crust ridges!
            is_ridge = (bx - lx) % 2 == 0
            c.put(bx, 17, yel[5] if is_ridge else aka[5])
            c.put(bx, 18, cha[7] if not is_ridge else cha[5])
            c.put(bx, 19, aka[5] if is_ridge else wood[4])
        c.hline(lx + 1, lx + 6, 20, wood[3])
        c.put(lx + 3, 17, white[6])  # egg-wash shine

    # Lower-Right (x=26..42, y=16..20): Scored Sourdough Boule & Iced Cinnamon Swirl Rolls!
    # Round flour-dusted sourdough boule at x=26..33, y=16..20
    c.hline(28, 31, 16, cream[6])  # white flour dusting & score slash
    c.hline(27, 32, 17, cha[7])
    c.put(29, 17, aka[4])          # golden ear score
    c.put(30, 17, yel[5])
    c.fill_rect(26, 18, 33, 19, cha[6])
    c.hline(27, 32, 20, wood[4])
    # 2 Iced Cinnamon Swirl Rolls at x=35..42, y=17..20
    for rx in (35, 39):
        c.hline(rx, rx + 2, 17, white[6])  # vanilla glaze icing drizzle!
        c.hline(rx, rx + 2, 18, cha[6])
        c.put(rx + 1, 18, aka[3])          # cinnamon spiral center
        c.hline(rx, rx + 2, 19, cha[5])
        c.hline(rx, rx + 2, 20, wood[3])

    # Crisp Diagonal Showcase Glass Reflections (drawn lightly over empty/corner pixels so food stays clear!)
    for d in range(6):
        c.put(6 + d, 9 + d, white[6] if d < 4 else glass[6])
        c.put(27 + d, 9 + d, white[6] if d < 3 else glass[6])
        if d < 4:
            c.put(5 + d, 16 + d, glass[6])

    # Horizontal brass showcase frame bar at y=22
    c.stroke_rect(2, 22, 45, 23, dwood[0])
    c.hline(3, 44, 22, yel[5])

    # 4) Warm Cream & Honey-Oak Bakery Wainscot Cabinet Base (x=2..45, y=23..29)
    c.fill_rect(3, 23, 44, 28, cha[6])
    c.vline(2, 23, 29, dwood[0])
    c.vline(45, 23, 29, dwood[0])
    # Two cream-painted recessed panels with brass knobs (x=5..22 and x=25..42)
    for px0, px1 in ((5, 22), (25, 42)):
        c.stroke_rect(px0, 24, px1, 27, wood[3])
        c.fill_rect(px0 + 1, 25, px1 - 1, 26, cream[6])
        c.put((px0 + px1) // 2, 25, yel[5])

    c.hline(2, 45, 28, dwood[0])
    c.hline(3, 8, 29, dwood[0])
    c.hline(39, 44, 29, dwood[0])

    return c


# =============================================================================
# 8. fm-f18-in-country-booth-table (48x32, low_furniture)
#    주점 체크무늬 부스 식탁 — cozy facing oak booth benches & red-white gingham
#    table set with cider pitcher, mugs & lattice pie.
# =============================================================================


def build_country_booth_table(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    yel = pal["yellow"]
    ora = pal["orange"]
    aka = pal["aka"]
    red = pal["red"]
    pink = pal["pink"]
    glass = pal["glass"]
    white = pal["white"]
    cream = pal["cream"]

    # 1) Ground Contact Shadow spanning both booth settles & table
    draw_ground_shadow(c, 1, 46, 28, 31, pal)

    # 2) Left High-Back Oak Booth Settle Bench (facing right, x=1..13, y=3..29)
    # High paneled oak backrest (x=1..5, y=3..28)
    c.stroke_rect(1, 3, 5, 29, dwood[0])
    c.hline(2, 4, 4, cha[7])  # sunlit top crest of left booth back
    for y in range(5, 28):
        c.put(2, y, cha[7])
        c.put(3, y, cha[6] if y < 18 else cha[5])
        c.put(4, y, wood[4])
    # Padded crimson-tufted backrest cushion on inner side of left bench (x=5..7, y=6..16)
    c.stroke_rect(5, 6, 7, 16, dwood[0])
    for y in range(7, 16):
        c.put(6, y, pink[4] if y in (7, 11) else red[3])
    # Padded crimson seat cushion projecting right (x=5..13, y=16..19)
    c.stroke_rect(5, 16, 13, 19, dwood[0])
    c.hline(6, 12, 17, pink[4])
    c.hline(6, 12, 18, red[3])
    # Enclosed oak booth base & sculpted front armrest post (x=4..12, y=13..29)
    c.stroke_rect(4, 19, 12, 29, dwood[0])
    for y in range(20, 28):
        for x in range(5, 12):
            c.put(x, y, cha[6] if x < 8 else (cha[5] if x < 10 else wood[3]))
    c.stroke_rect(6, 21, 10, 26, wood[2])  # recessed oak side panel
    # Curved oak armrest at y=13..15
    c.hline(4, 11, 13, dwood[0])
    c.hline(5, 11, 14, cha[7])
    c.hline(5, 11, 15, dwood[1])

    # 3) Right High-Back Oak Booth Settle Bench (facing left, x=34..46, y=3..29)
    c.stroke_rect(42, 3, 46, 29, dwood[0])
    c.hline(43, 45, 4, cha[7])
    for y in range(5, 28):
        c.put(43, y, cha[6])
        c.put(44, y, cha[5])
        c.put(45, y, wood[3])
    # Padded crimson backrest cushion facing left (x=40..42, y=6..16)
    c.stroke_rect(40, 6, 42, 16, dwood[0])
    for y in range(7, 16):
        c.put(41, y, red[3] if y != 8 else pink[4])
    # Padded crimson seat cushion projecting left (x=34..42, y=16..19)
    c.stroke_rect(34, 16, 42, 19, dwood[0])
    c.hline(35, 41, 17, pink[4])
    c.hline(35, 41, 18, red[2])
    # Enclosed oak booth base & armrest (x=35..43, y=13..29)
    c.stroke_rect(35, 19, 43, 29, dwood[0])
    for y in range(20, 28):
        for x in range(36, 43):
            c.put(x, y, cha[6] if x < 39 else (cha[4] if x < 41 else wood[2]))
    c.stroke_rect(37, 21, 41, 26, wood[2])
    c.hline(36, 43, 13, dwood[0])
    c.hline(36, 42, 14, cha[6])
    c.hline(36, 42, 15, dwood[1])

    # 4) Center Oak Trestle Legs & Stretcher Under Table (x=13..34, y=21..29)
    c.fill_rect(15, 21, 17, 29, dwood[0])
    c.vline(16, 22, 28, cha[5])
    c.fill_rect(30, 21, 32, 29, dwood[0])
    c.vline(31, 22, 28, wood[3])
    c.hline(17, 30, 26, wood[3])
    c.hline(17, 30, 27, dwood[0])

    # 5) Center 3/4 Table Draped in Crisp Red-and-White Gingham Tablecloth (x=11..36, y=8..22)
    # Matches fm-in-harvest-dining-table.png: exposed honey-oak strips on outer left/right or full gingham runner!
    # Let's make a full cozy red-white gingham cloth with exposed honey-oak corner trim & scalloped front skirt!
    c.stroke_rect(11, 8, 36, 18, dwood[0])
    for y in range(9, 18):
        for x in range(12, 36):
            # 2x2 gingham check cells!
            gx = ((x - 12) // 2) % 2
            gy = ((y - 9) // 2) % 2
            if gx == 0 and gy == 0:
                col = white[6]
            elif gx == 1 and gy == 1:
                col = red[3]
            else:
                col = pink[4]
            c.put(x, y, col)

    # Hanging front scalloped gingham skirt (x=12..35, y=18..22, shaded one step darker for 3/4 turn!)
    c.vline(11, 18, 21, dwood[0])
    c.vline(36, 18, 21, dwood[0])
    for y in range(18, 22):
        for x in range(12, 36):
            gx = ((x - 12) // 2) % 2
            gy = ((y - 18) // 2) % 2
            if gx == 0 and gy == 0:
                col = cream[5]
            elif gx == 1 and gy == 1:
                col = red[1]
            else:
                col = red[2]
            c.put(x, y, col)
    # Scalloped bottom hem at y=22
    for x in range(12, 36):
        if (x // 2) % 2 == 0:
            c.put(x, 22, dwood[0])
        else:
            c.put(x, 21, dwood[0])

    # 6) Tabletop Feast: Golden Cider Pitcher, Two Cider Mugs & Lattice Berry/Apple Pie!
    # (A) Glazed Glass/Ceramic Cider Pitcher on Left-Back (x=14..20, y=4..13)
    c.hline(15, 18, 4, white[6])  # pitcher pouring lip & spout
    c.put(14, 4, glass[6])        # left pouring spout lip
    c.stroke_rect(15, 5, 19, 12, dwood[0])
    for py in range(6, 12):
        for px in range(16, 19):
            if py == 6:
                c.put(px, py, white[6])  # frothy cider collar
            else:
                c.put(px, py, yel[5] if px == 16 else ora[4])
    # Pitcher handle on right (x=20, y=6..10)
    c.vline(20, 6, 10, glass[5])
    c.put(19, 7, glass[6])
    c.put(19, 9, glass[4])

    # Two Small Tavern Cider Mugs (x=14..16, y=13..16 and x=21..23, y=6..10)
    for mx, my in ((14, 13), (21, 7)):
        c.stroke_rect(mx, my, mx + 2, my + 3, dwood[0])
        c.put(mx + 1, my, white[6])
        c.put(mx + 1, my + 1, yel[5])
        c.put(mx + 1, my + 2, ora[4])

    # (B) Warm Lattice-Crust Apple/Berry Pie in White Ceramic Dish on Right (x=25..34, y=9..16)
    c.stroke_rect(25, 10, 34, 15, dwood[1])
    # Fluted white ceramic pie dish rim
    c.hline(26, 33, 15, white[6])
    c.put(25, 13, white[6])
    c.put(34, 13, cream[4])
    # Golden lattice pastry crust with ruby filling peeking through diamond windows (y=9..14)
    c.hline(27, 32, 9, cha[7])
    for py in range(10, 15):
        for px in range(26, 34):
            if px in (26, 33) or py == 14:
                c.put(px, py, cha[6])  # crimped golden pie crust rim
            else:
                # Criss-cross golden pastry lattice vs ruby berry filling!
                c.put(px, py, yel[5] if (px + py) % 2 == 0 else red[3])

    return c


# =============================================================================
# 9. fm-f18-in-hearth-stew-cauldron (48x48, tall_furniture)
#    주점 무쇠 솥 벽난로 화덕 — wide stone hearth arch with oak mantel, swinging
#    iron crane, bubbling stew cauldron & hanging copper ladles.
# =============================================================================


def build_hearth_stew_cauldron(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 48)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    stone = pal["stone"]
    flag = pal["flagstone"]
    brick = pal["brick"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    ink = pal["ink"]
    yel = pal["yellow"]
    ora = pal["orange"]
    aka = pal["aka"]
    maple = pal["maple"]
    red = pal["red"]
    green = pal["green"]
    fol = pal["foliage"]
    white = pal["white"]
    cream = pal["cream"]

    # 1) Ground Contact Shadow
    draw_ground_shadow(c, 1, 46, 44, 47, pal)

    # 2) Stepped Riverstone Chimney Hood Breast above Mantel (x=6..41, y=2..10)
    c.hline(8, 39, 2, stone[0])
    c.hline(7, 40, 3, stone[5])  # sunlit 3/4 top stone cap
    for y in range(4, 10):
        x0 = 7 if y < 6 else 6
        x1 = 40 if y < 6 else 41
        c.put(x0, y, stone[0])
        c.put(x1, y, stone[0])
        row_idx = (y - 4) // 3
        is_joint_h = (y - 4) % 3 == 2
        off = 4 if row_idx % 2 == 1 else 0
        for x in range(x0 + 1, x1):
            gn = hnoise(x, y, 901)
            if is_joint_h or (x + off) % 7 == 0:
                c.put(x, y, stone[1])
            else:
                c.put(x, y, stone[4] if (x < 24 and gn < 160) else flag[3])

    # Props on Oak Mantel Shelf (y=3..9):
    # Left (x=9..15): Green herb crock & trailing ivy
    c.stroke_rect(10, 5, 14, 9, dwood[0])
    c.fill_rect(11, 6, 13, 8, aka[4])
    c.hline(9, 15, 4, fol[4])
    c.hline(10, 14, 3, green[4])
    c.put(9, 6, fol[5])
    # Center (x=21..26): Stoneware tavern spice/salt jar
    c.stroke_rect(21, 5, 26, 9, dwood[0])
    c.fill_rect(22, 6, 25, 8, cream[5])
    c.hline(22, 25, 5, cha[6])  # cork lid
    # Right (x=33..38): Gleaming Brass Candlestick & Lit Taper
    c.hline(34, 37, 9, yel[5])
    c.put(35, 8, ora[4])
    c.vline(35, 5, 7, white[6])
    c.put(35, 3, white[6])
    c.put(35, 4, yel[5])
    c.put(36, 4, ora[5])

    # 3) Heavy Hewn Dark-Oak Mantel Beam & Corbels (x=1..46, y=10..14)
    c.stroke_rect(1, 10, 46, 14, dwood[0])
    c.hline(2, 45, 11, cha[7])   # sunlit top plane of oak mantel
    for x in range(2, 46):
        gn = hnoise(x, 12, 908)
        c.put(x, 12, cha[6] if gn < 160 else cedar[4])
        c.put(x, 13, wood[3])
    # Carved oak corbel brackets under mantel ends (x=4..7 and x=40..43, y=15..16)
    c.fill_rect(4, 15, 7, 16, wood[2])
    c.fill_rect(40, 15, 43, 16, wood[2])

    # 4) Wide Fitted Riverstone Hearth Masonry & Radial Voussoir Arch (x=3..44, y=15..41)
    c.stroke_rect(3, 15, 44, 41, stone[0])
    for y in range(15, 41):
        course = (y - 15) // 4
        is_mortar_h = (y - 15) % 4 == 3
        off = 4 if course % 2 == 1 else 0
        for x in range(4, 44):
            gn = hnoise(x, y, 915)
            is_mortar_v = ((x + off) % 7 == 0)
            if is_mortar_h or is_mortar_v:
                col = stone[1]
            elif x < 16:
                col = stone[5] if gn < 95 else (stone[4] if gn < 200 else flag[4])
            elif x < 32:
                col = stone[4] if gn < 150 else flag[3]
            else:
                col = flag[3] if gn < 165 else stone[2]
            c.put(x, y, col)

    # Deep Arched Hearth Firebox Opening (cx=23.5, x=11..36, y=18..41)
    acx = 23.5
    for y in range(17, 42):
        for x in range(9, 39):
            dx = x - acx
            if y <= 24:
                # Elliptical stone arch crown
                d_in = (dx / 12.2) ** 2 + ((y - 24.5) / 6.8) ** 2
                d_vo = (dx / 14.5) ** 2 + ((y - 24.5) / 8.8) ** 2
                if d_in <= 1.0:
                    # Sooty dark hearth back wall with warm firebrick glow lower down
                    c.put(x, y, ink[0] if y < 22 else kuro[0])
                elif d_vo <= 1.0:
                    # Radial carved stone voussoir arch blocks!
                    ang = int((math.atan2(24.5 - y, dx) + 3.14159) * 5.0)
                    c.put(x, y, stone[1] if ang % 2 == 0 and d_vo > 0.9 else (stone[5] if dx < 0 else stone[3]))
            else:
                if 12 <= x <= 35:
                    # Firebrick back wall warmed by fire glow near bottom
                    if y < 31:
                        c.put(x, y, ink[0] if (x + y) % 5 != 0 else kuro[0])
                    elif y < 36:
                        c.put(x, y, brick[0] if (x + y) % 4 != 0 else brick[1])
                    else:
                        c.put(x, y, brick[1])
                elif x in (10, 11, 36, 37):
                    # Cut stone jamb blocks framing firebox
                    c.put(x, y, stone[1] if (y % 5 == 0) else (stone[5] if x < 12 else stone[2]))

    # 5) Swinging Wrought-Iron Chimney Crane & Pothook (x=12..26, y=20..26)
    c.vline(12, 20, 29, steel[3])       # vertical iron hinge post mounted in left stone jamb
    c.hline(12, 26, 21, steel[5])       # horizontal swinging crane arm!
    c.hline(12, 26, 22, kuro[1])
    c.line(13, 26, 19, 22, steel[3])    # diagonal wrought-iron brace
    # S-hook & chain at x=23..24 suspending the cauldron bail
    c.put(23, 22, white[5])
    c.put(23, 23, steel[4])

    # 6) Round-Bellied Cast-Iron Stew Cauldron Filled with Bubbling Stew! (x=16..31, y=24..37)
    # Arched iron bail handle rising from cauldron ears (x=17..30, y=23..27)
    c.hline(20, 27, 23, steel[4])
    c.put(18, 24, steel[4])
    c.put(19, 24, steel[5])
    c.put(28, 24, steel[3])
    c.put(29, 24, steel[2])
    c.put(17, 25, steel[4])
    c.put(30, 25, steel[2])

    # Flared cauldron iron lip & wide open mouth showing hearty golden-orange stew! (x=17..30, y=26..29)
    c.hline(17, 30, 26, steel[5])
    c.put(16, 27, steel[4])
    c.put(31, 27, kuro[1])
    for sy in (27, 28):
        for sx in range(18, 30):
            sn = hnoise(sx, sy, 940)
            if sn < 60:
                scol = yel[5]    # bubbling golden broth bubble!
            elif sn < 150:
                scol = ora[5]    # rich creamy stew
            elif sn < 205:
                scol = aka[5]    # braised beef/carrot chunk
            elif sn < 235:
                scol = red[4]    # diced tomato/carrot
            else:
                scol = green[4]  # chopped parsley/herb fleck
            c.put(sx, sy, scol)
    c.hline(17, 30, 29, steel[3])

    # Savory pixel steam wisps rising above cauldron into dark arch (y=19..25)
    for wx, wy in ((20, 22), (20, 20), (25, 21), (26, 19)):
        c.put(wx, wy, stone[5] if wy == 22 else stone[4])

    # Round cast-iron cauldron belly (x=16..31, y=30..36)
    for y in range(30, 37):
        inset = 0 if y <= 33 else (1 if y == 34 else (2 if y == 35 else 4))
        xl, xr = 16 + inset, 31 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 36:
                # Warm firelight under-glow on bottom rim of iron pot!
                c.put(x, y, ora[4] if (y == 36 and 20 <= x <= 27) else kuro[0])
            elif x < 21:
                c.put(x, y, steel[4] if (x == xl + 1 and y <= 33) else kuro[3])
            elif x < 27:
                c.put(x, y, kuro[2])
            else:
                c.put(x, y, kuro[1])

    # 7) Crackling Oak Logs & Bright Hearth Flames Under Cauldron (x=14..33, y=36..41)
    # Charred split logs at y=39..41
    c.fill_rect(15, 39, 32, 41, dwood[0])
    c.hline(16, 22, 40, wood[3])
    c.hline(25, 31, 40, dwood[2])
    # Licking golden-orange flames hugging the bottom of the cauldron (y=35..40)
    flame_pts = [
        (17, 38, red[3]), (18, 37, ora[5]), (18, 39, yel[5]),
        (20, 37, ora[5]), (21, 38, yel[5]), (21, 39, white[6]),
        (23, 37, yel[5]), (24, 38, white[6]), (24, 39, yel[5]),
        (26, 37, ora[5]), (27, 38, yel[5]), (28, 37, red[3]),
        (29, 38, ora[4]), (19, 40, ora[5]), (25, 40, ora[5]),
    ]
    for fx, fy, fcol in flame_pts:
        c.put(fx, fy, fcol)

    # 8) Hanging Burnished Copper Ladle & Skimmer on Right Stone Cheek + Firewood Stack on Left!
    # Iron wall bracket on right stone pier (x=38..43, y=17)
    c.hline(38, 43, 17, kuro[1])
    # Copper Soup Ladle (x=38..40, y=18..28) & Slotted Copper Skimmer (x=41..43, y=18..27)
    c.vline(39, 18, 24, aka[6])
    c.fill_rect(38, 25, 40, 27, ora[5])
    c.put(38, 25, white[6])
    c.put(40, 27, maple[2])

    c.vline(42, 18, 23, aka[5])
    c.fill_rect(41, 24, 43, 26, aka[6])
    c.put(42, 25, maple[1])  # skimmer perforation glint

    # Split firewood logs stacked neatly beside left jamb (x=3..10, y=35..41)
    for lx, ly in ((4, 39), (7, 39), (5, 37)):
        c.stroke_rect(lx, ly, lx + 2, ly + 2, dwood[0])
        c.put(lx + 1, ly + 1, cha[7])  # pale cut log end-grain!

    # 9) Raised 3/4 Flagstone Hearth Apron Slab (x=1..46, y=41..45)
    c.stroke_rect(1, 41, 46, 45, stone[0])
    for x in range(2, 46):
        is_joint = x in (11, 20, 28, 37)
        c.put(x, 42, stone[2] if is_joint else (stone[5] if x < 30 else stone[4]))
        c.put(x, 43, stone[2] if is_joint else stone[4])
        c.put(x, 44, stone[1] if is_joint else flag[2])
    # Warm orange firelight reflection cast onto center flagstones!
    c.hline(20, 27, 42, ora[5])
    c.hline(21, 26, 43, cha[6])

    return c


# =============================================================================
# 10. fm-f18-in-bread-cooling-rack (32x48, tall_furniture)
#     갓 구운 식빵 식힘 선반 — 4-tier wrought-iron & pine baker's rack loaded
#     with warm golden pan loaves, muffins, sourdough boules & baguettes.
# =============================================================================


def build_bread_cooling_rack(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 48)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    straw = pal["straw"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    yel = pal["yellow"]
    ora = pal["orange"]
    aka = pal["aka"]
    red = pal["red"]
    pink = pal["pink"]
    blue = pal["blue"]
    white = pal["white"]
    cream = pal["cream"]

    # 1) Ground Contact Shadow
    draw_ground_shadow(c, 2, 29, 44, 47, pal)

    # 2) Wrought-Iron Baker's Rack Frame: Rear Posts (x=5, 26) & Front Posts (x=3..4, 27..28)
    # Ornate arched iron scrollwork crest at top (x=4..27, y=2..7)
    c.hline(10, 21, 2, kuro[1])
    c.hline(7, 24, 3, steel[3])
    c.put(15, 2, yel[5])         # center brass crest medallion
    c.put(16, 2, yel[5])
    c.put(6, 4, kuro[1])
    c.put(25, 4, kuro[1])
    # Scroll curls inside top arch (y=4..6)
    c.put(9, 4, steel[4])
    c.put(10, 5, steel[2])
    c.put(22, 4, steel[4])
    c.put(21, 5, steel[2])
    # Brass finials crowning left & right front posts!
    c.put(3, 3, yel[5])
    c.put(4, 3, ora[4])
    c.put(27, 3, yel[5])
    c.put(28, 3, ora[4])

    # Rear vertical iron posts & cross-bars (providing unmistakable 3/4 rack depth!)
    c.vline(5, 4, 43, kuro[2])
    c.vline(26, 4, 43, kuro[1])
    # Front wrought-iron uprights (x=3..4 and x=27..28, y=4..45)
    for y in range(4, 46):
        c.put(3, y, steel[4] if y % 4 != 0 else steel[5])
        c.put(4, y, kuro[1])
        c.put(27, y, steel[3])
        c.put(28, y, kuro[0])

    # Helper to draw each 3/4 Slatted Honey-Pine & Iron Cooling Shelf (depth 3px: top y-2..y-1, front rail y)
    shelf_ys = (13, 23, 33, 43)
    for sy in shelf_ys:
        # Slatted honey-pine cooling deck (y=sy-2..sy-1)
        for sx in range(5, 27):
            is_slat = (sx % 2 == 1)
            c.put(sx, sy - 2, cha[7] if is_slat else kuro[2])
            c.put(sx, sy - 1, cedar[5] if is_slat else wood[3])
        # Front pine & iron shelf lip at y=sy
        c.hline(4, 27, sy, cha[6])
        c.hline(3, 28, sy + 1, kuro[0])

    # 3) Tier 1 (Top Shelf y=7..12): 4 Warm Berry & Chocolate-Chip Muffins in White Paper Cups!
    muffin_specs = [
        (6, red[3]),     # cranberry/strawberry muffin
        (11, dwood[1]),  # chocolate-chip muffin
        (16, blue[3]),   # blueberry muffin
        (21, red[4]),    # raspberry muffin
    ]
    for mx, chip_col in muffin_specs:
        # Pleated white paper baking liner (y=10..12)
        c.hline(mx + 1, mx + 3, 12, cream[4])
        c.put(mx + 1, 11, white[6])
        c.put(mx + 2, 11, cream[5])
        c.put(mx + 3, 11, white[6])
        # Plump golden domed muffin crown overhanging liner (x=mx..mx+4, y=8..10)
        c.hline(mx + 1, mx + 3, 8, yel[5])
        c.hline(mx, mx + 4, 9, cha[7])
        c.hline(mx, mx + 4, 10, aka[5])
        c.put(mx + 1, 9, chip_col)
        c.put(mx + 3, 9, chip_col)

    # Subtle rising warmth wisps above fresh top-tier muffins (y=5..6)
    c.put(8, 6, white[5])
    c.put(18, 6, white[5])

    # 4) Tier 2 (Second Shelf y=16..22): 3 Tall-Crowned Golden Country Pan Loaves (식빵)!
    for lx in (6, 13, 20):
        # Rounded dark-golden split top crust (x=lx..lx+5, y=16..18)
        c.hline(lx + 1, lx + 4, 16, aka[5])
        c.hline(lx, lx + 5, 17, cha[7])
        c.put(lx + 2, 17, yel[5])   # buttered split-top highlight!
        c.hline(lx, lx + 5, 18, aka[4])
        # Tender golden-tan pan-loaf sides (x=lx+1..lx+4, y=19..22)
        for ly in range(19, 23):
            c.put(lx, ly, wood[4])
            c.put(lx + 1, ly, cha[7])
            c.put(lx + 2, ly, cha[6])
            c.put(lx + 3, ly, cha[6])
            c.put(lx + 4, ly, cha[5])
            c.put(lx + 5, ly, wood[3])

    # 5) Tier 3 (Third Shelf y=26..32): 2 Flour-Dusted Artisan Sourdough Boules!
    for bx in (6, 16):
        c.hline(bx + 2, bx + 6, 26, cream[6])  # flour-dusted crown
        c.hline(bx + 1, bx + 7, 27, cha[7])
        # Crisp cross-scored baker's slash showing caramelized amber ear
        c.hline(bx + 3, bx + 5, 27, aka[4])
        c.put(bx + 4, 28, yel[5])
        c.fill_rect(bx, 28, bx + 8, 30, cha[6])
        c.put(bx + 1, 28, white[6])            # flour fleck
        c.put(bx + 8, 29, aka[4])
        c.put(bx + 8, 30, wood[4])
        c.hline(bx + 1, bx + 7, 31, aka[4])
        c.hline(bx + 1, bx + 7, 32, wood[3])

    # 6) Tier 4 (Bottom Shelf y=35..42): Wicker Basket of Scored Baguettes & Folded Baker's Linen!
    # Wicker bread basket on left (x=6..16, y=35..42)
    # 3 Diagonal Golden Baguettes poking out of basket (y=35..38)
    for gx in (7, 10, 13):
        c.put(gx + 1, 35, yel[5])
        c.put(gx, 36, cha[7])
        c.put(gx + 1, 36, aka[5])
        c.put(gx, 37, cha[6])
        c.put(gx + 1, 37, cha[5])
    # Woven wicker basket front (x=6..16, y=38..42)
    c.stroke_rect(6, 38, 16, 42, dwood[1])
    for wy in range(39, 42):
        for wx in range(7, 16):
            c.put(wx, wy, straw[5] if (wx + wy) % 2 == 0 else straw[3])

    # Neatly Stacked Cream & Red-Striped Linen Proofing Towels on Right (x=18..25, y=37..42)
    c.stroke_rect(18, 37, 25, 42, wood[3])
    c.hline(19, 24, 38, white[6])
    c.hline(19, 24, 39, red[3])     # red baker's towel stripe
    c.hline(19, 24, 40, cream[5])
    c.hline(19, 24, 41, white[6])

    # Iron caster wheels / scrolled feet at bottom (y=45..46)
    c.fill_rect(3, 45, 5, 46, kuro[0])
    c.put(4, 45, steel[4])
    c.fill_rect(26, 45, 28, 46, kuro[0])
    c.put(27, 45, steel[4])

    return c


# =============================================================================
# 11. fm-f18-in-upright-country-piano (48x32, tall_furniture)
#     시골 주점 업라이트 피아노 — warm walnut upright piano with open ivory/ebony
#     keyboard, brass candlesticks & pictorial sheet music (ZERO text).
# =============================================================================


def build_upright_country_piano(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    kuro = pal["kuro"]
    ink = pal["ink"]
    yel = pal["yellow"]
    ora = pal["orange"]
    aka = pal["aka"]
    red = pal["red"]
    white = pal["white"]
    cream = pal["cream"]

    # 1) Ground Contact Shadow
    draw_ground_shadow(c, 3, 44, 28, 31, pal)

    # 2) Upper 3/4 Hinged Walnut Top Lid (x=5..42, y=3..8)
    c.hline(6, 41, 3, dwood[0])
    for y in range(4, 8):
        c.put(5, y, dwood[0])
        c.put(42, y, dwood[0])
        for x in range(6, 42):
            gn = hnoise(x, y, 1105)
            if y == 7:
                col = cha[6]  # sunlit beveled walnut crown cornice
            elif (x + y * 3) % 13 == 0:
                col = cha[5]  # polished walnut grain highlight
            else:
                col = wood[4] if gn < 165 else cedar[4]
            c.put(x, y, col)
    # Brass continuous hinge line across lid joint at y=5 & cornice shadow at y=8
    for hx in range(9, 39, 5):
        c.put(hx, 5, yel[4])
    c.hline(5, 42, 8, dwood[0])

    # 3) Upper Walnut Soundboard Case, Recessed Burl Panels, Brass Sconces & Sheet Music (y=9..15)
    c.fill_rect(6, 9, 41, 15, dwood[0])
    for y in range(9, 16):
        c.put(6, y, dwood[0])
        c.put(7, y, cha[5])
        c.put(40, y, wood[3])
        c.put(41, y, dwood[0])
        for x in range(8, 40):
            c.put(x, y, wood[3] if y == 9 else wood[4])

    # Left & Right Recessed Burl-Walnut Panels (x=9..16 and x=31..38, y=10..14)
    for px0, px1 in ((9, 16), (31, 38)):
        c.stroke_rect(px0, 10, px1, 14, dwood[1])
        for py in range(11, 14):
            for px in range(px0 + 1, px1):
                gn = hnoise(px, py, 1118)
                c.put(px, py, cha[5] if gn < 95 else (aka[3] if gn < 180 else wood[3]))

    # Pair of Swivel Brass Piano Sconce Candlesticks with Lit Tapers! (x=9..12 and x=35..38, y=4..12)
    for sx in (10, 36):
        # Brass wall plate & curved swivel arm (y=10..12)
        c.put(sx, 12, ora[4])
        c.hline(sx - 1, sx + 1, 11, yel[5])
        c.hline(sx - 1, sx + 1, 9, yel[5])   # drip bobeche saucer
        # White wax candle shaft (y=6..8) & warm golden flame (y=4..5)
        c.vline(sx, 6, 8, white[6])
        c.put(sx, 4, white[6])
        c.put(sx, 5, yel[5])
        c.put(sx + 1, 5, ora[5])

    # Open Two-Page Ivory Sheet Music Resting on Center Music Rack (x=18..29, y=7..15, ZERO text!)
    c.stroke_rect(18, 7, 29, 15, dwood[1])
    # Brass music-ledge clip at bottom y=15
    c.hline(18, 29, 15, cha[6])
    c.put(21, 15, yel[5])
    c.put(26, 15, yel[5])
    # Left page (x=19..23) & Right page (x=24..28) separated by spine shadow at x=23..24
    for py in range(8, 15):
        for px in range(19, 29):
            if px == 23:
                col = cream[4]
            elif px < 23:
                col = white[6]
            else:
                col = cream[6]
            c.put(px, py, col)
    # Purely pictorial horizontal musical staff lines & tiny eighth-note dots (NO letters!)
    for py in (9, 11, 13):
        for px in (20, 21, 22, 25, 26, 27):
            c.put(px, py, cream[2] if (px + py) % 2 == 0 else dwood[3])
    c.put(20, 10, ink[1])
    c.put(22, 12, ink[1])
    c.put(25, 10, ink[1])
    c.put(27, 12, ink[1])

    # 4) Projecting 3/4 Cheek Blocks & Open 88-Key Ivory/Ebony Keyboard (x=4..43, y=15..21)
    # Left & Right projecting walnut cheek blocks framing keyboard
    c.stroke_rect(4, 15, 6, 21, dwood[0])
    c.fill_rect(5, 16, 5, 20, cha[6])
    c.stroke_rect(41, 15, 43, 21, dwood[0])
    c.fill_rect(42, 16, 42, 20, wood[4])

    # Crimson baize keybed felt strip right behind the black keys (x=7..40, y=16)
    c.hline(7, 40, 16, red[2])

    # Gleaming Ivory White Keys (x=7..40, y=17..19) + Authentic 2-3-2-3 Ebony Sharps/Flats (y=17..18)!
    for x in range(7, 41):
        # Front white key naturals at y=19 (subtle 1px key gaps every 2px)
        c.put(x, 19, white[6] if (x % 2 == 1) else cream[5])
        c.put(x, 18, white[6])
        c.put(x, 17, cream[6])

    # Authentic piano octave black-key groupings (2 sharps, gap, 3 sharps, gap) across x=8..39!
    octave_offsets = (0, 2, 5, 7, 9)  # C#, D#, F#, G#, A# within a 11px octave span
    for oct_base in (8, 19, 30):
        for off in octave_offsets:
            bx = oct_base + off
            if bx <= 39:
                c.put(bx, 17, ink[0])
                c.put(bx, 18, kuro[1])

    # Keybed front walnut apron rail (x=4..43, y=20..21)
    c.hline(5, 42, 20, cha[6])
    c.hline(4, 43, 21, dwood[0])

    # 5) Lower Kneeboard Soundboard, Front Console Toe-Legs & 3 Brass Foot Pedals (y=22..29)
    c.fill_rect(6, 22, 41, 28, dwood[0])
    # Recessed lower walnut panel (x=9..38, y=22..26)
    c.stroke_rect(9, 22, 38, 26, dwood[1])
    for py in range(23, 26):
        for px in range(10, 38):
            gn = hnoise(px, py, 1140)
            c.put(px, py, wood[4] if gn < 155 else dwood[3])

    # Projecting front carved console legs & toe-blocks (x=4..7 and x=40..43, y=22..29)
    c.stroke_rect(4, 22, 7, 29, dwood[0])
    c.vline(5, 22, 28, cha[6])
    c.vline(6, 22, 28, wood[4])

    c.stroke_rect(40, 22, 43, 29, dwood[0])
    c.vline(41, 22, 28, cha[5])
    c.vline(42, 22, 28, wood[2])

    # Bottom walnut plinth & 3 Gleaming Brass Pedals (Soft, Sostenuto, Sustain at x=21, 24, 27)!
    c.hline(7, 40, 27, wood[3])
    c.hline(7, 40, 28, dwood[0])
    for px in (21, 24, 27):
        c.put(px, 27, yel[5])
        c.put(px, 28, white[6] if px == 24 else yel[5])
        c.put(px, 29, ora[4])

    return c


# =============================================================================
# Sprite Registry, Temporary Staging Verification & Metadata Output
# =============================================================================

SpriteSpec = Tuple[str, Tuple[int, int], Callable[[Palette], PixelCanvas], Dict[str, object]]

SPRITE_SPECS: List[SpriteSpec] = [
    (
        "fm-f18-in-giant-oak-cask",
        (48, 48),
        build_giant_oak_cask,
        {
            "id": "fm-f18-in-giant-oak-cask",
            "name": "와이너리 대형 숙성 참나무 통",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": [
                "farm-valley",
                "indoor",
                "winery",
                "cellar",
                "oak-cask",
                "tun-barrel",
                "brass-tap",
                "wine",
            ],
            "description": "육중한 참나무 받침목 위에 쇠테를 두른 초대형 수평 숙성 오크통이 얹히고, 정면 포도 부조 문양과 대형 황동 수도꼭지·시음 크리스털 고블릿을 곁들인 와이너리 셀러 주 기물.",
        },
    ),
    (
        "fm-f18-in-wine-bottle-wall",
        (48, 48),
        build_wine_bottle_wall,
        {
            "id": "fm-f18-in-wine-bottle-wall",
            "name": "와인병 격자 지하 벽장",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": [
                "farm-valley",
                "indoor",
                "winery",
                "cellar",
                "wine-rack",
                "diamond-lattice",
                "bottles",
                "walnut",
            ],
            "description": "짙은 호두나무 마름모 격자 칸마다 루비빛 적포도주와 에메랄드빛 백포도주 병목이 빼곡히 꽂히고 상판에 매그넘 병과 촛대·시음잔이 놓인 지하 와인 벽장.",
        },
    ),
    (
        "fm-f18-in-tasting-bar-counter",
        (64, 32),
        build_tasting_bar_counter,
        {
            "id": "fm-f18-in-tasting-bar-counter",
            "name": "시음회 참나무 바 카운터",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "winery",
                "tasting-bar",
                "counter",
                "decanter",
                "cheese-platter",
                "grapes",
            ],
            "description": "광택 나는 참나무 상판 위에 루비 와인 크리스털 디캔터와 3종 시음 글라스 플라이트, 숙성 치즈 플래터, 싱그러운 보랏빛 포도송이가 차려진 와이너리 시음 바 카운터.",
        },
    ),
    (
        "fm-f18-in-grape-crusher-vat",
        (48, 32),
        build_grape_crusher_vat,
        {
            "id": "fm-f18-in-grape-crusher-vat",
            "name": "포도 으깸 발효 나무통",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "winery",
                "fermentation",
                "grape-vat",
                "crusher",
                "mash-paddle",
                "bucket",
            ],
            "description": "쇠테를 두른 넓은 개방형 참나무 통 안에 으깬 보랏빛 포도 과즙이 거품을 내며 가득 차고, 나무 매시 패들과 과즙 받이 양동이가 어우러진 발효 나무통.",
        },
    ),
    (
        "fm-f18-in-copper-alembic-still",
        (32, 48),
        build_copper_alembic_still,
        {
            "id": "fm-f18-in-copper-alembic-still",
            "name": "구리 증류기 알렘빅",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": [
                "farm-valley",
                "indoor",
                "winery",
                "distillery",
                "copper-still",
                "alembic",
                "brandy",
                "brick-furnace",
            ],
            "description": "이글거리는 적벽돌 화덕 위에 황동 압력계가 달린 양파 돔형 순동 증류 솥과 백조목 냉각관, 냉각수 통·유리 증류액 플라스크가 연결된 전통 구리 알렘빅.",
        },
    ),
    (
        "fm-f18-in-tavern-tap-bar",
        (64, 32),
        build_tavern_tap_bar,
        {
            "id": "fm-f18-in-tavern-tap-bar",
            "name": "사과주 주점 생맥주 탭 카운터",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "tavern",
                "pub",
                "cider-bar",
                "draft-taps",
                "foaming-mugs",
                "counter",
            ],
            "description": "4구 황동 생맥주·사과주 드래프트 풀 탭과 하얀 거품이 넘치는 황금빛 에일·사이더 잔, 붉은 줄무늬 바 타월이 걸린 3/4 시점 시골 주점 탭 카운터.",
        },
    ),
    (
        "fm-f18-in-bakery-glass-case",
        (48, 32),
        build_bakery_glass_case,
        {
            "id": "fm-f18-in-bakery-glass-case",
            "name": "시골 빵집 유리 진열장",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "bakery",
                "showcase",
                "glass-case",
                "croissant",
                "berry-tart",
                "bread",
            ],
            "description": "황동 몰딩 경사 유리 쇼케이스 안에 노릇한 초승달 크루아상과 딸기·블루베리 타르트, 땋은 브리오슈와 사워도우 빵이 2단으로 진열된 시골 빵집 진열장.",
        },
    ),
    (
        "fm-f18-in-country-booth-table",
        (48, 32),
        build_country_booth_table,
        {
            "id": "fm-f18-in-country-booth-table",
            "name": "주점 체크무늬 부스 식탁",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "tavern",
                "bakery",
                "booth-table",
                "gingham",
                "cider-pitcher",
                "pie",
            ],
            "description": "붉은 쿠션이 깔린 마주 보는 참나무 하이백 부스 벤치 사이에 빨간 깅엄 체크 식탁보를 덮고 사과주 피처와 격자 크러스트 파이를 차린 시골 주점 부스 식탁.",
        },
    ),
    (
        "fm-f18-in-hearth-stew-cauldron",
        (48, 48),
        build_hearth_stew_cauldron,
        {
            "id": "fm-f18-in-hearth-stew-cauldron",
            "name": "주점 무쇠 솥 벽난로 화덕",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": [
                "farm-valley",
                "indoor",
                "tavern",
                "hearth",
                "fireplace",
                "cauldron",
                "stew",
                "copper-ladle",
            ],
            "description": "넓은 강돌 아치 벽난로와 참나무 벽난로 선반 아래 회전식 단조 쇠 크레인에 매달린 무쇠 솥에서 황금빛 스튜가 보글보글 끓고 구리 국자가 걸린 주점 화덕.",
        },
    ),
    (
        "fm-f18-in-bread-cooling-rack",
        (32, 48),
        build_bread_cooling_rack,
        {
            "id": "fm-f18-in-bread-cooling-rack",
            "name": "갓 구운 식빵 식힘 선반",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": [
                "farm-valley",
                "indoor",
                "bakery",
                "cooling-rack",
                "bread-loaves",
                "muffins",
                "sourdough",
                "wrought-iron",
            ],
            "description": "장식 스크롤 단조 철제 프레임과 소나무 살 선반 4단 위에 베리 머핀, 갓 구운 산형 식빵, 밀가루 뿌린 사워도우와 바게트 바구니가 가득 놓인 빵 식힘 선반.",
        },
    ),
    (
        "fm-f18-in-upright-country-piano",
        (48, 32),
        build_upright_country_piano,
        {
            "id": "fm-f18-in-upright-country-piano",
            "name": "시골 주점 업라이트 피아노",
            "type": "tall_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "tavern",
                "saloon",
                "upright-piano",
                "walnut",
                "candlesticks",
                "music",
            ],
            "description": "따스한 호두나무 원목 케이스에 상아·흑단 88건반이 열려 있고, 좌우 황동 촛대 벽등과 오선지 악보, 3연 황동 페달을 갖춘 시골 주점 업라이트 피아노.",
        },
    ),
]


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate V14 farm-valley winery, tavern & bakery interiors (11 Gold Standard sprites)."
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

    with tempfile.TemporaryDirectory(prefix="ogv2_v14_farm_winery_tavern_in_") as tmp_dir:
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
