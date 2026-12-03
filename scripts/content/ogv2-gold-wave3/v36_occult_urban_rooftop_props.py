#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V36) — Occult-Zombie Urban Alley, Rooftop & Schoolyard Props.

Handcrafted 16px-grid 3/4 top-down pixel-art generator strictly locked to
`harness/object-gen-v2/palettes/occult-zombie.json` (`pv=0`, `av=0`, `#000000=0`),
featuring material-native dark contours (`ramp[0]`), top-left directional sunlight,
2-tone opaque ground contact shadows, and pure graphic visual storytelling (ZERO text/letters/numbers).

Generates 12 Occult-Zombie Pieces:
  1. oz-f18-prop-blue-rooftop-tank.png        (3x3 = 48x48, tall_furniture)
  2. oz-f18-prop-rainwater-tarp-collector.png (3x2 = 48x32, low_furniture)
  3. oz-f18-prop-rooftop-planter-garden.png   (3x2 = 48x32, low_furniture)
  4. oz-f18-prop-burning-oil-drum-pair.png    (2x2 = 32x32, low_furniture)
  5. oz-f18-prop-alley-recycling-dumpster.png (3x2 = 48x32, container)
  6. oz-f18-prop-vending-machine-smashed.png  (2x3 = 32x48, tall_furniture)
  7. oz-f18-prop-utility-pole-talisman.png    (2x4 = 32x64, tall_furniture)
  8. oz-f18-prop-payphone-booth-eerie.png     (2x3 = 32x48, tall_furniture)
  9. oz-f18-prop-bus-stop-shelter.png         (4x3 = 64x48, structure)
 10. oz-f18-prop-school-iron-gate.png         (5x3 = 80x48, structure)
 11. oz-f18-prop-school-statue-plinth.png     (2x3 = 32x48, tall_furniture)
 12. oz-f18-prop-soccer-goal-barricade.png    (4x3 = 64x48, structure)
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
DEFAULT_META_PATH = ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "meta_v36.json"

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
    """Pixel-exact RGBA canvas locked to occult-zombie.json palette colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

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

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: Color, under: bool = False
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                d = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
                if d <= 1.0:
                    if under:
                        self.p_under(x, y, c)
                    else:
                        self.p(x, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = []
        for row in self.px:
            flat.extend(row)
        im.putdata(flat)
        im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# Shared Reusable Detail Primitives
# ---------------------------------------------------------------------------


def draw_ground_shadow_rect(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, shift_x: int = 2, shift_y: int = 1
) -> None:
    """Opaque 2-tone bottom-right contact shadow (top-left directional sunlight)."""
    sx0, sy0 = x0 + shift_x, y0 + shift_y
    sx1, sy1 = x1 + shift_x, y1 + shift_y
    for y in range(sy0, sy1 + 1):
        for x in range(sx0, sx1 + 1):
            is_outer = (x == sx1 or y == sy1 or (x == sx0 and y == sy1))
            if (x in (sx0, sx1)) and (y in (sy0, sy1)):
                continue
            cv.p_under(x, y, C("pavement", 0) if is_outer else C("asphalt", 0))


def draw_ground_shadow_ellipse(
    cv: Canvas, cx: float, cy: float, rx: float, ry: float
) -> None:
    cv.ellipse_fill(cx + 1.2, cy + 0.8, rx + 1.0, ry + 0.8, C("pavement", 0), under=True)
    cv.ellipse_fill(cx + 0.6, cy + 0.3, rx, ry, C("asphalt", 0), under=True)


def draw_talisman_strip(
    cv: Canvas, x: int, y: int, h: int = 6, horiz: bool = False
) -> None:
    """Tiny yellow Korean talisman slip with pure geometric cinnabar dots/strokes (ZERO text)."""
    if not horiz:
        for dy in range(h):
            for dx in range(3):
                if dx == 2 and dy == h - 1:
                    cv.p(x + dx, y + dy, C("cha", 4))
                elif dx == 0 and dy == 0:
                    cv.p(x + dx, y + dy, C("yellow", 5))
                else:
                    cv.p(x + dx, y + dy, C("cha", 7 if dx == 0 else 6))
        # Pure geometric zig-zag cinnabar marks (1px dots only, zero letters)
        for dy in range(1, h - 1):
            rx = 1 if dy % 2 == 1 else (0 if dy == 2 else 1)
            cv.p(x + rx, y + dy, C("maple", 4 if dy % 2 else 3))
    else:
        for dx in range(h):
            for dy in range(3):
                cv.p(x + dx, y + dy, C("cha", 7 if dy == 0 else 6))
        for dx in range(1, h - 1, 2):
            cv.p(x + dx, y + 1, C("maple", 4))


def draw_tire_34(cv: Canvas, cx: int, cy: int, rx: float = 5.2, ry: float = 3.5) -> None:
    """3/4 rubber car tire with tread notches and dark rim cavity."""
    for dy in range(int(-ry - 1), int(ry + 2)):
        for dx in range(int(-rx - 1), int(rx + 2)):
            d = math.hypot(dx / rx, (dy - 0.2) / ry)
            if d > 1.04:
                continue
            x, y = cx + dx, cy + dy
            hole = math.hypot(dx / (rx * 0.42), (dy - 0.1) / (ry * 0.40))
            if hole < 0.95:
                cv.p(x, y, C("ink", 0) if dy <= 0 else C("steel", 1))
            elif d > 0.83:
                cv.p(x, y, C("kuro", 0) if (dy >= 1 or dx >= 2) else C("asphalt", 0))
            else:
                tread = (dx + dy) % 2 == 0
                if dy <= -1 and dx <= 1:
                    cv.p(x, y, C("asphalt", 4 if tread else 3))
                elif dy <= 1:
                    cv.p(x, y, C("asphalt", 3 if tread else 2))
                else:
                    cv.p(x, y, C("asphalt", 1 if tread else 0))


def draw_sandbag(cv: Canvas, cx: int, cy: int, w: int = 10, h: int = 5, seed: int = 3) -> None:
    x0 = cx - w // 2
    x1 = x0 + w - 1
    y0 = cy - h // 2
    y1 = y0 + h - 1
    for y in range(y0, y1 + 1):
        ry = (y - y0) / max(1, h - 1)
        inset = 1 if y in (y0, y1) else 0
        for x in range(x0 + inset, x1 - inset + 1):
            edge = x in (x0 + inset, x1 - inset) or y in (y0, y1)
            if edge:
                cv.p(x, y, C("soil", 0 if (y == y1 or x == x1 - inset) else 1))
            else:
                n = _hnoise(x, y, seed) % 4
                if ry < 0.42:
                    cv.p(x, y, C("yellow", 4 if (x <= cx and n != 0) else 3))
                elif ry < 0.75:
                    cv.p(x, y, C("yellow", 3 if n > 1 else 2))
                else:
                    cv.p(x, y, C("soil", 2 if x < cx else 1))


# ---------------------------------------------------------------------------
# 1. oz-f18-prop-blue-rooftop-tank (3x3 = 48x48, tall_furniture)
# ---------------------------------------------------------------------------


def build_blue_rooftop_tank() -> Canvas:
    """Iconic Korean round/octagonal blue PE/FRP rooftop water tank on steel frame."""
    cv = Canvas(48, 48)

    # 2-tone ground shadow under steel stand & pipework
    draw_ground_shadow_rect(cv, 6, 36, 40, 44, shift_x=2, shift_y=2)
    draw_ground_shadow_ellipse(cv, 22.5, 39.5, 16.5, 5.5)

    # 4 concrete footing pads under frame legs (back-left, back-right, front-left, front-right)
    def pad(px0: int, py0: int) -> None:
        cv.rect(px0, py0, px0 + 5, py0 + 3, C("concrete", 0))
        cv.hline(px0 + 1, px0 + 4, py0 + 1, C("concrete", 5))
        cv.hline(px0 + 1, px0 + 4, py0 + 2, C("concrete", 2))

    pad(9, 36)
    pad(30, 36)

    # Rear steel angle-iron legs & cross-braces
    cv.vline(11, 31, 37, C("steel", 1))
    cv.vline(12, 31, 37, C("steel", 3))
    cv.vline(32, 31, 37, C("steel", 0))
    cv.vline(33, 31, 37, C("steel", 2))
    cv.line(12, 33, 32, 37, C("steel", 1))
    cv.line(12, 37, 32, 33, C("steel", 2))

    # Front concrete pads (drawn before front legs, then legs land on them)
    pad(7, 42)
    pad(32, 42)

    # Steel angle-iron cradle deck (3/4 frame platform y=33..39)
    # Back rail
    cv.hline(9, 35, 33, C("steel", 2))
    # Side rails angling forward
    cv.line(7, 36, 10, 33, C("steel", 4))
    cv.line(37, 36, 34, 33, C("steel", 2))
    # Front horizontal L-beam
    cv.rect(7, 36, 37, 38, C("steel", 0))
    cv.hline(8, 36, 36, C("steel", 5))
    cv.hline(8, 36, 37, C("steel", 3))
    # Bolt rivets along front angle-iron
    for bx in (10, 16, 22, 28, 34):
        cv.p(bx, 37, C("steel", 6))

    # Front vertical steel legs + diagonal X-gussets
    for lx, lit in ((8, True), (34, False)):
        cv.rect(lx, 36, lx + 2, 43, C("steel", 0))
        cv.vline(lx + 1, 37, 42, C("steel", 5 if lit else 3))
    # Central support leg & front X-bracing
    cv.line(10, 38, 21, 42, C("steel", 3))
    cv.line(23, 42, 34, 38, C("steel", 2))
    cv.hline(10, 34, 41, C("steel", 1))
    cv.hline(10, 34, 40, C("steel", 3))

    # Cylindrical / Octagonal Blue PE/FRP Tank Body (cx=22, x=7..37, y=9..35)
    cx = 22.0
    rx = 15.0
    # Lower rounded tank bottom seating into steel cradle (y=29..35)
    for y in range(12, 36):
        # Slight dome taper at top (y=12..15) and bottom (y=33..35)
        row_rx = rx
        if y < 15:
            row_rx = rx - (15 - y) * 0.65
        elif y > 33:
            row_rx = rx - (y - 33) * 1.1

        # Iconic Korean FRP/PE horizontal reinforcing rib rings!
        is_rib_hi = y in (18, 24, 30)
        is_rib_lo = y in (19, 25, 31)
        out_dx = 0.6 if (is_rib_hi or is_rib_lo) else 0.0
        eff_rx = row_rx + out_dx

        x_left = int(round(cx - eff_rx))
        x_right = int(round(cx + eff_rx))
        for x in range(x_left, x_right + 1):
            nx = (x - cx) / max(1.0, eff_rx)  # -1.0 .. +1.0
            is_border = (x == x_left or x == x_right or y == 35)
            if is_border:
                cv.p(x, y, C("navy", 0) if nx > 0.1 else C("blue", 0))
                continue

            # Octagonal facet + cylindrical shading (light from top-left nx ~ -0.45)
            # Subtle mold-seam facet lines at nx ~ -0.48 and +0.42
            is_seam = abs(nx + 0.48) < 0.045 or abs(nx - 0.42) < 0.045
            n = _hnoise(x, y, 36) % 6

            if nx < -0.72:
                idx = 2 if n > 1 else 1
                ramp = "blue"
            elif nx < -0.28:
                # Sunlit left-front facet!
                idx = 5 if (nx > -0.52 and (is_rib_hi or n > 3)) else 4
                ramp = "blue"
            elif nx < 0.22:
                idx = 4 if is_rib_hi else (3 if n > 0 else 2)
                ramp = "blue"
            elif nx < 0.65:
                idx = 2 if not is_rib_lo else 1
                ramp = "blue"
            else:
                idx = 1 if not is_rib_lo else 0
                ramp = "navy" if nx > 0.82 else "blue"

            if is_rib_hi and idx < 5 and ramp == "blue":
                idx = min(5, idx + 1)
            elif is_rib_lo:
                idx = max(1, idx - 1)
            if is_seam and not is_rib_hi:
                idx = max(1, idx - 1)

            cv.p(x, y, C(ramp, idx))

    # 3/4 Top Crown & Octagonal Domed Shoulder (cx=22, cy=11, rx=14.2, ry=6.2 -> y=4..17)
    for y in range(4, 18):
        for x in range(7, 38):
            dx = (x - cx) / 14.4
            dy = (y - 10.8) / 5.8
            d = math.hypot(dx, dy)
            if d > 1.02:
                continue
            if d > 0.90:
                # Outer rim / top shoulder bevel
                if dy < 0:
                    cv.p(x, y, C("blue", 0 if d > 0.96 else 5))
                else:
                    cv.p(x, y, C("blue", 5 if dx < 0.2 else 3))
            else:
                # Sunlit 3/4 top deck with radial FRP reinforcement ribs
                angle_rib = (
                    abs(dx) < 0.06
                    or abs(dy) < 0.09
                    or abs( abs(dx) - abs(dy) * 1.05 ) < 0.07
                )
                light = -dx * 0.55 - dy * 0.65
                if light > 0.18:
                    tone = 5
                elif light > -0.20:
                    tone = 4
                else:
                    tone = 3
                if angle_rib and d > 0.35:
                    tone = min(5, tone + 1) if light >= -0.1 else max(2, tone - 1)
                cv.p(x, y, C("blue", tone))

    # Raised central inspection manhole hatch on top (cx=21, cy=9, rx=4.6, ry=2.6)
    for y in range(6, 13):
        for x in range(16, 27):
            d = math.hypot((x - 21.0) / 4.8, (y - 9.2) / 2.6)
            if d <= 1.05:
                if d > 0.80:
                    cv.p(x, y, C("navy", 0) if y >= 9 else C("kuro", 1))
                else:
                    # Domed dark-navy/black PE hatch lid with sunlit highlight
                    top_d = math.hypot((x - 20.3) / 3.2, (y - 8.5) / 1.7)
                    cv.p(x, y, C("kuro", 4 if top_d < 0.55 else (3 if y < 9 else 2)))
    # Hatch hinge & brass padlock clasp on front of manhole
    cv.rect(20, 11, 22, 12, C("steel", 4))
    cv.p(21, 12, C("cha", 6))

    # Top-right gooseneck air vent pipe (x=29..33, y=3..9)
    cv.vline(30, 4, 9, C("steel", 5))
    cv.vline(31, 4, 9, C("steel", 2))
    cv.hline(30, 33, 3, C("steel", 5))
    cv.hline(30, 33, 4, C("steel", 2))
    cv.p(33, 5, C("steel", 0))

    # Clear vertical water-level sight tube on front-left of tank (x=13..14, y=17..32)
    cv.vline(13, 17, 32, C("steel", 1))
    for y in range(18, 32):
        # Water meniscus halfway at y=23
        cv.p(14, y, C("glass", 6 if y < 23 else 4))
        if y in (17, 25, 32):
            cv.rect(13, y, 15, y, C("steel", 4))

    # Right-side PVC supply & discharge pipes + red gate valve + blue freeze-wrap (x=36..44, y=15..44)
    # Upper inlet elbow entering tank shoulder
    cv.hline(35, 40, 16, C("coolwhite", 4))
    cv.hline(35, 40, 17, C("coolwhite", 2))
    cv.hline(35, 39, 18, C("coolwhite", 0))
    # Vertical insulated riser pipe (x=39..41, y=16..44)
    for y in range(16, 45):
        is_band = y % 5 == 0
        cv.p(39, y, C("coolwhite", 0) if not is_band else C("steel", 1))
        # Grey foam freeze insulation wrap on lower half (y>=26)
        if y >= 26:
            cv.p(40, y, C("teal", 4 if not is_band else 2))
            cv.p(41, y, C("teal", 2 if not is_band else 1))
            cv.p(42, y, C("teal", 0))
        else:
            cv.p(40, y, C("coolwhite", 4 if not is_band else 5))
            cv.p(41, y, C("coolwhite", 2))
            cv.p(42, y, C("coolwhite", 0))

    # Lower discharge branch pipe from tank bottom (x=35..40, y=31..33) + Red Gate Valve Wheel!
    cv.hline(35, 40, 31, C("coolwhite", 4))
    cv.hline(35, 40, 32, C("coolwhite", 1))
    # Red circular valve handwheel at (38, 29..32)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 3:
                cv.p(38 + dx, 30 + dy, C("maple", 5 if (dx + dy < 0) else 3))
    cv.p(38, 30, C("steel", 5))
    # Pipe floor flange at (39..43, 44..45)
    cv.rect(38, 44, 43, 45, C("steel", 2))
    cv.hline(39, 42, 44, C("steel", 5))

    return cv


# ---------------------------------------------------------------------------
# 2. oz-f18-prop-rainwater-tarp-collector (3x2 = 48x32, low_furniture)
# ---------------------------------------------------------------------------


def build_rainwater_tarp_collector() -> Canvas:
    """Slanted blue tarp funneling rainwater into plastic barrels & jerrycans on a pallet."""
    cv = Canvas(48, 32)

    # Ground shadow under pallet & barrel cluster
    draw_ground_shadow_rect(cv, 3, 18, 44, 29, shift_x=2, shift_y=1)

    # Wooden rooftop pallet under entire rig (x=3..31, y=21..29) + cinderblock under barrel
    # Pallet stringers (dark wood)
    for sx in (5, 16, 27):
        cv.rect(sx, 26, sx + 3, 29, C("darkwood", 1))
        cv.p(sx + 1, 27, C("wood", 3))
    # 3/4 slatted pallet top deck (y=21..27)
    for slat_y in (21, 23, 25, 27):
        x_in = (27 - slat_y) // 2
        cv.hline(3 + x_in, 30 + x_in // 2, slat_y, C("cedar", 4 if slat_y <= 23 else 3))
        cv.hline(3 + x_in, 30 + x_in // 2, slat_y + 1, C("wood", 1 if slat_y == 27 else 2))
    for x in (3, 12, 21, 30):
        cv.p(x + 1, 23, C("steel", 1))
        cv.p(x, 25, C("steel", 1))

    # Concrete block base on right for heavy water barrel & jerrycans (x=30..45, y=22..29)
    cv.rect(30, 22, 45, 29, C("concrete", 0))
    cv.rect(31, 22, 44, 25, C("concrete", 4))
    cv.rect(31, 26, 44, 28, C("concrete", 2))
    cv.vline(37, 26, 28, C("concrete", 0))

    # Back-left and back-right tall support poles (higher so tarp slopes forward-right!)
    # Back-left pole (x=5..6, y=3..23)
    cv.vline(5, 3, 23, C("wood", 4))
    cv.vline(6, 3, 23, C("wood", 1))
    # Back-right pole (x=27..28, y=4..22)
    cv.vline(27, 4, 22, C("wood", 4))
    cv.vline(28, 4, 22, C("wood", 1))

    # Under-tarp shadow & plastic tub sitting beneath tarp center (x=12..21, y=20..26)
    cv.ellipse_fill(16.5, 23.5, 5.0, 2.5, C("red", 1))
    cv.ellipse_fill(16.5, 22.5, 4.5, 1.8, C("glass", 3))

    # Slanted V-funnel Blue Waterproof Tarp (x=4..31, y=4..19)
    # Tarp dips toward front-right spout at (x=29, y=16)!
    for x in range(4, 32):
        rx = (x - 4) / 27.0  # 0.0 left -> 1.0 right
        # Back edge slopes gently down toward right, with catenary sag
        sag = math.sin(rx * math.pi) * 2.4
        y_top = int(round(3.5 + rx * 2.2 + sag * 0.6))
        # Front edge funnels sharply toward spout at rx ~ 0.86
        funnel = math.exp(-((rx - 0.82) ** 2) / 0.08) * 3.2
        y_bot = int(round(13.2 + rx * 2.0 + funnel))

        for y in range(y_top, y_bot + 1):
            ry = (y - y_top) / max(1, y_bot - y_top)
            is_edge = y in (y_top, y_bot) or x in (4, 31)
            if is_edge:
                cv.p(x, y, C("navy", 0) if (y == y_bot or x == 31) else C("blue", 0))
                continue

            # Diagonal tension folds radiating from spout (28, 17)
            fold = math.sin((x - 28) * 0.45 + (y - 17) * 0.65)
            # Central rainwater pool collecting in trough!
            in_pool = (0.48 < rx < 0.88) and (0.45 < ry < 0.86)
            if in_pool:
                shimmer = (x + y) % 4 == 0
                cv.p(x, y, C("glass", 6 if shimmer else (5 if ry < 0.68 else 4)))
            else:
                base = 4 if (rx < 0.55 and ry < 0.55) else 3
                if fold > 0.55:
                    base = min(5, base + 1)
                elif fold < -0.55:
                    base = max(1, base - 1)
                if rx > 0.78 and ry > 0.65:
                    base = max(1, base - 1)
                cv.p(x, y, C("blue", base))

    # Brass corner grommets & guy ropes tying tarp to poles
    for gx, gy in ((5, 5), (27, 6), (5, 13), (28, 17)):
        cv.p(gx, gy, C("cha", 7))

    # Front-left pole (shorter, x=4..5, y=12..26) & front-center-right pole (x=25..26, y=15..27)
    cv.vline(4, 12, 26, C("steel", 4))
    cv.vline(5, 12, 26, C("steel", 1))
    cv.vline(25, 16, 27, C("steel", 4))
    cv.vline(26, 16, 27, C("steel", 1))
    # Guy-line rope staked to pallet corner
    cv.line(4, 13, 2, 22, C("straw", 3))

    # PVC half-pipe gutter & spout channeling water from tarp (x=27..35, y=15..19) into Blue Barrel!
    cv.line(27, 16, 34, 15, C("coolwhite", 5))
    cv.line(27, 17, 34, 16, C("coolwhite", 2))
    # Sparkling rainwater stream pouring into barrel funnel!
    cv.vline(34, 16, 19, C("glass", 6))
    cv.p(35, 17, C("glass", 5))

    # Large 60L Blue Plastic Collection Barrel (cx=35, x=30..40, y=10..26)
    for y in range(12, 26):
        is_rib = y in (16, 21)
        for x in range(30, 41):
            nx = (x - 35.0) / 5.0
            if x in (30, 40) or y == 25:
                cv.p(x, y, C("navy", 0) if nx > 0 else C("blue", 0))
            else:
                tone = 4 if nx < -0.2 else (3 if nx < 0.35 else (2 if nx < 0.7 else 1))
                if is_rib:
                    tone = min(5, tone + 1)
                cv.p(x, y, C("blue", tone))
    # Open barrel top with white filter cloth / mesh catching rainwater (cx=35, cy=12)
    cv.ellipse_fill(35.0, 12.0, 5.0, 2.2, C("navy", 0))
    cv.ellipse_fill(35.0, 12.0, 4.0, 1.5, C("white", 5))
    cv.ellipse_fill(34.5, 12.0, 2.2, 0.9, C("glass", 5))
    cv.p(34, 12, C("glass", 6))

    # Two survival Jerrycans beside barrel:
    # 1) Olive-green 20L Jerrycan at back-right (x=39..45, y=12..23)
    cv.rect(39, 13, 45, 23, C("midori", 0))
    cv.rect(40, 13, 44, 15, C("midori", 5))
    cv.rect(40, 16, 44, 22, C("midori", 3))
    cv.vline(40, 16, 22, C("midori", 4))
    # Stamped X-indentation on jerrycan side + red cap
    cv.p(41, 18, C("midori", 2))
    cv.p(43, 18, C("midori", 2))
    cv.p(42, 19, C("midori", 1))
    cv.p(41, 20, C("midori", 2))
    cv.p(43, 20, C("midori", 2))
    cv.rect(43, 11, 44, 12, C("maple", 4))
    cv.hline(40, 42, 12, C("midori", 4))  # carry handle

    # 2) Amber/Yellow plastic water jug in front (x=37..43, y=18..28)
    cv.rect(37, 19, 43, 28, C("cha", 1))
    cv.rect(38, 19, 42, 21, C("cha", 7))
    cv.rect(38, 22, 42, 27, C("cha", 6))
    cv.vline(42, 21, 27, C("cha", 4))
    cv.hline(38, 41, 24, C("cha", 5))
    cv.rect(39, 17, 41, 18, C("blue", 4))  # blue screw cap

    # Coiled clear siphon hose connecting barrel tap to jug (x=26..37, y=24..28)
    for hx, hy in ((31, 24), (30, 25), (29, 26), (28, 27), (29, 28), (31, 28), (33, 27), (35, 27), (36, 26)):
        cv.p(hx, hy, C("teal", 4 if hy <= 26 else 3))

    return cv


# ---------------------------------------------------------------------------
# 3. oz-f18-prop-rooftop-planter-garden (3x2 = 48x32, low_furniture)
# ---------------------------------------------------------------------------


def build_rooftop_planter_garden() -> Canvas:
    """Row of white styrofoam boxes & red rubber tub growing scallions, cabbages, and chili peppers."""
    cv = Canvas(48, 32)

    # Ground shadows under 2 styrofoam boxes + round rubber tub
    draw_ground_shadow_rect(cv, 2, 16, 32, 28, shift_x=2, shift_y=2)
    draw_ground_shadow_ellipse(cv, 39.0, 24.5, 7.2, 4.5)

    # Red bricks propping up styrofoam boxes for rooftop drainage
    for bx in (3, 13, 18, 28):
        cv.rect(bx, 27, bx + 3, 29, C("brick", 0))
        cv.hline(bx + 1, bx + 2, 28, C("brick", 3))

    # --- Box 1 (Left, x=2..16, y=12..27): White Styrofoam Fish Box + Tall Green Scallions (대파) ---
    cv.rect(2, 13, 16, 27, C("coolwhite", 0))
    # 3/4 Styrofoam thick rim top (y=13..18)
    cv.rect(3, 13, 15, 18, C("white", 6))
    cv.hline(3, 15, 18, C("white", 4))
    # Dark potting soil inside box cavity (x=4..14, y=14..17)
    for y in range(14, 18):
        for x in range(4, 15):
            n = _hnoise(x, y, 11) % 3
            cv.p(x, y, C("soil", n))
    # Front styrofoam wall (y=19..26) with molded ribs & brown packing tape band!
    for y in range(19, 27):
        for x in range(3, 16):
            tone = 5 if x < 9 else (4 if x < 14 else 2)
            if x in (5, 9, 13):  # vertical molded styrofoam ribs
                tone = max(2, tone - 1)
            cv.p(x, y, C("white", tone))
    # Brown parcel tape wrapped around box middle (y=22..23)
    cv.hline(2, 16, 22, C("cha", 6))
    cv.hline(2, 16, 23, C("cha", 4))
    cv.vline(15, 22, 23, C("cha", 3))

    # Upright Green Scallion (대파) stalks growing in 2 rows!
    scallion_xs = [5, 7, 9, 11, 13, 6, 10, 12]
    for idx, sx in enumerate(scallion_xs):
        sy_base = 15 if idx < 5 else 17
        # White lower stalk base
        cv.p(sx, sy_base, C("white", 6))
        cv.p(sx, sy_base - 1, C("foliage", 6))
        # Tall tubular green blades curving slightly left/right
        top_y = 4 + (idx % 3) * 2
        lean = -1 if idx % 2 == 0 else 1
        for y in range(sy_base - 2, top_y - 1, -1):
            px = sx + (lean if y <= top_y + 2 else 0)
            tone = 5 if y <= top_y + 1 else (4 if idx % 2 == 0 else 3)
            cv.p(px, y, C("green", tone))
            # Dark leaf contour on shaded side for crisp readability
            cv.p_under(px + 1, y, C("foliage", 1))
        # Drooping secondary leaf tip
        cv.p(sx - lean, top_y + 2, C("green", 4))
        cv.p(sx - lean * 2, top_y + 3, C("foliage", 3))

    # --- Box 2 (Center, x=17..31, y=13..28): Styrofoam Box + Plump Korean Cabbages (배추/상추) ---
    cv.rect(17, 14, 31, 28, C("coolwhite", 0))
    cv.rect(18, 14, 30, 19, C("coolwhite", 5))
    for y in range(15, 19):
        for x in range(19, 30):
            cv.p(x, y, C("soil", _hnoise(x, y, 22) % 3))
    # Front styrofoam wall with slight moss/water stain around bottom drain hole
    for y in range(20, 28):
        for x in range(18, 31):
            tone = 4 if x < 25 else (3 if x < 29 else 1)
            cv.p(x, y, C("coolwhite", tone))
    # Drain hole & damp moss streak at (24, 25..27)
    cv.p(24, 25, C("ink", 0))
    cv.p(24, 26, C("moss", 2))
    cv.p(23, 27, C("moss", 3))

    # Two lush round cabbage rosettes (배추) at cx=21,cy=14 and cx=27,cy=15
    for ccx, ccy in ((21, 14), (27, 15)):
        for dy in range(-4, 4):
            for dx in range(-4, 5):
                d = math.hypot(dx / 4.2, dy / 3.4)
                if d > 1.0:
                    continue
                x, y = ccx + dx, ccy + dy
                if d > 0.78:
                    cv.p(x, y, C("lawn", 0 if (dy > 0 or dx > 1) else 2))
                elif d > 0.42:
                    ruffle = (dx * 3 + dy * 5) % 3
                    cv.p(x, y, C("green", 4 if (dx + dy < 0 and ruffle != 0) else 3))
                else:
                    # Pale yellow-green tender cabbage heart!
                    cv.p(x, y, C("green", 5) if (dx <= 0 and dy <= 0) else C("foliage", 6))

    # --- Tub 3 (Right, cx=39, x=32..46, y=13..29): Classic Red Rubber Tub (빨간 고무대야) + Chili Peppers ---
    # Cylindrical slightly tapered red rubber tub body (y=17..28)
    for y in range(17, 29):
        taper = (y - 17) * 0.14
        rx = 7.0 - taper
        xl = int(round(39.0 - rx))
        xr = int(round(39.0 + rx))
        for x in range(xl, xr + 1):
            nx = (x - 39.0) / max(1.0, rx)
            if x in (xl, xr) or y == 28:
                cv.p(x, y, C("red", 0))
            else:
                tone = 4 if nx < -0.3 else (3 if nx < 0.25 else (2 if nx < 0.65 else 1))
                cv.p(x, y, C("red", tone))

    # Thick rolled red rubber rim at top (cx=39, cy=17, rx=7.4, ry=3.3)
    for y in range(13, 21):
        for x in range(31, 47):
            d = math.hypot((x - 39.0) / 7.5, (y - 17.0) / 3.3)
            if d > 1.03:
                continue
            inner = math.hypot((x - 39.0) / 5.7, (y - 17.2) / 2.2)
            if inner < 1.0:
                cv.p(x, y, C("soil", _hnoise(x, y, 33) % 3))
            elif d > 0.88:
                cv.p(x, y, C("red", 0 if y >= 18 else 1))
            else:
                cv.p(x, y, C("red", 5 if (y <= 15 and x < 41) else (4 if x < 40 else 3)))

    # Bamboo stakes supporting chili pepper bush (x=37, x=41, y=4..17)
    cv.vline(37, 4, 17, C("straw", 4))
    cv.vline(41, 5, 17, C("straw", 3))
    cv.line(36, 8, 42, 9, C("straw", 4))

    # Bushy dark-green chili pepper foliage clusters (y=4..15, x=33..45)
    leaf_clusters = [(36, 7, 3.2), (41, 8, 3.2), (39, 5, 2.8), (35, 11, 2.8), (42, 11, 2.8), (39, 10, 3.0)]
    for lcx, lcy, lr in leaf_clusters:
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                d = math.hypot(dx, dy)
                if d <= lr:
                    x, y = lcx + dx, lcy + dy
                    if d > lr - 0.85:
                        cv.p(x, y, C("foliage", 0 if dy > 0 else 1))
                    else:
                        cv.p(x, y, C("foliage", 4 if (dx + dy < 0) else (3 if dy <= 0 else 2)))

    # Bright red hanging Korean chili peppers (고추)!
    for px, py in ((35, 10), (38, 9), (42, 10), (37, 13), (40, 12), (43, 13)):
        cv.p(px, py, C("maple", 5))
        cv.p(px, py + 1, C("maple", 4))
        cv.p(px + (1 if px % 2 else 0), py + 2, C("red", 2))

    # Small cut-PET watering scoop tucked at front center (x=30..33, y=25..29)
    cv.rect(30, 25, 33, 29, C("glass", 2))
    cv.rect(31, 25, 32, 28, C("glass", 5))
    cv.p(31, 25, C("glass", 6))

    return cv


# ---------------------------------------------------------------------------
# 4. oz-f18-prop-burning-oil-drum-pair (2x2 = 32x32, low_furniture)
# ---------------------------------------------------------------------------


def build_burning_oil_drum_pair() -> Canvas:
    """Rusted 200L oil drum brazier with roaring fire + wooden crate seat & scrap wood."""
    cv = Canvas(32, 32)

    # Ground shadows under oil drum (left) and wooden crate + firewood (right)
    draw_ground_shadow_ellipse(cv, 10.5, 27.5, 7.2, 3.0)
    draw_ground_shadow_rect(cv, 17, 20, 29, 29, shift_x=1, shift_y=1)

    # --- Right side: Wooden Crate Seat (x=18..29, y=14..26) ---
    cv.rect(18, 14, 29, 26, C("darkwood", 0))
    # 3/4 slatted wooden crate top (y=14..18) — warmly lit on left edge by brazier fire!
    for y in range(15, 19):
        for x in range(19, 29):
            is_gap = y == 17
            if is_gap:
                cv.p(x, y, C("darkwood", 2))
            else:
                # Warm firelight glow on left side (x <= 21)
                if x <= 21:
                    cv.p(x, y, C("cha", 6 if y == 15 else 5))
                else:
                    cv.p(x, y, C("cedar", 4 if y == 15 else 3))
    # Front slatted crate face with diagonal cross-brace (y=19..25)
    for y in range(19, 26):
        for x in range(19, 29):
            if y in (19, 25) or x in (19, 28):
                cv.p(x, y, C("cha", 5) if x == 19 else C("wood", 4 if y == 19 else 2))
            elif abs((x - 19) - (y - 19) * 1.4) < 1.1:
                cv.p(x, y, C("cedar", 3))
            elif y == 22:
                cv.p(x, y, C("darkwood", 1))
            else:
                cv.p(x, y, C("wood", 3 if x < 23 else 2))
    # Nail dots on crate corners
    for nx, ny in ((19, 19), (28, 19), (19, 25), (28, 25)):
        cv.p(nx, ny, C("steel", 3))

    # Stacked split scrap wood & broken pallet planks at front-right (x=16..29, y=24..30)
    planks = [
        (16, 26, 25, 28, "floorwood"),
        (19, 28, 29, 29, "cedar"),
        (17, 24, 24, 26, "cha"),
    ]
    for px0, py0, px1, py1, pramp in planks:
        cv.line(px0, py0, px1, py1, C(pramp, 5))
        cv.line(px0, py0 + 1, px1, py1 + 1, C(pramp, 2))
        cv.p(px0 - 1, py0, C("darkwood", 0))
        cv.p(px1 + 1, py1 + 1, C("darkwood", 0))
        # Pale cut wood end-grain
        cv.p(px0, py0, C("yellow", 4))

    # --- Left side: Rusted 200L Steel Oil Drum Brazier (cx=10, x=3..17, y=10..29) ---
    cx = 10.0
    rx = 7.0
    for y in range(12, 29):
        row_rx = rx - (0.7 if y == 28 else 0.0)
        is_hoop_hi = y in (17, 23)
        is_hoop_lo = y in (18, 24)
        eff_rx = row_rx + (0.5 if (is_hoop_hi or is_hoop_lo) else 0.0)
        xl = int(round(cx - eff_rx))
        xr = int(round(cx + eff_rx))
        for x in range(xl, xr + 1):
            nx = (x - cx) / max(1.0, eff_rx)
            if x in (xl, xr) or y == 28:
                cv.p(x, y, C("cha", 0) if nx < 0 else C("kuro", 0))
                continue

            # Punched glowing draft vent holes around upper drum (y=14..16) and lower ash vents (y=25..26)
            if y in (15, 16) and x in (6, 7, 10, 13, 14):
                cv.p(x, y, C("yellow", 5) if y == 15 else C("aka", 6))
                continue
            if y == 26 and x in (8, 12):
                cv.p(x, y, C("aka", 5))
                continue

            # Weathered rusted steel barrel texture (mix of rust `cha`/`aka` and scorched `steel`)
            n = _hnoise(x, y, 44) % 5
            if is_hoop_hi:
                cv.p(x, y, C("steel", 4 if nx < 0.2 else 2))
            elif is_hoop_lo:
                cv.p(x, y, C("cha", 1))
            else:
                if nx < -0.35:
                    cv.p(x, y, C("cha", 4 if n > 1 else 3))
                elif nx < 0.25:
                    cv.p(x, y, C("cha", 3 if n > 1 else 2) if y > 16 else C("aka", 3))
                elif nx < 0.65:
                    cv.p(x, y, C("cha", 2 if n > 2 else 1))
                else:
                    cv.p(x, y, C("steel", 1 if n > 2 else 0))

    # 3/4 Open Drum Rim & Glowing Charcoal Ember Bed (cx=10, cy=12, rx=7.0, ry=2.6)
    for y in range(9, 15):
        for x in range(3, 18):
            d = math.hypot((x - 10.0) / 7.0, (y - 12.0) / 2.5)
            if d > 1.05:
                continue
            if d > 0.82:
                cv.p(x, y, C("steel", 3 if y <= 11 else 1))
            else:
                # Glowing red-orange coals & charred wood sticks jutting out
                ember = _hnoise(x, y, 99) % 4
                cv.p(x, y, C("aka", 4 + ember if ember < 3 else 7))

    # Diagonal charred wood piece sticking out of drum mouth
    cv.line(5, 9, 8, 12, C("darkwood", 1))
    cv.p(5, 8, C("cha", 5))

    # Roaring Multi-Tongued Pixelated Fire rising from drum mouth (x=5..15, y=2..12)!
    # Outer crimson/rust flame silhouette -> mid orange `aka` -> bright amber `cha[7]` -> white-yellow core `yellow[5]`
    flame_rows = {
        2:  [(10, "aka", 5)],
        3:  [(9, "maple", 4), (10, "aka", 6), (13, "maple", 4)],
        4:  [(7, "maple", 4), (9, "aka", 5), (10, "cha", 7), (11, "aka", 5), (13, "aka", 6)],
        5:  [(7, "aka", 6), (8, "aka", 5), (9, "cha", 7), (10, "yellow", 5), (11, "cha", 7), (12, "aka", 5), (13, "aka", 6)],
        6:  [(6, "maple", 4), (7, "aka", 6), (8, "cha", 7), (9, "yellow", 5), (10, "yellow", 5), (11, "cha", 7), (12, "aka", 6), (13, "maple", 4)],
        7:  [(6, "aka", 5), (7, "cha", 6), (8, "cha", 7), (9, "yellow", 5), (10, "yellow", 5), (11, "yellow", 5), (12, "cha", 7), (13, "aka", 6), (14, "maple", 4)],
        8:  [(5, "maple", 4), (6, "aka", 6), (7, "cha", 7), (8, "yellow", 5), (9, "yellow", 5), (10, "yellow", 5), (11, "yellow", 5), (12, "cha", 7), (13, "aka", 6), (14, "aka", 5)],
        9:  [(5, "aka", 5), (6, "cha", 6), (7, "cha", 7), (8, "yellow", 5), (9, "white", 6), (10, "yellow", 5), (11, "yellow", 5), (12, "cha", 7), (13, "cha", 6), (14, "aka", 5)],
        10: [(5, "aka", 5), (6, "cha", 6), (7, "yellow", 5), (8, "white", 6), (9, "white", 6), (10, "white", 6), (11, "yellow", 5), (12, "cha", 7), (13, "aka", 6), (14, "maple", 4)],
        11: [(6, "aka", 6), (7, "cha", 7), (8, "yellow", 5), (9, "white", 6), (10, "yellow", 5), (11, "cha", 7), (12, "aka", 6), (13, "aka", 5)],
    }
    for fy, cols in flame_rows.items():
        for fx, framp, fidx in cols:
            cv.p(fx, fy, C(framp, fidx))

    # Tiny rising embers/sparks in night air
    cv.p(8, 1, C("cha", 7))
    cv.p(12, 2, C("aka", 6))
    cv.p(15, 4, C("cha", 6))

    return cv


# ---------------------------------------------------------------------------
# 5. oz-f18-prop-alley-recycling-dumpster (3x2 = 48x32, container)
# ---------------------------------------------------------------------------


def build_alley_recycling_dumpster() -> Canvas:
    """Green steel Korean alley waste bin overflowing with plastic bags + cardboard handcart (리어카)."""
    cv = Canvas(48, 32)

    # Ground shadows under dumpster (left) and handcart (right)
    draw_ground_shadow_rect(cv, 3, 18, 22, 29, shift_x=2, shift_y=1)
    draw_ground_shadow_rect(cv, 24, 19, 43, 29, shift_x=2, shift_y=1)

    # --- Left: Green Steel Korean Alley Waste Collection Bin (x=2..22, y=4..29) ---
    # Caster wheels under bin corners
    for wx in (4, 19):
        cv.rect(wx, 27, wx + 2, 29, C("kuro", 0))
        cv.p(wx + 1, 28, C("steel", 3))

    # Propped-up dark-green steel lid at rear (x=3..21, y=4..9)
    cv.rect(3, 4, 21, 9, C("midori", 0))
    cv.rect(4, 5, 20, 8, C("midori", 4))
    cv.hline(4, 20, 5, C("midori", 5))
    for rx in (7, 12, 17):
        cv.vline(rx, 5, 8, C("midori", 3))

    # Overflowing tied Korean plastic trash bags (`종량제 봉투` mounds, ZERO text! y=6..15)
    bags = [
        # (cx, cy, rx, ry, ramp, hi_idx, mid_idx, lo_idx)
        (8, 12, 4.2, 3.4, "white", 6, 5, 3),
        (17, 12, 4.0, 3.2, "teal", 5, 4, 2),
        (12, 11, 4.5, 3.5, "white", 6, 4, 2),
        (15, 14, 3.5, 2.5, "glass", 6, 5, 3),
    ]
    for bcx, bcy, brx, bry, bramp, bhi, bmid, blo in bags:
        for dy in range(-4, 4):
            for dx in range(-5, 6):
                d = math.hypot(dx / brx, dy / bry)
                if d <= 1.0:
                    x, y = bcx + dx, bcy + dy
                    if d > 0.82:
                        cv.p(x, y, C(bramp, 0 if dy > 0 else 1))
                    elif dx + dy < -1:
                        cv.p(x, y, C(bramp, bhi))
                    elif dy <= 1:
                        cv.p(x, y, C(bramp, bmid))
                    else:
                        cv.p(x, y, C(bramp, blo))
        # Bunny-ear tied plastic bag knot on top!
        cv.p(bcx - 1, int(bcy - bry), C(bramp, bhi))
        cv.p(bcx + 1, int(bcy - bry), C(bramp, bmid))
        cv.p(bcx, int(bcy - bry + 1), C("red", 3) if bramp == "white" else C(bramp, blo))

    # Green Steel Dumpster Body (trapezoidal/ribbed 3/4 bin, x=2..22, y=14..27)
    cv.rect(2, 14, 22, 27, C("midori", 0))
    # Thick rolled steel top collar (y=14..15)
    cv.hline(3, 21, 14, C("midori", 5))
    cv.hline(3, 21, 15, C("midori", 2))
    # Ribbed front green steel wall (y=16..26) with rust/grime streaks at bottom
    for y in range(16, 27):
        for x in range(3, 22):
            if x >= 19:
                # Shaded right side plane of 3/4 bin
                cv.p(x, y, C("midori", 1 if x == 21 else 2))
            else:
                is_rib_hi = x in (6, 10, 14)
                is_rib_lo = x in (7, 11, 15)
                tone = 4 if (x < 12 and y < 22) else 3
                if is_rib_hi:
                    tone = 5
                elif is_rib_lo:
                    tone = 2
                # Rust & alley grime near bottom seam
                if y >= 25 and _hnoise(x, y, 55) % 3 == 0:
                    cv.p(x, y, C("cha", 2))
                else:
                    cv.p(x, y, C("midori", tone))
    # Side steel lifting trunnion bar
    cv.rect(1, 17, 2, 19, C("steel", 4))
    cv.rect(22, 17, 23, 19, C("steel", 2))

    # --- Right: Korean Two-Wheeled Handcart (폐지 리어카) loaded with Cardboard Bundles (x=24..46, y=8..30) ---
    # Rear/far bicycle wheel peeking at back-right (cx=36, cy=18)
    draw_tire_34(cv, 37, 19, rx=3.8, ry=3.8)

    # Tubular steel handcart bed & side rails (x=25..41, y=17..25)
    cv.rect(25, 19, 41, 25, C("steel", 0))
    cv.hline(26, 40, 19, C("steel", 4))
    cv.hline(26, 40, 24, C("steel", 3))

    # Tall stack of flattened corrugated cardboard boxes (`폐지 묶음`, x=26..40, y=8..22)
    # 3 distinct layered cardboard bundles stacked in 3/4 perspective!
    # Top plane of cardboard pile (x=26..39, y=8..13)
    cv.rect(26, 8, 39, 13, C("cha", 1))
    for y in range(9, 13):
        for x in range(27, 39):
            n = _hnoise(x, y, 61) % 4
            cv.p(x, y, C("cha", 7 if (x < 34 and n > 0) else 6))
    # Red/blue shipping box stripe fragment on top flap (pure stripe, zero text)
    cv.hline(29, 34, 10, C("blue", 4))
    cv.hline(30, 35, 11, C("orange", 4))

    # Front & right-side layered corrugated cardboard edges (y=13..22, x=26..40)
    for y in range(13, 23):
        for x in range(26, 41):
            if x in (26, 40) or y == 22:
                cv.p(x, y, C("cha", 1))
            elif x >= 37:
                # Shaded right end of cardboard stack
                cv.p(x, y, C("cha", 4 if y % 2 == 0 else 3))
            else:
                # Alternating corrugated layers!
                layer = (y + (1 if x > 32 else 0)) % 3
                if layer == 0:
                    cv.p(x, y, C("cha", 6))
                elif layer == 1:
                    cv.p(x, y, C("orange", 3))
                else:
                    cv.p(x, y, C("cha", 4))

    # Blue & yellow poly-strapping ropes binding the cardboard stack tightly!
    for rx in (29, 34):
        cv.vline(rx, 8, 22, C("blue", 4 if rx == 29 else 3))
    cv.hline(26, 40, 16, C("straw", 5))

    # Twin tubular steel pull shafts angling forward-right to ground rest (x=39..46, y=21..28)
    cv.line(39, 22, 46, 26, C("steel", 5))
    cv.line(39, 23, 46, 27, C("steel", 1))
    cv.line(37, 24, 44, 28, C("steel", 4))
    cv.line(44, 28, 46, 26, C("steel", 3))  # front crossbar handle + rubber grips
    cv.p(46, 26, C("kuro", 1))
    cv.p(44, 28, C("kuro", 1))

    # Foreground spoked rubber 리어카 wheel at front-left of cart (cx=32, cy=25, r=4.5)
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d = math.hypot(dx / 4.6, dy / 4.4)
            if d > 1.05:
                continue
            x, y = 32 + dx, 25 + dy
            if d > 0.76:
                cv.p(x, y, C("kuro", 0) if (dx > 0 or dy > 0) else C("asphalt", 2))
            elif d > 0.58:
                cv.p(x, y, C("steel", 5 if (dx + dy <= 0) else 3))
            elif d < 0.28:
                cv.p(x, y, C("steel", 5))
            else:
                # Wire spokes!
                if dx == 0 or dy == 0 or abs(dx) == abs(dy):
                    cv.p(x, y, C("steel", 3))

    return cv


# ---------------------------------------------------------------------------
# 6. oz-f18-prop-vending-machine-smashed (2x3 = 32x48, tall_furniture)
# ---------------------------------------------------------------------------


def build_vending_machine_smashed() -> Canvas:
    """Weathered Korean street beverage vending machine with cracked front, eerie light & spilled cans."""
    cv = Canvas(32, 48)

    # Ground shadow + spilled light pool in front
    draw_ground_shadow_rect(cv, 4, 38, 26, 43, shift_x=2, shift_y=2)

    # Main vending cabinet outer silhouette (x=5..26, y=4..43)
    # 3/4 Top Plane (y=4..12, x=5..26 -> 9px of 39px = 23% height + side bevel)
    cv.rect(5, 4, 26, 12, C("blue", 0))
    for y in range(5, 12):
        for x in range(6, 26):
            # Weathered white/blue painted metal top deck
            if y <= 6 or x <= 7:
                cv.p(x, y, C("coolwhite", 5))
            elif x >= 23:
                cv.p(x, y, C("blue", 2))
            else:
                grime = _hnoise(x, y, 66) % 6 == 0
                cv.p(x, y, C("coolwhite", 3 if grime else 4))
    # Exhaust louver slits & rust patch on roof back
    for lx in range(9, 20, 2):
        cv.p(lx, 6, C("steel", 2))
    cv.rect(19, 8, 22, 10, C("cha", 3))

    # Front & Right Side Cabinet Body (x=5..26, y=12..43)
    cv.rect(5, 12, 26, 43, C("navy", 0))
    # Right side depth strip (x=24..25, y=12..42)
    for y in range(12, 43):
        cv.p(24, y, C("blue", 2 if y < 26 else 1))
        cv.p(25, y, C("navy", 1))

    # Front face painted Korean blue-and-coolwhite casing (x=6..23, y=12..42)
    for y in range(12, 43):
        for x in range(6, 24):
            if x == 6:
                cv.p(x, y, C("coolwhite", 5 if y < 30 else 4))
            elif y <= 13:
                cv.p(x, y, C("blue", 4))
            elif y >= 33:
                # Blue lower skirt with rust streaks
                rust = _hnoise(x, y, 67) % 9 == 0
                cv.p(x, y, C("cha", 2) if rust else C("blue", 3 if x < 16 else 2))
            else:
                cv.p(x, y, C("coolwhite", 4 if x < 18 else 3))

    # Smashed Display Window (x=7..19, y=15..30)
    cv.rect(7, 15, 19, 30, C("ink", 0))
    # Flickering eerie pale-cyan fluorescent light bar at top of display (y=16)
    cv.hline(8, 18, 16, C("glass", 6))
    cv.hline(8, 17, 17, C("glass", 4))

    # 3 shelves of tiny beverage can silhouettes inside (ZERO text!)
    shelf_ys = [20, 24, 28]
    can_ramps = [
        [("red", 4), ("blue", 4), ("green", 4), ("cha", 6)],
        [("teal", 4), ("ink", 0), ("ink", 0), ("maple", 4)],  # middle looted gap!
        [("blue", 5), ("ink", 0), ("orange", 4), ("green", 3)],
    ]
    for row_i, sy in enumerate(shelf_ys):
        cv.hline(8, 18, sy + 1, C("steel", 3))  # metal shelf lip
        for col_i in range(4):
            cx_can = 8 + col_i * 3
            cramp, cidx = can_ramps[row_i][col_i]
            if cramp != "ink":
                cv.p(cx_can, sy - 1, C(cramp, min(len(R[cramp]) - 1, cidx + 1)))
                cv.p(cx_can + 1, sy - 1, C(cramp, max(0, cidx - 1)))
                cv.p(cx_can, sy, C(cramp, cidx))
                cv.p(cx_can + 1, sy, C(cramp, max(0, cidx - 1)))

    # Jagged dark smashed hole in glass center (x=11..15, y=21..26) + bright jagged crack web!
    cv.rect(11, 21, 15, 25, C("ink", 0))
    # Radiant glass fracture lines (ZERO X-spam: organic asymmetric impact star!)
    cv.line(11, 21, 8, 16, C("glass", 6))
    cv.line(15, 21, 18, 17, C("white", 6))
    cv.line(11, 25, 8, 29, C("glass", 5))
    cv.line(15, 25, 18, 29, C("glass", 6))
    cv.p(10, 23, C("white", 6))
    cv.p(16, 23, C("glass", 6))

    # Right Control Strip (x=20..23, y=15..31): bill acceptor, coin slot, red sold-out LED
    cv.rect(20, 15, 23, 31, C("steel", 1))
    cv.rect(21, 17, 22, 18, C("teal", 4))   # glowing bill slot bezel
    cv.p(21, 21, C("maple", 5))             # eerie red error/empty LED
    cv.p(22, 23, C("steel", 5))             # coin slot
    cv.rect(21, 26, 22, 28, C("ink", 0))    # coin return pocket

    # Lower Pried-Open Delivery Chute (x=8..18, y=35..40)
    cv.rect(8, 35, 18, 40, C("kuro", 0))
    cv.hline(8, 18, 35, C("steel", 4))
    cv.hline(9, 16, 37, C("ink", 1))
    # Can wedged in chute mouth
    cv.rect(11, 38, 13, 39, C("red", 4))

    # Cabinet rubber leveling feet
    cv.rect(6, 43, 8, 44, C("kuro", 0))
    cv.rect(22, 43, 24, 44, C("kuro", 0))

    # Spilled aluminum cans & sparkling glass shards on pavement at base (y=41..46)
    # Red can at front-left (x=5..8, y=45..46)
    cv.rect(5, 45, 8, 46, C("red", 3))
    cv.p(5, 45, C("steel", 6))
    cv.p(6, 45, C("red", 5))
    # Blue can at center (x=12..15, y=44..45)
    cv.rect(12, 44, 15, 45, C("blue", 4))
    cv.p(15, 44, C("steel", 6))
    # Green can rolled right (x=19..21, y=45..46)
    cv.rect(19, 45, 21, 46, C("green", 4))
    cv.p(19, 45, C("green", 5))
    # Glass shards
    for gx, gy in ((9, 43), (10, 45), (16, 43), (17, 46)):
        cv.p(gx, gy, C("glass", 6 if gx % 2 else 5))

    return cv


# ---------------------------------------------------------------------------
# 7. oz-f18-prop-utility-pole-talisman (2x4 = 32x64, tall_furniture)
# ---------------------------------------------------------------------------


def build_utility_pole_talisman() -> Canvas:
    """Tall concrete Korean alley utility pole with dual transformers, tangled wires, amber lamp & talismans."""
    cv = Canvas(32, 64)

    # Ground shadow + concrete curb collar + amber light pool hint on ground
    draw_ground_shadow_ellipse(cv, 15.5, 59.5, 8.5, 3.2)

    # Small tied black alley trash bag resting against pole foot (x=6..11, y=55..60)
    cv.ellipse_fill(8.5, 58.0, 3.0, 2.3, C("kuro", 0))
    cv.ellipse_fill(8.2, 57.5, 2.2, 1.6, C("asphalt", 2))
    cv.p(8, 55, C("asphalt", 3))

    # Tapered Cylindrical Spun-Concrete Pole Trunk (x=12..17 at base -> x=13..16 at top, y=3..60)
    for y in range(3, 61):
        # Pole width: 6px below y=30, 4px above y=12, 5px in middle
        if y < 14:
            xl, xr = 13, 16
        elif y < 34:
            xl, xr = 12, 16
        else:
            xl, xr = 12, 17

        # Korean yellow/black diagonal hazard wrap sheet near base (y=48..57, ZERO text!)
        in_hazard = 48 <= y <= 57
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 60:
                cv.p(x, y, C("stone", 0) if x == xl else C("kuro", 0))
                continue
            nx = (x - xl) / max(1, xr - xl)
            if in_hazard:
                stripe = (x + y) % 4 < 2
                if stripe:
                    cv.p(x, y, C("cha", 7 if nx < 0.5 else 5))
                else:
                    cv.p(x, y, C("kuro", 1 if nx < 0.5 else 0))
            else:
                n = _hnoise(x, y, 71) % 5
                tone = 5 if (nx < 0.38 and n > 0) else (3 if nx < 0.7 else 2)
                cv.p(x, y, C("concrete", tone))

    # Pole concrete cap bevel at y=3
    cv.hline(13, 16, 3, C("concrete", 5))
    cv.p(14, 2, C("steel", 4))  # lightning spike

    # Alternating steel climbing step bolts along trunk
    for by in range(26, 46, 4):
        if (by // 4) % 2 == 0:
            cv.hline(10, 11, by, C("steel", 4))
        else:
            cv.hline(17, 18, by, C("steel", 2))

    # Hemp straw rope (`금줄`) & fluttering yellow talismans (`부적`) pasted around trunk (y=34..46, ZERO text!)
    for ry in (35, 36, 42):
        cv.hline(11, 18, ry, C("straw", 4 if ry == 35 else 3))
    # Talismans pasted front, left-wrap, right-wrap, and fluttering corner!
    draw_talisman_strip(cv, 13, 36, h=6)
    draw_talisman_strip(cv, 10, 37, h=5)
    draw_talisman_strip(cv, 16, 38, h=6)
    draw_talisman_strip(cv, 13, 43, h=5)

    # Upper Steel Cross-Arms (y=7..9 and y=13..15) with white porcelain pin insulators
    for ay, ax0, ax1 in ((8, 3, 27), (14, 4, 26)):
        cv.hline(ax0, ax1, ay, C("steel", 5))
        cv.hline(ax0, ax1, ay + 1, C("steel", 1))
        # Diagonal V-brace under cross-arm
        cv.line(ax0 + 4, ay + 1, 13, ay + 4, C("steel", 3))
        cv.line(ax1 - 4, ay + 1, 16, ay + 4, C("steel", 2))
        # White porcelain insulators along cross-arm
        for ix in (ax0 + 1, ax0 + 6, ax1 - 6, ax1 - 1):
            cv.p(ix, ay - 2, C("white", 6))
            cv.p(ix, ay - 1, C("coolwhite", 3))

    # Tangled Korean Alley Overhead Telecom/Power Wire Coils (`까치집 전선 뭉치`, ZERO text)
    # Coiled spare fiber-optic loop hanging left of pole (cx=8, cy=22, r=3.2)
    for a_deg in range(0, 360, 15):
        rad = math.radians(a_deg)
        wx = int(round(8.0 + math.cos(rad) * 3.2))
        wy = int(round(21.5 + math.sin(rad) * 2.8))
        cv.p(wx, wy, C("kuro", 0 if wy > 21 else 1))
    # Drooping catenary wires between cross-arms & transformers
    cv.line(4, 9, 7, 17, C("kuro", 0))
    cv.line(25, 9, 22, 17, C("kuro", 0))
    cv.line(9, 15, 13, 24, C("ink", 1))
    cv.line(20, 15, 16, 25, C("ink", 0))

    # Dual Cylindrical Pole-Mounted Transformers (`주상변압기`, left x=4..10,y=17..27 & right x=18..24,y=18..28)
    for tx0, ty0 in ((4, 17), (18, 18)):
        tx1, ty1 = tx0 + 6, ty0 + 10
        for y in range(ty0 + 2, ty1 + 1):
            for x in range(tx0, tx1 + 1):
                if x in (tx0, tx1) or y == ty1:
                    cv.p(x, y, C("steel", 0))
                else:
                    nx = (x - tx0) / 6.0
                    # Vertical cooling fins on transformer drum
                    fin = (x - tx0) % 2 == 0 and (ty0 + 4 <= y <= ty1 - 2)
                    tone = 5 if nx < 0.35 else (3 if nx < 0.7 else 2)
                    if fin:
                        tone = max(1, tone - 1)
                    cv.p(x, y, C("steel", tone))
        # 3/4 Elliptical Transformer Lid + Porcelain High-Voltage Bushings on top
        cv.ellipse_fill(tx0 + 3.0, ty0 + 2.0, 3.2, 1.5, C("steel", 5))
        cv.hline(tx0 + 1, tx0 + 5, ty0 + 3, C("steel", 2))
        cv.vline(tx0 + 2, ty0 - 1, ty0 + 1, C("cha", 4))
        cv.p(tx0 + 2, ty0 - 1, C("white", 6))
        cv.vline(tx0 + 4, ty0 - 1, ty0 + 1, C("cha", 3))
        cv.p(tx0 + 4, ty0 - 1, C("white", 5))
        #Mounting bracket to pole
        if tx0 < 12:
            cv.hline(tx1, 12, ty0 + 4, C("steel", 2))
            cv.hline(tx1, 12, ty0 + 8, C("steel", 2))
        else:
            cv.hline(17, tx0, ty0 + 4, C("steel", 2))
            cv.hline(17, tx0, ty0 + 8, C("steel", 2))

    # Curved Streetlamp Arm extending right (x=17..30, y=28..34) with Eerie Amber Sodium Lamp!
    cv.line(17, 31, 25, 28, C("steel", 5))
    cv.line(17, 32, 25, 29, C("steel", 2))
    cv.line(17, 34, 22, 30, C("steel", 3))  # lower strut
    # Cobra-head streetlamp hood (x=24..30, y=28..31)
    cv.rect(24, 28, 30, 30, C("steel", 1))
    cv.hline(25, 29, 28, C("steel", 5))
    cv.hline(24, 30, 29, C("steel", 3))
    # Glowing amber-yellow sodium bulb & warm halo corona underneath (y=30..33, binary alpha=255!)
    cv.hline(25, 29, 30, C("yellow", 5))
    cv.hline(26, 28, 31, C("cha", 7))
    cv.p(25, 31, C("aka", 6))
    cv.p(29, 31, C("aka", 6))
    cv.p(27, 32, C("cha", 6))

    return cv


# ---------------------------------------------------------------------------
# 8. oz-f18-prop-payphone-booth-eerie (2x3 = 32x48, tall_furniture)
# ---------------------------------------------------------------------------


def build_payphone_booth_eerie() -> Canvas:
    """Glass-and-steel Korean public phone booth glowing eerie pale-teal/reddish inside, receiver dangling."""
    cv = Canvas(32, 48)

    # Ground shadow + concrete pad base
    draw_ground_shadow_rect(cv, 6, 40, 25, 45, shift_x=2, shift_y=1)
    cv.rect(5, 42, 26, 45, C("pavement", 0))
    cv.hline(6, 25, 42, C("concrete", 4))
    cv.hline(6, 25, 43, C("concrete", 2))

    # 3/4 Domed Aluminum & Navy Header Canopy (x=5..26, y=3..14 -> ~26% of booth height!)
    # Domed top crown (y=3..9)
    for y in range(3, 10):
        inset = 2 if y == 3 else (1 if y == 4 else 0)
        for x in range(5 + inset, 27 - inset):
            if x in (5 + inset, 26 - inset) or y == 3:
                cv.p(x, y, C("steel", 0) if x > 15 else C("steel", 1))
            else:
                # Brushed silver 3/4 roof deck with top-left highlight
                tone = 6 if (y <= 5 and x < 16) else (5 if x < 18 else (4 if x < 23 else 3))
                if x in (11, 20):  # roof panel seam ribs
                    tone = max(2, tone - 1)
                cv.p(x, y, C("steel", tone))

    # Dark Navy Fascia Band around canopy front & side (y=10..13, ZERO text/letters!)
    cv.rect(5, 10, 26, 13, C("navy", 0))
    cv.rect(6, 10, 22, 12, C("navy", 2))
    cv.rect(23, 10, 25, 12, C("navy", 1))
    # Lit graphic strip & pure curved telephone handset icon in center of header (x=11..18, y=10..12, ZERO text!)
    cv.rect(10, 10, 19, 12, C("teal", 4))
    cv.hline(11, 18, 11, C("white", 6))
    # Tiny handset silhouette inside glowing plaque: two earpieces + bridge
    cv.p(12, 11, C("navy", 1))
    cv.p(17, 11, C("navy", 1))
    cv.hline(13, 16, 10, C("navy", 1))

    # Booth Interior Chamber (x=6..25, y=14..41)
    # Eerie supernatural dual lighting: ghostly pale-teal ceiling fluorescent at top + crimson glow below!
    for y in range(14, 42):
        ry = (y - 14) / 27.0
        for x in range(6, 26):
            if y <= 15:
                # Glowing pale-teal ceiling diffuser!
                cv.p(x, y, C("teal", 5 if 9 <= x <= 20 else 3))
            elif ry < 0.48:
                # Upper eerie pale-teal/cyan glass glow
                cv.p(x, y, C("teal", 4 if 10 <= x <= 19 else 2) if ry < 0.28 else C("glass", 4 if x < 20 else 2))
            elif ry < 0.74:
                # Transition from cold glass to eerie reddish-crimson interior haze!
                cv.p(x, y, C("red", 2 if 11 <= x <= 19 else 1) if (x + y) % 2 == 0 else C("glass", 2))
            else:
                # Stainless steel lower kick-panels + dark crimson floor reflection
                if y >= 38:
                    cv.p(x, y, C("steel", 3 if x < 18 else 2))
                else:
                    cv.p(x, y, C("red", 3 if 12 <= x <= 18 else 1))

    # Interior Korean Public Payphone Box mounted on back wall (x=11..18, y=18..29)
    cv.rect(11, 18, 18, 29, C("steel", 0))
    cv.rect(12, 19, 17, 28, C("blue", 2))
    cv.vline(12, 19, 28, C("steel", 4))
    # Glowing pale-teal LCD screen (2x2 px, ZERO digits) & tiny keypad dot grid
    cv.rect(14, 20, 16, 21, C("teal", 5))
    for ky in (23, 25):
        for kx in (14, 16):
            cv.p(kx, ky, C("white", 5))
    # Empty cradle hook on left side of phone (x=10..11, y=22)
    cv.p(10, 22, C("steel", 5))
    # Stainless directory shelf beneath phone (x=9..20, y=29..30)
    cv.hline(9, 20, 29, C("steel", 5))
    cv.hline(9, 20, 30, C("steel", 2))

    # DANGLING RECEIVER OFF THE HOOK! Swinging mid-air below shelf on coiled cord (x=10..12, y=23..37)!
    for cy_cord in range(23, 35):
        cx_cord = 11 + (cy_cord % 2)
        cv.p(cx_cord, cy_cord, C("kuro", 0))
    # Dangling handset at bottom of cord (x=10..12, y=34..37) with eerie red glint!
    cv.p(10, 34, C("blue", 3))
    cv.p(11, 35, C("blue", 4))
    cv.p(11, 36, C("blue", 2))
    cv.p(12, 37, C("maple", 4))  # eerie red glow / stain on mouthpiece!

    # Eerie crimson hand-smudge / occult stain on inside of front-right glass pane (x=18..20, y=25..28)
    cv.p(19, 25, C("red", 3))
    cv.rect(18, 26, 20, 27, C("maple", 4))
    cv.p(19, 28, C("red", 2))
    cv.p(18, 29, C("maple", 3))

    # Crisp Brushed Aluminum Structural Posts & Glass Mullions (drawn IN FRONT of interior!)
    # Outer vertical corner posts: front-left (x=6), door-hinge (x=9), front-right (x=22), back-right (x=25)
    for px, lit in ((6, 5), (9, 4), (22, 5), (25, 2)):
        cv.vline(px, 13, 42, C("steel", lit))
    cv.vline(5, 13, 42, C("steel", 0))
    cv.vline(26, 13, 42, C("steel", 0))

    # Horizontal glass door mullions at y=26 and y=37 + door handle
    cv.hline(6, 25, 26, C("steel", 3))
    cv.hline(6, 25, 37, C("steel", 4))
    cv.vline(20, 24, 28, C("steel", 6))  # vertical chrome door pull handle

    # Crisp diagonal exterior glass reflections across front panes (binary alpha=255!)
    cv.line(11, 17, 14, 14, C("glass", 6))
    cv.line(16, 35, 20, 31, C("pink", 4))

    return cv


# ---------------------------------------------------------------------------
# 9. oz-f18-prop-bus-stop-shelter (4x3 = 64x48, structure)
# ---------------------------------------------------------------------------


def build_bus_stop_shelter() -> Canvas:
    """Modern glass-roofed Korean city bus stop shelter with bench, cracked route diagram & quarantine tape."""
    cv = Canvas(64, 48)

    # Ground shadow under main shelter platform + right-side curbside bus-stop totem
    draw_ground_shadow_rect(cv, 2, 38, 51, 44, shift_x=2, shift_y=2)
    draw_ground_shadow_rect(cv, 54, 40, 60, 45, shift_x=1, shift_y=1)

    # Raised concrete shelter platform slab (x=2..51, y=38..44)
    cv.rect(2, 38, 51, 44, C("pavement", 0))
    for y in range(38, 42):
        for x in range(3, 51):
            is_joint = x % 8 == 0
            cv.p(x, y, C("pavement", 2 if is_joint else (4 if y <= 39 else 3)))
    # Yellow tactile paving blister strip along front curb edge (y=42) + dark curb face (y=43)
    for x in range(4, 50):
        cv.p(x, 42, C("cha", 6 if x % 2 == 0 else 5))
        cv.p(x, 43, C("concrete", 2))

    # --- 3/4 Cantilevered Smoked-Glass & Steel Shelter Roof (x=2..51, y=3..16 -> 14px = 33% height!) ---
    cv.rect(2, 3, 51, 16, C("steel", 0))
    cv.hline(3, 50, 3, C("steel", 5))
    cv.hline(3, 50, 4, C("steel", 4))

    # 4 Framed Glass Skylight Bays across roof top (y=5..13)
    bay_bounds = [(4, 14), (16, 26), (28, 38), (40, 49)]
    for b_idx, (bx0, bx1) in enumerate(bay_bounds):
        # Mullion divider between bays
        if b_idx > 0:
            cv.vline(bx0 - 1, 4, 13, C("steel", 4))
            cv.vline(bx0 - 2, 4, 13, C("steel", 2))
        for y in range(5, 14):
            for x in range(bx0, bx1 + 1):
                if y == 5 or x == bx0:
                    cv.p(x, y, C("glass", 2))
                else:
                    # Smoked blue-teal skylight with crisp diagonal sky reflection (like gold anchor!)
                    diag = (x - bx0) + (y - 5)
                    if b_idx == 2 and 4 <= (x - bx0) <= 7 and 3 <= (y - 5) <= 6:
                        # Cracked/missing skylight hole in 3rd bay!
                        cv.p(x, y, C("ink", 0) if (x + y) % 2 else C("glass", 6))
                    elif diag in (5, 6):
                        cv.p(x, y, C("glass", 6))
                    elif diag in (4, 7, 10):
                        cv.p(x, y, C("glass", 5))
                    elif y < 9:
                        cv.p(x, y, C("glass", 4))
                    else:
                        cv.p(x, y, C("glass", 3))

    # Front Transit Fascia Trim Band (y=14..16, green/blue Korean city bus color strip, ZERO text!)
    cv.hline(3, 50, 14, C("teal", 4))
    cv.hline(3, 50, 15, C("blue", 3))
    cv.hline(3, 50, 16, C("navy", 0))
    # Graphic route color blocks on left & amber hazard beacon on right (pure rectangles, ZERO text)
    cv.rect(5, 14, 7, 15, C("white", 6))
    cv.rect(46, 14, 48, 15, C("cha", 7))

    # --- Back Wall Structure (x=4..49, y=17..38) ---
    cv.rect(4, 17, 49, 38, C("kuro", 0))
    # Rear dark steel structural columns
    for cx_col in (4, 21, 35, 49):
        cv.vline(cx_col, 17, 38, C("steel", 2))
        cv.vline(cx_col + 1, 17, 38, C("steel", 1))

    # Left Bay (x=6..20, y=18..35): Cracked Backlit Route-Diagram Panel (pure colored lines, ZERO text!)
    cv.rect(6, 18, 20, 35, C("steel", 2))
    cv.rect(7, 19, 19, 34, C("white", 5))
    # Orange transit header strip at top of map box (no letters!)
    cv.rect(7, 19, 19, 21, C("cha", 6))
    cv.p(9, 20, C("white", 6))
    cv.p(13, 20, C("white", 6))
    cv.p(17, 20, C("white", 6))
    # Pure colored branching transit lines on pale map background:
    # Blue trunk line, Green loop line, Red transfer hub!
    cv.line(8, 29, 18, 24, C("blue", 4))
    cv.line(8, 24, 16, 32, C("green", 3))
    cv.line(12, 22, 12, 33, C("cha", 5))
    cv.rect(11, 26, 13, 28, C("maple", 4))  # central red transfer node
    cv.p(12, 27, C("white", 6))
    # Jagged diagonal crack across route lightbox + dim flickering dark bottom-right corner!
    for y in range(28, 35):
        for x in range(14, 20):
            if (x - 14) + (y - 28) >= 4:
                cv.p(x, y, C("coolwhite", 2))
    cv.line(14, 19, 19, 29, C("kuro", 1))
    cv.line(14, 24, 9, 32, C("steel", 3))

    # Middle & Right Back Glass Bays (x=22..34 and x=36..48, y=18..36)
    for gx0, gx1 in ((22, 34), (36, 48)):
        for y in range(18, 37):
            for x in range(gx0, gx1 + 1):
                if y == 28:
                    cv.p(x, y, C("steel", 3))  # mid horizontal rail
                else:
                    diag = (x - gx0) + (y - 18)
                    tone = 4 if diag in (7, 8) else (2 if y < 28 else 1)
                    cv.p(x, y, C("glass", tone))
    # Shattered spiderweb crack in right glass bay (around x=42, y=23) + yellow talisman!
    cv.line(39, 20, 45, 26, C("glass", 6))
    cv.line(45, 20, 39, 26, C("glass", 5))
    cv.p(42, 23, C("ink", 0))
    draw_talisman_strip(cv, 37, 21, h=5)

    # Side glass windscreens on left (x=3..4, y=17..39) & right (x=49..50, y=17..39)
    for sx in (3, 50):
        cv.vline(sx, 17, 40, C("steel", 4 if sx == 3 else 2))
        for sy in range(18, 39):
            cv.p(sx + (1 if sx == 3 else -1), sy, C("glass", 4 if sy % 5 == 0 else 2))

    # --- 3/4 Slatted Wooden & Steel Transit Bench inside shelter (x=19..44, y=29..40) ---
    # Steel bench legs + shadow on platform
    for lx in (21, 32, 42):
        cv.rect(lx, 36, lx + 1, 40, C("steel", 1))
        cv.p(lx, 37, C("steel", 4))
    # Backrest slats (y=29..33)
    cv.rect(19, 29, 44, 33, C("wood", 0))
    cv.hline(20, 43, 30, C("cedar", 5))
    cv.hline(20, 43, 32, C("cedar", 4))
    # Seat plane in 3/4 depth (y=34..36)
    cv.rect(18, 34, 45, 36, C("wood", 0))
    cv.hline(19, 44, 34, C("cedar", 6))
    cv.hline(19, 44, 35, C("cedar", 4))
    # Cast-iron armrests at ends
    cv.vline(19, 31, 36, C("steel", 4))
    cv.vline(44, 31, 36, C("steel", 2))

    # --- Criss-Crossing Yellow Quarantine Tape across front opening (x=4..50, y=21..36, ZERO text!) ---
    # Tape 1: top-left (4, 22) -> bottom-right (50, 34)
    # Tape 2: bottom-left (4, 33) -> top-right (50, 23)
    for x in range(4, 51):
        t = (x - 4) / 46.0
        y1 = int(round(22 + t * 12))
        y2 = int(round(33 - t * 10))
        for ty in (y1, y2):
            is_tick = (x % 4 == 0)
            cv.p(x, ty, C("kuro", 0) if is_tick else C("cha", 7))
            cv.p(x, ty + 1, C("kuro", 1) if is_tick else C("cha", 5))

    # Toppled orange-red traffic cone on front-left curb (x=7..13, y=38..42)
    cv.rect(7, 39, 8, 42, C("kuro", 1))  # rubber square base on edge
    cv.line(9, 39, 13, 41, C("aka", 5))
    cv.line(9, 41, 13, 41, C("aka", 3))
    cv.p(10, 40, C("white", 6))  # white reflective collar stripe

    # --- Right-side Curbside Bus-Stop Info Totem Pylon (x=54..60, y=13..44, ZERO text!) ---
    # Rounded blue/white transit header sign (x=54..60, y=13..22)
    cv.rect(54, 14, 60, 22, C("navy", 0))
    cv.hline(55, 59, 13, C("blue", 4))
    cv.rect(55, 14, 59, 16, C("blue", 4))
    cv.rect(55, 17, 59, 21, C("white", 6))
    # Pure graphic front-bus pictogram (3x3 px bus silhouette + 2 headlights, ZERO letters!)
    cv.rect(56, 18, 58, 20, C("blue", 3))
    cv.hline(56, 58, 18, C("glass", 5))
    # Twin grey steel totem posts + schedule graphic panel + concrete pedestal
    cv.rect(55, 22, 59, 41, C("steel", 1))
    cv.vline(56, 22, 41, C("steel", 5))
    cv.vline(58, 22, 41, C("steel", 3))
    # Colored route bar placard (y=26..33)
    cv.rect(55, 26, 59, 33, C("white", 5))
    cv.hline(55, 59, 26, C("cha", 6))
    cv.hline(56, 58, 28, C("blue", 4))
    cv.hline(56, 58, 30, C("green", 3))
    cv.hline(56, 58, 32, C("maple", 4))
    # Totem stone base
    cv.rect(54, 41, 60, 45, C("concrete", 0))
    cv.hline(55, 59, 41, C("concrete", 4))
    cv.rect(55, 42, 59, 44, C("concrete", 2))

    return cv


# ---------------------------------------------------------------------------
# 10. oz-f18-prop-school-iron-gate (5x3 = 80x48, structure)
# ---------------------------------------------------------------------------


def build_school_iron_gate() -> Canvas:
    """Brick-pillar Korean high-school entrance gate with wrought-iron bars chained shut & plank barricades."""
    cv = Canvas(80, 48)

    # Ground shadows under heavy brick pillars + thin iron gate ground shadow
    draw_ground_shadow_rect(cv, 2, 37, 15, 44, shift_x=2, shift_y=2)
    draw_ground_shadow_rect(cv, 64, 37, 77, 44, shift_x=2, shift_y=2)
    cv.hline(16, 65, 44, C("asphalt", 0))
    cv.hline(17, 65, 45, C("pavement", 0))

    # Helper to build Left (x=2..15) and Right (x=64..77) Korean High-School Brick Gate Pillars
    def draw_brick_pillar(px0: int, px1: int, lamp_lit: bool, has_plaque: bool) -> None:
        cx_p = (px0 + px1) // 2

        # Globular milk-glass gatepost lamp on iron collar (y=2..7)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 3:
                    lx, ly = cx_p + dx, 4 + dy
                    if lamp_lit:
                        cv.p(lx, ly, C("yellow", 5 if (dx + dy <= 0) else 4))
                    else:
                        cv.p(lx, ly, C("coolwhite", 5 if (dx + dy < 0) else 2))
        if not lamp_lit:
            cv.p(cx_p + 1, 4, C("ink", 0))  # cracked dark hole in dead globe lamp!
        cv.rect(cx_p - 2, 7, cx_p + 2, 8, C("steel", 2))

        # 3/4 Stepped Granite Capstone on top of brick pillar (x=px0-1..px1+1, y=8..14)
        gx0, gx1 = max(0, px0 - 1), min(79, px1 + 1)
        cv.rect(gx0, 8, gx1, 14, C("stone", 0))
        # Top sunlit granite plane (y=9..11)
        for y in range(9, 12):
            for x in range(gx0 + 1, gx1):
                cv.p(x, y, C("stone", 6 if (y == 9 and x < cx_p + 2) else 5))
        # Front granite cornice face (y=12..13)
        cv.hline(gx0 + 1, gx1 - 1, 12, C("stone", 4))
        cv.hline(gx0 + 1, gx1 - 1, 13, C("stone", 2))

        # Red-brick shaft (y=14..40) with running-bond mortar joints & 3/4 right-side shadow plane!
        cv.rect(px0, 14, px1, 40, C("brick", 0))
        for y in range(15, 40):
            is_mortar_h = (y % 3 == 0)
            row_idx = y // 3
            for x in range(px0 + 1, px1):
                is_right_face = (x >= px1 - 2)
                is_mortar_v = ((x + (row_idx % 2) * 3) % 5 == 0)
                if is_mortar_h or is_mortar_v:
                    cv.p(x, y, C("concrete", 2 if is_right_face else 3))
                else:
                    n = _hnoise(x, y, 101) % 4
                    if is_right_face:
                        cv.p(x, y, C("brick", 1 if n == 0 else 2))
                    elif x <= px0 + 2:
                        cv.p(x, y, C("brick", 5 if n > 0 else 4))
                    else:
                        cv.p(x, y, C("brick", 4 if n > 1 else 3))

        # Vertical carved stone school nameplate recess on right pillar (pure blank weathered granite, ZERO text!)
        if has_plaque:
            cv.rect(cx_p - 2, 18, cx_p + 1, 33, C("stone", 1))
            for py in range(19, 33):
                for px in range(cx_p - 1, cx_p + 1):
                    cv.p(px, py, C("stone", 4 if px == cx_p - 1 else 3))
            # Subtle moss/crack across blank stone nameplate
            cv.p(cx_p, 24, C("moss", 2))
            cv.p(cx_p - 1, 25, C("moss", 3))

        # Granite plinth base at pillar foot (y=40..44)
        cv.rect(gx0, 40, gx1, 44, C("stone", 0))
        cv.hline(gx0 + 1, gx1 - 1, 40, C("stone", 5))
        cv.rect(gx0 + 1, 41, gx1 - 1, 43, C("stone", 3))
        cv.vline(gx1 - 1, 41, 43, C("stone", 1))

    draw_brick_pillar(2, 15, lamp_lit=True, has_plaque=False)
    draw_brick_pillar(64, 77, lamp_lit=False, has_plaque=True)

    # --- Double Arched Wrought-Iron Gate Leaves (x=16..39 and x=40..63, y=7..43) ---
    # Iron hinges anchoring gate leaves to brick pillars
    for hy in (17, 36):
        cv.hline(15, 17, hy, C("steel", 3))
        cv.hline(62, 64, hy, C("steel", 3))

    # Central double meeting stiles (x=38..39 and x=40..41)
    for sx, tone in ((16, 3), (38, 4), (39, 1), (40, 4), (41, 1), (63, 2)):
        top_arch_y = int(round(14 - math.sin(((sx - 16) / 47.0) * math.pi) * 6.0))
        cv.vline(sx, top_arch_y, 43, C("kuro", tone))

    # Arched top rail + second frieze rail + mid rail + solid bottom kick-plate!
    for x in range(16, 64):
        arch_y = int(round(14 - math.sin(((x - 16) / 47.0) * math.pi) * 6.0))
        cv.p(x, arch_y, C("steel", 4))
        cv.p(x, arch_y + 1, C("kuro", 1))
        cv.p(x, arch_y + 4, C("kuro", 3))
        # Mid rail at y=28..29
        if x != 39:
            cv.p(x, 28, C("steel", 3))
            cv.p(x, 29, C("kuro", 1))
            # Lower decorative sheet-iron kick-plate (y=39..42)
            cv.p(x, 39, C("steel", 3))
            cv.p(x, 40, C("kuro", 2))
            cv.p(x, 41, C("kuro", 1))
            cv.p(x, 42, C("kuro", 0))

    # Vertical wrought-iron bars every 3px (leaving 2px transparent gaps so alley/schoolyard ground shows through!)
    for bx in range(19, 62, 3):
        if bx in (38, 39, 40, 41):
            continue
        arch_y = int(round(14 - math.sin(((bx - 16) / 47.0) * math.pi) * 6.0))
        # Spearhead finial tip rising 3px above arched rail!
        cv.p(bx, arch_y - 3, C("steel", 6))
        cv.hline(bx - 1, bx + 1, arch_y - 2, C("steel", 4))
        cv.p(bx, arch_y - 1, C("kuro", 2))
        # Vertical bar down to kick-plate
        for y in range(arch_y + 2, 39):
            cv.p(bx, y, C("kuro", 3 if bx < 40 else 2))
        # Tiny iron ring ornament between top arch rails
        if (bx // 3) % 2 == 0:
            cv.p(bx + 1, arch_y + 2, C("steel", 3))
            cv.p(bx + 1, arch_y + 3, C("steel", 2))

    # --- Barricade Planks nailed diagonally & horizontally across gate bars! ---
    def draw_plank(x0: int, y0: int, x1: int, y1: int, ramp: str = "cedar") -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(steps + 1):
            px = int(round(x0 + (x1 - x0) * i / max(1, steps)))
            py = int(round(y0 + (y1 - y0) * i / max(1, steps)))
            cv.p(px, py - 1, C("wood", 0))
            cv.p(px, py, C(ramp, 5 if i < steps * 0.6 else 4))
            cv.p(px, py + 1, C(ramp, 3))
            cv.p(px, py + 2, C("wood", 1))
        # Iron nail heads at plank ends
        cv.p(x0 + 1, y0, C("steel", 2))
        cv.p(x1 - 1, y1, C("steel", 2))

    # Left gate diagonal plank + Right gate counter-diagonal plank + long horizontal brace
    draw_plank(17, 22, 37, 35, "cedar")
    draw_plank(42, 35, 62, 23, "floorwood")
    draw_plank(25, 31, 54, 30, "cedar")

    # --- Heavy Steel Chain & Brass Padlock wrapped tightly around center meeting stiles (x=35..44, y=23..35) ---
    # Continuous thick iron chain X-wrap & horizontal binding loops over central stiles & planks
    for cx_ch in range(35, 45):
        t = cx_ch - 35  # 0..9
        y_a = 25 + (t * 5) // 9
        y_b = 30 - (t * 5) // 9
        link_hi = (cx_ch % 2 == 0)
        for cy_ch in (y_a, y_b, 28):
            cv.p(cx_ch, cy_ch - 1, C("kuro", 0))
            cv.p(cx_ch, cy_ch, C("steel", 6 if link_hi else 4))
            cv.p(cx_ch, cy_ch + 1, C("steel", 2 if link_hi else 1))

    # Chunky brass padlock hanging at center (x=38..41, y=30..35)
    cv.rect(38, 30, 41, 35, C("kuro", 0))
    cv.hline(39, 40, 29, C("steel", 6))
    cv.p(38, 30, C("steel", 5))
    cv.p(41, 30, C("steel", 3))
    cv.rect(38, 31, 41, 34, C("cha", 6))
    cv.hline(38, 40, 31, C("cha", 7))
    cv.vline(41, 31, 34, C("cha", 4))
    cv.p(39, 32, C("kuro", 0))  # keyhole dot
    cv.p(39, 33, C("kuro", 1))

    # Two sandbags bracing center gate bottom + fluttering yellow quarantine ribbon on left bar
    draw_sandbag(cv, 36, 42, w=9, h=4, seed=10)
    draw_sandbag(cv, 44, 42, w=9, h=4, seed=11)
    for ry in range(19, 25):
        cv.p(22 + (1 if ry >= 22 else 0), ry, C("cha", 7 if ry < 23 else 5))

    return cv


# ---------------------------------------------------------------------------
# 11. oz-f18-prop-school-statue-plinth (2x3 = 32x48, tall_furniture)
# ---------------------------------------------------------------------------


def build_school_statue_plinth() -> Canvas:
    """Classic weathered bronze/stone reading-student statue on granite plinth with creepy red charm cord."""
    cv = Canvas(32, 48)

    # 2-tone ground contact shadow
    draw_ground_shadow_rect(cv, 4, 39, 26, 45, shift_x=2, shift_y=1)

    # --- Stepped Granite Plinth (x=4..27, y=24..45) ---
    # Step 1 (Lowest widest granite slab: x=4..27, y=40..45)
    cv.rect(4, 40, 27, 45, C("stone", 0))
    cv.hline(5, 26, 40, C("stone", 5))
    cv.hline(5, 26, 41, C("stone", 4))
    for y in range(42, 45):
        for x in range(5, 27):
            cv.p(x, y, C("stone", 1 if x >= 24 else (3 if x < 17 else 2)))
    # Damp green schoolyard moss patches creeping on lower step corners
    for mx, my in ((5, 43), (6, 44), (7, 44), (23, 44), (24, 43)):
        cv.p(mx, my, C("moss", 3 if mx < 10 else 2))

    # Step 2 (Mid collar molding: x=6..25, y=37..40)
    cv.rect(6, 37, 25, 40, C("stone", 0))
    cv.hline(7, 24, 37, C("stone", 5))
    cv.rect(7, 38, 24, 39, C("stone", 3))
    cv.vline(24, 38, 39, C("stone", 1))

    # Main Tall Granite Pedestal Shaft (x=7..24, y=24..37)
    cv.rect(7, 24, 24, 37, C("stone", 0))
    # 3/4 Sunlit Granite Top Platform (y=24..27) where statue sits
    for y in range(25, 28):
        for x in range(8, 24):
            cv.p(x, y, C("stone", 6 if (y == 25 and x < 19) else (5 if x < 21 else 4)))
    # Front & shaded right pedestal faces (y=28..36)
    for y in range(28, 37):
        for x in range(8, 24):
            if x >= 22:
                cv.p(x, y, C("stone", 1 if x == 23 else 2))
            else:
                n = _hnoise(x, y, 111) % 5
                cv.p(x, y, C("stone", 4 if (x < 16 and n > 0) else 3))

    # Dark polished granite dedication plaque inset on front (x=10..19, y=30..35, ZERO text/letters!)
    cv.rect(10, 30, 19, 35, C("asphalt", 0))
    for y in range(31, 35):
        for x in range(11, 19):
            cv.p(x, y, C("asphalt", 3 if (x + y == 42) else 2))

    # --- Seated Bronze-Verdigris "Reading Girl" Statue (`독서하는 소녀상`, x=9..22, y=3..26) ---
    # Bronze cubic seat block behind/under her skirt (x=10..20, y=18..25)
    cv.rect(10, 18, 20, 25, C("moss", 0))
    cv.rect(11, 19, 19, 24, C("moss", 2))

    # Pleated skirt draped over knees (x=11..20, y=17..23) & twin lower legs/shoes on plinth (y=23..26)
    for y in range(17, 24):
        for x in range(11, 20):
            if x in (11, 19):
                cv.p(x, y, C("foliage", 0))
            else:
                pleat = (x % 2 == 0)
                if y == 17:
                    # Sunlit lap/knees top!
                    cv.p(x, y, C("moss", 5 if x < 16 else 4))
                else:
                    cv.p(x, y, C("moss", 3 if pleat else 2))
    # Calves & classic school shoes resting side-by-side at (13..14, 23..26) and (16..17, 23..26)
    for lx in (13, 16):
        cv.vline(lx, 23, 25, C("moss", 4))
        cv.vline(lx + 1, 23, 25, C("moss", 1))
        cv.rect(lx, 25, lx + 1, 26, C("cha", 1))  # dark bronze shoes
        cv.p(lx, 25, C("cha", 3))

    # Torso, sailor-collar shoulders & arms cradling open book (x=10..20, y=10..17)
    for y in range(10, 17):
        xl = 11 if y == 10 else 10
        xr = 19 if y == 10 else 20
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                cv.p(x, y, C("foliage", 0))
            elif y <= 12:
                # Sunlit bronze-patina shoulders & collar
                cv.p(x, y, C("moss", 5 if x <= 14 else (4 if x <= 17 else 2)))
            else:
                cv.p(x, y, C("moss", 4 if x <= 13 else (3 if x <= 17 else 1)))
    # Warm bronze specular highlight on left shoulder!
    cv.p(12, 10, C("cha", 5))
    cv.p(13, 11, C("cha", 4))

    # Open Book held flat-angled on her lap (x=11..19, y=14..17, ZERO text!)
    cv.rect(11, 14, 19, 17, C("foliage", 0))
    # Left & right open pages + center spine crease
    cv.rect(12, 14, 14, 16, C("straw", 5))
    cv.vline(15, 14, 16, C("moss", 2))
    cv.rect(16, 14, 18, 16, C("straw", 4))
    #Bronze hands holding left & right edges of book
    cv.p(11, 15, C("cha", 4))
    cv.p(19, 15, C("cha", 3))

    # Bowed Bob-Cut Head looking down at the book (cx=15, x=12..18, y=3..10)
    for y in range(3, 11):
        for x in range(12, 19):
            d = math.hypot((x - 15.0) / 3.3, (y - 6.5) / 3.6)
            if d > 1.02:
                continue
            if d > 0.80:
                cv.p(x, y, C("foliage", 0))
            elif y >= 8 and 14 <= x <= 16:
                # Downcast patinated face
                cv.p(x, y, C("moss", 4 if x == 14 else 3))
            else:
                # Bobbed bronze hair with sunlit crown at top-left!
                if x <= 15 and y <= 6:
                    cv.p(x, y, C("moss", 5) if (x == 14 and y == 4) else C("moss", 4))
                else:
                    cv.p(x, y, C("moss", 2 if y > 6 else 3))
    # Warm bronze glint on crown of head
    cv.p(14, 4, C("cha", 5))

    # --- Creepy Occult Red Straw Charm Cord (`붉은 금줄·한지 코사리`) draped over statue & plinth! ---
    # Draped over right shoulder, across chest, and coiled twice around granite plinth neck (y=26..33)!
    red_drape = [(17, 10), (16, 12), (14, 13), (12, 17), (10, 21), (9, 25), (8, 27)]
    for rx, ry in red_drape:
        cv.p(rx, ry, C("maple", 4 if rx % 2 == 0 else 5))
    # Double red/straw binding cord knotted tightly around upper granite plinth (y=28..29)
    for x in range(7, 25):
        twist = (x % 3 == 0)
        cv.p(x, 28, C("straw", 4) if twist else C("maple", 4))
        cv.p(x, 29, C("red", 2) if twist else C("maple", 3))
    # Hanging white folded hanji charm paper strips (`코사리`) & crimson charm tassel on front!
    for hx in (11, 15, 20):
        cv.vline(hx, 29, 32, C("white", 6 if hx == 11 else 5))
        cv.p(hx + 1, 31, C("white", 3))
    # Long blood-red charm cord tail dangling down front-right of plinth
    cv.vline(17, 29, 36, C("maple", 4))
    cv.p(18, 36, C("red", 2))

    return cv


# ---------------------------------------------------------------------------
# 12. oz-f18-prop-soccer-goal-barricade (4x3 = 64x48, structure)
# ---------------------------------------------------------------------------


def build_soccer_goal_barricade() -> Canvas:
    """White steel schoolyard soccer goal net dragged forward and reinforced with stacked desks & tires."""
    cv = Canvas(64, 48)

    # Ground shadow under goal base rails, stacked desks, and tire piles
    draw_ground_shadow_rect(cv, 6, 33, 57, 43, shift_x=2, shift_y=2)

    # --- Rear & Side 3/4 Soccer Goal Ground Frame + Nylon Mesh Netting (drawn FIRST, behind front posts & barricade!) ---
    # Rear ground crossbar (x=10..53, y=31..32) & side ground runbacks angling forward to (5, 40) and (58, 40)
    cv.hline(10, 53, 31, C("coolwhite", 3))
    cv.hline(10, 53, 32, C("coolwhite", 1))
    cv.line(5, 40, 10, 31, C("coolwhite", 3))
    cv.line(58, 40, 53, 31, C("coolwhite", 2))

    # Top-back depth support elbows (angling from front crossbar y=7 back-up/in to y=4..5, x=9..54!)
    # Wait: in 3/4 top-down, the BACK of the goal is NORTH (smaller y)!
    # Let's make sure the 3/4 depth is 100% physically accurate:
    # Back of goal = NORTH (y=3..31, x=9..54), Front crossbar & posts = SOUTH-FOREWARD (y=8..41, x=5..58)!
    # Clear and redraw rear frame cleanly in true 3/4 north-receding perspective:
    cv = Canvas(64, 48)
    draw_ground_shadow_rect(cv, 5, 32, 58, 43, shift_x=2, shift_y=2)

    # Rear ground bar at NORTH-bottom of net (x=9..54, y=30..31)
    cv.hline(9, 54, 30, C("coolwhite", 3))
    cv.hline(9, 54, 31, C("coolwhite", 1))
    # Left & right bottom side-bars connecting rear (9,30)/(54,30) forward-south to front posts (5,40)/(58,40)
    cv.line(9, 30, 5, 40, C("coolwhite", 4))
    cv.line(10, 30, 6, 40, C("coolwhite", 1))
    cv.line(54, 30, 58, 40, C("coolwhite", 3))
    cv.line(55, 30, 59, 40, C("coolwhite", 1))

    # Rear top net-support bar at NORTH-top (x=9..54, y=3..4) + diagonal back stays down to (9,30)/(54,30)
    cv.hline(9, 54, 3, C("white", 5))
    cv.hline(9, 54, 4, C("coolwhite", 2))
    cv.line(9, 4, 9, 30, C("coolwhite", 3))
    cv.line(54, 4, 54, 30, C("coolwhite", 2))

    # 3/4 Top Roof Nylon Mesh Netting (spanning from rear top y=4 down-south to front crossbar y=9!)
    for y in range(4, 10):
        t = (y - 4) / 5.0
        xl = int(round(9 - t * 4))
        xr = int(round(54 + t * 4))
        for x in range(xl + 1, xr):
            if (x + y) % 3 == 0 or (x - y) % 4 == 0:
                # Torn gap in upper-right roof net (x=42..47)
                if 42 <= x <= 47 and y >= 6:
                    continue
                cv.p(x, y, C("coolwhite", 4 if y <= 6 else 3))

    # Rear Vertical/Sloped Nylon Net Curtain (x=9..54, y=5..30) with torn zombie breach hole on right!
    for y in range(5, 30):
        for x in range(10, 54):
            # Torn jagged breach hole around (43..50, 14..25)
            if 43 <= x <= 50 and 14 <= y <= 25 and abs((x - 46)) + abs((y - 19)) < 7:
                continue
            if (x + y) % 4 == 0:
                cv.p(x, y, C("coolwhite", 2 if x < 40 else 1))
            elif (x - y) % 4 == 0 and y % 2 == 0:
                cv.p(x, y, C("steel", 3))
    # Left & right side net triangles
    for y in range(6, 38):
        for x in range(6, 10):
            if y < 40 - (x - 5) * 2 and (x + y) % 3 == 0:
                cv.p(x, y, C("coolwhite", 3))
        for x in range(54, 58):
            if y < 40 - (58 - x) * 2 and (x + y) % 3 == 0:
                cv.p(x, y, C("coolwhite", 2))

    # Top side-elbows connecting rear top (9,3)/(54,3) forward to front crossbar corners (5,8)/(58,8)
    cv.line(9, 3, 5, 8, C("white", 6))
    cv.line(10, 4, 6, 9, C("coolwhite", 2))
    cv.line(54, 3, 58, 8, C("white", 5))
    cv.line(53, 4, 57, 9, C("coolwhite", 2))

    # --- Barricade Contents Packed into the Goal Mouth (y=18..43, x=8..55) ---
    # Helper: 3/4 Korean Wooden Classroom Desk (`학교 책상`, laminated wood top + grey steel tubular legs)
    def draw_school_desk(dx0: int, dy0: int, w: int = 13, h_top: int = 5, leg_h: int = 6, tilted: bool = False) -> None:
        # Steel tubular legs
        for lx in (dx0 + 1, dx0 + w - 2):
            cv.vline(lx, dy0 + h_top, dy0 + h_top + leg_h, C("steel", 3 if lx == dx0 + 1 else 1))
        # Under-desk metal book-box shelf
        cv.rect(dx0 + 1, dy0 + h_top, dx0 + w - 2, dy0 + h_top + 2, C("steel", 2))
        # 3/4 Wooden Desktop Slab
        cv.rect(dx0, dy0, dx0 + w - 1, dy0 + h_top, C("wood", 0))
        for y in range(dy0 + 1, dy0 + h_top):
            for x in range(dx0 + 1, dx0 + w - 1):
                tone = 6 if (y == dy0 + 1 and not tilted) else (5 if x < dx0 + w - 4 else 4)
                cv.p(x, y, C("cedar", tone))
        cv.hline(dx0 + 1, dx0 + w - 2, dy0 + h_top, C("floorwood", 2))

    # Back tier of stacked classroom desks & chairs inside goal mouth
    draw_school_desk(12, 24, w=13, h_top=5, leg_h=7)
    draw_school_desk(26, 25, w=13, h_top=5, leg_h=7)
    # Second-tier desk stacked precariously on top of the first two!
    draw_school_desk(18, 17, w=14, h_top=5, leg_h=6, tilted=True)
    # Upended classroom chair on top-right of desk pile (x=33..39, y=18..25)
    cv.rect(33, 20, 39, 24, C("wood", 0))
    cv.rect(34, 21, 38, 23, C("floorwood", 4))
    cv.vline(34, 16, 21, C("steel", 4))  # upturned chair legs!
    cv.vline(38, 16, 21, C("steel", 3))

    # Stacked Old Tires wedged on the right side of goal mouth (x=40..55, y=24..42)
    draw_tire_34(cv, 46, 36, rx=5.5, ry=3.5)
    draw_tire_34(cv, 45, 32, rx=5.3, ry=3.4)
    draw_tire_34(cv, 47, 28, rx=5.0, ry=3.2)
    draw_tire_34(cv, 52, 39, rx=4.8, ry=3.2)

    # --- Front White Tubular-Steel Goal Crossbar & Uprights (drawn OVER inner net & side edges!) ---
    # Left front upright post (x=5..7, y=8..42)
    for y in range(8, 43):
        rust = _hnoise(5, y, 121) % 11 == 0
        cv.p(5, y, C("coolwhite", 0))
        cv.p(6, y, C("cha", 3) if rust else C("white", 6))
        cv.p(7, y, C("coolwhite", 2))
    # Right front upright post (x=56..58, y=8..42)
    for y in range(8, 43):
        rust = _hnoise(57, y, 122) % 11 == 0
        cv.p(56, y, C("coolwhite", 1))
        cv.p(57, y, C("cha", 3) if rust else C("white", 5))
        cv.p(58, y, C("coolwhite", 0))
    # Front horizontal crossbar (x=5..58, y=8..10)
    cv.hline(5, 58, 7, C("coolwhite", 0))
    for x in range(6, 58):
        rust = _hnoise(x, 9, 123) % 13 == 0
        cv.p(x, 8, C("white", 6))
        cv.p(x, 9, C("cha", 3) if rust else C("coolwhite", 4))
        cv.p(x, 10, C("coolwhite", 0))

    # Foreground barricade reinforcements IN FRONT of goal posts (y=33..44):
    # Front-left tire + sandbags + nailed wooden cross-planks bracing desks!
    draw_tire_34(cv, 12, 39, rx=5.2, ry=3.4)
    draw_sandbag(cv, 23, 41, w=10, h=5, seed=21)
    draw_sandbag(cv, 33, 41, w=10, h=5, seed=22)
    draw_sandbag(cv, 28, 38, w=10, h=5, seed=23)

    # Long diagonal woodenplank nailed across front of desk stack (x=15..43, y=35 -> 29)
    for i in range(29):
        px = 15 + i
        py = 35 - (i * 6) // 28
        cv.p(px, py - 1, C("wood", 0))
        cv.p(px, py, C("cedar", 5))
        cv.p(px, py + 1, C("cedar", 3))
        cv.p(px, py + 2, C("wood", 1))

    # Dragged steel anchor weight on left post foot
    cv.rect(3, 40, 7, 43, C("steel", 1))
    cv.hline(4, 6, 40, C("steel", 5))

    return cv


# ---------------------------------------------------------------------------
# Metadata & Entry Point
# ---------------------------------------------------------------------------

METADATA_V36 = [
    {
        "id": "oz-f18-prop-blue-rooftop-tank",
        "name": "옥상 파란 물탱크",
        "type": "tall_furniture",
        "w": 3,
        "h": 3,
        "tags": [
            "occult-zombie",
            "prop",
            "rooftop",
            "water-tank",
            "blue",
            "survival",
            "korea",
        ],
        "description": "앵글 철골 받침대와 콘크리트 기초석 위에 얹힌 한국형 파란색 다각/원통 FRP 옥상 물탱크(상부 점검 맨홀 해치·통기관·수위계·동파방지 보온재 감긴 PVC 배관·빨간 밸브 포함).",
    },
    {
        "id": "oz-f18-prop-rainwater-tarp-collector",
        "name": "생존자 빗물 집수 천막·물통",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "occult-zombie",
            "prop",
            "rooftop",
            "survivor",
            "rainwater",
            "tarp",
            "barrel",
        ],
        "description": "목재 팔레트 위 4기둥에 경사지게 친 파란 방수포 집수 천막과 PVC 홈통을 통해 빗물을 모으는 파란 플라스틱 드럼통·군용 및 노란 제리캔·사이펀 호스 세트.",
    },
    {
        "id": "oz-f18-prop-rooftop-planter-garden",
        "name": "옥상 스티로폼 텃밭 상자열",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "occult-zombie",
            "prop",
            "rooftop",
            "garden",
            "planter",
            "styrofoam",
            "survivor",
        ],
        "description": "배수 벽돌 위에 나란히 놓인 박스테이프 감긴 흰 스티로폼 상자 2개와 빨간 고무대야에 대파·배추·붉은 고추 지지대를 기르는 옥상 생존자 텃밭 상자열.",
    },
    {
        "id": "oz-f18-prop-burning-oil-drum-pair",
        "name": "폐드럼통 모닥불 화로",
        "type": "low_furniture",
        "w": 2,
        "h": 2,
        "tags": [
            "occult-zombie",
            "prop",
            "alley",
            "rooftop",
            "brazier",
            "fire",
            "oil-drum",
        ],
        "description": "통풍 구멍이 뚫린 녹슨 200L 철제 폐드럼통에서 타오르는 주홍빛 모닥불 화로와 그 옆의 나무 상자 간이의자·쪼갠 폐목재 땔감 더미.",
    },
    {
        "id": "oz-f18-prop-alley-recycling-dumpster",
        "name": "골목 쓰레기 수거함·폐지 리어카",
        "type": "container",
        "w": 3,
        "h": 2,
        "tags": [
            "occult-zombie",
            "prop",
            "alley",
            "dumpster",
            "handcart",
            "recycling",
            "korea",
        ],
        "description": "묶인 쓰레기봉투가 넘치도록 쌓인 초록색 철제 골목 수거함과 노끈으로 단단히 묶은 폐지 골판지 더미를 실은 두 바퀴 철제 리어카(무문자).",
    },
    {
        "id": "oz-f18-prop-vending-machine-smashed",
        "name": "유리 깨진 거리 음료 자판기",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": [
            "occult-zombie",
            "prop",
            "alley",
            "street",
            "vending-machine",
            "smashed",
            "ruined",
        ],
        "description": "전면 쇼윈도가 파손되어 창백한 내부 형광등이 깜빡이고 바닥에 알루미늄 음료 캔과 유리 파편이 쏟아진 노후 거리 음료 자판기(무문자).",
    },
    {
        "id": "oz-f18-prop-utility-pole-talisman",
        "name": "부적 붙은 골목 전봇대·가로등",
        "type": "tall_furniture",
        "w": 2,
        "h": 4,
        "tags": [
            "occult-zombie",
            "prop",
            "alley",
            "utility-pole",
            "streetlamp",
            "talisman",
            "occult",
        ],
        "description": "쌍 주상변압기와 엉킨 전선 뭉치, 호박색 나트륨 가로등 암이 달린 콘크리트 골목 전봇대 기둥에 새끼줄과 무문자 기하 주사 부적들이 덕지덕지 붙은 오컬트 거리 소품.",
    },
    {
        "id": "oz-f18-prop-payphone-booth-eerie",
        "name": "불 켜진 괴담 공중전화 부스",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": [
            "occult-zombie",
            "prop",
            "street",
            "payphone",
            "booth",
            "eerie",
            "occult",
        ],
        "description": "서늘한 청록빛 천장등과 붉은 기운이 감도는 유리·알루미늄 공중전화 부스 안에서 수화기가 줄에 매달린 채 흔들리는 괴담 거리 소품(무문자).",
    },
    {
        "id": "oz-f18-prop-bus-stop-shelter",
        "name": "봉쇄된 시내버스 정류장 쉘터",
        "type": "structure",
        "w": 4,
        "h": 3,
        "tags": [
            "occult-zombie",
            "structure",
            "street",
            "bus-stop",
            "shelter",
            "quarantine",
            "korea",
        ],
        "description": "강화유리 지붕과 목재 벤치, 금 간 무문자 컬러 노선도 패널, 정류장 표지 기둥을 갖추고 전면에 황흑 방역 폴리스라인 테이프가 X자로 봉쇄된 시내버스 정류장 쉘터.",
    },
    {
        "id": "oz-f18-prop-school-iron-gate",
        "name": "쇠사슬 감긴 학교 교문",
        "type": "structure",
        "w": 5,
        "h": 3,
        "tags": [
            "occult-zombie",
            "structure",
            "school",
            "gate",
            "chained",
            "barricade",
            "quarantine",
        ],
        "description": "화강석 갓돌과 외등이 얹힌 양쪽 적벽돌 교문 기둥 사이 아치형 연철 창살문을 굵은 쇠사슬·자물쇠와 대각선 각목 판자·모래주머니로 봉쇄한 고등학교 정문(무문자).",
    },
    {
        "id": "oz-f18-prop-school-statue-plinth",
        "name": "교정 독서 소녀상 석대",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": [
            "occult-zombie",
            "prop",
            "schoolyard",
            "statue",
            "plinth",
            "occult",
            "korea",
        ],
        "description": "이끼 낀 화강석 기단 위에 앉아 책을 읽는 청동 녹청 독서 소녀상과 석대 목에 기괴하게 감긴 붉은 금줄·한지 코사리 장식(무문자).",
    },
    {
        "id": "oz-f18-prop-soccer-goal-barricade",
        "name": "운동장 축구골대 바리케이드",
        "type": "structure",
        "w": 4,
        "h": 3,
        "tags": [
            "occult-zombie",
            "structure",
            "schoolyard",
            "soccer-goal",
            "barricade",
            "desks",
            "survivor",
        ],
        "description": "그물이 찢어진 흰 철제 학교 운동장 축구골대를 앞으로 끌어내어 교실 목재 책상·걸상 더미와 폐타이어·모래주머니·각목으로 보강한 생존자 바리케이드.",
    },
]

BUILDERS = [
    ("oz-f18-prop-blue-rooftop-tank.png", build_blue_rooftop_tank, (48, 48)),
    ("oz-f18-prop-rainwater-tarp-collector.png", build_rainwater_tarp_collector, (48, 32)),
    ("oz-f18-prop-rooftop-planter-garden.png", build_rooftop_planter_garden, (48, 32)),
    ("oz-f18-prop-burning-oil-drum-pair.png", build_burning_oil_drum_pair, (32, 32)),
    ("oz-f18-prop-alley-recycling-dumpster.png", build_alley_recycling_dumpster, (48, 32)),
    ("oz-f18-prop-vending-machine-smashed.png", build_vending_machine_smashed, (32, 48)),
    ("oz-f18-prop-utility-pole-talisman.png", build_utility_pole_talisman, (32, 64)),
    ("oz-f18-prop-payphone-booth-eerie.png", build_payphone_booth_eerie, (32, 48)),
    ("oz-f18-prop-bus-stop-shelter.png", build_bus_stop_shelter, (64, 48)),
    ("oz-f18-prop-school-iron-gate.png", build_school_iron_gate, (80, 48)),
    ("oz-f18-prop-school-statue-plinth.png", build_school_statue_plinth, (32, 48)),
    ("oz-f18-prop-soccer-goal-barricade.png", build_soccer_goal_barricade, (64, 48)),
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
        help="Destination path for meta_v36.json",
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
    meta_out: Path = args.meta_out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    meta_out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(
        prefix=".tmp_ogv2_v36_", dir=str(out_dir.parent)
    ) as tmp_str:
        stage_dir = Path(tmp_str)
        staged_pngs: list[tuple[Path, Path]] = []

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
                f"[{status}] {filename:44s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"pb={rep.pure_black_pixels}"
            )
            if not rep.ok:
                return 1
            staged_pngs.append((stage_path, out_dir / filename))

        stage_meta = stage_dir / meta_out.name
        stage_meta.write_text(
            json.dumps(METADATA_V36, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        for src, dst in staged_pngs:
            os.replace(src, dst)
            if args.preview_4x_dir is not None:
                pdir = args.preview_4x_dir.resolve()
                pdir.mkdir(parents=True, exist_ok=True)
                with Image.open(dst) as im:
                    im4 = im.resize(
                        (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                    )
                    im4.save(pdir / dst.name)

        os.replace(stage_meta, meta_out)
        print(f"[META] Atomically wrote {len(METADATA_V36)} entries -> {meta_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
