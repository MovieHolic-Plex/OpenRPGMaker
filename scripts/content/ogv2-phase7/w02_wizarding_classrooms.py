#!/usr/bin/env python3
"""OGv2 Phase-7 P7-02: Wizarding Classrooms, Shops & Restricted Artefacts.

Pure 1-Pass generation of 6 16px-grid 3/4 top-down RPG indoor objects for `wizarding_world`
locked strictly to `harness/object-gen-v2/palettes/fable-city.json`
(pv=0, av=0, pure_black=0, binary alpha, zero Latin letters/numerals):
  1. wz-ogv2-cauldron-brewing-bench.png   (48x32, 3x2) - Potions dungeon stone-and-timber workbench
  2. wz-ogv2-potion-vial-cabinet.png      (48x48, 3x3) - Tall dark-oak apothecary Ingredient Cabinet
  3. wz-ogv2-mandrake-potting-table.png   (48x32, 3x2) - Herbology greenhouse potting table
  4. wz-ogv2-wand-boxes-counter.png       (48x48, 3x3) - Wandmaker shop tall cubby shelf & front counter
  5. wz-ogv2-chained-grimoire-shelves.png (48x48, 3x3) - Restricted Section chained gothic bookcase
  6. wz-ogv2-pensieve-basin-stand.png     (32x32, 2x2) - Carved runic stone Pensieve basin stand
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

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx_out: float,
        ry_out: float,
        rx_in: float,
        ry_in: float,
        col: RGBA,
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx_out - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx_out + 1)))
        y0 = max(0, int(math.floor(cy - ry_out - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry_out + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                d_out = ((x - cx) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2
                d_in = ((x - cx) / rx_in) ** 2 + ((y - cy) / ry_in) ** 2 if (rx_in > 0 and ry_in > 0) else 9.0
                if d_out <= 1.0 and d_in >= 1.0:
                    self.px[x, y] = col


def draw_small_bottle(
    cv: Canvas,
    x: int,
    y_bot: int,
    w: int,
    h: int,
    ramp: str,
    cork_col: RGBA | None = None,
) -> None:
    """Draw a miniature glowing glass apothecary bottle standing with base at y_bot."""
    y_top = y_bot - h + 1
    body_top = y_top + 2
    # Bottle body
    for y in range(body_top, y_bot + 1):
        for bx in range(x, x + w):
            if y == y_bot or bx == x + w - 1:
                col = c(ramp, 1)
            elif bx == x and y == body_top:
                col = c("white", 5)
            elif bx == x:
                col = c(ramp, 4)
            elif y == body_top:
                col = c(ramp, 5)
            else:
                col = c(ramp, 3)
            cv.dot(bx, y, col)
    # Neck & cork
    nx0 = x + (1 if w >= 3 else 0)
    nx1 = x + w - (2 if w >= 3 else 1)
    cv.hline(nx0, nx1, y_top + 1, c("glass", 5))
    cv.hline(nx0, nx1, y_top, cork_col or c("cedar", 4))


# ==============================================================================
# 1. wz-ogv2-cauldron-brewing-bench.png (48x32, 3x2)
# ==============================================================================
def build_cauldron_brewing_bench() -> Canvas:
    cv = Canvas(48, 32)

    # Bottom-right grounded contact shadow (opaque dungeon floor shadow)
    cv.rect(4, 29, 45, 30, c("kuro", 0))
    cv.hline(5, 44, 31, c("pavement", 0))
    cv.clear(4, 30)
    cv.clear(45, 29)

    # Dungeon stone side piers (x=3..11 and x=35..43, y=19..29)
    for px0, px1 in ((3, 11), (35, 43)):
        cv.rect(px0, 19, px1, 29, c("flagstone", 2))
        cv.vline(px0, 19, 29, c("pavement", 0))
        cv.vline(px1, 19, 29, c("flagstone", 0))
        cv.hline(px0, px1, 29, c("pavement", 0))
        # Left bevel highlight & right shade
        cv.vline(px0 + 1, 20, 28, c("flagstone", 4))
        cv.vline(px1 - 1, 20, 28, c("flagstone", 1))
        # Ashlar stone block courses & mortar joints
        cv.hline(px0 + 1, px1 - 1, 23, c("flagstone", 0))
        cv.hline(px0 + 1, px1 - 1, 26, c("flagstone", 0))
        cv.vline(px0 + 4, 20, 22, c("flagstone", 0))
        cv.vline(px0 + 6, 24, 25, c("flagstone", 0))
        cv.vline(px0 + 3, 27, 28, c("flagstone", 0))
        # Individual stone highlights
        cv.hline(px0 + 1, px0 + 3, 20, c("flagstone", 4))
        cv.hline(px0 + 5, px1 - 2, 20, c("pavement", 3))
        cv.hline(px0 + 1, px0 + 5, 24, c("flagstone", 3))

    # Recessed under-bench dungeon shadow & heavy timber stretcher shelf (x=12..34, y=20..28)
    cv.rect(12, 20, 34, 28, c("ink", 0))
    # Lower timber shelf at y=25..27
    cv.hline(12, 34, 25, c("wood", 4))
    cv.hline(12, 34, 26, c("wood", 2))
    cv.hline(12, 34, 27, c("darkwood", 1))
    # Spare reagent stoneware crocks & round flask under bench
    cv.rect(14, 21, 17, 24, c("stone", 3))
    cv.vline(14, 21, 24, c("stone", 4))
    cv.vline(17, 21, 24, c("stone", 1))
    cv.hline(15, 16, 20, c("cedar", 3))
    draw_small_bottle(cv, 20, 24, 3, 4, "teal")
    draw_small_bottle(cv, 28, 24, 4, 4, "green")

    # Heavy 3/4 Timber Workbench Top Plane (x=2..44, y=7..16 — 10px deep top plane)
    cv.rect(2, 7, 44, 16, c("wood", 4))
    # Soft rounded corner clips
    cv.clear(2, 7)
    cv.clear(44, 7)
    # Outer material-colored contours
    cv.hline(3, 43, 7, c("darkwood", 1))
    cv.hline(3, 43, 8, c("cedar", 4))
    cv.vline(2, 8, 16, c("wood", 1))
    cv.vline(3, 8, 15, c("cedar", 4))
    cv.vline(44, 8, 16, c("darkwood", 0))
    cv.vline(43, 8, 16, c("wood", 2))
    # Plank seams & subtle wood grain across top plane
    for py in (10, 13):
        cv.hline(3, 43, py, c("wood", 2))
        cv.hline(4, 30, py + 1, c("wood", 5))
    cv.hline(6, 15, 9, c("cedar", 4))
    cv.hline(29, 39, 12, c("wood", 3))
    cv.hline(8, 18, 15, c("wood", 5))
    # Faint green potion stain near cauldron on bench top
    cv.hline(27, 30, 15, c("moss", 2))
    cv.dot(28, 14, c("green", 2))

    # Front Timber Edge Apron (x=2..44, y=17..19)
    cv.hline(2, 44, 17, c("wood", 5))
    cv.hline(2, 44, 18, c("wood", 3))
    cv.hline(2, 44, 19, c("darkwood", 1))
    cv.dot(2, 17, c("wood", 2))
    cv.dot(44, 17, c("darkwood", 0))
    cv.dot(44, 18, c("darkwood", 0))
    # Wrought-iron corner brackets on bench edge
    for bx in (3, 42):
        cv.rect(bx, 16, bx + 1, 19, c("steel", 2))
        cv.dot(bx, 16, c("steel", 4))
        cv.dot(bx, 18, c("steel", 5))

    # --- LEFT PROP: Brass Apothecary Scales (x=4..14, y=4..15) ---
    # Shadow on bench
    cv.hline(7, 12, 15, c("wood", 1))
    # Brass round pedestal base
    cv.hline(7, 11, 14, c("yellow", 2))
    cv.hline(8, 10, 13, c("yellow", 4))
    cv.dot(8, 14, c("yellow", 4))
    # Central vertical brass stem
    cv.vline(9, 4, 12, c("yellow", 3))
    cv.vline(8, 6, 11, c("yellow", 1))
    cv.dot(9, 4, c("yellow", 5))
    # Balance crossbar (slightly tilted for life)
    cv.line(5, 6, 13, 5, c("yellow", 4))
    cv.dot(9, 5, c("white", 6))
    # Left pan (lower, holding ruby crystal)
    cv.vline(5, 7, 10, c("steel", 3))
    cv.vline(7, 7, 10, c("steel", 2))
    cv.hline(4, 7, 11, c("yellow", 4))
    cv.hline(5, 6, 12, c("yellow", 2))
    cv.dot(5, 10, c("red", 4))
    cv.dot(6, 10, c("red", 3))
    # Right pan (higher, holding emerald powder)
    cv.vline(12, 6, 9, c("steel", 3))
    cv.vline(14, 6, 9, c("steel", 2))
    cv.hline(11, 14, 10, c("yellow", 4))
    cv.hline(12, 13, 11, c("yellow", 2))
    cv.dot(12, 9, c("green", 4))
    cv.dot(13, 9, c("teal", 4))

    # --- CENTER PROP: Bubbling Emerald Cauldron over Brass Flame (x=16..30, y=1..16) ---
    # Bench scorch/shadow ring
    cv.ellipse_fill(23.0, 14.5, 6.2, 2.0, c("darkwood", 0))
    # Brass tripod ring burner & legs
    cv.hline(18, 28, 15, c("yellow", 2))
    cv.vline(18, 13, 15, c("yellow", 3))
    cv.vline(28, 13, 15, c("yellow", 1))
    cv.vline(23, 14, 16, c("yellow", 3))
    # Alchemical brass burner flames licking cauldron belly (y=12..15)
    cv.hline(20, 26, 14, c("orange", 4))
    cv.hline(21, 25, 15, c("yellow", 4))
    cv.dot(22, 14, c("yellow", 5))
    cv.dot(23, 14, c("white", 6))
    cv.dot(24, 14, c("yellow", 5))
    cv.dot(19, 13, c("orange", 3))
    cv.dot(27, 13, c("orange", 3))

    # Cast-iron bellied cauldron body (x=17..29, y=5..13)
    cv.ellipse_fill(23.0, 9.2, 6.4, 4.6, c("kuro", 2))
    # Outer dark iron silhouette & warm fire-underlight
    cv.ellipse_ring(23.0, 9.2, 6.4, 4.6, 5.2, 3.6, c("kuro", 0))
    # Upper-left iron specular highlight curve
    cv.vline(18, 7, 10, c("kuro", 4))
    cv.vline(19, 7, 11, c("kuro", 5))
    cv.dot(19, 8, c("steel", 5))
    cv.dot(20, 9, c("kuro", 4))
    # Warm orange firelight bounce along bottom belly
    cv.hline(20, 26, 13, c("orange", 2))
    cv.hline(21, 25, 12, c("cha", 3))
    # Side iron ring handles
    cv.vline(16, 7, 9, c("steel", 3))
    cv.dot(16, 7, c("steel", 5))
    cv.vline(30, 7, 9, c("kuro", 1))
    cv.dot(30, 8, c("steel", 3))

    # Wide 3/4 Cauldron Rolled Rim (cx=23, cy=5.5, rx=5.8, ry=2.6)
    cv.ellipse_fill(23.0, 5.5, 5.8, 2.6, c("kuro", 1))
    cv.ellipse_ring(23.0, 5.5, 5.8, 2.6, 4.4, 1.7, c("kuro", 4))
    cv.hline(19, 25, 3, c("steel", 4))
    cv.hline(20, 27, 8, c("kuro", 0))

    # Glowing Bubbling Emerald Potion Surface inside rim
    cv.ellipse_fill(23.0, 5.6, 4.3, 1.7, c("green", 3))
    cv.hline(20, 25, 5, c("green", 4))
    cv.hline(21, 24, 6, c("green", 5))
    cv.dot(21, 5, c("white", 6))  # bright bubble pop
    cv.dot(24, 5, c("teal", 5))
    cv.dot(23, 6, c("green", 2))
    cv.dot(26, 6, c("green", 2))
    # Rising luminous emerald bubbles & stirring ladle handle
    cv.dot(22, 2, c("green", 5))
    cv.dot(25, 3, c("teal", 5))
    cv.dot(24, 1, c("green", 4))
    # Silver stirring rod resting against cauldron rim
    cv.line(26, 5, 29, 2, c("steel", 5))
    cv.dot(29, 2, c("white", 6))

    # --- RIGHT PROPS: Mortar & Pestle + Rack of Glowing Glass Phials (x=31..43) ---
    # Carved Stone Mortar & Pestle (x=31..35, y=8..14)
    cv.hline(32, 35, 15, c("wood", 1))
    cv.rect(31, 11, 35, 14, c("stone", 3))
    cv.vline(31, 11, 14, c("stone", 5))
    cv.vline(35, 11, 14, c("stone", 1))
    cv.hline(31, 35, 14, c("stone", 0))
    cv.hline(31, 35, 10, c("stone", 4))
    cv.hline(32, 34, 11, c("foliage", 4))  # crushed green herbs inside
    cv.line(33, 10, 35, 8, c("cream", 5))  # angled bone pestle
    cv.dot(35, 8, c("white", 6))

    # Wooden Phial Rack with 3 Glowing Glass Phials (x=36..43, y=6..14)
    cv.rect(36, 10, 43, 14, c("darkwood", 1))
    cv.hline(36, 43, 10, c("wood", 4))
    cv.hline(36, 43, 14, c("darkwood", 0))
    cv.vline(36, 10, 14, c("wood", 3))
    cv.vline(43, 10, 14, c("darkwood", 0))
    # Phial 1: Cyan-Silver
    cv.vline(37, 7, 13, c("teal", 4))
    cv.dot(37, 8, c("white", 6))
    cv.dot(37, 6, c("cedar", 4))
    # Phial 2: Ruby Elixir
    cv.vline(39, 6, 13, c("red", 4))
    cv.vline(40, 7, 13, c("red", 2))
    cv.dot(39, 7, c("white", 6))
    cv.dot(39, 5, c("cedar", 4))
    # Phial 3: Golden-Amber
    cv.vline(42, 7, 13, c("yellow", 4))
    cv.dot(42, 8, c("white", 6))
    cv.dot(42, 12, c("orange", 4))
    cv.dot(42, 6, c("cedar", 4))

    return cv


# ==============================================================================
# 2. wz-ogv2-potion-vial-cabinet.png (48x48, 3x3)
# ==============================================================================
def build_potion_vial_cabinet() -> Canvas:
    cv = Canvas(48, 48)

    # Ground contact shadow (y=44..46)
    cv.rect(4, 45, 45, 46, c("kuro", 0))
    cv.hline(5, 44, 47, c("ink", 0))
    cv.clear(4, 46)
    cv.clear(45, 45)

    # --- CLEAR 3/4 TOP CORNICE PLANE (x=3..44, y=3..13 — 11px deep!) ---
    # Flat dark-oak roof top plane (x=4..43, y=3..10)
    cv.rect(4, 3, 43, 10, c("darkwood", 3))
    cv.clear(4, 3)
    cv.clear(43, 3)
    cv.hline(5, 42, 3, c("darkwood", 0))
    cv.hline(5, 42, 4, c("wood", 4))
    cv.vline(4, 4, 10, c("darkwood", 1))
    cv.vline(5, 4, 9, c("wood", 4))
    cv.vline(43, 4, 10, c("darkwood", 0))
    # Wood plank grain across 3/4 top surface
    cv.hline(6, 41, 6, c("darkwood", 4))
    cv.hline(6, 41, 7, c("darkwood", 2))
    cv.hline(6, 41, 9, c("wood", 3))

    # Props resting on top of the 3/4 cabinet roof (proves top plane depth)
    # Left top prop: Large crystal specimen jar + amber bottle (x=8..16, y=1..8)
    cv.hline(8, 16, 9, c("darkwood", 1))
    cv.rect(8, 3, 12, 8, c("glass", 4))
    cv.vline(8, 3, 8, c("glass", 6))
    cv.vline(12, 3, 8, c("glass", 2))
    cv.hline(9, 11, 2, c("yellow", 3))  # brass lid
    cv.dot(10, 5, c("green", 4))  # pickled specimen inside
    cv.dot(10, 6, c("foliage", 5))
    draw_small_bottle(cv, 14, 8, 3, 5, "orange")
    # Right top prop: Coiled dried herb bundle & cyan vial on roof (x=32..40, y=3..8)
    cv.ellipse_fill(35.0, 6.5, 3.2, 1.8, c("moss", 3))
    cv.hline(33, 36, 5, c("moss", 5))
    cv.dot(35, 6, c("yellow", 4))  # twine tie
    draw_small_bottle(cv, 39, 8, 2, 5, "teal")

    # Overhanging Molded Cornice Ledge (x=2..45, y=10..13)
    cv.hline(2, 45, 10, c("wood", 4))
    cv.hline(2, 45, 11, c("darkwood", 4))
    cv.hline(2, 45, 12, c("darkwood", 2))
    cv.hline(3, 44, 13, c("darkwood", 0))
    cv.dot(2, 10, c("darkwood", 1))
    cv.dot(45, 10, c("darkwood", 0))
    # Brass corner bosses on cornice
    for bx in (4, 23, 43):
        cv.dot(bx, 11, c("yellow", 4))
        cv.dot(bx + 1, 11, c("yellow", 2))

    # --- MAIN CABINET BODY & APOTHECARY SHELVES (x=3..44, y=14..35) ---
    cv.rect(3, 14, 44, 35, c("ink", 0))
    # Outer vertical dark-oak stiles & center mullion
    for sx0, sx1 in ((3, 5), (23, 24), (42, 44)):
        cv.rect(sx0, 14, sx1, 35, c("darkwood", 2))
        cv.vline(sx0, 14, 35, c("darkwood", 4 if sx0 != 42 else 3))
        cv.vline(sx1, 14, 35, c("darkwood", 0))
    cv.vline(3, 14, 44, c("darkwood", 0))
    cv.vline(44, 14, 44, c("darkwood", 0))

    # Recessed back-wall vertical plank shadow lines
    for bx in range(7, 41, 4):
        if bx not in (23, 24):
            cv.vline(bx, 14, 33, c("darkwood", 0))

    # Shelf horizontal planks at y=20, y=27, and waist counter ledge y=34..35
    for sy in (20, 27):
        cv.hline(5, 42, sy, c("wood", 3))
        cv.hline(5, 42, sy + 1, c("darkwood", 0))
        cv.dot(23, sy, c("darkwood", 4))
    cv.hline(2, 45, 34, c("wood", 4))
    cv.hline(2, 45, 35, c("darkwood", 2))

    # --- SHELF 1 CONTENTS (y=14..19) ---
    # Left Bay (x=6..22): Ruby decanter, cyan phial, crystal jar, amber bottle
    draw_small_bottle(cv, 7, 19, 4, 5, "red", c("yellow", 4))
    draw_small_bottle(cv, 12, 19, 2, 5, "teal")
    # Crystal jar with glowing golden spores
    cv.rect(15, 15, 18, 19, c("glass", 3))
    cv.vline(15, 15, 19, c("glass", 6))
    cv.hline(16, 17, 14, c("steel", 4))
    cv.dot(16, 17, c("yellow", 5))
    cv.dot(17, 18, c("orange", 4))
    draw_small_bottle(cv, 20, 19, 2, 4, "orange")

    # Right Bay (x=25..41): Coiled herb wreaths, emerald bottle, indigo bottle, crystal jar
    # Coiled herb wreath 1
    cv.rect(26, 16, 30, 19, c("moss", 3))
    cv.hline(27, 29, 15, c("foliage", 5))
    cv.dot(27, 17, c("moss", 5))
    cv.dot(28, 17, c("cream", 4))  # twine knot
    draw_small_bottle(cv, 32, 19, 3, 5, "green", c("cedar", 4))
    draw_small_bottle(cv, 36, 19, 2, 5, "blue")
    draw_small_bottle(cv, 39, 19, 2, 4, "yellow")

    # --- SHELF 2 CONTENTS (y=21..26) ---
    # Left Bay (x=6..22): Coiled sage herbs, cyan flask, ruby & emerald vials
    cv.rect(6, 23, 10, 26, c("foliage", 2))
    cv.hline(7, 9, 22, c("moss", 4))
    cv.dot(8, 24, c("straw", 4))
    draw_small_bottle(cv, 12, 26, 3, 5, "teal", c("yellow", 4))
    draw_small_bottle(cv, 16, 26, 3, 5, "orange")
    draw_small_bottle(cv, 20, 26, 2, 4, "red")

    # Right Bay (x=25..41): Crystal bell jar, ruby flask, amber & pale moon-glass jars
    cv.rect(26, 22, 29, 26, c("glass", 4))
    cv.vline(26, 22, 26, c("white", 5))
    cv.hline(27, 28, 21, c("glass", 5))
    cv.dot(27, 24, c("pink", 4))
    draw_small_bottle(cv, 31, 26, 4, 5, "red")
    draw_small_bottle(cv, 36, 26, 2, 5, "yellow")
    # Coiled root bundle
    cv.rect(39, 23, 41, 26, c("straw", 2))
    cv.hline(39, 40, 23, c("straw", 4))
    cv.dot(40, 25, c("moss", 4))

    # --- SHELF 3 CONTENTS (y=28..33) ---
    # Left Bay (x=6..22): Dense apothecary test-phial rack + bulbous cyan bottle
    cv.rect(6, 31, 14, 33, c("darkwood", 2))
    for vx, vramp in ((7, "red"), (9, "teal"), (11, "yellow"), (13, "green")):
        cv.vline(vx, 29, 32, c(vramp, 4))
        cv.dot(vx, 29, c("white", 6))
    draw_small_bottle(cv, 16, 33, 4, 5, "teal", c("cedar", 5))
    cv.rect(20, 30, 21, 33, c("moss", 4))

    # Right Bay (x=25..41): Amber & emerald flasks, crystal jar, coiled herbs
    draw_small_bottle(cv, 26, 33, 3, 5, "orange", c("yellow", 4))
    draw_small_bottle(cv, 30, 33, 3, 5, "green")
    cv.rect(34, 29, 37, 33, c("glass", 4))
    cv.vline(34, 29, 33, c("glass", 6))
    cv.hline(35, 36, 28, c("cedar", 4))
    cv.dot(35, 31, c("teal", 5))
    cv.rect(38, 30, 41, 33, c("moss", 3))
    cv.hline(38, 40, 30, c("foliage", 5))

    # --- LOWER APOTHECARY HERB DRAWERS & PLINTH (x=3..44, y=36..45) ---
    cv.rect(3, 36, 44, 45, c("darkwood", 1))
    cv.vline(3, 36, 44, c("darkwood", 0))
    cv.vline(4, 36, 43, c("darkwood", 3))
    cv.vline(44, 36, 44, c("darkwood", 0))
    # 2 rows x 4 columns of apothecary drawers
    drawer_cols = [(6, 13), (15, 22), (25, 32), (34, 41)]
    for dy0, dy1 in ((36, 38), (40, 42)):
        for dx0, dx1 in drawer_cols:
            cv.rect(dx0, dy0, dx1, dy1, c("darkwood", 3))
            cv.hline(dx0, dx1, dy0, c("wood", 3))
            cv.hline(dx0, dx1, dy1, c("darkwood", 0))
            # Brass pull knob (strictly 2px geometric pull, zero text)
            mx = (dx0 + dx1) // 2
            cv.dot(mx, dy0 + 1, c("yellow", 5))
            cv.dot(mx + 1, dy0 + 1, c("yellow", 3))

    # Carved dark-oak base plinth & bracket feet (y=43..45)
    cv.hline(3, 44, 43, c("darkwood", 2))
    cv.hline(3, 44, 44, c("darkwood", 0))
    # Recessed toe-kick center so corner bracket feet stand out
    cv.hline(10, 37, 45, c("kuro", 0))
    cv.hline(3, 9, 45, c("darkwood", 0))
    cv.hline(38, 44, 45, c("darkwood", 0))

    return cv


# ==============================================================================
# 3. wz-ogv2-mandrake-potting-table.png (48x32, 3x2)
# ==============================================================================
def build_mandrake_potting_table() -> Canvas:
    cv = Canvas(48, 32)

    # Ground contact shadow (y=28..30)
    cv.rect(4, 28, 44, 29, c("kuro", 0))
    cv.hline(5, 43, 30, c("soil", 0))
    cv.clear(4, 29)
    cv.clear(44, 28)

    # Back Trestle Legs & Slatted Lower Greenhouse Shelf (y=19..28)
    for lx in (8, 37):
        cv.rect(lx, 19, lx + 1, 27, c("darkwood", 2))
    # Slatted lower shelf (x=6..40, y=23..26)
    cv.rect(6, 23, 40, 26, c("wood", 2))
    cv.hline(6, 40, 23, c("wood", 4))
    cv.hline(6, 40, 26, c("darkwood", 0))
    for sx in range(9, 39, 5):
        cv.vline(sx, 23, 25, c("darkwood", 1))
    # Props on lower shelf: stacked spare terracotta pots & compost sack
    cv.rect(10, 20, 14, 23, c("brick", 3))
    cv.hline(9, 15, 20, c("brick", 5))
    cv.vline(14, 20, 23, c("brick", 1))
    cv.rect(28, 20, 34, 23, c("straw", 2))
    cv.hline(29, 33, 20, c("straw", 4))
    cv.dot(31, 21, c("moss", 3))

    # Front Stout Wooden Legs (x=4..6 and x=40..42, y=18..29)
    for lx in (4, 40):
        cv.rect(lx, 18, lx + 2, 29, c("wood", 3))
        cv.vline(lx, 18, 28, c("wood", 5))
        cv.vline(lx + 2, 18, 29, c("darkwood", 0))
        cv.hline(lx, lx + 2, 29, c("darkwood", 0))

    # Raised Greenhouse Backboard Rim (x=3..35, y=5..7)
    cv.rect(3, 5, 35, 7, c("wood", 3))
    cv.hline(3, 35, 5, c("cedar", 5))
    cv.hline(3, 35, 7, c("darkwood", 1))
    cv.vline(3, 5, 7, c("wood", 1))
    cv.vline(35, 5, 7, c("darkwood", 0))

    # --- CLEAR 3/4 GREENHOUSE TABLETOP PLANE (x=2..43, y=7..16 — 10px deep!) ---
    cv.rect(2, 7, 43, 16, c("wood", 4))
    cv.clear(2, 7)
    cv.clear(43, 7)
    cv.vline(2, 8, 16, c("wood", 1))
    cv.vline(3, 8, 15, c("cedar", 4))
    cv.vline(43, 8, 16, c("darkwood", 0))
    cv.vline(42, 8, 16, c("wood", 2))
    # Plank seams & greenhouse damp moss patches
    cv.hline(3, 42, 10, c("wood", 2))
    cv.hline(4, 38, 11, c("cedar", 4))
    cv.hline(3, 42, 14, c("wood", 2))
    cv.hline(5, 25, 15, c("wood", 5))
    cv.hline(12, 16, 9, c("moss", 2))
    cv.dot(13, 15, c("moss", 3))

    # Front Edge Apron (x=2..43, y=17..19)
    cv.hline(2, 43, 17, c("cedar", 4))
    cv.hline(2, 43, 18, c("wood", 3))
    cv.hline(2, 43, 19, c("darkwood", 1))
    cv.dot(43, 17, c("darkwood", 0))
    cv.dot(43, 18, c("darkwood", 0))

    # --- LEFT PROPS: Terracotta Pots Sprouting Tufted Green Mandrake Leaves ---
    # Rear Terracotta Pot 2 (x=11..16, y=7..12)
    cv.rect(12, 8, 15, 12, c("brick", 3))
    cv.vline(12, 8, 12, c("brick", 5))
    cv.vline(15, 8, 12, c("brick", 1))
    cv.hline(11, 16, 7, c("brick", 5))
    cv.hline(11, 16, 8, c("brick", 2))
    cv.hline(12, 15, 7, c("soil", 1))
    # Tufted Mandrake Leaf Rosette 2 (x=10..17, y=1..6)
    leaf2_pts = [
        (13, 1, 5), (14, 1, 4),
        (11, 2, 5), (13, 2, 6), (14, 2, 5), (16, 2, 4),
        (10, 3, 4), (12, 3, 5), (13, 3, 4), (15, 3, 5), (17, 3, 3),
        (11, 4, 3), (12, 4, 4), (13, 4, 3), (14, 4, 4), (16, 4, 2),
        (12, 5, 2), (13, 5, 4), (14, 5, 3), (15, 5, 2),
        (12, 6, 1), (13, 6, 3), (14, 6, 2),
    ]
    for lx, ly, li in leaf2_pts:
        cv.dot(lx, ly, c("foliage", li))

    # Front-Left Terracotta Pot 1 (x=5..11, y=9..15)
    cv.hline(6, 11, 15, c("wood", 1))
    cv.rect(6, 10, 10, 14, c("brick", 4))
    cv.vline(6, 10, 14, c("brick", 5))
    cv.vline(9, 10, 14, c("brick", 2))
    cv.vline(10, 10, 14, c("brick", 1))
    cv.hline(6, 10, 14, c("brick", 1))
    cv.hline(5, 11, 9, c("brick", 5))
    cv.hline(5, 11, 10, c("brick", 2))
    cv.hline(6, 10, 9, c("soil", 0))
    # Lush Tufted Mandrake Leaf Rosette 1 (x=4..12, y=3..8)
    leaf1_pts = [
        (7, 3, 6), (9, 3, 5),
        (5, 4, 5), (7, 4, 5), (8, 4, 6), (10, 4, 4),
        (4, 5, 4), (6, 5, 5), (8, 5, 4), (9, 5, 5), (11, 5, 3),
        (5, 6, 3), (7, 6, 4), (8, 6, 3), (10, 6, 3),
        (6, 7, 2), (7, 7, 4), (8, 7, 3), (9, 7, 2),
        (7, 8, 2), (8, 8, 3), (9, 8, 1),
    ]
    for lx, ly, li in leaf1_pts:
        cv.dot(lx, ly, c("foliage", li))

    # --- CENTER PROP: Rich Dark Loamy Soil Pile & Mandrake Root Tuber (x=15..25, y=9..15) ---
    cv.ellipse_fill(20.0, 13.0, 5.2, 2.5, c("soil", 1))
    cv.ellipse_fill(19.8, 12.4, 4.0, 2.0, c("soil", 2))
    cv.ellipse_fill(19.2, 11.8, 2.5, 1.3, c("soil", 3))
    cv.dot(18, 11, c("soil", 4))
    cv.dot(21, 13, c("soil", 0))
    cv.dot(16, 14, c("soil", 0))
    cv.dot(24, 14, c("soil", 2))
    # Small gnarled mandrake root resting on the soil mound + green sprout tuft
    cv.hline(19, 22, 12, c("earth", 4))
    cv.hline(20, 22, 13, c("earth", 3))
    cv.dot(19, 11, c("earth", 5))
    cv.dot(18, 10, c("foliage", 5))
    cv.dot(17, 9, c("foliage", 6))
    cv.dot(19, 9, c("foliage", 4))
    # Hand trowel stuck beside soil
    cv.line(23, 10, 25, 8, c("cedar", 5))
    cv.hline(22, 23, 11, c("steel", 4))

    # --- CENTER-RIGHT PROP: Padded Herbology Earmuffs (x=25..33, y=10..15) ---
    # Curved spring metal/leather headband
    cv.hline(27, 31, 10, c("steel", 4))
    cv.dot(26, 11, c("steel", 3))
    cv.dot(32, 11, c("steel", 2))
    cv.hline(27, 31, 11, c("kuro", 2))
    # Left plush earmuff pad (x=25..27, y=12..15)
    cv.rect(25, 12, 27, 15, c("pink", 3))
    cv.dot(25, 12, c("pink", 5))
    cv.dot(26, 12, c("pink", 4))
    cv.vline(27, 13, 15, c("red", 2))
    cv.dot(26, 15, c("pink", 1))
    # Right plush earmuff pad (x=31..33, y=12..15)
    cv.rect(31, 12, 33, 15, c("pink", 3))
    cv.dot(31, 12, c("pink", 5))
    cv.dot(32, 12, c("pink", 4))
    cv.vline(33, 13, 15, c("red", 2))
    cv.dot(32, 15, c("pink", 1))

    # --- RIGHT PROP: Polished Copper Watering Can (x=32..44, y=6..15) ---
    # Bench shadow
    cv.hline(36, 42, 15, c("wood", 1))
    # Cylindrical copper tank (x=36..41, y=8..14)
    cv.rect(36, 8, 41, 14, c("orange", 3))
    cv.vline(36, 9, 14, c("orange", 4))
    cv.vline(37, 9, 13, c("orange", 5))
    cv.dot(37, 10, c("yellow", 5))  # bright copper sheen
    cv.vline(40, 9, 14, c("orange", 2))
    cv.vline(41, 8, 14, c("orange", 1))
    cv.hline(36, 41, 14, c("orange", 1))
    # 3/4 Top rim & dark water opening of can
    cv.hline(36, 41, 8, c("yellow", 4))
    cv.hline(37, 40, 8, c("orange", 0))
    cv.hline(37, 39, 7, c("orange", 4))
    # Rear curved copper handle (x=42..43, y=8..13)
    cv.hline(41, 43, 8, c("orange", 3))
    cv.vline(43, 9, 12, c("orange", 2))
    cv.hline(41, 42, 13, c("orange", 1))
    # Long angled copper spout & brass rose sprinkler head (x=32..35, y=6..12)
    cv.line(35, 12, 33, 8, c("orange", 4))
    cv.line(35, 13, 33, 9, c("orange", 2))
    # Brass rose head
    cv.rect(32, 6, 33, 8, c("yellow", 4))
    cv.dot(32, 6, c("white", 6))
    cv.dot(33, 8, c("yellow", 2))

    return cv


# ==============================================================================
# 4. wz-ogv2-wand-boxes-counter.png (48x48, 3x3)
# ==============================================================================
def build_wand_boxes_counter() -> Canvas:
    cv = Canvas(48, 48)

    # Ground contact shadow beneath foreground counter (y=45..47)
    cv.rect(3, 45, 45, 46, c("kuro", 0))
    cv.hline(4, 44, 47, c("ink", 0))
    cv.clear(3, 46)
    cv.clear(45, 45)

    # --- REAR TALL WANDMAKER CUBBY SHELF (x=4..43, y=2..27) ---
    # Clear 3/4 Top Roof Plane of Tall Shelf (x=4..43, y=2..8)
    cv.rect(5, 2, 42, 7, c("darkwood", 3))
    cv.hline(5, 42, 2, c("darkwood", 0))
    cv.hline(5, 42, 3, c("wood", 4))
    cv.vline(4, 3, 8, c("darkwood", 1))
    cv.vline(43, 3, 8, c("darkwood", 0))
    cv.hline(5, 42, 5, c("darkwood", 4))
    cv.hline(5, 42, 7, c("darkwood", 2))
    # Stacked spare wand boxes resting diagonally/flat on the 3/4 shelf roof
    cv.rect(9, 2, 16, 5, c("navy", 3))
    cv.hline(9, 16, 2, c("blue", 4))
    cv.dot(12, 4, c("yellow", 4))
    cv.rect(28, 3, 36, 6, c("maple", 3))
    cv.hline(28, 36, 3, c("red", 4))
    cv.rect(30, 1, 37, 3, c("yellow", 3))
    cv.hline(30, 37, 1, c("yellow", 5))

    # Molded cornice front edge (y=8..9)
    cv.hline(3, 44, 8, c("wood", 4))
    cv.hline(3, 44, 9, c("darkwood", 1))
    cv.dot(4, 8, c("yellow", 4))
    cv.dot(43, 8, c("yellow", 3))

    # Cubby Grid Frame (x=4..43, y=10..26)
    cv.rect(4, 10, 43, 26, c("ink", 0))
    cv.vline(4, 10, 26, c("darkwood", 1))
    cv.vline(5, 10, 26, c("wood", 3))
    cv.vline(42, 10, 26, c("darkwood", 2))
    cv.vline(43, 10, 26, c("darkwood", 0))
    # Horizontal shelf dividers at y=14, 19, 24
    for sy in (14, 19, 24):
        cv.hline(5, 42, sy, c("darkwood", 3))
    # Vertical cubby dividers creating 5 columns
    cubby_cols = [(6, 12), (14, 20), (22, 26), (28, 34), (36, 41)]
    for vx in (13, 21, 27, 35):
        cv.vline(vx, 10, 26, c("darkwood", 2))

    # Crammed Colorful Narrow Wand Boxes inside every cubby (zero letters/numerals)
    box_palettes = [
        [("maple", "yellow"), ("navy", "cream"), ("green", "yellow"), ("orange", "cream"), ("pink", "yellow")],
        [("teal", "cream"), ("red", "yellow"), ("yellow", "white"), ("navy", "yellow"), ("maple", "cream")],
        [("blue", "white"), ("green", "cream"), ("maple", "yellow"), ("teal", "yellow"), ("orange", "yellow")],
        [("navy", "cream"), ("yellow", "white"), ("red", "cream"), ("green", "yellow"), ("blue", "yellow")],
    ]
    cubby_rows = [(10, 13), (15, 18), (20, 23), (25, 26)]
    for r_idx, (ry0, ry1) in enumerate(cubby_rows):
        for c_idx, (cx0, cx1) in enumerate(cubby_cols):
            main_r, seal_r = box_palettes[r_idx][c_idx]
            # Split each cubby horizontally into 2 stacked narrow wand-box ends
            ymid = ry0 + (ry1 - ry0) // 2
            # Top narrow wand box in cubby
            cv.rect(cx0, ry0, cx1, ymid, c(main_r, 3))
            cv.hline(cx0, cx1 - 1, ry0, c(main_r, 4))
            cv.dot(cx1, ry0, c(main_r, 1))
            cv.dot((cx0 + cx1) // 2, ry0 + (1 if ymid > ry0 else 0), c(seal_r, 5))
            # Bottom narrow wand box in cubby (alternating complementary jewel tone)
            if ry1 > ymid:
                alt_r, alt_seal = box_palettes[(r_idx + 1) % 4][(c_idx + 2) % 5]
                cv.rect(cx0, ymid + 1, cx1, ry1, c(alt_r, 2))
                cv.hline(cx0, cx1 - 1, ymid + 1, c(alt_r, 4))
                cv.dot(cx0 + 1, ry1, c(alt_seal, 4))

    # Two protruding wand boxes sticking out slightly from cubbies for depth
    cv.rect(14, 15, 19, 17, c("red", 4))
    cv.hline(14, 19, 15, c("red", 5))
    cv.hline(14, 19, 18, c("ink", 0))
    cv.dot(16, 16, c("yellow", 5))

    # --- FOREGROUND WANDMAKER SHOP COUNTER (x=2..45, y=26..45) ---
    # Wide 3/4 Polished Walnut Countertop Plane (x=2..45, y=26..35 — 10px deep!)
    cv.rect(2, 26, 45, 35, c("wood", 4))
    cv.clear(2, 26)
    cv.clear(45, 26)
    cv.hline(3, 44, 26, c("darkwood", 1))
    cv.hline(3, 44, 27, c("cedar", 5))
    cv.vline(2, 27, 35, c("wood", 1))
    cv.vline(3, 27, 34, c("cedar", 5))
    cv.vline(45, 27, 35, c("darkwood", 0))
    cv.vline(44, 27, 35, c("wood", 2))
    # Subtle polished grain lines on countertop
    cv.hline(4, 43, 30, c("wood", 5))
    cv.hline(4, 43, 33, c("wood", 3))
    cv.hline(4, 43, 34, c("cedar", 4))

    # Countertop Left Prop: Two narrow wand boxes laid out during wand-fitting (x=5..13, y=28..33)
    cv.rect(5, 28, 12, 30, c("navy", 3))
    cv.hline(5, 12, 28, c("blue", 4))
    cv.hline(6, 11, 29, c("cream", 5))  # open box plush interior
    cv.rect(6, 31, 13, 33, c("green", 3))
    cv.hline(6, 13, 31, c("green", 4))
    cv.dot(9, 32, c("yellow", 4))

    # Countertop Center Star Prop: Crimson Velvet Cushion & Luminous Wand (x=16..33, y=27..34)
    # Cushion shadow
    cv.hline(17, 31, 34, c("darkwood", 1))
    # Plush crimson velvet cushion (x=16..30, y=28..33)
    cv.rect(16, 28, 30, 33, c("red", 3))
    cv.hline(17, 29, 28, c("red", 4))
    cv.hline(18, 26, 29, c("red", 5))
    cv.hline(16, 30, 33, c("maple", 1))
    cv.vline(16, 29, 32, c("red", 4))
    cv.vline(30, 29, 32, c("maple", 2))
    # Golden corner tassels on velvet cushion
    for tx, ty in ((15, 28), (31, 28), (15, 33), (31, 33)):
        cv.dot(tx, ty, c("yellow", 4))
    # Carved wooden wand resting diagonally across the crimson velvet + luminous wand tip
    cv.line(18, 31, 29, 29, c("cedar", 5))
    cv.dot(18, 31, c("wood", 2))  # carved wand pommel
    cv.dot(19, 31, c("cedar", 6))
    cv.dot(24, 30, c("cedar", 4))
    # Luminous arcane spark & halo at wand tip (x=29..33, y=27..31)
    cv.dot(30, 29, c("white", 6))
    cv.dot(31, 29, c("white", 6))
    cv.dot(30, 28, c("yellow", 5))
    cv.dot(31, 28, c("teal", 5))
    cv.dot(32, 29, c("yellow", 5))
    cv.dot(30, 30, c("yellow", 5))
    cv.dot(29, 28, c("yellow", 4))
    cv.dot(32, 27, c("teal", 4))
    cv.dot(33, 29, c("yellow", 4))

    # Countertop Right Prop: Coiled brass wand-measuring tape & brass stand (x=36..41, y=28..32)
    cv.rect(37, 29, 40, 32, c("yellow", 3))
    cv.hline(37, 40, 29, c("yellow", 5))
    cv.dot(38, 30, c("white", 6))
    cv.hline(35, 37, 32, c("cream", 4))

    # Counter Front Molded Apron & Carved Wainscot Panels (x=2..45, y=35..45)
    cv.hline(2, 45, 35, c("cedar", 4))
    cv.hline(2, 45, 36, c("darkwood", 1))
    cv.rect(3, 37, 44, 45, c("darkwood", 2))
    cv.vline(3, 37, 45, c("darkwood", 0))
    cv.vline(4, 37, 43, c("wood", 3))
    cv.vline(44, 37, 45, c("darkwood", 0))
    # 3 recessed wainscot panels with brass corner studs
    for px0, px1 in ((6, 16), (19, 28), (31, 41)):
        cv.rect(px0, 38, px1, 42, c("darkwood", 3))
        cv.hline(px0, px1, 38, c("darkwood", 0))
        cv.vline(px0, 38, 42, c("darkwood", 0))
        cv.hline(px0 + 1, px1, 42, c("wood", 3))
        cv.vline(px1, 39, 42, c("wood", 3))
        cv.dot(px0 + 1, 39, c("yellow", 4))
        cv.dot(px1 - 1, 39, c("yellow", 3))

    # Heavy shop counter plinth base (y=44..45)
    cv.hline(2, 45, 44, c("darkwood", 1))
    cv.hline(2, 45, 45, c("darkwood", 0))

    return cv


# ==============================================================================
# 5. wz-ogv2-chained-grimoire-shelves.png (48x48, 3x3)
# ==============================================================================
def build_chained_grimoire_shelves() -> Canvas:
    cv = Canvas(48, 48)

    # Ground contact shadow (y=44..46)
    cv.rect(4, 45, 45, 46, c("kuro", 0))
    cv.hline(5, 44, 47, c("ink", 0))
    cv.clear(4, 46)
    cv.clear(45, 45)

    # --- CLEAR 3/4 GOTHIC TOP ROOF PLANE (x=3..44, y=2..11 — 10px deep!) ---
    cv.rect(4, 3, 43, 10, c("darkwood", 2))
    cv.clear(4, 3)
    cv.clear(43, 3)
    cv.hline(5, 42, 3, c("kuro", 0))
    cv.hline(5, 42, 4, c("wood", 3))
    cv.vline(4, 4, 10, c("darkwood", 1))
    cv.vline(5, 4, 9, c("wood", 3))
    cv.vline(43, 4, 10, c("darkwood", 0))
    # Iron straps & plank joints across the 3/4 gothic top roof
    cv.hline(6, 41, 6, c("darkwood", 3))
    cv.hline(6, 41, 8, c("darkwood", 1))
    for ix in (10, 23, 37):
        cv.rect(ix, 3, ix + 1, 10, c("kuro", 3))
        cv.vline(ix, 4, 9, c("steel", 4))
    # Gothic wrought-iron corner finials at x=4..5 and x=42..43 (y=1..3)
    for fx in (5, 23, 42):
        cv.vline(fx, 1, 3, c("kuro", 2))
        cv.dot(fx, 1, c("steel", 5))

    # Heavy Gothic Stepped Cornice & Pointed Arch Frieze (x=2..45, y=10..13)
    cv.hline(2, 45, 10, c("kuro", 4))
    cv.hline(2, 45, 11, c("darkwood", 3))
    cv.hline(2, 45, 12, c("darkwood", 1))
    cv.hline(3, 44, 13, c("kuro", 0))
    for ax in range(7, 41, 6):
        cv.dot(ax, 12, c("wood", 3))
        cv.dot(ax + 1, 11, c("steel", 4))

    # --- GOTHIC BOOKCASE BODY & THREE SHELVES OF GLOWING GRIMOIRES (x=3..44, y=14..41) ---
    cv.rect(3, 14, 44, 41, c("ink", 0))
    # Iron-bound side piers (x=3..6 and x=41..44)
    for px0, px1 in ((3, 6), (41, 44)):
        cv.rect(px0, 14, px1, 41, c("darkwood", 2))
        cv.vline(px0, 14, 41, c("kuro", 0))
        cv.vline(px0 + 1, 14, 40, c("wood", 3 if px0 == 3 else 2))
        cv.vline(px1, 14, 41, c("kuro", 0))
        # Iron rivet studs along piers
        for ry in (16, 22, 28, 34, 39):
            cv.dot(px0 + 2, ry, c("steel", 4))

    # Shelf planks at y=22, y=31, y=40
    for sy in (22, 31, 40):
        cv.hline(6, 41, sy, c("wood", 2))
        cv.hline(6, 41, sy + 1, c("kuro", 0))

    # Helper to draw thick ancient grimoires on a shelf (strictly jewel/glow dots, zero text)
    def fill_grimoire_row(
        y_bot: int,
        specs: list[tuple[int, int, int, str, str | None]],
    ) -> None:
        for gx, gw, gh, ramp_name, glow_ramp in specs:
            yt = y_bot - gh + 1
            cv.rect(gx, yt, gx + gw - 1, y_bot, c(ramp_name, 2))
            cv.vline(gx, yt, y_bot, c(ramp_name, 4))
            cv.vline(gx + gw - 1, yt, y_bot, c(ramp_name, 0))
            cv.hline(gx, gx + gw - 1, yt, c("cream", 4))  # parchment top edge
            # Raised spine ribs
            if gh >= 6:
                cv.hline(gx, gx + gw - 1, yt + 2, c(ramp_name, 3))
                cv.hline(gx, gx + gw - 1, y_bot - 1, c(ramp_name, 3))
            # Glowing arcane spine gem (1-2px jewel dot)
            if glow_ramp is not None:
                mx = gx + gw // 2
                my = yt + gh // 2
                cv.dot(mx, my, c(glow_ramp, 5))
                if gh >= 7:
                    cv.dot(mx, my + 1, c(glow_ramp, 3))

    # Shelf 1 Grimoires (y_bot=21)
    fill_grimoire_row(
        21,
        [
            (7, 4, 7, "maple", "yellow"),
            (11, 3, 6, "navy", "teal"),
            (14, 4, 7, "cha", "green"),
            (18, 3, 7, "kuro", "pink"),
            (21, 5, 7, "red", "yellow"),
            (26, 4, 6, "navy", "teal"),
            (30, 4, 7, "darkwood", "orange"),
            (34, 3, 6, "maple", "teal"),
            (37, 4, 7, "blue", "yellow"),
        ],
    )

    # Shelf 2 Grimoires (y_bot=30) — eerie emerald/cyan glowing forbidden tomes
    fill_grimoire_row(
        30,
        [
            (7, 4, 8, "navy", "teal"),
            (11, 4, 7, "cha", "yellow"),
            (15, 4, 8, "maple", "red"),
            (19, 5, 8, "green", "teal"),
            (24, 5, 8, "kuro", "green"),
            (29, 4, 7, "red", "yellow"),
            (33, 4, 8, "navy", "pink"),
            (37, 4, 7, "cha", "teal"),
        ],
    )

    # Shelf 3 Grimoires (y_bot=39) — massive folio volumes
    fill_grimoire_row(
        39,
        [
            (7, 5, 8, "cha", "orange"),
            (12, 4, 7, "maple", "yellow"),
            (16, 4, 8, "navy", "teal"),
            (20, 4, 7, "kuro", "green"),
            (24, 4, 8, "maple", "yellow"),
            (28, 5, 8, "blue", "teal"),
            (33, 4, 7, "darkwood", "pink"),
            (37, 4, 8, "red", "yellow"),
        ],
    )

    # --- HEAVY CROSSED WROUGHT-IRON CHAINS & BRASS PADLOCK (Foreground Star Feature) ---
    # Iron anchor rings bolted into the gothic side piers
    for rx, ry in ((5, 16), (42, 16), (5, 38), (42, 38), (5, 27), (42, 27)):
        cv.rect(rx - 1, ry - 1, rx + 1, ry + 1, c("kuro", 1))
        cv.dot(rx - 1, ry - 1, c("steel", 5))
        cv.dot(rx, ry - 1, c("steel", 4))

    def draw_chain_span(x0: int, y0: int, x1: int, y1: int) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(steps + 1):
            t = i / max(1, steps)
            cx = int(round(x0 + (x1 - x0) * t))
            cy = int(round(y0 + (y1 - y0) * t))
            # Dark iron shadow outline underneath each link
            cv.dot(cx, cy + 1, c("kuro", 0))
            cv.dot(cx, cy - 1, c("kuro", 1))
            # Alternating bright/mid iron links so individual chain links read clearly
            if (i // 2) % 2 == 0:
                cv.dot(cx, cy, c("steel", 5))
                cv.dot(cx, cy - 1, c("steel", 3))
            else:
                cv.dot(cx, cy, c("steel", 2))
                cv.dot(cx + (1 if x1 > x0 else -1), cy, c("kuro", 3))

    # Diagonal X chains + horizontal waist chain converging at central padlock
    draw_chain_span(6, 27, 41, 27)
    draw_chain_span(6, 16, 41, 38)
    draw_chain_span(41, 16, 6, 38)

    # Central Heavy Brass Padlock (x=20..27, y=23..34)
    # Padlock shadow
    cv.rect(21, 28, 27, 34, c("kuro", 0))
    # Hardened steel shackle loop (x=22..25, y=23..27)
    cv.hline(22, 25, 23, c("steel", 5))
    cv.vline(21, 24, 27, c("steel", 5))
    cv.vline(26, 24, 27, c("steel", 3))
    cv.dot(22, 23, c("white", 6))
    # Chunky beveled brass lock body (x=20..27, y=27..33)
    cv.rect(20, 27, 27, 33, c("yellow", 3))
    cv.hline(20, 27, 27, c("yellow", 5))
    cv.vline(20, 27, 32, c("yellow", 4))
    cv.vline(27, 28, 33, c("yellow", 1))
    cv.hline(20, 27, 33, c("orange", 1))
    cv.dot(21, 28, c("white", 6))
    # Dark keyhole slot with faint glowing cyan ward
    cv.dot(23, 29, c("kuro", 0))
    cv.dot(24, 29, c("teal", 5))
    cv.vline(23, 30, 31, c("kuro", 0))

    # Heavy Gothic Stepped Plinth Base & Iron Corner Shoes (x=2..45, y=42..45)
    cv.hline(2, 45, 42, c("darkwood", 3))
    cv.hline(2, 45, 43, c("darkwood", 1))
    cv.hline(3, 44, 44, c("kuro", 0))
    for sx0, sx1 in ((2, 7), (40, 45)):
        cv.rect(sx0, 42, sx1, 45, c("kuro", 2))
        cv.hline(sx0, sx1, 42, c("steel", 4))
        cv.hline(sx0, sx1, 45, c("kuro", 0))

    return cv


# ==============================================================================
# 6. wz-ogv2-pensieve-basin-stand.png (32x32, 2x2)
# ==============================================================================
def build_pensieve_basin_stand() -> Canvas:
    cv = Canvas(32, 32)

    # Elliptical grounded floor shadow beneath stone pedestal (y=26..30)
    cv.ellipse_fill(16.5, 28.0, 10.5, 2.6, c("kuro", 0))
    cv.ellipse_fill(16.0, 27.5, 9.2, 2.0, c("pavement", 0))

    # --- STEPPED OCTAGONAL CARVED STONE BASE (x=6..25, y=23..29) ---
    # Lower plinth step
    cv.ellipse_fill(15.5, 26.8, 9.6, 2.4, c("stone", 1))
    cv.ellipse_ring(15.5, 26.8, 9.6, 2.4, 8.2, 1.6, c("pavement", 0))
    cv.hline(8, 17, 25, c("stone", 4))
    cv.hline(17, 23, 28, c("pavement", 1))
    # Upper plinth step
    cv.ellipse_fill(15.5, 24.8, 7.6, 2.0, c("stone", 3))
    cv.hline(9, 17, 23, c("stone", 5))
    cv.hline(16, 22, 26, c("stone", 1))

    # --- FLUTED RUNIC STONE PEDESTAL COLUMN (x=10..21, y=16..24) ---
    cv.rect(10, 16, 21, 24, c("stone", 2))
    cv.vline(10, 17, 23, c("stone", 0))
    cv.vline(11, 17, 23, c("stone", 5))
    cv.vline(12, 17, 23, c("concrete", 5))
    cv.vline(14, 17, 23, c("stone", 1))  # fluting groove
    cv.vline(15, 17, 23, c("stone", 4))
    cv.vline(17, 17, 23, c("stone", 1))  # fluting groove
    cv.vline(18, 17, 23, c("stone", 3))
    cv.vline(20, 17, 23, c("pavement", 1))
    cv.vline(21, 17, 23, c("pavement", 0))
    # Carved stone collar ring with glowing cyan runic dots (strictly geometric, zero letters)
    cv.hline(10, 21, 19, c("pavement", 2))
    cv.hline(11, 19, 20, c("stone", 4))
    for rx in (12, 15, 18):
        cv.dot(rx, 19, c("teal", 4))
    cv.dot(15, 19, c("teal", 5))

    # --- WIDE SHALLOW CARVED STONE BOWL UNDERSIDE (x=3..28, y=11..17) ---
    cv.ellipse_fill(15.5, 12.2, 12.6, 5.6, c("stone", 2))
    cv.ellipse_ring(15.5, 12.2, 12.6, 5.6, 11.2, 4.5, c("pavement", 0))
    # Smooth underside shading from left stone highlight to right shadow
    for y in range(13, 18):
        for x in range(4, 28):
            if cv.px[x, y][3] == 255 and y >= 14:
                if x < 12:
                    cv.dot(x, y, c("stone", 3))
                elif x > 19:
                    cv.dot(x, y, c("pavement", 1))
    cv.hline(9, 22, 17, c("pavement", 0))

    # --- WIDE 3/4 CIRCULAR CARVED RUNIC RIM (cx=15.5, cy=9.8, rx=13.2, ry=6.2) ---
    for y in range(3, 17):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.2
            dy = (y - 9.8) / 6.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d >= 0.84:
                    # Outer material contour
                    col = c("stone", 0) if (dx + dy > 0.1) else c("pavement", 2)
                else:
                    # Directional top-left daylight across flat stone rim
                    light = -dx * 0.65 - dy * 0.75
                    if light > 0.35:
                        col = c("concrete", 6)
                    elif light > 0.05:
                        col = c("stone", 5)
                    elif light > -0.25:
                        col = c("stone", 4)
                    else:
                        col = c("stone", 3)
                cv.dot(x, y, col)

    # Geometric carved runic inlays around the flat stone rim (1px/2px chevrons & cyan glints, zero letters)
    rim_inlays = [
        (15, 4, "teal", 4), (10, 5, "pavement", 2), (21, 5, "teal", 3),
        (6, 7, "teal", 4), (25, 7, "pavement", 2),
        (4, 10, "pavement", 2), (27, 10, "teal", 4),
        (6, 12, "teal", 3), (25, 12, "pavement", 1),
        (11, 14, "teal", 4), (20, 14, "pavement", 1), (16, 15, "teal", 5),
    ]
    for rx, ry, rr, ri in rim_inlays:
        cv.dot(rx, ry, c(rr, ri))

    # --- INNER BASIN CAVITY & SWIRLING LUMINOUS SILVER-CYAN MEMORY STRANDS ---
    # Inner dark stone lip wall (visible along north arc y=6..8)
    cv.ellipse_fill(15.5, 10.0, 9.6, 4.3, c("glass", 1))
    for x in range(7, 25):
        for y in range(6, 9):
            dx = (x - 15.5) / 9.6
            dy = (y - 10.0) / 4.3
            if dx * dx + dy * dy <= 1.0 and y <= 7:
                cv.dot(x, y, c("glass", 0))

    # Liquid silver-cyan memory pool surface (cx=15.5, cy=10.3, rx=9.2, ry=3.9)
    for y in range(6, 15):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.2
            dy = (y - 10.3) / 3.9
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                r = math.sqrt(r2)
                theta = math.atan2(dy, dx)
                # Logarithmic spiral wave for swirling memory strands
                swirl = math.sin(theta * 2.0 + r * 5.2)
                if r < 0.22:
                    col = c("white", 6)
                elif swirl > 0.58:
                    col = c("coolwhite", 5) if r < 0.65 else c("glass", 6)
                elif swirl > 0.15:
                    col = c("teal", 5) if (x + y) % 2 == 0 else c("glass", 5)
                elif swirl > -0.30:
                    col = c("glass", 4) if r < 0.7 else c("teal", 3)
                else:
                    col = c("glass", 2) if r < 0.8 else c("teal", 1)
                cv.dot(x, y, col)

    # Crisp hand-placed luminous vortex highlights & rising silvery memory wisps
    cv.hline(14, 17, 10, c("white", 6))
    cv.dot(12, 9, c("white", 6))
    cv.dot(13, 9, c("coolwhite", 5))
    cv.dot(19, 11, c("white", 6))
    cv.dot(18, 11, c("teal", 5))
    cv.dot(10, 11, c("teal", 5))
    cv.dot(21, 9, c("glass", 6))
    # Ethereal memory strand rising gently above the Pensieve surface (y=4..7)
    cv.dot(14, 7, c("white", 6))
    cv.dot(13, 6, c("glass", 6))
    cv.dot(14, 5, c("teal", 5))
    cv.dot(18, 6, c("coolwhite", 5))

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("wz-ogv2-cauldron-brewing-bench.png", (48, 32), build_cauldron_brewing_bench),
        ("wz-ogv2-potion-vial-cabinet.png", (48, 48), build_potion_vial_cabinet),
        ("wz-ogv2-mandrake-potting-table.png", (48, 32), build_mandrake_potting_table),
        ("wz-ogv2-wand-boxes-counter.png", (48, 48), build_wand_boxes_counter),
        ("wz-ogv2-chained-grimoire-shelves.png", (48, 48), build_chained_grimoire_shelves),
        ("wz-ogv2-pensieve-basin-stand.png", (32, 32), build_pensieve_basin_stand),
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
            f"{filename:36s} | {rep.width}x{rep.height} | opaque={rep.opaque_pixels:4d} "
            f"| colors={rep.unique_colors:2d} | pv={rep.palette_violations} "
            f"| av={rep.alpha_violations} | pure_black={rep.pure_black_pixels} "
            f"| pixel_sha256={rep.pixel_sha256} | {status}"
        )
        if not rep.ok:
            failed = True

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
