#!/usr/bin/env python3
"""OGv2 Phase-7 P7-04: Gothic Manor Aristocratic Interiors A.

Pure 1-Pass generation of 6 16px-grid 3/4 top-down RPG pixel-art indoor objects
for `gothic_manor`, locked strictly to `harness/object-gen-v2/palettes/fable-city.json`
(pv=0, av=0, pure_black=0, zero Latin letters or Roman numerals):
  1. gm-ogv2-vampire-banquet-table.png      (64x32, 4x2) - Dark walnut gothic banquet table
  2. gm-ogv2-canopy-coffin-bed.png          (48x48, 3x3) - Aristocratic four-poster canopy bed
  3. gm-ogv2-gargoyle-fireplace.png         (48x48, 3x3) - Dark-marble gothic gargoyle fireplace
  4. gm-ogv2-grandfather-pendulum-clock.png (32x48, 2x3) - Carved walnut gothic grandfather clock
  5. gm-ogv2-cursed-armor-halberd.png       (32x48, 2x3) - Fluted steel plate armor with halberd
  6. gm-ogv2-harpsichord-candelabra.png     (48x48, 3x3) - Chamber pipe-organ / harpsichord console
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "fantasy-ogv2-phase7" / "pieces"

RGBA = tuple[int, int, int, int]


def load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = load_ramps(PALETTE_PATH)


def c(ramp: str, idx: int) -> RGBA:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def dot(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        self.rect(x, y0, x, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.dot(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        if rx <= 0 or ry <= 0:
            return
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px[x, y] = col

    def sphere(self, cx: float, cy: float, r: float, cols: list[RGBA]) -> None:
        """3D shaded sphere with top-left light source using [outline, shadow, mid, bright, spec]."""
        x0 = max(0, int(math.floor(cx - r - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + r + 1)))
        y0 = max(0, int(math.floor(cy - r - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + r + 1)))
        lx, ly, lz = -0.52, -0.58, 0.63
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / r
                ny = (y - cy) / r
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    if d2 >= 0.78:
                        self.px[x, y] = cols[0]
                    else:
                        nz = math.sqrt(max(0.0, 1.0 - d2))
                        ndotl = nx * lx + ny * ly + nz * lz
                        if ndotl > 0.82:
                            self.px[x, y] = cols[4]
                        elif ndotl > 0.54:
                            self.px[x, y] = cols[3]
                        elif ndotl > 0.20:
                            self.px[x, y] = cols[2]
                        else:
                            self.px[x, y] = cols[1]


def draw_candle_flame(cv: Canvas, x: int, y_wax_top: int, wax_h: int = 3) -> None:
    """Draw a tiny cream wax taper candle with glowing multi-tone flame."""
    for wy in range(y_wax_top, y_wax_top + wax_h):
        cv.dot(x, wy, c("cream", 6 if wy == y_wax_top else 5))
    cv.dot(x, y_wax_top - 1, c("yellow", 5))
    cv.dot(x, y_wax_top - 2, c("orange", 4))
    cv.dot(x - 1, y_wax_top - 1, c("orange", 3))


def draw_silver_candelabra(cv: Canvas, cx: int, base_y: int) -> None:
    """3-branch aristocratic silver candelabra with lit candles."""
    # Foot & stem
    cv.hline(cx - 2, cx + 2, base_y, c("steel", 2))
    cv.hline(cx - 1, cx + 1, base_y, c("steel", 5))
    cv.dot(cx - 1, base_y - 1, c("steel", 4))
    cv.dot(cx, base_y - 1, c("white", 5))
    cv.dot(cx + 1, base_y - 1, c("steel", 3))
    cv.vline(cx, base_y - 5, base_y - 2, c("steel", 5))
    cv.dot(cx, base_y - 3, c("white", 6))
    # Curved arms
    cv.hline(cx - 3, cx + 3, base_y - 4, c("steel", 4))
    cv.dot(cx - 3, base_y - 5, c("steel", 5))
    cv.dot(cx + 3, base_y - 5, c("steel", 4))
    cv.dot(cx, base_y - 6, c("white", 5))
    # Three wax candles + flames
    draw_candle_flame(cv, cx - 3, base_y - 7, wax_h=2)
    draw_candle_flame(cv, cx, base_y - 8, wax_h=2)
    draw_candle_flame(cv, cx + 3, base_y - 7, wax_h=2)


# ---------------------------------------------------------------------------
# 1. gm-ogv2-vampire-banquet-table.png (64x32, 4x2)
# ---------------------------------------------------------------------------
def build_vampire_banquet_table() -> Canvas:
    cv = Canvas(64, 32)

    # Bottom-right opaque contact shadows under table trestles and end thrones
    cv.rect(3, 25, 10, 27, c("kuro", 0))
    cv.rect(55, 25, 62, 27, c("kuro", 0))
    cv.rect(9, 27, 57, 30, c("kuro", 0))
    cv.hline(11, 56, 30, c("darkwood", 0))
    cv.clear(9, 27)
    cv.clear(57, 30)

    # Four carved high-back gothic chairs peeking behind north edge (y=2..9)
    for ch_x in (13, 23, 34, 44):
        # Pointed gothic arch backrest
        cv.rect(ch_x, 4, ch_x + 6, 8, c("darkwood", 1))
        cv.hline(ch_x + 1, ch_x + 5, 3, c("darkwood", 2))
        cv.dot(ch_x + 3, 2, c("yellow", 3))  # central brass finial
        cv.dot(ch_x, 3, c("wood", 4))
        cv.dot(ch_x + 6, 3, c("darkwood", 2))
        # Crimson velvet backrest cushion
        cv.rect(ch_x + 1, 4, ch_x + 5, 7, c("maple", 2))
        cv.hline(ch_x + 1, ch_x + 4, 4, c("red", 2))
        cv.dot(ch_x + 2, 5, c("red", 3))
        # Walnut stiles
        cv.vline(ch_x, 4, 8, c("wood", 4))
        cv.vline(ch_x + 6, 4, 8, c("darkwood", 1))

    # Left & Right Head-of-Table Gothic Armchairs in 3/4 view
    # Left throne (x=2..8, y=5..26) facing right
    cv.rect(2, 6, 4, 25, c("darkwood", 1))
    cv.vline(2, 6, 24, c("wood", 4))
    cv.dot(2, 5, c("yellow", 4))
    cv.dot(4, 5, c("wood", 5))
    cv.rect(3, 8, 4, 15, c("maple", 3))  # angled crimson backrest face
    cv.dot(3, 9, c("red", 3))
    # 3/4 crimson cushioned seat plane (x=4..8, y=15..19)
    cv.rect(4, 15, 8, 19, c("maple", 2))
    cv.hline(4, 7, 15, c("red", 3))
    cv.hline(4, 7, 16, c("maple", 4))
    cv.hline(3, 8, 19, c("darkwood", 2))
    # Carved armrest & front legs
    cv.hline(3, 7, 13, c("wood", 5))
    cv.vline(7, 14, 25, c("darkwood", 2))
    cv.vline(6, 20, 25, c("wood", 3))
    cv.dot(2, 25, c("darkwood", 0))
    cv.dot(7, 25, c("darkwood", 0))

    # Right throne (x=55..61, y=5..26) facing left
    cv.rect(59, 6, 61, 25, c("darkwood", 0))
    cv.vline(59, 6, 24, c("wood", 3))
    cv.dot(59, 5, c("yellow", 3))
    cv.dot(61, 5, c("wood", 4))
    cv.rect(58, 8, 59, 15, c("maple", 2))
    cv.dot(58, 9, c("red", 2))
    # 3/4 crimson cushioned seat plane (x=55..59, y=15..19)
    cv.rect(55, 15, 59, 19, c("maple", 2))
    cv.hline(55, 58, 15, c("red", 2))
    cv.hline(55, 58, 16, c("maple", 3))
    cv.hline(55, 60, 19, c("darkwood", 1))
    cv.hline(56, 60, 13, c("wood", 4))
    cv.vline(56, 14, 25, c("darkwood", 2))
    cv.vline(57, 20, 25, c("darkwood", 1))

    # Main Banquet Table 3/4 Top Plane (x=8..55, y=8..19 -> 48x12 clear 3/4 top!)
    cv.rect(8, 8, 55, 19, c("darkwood", 3))
    # Outer walnut frame & top-left light bevel
    cv.hline(9, 54, 8, c("wood", 5))
    cv.hline(9, 54, 9, c("wood", 4))
    cv.vline(8, 9, 18, c("wood", 5))
    cv.vline(55, 9, 18, c("darkwood", 1))
    cv.hline(8, 55, 19, c("darkwood", 1))
    cv.clear(8, 8)
    cv.clear(55, 8)
    # Subtle horizontal walnut plank grain on visible wood strips (y=9..10 and y=17..18)
    for gx in range(10, 54, 5):
        cv.hline(gx, min(53, gx + 2), 10, c("darkwood", 4))
        cv.hline(gx + 1, min(53, gx + 3), 17, c("wood", 3))
        cv.dot(gx + 2, 18, c("darkwood", 2))

    # Aristocratic Crimson Velvet Table Runner across 3/4 top (x=8..55, y=11..16)
    cv.rect(8, 11, 55, 16, c("maple", 2))
    cv.hline(9, 54, 11, c("yellow", 3))  # gold brocade top border
    cv.hline(9, 54, 12, c("red", 3))     # velvet top-left sheen
    cv.hline(9, 54, 13, c("maple", 3))
    cv.hline(9, 54, 15, c("maple", 1))
    cv.hline(9, 54, 16, c("yellow", 2))  # gold brocade bottom border
    # Diamond damask weave accents along runner
    for dx in range(12, 52, 6):
        cv.dot(dx, 13, c("red", 2))
        cv.dot(dx + 3, 14, c("maple", 4))

    # Table Front Apron & Carved Gothic Trestle Pillars (y=20..29)
    # Recessed gothic arched apron (x=9..54, y=20..23)
    cv.rect(9, 20, 54, 23, c("darkwood", 1))
    cv.hline(9, 54, 20, c("wood", 3))
    for ax in range(14, 50, 5):
        cv.rect(ax, 21, ax + 2, 22, c("darkwood", 0))
        cv.dot(ax + 1, 21, c("darkwood", 2))
        cv.dot(ax - 1, 21, c("yellow", 2))

    # Overhanging Crimson Runner End-Drapes & Central Gothic Crest Banner
    # Left end drape (x=8..10, y=17..23)
    cv.rect(8, 17, 10, 22, c("maple", 2))
    cv.vline(8, 17, 21, c("red", 2))
    cv.hline(8, 10, 22, c("yellow", 3))
    cv.dot(9, 23, c("yellow", 4))
    # Right end drape (x=53..55, y=17..23)
    cv.rect(53, 17, 55, 22, c("maple", 1))
    cv.vline(53, 17, 21, c("maple", 3))
    cv.hline(53, 55, 22, c("yellow", 2))
    cv.dot(54, 23, c("yellow", 3))
    # Central overhanging velvet banner (x=28..35, y=17..25)
    cv.rect(28, 17, 35, 23, c("maple", 2))
    cv.vline(28, 17, 23, c("yellow", 3))
    cv.vline(35, 17, 23, c("yellow", 2))
    cv.hline(29, 34, 24, c("maple", 1))
    cv.hline(30, 33, 25, c("yellow", 3))
    # Gold diamond emblem in center of banner (non-text)
    cv.dot(31, 20, c("yellow", 4))
    cv.dot(32, 20, c("yellow", 3))
    cv.dot(31, 21, c("red", 3))
    cv.dot(32, 21, c("yellow", 4))

    # Heavy Carved Walnut Trestle Legs & Stretcher Bar
    cv.hline(12, 51, 26, c("darkwood", 2))
    cv.hline(12, 51, 27, c("darkwood", 0))
    for lx in (10, 29, 50):
        cv.rect(lx, 21, lx + 3, 29, c("darkwood", 1))
        cv.vline(lx, 21, 28, c("wood", 4))
        cv.vline(lx + 1, 21, 28, c("wood", 3))
        cv.hline(lx, lx + 3, 24, c("wood", 5))  # turned bulbous ring
        cv.hline(lx - 1, lx + 4, 29, c("darkwood", 2))
        cv.dot(lx, 29, c("wood", 4))

    # Two tucked front gothic chairs (partial low backs/cushions at x=16..22 and x=41..47)
    for fx in (16, 41):
        cv.rect(fx, 21, fx + 6, 28, c("darkwood", 1))
        cv.hline(fx + 1, fx + 5, 20, c("wood", 5))
        cv.dot(fx, 20, c("yellow", 3))
        cv.dot(fx + 6, 20, c("yellow", 2))
        # Crimson seat visible on sides and gothic back cutout
        cv.rect(fx + 1, 22, fx + 5, 25, c("maple", 2))
        cv.hline(fx + 1, fx + 4, 22, c("red", 2))
        cv.vline(fx + 3, 21, 25, c("wood", 3))
        cv.vline(fx, 21, 28, c("wood", 4))
        cv.vline(fx + 6, 21, 28, c("darkwood", 0))
        # Clear space under chair stretcher
        cv.rect(fx + 2, 27, fx + 4, 28, c("kuro", 0))

    # Banquet Feast Props on 3/4 Tabletop
    # Central Silver Covered Platter / Roast Dish (x=28..35, y=11..15)
    cv.ellipse_fill(31.5, 13.5, 4.2, 2.1, c("steel", 2))
    cv.ellipse_fill(31.5, 13.0, 3.4, 1.7, c("steel", 5))
    cv.hline(30, 32, 12, c("white", 6))
    cv.dot(31, 11, c("yellow", 4))  # gold dome handle

    # Four Porcelain Dinner Plates + Ruby Wine Goblets
    plate_xs = (14, 23, 39, 48)
    for px in plate_xs:
        # Plate
        cv.hline(px, px + 2, 15, c("coolwhite", 3))
        cv.hline(px, px + 2, 14, c("white", 6))
        cv.dot(px + 1, 14, c("cream", 4))
    goblet_coords = ((12, 11), (25, 11), (37, 11), (51, 11))
    for gx, gy in goblet_coords:
        cv.dot(gx, gy + 2, c("steel", 5))      # silver foot
        cv.dot(gx, gy + 1, c("white", 5))      # stem
        cv.hline(gx - 1, gx + 1, gy, c("steel", 4))
        cv.dot(gx, gy, c("red", 3))            # ruby blood-wine
        cv.dot(gx - 1, gy - 1, c("pink", 4))   # rim glint
        cv.dot(gx, gy - 1, c("maple", 3))

    # Twin 3-Branch Silver Candelabras rising proudly from tabletop (x=19 and x=44)
    draw_silver_candelabra(cv, 19, 13)
    draw_silver_candelabra(cv, 44, 13)

    return cv


# ---------------------------------------------------------------------------
# 2. gm-ogv2-canopy-coffin-bed.png (48x48, 3x3)
# ---------------------------------------------------------------------------
def build_canopy_coffin_bed() -> Canvas:
    cv = Canvas(48, 48)

    # Bottom-right opaque contact shadow
    cv.rect(6, 42, 44, 46, c("kuro", 0))
    cv.hline(8, 43, 46, c("darkwood", 0))
    cv.clear(6, 42)
    cv.clear(44, 46)

    # Rear Headboard & Canopy Back Drop (x=8..39, y=14..26)
    cv.rect(8, 14, 39, 26, c("darkwood", 1))
    # Crimson pleated backdrop curtain behind headboard
    for bx in range(9, 39):
        shade = 2 if (bx % 3 == 0) else (3 if bx % 3 == 1 else 1)
        cv.vline(bx, 15, 23, c("maple", shade))
    # Pointed Gothic Carved Walnut Headboard (x=11..36, y=16..25)
    for hx in range(11, 37):
        dist = abs(hx - 23.5)
        top_y = int(16 + dist * 0.32)
        cv.vline(hx, top_y, 25, c("darkwood", 2))
        if hx in (11, 17, 23, 24, 30, 36):
            cv.vline(hx, top_y, 24, c("wood", 4))
        else:
            cv.vline(hx, top_y + 2, 24, c("darkwood", 3))
    cv.dot(23, 15, c("yellow", 4))
    cv.dot(24, 15, c("yellow", 3))

    # 3/4 Mattress & Crimson Coffin-Paneled Damask Quilt Top Plane (x=8..39, y=23..38 -> 16px deep!)
    cv.rect(8, 23, 39, 38, c("maple", 2))
    # Left & right bevels of mattress
    cv.vline(8, 24, 37, c("red", 3))
    cv.vline(39, 24, 37, c("maple", 0))

    # Plush Ruffled Ivory Pillows at head of bed (y=22..27)
    for px0, px1 in ((10, 22), (25, 37)):
        cv.rect(px0, 22, px1, 26, c("cream", 4))
        cv.rect(px0 + 1, 22, px1 - 1, 25, c("cream", 6))
        cv.hline(px0 + 2, px1 - 2, 23, c("white", 6))
        cv.hline(px0, px1, 26, c("kinari", 2))
        cv.dot(px0, 22, c("darkwood", 2))
        cv.dot(px1, 22, c("darkwood", 2))
        # Gold tassel button in pillow center
        mid = (px0 + px1) // 2
        cv.dot(mid, 24, c("yellow", 3))

    # Folded Silk Turn-down Sheet Collar (y=27..29)
    cv.rect(9, 27, 38, 28, c("kinari", 5))
    cv.hline(9, 38, 27, c("white", 6))
    cv.hline(9, 38, 29, c("yellow", 3))  # gold trim piping

    # Quilted Crimson Velvet Bedspread with Octagonal Coffin-Crest Inlay (y=30..37)
    cv.rect(9, 30, 38, 37, c("maple", 2))
    # Top-left quilted light & diamond tufting
    for qy in range(30, 38):
        for qx in range(9, 39):
            if (qx + qy) % 4 == 0:
                cv.dot(qx, qy, c("red", 3 if qx < 26 else 2))
            elif (qx - qy) % 4 == 0:
                cv.dot(qx, qy, c("maple", 1))
    # Subtle gothic coffin-hexagon gold brocade panel in center of quilt (x=18..29, y=30..36)
    cv.hline(20, 27, 30, c("yellow", 4))
    cv.hline(19, 28, 36, c("yellow", 2))
    cv.line(20, 30, 18, 33, c("yellow", 3))
    cv.line(18, 33, 19, 36, c("yellow", 3))
    cv.line(27, 30, 29, 33, c("yellow", 2))
    cv.line(29, 33, 28, 36, c("yellow", 2))
    cv.rect(21, 32, 26, 34, c("red", 2))
    cv.hline(22, 25, 33, c("yellow", 4))

    # Carved Gothic Footboard & Side Rails (x=7..40, y=37..44)
    cv.rect(7, 37, 40, 43, c("darkwood", 1))
    cv.hline(7, 40, 37, c("wood", 5))   # top rail highlight
    cv.hline(7, 40, 38, c("wood", 3))
    cv.hline(7, 40, 43, c("darkwood", 0))
    # Pointed gothic arch panels across footboard
    for ax in (10, 16, 22, 28, 34):
        cv.rect(ax, 39, ax + 3, 42, c("darkwood", 2))
        cv.vline(ax, 39, 41, c("wood", 4))
        cv.dot(ax + 1, 39, c("yellow", 2))

    # Gathered Crimson Damask Side Drapes tied to the 4 Bedposts
    # Left front & back drapes (x=4..10, y=15..39)
    for dy in range(15, 39):
        w_off = 2 if 25 <= dy <= 30 else (4 if dy < 22 else 3)
        cv.hline(5, 5 + w_off, dy, c("maple", 2))
        cv.dot(5, dy, c("red", 3))
        cv.dot(5 + w_off, dy, c("maple", 0))
    # Right front & back drapes (x=37..43, y=15..39)
    for dy in range(15, 39):
        w_off = 2 if 25 <= dy <= 30 else (4 if dy < 22 else 3)
        cv.hline(42 - w_off, 42, dy, c("maple", 1))
        cv.dot(42 - w_off, dy, c("red", 2))
        cv.dot(42, dy, c("darkwood", 0))

    # Four Heavy Carved Walnut Posts (front posts x=5..7 & x=40..42, rising to canopy)
    for px in (5, 40):
        # Lower post & claw foot
        cv.rect(px, 31, px + 2, 45, c("darkwood", 1))
        cv.vline(px, 31, 44, c("wood", 4))
        cv.hline(px - 1, px + 3, 44, c("darkwood", 2))
        cv.dot(px, 44, c("wood", 4))
        # Upper exposed post segment with golden tie-back cord at y=27..29
        cv.vline(px + 1, 15, 26, c("darkwood", 2))
        cv.hline(px - 1, px + 3, 27, c("yellow", 4))
        cv.hline(px, px + 2, 28, c("yellow", 3))
        cv.dot(px + 1, 30, c("yellow", 4))  # hanging gold tassel

    # Clear 3/4 Four-Poster Canopy Tester Roof Plane (x=4..43, y=4..14 -> 40x11 top plane!)
    # Angled coffin-corner tester silhouette (chamfered corners for gothic flair)
    cv.rect(4, 4, 43, 14, c("darkwood", 2))
    for cx, cy in ((4, 4), (5, 4), (4, 5), (42, 4), (43, 4), (43, 5), (4, 14), (43, 14)):
        cv.clear(cx, cy)
    # Outer walnut cornice bevels (top-left sunlit)
    cv.hline(6, 41, 4, c("wood", 5))
    cv.hline(5, 42, 5, c("wood", 4))
    cv.vline(4, 6, 13, c("wood", 5))
    cv.vline(43, 6, 13, c("darkwood", 0))
    cv.hline(5, 42, 14, c("darkwood", 1))

    # Recessed Coffered Crimson Velvet Panels on Canopy 3/4 Top Plane (y=6..12)
    cv.rect(7, 6, 22, 12, c("maple", 2))
    cv.rect(25, 6, 40, 12, c("maple", 2))
    # Coffer inner highlights & walnut cross-ribs
    cv.hline(8, 21, 6, c("darkwood", 0))
    cv.hline(26, 39, 6, c("darkwood", 0))
    cv.rect(8, 7, 21, 11, c("maple", 3))
    cv.rect(26, 7, 39, 11, c("maple", 2))
    cv.hline(9, 19, 8, c("red", 3))
    cv.hline(27, 37, 8, c("red", 2))
    cv.vline(23, 5, 13, c("wood", 4))
    cv.vline(24, 5, 13, c("darkwood", 2))
    # Gold corner rosettes on canopy top
    for rx, ry in ((9, 9), (19, 9), (28, 9), (38, 9)):
        cv.dot(rx, ry, c("yellow", 3))

    # Four Gilded Gothic Spire Finials on the 4 Canopy Corners
    for fx, fy in ((6, 4), (41, 4), (6, 13), (41, 13)):
        cv.vline(fx, fy - 3, fy - 1, c("yellow", 4))
        cv.dot(fx, fy - 3, c("cream", 6))
        cv.dot(fx + 1, fy - 2, c("yellow", 2))

    # Front Scalloped Crimson Valance & Gilded Bat-Wing Crest Finial (y=11..18)
    for vx in range(5, 43):
        scallop = 17 if (vx % 4 in (1, 2)) else 16
        cv.vline(vx, 15, scallop, c("maple", 2 if vx < 24 else 1))
        cv.dot(vx, scallop + 1, c("yellow", 3 if vx % 2 == 0 else 2))
    # Sculpted Golden Bat-Wing Crest on Front Cornice Center (x=19..28, y=11..16)
    cv.hline(19, 28, 13, c("yellow", 4))
    cv.hline(20, 27, 14, c("yellow", 3))
    # Bat wing arches left & right
    cv.dot(19, 12, c("yellow", 5))
    cv.dot(20, 12, c("yellow", 4))
    cv.dot(28, 12, c("yellow", 4))
    cv.dot(27, 12, c("yellow", 3))
    cv.rect(22, 12, 25, 15, c("yellow", 2))
    cv.rect(23, 13, 24, 14, c("red", 3))   # central crimson ruby gem
    cv.dot(23, 11, c("yellow", 5))
    cv.dot(24, 11, c("yellow", 4))

    return cv


# ---------------------------------------------------------------------------
# 3. gm-ogv2-gargoyle-fireplace.png (48x48, 3x3)
# ---------------------------------------------------------------------------
def build_gargoyle_fireplace() -> Canvas:
    cv = Canvas(48, 48)

    # Bottom-right opaque contact shadow around hearth slab
    cv.rect(4, 43, 45, 46, c("kuro", 0))
    cv.clear(4, 43)
    cv.clear(45, 46)

    # Upper Dark-Marble Chimney Breast (x=9..38, y=2..21)
    # 3/4 Top Crown Cap of Chimney Breast (x=8..39, y=2..6 -> 5px 3/4 top cap)
    cv.rect(8, 2, 39, 6, c("pavement", 4))
    cv.hline(9, 38, 2, c("pavement", 6))
    cv.hline(9, 38, 3, c("pavement", 5))
    cv.vline(8, 3, 6, c("pavement", 5))
    cv.vline(39, 3, 6, c("kuro", 1))
    cv.hline(8, 39, 6, c("kuro", 1))
    cv.clear(8, 2)
    cv.clear(39, 2)

    # Dark Veined Gothic Marble Breast Wall (x=9..38, y=7..21)
    cv.rect(9, 7, 38, 21, c("kuro", 2))
    cv.vline(9, 7, 20, c("pavement", 3))
    cv.vline(38, 7, 20, c("kuro", 0))
    # Subtle ash-grey marble veining
    cv.line(10, 9, 14, 13, c("kuro", 3))
    cv.line(34, 8, 37, 12, c("kuro", 3))
    cv.line(11, 16, 13, 19, c("pavement", 2))
    cv.line(35, 15, 37, 18, c("kuro", 1))

    # Framed Aristocratic Portrait Silhouette above Mantel (x=15..32, y=7..20)
    cv.rect(15, 7, 32, 20, c("yellow", 1))
    cv.hline(16, 31, 7, c("yellow", 4))
    cv.vline(15, 8, 19, c("yellow", 4))
    cv.hline(16, 31, 20, c("yellow", 2))
    cv.vline(32, 8, 19, c("orange", 2))
    # Ornate corner flourishes
    for fx, fy in ((15, 7), (32, 7), (15, 20), (32, 20)):
        cv.dot(fx, fy, c("yellow", 5 if fx == 15 and fy == 7 else 3))
    # Moody portrait canvas interior (x=17..30, y=9..18)
    cv.rect(17, 9, 30, 18, c("ink", 0))
    cv.rect(18, 9, 29, 15, c("ink", 1))
    # Aristocratic Vampire Lord Bust Silhouette (non-text)
    # High crimson gothic cape collar + dark shoulders
    cv.rect(19, 15, 28, 18, c("kuro", 0))
    cv.line(19, 14, 21, 16, c("maple", 3))
    cv.line(28, 14, 26, 16, c("maple", 2))
    cv.hline(21, 26, 16, c("red", 2))
    cv.vline(23, 15, 17, c("white", 5))   # white cravat
    cv.vline(24, 15, 17, c("coolwhite", 3))
    # Pale face & swept dark hair
    cv.rect(22, 11, 25, 14, c("kinari", 4))
    cv.hline(22, 24, 11, c("kinari", 5))
    cv.hline(22, 25, 10, c("kuro", 0))
    cv.dot(21, 11, c("kuro", 0))
    cv.dot(26, 11, c("kuro", 0))
    cv.dot(22, 12, c("red", 3))  # subtle crimson gaze dot
    cv.dot(25, 12, c("red", 3))

    # Wide Projecting 3/4 Mantel Shelf Top Plane (x=3..44, y=21..26 -> 42x6 clear 3/4 top!)
    cv.rect(3, 21, 44, 25, c("kuro", 4))
    cv.hline(4, 43, 21, c("pavement", 6))
    cv.hline(4, 43, 22, c("pavement", 4))
    cv.vline(3, 22, 25, c("pavement", 5))
    cv.vline(44, 22, 25, c("kuro", 1))
    cv.clear(3, 21)
    cv.clear(44, 21)
    # Stepped carved mantel molding front (y=26..27)
    cv.hline(3, 44, 26, c("kuro", 2))
    cv.hline(4, 43, 27, c("kuro", 0))

    # Twin Lit Brass Candlesticks on Mantel Ledge (x=11 and x=36)
    for cx in (11, 36):
        cv.hline(cx - 1, cx + 1, 23, c("yellow", 3))
        cv.vline(cx, 21, 22, c("yellow", 4))
        draw_candle_flame(cv, cx, 18, wax_h=3)

    # Main Fireplace Surround & Hearth Apron
    # Projecting 3/4 Checkered Marble Hearth Floor Slab (x=3..44, y=40..45 -> 6px 3/4 floor plane!)
    cv.rect(3, 40, 44, 44, c("pavement", 2))
    for ty in range(40, 44):
        for tx in range(4, 44):
            tile_alt = ((tx // 4) + ((ty - 40) // 2)) % 2 == 0
            # Warm orange/amber firelight spilled onto central hearth tiles
            dist_fire = abs(tx - 23.5) + (ty - 40) * 2.2
            if dist_fire < 8.5:
                col = c("orange", 4 if tile_alt else 3)
            elif dist_fire < 13.5:
                col = c("rooftile", 4 if tile_alt else 2)
            else:
                col = c("pavement", 4 if tile_alt else 2)
            cv.dot(tx, ty, col)
    cv.hline(3, 44, 44, c("kuro", 1))
    cv.hline(4, 43, 45, c("kuro", 0))

    # Fireplace Surround Stonework & Gothic Pointed-Arch Firebox (x=11..36, y=28..40)
    cv.rect(10, 28, 37, 40, c("kuro", 2))
    # Stone arch voussoirs around firebox
    cv.rect(12, 28, 35, 40, c("pavement", 3))
    for vx in range(13, 35, 3):
        cv.vline(vx, 28, 30, c("kuro", 1))
    # Deep Soot-Brick Firebox Cavity (x=14..33, y=30..40)
    cv.rect(14, 30, 33, 40, c("darkwood", 0))
    cv.hline(16, 31, 29, c("darkwood", 1))  # pointed arch crown
    cv.hline(19, 28, 28, c("kuro", 1))
    # Subtle soot-stained herringbone firebrick rows inside
    for by in range(31, 38, 2):
        for bx in range(15, 33, 4):
            cv.hline(bx, min(32, bx + 2), by, c("darkwood", 2))

    # Blazing Hearth Logs, Glowing Coals & Layered Flames (x=16..31, y=31..40)
    # Crossed charred logs & red embers
    cv.rect(17, 38, 30, 40, c("darkwood", 1))
    cv.hline(18, 29, 39, c("red", 3))
    cv.hline(19, 28, 38, c("orange", 3))
    cv.dot(21, 39, c("yellow", 4))
    cv.dot(26, 39, c("yellow", 4))
    # Outer crimson/orange flame tongues
    flame_cols = [
        (18, 35, 37), (19, 33, 37), (20, 32, 38), (21, 34, 38),
        (22, 31, 38), (23, 30, 38), (24, 31, 38), (25, 33, 38),
        (26, 31, 38), (27, 32, 38), (28, 34, 37), (29, 35, 37),
    ]
    for fx, fy0, fy1 in flame_cols:
        cv.vline(fx, fy0, fy1, c("orange", 3))
        cv.dot(fx, fy0, c("red", 3))
        if fy1 - fy0 >= 4:
            cv.vline(fx, fy0 + 2, fy1, c("orange", 4))
            cv.vline(fx, fy0 + 3, fy1, c("yellow", 4))
        if fx in (20, 23, 24, 26):
            cv.vline(fx, fy1 - 2, fy1, c("yellow", 5))
            cv.dot(fx, fy1 - 1, c("cream", 6))

    # Twin Wrought-Iron & Brass Andirons flanking fire (x=15 and x=32, y=35..40)
    for ax in (15, 32):
        cv.vline(ax, 36, 40, c("kuro", 1))
        cv.dot(ax, 35, c("yellow", 4))
        cv.hline(ax - 1, ax + 1, 40, c("kuro", 2))

    # Twin Sculpted Stone Gargoyle Corbels on Left & Right Pilasters (x=4..11 & x=36..43, y=27..40)
    # Left Crouching Winged Gargoyle
    cv.rect(4, 28, 11, 40, c("stone", 1))         # corbel stone block
    cv.rect(4, 38, 11, 40, c("pavement", 3))      # corbel pedestal base
    # Folded stone bat-wing on outer left (x=3..6, y=28..35)
    cv.vline(3, 28, 34, c("stone", 3))
    cv.vline(4, 28, 35, c("stone", 4))
    cv.dot(3, 27, c("stone", 5))                  # wing horn tip
    # Horned gargoyle head & hunched shoulders (x=6..10, y=28..34)
    cv.rect(6, 29, 10, 33, c("stone", 3))
    cv.hline(6, 9, 29, c("stone", 5))             # sunlit brow
    cv.dot(6, 28, c("stone", 5))                  # left horn
    cv.dot(10, 28, c("stone", 4))                 # right horn
    cv.dot(7, 31, c("orange", 3))                 # firelight glint in stone eye
    cv.dot(9, 31, c("orange", 4))
    cv.hline(7, 9, 32, c("stone", 0))             # snarling maw shadow
    # Crouched knees & stone claws gripping pedestal (y=34..38)
    cv.rect(6, 34, 10, 37, c("stone", 2))
    cv.vline(6, 34, 37, c("stone", 4))
    cv.dot(6, 38, c("stone", 5))
    cv.dot(9, 38, c("stone", 4))

    # Right Crouching Winged Gargoyle (mirrored with right-side shading + firelight on inner side)
    cv.rect(36, 28, 43, 40, c("stone", 0))
    cv.rect(36, 38, 43, 40, c("pavement", 2))
    # Folded stone bat-wing on outer right (x=41..44, y=28..35)
    cv.vline(44, 28, 34, c("stone", 1))
    cv.vline(43, 28, 35, c("stone", 2))
    cv.dot(44, 27, c("stone", 3))
    # Horned gargoyle head & hunched shoulders (x=37..41, y=28..34)
    cv.rect(37, 29, 41, 33, c("stone", 2))
    cv.hline(37, 40, 29, c("stone", 4))
    cv.dot(37, 28, c("stone", 4))
    cv.dot(41, 28, c("stone", 3))
    cv.dot(38, 31, c("orange", 4))                # inner eye catching firelight
    cv.dot(40, 31, c("orange", 3))
    cv.hline(38, 40, 32, c("stone", 0))
    # Crouched knees & claws
    cv.rect(37, 34, 41, 37, c("stone", 2))
    cv.vline(37, 34, 37, c("rooftile", 4))        # warm fire-rim light on inner knee!
    cv.dot(38, 38, c("stone", 4))
    cv.dot(41, 38, c("stone", 3))

    return cv


# ---------------------------------------------------------------------------
# 4. gm-ogv2-grandfather-pendulum-clock.png (32x48, 2x3)
# ---------------------------------------------------------------------------
def build_grandfather_pendulum_clock() -> Canvas:
    cv = Canvas(32, 48)

    # Bottom-right opaque contact shadow
    cv.rect(6, 43, 28, 46, c("kuro", 0))
    cv.hline(8, 27, 46, c("darkwood", 0))
    cv.clear(6, 43)
    cv.clear(28, 46)

    # Stepped 3/4 Hood Top Plane & Gothic Finial Spires (x=6..25, y=1..21)
    # 3/4 Top Roof Plane of Clock Hood (x=6..25, y=4..9 -> 6px deep 3/4 hood top!)
    cv.rect(6, 5, 25, 9, c("wood", 4))
    cv.hline(8, 23, 4, c("wood", 5))
    cv.hline(7, 23, 5, c("cedar", 4))
    cv.vline(6, 6, 9, c("wood", 5))
    cv.vline(25, 6, 9, c("darkwood", 1))
    # Recessed walnut roof coffer on 3/4 hood top
    cv.rect(9, 6, 22, 8, c("darkwood", 3))
    cv.hline(10, 21, 6, c("wood", 3))

    # Three Carved Brass & Walnut Spires crowning the hood (x=7, x=15..16, x=24)
    for sx in (7, 24):
        cv.vline(sx, 3, 5, c("wood", 4 if sx == 7 else 3))
        cv.dot(sx, 2, c("yellow", 4 if sx == 7 else 3))
    cv.rect(15, 3, 16, 5, c("wood", 4))
    cv.hline(15, 16, 2, c("yellow", 4))
    cv.dot(15, 1, c("yellow", 5))

    # Hood Front Case & Side Columns (x=6..25, y=9..21)
    cv.rect(6, 9, 25, 21, c("darkwood", 2))
    # Right-hand 2px 3/4 side depth cheek (x=24..25)
    cv.rect(24, 9, 25, 21, c("darkwood", 0))
    cv.vline(24, 9, 20, c("darkwood", 1))
    # Carved walnut colonnettes flanking dial (x=6..8 and x=22..23)
    cv.vline(6, 9, 20, c("wood", 5))
    cv.vline(7, 9, 20, c("wood", 3))
    cv.vline(22, 9, 20, c("wood", 3))
    cv.vline(23, 9, 20, c("darkwood", 1))
    cv.dot(7, 9, c("yellow", 3))
    cv.dot(22, 9, c("yellow", 2))
    cv.dot(7, 20, c("yellow", 3))
    cv.dot(22, 20, c("yellow", 2))

    # Moon-Phase Lunette Arch above Dial (x=11..20, y=8..11)
    cv.rect(11, 8, 20, 11, c("navy", 1))
    cv.hline(12, 19, 8, c("navy", 2))
    cv.dot(13, 9, c("yellow", 5))   # golden crescent moon
    cv.dot(14, 9, c("yellow", 4))
    cv.dot(13, 10, c("yellow", 4))
    cv.dot(18, 9, c("cream", 6))    # star dot

    # Circular Brass-Rimmed Clock Dial (cx=15.0, cy=15.0, r=5 -> ZERO numerals/letters!)
    cv.ellipse_fill(15.0, 15.0, 5.2, 5.2, c("yellow", 2))
    cv.ellipse_fill(15.0, 15.0, 4.5, 4.5, c("yellow", 4))
    cv.ellipse_fill(15.0, 15.0, 3.8, 3.8, c("cream", 6))
    # Brass stud dots at 12, 3, 6, 9 + tiny 1px gold/brown studs (strictly NO numerals!)
    cv.dot(15, 12, c("yellow", 2))  # 12 o'clock brass stud
    cv.dot(18, 15, c("yellow", 2))  # 3 o'clock brass stud
    cv.dot(15, 18, c("yellow", 2))  # 6 o'clock brass stud
    cv.dot(12, 15, c("yellow", 2))  # 9 o'clock brass stud
    for dx, dy in ((13, 13), (17, 13), (13, 17), (17, 17)):
        cv.dot(dx, dy, c("cream", 3))
    # Ornate dark clock hands (~10:10 position) + central brass pin
    cv.line(15, 15, 13, 14, c("kuro", 0))
    cv.line(15, 15, 17, 13, c("kuro", 0))
    cv.dot(15, 15, c("yellow", 3))

    # Stepped 3/4 Waist Molding (x=7..24, y=21..22)
    cv.hline(7, 24, 21, c("wood", 4))
    cv.hline(8, 24, 22, c("darkwood", 1))

    # Tall Carved Walnut Waist Trunk & Leaded Glass Pendulum Door (x=8..24, y=23..38)
    cv.rect(8, 23, 24, 38, c("darkwood", 2))
    cv.rect(23, 23, 24, 38, c("darkwood", 0))  # 3/4 right side return
    cv.vline(8, 23, 37, c("wood", 4))
    cv.vline(9, 23, 37, c("wood", 3))
    cv.vline(21, 23, 37, c("wood", 3))
    cv.vline(22, 23, 37, c("darkwood", 1))
    # Brass door keyhole escutcheon dot on frame
    cv.dot(21, 30, c("yellow", 4))

    # Recessed Glass Pendulum Cavity (x=11..19, y=24..37)
    cv.rect(11, 24, 19, 37, c("glass", 0))
    cv.vline(11, 24, 37, c("darkwood", 0))
    cv.hline(11, 19, 24, c("darkwood", 0))
    # Twin hanging brass cable weights (left x=12..13, right x=17..18)
    cv.vline(12, 25, 30, c("yellow", 4))
    cv.vline(13, 25, 30, c("yellow", 2))
    cv.vline(17, 26, 31, c("yellow", 4))
    cv.vline(18, 26, 31, c("yellow", 2))
    # Central Brass Pendulum Rod & Gleaming 3D Brass Bob
    cv.vline(15, 24, 32, c("yellow", 3))
    cv.sphere(
        15.0,
        34.0,
        2.5,
        [c("yellow", 1), c("yellow", 2), c("yellow", 3), c("yellow", 4), c("cream", 6)],
    )
    # Subtle diagonal leaded-glass reflection glints
    cv.line(12, 27, 14, 25, c("glass", 5))
    cv.line(16, 36, 18, 34, c("glass", 4))

    # Projecting 3/4 Plinth Base & Carved Bracket Feet (x=5..26, y=38..45)
    # 3/4 Top Ledge of Plinth (y=38..40 -> clear projecting 3px 3/4 ledge)
    cv.rect(5, 38, 26, 40, c("wood", 4))
    cv.hline(6, 25, 38, c("cedar", 4))
    cv.vline(5, 39, 44, c("wood", 5))
    cv.rect(25, 39, 26, 44, c("darkwood", 0))  # 3/4 right plinth return
    cv.clear(5, 38)
    cv.clear(26, 38)
    # Carved Walnut Plinth Front Panel (x=6..24, y=41..44)
    cv.rect(6, 41, 24, 44, c("darkwood", 2))
    cv.rect(9, 41, 21, 43, c("darkwood", 1))
    cv.rect(10, 42, 20, 42, c("wood", 3))
    cv.dot(15, 42, c("yellow", 3))
    # Bracket feet with arched toe cutout
    cv.rect(10, 44, 20, 45, c("kuro", 0))
    cv.rect(5, 44, 9, 45, c("darkwood", 1))
    cv.dot(6, 44, c("wood", 4))
    cv.rect(21, 44, 26, 45, c("darkwood", 0))
    cv.dot(22, 44, c("wood", 3))

    return cv


# ---------------------------------------------------------------------------
# 5. gm-ogv2-cursed-armor-halberd.png (32x48, 2x3)
# ---------------------------------------------------------------------------
def build_cursed_armor_halberd() -> Canvas:
    cv = Canvas(32, 48)

    # Bottom-right opaque contact shadow around stone plinth
    cv.rect(5, 43, 29, 46, c("kuro", 0))
    cv.clear(5, 43)
    cv.clear(29, 46)

    # Heavy 3/4 Stone Display Plinth (x=4..27, y=36..45)
    # Clear 3/4 Stone Plinth Top Surface (x=5..26, y=36..40 -> 5px deep stone top plane!)
    cv.rect(5, 36, 26, 40, c("stone", 4))
    cv.hline(6, 25, 36, c("stone", 6))
    cv.hline(5, 26, 37, c("stone", 5))
    cv.vline(5, 37, 40, c("stone", 5))
    cv.vline(26, 37, 40, c("stone", 2))
    cv.clear(5, 36)
    cv.clear(26, 36)
    # Cast shadow of armor sabatons on plinth top
    cv.rect(10, 38, 22, 39, c("stone", 2))
    # Chiselled Gothic Stone Plinth Front & Right Bevel (x=4..27, y=41..44)
    cv.rect(4, 41, 27, 44, c("stone", 2))
    cv.hline(4, 26, 41, c("stone", 3))
    cv.vline(4, 41, 44, c("stone", 4))
    cv.rect(25, 41, 27, 44, c("stone", 0))
    cv.hline(4, 27, 44, c("stone", 0))
    # Stone mortar joints & decorative brass rivets (ZERO plaque letters!)
    cv.vline(11, 41, 43, c("stone", 1))
    cv.vline(20, 41, 43, c("stone", 1))
    cv.rect(13, 42, 18, 43, c("yellow", 2))
    cv.dot(14, 42, c("yellow", 4))
    cv.dot(17, 42, c("yellow", 3))

    # Aristocratic Tattered Crimson Cape draped behind armor (x=5..23, y=14..37)
    for cy in range(14, 38):
        lx = max(5, 9 - (cy - 14) // 5)
        rx = min(22, 20 + (cy - 14) // 9)
        cv.hline(lx, rx, cy, c("maple", 1))
        cv.dot(lx, cy, c("red", 2))
        cv.dot(lx + 1, cy, c("maple", 3))
        if cy % 3 == 0:
            cv.dot(lx + 2, cy, c("red", 2))
        cv.dot(rx, cy, c("maple", 0))
    # Tattered gothic cape hem notches at y=36..37
    cv.clear(6, 37)
    cv.clear(8, 37)

    # Steel Greaves, Poleyn Knee-Cops & Pointed Gothic Sabatons (y=28..39)
    for lx in (10, 17):
        # Thigh cuisse & knee poleyn
        cv.rect(lx, 28, lx + 3, 36, c("steel", 2))
        cv.vline(lx, 28, 36, c("steel", 4))
        cv.vline(lx + 1, 28, 36, c("steel", 5))
        cv.vline(lx + 3, 28, 36, c("steel", 0))
        cv.hline(lx, lx + 3, 31, c("white", 5))   # knee cop ridge glint
        cv.dot(lx + 3, 31, c("yellow", 3))        # brass knee rivet
        # Articulated 3/4 pointed sabaton resting on plinth top (y=36..39)
        cv.rect(lx - 1, 37, lx + 3, 38, c("steel", 3))
        cv.hline(lx - 1, lx + 2, 37, c("steel", 5))
        cv.hline(lx - 1, lx + 3, 39, c("steel", 0))

    # Gothic Fluted Breastplate, Brass Belt & Articulated Tassets (x=10..21, y=15..28)
    # Tassets skirt (y=24..28)
    cv.rect(10, 24, 21, 27, c("steel", 2))
    for tx in (10, 12, 17, 19):
        cv.vline(tx, 24, 27, c("steel", 4))
    cv.vline(15, 24, 27, c("maple", 2))  # crimson tabard/cape glimpse between tassets
    cv.vline(16, 24, 27, c("maple", 1))
    cv.hline(10, 20, 25, c("steel", 5))
    cv.hline(10, 14, 28, c("steel", 1))
    cv.hline(17, 21, 28, c("steel", 1))

    # Ornate Brass Knightly Belt (y=23)
    cv.hline(11, 20, 23, c("yellow", 2))
    cv.hline(12, 18, 23, c("yellow", 4))
    cv.dot(15, 23, c("red", 3))  # ruby belt buckle stone

    # Globose Fluted Gothic Breastplate (x=10..20, y=15..22)
    cv.rect(11, 15, 19, 22, c("steel", 3))
    cv.vline(11, 16, 22, c("steel", 5))
    cv.vline(12, 15, 21, c("steel", 6))
    cv.vline(15, 15, 22, c("white", 5))   # central gothic chest ridge
    cv.vline(16, 15, 22, c("steel", 2))
    cv.vline(19, 16, 22, c("steel", 1))
    # Diagonal gothic fluting channels
    cv.line(12, 17, 14, 21, c("steel", 4))
    cv.line(18, 17, 16, 21, c("steel", 1))
    # Gold cape clasp chain across gorget (y=15..16)
    cv.dot(11, 15, c("yellow", 4))
    cv.dot(19, 15, c("yellow", 3))
    cv.hline(12, 18, 16, c("yellow", 3))

    # Layered Gothic Pauldrons & Vambraces (left arm x=7..10, right arm x=20..24)
    # Left pauldron & gauntlet on hip/pommel
    cv.rect(7, 14, 10, 19, c("steel", 4))
    cv.hline(8, 10, 14, c("steel", 6))
    cv.hline(7, 10, 17, c("steel", 2))
    cv.dot(7, 15, c("yellow", 3))
    cv.rect(7, 20, 9, 24, c("steel", 3))
    cv.vline(7, 20, 23, c("steel", 5))
    cv.hline(8, 10, 24, c("steel", 1))  # left gauntlet

    # Right pauldron & extended gauntlet gripping halberd shaft (x=20..25)
    cv.rect(20, 14, 23, 19, c("steel", 3))
    cv.hline(20, 22, 14, c("steel", 5))
    cv.hline(20, 23, 17, c("steel", 1))
    cv.dot(23, 15, c("yellow", 3))
    cv.rect(21, 20, 25, 23, c("steel", 2))
    cv.hline(21, 25, 21, c("steel", 4))  # steel gauntlet fingers around shaft

    # Gothic Sallet / Close-Helm with Faint Red Cursed Visor Glint (x=11..19, y=6..14)
    # Plumed crimson crest at crown
    cv.hline(13, 16, 5, c("red", 3))
    cv.hline(12, 15, 6, c("maple", 3))
    # Rounded 3/4 steel helm dome & central comb
    cv.rect(12, 7, 18, 14, c("steel", 3))
    cv.hline(13, 17, 7, c("steel", 6))
    cv.hline(12, 18, 8, c("steel", 5))
    cv.vline(11, 9, 13, c("steel", 4))
    cv.vline(19, 9, 13, c("steel", 1))
    cv.vline(15, 7, 10, c("white", 6))   # polished helm comb specular
    # Pointed bellows visor & dark eye-slit (y=10..13)
    cv.hline(11, 19, 10, c("kuro", 0))   # deep visor slit
    cv.hline(12, 18, 11, c("kuro", 0))
    # Faint cursed crimson visor glint inside the slit!
    cv.dot(13, 10, c("red", 4))
    cv.dot(14, 10, c("pink", 4))
    cv.dot(17, 10, c("red", 4))
    cv.dot(16, 11, c("red", 2))
    # Beveled chin & gorget breaths
    cv.hline(12, 17, 12, c("steel", 5))
    cv.hline(12, 18, 13, c("steel", 2))
    cv.hline(12, 18, 14, c("steel", 1))
    cv.dot(14, 13, c("kuro", 1))
    cv.dot(16, 13, c("kuro", 1))

    # Tall Steel Gothic Halberd (shaft x=25, y=13..39; head x=22..30, y=1..15)
    # Darkwood polearm shaft resting on plinth
    cv.vline(25, 13, 38, c("wood", 4))
    cv.vline(26, 13, 38, c("darkwood", 1))
    cv.rect(24, 21, 26, 23, c("steel", 4))  # gauntlet grip over shaft
    cv.dot(25, 21, c("white", 5))
    cv.hline(25, 26, 39, c("steel", 3))     # steel butt-cap on plinth

    # Crimson silk tassel below halberd socket (y=14..16)
    cv.hline(24, 27, 14, c("yellow", 4))
    cv.dot(24, 15, c("red", 3))
    cv.dot(23, 16, c("maple", 3))
    cv.dot(26, 15, c("maple", 2))

    # Top needle spear-spike (y=1..8)
    cv.dot(25, 1, c("white", 6))
    cv.vline(25, 2, 8, c("steel", 6))
    cv.vline(26, 3, 8, c("steel", 3))

    # Rear curved raven-beak fluke (x=22..24, y=9..12)
    cv.hline(23, 24, 9, c("steel", 5))
    cv.dot(22, 10, c("steel", 6))
    cv.dot(23, 10, c("steel", 3))
    cv.dot(22, 11, c("steel", 2))

    # Broad Gothic Crescent Axe Blade (x=26..30, y=6..14)
    cv.vline(26, 8, 13, c("steel", 2))
    cv.vline(27, 7, 13, c("steel", 3))
    cv.vline(28, 6, 14, c("steel", 4))
    cv.vline(29, 6, 14, c("steel", 5))
    cv.vline(30, 5, 7, c("white", 6))     # upper horn razor edge
    cv.vline(30, 12, 14, c("white", 5))   # lower horn razor edge
    cv.vline(29, 8, 11, c("white", 6))    # concave crescent bevel edge
    cv.dot(27, 10, c("kuro", 1))          # gothic cross-pierced cutout dot in blade

    return cv


# ---------------------------------------------------------------------------
# 6. gm-ogv2-harpsichord-candelabra.png (48x48, 3x3)
# ---------------------------------------------------------------------------
def build_harpsichord_candelabra() -> Canvas:
    cv = Canvas(48, 48)

    # Bottom-right opaque contact shadows under console & performer bench
    cv.rect(6, 40, 43, 43, c("kuro", 0))
    cv.rect(14, 43, 35, 46, c("kuro", 0))
    cv.clear(6, 40)
    cv.clear(35, 46)

    # Upper Gothic Pipe-Organ Tower & Graduated Brass Pipes (x=7..40, y=2..19)
    # Carved walnut gothic pipe-case frame
    cv.rect(7, 5, 40, 19, c("darkwood", 1))
    # Pointed side pipe-towers & central cathedral arch crown
    cv.rect(7, 4, 15, 6, c("wood", 4))
    cv.rect(32, 4, 40, 6, c("wood", 3))
    cv.rect(16, 6, 31, 8, c("wood", 4))
    # Carved walnut & brass finials along crest (y=1..4)
    for fx in (8, 14, 23, 24, 33, 39):
        top_y = 1 if fx in (23, 24) else 2
        cv.vline(fx, top_y + 1, 4, c("wood", 4))
        cv.dot(fx, top_y, c("yellow", 4 if fx < 30 else 3))

    # Walnut pilasters dividing the 3 pipe flats (x=7..8, 15..16, 31..32, 39..40)
    for px in (7, 15, 31, 39):
        cv.vline(px, 5, 18, c("wood", 4 if px < 30 else 3))
        cv.vline(px + 1, 5, 18, c("darkwood", 2))

    # Rank of Gleaming Brass Organ Pipes inside the 3 flats
    # Left tower pipes (x=9..14, tall bass pipes)
    left_pipes = [(9, 6, 17), (11, 5, 17), (13, 6, 17)]
    # Center V-cathedral pipes (x=17..30)
    center_pipes = [
        (17, 7, 17), (19, 8, 17), (21, 9, 17),
        (23, 6, 17), (25, 9, 17), (27, 8, 17), (29, 7, 17),
    ]
    # Right tower pipes (x=33..38)
    right_pipes = [(33, 6, 17), (35, 5, 17), (37, 6, 17)]
    for px, py0, py1 in left_pipes + center_pipes + right_pipes:
        cv.vline(px, py0, py1, c("yellow", 4))
        cv.vline(px + 1, py0, py1, c("yellow", 2))
        cv.dot(px, py0 + 1, c("cream", 6))          # specular glint near pipe crown
        # Dark Gothic labium mouth notch aligned in decorative curve
        mouth_y = 15 if px in (11, 23, 35) else 16
        cv.dot(px, mouth_y, c("darkwood", 0))
        cv.dot(px + 1, mouth_y, c("orange", 2))
    # Carved walnut pipe-rail band across pipe feet (y=17)
    cv.hline(8, 39, 17, c("wood", 3))

    # Clear 3/4 Console Top Lid & Side Cheek Ledges (x=5..42, y=18..24 -> 38x7 clear 3/4 top!)
    cv.rect(5, 18, 42, 24, c("darkwood", 3))
    cv.hline(6, 41, 18, c("cedar", 4))
    cv.hline(5, 42, 19, c("wood", 4))
    cv.vline(5, 19, 24, c("wood", 5))
    cv.vline(42, 19, 24, c("darkwood", 0))
    cv.clear(5, 18)
    cv.clear(42, 18)
    # Gold inlay border & woodgrain sheen on 3/4 console top
    cv.rect(7, 20, 40, 23, c("wood", 3))
    cv.hline(8, 39, 20, c("yellow", 3))
    cv.hline(8, 39, 23, c("darkwood", 2))

    # Lit 3-Branch Brass Candelabra standing on Left Console Cheek (cx=10, base_y=21)
    cv.hline(8, 12, 21, c("yellow", 2))
    cv.hline(9, 11, 20, c("yellow", 4))
    cv.vline(10, 16, 19, c("yellow", 4))
    cv.hline(7, 13, 17, c("yellow", 3))
    cv.dot(7, 16, c("yellow", 4))
    cv.dot(13, 16, c("yellow", 3))
    draw_candle_flame(cv, 7, 14, wax_h=2)
    draw_candle_flame(cv, 10, 13, wax_h=3)
    draw_candle_flame(cv, 13, 14, wax_h=2)

    # Open Cream Sheet-Music Desk in Center (x=18..29, y=17..23 — ZERO letters, staff dots only!)
    cv.rect(18, 17, 29, 23, c("darkwood", 1))
    # Left & right open parchment pages
    cv.rect(19, 18, 23, 22, c("cream", 6))
    cv.rect(24, 18, 28, 22, c("cream", 5))
    cv.vline(23, 18, 22, c("cream", 3))  # center spine crease
    # Tiny non-letter musical stave dashes & crimson rubric dot
    cv.dot(20, 19, c("red", 3))
    for sx in (21, 22, 25, 27):
        cv.dot(sx, 19, c("concrete", 2))
        cv.dot(sx, 21, c("concrete", 2))
    cv.hline(18, 29, 23, c("yellow", 3))  # brass music ledge lip

    # Projecting 3/4 Double-Manual Harpsichord Keyboard Bed (x=5..42, y=24..30 -> 7px 3/4 shelf!)
    cv.rect(5, 24, 42, 30, c("darkwood", 2))
    # Walnut cheek blocks with ivory stop-knobs on left & right (x=5..9 and x=38..42)
    cv.rect(5, 24, 9, 30, c("wood", 3))
    cv.vline(5, 24, 29, c("wood", 5))
    cv.rect(38, 24, 42, 30, c("darkwood", 1))
    for sy in (25, 27):
        cv.dot(7, sy, c("cream", 6))
        cv.dot(8, sy + 1, c("cream", 5))
        cv.dot(39, sy, c("cream", 5))
        cv.dot(40, sy + 1, c("cream", 4))

    # Upper Manual Keys (x=10..37, y=25..26) & Lower Manual Keys (x=10..37, y=27..29)
    cv.rect(10, 25, 37, 26, c("cream", 5))
    cv.rect(10, 27, 37, 29, c("white", 6))
    cv.hline(10, 37, 29, c("cream", 4))
    for kx in range(10, 38):
        # Vertical subtle key dividers on front lip
        if kx % 2 == 1:
            cv.dot(kx, 29, c("cream", 3))
        # Black/darkwood accidentals in classic 2+3 musical grouping
        note = (kx - 10) % 7
        if note in (1, 2, 4, 5, 6) and kx < 37:
            cv.dot(kx, 25, c("darkwood", 0))
            cv.vline(kx, 27, 28, c("darkwood", 0))
    # Front rail molding under keyboard (y=30)
    cv.hline(5, 42, 30, c("darkwood", 0))
    cv.hline(6, 41, 30, c("yellow", 2))

    # Console Lower Gothic Paneled Case, Turned Legs & Brass Pedals (x=6..41, y=31..42)
    cv.rect(9, 31, 38, 40, c("darkwood", 1))
    # Gothic pointed panels on lower case
    for gx in (11, 17, 29, 34):
        cv.rect(gx, 32, gx + 3, 38, c("darkwood", 2))
        cv.vline(gx, 32, 38, c("wood", 3))
    # Brass swell/expression foot pedals in center recess (x=21..26, y=37..40)
    cv.rect(20, 36, 27, 40, c("darkwood", 0))
    for pdx in (21, 23, 25):
        cv.vline(pdx, 38, 40, c("yellow", 4))
    # Outer turned walnut console legs (x=6..8 and x=39..41, y=31..42)
    for lx in (6, 39):
        cv.rect(lx, 31, lx + 2, 42, c("darkwood", 1))
        cv.vline(lx, 31, 41, c("wood", 4 if lx == 6 else 3))
        cv.hline(lx, lx + 2, 35, c("wood", 5 if lx == 6 else 4))
        cv.hline(lx, lx + 2, 42, c("darkwood", 0))

    # Matching 3/4 Tufted Crimson Velvet Organ Bench in Front (x=14..33, y=35..45)
    # Clear 3/4 Cushion Top Plane (x=14..33, y=35..39 -> 20x5 3/4 bench top!)
    cv.rect(14, 35, 33, 39, c("maple", 2))
    cv.hline(15, 32, 35, c("red", 3))
    cv.vline(14, 36, 38, c("red", 2))
    cv.vline(33, 36, 38, c("maple", 0))
    cv.clear(14, 35)
    cv.clear(33, 35)
    # Tufted velvet buttons & gold corner studs
    for bx in (18, 23, 28):
        cv.dot(bx, 37, c("maple", 0))
        cv.dot(bx - 1, 36, c("red", 3))
    cv.dot(15, 38, c("yellow", 3))
    cv.dot(32, 38, c("yellow", 2))
    # Carved walnut bench apron & 4 legs (y=40..45)
    cv.rect(14, 40, 33, 41, c("darkwood", 2))
    cv.hline(14, 33, 40, c("wood", 4))
    # Bench front & rear legs
    cv.rect(14, 41, 16, 45, c("darkwood", 1))
    cv.vline(14, 41, 44, c("wood", 4))
    cv.rect(31, 41, 33, 45, c("darkwood", 0))
    cv.vline(31, 41, 44, c("wood", 3))
    # Inner rear legs peeking slightly behind
    cv.vline(18, 42, 43, c("darkwood", 0))
    cv.vline(29, 42, 43, c("darkwood", 0))

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("gm-ogv2-vampire-banquet-table.png", (64, 32), build_vampire_banquet_table),
        ("gm-ogv2-canopy-coffin-bed.png", (48, 48), build_canopy_coffin_bed),
        ("gm-ogv2-gargoyle-fireplace.png", (48, 48), build_gargoyle_fireplace),
        ("gm-ogv2-grandfather-pendulum-clock.png", (32, 48), build_grandfather_pendulum_clock),
        ("gm-ogv2-cursed-armor-halberd.png", (32, 48), build_cursed_armor_halberd),
        ("gm-ogv2-harpsichord-candelabra.png", (48, 48), build_harpsichord_candelabra),
    ]

    failed = False
    for filename, expected_size, fn in builders:
        cv = fn()
        assert (cv.w, cv.h) == expected_size, f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
        out_path = OUT_DIR / filename
        cv.im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({rep.errors})"
        print(
            f"{filename:40s} | {rep.width}x{rep.height} | opaque={rep.opaque_pixels:4d} "
            f"| colors={rep.unique_colors:2d} | pv={rep.palette_violations} "
            f"| av={rep.alpha_violations} | pure_black={rep.pure_black_pixels} "
            f"| sha256={rep.pixel_sha256} | {status}"
        )
        if not rep.ok:
            failed = True

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
