#!/usr/bin/env python3
"""OGv2 Phase-4 P4-10: Japanese Shitamachi & Residential Street-Life Props (Pure 1-Pass).

Generates 6 1x pixel-art sprites locked to harness/object-gen-v2/palettes/fable-city.json:
  1. jp-ogv2-propane-pair.png        (16x32) - Twin 50kg LP Gas Cylinders, Chains & Cream Meter
  2. jp-ogv2-shitamachi-pots.png     (32x16) - Shitamachi 2-Step Stand, Bonsai, Asagao & Glazed Pots
  3. jp-ogv2-monohoshi-pole.png      (48x32) - Yard Laundry Poles (Sky-Blue Caps), Futon & Shirts
  4. jp-ogv2-chonaikai-board.png     (32x32) - Copper-Green Roofed Ward Notice Board & Flyers
  5. jp-ogv2-gomi-net-cage.png       (32x32) - Morning Garbage Spot, Yellow Crow Net & Blue Bucket
  6. jp-ogv2-shokaki-hydrant-sign.png (16x48) - Red Fire-Extinguisher Box & Tall Hydrant Disc Pole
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
OUT_DIR = ROOT / "tiledata" / "jp-city" / "ogv2-phase4-jp" / "pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps(PALETTE_PATH)


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def dot(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, col)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]
    ) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.dot(x, y, col)


# ==============================================================================
# 1. jp-ogv2-propane-pair.png (16x32, 1x2 tiles)
#    Twin 50kg Japanese Residential LP Gas Cylinders (プロパンガスボンベ 2本)
#    Chained on concrete pad + cream マイコンメーター & regulator hood above
# ==============================================================================
def gen_propane_pair() -> Canvas:
    cv = Canvas(16, 32)

    # --- Concrete Pad Base (犬走り基礎) & Contact Shadow (y=26..30) ---
    cv.hline(2, 14, 30, c("pavement", 0))
    cv.dot(15, 29, c("pavement", 0))
    # 3/4 top concrete slab surface visible around cylinder skirts
    cv.rect(1, 26, 13, 28, c("concrete", 4))
    cv.hline(2, 12, 26, c("concrete", 5))
    cv.dot(1, 26, c("concrete", 1))
    cv.dot(13, 26, c("concrete", 1))
    cv.vline(1, 27, 29, c("concrete", 0))
    cv.vline(14, 27, 29, c("concrete", 0))
    # Front slab vertical edge
    cv.hline(2, 8, 28, c("concrete", 3))
    cv.hline(9, 13, 28, c("concrete", 2))
    cv.hline(2, 13, 29, c("concrete", 0))

    # --- Upper Galvanized Regulator Rain Hood (庇, y=1..3, x=4..11) ---
    cv.hline(5, 10, 1, c("steel", 1))
    cv.hline(4, 11, 2, c("steel", 5))
    cv.hline(4, 8, 2, c("steel", 6))
    cv.dot(4, 2, c("steel", 1))
    cv.dot(11, 2, c("steel", 1))
    cv.hline(4, 11, 3, c("steel", 2))
    cv.dot(4, 3, c("steel", 0))
    cv.dot(11, 3, c("steel", 0))

    # --- Cream Gas Microcomputer Meter (マイコンメーター, y=4..8, x=5..10) ---
    cv.rect(5, 4, 10, 8, c("cream", 4))
    cv.hline(5, 10, 4, c("cream", 6))  # 3/4 top plane of meter box
    cv.vline(5, 4, 8, c("stone", 1))
    cv.vline(10, 4, 8, c("stone", 0))
    cv.hline(5, 10, 8, c("stone", 1))
    cv.vline(9, 5, 7, c("cream", 2))
    # Counter window & red safety reset LED
    cv.hline(6, 8, 5, c("glass", 1))
    cv.dot(7, 5, c("coolwhite", 5))
    cv.dot(8, 5, c("white", 6))
    cv.dot(6, 7, c("red", 3))  # red blinking indicator / reset cap
    cv.dot(8, 7, c("cream", 2))

    # Automatic changeover regulator & twin high-pressure hoses (y=8..11)
    cv.hline(7, 8, 9, c("steel", 4))
    cv.dot(7, 8, c("red", 3))  # changeover indicator
    # Left & right pigtails curving down to cylinder valves
    cv.dot(5, 9, c("orange", 3))
    cv.dot(4, 10, c("orange", 2))
    cv.dot(10, 9, c("orange", 3))
    cv.dot(11, 10, c("orange", 2))

    # --- Twin Tall Slim 50kg Grey LP Cylinders (left x=2..7, right x=8..13) ---
    for cx0, is_right in ((2, False), (8, True)):
        # Protective collar shroud (プロテクター) in 3/4 view (y=10..12)
        cv.hline(cx0 + 1, cx0 + 4, 10, c("ibushi", 2))
        cv.dot(cx0 + 1, 11, c("ibushi", 5))
        cv.dot(cx0 + 4, 11, c("ibushi", 1))
        # Brass cylinder valve & green/teal open wheel inside shroud
        cv.dot(cx0 + 2, 11, c("yellow", 4))
        cv.dot(cx0 + 3, 10, c("green", 3) if not is_right else c("teal", 3))

        # 3/4 Dome Shoulder (y=12..14) - clear rounded top plane
        cv.hline(cx0 + 1, cx0 + 4, 12, c("ibushi", 5))
        cv.dot(cx0 + 1, 12, c("ibushi", 6))
        cv.dot(cx0 + 4, 12, c("ibushi", 2))
        cv.hline(cx0, cx0 + 5, 13, c("ibushi", 4))
        cv.dot(cx0, 13, c("ibushi", 1))
        cv.dot(cx0 + 1, 13, c("ibushi", 7))  # 3/4 upper-left specular gleam
        cv.dot(cx0 + 2, 13, c("ibushi", 6))
        cv.dot(cx0 + 4, 13, c("ibushi", 3))
        cv.dot(cx0 + 5, 13, c("ibushi", 0))

        # Tall Slim Cylindrical Body (y=14..26)
        for y in range(14, 27):
            cv.dot(cx0, y, c("ibushi", 1) if not is_right else c("kuro", 1))
            cv.dot(cx0 + 1, y, c("ibushi", 6))  # bright highlight column
            cv.dot(cx0 + 2, y, c("ibushi", 5))
            cv.dot(cx0 + 3, y, c("ibushi", 4))
            cv.dot(cx0 + 4, y, c("ibushi", 2))
            cv.dot(cx0 + 5, y, c("kuro", 0))

        # Welded center seam ring at y=19
        cv.hline(cx0 + 1, cx0 + 4, 19, c("ibushi", 3))
        cv.dot(cx0 + 1, 19, c("ibushi", 5))

        # Vertical red safety caution mark (火気厳禁 / LP stencil, zero English)
        cv.dot(cx0 + 2, 17, c("red", 3))
        cv.dot(cx0 + 2, 18, c("red", 2))
        cv.dot(cx0 + 3, 20, c("ibushi", 6))

        # Cylinder bottom foot ring (スカート, y=26..27)
        cv.hline(cx0 + 1, cx0 + 4, 27, c("ibushi", 2))
        cv.dot(cx0 + 1, 27, c("ibushi", 4))
        cv.dot(cx0, 26, c("kuro", 0))
        cv.dot(cx0 + 5, 26, c("kuro", 0))
        cv.hline(cx0 + 1, cx0 + 4, 28, c("kuro", 0))

    # --- Double Restraint Steel Chains (二重転倒防止チェーン at 1/4 & 3/4 height) ---
    for cy_chain in (16, 23):
        # Wall anchor brackets left & right
        cv.dot(1, cy_chain, c("steel", 1))
        cv.dot(14, cy_chain, c("steel", 0))
        for x in range(2, 14):
            dip = 1 if x in (5, 6, 9, 10) else 0
            yk = cy_chain + dip
            col_link = c("steel", 6) if x % 2 == 0 else c("steel", 2)
            cv.dot(x, yk, col_link)
            if yk + 1 < 27:
                cv.dot(x, yk + 1, c("kuro", 1))

    return cv


# ==============================================================================
# 2. jp-ogv2-shitamachi-pots.png (32x16, 2x1 tiles)
#    Shitamachi Alley Row of Potted Plants (下町の鉢植え列)
#    2-step wooden stand + terracotta & glazed cobalt-blue pots, morning glories & bonsai
# ==============================================================================
def gen_shitamachi_pots() -> Canvas:
    cv = Canvas(32, 16)

    # --- Ground Contact Shadows (organic segmented under stand & pots, y=14..15) ---
    cv.hline(2, 18, 14, c("pavement", 0))
    cv.hline(3, 17, 15, c("pavement", 0))
    cv.hline(19, 30, 14, c("pavement", 0))
    cv.hline(20, 30, 15, c("pavement", 0))

    # --- Left-to-Center 2-Step Weathered Cedar Plant Stand (x=1..18) ---
    # Upper back plank (y=6..8, x=2..17) - 3/4 top wood surface
    cv.hline(2, 17, 6, c("cedar", 5))
    cv.hline(2, 17, 7, c("cedar", 4))
    cv.hline(2, 17, 8, c("wood", 2))
    cv.dot(2, 6, c("wood", 1))
    cv.dot(17, 6, c("wood", 0))
    # Stand rear legs
    cv.vline(2, 7, 13, c("wood", 1))
    cv.vline(17, 7, 13, c("wood", 0))

    # Lower front step plank (y=10..12, x=1..18) - 3/4 top wood surface
    cv.hline(1, 18, 10, c("cedar", 5))
    cv.hline(2, 10, 10, c("cedar", 6))
    cv.hline(1, 18, 11, c("cedar", 3))
    cv.hline(1, 18, 12, c("wood", 1))
    cv.dot(1, 10, c("wood", 1))
    cv.dot(18, 10, c("wood", 0))
    # Front short step feet (y=13..14)
    for lx in (2, 10, 17):
        cv.vline(lx, 12, 14, c("wood", 0))
        cv.dot(lx + 1, 13, c("wood", 2))

    # --- Plant 1 (Upper-Left, x=2..8): Blooming Morning Glory (朝顔 あんどん仕立て) ---
    # Terracotta pot on upper shelf (x=3..7, y=4..6)
    cv.hline(3, 7, 4, c("brick", 5))
    cv.hline(4, 6, 4, c("soil", 1))
    cv.hline(3, 7, 5, c("brick", 4))
    cv.hline(4, 6, 6, c("brick", 2))
    # Mini bamboo hoop stakes (straw)
    cv.vline(3, 1, 4, c("straw", 4))
    cv.vline(7, 1, 4, c("straw", 3))
    cv.hline(3, 7, 2, c("straw", 4))
    # Lush heart-leaf vine foliage (y=0..4)
    cv.ellipse_fill(5.0, 2.5, 2.8, 2.2, c("foliage", 3))
    cv.dot(3, 1, c("foliage", 5))
    cv.dot(5, 0, c("foliage", 5))
    cv.dot(6, 1, c("foliage", 4))
    cv.dot(2, 3, c("foliage", 2))
    cv.dot(8, 3, c("foliage", 1))
    # Morning glory trumpet blossoms (cobalt-blue & magenta-pink with white star center)
    cv.dot(4, 1, c("blue", 4))
    cv.dot(3, 2, c("blue", 5))
    cv.dot(4, 2, c("white", 6))
    cv.dot(6, 2, c("pink", 4))
    cv.dot(7, 2, c("pink", 5))
    cv.dot(6, 3, c("white", 6))
    cv.dot(5, 3, c("pink", 3))

    # --- Plant 2 (Upper-Right on Stand, x=9..17): Shitamachi Pine Bonsai (松盆栽) ---
    # Shallow rectangular glazed cobalt-blue bonsai tray pot (x=10..16, y=5..7)
    cv.hline(10, 16, 5, c("blue", 5))
    cv.hline(11, 15, 5, c("moss", 3))  # green moss top surface in tray
    cv.dot(12, 5, c("moss", 4))
    cv.hline(10, 16, 6, c("blue", 3))
    cv.dot(10, 6, c("blue", 4))
    cv.dot(16, 6, c("navy", 0))
    cv.hline(11, 15, 7, c("navy", 0))
    # Gnarled sweeping pine trunk
    cv.dot(13, 4, c("wood", 3))
    cv.dot(12, 3, c("wood", 4))
    cv.dot(13, 3, c("wood", 2))
    cv.dot(14, 2, c("wood", 3))
    # Layered pine needle clouds (green/foliage)
    cv.hline(10, 13, 2, c("green", 3))
    cv.hline(11, 12, 1, c("foliage", 5))
    cv.dot(10, 1, c("green", 4))
    cv.hline(13, 17, 1, c("green", 2))
    cv.hline(14, 16, 0, c("foliage", 5))
    cv.dot(13, 0, c("green", 4))
    cv.dot(17, 2, c("green", 1))
    cv.hline(9, 11, 3, c("green", 2))
    cv.dot(9, 2, c("foliage", 4))

    # --- Plant 3 (Lower-Left on Stand, x=2..7, y=7..12): Red Geranium in Terracotta Pot ---
    cv.hline(3, 6, 9, c("brick", 6))
    cv.hline(4, 5, 9, c("soil", 1))
    cv.hline(3, 6, 10, c("brick", 4))
    cv.hline(3, 6, 11, c("brick", 2))
    cv.dot(6, 10, c("brick", 1))
    # Foliage + bright red geranium clusters
    cv.ellipse_fill(4.5, 7.8, 2.2, 1.5, c("foliage", 3))
    cv.dot(3, 7, c("foliage", 5))
    cv.dot(5, 7, c("foliage", 4))
    cv.dot(4, 6, c("red", 4))
    cv.dot(5, 6, c("red", 5))
    cv.dot(6, 7, c("red", 3))
    cv.dot(2, 8, c("red", 4))

    # --- Plant 4 (Lower-Mid on Stand, x=8..13, y=7..12): Celadon Pot & Upright Fern ---
    cv.hline(9, 12, 9, c("teal", 5))
    cv.hline(10, 11, 9, c("soil", 1))
    cv.hline(9, 12, 10, c("teal", 4))
    cv.hline(9, 12, 11, c("teal", 2))
    cv.dot(12, 10, c("teal", 1))
    # Spiky lush fern /万年青 blades
    cv.dot(9, 7, c("foliage", 5))
    cv.dot(10, 6, c("foliage", 6))
    cv.vline(10, 7, 8, c("foliage", 4))
    cv.vline(11, 6, 8, c("green", 3))
    cv.dot(12, 7, c("green", 2))
    cv.dot(8, 8, c("foliage", 4))

    # --- Plant 5 (Lower-Right on Stand, x=13..18, y=7..12): Marigold in Clay Pot ---
    cv.hline(14, 17, 9, c("brick", 5))
    cv.hline(15, 16, 9, c("soil", 2))
    cv.hline(14, 17, 10, c("brick", 3))
    cv.hline(14, 17, 11, c("brick", 1))
    cv.hline(14, 17, 8, c("foliage", 3))
    cv.dot(14, 7, c("yellow", 5))
    cv.dot(15, 7, c("orange", 4))
    cv.dot(16, 7, c("yellow", 4))
    cv.dot(17, 8, c("foliage", 2))

    # --- Plant 6 (Right Ground, x=19..25, y=2..14): Large Cobalt-Blue Hibachi Planter ---
    # 3/4 wide glazed cobalt-blue ceramic hibachi pot (y=8..14, x=19..25)
    cv.hline(20, 24, 8, c("blue", 5))
    cv.hline(19, 25, 9, c("blue", 4))
    cv.hline(20, 24, 9, c("soil", 1))  # dark soil visible inside 3/4 top rim
    cv.dot(19, 9, c("blue", 5))
    cv.dot(25, 9, c("blue", 2))
    for y, inset in ((10, 0), (11, 0), (12, 0), (13, 1)):
        xa, xb = 19 + inset, 25 - inset
        cv.hline(xa, xb, y, c("blue", 3))
        cv.dot(xa, y, c("blue", 1))
        if xa + 1 <= xb - 1:
            cv.dot(xa + 1, y, c("blue", 5) if y <= 11 else c("blue", 4))
        cv.dot(xb - 1, y, c("blue", 2))
        cv.dot(xb, y, c("navy", 0))
    cv.hline(20, 24, 14, c("navy", 0))

    # Lush hydrangea / hosta mound overflowing above cobalt pot (y=2..8)
    cv.ellipse_fill(22.0, 5.5, 3.3, 2.8, c("foliage", 3))
    cv.ellipse_fill(21.2, 4.8, 2.2, 1.8, c("foliage", 5))
    cv.dot(19, 6, c("foliage", 4))
    cv.dot(25, 6, c("foliage", 1))
    cv.dot(24, 7, c("foliage", 2))
    # Hydrangea flower clusters (紫陽花) in pastel blue & pink
    cv.rect(20, 3, 21, 4, c("blue", 5))
    cv.dot(20, 3, c("white", 6))
    cv.dot(21, 4, c("blue", 4))
    cv.rect(23, 4, 24, 5, c("pink", 4))
    cv.dot(23, 4, c("pink", 5))
    cv.dot(22, 2, c("foliage", 6))

    # --- Plant 7 (Far-Right Ground, x=26..30, y=5..14): Stepped Terracotta Shrub Pot ---
    cv.hline(26, 30, 9, c("brick", 6))
    cv.hline(27, 29, 9, c("soil", 1))
    cv.hline(26, 30, 10, c("brick", 5))
    cv.dot(26, 10, c("brick", 2))
    cv.dot(30, 10, c("brick", 1))
    for y in range(11, 14):
        cv.hline(27, 29, y, c("brick", 4))
        cv.dot(27, y, c("brick", 5))
        cv.dot(29, y, c("brick", 2))
        cv.dot(26 if y == 11 else 27, y, c("brick", 2) if y > 11 else c("brick", 1))
    cv.vline(30, 10, 11, c("brick", 0))
    cv.vline(29, 12, 13, c("brick", 1))
    cv.hline(27, 29, 14, c("brick", 0))
    # Upright leafy green shrub with yellow-green new shoots
    cv.ellipse_fill(28.0, 6.8, 2.3, 2.2, c("foliage", 3))
    cv.dot(27, 5, c("foliage", 6))
    cv.dot(28, 4, c("foliage", 5))
    cv.dot(29, 5, c("foliage", 4))
    cv.dot(26, 7, c("foliage", 5))
    cv.dot(30, 7, c("foliage", 1))
    cv.dot(28, 6, c("lawn", 5))

    return cv


# ==============================================================================
# 3. jp-ogv2-monohoshi-pole.png (48x32, 3x2 tiles)
#    Japanese Yard Laundry Pole Stand (物干し竿)
#    Concrete-base A-frames, 2 sky-blue capped poles, aired futon quilt & crisp shirts
# ==============================================================================
def gen_monohoshi_pole() -> Canvas:
    cv = Canvas(48, 32)

    # --- Concrete Weight Bases (物干し台コンクリート重り, left x=3..9, right x=38..44, y=25..30) ---
    for bx in (3, 38):
        # Contact shadow
        cv.hline(bx, bx + 7, 30, c("pavement", 0))
        cv.dot(bx + 7, 29, c("pavement", 0))
        # Beveled 3/4 top face of concrete block (y=25..26)
        cv.hline(bx + 1, bx + 5, 25, c("concrete", 1))
        cv.hline(bx + 1, bx + 5, 26, c("concrete", 5))
        cv.dot(bx + 1, 26, c("concrete", 6))
        # Sloped trapezoid body (y=27..28)
        cv.hline(bx, bx + 6, 27, c("concrete", 4))
        cv.dot(bx, 27, c("concrete", 1))
        cv.dot(bx + 6, 27, c("concrete", 0))
        cv.hline(bx, bx + 6, 28, c("concrete", 2))
        cv.dot(bx, 28, c("concrete", 0))
        cv.dot(bx + 1, 28, c("concrete", 3))
        cv.dot(bx + 6, 28, c("concrete", 0))
        cv.hline(bx, bx + 6, 29, c("concrete", 0))

    # Subtle ground shadow directly under the heavy hanging futon & shirts
    cv.hline(11, 23, 29, c("pavement", 0))
    cv.hline(27, 37, 29, c("pavement", 0))

    # --- Galvanized Steel A-Frame Uprights & 3/4 Cross-Arms ---
    for ux in (5, 40):
        # Rear-shifted upright leg & front-shifted leg joining upward
        cv.vline(ux + 1, 7, 25, c("steel", 3))
        cv.vline(ux + 2, 6, 25, c("steel", 1))
        cv.vline(ux, 11, 25, c("steel", 4))
        # Horizontal brace at y=19
        cv.hline(ux, ux + 2, 19, c("steel", 2))
        # 3/4 Angled Top Cross-Arm (竿受け) from rear-high (ux+2, y=4..6) to front-low (ux-1, y=9..11)
        cv.dot(ux + 2, 4, c("steel", 5))
        cv.dot(ux + 2, 5, c("steel", 2))
        cv.dot(ux + 1, 6, c("steel", 5))
        cv.dot(ux + 1, 7, c("steel", 2))
        cv.dot(ux, 8, c("steel", 5))
        cv.dot(ux - 1, 9, c("steel", 5))
        cv.dot(ux - 1, 10, c("steel", 2))

    # --- Rear Horizontal Pole (奥の物干し竿, y=5..6, x=2..46) with Sky-Blue End Caps ---
    cv.hline(4, 44, 5, c("steel", 6))
    cv.hline(4, 44, 6, c("steel", 3))
    # Bamboo/stainless joint rings
    for jx in (16, 30):
        cv.dot(jx, 5, c("steel", 4))
        cv.dot(jx, 6, c("steel", 1))
    # Iconic Sky-Blue End Caps on Rear Pole (x=2..4 and x=44..46)
    for cx0 in (2, 44):
        cv.hline(cx0, cx0 + 2, 5, c("blue", 5))
        cv.hline(cx0, cx0 + 2, 6, c("blue", 3))
        cv.dot(cx0 if cx0 == 2 else cx0 + 2, 5, c("blue", 2))
        cv.dot(cx0 if cx0 == 2 else cx0 + 2, 6, c("navy", 1))

    # --- Rear-Pole Pinch Hanger & Small Towels Peeking Behind Shirts (x=27..36, y=5..11) ---
    # Sky-blue plastic pinch frame hanging from rear pole at x=31
    cv.vline(31, 6, 7, c("blue", 4))
    cv.hline(27, 35, 7, c("blue", 4))
    cv.hline(28, 34, 7, c("blue", 5))
    # Two small colorful hand towels hanging behind front pole
    cv.rect(28, 8, 30, 13, c("yellow", 5))
    cv.vline(30, 8, 13, c("yellow", 3))
    cv.rect(32, 8, 34, 13, c("pink", 5))
    cv.vline(34, 8, 13, c("pink", 3))

    # --- Front Horizontal Pole (手前の物干し竿, y=10..11, x=0..44) with Sky-Blue End Caps ---
    cv.hline(3, 41, 10, c("coolwhite", 5))
    cv.hline(3, 41, 11, c("steel", 3))
    for jx in (14, 28):
        cv.dot(jx, 10, c("steel", 4))
        cv.dot(jx, 11, c("steel", 1))
    # Iconic Sky-Blue End Caps on Front Pole (x=0..2 and x=42..44)
    for cx0 in (0, 42):
        cv.hline(cx0, cx0 + 2, 10, c("blue", 5))
        cv.hline(cx0, cx0 + 2, 11, c("blue", 3))
        cv.dot(cx0 if cx0 == 0 else cx0 + 2, 10, c("blue", 2))
        cv.dot(cx0 if cx0 == 0 else cx0 + 2, 11, c("navy", 1))

    # --- Aired Japanese Futon Quilt Draped Over Both Poles (干し布団, x=9..23, y=4..24) ---
    # Back flap peeking at bottom-right for 3D folded thickness (y=22..24)
    cv.hline(10, 23, 23, c("navy", 1))
    cv.hline(12, 21, 23, c("coolwhite", 2))
    cv.hline(11, 22, 24, c("navy", 0))

    # Puffy 3/4 Top Fold Arch spanning from rear pole (y=4) forward over front pole (y=10)
    cv.hline(10, 22, 4, c("blue", 1))
    # Decorative indigo-blue traditional border (和柄縁) + crisp white center (中白)
    for y in range(5, 23):
        # Outer contour left & right
        cv.dot(9, y, c("navy", 1) if y < 12 else c("navy", 0))
        cv.dot(23, y, c("navy", 0))
        # Indigo patterned side borders (x=10..11 and x=21..22)
        b_left = c("blue", 4) if y <= 10 else c("blue", 3)
        b_right = c("blue", 3) if y <= 10 else c("blue", 2)
        cv.dot(10, y, b_left)
        cv.dot(11, y, b_left)
        cv.dot(21, y, b_right)
        cv.dot(22, y, b_right)
        # Traditional geometric white/sky-blue kasuri/asanoha pattern dots on border
        if y % 2 == 1:
            cv.dot(10, y, c("blue", 5))
            cv.dot(21, y, c("blue", 4))
        if y % 3 == 0:
            cv.dot(11, y, c("white", 5))
            cv.dot(22, y, c("blue", 5))

        # Crisp white quilted cotton center panel (x=12..20)
        w_col = c("white", 6) if y <= 9 else (c("white", 5) if y <= 18 else c("white", 4))
        cv.hline(12, 20, y, w_col)
        # Subtle ridge fold over front pole at y=9..11
        if y == 9:
            cv.hline(10, 22, y, c("white", 6))
            cv.dot(10, y, c("blue", 5))
            cv.dot(11, y, c("blue", 5))
            cv.dot(21, y, c("blue", 4))
            cv.dot(22, y, c("blue", 4))
        elif y == 11:
            cv.hline(12, 20, y, c("coolwhite", 4))

    # Top & bottom indigo borders of the futon
    cv.hline(10, 22, 5, c("blue", 4))
    cv.hline(11, 21, 5, c("blue", 5))
    cv.hline(10, 22, 21, c("blue", 3))
    cv.hline(10, 22, 22, c("navy", 1))
    for px_dot in (12, 15, 18, 20):
        cv.dot(px_dot, 21, c("blue", 5))
    # Quilted tuft dimples on white center
    for ty in (13, 17):
        for tx in (14, 18):
            cv.dot(tx, ty, c("coolwhite", 3))

    # Giant Futon Clothespins (布団ばさみ) clamping top corners at x=11 and x=21
    for fcx in (11, 21):
        cv.vline(fcx, 4, 7, c("yellow", 4))
        cv.dot(fcx, 4, c("yellow", 5))
        cv.dot(fcx, 7, c("orange", 3))

    # --- Two Crisp Shirts Hanging on Front Pole (x=25..39) ---
    # Shirt 1: Crisp White Button-Up Shirt (白ワイシャツ, x=25..32, y=9..22)
    cv.dot(28, 9, c("steel", 5))  # hanger hook over front pole
    cv.hline(27, 29, 10, c("blue", 4))  # hanger shoulders
    # Collar & 3/4 top shoulder slope
    cv.hline(26, 30, 11, c("white", 6))
    cv.dot(28, 11, c("coolwhite", 3))  # neck V-opening
    cv.dot(27, 12, c("white", 6))
    cv.dot(29, 12, c("white", 6))
    cv.dot(28, 12, c("coolwhite", 4))
    # Shirt body (x=26..30, y=12..21) + sleeves (x=25 and x=31, y=12..17)
    cv.rect(26, 12, 30, 21, c("white", 5))
    cv.vline(26, 12, 21, c("white", 6))  # sunlit left edge
    cv.vline(30, 12, 21, c("coolwhite", 3))  # shaded right edge
    # Button placket down center
    for by in (14, 16, 18, 20):
        cv.dot(28, by, c("coolwhite", 3))
    # Left & right sleeves
    cv.vline(25, 12, 17, c("white", 6))
    cv.vline(24, 14, 17, c("coolwhite", 2))
    cv.vline(31, 12, 17, c("coolwhite", 3))
    cv.vline(32, 14, 17, c("coolwhite", 1))
    # Soft shirt contour
    cv.vline(25, 18, 21, c("coolwhite", 1))
    cv.vline(31, 18, 21, c("coolwhite", 0))
    cv.hline(26, 30, 22, c("coolwhite", 1))

    # Shirt 2: Crisp Sky-Blue Striped Casual Shirt (水色シャツ, x=33..39, y=9..21)
    cv.dot(36, 9, c("steel", 5))  # hanger hook
    cv.hline(35, 37, 10, c("white", 5))
    cv.hline(34, 38, 11, c("glass", 6))
    cv.dot(36, 11, c("glass", 3))  # neck opening
    # Body (x=34..38, y=12..20)
    for y in range(12, 21):
        stripe = c("glass", 6) if y % 2 == 0 else c("blue", 5)
        cv.hline(34, 38, y, stripe)
        cv.dot(34, y, c("glass", 6))
        cv.dot(38, y, c("blue", 3))
    # Sleeves
    cv.vline(33, 12, 16, c("glass", 6))
    cv.vline(39, 12, 16, c("blue", 3))
    cv.vline(39, 17, 20, c("blue", 1))
    cv.hline(34, 38, 21, c("blue", 1))

    return cv


# ==============================================================================
# 4. jp-ogv2-chonaikai-board.png (32x32, 2x2 tiles)
#    Neighborhood Ward Notice Board (町内会掲示板)
#    Pitched copper-green roofed wooden cabinet, sliding glass doors & local flyers
# ==============================================================================
def gen_chonaikai_board() -> Canvas:
    cv = Canvas(32, 32)

    # --- Ground Contact Shadows Under Two Posts (y=29..30) ---
    cv.hline(4, 9, 30, c("pavement", 0))
    cv.hline(23, 28, 30, c("pavement", 0))
    cv.hline(5, 8, 29, c("pavement", 0))
    cv.hline(24, 27, 29, c("pavement", 0))

    # --- Two Sturdy Treated-Cedar Support Posts & Concrete Footings (y=22..29) ---
    for px0 in (5, 24):
        # Concrete footing & galvanized metal post shoe (根巻き金具)
        cv.hline(px0 - 1, px0 + 3, 29, c("concrete", 0))
        cv.hline(px0 - 1, px0 + 3, 28, c("concrete", 4))
        cv.dot(px0 + 3, 28, c("concrete", 2))
        cv.hline(px0, px0 + 2, 27, c("steel", 4))
        cv.dot(px0 + 2, 27, c("steel", 2))
        # Wooden post shaft (y=22..26)
        for y in range(22, 27):
            cv.dot(px0, y, c("wood", 4))
            cv.dot(px0 + 1, y, c("wood", 3))
            cv.dot(px0 + 2, y, c("darkwood", 1))

    # --- Pitched Copper-Green Verdigris Canopy Roof (銅板緑青屋根, y=1..8, x=1..30) ---
    # Ridge cap at y=1..2
    cv.hline(4, 27, 1, c("teal", 1))
    cv.hline(3, 28, 2, c("teal", 5))
    cv.hline(4, 18, 2, c("midori", 6))
    # 3/4 Sloped copper roof plane (y=3..6) - rich verdigris standing seams
    for y, (xa, xb) in ((3, (2, 29)), (4, (2, 29)), (5, (1, 30)), (6, (1, 30))):
        base_col = c("midori", 5) if y <= 4 else c("midori", 4)
        cv.hline(xa, xb, y, base_col)
        cv.dot(xa, y, c("midori", 1))
        cv.dot(xb, y, c("midori", 0))
        # Standing-seam copper ribs every 4px + right-side shading
        for rx in range(5, 28, 4):
            cv.dot(rx, y, c("teal", 5) if rx < 20 else c("midori", 5))
            cv.dot(rx + 1, y, c("midori", 2))
        for sx in range(23, xb):
            if (sx - 5) % 4 not in (0, 1):
                cv.dot(sx, y, c("midori", 3))
    # Roof front fascia & dark eaves drip lip (y=7..8)
    cv.hline(1, 30, 7, c("teal", 2))
    cv.hline(2, 16, 7, c("teal", 3))
    cv.dot(1, 7, c("midori", 0))
    cv.dot(30, 7, c("midori", 0))
    cv.hline(2, 29, 8, c("darkwood", 1))

    # --- Wooden Cabinet Frame & Header Nameplate (町内会, y=9..23, x=3..28) ---
    # Outer 3D cabinet box (front x=3..27, 3/4 right side thickness at x=28)
    cv.rect(3, 9, 27, 22, c("wood", 3))
    cv.vline(3, 9, 22, c("wood", 1))
    cv.vline(4, 9, 22, c("cedar", 4))
    cv.vline(27, 9, 22, c("wood", 2))
    cv.vline(28, 9, 22, c("darkwood", 0))  # 3/4 right side depth
    cv.hline(3, 27, 9, c("darkwood", 2))  # eaves cast shadow under roof

    # Traditional cream signboard plaque at top center (x=9..21, y=9..11)
    cv.rect(9, 9, 21, 11, c("cream", 6))
    cv.hline(9, 21, 9, c("cream", 4))
    cv.vline(9, 9, 11, c("wood", 1))
    cv.vline(21, 9, 11, c("wood", 1))
    # 3 crisp balanced pixel kanji glyphs suggesting 「町 内 会」 (zero English!)
    # Glyph 1 (x=11..12, y=10..11)
    cv.rect(11, 10, 12, 11, c("ink", 0))
    cv.dot(12, 11, c("cream", 5))
    # Glyph 2 (x=15..16, y=10..11)
    cv.dot(15, 10, c("ink", 0))
    cv.dot(16, 10, c("ink", 0))
    cv.dot(15, 11, c("ink", 1))
    # Glyph 3 (x=18..19, y=10..11)
    cv.dot(18, 10, c("ink", 0))
    cv.dot(19, 11, c("ink", 0))
    cv.dot(18, 11, c("ink", 1))

    # Horizontal wooden cross-rail below plaque (y=12)
    cv.hline(4, 26, 12, c("cedar", 4))
    cv.hline(5, 26, 12, c("wood", 2))

    # --- Cork Bulletin Interior (x=5..26, y=13..21) ---
    cv.rect(5, 13, 26, 21, c("cedar", 3))
    cv.hline(5, 26, 13, c("wood", 1))  # interior top recess shadow
    cv.vline(5, 13, 21, c("wood", 2))  # interior left recess shadow

    # Flyer 1 (Left, x=6..10, y=14..20): Local Summer Matsuri Poster (夏祭り・盆踊り)
    cv.rect(6, 14, 10, 20, c("cream", 6))
    cv.hline(6, 10, 14, c("red", 3))  # festive red lantern header
    cv.dot(7, 14, c("white", 6))
    cv.dot(9, 14, c("white", 6))
    cv.dot(8, 15, c("red", 4))  # lantern motif
    # Vertical Japanese text columns
    cv.vline(9, 16, 19, c("ink", 1))
    cv.vline(7, 16, 18, c("red", 2))
    cv.dot(8, 14, c("yellow", 4))  # brass thumbtack

    # Flyer 2 (Center-Left, x=11..14, y=14..19): Fire-Safety Poster (火の用心)
    cv.rect(11, 14, 14, 19, c("white", 6))
    cv.rect(11, 14, 14, 15, c("orange", 4))
    cv.dot(12, 14, c("red", 3))
    cv.dot(13, 15, c("red", 4))
    cv.vline(13, 16, 18, c("ink", 1))
    cv.dot(12, 17, c("red", 3))

    # Flyer 3 (Center-Right, x=17..22, y=14..20): Garbage-Day Sorting Chart (資源・ごみ収集日)
    cv.rect(17, 14, 22, 20, c("white", 6))
    cv.hline(17, 22, 14, c("blue", 4))  # municipal blue header
    # Color-coded sorting rows (yellow burnable, green PET/cans, pink/red non-burnable)
    cv.hline(18, 21, 16, c("yellow", 4))
    cv.hline(18, 21, 17, c("green", 4))
    cv.hline(18, 21, 18, c("blue", 4))
    cv.hline(18, 20, 19, c("coolwhite", 2))
    cv.dot(19, 14, c("white", 6))

    # Flyer 4 (Far-Right, x=23..25, y=15..19): Pale Yellow Ward Notice Slip (回覧)
    cv.rect(23, 15, 25, 19, c("yellow", 5))
    cv.dot(24, 15, c("green", 4))  # green magnet pin
    cv.vline(24, 16, 18, c("straw", 2))

    # --- Sliding Glass Doors Frame, Center Mullion & Diagonal Reflections ---
    # Aluminum inner sliding track & center overlapping stile (x=15..16)
    cv.hline(5, 26, 21, c("steel", 4))
    cv.vline(15, 13, 21, c("steel", 5))
    cv.vline(16, 13, 21, c("glass", 2))
    # Crisp 45-degree glass specular glints across both panes
    cv.dot(7, 19, c("glass", 6))
    cv.dot(8, 18, c("white", 6))
    cv.dot(9, 17, c("glass", 6))
    cv.dot(22, 18, c("glass", 6))
    cv.dot(23, 17, c("white", 6))
    cv.dot(24, 16, c("glass", 6))

    # --- Protruding 3/4 Wooden Bottom Sill Ledge (y=22..23, x=2..28) ---
    cv.hline(2, 28, 22, c("cedar", 5))
    cv.hline(3, 16, 22, c("cedar", 6))
    cv.dot(2, 22, c("wood", 1))
    cv.dot(28, 22, c("darkwood", 0))
    cv.hline(2, 28, 23, c("darkwood", 1))

    return cv


# ==============================================================================
# 5. jp-ogv2-gomi-net-cage.png (32x32, 2x2 tiles)
#    Japanese Morning Garbage Collection Spot (ゴミ集積所)
#    Bright yellow crow-proof mesh net draped half-over white 45L bags + blue bucket
# ==============================================================================
def gen_gomi_net_cage() -> Canvas:
    cv = Canvas(32, 32)

    # --- Organic Ground Contact Shadows (y=28..30) ---
    cv.hline(3, 29, 29, c("pavement", 0))
    cv.hline(5, 28, 30, c("pavement", 0))
    cv.hline(2, 29, 28, c("kuro", 0))

    # --- Back-Left Small Municipal Collection Signpost (資源・ごみ集積所, x=4..12, y=5..13) ---
    cv.vline(5, 10, 15, c("steel", 3))
    cv.vline(11, 10, 14, c("steel", 2))
    cv.rect(4, 5, 12, 10, c("white", 6))
    cv.hline(4, 12, 5, c("steel", 2))
    cv.hline(5, 11, 6, c("green", 3))  # municipal green header bar
    cv.vline(4, 5, 10, c("steel", 2))
    cv.vline(12, 5, 10, c("steel", 1))
    cv.hline(4, 12, 10, c("steel", 1))
    # Japanese pixel dot strokes on plate (zero English)
    cv.hline(6, 10, 8, c("ink", 1))
    cv.dot(7, 9, c("green", 2))
    cv.dot(9, 9, c("green", 2))

    # --- Helper for Plump Knotted 45L Translucent-White Garbage Bags ---
    def draw_garbage_bag(
        cx: int, cy: int, rx: float, ry: float, tint_col: tuple[int, int, int, int], knot: bool = True
    ) -> None:
        # Soft outer contour
        cv.ellipse_fill(cx, cy, rx + 0.7, ry + 0.6, c("coolwhite", 1))
        # Shaded lower-right body
        cv.ellipse_fill(cx + 0.3, cy + 0.3, rx, ry, c("coolwhite", 4))
        # Milky-white main upper-left body
        cv.ellipse_fill(cx - 0.4, cy - 0.4, rx * 0.82, ry * 0.82, c("white", 5))
        # Sunlit top-left plastic crinkle highlight
        cv.ellipse_fill(cx - 1.0, cy - 1.1, rx * 0.45, ry * 0.45, c("white", 6))
        # Subtle muted household item tint visible inside translucent bag
        cv.dot(cx, cy + 1, tint_col)
        cv.dot(cx + 1, cy, c("white", 4))
        # Bunny-ear knotted top tie (結び目)
        if knot:
            ky = int(round(cy - ry - 1))
            cv.dot(cx - 1, ky, c("white", 6))
            cv.dot(cx + 1, ky, c("coolwhite", 5))
            cv.dot(cx, ky + 1, c("coolwhite", 3))
            cv.dot(cx - 2, ky, c("coolwhite", 2))
            cv.dot(cx + 2, ky, c("coolwhite", 1))

    # --- Pile of 5 Plump 45L Garbage Bags (x=2..22, y=10..28) ---
    # Rear-center tall bag
    draw_garbage_bag(13, 16, 4.2, 4.2, c("orange", 5), knot=True)
    # Rear-right bag (will be mostly under yellow net)
    draw_garbage_bag(18, 18, 4.0, 4.0, c("pink", 5), knot=False)
    # Mid-left exposed bag with prominent bunny-ear knot
    draw_garbage_bag(7, 19, 4.0, 4.2, c("blue", 5), knot=True)
    # Front-left plump exposed bag with crisp bunny-ear knot
    draw_garbage_bag(6, 24, 4.2, 3.8, c("orange", 5), knot=True)
    # Front-center bag half-covered by the yellow crow net
    draw_garbage_bag(13, 24, 4.6, 4.0, c("pink", 5), knot=False)
    # Front-right bag under net
    draw_garbage_bag(18, 24, 4.0, 3.8, c("coolwhite", 3), knot=False)

    # --- Bright Yellow Fine-Mesh Crow-Proof Net (カラスよけネット, draped x=9..23, y=12..29) ---
    # Draped half-over the pile from x=10..22 down to ground at y=28..29, leaving left bags exposed!
    for y in range(12, 29):
        # Organic left drape edge curving from x=12 at top out to x=9 at bottom
        if y < 14:
            x_left = 13 + (14 - y)
            x_right = 20 - (14 - y)
        elif y < 18:
            x_left = 11 if y < 16 else 10
            x_right = 22
        else:
            x_left = 9 if y >= 21 else 10
            x_right = 23 if y <= 25 else 22

        for x in range(x_left, x_right + 1):
            # Fine diamond crow-mesh weave: alternating bright yellow net strands & underlying white bag!
            on_strand = (x + y) % 2 == 0
            in_sun = (y <= 18 and x <= 18) or (x <= x_left + 3 and y <= 23)
            if on_strand:
                if in_sun:
                    col = c("yellow", 5) if (x * 3 + y) % 5 == 0 else c("yellow", 4)
                else:
                    col = c("yellow", 3) if x < x_right - 1 else c("yellow", 2)
                cv.dot(x, y, col)
            else:
                # Underlying white garbage bag glowing softly through the fine yellow mesh
                under = c("white", 6) if in_sun else c("coolwhite", 4)
                if y >= 26:
                    under = c("yellow", 3)  # bunched net folds pooling on ground
                cv.dot(x, y, under)

        # Weighted lead-rope dark green/teal border hem (おもり入りロープ縁) along left drape edge!
        hem_col = c("green", 2) if y % 2 == 0 else c("yellow", 3)
        cv.dot(x_left, y, hem_col)
        if y >= 27:
            for hx in range(x_left, x_right + 1):
                cv.dot(hx, 28, c("green", 2) if hx % 2 == 0 else c("yellow", 3))

    # Top net ridge highlight folds
    cv.hline(13, 18, 12, c("yellow", 4))
    cv.hline(14, 17, 13, c("yellow", 5))

    # --- Iconic Cobalt-Blue Plastic Bucket (青いポリバケツ, x=21..29, y=15..28) ---
    # Slightly tapered cylindrical body (y=18..27, x=22..29)
    for y in range(18, 28):
        inset = 1 if y >= 25 else 0
        xa = 22 if inset == 0 else 22
        xb = 29 - inset
        cv.hline(xa, xb, y, c("blue", 3))
        cv.dot(xa, y, c("blue", 1))
        cv.dot(xa + 1, y, c("blue", 5))  # bright plastic highlight column
        cv.dot(xa + 2, y, c("blue", 4))
        cv.dot(xb - 1, y, c("blue", 2))
        cv.dot(xb, y, c("navy", 0))
    cv.hline(22, 28, 28, c("navy", 0))

    # Molded horizontal reinforcing rib under bucket rim (y=19)
    cv.hline(22, 29, 19, c("blue", 4))
    cv.dot(23, 19, c("blue", 5))
    cv.dot(29, 19, c("navy", 1))

    # 3/4 Fitted Round Cobalt-Blue Lid & Top Handle (y=15..18, x=21..29)
    cv.hline(22, 28, 15, c("blue", 2))
    cv.hline(21, 29, 16, c("blue", 5))  # sunlit 3/4 elliptical lid top
    cv.hline(24, 28, 16, c("blue", 4))
    cv.dot(21, 16, c("blue", 2))
    cv.dot(29, 16, c("navy", 1))
    cv.hline(21, 29, 17, c("blue", 4))
    cv.hline(22, 28, 18, c("blue", 2))
    cv.dot(21, 17, c("blue", 2))
    cv.dot(29, 17, c("navy", 0))
    # Center lid grip handle + white municipal label sticker on front
    cv.hline(24, 26, 15, c("blue", 5))
    cv.dot(25, 16, c("navy", 1))
    cv.rect(24, 22, 26, 23, c("white", 6))  # small white household name/ward sticker
    cv.dot(25, 22, c("blue", 3))

    # Silver wire bail handle & side ear clips (y=17..21)
    cv.dot(21, 18, c("steel", 5))
    cv.dot(29, 18, c("steel", 3))
    cv.dot(22, 20, c("steel", 5))
    cv.hline(23, 27, 21, c("steel", 6))
    cv.dot(28, 20, c("steel", 4))

    return cv


# ==============================================================================
# 6. jp-ogv2-shokaki-hydrant-sign.png (16x48, 1x3 tiles)
#    Street-Corner Red Steel Fire-Extinguisher Cabinet (消火器箱) +
#    Tall Pole Topped with Circular Red-and-White 消火栓 Hydrant Sign Disc & Arrow
# ==============================================================================
def gen_shokaki_hydrant_sign() -> Canvas:
    cv = Canvas(16, 48)

    # --- Ground Contact Shadow & Concrete Base Plinth (y=44..46) ---
    cv.hline(3, 13, 46, c("pavement", 0))
    cv.dot(14, 45, c("pavement", 0))
    # Concrete curb pad (y=44..45, x=3..12)
    cv.hline(3, 12, 44, c("concrete", 4))
    cv.hline(3, 8, 44, c("concrete", 5))
    cv.hline(3, 12, 45, c("concrete", 1))
    cv.dot(12, 44, c("concrete", 2))

    # --- Tall Painted Red/Steel Pole (y=12..31, x=7..9) ---
    for y in range(12, 32):
        cv.dot(7, y, c("red", 4))    # sunlit left pole highlight
        cv.dot(8, y, c("red", 2))    # mid red shaft
        cv.dot(9, y, c("red", 0))    # right shadow contour
    # Galvanized steel mounting collar rings along pole
    for ry in (13, 18, 24, 29):
        cv.dot(7, ry, c("steel", 6))
        cv.dot(8, ry, c("steel", 4))
        cv.dot(9, ry, c("steel", 1))

    # --- Top Circular Red-and-White 消火栓 Hydrant Sign Disc (y=1..12, x=2..13) ---
    # 3/4 subtle back-edge thickness on right (x=13)
    cv.vline(13, 4, 9, c("steel", 1))
    cv.dot(12, 2, c("steel", 1))
    cv.dot(12, 11, c("steel", 0))
    # Outer circular dark contour + crisp white reflective border ring
    cv.ellipse_fill(7.5, 6.5, 5.4, 5.4, c("red", 0))
    cv.ellipse_fill(7.3, 6.4, 4.7, 4.7, c("white", 6))
    # Shade lower-right of white rim slightly
    for y in range(7, 12):
        for x in range(8, 13):
            if cv.px[x, y] == c("white", 6):
                cv.dot(x, y, c("coolwhite", 4))
    # Inner vermilion red disc (y=3..10, x=4..10)
    cv.ellipse_fill(7.3, 6.4, 3.6, 3.6, c("red", 3))
    cv.ellipse_fill(6.6, 5.6, 2.2, 2.2, c("red", 4))  # top-left sunlit red sheen

    # Crisp White Japanese 3-Kanji Pixel Strokes 「消 火 栓」 Across Center (y=5..8, x=4..10)
    # 消 (left, x=4..5)
    cv.dot(4, 5, c("white", 6))
    cv.dot(5, 6, c("white", 6))
    cv.dot(4, 7, c("white", 6))
    cv.dot(5, 7, c("coolwhite", 5))
    # 火 (center, x=7..8)
    cv.dot(7, 5, c("white", 6))
    cv.dot(7, 6, c("white", 6))
    cv.dot(8, 6, c("white", 6))
    cv.dot(7, 7, c("white", 6))
    cv.dot(8, 8, c("coolwhite", 5))
    # 栓 (right, x=9..10)
    cv.dot(10, 5, c("white", 6))
    cv.dot(9, 6, c("coolwhite", 5))
    cv.dot(10, 6, c("white", 6))
    cv.dot(10, 7, c("white", 6))

    # --- Horizontal Directional Hydrant Arrow Auxiliary Plate (矢印補助板, y=14..17, x=4..11) ---
    cv.rect(4, 14, 11, 17, c("white", 6))
    cv.hline(4, 11, 14, c("steel", 2))
    cv.hline(4, 11, 17, c("steel", 0))
    cv.vline(4, 14, 17, c("steel", 2))
    cv.vline(11, 14, 17, c("steel", 0))
    # Bold red directional arrow pointing left/down toward road hydrant manhole
    cv.hline(5, 10, 15, c("red", 3))
    cv.dot(6, 14, c("red", 3))
    cv.dot(6, 16, c("red", 3))
    cv.dot(5, 16, c("red", 4))

    # --- Base: Street-Corner Red Steel Fire-Extinguisher Cabinet (消火器格納箱, y=30..43, x=3..12) ---
    # 3/4 Sloped Top Lid Plane (y=30..32, x=3..12) - unmistakable top surface!
    cv.hline(4, 11, 30, c("red", 1))
    cv.hline(3, 12, 31, c("red", 5))
    cv.hline(3, 8, 31, c("orange", 4))  # bright sunlit top-left bevel
    cv.dot(3, 31, c("red", 2))
    cv.dot(12, 31, c("red", 0))
    cv.hline(3, 12, 32, c("red", 4))
    cv.dot(11, 32, c("red", 2))
    cv.dot(12, 32, c("red", 0))
    # Lid overhang lip shadow at y=33
    cv.hline(3, 12, 33, c("red", 1))
    cv.dot(12, 33, c("red", 0))

    # 3D Cabinet Body: Front Face (x=3..10, y=34..43) + Shaded 3/4 Right Side (x=11..12, y=34..43)
    for y in range(34, 44):
        cv.dot(3, y, c("red", 1))
        cv.dot(4, y, c("red", 4))  # sunlit front-left edge
        cv.hline(5, 9, y, c("red", 3))
        cv.dot(10, y, c("red", 2))
        # 3/4 right side wall
        cv.dot(11, y, c("red", 1))
        cv.dot(12, y, c("red", 0))
    cv.hline(3, 12, 43, c("red", 0))

    # Acrylic Inspection Window (点検窓, x=5..8, y=35..39) showing Extinguisher Inside!
    cv.rect(5, 35, 8, 39, c("glass", 0))
    # Extinguisher inside window: red cylinder shoulder, yellow safety pin & hose, glass glint
    cv.vline(6, 37, 39, c("red", 4))
    cv.vline(7, 37, 39, c("red", 2))
    cv.dot(6, 36, c("yellow", 4))  # yellow safety pull-pin
    cv.dot(7, 36, c("steel", 5))   # valve lever
    cv.dot(5, 35, c("glass", 6))   # diagonal acrylic reflection glint
    cv.dot(6, 35, c("glass", 4))

    # Silver door latch handle on right of door (x=9, y=37..38)
    cv.dot(9, 37, c("steel", 6))
    cv.dot(9, 38, c("steel", 3))

    # Vertical/Horizontal White 「消火器」 Label Plate at Lower Door (x=5..8, y=41..42)
    cv.rect(5, 41, 8, 42, c("white", 6))
    cv.dot(6, 41, c("red", 3))
    cv.dot(7, 42, c("red", 3))
    cv.dot(8, 41, c("coolwhite", 4))

    return cv


SPRITES = [
    ("jp-ogv2-propane-pair.png", gen_propane_pair),
    ("jp-ogv2-shitamachi-pots.png", gen_shitamachi_pots),
    ("jp-ogv2-monohoshi-pole.png", gen_monohoshi_pole),
    ("jp-ogv2-chonaikai-board.png", gen_chonaikai_board),
    ("jp-ogv2-gomi-net-cage.png", gen_gomi_net_cage),
    ("jp-ogv2-shokaki-hydrant-sign.png", gen_shokaki_hydrant_sign),
]


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)
    all_ok = True

    for filename, builder in SPRITES:
        cv = builder()
        out_path = OUT_DIR / filename
        cv.im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({','.join(rep.errors)})"
        print(
            f"{filename:32s} {rep.width:2d}x{rep.height:2d} "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256} [{status}]"
        )
        if not rep.ok:
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
