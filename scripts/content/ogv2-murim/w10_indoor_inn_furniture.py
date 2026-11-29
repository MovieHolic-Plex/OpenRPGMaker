#!/usr/bin/env python3
"""Worker MU-10: Murim Indoor Inn, Bedroom, Kitchen & Lantern Furniture (6 sprites, 1-pass).

Generates 6 authentic 3/4 top-down Murim / Jianghu indoor objects in
`tiledata/murim-ogv2-bundle/pieces/`, strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (pv=0, av=0, pure_black=0, zero ASCII letters):
  1. mu-in-canopy-bed.png            (32x48) - Carved Rosewood Alcove Canopy Bed
  2. mu-in-inn-counter.png           (48x48) - Jianghu Innkeeper Counter & Wine Shelf
  3. mu-in-eight-immortals-table.png (32x32) - Square Eight-Immortals Dining Table & Stools
  4. mu-in-wok-hearth.png            (48x32) - Inn Kitchen Brick Wok Stove & Bamboo Steamers
  5. mu-in-treasure-chest.png        (32x32) - Martial Sect Lacquered Treasure Chest
  6. mu-in-palace-lantern.png        (16x48) - Tall Rosewood Palace Lantern Stand
"""
from __future__ import annotations

import json
import math
import sys
import shutil
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/murim-ogv2-bundle/pieces"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


class PaletteBank:
    """Typed accessor for `fable-city.json` ramps (guarantees zero #000000 and pv=0)."""

    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            self.ramps[name] = [
                (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
                for h in hex_list
            ]

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    """Integer-grid RGBA pixel canvas with strictly binary alpha (0 or 255)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [[TRANSPARENT for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        self.rect(x, y0, x, y1, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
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
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px[y][x] = col

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = [p for row in self.px for p in row]
        im.putdata(flat)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. mu-in-canopy-bed.png (32x48)
#    Carved Rosewood Alcove Canopy Bed (조각 목조 침상 가자상)
# ---------------------------------------------------------------------------
def build_canopy_bed(pal: PaletteBank) -> Canvas:
    cv = Canvas(32, 48)
    shadow = pal.c("ink", 0)

    # Opaque ground contact shadow (slightly shifted down-right for top-left light)
    cv.rect(3, 42, 29, 44, shadow)
    cv.hline(4, 30, 45, shadow)
    cv.rect(8, 45, 25, 46, shadow)

    # --- Upper Tester Canopy Roof (3/4 Top Lattice Plane, y=2..12) ---
    cv.hline(3, 28, 2, pal.c("darkwood", 0))
    cv.rect(2, 3, 29, 12, pal.c("darkwood", 0))

    # Outer mitered rosewood roof frame (y=3..9)
    cv.hline(4, 27, 3, pal.c("wood", 4))
    cv.vline(3, 3, 9, pal.c("wood", 4))
    cv.vline(4, 4, 8, pal.c("darkwood", 4))
    cv.vline(27, 4, 8, pal.c("darkwood", 3))
    cv.vline(28, 3, 9, pal.c("darkwood", 2))

    # Recessed crimson silk dust-canopy & carved wooden lattice grid (x=5..26, y=4..8)
    for y in range(4, 9):
        for x in range(5, 27):
            silk = pal.c("red", 2 if (x + y) < 22 else 1)
            cv.set(x, y, silk)
    for ly in (5, 7):
        cv.hline(5, 26, ly, pal.c("wood", 3))
    for lx in (8, 12, 16, 19, 23):
        cv.vline(lx, 4, 8, pal.c("wood", 4 if lx < 18 else 3))
        cv.set(lx, 5, pal.c("cedar", 4))
        cv.set(lx, 7, pal.c("cedar", 3))

    # Gleaming front cornice molding of 3/4 tester canopy (y=9)
    cv.hline(3, 19, 9, pal.c("cedar", 5))
    cv.hline(20, 28, 9, pal.c("wood", 5))

    # Carved openwork rosewood valance frieze (미자, y=10..12)
    cv.rect(3, 10, 28, 12, pal.c("darkwood", 1))
    for fx in range(4, 28, 3):
        cv.set(fx, 10, pal.c("wood", 4))
        cv.set(fx + 1, 11, pal.c("wood", 3))
    # Three gilt brass auspicious cloud medallions on frieze
    for mx in (8, 15, 22):
        cv.rect(mx, 10, mx + 1, 11, pal.c("yellow", 4))
        cv.set(mx, 10, pal.c("yellow", 5))

    # Scalloped crimson/pink silk canopy valance & golden pearl fringe (y=13..14)
    for x in range(4, 28):
        cv.set(x, 13, pal.c("pink", 3) if x % 4 == 0 else pal.c("red", 3))
        if x % 2 == 0:
            cv.set(x, 14, pal.c("yellow", 5 if x < 18 else 4))
        else:
            cv.set(x, 14, pal.c("red", 2))

    # --- Recessed Back Alcove Headboard & Side Lattice Panels (x=4..27, y=15..20) ---
    cv.rect(4, 15, 27, 20, pal.c("darkwood", 1))
    cv.rect(6, 15, 25, 19, pal.c("darkwood", 2))
    for px0, px1 in ((7, 12), (19, 24)):
        cv.frame(px0, 16, px1, 18, pal.c("wood", 3))
    # Central gilt longevity roundel on headboard
    cv.rect(14, 15, 17, 18, pal.c("wood", 4))
    cv.rect(15, 16, 16, 17, pal.c("yellow", 4))
    cv.set(15, 16, pal.c("yellow", 5))

    # --- 3/4 Sleeping Platform: Woven Mat, White Bolster & Embroidered Quilt (y=19..36) ---
    # Woven rattan/straw mattress sheet visible at upper bed (x=4..27, y=19..25)
    for y in range(19, 26):
        for x in range(4, 28):
            tone = 5 if (x + y) % 2 == 0 else 4
            if x > 22:
                tone -= 1
            cv.set(x, y, pal.c("straw", tone))

    # Plump Snowy White Silk Bolster Pillow (옥침/비단 베개, x=9..22, y=18..22)
    cv.hline(9, 22, 23, pal.c("straw", 2))  # pillow contact shadow
    cv.rect(9, 18, 22, 22, pal.c("white", 4))
    cv.hline(10, 21, 18, pal.c("white", 5))
    cv.hline(10, 20, 19, pal.c("white", 6))
    cv.hline(10, 21, 20, pal.c("white", 5))
    cv.hline(10, 21, 22, pal.c("white", 2))
    # Crimson & gold brocade bolster end-caps
    for ex in (9, 22):
        cv.vline(ex, 19, 21, pal.c("red", 3))
        cv.set(ex, 20, pal.c("yellow", 5))
    cv.vline(10, 19, 21, pal.c("pink", 4))
    cv.vline(21, 19, 21, pal.c("pink", 3))

    # Crisp folded white silk top-sheet turnover (y=24..25)
    cv.hline(5, 26, 24, pal.c("white", 6))
    cv.hline(5, 26, 25, pal.c("kinari", 4))

    # Embroidered Jade-Teal & Crimson Silk Quilt (금수 비단 이불, x=4..27, y=26..36)
    # Outer crimson brocade border
    cv.rect(4, 26, 27, 36, pal.c("red", 2))
    cv.hline(5, 25, 26, pal.c("red", 4))
    cv.hline(5, 26, 35, pal.c("red", 3))
    cv.hline(5, 26, 36, pal.c("maple", 1))
    # Rich jade-teal silk center field (x=7..24, y=27..34)
    for y in range(27, 35):
        for x in range(7, 25):
            if x < 14 and y < 31:
                col = pal.c("teal", 4)
            elif x > 21 or y == 34:
                col = pal.c("teal", 2)
            else:
                col = pal.c("teal", 3)
            # Subtle quilted diagonal/vertical stitch texture
            if (x - 7) % 6 == 0 and y % 2 == 1:
                col = pal.c("teal", 2 if x >= 14 else 3)
            cv.set(x, y, col)
    cv.hline(8, 17, 27, pal.c("teal", 5))  # silk sheen on top fold

    # Auspicious gold & pink peony embroidery motifs on teal quilt
    for qx, qy in ((10, 29), (16, 30), (21, 29), (13, 32), (19, 32)):
        cv.set(qx, qy, pal.c("yellow", 5))
        cv.set(qx + 1, qy, pal.c("pink", 4))
        cv.set(qx, qy + 1, pal.c("red", 4))
        cv.set(qx - 1, qy, pal.c("teal", 5))

    # --- Parted Red & Pink Silk Bed Curtains Tied with Golden Tassels (y=14..36) ---
    for y in range(14, 37):
        if y <= 26:
            t = (y - 14) / 12.0
            lw = int(round(12 - 4.5 * t))  # x=4..lw (12 -> 7)
            rw = int(round(19 + 4.5 * t))  # x=rw..27 (19 -> 24)
        else:
            t = (y - 26) / 10.0
            lw = int(round(7 + 1.5 * t))   # gentle flare below tieback (7 -> 9)
            rw = int(round(24 - 1.5 * t))  # (24 -> 22)

        # Left silk drape (x=4..lw)
        for x in range(4, lw + 1):
            if x == 4:
                col = pal.c("red", 2)
            elif x == 5:
                col = pal.c("pink", 4 if y < 25 else 3)
            elif x == lw:
                col = pal.c("maple", 1)
            elif (x + y // 3) % 2 == 0:
                col = pal.c("red", 4)
            else:
                col = pal.c("red", 3)
            cv.set(x, y, col)

        # Right silk drape (x=rw..27)
        for x in range(rw, 28):
            if x == rw:
                col = pal.c("pink", 3 if y < 25 else 2)
            elif x == 27:
                col = pal.c("maple", 1)
            elif (x + y // 3) % 2 == 0:
                col = pal.c("red", 3)
            else:
                col = pal.c("red", 2)
            cv.set(x, y, col)

    # Golden silk tieback cords & dangling golden tassels (y=26..32)
    cv.hline(4, 8, 26, pal.c("yellow", 5))
    cv.hline(4, 7, 27, pal.c("orange", 3))
    cv.vline(7, 28, 31, pal.c("yellow", 5))
    cv.vline(8, 29, 32, pal.c("yellow", 4))
    cv.set(7, 32, pal.c("orange", 3))

    cv.hline(23, 27, 26, pal.c("yellow", 5))
    cv.hline(24, 27, 27, pal.c("orange", 3))
    cv.vline(24, 28, 31, pal.c("yellow", 5))
    cv.vline(23, 29, 32, pal.c("yellow", 4))
    cv.set(24, 32, pal.c("orange", 3))

    # --- Four Tall Carved Rosewood Corner Posts (x=2..3 and x=28..29, y=10..44) ---
    cv.vline(2, 10, 44, pal.c("darkwood", 0))
    cv.vline(3, 10, 43, pal.c("wood", 4))
    cv.vline(28, 10, 43, pal.c("wood", 3))
    cv.vline(29, 10, 44, pal.c("darkwood", 0))

    # --- Carved Rosewood Front Bed Apron, Cabriole Feet & Low Step-Bench (y=37..45) ---
    cv.hline(3, 28, 37, pal.c("cedar", 5))  # bright front bedrail bevel
    cv.rect(3, 38, 28, 41, pal.c("darkwood", 2))
    cv.hline(3, 28, 41, pal.c("darkwood", 0))
    # Carved scroll panels & brass center plate on bedrail
    cv.frame(5, 38, 11, 40, pal.c("wood", 3))
    cv.frame(20, 38, 26, 40, pal.c("wood", 3))
    cv.rect(14, 38, 17, 39, pal.c("yellow", 4))
    cv.set(15, 38, pal.c("yellow", 5))

    # Heavy corner cabriole legs with brass foot shoes
    cv.rect(2, 41, 4, 44, pal.c("darkwood", 1))
    cv.set(3, 42, pal.c("wood", 3))
    cv.hline(2, 4, 44, pal.c("yellow", 3))

    cv.rect(27, 41, 29, 44, pal.c("darkwood", 1))
    cv.set(28, 42, pal.c("wood", 2))
    cv.hline(27, 29, 44, pal.c("yellow", 3))

    # Low Carved Footstep Stool (답기, x=8..23, y=41..45) in front of bed
    cv.rect(8, 41, 23, 45, pal.c("darkwood", 0))
    cv.hline(9, 22, 41, pal.c("cedar", 5))  # 3/4 step top plane
    cv.hline(9, 22, 42, pal.c("cedar", 4))
    cv.hline(9, 22, 43, pal.c("wood", 3))
    cv.rect(11, 44, 20, 45, shadow)  # open arch under step-stool
    cv.rect(8, 44, 10, 45, pal.c("darkwood", 2))
    cv.rect(21, 44, 23, 45, pal.c("darkwood", 2))

    return cv


# ---------------------------------------------------------------------------
# 2. mu-in-inn-counter.png (48x48)
#    Jianghu Innkeeper Counter & Wine Shelf (객잔 장궤 술선반)
# ---------------------------------------------------------------------------
def _draw_wine_jar(cv: Canvas, pal: PaletteBank, x0: int, y0: int) -> None:
    """Draw a 5x8 Shaoxing clay wine jar sealed with ruffled red cloth (소흥주 술독)."""
    # Plump glazed brown earthenware body (x0..x0+4, y0+2..y0+7)
    cv.rect(x0 + 1, y0 + 2, x0 + 3, y0 + 7, pal.c("cha", 3))
    cv.rect(x0, y0 + 3, x0 + 4, y0 + 6, pal.c("cha", 3))
    cv.vline(x0, y0 + 4, x0 + 0 if False else y0 + 6, pal.c("wood", 2))
    cv.vline(x0 + 1, y0 + 3, y0 + 6, pal.c("cha", 5))  # left warm clay highlight
    cv.set(x0 + 1, y0 + 4, pal.c("cedar", 5))           # glaze specular glint
    cv.vline(x0 + 4, y0 + 3, y0 + 6, pal.c("darkwood", 1))
    cv.hline(x0 + 1, x0 + 3, y0 + 7, pal.c("darkwood", 0))

    # Red diamond wine label on belly (zero letters, pure geometric diamond)
    cv.set(x0 + 2, y0 + 4, pal.c("red", 4))
    cv.set(x0 + 2, y0 + 5, pal.c("yellow", 5))
    cv.set(x0 + 3, y0 + 5, pal.c("red", 3))

    # Ruffled crimson cloth seal & hemp tie around neck (y0..y0+2)
    cv.hline(x0 + 1, x0 + 3, y0, pal.c("red", 4))
    cv.set(x0 + 1, y0, pal.c("red", 5))
    cv.hline(x0, x0 + 4, y0 + 1, pal.c("red", 3))
    cv.set(x0 + 4, y0 + 1, pal.c("red", 2))
    cv.hline(x0 + 1, x0 + 3, y0 + 2, pal.c("straw", 5))  # hemp twine tie


def build_inn_counter(pal: PaletteBank) -> Canvas:
    cv = Canvas(48, 48)
    shadow = pal.c("ink", 0)

    # Opaque ground contact shadow
    cv.rect(3, 43, 45, 45, shadow)
    cv.hline(4, 46, 46, shadow)

    # --- Tall Back Wine & Liquor Shelf Unit (주류가, x=5..43, y=3..30) ---
    cv.rect(5, 3, 43, 30, pal.c("darkwood", 0))

    # 3/4 Top Shelf Crown Plane (y=4..7)
    cv.rect(6, 4, 42, 6, pal.c("wood", 3))
    cv.hline(6, 38, 4, pal.c("cedar", 4))
    cv.hline(6, 42, 7, pal.c("cedar", 5))  # bright front cornice bevel

    # Top-of-cabinet props: extra wine jar, golden gourd flask & celadon jug (y=1..6)
    # Small sealed wine jar on top-left (x=8..12, y=1..6)
    cv.rect(8, 3, 12, 6, pal.c("cha", 3))
    cv.vline(9, 3, 5, pal.c("cha", 5))
    cv.hline(9, 11, 1, pal.c("red", 4))
    cv.hline(8, 12, 2, pal.c("red", 3))
    # Double-bulb golden calabash wine gourd (호리병, x=15..18, y=1..6)
    cv.rect(16, 1, 17, 2, pal.c("yellow", 4))
    cv.set(16, 1, pal.c("yellow", 5))
    cv.hline(16, 17, 3, pal.c("red", 3))  # crimson waist ribbon
    cv.rect(15, 4, 18, 6, pal.c("yellow", 4))
    cv.set(16, 4, pal.c("yellow", 5))
    cv.set(18, 5, pal.c("orange", 2))
    # Bamboo-wrapped wine warmer & extra jar on top-right (x=34..40, y=1..6)
    cv.rect(35, 2, 39, 6, pal.c("straw", 3))
    cv.vline(36, 2, 5, pal.c("straw", 5))
    cv.hline(36, 38, 1, pal.c("red", 4))

    # Dark wood shelf interior & sturdy cedar dividers (y=8..29)
    cv.rect(6, 8, 42, 29, pal.c("darkwood", 1))
    for vx in (6, 18, 30, 42):
        cv.vline(vx, 8, 29, pal.c("wood", 3 if vx < 42 else 2))
    # Middle horizontal shelf plank (y=17..18)
    cv.hline(6, 42, 17, pal.c("cedar", 5))
    cv.hline(6, 42, 18, pal.c("wood", 2))

    # Upper Shelf Stock (y=9..16): 4 Shaoxing wine jars + 3 porcelain liquor flasks
    _draw_wine_jar(cv, pal, 8, 9)
    _draw_wine_jar(cv, pal, 13, 9)
    _draw_wine_jar(cv, pal, 20, 9)
    _draw_wine_jar(cv, pal, 25, 9)

    # Blue-and-white & celadon liquor flasks in right bay (x=32..40, y=10..16)
    for fx, glaze in ((32, "white"), (36, "teal"), (39, "white")):
        cv.rect(fx, 12, fx + 2, 16, pal.c(glaze, 4))
        cv.vline(fx, 12, 15, pal.c(glaze, 5))
        cv.set(fx + 1, 10, pal.c("red", 4))  # red stopper
        cv.set(fx + 1, 11, pal.c(glaze, 5))
        if glaze == "white":
            cv.hline(fx, fx + 2, 14, pal.c("blue", 3))

    # Lower Shelf Stock (y=19..27): 5 plump red-cloth-sealed wine jars
    _draw_wine_jar(cv, pal, 10, 19)
    _draw_wine_jar(cv, pal, 20, 19)
    _draw_wine_jar(cv, pal, 25, 19)
    _draw_wine_jar(cv, pal, 32, 19)
    _draw_wine_jar(cv, pal, 37, 19)

    # --- L-Shaped Jianghu Innkeeper Counter (장궤대, x=2..45, y=23..44) ---
    # Left return L-wing (x=2..13, y=23..36) + Main front counter (x=2..45, y=29..44)
    cv.rect(2, 23, 13, 36, pal.c("darkwood", 0))
    cv.rect(2, 29, 45, 44, pal.c("darkwood", 0))

    # Raised wooden outer customer rail along left L-wing (x=2..13, y=23..24 & x=2..3, y=23..35)
    cv.hline(3, 12, 23, pal.c("cedar", 5))
    cv.hline(3, 12, 24, pal.c("wood", 3))
    cv.vline(3, 23, 35, pal.c("cedar", 5))

    # 3/4 Polished Cedar Countertop (left wing x=4..12, y=25..29 + main span x=4..44, y=29..35)
    for y in range(25, 30):
        for x in range(4, 13):
            cv.set(x, y, pal.c("cedar", 5 if x < 9 else 4))
    for y in range(29, 36):
        for x in range(4, 45):
            tone = 5 if (x < 24 and y < 33) else (4 if y < 35 else 3)
            if y in (31, 34):
                col = pal.c("cedar", max(2, tone - 1))
            else:
                col = pal.c("cedar", tone)
            cv.set(x, y, col)

    # Gleaming front bullnose lip of 3/4 counter (y=36)
    cv.hline(3, 44, 36, pal.c("cedar", 6))
    cv.hline(3, 44, 37, pal.c("darkwood", 1))

    # --- Countertop Props ---
    # Prop 1 (L-wing): Wine sampling bowls + string of brass coins (엽전 꾸러미, x=5..11, y=25..33)
    cv.rect(6, 26, 8, 28, pal.c("white", 5))
    cv.set(7, 26, pal.c("orange", 4))  # amber wine inside bowl
    cv.hline(6, 8, 28, pal.c("blue", 3))
    cv.rect(9, 28, 11, 30, pal.c("white", 5))
    cv.set(10, 28, pal.c("orange", 4))
    # Tied string of brass copper cash coins
    for cx_p, cy_p in ((5, 31), (6, 32), (7, 32), (8, 33), (9, 33)):
        cv.set(cx_p, cy_p, pal.c("yellow", 5 if cx_p % 2 == 1 else 4))
    cv.set(5, 32, pal.c("red", 3))  # red coin string knot

    # Prop 2 (Center-Left): Classic Brass-Bead Abacus (산판/주판, x=14..24, y=30..35)
    cv.rect(14, 30, 24, 35, pal.c("darkwood", 0))
    cv.frame(14, 30, 24, 35, pal.c("darkwood", 2))
    cv.hline(15, 23, 32, pal.c("wood", 4))  # abacus reckoning beam
    for bx in range(15, 24):
        # Upper heaven beads
        cv.set(bx, 31, pal.c("yellow", 5 if bx % 2 == 1 else 3))
        # Lower earth beads (varied active positions)
        if bx % 3 == 0:
            cv.set(bx, 33, pal.c("yellow", 5))
            cv.set(bx, 34, pal.c("orange", 3))
        elif bx % 3 == 1:
            cv.set(bx, 33, pal.c("yellow", 4))
            cv.set(bx, 34, pal.c("yellow", 5))
        else:
            cv.set(bx, 34, pal.c("yellow", 4))

    # Prop 3 (Center-Right): Stitched Inn Ledger Book (객잔 장부, x=26..35, y=30..35)
    cv.hline(27, 35, 35, pal.c("wood", 2))  # contact shadow on counter
    # Open white paper left leaf + stitched navy cover spine on right
    cv.rect(26, 30, 32, 34, pal.c("white", 5))
    cv.hline(26, 31, 30, pal.c("white", 6))
    # Vertical ledger column lines & red cinnabar seal stamp (zero letters!)
    cv.vline(28, 31, 33, pal.c("stone", 4))
    cv.vline(30, 31, 33, pal.c("stone", 4))
    cv.set(27, 33, pal.c("red", 4))  # cinnabar chop mark
    # Traditional Chinese stab-stitched navy spine (선장본)
    cv.rect(33, 30, 35, 34, pal.c("navy", 2))
    cv.vline(34, 30, 34, pal.c("navy", 4))
    cv.set(34, 31, pal.c("white", 5))
    cv.set(34, 33, pal.c("white", 5))

    # Prop 4 (Right): Slate Inkstone & Bamboo Calligraphy Brush (벼루와 붓, x=37..43, y=29..34)
    cv.rect(37, 31, 40, 34, pal.c("kuro", 2))
    cv.rect(38, 32, 39, 33, pal.c("kuro", 0))  # wet ink pool
    cv.set(37, 31, pal.c("kuro", 4))
    # Bamboo brush resting diagonally
    cv.line(41, 34, 43, 29, pal.c("straw", 5))
    cv.set(41, 34, pal.c("white", 6))
    cv.set(40, 34, pal.c("kuro", 0))  # ink-dipped brush tip

    # --- Carved Rosewood Front Counter Panels (y=38..43) ---
    cv.rect(3, 38, 44, 43, pal.c("darkwood", 2))
    for px0, px1 in ((5, 12), (15, 22), (25, 32), (35, 42)):
        cv.rect(px0, 39, px1, 42, pal.c("wood", 2))
        cv.hline(px0, px1, 39, pal.c("wood", 1))
        cv.hline(px0, px1, 42, pal.c("wood", 4))
        # Auspicious diamond lattice center accent
        mid = (px0 + px1) // 2
        cv.rect(mid, 40, mid + 1, 41, pal.c("wood", 4))
    # Brass corner brackets on counter front
    for kx in (3, 13, 23, 33, 43):
        cv.set(kx, 38, pal.c("yellow", 4))
        cv.set(kx, 43, pal.c("yellow", 3))

    return cv


# ---------------------------------------------------------------------------
# 3. mu-in-eight-immortals-table.png (32x32)
#    Square Eight-Immortals Dining Table & Stools (팔선탁 식탁 세트)
# ---------------------------------------------------------------------------
def build_eight_immortals_table(pal: PaletteBank) -> Canvas:
    cv = Canvas(32, 32)
    shadow = pal.c("ink", 0)

    # Opaque ground contact shadows under table & tucked stools
    cv.rect(6, 25, 26, 28, shadow)
    cv.hline(7, 27, 29, shadow)
    cv.rect(2, 23, 6, 25, shadow)
    cv.rect(25, 23, 30, 25, shadow)

    # --- Tucked Wooden Tavern Stools on Left & Right (방등, y=13..24) ---
    # Left Stool (x=1..6, y=13..24)
    cv.rect(1, 13, 6, 17, pal.c("darkwood", 0))
    cv.hline(2, 5, 14, pal.c("cedar", 5))  # 3/4 stool top plane
    cv.hline(2, 5, 15, pal.c("cedar", 4))
    cv.hline(2, 5, 16, pal.c("cedar", 6))  # stool front bevel
    cv.vline(1, 18, 24, pal.c("darkwood", 0))
    cv.vline(2, 18, 24, pal.c("wood", 4))
    cv.vline(5, 18, 23, pal.c("wood", 2))
    cv.hline(2, 5, 21, pal.c("wood", 3))   # stretcher bar

    # Right Stool (x=25..30, y=13..24)
    cv.rect(25, 13, 30, 17, pal.c("darkwood", 0))
    cv.hline(26, 29, 14, pal.c("cedar", 4))
    cv.hline(26, 29, 15, pal.c("cedar", 3))
    cv.hline(26, 29, 16, pal.c("cedar", 5))
    cv.vline(26, 18, 23, pal.c("wood", 2))
    cv.vline(29, 18, 24, pal.c("wood", 3))
    cv.vline(30, 18, 24, pal.c("darkwood", 0))
    cv.hline(26, 29, 21, pal.c("wood", 2))

    # Back Table Legs glimpsed in shadow for 3/4 depth (x=8..9 and x=22..23, y=22..25)
    cv.rect(8, 22, 9, 25, pal.c("darkwood", 1))
    cv.rect(22, 22, 23, 25, pal.c("darkwood", 1))

    # --- Square Eight-Immortals Table (팔선탁, x=5..26, y=6..28) ---
    cv.hline(6, 25, 6, pal.c("darkwood", 0))
    cv.rect(5, 7, 26, 19, pal.c("darkwood", 0))

    # Broad 3/4 Square Tabletop (x=6..25, y=7..17, 20x11 top plane!)
    # Outer mitered rosewood/cedar frame
    cv.rect(6, 7, 25, 16, pal.c("wood", 4))
    cv.hline(6, 23, 7, pal.c("cedar", 5))
    cv.vline(6, 7, 16, pal.c("cedar", 5))
    cv.vline(25, 8, 16, pal.c("wood", 3))

    # Floating center cedar panel (x=8..23, y=9..15)
    for y in range(9, 16):
        for x in range(8, 24):
            tone = 4 if (x < 17 and y < 13) else 3
            if y in (11, 14) and (x + y) % 3 == 0:
                col = pal.c("wood", 4)
            else:
                col = pal.c("cedar", tone)
            cv.set(x, y, col)

    # Crisp 3/4 front tabletop bevel & shadow seam (y=17..19)
    cv.hline(6, 25, 17, pal.c("cedar", 6))
    cv.hline(6, 25, 18, pal.c("wood", 3))
    cv.hline(6, 25, 19, pal.c("darkwood", 0))

    # Carved Recessed Waist & Openwork Fretwork Apron (속요 아판, y=20..22)
    cv.hline(7, 24, 20, pal.c("darkwood", 1))
    for x in range(8, 24):
        cv.set(x, 21, pal.c("wood", 4) if x % 2 == 0 else pal.c("darkwood", 1))
    cv.rect(15, 20, 16, 21, pal.c("yellow", 4))  # gilt auspicious center badge
    cv.hline(7, 24, 22, pal.c("wood", 2))
    # Corner cloud brackets (아각)
    cv.set(8, 23, pal.c("wood", 3))
    cv.set(23, 23, pal.c("wood", 3))

    # Front Square Rosewood Legs with Horse-Hoof Feet (마제족, y=20..28)
    cv.vline(5, 20, 28, pal.c("darkwood", 0))
    cv.vline(6, 20, 28, pal.c("wood", 4))
    cv.vline(7, 20, 28, pal.c("wood", 2))
    cv.hline(6, 8, 27, pal.c("wood", 4))
    cv.hline(6, 8, 28, pal.c("darkwood", 0))

    cv.vline(24, 20, 28, pal.c("wood", 3))
    cv.vline(25, 20, 28, pal.c("darkwood", 2))
    cv.vline(26, 20, 28, pal.c("darkwood", 0))
    cv.hline(23, 25, 27, pal.c("wood", 3))
    cv.hline(23, 25, 28, pal.c("darkwood", 0))

    # --- Jianghu Feast on Tabletop ---
    # 1. Blue-and-White Porcelain Wine Pot (청화백자 주전자, x=8..14, y=4..11)
    cv.hline(9, 13, 12, pal.c("wood", 2))  # contact shadow
    cv.rect(9, 6, 13, 11, pal.c("white", 5))
    cv.vline(9, 7, 10, pal.c("white", 6))
    cv.vline(13, 7, 11, pal.c("white", 3))
    # Cobalt blue floral band
    cv.hline(9, 13, 8, pal.c("blue", 3))
    cv.set(10, 9, pal.c("blue", 4))
    cv.set(12, 9, pal.c("blue", 2))
    # Spout (left), arched handle (right) & domed lid with red cord
    cv.set(8, 7, pal.c("white", 6))
    cv.set(8, 8, pal.c("blue", 3))
    cv.vline(14, 7, 9, pal.c("white", 4))
    cv.hline(10, 12, 5, pal.c("blue", 4))
    cv.set(11, 4, pal.c("red", 4))

    # 2. Three Porcelain Wine Cups (술잔)
    for cx_p, cy_p in ((8, 13), (12, 14), (20, 8)):
        cv.rect(cx_p, cy_p, cx_p + 2, cy_p + 1, pal.c("white", 6))
        cv.hline(cx_p, cx_p + 2, cy_p + 1, pal.c("blue", 3))
        cv.set(cx_p + 1, cy_p, pal.c("teal", 5))  # clear liquor gleam

    # 3. Glazed Platter of Braised Dongpo Meat (홍소육 접시, x=16..23, y=10..15) + Chopsticks
    cv.hline(17, 22, 15, pal.c("wood", 2))
    cv.rect(16, 11, 23, 14, pal.c("white", 5))
    cv.hline(16, 23, 14, pal.c("blue", 3))
    # Glossy braised meat chunks + chopped green scallion garnish
    cv.rect(17, 11, 22, 13, pal.c("red", 2))
    cv.rect(18, 10, 21, 12, pal.c("orange", 3))
    cv.set(18, 11, pal.c("orange", 4))
    cv.set(19, 10, pal.c("white", 6))   # savory glaze glint
    cv.set(21, 12, pal.c("maple", 2))
    cv.set(19, 12, pal.c("green", 5))   # green scallion fleck
    cv.set(20, 11, pal.c("green", 4))
    # Pair of bamboo chopsticks resting in front of platter
    cv.hline(16, 22, 16, pal.c("straw", 5))

    return cv


# ---------------------------------------------------------------------------
# 4. mu-in-wok-hearth.png (48x32)
#    Inn Kitchen Brick Wok Stove & Bamboo Steamers (객잔 부엌 화덕 솥)
# ---------------------------------------------------------------------------
def build_wok_hearth(pal: PaletteBank) -> Canvas:
    cv = Canvas(48, 32)
    shadow = pal.c("ink", 0)

    # Opaque ground contact shadow
    cv.rect(3, 27, 45, 29, shadow)
    cv.hline(4, 46, 30, shadow)

    # --- Dual-Bay Whitewashed Brick & Stone Range (백회 벽돌 쌍화덕, x=3..44, y=9..28) ---
    # Back splash brick coping (x=4..43, y=9..10)
    cv.hline(4, 43, 9, pal.c("brick", 1))
    for x in range(4, 44):
        cv.set(x, 10, pal.c("brick", 5 if x % 4 != 0 else 3))

    # Stove outer silhouette (x=3..44, y=11..28)
    cv.rect(3, 11, 44, 28, pal.c("stone", 0))

    # 3/4 Top Masonry Deck (y=11..18, 8px deep top plane + y=19 brick bullnose coping)
    for y in range(11, 19):
        for x in range(4, 44):
            if y == 11 or x == 4:
                col = pal.c("white", 5)
            elif (x * 5 + y * 3) % 13 == 0:
                col = pal.c("brick", 5)  # exposed warm clay brick fleck
            elif (x + y * 2) % 7 == 0:
                col = pal.c("stone", 5)
            else:
                col = pal.c("stone", 6 if x < 24 else 5)
            cv.set(x, y, col)

    # Red-brick & dressed-stone front bullnose coping (y=19)
    for x in range(4, 44):
        if x % 5 == 0:
            cv.set(x, 19, pal.c("stone", 4))
        elif x < 26:
            cv.set(x, 19, pal.c("brick", 6))
        else:
            cv.set(x, 19, pal.c("brick", 5))

    # Front Vertical Whitewashed Brick Wall (y=20..28)
    for y in range(20, 29):
        for x in range(4, 44):
            # Exposed weathered brick courses near corners & arches
            if (x in (4, 5, 6, 41, 42, 43) and (x + y) % 3 == 0) or (y in (21, 27) and x % 6 == 0):
                col = pal.c("brick", 4 if y < 25 else 3)
            elif y == 20:
                col = pal.c("stone", 2)  # under-lip shadow
            else:
                col = pal.c("stone", 5 if y < 25 else 4)
            cv.set(x, y, col)

    # Stacked split firewood logs in center recess (장작, x=20..26, y=23..28)
    cv.rect(20, 23, 26, 28, pal.c("darkwood", 0))
    for lx, ly in ((21, 24), (24, 24), (20, 26), (22, 26), (24, 26)):
        cv.rect(lx, ly, lx + 1, ly + 1, pal.c("cedar", 5))
        cv.set(lx + 1, ly + 1, pal.c("wood", 3))

    # Two Glowing Arched Fireboxes on Front Face (아궁이 화구, left x=8..17, right x=29..38)
    for fx0 in (8, 29):
        fx1 = fx0 + 9
        # Brick arch ring & soot smudge
        cv.hline(fx0 + 1, fx1 - 1, 20, pal.c("kuro", 2))
        cv.rect(fx0, 21, fx1, 28, pal.c("brick", 2))
        cv.hline(fx0 + 1, fx1 - 1, 21, pal.c("brick", 4))
        # Dark hearth interior
        cv.rect(fx0 + 1, 22, fx1 - 1, 28, pal.c("kuro", 0))
        cv.hline(fx0 + 2, fx1 - 2, 22, pal.c("kuro", 1))
        # Blazing orange/red/yellow flames & glowing coals!
        cv.rect(fx0 + 2, 24, fx1 - 2, 28, pal.c("red", 3))
        cv.rect(fx0 + 2, 25, fx1 - 2, 27, pal.c("orange", 4))
        cv.rect(fx0 + 3, 25, fx1 - 3, 27, pal.c("orange", 5))
        cv.rect(fx0 + 4, 26, fx0 + 5, 27, pal.c("yellow", 5))
        cv.set(fx0 + 3, 24, pal.c("orange", 4))
        cv.set(fx0 + 6, 24, pal.c("yellow", 4))
        cv.hline(fx0 + 2, fx1 - 2, 28, pal.c("orange", 3))

    # --- Left Bay: Seasoned Black Cast-Iron Wok (무쇠 중식 웍, x=5..22, y=8..18) ---
    cv.ellipse_fill(13.5, 14.0, 8.6, 3.8, pal.c("kuro", 0))
    cv.ellipse_fill(13.5, 13.3, 8.0, 3.5, pal.c("kuro", 2))
    cv.ellipse_fill(13.5, 12.8, 7.0, 2.9, pal.c("kuro", 1))
    # Metallic steel sheen along upper-left iron wok rim
    for x in range(7, 18):
        cv.set(x, 9, pal.c("steel", 4 if x < 13 else 2))
    cv.set(6, 11, pal.c("steel", 3))
    # Forged iron loop ears on left & right of wok
    cv.rect(4, 12, 5, 14, pal.c("kuro", 1))
    cv.set(4, 12, pal.c("steel", 4))
    cv.rect(22, 12, 23, 14, pal.c("kuro", 1))
    cv.set(22, 12, pal.c("steel", 3))

    # Sizzling Jianghu stir-fry inside wok (x=9..18, y=11..14)
    cv.ellipse_fill(13.5, 13.0, 5.2, 2.0, pal.c("orange", 3))
    for sx, sy, scol in (
        (10, 12, pal.c("orange", 5)),
        (12, 13, pal.c("red", 4)),     # red chili pepper
        (15, 12, pal.c("red", 3)),
        (13, 12, pal.c("green", 5)),   # tossed scallion
        (16, 13, pal.c("green", 4)),
        (11, 13, pal.c("yellow", 5)),
        (14, 13, pal.c("white", 6)),   # hot wok oil sparkle
    ):
        cv.set(sx, sy, scol)

    # Steel wok spatula (중식 주걱) resting on right rim
    cv.rect(15, 11, 17, 12, pal.c("steel", 5))
    cv.line(17, 11, 22, 7, pal.c("steel", 4))
    cv.line(20, 8, 23, 6, pal.c("cedar", 5))

    # Crisp opaque white steam wisps above sizzling wok (alpha=255)
    for wx, wy, wi in ((10, 7, 5), (11, 6, 6), (10, 5, 6), (11, 4, 4), (14, 6, 5), (15, 5, 6), (14, 4, 5)):
        cv.set(wx, wy, pal.c("white", wi))

    # --- Right Bay: Tall Stacked Bamboo Steamer Tower (대나무 찜기 탑, x=26..42, y=1..18) ---
    # Iron boiling base cauldron collar on stove deck
    cv.ellipse_fill(34.0, 15.2, 7.6, 2.8, pal.c("kuro", 0))
    cv.ellipse_fill(34.0, 14.8, 7.0, 2.4, pal.c("steel", 2))

    # 4 Stacked Woven Bamboo Steamer Tiers (y=13, 10, 7, 4 -> x=27..41)
    for tier_y in (13, 10, 7):
        x0, x1 = 27, 41
        # Dark horizontal shadow seam under rim
        cv.hline(x0, x1, tier_y + 2, pal.c("wood", 1))
        cv.vline(x0, tier_y, tier_y + 2, pal.c("wood", 1))
        cv.vline(x1, tier_y, tier_y + 2, pal.c("wood", 0))
        # Woven straw wall + bent-cedar rim band
        for x in range(x0 + 1, x1):
            rim_tone = 5 if x < 34 else (4 if x < 38 else 3)
            weave_tone = 5 if (x + tier_y) % 2 == 0 and x < 36 else (4 if x < 38 else 2)
            cv.set(x, tier_y, pal.c("cedar", rim_tone))
            cv.set(x, tier_y + 1, pal.c("straw", weave_tone))
        # Rattan vertical binding stitches
        cv.set(31, tier_y, pal.c("wood", 3))
        cv.set(37, tier_y, pal.c("wood", 2))

    # Top Steamer Basket + 3/4 Woven Domed Bamboo Lid (x=27..41, y=1..6)
    cv.rect(27, 4, 41, 6, pal.c("wood", 1))
    cv.hline(28, 40, 6, pal.c("cedar", 4))
    # 3/4 Elliptical woven bamboo dome top (y=2..5)
    cv.ellipse_fill(34.0, 4.2, 6.8, 2.4, pal.c("straw", 3))
    for y in range(2, 6):
        for x in range(28, 41):
            if ((x - 34.0) / 6.3) ** 2 + ((y - 4.0) / 2.1) ** 2 <= 1.0:
                if (x + y) % 2 == 0:
                    col = pal.c("straw", 5 if x < 35 else 4)
                else:
                    col = pal.c("cedar", 5 if x < 34 else 3)
                cv.set(x, y, col)
    # Braided bamboo top handle loop (x=33..35, y=1..3)
    cv.rect(33, 1, 35, 2, pal.c("wood", 2))
    cv.hline(33, 35, 1, pal.c("straw", 5))
    cv.set(34, 2, pal.c("straw", 4))

    # Crisp opaque white steam puffs escaping steamer tower
    for sx, sy, si in ((25, 4, 5), (26, 3, 6), (25, 2, 5), (42, 3, 6), (43, 2, 5), (42, 1, 4)):
        cv.set(sx, sy, pal.c("white", si))

    return cv


# ---------------------------------------------------------------------------
# 5. mu-in-treasure-chest.png (32x32)
#    Martial Sect Lacquered Treasure Chest (무림 비급 보물상자)
# ---------------------------------------------------------------------------
def build_treasure_chest(pal: PaletteBank) -> Canvas:
    cv = Canvas(32, 32)
    shadow = pal.c("ink", 0)

    # Opaque ground contact shadow
    cv.rect(3, 26, 29, 28, shadow)
    cv.hline(4, 30, 29, shadow)

    # --- Heavy Carved Rosewood Base Feet (x=4..27, y=24..27) ---
    cv.rect(4, 24, 9, 27, pal.c("darkwood", 0))
    cv.rect(5, 25, 8, 26, pal.c("darkwood", 3))
    cv.hline(4, 7, 27, pal.c("yellow", 3))  # brass foot shoe

    cv.rect(22, 24, 27, 27, pal.c("darkwood", 0))
    cv.rect(23, 25, 26, 26, pal.c("darkwood", 2))
    cv.hline(24, 27, 27, pal.c("yellow", 3))

    # Scalloped darkwood lower base rail between feet
    cv.hline(9, 22, 24, pal.c("darkwood", 2))
    cv.hline(9, 22, 25, pal.c("darkwood", 0))

    # --- 3/4 Beveled Lacquered Top Lid (x=4..27, y=5..15, 11px deep!) ---
    cv.hline(5, 26, 5, pal.c("darkwood", 0))
    cv.rect(4, 6, 27, 15, pal.c("darkwood", 0))

    # Outer beveled rosewood lid frame (y=6..14)
    cv.rect(5, 6, 26, 14, pal.c("darkwood", 3))
    cv.hline(6, 25, 6, pal.c("wood", 4))
    cv.vline(5, 6, 13, pal.c("wood", 4))
    cv.vline(26, 6, 13, pal.c("darkwood", 2))

    # Recessed Vermilion-Red Cinnabar Lacquer Top Panel (주칠 상판, x=7..24, y=7..12)
    for y in range(7, 13):
        for x in range(7, 25):
            if x < 14 and y < 10:
                col = pal.c("red", 4)
            elif x > 20 or y == 12:
                col = pal.c("maple", 2)
            else:
                col = pal.c("red", 3)
            cv.set(x, y, col)
    # Glossy lacquer specular highlight on top-left
    cv.hline(8, 12, 7, pal.c("red", 5))
    cv.set(8, 8, pal.c("red", 5))
    # Subtle gilt inlaid auspicious diamond scroll in center of lid
    cv.hline(14, 17, 9, pal.c("yellow", 4))
    cv.hline(14, 17, 10, pal.c("orange", 4))
    cv.set(15, 9, pal.c("yellow", 5))

    # Crisp 3/4 Front Lid Bevel & Overhanging Lip (y=13..15)
    cv.hline(5, 26, 13, pal.c("red", 4))
    cv.hline(5, 17, 13, pal.c("red", 5))  # bright bevel catchlight
    cv.hline(5, 26, 14, pal.c("darkwood", 3))
    cv.hline(4, 27, 15, pal.c("darkwood", 0))  # lid-to-body seam

    # --- Front Lacquered Chest Body (x=4..27, y=16..24) ---
    cv.rect(4, 16, 27, 24, pal.c("darkwood", 0))
    cv.rect(5, 16, 26, 23, pal.c("darkwood", 2))
    # Recessed vermilion lacquer front panels
    for px0, px1 in ((6, 9), (12, 19), (22, 25)):
        cv.rect(px0, 17, px1, 22, pal.c("red", 2))
        cv.hline(px0, px1, 17, pal.c("maple", 1))  # shadow under lid overhang
        cv.hline(px0, px1, 22, pal.c("red", 3))

    # --- Gleaming Brass Corner Brackets & Vertical Reinforcing Straps ---
    # Top lid corner brass mounts
    for cx0, cx1 in ((4, 7), (24, 27)):
        cv.rect(cx0, 6, cx1, 7, pal.c("yellow", 4))
        cv.rect(cx0, 13, cx1, 14, pal.c("yellow", 5 if cx0 == 4 else 4))
    cv.set(5, 6, pal.c("yellow", 5))
    # Front corner brass edge wraps
    for cx, hi in ((4, 4), (5, 5), (26, 4), (27, 3)):
        cv.vline(cx, 16, 18, pal.c("yellow", hi))
        cv.vline(cx, 22, 24, pal.c("yellow", max(2, hi - 1)))

    # Two vertical brass reinforcing straps wrapping across 3/4 lid & front face (x=10..11, 20..21)
    for sx in (10, 20):
        # Across 3/4 top lid
        cv.vline(sx, 6, 12, pal.c("yellow", 4))
        cv.vline(sx + 1, 6, 12, pal.c("yellow", 3))
        # Bright glint on lid bevel (y=13)
        cv.hline(sx, sx + 1, 13, pal.c("yellow", 5))
        cv.hline(sx, sx + 1, 14, pal.c("orange", 3))
        # Down front face (y=16..23)
        cv.vline(sx, 16, 23, pal.c("yellow", 4))
        cv.vline(sx + 1, 16, 23, pal.c("orange", 3))
        cv.set(sx, 19, pal.c("yellow", 5))  # brass rivet stud

    # --- Cloud-Shaped Brass Escutcheon Lockplate & Chinese Padlock (x=12..19, y=13..20) ---
    # Scalloped cloud silhouette (여의운문 앞바탕)
    cv.rect(13, 13, 18, 19, pal.c("yellow", 4))
    cv.rect(12, 15, 19, 18, pal.c("yellow", 4))
    cv.hline(14, 17, 20, pal.c("orange", 3))
    cv.hline(13, 17, 14, pal.c("yellow", 5))
    # Heavy Chinese horizontal brass bar-padlock (횡개 자물쇠)
    cv.hline(13, 18, 17, pal.c("yellow", 5))
    cv.hline(13, 18, 18, pal.c("orange", 3))
    cv.set(15, 16, pal.c("darkwood", 0))  # hasp loop slot
    cv.set(16, 18, pal.c("darkwood", 0))  # keyhole

    # Side brass bail carrying handles (x=3 and x=28, y=17..20)
    cv.vline(3, 17, 20, pal.c("yellow", 4))
    cv.set(3, 20, pal.c("orange", 2))
    cv.vline(28, 17, 20, pal.c("yellow", 3))
    cv.set(28, 20, pal.c("orange", 2))

    return cv


# ---------------------------------------------------------------------------
# 6. mu-in-palace-lantern.png (16x48)
#    Tall Rosewood Palace Lantern Stand (홍등 등가 스탠드)
# ---------------------------------------------------------------------------
def build_palace_lantern(pal: PaletteBank) -> Canvas:
    cv = Canvas(16, 48)
    shadow = pal.c("ink", 0)

    # Opaque ground contact shadow
    cv.rect(2, 44, 13, 46, shadow)
    cv.hline(3, 14, 45, shadow)

    # --- 3/4 Carved Rosewood Pedestal Base (십자/고돈형 좌대, x=1..11, y=39..45) ---
    cv.hline(2, 10, 39, pal.c("darkwood", 0))
    cv.rect(1, 40, 11, 45, pal.c("darkwood", 0))
    # 3/4 octagonal top plane of base (y=40..42)
    cv.hline(2, 10, 40, pal.c("wood", 4))
    cv.hline(2, 10, 41, pal.c("darkwood", 4))
    cv.hline(2, 6, 40, pal.c("cedar", 4))
    cv.hline(2, 10, 42, pal.c("wood", 5))  # bright front base bevel
    # Carved base feet & center arch cutout
    cv.rect(2, 43, 4, 44, pal.c("darkwood", 2))
    cv.rect(8, 43, 10, 44, pal.c("darkwood", 2))
    cv.rect(5, 44, 7, 45, shadow)

    # Brass pole socket collar on pedestal (x=1..4, y=37..39)
    cv.rect(1, 37, 4, 39, pal.c("orange", 3))
    cv.hline(2, 3, 37, pal.c("yellow", 5))
    cv.vline(2, 37, 39, pal.c("yellow", 4))

    # --- Slender Carved Rosewood Upright Pole (x=1..3, y=3..37; x=4 stays clean air gap!) ---
    cv.vline(1, 3, 37, pal.c("darkwood", 0))
    cv.vline(2, 3, 37, pal.c("wood", 4))
    cv.vline(3, 4, 37, pal.c("darkwood", 1))
    # Carved rosewood & brass node rings along slender pole
    for ry in (14, 24, 31):
        cv.hline(1, 3, ry, pal.c("yellow", 4))
        cv.set(2, ry, pal.c("yellow", 5))

    # --- Overarching Carved Cloud/Dragon Cantilever Arm (x=2..13, y=1..6) ---
    cv.hline(2, 11, 2, pal.c("darkwood", 0))
    cv.hline(2, 11, 3, pal.c("wood", 5))
    cv.hline(3, 10, 4, pal.c("darkwood", 2))
    # Upturned carved scroll tip on right (x=11..13, y=1..3)
    cv.set(12, 1, pal.c("yellow", 5))
    cv.set(11, 2, pal.c("wood", 5))
    cv.set(12, 2, pal.c("wood", 4))
    cv.set(13, 2, pal.c("darkwood", 1))
    # Pierced diagonal rosewood corner brace (x=4..5, y=5..6)
    cv.set(4, 5, pal.c("wood", 4))
    cv.set(5, 5, pal.c("darkwood", 2))
    cv.set(4, 6, pal.c("darkwood", 3))

    # Brass suspension hook & chain (x=9..10, y=5..7)
    cv.set(9, 5, pal.c("yellow", 5))
    cv.set(9, 6, pal.c("orange", 3))
    cv.hline(9, 10, 7, pal.c("yellow", 5))

    # --- Glowing Hexagonal Silk Palace Lantern (육각 궁등, x=5..14, y=8..25) ---
    # 3/4 Hexagonal Carved Rosewood Canopy Roof (y=8..11)
    cv.hline(8, 11, 8, pal.c("darkwood", 1))
    cv.hline(7, 12, 9, pal.c("wood", 4))
    cv.hline(6, 13, 10, pal.c("darkwood", 3))
    cv.hline(7, 10, 10, pal.c("wood", 5))  # top-left lit roof facet
    # Wide upturned hexagonal eaves + golden eave beads (x=5..14, y=10..12)
    cv.set(5, 10, pal.c("wood", 5))
    cv.set(14, 10, pal.c("wood", 4))
    cv.hline(5, 14, 11, pal.c("darkwood", 0))
    cv.hline(7, 12, 11, pal.c("wood", 4))  # front eave bevel
    cv.set(5, 12, pal.c("yellow", 5))      # left golden eave bead
    cv.set(14, 12, pal.c("yellow", 4))     # right golden eave bead

    # Glowing Hexagonal Red/Orange/Yellow Silk Lantern Body (x=6..13, y=12..22)
    cv.vline(6, 12, 22, pal.c("darkwood", 1))   # left rosewood rib
    cv.vline(13, 12, 22, pal.c("darkwood", 0))  # right rosewood rib

    # Warm glowing silk facets (x=7..12, y=12..21)
    for y in range(12, 22):
        for x in range(7, 13):
            dist = abs(x - 9.5) + abs(y - 16.5) * 0.55
            if dist <= 1.2:
                col = pal.c("yellow", 5)  # bright candle core
            elif dist <= 2.1:
                col = pal.c("yellow", 4)
            elif dist <= 3.0:
                col = pal.c("orange", 5 if x <= 9 else 4)
            elif dist <= 3.9:
                col = pal.c("red", 4)
            else:
                col = pal.c("red", 3 if x <= 9 else 2)
            cv.set(x, y, col)

    # White-hot candle flame tip & delicate red-silk corner lattice accents
    cv.set(9, 16, pal.c("white", 6))
    for lx, ly in ((7, 12), (12, 12), (7, 21), (12, 21)):
        cv.set(lx, ly, pal.c("maple", 2))

    # Hexagonal Rosewood Lower Collar (x=6..13, y=22..24)
    cv.hline(6, 13, 22, pal.c("wood", 4))
    cv.hline(7, 12, 23, pal.c("darkwood", 2))
    cv.hline(8, 11, 24, pal.c("darkwood", 0))

    # --- Hanging Crimson Silk Tassel (진홍 유소/수실, x=8..11, y=25..36) ---
    cv.hline(9, 10, 25, pal.c("yellow", 5))  # golden bead mount
    # Auspicious crimson mystic knot (반장결)
    cv.rect(8, 26, 11, 27, pal.c("red", 3))
    cv.hline(9, 10, 26, pal.c("red", 4))
    cv.set(9, 27, pal.c("yellow", 4))
    # Golden tassel crown band
    cv.hline(9, 10, 28, pal.c("yellow", 5))
    # Flowing crimson silk fringe (y=29..36)
    cv.vline(9, 29, 36, pal.c("red", 4))
    cv.vline(10, 29, 35, pal.c("red", 3))
    cv.vline(8, 31, 35, pal.c("red", 3))
    cv.vline(11, 31, 34, pal.c("maple", 2))
    cv.set(8, 36, pal.c("maple", 2))
    cv.set(10, 36, pal.c("maple", 2))

    return cv


def main() -> int:
    pal = PaletteBank(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    jobs = [
        ("mu-in-canopy-bed.png", (32, 48), build_canopy_bed),
        ("mu-in-inn-counter.png", (48, 48), build_inn_counter),
        ("mu-in-eight-immortals-table.png", (32, 32), build_eight_immortals_table),
        ("mu-in-wok-hearth.png", (48, 32), build_wok_hearth),
        ("mu-in-treasure-chest.png", (32, 32), build_treasure_chest),
        ("mu-in-palace-lantern.png", (16, 48), build_palace_lantern),
    ]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    _stage_tmp = tempfile.TemporaryDirectory()
    _stage_dir = Path(_stage_tmp.name)
    failed = 0
    for filename, expected_wh, builder in jobs:
        out_path = _stage_dir / filename
        canvas = builder(pal)
        assert (canvas.w, canvas.h) == expected_wh, f"{filename}: {canvas.w}x{canvas.h} != {expected_wh}"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
        print(
            f"{filename:34s} {rep.width:2d}x{rep.height:2d} "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256} [{status}]"
        )
        if not rep.ok:
            failed += 1

    if failed:
        _stage_tmp.cleanup()
        return 1
    for _f in _stage_dir.glob('*.png'):
        shutil.copy2(_f, OUT_DIR / _f.name)
    _stage_tmp.cleanup()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
