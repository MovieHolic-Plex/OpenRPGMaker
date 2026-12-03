#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V19) — Hunter-Gate Hero Buildings A.

Handcrafted 3/4 modern-fantasy RPG pixel-art generator strictly locked to
`harness/object-gen-v2/palettes/hunter-gate.json` (`pv=0, av=0, #000000=0`),
featuring material-specific `ramp[0]` contours, rich 3/4 rooftop top planes
(36-39% of building height: parapet + skylight atrium / neoclassical dome /
blue-mana exhaust stacks / mana-condenser coils + HVAC), curtain-wall & stone
mullion depth, glowing cyan/emerald/gold showcase windows, centered south
entrances, 2-tone ground contact shadows, and strict Mode-1 (`방식 1`)
Pictogram Signboards (pure Pixel-Art Pictogram Emblems, ZERO Hangul/English!).

Generates 4 Hero Buildings:
  1. hg-f18-bld-hunter-academy.png      (8x7 = 128x112px, signSlot: dx=2, dy=4, w=4, h=1)
  2. hg-f18-bld-relic-auction-house.png (8x7 = 128x112px, signSlot: dx=2, dy=4, w=4, h=1)
  3. hg-f18-bld-rune-forge-workshop.png (7x6 = 112x96px,  signSlot: dx=2, dy=3, w=3, h=1)
  4. hg-f18-bld-elixir-alchemy-lab.png  (7x6 = 112x96px,  signSlot: dx=2, dy=3, w=3, h=1)
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "meta_v19.json"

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
# Shared Architectural Helpers (2-Tone Shadow, Ashlar, Rooftop Deck, HVAC, Sign)
# ==============================================================================
def draw_ground_shadow(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    wall_right_cast: tuple[int, int, int] | None = None,
) -> None:
    """2-tone contact + cast ground shadow (outer pavement[0], inner kuro[0])."""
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


def draw_granite_pier(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, ramp: str = "concrete", course_h: int = 5
) -> None:
    """3D rusticated cool-granite structural pier with sunlit left bevel & shaded right return."""
    cv.rect(x0, y0, x1, y1, C(ramp, 0))
    for y in range(y0 + 1, y1):
        ry = (y - y0) % course_h
        for x in range(x0 + 1, x1):
            if ry == 0:
                cv.p(x, y, C(ramp, 2))
            elif x == x0 + 1:
                cv.p(x, y, C(ramp, 6 if ry == 1 else 5))
            elif x == x1 - 1:
                cv.p(x, y, C(ramp, 2 if ry > 1 else 3))
            else:
                cv.p(x, y, C(ramp, 5 if ry == 1 else 4))


def draw_tarmac_roof_deck(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, seed: int = 11
) -> None:
    """Textured 3/4 modern rooftop membrane deck with subtle expansion-joint grid."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            n = _hnoise(x, y, seed)
            gx = (x - x0) % 10 == 0
            gy = (y - y0) % 7 == 0
            if y <= y0 + 1:
                # Shadow cast by north parapet wall
                cv.p(x, y, C("asphalt", 0 if y == y0 else 1))
            elif x <= x0 + 1:
                cv.p(x, y, C("asphalt", 1))
            elif gx or gy:
                cv.p(x, y, C("tarmac", 1 if (gx and gy) else 2))
            else:
                tone = 3 if (n % 5 == 0) else (2 if (n % 3 != 0) else 4)
                cv.p(x, y, C("tarmac", min(5, tone)))


def draw_hvac_unit(cv: Canvas, x0: int, y0: int, dual: bool = False) -> None:
    """Crisp 3/4 rooftop condenser/HVAC unit with dark fan grille and status LEDs."""
    w = 19 if dual else 12
    h = 9
    x1, y1 = x0 + w - 1, y0 + h - 1
    # Drop shadow on roof deck
    cv.rect(x0 + 1, y1 + 1, x1 + 1, y1 + 2, C("kuro", 0))
    cv.vline(x1 + 1, y0 + 2, y1 + 1, C("kuro", 0))
    # Outer steel casing
    cv.rect(x0, y0, x1, y1, C("steel", 0))
    # Top 3/4 plane (3px)
    cv.rect(x0 + 1, y0 + 1, x1 - 1, y0 + 2, C("coolwhite", 5))
    cv.hline(x0 + 1, x1 - 1, y0 + 2, C("steel", 5))
    # Front face
    cv.rect(x0 + 1, y0 + 3, x1 - 1, y1 - 1, C("steel", 4))
    cv.vline(x0 + 1, y0 + 3, y1 - 1, C("coolwhite", 4))
    cv.vline(x1 - 1, y0 + 3, y1 - 1, C("steel", 2))

    # Circular dark fan grille(s)
    fan_xs = [x0 + 4, x0 + 11] if dual else [x0 + 4]
    for fx in fan_xs:
        for dy in range(5):
            for dx in range(5):
                if (dx in (0, 4) and dy in (0, 4)):
                    continue
                px, py = fx + dx - 1, y0 + 3 + dy
                if dx == 2 and dy == 2:
                    cv.p(px, py, C("orange", 4))
                elif (dx + dy) % 2 == 0:
                    cv.p(px, py, C("kuro", 0))
                else:
                    cv.p(px, py, C("steel", 1))
    # Status LEDs & vents on right
    cv.p(x1 - 2, y0 + 4, C("teal", 5))
    cv.p(x1 - 2, y0 + 6, C("orange", 5))


def draw_bollard(cv: Canvas, x: int, y_base: int) -> None:
    """Modern steel & cyan-LED street bollard in front of plinth."""
    cv.rect(x - 1, y_base - 5, x + 2, y_base, C("kuro", 0))
    cv.vline(x, y_base - 4, y_base - 1, C("steel", 6))
    cv.vline(x + 1, y_base - 4, y_base - 1, C("steel", 3))
    cv.hline(x, x + 1, y_base - 3, C("glass", 6))


# ==============================================================================
# 1. National Hunter Academy Hall — `hg-f18-bld-hunter-academy.png` (128x112px)
# ==============================================================================
def build_hunter_academy() -> Canvas:
    """8x7 tiles (128x112px): Sleek steel-and-granite modern academy hall with
    vaulted skylight atrium roof (y=3..41, 36.8% height), royal emblem banners,
    tactical curtain-wall windows, and Mode-1 Shield + Twin Stars pictogram sign
    at `signSlot` (dx=2, dy=4, w=4, h=1 -> x=32..95, y=64..79).
    """
    cv = Canvas(128, 112)

    # ------------------------------------------------------------------
    # A. 2-Tone Contact Shadow & Granite Steps Plinth (y=103..111)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 4, 105, 124, 111, wall_right_cast=(122, 42, 106))
    draw_ground_shadow(cv, 121, 10, 124, 38, wall_right_cast=(123, 10, 38))
    draw_ground_shadow(cv, 36, 107, 91, 111)

    # Full-width granite base plinth (x=5..122, y=102..107)
    cv.rect(5, 102, 122, 107, C("concrete", 0))
    cv.hline(6, 121, 103, C("coolwhite", 5))
    cv.hline(6, 121, 104, C("concrete", 4))
    cv.hline(6, 121, 105, C("pavement", 3))
    cv.hline(6, 121, 106, C("pavement", 1))

    # ------------------------------------------------------------------
    # B. 1F & 2F Steel-and-Granite Curtain-Wall Core (y=42..102)
    # ------------------------------------------------------------------
    cv.rect(6, 42, 121, 102, C("steel", 0))
    cv.rect(7, 43, 120, 101, C("steel", 2))

    # Outer rusticated granite piers (x=6..13 and x=114..121)
    draw_granite_pier(cv, 6, 42, 13, 102, ramp="concrete", course_h=5)
    draw_granite_pier(cv, 114, 42, 121, 102, ramp="concrete", course_h=5)
    # Inner structural granite pilasters (x=36..40 and x=87..91)
    draw_granite_pier(cv, 36, 42, 40, 64, ramp="concrete", course_h=5)
    draw_granite_pier(cv, 87, 42, 91, 64, ramp="concrete", course_h=5)
    draw_granite_pier(cv, 37, 80, 42, 102, ramp="concrete", course_h=5)
    draw_granite_pier(cv, 85, 80, 90, 102, ramp="concrete", course_h=5)

    # Warm gold architectural sconce lights atop piers (y=44..46)
    for sx in (9, 38, 89, 117):
        cv.hline(sx - 1, sx + 1, 45, C("orange", 5))
        cv.p(sx, 44, C("white", 6))
        cv.hline(sx - 1, sx + 1, 46, C("cha", 4))

    # 2F Curtain-Wall Bays: Left (x=21..35), Center 4-Bay Atrium (x=41..86), Right (x=92..106)
    def draw_academy_curtain_bay(bx0: int, bx1: int, cols: int, center_hall: bool) -> None:
        cv.rect(bx0, 44, bx1, 63, C("ink", 0))
        bay_w = (bx1 - bx0) / cols
        for c_idx in range(cols):
            wx0 = int(round(bx0 + c_idx * bay_w)) + 1
            wx1 = int(round(bx0 + (c_idx + 1) * bay_w)) - 1
            # Upper window pane (y=45..52) + spandrel (y=53..54) + lower pane (y=55..62)
            for wy0, wy1, is_top in ((45, 52, True), (55, 62, False)):
                for y in range(wy0, wy1 + 1):
                    for x in range(wx0, wx1 + 1):
                        # Diagonal glass reflection
                        if (x - wx0) + (y - wy0) in (2, 3) and y <= wy0 + 3:
                            cv.p(x, y, C("glass", 6 if (x - wx0 + y - wy0 == 2) else 4))
                        elif y <= wy0 + 1:
                            cv.p(x, y, C("blue", 1))
                        elif is_top:
                            cv.p(x, y, C("blue", 3 if y > 49 else 2))
                        else:
                            cv.p(x, y, C("glass", 2 if y < 59 else 3))
                # White LED ceiling fixture inside each bay
                cv.hline(wx0 + 2, wx1 - 2, wy0 + 1, C("white", 6))

            # Interior Academy Details inside Curtain-Wall
            mx = (wx0 + wx1) // 2
            if center_hall and c_idx in (1, 2):
                # Glowing cyan mana training pillar / tactical holo-tube
                cv.rect(mx - 2, 48, mx + 2, 51, C("teal", 2))
                cv.vline(mx - 1, 48, 51, C("white", 6))
                cv.vline(mx, 48, 51, C("teal", 5))
                cv.vline(mx + 1, 48, 51, C("glass", 4))
                # Lower floor glowing mana conduit column
                cv.hline(wx0 + 1, wx1 - 1, 56, C("steel", 5))
                cv.rect(mx - 2, 57, mx + 2, 61, C("teal", 4))
                cv.vline(mx - 1, 57, 61, C("white", 6))
                cv.hline(wx0 + 1, wx1 - 1, 62, C("coolwhite", 5))
            else:
                # Tactical holo-screen & study desk + cadet bookshelf/plant
                cv.rect(wx0 + 2, 48, wx1 - 2, 51, C("blue", 4))
                cv.hline(wx0 + 2, wx1 - 2, 48, C("glass", 6))
                cv.hline(wx0 + 1, wx1 - 1, 61, C("wood", 3))
                cv.rect(wx0 + 2, 59, mx, 60, C("glass", 5))
                cv.rect(mx + 1, 59, wx1 - 2, 60, C("foliage", 4) if not center_hall else C("white", 5))

            # Horizontal steel spandrel beam (y=53..54)
            cv.hline(wx0, wx1, 53, C("coolwhite", 4))
            cv.hline(wx0, wx1, 54, C("steel", 2))

        # Crisp vertical brushed-steel mullions
        for c_idx in range(1, cols):
            mx = int(round(bx0 + c_idx * bay_w))
            cv.vline(mx, 44, 62, C("coolwhite", 5))
        cv.hline(bx0, bx1, 63, C("coolwhite", 4))

    draw_academy_curtain_bay(21, 35, cols=2, center_hall=False)
    draw_academy_curtain_bay(41, 86, cols=4, center_hall=True)
    draw_academy_curtain_bay(92, 106, cols=2, center_hall=False)

    # Vertical Hunter Academy Training Emblem Banners (x=14..20 and x=107..113, y=44..62)
    for bx0 in (14, 107):
        bx1 = bx0 + 6
        mx = bx0 + 3
        # Gold banner crossbar
        cv.hline(bx0, bx1, 44, C("orange", 5))
        cv.p(bx0, 44, C("cha", 6))
        cv.p(bx1, 44, C("cha", 6))
        # Swallowtail royal-sapphire banner with gold border & emblem
        for y in range(45, 62):
            for x in range(bx0 + 1, bx1):
                if y >= 59 and abs(x - mx) < (y - 58):
                    continue
                if x in (bx0 + 1, bx1 - 1):
                    cv.p(x, y, C("orange", 4))
                else:
                    cv.p(x, y, C("blue", 2 if x <= mx else 1))
        # Gold diamond + star pip in banner center
        cv.p(mx, 49, C("orange", 5))
        cv.hline(mx - 1, mx + 1, 50, C("white", 6))
        cv.p(mx, 50, C("glass", 6))
        cv.hline(mx - 1, mx + 1, 51, C("orange", 5))
        cv.p(mx, 52, C("orange", 4))
        cv.hline(mx - 1, mx + 1, 55, C("orange", 4))

    # ------------------------------------------------------------------
    # C. Mode-1 Pictogram Fascia (`signSlot`: dx=2, dy=4, w=4, h=1 -> x=32..95, y=64..79)
    #    Shield + Twin Stars Pictogram — ZERO Hangul/English!
    # ------------------------------------------------------------------
    # Full-width architectural fascia band (x=5..122, y=64..79)
    cv.rect(5, 64, 122, 79, C("ink", 0))
    cv.frame(6, 65, 121, 78, C("orange", 4))
    cv.hline(6, 121, 65, C("orange", 5))
    cv.hline(6, 121, 78, C("cha", 4))

    # Flanking geometric emblem wing panels outside signSlot (x=8..30 & x=97..119)
    for px0, px1 in ((8, 30), (97, 119)):
        cv.rect(px0, 67, px1, 76, C("navy", 0))
        cv.frame(px0, 67, px1, 76, C("steel", 4))
        pmx = (px0 + px1) // 2
        cv.hline(px0 + 3, px1 - 3, 71, C("orange", 5))
        cv.hline(px0 + 5, px1 - 5, 73, C("glass", 5))
        cv.vline(pmx, 69, 74, C("orange", 5))
        cv.p(pmx, 71, C("white", 6))

    # Strict `signSlot` Box (x=32..95, y=64..79): Gold & Platinum Bevel Frame
    cv.rect(32, 64, 95, 79, C("ink", 0))
    cv.frame(32, 65, 95, 78, C("orange", 4))
    cv.hline(32, 95, 65, C("orange", 5))
    cv.frame(33, 66, 94, 77, C("steel", 5))
    # Deep midnight-navy enamel signboard plate (x=34..93, y=67..76)
    for y in range(67, 77):
        for x in range(34, 94):
            cv.p(x, y, C("navy", 1 if (y < 71 and (x + y) % 2 == 0) else 0))

    # Sleek golden wing-chevrons framing the central shield & twin stars
    for side in (-1, 1):
        base_x = 63.5 + side * 24
        cv.hline(int(base_x - 3), int(base_x + 3), 70, C("orange", 5))
        cv.hline(int(base_x - 2), int(base_x + 2), 73, C("steel", 5))

    # Twin 4-Point Radiant Hunter Stars (left cx=47, right cx=80, cy=71.5)
    for scx in (47, 80):
        # Vertical & horizontal star rays
        cv.vline(scx, 68, 75, C("orange", 5))
        cv.hline(scx - 4, scx + 4, 71, C("orange", 5))
        cv.hline(scx - 3, scx + 3, 72, C("orange", 4))
        # Diagonal star facets
        for dx in (-1, 1):
            for dy in (-1, 1):
                cv.p(scx + dx, 71 + dy, C("cha", 7))
        # Bright diamond core
        cv.rect(scx - 1, 71, scx + 1, 72, C("white", 6))
        cv.p(scx, 71, C("glass", 6))

    # Central Hunter Academy Heraldic Shield Pictogram (x=57..70, y=67..76)
    for y in range(67, 77):
        ry = y - 67
        half = 6 if ry <= 4 else max(1, 6 - (ry - 4) * 1.15)
        sx0 = int(round(63.5 - half))
        sx1 = int(round(63.5 + half))
        for x in range(sx0, sx1 + 1):
            if x in (sx0, sx1) or y == 67 or (ry >= 4 and abs(x - 63.5) >= half - 0.9):
                cv.p(x, y, C("orange", 5 if (x < 64 and y < 73) else 4))
            elif y == 68:
                cv.p(x, y, C("cha", 7))
            else:
                cv.p(x, y, C("blue", 3 if x < 64 else 2))
    # Glowing Cyan-White Mana Cross/Core inside Shield
    cv.vline(63, 69, 74, C("glass", 6))
    cv.vline(64, 69, 74, C("teal", 5))
    cv.hline(60, 67, 71, C("glass", 6))
    cv.rect(62, 70, 65, 72, C("white", 6))
    cv.rect(63, 71, 64, 71, C("glass", 5))

    # ------------------------------------------------------------------
    # D. 1F Showcase Windows & Centered Sliding Glass Entrance (y=80..108)
    # ------------------------------------------------------------------
    # Left 1F Academy Lobby Window: Rank Evaluation Board + Desk + Plant (x=15..35, y=82..101)
    cv.rect(14, 81, 36, 102, C("concrete", 0))
    cv.frame(15, 82, 35, 101, C("steel", 5))
    cv.rect(16, 83, 34, 100, C("navy", 0))
    cv.hline(16, 34, 84, C("orange", 5))  # Warm interior ceiling light bar
    # Evaluation rank bar-chart screen (pure colored bars, zero text)
    cv.rect(17, 86, 28, 94, C("kuro", 0))
    cv.frame(17, 86, 28, 94, C("steel", 4))
    cv.hline(19, 26, 88, C("red", 4))
    cv.hline(19, 25, 90, C("glass", 5))
    cv.hline(19, 23, 92, C("orange", 5))
    # Reception desk & emerald potted plant
    cv.rect(17, 96, 27, 100, C("wood", 4))
    cv.hline(17, 27, 96, C("wood", 6))
    cv.rect(30, 93, 33, 97, C("foliage", 4))
    cv.p(31, 93, C("foliage", 6))
    cv.rect(31, 98, 32, 100, C("brick", 4))
    # Corner glass reflection
    cv.line(16, 86, 19, 83, C("glass", 6))

    # Right 1F Cadet Gear & Mana Crystal Trophy Window (x=91..113, y=81..102)
    cv.rect(91, 81, 113, 102, C("concrete", 0))
    cv.frame(92, 82, 112, 101, C("steel", 5))
    cv.rect(93, 83, 111, 100, C("navy", 0))
    cv.hline(93, 111, 84, C("orange", 5))
    # Two illuminated cyan crystal/trophy display pedestals
    for tx in (95, 103):
        cv.rect(tx, 87, tx + 5, 99, C("steel", 4))
        cv.rect(tx + 1, 88, tx + 4, 93, C("teal", 4))
        cv.hline(tx + 1, tx + 4, 88, C("white", 6))
        cv.rect(tx + 1, 95, tx + 4, 99, C("concrete", 5))
    cv.line(93, 86, 96, 83, C("glass", 6))

    # Centered South Automatic Sliding Entrance (x=43..84, y=80..108)
    # Cantilevered gold-trimmed steel canopy (x=42..85, y=80..83)
    cv.rect(42, 80, 85, 83, C("ink", 0))
    cv.hline(43, 84, 81, C("orange", 5))
    cv.hline(43, 84, 82, C("steel", 5))
    for lx in (49, 58, 69, 78):
        cv.hline(lx - 1, lx + 1, 83, C("white", 6))

    # Glowing cyan security scanner pillars flanking doors (x=45..49 & x=78..82)
    for gx in (45, 78):
        cv.rect(gx, 84, gx + 4, 103, C("steel", 0))
        cv.rect(gx + 1, 85, gx + 3, 96, C("glass", 3))
        cv.vline(gx + 2, 86, 95, C("glass", 6))
        cv.rect(gx + 1, 97, gx + 3, 102, C("red", 3))

    # Double sliding clear-glass entrance doors (x=50..77, y=84..103)
    cv.rect(50, 84, 77, 103, C("steel", 0))
    cv.rect(51, 85, 76, 102, C("coolwhite", 5))
    for dx0, dx1 in ((52, 62), (65, 75)):
        cv.rect(dx0, 86, dx1, 102, C("glass", 5))
        cv.rect(dx0 + 1, 87, dx1 - 1, 95, C("coolwhite", 4))
        # Interior reception desk & academy crest carpet
        cv.rect(dx0 + 1, 96, dx1 - 1, 99, C("wood", 3))
        cv.rect(dx0 + 1, 100, dx1 - 1, 102, C("red", 3))
        cv.hline(dx0 + 1, dx1 - 1, 101, C("orange", 4))
        cv.line(dx0 + 1, 91, dx0 + 5, 87, C("white", 6))
    # Center door seam & gold handles
    cv.vline(63, 85, 102, C("ink", 0))
    cv.vline(64, 85, 102, C("steel", 4))
    cv.vline(61, 93, 98, C("orange", 5))
    cv.vline(66, 93, 98, C("orange", 5))

    # Wide 3-step granite entrance stairs (x=38..89, y=104..108)
    for s_idx, (sx0, sx1, sy) in enumerate(((42, 85, 104), (40, 87, 106), (38, 89, 108))):
        cv.rect(sx0, sy, sx1, sy + 1, C("concrete", 0))
        cv.hline(sx0 + 1, sx1 - 1, sy, C("white", 5 - s_idx))

    for bx in (18, 33, 94, 109):
        draw_bollard(cv, bx, 107)

    # ------------------------------------------------------------------
    # E. True 3/4 Rooftop Parapet + Vaulted Skylight Atrium (y=3..42, 37% height)
    # ------------------------------------------------------------------
    cv.darken_rect(7, 42, 120, 43, steps=2)
    # Overhanging front steel-and-granite cornice (x=3..124, y=38..41)
    cv.rect(3, 38, 124, 41, C("steel", 0))
    cv.hline(4, 123, 39, C("white", 6))
    cv.hline(4, 123, 40, C("concrete", 4))

    # Outer 3/4 rooftop parapet walls (x=5..122, y=8..38)
    cv.rect(5, 8, 122, 38, C("concrete", 0))
    # North stepped parapet coping
    cv.rect(6, 9, 121, 12, C("concrete", 5))
    cv.hline(6, 121, 9, C("white", 6))
    cv.hline(6, 121, 12, C("concrete", 2))
    # Raised central crown parapet block (x=36..91, y=5..9)
    cv.rect(36, 5, 91, 9, C("concrete", 0))
    cv.rect(37, 6, 90, 8, C("coolwhite", 5))
    cv.hline(37, 90, 6, C("white", 6))
    # Left & Right 3/4 side parapet walls (x=6..9 & x=118..121)
    cv.rect(6, 9, 9, 37, C("concrete", 5))
    cv.vline(6, 9, 37, C("white", 6))
    cv.vline(9, 12, 37, C("concrete", 2))
    cv.rect(118, 9, 121, 37, C("concrete", 4))
    cv.vline(118, 12, 37, C("concrete", 2))

    # Recessed tarmac rooftop deck (x=10..117, y=13..37)
    draw_tarmac_roof_deck(cv, 10, 13, 117, 37, seed=19)

    # Front safety guardrail along inside of south parapet (x=11..116, y=35..37)
    cv.hline(11, 116, 35, C("coolwhite", 5))
    for rx in range(13, 116, 8):
        cv.vline(rx, 35, 37, C("steel", 3))

    # Left Rooftop Penthouse Stairwell (x=12..30, y=6..28)
    cv.rect(13, 27, 32, 30, C("kuro", 0))  # Cast shadow on deck
    cv.rect(12, 6, 30, 27, C("steel", 0))
    cv.rect(13, 7, 29, 10, C("coolwhite", 5))  # 3/4 Penthouse flat roof top
    cv.hline(13, 29, 7, C("white", 6))
    cv.hline(13, 29, 11, C("blue", 2))
    cv.rect(13, 12, 29, 26, C("steel", 3))
    # Louvered vent + blue security door
    cv.rect(15, 14, 21, 20, C("steel", 0))
    for ly in (15, 17, 19):
        cv.hline(16, 20, ly, C("steel", 5))
    cv.rect(23, 15, 28, 26, C("navy", 0))
    cv.rect(24, 16, 27, 25, C("blue", 2))
    cv.rect(25, 17, 26, 19, C("glass", 5))
    cv.p(27, 21, C("white", 6))
    # Red aircraft warning beacon atop penthouse
    cv.p(29, 4, C("red", 5))
    cv.hline(28, 30, 5, C("red", 3))

    # Central Vaulted Glass Skylight Atrium Roof (x=35..92, y=10..34)
    cv.rect(36, 33, 94, 35, C("kuro", 0))
    for y in range(10, 34):
        # 3/4 Barrel-vaulted glass atrium profile
        t = (y - 10) / 23.0
        ax0 = int(round(39 - math.sin(t * math.pi * 0.65) * 4))
        ax1 = int(round(88 + math.sin(t * math.pi * 0.65) * 4))
        for x in range(ax0, ax1 + 1):
            if x in (ax0, ax1) or y in (10, 33):
                cv.p(x, y, C("steel", 0))
            elif y in (19, 20):
                # Central platinum skylight ridge beam
                cv.p(x, y, C("white", 6 if y == 19 else 4))
            elif (x - 39) % 8 == 0:
                # Curved steel skylight ribs
                cv.p(x, y, C("coolwhite", 5 if y < 20 else 3))
            else:
                # Glowing sapphire/cyan skylight panes with specular sky bands
                diag = (x + y) % 13
                if y < 19:
                    # Sunlit north slope of barrel skylight
                    cv.p(x, y, C("glass", 6 if diag in (0, 1) else (5 if y > 14 else 4)))
                else:
                    # South slope showing warm-cyan atrium glow inside
                    cv.p(x, y, C("glass", 5 if diag == 0 else 3) if x < 64 else C("blue", 3))
    # Twin glowing cyan mana finials on skylight ridge ends (x=39 & x=88, y=3..10)
    for fx in (39, 88):
        cv.rect(fx - 2, 2, fx + 2, 6, C("steel", 0))
        cv.vline(fx, 6, 10, C("steel", 5))
        cv.rect(fx - 1, 3, fx + 1, 5, C("glass", 6))
        cv.p(fx, 4, C("white", 6))

    # Right Rooftop Dual HVAC Units & Mana Dish (x=96..115, y=11..34)
    draw_hvac_unit(cv, 96, 13, dual=True)
    draw_hvac_unit(cv, 100, 24, dual=False)

    return cv


# ==============================================================================
# 2. International Relic Auction House — `hg-f18-bld-relic-auction-house.png` (128x112px)
# ==============================================================================
def build_relic_auction_house() -> Canvas:
    """8x7 tiles (128x112px): Grand neoclassical stone & dark-glass dome pavilion
    (rooftop dome + balustrade terrace y=2..42, 38.3% height), arched VIP gallery
    windows, glowing relic display windows, crimson velvet ropes on brass stanchions,
    and Mode-1 Golden Gavel + Blue Mana Gem pictogram (`signSlot`: dx=2, dy=4, w=4, h=1).
    """
    cv = Canvas(128, 112)

    # ------------------------------------------------------------------
    # A. 2-Tone Contact Shadow & Carved Stone Plinth (y=103..111)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 4, 105, 124, 111, wall_right_cast=(122, 42, 106))
    draw_ground_shadow(cv, 121, 16, 124, 38, wall_right_cast=(122, 16, 38))
    draw_ground_shadow(cv, 38, 107, 89, 111)

    cv.rect(5, 102, 122, 107, C("stone", 0))
    cv.hline(6, 121, 103, C("cream", 6))
    cv.hline(6, 121, 104, C("stone", 5))
    cv.hline(6, 121, 105, C("stone", 3))
    cv.hline(6, 121, 106, C("stone", 1))

    # ------------------------------------------------------------------
    # B. Neoclassical Carved Cream-Stone Facade & Fluted Pilasters (y=42..102)
    # ------------------------------------------------------------------
    for y in range(42, 102):
        ry = (y - 42) % 6
        stagger = 5 if ((y - 42) // 6) % 2 == 1 else 0
        for x in range(6, 122):
            if x in (6, 121):
                cv.p(x, y, C("stone", 0))
            elif ry == 0 or (x + stagger) % 11 == 0:
                cv.p(x, y, C("cream", 2 if x < 90 else 1))
            else:
                sun = 1 if x < 48 else (0 if x < 92 else -1)
                cv.p(x, y, C("cream", max(2, min(6, 4 + sun + (1 if ry == 1 else 0)))))

    # 4 Neoclassical Fluted Stone Pilasters with Gilded Capitals
    for px0, px1 in ((6, 13), (35, 41), (86, 92), (114, 121)):
        cv.rect(px0, 42, px1, 102, C("stone", 0))
        for y in range(46, 100):
            for x in range(px0 + 1, px1):
                flute = (x - px0) % 2 == 1
                cv.p(x, y, C("cream", 6 if flute else 3))
        # Gilded Classical Capital (y=43..46) & Base (y=99..101)
        cv.rect(px0, 43, px1, 46, C("cha", 1))
        cv.hline(px0 + 1, px1 - 1, 44, C("orange", 5))
        cv.hline(px0 + 1, px1 - 1, 45, C("cha", 6))
        cv.hline(px0 + 1, px1 - 1, 100, C("cream", 5))

    # 2F Arched Dark-Glass VIP Auction Gallery Windows
    def draw_arched_vip_window(wx0: int, wx1: int, is_center: bool) -> None:
        mid = (wx0 + wx1) * 0.5
        half = (wx1 - wx0) * 0.5
        for y in range(45, 63):
            for x in range(wx0, wx1 + 1):
                if y < 50:
                    arch_w = half - (50 - y) * (0.9 if not is_center else 1.2)
                    if abs(x - mid) > arch_w + 0.8:
                        continue
                    if abs(x - mid) >= arch_w - 0.5:
                        cv.p(x, y, C("stone", 0))
                        continue
                if x in (wx0, wx1) or y == 62:
                    cv.p(x, y, C("stone", 0))
                elif x in (wx0 + 1, wx1 - 1) or y == 46:
                    cv.p(x, y, C("orange", 4))
                else:
                    # Dark sapphire glass + crimson velvet drapes + chandelier glow
                    edge_dist = min(x - (wx0 + 1), (wx1 - 1) - x)
                    if edge_dist <= 2 and y >= 49:
                        cv.p(x, y, C("red", 3 if edge_dist == 1 else 2))
                    elif abs(x - mid) <= (2.5 if not is_center else 4.5) and 48 <= y <= 52:
                        # Golden crystal chandelier inside VIP hall
                        cv.p(x, y, C("white", 6) if abs(x - mid) < 1.2 else C("orange", 5))
                    else:
                        cv.p(x, y, C("navy", 1 if y < 56 else 2))
        if is_center:
            # Mullions & silhouette of golden auction rostrum inside 2F hall
            for mx in (int(mid - 9), int(mid + 9)):
                cv.vline(mx, 47, 61, C("cha", 5))
            cv.rect(int(mid - 4), 56, int(mid + 4), 61, C("wood", 3))
            cv.hline(int(mid - 4), int(mid + 4), 56, C("orange", 5))
        # Stone windowsill
        cv.hline(wx0 - 1, wx1 + 1, 62, C("cream", 6))

    draw_arched_vip_window(15, 33, is_center=False)
    draw_arched_vip_window(43, 84, is_center=True)
    draw_arched_vip_window(94, 112, is_center=False)

    # ------------------------------------------------------------------
    # C. Mode-1 Pictogram Fascia (`signSlot`: dx=2, dy=4, w=4, h=1 -> x=32..95, y=64..79)
    #    Golden Gavel + Faceted Blue Mana Gem — ZERO Hangul/English!
    # ------------------------------------------------------------------
    cv.rect(5, 64, 122, 79, C("stone", 0))
    cv.frame(6, 65, 121, 78, C("cha", 5))
    cv.hline(6, 121, 65, C("orange", 5))

    # Flanking classical gilded laurel/diamond relief panels (x=8..30 & x=97..119)
    for px0, px1 in ((8, 30), (97, 119)):
        cv.rect(px0, 67, px1, 76, C("kuro", 1))
        cv.frame(px0, 67, px1, 76, C("cha", 5))
        pmx = (px0 + px1) // 2
        for dx in range(-4, 5):
            for dy in range(-2, 3):
                if abs(dx) + abs(dy) * 2 <= 4:
                    cv.p(pmx + dx, 71 + dy, C("orange", 5 if dy <= 0 else 4))
        cv.p(pmx, 71, C("glass", 6))

    # Strict `signSlot` Box (x=32..95, y=64..79): Gilded Brass Frame on Royal Ebony Plate
    cv.rect(32, 64, 95, 79, C("cha", 0))
    cv.frame(32, 65, 95, 78, C("orange", 4))
    cv.hline(32, 95, 65, C("orange", 5))
    cv.frame(33, 66, 94, 77, C("cha", 6))
    for y in range(67, 77):
        for x in range(34, 94):
            cv.p(x, y, C("kuro", 0) if (x + y) % 3 != 0 else C("navy", 0))
    # Corner brass rosettes
    for rx, ry in ((35, 68), (92, 68), (35, 75), (92, 75)):
        cv.p(rx, ry, C("orange", 5))

    # LEFT PICTOGRAM (x=40..61, y=67..76): Golden Auctioneer's Gavel + Sound Block
    # Golden Sound Block at bottom-left (x=40..50, y=74..76)
    cv.rect(41, 74, 49, 75, C("orange", 5))
    cv.hline(40, 50, 76, C("cha", 5))
    # Cylindrical Tilted Golden Gavel Head (centered around 46, 70)
    for gy in range(67, 73):
        for gx in range(42, 51):
            # Tilted mallet barrel
            u = (gx - 46.0) * 0.8 + (gy - 69.8) * 0.6
            v = -(gx - 46.0) * 0.6 + (gy - 69.8) * 0.8
            if abs(u) <= 3.6 and abs(v) <= 2.1:
                if abs(u) >= 2.6:
                    # Raised golden collar rings on gavel ends
                    cv.p(gx, gy, C("white", 6) if gy <= 69 else C("orange", 5))
                else:
                    cv.p(gx, gy, C("orange", 5 if v < 0 else 4))
    # Diagonal Gilded Hardwood Gavel Handle (from 48,70 down-right to 59,75)
    for step in range(11):
        hx = 48 + step
        hy = 70 + (step * 5) // 10
        cv.p(hx, hy, C("orange", 5 if step in (0, 9, 10) else 4))
        cv.p(hx, hy + 1, C("cha", 5))
    # Tiny golden impact sparks beside gavel strike
    cv.p(39, 72, C("orange", 5))
    cv.p(52, 68, C("white", 6))

    # Center Vertical Filigree Divider (x=63..64, y=68..75)
    cv.vline(63, 69, 74, C("cha", 5))
    cv.p(63, 71, C("orange", 5))
    cv.p(63, 72, C("orange", 5))

    # RIGHT PICTOGRAM (x=68..88, y=67..76): Faceted Sapphire-Cyan Mana Gem in Gold Prongs
    gcx, gcy = 78.0, 71.5
    for y in range(67, 77):
        for x in range(70, 87):
            dx = abs(x - gcx) / 6.8
            dy = abs(y - gcy) / 4.6
            # Octagonal emerald/diamond cut
            if dx + dy <= 1.25 and dx <= 0.95 and dy <= 0.95:
                if dx + dy >= 1.02 or dx >= 0.80 or dy >= 0.78:
                    cv.p(x, y, C("blue", 4 if y < 72 else 2))
                elif dx <= 0.42 and dy <= 0.42:
                    # Bright table facet on top of mana gem
                    cv.p(x, y, C("white", 6 if (x <= 78 and y <= 71) else 5))
                elif x < gcx and y < gcy:
                    cv.p(x, y, C("glass", 6))
                elif x >= gcx and y < gcy:
                    cv.p(x, y, C("glass", 5))
                else:
                    cv.p(x, y, C("blue", 3 if x < gcx else 2))
    # 4 Golden jeweler prongs & starlight sparkles around mana gem
    for px, py in ((72, 68), (84, 68), (72, 75), (84, 75)):
        cv.p(px, py, C("orange", 5))
    cv.p(69, 71, C("glass", 6))
    cv.p(87, 71, C("white", 6))

    # ------------------------------------------------------------------
    # D. 1F Glowing Relic Display Windows, Grand Brass Doors & Velvet Ropes (y=80..109)
    # ------------------------------------------------------------------
    # Left Relic Display Window (x=14..35, y=81..101): Golden Crown + Floating Cyan Orb
    cv.rect(14, 81, 35, 101, C("stone", 0))
    cv.frame(15, 82, 34, 100, C("orange", 4))
    cv.rect(16, 83, 33, 99, C("kuro", 0))
    cv.hline(16, 33, 83, C("orange", 5))
    # Pedestal 1: Golden Royal Crown on Crimson Cushion (x=18..23)
    cv.rect(18, 94, 23, 99, C("cream", 4))
    cv.hline(18, 23, 93, C("red", 3))
    cv.hline(18, 23, 91, C("orange", 5))
    for cx_p in (18, 20, 23):
        cv.p(cx_p, 89, C("orange", 5))
        cv.p(cx_p, 90, C("cha", 7))
    cv.p(20, 91, C("glass", 6))
    # Pedestal 2: Glowing Cyan Mana Relic Orb under Glass Bell Jar (x=26..31)
    cv.rect(26, 94, 31, 99, C("cream", 4))
    cv.rect(27, 88, 30, 93, C("glass", 3))
    cv.rect(28, 89, 29, 91, C("white", 6))
    cv.p(28, 90, C("glass", 6))
    cv.line(16, 87, 19, 84, C("glass", 5))

    # Right Relic Display Window (x=92..113, y=81..101): Relic Scepter + Ruby Soul-Gem
    cv.rect(92, 81, 113, 101, C("stone", 0))
    cv.frame(93, 82, 112, 100, C("orange", 4))
    cv.rect(94, 83, 111, 99, C("kuro", 0))
    cv.hline(94, 111, 83, C("orange", 5))
    # Pedestal 1: Glowing Ancient Golden Scepter (x=96..101)
    cv.rect(96, 95, 101, 99, C("cream", 4))
    cv.vline(98, 87, 94, C("orange", 5))
    cv.rect(97, 86, 99, 88, C("teal", 5))
    cv.p(98, 87, C("white", 6))
    # Pedestal 2: Crimson Soul-Ruby & Chalice (x=104..109)
    cv.rect(104, 94, 109, 99, C("cream", 4))
    cv.rect(105, 89, 108, 92, C("red", 4))
    cv.p(106, 90, C("pink", 5))
    cv.hline(105, 108, 93, C("orange", 5))
    cv.line(94, 87, 97, 84, C("glass", 5))

    # Centered Neoclassical Marquee & Double Brass-Glass Doors (x=42..85, y=80..108)
    cv.rect(41, 80, 86, 84, C("cha", 0))
    cv.hline(42, 85, 81, C("orange", 5))
    cv.hline(42, 85, 82, C("red", 3))
    for tx in range(42, 86, 2):
        cv.p(tx, 83, C("orange", 5))

    cv.rect(45, 84, 82, 103, C("stone", 0))
    cv.rect(46, 85, 49, 102, C("cream", 5))
    cv.rect(78, 85, 81, 102, C("cream", 4))
    # Double ornate brass & warm-lit beveled glass doors (x=50..77, y=85..103)
    cv.rect(50, 85, 77, 103, C("cha", 1))
    for dx0, dx1 in ((51, 62), (65, 76)):
        cv.frame(dx0, 86, dx1, 102, C("orange", 4))
        cv.rect(dx0 + 1, 87, dx1 - 1, 96, C("orange", 5))
        cv.rect(dx0 + 2, 88, dx1 - 2, 95, C("cha", 7))
        cv.line(dx0 + 2, 91, dx0 + 5, 88, C("white", 6))
        cv.rect(dx0 + 1, 98, dx1 - 1, 101, C("cha", 3))
    cv.vline(63, 85, 103, C("cha", 0))
    cv.vline(64, 85, 103, C("orange", 5))
    cv.vline(61, 93, 97, C("white", 6))
    cv.vline(66, 93, 97, C("white", 6))

    # Grand marble steps with rolled-out Crimson Velvet Carpet Runner (x=40..87, y=104..108)
    for s_idx, (sx0, sx1, sy) in enumerate(((43, 84, 104), (41, 86, 106), (39, 88, 108))):
        cv.rect(sx0, sy, sx1, sy + 1, C("stone", 0))
        cv.hline(sx0 + 1, sx1 - 1, sy, C("cream", 6 - s_idx))
        # Red carpet runner down the center!
        cv.hline(55, 72, sy, C("red", 3))
        cv.p(54, sy, C("orange", 5))
        cv.p(73, sy, C("orange", 5))

    # Signature Velvet Ropes on Golden Brass Stanchions (Left x=14..38 & Right x=89..113)
    for spans in (((15, 26), (26, 37)), ((90, 101), (101, 112))):
        posts = sorted({spans[0][0], spans[0][1], spans[1][1]})
        # Catenary crimson velvet ropes first
        for rx0, rx1 in spans:
            for x in range(rx0 + 1, rx1):
                sag = 1 if abs(x - (rx0 + rx1) * 0.5) < 3.2 else 0
                ry = 102 + sag
                cv.p(x, ry, C("red", 4))
                cv.p(x, ry + 1, C("red", 1))
        # Golden brass stanchion posts & round finials
        for px in posts:
            cv.vline(px, 100, 106, C("orange", 5))
            cv.vline(px + 1, 100, 106, C("cha", 4))
            cv.p(px, 99, C("white", 6))
            cv.hline(px - 1, px + 1, 107, C("orange", 4))

    # ------------------------------------------------------------------
    # E. 3/4 Classical Balustrade Roof + Grand Dark-Glass Dome (y=2..42, 38.3% height)
    # ------------------------------------------------------------------
    cv.darken_rect(7, 42, 120, 43, steps=2)
    # Classical dentil cornice (x=3..124, y=38..41)
    cv.rect(3, 38, 124, 41, C("stone", 0))
    cv.hline(4, 123, 39, C("cream", 6))
    for x in range(5, 123):
        cv.p(x, 40, C("cream", 5) if x % 3 != 0 else C("stone", 2))

    # Recessed stone roof terrace (x=6..121, y=15..37)
    cv.rect(6, 15, 121, 37, C("stone", 0))
    draw_tarmac_roof_deck(cv, 9, 18, 118, 36, seed=71)

    # North & Side Carved Stone Balustrades (y=15..18 & x=6..8, 119..121)
    cv.hline(7, 120, 15, C("cream", 6))
    for x in range(8, 120):
        cv.p(x, 16, C("cream", 4) if x % 3 != 0 else C("stone", 1))
    cv.hline(7, 120, 17, C("stone", 3))
    cv.rect(6, 15, 8, 37, C("cream", 5))
    cv.rect(119, 15, 121, 37, C("cream", 3))

    # Left & Right 3/4 Sloped Dark-Glass Skylight Wings on Roof Terrace (x=13..35 & x=92..114, y=21..34)
    for wx0, wx1 in ((13, 35), (92, 114)):
        cv.rect(wx0, 21, wx1, 34, C("cha", 0))
        cv.frame(wx0 + 1, 22, wx1 - 1, 33, C("orange", 4))
        for y in range(23, 33):
            for x in range(wx0 + 2, wx1 - 2):
                if (x - wx0) % 5 == 0:
                    cv.p(x, y, C("cha", 6))
                elif (x + y) % 9 == 0:
                    cv.p(x, y, C("glass", 6))
                else:
                    cv.p(x, y, C("glass", 3 if y < 28 else 2))

    # Front Stone Balustrade along South Roof Edge (x=9..118, y=34..37)
    cv.hline(9, 118, 34, C("cream", 6))
    for x in range(10, 118):
        if x < 39 or x > 88:
            cv.p(x, 35, C("cream", 5) if x % 3 != 0 else C("stone", 0))
            cv.p(x, 36, C("stone", 4))
    # Corner gilded finial urns (x=7 & x=120)
    for ux in (7, 120):
        cv.rect(ux - 1, 10, ux + 1, 15, C("stone", 0))
        cv.vline(ux, 11, 14, C("orange", 5))
        cv.p(ux, 11, C("white", 6))

    # Grand Central Octagonal Stone Drum + Dark-Glass Gold-Ribbed Dome (x=37..90, y=2..37)
    # Stone drum base (x=38..89, y=29..37)
    cv.rect(38, 29, 89, 37, C("stone", 0))
    cv.hline(39, 88, 30, C("orange", 5))
    for y in range(31, 37):
        for x in range(39, 88):
            if 32 <= y <= 34 and (x - 41) % 7 in (1, 2, 3):
                cv.p(x, y, C("glass", 5 if y == 32 else 3))
            else:
                cv.p(x, y, C("cream", 5 if x < 64 else 3))

    # Sweeping 3/4 Dark-Sapphire Glass Dome with Curved Golden Meridian Ribs (y=8..29)
    dcx, dcy = 63.5, 29.0
    rx_d, ry_d = 25.5, 21.0
    for y in range(8, 30):
        dy = (dcy - y) / ry_d
        if dy < 0 or dy > 1.0:
            continue
        span = rx_d * math.sqrt(max(0.0, 1.0 - dy * dy))
        gx0 = int(round(dcx - span))
        gx1 = int(round(dcx + span))
        for x in range(gx0, gx1 + 1):
            nx = (x - dcx) / max(1.0, span)
            if x in (gx0, gx1):
                cv.p(x, y, C("ink", 0))
                continue
            # 5 Golden Meridian Ribs (-0.68, -0.34, 0.0, +0.34, +0.68)
            is_rib = any(abs(nx - rpos) < (0.07 if y > 13 else 0.12) for rpos in (-0.68, -0.34, 0.0, 0.34, 0.68))
            if is_rib or y == 29:
                cv.p(x, y, C("orange", 5 if nx <= 0.1 else 4))
            elif abs(y - 19) == 0:
                cv.p(x, y, C("cha", 6))
            else:
                # 3D Spherical Dark-Glass Shading + Specular Hotspot at Upper-Left
                spec = math.hypot(nx + 0.38, dy - 0.62)
                if spec < 0.18:
                    cv.p(x, y, C("white", 6))
                elif spec < 0.36:
                    cv.p(x, y, C("glass", 6))
                elif nx < -0.15:
                    cv.p(x, y, C("glass", 4 if dy > 0.35 else 3))
                elif nx < 0.32:
                    cv.p(x, y, C("blue", 2 if dy > 0.35 else 1))
                else:
                    cv.p(x, y, C("navy", 1 if dy > 0.3 else 0))

    # Gilded Dome Cupola Lantern & Glowing Sapphire Spire (x=58..69, y=1..9)
    cv.rect(58, 7, 69, 9, C("cha", 1))
    cv.hline(59, 68, 8, C("orange", 5))
    cv.rect(59, 3, 68, 7, C("cha", 0))
    cv.rect(60, 4, 67, 7, C("orange", 4))
    cv.rect(62, 5, 65, 6, C("glass", 6))
    cv.rect(62, 1, 65, 4, C("cha", 0))
    cv.vline(63, 2, 4, C("orange", 5))
    cv.vline(64, 2, 4, C("cha", 6))
    cv.p(63, 2, C("white", 6))

    return cv


# ==============================================================================
# 3. Rune Mana-Forge Workshop — `hg-f18-bld-rune-forge-workshop.png` (112x96px)
# ==============================================================================
def build_rune_forge_workshop() -> Canvas:
    """7x6 tiles (112x96px): Reinforced titanium-plated industrial forge with
    3/4 heavy rooftop + twin blue-mana exhaust stacks (y=2..35, 37.4% height),
    glowing rune weapon showcase window, mana-furnace window, and Mode-1
    Rune Hammer + Crossed Blade pictogram (`signSlot`: dx=2, dy=3, w=3, h=1 -> x=32..79, y=48..63).
    """
    cv = Canvas(112, 96)

    # ------------------------------------------------------------------
    # A. 2-Tone Contact Shadow & Heavy Steel Plinth (y=88..95)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 4, 89, 108, 95, wall_right_cast=(106, 37, 90))
    draw_ground_shadow(cv, 105, 10, 108, 33, wall_right_cast=(107, 10, 33))
    draw_ground_shadow(cv, 36, 91, 75, 95)

    cv.rect(5, 87, 106, 91, C("ibushi", 0))
    cv.hline(6, 105, 88, C("steel", 5))
    cv.hline(6, 105, 89, C("ibushi", 3))
    cv.hline(6, 105, 90, C("ibushi", 1))

    # ------------------------------------------------------------------
    # B. Titanium-Plated Industrial Core & 2F Clerestory Forge Transoms (y=36..87)
    # ------------------------------------------------------------------
    for y in range(36, 88):
        for x in range(6, 106):
            if x in (6, 105):
                cv.p(x, y, C("ibushi", 0))
            elif (y - 36) % 6 == 0 or (x - 6) % 14 == 0:
                cv.p(x, y, C("ibushi", 1))
            else:
                cv.p(x, y, C("ibushi", 3 if x < 72 else 2))

    # Riveted Titanium Outer Columns (x=6..11 & x=100..105)
    for px0 in (6, 100):
        cv.rect(px0, 36, px0 + 5, 88, C("ibushi", 0))
        cv.rect(px0 + 1, 37, px0 + 4, 87, C("steel", 4 if px0 == 6 else 3))
        cv.vline(px0 + 1, 37, 87, C("steel", 6))
        for ry in range(39, 87, 6):
            cv.p(px0 + 2, ry, C("orange", 4))
            cv.p(px0 + 3, ry, C("ibushi", 1))

    # Upper Clerestory Mana-Forge Transom Windows (y=38..46)
    for wx0, wx1 in ((14, 34), (39, 72), (77, 97)):
        cv.rect(wx0, 38, wx1, 46, C("ibushi", 0))
        cv.frame(wx0 + 1, 39, wx1 - 1, 45, C("steel", 4))
        for y in range(40, 45):
            for x in range(wx0 + 2, wx1 - 2):
                if (x - wx0) % 6 == 0:
                    cv.p(x, y, C("ibushi", 1))
                elif y <= 41:
                    cv.p(x, y, C("glass", 6 if (x + y) % 4 == 0 else 5))
                else:
                    cv.p(x, y, C("blue", 3 if y == 42 else 2))
        # Amber forge spark accent at bottom of center clerestory
        cv.hline(wx0 + 3, wx1 - 3, 44, C("orange", 4) if wx0 == 39 else C("teal", 4))

    # ------------------------------------------------------------------
    # C. Mode-1 Pictogram Fascia (`signSlot`: dx=2, dy=3, w=3, h=1 -> x=32..79, y=48..63)
    #    Rune Hammer + Crossed Blade Pictogram — ZERO Hangul/English!
    # ------------------------------------------------------------------
    cv.rect(5, 48, 106, 63, C("ibushi", 0))
    cv.hline(6, 105, 48, C("steel", 5))
    cv.hline(6, 105, 63, C("ibushi", 2))

    # Flanking glowing cyan rune-conduit pods outside signSlot (x=8..29 & x=82..103)
    for px0, px1 in ((8, 29), (82, 103)):
        cv.rect(px0, 50, px1, 61, C("kuro", 0))
        cv.frame(px0, 50, px1, 61, C("steel", 4))
        cv.hline(px0 + 3, px1 - 3, 54, C("glass", 6))
        cv.hline(px0 + 3, px1 - 3, 55, C("blue", 4))
        cv.hline(px0 + 5, px1 - 5, 58, C("orange", 4))

    # Strict `signSlot` Box (x=32..79, y=48..63): Bronze-and-Titanium Bevel Frame
    cv.rect(32, 48, 79, 63, C("kuro", 0))
    cv.frame(32, 49, 79, 62, C("orange", 4))
    cv.hline(32, 79, 49, C("orange", 5))
    cv.frame(33, 50, 78, 61, C("steel", 5))
    for y in range(51, 61):
        for x in range(34, 78):
            cv.p(x, y, C("kuro", 1 if (x + y) % 4 == 0 else 0))
    for rx, ry in ((35, 52), (76, 52), (35, 59), (76, 59)):
        cv.p(rx, ry, C("orange", 5))

    # Flanking geometric rune anvil brackets inside signboard (x=38..42 & x=69..73)
    cv.hline(37, 42, 55, C("glass", 5))
    cv.hline(69, 74, 55, C("glass", 5))
    cv.p(39, 55, C("white", 6))
    cv.p(72, 55, C("white", 6))

    # PURE PICTOGRAM (x=45..66, y=51..60): Crossed Silver-Cyan Blade + Heavy Rune War-Hammer
    # 1) Diagonal Rune Broadsword Blade (bottom-left 47,60 -> top-right 64,51)
    for step in range(10):
        bx = 53 + step
        by = 57 - (step * 6) // 9
        cv.p(bx, by, C("white", 6))
        cv.p(bx + 1, by, C("glass", 6))
        cv.p(bx, by + 1, C("steel", 5))
    # Sword golden crossguard & pommel at bottom-left (48..53, 56..60)
    cv.line(49, 56, 53, 59, C("orange", 5))
    cv.line(48, 60, 50, 58, C("cha", 6))
    cv.p(48, 60, C("orange", 5))

    # 2) Crossed Heavy Rune War-Hammer (haft bottom-right 63,60 -> hammerhead top-left 46..54, 51..55)
    for step in range(9):
        hx = 63 - step
        hy = 60 - (step * 6) // 8
        cv.p(hx, hy, C("cha", 6))
        cv.p(hx - 1, hy, C("orange", 4))
    # Massive beveled titanium hammerhead with glowing cyan rune core (x=46..54, y=51..55)
    cv.rect(46, 51, 54, 55, C("steel", 5))
    cv.hline(47, 53, 51, C("white", 6))
    cv.vline(46, 51, 55, C("orange", 5))
    cv.vline(54, 51, 55, C("orange", 4))
    # Glowing cyan rune sigil pip on hammerhead face
    cv.rect(49, 52, 51, 54, C("teal", 5))
    cv.p(50, 53, C("white", 6))
    # Tiny golden forge sparks
    cv.p(56, 52, C("orange", 5))
    cv.p(59, 59, C("glass", 6))

    # ------------------------------------------------------------------
    # D. 1F Glowing Rune Weapon Window, Blast-Door Entrance & Mana Furnace (y=64..93)
    # ------------------------------------------------------------------
    # Left Showcase Window: Glowing Cyan Rune Greatsword + Armor Stand (x=12..38, y=66..86)
    cv.rect(12, 66, 38, 86, C("ibushi", 0))
    cv.frame(13, 67, 37, 85, C("steel", 5))
    cv.rect(14, 68, 36, 84, C("navy", 0))
    cv.hline(14, 36, 68, C("orange", 5))
    # Glowing vertical Cyan Rune Greatsword on golden stand (x=17..23)
    cv.vline(20, 70, 80, C("white", 6))
    cv.vline(21, 71, 80, C("glass", 6))
    cv.vline(19, 72, 79, C("teal", 4))
    cv.hline(18, 22, 80, C("orange", 5))
    cv.vline(20, 81, 83, C("cha", 6))
    cv.hline(17, 23, 83, C("orange", 4))
    # Titanium chestplate & rune shield on stand (x=26..34)
    cv.rect(26, 73, 30, 80, C("steel", 5))
    cv.hline(26, 30, 73, C("white", 6))
    cv.vline(28, 74, 78, C("glass", 6))
    cv.rect(31, 75, 35, 81, C("orange", 5))
    cv.rect(32, 76, 34, 80, C("blue", 3))
    cv.p(33, 78, C("white", 6))
    cv.hline(14, 36, 84, C("red", 2))

    # Centered Reinforced Workshop Entrance + Glowing Mana Conduits (x=41..70, y=64..93)
    cv.rect(40, 64, 71, 67, C("ibushi", 0))
    cv.hline(41, 70, 65, C("orange", 5))
    cv.hline(41, 70, 66, C("steel", 5))
    # Flanking blue-mana power conduit pillars (x=42..45 & x=66..69)
    for cx_p in (42, 66):
        cv.rect(cx_p, 68, cx_p + 3, 88, C("ibushi", 0))
        cv.vline(cx_p + 1, 69, 85, C("glass", 6))
        cv.vline(cx_p + 2, 69, 85, C("blue", 4))
        for ry in (72, 77, 82):
            cv.hline(cx_p + 1, cx_p + 2, ry, C("orange", 5))

    # Heavy double titanium-and-amber-glass blast doors (x=46..65, y=68..88)
    cv.rect(46, 68, 65, 88, C("ibushi", 0))
    for dx0, dx1 in ((47, 55), (56, 64)):
        cv.rect(dx0, 69, dx1, 87, C("steel", 3))
        cv.frame(dx0, 69, dx1, 87, C("steel", 5))
        # Glowing cyan-amber reinforced vision viewport
        cv.rect(dx0 + 2, 71, dx1 - 2, 78, C("orange", 4))
        cv.rect(dx0 + 3, 72, dx1 - 3, 77, C("orange", 5))
        cv.p(dx0 + 3, 72, C("white", 6))
        # Lower diamond-plate kick panel
        cv.rect(dx0 + 2, 81, dx1 - 2, 85, C("ibushi", 2))
    cv.vline(55, 68, 88, C("ibushi", 0))
    cv.vline(53, 79, 83, C("orange", 5))
    cv.vline(57, 79, 83, C("orange", 5))

    # Steel diamond-plate threshold ramp (x=39..72, y=89..93)
    cv.rect(39, 89, 72, 93, C("ibushi", 0))
    cv.hline(40, 71, 90, C("steel", 6))
    cv.hline(40, 71, 91, C("steel", 4))
    cv.hline(41, 70, 92, C("ibushi", 2))

    # Right Mana-Forge Furnace & Anvil Window (x=73..99, y=66..86)
    cv.rect(73, 66, 99, 86, C("ibushi", 0))
    cv.frame(74, 67, 98, 85, C("steel", 5))
    cv.rect(75, 68, 97, 84, C("kuro", 0))
    # Roaring Blue-Mana Crucible Furnace inside left half of window (x=77..86, y=71..83)
    cv.rect(76, 70, 87, 84, C("ibushi", 2))
    cv.rect(78, 73, 85, 82, C("blue", 4))
    cv.rect(79, 75, 84, 81, C("glass", 6))
    cv.rect(80, 77, 83, 80, C("white", 6))
    # Heavy Steel Anvil silhouette + hot rune ingot on right half (x=89..96)
    cv.hline(89, 95, 79, C("steel", 6))
    cv.rect(90, 80, 94, 83, C("steel", 4))
    cv.hline(90, 93, 78, C("orange", 5))  # Glowing heated blade on anvil!
    # Exterior riveted ore/ingot crate at bottom-right (x=96..105, y=83..92)
    cv.rect(96, 83, 105, 92, C("wood", 0))
    cv.rect(97, 84, 104, 91, C("wood", 4))
    cv.frame(97, 84, 104, 91, C("steel", 5))
    cv.line(98, 85, 103, 90, C("wood", 2))
    cv.p(98, 85, C("orange", 5))
    cv.p(103, 85, C("orange", 5))

    # ------------------------------------------------------------------
    # E. True 3/4 Reinforced Titanium Roof + Twin Blue-Mana Exhaust Stacks (y=2..36, 37.4%)
    # ------------------------------------------------------------------
    cv.darken_rect(6, 36, 105, 37, steps=2)
    # Bold bronze-and-steel overhanging cornice girder (x=3..108, y=33..36)
    cv.rect(3, 33, 108, 36, C("ibushi", 0))
    cv.hline(4, 107, 34, C("orange", 5))
    cv.hline(4, 107, 35, C("steel", 4))

    # Heavy riveted parapet walls (x=5..106, y=9..33)
    cv.rect(5, 9, 106, 33, C("ibushi", 0))
    cv.rect(6, 10, 105, 12, C("steel", 5))
    cv.hline(6, 105, 10, C("white", 5))
    cv.rect(6, 10, 8, 32, C("steel", 5))
    cv.rect(103, 10, 105, 32, C("steel", 3))

    # Recessed industrial roof deck (x=9..102, y=13..32)
    draw_tarmac_roof_deck(cv, 9, 13, 102, 32, seed=53)

    # Twin Armored Blue-Mana Exhaust Stacks (x=13..24 & x=27..38, y=2..29)
    for sx0, top_y in ((13, 2), (27, 5)):
        sx1 = sx0 + 11
        cv.rect(sx0 + 2, 28, sx1 + 2, 30, C("kuro", 0))  # Stack shadow on roof
        # Flared base collar on roof deck
        cv.rect(sx0 - 1, 25, sx1 + 1, 28, C("ibushi", 0))
        cv.hline(sx0, sx1, 26, C("steel", 5))
        cv.hline(sx0, sx1, 27, C("ibushi", 3))
        # Cylindrical titanium stack shaft
        cv.rect(sx0, top_y + 3, sx1, 25, C("ibushi", 0))
        for y in range(top_y + 4, 25):
            for x in range(sx0 + 1, sx1):
                pos = x - sx0
                if y in (top_y + 8, top_y + 14):
                    # Copper/gold heat-shield bands
                    cv.p(x, y, C("orange", 5 if pos <= 4 else 4))
                elif pos <= 2:
                    cv.p(x, y, C("steel", 4))
                elif pos <= 5:
                    cv.p(x, y, C("white", 5 if pos == 3 else 4))
                elif pos <= 8:
                    cv.p(x, y, C("ibushi", 4))
                else:
                    cv.p(x, y, C("ibushi", 2))
        # Glowing Blue-Mana Plasma Crown & Exhaust Rim (y=top_y..top_y+4) with crisp ramp[0] contour
        cv.rect(sx0 - 1, top_y + 2, sx1 + 1, top_y + 4, C("ibushi", 0))
        cv.rect(sx0 + 1, top_y, sx1 - 1, top_y + 2, C("glass", 1))
        cv.hline(sx0, sx1, top_y + 3, C("steel", 6))
        cv.hline(sx0 + 1, sx1 - 1, top_y + 2, C("glass", 6))
        cv.hline(sx0 + 2, sx1 - 2, top_y + 1, C("teal", 5))
        cv.hline(sx0 + 3, sx1 - 3, top_y + 1, C("white", 6))

    # Central Rooftop Mana-Arc Cooling Manifold Skylight (x=43..72, y=14..30)
    cv.rect(44, 29, 74, 31, C("kuro", 0))
    cv.rect(43, 14, 72, 29, C("ibushi", 0))
    cv.frame(44, 15, 71, 28, C("steel", 5))
    for cx_m in (46, 55, 64):
        cv.rect(cx_m, 17, cx_m + 6, 26, C("blue", 2))
        cv.hline(cx_m, cx_m + 6, 18, C("glass", 6))
        cv.hline(cx_m, cx_m + 6, 21, C("orange", 5))
        cv.hline(cx_m, cx_m + 6, 24, C("teal", 5))
    cv.hline(43, 72, 30, C("orange", 4))

    # Right Rooftop Heavy Dual Cyclone HVAC Blower (x=77..99, y=15..29)
    draw_hvac_unit(cv, 78, 16, dual=True)

    return cv


# ==============================================================================
# 4. Mana Elixir Alchemy Lab — `hg-f18-bld-elixir-alchemy-lab.png` (112x96px)
# ==============================================================================
def build_elixir_alchemy_lab() -> Canvas:
    """7x6 tiles (112x96px): Sleek white-and-navy bio-tech laboratory with
    rooftop mana-condenser coils + bio-scrubber dome (y=2..35, 37.4% height),
    glowing cyan & emerald potion vats inside panoramic lab windows, and Mode-1
    Potion Flask + Mana Crystal pictogram (`signSlot`: dx=2, dy=3, w=3, h=1 -> x=32..79, y=48..63).
    """
    cv = Canvas(112, 96)

    # ------------------------------------------------------------------
    # A. 2-Tone Contact Shadow & Cleanroom Granite Plinth (y=88..95)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 4, 89, 108, 95, wall_right_cast=(106, 37, 90))
    draw_ground_shadow(cv, 105, 10, 108, 33, wall_right_cast=(107, 10, 33))
    draw_ground_shadow(cv, 37, 91, 74, 95)

    cv.rect(5, 87, 106, 91, C("navy", 0))
    cv.hline(6, 105, 88, C("white", 6))
    cv.hline(6, 105, 89, C("coolwhite", 4))
    cv.hline(6, 105, 90, C("navy", 2))

    # ------------------------------------------------------------------
    # B. Sleek White-and-Navy Bio-Tech Composite Facade & 2F Lab Windows (y=36..87)
    # ------------------------------------------------------------------
    for y in range(36, 88):
        for x in range(6, 106):
            if x in (6, 105):
                cv.p(x, y, C("coolwhite", 0))
            elif y >= 83:
                # Navy cleanroom dado skirt
                cv.p(x, y, C("navy", 2 if y == 83 else 1))
            elif (y - 36) % 8 == 0:
                cv.p(x, y, C("coolwhite", 3))
            else:
                cv.p(x, y, C("white", 6 if x < 68 else 5))

    # Sleek White-and-Navy Outer Structural Fins (x=6..11 & x=100..105)
    for px0 in (6, 100):
        cv.rect(px0, 36, px0 + 5, 88, C("navy", 0))
        cv.rect(px0 + 1, 37, px0 + 4, 87, C("white", 6 if px0 == 6 else 5))
        cv.vline(px0 + (4 if px0 == 6 else 1), 37, 87, C("navy", 3))
        for ly in (42, 69, 78):
            cv.hline(px0 + 1, px0 + 3, ly, C("teal", 5))

    # 2F Cleanroom Bio-Lab Ribbon Windows (y=38..46)
    for wx0, wx1 in ((13, 34), (38, 73), (77, 98)):
        cv.rect(wx0, 38, wx1, 46, C("navy", 0))
        cv.frame(wx0 + 1, 39, wx1 - 1, 45, C("coolwhite", 5))
        for y in range(40, 45):
            for x in range(wx0 + 2, wx1 - 2):
                if (x - wx0) % 7 == 0:
                    cv.p(x, y, C("navy", 2))
                elif y == 40:
                    cv.p(x, y, C("white", 6))
                else:
                    cv.p(x, y, C("teal", 4 if (x // 4) % 2 == 0 else 2) if y >= 42 else C("glass", 4))

    # ------------------------------------------------------------------
    # C. Mode-1 Pictogram Fascia (`signSlot`: dx=2, dy=3, w=3, h=1 -> x=32..79, y=48..63)
    #    Potion Flask + Faceted Mana Crystal — ZERO Hangul/English!
    # ------------------------------------------------------------------
    cv.rect(5, 48, 106, 63, C("navy", 0))
    cv.hline(6, 105, 48, C("white", 6))
    cv.hline(6, 105, 63, C("navy", 3))

    # Flanking sleek navy-and-emerald bio-sensor pods outside signSlot (x=8..29 & x=82..103)
    for px0, px1 in ((8, 29), (82, 103)):
        cv.rect(px0, 50, px1, 61, C("navy", 1))
        cv.frame(px0, 50, px1, 61, C("coolwhite", 4))
        cv.hline(px0 + 3, px1 - 3, 54, C("teal", 5))
        cv.hline(px0 + 5, px1 - 5, 57, C("glass", 6))
        cv.p((px0 + px1) // 2, 54, C("white", 6))

    # Strict `signSlot` Box (x=32..79, y=48..63): Platinum-White & Cyan-Trimmed Navy Plate
    cv.rect(32, 48, 79, 63, C("navy", 0))
    cv.frame(32, 49, 79, 62, C("white", 6))
    cv.frame(33, 50, 78, 61, C("teal", 4))
    for y in range(51, 61):
        for x in range(34, 78):
            cv.p(x, y, C("navy", 1 if (x + y) % 3 == 0 else 0))
    for rx, ry in ((35, 52), (76, 52), (35, 59), (76, 59)):
        cv.p(rx, ry, C("glass", 6))

    # LEFT PICTOGRAM (x=42..54, y=51..60): Round-Bottom Alchemical Potion Flask
    fcx, fcy = 48.0, 56.8
    # Stopper & glass neck (x=46..50, y=51..53)
    cv.hline(47, 49, 51, C("orange", 5))  # Golden alchemical cork
    cv.hline(46, 50, 52, C("white", 6))   # Flared glass lip
    cv.rect(47, 53, 49, 53, C("glass", 5))
    # Round glass bulb half-filled with glowing emerald-cyan elixir (r=3.6)
    for y in range(53, 61):
        for x in range(44, 53):
            d = math.hypot(x - fcx, y - fcy)
            if d <= 3.7:
                if d >= 2.8:
                    cv.p(x, y, C("white", 6 if x <= 48 else 4))
                elif y <= 56:
                    cv.p(x, y, C("white", 6) if y == 56 else C("navy", 2))
                else:
                    if x == 47 and y == 58:
                        cv.p(x, y, C("white", 6))
                    else:
                        cv.p(x, y, C("foliage", 6 if x <= 48 else 5))

    # Center starlight mote divider (x=57, y=54..56)
    cv.p(57, 55, C("white", 6))
    cv.p(57, 54, C("glass", 5))
    cv.p(57, 56, C("teal", 5))

    # RIGHT PICTOGRAM (x=60..73, y=51..60): Faceted Mana Crystal Cluster
    for y in range(51, 61):
        half = 3 if 54 <= y <= 58 else (2 if y in (53, 59) else 1)
        for x in range(66 - half, 66 + half + 1):
            if x == 66 - half:
                cv.p(x, y, C("white", 6))
            elif x <= 66:
                cv.p(x, y, C("glass", 6 if y < 56 else 5))
            else:
                cv.p(x, y, C("blue", 4 if y < 56 else 3))
    # Secondary angled emerald-pink mana shard sprouting on left/right (x=60..63 & 69..72)
    cv.line(60, 56, 63, 59, C("teal", 5))
    cv.line(61, 56, 63, 58, C("white", 6))
    cv.line(72, 55, 69, 59, C("pink", 4))
    cv.p(72, 55, C("pink", 5))
    cv.p(71, 52, C("glass", 6))

    # ------------------------------------------------------------------
    # D. 1F Panoramic Lab Windows (Glowing Cyan/Emerald Vats) & Airlock Door (y=64..93)
    # ------------------------------------------------------------------
    # Left Panoramic Lab Window: Twin Glowing Cyan & Emerald Bioreactor Vats (x=12..38, y=66..85)
    cv.rect(12, 66, 38, 85, C("navy", 0))
    cv.frame(13, 67, 37, 84, C("coolwhite", 5))
    cv.rect(14, 68, 36, 83, C("ink", 0))
    cv.hline(14, 36, 69, C("steel", 5))  # Overhead sterile manifold pipe
    # Vat 1 (x=16..23): Glowing Cyan Mana-Elixir Vat
    # Vat 2 (x=26..33): Glowing Emerald Bio-Elixir Vat
    for vx0, ramp_liq in ((16, "glass"), (26, "foliage")):
        vx1 = vx0 + 7
        # Stainless top & bottom end-caps
        cv.rect(vx0, 70, vx1, 71, C("white", 6))
        cv.rect(vx0, 81, vx1, 83, C("steel", 5))
        cv.vline((vx0 + vx1) // 2, 68, 70, C("steel", 4))
        # Luminous cylindrical elixir column with bubbles
        for y in range(72, 81):
            for x in range(vx0, vx1 + 1):
                if x in (vx0, vx1):
                    cv.p(x, y, C(ramp_liq, 3))
                elif x == vx0 + 1:
                    cv.p(x, y, C("white", 6))
                elif (x + y * 2) % 7 == 0:
                    cv.p(x, y, C("white", 6))
                else:
                    cv.p(x, y, C(ramp_liq, 6 if x <= vx0 + 4 else 4))

    # Centered Bio-Tech Cleanroom Sliding Glass Airlock Entrance (x=41..70, y=64..93)
    cv.rect(40, 64, 71, 68, C("navy", 0))
    cv.hline(41, 70, 65, C("white", 6))
    cv.hline(41, 70, 66, C("navy", 3))
    cv.hline(44, 67, 67, C("glass", 6))  # Cyan sterile air-curtain strip!

    # Sleek white door jambs with emerald status strips (x=42..45 & x=66..69)
    for jx in (42, 66):
        cv.rect(jx, 68, jx + 3, 88, C("coolwhite", 0))
        cv.rect(jx + 1, 69, jx + 2, 87, C("white", 6))
        cv.vline(jx + (2 if jx == 42 else 1), 72, 82, C("teal", 5))

    # Double automatic sterile glass airlock doors (x=46..65, y=68..88)
    cv.rect(46, 68, 65, 88, C("navy", 0))
    for dx0, dx1 in ((47, 55), (56, 64)):
        cv.frame(dx0, 69, dx1, 87, C("white", 6))
        for y in range(70, 87):
            for x in range(dx0 + 1, dx1):
                if (x - dx0) + (y - 70) in (3, 4) and y < 78:
                    cv.p(x, y, C("white", 6))
                elif y < 81:
                    cv.p(x, y, C("teal", 4 if y < 75 else 3))
                else:
                    cv.p(x, y, C("coolwhite", 5))
    cv.vline(55, 68, 88, C("navy", 0))
    cv.vline(53, 76, 81, C("white", 6))
    cv.vline(57, 76, 81, C("white", 6))

    # Clean white granite airlock steps (x=39..72, y=89..93)
    cv.rect(39, 89, 72, 93, C("navy", 0))
    cv.hline(40, 71, 90, C("white", 6))
    cv.hline(40, 71, 91, C("coolwhite", 4))
    cv.hline(41, 70, 92, C("glass", 5))

    # Right Panoramic Lab Window: Large Emerald Vat + Colorful Elixir Rack (x=73..99, y=66..85)
    cv.rect(73, 66, 99, 85, C("navy", 0))
    cv.frame(74, 67, 98, 84, C("coolwhite", 5))
    cv.rect(75, 68, 97, 83, C("ink", 0))
    cv.hline(75, 97, 69, C("steel", 5))
    # Left half: Tall Glowing Teal-Emerald Distillery Vat (x=76..83)
    cv.rect(76, 70, 83, 71, C("white", 6))
    cv.rect(76, 81, 83, 83, C("steel", 5))
    for y in range(72, 81):
        for x in range(76, 84):
            cv.p(x, y, C("white", 6) if x == 77 else C("teal", 5 if x < 81 else 3))
    # Right half: 2-Shelf Elixir Apothecary Rack with Ruby/Gold/Cyan Potion Vials (x=85..96)
    cv.hline(85, 96, 76, C("coolwhite", 5))
    cv.hline(85, 96, 82, C("coolwhite", 5))
    for bx, b_ramp in ((86, "red"), (90, "orange"), (94, "glass")):
        # Upper row vials
        cv.p(bx, 72, C("white", 6))
        cv.rect(bx, 73, bx + 1, 75, C(b_ramp, 5 if b_ramp != "red" else 4))
        # Lower row vials
        cv.p(bx, 78, C("white", 6))
        cv.rect(bx, 79, bx + 1, 81, C("foliage" if b_ramp == "red" else b_ramp, 5))

    # ------------------------------------------------------------------
    # E. True 3/4 White-and-Navy Roof + Mana-Condenser Coils (y=2..36, 37.4% height)
    # ------------------------------------------------------------------
    cv.darken_rect(6, 36, 105, 37, steps=1)
    # Sleek chamfered white-and-cyan overhanging cornice (x=3..108, y=33..36)
    cv.rect(3, 33, 108, 36, C("navy", 0))
    cv.hline(4, 107, 34, C("white", 6))
    cv.hline(4, 107, 35, C("glass", 6))

    # White-and-navy rooftop parapet walls (x=5..106, y=9..33)
    cv.rect(5, 9, 106, 33, C("navy", 0))
    cv.rect(6, 10, 105, 12, C("white", 6))
    cv.hline(6, 105, 12, C("navy", 3))
    cv.rect(6, 10, 8, 32, C("white", 6))
    cv.rect(103, 10, 105, 32, C("coolwhite", 4))

    # Recessed cleanroom tile roof deck (x=9..102, y=13..32)
    for y in range(13, 33):
        for x in range(9, 103):
            if y == 13:
                cv.p(x, y, C("tile", 0))
            elif (x - 9) % 8 == 0 or (y - 13) % 6 == 0:
                cv.p(x, y, C("tile", 2))
            else:
                cv.p(x, y, C("tile", 3 if (x + y) % 5 != 0 else 4))

    # Overhead Insulated Silver Mana Conduit Pipe Linking Both Coils to Central Hub (y=22..24)
    cv.rect(24, 22, 87, 24, C("navy", 0))
    cv.hline(25, 86, 23, C("white", 6))

    # Central Cleanroom Bio-Scrubber Dome Hub (x=41..70, y=12..30)
    cv.rect(42, 29, 72, 31, C("kuro", 0))
    cv.rect(41, 18, 70, 29, C("navy", 0))
    cv.rect(42, 19, 69, 28, C("white", 5))
    cv.hline(42, 69, 20, C("navy", 3))
    # Elliptical glowing emerald-cyan bio-dome atop central hub (cx=55.5, cy=19, rx=11, ry=6.5)
    for y in range(12, 22):
        for x in range(44, 68):
            d = ((x - 55.5) / 11.0) ** 2 + ((y - 19.0) / 6.8) ** 2
            if d <= 1.0:
                if d >= 0.72:
                    cv.p(x, y, C("navy", 1))
                elif d >= 0.42:
                    cv.p(x, y, C("teal", 5 if x < 56 else 4))
                else:
                    cv.p(x, y, C("white", 6 if (x <= 55 and y <= 16) else 5))

    # Twin Rooftop Glowing Mana-Condenser Coils (Left x=13..31, Right x=80..98, y=2..30)
    for cx_base, is_emerald in ((22, False), (89, True)):
        x0, x1 = cx_base - 7, cx_base + 7
        cv.rect(x0 + 1, 28, x1 + 2, 30, C("kuro", 0))
        # Octagonal navy-and-white condenser pedestal (y=25..29)
        cv.rect(x0, 25, x1, 29, C("navy", 0))
        cv.hline(x0 + 1, x1 - 1, 26, C("white", 6))
        cv.hline(x0 + 1, x1 - 1, 27, C("navy", 3))
        # Helical Glowing Mana-Condenser Coil Tower (x=cx-5..cx+5, y=5..25)
        for y in range(5, 25):
            is_ring = (y % 4) in (0, 1)
            rx = 5 if is_ring else 4
            for x in range(cx_base - rx, cx_base + rx + 1):
                if abs(x - cx_base) == rx:
                    cv.p(x, y, C("navy", 0))
                elif is_ring:
                    # Brushed platinum-white toroidal superconducting coil ring
                    cv.p(x, y, C("white", 6 if x <= cx_base else 4))
                else:
                    # Intense glowing cyan / emerald mana plasma core inside glass tube!
                    if abs(x - cx_base) <= 1:
                        cv.p(x, y, C("white", 6))
                    elif is_emerald:
                        cv.p(x, y, C("foliage", 6 if x < cx_base else 4))
                    else:
                        cv.p(x, y, C("glass", 6 if x < cx_base else 4))
        # Top discharge electrode sphere (y=2..6) with crisp navy[0] contour
        cv.rect(cx_base - 3, 2, cx_base + 3, 5, C("navy", 0))
        cv.rect(cx_base - 2, 3, cx_base + 2, 5, C("white", 6))
        cv.hline(cx_base - 1, cx_base + 1, 3, C("teal" if is_emerald else "glass", 5))

    return cv


# ==============================================================================
# Metadata (`meta_v19.json`) & CLI Runner
# ==============================================================================
METADATA_V19 = [
    {
        "id": "hg-f18-bld-hunter-academy",
        "name": "국립 헌터 아카데미 본관",
        "type": "building",
        "w": 8,
        "h": 7,
        "signSlot": {"dx": 2, "dy": 4, "w": 4, "h": 1},
        "tags": [
            "hunter-gate",
            "building",
            "academy",
            "hunter",
            "skylight",
            "curtain-wall",
            "modern-fantasy",
        ],
        "description": "아치형 스카이라이트 아트리움 옥상과 화강석·브러시드 스틸 커튼월 입면, 훈련 엠블럼 배너 및 방패·쌍성 픽토그램 현판을 갖춘 국립 헌터 아카데미 본관",
    },
    {
        "id": "hg-f18-bld-relic-auction-house",
        "name": "국제 성유물 경매장",
        "type": "building",
        "w": 8,
        "h": 7,
        "signSlot": {"dx": 2, "dy": 4, "w": 4, "h": 1},
        "tags": [
            "hunter-gate",
            "building",
            "auction",
            "relic",
            "dome",
            "neoclassical",
            "velvet-rope",
        ],
        "description": "황금 리브 다크글라스 중앙 돔과 신고전주의 석조 열주, 진홍 벨벳 로프·성유물 진열창, 황금 경매봉·청색 마석 픽토그램 현판이 있는 국제 성유물 경매장",
    },
    {
        "id": "hg-f18-bld-rune-forge-workshop",
        "name": "룬 마공 단조 공방",
        "type": "building",
        "w": 7,
        "h": 6,
        "signSlot": {"dx": 2, "dy": 3, "w": 3, "h": 1},
        "tags": [
            "hunter-gate",
            "building",
            "forge",
            "rune",
            "workshop",
            "titanium",
            "smith",
        ],
        "description": "청색 마나 배기 연돌이 솟은 강화 티타늄 장갑 옥상과 빛나는 룬 병기 쇼윈도·마나 화덕, 룬 해머·교차 검 픽토그램 현판을 갖춘 룬 마공 단조 공방",
    },
    {
        "id": "hg-f18-bld-elixir-alchemy-lab",
        "name": "마력 엘릭서 연금 연구소",
        "type": "building",
        "w": 7,
        "h": 6,
        "signSlot": {"dx": 2, "dy": 3, "w": 3, "h": 1},
        "tags": [
            "hunter-gate",
            "building",
            "alchemy",
            "elixir",
            "laboratory",
            "bio-tech",
            "mana-coil",
        ],
        "description": "옥상 쌍둥이 마나 응축 코일과 화이트·네이비 바이오테크 클린룸 외벽, 시안·에메랄드 포션 배양조 창문 및 포션 플라스크·크리스탈 픽토그램 현판의 연금 연구소",
    },
]

BUILDERS = [
    ("hg-f18-bld-hunter-academy.png", build_hunter_academy, (128, 112)),
    ("hg-f18-bld-relic-auction-house.png", build_relic_auction_house, (128, 112)),
    ("hg-f18-bld-rune-forge-workshop.png", build_rune_forge_workshop, (112, 96)),
    ("hg-f18-bld-elixir-alchemy-lab.png", build_elixir_alchemy_lab, (112, 96)),
]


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
        help="Destination path for meta_v19.json",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_v19_hunter_bld_a_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged_files: list[Path] = []
        all_ok = True

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
            )
            stage_path = stage_dir / filename
            cv.save(stage_path)
            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:36s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if not rep.ok:
                all_ok = False
            else:
                staged_files.append(stage_path)

        if not all_ok:
            return 1

        for stage_path in staged_files:
            dest = out_dir / stage_path.name
            shutil.copy2(stage_path, dest)
            if args.preview_4x_dir is not None:
                pdir = args.preview_4x_dir.resolve()
                pdir.mkdir(parents=True, exist_ok=True)
                pdest = pdir / stage_path.name
                if not pdest.name.endswith("-x4.png"):
                    with Image.open(dest) as im:
                        im4 = im.resize(
                            (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                        )
                        im4.save(pdest)

    meta_out: Path = args.meta_out.resolve()
    meta_out.parent.mkdir(parents=True, exist_ok=True)
    meta_out.write_text(
        json.dumps(METADATA_V19, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[META] Wrote {len(METADATA_V19)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
