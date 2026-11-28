#!/usr/bin/env python3
"""OGv2 Phase-5 P5-03: Sengoku/Edo Ninja Mansion Karakuri & Master Swordsmith Forge Interiors.

Pure 1-Pass generation of 6 16px-grid 3/4 top-down pixel-art objects locked to
harness/object-gen-v2/palettes/fable-city.json (zero #000000, binary alpha 0/255):
  1. se-ogv2-karakuri-revolving-wall.png (48x48, 3x3) - Ninja Mansion Secret Pivoting Wall (どんでん返し)
  2. se-ogv2-hidden-floor-trapdoor.png   (32x32, 2x2) - Hinged Secret Tatami Floor Cache (揚げ畳隠し倉)
  3. se-ogv2-katana-forge-bellows.png    (64x48, 4x3) - Clay Swordsmith Forge & Box Bellows (刀鍛冶の火床と箱鞴)
  4. se-ogv2-sword-anvil-quench.png      (48x32, 3x2) - Block Anvil, Hammers/Tongs & Water Trough (金床と水舟)
  5. se-ogv2-katana-polishing-bench.png  (48x32, 3x2) - Sword Polisher's Workbench & Katana (研ぎ師の作業台)
  6. se-ogv2-kaidan-tansu.png            (48x48, 3x3) - Edo Zelkova Staircase Chest (階段箪笥)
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
OUT_DIR = ROOT / "tiledata" / "historical-ogv2-phase5" / "pieces"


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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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
# 1. se-ogv2-karakuri-revolving-wall.png (48x48, 3x3 tiles)
#    Ninja mansion secret pivoting wall (どんでん返し)
#    Plaster-and-timber wall frame where central panel pivots at a 45 deg 3/4
#    angle on a center wooden axle, revealing a shadowy secret passageway &
#    wall-mounted shuriken + kaginawa rope hook inside.
# ==============================================================================
def gen_karakuri_revolving_wall() -> Canvas:
    cv = Canvas(48, 48)

    # --- Ground Contact Shadow & Wooden Sill Apron (敷居・回転軌跡, y=38..46) ---
    cv.rect(4, 42, 45, 44, c("darkwood", 0))
    cv.hline(14, 27, 45, c("kuro", 0))
    cv.hline(15, 24, 46, c("kuro", 0))

    # Front wooden floor sill / threshold (x=3..43, y=39..42)
    cv.rect(3, 39, 43, 41, c("cedar", 3))
    cv.hline(3, 42, 39, c("cedar", 5))
    cv.hline(3, 43, 41, c("wood", 1))
    cv.hline(3, 43, 42, c("darkwood", 1))
    # Subtle brass/worn rotational groove arc on threshold showing pivot path
    for gx, gy in [(15, 41), (16, 41), (17, 40), (18, 40), (19, 40), (27, 39), (28, 39), (29, 40), (30, 40)]:
        cv.dot(gx, gy, c("straw", 2))

    # --- Back Secret Passageway Recess Housing (隠し通路奥箱, x=11..37, y=2..11) ---
    # 3/4 top cap of recessed secret passage ceiling & walls
    cv.rect(11, 2, 37, 7, c("darkwood", 2))
    cv.hline(11, 36, 2, c("wood", 0))
    cv.vline(11, 2, 7, c("wood", 0))
    cv.vline(37, 2, 10, c("darkwood", 0))
    # Top wall thickness rim around secret cavity
    cv.hline(12, 36, 3, c("wood", 4))
    cv.hline(12, 35, 4, c("wood", 3))
    # Shadowy top opening of secret corridor behind the pivot door
    cv.rect(14, 5, 34, 9, c("navy", 0))
    cv.rect(25, 5, 34, 8, c("kuro", 0))

    # --- Main Wall 3/4 Top Lintel Beam Cap (長押・鴨居天面, x=2..44, y=6..11) ---
    cv.rect(2, 6, 43, 10, c("cedar", 4))
    cv.hline(3, 42, 6, c("wood", 1))
    cv.hline(3, 42, 7, c("cedar", 6))  # bright sunlit top-left bevel
    cv.hline(3, 42, 8, c("cedar", 5))
    cv.hline(3, 42, 9, c("wood", 4))
    cv.hline(2, 43, 10, c("wood", 1))
    # Cutout in top beam where right half of pivoted door swings backward (x=25..33)
    cv.rect(25, 7, 33, 9, c("kuro", 0))
    cv.hline(25, 33, 6, c("wood", 3))
    # 3/4 Right Side Wall Thickness (x=42..44, y=7..41)
    cv.vline(42, 7, 41, c("wood", 2))
    cv.vline(43, 7, 41, c("darkwood", 2))
    cv.vline(44, 8, 41, c("darkwood", 0))

    # --- Left & Right Fixed Plaster-and-Timber Wall Wings (真壁造り袖壁) ---
    for wx0, wx1 in [(2, 12), (35, 42)]:
        # Outer & inner hinoki pillars (柱)
        cv.vline(wx0, 10, 40, c("wood", 0))
        cv.vline(wx0 + 1, 11, 39, c("cedar", 4))
        cv.vline(wx0 + 2, 11, 39, c("wood", 3))
        cv.vline(wx1, 10, 40, c("wood", 0))
        cv.vline(wx1 - 1, 11, 39, c("wood", 2))

        px0, px1 = wx0 + 3, wx1 - 2
        # Upper plaster frieze above nageshi (小壁, y=11..15)
        cv.rect(px0, 11, px1, 15, c("cream", 4))
        cv.hline(px0, px1, 11, c("cream", 2))
        cv.hline(px0, px1, 12, c("cream", 5))
        # Horizontal nageshi tie-beam (長押, y=16..17) with iron kugikakushi nail cover
        cv.hline(wx0 + 1, wx1 - 1, 16, c("cedar", 5))
        cv.hline(wx0 + 1, wx1 - 1, 17, c("wood", 2))
        mid_x = (px0 + px1) // 2
        cv.dot(mid_x, 16, c("ibushi", 5))
        cv.dot(mid_x + 1, 17, c("kuro", 1))

        # Main shikkui/juraku plaster wall field (本壁, y=18..30)
        cv.rect(px0, 18, px1, 30, c("cream", 5))
        cv.hline(px0, px1, 18, c("cream", 3))
        cv.vline(px0, 19, 30, c("cream", 6))
        cv.vline(px1, 19, 30, c("cream", 3))
        # Subtle plaster trowel texture flecks
        cv.dot(px0 + 1, 22, c("kinari", 3))
        cv.dot(px1 - 1, 26, c("cream", 4))
        cv.dot(px0 + 2, 28, c("cream", 4))

        # Lower cedar wainscot (腰壁, y=31..39)
        cv.hline(px0, px1, 31, c("wood", 1))
        cv.hline(px0, px1, 32, c("cedar", 4))
        for bx in range(px0, px1 + 1):
            shade = 3 if (bx % 2 == 0) else 2
            cv.vline(bx, 33, 38, c("wood", shade))
        cv.hline(px0, px1, 39, c("wood", 0))

    # --- Central Secret Passageway Opening (x=13..34, y=11..39) ---
    # Deep indigo & charcoal secret passage void
    cv.rect(13, 11, 34, 38, c("navy", 0))
    cv.rect(25, 11, 34, 35, c("kuro", 0))
    # Inner right jamb shadow & receding hidden corridor floorboards (y=33..38)
    cv.vline(34, 11, 38, c("darkwood", 0))
    cv.rect(25, 34, 33, 38, c("darkwood", 1))
    cv.hline(25, 33, 34, c("kuro", 1))
    cv.hline(26, 33, 36, c("darkwood", 2))
    cv.hline(25, 34, 38, c("wood", 1))
    # Back inner timber wall subtly lit in upper passageway (x=26..33, y=12..33)
    cv.rect(27, 12, 33, 33, c("kuro", 1))
    cv.vline(27, 12, 33, c("kuro", 2))

    # Wall-mounted Ninja Gear Rack inside the secret passage (x=27..33, y=14..32):
    # Wooden mounting batten
    cv.rect(28, 14, 33, 15, c("wood", 2))
    cv.rect(28, 24, 33, 25, c("wood", 2))
    # Star Shuriken #1 (手裏剣, centered at 30, 18)
    cv.dot(30, 16, c("steel", 6))
    cv.dot(30, 17, c("steel", 5))
    cv.hline(28, 32, 18, c("steel", 5))
    cv.dot(28, 18, c("white", 6))
    cv.dot(30, 18, c("kuro", 0))  # center square hole
    cv.dot(30, 19, c("steel", 4))
    cv.dot(30, 20, c("steel", 3))
    cv.dot(29, 17, c("ibushi", 4))
    cv.dot(31, 19, c("ibushi", 3))
    # Star Shuriken #2 (smaller, centered at 32, 22)
    cv.dot(32, 21, c("steel", 6))
    cv.hline(31, 33, 22, c("steel", 4))
    cv.dot(32, 22, c("kuro", 0))
    cv.dot(32, 23, c("steel", 3))

    # Kaginawa Iron Grappling Hook & Coiled Hemp Rope (鉤縄, x=28..33, y=25..33)
    cv.dot(30, 25, c("steel", 5))  # wall peg
    # Coiled rope loop
    cv.rect(29, 26, 32, 30, c("straw", 3))
    cv.rect(30, 27, 31, 29, c("kuro", 1))
    cv.dot(29, 26, c("straw", 5))
    cv.dot(32, 30, c("straw", 1))
    # 3-prong iron grappling claw hanging below rope
    cv.vline(30, 30, 32, c("steel", 4))
    cv.dot(28, 31, c("steel", 6))
    cv.dot(29, 32, c("steel", 5))
    cv.dot(31, 32, c("steel", 4))
    cv.dot(32, 31, c("steel", 5))

    # --- Central 45-Degree Pivoting Karakuri Panel (どんでん返し回転扉, x=15..27) ---
    # Upper & Lower Wooden Pivot Axle Pins (心棒・軸木 at x=23..24)
    cv.rect(23, 8, 24, 10, c("floorwood", 4))
    cv.dot(23, 8, c("cedar", 6))
    cv.rect(23, 39, 24, 41, c("floorwood", 3))
    cv.dot(23, 40, c("steel", 4))  # iron pivot bearing plate on sill

    # Panel spans x=15 (jutting forward/south into room) to x=26 (angled back into recess).
    # For each column x in 17..26, top_y steps from 14 back to 9, bot_y steps from 44 back to 38.
    for x in range(17, 27):
        t = x - 17  # 0..9
        y_top = 14 - (t * 5) // 9
        y_bot = 44 - (t * 6) // 9
        # 3/4 Top Thickness Plane of the angled door leaf (2px deep above y_top)
        cv.dot(x, y_top - 2, c("wood", 1))
        cv.dot(x, y_top - 1, c("cedar", 6 if t < 5 else 4))
        cv.dot(x, y_top, c("wood", 2))

        # Angled Front Face of the pivoting wall leaf:
        y_nag = y_top + 6
        y_wain = y_bot - 9
        # Upper mini plaster band
        cv.vline(x, y_top + 1, y_nag - 1, c("cream", 5 if t < 4 else (4 if t < 7 else 3)))
        # Matching fake nageshi tie-beam across door so it disguises flush when closed!
        cv.dot(x, y_nag, c("cedar", 5 if t < 5 else 3))
        cv.dot(x, y_nag + 1, c("wood", 2))
        # Main plaster field with gradual 3/4 angle shading into the recess
        plaster_idx = 6 if t < 2 else (5 if t < 5 else (4 if t < 8 else 2))
        cv.vline(x, y_nag + 2, y_wain - 1, c("cream", plaster_idx))
        # Lower cedar wainscot matching side walls
        cv.dot(x, y_wain, c("wood", 1))
        cv.dot(x, y_wain + 1, c("cedar", 4 if t < 5 else 2))
        w_idx = (4 if x % 2 == 0 else 3) if t < 5 else (2 if x % 2 == 0 else 1)
        cv.vline(x, y_wain + 2, y_bot - 1, c("wood", w_idx))
        cv.dot(x, y_bot, c("darkwood", 0))

    # Thick Left-Front Exposed Door Stile Edge jutting into foreground (x=15..16, y=13..44)
    cv.vline(15, 13, 43, c("wood", 1))
    cv.vline(16, 13, 44, c("cedar", 5))
    cv.dot(15, 12, c("cedar", 6))
    cv.dot(16, 12, c("cedar", 6))
    cv.dot(15, 11, c("wood", 1))
    cv.dot(16, 11, c("wood", 1))
    # Recessed iron karakuri spring-latch bolt on the exposed stile edge (x=15..16, y=26..29)
    cv.rect(15, 26, 16, 29, c("steel", 2))
    cv.dot(16, 27, c("steel", 5))
    cv.dot(15, 28, c("steel", 4))
    cv.dot(16, 44, c("darkwood", 0))

    # Back-right vertical edge of the pivoted panel inside recess (x=27, y=8..38)
    cv.vline(27, 8, 38, c("darkwood", 1))

    return cv


# ==============================================================================
# 2. se-ogv2-hidden-floor-trapdoor.png (32x32, 2x2 tiles)
#    Hinged secret tatami floor cache (揚げ畳隠し倉)
#    Green woven tatami mat propped open at 3/4 angle exposing a timber-lined
#    subfloor compartment holding an iron-bound chest, scroll tubes & kunai pouch.
# ==============================================================================
def gen_hidden_floor_trapdoor() -> Canvas:
    cv = Canvas(32, 32)

    # --- Outer Contact Shadow (y=29..30, x=3..30) ---
    cv.hline(4, 29, 30, c("darkwood", 0))
    cv.vline(29, 17, 29, c("darkwood", 0))
    cv.dot(30, 28, c("kuro", 0))
    cv.dot(30, 29, c("kuro", 0))

    # --- Subfloor Timber Compartment Rim & Pit (床下隠し倉框, x=2..28, y=15..29) ---
    # 3/4 Top surface of surrounding timber floor frame
    cv.rect(2, 15, 28, 27, c("cedar", 4))
    cv.hline(3, 27, 15, c("wood", 1))
    cv.vline(2, 16, 28, c("wood", 0))
    cv.vline(28, 16, 28, c("wood", 0))
    # Sunlit left & front top rim bevels
    cv.vline(3, 16, 26, c("cedar", 5))
    cv.vline(4, 16, 26, c("cedar", 4))
    cv.vline(26, 16, 26, c("wood", 4))
    cv.vline(27, 16, 26, c("wood", 3))
    cv.hline(3, 27, 26, c("cedar", 5))
    cv.hline(3, 27, 27, c("wood", 4))
    # Front vertical thickness of floor frame (y=28..29)
    cv.hline(2, 28, 28, c("wood", 2))
    cv.hline(3, 15, 28, c("wood", 3))
    cv.hline(2, 28, 29, c("darkwood", 1))

    # Inner Subfloor Pit (x=5..25, y=16..25)
    cv.rect(5, 16, 25, 25, c("kuro", 0))
    # Visible inner north & west cedar lining planks (y=16..19)
    cv.rect(5, 16, 25, 18, c("darkwood", 2))
    cv.hline(5, 25, 16, c("darkwood", 0))
    cv.hline(6, 25, 17, c("wood", 2))
    cv.hline(6, 25, 18, c("darkwood", 3))
    cv.vline(5, 16, 25, c("darkwood", 1))
    cv.vline(6, 17, 25, c("wood", 1))
    # Deep subfloor plank bottom
    cv.rect(7, 19, 25, 25, c("darkwood", 0))
    cv.hline(7, 24, 21, c("kuro", 1))

    # --- Cache Item 1: Iron-Bound Senryobako / Secret Chest (千両箱, x=7..15, y=18..25) ---
    # 3/4 Chest Top Lid (y=18..20)
    cv.rect(7, 18, 15, 20, c("floorwood", 4))
    cv.hline(7, 15, 18, c("floorwood", 5))
    cv.vline(7, 18, 25, c("wood", 0))
    cv.vline(15, 18, 25, c("darkwood", 0))
    # Iron straps across chest lid
    cv.vline(9, 18, 25, c("steel", 2))
    cv.vline(13, 18, 25, c("steel", 2))
    cv.dot(9, 18, c("steel", 5))
    cv.dot(13, 18, c("steel", 4))
    # Chest Front Face (y=21..25)
    cv.rect(8, 21, 14, 24, c("floorwood", 3))
    cv.hline(8, 14, 21, c("wood", 1))
    cv.vline(9, 21, 24, c("kuro", 2))
    cv.vline(13, 21, 24, c("kuro", 2))
    # Gleaming gold/brass front lock escutcheon (前金具)
    cv.rect(10, 22, 12, 23, c("yellow", 4))
    cv.dot(11, 22, c("yellow", 5))
    cv.dot(11, 23, c("wood", 0))
    cv.hline(7, 15, 25, c("darkwood", 0))

    # --- Cache Item 2: Twin Secret Scroll Tubes / Makimono (忍び巻物, x=16..24, y=17..20) ---
    # Scroll #1 (green brocade silk roll with ivory end & red tie cord)
    cv.hline(17, 23, 18, c("midori", 5))
    cv.hline(17, 23, 19, c("midori", 3))
    cv.dot(20, 18, c("red", 4))  # silk cord tie
    cv.dot(20, 19, c("red", 3))
    cv.dot(16, 18, c("cream", 6))  # rolled paper spiral end
    cv.dot(16, 19, c("cream", 4))
    cv.dot(24, 18, c("yellow", 4))  # wooden roller knob
    # Scroll #2 tucked behind (crimson lacquer tube)
    cv.hline(18, 24, 17, c("aka", 4))
    cv.dot(17, 17, c("cream", 5))
    cv.dot(21, 17, c("yellow", 4))

    # --- Cache Item 3: Indigo Kunai Pouch & Steel Kunai Blades (苦無袋, x=16..25, y=21..25) ---
    # Navy shinobi cloth tool roll
    cv.rect(16, 22, 22, 25, c("navy", 2))
    cv.hline(17, 21, 22, c("navy", 4))
    cv.dot(19, 23, c("red", 4))  # crimson wrap cord
    cv.dot(19, 24, c("red", 3))
    # Two gleaming steel kunai leaf-blades & ring pommels jutting right
    cv.hline(21, 24, 22, c("steel", 6))
    cv.dot(25, 22, c("ibushi", 5))  # kunai ring pommel
    cv.dot(20, 22, c("white", 6))   # blade glint
    cv.hline(20, 23, 24, c("steel", 5))
    cv.dot(24, 24, c("steel", 4))   # second kunai ring

    # --- Propped-Open Woven Green Tatami Mat Lid (揚げ畳, x=3..27, y=1..16) ---
    # Tilted upward at ~50 deg 3/4 angle from back hinge (y=15..16) up to raised front edge (y=2..4)!
    # Compressed rice-straw core thickness (畳床, 3px thick along raised top & left edges!)
    cv.rect(4, 1, 25, 3, c("straw", 4))
    cv.hline(5, 24, 1, c("straw", 1))
    cv.hline(4, 25, 2, c("straw", 5))  # bright sunlit straw core top edge
    cv.hline(4, 25, 3, c("straw", 3))
    # Straw stitch ticks along raised thickness
    for sx in range(6, 25, 3):
        cv.dot(sx, 2, c("wood", 3))
        cv.dot(sx, 3, c("straw", 1))
    # Left angled straw thickness edge (x=3..4, y=3..15)
    cv.vline(3, 3, 14, c("straw", 1))
    cv.vline(4, 3, 15, c("straw", 4))
    cv.vline(26, 3, 15, c("wood", 0))

    # Tilted Woven Green Igusa Rush Face (畳表, x=5..25, y=4..15)
    # Left & Right Navy Brocade Tatami Borders (畳縁, x=5..6 and x=24..25)
    for bx in (5, 6, 24, 25):
        cv.vline(bx, 4, 15, c("navy", 2 if bx in (5, 24) else 1))
    for by in range(5, 15, 2):
        cv.dot(5, by, c("straw", 4))   # gold diamond brocade fleck
        cv.dot(24, by, c("straw", 3))

    # Green woven igusa rush field (x=7..23, y=4..15) shaded from bright top to hinged bottom
    for ty in range(4, 16):
        base_idx = 6 if ty < 6 else (5 if ty < 9 else (4 if ty < 13 else 3))
        alt_idx = max(2, base_idx - 1)
        for tx in range(7, 24):
            col = c("midori", base_idx if (tx + ty) % 3 != 0 else alt_idx)
            cv.dot(tx, ty, col)
    # Crisp horizontal rush-weave rib highlights
    cv.hline(7, 22, 5, c("moss", 5))
    cv.hline(8, 21, 8, c("midori", 5))
    cv.hline(7, 23, 15, c("midori", 1))  # hinge crease shadow

    # Hidden Crimson Cord Pull-Tab at raised center edge (引き紐, x=14..15, y=1..3)
    cv.dot(14, 1, c("red", 4))
    cv.dot(15, 1, c("red", 3))
    cv.dot(14, 2, c("red", 5))

    # Iron/Hardwood Prop Stay Rod holding tatami open on right (支え棒, x=24..26, y=10..19)
    cv.line(24, 10, 25, 19, c("steel", 4))
    cv.line(25, 10, 26, 19, c("kuro", 1))
    cv.dot(24, 10, c("steel", 6))  # upper bracket pin
    cv.dot(25, 19, c("steel", 5))  # lower socket on rim

    return cv


# ==============================================================================
# 3. se-ogv2-katana-forge-bellows.png (64x48, 4x3 tiles)
#    Master Japanese swordsmith clay forge & wooden box bellows (刀鍛冶の火床と箱鞴)
#    Left: sliding-piston wooden hako-fuigo (箱鞴) bellows with push-pull handle;
#    Right: low earthen-brick charcoal forge blazing bright orange/yellow around
#    a white-hot steel katana billet & sacred shimenawa rope above.
# ==============================================================================
def gen_katana_forge_bellows() -> Canvas:
    cv = Canvas(64, 48)

    # --- Sacred Shinto Shimenawa Rope & Twin Forge Posts Above Hearth (注連縄・紙垂, y=1..18) ---
    # Two charred-cedar sanctuary posts flanking the sacred forge back (x=26..28 and x=57..59)
    for px0 in (26, 57):
        cv.vline(px0, 1, 20, c("darkwood", 1))
        cv.vline(px0 + 1, 1, 20, c("wood", 4))
        cv.vline(px0 + 2, 1, 20, c("darkwood", 2))
        # Post 3/4 top end-grain cap
        cv.hline(px0, px0 + 2, 1, c("cedar", 5))
        cv.dot(px0 + 2, 1, c("wood", 2))

    # Twisted golden rice-straw Shimenawa rope draped across x=26..59, y=3..6
    for sx in range(26, 60):
        sag = 0 if (sx < 31 or sx > 54) else (1 if (sx < 36 or sx > 49) else 2)
        ry = 3 + sag
        braid = (sx // 2) % 2
        cv.dot(sx, ry, c("straw", 5 if braid == 0 else 4))
        cv.dot(sx, ry + 1, c("straw", 3 if braid == 0 else 2))
        if sx % 4 == 0:
            cv.dot(sx, ry - 1, c("straw", 4))  # thick rope twist crown
    # Sacred white zigzag Shide paper streamers (紙垂, 4 pendants)
    for shx in (32, 39, 46, 53):
        sy0 = 5 if shx in (32, 53) else 6
        cv.rect(shx, sy0, shx + 1, sy0 + 1, c("white", 6))
        cv.rect(shx - 1, sy0 + 2, shx, sy0 + 3, c("white", 5))
        cv.rect(shx, sy0 + 4, shx + 1, sy0 + 5, c("coolwhite", 4))
        cv.dot(shx, sy0 + 5, c("white", 6))

    # --- Ground Contact Shadows (y=41..46) ---
    cv.rect(6, 41, 26, 43, c("darkwood", 0))  # under hako-fuigo
    cv.rect(28, 42, 62, 45, c("darkwood", 0))  # under clay forge & charcoal basket
    cv.hline(30, 60, 46, c("kuro", 0))

    # --- Left: Traditional Wooden Box Bellows (箱鞴 Hako-Fuigo, x=1..26, y=19..42) ---
    # Connecting Tuyere Air Pipe (送風管・羽口) from bellows right base into clay hearth (x=24..30, y=32..36)
    cv.rect(24, 32, 30, 35, c("wood", 3))
    cv.hline(24, 30, 32, c("cedar", 5))
    cv.hline(24, 30, 35, c("darkwood", 1))
    cv.vline(27, 32, 35, c("steel", 3))  # iron coupling band

    # Wooden skids under box bellows (台木, y=40..42)
    cv.rect(7, 40, 10, 42, c("darkwood", 2))
    cv.rect(20, 40, 23, 42, c("darkwood", 2))

    # 3/4 Top Lid Board of Box Bellows (天板, x=6..24, y=19..27) - Crisp 9px top plane!
    cv.rect(6, 19, 24, 27, c("cedar", 5))
    cv.hline(6, 24, 19, c("wood", 1))
    cv.vline(6, 19, 40, c("wood", 0))
    cv.vline(24, 19, 40, c("darkwood", 0))
    # Sunlit top bevel & cedar plank grain
    cv.hline(7, 23, 20, c("cedar", 6))
    cv.hline(7, 20, 21, c("cedar", 6))
    cv.hline(7, 23, 23, c("cedar", 4))  # center plank seam
    cv.hline(7, 23, 26, c("floorwood", 4))
    cv.hline(6, 24, 27, c("wood", 1))
    # Two wooden lid locking battens (桟木) + iron corner fittings on top lid
    for bx in (10, 19):
        cv.vline(bx, 20, 26, c("wood", 4))
        cv.vline(bx + 1, 20, 26, c("cedar", 6))
    for cx0, cy0 in [(7, 20), (23, 20), (7, 26), (23, 26)]:
        cv.dot(cx0, cy0, c("steel", 2))

    # Front Vertical Face of Box Bellows (x=7..23, y=28..40) + 3/4 Right Thickness (x=24..25)
    cv.rect(7, 28, 23, 39, c("cedar", 3))
    cv.hline(7, 23, 28, c("wood", 2))  # overhang shadow under top lid
    cv.hline(7, 23, 39, c("wood", 1))
    cv.hline(6, 24, 40, c("darkwood", 1))
    # Vertical stiles & twin recessed side panels
    for sx in (7, 15, 23):
        cv.vline(sx, 28, 39, c("wood", 3))
    cv.rect(8, 29, 14, 38, c("cedar", 4))
    cv.rect(16, 29, 22, 38, c("cedar", 3))
    # Small square check-valve vents (逆止弁窓) on lower panels
    cv.rect(10, 35, 12, 37, c("darkwood", 1))
    cv.dot(11, 35, c("steel", 4))
    cv.rect(18, 35, 20, 37, c("darkwood", 1))
    cv.dot(19, 35, c("steel", 4))
    # 3/4 Right Side Wall of Box Bellows (x=24..25, y=20..40)
    cv.vline(24, 20, 39, c("wood", 2))
    cv.vline(25, 21, 40, c("darkwood", 1))

    # Sliding Piston Shaft & T-Bar Push-Pull Handle on Left (手木とピストン棒, x=1..6, y=27..35)
    # Iron stuffing-box collar on left wall
    cv.rect(5, 30, 6, 33, c("steel", 3))
    cv.dot(5, 30, c("steel", 5))
    # Smooth polished wooden piston rod pulled halfway out
    cv.hline(2, 5, 31, c("cream", 6))
    cv.hline(2, 5, 32, c("cedar", 4))
    # Vertical ergonomic wooden T-handle (手木)
    cv.rect(1, 27, 2, 35, c("floorwood", 4))
    cv.vline(1, 27, 35, c("floorwood", 5))
    cv.dot(1, 27, c("cedar", 6))
    cv.dot(2, 35, c("wood", 0))
    cv.vline(3, 28, 34, c("wood", 1))

    # --- Right: Earthen-Brick Charcoal Forge Hearth (火床 Hidoko, x=28..60, y=18..44) ---
    # 3/4 Top Clay-Brick Hearth Deck (x=28..59, y=18..33) - Broad 16px deep top surface!
    cv.rect(28, 18, 59, 33, c("soil", 3))
    cv.hline(29, 58, 18, c("soil", 0))
    cv.vline(28, 19, 43, c("soil", 0))
    cv.vline(60, 20, 43, c("darkwood", 0))
    # Sunlit top clay curbing around the fire trench
    cv.rect(29, 19, 58, 21, c("soil", 4))
    cv.hline(29, 55, 19, c("soil", 5))
    cv.rect(29, 20, 32, 32, c("soil", 4))
    cv.rect(55, 20, 58, 32, c("soil", 2))
    cv.rect(29, 30, 58, 32, c("brick", 4))
    cv.hline(29, 52, 31, c("brick", 5))  # warm fire-baked front rim top!
    cv.hline(28, 59, 33, c("soil", 1))
    # Brick mortar joints on top curbing
    for mx in (35, 42, 49, 55):
        cv.vline(mx, 19, 21, c("soil", 2))
        cv.vline(mx, 30, 32, c("soil", 2))

    # Front & Right 3/4 Earthen-Brick Masonry Walls (y=34..43, x=28..59)
    for by in range(34, 44):
        row_band = (by - 34) // 3
        base_col = c("brick", 3 if row_band == 0 else (2 if row_band == 1 else 1))
        cv.hline(29, 57, by, base_col)
        # Shaded 3/4 right side wall (x=58..59)
        cv.dot(58, by, c("soil", 1))
        cv.dot(59, by, c("soil", 0))
    # Horizontal mortar lines & staggered brick joints on front hearth wall
    for my in (36, 39, 42):
        cv.hline(29, 57, my, c("soil", 1))
    for row_i, my0 in enumerate((34, 37, 40)):
        offset = 3 if (row_i % 2 == 1) else 0
        for bx in range(32 + offset, 57, 6):
            cv.vline(bx, my0, my0 + 1, c("soil", 1))
    cv.hline(28, 59, 43, c("darkwood", 0))

    # --- Pine-Charcoal Trench & Blazing Katana Forging Fire (火窪・松炭・白熱刀身, x=32..55, y=12..30) ---
    # Outer mounded black pine-charcoal bed (松炭)
    cv.rect(32, 21, 55, 30, c("kuro", 1))
    cv.rect(33, 22, 54, 29, c("kuro", 0))
    for cx0, cy0 in [(33, 21), (35, 29), (53, 22), (54, 28), (32, 26), (52, 29)]:
        cv.dot(cx0, cy0, c("kuro", 2))
    # Deep crimson & ember-red coal glow ring
    cv.ellipse_fill(44.0, 25.5, 10.0, 4.2, c("red", 2))
    cv.ellipse_fill(44.0, 25.5, 8.5, 3.5, c("red", 4))
    cv.ellipse_fill(44.0, 25.0, 6.8, 2.8, c("orange", 4))
    cv.ellipse_fill(44.0, 25.0, 5.0, 2.0, c("yellow", 4))

    # White-Hot Steel Katana Billet (白熱した素延べ刀身, x=35..51, y=24..26) + Iron Tang Rod (鉄梃, x=50..62)
    # Billet buried in roaring coals, glowing white-yellow at core & orange toward tang
    cv.hline(36, 46, 25, c("white", 6))
    cv.hline(37, 48, 24, c("yellow", 5))
    cv.hline(38, 49, 26, c("orange", 5))
    cv.dot(35, 25, c("yellow", 5))  # beveled billet tip
    cv.hline(47, 50, 25, c("orange", 4))
    # Long iron forge-handling rod (鉄梃) extending out front-right over the hearth rim
    cv.line(50, 26, 61, 29, c("steel", 2))
    cv.line(50, 27, 61, 30, c("kuro", 1))
    cv.dot(52, 26, c("red", 4))      # heat transition on rod
    cv.dot(60, 29, c("cedar", 5))    # wooden grip end
    cv.dot(61, 29, c("cedar", 4))

    # Dynamic Roaring Flame Tongues Licking Upward (炎, y=11..24, x=37..51)
    flame_cols = [
        # (x, y_top, y_bot, outer_col, inner_col)
        (38, 19, 24, c("red", 4), c("orange", 4)),
        (39, 17, 24, c("orange", 4), c("orange", 5)),
        (40, 15, 24, c("orange", 5), c("yellow", 4)),
        (41, 13, 24, c("orange", 4), c("yellow", 5)),
        (42, 16, 24, c("orange", 5), c("yellow", 5)),
        (43, 12, 25, c("red", 4), c("white", 6)),
        (44, 11, 25, c("orange", 5), c("white", 6)),
        (45, 14, 25, c("orange", 5), c("yellow", 5)),
        (46, 13, 24, c("red", 4), c("yellow", 5)),
        (47, 16, 24, c("orange", 4), c("yellow", 4)),
        (48, 15, 24, c("red", 4), c("orange", 5)),
        (49, 18, 24, c("red", 3), c("orange", 4)),
        (50, 20, 24, c("red", 3), c("orange", 3)),
    ]
    for fx, yt, yb, col_out, col_in in flame_cols:
        cv.vline(fx, yt, yb, col_out)
        if yb - yt >= 3:
            cv.vline(fx, yt + 2, yb, col_in)
        if fx in (41, 43, 44, 45, 46):
            cv.vline(fx, yb - 2, yb, c("white", 6))
    # Rising golden ember sparks (火の粉)
    for spx, spy, scol in [
        (39, 13, c("orange", 5)),
        (42, 10, c("yellow", 5)),
        (46, 10, c("orange", 4)),
        (48, 12, c("yellow", 4)),
    ]:
        cv.dot(spx, spy, scol)

    # Charcoal chunk foreground silhouettes in front of fire for depth
    for cx0 in (37, 40, 44, 48, 51):
        cv.dot(cx0, 28, c("kuro", 1))
        cv.dot(cx0 + 1, 28, c("red", 3))

    # --- Woven Pine-Charcoal Basket at Front-Right Base (炭籠 Sumitori, x=52..62, y=35..45) ---
    # 3/4 open basket mouth piled with black pine charcoal sticks
    cv.ellipse_fill(57.0, 38.0, 4.5, 2.2, c("straw", 3))
    cv.ellipse_fill(57.0, 37.5, 3.5, 1.6, c("kuro", 1))
    for chx, chy in [(55, 36), (57, 36), (58, 37), (56, 37), (59, 36)]:
        cv.dot(chx, chy, c("kuro", 2))
        cv.dot(chx, chy + 1, c("kuro", 0))
    # Woven bamboo basket body (y=39..44)
    for by in range(39, 45):
        for bx in range(53, 62):
            if (by == 44 and bx in (53, 61)):
                continue
            weave = c("straw", 3 if (bx + by) % 2 == 0 else 1)
            if bx >= 60:
                weave = c("wood", 1)
            cv.dot(bx, by, weave)
    cv.hline(54, 60, 44, c("darkwood", 0))

    return cv


# ==============================================================================
# 4. se-ogv2-sword-anvil-quench.png (48x32, 3x2 tiles)
#    Swordsmith forging station (金床と水舟)
#    Rectangular Japanese iron block anvil set in a heavy bound timber stump
#    with cross-peen hammers & tongs + long cedar water trough (水舟) filled
#    with cool blue quenching water.
# ==============================================================================
def gen_sword_anvil_quench() -> Canvas:
    cv = Canvas(48, 32)

    # --- Ground Contact Shadows (y=27..30) ---
    cv.ellipse_fill(11.5, 28.0, 8.8, 2.2, c("darkwood", 0))
    cv.rect(22, 27, 46, 29, c("darkwood", 0))
    cv.hline(24, 45, 30, c("kuro", 0))

    # --- Left: Heavy Iron-Hooped Keyaki Stump & Japanese Block Anvil (金床と金床台, x=2..20, y=3..28) ---
    # Stump Cylindrical Barrel Body (x=4..18, y=13..27)
    for y in range(14, 28):
        x0 = 5 if y >= 26 else 4
        x1 = 17 if y >= 26 else 18
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                col = c("wood", 0) if x == x0 else c("darkwood", 0)
            elif x <= 7:
                col = c("cedar", 4 if x % 2 == 0 else 3)
            elif x <= 13:
                col = c("wood", 4 if x % 3 != 0 else 3)
            elif x <= 16:
                col = c("wood", 2)
            else:
                col = c("darkwood", 2)
            cv.dot(x, y, col)
    cv.hline(5, 17, 27, c("darkwood", 0))

    # Two Heavy Riveted Iron Hoops binding the timber stump (鉄箍, y=18..19 & y=23..24)
    for hy in (18, 23):
        cv.hline(4, 18, hy, c("steel", 3))
        cv.hline(4, 18, hy + 1, c("kuro", 1))
        cv.hline(5, 11, hy, c("steel", 4))
        for rx in (6, 11, 16):
            cv.dot(rx, hy, c("steel", 6 if rx == 6 else 5))

    # 3/4 Top End-Grain Surface of Timber Stump (x=4..18, y=10..15)
    cv.ellipse_fill(11.0, 12.5, 7.2, 3.0, c("wood", 1))
    cv.ellipse_fill(11.0, 12.5, 6.4, 2.3, c("cedar", 5))
    cv.ellipse_fill(11.0, 12.5, 4.5, 1.5, c("floorwood", 4))
    cv.dot(6, 12, c("cedar", 6))
    cv.dot(7, 11, c("cedar", 6))

    # Authentic Rectangular Japanese Swordsmith Block Anvil (和金床, x=8..15, y=3..13)
    # Sunken iron base collar on stump top
    cv.rect(7, 11, 15, 13, c("kuro", 1))
    # Upright rectangular forged iron block (front x=8..13, 3/4 right side x=14..15)
    cv.rect(8, 3, 15, 12, c("steel", 1))
    # Mirror-Polished 3/4 Top Striking Face (y=3..7, x=8..15) - Gleaming steel!
    cv.rect(8, 3, 15, 7, c("steel", 5))
    cv.hline(8, 15, 3, c("steel", 2))
    cv.vline(8, 3, 12, c("steel", 1))
    cv.vline(15, 3, 12, c("kuro", 0))
    # Specular diagonal polish gleam across anvil top face
    cv.hline(9, 13, 4, c("white", 6))
    cv.hline(9, 11, 5, c("coolwhite", 5))
    cv.hline(12, 14, 5, c("steel", 6))
    cv.hline(9, 14, 6, c("steel", 5))
    cv.hline(8, 15, 7, c("steel", 2))
    # Forged dark-iron front face (y=8..12, x=9..13) & shaded 3/4 right face (x=14)
    for ay in range(8, 13):
        cv.hline(9, 13, ay, c("steel", 3 if ay < 10 else 2))
        cv.dot(9, ay, c("steel", 4))
        cv.dot(14, ay, c("kuro", 1))
    cv.hline(8, 15, 12, c("kuro", 0))

    # Master's Cross-Peen Hammer (小鎚) resting on left of stump top (x=2..8, y=11..16)
    cv.rect(5, 11, 8, 13, c("steel", 4))  # steel hammer head
    cv.hline(5, 7, 11, c("steel", 6))
    cv.hline(5, 8, 13, c("kuro", 1))
    cv.line(5, 13, 2, 16, c("cedar", 6))  # oak handle jutting front-left
    cv.line(6, 13, 3, 16, c("wood", 3))

    # Apprentice's Heavy Sledgehammer (大鎚) leaning front-left against stump (x=1..6, y=17..28)
    cv.line(4, 17, 2, 25, c("cedar", 5))
    cv.line(5, 17, 3, 25, c("wood", 3))
    # Heavy forged iron sledge head resting at bottom-left (x=1..5, y=25..28)
    cv.rect(1, 25, 5, 28, c("steel", 2))
    cv.hline(1, 4, 25, c("steel", 5))
    cv.dot(2, 26, c("steel", 4))
    cv.hline(1, 5, 28, c("kuro", 0))

    # --- Right: Long Cedar Quenching Water Trough (水舟 Mizubune, x=21..45, y=9..28) ---
    # Wooden support skids under trough (下駄足, y=26..28)
    cv.rect(24, 26, 27, 28, c("darkwood", 2))
    cv.rect(39, 26, 42, 28, c("darkwood", 2))

    # 3/4 Top Rim & Cool Blue Quenching Water Surface (x=21..44, y=9..18)
    cv.rect(21, 9, 44, 18, c("cedar", 5))
    cv.hline(21, 44, 9, c("wood", 1))
    cv.vline(21, 9, 26, c("wood", 0))
    cv.vline(44, 9, 26, c("darkwood", 0))
    cv.hline(22, 43, 10, c("cedar", 6))  # sunlit back rim top
    cv.hline(22, 43, 17, c("cedar", 6))  # sunlit front rim top
    cv.hline(21, 44, 18, c("wood", 1))
    # Mortised corner tie-pins
    for mx, my in [(22, 10), (43, 10), (22, 17), (43, 17)]:
        cv.dot(mx, my, c("wood", 2))

    # Deep Quenching Water Pool Inside Trough (焼き入れ水, x=23..42, y=11..16)
    cv.rect(23, 11, 42, 11, c("wood", 2))   # inner north cedar lip above water
    cv.rect(23, 12, 42, 16, c("glass", 3))  # cool deep quenching water
    cv.hline(23, 42, 12, c("glass", 1))     # north inner shadow in water
    cv.hline(24, 41, 13, c("blue", 3))
    cv.hline(24, 41, 14, c("glass", 4))
    cv.hline(23, 42, 16, c("glass", 5))
    # Crisp bright water surface ripples & reflections
    cv.hline(26, 30, 13, c("glass", 6))
    cv.hline(33, 37, 15, c("glass", 6))
    cv.dot(28, 14, c("white", 6))
    cv.dot(35, 13, c("glass", 5))

    # Front & 3/4 Right Heavy Cedar Plank Walls of Trough (y=19..26, x=21..45)
    for ty in range(19, 26):
        plank_tone = 4 if ty < 22 else 3
        cv.hline(22, 43, ty, c("cedar", plank_tone))
        cv.dot(44, ty, c("wood", 2))       # 3/4 right end-wall
        cv.dot(45, ty, c("darkwood", 1))
    cv.hline(22, 43, 22, c("wood", 2))     # horizontal plank seam
    # Iron through-bolt rods reinforcing trough ends
    for bx in (24, 41):
        cv.vline(bx, 19, 25, c("wood", 2))
        cv.dot(bx, 20, c("steel", 4))
        cv.dot(bx, 24, c("steel", 3))
    cv.hline(21, 45, 26, c("darkwood", 1))

    # Wooden Water Ladle (柄杓 Hishaku) resting diagonally on right rim (x=37..45, y=7..13)
    cv.ellipse_fill(39.0, 11.0, 2.2, 1.6, c("cedar", 6))
    cv.ellipse_fill(39.0, 11.0, 1.3, 0.9, c("glass", 4))  # water inside ladle cup!
    cv.line(41, 10, 45, 7, c("straw", 5))
    cv.dot(45, 8, c("wood", 2))

    # Long Forging Tongs (火箸 Hibashi) resting between stump & trough rim (x=16..25, y=13..21)
    cv.line(16, 13, 24, 20, c("steel", 5))
    cv.line(17, 15, 25, 19, c("ibushi", 4))
    cv.dot(19, 16, c("kuro", 0))  # tongs pivot rivet
    cv.dot(16, 13, c("white", 6))

    return cv


# ==============================================================================
# 5. se-ogv2-katana-polishing-bench.png (48x32, 3x2 tiles)
#    Sword polisher's workbench (研ぎ師の作業台)
#    Low wooden bench, coopered wooden water tub, graded natural whetstones (砥石),
#    uchiko powder ball (打ち粉) & gleaming bare katana blade + lacquered scabbard
#    resting on crimson silk.
# ==============================================================================
def gen_katana_polishing_bench() -> Canvas:
    cv = Canvas(48, 32)

    # --- Ground Contact Shadows (y=26..30) ---
    cv.ellipse_fill(7.5, 28.0, 5.8, 2.0, c("darkwood", 0))
    cv.rect(14, 27, 46, 29, c("darkwood", 0))
    cv.hline(16, 45, 30, c("kuro", 0))

    # --- Left: Coopered Cedar Polishing Water Tub (研ぎ桶 Togi-Oke, x=2..12, y=14..28) ---
    # Vertical cedar staves body (y=18..27)
    for y in range(18, 28):
        x0 = 3 if y >= 26 else 2
        x1 = 11 if y >= 26 else 12
        for x in range(x0, x1 + 1):
            if x == x0:
                col = c("wood", 1)
            elif x == x1:
                col = c("darkwood", 0)
            elif x <= 5:
                col = c("cedar", 5 if x % 2 == 0 else 4)
            elif x <= 9:
                col = c("cedar", 3 if x % 2 == 0 else 2)
            else:
                col = c("wood", 2)
            cv.dot(x, y, col)
    cv.hline(3, 11, 27, c("darkwood", 0))
    # Two braided bamboo hoops around tub (竹箍, y=20 & y=24)
    for hy in (20, 24):
        cv.hline(2, 12, hy, c("straw", 4))
        cv.hline(8, 12, hy, c("straw", 2))
        cv.dot(12, hy, c("wood", 0))

    # 3/4 Elliptical Tub Rim & Clear Blue Rinse Water (y=14..18, x=2..12)
    cv.ellipse_fill(7.0, 16.0, 5.2, 2.4, c("wood", 1))
    cv.ellipse_fill(7.0, 16.0, 4.6, 1.9, c("cedar", 6))
    cv.ellipse_fill(7.0, 16.2, 3.6, 1.3, c("glass", 4))
    cv.hline(5, 8, 16, c("glass", 6))
    cv.dot(6, 15, c("white", 6))

    # --- Main Low Wooden Polisher's Workbench (研ぎ師の作業台, x=13..45, y=9..28) ---
    # Sturdy Low Bench Legs & Under-Shelf Stretcher (y=22..28)
    cv.rect(15, 22, 18, 28, c("wood", 2))
    cv.vline(15, 22, 27, c("cedar", 4))
    cv.vline(18, 22, 28, c("darkwood", 0))
    cv.rect(40, 22, 43, 28, c("wood", 2))
    cv.vline(40, 22, 27, c("wood", 3))
    cv.vline(43, 22, 28, c("darkwood", 0))
    # Lower wooden storage stretcher bar holding extra polishing block
    cv.rect(18, 25, 40, 26, c("darkwood", 2))
    cv.hline(19, 39, 25, c("wood", 3))

    # Broad 3/4 Top Plank Surface of Workbench (x=13..45, y=10..21) - 12px deep top plane!
    cv.rect(13, 10, 44, 21, c("cedar", 5))
    cv.hline(14, 44, 10, c("wood", 1))
    cv.vline(13, 10, 22, c("wood", 0))
    cv.vline(44, 10, 22, c("darkwood", 0))
    # Warm sunlit hinoki wood grain across top plane
    cv.hline(14, 43, 11, c("cedar", 6))
    cv.hline(14, 34, 12, c("cedar", 6))
    cv.hline(14, 43, 16, c("cedar", 4))
    cv.hline(14, 43, 20, c("floorwood", 5))
    # Front Apron Edge & 3/4 Right Side Thickness of Bench Top (y=21..23)
    cv.hline(13, 44, 21, c("wood", 2))
    cv.hline(14, 43, 22, c("floorwood", 3))
    cv.hline(13, 44, 23, c("darkwood", 1))
    cv.vline(45, 11, 23, c("darkwood", 1))

    # --- Graded Natural Whetstones (砥石 3種: 荒砥・中砥・内曇仕上砥, x=15..29, y=5..12) ---
    # 3 rectangular stone bricks arranged along the upper-left bench rack in crisp 3/4 block view:
    stones = [
        # (x0, x1, top_col, front_col, side_col)
        (15, 18, c("brick", 5), c("brick", 3), c("brick", 1)),       # Reddish terracotta Arato (荒砥)
        (20, 23, c("cream", 5), c("cream", 3), c("cream", 1)),       # Buff-yellow Awasedo Nakato (中砥)
        (25, 28, c("kawara", 7), c("kawara", 5), c("kawara", 2)),    # Pale blue-grey Uchigumori (内曇砥)
    ]
    for sx0, sx1, c_top, c_front, c_side in stones:
        # Wooden whetstone base block (砥石台)
        cv.rect(sx0, 10, sx1 + 1, 12, c("wood", 2))
        # 3/4 Stone block: top (y=5..7), front (y=8..10), right side (sx1+1)
        cv.rect(sx0, 5, sx1, 7, c_top)
        cv.hline(sx0, sx1, 5, c("stone", 2))
        cv.rect(sx0, 8, sx1, 10, c_front)
        cv.vline(sx1 + 1, 6, 11, c_side)
        cv.hline(sx0, sx1 + 1, 11, c("darkwood", 1))

    # Active wet finishing whetstone at front-left of bench beside water tub (x=14..18, y=14..18)
    cv.rect(14, 14, 18, 16, c("kinari", 5))
    cv.hline(15, 17, 15, c("steel", 4))  # dark grey togi-jiru steel slurry streak!
    cv.rect(14, 17, 18, 18, c("wood", 3))

    # --- Uchiko Silk Powder Ball (打ち粉) & Clove-Oil Bottle (丁子油) at Upper-Right (x=31..42, y=5..12) ---
    # Small black-lacquer round tray (x=30..42, y=8..12)
    cv.rect(30, 8, 42, 11, c("kuro", 1))
    cv.hline(31, 41, 8, c("red", 2))
    cv.hline(30, 42, 11, c("kuro", 0))
    # Fluffy white silk Uchiko pom-pom ball with crimson tie collar & bamboo stick (x=31..36, y=5..10)
    cv.ellipse_fill(33.0, 7.0, 2.1, 2.0, c("white", 6))
    cv.dot(34, 8, c("coolwhite", 4))
    cv.dot(32, 6, c("white", 6))
    cv.dot(34, 9, c("red", 4))      # crimson silk neck collar
    cv.dot(35, 9, c("red", 3))
    cv.hline(35, 37, 10, c("straw", 5))  # short wooden handle
    # Tiny amber/glass Choji-abura clove oil bottle with red stopper (x=39..41, y=5..10)
    cv.dot(40, 5, c("red", 4))
    cv.rect(39, 6, 41, 9, c("yellow", 4))
    cv.dot(39, 7, c("white", 6))
    cv.hline(39, 41, 9, c("orange", 3))

    # --- Crimson Silk Presentation Cloth (緋毛氈・刀拭い絹, x=19..43, y=13..21) ---
    cv.rect(19, 13, 43, 20, c("red", 3))
    cv.hline(19, 43, 13, c("red", 1))
    cv.hline(20, 42, 14, c("red", 4))
    cv.vline(19, 14, 20, c("maple", 2))
    cv.vline(43, 14, 20, c("red", 1))
    # Draped front fold of crimson silk hanging slightly over front bench lip (x=22..41, y=21..22)
    cv.hline(22, 41, 21, c("red", 2))
    cv.hline(24, 39, 22, c("red", 1))
    # Gold brocade corner accents on silk cloth
    cv.dot(20, 14, c("yellow", 4))
    cv.dot(42, 14, c("yellow", 4))
    cv.dot(20, 19, c("yellow", 3))
    cv.dot(42, 19, c("yellow", 3))

    # --- Gleaming Bare Katana Blade (白刃, x=20..42, y=14..16) ---
    # Unpolished dark iron Nakago tang on left (茎, x=20..24, y=16) with mekugi-ana peg hole
    cv.hline(20, 24, 16, c("steel", 2))
    cv.dot(22, 16, c("kuro", 0))   # mekugi-ana hole!
    # Gold Habaki blade collar (鎺, x=25, y=15..16)
    cv.vline(25, 15, 16, c("yellow", 5))
    # Curved razor-sharp polished steel katana blade (x=26..42, gentle sori upward to kissaki at x=42!)
    for bx in range(26, 43):
        rise = 1 if bx >= 37 else 0
        by_back = 15 - rise   # mune / shinogi-ji (mirror steel-blue ridge)
        by_edge = 16 - rise   # ha / hamon (gleaming silver-white temper edge)
        cv.dot(bx, by_back, c("steel", 4 if bx % 4 != 0 else 5))
        # Wavy white-silver hamon temper line!
        hamon_col = c("white", 6) if (bx % 2 == 0 or bx >= 40) else c("coolwhite", 5)
        cv.dot(bx, by_edge, hamon_col)
    # Chiseled Kissaki point glint at x=42, y=14..15
    cv.dot(42, 14, c("white", 6))

    # --- Black-Lacquered Scabbard (黒呂塗鞘 Saya & Sageo Cord, x=21..42, y=18..20) ---
    cv.hline(21, 38, 19, c("kuro", 0))
    cv.hline(36, 42, 18, c("kuro", 0))
    # Glossy urushi lacquer top specular reflection streak
    cv.hline(23, 35, 18, c("kuro", 3))
    cv.hline(26, 31, 18, c("ibushi", 6))
    cv.hline(37, 41, 17, c("kuro", 2))
    # Gold Koiguchi mouth collar (鯉口, x=21, y=18..19) & Kojiri end cap (x=42, y=18)
    cv.vline(21, 18, 19, c("yellow", 4))
    cv.dot(42, 18, c("yellow", 3))
    # Gold Kurikata knob & knotted crimson/gold Sageo cord draping over bench front (x=27..30, y=19..24)
    cv.dot(27, 19, c("yellow", 4))
    cv.hline(27, 30, 20, c("orange", 4))
    cv.vline(28, 21, 24, c("red", 4))
    cv.dot(29, 23, c("yellow", 4))

    return cv


# ==============================================================================
# 6. se-ogv2-kaidan-tansu.png (48x48, 3x3 tiles)
#    Iconic Edo merchant staircase chest (階段箪笥 Kaidan-Dansu)
#    Warm zelkova (欅) 4-step wooden stair unit integrated with black-iron
#    fitted drawers & sliding cupboard doors in rich 3/4 perspective.
# ==============================================================================
def gen_kaidan_tansu() -> Canvas:
    cv = Canvas(48, 48)

    # 4 steps ascending Left -> Right:
    #   Step 1: x=4..12,  tread top y=28..34, front cabinet y=35..43
    #   Step 2: x=13..21, tread top y=20..26, front cabinet y=27..43
    #   Step 3: x=22..30, tread top y=12..18, front cabinet y=19..43
    #   Step 4: x=31..40, tread top y=4..10,  front cabinet y=11..43
    #   3/4 Right Side Wall: x=41..44, y=5..44

    # --- Ground Contact Shadow & Base Plinth (台輪, y=43..46) ---
    cv.rect(5, 44, 46, 46, c("darkwood", 0))
    cv.hline(6, 45, 46, c("kuro", 0))
    # Heavy dark zelkova base plinth rail (x=4..44, y=43..44)
    cv.hline(4, 43, 43, c("wood", 2))
    cv.hline(4, 44, 44, c("darkwood", 1))
    # Forged black-iron base corner brackets (隅金具)
    for cx0 in (4, 5, 39, 40):
        cv.vline(cx0, 42, 44, c("kuro", 1))
    cv.dot(5, 43, c("steel", 4))
    cv.dot(40, 43, c("steel", 4))

    # --- Main Warm Zelkova (欅 Keyaki) Cabinet Frame Body ---
    steps = [
        (4, 12, 28, 34, 35),
        (13, 21, 20, 26, 27),
        (22, 30, 12, 18, 19),
        (31, 40, 4, 10, 11),
    ]
    for idx, (x0, x1, ty0, ty1, fy0) in enumerate(steps):
        # Fill front cabinet column below tread in rich zelkova frame tone
        cv.rect(x0, fy0, x1, 42, c("floorwood", 2))
        cv.vline(x0, ty0, 43, c("wood", 0) if idx == 0 else c("wood", 1))
        # Vertical step riser shadow along right side where next higher step rises
        if idx < 3:
            cv.vline(x1, ty0, ty1, c("floorwood", 3))

        # 3/4 Sunlit Horizontal Wooden Stair Tread (段板天面, 7px deep!)
        cv.rect(x0, ty0, x1, ty1, c("floorwood", 4))
        cv.hline(x0, x1, ty0, c("wood", 1))            # crisp back outline
        cv.hline(x0 + 1, x1, ty0 + 1, c("cedar", 6))    # bright top-left bevel
        cv.hline(x0 + 1, x1, ty0 + 2, c("floorwood", 5))
        cv.hline(x0 + 1, x1, ty0 + 4, c("floorwood", 4))
        # Subtle warm keyaki wood-grain streak on tread
        cv.hline(x0 + 2, x1 - 1, ty0 + 3, c("cedar", 5))
        # Overhanging front stair nosing (段鼻) + crisp under-nosing shadow
        cv.hline(x0, x1, ty1, c("cedar", 6))
        cv.dot(x0, ty1, c("floorwood", 3))
        cv.hline(x0 + 1, x1, fy0, c("wood", 1))

    # --- 3/4 Tall Right Side Depth Wall (側面框パネル, x=41..44, y=4..44) ---
    cv.vline(40, 4, 43, c("wood", 1))
    cv.rect(41, 5, 43, 43, c("floorwood", 1))
    cv.vline(44, 6, 44, c("darkwood", 0))
    # Top side bevel sloping 1px for 3/4 depth
    cv.hline(41, 43, 5, c("wood", 2))
    # Recessed side panels on right wall
    for py0, py1 in [(8, 18), (20, 31), (33, 41)]:
        cv.rect(42, py0, 43, py1, c("wood", 2))
        cv.vline(42, py0, py1, c("floorwood", 2))
    # Heavy iron side carrying bail (棹通し金具) on right wall
    cv.rect(42, 24, 43, 26, c("kuro", 1))
    cv.dot(42, 25, c("steel", 4))

    # Helper to draw an authentic Edo Keyaki Drawer with hand-forged black-iron hardware
    def draw_drawer(dx0: int, dy0: int, dx1: int, dy1: int, *, lock_right: bool = False) -> None:
        # Outer dark frame groove
        cv.rect(dx0, dy0, dx1, dy1, c("wood", 1))
        # Polished warm zelkova drawer face with burl grain highlights
        ix0, iy0, ix1, iy1 = dx0 + 1, dy0 + 1, dx1 - 1, dy1 - 1
        cv.rect(ix0, iy0, ix1, iy1, c("floorwood", 3))
        cv.hline(ix0, ix1, iy0, c("floorwood", 5))     # sunlit upper drawer bevel
        cv.vline(ix0, iy0, iy1, c("floorwood", 4))
        cv.hline(ix0, ix1, iy1, c("floorwood", 2))
        # Subtle warm keyaki burl wave
        if ix1 - ix0 >= 4 and iy1 - iy0 >= 3:
            cv.hline(ix0 + 1, ix0 + 3, iy0 + 2, c("cha", 6))
            cv.dot(ix1 - 1, iy0 + 1, c("floorwood", 4))

        # Black-iron corner brackets (隅金具) on larger drawers
        if ix1 - ix0 >= 6:
            cv.dot(ix0, iy0, c("kuro", 1))
            cv.dot(ix1, iy0, c("kuro", 1))
            cv.dot(ix0, iy1, c("kuro", 1))
            cv.dot(ix1, iy1, c("kuro", 1))

        # Center forged black-iron Warabite bail handle & escutcheon (蕨手引手金具)
        mx = (ix0 + ix1) // 2
        my = (iy0 + iy1) // 2
        cv.hline(mx - 1, mx + 1, my, c("kuro", 0))
        cv.dot(mx - 1, my + 1, c("kuro", 1))
        cv.dot(mx + 1, my + 1, c("kuro", 1))
        cv.hline(mx - 1, mx + 1, my + 1, c("steel", 3))  # iron U-bail handle
        cv.dot(mx, my, c("steel", 5))                    # specular iron pin glint
        if lock_right and ix1 - mx >= 3:
            # Circular brass/iron lock plate (錠前金具) on right of drawer
            cv.dot(ix1 - 1, my, c("yellow", 4))
            cv.dot(ix1 - 1, my + 1, c("kuro", 0))

    # 1. Step 1 Bottom Drawer (x=5..12, y=36..42)
    draw_drawer(5, 36, 12, 42)

    # 2. Step 2 Stacked Merchant Drawers (x=13..21, y=28..34 & y=35..42)
    draw_drawer(13, 28, 21, 34)
    draw_drawer(13, 35, 21, 42)

    # 3. Step 4 Upper Secret Ledger Drawer (x=31..39, y=12..18)
    draw_drawer(31, 12, 39, 18, lock_right=True)

    # 4. Central Sliding Cupboard Doors (引き違い戸, x=22..39, y=20..33)
    cv.rect(22, 20, 39, 33, c("wood", 0))
    # Top & bottom wooden sliding tracks (鴨居・敷居溝)
    cv.hline(23, 38, 20, c("wood", 2))
    cv.hline(23, 38, 33, c("floorwood", 3))
    # Left recessed sliding door leaf (x=23..30, y=21..32)
    cv.rect(23, 21, 30, 32, c("floorwood", 3))
    cv.vline(23, 21, 32, c("floorwood", 4))
    cv.hline(23, 30, 21, c("floorwood", 4))
    # Decorative horizontal zelkova muntin bar across sliding doors (中桟, y=26)
    cv.hline(23, 30, 26, c("wood", 2))
    # Overlap vertical drop-shadow cast by right front door onto left door at x=30
    cv.vline(30, 21, 32, c("wood", 1))

    # Right overlapping front sliding door leaf (x=31..38, y=21..32)
    cv.rect(31, 21, 38, 32, c("floorwood", 4))
    cv.vline(31, 21, 32, c("cedar", 6))  # crisp sunlit leading stile of overlapping door!
    cv.hline(31, 38, 21, c("floorwood", 5))
    cv.hline(32, 38, 26, c("wood", 2))
    # Warm zelkova grain accents on both sliding doors
    cv.hline(25, 28, 23, c("cha", 6))
    cv.hline(33, 36, 29, c("cha", 6))
    # Round black-iron recessed finger pulls (丸引手金具) on both doors
    for hx in (28, 33):
        cv.rect(hx, 27, hx + 1, 28, c("kuro", 0))
        cv.dot(hx, 27, c("steel", 4))

    # 5. Bottom-Right Twin Wide Safe Drawers (x=22..30 & x=31..39, y=35..42)
    draw_drawer(22, 35, 30, 42)
    draw_drawer(31, 35, 39, 42, lock_right=True)

    # Structural Horizontal Rail Divider between Cupboard & Bottom Drawers (x=22..39, y=34)
    cv.hline(22, 39, 34, c("floorwood", 3))
    cv.hline(31, 39, 19, c("floorwood", 3))

    return cv


SPRITES = [
    ("se-ogv2-karakuri-revolving-wall.png", gen_karakuri_revolving_wall),
    ("se-ogv2-hidden-floor-trapdoor.png", gen_hidden_floor_trapdoor),
    ("se-ogv2-katana-forge-bellows.png", gen_katana_forge_bellows),
    ("se-ogv2-sword-anvil-quench.png", gen_sword_anvil_quench),
    ("se-ogv2-katana-polishing-bench.png", gen_katana_polishing_bench),
    ("se-ogv2-kaidan-tansu.png", gen_kaidan_tansu),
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
            f"{filename:38s} {rep.width:2d}x{rep.height:2d} "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256} [{status}]"
        )
        if not rep.ok:
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
