#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V32) — Occult-Zombie Hero Buildings A.

Handcrafted 3/4 top-down pixel-art generator for Barricaded Korean Urban
Quarantine Buildings (`occult_zombie`), strictly locked to
`harness/object-gen-v2/palettes/occult-zombie.json` (`pv=0, av=0, #000000=0`),
featuring material-specific `ramp[0]` contours, rich 3/4 rooftop planes
(37-39% visible rooftop depth), boarded/taped windows, sandbag barricades,
2-tone ground contact shadows, and strict Mode-1 (`방식 1`) text-free
pictogram signboard fascia slots (ZERO Hangul, English, or numbers!).

Generates 4 Hero Buildings:
  1. oz-f18-bld-quarantined-highschool.png (9x7 = 144x112px, signSlot: dx=3, dy=4, w=3, h=1)
  2. oz-f18-bld-barricaded-police-box.png  (6x6 =  96x96px,  signSlot: dx=1, dy=3, w=4, h=1)
  3. oz-f18-bld-sealed-pharmacy.png        (6x6 =  96x96px,  signSlot: dx=1, dy=3, w=4, h=1)
  4. oz-f18-bld-shuttered-convenience.png  (6x6 =  96x96px,  signSlot: dx=1, dy=3, w=4, h=1)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "meta_v32.json"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas with material-ramp shading helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]
        self._color_to_ramp: dict[Color, tuple[str, int]] = {}
        for rname, cols in R.items():
            for i, col in enumerate(cols):
                if col not in self._color_to_ramp:
                    self._color_to_ramp[col] = (rname, i)

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def darken_at(self, x: int, y: int, steps: int = 1) -> None:
        c = self.get(x, y)
        if c[3] == 0:
            return
        info = self._color_to_ramp.get(c)
        if info is not None:
            rname, idx = info
            self.p(x, y, C(rname, max(0, idx - steps)))

    def darken_rect(self, x0: int, y0: int, x1: int, y1: int, steps: int = 1) -> None:
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.darken_at(x, y, steps)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = [c for row in self.px for c in row]
        im.putdata(flat)
        im.save(path)


# ==============================================================================
# Shared Quarantine Urban Architectural Helpers
# ==============================================================================
def draw_ground_shadow(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    wall_right_cast: tuple[int, int, int] | None = None,
) -> None:
    """2-tone opaque contact + cast ground shadow (outer pavement[0], inner kuro[0])."""
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    rx = max(1.0, (x1 - x0) * 0.5)
    ry = max(1.0, (y1 - y0) * 0.5)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            dist = max(abs(dx) ** 1.6 + abs(dy) ** 1.6, 0.0)
            if dist <= 1.05:
                cv.p_under(x, y, C("kuro", 0) if dist <= 0.72 else C("pavement", 0))
    if wall_right_cast is not None:
        wx, ry0, ry1 = wall_right_cast
        for y in range(ry0, ry1 + 1):
            cv.p_under(wx, y, C("kuro", 0))
            cv.p_under(wx + 1, y, C("pavement", 0))


def draw_plank(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "cedar",
    thickness: int = 2,
) -> None:
    """Nailed wooden barricade plank with darkwood/wood contour and steel nail heads."""
    dx = x1 - x0
    dy = y1 - y0
    steps = max(abs(dx), abs(dy), 1)
    for i in range(steps + 1):
        px = int(round(x0 + dx * i / steps))
        py = int(round(y0 + dy * i / steps))
        cv.p(px, py - 1, C("wood", 0))
        cv.p(px, py, C(ramp, 5 if i < steps // 2 else 4))
        if thickness >= 2:
            cv.p(px, py + 1, C(ramp, 3))
            cv.p(px, py + 2, C("wood", 1))
        else:
            cv.p(px, py + 1, C("wood", 1))
    # Nail heads near plank ends
    for nx, ny in ((x0 + 1, y0), (x1 - 1, y1)):
        cv.p(nx, ny, C("steel", 6))


def draw_quarantine_tape(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Yellow-and-dark hazard quarantine tape ribbon (strictly stripe-only, zero text)."""
    dx = x1 - x0
    dy = y1 - y0
    steps = max(abs(dx), abs(dy), 1)
    for i in range(steps + 1):
        px = int(round(x0 + dx * i / steps))
        py = int(round(y0 + dy * i / steps))
        stripe = (i // 2) % 2 == 0
        cv.p(px, py, C("cha", 7) if stripe else C("kuro", 1))
        if abs(dy) <= abs(dx) // 2:
            cv.p(px, py + 1, C("yellow", 3) if stripe else C("kuro", 0))


def draw_sandbag(cv: Canvas, x0: int, y0: int, w: int = 7, h: int = 4, seed: int = 0) -> None:
    """Plump 3/4 burlap sandbag with tied neck seam and top-left highlight."""
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x in (x0, x1)) and (y in (y0, y1)):
                continue
            if y == y0:
                cv.p(x, y, C("soil", 0))
            elif y == y1 or x == x1:
                cv.p(x, y, C("soil", 1))
            elif x == x0:
                cv.p(x, y, C("soil", 1))
            elif y == y0 + 1:
                cv.p(x, y, C("yellow", 4 if (x + seed) % 3 != 0 else 3))
            else:
                cv.p(x, y, C("straw", 3 if (x + y + seed) % 2 == 0 else 2))
    # Burlap tie cinch on one end
    cv.p(x1 - 1, y0 + 1, C("soil", 2))


def draw_ac_condenser(cv: Canvas, x0: int, y0: int, w: int = 12, h: int = 9) -> None:
    """3/4 Korean rooftop outdoor AC condenser unit with fan grille & bracket shadow."""
    x1, y1 = x0 + w - 1, y0 + h - 1
    cv.rect(x0 + 1, y1 + 1, x1 + 1, y1 + 2, C("kuro", 0))
    cv.vline(x1 + 1, y0 + 2, y1 + 1, C("kuro", 0))
    cv.rect(x0, y0, x1, y1, C("steel", 0))
    # 3/4 top lid
    cv.rect(x0 + 1, y0 + 1, x1 - 1, y0 + 2, C("coolwhite", 4))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, C("white", 5))
    # Front housing
    cv.rect(x0 + 1, y0 + 3, x1 - 1, y1 - 1, C("concrete", 5))
    cv.vline(x0 + 1, y0 + 3, y1 - 1, C("white", 5))
    cv.vline(x1 - 1, y0 + 3, y1 - 1, C("concrete", 3))
    # Circular dark fan grille on left
    fcx, fcy = x0 + 4, y0 + 5
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 2:
                continue
            px, py = fcx + dx, fcy + dy
            if dx == 0 and dy == 0:
                cv.p(px, py, C("steel", 4))
            elif (dx + dy) % 2 == 0:
                cv.p(px, py, C("kuro", 0))
            else:
                cv.p(px, py, C("steel", 1))
    # Louvered side panel on right
    for ly in range(y0 + 4, y1 - 1, 2):
        cv.hline(x0 + 8, x1 - 2, ly, C("steel", 2))


# ==============================================================================
# 1. Quarantined High School — `oz-f18-bld-quarantined-highschool.png` (144x112)
# ==============================================================================
def build_quarantined_highschool() -> Canvas:
    """9x7 tiles (144x112px): Authentic Korean 3-story brick-and-cream-concrete
    high school wing in 3/4 top-down view:
      - Green waterproof urethane rooftop (y=6..42, 37% height) with FRP water
        tank, stairwell bulkhead, and makeshift blue survivor tarp shelter.
      - Boarded-up classroom windows with nailed wooden planks & yellow
        quarantine tape.
      - Central portico entrance (dy=5..6 -> y=80..108) with Mode-1 Open-Book +
        Flaming Torch school crest pictogram signboard at `signSlot`
        (dx=3..5, dy=4 -> x=48..95, y=64..79, ZERO text/letters!).
    """
    cv = Canvas(144, 112)

    # ------------------------------------------------------------------
    # A. 2-Tone Contact Shadow & Concrete Foundation Plinth (y=102..111)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 3, 105, 140, 111, wall_right_cast=(139, 43, 106))
    draw_ground_shadow(cv, 138, 9, 141, 40, wall_right_cast=(139, 9, 40))
    draw_ground_shadow(cv, 44, 107, 99, 111)

    cv.rect(4, 102, 139, 106, C("concrete", 0))
    cv.hline(5, 138, 103, C("cream", 5))
    cv.hline(5, 138, 104, C("concrete", 3))
    cv.hline(5, 138, 105, C("pavement", 2))

    # ------------------------------------------------------------------
    # B. Korean Brick-and-Cream-Concrete School Facade (x=5..138, y=42..102)
    # ------------------------------------------------------------------
    # Running-bond red-brown Korean school brickwork background
    cv.rect(5, 42, 138, 102, C("brick", 0))
    for y in range(43, 102):
        course = (y - 43) // 3
        mortar_y = (y - 43) % 3 == 0
        stagger = 3 if (course % 2 == 1) else 0
        for x in range(6, 138):
            mortar_x = (x + stagger) % 6 == 0
            n = _hnoise(x, y, 32)
            if mortar_y:
                cv.p(x, y, C("cream", 1 if x > 105 else 2))
            elif mortar_x:
                cv.p(x, y, C("brick", 1))
            else:
                shade = 4 if x < 55 else (3 if x < 108 else 2)
                if n % 7 == 0:
                    shade = min(5, shade + 1)
                elif n % 11 == 0:
                    shade = max(1, shade - 1)
                cv.p(x, y, C("brick", shade))

    # Cream-concrete structural pilasters & horizontal spandrel lintels
    # Horizontal floor slabs: 3F/roof lintel (y=43..44), mid spandrel (y=54..55),
    # 2F sill/frieze band (y=64..79), 1F sill (y=99..101)
    for hy, c_top, c_bot in ((43, 5, 3), (62, 5, 3), (80, 5, 3), (100, 4, 2)):
        cv.hline(6, 137, hy, C("cream", c_top))
        cv.hline(6, 137, hy + 1, C("cream", c_bot))

    # Vertical cream-concrete columns dividing school bays
    pier_spans = ((5, 10), (43, 48), (95, 100), (133, 138))
    for px0, px1 in pier_spans:
        cv.rect(px0, 42, px1, 102, C("concrete", 0))
        for y in range(43, 102):
            ry = (y - 43) % 6
            for x in range(px0 + 1, px1):
                if ry == 0:
                    cv.p(x, y, C("cream", 2))
                elif x == px0 + 1:
                    cv.p(x, y, C("cream", 6))
                elif x == px1 - 1:
                    cv.p(x, y, C("cream", 3))
                else:
                    cv.p(x, y, C("cream", 5 if x < 96 else 4))

    # Helper for Korean school multi-pane classroom window bays (boarded & taped)
    def draw_classroom_bay(wx0: int, wy0: int, wx1: int, wy1: int, seed: int, boarded: int) -> None:
        cv.rect(wx0, wy0, wx1, wy1, C("ink", 0))
        cv.frame(wx0, wy0, wx1, wy1, C("concrete", 1))
        cv.hline(wx0, wx1, wy1, C("cream", 5))  # Concrete sill
        inner_x0, inner_x1 = wx0 + 1, wx1 - 1
        inner_y0, inner_y1 = wy0 + 1, wy1 - 1
        mid_x = (inner_x0 + inner_x1) // 2
        transom_y = inner_y0 + 3

        for y in range(inner_y0, inner_y1 + 1):
            for x in range(inner_x0, inner_x1 + 1):
                if x == mid_x or y == transom_y:
                    cv.p(x, y, C("steel", 4))
                else:
                    # Dark classroom interior: green chalkboard & wooden desks silhouette
                    if y >= inner_y1 - 2 and (x + seed) % 4 != 0:
                        cv.p(x, y, C("wood", 2))
                    elif inner_y0 + 4 <= y <= inner_y1 - 3 and x < mid_x - 1 and seed % 2 == 0:
                        cv.p(x, y, C("green", 0))
                    else:
                        diag = (x - inner_x0) + (y - inner_y0)
                        if diag in (2, 3) and y < transom_y + 4:
                            cv.p(x, y, C("glass", 5 if diag == 2 else 3))
                        else:
                            cv.p(x, y, C("glass", 1 if y > transom_y else 2))

        # Jagged broken pane crack on alternating windows
        if seed % 2 == 1:
            cv.line(mid_x + 2, transom_y + 2, wx1 - 2, wy1 - 2, C("glass", 6))
            cv.p(mid_x + 3, transom_y + 4, C("ink", 0))

        # Nailed wooden barricade planks & quarantine hazard tape
        if boarded == 1:
            draw_plank(cv, wx0 + 1, wy0 + 6, wx1 - 1, wy1 - 3, ramp="cedar", thickness=2)
            draw_plank(cv, wx0 + 1, wy1 - 3, wx1 - 1, wy0 + 5, ramp="cha", thickness=1)
        elif boarded == 2:
            draw_plank(cv, wx0 + 1, wy0 + 5, wx1 - 1, wy0 + 6, ramp="cedar", thickness=2)
            draw_plank(cv, wx0 + 1, wy1 - 4, wx1 - 1, wy1 - 3, ramp="wood", thickness=2)
            draw_quarantine_tape(cv, wx0 + 1, wy1 - 2, wx1 - 1, wy0 + 4)
        else:
            draw_plank(cv, wx0 + 1, wy0 + 7, wx1 - 1, wy0 + 5, ramp="cha", thickness=2)
            draw_quarantine_tape(cv, wx0 + 1, wy0 + 4, wx1 - 1, wy1 - 2)

    # Upper classroom windows (3F/2F stacked pair in y=45..62)
    # Left wing (x=12..41): 2 classroom bays
    draw_classroom_bay(12, 45, 25, 61, seed=1, boarded=1)
    draw_classroom_bay(28, 45, 41, 61, seed=2, boarded=2)
    # Center corridor/hallway 3 classroom bays above signSlot (x=50..93, y=45..61)
    draw_classroom_bay(50, 45, 62, 61, seed=3, boarded=2)
    draw_classroom_bay(65, 45, 78, 61, seed=4, boarded=3)
    draw_classroom_bay(81, 45, 93, 61, seed=5, boarded=1)
    # Right wing (x=102..131): 2 classroom bays
    draw_classroom_bay(102, 45, 115, 61, seed=6, boarded=3)
    draw_classroom_bay(118, 45, 131, 61, seed=7, boarded=1)

    # Lower 1F classroom windows (y=82..99) on Left & Right wings
    draw_classroom_bay(12, 82, 25, 99, seed=8, boarded=2)
    draw_classroom_bay(28, 82, 41, 99, seed=9, boarded=1)
    draw_classroom_bay(102, 82, 115, 99, seed=10, boarded=1)
    draw_classroom_bay(118, 82, 131, 99, seed=11, boarded=2)

    # Long diagonal quarantine hazard tape stretched across brick spandrel
    draw_quarantine_tape(cv, 11, 77, 42, 79)
    draw_quarantine_tape(cv, 101, 78, 132, 76)

    # ------------------------------------------------------------------
    # C. Mode-1 School Crest Pictogram Fascia (`signSlot`: dx=3..5, dy=4)
    #    Exact `signSlot` = x=48..95, y=64..79 (48x16px) — ZERO text/letters!
    # ------------------------------------------------------------------
    # Flanking architectural brick-and-cream-stone frieze band (x=6..47 & x=96..137, y=64..79)
    for fx0, fx1 in ((11, 42), (101, 132)):
        cv.rect(fx0, 65, fx1, 77, C("concrete", 1))
        cv.frame(fx0, 65, fx1, 77, C("cream", 4))
        cv.rect(fx0 + 2, 67, fx1 - 2, 75, C("brick", 2))
        # Subtle geometric diamond architectural relief tiles (pure ornament, no text)
        for rx in (fx0 + 8, (fx0 + fx1) // 2, fx1 - 8):
            cv.p(rx, 70, C("cream", 5))
            cv.hline(rx - 1, rx + 1, 71, C("cream", 5))
            cv.p(rx, 71, C("cha", 6))
            cv.p(rx, 72, C("cream", 4))

    # Strict `signSlot` Box (x=48..95, y=64..79): Carved Granite & Brass Plaque
    cv.rect(48, 64, 95, 79, C("ink", 0))
    cv.frame(48, 64, 95, 79, C("stone", 0))
    cv.frame(49, 65, 94, 78, C("cha", 6))
    cv.hline(49, 94, 65, C("cha", 7))
    cv.frame(50, 66, 93, 77, C("cream", 5))
    # Deep forest-slate enamel crest field (x=51..92, y=67..76)
    for y in range(67, 77):
        for x in range(51, 93):
            cv.p(x, y, C("green", 0) if (x + y) % 3 != 0 else C("ink", 1))

    # Symmetrical emerald laurel branches flanking the central crest (x=54..61 & x=82..89)
    for side in (-1, 1):
        for step in range(5):
            lx = int(round(71.5 + side * (11 + step * 1.4)))
            ly = 75 - step * 2 + (1 if step >= 3 else 0)
            cv.p(lx, ly, C("green", 4))
            cv.p(lx - side, ly + 1, C("green", 3))
        # Brass horizontal wing bars near plaque edges
        wx0 = 53 if side == -1 else 86
        cv.hline(wx0, wx0 + 4, 71, C("cha", 6))
        cv.p(wx0 + 2, 69, C("cha", 7))
        cv.p(wx0 + 2, 73, C("cha", 5))

    # Central Open-Book Pictogram (x=63..80, y=71..76)
    # Book dark leather cover backing
    cv.rect(63, 72, 80, 76, C("cha", 3))
    cv.hline(64, 79, 76, C("cha", 5))
    # Left & Right curved open white pages (x=64..70 and x=73..79, y=71..75)
    for y in range(71, 76):
        for x in range(64, 80):
            if x in (71, 72):
                # Center book spine
                cv.p(x, y, C("cream", 3) if y < 75 else C("cha", 6))
            else:
                arch = 1 if abs(x - 71.5) in (3.5, 4.5, 5.5) and y == 71 else 0
                if y == 71 and arch == 0 and abs(x - 71.5) > 6:
                    continue
                cv.p(x, y, C("white", 6 if y <= 73 else 5))
    # Subtle horizontal page-edge shading at bottom of book
    cv.hline(64, 70, 75, C("cream", 4))
    cv.hline(73, 79, 75, C("cream", 4))

    # Rising Golden Torch & Bright Flame Pictogram above Book Spine (x=69..74, y=66..73)
    # Brass torch handle & cup
    cv.rect(71, 70, 72, 73, C("cha", 6))
    cv.hline(70, 73, 70, C("cha", 7))
    # Multi-tone flame rising at y=66..69
    cv.hline(70, 73, 69, C("aka", 5))
    cv.hline(70, 73, 68, C("aka", 6))
    cv.hline(71, 72, 68, C("white", 6))
    cv.hline(71, 72, 67, C("aka", 7))
    cv.p(71, 66, C("cha", 7))

    # ------------------------------------------------------------------
    # D. Central Portico Entrance (`dy=5..6` -> x=44..99, y=80..109)
    # ------------------------------------------------------------------
    # Projecting concrete portico canopy slab (x=43..100, y=80..84)
    cv.rect(43, 80, 100, 84, C("concrete", 0))
    cv.hline(44, 99, 81, C("white", 5))
    cv.hline(44, 99, 82, C("cream", 5))
    cv.hline(44, 99, 83, C("concrete", 3))
    cv.darken_rect(45, 85, 98, 86, steps=1)

    # Twin portico concrete pillars (x=45..50 and x=93..98, y=85..104)
    for px0, px1 in ((45, 50), (93, 98)):
        cv.rect(px0, 85, px1, 104, C("concrete", 0))
        cv.vline(px0 + 1, 85, 103, C("cream", 6))
        cv.rect(px0 + 2, 85, px1 - 1, 103, C("cream", 4))
        cv.vline(px1 - 1, 85, 103, C("concrete", 2))

    # Recessed school lobby double glass doors barricaded with stacked desks & planks (x=51..92, y=85..103)
    cv.rect(51, 85, 92, 103, C("ink", 0))
    cv.frame(52, 86, 91, 103, C("steel", 4))
    # 4-panel aluminum school entrance doors
    for dx0, dx1 in ((54, 61), (63, 70), (73, 80), (82, 89)):
        cv.rect(dx0, 87, dx1, 102, C("glass", 1))
        cv.line(dx0 + 1, 91, dx0 + 4, 88, C("glass", 4))
        # Stacked wooden school desks/chairs piled inside lobby behind glass!
        cv.rect(dx0 + 1, 95, dx1 - 1, 102, C("wood", 3))
        cv.hline(dx0 + 1, dx1 - 1, 95, C("cedar", 5))
        cv.vline(dx0 + 2, 93, 96, C("steel", 3))
    cv.vline(71, 86, 102, C("steel", 5))
    cv.vline(72, 86, 102, C("steel", 2))
    # Heavy nailed cross-barricade planks & steel chain across main doors
    draw_plank(cv, 53, 93, 90, 96, ramp="cedar", thickness=2)
    draw_plank(cv, 55, 99, 88, 92, ramp="cha", thickness=2)
    cv.hline(68, 75, 95, C("steel", 6))

    # Wide concrete portico stairs (y=104..108) with yellow quarantine tape & cones
    for s_idx, (sx0, sx1, sy) in enumerate(((46, 97, 104), (44, 99, 106), (42, 101, 108))):
        cv.rect(sx0, sy, sx1, sy + 1, C("concrete", 0))
        cv.hline(sx0 + 1, sx1 - 1, sy, C("cream", 5 - s_idx))

    # Quarantine tape stretched between orange safety cones on portico steps
    draw_quarantine_tape(cv, 48, 105, 95, 105)
    for cx in (47, 96):
        cv.rect(cx - 1, 103, cx + 2, 107, C("aka", 0))
        cv.vline(cx, 103, 106, C("aka", 6))
        cv.vline(cx + 1, 104, 106, C("aka", 4))
        cv.hline(cx, cx + 1, 105, C("white", 6))

    # ------------------------------------------------------------------
    # E. 3/4 Green Waterproof Urethane Rooftop (y=3..42, 37% height!)
    # ------------------------------------------------------------------
    # Overhanging concrete roof cornice (x=3..140, y=39..42)
    cv.rect(3, 39, 140, 42, C("concrete", 0))
    cv.hline(4, 139, 40, C("white", 5))
    cv.hline(4, 139, 41, C("cream", 4))

    # Stepped concrete parapet walls (x=4..139, y=7..39)
    cv.rect(4, 7, 139, 39, C("concrete", 0))
    # North & West sunlit coping + East shaded coping
    cv.rect(5, 8, 138, 10, C("cream", 5))
    cv.hline(5, 138, 8, C("white", 6))
    cv.hline(5, 138, 11, C("concrete", 2))
    cv.rect(5, 8, 8, 38, C("cream", 5))
    cv.vline(5, 8, 38, C("white", 6))
    cv.vline(8, 11, 38, C("concrete", 2))
    cv.rect(135, 8, 138, 38, C("concrete", 4))
    cv.vline(135, 11, 38, C("concrete", 2))

    # Authentic Korean Green Waterproof Urethane Rooftop Deck (x=9..134, y=12..38)
    for y in range(12, 39):
        for x in range(9, 135):
            n = _hnoise(x, y, 77)
            gx = (x - 9) % 14 == 0
            gy = (y - 12) % 8 == 0
            if y <= 13 or x <= 10:
                # Parapet interior cast shadow
                cv.p(x, y, C("green", 0 if y == 12 else 1))
            elif gx or gy:
                # Urethane expansion joint lines
                cv.p(x, y, C("midori", 2 if (gx and gy) else 3))
            else:
                # Weathered green urethane coating with subtle wear patches
                if n % 13 == 0:
                    cv.p(x, y, C("moss", 3))
                elif n % 5 == 0:
                    cv.p(x, y, C("green", 3))
                else:
                    cv.p(x, y, C("green", 2) if (x + y) % 4 == 0 else C("midori", 4))

    # Front metal rooftop safety handrail along south parapet (x=11..132, y=36..38)
    cv.hline(11, 132, 36, C("coolwhite", 4))
    for rx in range(13, 133, 9):
        cv.vline(rx, 36, 38, C("steel", 3))

    # 1) Left Rooftop Korean Cylindrical FRP Water Tank on Steel Frame (x=13..31, y=4..27)
    cv.rect(14, 24, 33, 28, C("green", 0))  # Shadow on urethane deck
    # Steel H-beam support frame legs (y=20..26)
    for lx in (15, 21, 28):
        cv.vline(lx, 20, 26, C("steel", 1))
        cv.vline(lx + 1, 20, 26, C("steel", 4))
    cv.hline(14, 30, 21, C("steel", 3))
    # Cylindrical blue/yellow Korean rooftop water tank (x=14..30, y=4..20)
    for y in range(4, 21):
        for x in range(14, 31):
            dx = abs(x - 22.0)
            if y in (4, 20) and dx > 6.5:
                continue
            if y in (5, 19) and dx > 7.5:
                continue
            if dx >= 7.5 or y in (4, 20):
                cv.p(x, y, C("navy", 0))
            elif y <= 7:
                # 3/4 elliptical top dome of water tank
                cv.p(x, y, C("blue", 5 if x < 22 else 4))
            elif y in (11, 15):
                # Ribbed reinforcement rings
                cv.p(x, y, C("blue", 5 if x < 21 else 2))
            else:
                shade = 4 if x < 19 else (3 if x < 25 else 2)
                cv.p(x, y, C("blue", shade))
    # Manhole cap on tank top + steel ladder + supply pipe
    cv.rect(20, 4, 24, 6, C("cha", 6))
    cv.vline(25, 7, 25, C("steel", 5))
    cv.hline(30, 35, 23, C("steel", 4))

    # 2) Center Rooftop Makeshift Survivor Blue Tarp Shelter & Supplies (x=40..76, y=15..34)
    cv.rect(42, 31, 77, 34, C("green", 0))
    # Pitched blue/teal waterproof tarp tent rigged on wooden poles (x=41..68, y=16..31)
    for y in range(16, 32):
        ry = y - 16
        tx0 = 43 - ry // 5
        tx1 = 67 + ry // 5
        for x in range(tx0, tx1 + 1):
            if x in (tx0, tx1) or y in (16, 31):
                cv.p(x, y, C("navy", 0))
            elif y == 22:
                # Ridge pole crease highlight
                cv.p(x, y, C("glass", 6))
            elif y < 22:
                # Sunlit north slope of survivor tarp
                cv.p(x, y, C("blue", 4 if (x - tx0) % 5 != 0 else 5))
            else:
                # South slope with tarp fold ripples
                cv.p(x, y, C("blue", 3 if (x + y) % 4 != 0 else 2))
    # Dark tent opening at south-right + wooden support poles + guy ropes + supply crates
    cv.rect(52, 26, 59, 31, C("kuro", 0))
    cv.hline(53, 58, 30, C("cha", 5))  # Rolled bedroll inside tent
    cv.vline(42, 22, 33, C("wood", 4))
    cv.vline(68, 22, 33, C("wood", 3))
    cv.line(41, 24, 37, 31, C("cream", 4))
    # Survivor wooden supply crate & water jugs beside tarp (x=70..78, y=24..32)
    cv.rect(70, 25, 76, 31, C("wood", 0))
    cv.rect(71, 26, 75, 27, C("cedar", 5))
    cv.rect(71, 28, 75, 30, C("cedar", 3))
    cv.rect(77, 27, 80, 31, C("glass", 5))
    cv.p(78, 26, C("blue", 4))

    # 3) Right-Center Stairwell Bulkhead Penthouse (옥탑 계단실, x=88..113, y=3..28)
    cv.rect(90, 26, 116, 29, C("green", 0))  # Shadow on urethane deck
    cv.rect(88, 3, 113, 27, C("concrete", 0))
    # Bulkhead 3/4 green urethane top slab (y=4..10)
    cv.rect(89, 4, 112, 10, C("cream", 5))
    cv.rect(90, 5, 111, 9, C("green", 3))
    cv.hline(89, 112, 4, C("white", 6))
    cv.hline(89, 112, 10, C("cream", 4))
    # Cream-concrete bulkhead front wall (y=11..26)
    cv.rect(89, 11, 112, 26, C("cream", 4))
    cv.vline(89, 11, 26, C("cream", 6))
    cv.vline(112, 11, 26, C("concrete", 2))
    # Rusted steel rooftop door with barricade bar (x=96..104, y=14..26)
    cv.rect(96, 14, 104, 26, C("steel", 0))
    cv.rect(97, 15, 103, 25, C("steel", 3))
    cv.rect(98, 16, 102, 19, C("glass", 2))
    draw_plank(cv, 95, 21, 105, 21, ramp="cedar", thickness=1)
    # Rooftop AC unit on far right (x=118..130, y=16..25)
    draw_ac_condenser(cv, 118, 16, w=12, h=9)

    return cv


# ==============================================================================
# 2. Barricaded Police Box — `oz-f18-bld-barricaded-police-box.png` (96x96)
# ==============================================================================
def build_barricaded_police_box() -> Canvas:
    """6x6 tiles (96x96px): Korean neighborhood police substation (파출소) in 3/4 view:
      - Dark-grey slate/concrete flat roof (y=6..38, 38% height) with VHF radio
        antenna mast, red/blue siren strobe beacon, and sandbagged roof parapet.
      - Blue-and-gold police stripe fascia with Mode-1 Golden Eagle/Shield emblem
        pictogram sign at `signSlot` (dx=1..4, dy=3 -> x=16..79, y=48..63, ZERO text!).
      - Sandbag revetments & tactical riot shields flanking reinforced glass entrance.
    """
    cv = Canvas(96, 96)

    # ------------------------------------------------------------------
    # A. 2-Tone Ground Contact Shadow & Granite Plinth (y=88..95)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 3, 89, 92, 95, wall_right_cast=(91, 39, 90))
    draw_ground_shadow(cv, 90, 9, 93, 37, wall_right_cast=(91, 9, 37))

    cv.rect(5, 87, 90, 91, C("concrete", 0))
    cv.hline(6, 89, 88, C("coolwhite", 5))
    cv.hline(6, 89, 89, C("concrete", 3))
    cv.hline(6, 89, 90, C("pavement", 2))

    # ------------------------------------------------------------------
    # B. Police Substation Granite-Tile Wall & Upper Transom Band (y=39..87)
    # ------------------------------------------------------------------
    cv.rect(5, 39, 90, 87, C("concrete", 0))
    for y in range(40, 87):
        ry = (y - 40) % 4
        for x in range(6, 90):
            if ry == 0:
                cv.p(x, y, C("coolwhite", 2))
            elif (x % 8 == 0):
                cv.p(x, y, C("coolwhite", 3))
            else:
                cv.p(x, y, C("coolwhite", 5 if x < 52 else 4))

    # Structural corner blue-grey granite piers (x=5..9 and x=86..90)
    for px0, px1 in ((5, 9), (86, 90)):
        cv.rect(px0, 39, px1, 87, C("tile", 0))
        cv.vline(px0 + 1, 40, 86, C("tile", 6))
        cv.rect(px0 + 2, 40, px1 - 1, 86, C("tile", 4))
        cv.vline(px1 - 1, 40, 86, C("tile", 2))

    # Upper barred clerestory police office windows (y=40..46, left x=12..42, right x=53..83)
    for wx0, wx1 in ((12, 42), (53, 83)):
        cv.rect(wx0, 40, wx1, 46, C("ink", 0))
        cv.rect(wx0 + 1, 41, wx1 - 1, 45, C("glass", 2))
        cv.hline(wx0 + 1, wx1 - 1, 41, C("glass", 4))
        # Vertical steel security bars
        for bx in range(wx0 + 4, wx1 - 1, 4):
            cv.vline(bx, 41, 45, C("steel", 5))
        cv.hline(wx0, wx1, 46, C("coolwhite", 5))

    # ------------------------------------------------------------------
    # C. Blue-and-Gold Police Stripe Fascia & Mode-1 Eagle/Shield `signSlot`
    #    Exact `signSlot` = dx=1..4, dy=3 -> x=16..79, y=48..63 (64x16px)
    # ------------------------------------------------------------------
    # Full-width Korean Police Navy/Blue/Gold fascia band (x=4..91, y=48..63)
    cv.rect(4, 48, 91, 63, C("navy", 0))
    cv.hline(5, 90, 49, C("blue", 4))
    cv.hline(5, 90, 50, C("cha", 7))  # Gold upper police stripe
    cv.rect(5, 51, 90, 60, C("blue", 2))
    cv.hline(5, 90, 61, C("cha", 6))  # Gold lower police stripe
    cv.hline(5, 90, 62, C("blue", 1))

    # Flanking chevron wing stripes outside signSlot (x=6..15 and x=80..89)
    for fx0, fx1 in ((6, 15), (80, 89)):
        cv.hline(fx0 + 1, fx1 - 1, 54, C("blue", 5))
        cv.hline(fx0 + 1, fx1 - 1, 55, C("white", 6))
        cv.hline(fx0 + 1, fx1 - 1, 57, C("cha", 7))

    # Strict `signSlot` Box (x=16..79, y=48..63): Chrome & Navy Police Signboard
    cv.rect(16, 48, 79, 63, C("navy", 0))
    cv.frame(16, 48, 79, 63, C("steel", 1))
    cv.frame(17, 49, 78, 62, C("coolwhite", 5))
    cv.hline(17, 78, 49, C("white", 6))
    for y in range(50, 62):
        for x in range(18, 78):
            cv.p(x, y, C("navy", 1 if y < 56 else 0))

    # Symmetrical Blue-White-Gold Police Horizontal Wing Bars inside signSlot (x=20..35 & x=60..75)
    for sx0, sx1 in ((20, 35), (60, 75)):
        cv.hline(sx0, sx1, 53, C("blue", 4))
        cv.hline(sx0 + 1, sx1 - 1, 54, C("white", 6))
        cv.hline(sx0, sx1, 56, C("cha", 7))
        cv.hline(sx0 + 2, sx1 - 2, 57, C("cha", 5))
        cv.hline(sx0 + 3, sx1 - 3, 59, C("blue", 4))

    # Central Mode-1 Korean Police Golden Eagle ("Chamsuri") + Heraldic Shield (x=36..59, y=50..61)
    # Outstretched swept-up golden eagle wings (connected solid gold silhouette, x=37..58, y=51..56)
    for side in (-1, 1):
        for step in range(4, 11):
            wx = int(round(47.5 + side * step))
            wy_top = 53 - (step - 4) // 3
            wy_bot = 56 - (step - 4) // 2
            for y in range(wy_top, max(wy_top, wy_bot) + 1):
                cv.p(wx, y, C("cha", 7 if y <= wy_top + 1 else 6))
    # Golden Eagle crowned head & beak above shield (x=46..49, y=50..52)
    cv.hline(47, 48, 50, C("white", 6))
    cv.hline(46, 49, 51, C("cha", 7))

    # Central Sapphire-and-Gold Police Shield (x=43..52, y=52..61)
    for y in range(52, 62):
        ry = y - 52
        half = 4.5 if ry <= 4 else max(0.8, 4.5 - (ry - 4) * 0.9)
        bx0 = int(round(47.5 - half))
        bx1 = int(round(47.5 + half))
        for x in range(bx0, bx1 + 1):
            if x in (bx0, bx1) or y == 52 or (ry >= 4 and abs(x - 47.5) >= half - 0.8):
                cv.p(x, y, C("cha", 7 if x <= 47 else 5))
            else:
                cv.p(x, y, C("blue", 3 if x <= 47 else 2))
    # 5-point golden star/balance pip inside shield core
    cv.hline(46, 49, 56, C("cha", 7))
    cv.vline(47, 54, 58, C("white", 6))
    cv.vline(48, 55, 58, C("cha", 7))

    # ------------------------------------------------------------------
    # D. 1F Reinforced Glass Entrance, Barred Windows, Sandbags & Riot Shields (y=64..93)
    # ------------------------------------------------------------------
    # Left & Right 1F armored police windows (x=11..30 and x=65..84, y=66..83)
    for wx0, wx1, seed in ((11, 30, 1), (65, 84, 2)):
        cv.rect(wx0, 66, wx1, 83, C("ink", 0))
        cv.frame(wx0, 66, wx1, 83, C("steel", 4))
        cv.rect(wx0 + 1, 67, wx1 - 1, 82, C("navy", 0))
        # Warm/cyan radio dispatch console glow inside substation
        cv.rect(wx0 + 3, 74, wx1 - 4, 79, C("glass", 4 if seed == 1 else 3))
        cv.hline(wx0 + 4, wx0 + 8, 73, C("white", 6))
        cv.p(wx1 - 5, 75, C("green", 4))
        cv.p(wx1 - 3, 75, C("aka", 6))
        # Exterior steel mesh bars + nailed plank
        for bx in range(wx0 + 4, wx1 - 1, 4):
            cv.vline(bx, 67, 82, C("steel", 3))
        cv.hline(wx0 + 1, wx1 - 1, 74, C("steel", 4))
        draw_plank(cv, wx0 + 1, 70 + seed, wx1 - 1, 77 - seed, ramp="cedar", thickness=2)

    # Central Reinforced Glass Double Entrance (x=33..62, y=64..88)
    # Overhanging blue steel entrance canopy (x=32..63, y=64..66)
    cv.rect(32, 64, 63, 66, C("navy", 0))
    cv.hline(33, 62, 65, C("blue", 4))
    # Heavy steel door frame & twin armored glass doors (x=35..60, y=67..87)
    cv.rect(34, 67, 61, 87, C("steel", 0))
    cv.frame(35, 68, 60, 87, C("coolwhite", 4))
    for dx0, dx1 in ((36, 46), (49, 59)):
        cv.rect(dx0, 69, dx1, 86, C("glass", 2))
        cv.line(dx0 + 1, 74, dx0 + 5, 70, C("glass", 5))
        # Steel kickplate & protective middle cross-grille
        cv.rect(dx0, 83, dx1, 86, C("steel", 3))
        cv.hline(dx0, dx1, 78, C("steel", 5))
    cv.vline(47, 68, 86, C("ink", 0))
    cv.vline(48, 68, 86, C("steel", 4))
    # Padlocked chain & plank across police doors
    draw_plank(cv, 36, 76, 59, 77, ramp="cha", thickness=2)
    cv.rect(46, 76, 49, 79, C("steel", 6))

    # Entrance concrete step (x=33..62, y=88..91)
    cv.rect(33, 88, 62, 91, C("concrete", 0))
    cv.hline(34, 61, 89, C("coolwhite", 5))
    cv.hline(34, 61, 90, C("concrete", 3))

    # Flanking Stacked Sandbag Revetments (left x=6..33, right x=62..89, y=80..92)
    for base_x, side in ((7, -1), (63, 1)):
        # Bottom row of 3 sandbags
        for i in range(3):
            draw_sandbag(cv, base_x + i * 8, 88, w=9, h=4, seed=i + 1)
        # Middle staggered row of 3 sandbags
        for i in range(3):
            draw_sandbag(cv, base_x + 2 + i * 7, 85, w=8, h=4, seed=i + 5)
        # Top row of 2 sandbags
        for i in range(2):
            draw_sandbag(cv, base_x + 5 + i * 7, 82, w=8, h=4, seed=i + 9)

    # Pair of Korean Tactical Riot Shields Leaning Against Sandbags (x=28..35 & x=60..67, y=79..92)
    for rx0, side in ((27, -1), (61, 1)):
        rx1 = rx0 + 7
        cv.rect(rx0, 79, rx1, 92, C("navy", 0))
        # Curved polycarbonate & navy armored riot shield face (zero text!)
        for y in range(80, 92):
            for x in range(rx0 + 1, rx1):
                if 82 <= y <= 86:
                    # Clear visor viewport window with diagonal specular sheen
                    cv.p(x, y, C("glass", 6 if (x + y) % 5 == 0 else 4))
                elif y == 87:
                    # Yellow-gold reflective tactical stripe (no letters!)
                    cv.p(x, y, C("cha", 7))
                else:
                    cv.p(x, y, C("navy", 2 if x < (rx0 + rx1) // 2 else 1))
        cv.hline(rx0 + 1, rx1 - 1, 80, C("steel", 5))

    # ------------------------------------------------------------------
    # E. 3/4 Dark-Grey Slate/Concrete Flat Roof (y=2..39, 38.4% height!)
    # ------------------------------------------------------------------
    # Overhanging concrete cornice (x=3..92, y=36..39)
    cv.rect(3, 36, 92, 39, C("concrete", 0))
    cv.hline(4, 91, 37, C("coolwhite", 5))
    cv.hline(4, 91, 38, C("concrete", 3))
    cv.darken_rect(6, 40, 89, 40, steps=1)

    # Outer rooftop parapet (x=4..91, y=7..36)
    cv.rect(4, 7, 91, 36, C("rooftile", 0))
    cv.rect(5, 8, 90, 10, C("concrete", 4))
    cv.hline(5, 90, 8, C("coolwhite", 5))
    cv.rect(5, 8, 8, 35, C("concrete", 4))
    cv.vline(5, 8, 35, C("coolwhite", 5))
    cv.rect(87, 8, 90, 35, C("concrete", 3))

    # Dark-grey slate/asphalt flat roof deck (x=9..86, y=11..35)
    for y in range(11, 36):
        for x in range(9, 87):
            n = _hnoise(x, y, 45)
            gx = (x - 9) % 11 == 0
            gy = (y - 11) % 7 == 0
            if y <= 12 or x <= 10:
                cv.p(x, y, C("asphalt", 0 if y == 11 else 1))
            elif gx or gy:
                cv.p(x, y, C("rooftile", 1))
            else:
                cv.p(x, y, C("rooftile", 3 if n % 6 == 0 else 2))

    # 1) Tall VHF Police Radio Antenna Mast on Left Roof (x=13..25, y=2..26)
    cv.rect(14, 22, 24, 26, C("kuro", 0))
    # Steel tripod lattice base (y=15..24)
    cv.line(19, 13, 15, 24, C("steel", 4))
    cv.line(19, 13, 23, 24, C("steel", 3))
    cv.hline(16, 22, 20, C("steel", 4))
    cv.hline(15, 23, 24, C("steel", 5))
    # Central vertical VHF whip mast & horizontal dipole elements (y=2..23)
    cv.vline(19, 2, 23, C("coolwhite", 5))
    cv.vline(20, 5, 23, C("steel", 3))
    for dy, hw in ((5, 4), (9, 5), (13, 6)):
        cv.hline(19 - hw, 19 + hw, dy, C("steel", 5))
        cv.p(19 - hw, dy, C("white", 6))
        cv.p(19 + hw, dy, C("white", 6))
    # Aircraft warning red tip at y=2
    cv.p(19, 2, C("red", 5))
    cv.p(19, 3, C("aka", 6))

    # 2) Police Dual Red/Blue Siren Strobe Beacon Bar & Access Hatch (x=36..59, y=10..24)
    # Rooftop armored access hatch (x=37..58, y=14..24)
    cv.rect(38, 23, 60, 25, C("kuro", 0))
    cv.rect(37, 14, 58, 23, C("steel", 0))
    cv.rect(38, 15, 57, 17, C("steel", 5))
    cv.rect(38, 18, 57, 22, C("steel", 3))
    # Mounted Police Strobe Lightbar atop gantry (x=39..56, y=9..14)
    cv.vline(42, 12, 15, C("steel", 4))
    cv.vline(53, 12, 15, C("steel", 4))
    cv.rect(39, 9, 56, 12, C("ink", 0))
    # Left Red Strobe (x=40..46) + Center Chrome Speaker (x=47..48) + Right Blue Strobe (x=49..55)
    cv.rect(40, 10, 46, 11, C("red", 4))
    cv.hline(41, 44, 10, C("white", 6))
    cv.rect(47, 10, 48, 11, C("coolwhite", 5))
    cv.rect(49, 10, 55, 11, C("blue", 4))
    cv.hline(51, 54, 10, C("glass", 6))
    # Subtle red/blue strobe reflection cast onto adjacent roof slate
    cv.hline(35, 39, 13, C("red", 2))
    cv.hline(56, 60, 13, C("blue", 2))

    # 3) Right Rooftop AC Unit (x=66..81, y=13..22)
    draw_ac_condenser(cv, 67, 13, w=13, h=9)

    # 4) Sandbagged Roof Parapet Firing Position along Front Edge (x=12..83, y=28..35)
    for sx in (13, 21, 29, 56, 64, 72):
        draw_sandbag(cv, sx, 31, w=8, h=4, seed=sx)
    for sx in (16, 25, 60, 69):
        draw_sandbag(cv, sx, 28, w=8, h=4, seed=sx + 3)
    # Center rooftop tripod spotlight & olive ammo box in embrasure (x=42..53, y=28..35)
    cv.rect(41, 30, 46, 34, C("moss", 1))
    cv.rect(42, 31, 45, 33, C("moss", 3))
    cv.rect(49, 28, 53, 32, C("steel", 0))
    cv.rect(50, 29, 52, 31, C("white", 6))
    cv.vline(51, 32, 35, C("steel", 4))

    return cv


# ==============================================================================
# 3. Sealed Pharmacy — `oz-f18-bld-sealed-pharmacy.png` (96x96)
# ==============================================================================
def build_sealed_pharmacy() -> Canvas:
    """6x6 tiles (96x96px): Corner Korean street pharmacy in 3/4 view:
      - Weathered concrete roof (y=7..38, 37.6% height) with AC condenser units
        & galvanized L-shaped ventilation duct.
      - Crisp white/mint tile facade with Mode-1 EMERALD GREEN CROSS
        (`green[3..5]`/`teal[3..5]`, STRICTLY ZERO red pixels!) +
        Mortar-and-Pestle pictogram signboard at `signSlot`
        (dx=1..4, dy=3 -> x=16..79, y=48..63, ZERO text!).
      - Half-rolled corrugated steel shutter, medicine shelf display behind
        taped glass, and taped glass entrance door.
    """
    cv = Canvas(96, 96)

    # ------------------------------------------------------------------
    # A. 2-Tone Ground Contact Shadow & Sidewalk Tile Plinth (y=88..95)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 4, 89, 92, 95, wall_right_cast=(91, 39, 90))
    draw_ground_shadow(cv, 90, 9, 93, 37, wall_right_cast=(91, 9, 37))

    cv.rect(5, 87, 90, 91, C("concrete", 0))
    cv.hline(6, 89, 88, C("white", 5))
    cv.hline(6, 89, 89, C("concrete", 4))
    cv.hline(6, 89, 90, C("pavement", 2))

    # ------------------------------------------------------------------
    # B. Crisp White & Mint Ceramic Tile Facade (x=5..90, y=39..87)
    # ------------------------------------------------------------------
    cv.rect(5, 39, 90, 87, C("coolwhite", 0))
    for y in range(40, 87):
        ry = (y - 40) % 4
        for x in range(6, 90):
            if ry == 0 or x % 6 == 0:
                cv.p(x, y, C("coolwhite", 3 if x < 68 else 2))
            else:
                cv.p(x, y, C("white", 6 if (x < 55 and ry == 1) else 5))

    # Corner mint/teal vertical accent pilaster on right (corner building cue, x=83..89)
    # and clean white-mint pier on left (x=5..9)
    cv.rect(5, 39, 9, 87, C("teal", 0))
    cv.vline(6, 40, 86, C("teal", 5))
    cv.rect(7, 40, 8, 86, C("teal", 4))

    cv.rect(83, 39, 90, 87, C("teal", 0))
    cv.vline(84, 40, 86, C("teal", 5))
    cv.rect(85, 40, 87, 86, C("teal", 3))
    cv.rect(88, 40, 89, 86, C("teal", 2))

    # Upper pharmacy storage transom windows (y=40..46, x=12..45 & x=49..80)
    for wx0, wx1 in ((12, 45), (49, 80)):
        cv.rect(wx0, 40, wx1, 46, C("teal", 0))
        cv.rect(wx0 + 1, 41, wx1 - 1, 45, C("glass", 3))
        # Stacked white/mint medicine cartons visible on upper storage shelf
        for bx in range(wx0 + 3, wx1 - 4, 6):
            cv.rect(bx, 42, bx + 4, 45, C("white", 5))
            cv.hline(bx, bx + 4, 43, C("teal", 4))
        cv.hline(wx0 + 1, wx1 - 1, 41, C("glass", 6))
        cv.hline(wx0, wx1, 46, C("white", 6))

    # ------------------------------------------------------------------
    # C. Mode-1 Emerald Cross + Mortar-and-Pestle Fascia (`signSlot`: dx=1..4, dy=3)
    #    Exact `signSlot` = x=16..79, y=48..63 (64x16px)
    #    STRICTLY ZERO RED PIXELS ON CROSS (or anywhere on fascia)!
    # ------------------------------------------------------------------
    # Full-width mint-and-white enameled pharmacy fascia (x=4..91, y=48..63)
    cv.rect(4, 48, 91, 63, C("teal", 0))
    cv.frame(5, 49, 90, 62, C("teal", 4))
    cv.hline(5, 90, 49, C("teal", 5))
    cv.rect(6, 50, 89, 61, C("green", 1))

    # Flanking emerald-mint stripe accents outside signSlot (x=6..15 & x=80..89)
    for fx0, fx1 in ((7, 14), (81, 88)):
        cv.hline(fx0, fx1, 53, C("teal", 5))
        cv.hline(fx0, fx1, 55, C("white", 6))
        cv.hline(fx0, fx1, 57, C("green", 4))

    # Strict `signSlot` Box (x=16..79, y=48..63): Crisp White & Deep-Teal Backlit Sign
    cv.rect(16, 48, 79, 63, C("teal", 0))
    cv.frame(16, 48, 79, 63, C("steel", 1))
    cv.frame(17, 49, 78, 62, C("white", 6))
    cv.frame(18, 50, 77, 61, C("teal", 4))
    # Clean clinical snow-white backlit panel on left + deep-emerald panel on right
    for y in range(51, 61):
        for x in range(19, 77):
            if x <= 46:
                cv.p(x, y, C("white", 6 if y < 58 else 5))
            elif x == 47:
                cv.p(x, y, C("teal", 4))
            else:
                cv.p(x, y, C("teal", 1 if (x + y) % 2 == 0 else 0))

    # LEFT PICTOGRAM (x=24..42, y=51..60): Luminous EMERALD GREEN CROSS in Teal Ring
    # (100% green/teal/white ramps — ZERO red!)
    ccx, ccy = 33, 55.5
    for y in range(51, 61):
        for x in range(26, 41):
            dist = math.hypot(x - ccx, y - ccy)
            if 5.2 <= dist <= 6.3:
                cv.p(x, y, C("teal", 4 if y < 56 else 3))
    # Crisp 3D beveled Emerald Green Cross (arms 4px thick, 10px span)
    # Vertical bar: x=31..35, y=51..60; Horizontal bar: x=28..38, y=54..57
    for y in range(51, 61):
        for x in range(28, 39):
            in_v = (31 <= x <= 35) and (51 <= y <= 60)
            in_h = (28 <= x <= 38) and (54 <= y <= 57)
            if not (in_v or in_h):
                continue
            # Outer emerald contour vs bright emerald fill vs specular top-left bevel
            on_top = (in_v and y == 51) or (in_h and y == 54 and not (31 <= x <= 35))
            on_left = (in_h and x == 28) or (in_v and x == 31 and not (54 <= y <= 57))
            on_bot = (in_v and y == 60) or (in_h and y == 57 and not (31 <= x <= 35))
            on_right = (in_h and x == 38) or (in_v and x == 35 and not (54 <= y <= 57))
            if on_bot or on_right:
                cv.p(x, y, C("green", 2))
            elif on_top or on_left:
                cv.p(x, y, C("green", 5))
            elif x == 32 and y == 55:
                cv.p(x, y, C("white", 6))
            else:
                cv.p(x, y, C("green", 4 if (x + y < 89) else 3))

    # RIGHT PICTOGRAM (x=51..74, y=51..60): Porcelain Mortar-and-Pestle + Herbal Leaf
    # Diagonal Pestle rising top-right from inside bowl (x=60..66, y=51..55)
    for step in range(5):
        px = 60 + step
        py = 55 - step
        cv.p(px, py, C("white", 6))
        cv.p(px + 1, py, C("coolwhite", 4))
    cv.p(65, 51, C("white", 6))
    # Hemispherical Apothecary Mortar Bowl (x=52..65, y=54..60)
    cv.hline(52, 65, 54, C("white", 6))  # Flared rim
    cv.hline(53, 64, 55, C("teal", 5))   # Decorative emerald-mint stripe around bowl
    for y in range(56, 60):
        inset = (y - 55)
        cv.hline(53 + inset, 64 - inset, y, C("white", 6 if y == 56 else 4))
        cv.p(64 - inset, y, C("coolwhite", 3))
    cv.hline(55, 62, 60, C("white", 5))  # Footed pedestal base
    # Small fresh green medicinal leaf emblem beside mortar (x=68..74, y=53..59)
    cv.line(68, 59, 73, 54, C("green", 5))
    cv.hline(69, 73, 55, C("green", 4))
    cv.hline(69, 74, 56, C("green", 5))
    cv.hline(68, 72, 57, C("teal", 4))

    # ------------------------------------------------------------------
    # D. 1F Half-Rolled Corrugated Shutter, Medicine Display & Glass Door (y=64..91)
    # ------------------------------------------------------------------
    # 1) Left Bay (x=10..44, y=65..87): Half-rolled steel shutter + medicine shelves behind taped glass
    cv.rect(10, 65, 44, 87, C("steel", 0))
    # Upper half-rolled corrugated steel shutter (y=66..75)
    cv.rect(11, 66, 43, 67, C("steel", 4))  # Shutter roller hood box
    for y in range(68, 76):
        rib = (y - 68) % 2 == 0
        cv.hline(11, 43, y, C("steel", 5 if rib else 2))
        cv.p(11, y, C("coolwhite", 4) if rib else C("steel", 3))
        cv.p(43, y, C("steel", 1))
    # Heavy shutter bottom lock bar with rust/grime spots (y=75)
    cv.hline(11, 43, 75, C("steel", 1))
    cv.p(20, 75, C("cha", 5))
    cv.p(35, 75, C("cha", 5))

    # Lower exposed pharmacy showcase window (y=76..86) with illuminated medicine shelves!
    cv.rect(11, 76, 43, 86, C("teal", 0))
    cv.hline(12, 42, 77, C("white", 6))  # Under-shutter interior fluorescent glow
    # Two rows of stocked medicine bottles/boxes (strictly teal, green, blue, white, gold — no red)
    for sy in (80, 84):
        cv.hline(12, 42, sy, C("coolwhite", 4))
        for bx, col in (
            (13, C("teal", 5)),
            (17, C("white", 6)),
            (21, C("green", 4)),
            (25, C("blue", 4)),
            (29, C("cha", 7)),
            (33, C("green", 5)),
            (37, C("white", 5)),
            (40, C("teal", 4)),
        ):
            cv.rect(bx, sy - 2, bx + 2, sy - 1, col)
    # Crisscrossing masking tape & glass reflection over lower window
    cv.line(13, 77, 25, 85, C("cream", 5))
    cv.line(25, 77, 13, 85, C("cream", 5))
    cv.line(30, 77, 41, 85, C("cream", 5))
    cv.line(41, 77, 30, 85, C("cream", 5))
    cv.hline(10, 44, 87, C("white", 5))

    # 2) Center-Right Glass Pharmacy Entrance Door (x=47..67, y=65..88)
    cv.rect(47, 65, 67, 88, C("teal", 0))
    cv.frame(48, 66, 66, 87, C("white", 6))
    cv.rect(49, 67, 65, 86, C("glass", 2))
    # Interior white prescription counter visible inside door
    cv.rect(50, 79, 64, 85, C("white", 5))
    cv.hline(50, 64, 79, C("teal", 4))
    # Center door mullion, push handles, diagonal masking tape & wooden barricade board
    cv.vline(57, 67, 86, C("white", 5))
    cv.vline(55, 75, 79, C("steel", 6))
    cv.vline(59, 75, 79, C("steel", 6))
    cv.line(50, 71, 55, 68, C("glass", 6))
    draw_plank(cv, 48, 77, 66, 78, ramp="cedar", thickness=2)
    # Entrance step mat
    cv.rect(46, 88, 68, 91, C("concrete", 0))
    cv.hline(47, 67, 89, C("teal", 4))
    cv.hline(47, 67, 90, C("concrete", 3))

    # 3) Far-Right Fully Closed Corrugated Shutter Bay & Pharmacy Sidewalk Bin (x=70..82, y=65..87)
    cv.rect(70, 65, 82, 87, C("steel", 0))
    for y in range(66, 87):
        rib = (y - 66) % 2 == 0
        cv.hline(71, 81, y, C("steel", 4 if rib else 2))
    cv.rect(75, 84, 77, 86, C("cha", 6))  # Brass padlock on closed shutter
    # Stacked mint/blue medical supply plastic crate in front of closed shutter (x=72..81, y=85..91)
    cv.rect(72, 85, 81, 91, C("teal", 0))
    cv.rect(73, 86, 80, 87, C("teal", 5))
    cv.rect(73, 88, 80, 90, C("teal", 3))

    # ------------------------------------------------------------------
    # E. 3/4 Weathered Concrete Rooftop with AC Units & Duct (y=7..38, 37.6%!)
    # ------------------------------------------------------------------
    # Overhanging white-and-teal roof cornice (x=3..92, y=36..39)
    cv.rect(3, 36, 92, 39, C("teal", 0))
    cv.hline(4, 91, 37, C("white", 6))
    cv.hline(4, 91, 38, C("teal", 4))

    # Concrete parapet walls (x=4..91, y=7..36)
    cv.rect(4, 7, 91, 36, C("concrete", 0))
    cv.rect(5, 8, 90, 10, C("white", 5))
    cv.hline(5, 90, 8, C("white", 6))
    cv.rect(5, 8, 8, 35, C("white", 5))
    cv.vline(5, 8, 35, C("white", 6))
    cv.rect(87, 8, 90, 35, C("coolwhite", 3))

    # Weathered overcast concrete roof deck with damp moss corners (x=9..86, y=11..35)
    for y in range(11, 36):
        for x in range(9, 87):
            n = _hnoise(x, y, 61)
            gx = (x - 9) % 13 == 0
            gy = (y - 11) % 8 == 0
            if y <= 12 or x <= 10:
                cv.p(x, y, C("concrete", 1 if y == 11 else 2))
            elif (x < 18 and y > 29) or (x > 79 and y > 30):
                # Subtle damp moss weathering in roof drainage corners
                cv.p(x, y, C("moss", 2 if n % 2 == 0 else 3))
            elif gx or gy:
                cv.p(x, y, C("concrete", 2))
            else:
                cv.p(x, y, C("concrete", 4 if n % 5 == 0 else 3))

    # 1) Galvanized L-Shaped Ventilation Duct on Left Roof (x=12..49, y=11..29)
    # Cast shadows
    cv.rect(14, 18, 49, 20, C("kuro", 0))
    cv.rect(14, 19, 22, 30, C("kuro", 0))
    # Horizontal trunk duct (x=13..48, y=12..18)
    cv.rect(13, 12, 48, 18, C("steel", 0))
    cv.hline(14, 47, 13, C("white", 5))
    cv.hline(14, 47, 14, C("steel", 5))
    cv.rect(14, 15, 47, 17, C("steel", 3))
    for sx in range(20, 46, 7):
        cv.vline(sx, 13, 17, C("steel", 5))
        cv.vline(sx + 1, 13, 17, C("steel", 2))
    # Vertical elbow drop & exhaust hood (x=13..20, y=18..29)
    cv.rect(13, 18, 20, 29, C("steel", 0))
    cv.vline(14, 18, 28, C("white", 5))
    cv.rect(15, 18, 19, 28, C("steel", 4))
    # Exhaust cowl cap at x=44..50, y=10..18
    cv.rect(45, 10, 50, 18, C("steel", 0))
    cv.rect(46, 11, 49, 13, C("white", 5))
    cv.rect(46, 14, 49, 17, C("steel", 2))

    # 2) Twin AC Condenser Units & Insulated Refrigerant Pipe Run on Right Roof (x=54..83, y=12..32)
    draw_ac_condenser(cv, 55, 13, w=12, h=9)
    draw_ac_condenser(cv, 70, 13, w=12, h=9)
    # Smaller auxiliary condenser in front-right + teal insulated copper pipes
    draw_ac_condenser(cv, 62, 24, w=13, h=8)
    cv.hline(50, 61, 28, C("teal", 4))
    cv.hline(50, 61, 29, C("steel", 2))
    cv.rect(47, 26, 50, 30, C("steel", 3))  # Roof pipe penetration hood

    return cv


# ==============================================================================
# 4. Shuttered Convenience Store — `oz-f18-bld-shuttered-convenience.png` (96x96)
# ==============================================================================
def build_shuttered_convenience() -> Canvas:
    """6x6 tiles (96x96px): Korean street convenience store in 3/4 view:
      - Dark gravel roof (y=7..38, 37.6% height) with rooftop HVAC & cracked
        glowing skylight.
      - Iconic tri-stripe cyan/orange/green convenience fascia with Mode-1
        Steaming Coffee-Cup + Crescent-Moon & Star pictogram signboard at
        `signSlot` (dx=1..4, dy=3 -> x=16..79, y=48..63; ZERO text/numbers —
        strictly NO '24'!).
      - Cracked storefront window showing glowing beverage coolers & stacked
        water crates inside, flickering neon glow, and ajar sliding door.
    """
    cv = Canvas(96, 96)

    # ------------------------------------------------------------------
    # A. 2-Tone Ground Contact Shadow & Dark Tile Plinth (y=88..95)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 4, 89, 92, 95, wall_right_cast=(91, 39, 90))
    draw_ground_shadow(cv, 90, 9, 93, 37, wall_right_cast=(91, 9, 37))

    cv.rect(5, 87, 90, 91, C("asphalt", 0))
    cv.hline(6, 89, 88, C("pavement", 4))
    cv.hline(6, 89, 89, C("pavement", 2))
    cv.hline(6, 89, 90, C("asphalt", 1))

    # ------------------------------------------------------------------
    # B. Dark Charcoal Aluminum Cladding & Upper Spandrel (x=5..90, y=39..87)
    # ------------------------------------------------------------------
    cv.rect(5, 39, 90, 87, C("kuro", 0))
    for y in range(40, 87):
        for x in range(6, 90):
            seam_x = x % 12 == 0
            seam_y = (y - 40) % 5 == 0
            if seam_x or seam_y:
                cv.p(x, y, C("kuro", 1))
            else:
                cv.p(x, y, C("kuro", 3 if x < 50 else 2))

    # Brushed dark-steel corner piers (x=5..8 and x=87..90) + security CCTV camera
    for px0, px1 in ((5, 8), (87, 90)):
        cv.rect(px0, 39, px1, 87, C("steel", 0))
        cv.vline(px0 + 1, 40, 86, C("steel", 4))
        cv.vline(px1 - 1, 40, 86, C("steel", 2))
    # Corner white dome CCTV camera & electrical conduit in upper spandrel (y=41..46)
    cv.hline(9, 86, 43, C("steel", 4))
    cv.rect(12, 41, 15, 44, C("white", 5))
    cv.p(13, 44, C("kuro", 0))
    cv.p(14, 44, C("aka", 6))
    # Metal ventilation louvers in upper spandrel
    for lx0 in (26, 48, 70):
        cv.rect(lx0, 41, lx0 + 10, 46, C("kuro", 0))
        for ly in (42, 44):
            cv.hline(lx0 + 1, lx0 + 9, ly, C("steel", 4))

    # ------------------------------------------------------------------
    # C. Iconic Tri-Stripe Cyan/Orange/Green Convenience Fascia & `signSlot`
    #    Exact `signSlot` = dx=1..4, dy=3 -> x=16..79, y=48..63 (64x16px)
    #    ZERO letters or numbers — NO "24"!
    # ------------------------------------------------------------------
    # Full-width convenience wrap-around lightbox fascia (x=4..91, y=48..63)
    cv.rect(4, 48, 91, 63, C("ink", 0))
    cv.hline(5, 90, 49, C("white", 6))
    # Tri-stripe horizontal bands across wing ends (x=5..15 and x=80..90):
    # Top Cyan (`glass[5]`), Middle Orange (`aka[6]`/`orange[4]`), Bottom Green (`green[4]`)
    for fx0, fx1 in ((5, 15), (80, 90)):
        cv.rect(fx0, 50, fx1, 61, C("white", 5))
        cv.rect(fx0, 51, fx1, 53, C("glass", 5))
        cv.hline(fx0, fx1, 51, C("glass", 6))
        cv.rect(fx0, 55, fx1, 57, C("aka", 6))
        cv.hline(fx0, fx1, 55, C("aka", 7))
        cv.rect(fx0, 59, fx1, 61, C("green", 4))
        cv.hline(fx0, fx1, 59, C("green", 5))
    cv.hline(5, 90, 62, C("steel", 3))

    # Strict `signSlot` Box (x=16..79, y=48..63): Tri-Stripe Framed Backlit Signboard
    cv.rect(16, 48, 79, 63, C("ink", 0))
    # Top/bottom continuous tri-stripe trim framing signSlot
    cv.hline(17, 78, 49, C("glass", 5))
    cv.hline(17, 78, 50, C("aka", 6))
    cv.hline(17, 78, 61, C("green", 4))
    cv.hline(17, 78, 62, C("steel", 4))
    cv.vline(17, 49, 61, C("white", 6))
    cv.vline(78, 49, 61, C("coolwhite", 3))

    # Backlit signboard interior (x=18..77, y=51..60):
    # Left warm-cream lit cafe zone (x=18..47) + Right midnight-blue night emblem zone (x=49..77),
    # with subtle flickering neon dimming on far-right corner!
    for y in range(51, 61):
        for x in range(18, 78):
            if x == 48:
                cv.p(x, y, C("steel", 3))
            elif x < 48:
                cv.p(x, y, C("white", 6 if x < 42 else 4))
            else:
                flicker_dim = (x > 72 and y > 56)
                cv.p(x, y, C("kuro", 1) if flicker_dim else C("navy", 1 if y < 56 else 0))

    # Short tri-color decorative chevron bars on far left of signSlot (x=20..24)
    cv.hline(20, 24, 53, C("glass", 5))
    cv.hline(20, 24, 55, C("aka", 6))
    cv.hline(20, 24, 57, C("green", 4))

    # LEFT PICTOGRAM (x=28..43, y=51..60): Steaming Takeaway Coffee Cup + Saucer
    # Rising curved steam wisps (y=51..53)
    cv.p(33, 52, C("coolwhite", 3))
    cv.p(34, 51, C("coolwhite", 2))
    cv.p(37, 52, C("coolwhite", 3))
    cv.p(38, 51, C("coolwhite", 2))
    # Coffee cup lid (x=30..40, y=53)
    cv.hline(30, 40, 53, C("kuro", 1))
    # Tapered cup body with orange/brown kraft sleeve (x=31..39, y=54..59)
    for y in range(54, 60):
        inset = 1 if y >= 58 else 0
        for x in range(31 + inset, 40 - inset):
            if x in (31 + inset, 39 - inset):
                cv.p(x, y, C("cha", 2))
            elif 56 <= y <= 57:
                # Warm orange/brown convenience coffee sleeve
                cv.p(x, y, C("aka", 6 if x <= 35 else 5))
            else:
                cv.p(x, y, C("cream", 5 if x <= 35 else 3))
    # Cup handle on right (x=40..41, y=55..57) + green saucer base (x=29..41, y=60)
    cv.p(40, 55, C("cha", 3))
    cv.p(41, 56, C("cha", 3))
    cv.p(40, 57, C("cha", 3))
    cv.hline(29, 41, 60, C("green", 4))

    # RIGHT PICTOGRAM (x=53..74, y=51..60): All-Night Golden Crescent Moon + 4-Point Star
    # (Pure celestial pictogram — strictly ZERO numbers/letters!)
    mcx, mcy = 60.5, 55.5
    cut_cx, cut_cy = 63.0, 54.5
    for y in range(51, 61):
        for x in range(54, 67):
            d_outer = math.hypot(x - mcx, y - mcy)
            d_cut = math.hypot(x - cut_cx, y - cut_cy)
            if d_outer <= 4.7 and d_cut >= 3.6:
                cv.p(x, y, C("white", 6) if (x <= 58 and y <= 54) else C("cha", 7))
    # Sparkling 4-point cyan/gold star beside crescent (cx=69, cy=55)
    cv.vline(69, 52, 58, C("glass", 6))
    cv.hline(66, 72, 55, C("glass", 6))
    cv.rect(68, 54, 70, 56, C("white", 6))
    cv.p(73, 58, C("cha", 7))  # Tiny secondary sparkle dot

    # ------------------------------------------------------------------
    # D. 1F Looted Storefront Window, Glowing Coolers, Crates & Sliding Door (y=64..91)
    # ------------------------------------------------------------------
    # 1) Wide Storefront Display Window (x=9..55, y=65..87)
    cv.rect(9, 65, 55, 87, C("ink", 0))
    cv.frame(9, 65, 55, 87, C("steel", 4))

    # Flickering cyan/warm neon light strip under window header (y=66..67)
    # Left half glowing bright cyan-white, middle flickering dim, right warm orange
    cv.hline(10, 31, 66, C("white", 6))
    cv.hline(10, 31, 67, C("glass", 6))
    cv.hline(32, 39, 66, C("glass", 2))  # Flickered-out dead tube segment
    cv.hline(40, 54, 66, C("aka", 7))
    cv.hline(40, 54, 67, C("orange", 4))

    # Dark looted convenience store interior backdrop (x=10..54, y=68..86)
    cv.rect(10, 68, 54, 86, C("navy", 0))

    # Twin Upright Illuminated Beverage Coolers inside back wall (x=12..34, y=69..85)
    for cx0, cx1, lit in ((12, 22, True), (24, 34, False)):
        cv.rect(cx0, 69, cx1, 85, C("steel", 1))
        cv.rect(cx0 + 1, 70, cx1 - 1, 83, C("glass", 5 if lit else 2))
        if lit:
            cv.vline(cx0 + 1, 70, 83, C("white", 6))
        # Beverage shelves (half-looted cans/bottles)
        for sy in (73, 77, 81):
            cv.hline(cx0 + 1, cx1 - 1, sy, C("steel", 4))
        cv.rect(cx0 + 2, 71, cx0 + 4, 72, C("green", 4))
        cv.rect(cx0 + 6, 71, cx0 + 8, 72, C("aka", 6))
        cv.rect(cx0 + 2, 75, cx0 + 5, 76, C("blue", 4))
        cv.rect(cx0 + 7, 79, cx0 + 9, 80, C("cha", 7))

    # Stacked Blue Bottled-Water Plastic Crates & Toppled Rack inside right window (x=36..53, y=73..86)
    for wx0, wy0 in ((37, 81), (45, 81), (38, 76), (46, 77)):
        cv.rect(wx0, wy0, wx0 + 6, wy0 + 4, C("blue", 1))
        cv.rect(wx0 + 1, wy0 + 1, wx0 + 5, wy0 + 3, C("blue", 3))
        # Caps of 6-pack water bottles sticking up
        for bx in (wx0 + 1, wx0 + 3, wx0 + 5):
            cv.p(bx, wy0, C("glass", 6))

    # Spiderweb Cracked Storefront Glass + Smashed Hole + Partial Plywood Patch!
    # Smashed dark void hole near bottom-right of showcase pane (x=42..49, y=80..85)
    cv.rect(43, 81, 48, 84, C("kuro", 0))
    # Jagged bright glass fracture lines radiating from impact point (45, 82)
    cv.line(45, 82, 36, 73, C("glass", 6))
    cv.line(45, 82, 53, 71, C("white", 6))
    cv.line(45, 82, 33, 84, C("glass", 5))
    cv.line(45, 82, 53, 85, C("glass", 6))
    cv.line(21, 74, 14, 69, C("glass", 6))
    # Nailed plywood board patching lower-left corner of storefront window
    cv.rect(10, 80, 23, 86, C("wood", 0))
    cv.rect(11, 81, 22, 85, C("cedar", 4))
    cv.hline(11, 22, 81, C("cedar", 5))
    cv.p(12, 82, C("steel", 6))
    cv.p(21, 82, C("steel", 6))
    cv.p(12, 84, C("steel", 6))
    cv.p(21, 84, C("steel", 6))

    # 2) Jammed Ajar Automatic Sliding Glass Door on Right (x=58..85, y=65..88)
    cv.rect(58, 65, 85, 88, C("steel", 0))
    cv.frame(59, 66, 84, 87, C("steel", 4))
    # Left sliding leaf jammed half-open (x=60..69), dark ajar gap (x=70..74), right fixed panel (x=75..83)
    cv.rect(60, 67, 69, 86, C("glass", 3))
    cv.frame(60, 67, 69, 86, C("coolwhite", 4))
    cv.line(61, 73, 66, 68, C("glass", 6))
    # Dark jammed gap showing interior tile floor & spilled items
    cv.rect(70, 67, 74, 86, C("kuro", 0))
    cv.hline(70, 74, 84, C("cream", 3))
    # Right fixed glass leaf with caution tape
    cv.rect(75, 67, 83, 86, C("glass", 2))
    cv.frame(75, 67, 83, 86, C("steel", 3))
    draw_quarantine_tape(cv, 61, 77, 82, 79)

    # Toppled blue convenience plastic crate & scattered supplies on sidewalk threshold (x=52..62, y=86..91)
    cv.rect(52, 86, 60, 91, C("blue", 0))
    cv.rect(53, 87, 59, 88, C("blue", 4))
    cv.rect(53, 89, 59, 90, C("blue", 2))
    cv.rect(62, 88, 65, 90, C("cha", 6))  # Dropped cardboard ration box

    # ------------------------------------------------------------------
    # E. 3/4 Dark Gravel Rooftop with HVAC & Cracked Skylight (y=7..38, 37.6%!)
    # ------------------------------------------------------------------
    # Overhanging dark-steel cornice (x=3..92, y=36..39)
    cv.rect(3, 36, 92, 39, C("kuro", 0))
    cv.hline(4, 91, 37, C("steel", 5))
    cv.hline(4, 91, 38, C("steel", 2))

    # Dark steel/concrete parapet walls (x=4..91, y=7..36)
    cv.rect(4, 7, 91, 36, C("kuro", 0))
    cv.rect(5, 8, 90, 10, C("steel", 4))
    cv.hline(5, 90, 8, C("coolwhite", 4))
    cv.rect(5, 8, 8, 35, C("steel", 4))
    cv.vline(5, 8, 35, C("coolwhite", 4))
    cv.rect(87, 8, 90, 35, C("steel", 2))

    # Textured dark gravel 3/4 roof deck (x=9..86, y=11..35)
    for y in range(11, 36):
        for x in range(9, 87):
            n = _hnoise(x, y, 93)
            if y <= 12 or x <= 10:
                cv.p(x, y, C("asphalt", 0 if y == 11 else 1))
            else:
                # 2-3px clustered dark gravel aggregate
                g = _hnoise(x // 2, y // 2, 17)
                if (n % 9 == 0) and (g % 2 == 0):
                    cv.p(x, y, C("tarmac", 4))
                elif g % 3 == 0:
                    cv.p(x, y, C("asphalt", 3))
                else:
                    cv.p(x, y, C("asphalt", 2 if (x + y) % 2 == 0 else 1))

    # 1) Rooftop Commercial HVAC Unit & Exhaust Hood on Left (x=12..39, y=12..29)
    cv.rect(14, 24, 34, 27, C("kuro", 0))
    cv.rect(13, 12, 32, 24, C("steel", 0))
    cv.rect(14, 13, 31, 16, C("steel", 5))
    cv.hline(14, 31, 13, C("coolwhite", 5))
    cv.rect(14, 17, 31, 23, C("steel", 3))
    # Dual dark circular HVAC fans on top/front
    for fx in (18, 26):
        cv.rect(fx - 2, 18, fx + 2, 22, C("kuro", 0))
        cv.p(fx, 20, C("steel", 4))
    # Short galvanized duct connecting into roof curb (x=32..40, y=17..22)
    cv.rect(32, 17, 40, 22, C("steel", 0))
    cv.hline(32, 39, 18, C("steel", 5))
    cv.rect(32, 19, 39, 21, C("steel", 3))
    cv.rect(20, 27, 31, 32, C("tarmac", 1))  # Rubber roof walkway mat

    # 2) Raised 3/4 Aluminum-Ribbed Store Skylight on Right (x=46..81, y=13..31)
    cv.rect(48, 29, 83, 32, C("kuro", 0))
    # Concrete skylight curb (x=46..81, y=14..30)
    cv.rect(46, 14, 81, 30, C("steel", 0))
    cv.hline(47, 80, 29, C("concrete", 4))
    # Pitched 3/4 skylight glass panes divided into 4 bays with ridge bar at y=20
    for y in range(15, 29):
        for x in range(47, 81):
            if y == 20:
                cv.p(x, y, C("coolwhite", 5))
            elif (x - 47) % 8 == 0 or x == 80:
                cv.p(x, y, C("steel", 4 if y < 20 else 3))
            else:
                # Glowing store light from below, except bay 3 (x=64..70) cracked & dark!
                in_broken_bay = 64 <= x <= 70 and y >= 21
                if in_broken_bay:
                    cv.p(x, y, C("kuro", 0) if (66 <= x <= 68 and 23 <= y <= 26) else C("glass", 2))
                elif y < 20:
                    cv.p(x, y, C("glass", 5 if (x + y) % 7 == 0 else 4))
                else:
                    cv.p(x, y, C("glass", 6 if (x + y) % 6 == 0 else 3))
    # Bright fracture lines around broken skylight pane
    cv.line(65, 22, 70, 27, C("white", 6))
    cv.line(69, 22, 64, 26, C("glass", 6))

    return cv


# ==============================================================================
# Metadata (`meta_v32.json`) & Atomic CLI Runner
# ==============================================================================
METADATA_V32 = [
    {
        "id": "oz-f18-bld-quarantined-highschool",
        "name": "봉쇄된 세광고등학교 본관",
        "type": "building",
        "w": 9,
        "h": 7,
        "signSlot": {"dx": 3, "dy": 4, "w": 3, "h": 1},
        "tags": [
            "occult-zombie",
            "building",
            "school",
            "highschool",
            "quarantine",
            "barricaded",
            "korean-urban",
        ],
        "description": "녹색 우레탄 방수 옥상(옥상 물탱크·계단실 옥탑·생존자 방수포 천막)과 각목·격리 테이프로 봉쇄된 적벽돌 교실 창문, 펼쳐진 책·횃불 교표 픽토그램 현판과 중앙 포티코 현관을 갖춘 봉쇄된 고등학교 본관",
    },
    {
        "id": "oz-f18-bld-barricaded-police-box",
        "name": "바리케이드 중앙 파출소",
        "type": "building",
        "w": 6,
        "h": 6,
        "signSlot": {"dx": 1, "dy": 3, "w": 4, "h": 1},
        "tags": [
            "occult-zombie",
            "building",
            "police",
            "substation",
            "barricade",
            "sandbag",
            "korean-urban",
        ],
        "description": "VHF 무전 안테나 마스트와 경광등·모래주머니 총안이 설치된 슬레이트 평지붕, 청·금색 경찰 띠 파시아의 황금 참수리·방패 픽토그램 현판, 출입구 좌우 모래주머니 진지와 진압방패가 세워진 바리케이드 파출소",
    },
    {
        "id": "oz-f18-bld-sealed-pharmacy",
        "name": "셔터 내린 푸른십자 약국",
        "type": "building",
        "w": 6,
        "h": 6,
        "signSlot": {"dx": 1, "dy": 3, "w": 4, "h": 1},
        "tags": [
            "occult-zombie",
            "building",
            "pharmacy",
            "emerald-cross",
            "shuttered",
            "medical",
            "korean-urban",
        ],
        "description": "실외기와 환기 덕트가 놓인 콘크리트 옥상, 화이트·민트 타일 외벽과 에메랄드 녹색 십자·약사발 픽토그램 간판, 반쯤 내려온 철제 셔터 아래 테이프 붙은 약장 진열창을 갖춘 푸른십자 약국",
    },
    {
        "id": "oz-f18-bld-shuttered-convenience",
        "name": "생존자 약탈 24시 편의점",
        "type": "building",
        "w": 6,
        "h": 6,
        "signSlot": {"dx": 1, "dy": 3, "w": 4, "h": 1},
        "tags": [
            "occult-zombie",
            "building",
            "convenience-store",
            "looted",
            "shuttered",
            "neon",
            "korean-urban",
        ],
        "description": "공조 설비와 깨진 채광창이 있는 어두운 자갈 옥상, 시안·오렌지·그린 3색 띠와 김 나는 커피잔·초승달 별 픽토그램 현판, 금 간 쇼윈도 너머 음료 냉장고·생수 박스와 반쯤 열린 자동문이 보이는 편의점",
    },
]

BUILDERS = [
    ("oz-f18-bld-quarantined-highschool.png", build_quarantined_highschool, (144, 112)),
    ("oz-f18-bld-barricaded-police-box.png", build_barricaded_police_box, (96, 96)),
    ("oz-f18-bld-sealed-pharmacy.png", build_sealed_pharmacy, (96, 96)),
    ("oz-f18-bld-shuttered-convenience.png", build_shuttered_convenience, (96, 96)),
]


def _verify_no_red_on_pharmacy_sign(cv: Canvas) -> list[str]:
    """Ensure STRICTLY ZERO red-family pixels appear on the pharmacy signSlot."""
    forbidden = set(R["red"] + R["aka"] + R["maple"] + R["brick"] + R["pink"])
    hits = 0
    for y in range(48, 64):
        for x in range(16, 80):
            if cv.get(x, y) in forbidden:
                hits += 1
    return [f"pharmacy_sign_red_pixels={hits}"] if hits > 0 else []


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_PIECES_DIR,
        help="Destination directory for verified 1x PNG pieces",
    )
    ap.add_argument(
        "--meta-out",
        type=Path,
        default=DEFAULT_META_PATH,
        help="Destination path for meta_v32.json",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    meta_out: Path = args.meta_out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    meta_out.parent.mkdir(parents=True, exist_ok=True)

    # Stage inside out_dir.parent so os.replace is strictly atomic on the same filesystem
    with tempfile.TemporaryDirectory(
        prefix=".tmp_ogv2_v32_occult_bld_a_", dir=str(out_dir.parent)
    ) as tmp_str:
        stage_dir = Path(tmp_str)
        staged_swaps: list[tuple[Path, Path]] = []
        all_ok = True

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
            )
            extra_errs: list[str] = []
            if filename == "oz-f18-bld-sealed-pharmacy.png":
                extra_errs.extend(_verify_no_red_on_pharmacy_sign(cv))

            stage_path = stage_dir / filename
            cv.save(stage_path)
            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            errs = list(rep.errors) + extra_errs
            ok = rep.ok and not extra_errs
            status = "PASS" if ok else f"FAIL ({', '.join(errs)})"
            print(
                f"[{status}] {filename:40s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"pb={rep.pure_black_pixels}"
            )
            if not ok:
                all_ok = False
            else:
                staged_swaps.append((stage_path, out_dir / filename))

        stage_meta = stage_dir / "meta_v32.json"
        stage_meta.write_text(
            json.dumps(METADATA_V32, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        if not all_ok:
            return 1

        for src, dst in staged_swaps:
            os.replace(src, dst)
        os.replace(stage_meta, meta_out)

    print(f"[META] Atomically wrote {len(METADATA_V32)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
