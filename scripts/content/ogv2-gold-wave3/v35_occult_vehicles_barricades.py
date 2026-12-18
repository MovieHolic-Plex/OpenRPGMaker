#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V35) — Occult-Zombie Quarantine Vehicles & Barricades.

Handcrafted 1-Pass 3/4 K-occult quarantine pixel-art generator strictly locked to
`harness/object-gen-v2/palettes/occult-zombie.json` (`pv=0, av=0, #000000=0`).

Hard rules enforced:
  - Strict 3/4 top-down perspective (visible roof/top planes 28-40%, vertical front/side
    material shading, bottom-right 2-tone opaque ground contact shadows).
  - Material-specific `ramp[0]` contours (`kuro[0]`, `steel[0]`, `navy[0]`, `concrete[0]`,
    `teal[0]`, `green[0]`, `wood[0]`, `moss[0]`) — zero `#000000` pure black pixels.
  - Ambulance cross is strictly emerald/teal (`green[4]` / `teal[4]`), ZERO red pixels.
  - ZERO letters, numbers, or text on every sprite.
  - Staged in `tempfile.TemporaryDirectory()` on target filesystem and atomically
    replaced via `os.replace` into `tiledata/occult-zombie/ogv2-f180/pieces/` + `meta_v35.json`.

Generates 12 Pieces:
  1.  oz-f18-veh-quarantine-bus        (6x3 = 96x48, vehicle)
  2.  oz-f18-veh-police-cruiser-wreck  (4x2 = 64x32, vehicle, car-side)
  3.  oz-f18-veh-quarantine-ambulance  (5x2 = 80x32, vehicle, truck-side)
  4.  oz-f18-veh-military-decon-truck  (5x3 = 80x48, vehicle)
  5.  oz-f18-veh-delivery-scooter-duo  (2x2 = 32x32, vehicle, bike-side)
  6.  oz-f18-veh-burned-taxi-sedan     (4x2 = 64x32, vehicle, car-side)
  7.  oz-f18-str-razorwire-sandbag-h   (3x2 = 48x32, structure)
  8.  oz-f18-str-razorwire-sandbag-v   (1x3 = 16x48, structure)
  9.  oz-f18-str-quarantine-fence-h    (3x2 = 48x32, structure)
  10. oz-f18-str-quarantine-fence-gate (4x3 = 64x48, structure)
  11. oz-f18-prop-decon-spray-arch     (3x3 = 48x48, structure)
  12. oz-f18-prop-floodlight-generator (2x3 = 32x48, tall_furniture)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
from pathlib import Path
from typing import Callable

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "meta_v35.json"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        cols: list[Color] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black #000000 forbidden in {name}")
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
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
    """Pixel-exact RGBA canvas guaranteeing binary alpha (0 or 255) & locked palette."""

    def __init__(self, w: int, h: int) -> None:
        if w <= 0 or h <= 0 or w % 16 != 0 or h % 16 != 0:
            raise ValueError(f"Invalid grid dimensions: {w}x{h}")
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

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = TRANSPARENT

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

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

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

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.px for c in row])
        im.save(path, format="PNG")


# ==============================================================================
# Shared 3/4 Quarantine Vehicle & Barricade Helpers
# ==============================================================================


def _draw_ground_shadow(cv: Canvas, x0: int, x1: int, y_top: int, y_bot: int) -> None:
    """2-tone opaque asphalt/kuro ground contact shadow shifted slightly down-right."""
    for y in range(y_top, y_bot + 1):
        inset = 2 if y == y_bot else (1 if y == y_top else 0)
        shift = 1 if y >= y_bot - 1 else 0
        col = C("kuro", 0) if y < y_bot else C("asphalt", 0)
        cv.hline(x0 + inset + shift, x1 - inset + shift, y, col)


def _draw_wheel_34(
    cv: Canvas,
    cx: int,
    cy: int,
    radius: float = 4.6,
    rim_style: str = "steel",
    flat: bool = False,
) -> None:
    """Crisp 3/4 wheel with wheel-well recess, rubber lugs, alloy/steel hub, and optional flat bulge."""
    r_arch = int(math.ceil(radius)) + 1
    for y in range(cy - r_arch, cy + 2):
        for x in range(cx - r_arch, cx + r_arch + 1):
            if math.hypot(x - cx, y - cy) <= radius + 1.25:
                cv.p(x, y, C("kuro", 0))

    for y in range(cy - r_arch, cy + r_arch + 1):
        for x in range(cx - r_arch, cx + r_arch + 1):
            dx = x - cx
            dy = y - cy
            # If flat tire, squash vertical bottom and bulge rubber outward at road contact
            if flat and dy >= int(radius) - 1:
                if dy > int(radius):
                    continue
                if abs(dx) <= int(radius) + 1:
                    cv.p(x, y, C("kuro", 2 if abs(dx) == int(radius) else 1))
                continue

            d = math.hypot(dx, dy)
            if d <= radius:
                if d >= radius - 1.15:
                    is_lug = ((dx + dy) % 2 == 0) and (dy <= 0)
                    cv.p(x, y, C("kuro", 2 if is_lug else (1 if dy < 1 else 0)))
                elif d >= radius - 2.15:
                    cv.p(x, y, C("kuro", 2 if (dx + dy < 0) else 1))
                else:
                    if rim_style == "ambulance":
                        if dx == 0 and dy == 0:
                            cv.p(x, y, C("steel", 1))
                        elif abs(dx) <= 1 or abs(dy) <= 1:
                            cv.p(x, y, C("white", 6 if (dx + dy <= 0) else 4))
                        else:
                            cv.p(x, y, C("steel", 3))
                    elif rim_style == "military":
                        if dx == 0 and dy == 0:
                            cv.p(x, y, C("kuro", 0))
                        elif abs(dx) + abs(dy) <= 2:
                            cv.p(x, y, C("moss", 3 if (dx + dy <= 0) else 2))
                        else:
                            cv.p(x, y, C("midori", 1))
                    elif rim_style == "police":
                        if dx == 0 and dy == 0:
                            cv.p(x, y, C("white", 6))
                        elif abs(dx) <= 1 and abs(dy) <= 1:
                            cv.p(x, y, C("steel", 5 if (dx + dy <= 0) else 3))
                        else:
                            cv.p(x, y, C("kuro", 1))
                    else:
                        if dx == 0 and dy == 0:
                            cv.p(x, y, C("kuro", 0))
                        else:
                            cv.p(x, y, C("steel", 5 if (dx + dy <= 0) else 3))


def _draw_hazard_chevron_h(
    cv: Canvas, x0: int, x1: int, y0: int, y1: int, period: int = 6
) -> None:
    """Crisp 45-degree yellow-amber (`cha[5..7]`/`yellow[4]`) & dark (`kuro[0..1]`) hazard stripes."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            phase = (x + y) % period
            if phase < period // 2:
                if y == y0:
                    col = C("cha", 7)
                elif y == y1:
                    col = C("cha", 5)
                else:
                    col = C("cha", 6) if phase > 0 else C("yellow", 4)
            else:
                col = C("kuro", 1 if y == y0 else 0)
            cv.p(x, y, col)


def _draw_plywood_board(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, seed: int = 1
) -> None:
    """Nailed makeshift plywood barricade plank with wood grain & corner nail heads."""
    cv.rect(x0, y0, x1, y1, C("wood", 0))
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            if y == y0 + 1:
                cv.p(x, y, C("cedar", 5))
            elif y == y1 - 1:
                cv.p(x, y, C("floorwood", 2))
            else:
                grain = (_hnoise(x, y, seed) + x) % 5
                cv.p(x, y, C("cedar", 4) if grain < 3 else C("floorwood", 3))
    # Silver nail heads at plank ends
    if x1 - x0 >= 4 and y1 - y0 >= 2:
        cv.p(x0 + 1, y0 + 1, C("steel", 6))
        cv.p(x1 - 1, y1 - 1, C("steel", 5))


def _draw_sandbag_34(
    cv: Canvas, x0: int, y0: int, w: int, h: int, olive: bool = True, seed: int = 0
) -> None:
    """Plump 3/4 burlap sandbag with lit top pillow, tied neck pinch & shaded lower belly."""
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    contour = C("moss", 0) if olive else C("wood", 0)
    for y in range(y0, y1 + 1):
        inset = 1 if y in (y0, y1) else 0
        for x in range(x0 + inset, x1 - inset + 1):
            if x in (x0 + inset, x1 - inset) or y in (y0, y1):
                cv.p(x, y, contour)
                continue
            rel_y = (y - y0) / max(1, h - 1)
            n = _hnoise(x, y, seed) % 4
            if olive:
                if rel_y <= 0.36:
                    idx = 4 if (x < x0 + w - 2 and n != 0) else 3
                elif rel_y <= 0.68:
                    idx = 3 if n < 2 else 2
                else:
                    idx = 1
                cv.p(x, y, C("moss", idx))
            else:
                if rel_y <= 0.36:
                    idx = 4 if (x < x0 + w - 2 and n != 0) else 3
                elif rel_y <= 0.68:
                    idx = 3 if n < 2 else 2
                else:
                    idx = 1
                cv.p(x, y, C("yellow", idx))
    # Tied burlap neck crease on right end
    if w >= 7 and h >= 5:
        cv.p(x1 - 2, (y0 + y1) // 2, contour)


def _draw_razor_coil_loop(cv: Canvas, cx: int, cy: int, rx: int = 4, ry: int = 5) -> None:
    """Single 3D concertina razor-wire loop with dark back wire, bright front wire & barb glints."""
    for deg in range(0, 360, 12):
        rad = math.radians(deg)
        px = int(round(cx + rx * math.cos(rad)))
        py = int(round(cy + ry * math.sin(rad)))
        is_front = math.sin(rad + 0.5) > -0.15
        if is_front:
            col = C("steel", 5 if py <= cy else 4)
            cv.p(px, py, col)
            if deg in (228, 264, 300):
                cv.p(px, py - 1, C("white", 6))  # Razor barb glint
        else:
            cv.p_under(px, py, C("steel", 2))


# ==============================================================================
# 1. oz-f18-veh-quarantine-bus (6x3 = 96x48px, vehicle)
#    바리케이드 전복·봉쇄 시내버스 — Abandoned Korean green/blue city bus parked
#    sideways as a street blockade in 3/4 view (rooftop AC units & hatches,
#    boarded windows with plywood, flat tires, yellow hazard tape, ZERO text).
# ==============================================================================


def build_quarantine_bus() -> Canvas:
    cv = Canvas(96, 48)
    _draw_ground_shadow(cv, 3, 93, 40, 45)

    # Underbody dark chassis & sagging suspension frame (flat tires make hull sit low)
    cv.rect(7, 37, 89, 41, C("kuro", 0))

    # --- A. Main 3/4 Bus Body Silhouette (x=4..92, y=7..40) ---
    for y in range(7, 41):
        xl = 6 if y <= 10 else (5 if y <= 15 else 4)
        if y <= 11:
            xr = 85 + (y - 7)
        elif y <= 22:
            xr = 89 + (y - 11) // 4
        else:
            xr = 92 if y <= 38 else 91
        cv.hline(xl, xr, y, C("kuro", 0))

    # --- B. Clear 3/4 Rooftop Deck (y=8..18 — ~34% of hull height) ---
    for y in range(8, 19):
        xl = 7 if y <= 10 else 5
        xr = 85 + (y - 7) if y <= 11 else 89
        for x in range(xl, xr):
            if y == 8:
                cv.p(x, y, C("white", 6))
            elif y <= 16:
                weath = _hnoise(x, y, 35)
                if weath < 24:
                    cv.p(x, y, C("coolwhite", 2))  # Rain grime streak on roof
                elif (x % 14 == 0):
                    cv.p(x, y, C("coolwhite", 3))  # Roof panel rib seam
                else:
                    cv.p(x, y, C("coolwhite", 4 if y <= 13 else 3))
            elif y == 17:
                cv.p(x, y, C("green", 4))  # Korean trunk/feeder roof cant-rail trim
            else:
                cv.p(x, y, C("white", 6))  # Bright 3/4 roof eave highlight

    # Rooftop HVAC AC Units & CNG Pod Cowls (x=13..31 & x=51..69, y=4..14)
    for ux0, ux1 in ((13, 31), (51, 69)):
        cv.rect(ux0, 5, ux1, 14, C("steel", 0))
        cv.hline(ux0 + 1, ux1 - 1, 4, C("steel", 0))
        for y in range(5, 14):
            for x in range(ux0 + 1, ux1):
                if y <= 9:
                    cv.p(x, y, C("white", 6 if y <= 6 else 5))
                elif y == 10:
                    cv.p(x, y, C("coolwhite", 5))
                else:
                    # Side AC intake louver slots
                    is_slot = (x - ux0) % 3 == 0 and (ux0 + 3 <= x <= ux1 - 3)
                    cv.p(x, y, C("kuro", 1) if is_slot else C("coolwhite", 3))
        # Twin circular condenser fan grilles on top of each AC unit
        for fcx in (ux0 + 5, ux1 - 5):
            cv.rect(fcx - 2, 6, fcx + 2, 8, C("kuro", 1))
            cv.p(fcx, 7, C("steel", 4))

    # Two Emergency Escape Roof Hatches (x=36..44 propped ajar, x=73..80 closed)
    # Hatch 1 (ajar, dark interior peek)
    cv.rect(36, 8, 44, 14, C("kuro", 0))
    cv.rect(37, 11, 43, 13, C("ink", 0))
    cv.rect(36, 6, 44, 10, C("steel", 0))
    cv.rect(37, 7, 43, 9, C("white", 5))
    cv.hline(37, 43, 7, C("cha", 6))  # Emergency yellow hatch rim
    # Hatch 2 (closed)
    cv.rect(73, 8, 80, 13, C("steel", 0))
    cv.rect(74, 9, 79, 12, C("white", 5))
    cv.frame(74, 9, 79, 12, C("coolwhite", 3))

    # --- C. Korean Green/Blue City Bus Side Body (y=19..39) ---
    for y in range(19, 40):
        for x in range(5, 91):
            if cv.get(x, y)[3] == 0:
                continue
            if y <= 29:
                # Dark window belt framing
                cv.p(x, y, C("kuro", 1))
            elif y == 30:
                cv.p(x, y, C("white", 5))  # Crisp Korean bus white waist stripe
            elif y <= 35:
                # Iconic Seoul/Korean green-and-blue city bus body livery
                use_blue = (x >= 56) or (26 <= x <= 42 and y >= 34)
                n = _hnoise(x, y, 71)
                if use_blue:
                    sh = 4 if y <= 32 else (3 if n > 40 else 2)
                    cv.p(x, y, C("blue", sh))
                else:
                    sh = 4 if y <= 32 else (3 if n > 40 else 2)
                    cv.p(x, y, C("green", sh))
            elif y <= 37:
                cv.p(x, y, C("blue", 2 if x >= 50 else 1))
            else:
                cv.p(x, y, C("kuro", 1))

    # Rear engine louver grille & tail lights on left end (x=5..10, y=31..38)
    for ly in range(32, 37, 2):
        cv.hline(6, 10, ly, C("kuro", 0))
    cv.rect(4, 31, 5, 33, C("red", 3))
    cv.rect(4, 34, 5, 35, C("cha", 6))

    # --- D. Side Passenger Windows + Plywood Boards + Folding Doors ---
    # 4 Large Passenger Window Bays: (7..18), (20..31), (33..41), (54..66), (68..76)
    win_bays = [(7, 18), (20, 31), (33, 41), (54, 65), (67, 75)]
    for idx, (wx0, wx1) in enumerate(win_bays):
        cv.rect(wx0, 20, wx1, 28, C("ink", 0))
        for y in range(21, 28):
            for x in range(wx0 + 1, wx1):
                diag = (x - wx0) + (y - 21)
                if diag in (3, 9) and idx in (1, 4):
                    cv.p(x, y, C("glass", 5))
                elif (x + y) % 7 == 0:
                    cv.p(x, y, C("glass", 2))
                else:
                    cv.p(x, y, C("glass", 0 if y >= 25 else 1))
        # Jagged shattered glass crack lines on unboarded panes
        if idx in (1, 3):
            cv.line(wx0 + 2, 21, wx0 + 6, 26, C("glass", 5))
            cv.line(wx0 + 6, 24, wx1 - 2, 22, C("white", 5))

    # Nailed Plywood Barricade Boards across side windows (horizontals & angled planks)
    _draw_plywood_board(cv, 6, 22, 19, 25, seed=11)
    _draw_plywood_board(cv, 8, 25, 25, 28, seed=12)
    _draw_plywood_board(cv, 21, 20, 32, 23, seed=13)
    _draw_plywood_board(cv, 32, 23, 42, 26, seed=14)
    _draw_plywood_board(cv, 53, 21, 66, 24, seed=15)
    _draw_plywood_board(cv, 56, 25, 75, 28, seed=16)

    # Mid Sliding Double Transit Door (x=43..52, y=20..38) & Front Folding Door (x=77..84, y=20..38)
    for dx0, dx1 in ((43, 52), (77, 84)):
        cv.rect(dx0, 20, dx1, 38, C("kuro", 0))
        mid_x = (dx0 + dx1) // 2
        for lx0, lx1 in ((dx0 + 1, mid_x - 1), (mid_x + 1, dx1 - 1)):
            cv.rect(lx0, 21, lx1, 37, C("kuro", 2))
            cv.rect(lx0, 22, lx1, 29, C("glass", 1))
            cv.p(lx0, 23, C("glass", 5))
            cv.rect(lx0, 31, lx1, 36, C("green", 2) if dx0 < 60 else C("blue", 2))
        cv.vline(mid_x, 20, 38, C("kuro", 0))  # Rubber center door seal

    # Steeply Raked Front Bus Windshield (x=85..91, y=16..29) + Cracked Glass + Side Mirror
    for y in range(16, 30):
        xr = min(91, 87 + (y - 16) // 3)
        cv.hline(85, xr, y, C("ink", 0))
        for x in range(86, xr):
            cv.p(x, y, C("glass", 3 if (x + y) % 3 == 0 else 1))
    cv.line(86, 18, 90, 24, C("white", 6))
    cv.line(89, 22, 86, 27, C("glass", 6))
    # Extending transit prayer-arm mirror on front nose (x=90..94, y=18..23)
    cv.hline(90, 93, 18, C("kuro", 1))
    cv.rect(92, 19, 94, 22, C("kuro", 0))
    cv.p(93, 20, C("steel", 5))
    # Front bumper & broken headlamp
    cv.rect(87, 34, 92, 36, C("white", 5))
    cv.p(88, 35, C("cha", 6))
    cv.rect(86, 37, 92, 40, C("kuro", 2))

    # --- E. Stretched Yellow/Black Quarantine Hazard Tape Across Bus Flank (ZERO text!) ---
    # Tape 1: sagging/diagonal across mid-door & windows (x=18..54, y=30..35)
    for x in range(18, 55):
        ty = 31 + ((x - 18) // 10)
        is_yel = ((x + ty) // 2) % 2 == 0
        cv.p(x, ty, C("cha", 7) if is_yel else C("kuro", 0))
        cv.p(x, ty + 1, C("cha", 5) if is_yel else C("kuro", 1))
    # Tape 2: crisscrossed over front boarding door (x=66..86, y=29..35)
    for x in range(66, 87):
        ty = 34 - ((x - 66) // 5)
        is_yel = (x // 2) % 2 == 0
        cv.p(x, ty, C("cha", 7) if is_yel else C("kuro", 0))
        cv.p(x, ty + 1, C("cha", 6) if is_yel else C("kuro", 0))

    # --- F. Deflated Flat Heavy Bus Tires (cx=23, cx=70, cy=40) + Concrete Chocks ---
    for cx in (23, 70):
        cv.hline(cx - 6, cx + 6, 34, C("steel", 3))
        _draw_wheel_34(cv, cx, 40, radius=5.2, rim_style="steel", flat=True)
    # Concrete rubble block wedged against front flat tire (x=59..64, y=40..43)
    cv.rect(59, 40, 64, 43, C("concrete", 0))
    cv.rect(60, 41, 63, 42, C("concrete", 4))

    return cv


# ==============================================================================
# 2. oz-f18-veh-police-cruiser-wreck (4x2 = 64x32px, vehicle, car-side)
#    파손된 순찰차 — Korean white-and-navy police sedan in 3/4 view with roof
#    lightbar (red/blue), cracked windshield, popped hood, and traffic cone
#    beside bumper (ZERO text).
# ==============================================================================


def build_police_cruiser_wreck() -> Canvas:
    cv = Canvas(64, 32)
    _draw_ground_shadow(cv, 3, 59, 26, 29)

    # --- A. 3/4 Sedan Body Silhouette (x=3..58, y=8..25) ---
    for y in range(8, 26):
        if y == 8:
            xl, xr = 18, 35
        elif y == 9:
            xl, xr = 15, 38
        elif y == 10:
            xl, xr = 13, 40
        elif y == 11:
            xl, xr = 11, 42
        elif y == 12:
            xl, xr = 6, 44
        elif y == 13:
            xl, xr = 4, 46
        elif y <= 16:
            xl, xr = 3, 57
        elif y <= 23:
            xl, xr = 3, 58
        else:
            xl, xr = 4, 57
        cv.hline(xl, xr, y, C("navy", 0))

    # --- B. Roof V-Lightbar (Red Left / Silver Speaker / Blue Right, x=22..33, y=5..8) ---
    cv.rect(22, 5, 33, 8, C("kuro", 0))
    # Red crimson emergency strobe dome (left, x=23..26)
    cv.rect(23, 6, 26, 7, C("red", 4))
    cv.p(24, 6, C("red", 5))
    # Center silver speaker housing (x=27..28)
    cv.rect(27, 6, 28, 7, C("white", 5))
    # Blue cobalt emergency strobe dome (right, x=29..32)
    cv.rect(29, 6, 32, 7, C("blue", 4))
    cv.p(30, 6, C("glass", 6))

    # --- C. 3/4 White Roof Deck, Trunk Deck & Cracked Windows ---
    # 3/4 White Roof Plane (x=16..37, y=9..12)
    for y in range(9, 13):
        xl = 18 if y == 9 else 15
        xr = 35 + (y - 9)
        for x in range(xl, xr + 1):
            cv.p(x, y, C("white", 6 if y <= 10 else 5))

    # Rear White Trunk Deck (x=5..13, y=13..16)
    for y in range(13, 17):
        for x in range(5, 14):
            cv.p(x, y, C("white", 5 if y <= 14 else 4))

    # Side Cabin Windows (x=15..36, y=11..16) + Cracked Raked Windshield (x=36..44, y=10..16)
    cv.rect(15, 11, 36, 16, C("navy", 0))
    for y in range(12, 16):
        for x in range(16, 36):
            if x in (25, 26):
                cv.p(x, y, C("navy", 1))  # B-pillar
            else:
                d = (x - 16) + (y - 12)
                cv.p(x, y, C("glass", 4) if d in (3, 12) else C("glass", 1))
    # Spiderweb crack on front side window
    cv.line(28, 12, 33, 15, C("white", 6))
    cv.line(31, 14, 34, 12, C("glass", 5))

    # Raked front windshield with heavy impact spiderweb fracture (x=37..44, y=10..16)
    for y in range(10, 17):
        xr = min(44, 38 + (y - 10))
        for x in range(37, xr + 1):
            cv.p(x, y, C("glass", 2 if (x + y) % 2 == 0 else 1))
    cv.line(38, 11, 43, 15, C("white", 6))
    cv.line(41, 11, 38, 15, C("glass", 6))
    cv.p(40, 13, C("white", 6))

    # --- D. Popped / Ajar Crumpled Front Hood + Exposed Dark Engine Bay (x=44..58, y=10..18) ---
    # Exposed dark engine bay underneath popped hood (y=14..17, x=45..57)
    cv.rect(45, 14, 57, 17, C("kuro", 0))
    cv.rect(47, 15, 51, 16, C("steel", 3))  # Valve cover / intake manifold
    cv.p(53, 15, C("cha", 6))  # Battery terminal / coolant cap
    cv.p(55, 16, C("steel", 4))  # Radiator core top
    # Popped white hood tilted UP toward front-right (`y` rises from 14 at x=44 to 10 at x=56!)
    for x in range(44, 58):
        lift = (x - 44) // 3  # 0..4 px upward tilt
        hy_top = 13 - lift
        hy_bot = 15 - lift
        cv.vline(x, hy_top - 1, hy_bot + 1, C("coolwhite", 0))
        cv.p(x, hy_top, C("white", 6))
        cv.p(x, hy_bot, C("white", 4 if x < 53 else 3))

    # --- E. Korean Police White-and-Navy Livery Flanks (ZERO text!) ---
    for y in range(17, 25):
        for x in range(4, 57):
            if y <= 18:
                cv.p(x, y, C("white", 5 if y == 17 else 4))
            elif y == 19:
                # Korean police diagonal yellow & blue graphic swoosh along beltline
                if 18 <= x <= 42:
                    cv.p(x, y, C("cha", 6) if (x // 3) % 2 == 0 else C("blue", 4))
                else:
                    cv.p(x, y, C("navy", 3))
            elif y <= 22:
                cv.p(x, y, C("navy", 2 if y <= 21 else 1))
            else:
                cv.p(x, y, C("navy", 0))

    # Pure geometric golden shield/eagle dot emblem on front door (x=30..32, y=20..21 — ZERO text)
    cv.hline(30, 32, 20, C("cha", 7))
    cv.p(31, 21, C("cha", 5))
    # Door seam & handles
    cv.vline(25, 17, 23, C("navy", 0))
    cv.vline(36, 17, 23, C("navy", 0))

    # Rear brake lamp (`red[4]`) & crumpled front bumper + shattered headlamp
    cv.rect(3, 17, 5, 19, C("red", 4))
    cv.rect(53, 18, 57, 19, C("glass", 5))
    cv.p(55, 18, C("white", 6))
    cv.rect(52, 21, 58, 24, C("kuro", 2))
    cv.line(53, 23, 58, 25, C("steel", 3))  # Hanging dislodged front bumper corner

    # --- F. Cruiser Wheels (cx=14, cx=46, cy=24) ---
    for cx, is_flat in ((14, False), (46, True)):
        cv.hline(cx - 5, cx + 5, 19, C("navy", 3))
        _draw_wheel_34(cv, cx, 24, radius=4.3, rim_style="police", flat=is_flat)

    # --- G. Orange-and-White Korean Traffic Cone Beside Front Bumper (x=55..62, y=21..30) ---
    # Square black rubber base at (55..62, 28..30)
    cv.rect(55, 28, 62, 30, C("kuro", 0))
    cv.hline(56, 61, 29, C("kuro", 2))
    # Tapered orange cone with white reflective collar (y=21..28)
    for cy_cone in range(21, 29):
        half_w = (cy_cone - 20) // 3  # 0 at top, 2 at bottom
        cx0 = 58 - half_w
        cx1 = 59 + half_w
        cv.hline(cx0 - 1, cx1 + 1, cy_cone, C("aka", 1))
        for x in range(cx0, cx1 + 1):
            if cy_cone in (24, 25):
                cv.p(x, cy_cone, C("white", 6 if x <= 58 else 4))
            else:
                cv.p(x, cy_cone, C("aka", 6 if x <= 58 else 4))

    return cv


# ==============================================================================
# 3. oz-f18-veh-quarantine-ambulance (5x2 = 80x32px, vehicle, truck-side)
#    방역 통제 구급차 — Korean box ambulance in 3/4 view with white/mint body,
#    EMERALD GREEN CROSS (`green[4]`/`teal[4]`, STRICTLY ZERO RED PIXELS!),
#    open rear doors/step, and biohazard crate (ZERO text/numbers).
# ==============================================================================


def build_quarantine_ambulance() -> Canvas:
    cv = Canvas(80, 32)
    _draw_ground_shadow(cv, 2, 77, 26, 30)

    # Underbody negative-pressure HEPA tank & chassis between axles (x=12..72, y=23..25)
    cv.rect(12, 23, 72, 25, C("kuro", 0))
    cv.rect(35, 22, 49, 26, C("steel", 0))
    cv.hline(36, 48, 23, C("steel", 5))
    cv.hline(36, 48, 24, C("teal", 3))

    # --- A. High-Roof White/Mint Quarantine Box Module (x=11..54, y=5..24) ---
    cv.rect(11, 6, 54, 24, C("coolwhite", 0))
    cv.hline(12, 53, 5, C("coolwhite", 0))

    # 3/4 Sterile White Roof Deck (x=12..53, y=6..10 — ~30% of box height)
    for y in range(6, 11):
        for x in range(12, 54):
            if y == 6:
                cv.p(x, y, C("white", 6))
            elif y <= 9:
                cv.p(x, y, C("white", 5 if (x % 9 != 0) else 3))
            else:
                cv.p(x, y, C("white", 6))

    # Negative-pressure HEPA roof scrubber dome (x=24..36, y=4..8)
    cv.rect(24, 4, 36, 8, C("teal", 0))
    cv.rect(25, 5, 35, 7, C("white", 6))
    cv.rect(27, 5, 33, 6, C("teal", 4))

    # Roof Emerald & Cyan Emergency Lightbars (x=13..18 & x=46..53, y=3..5 — ZERO red!)
    for lx0, lx1 in ((13, 18), (46, 53)):
        cv.rect(lx0, 3, lx1, 5, C("teal", 0))
        for x in range(lx0 + 1, lx1):
            cv.p(x, 4, C("green", 4) if (x % 2 == 0) else C("glass", 6))
        cv.p(lx0 + 1, 4, C("white", 6))

    # Side Vertical Face of Box Module (x=12..53, y=11..23)
    for y in range(11, 24):
        for x in range(12, 54):
            if y <= 18:
                cv.p(x, y, C("white", 6 if y <= 13 else (5 if y <= 16 else 4)))
            elif y == 19:
                cv.p(x, y, C("green", 4))  # Korean quarantine emerald stripe
            elif y == 20:
                cv.p(x, y, C("teal", 4))   # Mint-teal quarantine stripe
            else:
                cv.p(x, y, C("teal", 1 if y == 23 else 2))

    # Side isolation sliding door frame (x=42..51, y=11..23)
    cv.vline(54, 7, 24, C("teal", 0))
    cv.frame(42, 11, 51, 23, C("coolwhite", 1))
    cv.rect(44, 12, 49, 17, C("navy", 0))
    for y in range(13, 17):
        for x in range(45, 49):
            cv.p(x, y, C("white", 6) if (x - 45) + (y - 13) == 2 else C("teal", 3))
    cv.hline(43, 45, 18, C("steel", 3))

    # *** PROMINENT EMERALD GREEN MEDICAL CROSS (`green[4]` / `teal[4]`, ZERO RED!) ***
    # Symmetrical 7x7 cross centered at (20, 14) inside clean white panel (x=16..24, y=11..18)
    cv.rect(16, 11, 24, 18, C("white", 6))
    for y in range(11, 18):
        for x in range(17, 24):
            in_v = 19 <= x <= 21
            in_h = 13 <= y <= 15
            if in_v or in_h:
                if (x == 19 and y <= 13) or (y == 13 and x <= 19):
                    cv.p(x, y, C("green", 5))
                elif x == 21 or y == 17 or (y == 15 and not in_v):
                    cv.p(x, y, C("teal", 4))
                else:
                    cv.p(x, y, C("green", 4))

    # Quarantine Isolation Frosted Window with Emerald Bio-Waveform (x=27..39, y=12..17)
    cv.rect(27, 12, 39, 17, C("teal", 0))
    cv.rect(28, 13, 38, 16, C("glass", 0))
    wave_y = [15, 15, 14, 16, 13, 15, 15, 14, 13, 16, 15]
    for i, wy in enumerate(wave_y):
        cv.p(28 + i, wy, C("white", 6) if wy == 13 else C("green", 4))

    # --- B. Open Rear Ambulance Doors, Fold-Down Step & Biohazard Crate (x=2..13, y=7..29) ---
    # Open rear ambulance bay recess on left end of box (x=10..13, y=8..23)
    cv.rect(10, 8, 13, 23, C("ink", 0))
    cv.hline(10, 13, 16, C("steel", 5))  # Stainless stretcher deck inside rear bay
    cv.hline(10, 13, 17, C("teal", 4))   # Mint mattress pad peek
    cv.p(11, 10, C("glass", 6))          # Interior UV sterilizer lamp

    # Swung-open 3/4 rear ambulance door leaf projecting back-left (x=5..10, y=7..22)
    cv.rect(5, 7, 10, 22, C("coolwhite", 0))
    for y in range(8, 22):
        for x in range(6, 10):
            if 10 <= y <= 14 and 7 <= x <= 9:
                cv.p(x, y, C("glass", 4 if x == 7 else 2))  # Rear door window
            elif y == 18:
                cv.p(x, y, C("green", 4))
            elif y == 19:
                cv.p(x, y, C("teal", 3))
            else:
                cv.p(x, y, C("white", 5 if x <= 7 else 3))

    # Fold-down steel diamond-plate rear boarding step (x=6..12, y=24..26)
    cv.rect(6, 24, 12, 26, C("steel", 0))
    cv.hline(7, 11, 25, C("steel", 5))

    # Sealed Yellow/Teal Biohazard Specimen Crate beside rear step (x=2..9, y=22..29 — ZERO text!)
    cv.rect(2, 22, 9, 29, C("kuro", 0))
    cv.rect(3, 23, 8, 25, C("cha", 7))   # Bright yellow 3/4 lid
    cv.rect(3, 26, 8, 28, C("teal", 3))  # Sealed mint-teal cooler body
    # 3-pixel biohazard trefoil dot motif on lid/front (pure geometric dots, ZERO text)
    cv.p(5, 24, C("kuro", 0))
    cv.p(6, 24, C("kuro", 0))
    cv.p(4, 27, C("cha", 6))
    cv.p(7, 27, C("cha", 6))

    # --- C. Right Aerodynamic Korean Ambulance Cab (x=55..76, y=7..24) ---
    for y in range(8, 25):
        if y <= 10:
            xr = 66 + (y - 8) * 2
        elif y <= 17:
            xr = 70 + (y - 10)
        else:
            xr = 76 if y <= 22 else 75
        cv.hline(55, xr, y, C("coolwhite", 0))

    # Cab brow emerald/cyan lightbar (x=58..66, y=5..7 — ZERO red!)
    cv.rect(58, 5, 66, 7, C("teal", 0))
    cv.hline(59, 65, 6, C("glass", 6))
    cv.p(60, 6, C("white", 6))
    cv.p(63, 6, C("green", 4))

    for y in range(9, 24):
        xr = 66 + (y - 8) * 2 if y <= 10 else (70 + (y - 10) if y <= 17 else 75)
        for x in range(55, xr):
            if y <= 10:
                cv.p(x, y, C("white", 6 if y == 9 else 5))
            elif y <= 18:
                cv.p(x, y, C("white", 5 if y <= 15 else 4))
            elif y == 19:
                cv.p(x, y, C("green", 4))
            elif y == 20:
                cv.p(x, y, C("teal", 4))
            else:
                cv.p(x, y, C("teal", 2))

    # Cab Side Window (x=57..66, y=11..17) + Raked Windshield (x=68..74, y=10..17)
    cv.rect(57, 11, 66, 17, C("navy", 0))
    for y in range(12, 17):
        for x in range(58, 66):
            d = (x - 58) + (y - 12)
            cv.p(x, y, C("white", 6) if d == 2 else (C("glass", 5) if d == 3 else C("glass", 2)))
    for y in range(10, 18):
        xr = min(74, 69 + (y - 10))
        cv.hline(67, xr, y, C("navy", 0))
        for x in range(68, xr):
            cv.p(x, y, C("white", 6) if (x + y) % 3 == 0 else C("glass", 5))

    # Mirror, headlamps & front bumper (strictly white/cyan/amber — ZERO red!)
    cv.rect(65, 14, 67, 17, C("kuro", 0))
    cv.p(66, 15, C("white", 5))
    cv.rect(73, 18, 76, 19, C("white", 6))
    cv.p(72, 19, C("glass", 6))
    cv.p(71, 20, C("cha", 6))
    cv.rect(72, 22, 76, 24, C("kuro", 1))

    # --- D. Ambulance Wheels (cx=23, cx=64, cy=25) ---
    for cx in (23, 64):
        cv.hline(cx - 5, cx + 5, 19, C("teal", 4))
        _draw_wheel_34(cv, cx, 25, radius=4.5, rim_style="ambulance")

    return cv


# ==============================================================================
# 4. oz-f18-veh-military-decon-truck (5x3 = 80x48px, vehicle)
#    군용 제독·방역 트럭 — Olive-drab & dark-slate Korean military chemical-decon
#    truck in 3/4 view with canvas/steel cargo canopy, chemical spray tanks,
#    and bright headlights.
# ==============================================================================


def build_military_decon_truck() -> Canvas:
    cv = Canvas(80, 48)
    _draw_ground_shadow(cv, 3, 77, 41, 45)

    # Heavy 6x6 military frame rails, transfer case & fuel drum under bed (y=35..40)
    cv.rect(8, 35, 72, 39, C("kuro", 0))
    cv.rect(38, 35, 49, 39, C("moss", 0))
    cv.rect(39, 36, 48, 38, C("midori", 2))
    cv.hline(39, 48, 36, C("steel", 4))

    # --- A. Rear Decon Chemical Spray Tanks & Pump Manifold (x=5..26, y=13..32) ---
    for tx0 in (6, 16):
        tx1 = tx0 + 9
        cv.rect(tx0, 14, tx1, 32, C("moss", 0))
        cv.hline(tx0 + 1, tx1 - 1, 13, C("steel", 0))
        for y in range(14, 32):
            for x in range(tx0 + 1, tx1):
                if y in (14, 15):
                    cv.p(x, y, C("steel", 6 if x <= tx0 + 4 else 4))  # 3/4 tank dome top
                elif y in (20, 27):
                    cv.p(x, y, C("kuro", 1))  # Heavy steel clamping band
                else:
                    sh = 4 if x <= tx0 + 3 else (3 if x <= tx0 + 6 else 1)
                    cv.p(x, y, C("teal", sh) if 21 <= y <= 26 else C("moss", sh))
        # Top brass pressure valve & gauge
        cv.rect(tx0 + 3, 11, tx0 + 6, 13, C("cha", 6))
        cv.p(tx0 + 4, 11, C("white", 6))

    # High-pressure stainless chemical header pipe & rear bumper decon spray boom (x=2..9, y=31..39)
    cv.hline(6, 26, 23, C("steel", 5))
    cv.vline(5, 23, 36, C("steel", 4))
    cv.rect(2, 34, 6, 38, C("steel", 0))
    cv.vline(3, 34, 38, C("cha", 6))  # Brass decon misting nozzle bar
    cv.p(2, 35, C("glass", 6))
    cv.p(2, 37, C("glass", 6))

    # --- B. Forward Ribbed Olive-Drab Canvas/Steel Decon Canopy (x=26..50, y=8..32) ---
    for y in range(8, 33):
        inset = 2 if y == 8 else (1 if y <= 10 else 0)
        cv.hline(26 + inset, 50 - inset, y, C("moss", 0))
    for y in range(9, 32):
        inset = 1 if y <= 10 else 0
        for x in range(27 + inset, 50 - inset):
            is_rib = (x - 27) % 6 == 0
            # 3/4 Arched Canvas Roof Plane (y=9..18 — ~38% of canopy height)
            if y <= 18:
                if is_rib:
                    cv.p(x, y, C("midori", 5 if y <= 13 else 4))
                else:
                    camo = ((x // 4) + (y // 3)) % 3
                    if camo == 0:
                        cv.p(x, y, C("moss", 4 if y <= 13 else 3))
                    elif camo == 1:
                        cv.p(x, y, C("midori", 4 if y <= 13 else 3))
                    else:
                        cv.p(x, y, C("straw", 3 if y <= 13 else 2))
            elif y == 19:
                cv.p(x, y, C("midori", 5))  # Canopy eave rope ridge
            else:
                # Vertical canvas side curtain with tie-down grommets & dark-slate camo patch
                if is_rib:
                    cv.p(x, y, C("moss", 1))
                elif 33 <= x <= 43 and 22 <= y <= 27:
                    # Rolled-up canvas inspection window showing steel NBC filter rack inside
                    if y in (22, 23):
                        cv.p(x, y, C("straw", 4))  # Rolled canvas bundle
                    else:
                        cv.p(x, y, C("steel", 4) if x % 3 == 0 else C("kuro", 1))
                else:
                    slate = ((x // 5) + (y // 4)) % 3 == 0
                    cv.p(x, y, C("kuro", 2) if slate else C("midori", 2 if y <= 27 else 1))
    # Canvas tie-down cord dots along bottom hem (y=30)
    for gx in range(29, 49, 4):
        cv.p(gx, 30, C("straw", 4))

    # --- C. Olive & Dark-Slate Steel Flatbed Drop-Sides (x=5..51, y=31..36) ---
    cv.rect(5, 31, 51, 36, C("moss", 0))
    cv.hline(6, 50, 32, C("midori", 4))
    cv.hline(6, 50, 33, C("midori", 2))
    cv.hline(6, 50, 34, C("kuro", 2))
    for sx in range(8, 50, 7):
        cv.vline(sx, 32, 35, C("steel", 3))
    # Yellow/black military quarantine hazard marker on rear corner
    _draw_hazard_chevron_h(cv, 6, 13, 34, 35, period=4)

    # Vertical exhaust snorkel stack between bed and cab (x=50..52, y=6..31)
    cv.rect(50, 7, 52, 31, C("kuro", 0))
    cv.vline(51, 7, 30, C("steel", 4))
    cv.hline(50, 53, 6, C("steel", 5))

    # --- D. Korean Military K-511 Angular 3/4 Cab (x=53..76, y=12..37) ---
    for y in range(12, 38):
        if y <= 15:
            xr = 66 + (y - 12)
        elif y <= 24:
            xr = 69 + (y - 15) // 2
        elif y <= 27:
            xr = 75
        else:
            xr = 76 if y <= 35 else 75
        cv.hline(53, xr, y, C("moss", 0))

    # Roof circular commander hatch & amber military decon beacon (x=57..65, y=9..12)
    cv.rect(56, 10, 62, 12, C("moss", 0))
    cv.hline(57, 61, 11, C("midori", 4))
    cv.rect(63, 9, 66, 12, C("kuro", 0))
    cv.rect(64, 10, 65, 11, C("cha", 7))

    # Cab 3/4 Roof (y=13..17), Split Windshield & Olive/Dark-Slate Camo Hood/Doors
    for y in range(13, 37):
        xr = (
            66 + (y - 12)
            if y <= 15
            else (69 + (y - 15) // 2 if y <= 24 else (75 if y <= 27 else 75))
        )
        for x in range(54, xr):
            if y <= 17:
                cv.p(x, y, C("midori", 5 if y == 13 else (4 if (x + y) % 5 != 0 else 3)))
            elif y <= 25:
                cv.p(x, y, C("midori", 3 if x < 66 else 4))
            elif y <= 28:
                # 3/4 Military Squared Front Hood Plane (x=66..75, y=24..28)
                cv.p(x, y, C("midori", 4 if x >= 65 else 3))
            else:
                slate_patch = ((x + y) // 5) % 2 == 0
                cv.p(x, y, C("kuro", 2) if slate_patch else C("midori", 2))

    # Cab Side Window (x=55..65, y=18..24) + Flat Ballistic Front Windshield (x=67..72, y=17..24)
    cv.rect(55, 18, 65, 24, C("kuro", 0))
    for y in range(19, 24):
        for x in range(56, 65):
            d = (x - 56) + (y - 19)
            cv.p(x, y, C("white", 6) if d == 2 else (C("glass", 4) if d == 3 else C("glass", 1)))
    for y in range(17, 25):
        xr = min(72, 68 + (y - 17) // 2)
        cv.hline(66, xr, y, C("kuro", 0))
        for x in range(67, xr):
            cv.p(x, y, C("glass", 5 if (x + y) % 3 == 0 else 2))

    # Door seam, grab handle, steel brush-guard grille & twin bright headlights (x=71..77, y=28..37)
    cv.frame(55, 25, 65, 35, C("moss", 1))
    cv.hline(57, 59, 27, C("steel", 4))
    cv.rect(72, 28, 76, 36, C("kuro", 0))
    for gy in (29, 31, 33):
        cv.hline(73, 75, gy, C("steel", 3))
    # Bright warm-white military halogen headlights + front decon bumper nozzles
    cv.rect(72, 29, 75, 31, C("yellow", 5))
    cv.p(73, 29, C("white", 6))
    cv.p(70, 31, C("cha", 6))  # Amber turn lamp
    cv.rect(73, 35, 77, 37, C("steel", 3))
    cv.p(76, 36, C("cha", 6))  # Front tow shackle

    # --- E. 6-Wheel Heavy Military Off-Road Tires (cx=15, cx=29, cx=64, cy=39) ---
    for cx in (15, 29, 64):
        cv.hline(cx - 6, cx + 6, 33, C("midori", 4))
        _draw_wheel_34(cv, cx, 39, radius=5.2, rim_style="military")

    return cv


# ==============================================================================
# 5. oz-f18-veh-delivery-scooter-duo (2x2 = 32x32px, vehicle, bike-side)
#    방치된 배달 오토바이 한 쌍 — Two Korean street delivery scooters (one upright
#    with rear insulated delivery box, one tipped on kick-stand) on asphalt in
#    3/4 view (ZERO text).
# ==============================================================================


def build_delivery_scooter_duo() -> Canvas:
    cv = Canvas(32, 32)
    # Two staggered asphalt ground shadows
    _draw_ground_shadow(cv, 2, 24, 15, 18)
    _draw_ground_shadow(cv, 5, 30, 26, 30)

    # --- A. Scooter 1 (Upper-Left, Upright Korean Mint/Blue Delivery Scooter, x=1..24, y=1..17) ---
    # Rear & Front scooter wheels (cx=6, cy=14 and cx=19, cy=14, radius=2.9)
    for wcx in (6, 19):
        wcy = 14
        for y in range(wcy - 3, wcy + 4):
            for x in range(wcx - 3, wcx + 4):
                d = math.hypot(x - wcx, y - wcy)
                if d <= 3.0:
                    cv.p(x, y, C("kuro", 1 if d >= 1.8 else 0))
                    if d < 1.6:
                        cv.p(x, y, C("steel", 5))

    # Step-through floorboard & engine casing (x=7..17, y=11..14)
    cv.rect(6, 11, 17, 13, C("kuro", 0))
    cv.hline(8, 15, 12, C("steel", 3))
    cv.line(11, 13, 9, 16, C("steel", 4))  # Center stand legs

    # Rear Square Insulated Delivery Box (`배달통`, x=1..8, y=3..10 — ZERO text!)
    cv.rect(1, 3, 8, 10, C("teal", 0))
    cv.hline(2, 7, 4, C("white", 6))    # Crisp 3/4 white/mint lid top
    cv.hline(2, 7, 5, C("teal", 5))
    cv.rect(2, 6, 7, 9, C("teal", 4))   # Mint insulated delivery box body
    cv.vline(7, 6, 9, C("teal", 2))
    cv.p(4, 7, C("steel", 6))           # Silver lid clasp latch
    cv.p(1, 9, C("red", 4))             # Rear scooter tail light

    # Black rider saddle (x=8..13, y=8..10) + Mint/Blue front leg-shield fairing (x=14..21, y=5..12)
    cv.rect(8, 8, 13, 10, C("kuro", 2))
    cv.hline(9, 12, 8, C("kuro", 4))
    cv.rect(15, 6, 20, 12, C("teal", 0))
    for y in range(6, 12):
        cv.p(16, y, C("teal", 4))
        cv.p(17, y, C("teal", 5 if y <= 8 else 4))
        cv.p(18, y, C("white", 5 if y <= 8 else 4))
    # Handlebars, clear delivery windscreen & headlamp (x=15..22, y=2..7)
    cv.rect(15, 4, 17, 5, C("kuro", 2))
    cv.line(18, 2, 20, 5, C("glass", 6))
    cv.line(17, 2, 19, 5, C("white", 6))
    cv.rect(19, 6, 21, 7, C("yellow", 5))
    cv.hline(18, 22, 10, C("teal", 4))  # Front wheel fender

    # --- B. Scooter 2 (Lower-Right, Tipped/Leaning Red/Silver Courier Scooter, x=5..29, y=13..29) ---
    # Tilted rear & front wheels (cx=10, cy=25 and cx=24, cy=25, squashed 3/4 ellipse from lean!)
    for wcx, wcy in ((10, 25), (24, 25)):
        for y in range(wcy - 3, wcy + 4):
            for x in range(wcx - 3, wcx + 4):
                d = math.hypot((x - wcx) * 0.9, (y - wcy) * 1.15)
                if d <= 3.1:
                    cv.p(x, y, C("kuro", 2 if d >= 1.9 and y <= wcy else 0))
                    if d < 1.7:
                        cv.p(x, y, C("steel", 5))

    # Leaning courier scooter body & side kickstand (x=10..23, y=20..26)
    cv.rect(10, 22, 22, 25, C("kuro", 0))
    cv.hline(12, 20, 23, C("steel", 4))
    cv.line(15, 25, 13, 28, C("steel", 5))  # Extended side kickstand

    # Askew Thermal Delivery Box on rear rack (x=5..12, y=15..22 — lid slightly ajar!)
    cv.rect(5, 15, 12, 22, C("aka", 0))
    cv.hline(6, 11, 16, C("cha", 7))   # Tilted warm-amber/red 3/4 thermal lid
    cv.rect(6, 17, 11, 21, C("aka", 5))
    cv.vline(11, 17, 21, C("aka", 3))
    cv.hline(7, 10, 18, C("white", 5))  # Reflective safety strip (ZERO text)

    # Slanted black seat (x=12..17, y=19..22) + Red/Silver tilted front cowl (x=18..26, y=16..23)
    cv.rect(12, 19, 17, 21, C("kuro", 2))
    cv.hline(13, 16, 19, C("kuro", 4))
    for y in range(17, 24):
        sh_x = (y - 17) // 3
        cv.rect(19 + sh_x, y, 23 + sh_x, y, C("aka", 5 if y <= 19 else 4))
        cv.p(23 + sh_x, y, C("steel", 5))
    # Tilted handlebars (one grip high, one low from lean!) & headlamp
    cv.line(18, 14, 21, 18, C("kuro", 3))
    cv.p(18, 13, C("steel", 6))  # Raised mirror glinting
    cv.rect(23, 17, 25, 18, C("yellow", 5))
    cv.hline(22, 26, 21, C("aka", 4))

    # Dropped White Delivery Helmet resting on asphalt at bottom-right (x=26..30, y=26..29)
    cv.rect(26, 26, 30, 29, C("kuro", 0))
    cv.rect(27, 26, 29, 28, C("white", 6))
    cv.p(29, 27, C("glass", 2))  # Dark helmet visor

    return cv


# ==============================================================================
# 6. oz-f18-veh-burned-taxi-sedan (4x2 = 64x32px, vehicle, car-side)
#    그을린 방치 택시 — Orange/silver Seoul-style taxi sedan in 3/4 view with
#    distinctive taxi roof cap (pure icon/shape, ZERO text), scorched hood,
#    and missing wheel.
# ==============================================================================


def build_burned_taxi_sedan() -> Canvas:
    cv = Canvas(64, 32)
    _draw_ground_shadow(cv, 3, 60, 25, 29)
    # Extra charred soot stain on pavement beneath scorched front engine & missing wheel
    for y in range(26, 30):
        for x in range(41, 59):
            if _hnoise(x, y, 66) < 150:
                cv.p(x, y, C("darkwood", 0))

    # --- A. 3/4 Taxi Sedan Silhouette (tilted slightly nose-down on right due to missing front wheel!) ---
    for y in range(9, 26):
        if y == 9:
            xl, xr = 18, 35
        elif y == 10:
            xl, xr = 15, 38
        elif y == 11:
            xl, xr = 12, 41
        elif y == 12:
            xl, xr = 8, 43
        elif y == 13:
            xl, xr = 4, 46
        elif y <= 16:
            xl, xr = 3, 57
        elif y <= 24:
            xl, xr = 3, 59
        else:
            xl, xr = 42, 58  # Nose sags 1px lower on concrete blocks!
        cv.hline(xl, xr, y, C("darkwood", 0) if y >= 14 else C("kuro", 0))

    # --- B. Distinctive Korean Taxi Roof Cap (`갓등`, x=23..32, y=5..8 — PURE ICON SHAPE, ZERO TEXT!) ---
    cv.hline(24, 31, 5, C("kuro", 0))
    cv.rect(23, 6, 32, 8, C("kuro", 0))
    # Classic sloped cream/amber Korean taxi roof lantern dome
    cv.hline(25, 30, 6, C("yellow", 5))
    cv.hline(24, 31, 7, C("cha", 6))
    cv.p(27, 6, C("white", 6))
    cv.p(28, 7, C("cha", 4))

    # --- C. 3/4 Roof Deck + Shattered Burned-Out Cabin Windows ---
    for y in range(10, 13):
        for x in range(16, 37):
            # Soot creeping from right windshield onto orange taxi roof
            if x >= 32 and _hnoise(x, y, 88) < 140:
                cv.p(x, y, C("darkwood", 2))
            else:
                cv.p(x, y, C("aka", 6 if y == 10 else 5))

    # Silver rear trunk deck (x=5..13, y=13..16)
    for y in range(13, 17):
        for x in range(5, 14):
            cv.p(x, y, C("steel", 5 if y <= 14 else 4))

    # Burned-out dark hollow cabin windows & shattered windshield (x=15..44, y=11..17)
    cv.rect(15, 11, 36, 16, C("ink", 0))
    cv.vline(25, 11, 16, C("kuro", 2))  # Charred B-pillar
    # Jagged remaining broken glass shards in window corners only
    for gx, gy in ((16, 12), (17, 15), (27, 15), (34, 12)):
        cv.p(gx, gy, C("glass", 4))
    for y in range(11, 17):
        xr = min(44, 38 + (y - 11))
        cv.hline(37, xr, y, C("ink", 0))
    cv.p(38, 15, C("glass", 3))
    cv.p(42, 16, C("glass", 4))

    # --- D. Seoul Orange/Silver Body Transitioning Into Scorched Charred Front Hood (x=4..58, y=14..24) ---
    # 3/4 Scorched & Warped Front Hood Plane (x=43..57, y=14..18)
    for y in range(14, 19):
        for x in range(43, 58):
            n = _hnoise(x, y, 91)
            if x >= 48 or n < 120:
                # Blackened fire-charred metal & rust-oxidized blistered paint
                if (x + y) % 5 == 0:
                    cv.p(x, y, C("brick", 2))  # Heat-oxidized rust patch
                elif n < 80:
                    cv.p(x, y, C("darkwood", 0))
                else:
                    cv.p(x, y, C("kuro", 2 if y == 14 else 1))
            else:
                cv.p(x, y, C("aka", 4))

    # Side doors & fenders: silver rear quarter -> Seoul haechi-orange doors -> scorched front fender
    for y in range(17, 25):
        for x in range(4, 58):
            if x <= 14:
                # Silver rear quarter panel
                cv.p(x, y, C("steel", 4 if y <= 19 else 3))
            elif x <= 39:
                # Iconic Seoul orange taxi doors with soot streaks near front
                soot = x >= 34 and _hnoise(x, y, 95) < 110
                if soot:
                    cv.p(x, y, C("darkwood", 2))
                elif y == 17:
                    cv.p(x, y, C("aka", 6))
                elif y == 20:
                    cv.p(x, y, C("cha", 4))  # Side rub molding
                elif y <= 22:
                    cv.p(x, y, C("aka", 5 if y <= 19 else 4))
                else:
                    cv.p(x, y, C("kuro", 1))
            else:
                # Heavily scorched front fender & burned-out nose
                n = _hnoise(x, y, 99)
                if n < 70:
                    cv.p(x, y, C("brick", 1))
                elif n < 160:
                    cv.p(x, y, C("darkwood", 1))
                else:
                    cv.p(x, y, C("kuro", 1))

    # Door seams, rear taillight & hollow burned-out front headlight socket
    cv.vline(25, 17, 23, C("darkwood", 1))
    cv.vline(36, 17, 23, C("darkwood", 0))
    cv.rect(3, 17, 5, 19, C("red", 3))
    cv.rect(54, 19, 57, 21, C("ink", 0))      # Hollow burned-out headlamp socket
    cv.rect(53, 22, 59, 25, C("darkwood", 0)) # Melted/sagging front bumper

    # --- E. Rear Deflated Tire (cx=14, cy=24) vs MISSING Front Wheel on Concrete Bricks (cx=48) ---
    cv.hline(9, 19, 19, C("steel", 3))
    _draw_wheel_34(cv, 14, 24, radius=4.3, rim_style="steel", flat=True)

    # Empty dark front wheel well (cx=48, cy=23) + exposed rusted brake rotor + concrete cinderblock!
    for y in range(19, 26):
        for x in range(43, 54):
            if math.hypot(x - 48, y - 23) <= 5.2:
                cv.p(x, y, C("darkwood", 0))
    # Stacked concrete blocks propping axle (x=45..51, y=25..28)
    cv.rect(44, 25, 52, 28, C("concrete", 0))
    cv.rect(45, 26, 51, 27, C("concrete", 3))
    cv.hline(45, 51, 25, C("concrete", 4))
    # Exposed rusted iron brake disc & 4 wheel studs at (48, 23)
    for y in range(21, 26):
        for x in range(46, 51):
            if math.hypot(x - 48, y - 23) <= 2.4:
                cv.p(x, y, C("brick", 3 if (x + y) % 2 == 0 else 2))
    cv.p(48, 23, C("steel", 4))  # Axle hub center

    return cv


# ==============================================================================
# 7. oz-f18-str-razorwire-sandbag-h (3x2 = 48x32px, structure)
#    윤형철조망 모래주머니 가로 진지 — Stacked olive/tan sandbag wall topped with
#    coiled steel razor wire and wooden stakes in 3/4 view.
# ==============================================================================


def build_razorwire_sandbag_h() -> Canvas:
    cv = Canvas(48, 32)
    _draw_ground_shadow(cv, 2, 46, 26, 30)

    # --- A. 3 Staggered Courses of Olive & Tan Burlap Sandbags (x=2..45, y=13..28) ---
    # Bottom course (4 bags across x=2..45, y=22..28)
    bot_bags = [(2, 11, True, 1), (13, 11, False, 2), (24, 11, True, 3), (35, 11, False, 4)]
    for bx, bw, is_ol, sd in bot_bags:
        _draw_sandbag_34(cv, bx, 22, bw, 7, olive=is_ol, seed=sd)

    # Middle staggered course (4 bags across x=4..44, y=17..23)
    mid_bags = [(3, 10, False, 5), (13, 11, True, 6), (24, 10, False, 7), (34, 11, True, 8)]
    for bx, bw, is_ol, sd in mid_bags:
        _draw_sandbag_34(cv, bx, 17, bw, 6, olive=is_ol, seed=sd)

    # Top crest course (3 longer sandbags + 1 angled side bag, x=4..43, y=13..18)
    top_bags = [(4, 10, True, 9), (14, 10, False, 10), (24, 10, True, 11), (34, 9, False, 12)]
    for bx, bw, is_ol, sd in top_bags:
        _draw_sandbag_34(cv, bx, 13, bw, 6, olive=is_ol, seed=sd)

    # --- B. Crossed Wooden Barricade Stakes Driven into Crest (x=8..12, 22..26, 36..40, y=3..15) ---
    for sx in (10, 24, 38):
        # Crossed X-picket cedar timber stakes
        cv.line(sx - 3, 4, sx + 2, 15, C("wood", 0))
        cv.line(sx - 2, 4, sx + 3, 15, C("cedar", 4))
        cv.line(sx + 3, 4, sx - 2, 15, C("wood", 0))
        cv.line(sx + 2, 4, sx - 3, 15, C("cedar", 5))
        # Sharpened stake tips
        cv.p(sx - 2, 3, C("cedar", 6))
        cv.p(sx + 2, 3, C("cedar", 6))

    # --- C. Coiled Steel Concertina Razor Wire Along Top Crest (x=5..42, y=3..14) ---
    # Tensioned horizontal spine wire
    cv.hline(5, 42, 9, C("steel", 3))
    for lcx in range(7, 42, 5):
        _draw_razor_coil_loop(cv, lcx, 9, rx=3, ry=5)

    return cv


# ==============================================================================
# 8. oz-f18-str-razorwire-sandbag-v (1x3 = 16x48px, structure)
#    윤형철조망 모래주머니 세로 진지 — Vertical 1x3 sandbag & razor-wire
#    barricade segment in 3/4 view.
# ==============================================================================


def build_razorwire_sandbag_v() -> Canvas:
    cv = Canvas(16, 48)
    # Right-flank & south-toe ground contact shadow
    cv.rect(12, 8, 14, 45, C("kuro", 0))
    cv.rect(2, 44, 14, 46, C("kuro", 0))
    cv.hline(3, 14, 46, C("asphalt", 0))

    # --- A. Stacked North-South Olive & Tan Sandbag Courses (x=1..12, y=7..44) ---
    # Lower flared base bags along flanks (x=1..12, y=10..44)
    for by in range(8, 39, 6):
        is_ol = ((by // 6) % 2 == 0)
        _draw_sandbag_34(cv, 1, by, 6, 7, olive=is_ol, seed=by)
        _draw_sandbag_34(cv, 6, by + 2, 7, 7, olive=not is_ol, seed=by + 1)

    # Top spine course of plump 3/4 north-south sandbags (x=2..11, y=7..38)
    for idx, by in enumerate(range(7, 37, 6)):
        _draw_sandbag_34(cv, 2, by, 10, 7, olive=(idx % 2 == 0), seed=50 + idx)

    # Visible 3/4 South End-Wall Cross-Section (x=1..12, y=36..44)
    _draw_sandbag_34(cv, 1, 39, 6, 6, olive=True, seed=71)
    _draw_sandbag_34(cv, 6, 39, 7, 6, olive=False, seed=72)
    _draw_sandbag_34(cv, 2, 35, 10, 6, olive=True, seed=73)

    # --- B. Wooden Stakes & North-South Concertina Razor-Wire Coils (x=3..11, y=2..36) ---
    for sy in (8, 20, 32):
        cv.line(4, sy - 3, 10, sy + 2, C("wood", 0))
        cv.line(4, sy - 2, 10, sy + 3, C("cedar", 5))
        cv.line(10, sy - 3, 4, sy + 2, C("cedar", 4))

    # Vertical tension spine + overlapping elliptical razor-wire loops down the crest
    cv.vline(7, 3, 35, C("steel", 3))
    for lcy in range(5, 35, 5):
        _draw_razor_coil_loop(cv, 7, lcy, rx=4, ry=3)

    return cv


# ==============================================================================
# 9. oz-f18-str-quarantine-fence-h (3x2 = 48x32px, structure)
#    방역 통제 철망 펜스 가로 — Chain-link & yellow/black chevron hazard barrier
#    fence with warning beacon lamp on top post (ZERO text).
# ==============================================================================


def build_quarantine_fence_h() -> Canvas:
    cv = Canvas(48, 32)
    _draw_ground_shadow(cv, 2, 46, 27, 30)

    # --- A. 3/4 Concrete Jersey Base Curb + Yellow/Black Hazard Barrier Band (x=2..45, y=19..28) ---
    cv.rect(2, 19, 45, 28, C("concrete", 0))
    # 3/4 Concrete curb top ledge (y=19..20)
    cv.hline(3, 44, 19, C("concrete", 5))
    cv.hline(3, 44, 20, C("concrete", 4))
    # Bold yellow/black chevron hazard barrier strip (y=21..24 — ZERO text!)
    _draw_hazard_chevron_h(cv, 3, 44, 21, 24, period=6)
    # Flared concrete jersey toe with forklift drainage slots (y=25..28)
    cv.hline(3, 44, 25, C("concrete", 4))
    cv.hline(2, 45, 26, C("concrete", 3))
    cv.hline(2, 45, 27, C("concrete", 2))
    for fx in (10, 33):
        cv.rect(fx, 26, fx + 4, 28, C("kuro", 0))

    # --- B. Galvanized Top/Mid Fence Rails + Crisp Binary-Alpha Chain-Link Mesh (y=6..19) ---
    # Top angled barbed-wire security strands (y=4..5)
    cv.hline(4, 43, 4, C("steel", 4))
    for bx in range(7, 42, 6):
        cv.p(bx, 3, C("white", 6))  # Barb glint

    # Horizontal tubular steel top rail (y=6..7) & bottom rail (y=18)
    cv.hline(3, 44, 6, C("steel", 1))
    cv.hline(3, 44, 7, C("steel", 5))
    cv.hline(3, 44, 18, C("steel", 3))

    # Crisp diamond chain-link wire mesh (y=8..17) — open transparent diamond holes!
    for y in range(8, 18):
        for x in range(5, 43):
            if (x + y) % 4 == 0:
                cv.p(x, y, C("steel", 5 if y <= 12 else 4))
            elif (x - y) % 4 == 0:
                cv.p(x, y, C("steel", 3))

    # Diagonal yellow quarantine caution tape tied across chain-link mesh (y=12..14 — ZERO text)
    for x in range(6, 42):
        ty = 12 + ((x // 12) % 2)
        cv.p(x, ty, C("cha", 7) if (x // 2) % 2 == 0 else C("kuro", 0))

    # --- C. 3 Galvanized Vertical Steel Fence Posts (x=3..5, x=23..25, x=42..44) ---
    for px0 in (3, 23, 42):
        cv.rect(px0, 4, px0 + 2, 27, C("steel", 0))
        cv.vline(px0 + 1, 5, 26, C("steel", 5))
        cv.p(px0 + 1, 4, C("white", 6))

    # --- D. Glowing Rotary Quarantine Warning Beacon Lamp on Center Post (x=22..26, y=1..5) ---
    cv.rect(22, 1, 26, 5, C("kuro", 0))
    cv.rect(23, 2, 25, 4, C("aka", 6))
    cv.p(23, 2, C("white", 6))  # Bright specular flash on beacon dome
    cv.p(24, 3, C("cha", 7))
    cv.hline(22, 26, 5, C("steel", 4))

    return cv


# ==============================================================================
# 10. oz-f18-str-quarantine-fence-gate (4x3 = 64x48px, structure)
#     방역 검문 철망 게이트 — Double-leaf chain-link quarantine gate with concrete
#     jersey blocks flanking a central checkpoint opening (`dx=1..2` transparent
#     at bottom row) and overhead floodlight bar (ZERO text).
# ==============================================================================


def build_quarantine_fence_gate() -> Canvas:
    cv = Canvas(64, 48)

    # --- A. Flanking Concrete Jersey Blocks & Heavy Gate Pillars (dx=0: x=1..15, dx=3: x=48..62) ---
    for is_left in (True, False):
        bx0 = 1 if is_left else 48
        bx1 = 15 if is_left else 62
        # Ground shadow strictly inside dx=0 / dx=3
        _draw_ground_shadow(cv, bx0, bx1, 43, 46)

        # Heavy 3/4 Concrete Jersey Barrier Block (y=29..44)
        cv.rect(bx0, 29, bx1, 44, C("concrete", 0))
        cv.hline(bx0 + 1, bx1 - 1, 30, C("concrete", 5))
        cv.hline(bx0 + 1, bx1 - 1, 31, C("concrete", 4))
        _draw_hazard_chevron_h(cv, bx0 + 1, bx1 - 1, 32, 35, period=6)
        for y in range(36, 44):
            for x in range(bx0 + 1, bx1):
                cv.p(x, y, C("concrete", 4 if y <= 38 else (3 if y <= 41 else 2)))
        # Forklift pocket at jersey toe
        cv.rect(bx0 + 5, 42, bx0 + 9, 44, C("kuro", 0))

        # Side chain-link wing above jersey block (y=13..29)
        wx0 = bx0 + 1 if is_left else bx0 + 4
        wx1 = bx1 - 4 if is_left else bx1 - 1
        cv.hline(wx0, wx1, 13, C("steel", 5))
        cv.hline(wx0, wx1, 28, C("steel", 3))
        for y in range(14, 28):
            for x in range(wx0, wx1 + 1):
                if (x + y) % 3 == 0:
                    cv.p(x, y, C("steel", 4))

        # Heavy galvanized hinge gate post standing next to checkpoint opening
        gx0 = 12 if is_left else 48
        gx1 = 15 if is_left else 51
        cv.rect(gx0, 8, gx1, 43, C("steel", 0))
        cv.vline(gx0 + 1, 9, 42, C("steel", 6))
        cv.vline(gx0 + 2, 9, 42, C("steel", 4))

    # --- B. Swung-Open Double-Leaf Chain-Link Gate Doors in 3/4 Perspective (y=13..31) ---
    # Left leaf (x=16..24) & Right leaf (x=39..47) swung inward/northward so ENTIRE
    # bottom tile row of dx=1..2 (`x=16..47, y=32..47`) is 100% transparent!
    for is_left in (True, False):
        xs = range(16, 25) if is_left else range(39, 48)
        for x in xs:
            dist = (x - 16) if is_left else (47 - x)  # 0..8 from hinge inward
            lift = (dist + 1) // 2                    # Foreshortened 3/4 upward swing (0..4px)
            yt = 15 - lift
            yb = 31 - lift
            # Top & bottom tubular steel leaf rails
            cv.p(x, yt, C("steel", 0))
            cv.p(x, yt + 1, C("steel", 5))
            cv.p(x, yb, C("steel", 0))
            # Outer latch stile vertical bar at free end (`dist == 8`)
            if dist == 8:
                cv.vline(x, yt, yb, C("steel", 5))
                cv.p(x, (yt + yb) // 2, C("cha", 6))  # Brass padlock clasp
            elif dist == 0:
                cv.vline(x, yt, yb, C("steel", 3))
            else:
                # Yellow/black hazard kickplate near bottom of gate leaf
                for y in range(yb - 3, yb):
                    is_yel = ((x + y) // 2) % 2 == 0
                    cv.p(x, y, C("cha", 6) if is_yel else C("kuro", 0))
                # Diamond chain-link wire mesh in upper gate leaf
                for y in range(yt + 2, yb - 3):
                    if (x + y) % 3 == 0:
                        cv.p(x, y, C("steel", 5))
                    elif (x - y) % 4 == 0:
                        cv.p(x, y, C("steel", 3))

    # --- C. Overhead Steel Truss Floodlight Bar Spanning Gate (x=6..57, y=2..13) ---
    cv.rect(8, 5, 55, 12, C("steel", 0))
    # 3/4 Top Overhead Catwalk/Conduit Plane (y=5..8)
    for y in range(6, 9):
        for x in range(9, 55):
            cv.p(x, y, C("steel", 6 if y == 6 else (5 if (x + y) % 4 != 0 else 3)))
    # Front Truss Header with Yellow/Black Quarantine Hazard Band (y=9..11 — ZERO text!)
    _draw_hazard_chevron_h(cv, 9, 54, 9, 11, period=6)

    # 3 Overhead Bright Halogen Checkpoint Floodlight Pods (x=17..22, 29..34, 41..46, y=2..7)
    for fx0 in (17, 29, 41):
        cv.rect(fx0, 2, fx0 + 5, 7, C("kuro", 0))
        cv.hline(fx0 + 1, fx0 + 4, 3, C("steel", 5))   # 3/4 floodlight hood top
        cv.rect(fx0 + 1, 4, fx0 + 4, 6, C("yellow", 5))  # Blazing warm halogen lens
        cv.hline(fx0 + 2, fx0 + 3, 4, C("white", 6))
    # Flanking red/blue checkpoint rotary beacons on gate posts (x=12..15 & x=48..51, y=4..7)
    cv.rect(12, 4, 15, 7, C("kuro", 0))
    cv.rect(13, 5, 14, 6, C("aka", 6))
    cv.rect(48, 4, 51, 7, C("kuro", 0))
    cv.rect(49, 5, 50, 6, C("blue", 5))

    # Strictly enforce `dx=1..2` (`x=16..47`) 100% transparent across bottom row (`y=32..47`)
    cv.clear_rect(16, 32, 47, 47)

    return cv


# ==============================================================================
# 11. oz-f18-prop-decon-spray-arch (3x3 = 48x48px, structure)
#     방역 소독 분사 게이트 — Yellow-and-steel walk-through decontamination
#     misting arch frame with side chemical drums and rubber floor mat
#     (`dx=1` transparent center passage, ZERO text).
# ==============================================================================


def build_decon_spray_arch() -> Canvas:
    cv = Canvas(48, 48)

    # --- A. Left (`dx=0`: x=1..15) & Right (`dx=2`: x=32..46) Rubber Floor Mats & Shadows ---
    for is_left in (True, False):
        mx0 = 1 if is_left else 32
        mx1 = 15 if is_left else 46
        _draw_ground_shadow(cv, mx0, mx1, 43, 46)

        # Heavy 3/4 Ribbed Black-Rubber Containment Floor Mat with Yellow Bevel (y=36..44)
        cv.rect(mx0, 36, mx1, 44, C("kuro", 0))
        cv.hline(mx0 + 1, mx1 - 1, 37, C("cha", 6))  # Safety yellow beveled curb edge
        for y in range(38, 43):
            for x in range(mx0 + 1, mx1):
                cv.p(x, y, C("kuro", 3 if y % 2 == 0 and x % 2 == 0 else 1))
        _draw_hazard_chevron_h(cv, mx0 + 1, mx1 - 1, 43, 43, period=4)

    # --- B. Side Blue/Teal Disinfectant Chemical Drums (`x=1..7` & `x=40..46`, y=21..39) ---
    for dx0, is_left in ((1, True), (40, False)):
        dx1 = dx0 + 6
        cv.rect(dx0, 22, dx1, 39, C("navy", 0))
        cv.hline(dx0 + 1, dx1 - 1, 21, C("navy", 0))
        for y in range(22, 39):
            for x in range(dx0 + 1, dx1):
                if y <= 24:
                    # 3/4 cylindrical drum top plane
                    cv.p(x, y, C("blue", 5 if x <= dx0 + 3 else 4))
                elif y in (28, 34):
                    cv.p(x, y, C("cha", 6))  # Yellow chemical drum band (ZERO text)
                else:
                    sh = 4 if x <= dx0 + 2 else (3 if x <= dx0 + 4 else 1)
                    cv.p(x, y, C("blue", sh))
        # White bung cap & braided feed hose into arch pillar
        cv.p(dx0 + 2, 22, C("white", 6))
        if is_left:
            cv.hline(6, 9, 26, C("steel", 5))
        else:
            cv.hline(38, 41, 26, C("steel", 5))

    # --- C. Walk-Through Yellow-and-Steel Portal Columns (`x=8..15` & `x=32..39`, y=9..41) ---
    for px0, is_left in ((8, True), (32, False)):
        px1 = px0 + 7
        cv.rect(px0, 9, px1, 41, C("kuro", 0))
        for y in range(10, 40):
            for x in range(px0 + 1, px1):
                rel = x - px0
                if rel in (1, 2):
                    cv.p(x, y, C("cha", 7 if rel == 1 else 6))  # Bright yellow safety frame
                elif rel in (3, 4):
                    cv.p(x, y, C("yellow", 4 if y % 7 != 0 else 2))
                else:
                    cv.p(x, y, C("steel", 4 if rel == 5 else 3))
        # Bolted steel base flange on rubber mat (y=39..41)
        cv.rect(px0, 39, px1, 41, C("steel", 0))
        cv.hline(px0 + 1, px1 - 1, 40, C("steel", 5))

        # Brass side misting nozzles mounted along inner edge (`x=15` and `x=32`)
        noz_x = 15 if is_left else 32
        for ny in (19, 26, 33):
            cv.p(noz_x, ny, C("white", 6))
            cv.p(noz_x, ny + 1, C("glass", 6))

    # Control gauge box on right column front (`x=33..38, y=21..27`, ZERO text)
    cv.rect(33, 21, 38, 27, C("steel", 0))
    cv.rect(34, 22, 37, 26, C("steel", 5))
    cv.p(35, 23, C("green", 4))
    cv.p(36, 23, C("glass", 6))
    cv.hline(34, 37, 25, C("kuro", 1))

    # --- D. 3/4 Yellow-and-Steel Overhead Misting Arch Header (x=7..40, y=3..16) ---
    cv.rect(7, 4, 40, 14, C("kuro", 0))
    # 3/4 Lit Top Deck of Arch (y=5..9) + Stainless High-Pressure Manifold Pipe
    for y in range(5, 10):
        for x in range(8, 40):
            if y == 5:
                cv.p(x, y, C("yellow", 5))
            elif y <= 8:
                cv.p(x, y, C("cha", 6 if (x + y) % 5 != 0 else 5))
            else:
                cv.p(x, y, C("yellow", 5))
    cv.hline(11, 36, 6, C("steel", 2))
    cv.hline(11, 36, 7, C("white", 6))
    # Twin green/cyan status beacons atop arch corners (x=9..11 & x=36..38, y=2..4)
    for bx in (9, 36):
        cv.rect(bx, 2, bx + 2, 4, C("teal", 0))
        cv.p(bx + 1, 3, C("green", 4))

    # Front Arch Header Fascia with Hazard Chevrons & Emerald Droplet Pictogram (y=10..13 — ZERO text!)
    _draw_hazard_chevron_h(cv, 8, 39, 10, 13, period=6)
    cv.rect(20, 9, 27, 13, C("teal", 0))
    cv.rect(21, 10, 26, 12, C("ink", 0))
    cv.hline(23, 24, 10, C("white", 6))
    cv.hline(22, 25, 11, C("green", 4))
    cv.hline(23, 24, 12, C("teal", 5))

    # Overhead Brass Mist Nozzles & Top Spray Cone (`y=14..15`, inside dy=0)
    for nx in (18, 22, 25, 29):
        cv.p(nx, 14, C("cha", 7))
        cv.p(nx, 15, C("glass", 6))

    # Strictly enforce `dx=1` (`x=16..31`) transparent walk-through center passage (`y=16..47`)!
    cv.clear_rect(16, 16, 31, 47)

    return cv


# ==============================================================================
# 12. oz-f18-prop-floodlight-generator (2x3 = 32x48px, tall_furniture)
#     야간 투광기 디젤 발전기 — Portable diesel generator cart supporting a
#     telescoping mast with twin bright halogen floodlight heads in 3/4 view.
# ==============================================================================


def build_floodlight_generator() -> Canvas:
    cv = Canvas(32, 48)
    _draw_ground_shadow(cv, 3, 29, 42, 46)

    # --- A. Wheeled Diesel Generator Cart Base (x=2..28, y=26..45) ---
    # Tubular push-handle on left (`x=2..5, y=29..35`) & front stabilizer leg on right (`x=25..28, y=40..44`)
    cv.rect(2, 29, 5, 31, C("kuro", 0))
    cv.hline(3, 5, 30, C("steel", 5))
    cv.vline(3, 30, 35, C("steel", 4))
    cv.vline(26, 40, 44, C("kuro", 0))
    cv.rect(25, 43, 28, 44, C("steel", 3))

    # Main Industrial Yellow & Dark-Slate Diesel Generator Enclosure (x=5..26, y=26..41)
    cv.rect(5, 26, 26, 41, C("kuro", 0))
    # 3/4 Top Deck Plane of Generator (`y=27..31` — ~33% of housing height)
    for y in range(27, 32):
        for x in range(6, 26):
            if y == 27:
                cv.p(x, y, C("yellow", 5))
            elif y <= 30:
                cv.p(x, y, C("cha", 6 if (x + y) % 5 != 0 else 5))
            else:
                cv.p(x, y, C("yellow", 5))
    # Fuel tank cap (`x=21..23, y=28..29`) & vertical muffler exhaust pipe (`x=7..9, y=21..29`)
    cv.rect(21, 28, 23, 29, C("kuro", 1))
    cv.p(22, 28, C("red", 3))
    cv.rect(7, 21, 9, 29, C("kuro", 0))
    cv.vline(8, 22, 28, C("steel", 4))
    cv.hline(6, 9, 21, C("steel", 5))

    # Front Face of Diesel Generator: Recessed Louvers + Breaker/Gauge Panel (y=32..40 — ZERO text!)
    for y in range(32, 40):
        for x in range(6, 26):
            cv.p(x, y, C("cha", 5 if y <= 35 else 4))
    # Left dark engine cooling louver grille (x=7..14, y=33..39)
    cv.rect(7, 33, 14, 39, C("kuro", 0))
    for ly in (34, 36, 38):
        cv.hline(8, 13, ly, C("steel", 3))
    # Right recessed voltage dials & breaker switches (x=16..24, y=33..39)
    cv.rect(16, 33, 24, 39, C("ink", 0))
    cv.rect(17, 34, 19, 36, C("white", 5))  # Analog dial 1
    cv.p(18, 35, C("kuro", 1))
    cv.rect(21, 34, 23, 36, C("glass", 5))  # Digital meter glow
    cv.p(18, 38, C("green", 4))             # Power-on LED
    cv.p(20, 38, C("red", 4))               # Breaker toggle
    cv.p(22, 38, C("cha", 6))               # 220V outlet cap

    # Two Heavy Cart Pneumatic Wheels (`cx=10, cy=42` & `cx=21, cy=42`, radius=3.3)
    for wcx in (10, 21):
        _draw_wheel_34(cv, wcx, 42, radius=3.3, rim_style="steel")

    # --- B. Telescoping Galvanized Mast & Coiled Power Cord (x=14..18, y=12..28) ---
    cv.rect(14, 12, 17, 28, C("kuro", 0))
    cv.vline(15, 12, 28, C("white", 6))
    cv.vline(16, 12, 28, C("steel", 4))
    # Locking mast collars + spiral black power cord wrapping mast
    for cy_lock in (17, 23):
        cv.hline(13, 18, cy_lock, C("cha", 6))
    for y in range(13, 27, 3):
        cv.p(13, y, C("kuro", 1))
        cv.p(18, y + 1, C("kuro", 1))

    # --- C. T-Bar Crossarm & Twin Bright Halogen Floodlight Heads (x=3..28, y=2..13) ---
    cv.rect(6, 11, 25, 13, C("kuro", 0))
    cv.hline(7, 24, 12, C("steel", 5))

    # Left (`x=3..14, y=2..11`) & Right (`x=17..28, y=2..11`) Die-Cast Halogen Floodlight Heads
    for hx0 in (3, 17):
        hx1 = hx0 + 11
        cv.rect(hx0, 2, hx1, 11, C("kuro", 0))
        # 3/4 Finned Aluminum Top Hood (`y=3..4`)
        cv.hline(hx0 + 1, hx1 - 1, 3, C("steel", 5))
        cv.hline(hx0 + 1, hx1 - 1, 4, C("kuro", 3))
        # Blazing Warm-White Halogen Reflector Face (`y=5..10`)
        for y in range(5, 11):
            for x in range(hx0 + 1, hx1):
                if x in (hx0 + 1, hx1 - 1) or y == 10:
                    cv.p(x, y, C("cha", 7))      # Golden reflector bezel glow
                elif 6 <= y <= 8 and (hx0 + 3 <= x <= hx1 - 3):
                    cv.p(x, y, C("white", 6))    # Intense halogen bulb core!
                else:
                    cv.p(x, y, C("yellow", 5))   # Warm halogen floodlight beam face
        # Thin protective wire guard cross-bars across lens
        cv.vline((hx0 + hx1) // 2, 5, 10, C("steel", 4))
        cv.hline(hx0 + 1, hx1 - 1, 7, C("yellow", 4))

    return cv


# ==============================================================================
# Metadata (`meta_v35.json`) & Staged Atomic Verification Runner
# ==============================================================================

SPRITE_SPECS: list[
    tuple[str, tuple[int, int], str | None, Callable[[], Canvas], dict[str, object]]
] = [
    (
        "oz-f18-veh-quarantine-bus",
        (96, 48),
        None,
        build_quarantine_bus,
        {
            "id": "oz-f18-veh-quarantine-bus",
            "name": "바리케이드 전복·봉쇄 시내버스",
            "type": "vehicle",
            "w": 6,
            "h": 3,
            "tags": [
                "occult-zombie",
                "vehicle",
                "bus",
                "quarantine",
                "barricade",
                "blockade",
                "abandoned",
            ],
            "description": "옥상 에어컨·CNG 유닛과 비상 해치, 합판으로 못 박아 막은 승객석 창문, 펑크 난 타이어, 무문자 황흑 방역 폴리스라인 테이프가 얽힌 도로 봉쇄용 한국형 초록·파랑 시내버스.",
        },
    ),
    (
        "oz-f18-veh-police-cruiser-wreck",
        (64, 32),
        "car-side",
        build_police_cruiser_wreck,
        {
            "id": "oz-f18-veh-police-cruiser-wreck",
            "name": "파손된 순찰차",
            "type": "vehicle",
            "w": 4,
            "h": 2,
            "tags": [
                "occult-zombie",
                "vehicle",
                "police",
                "cruiser",
                "sedan",
                "wreck",
                "quarantine",
            ],
            "description": "적청 루프 경광등과 거미줄처럼 금 간 앞유리, 들려 열린 보닛 아래 노출된 엔진룸, 범퍼 옆 주황 라바콘을 갖춘 무문자 백색·네이비 한국형 파손 순찰차.",
        },
    ),
    (
        "oz-f18-veh-quarantine-ambulance",
        (80, 32),
        "truck-side",
        build_quarantine_ambulance,
        {
            "id": "oz-f18-veh-quarantine-ambulance",
            "name": "방역 통제 구급차",
            "type": "vehicle",
            "w": 5,
            "h": 2,
            "tags": [
                "occult-zombie",
                "vehicle",
                "ambulance",
                "quarantine",
                "medical",
                "emerald-cross",
                "biohazard",
            ],
            "description": "화이트·민트 박스형 차체에 적색 화소 없이 순수 에메랄드·틸 녹십자(green[4]/teal[4]) 엠블럼과 음압 루프 유닛, 열린 후방 도어·발판 및 검체 아이스박스를 갖춘 방역 통제 구급차.",
        },
    ),
    (
        "oz-f18-veh-military-decon-truck",
        (80, 48),
        None,
        build_military_decon_truck,
        {
            "id": "oz-f18-veh-military-decon-truck",
            "name": "군용 제독·방역 트럭",
            "type": "vehicle",
            "w": 5,
            "h": 3,
            "tags": [
                "occult-zombie",
                "vehicle",
                "military",
                "truck",
                "decontamination",
                "cbrn",
                "quarantine",
            ],
            "description": "국방색·다크슬레이트 위장 6륜 차체에 늑골형 방수포 호로 캐노피, 가압 화학 제독제 탱크 2기와 후방 분사 노즐 바, 전조등을 갖춘 한국군 화학 제독·방역 트럭.",
        },
    ),
    (
        "oz-f18-veh-delivery-scooter-duo",
        (32, 32),
        "bike-side",
        build_delivery_scooter_duo,
        {
            "id": "oz-f18-veh-delivery-scooter-duo",
            "name": "방치된 배달 오토바이 한 쌍",
            "type": "vehicle",
            "w": 2,
            "h": 2,
            "tags": [
                "occult-zombie",
                "vehicle",
                "scooter",
                "delivery",
                "motorcycle",
                "abandoned",
                "street",
            ],
            "description": "후방 보온 배달통을 얹고 서 있는 민트색 스쿠터 1대와 킥스탠드로 비스듬히 기울어진 적색 배달 스쿠터·떨어진 헬멧으로 구성된 방치 배달 오토바이 한 쌍.",
        },
    ),
    (
        "oz-f18-veh-burned-taxi-sedan",
        (64, 32),
        "car-side",
        build_burned_taxi_sedan,
        {
            "id": "oz-f18-veh-burned-taxi-sedan",
            "name": "그을린 방치 택시",
            "type": "vehicle",
            "w": 4,
            "h": 2,
            "tags": [
                "occult-zombie",
                "vehicle",
                "taxi",
                "sedan",
                "burned",
                "wreck",
                "seoul",
            ],
            "description": "무문자 조형 택시 갓등과 검게 그을려 녹슨 전면 보닛, 깨진 유리창, 앞바퀴가 빠져 시멘트 벽돌 위에 녹슨 브레이크 디스크로 주저앉은 서울형 주황·은색 방치 택시.",
        },
    ),
    (
        "oz-f18-str-razorwire-sandbag-h",
        (48, 32),
        None,
        build_razorwire_sandbag_h,
        {
            "id": "oz-f18-str-razorwire-sandbag-h",
            "name": "윤형철조망 모래주머니 가로 진지",
            "type": "structure",
            "w": 3,
            "h": 2,
            "tags": [
                "occult-zombie",
                "structure",
                "barricade",
                "sandbag",
                "razorwire",
                "military",
                "horizontal",
            ],
            "description": "국방색·황갈색 마대 모래주머니를 3단 교차 적재하고 상단에 X자 목재 말뚝과 강철 윤형 철조망 코일을 가설한 3/4 가로형 방어 진지.",
        },
    ),
    (
        "oz-f18-str-razorwire-sandbag-v",
        (16, 48),
        None,
        build_razorwire_sandbag_v,
        {
            "id": "oz-f18-str-razorwire-sandbag-v",
            "name": "윤형철조망 모래주머니 세로 진지",
            "type": "structure",
            "w": 1,
            "h": 3,
            "tags": [
                "occult-zombie",
                "structure",
                "barricade",
                "sandbag",
                "razorwire",
                "military",
                "vertical",
            ],
            "description": "남북 방향으로 적재한 국방색·황갈색 모래주머니 상부면과 남측 3단 단면 위로 목재 말뚝과 윤형 철조망을 두른 1x3 세로형 방어 진지.",
        },
    ),
    (
        "oz-f18-str-quarantine-fence-h",
        (48, 32),
        None,
        build_quarantine_fence_h,
        {
            "id": "oz-f18-str-quarantine-fence-h",
            "name": "방역 통제 철망 펜스 가로",
            "type": "structure",
            "w": 3,
            "h": 2,
            "tags": [
                "occult-zombie",
                "structure",
                "fence",
                "quarantine",
                "chain-link",
                "barricade",
                "horizontal",
            ],
            "description": "무문자 황흑 셰브론 경고 띠를 두른 콘크리트 저지 블록 기초 위에 다이아몬드 체인링크 철망과 중앙 지주 회전 경광등을 설치한 가로형 방역 통제 펜스.",
        },
    ),
    (
        "oz-f18-str-quarantine-fence-gate",
        (64, 48),
        None,
        build_quarantine_fence_gate,
        {
            "id": "oz-f18-str-quarantine-fence-gate",
            "name": "방역 검문 철망 게이트",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": [
                "occult-zombie",
                "structure",
                "gate",
                "checkpoint",
                "quarantine",
                "chain-link",
                "floodlight",
            ],
            "description": "좌우 콘크리트 저지 블록(dx=0, dx=3)과 상부 투광기 트러스 바 아래 양개형 체인링크 철망 문짝이 안쪽으로 열려 중앙 하단 검문 통로(dx=1..2)를 투명하게 비운 방역 검문 게이트.",
        },
    ),
    (
        "oz-f18-prop-decon-spray-arch",
        (48, 48),
        None,
        build_decon_spray_arch,
        {
            "id": "oz-f18-prop-decon-spray-arch",
            "name": "방역 소독 분사 게이트",
            "type": "structure",
            "w": 3,
            "h": 3,
            "tags": [
                "occult-zombie",
                "structure",
                "decontamination",
                "spray-arch",
                "quarantine",
                "gate",
            ],
            "description": "양측 소독 약품 드럼통과 요철 고무 발판 매트 위에 세운 황색·스틸 워크스루 분사 아치 프레임으로 중앙 통로(dx=1)를 투명하게 비운 방역 소독 분사 게이트.",
        },
    ),
    (
        "oz-f18-prop-floodlight-generator",
        (32, 48),
        None,
        build_floodlight_generator,
        {
            "id": "oz-f18-prop-floodlight-generator",
            "name": "야간 투광기 디젤 발전기",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": [
                "occult-zombie",
                "tall_furniture",
                "floodlight",
                "generator",
                "diesel",
                "quarantine",
                "lighting",
            ],
            "description": "바퀴 달린 산업용 황색 디젤 발전기 카트 위로 텔레스코픽 마스트와 고휘도 듀얼 할로겐 투광기 헤드를 세운 야간 검문소 조명 발전기.",
        },
    ),
]


def _verify_special_invariants(sprite_id: str, cv: Canvas) -> None:
    """Enforce zero-red ambulance rule and transparent gate passage invariants."""
    if sprite_id == "oz-f18-veh-quarantine-ambulance":
        forbidden_red_rgbs = {
            (c[0], c[1], c[2])
            for ramp_name in ("red", "brick", "maple", "pink", "aka", "orange")
            for c in R[ramp_name]
        }
        for y in range(cv.h):
            for x in range(cv.w):
                px = cv.get(x, y)
                if px[3] > 0 and (px[0], px[1], px[2]) in forbidden_red_rgbs:
                    raise RuntimeError(
                        f"{sprite_id}: forbidden warm/red pixel {px} found at ({x},{y})"
                    )
    elif sprite_id == "oz-f18-str-quarantine-fence-gate":
        # dx=1..2 (`x=16..47`) must be transparent at bottom row (`y=32..47`)
        for y in range(32, 48):
            for x in range(16, 48):
                if cv.get(x, y)[3] != 0:
                    raise RuntimeError(
                        f"{sprite_id}: dx=1..2 bottom passage must be transparent at ({x},{y})"
                    )
    elif sprite_id == "oz-f18-prop-decon-spray-arch":
        # dx=1 (`x=16..31`) center passage below arch header (`y=16..47`) must be transparent
        for y in range(16, 48):
            for x in range(16, 32):
                if cv.get(x, y)[3] != 0:
                    raise RuntimeError(
                        f"{sprite_id}: dx=1 center passage must be transparent at ({x},{y})"
                    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--palette",
        type=Path,
        default=PALETTE_PATH,
        help="Locked occult-zombie JSON palette path",
    )
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_PIECES_DIR,
        help="Output directory for verified 1x PNG pieces",
    )
    ap.add_argument(
        "--meta-out",
        type=Path,
        default=DEFAULT_META_PATH,
        help="Output path for meta_v35.json",
    )
    args = ap.parse_args()

    allowed_rgb = load_palette(args.palette)
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    meta_out = args.meta_out.resolve()
    meta_out.parent.mkdir(parents=True, exist_ok=True)

    meta_entries: list[dict[str, object]] = []

    with tempfile.TemporaryDirectory(
        prefix=".tmp_ogv2_v35_", dir=str(meta_out.parent)
    ) as tmp_str:
        stage_dir = Path(tmp_str)
        staged: list[tuple[str, Path]] = []
        all_ok = True

        for sprite_id, expected_size, urban_cls, builder_fn, meta_dict in SPRITE_SPECS:
            cv = builder_fn()
            if (cv.w, cv.h) != expected_size:
                raise RuntimeError(
                    f"{sprite_id}: expected {expected_size}, got {(cv.w, cv.h)}"
                )
            _verify_special_invariants(sprite_id, cv)

            stage_path = stage_dir / f"{sprite_id}.png"
            cv.save(stage_path)

            rep = verify_sprite(
                stage_path,
                allowed_rgb,
                forbid_pure_black=True,
                urban_class=urban_cls,
            )
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            fill_pct = 100.0 * rep.opaque_pixels / (rep.width * rep.height)
            print(
                f"[{status}] {sprite_id + '.png':40s} {rep.width:2d}x{rep.height:<2d} "
                f"opaque={rep.opaque_pixels:4d} ({fill_pct:4.1f}%) "
                f"colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if (
                not rep.ok
                or rep.palette_violations != 0
                or rep.alpha_violations != 0
                or rep.pure_black_pixels != 0
            ):
                all_ok = False
            else:
                staged.append((sprite_id, stage_path))
                meta_entries.append(dict(meta_dict))

        if not all_ok:
            return 1

        staged_meta = stage_dir / "meta_v35.json"
        staged_meta.write_text(
            json.dumps(meta_entries, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        for sprite_id, stage_path in staged:
            dest_path = out_dir / f"{sprite_id}.png"
            os.replace(stage_path, dest_path)
            final_rep = verify_sprite(
                dest_path,
                allowed_rgb,
                forbid_pure_black=True,
                urban_class=None,
            )
            if not final_rep.ok:
                raise RuntimeError(
                    f"Post-replace verification failed for {dest_path}: {final_rep.errors}"
                )

        os.replace(staged_meta, meta_out)

    print(f"[META] Atomically wrote {len(meta_entries)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
