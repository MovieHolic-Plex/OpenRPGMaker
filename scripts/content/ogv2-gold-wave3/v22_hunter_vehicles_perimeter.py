#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V22) — Hunter-Gate Tactical Vehicles & Perimeter Gear.

Handcrafted 1-Pass 3/4 modern-fantasy RPG pixel-art generator strictly locked to
`harness/object-gen-v2/palettes/hunter-gate.json` (`pv=0, av=0, #000000=0`),
matching standard 3/4 vehicle & tactical perimeter proportions anchored to:
  - `harness/object-gen-v2/references/mc-prop-kr-porter-blue-r.png` (5x2 truck-side)
  - `tiledata/hunter-gate/ogv2-w12/pieces/hg-veh-gate-scanner-truck.png` (5x2 tactical van)

Hard rules enforced:
  - Strict 3/4 top-down perspective (visible roof/top planes 28-40%, vertical front/side
    material shading, bottom-right 2-tone opaque ground contact shadows).
  - Material-specific `ramp[0]` contours (`kuro[0]`, `steel[0]`, `navy[0]`, `concrete[0]`,
    `teal[0]`, `green[0]`) — zero `#000000` pure black pixels.
  - Any medical cross is strictly emerald/teal (`green[4]` / `teal[4]`), NEVER red.
  - ZERO text or letters on every sprite.

Generates 10 Pieces -> `tiledata/hunter-gate/ogv2-f180/pieces/` + `meta_v22.json`:
  1. hg-f18-veh-armored-apc          (5x2 = 80x32px, vehicle, truck-side)
  2. hg-f18-veh-mana-ambulance       (5x2 = 80x32px, vehicle, truck-side)
  3. hg-f18-veh-guild-supercar       (4x2 = 64x32px, vehicle, car-side)
  4. hg-f18-veh-raid-equipment-truck (5x2 = 80x32px, vehicle, truck-side)
  5. hg-f18-veh-recon-moto-pair      (2x2 = 32x32px, vehicle, bike-side)
  6. hg-f18-str-blast-wall-h         (3x2 = 48x32px, structure)
  7. hg-f18-str-blast-wall-v         (1x3 = 16x48px, structure)
  8. hg-f18-prop-mana-radar-tripod   (2x3 = 32x48px, prop)
  9. hg-f18-prop-diesel-mana-generator (3x2 = 48x32px, prop)
  10. hg-f18-prop-decon-arch-shower  (3x3 = 48x48px, structure)
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Callable

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "meta_v22.json"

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
# Shared 3/4 Vehicle & Tactical Hardware Helpers
# ==============================================================================


def _draw_vehicle_shadow(cv: Canvas, x0: int, x1: int, y_top: int, y_bot: int) -> None:
    """2-tone opaque asphalt/kuro ground contact shadow shifted slightly down-right."""
    for y in range(y_top, y_bot + 1):
        inset = 2 if y == y_bot else (1 if y == y_top else 0)
        shift = 1 if y >= y_bot - 1 else 0
        col = C("kuro", 0) if y < y_bot else C("asphalt", 0)
        cv.hline(x0 + inset + shift, x1 - inset + shift, y, col)


def _draw_heavy_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    radius: float = 4.6,
    rim_style: str = "tactical",
) -> None:
    """Crisp 3/4 circular wheel with dark wheel-arch housing, rubber lugs & alloy hub."""
    r_arch = int(math.ceil(radius)) + 1
    # Wheel well recess above axle
    for y in range(cy - r_arch, cy + 2):
        for x in range(cx - r_arch, cx + r_arch + 1):
            d = math.hypot(x - cx, y - cy)
            if d <= radius + 1.25:
                cv.p(x, y, C("kuro", 0))

    for y in range(cy - r_arch, cy + r_arch + 1):
        for x in range(cx - r_arch, cx + r_arch + 1):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            if d <= radius:
                if d >= radius - 1.15:
                    # Outer tire rubber with subtle lug notch highlight on top-left
                    is_lug = ((dx + dy) % 2 == 0) and (dy <= 0)
                    cv.p(x, y, C("kuro", 2 if is_lug else (1 if dy < 1 else 0)))
                elif d >= radius - 2.15:
                    # Inner tire sidewall
                    cv.p(x, y, C("kuro", 2 if (dx + dy < 0) else 1))
                else:
                    # Hub / rim styling
                    if rim_style == "tactical":
                        if dx == 0 and dy == 0:
                            cv.p(x, y, C("kuro", 1))
                        elif abs(dx) + abs(dy) <= 2:
                            cv.p(x, y, C("steel", 5 if (dx + dy <= 0) else 3))
                        else:
                            cv.p(x, y, C("steel", 2))
                    elif rim_style == "ambulance":
                        if dx == 0 and dy == 0:
                            cv.p(x, y, C("steel", 1))
                        elif abs(dx) <= 1 or abs(dy) <= 1:
                            cv.p(x, y, C("white", 6 if (dx + dy <= 0) else 4))
                        else:
                            cv.p(x, y, C("steel", 3))
                    elif rim_style == "gold_super":
                        if dx == 0 and dy == 0:
                            cv.p(x, y, C("kuro", 0))
                        elif dx == 1 and dy == -1:
                            cv.p(x, y, C("glass", 5))  # Cyan ceramic caliper peek
                        elif abs(dx) == abs(dy) or dx == 0 or dy == 0:
                            cv.p(x, y, C("orange", 5 if (dx + dy <= 0) else 4))
                        else:
                            cv.p(x, y, C("kuro", 1))
                    else:  # cargo steel rim
                        if dx == 0 and dy == 0:
                            cv.p(x, y, C("kuro", 0))
                        else:
                            cv.p(x, y, C("steel", 5 if (dx + dy <= 0) else 3))


def _draw_hazard_band_h(cv: Canvas, x0: int, x1: int, y0: int, y1: int) -> None:
    """Crisp 45-degree yellow-amber (`orange[3..5]`) & dark (`kuro[0..2]`) hazard stripes."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            phase = (x + y) % 6
            if phase < 3:
                col = C("orange", 5 if y == y0 else (4 if phase == 1 else 3))
            else:
                col = C("kuro", 2 if y == y0 else 0)
            cv.p(x, y, col)


# ==============================================================================
# 1. hg-f18-veh-armored-apc (5x2 = 80x32px, vehicle, truck-side)
#    협회 전술 장갑차 — dark gunmetal 6-wheel 3/4 APC with top turret hatch,
#    cyan sensor bar & heavy tires
# ==============================================================================


def build_armored_apc() -> Canvas:
    cv = Canvas(80, 32)
    _draw_vehicle_shadow(cv, 4, 77, 26, 30)

    # Under-chassis armored differential & axle skid plates (visible between axles)
    cv.rect(8, 23, 72, 26, C("kuro", 0))
    cv.rect(36, 23, 54, 25, C("steel", 2))
    cv.hline(37, 53, 24, C("steel", 4))

    # --- Main 3/4 Sloped Armored Hull Silhouette (x=4..76, y=6..24) ---
    # Rear sloped armor tail (x=4..8) + cab sloped ballistic nose (x=66..76)
    for y in range(6, 25):
        # Left rear bevel
        xl = 6 if y <= 9 else (5 if y <= 13 else 4)
        # Right front ballistic glacis slope
        if y <= 8:
            xr = 64 + (y - 6) * 2
        elif y <= 15:
            xr = 68 + (y - 8)
        elif y <= 19:
            xr = 76
        else:
            xr = 75 if y >= 23 else 76
        cv.hline(xl, xr, y, C("kuro", 0))

    # --- A. 3/4 Roof Deck Plane (y=7..12, ~33% of hull height) ---
    for y in range(7, 13):
        xl = 7 if y <= 9 else 6
        xr = 63 + (y - 7)
        for x in range(xl, xr + 1):
            base_idx = 5 if y == 7 else (4 if y <= 10 else 3)
            if (x + y) % 11 == 0:
                base_idx = max(2, base_idx - 1)
            cv.p(x, y, C("kuro", base_idx))
    # Roof armor panel seams & troop roof escape hatches (x=10..22, y=8..11)
    for sx in (23, 47):
        cv.vline(sx, 7, 12, C("kuro", 2))
    cv.frame(10, 8, 20, 11, C("kuro", 1))
    cv.rect(11, 9, 19, 10, C("steel", 4))
    cv.vline(15, 8, 11, C("kuro", 1))

    # --- B. Top Rotating RWS Turret Hatch & Heavy Autocannon (x=25..55, y=1..11) ---
    cv.rect(25, 9, 44, 11, C("kuro", 0))
    cv.hline(26, 43, 10, C("steel", 3))
    # Octagonal sloped turret body (x=26..43, y=3..9)
    for y in range(3, 10):
        in_x = 2 if y in (3, 9) else (1 if y == 4 else 0)
        cv.hline(26 + in_x, 43 - in_x, y, C("kuro", 0))
        for x in range(27 + in_x, 43 - in_x):
            if y <= 5:
                cv.p(x, y, C("steel", 5 if x < 36 else 4))
            else:
                cv.p(x, y, C("kuro", 4 if x < 35 else 2))
    # Commander armored hatch ring on turret top (x=29..36, y=1..4)
    cv.rect(29, 1, 36, 3, C("kuro", 0))
    cv.hline(30, 35, 2, C("steel", 5))
    # Glowing cyan target-acquisition optics pod on turret cheek (x=38..42, y=5..8)
    cv.rect(38, 5, 42, 8, C("navy", 0))
    cv.rect(39, 6, 41, 7, C("glass", 5))
    cv.p(39, 6, C("white", 6))
    # Twin autocannon barrel & muzzle brake extending right (x=43..55, y=4..6)
    cv.hline(43, 54, 4, C("kuro", 0))
    cv.hline(43, 55, 5, C("steel", 4))
    cv.hline(43, 54, 6, C("kuro", 1))
    cv.rect(53, 4, 55, 6, C("steel", 5))
    cv.p(54, 5, C("kuro", 0))
    # Short rear comms whip stub (x=12, y=3..7)
    cv.vline(12, 3, 7, C("steel", 3))
    cv.p(12, 2, C("glass", 5))

    # --- C. Cab-Top Glowing Cyan Tactical Sensor Bar (x=53..64, y=4..7) ---
    cv.rect(53, 4, 64, 7, C("navy", 0))
    cv.hline(54, 63, 5, C("glass", 6))
    cv.hline(54, 63, 6, C("glass", 4))
    cv.p(55, 5, C("white", 6))
    cv.p(60, 5, C("white", 6))
    cv.p(63, 5, C("orange", 5))  # Tactical amber strobe corner

    # --- D. Side Faceted Reactive-Armor Hull & Ballistic Cab (y=13..24) ---
    # Bright upper chine ridge separating 3/4 roof from vertical side armor
    cv.hline(6, 67, 13, C("steel", 5))
    for y in range(14, 24):
        for x in range(5, 75):
            if cv.get(x, y)[3] == 0:
                continue
            if x in (5, 74) or y == 24:
                continue
            if y <= 16:
                cv.p(x, y, C("kuro", 4 if x < 54 else 3))
            elif y == 17:
                cv.p(x, y, C("kuro", 1))  # Recessed mid-hull chine
            elif y <= 21:
                cv.p(x, y, C("kuro", 3 if (x // 9) % 2 == 0 else 2))
            else:
                cv.p(x, y, C("kuro", 1))

    # Glowing Cyan Tactical Perimeter Sensor Strip along mid-hull (x=9..51, y=17)
    for x in range(9, 51):
        if x % 8 in (0, 1):
            cv.p(x, 17, C("navy", 1))
        else:
            cv.p(x, 17, C("glass", 6 if x % 8 == 3 else 5))

    # 3 Armored Troop Vision Periscopes / Firing Ports (x=11..16, 21..26, 31..36, y=14..16)
    for vx in (11, 21, 31):
        cv.rect(vx, 14, vx + 5, 16, C("navy", 0))
        cv.hline(vx + 1, vx + 4, 15, C("glass", 5))
        cv.p(vx + 1, 15, C("white", 6))

    # Armored Side Crew Door (x=40..50, y=14..22) with heavy locking bar
    cv.frame(40, 14, 50, 22, C("kuro", 1))
    cv.rect(42, 15, 48, 17, C("navy", 0))
    cv.hline(43, 47, 16, C("glass", 4))
    cv.p(43, 16, C("white", 5))
    cv.rect(41, 19, 43, 20, C("steel", 5))  # Latch handle

    # Vertical Armor Rib Seams & Rivet Dots
    for rx in (18, 28, 38, 52):
        cv.vline(rx, 14, 22, C("kuro", 1))
        cv.p(rx + 1, 14, C("steel", 4))
        cv.p(rx + 1, 21, C("steel", 3))

    # Right Ballistic Cab Side Window (x=55..65, y=11..16) + Angled Glacis Windshield (x=66..73)
    cv.rect(55, 11, 65, 16, C("navy", 0))
    for y in range(12, 16):
        for x in range(56, 65):
            if (x - 56) + (y - 12) in (2, 3):
                cv.p(x, y, C("white", 6))
            elif (x - 56) + (y - 12) == 4:
                cv.p(x, y, C("glass", 5))
            else:
                cv.p(x, y, C("glass", 2 if y < 14 else 1))
    # Raked front armored windshield viewport (x=66..73, y=10..16)
    for y in range(10, 17):
        xr = min(73, 68 + (y - 10))
        cv.hline(66, xr, y, C("navy", 0))
        for x in range(67, xr):
            cv.p(x, y, C("white", 6) if (x + y) % 4 == 0 else C("glass", 4))
    # Armored side mirror (x=64..66, y=13..16)
    cv.rect(64, 13, 66, 16, C("kuro", 0))
    cv.vline(65, 14, 15, C("steel", 4))

    # Front Heavy Bull-Bar Ram Bumper, Headlamps & Tow Shackle (x=70..77, y=17..25)
    cv.rect(71, 18, 76, 24, C("kuro", 0))
    cv.rect(72, 19, 75, 23, C("steel", 3))
    cv.vline(75, 18, 24, C("steel", 5))  # Vertical bull-bar guard
    cv.rect(72, 17, 75, 18, C("white", 6))  # Tactical LED headlamp
    cv.p(71, 18, C("glass", 6))
    cv.p(70, 20, C("orange", 5))  # Side amber marker
    cv.rect(75, 23, 77, 24, C("orange", 4))  # Tow shackle

    # Rear amber/tail marker (x=4..5, y=18..21)
    cv.rect(4, 18, 5, 19, C("orange", 5))
    cv.rect(4, 20, 5, 21, C("glass", 5))

    # --- E. 6-Wheel (3-Axle) Heavy Off-Road Tires & Trapezoidal Wheel Fenders ---
    for cx in (15, 28, 62):
        # Armored trapezoidal fender arch
        cv.hline(cx - 5, cx + 5, 19, C("steel", 4))
        cv.vline(cx - 6, 20, 24, C("steel", 3))
        cv.vline(cx + 6, 20, 24, C("steel", 2))
        _draw_heavy_wheel(cv, cx, 25, radius=4.6, rim_style="tactical")

    return cv


# ==============================================================================
# 2. hg-f18-veh-mana-ambulance (5x2 = 80x32px, vehicle, truck-side)
#    이능력 응급 구급밴 — white-and-teal 3/4 high-roof trauma ambulance with
#    EMERALD GREEN CROSS (`green[4]`) emblem & cyan lightbar (ZERO text, ZERO red!)
# ==============================================================================


def build_mana_ambulance() -> Canvas:
    cv = Canvas(80, 32)
    _draw_vehicle_shadow(cv, 4, 77, 26, 30)

    # Underbody stainless oxygen/mana storage cylinders between axles (x=30..50, y=23..26)
    cv.rect(9, 23, 71, 25, C("kuro", 0))
    for tx0 in (31, 41):
        cv.rect(tx0, 22, tx0 + 8, 26, C("steel", 0))
        cv.hline(tx0 + 1, tx0 + 7, 23, C("steel", 5))
        cv.hline(tx0 + 1, tx0 + 7, 24, C("teal", 3))
        cv.hline(tx0 + 1, tx0 + 7, 25, C("steel", 2))

    # --- A. High-Roof Trauma Box Module (x=4..52, y=5..24) ---
    cv.rect(4, 6, 52, 24, C("coolwhite", 0))
    cv.hline(5, 51, 5, C("coolwhite", 0))
    # 3/4 Sterile White Roof Deck (x=5..51, y=6..10 — ~30% of module height)
    for y in range(6, 11):
        for x in range(5, 52):
            if y == 6:
                cv.p(x, y, C("white", 6))
            elif y <= 9:
                cv.p(x, y, C("white", 5 if (x % 10 != 0) else 3))
            else:
                cv.p(x, y, C("white", 6))  # Crisp roof eave highlight
    # Roof emerald star-bar & sterile air-scrubber skylight dome (x=15..28, y=4..8)
    cv.rect(16, 4, 28, 8, C("teal", 0))
    cv.rect(17, 5, 27, 7, C("white", 6))
    cv.rect(19, 5, 25, 6, C("teal", 4))
    cv.p(21, 5, C("white", 6))
    # Roof Front & Rear Cyan/Emerald Emergency Lightbars (x=6..12 & x=43..51, y=3..5)
    for lx0, lx1 in ((6, 11), (43, 51)):
        cv.rect(lx0, 3, lx1, 5, C("teal", 0))
        for x in range(lx0 + 1, lx1):
            is_em = (x % 3 == 0)
            cv.p(x, 4, C("green", 4) if is_em else C("glass", 6))
        cv.p(lx0 + 2, 4, C("white", 6))

    # Side Vertical Face of Trauma Module (x=5..51, y=11..23)
    for y in range(11, 24):
        for x in range(5, 52):
            if y <= 18:
                cv.p(x, y, C("white", 6 if y <= 13 else (5 if y <= 16 else 4)))
            elif y == 19:
                cv.p(x, y, C("green", 4))  # Bright emerald-green emergency stripe!
            elif y == 20:
                cv.p(x, y, C("teal", 3))  # Deep teal emergency lower stripe!
            else:
                cv.p(x, y, C("navy", 2 if y <= 22 else 1))

    # Vertical seam separating rear bay, sliding trauma door & cab gap
    cv.vline(52, 7, 24, C("navy", 0))
    cv.frame(38, 11, 49, 23, C("coolwhite", 1))  # Side trauma door frame

    # *** PROMINENT EMERALD GREEN MEDICAL CROSS (`green[4]` / `teal[4]`, ZERO RED!) ***
    # Placed on clean framed emblem zone at x=8..18, y=11..18 (symmetric 7x7 cross at cx=13, cy=14..15)
    cv.rect(8, 11, 18, 18, C("coolwhite", 2))
    cv.rect(9, 12, 17, 17, C("white", 6))
    # Symmetrical emerald cross centered at (13, 14..15): arms 7px wide x 6px tall
    # Vertical bar x=12..14, y=12..17; Horizontal bar x=10..16, y=14..15
    for y in range(12, 18):
        for x in range(10, 17):
            in_v = 12 <= x <= 14
            in_h = 14 <= y <= 15
            if in_v or in_h:
                if (x == 12 and y <= 14) or (y == 14 and x <= 12):
                    cv.p(x, y, C("green", 5))  # Crisp top-left emerald highlight
                elif x == 14 or y == 17 or (y == 15 and not in_v):
                    cv.p(x, y, C("teal", 4))  # Rich teal-emerald bevel
                else:
                    cv.p(x, y, C("green", 4))  # Canonical `green[4]` emerald cross!

    # Trauma Bio-Monitor Frosted Window (x=21..35, y=12..17) — pure ECG/mana waveform, ZERO text!
    cv.rect(21, 12, 35, 17, C("navy", 0))
    cv.rect(22, 13, 34, 16, C("glass", 0))
    wave_y = [15, 15, 14, 16, 13, 15, 15, 14, 13, 16, 14, 15, 15]
    for i, wy in enumerate(wave_y):
        wx = 22 + i
        cv.p(wx, wy, C("white", 6) if wy == 13 else C("green", 4))
        if wy + 1 <= 16:
            cv.p_under(wx, wy + 1, C("teal", 3))

    # Side Trauma Door Window & Handle (x=40..47, y=12..17)
    cv.rect(40, 12, 47, 17, C("navy", 0))
    for y in range(13, 17):
        for x in range(41, 47):
            cv.p(
                x,
                y,
                C("white", 6)
                if (x - 41) + (y - 13) == 2
                else C("teal", 4 if y == 13 else 2),
            )
    cv.hline(40, 42, 18, C("coolwhite", 0))

    # Rear warning beacons (strictly amber + cyan, ZERO red)
    cv.rect(4, 11, 5, 12, C("glass", 6))
    cv.rect(4, 18, 5, 19, C("orange", 5))
    cv.rect(4, 20, 5, 21, C("glass", 5))

    # --- B. Right Aerodynamic Ambulance Cab (x=53..76, y=7..24) ---
    for y in range(8, 25):
        if y <= 10:
            xr = 65 + (y - 8) * 2
        elif y <= 17:
            xr = 69 + (y - 10)
        else:
            xr = 76 if y <= 22 else 75
        cv.hline(53, xr, y, C("coolwhite", 0))

    # Cab brow cyan emergency lightbar (x=57..65, y=5..7)
    cv.rect(57, 5, 65, 7, C("teal", 0))
    cv.hline(58, 64, 6, C("glass", 6))
    cv.p(59, 6, C("white", 6))
    cv.p(62, 6, C("green", 4))

    # Cab 3/4 roof & body fill
    for y in range(9, 24):
        xr = 65 + (y - 8) * 2 if y <= 10 else (69 + (y - 10) if y <= 17 else 75)
        for x in range(53, xr):
            if y <= 10:
                cv.p(x, y, C("white", 6 if y == 9 else 5))
            elif y <= 18:
                cv.p(x, y, C("white", 5 if y <= 15 else 4))
            elif y == 19:
                cv.p(x, y, C("green", 4))
            elif y == 20:
                cv.p(x, y, C("teal", 3))
            else:
                cv.p(x, y, C("navy", 2))

    # Cab Side Window (x=55..65, y=11..17) + Raked Windshield (x=67..74, y=10..17)
    cv.rect(55, 11, 65, 17, C("navy", 0))
    for y in range(12, 17):
        for x in range(56, 65):
            d = (x - 56) + (y - 12)
            if d in (2, 3, 6):
                cv.p(x, y, C("white", 6) if d == 2 else C("glass", 5))
            else:
                cv.p(x, y, C("glass", 2 if y <= 14 else 1))
    for y in range(10, 18):
        xr = min(74, 68 + (y - 10))
        cv.hline(67, xr, y, C("navy", 0))
        for x in range(68, xr):
            cv.p(x, y, C("white", 6) if (x + y) % 3 == 0 else C("glass", 5))

    # Side mirror & door handle
    cv.rect(64, 14, 66, 17, C("kuro", 0))
    cv.p(65, 15, C("white", 5))
    cv.hline(56, 58, 18, C("coolwhite", 1))

    # Front nose emerald grille badge, cyan/white LED headlamps & bumper
    cv.rect(73, 18, 76, 19, C("white", 6))
    cv.p(72, 19, C("glass", 6))
    cv.p(70, 20, C("orange", 5))
    cv.rect(72, 22, 76, 24, C("kuro", 1))
    cv.p(74, 23, C("glass", 5))

    # --- C. Wheels (cx=19, cx=63, cy=25) ---
    for cx in (19, 63):
        cv.hline(cx - 5, cx + 5, 19, C("teal", 4))
        _draw_heavy_wheel(cv, cx, 25, radius=4.6, rim_style="ambulance")

    return cv


# ==============================================================================
# 3. hg-f18-veh-guild-supercar (4x2 = 64x32px, vehicle, car-side)
#    S급 길드마스터 스포츠카 — sleek low-slung obsidian-and-gold 3/4 coupe
#    (`car-side` 4x2 class, 58px body width) with angled glass canopy & alloy rims
# ==============================================================================


def build_guild_supercar() -> Canvas:
    cv = Canvas(64, 32)
    _draw_vehicle_shadow(cv, 4, 60, 26, 29)

    # --- A. Rear Active Carbon-Gold Aero Wing (x=3..10, y=11..16) ---
    cv.rect(3, 11, 10, 13, C("kuro", 0))
    cv.hline(4, 9, 11, C("orange", 5))  # Champagne-gold wing leading edge
    cv.hline(4, 9, 12, C("kuro", 4))
    cv.vline(6, 13, 16, C("kuro", 1))
    cv.vline(8, 13, 16, C("orange", 4))

    # --- B. Sculpted Low-Slung 3/4 Mid-Engine Hypercar Body (x=4..60, y=9..25) ---
    for y in range(9, 26):
        if y == 9:
            xl, xr = 20, 36
        elif y == 10:
            xl, xr = 16, 40
        elif y == 11:
            xl, xr = 13, 43
        elif y == 12:
            xl, xr = 10, 46
        elif y == 13:
            xl, xr = 7, 49
        elif y == 14:
            xl, xr = 5, 53
        elif y == 15:
            xl, xr = 4, 56
        elif y == 16:
            xl, xr = 4, 58
        elif y <= 22:
            xl, xr = 4, 59
        else:
            xl, xr = 5, 60  # Extended front carbon-gold splitter lip!
        cv.hline(xl, xr, y, C("kuro", 0))

    # --- C. 3/4 Panoramic Glass Canopy + Mid-Engine Mana V12 Deck (y=10..17) ---
    # Rear mid-engine louvered deck (x=11..20, y=11..15) with glowing cyan-gold mana core
    for y in range(11, 16):
        xl = max(11, 18 - (y - 10) * 2)
        for x in range(xl, 21):
            if y % 2 == 1:
                cv.p(x, y, C("kuro", 3))
            else:
                cv.p(x, y, C("glass", 5) if x in (15, 16, 17) else C("orange", 4))

    # Swept 3/4 Canopy Roof + Side Windows + Steeply Raked Windshield (x=20..48, y=10..17)
    for y in range(10, 18):
        xl = 20 if y <= 12 else 19
        xr = min(48, 36 + (y - 9) * 2)
        for x in range(xl, xr):
            # Roof crown highlight (y=10..11)
            if y == 10:
                cv.p(x, y, C("kuro", 5) if x < 31 else C("orange", 5))
            elif y == 11 and x < 32:
                cv.p(x, y, C("kuro", 4))
            elif x == 33 and y >= 12:
                # Gold-anodized A/B pillar divider
                cv.p(x, y, C("orange", 4))
            else:
                # Tinted sapphire-cyan hypercar canopy with crisp diagonal specular sheen
                diag = (x - 22) + (y - 11)
                if diag in (4, 5, 14, 15):
                    cv.p(x, y, C("white", 6) if diag in (4, 14) else C("glass", 6))
                elif x >= xr - 3:
                    cv.p(x, y, C("glass", 5 if (x + y) % 2 == 0 else 3))
                else:
                    cv.p(x, y, C("glass", 2 if y <= 14 else 1))

    # --- D. Sculpted 3/4 Front Hood Plane & Obsidian Side Flanks (y=14..24) ---
    # 3/4 Front Frunk Hood Plane (x=45..58, y=14..18)
    for y in range(14, 19):
        xr = min(58, 50 + (y - 13) * 2)
        for x in range(46, xr):
            if y == 14 or x == xr - 1:
                cv.p(x, y, C("kuro", 5))
            elif y == 16 and 49 <= x <= 55:
                cv.p(x, y, C("orange", 5))  # Gold aero hood spear!
            else:
                cv.p(x, y, C("kuro", 4 if y <= 16 else 3))
    # Guildmaster golden nose crest dot at x=56, y=17
    cv.p(56, 17, C("orange", 5))
    cv.p(57, 17, C("white", 6))

    # Obsidian-Midnight Side Body with Champagne-Gold Trim & Side Air Scoop (y=16..24)
    cv.hline(6, 46, 17, C("kuro", 5))  # Crisp shoulder beltline highlight
    cv.hline(8, 44, 18, C("orange", 5))  # Signature S-rank gold beltline pinstripe!
    for y in range(19, 24):
        for x in range(5, 59):
            if y == 19:
                cv.p(x, y, C("kuro", 3))
            elif y <= 21:
                cv.p(x, y, C("navy", 1 if (x + y) % 3 != 0 else 2))
            elif y == 22:
                cv.p(x, y, C("kuro", 1))
            else:
                cv.p(x, y, C("kuro", 0))

    # Mid-engine sculpted side air-intake scoop (x=26..34, y=18..22) with gold aero blade
    cv.line(26, 18, 30, 22, C("orange", 5))
    cv.line(27, 18, 31, 22, C("orange", 4))
    cv.rect(29, 19, 33, 22, C("kuro", 0))
    cv.p(31, 20, C("glass", 5))  # Glowing cyan intercooler peek inside intake!

    # Gold aero rocker skirt & front splitter lip + rear gold diffuser
    cv.hline(23, 41, 24, C("orange", 5))
    cv.hline(54, 60, 24, C("orange", 5))
    cv.hline(55, 60, 25, C("kuro", 2))
    cv.hline(5, 9, 23, C("orange", 4))
    cv.p(6, 22, C("glass", 6))  # Cyan plasma exhaust tip

    # Sharp angular cyan-laser LED headlamp (x=54..59, y=18..19) & rear lightbar (x=4..6, y=16..17)
    cv.hline(54, 58, 18, C("white", 6))
    cv.hline(53, 58, 19, C("glass", 6))
    cv.rect(4, 16, 6, 17, C("orange", 5))

    # --- E. Forged Gold-Star Performance Wheels (cx=15, cx=48, cy=24) ---
    for cx in (15, 48):
        cv.hline(cx - 5, cx + 5, 19, C("orange", 4))
        _draw_heavy_wheel(cv, cx, 24, radius=4.5, rim_style="gold_super")

    return cv


# ==============================================================================
# 4. hg-f18-veh-raid-equipment-truck (5x2 = 80x32px, vehicle, truck-side)
#    레이드 장비 수송 트럭 — armored navy-slate flatbed cargo truck carrying
#    sealed mana-core canisters & crane arm
# ==============================================================================


def build_raid_equipment_truck() -> Canvas:
    cv = Canvas(80, 32)
    _draw_vehicle_shadow(cv, 4, 77, 26, 30)

    # Underbody chassis rails, steel equipment locker & fuel tank (x=27..52, y=23..26)
    cv.rect(7, 23, 72, 25, C("kuro", 0))
    cv.rect(28, 22, 40, 26, C("steel", 0))
    cv.rect(29, 23, 39, 25, C("steel", 4))
    cv.hline(29, 39, 23, C("steel", 5))
    cv.rect(42, 22, 50, 25, C("kuro", 2))
    cv.p(46, 23, C("orange", 4))

    # --- A. Cargo Load: 2 Sealed Mana-Core Canisters (x=5..37, y=6..18) ---
    for cx0 in (5, 21):
        cx1 = cx0 + 14
        # 3/4 Cylindrical Armored Containment Vessel
        cv.rect(cx0, 7, cx1, 18, C("navy", 0))
        cv.hline(cx0 + 1, cx1 - 1, 6, C("navy", 0))
        for y in range(7, 18):
            for x in range(cx0 + 1, cx1):
                # End-bulkhead heavy steel rings (2px at each end)
                if x <= cx0 + 2 or x >= cx1 - 2:
                    shade = 5 if y <= 9 else (4 if y <= 13 else 2)
                    cv.p(x, y, C("steel", shade))
                else:
                    # Glowing sapphire/cyan mana-core window band in center (y=10..14)
                    if 10 <= y <= 14 and (cx0 + 4 <= x <= cx1 - 4):
                        if y == 10 or y == 14:
                            cv.p(x, y, C("navy", 1))
                        elif y == 11 and x <= cx1 - 6:
                            cv.p(x, y, C("white", 6))
                        elif y == 12:
                            cv.p(x, y, C("glass", 6))
                        else:
                            cv.p(x, y, C("blue", 4))
                    else:
                        # Navy-slate armored cylinder shell with 3/4 top highlight
                        sh = 5 if y <= 8 else (4 if y <= 11 else (3 if y <= 15 else 1))
                        cv.p(x, y, C("tile", sh))
        # Amber heavy-duty ratchet tie-down strap over each canister
        strap_x = (cx0 + cx1) // 2
        cv.vline(strap_x, 6, 18, C("orange", 4))
        cv.p(strap_x, 7, C("orange", 5))

    # --- B. Articulated Hydraulic Knuckle-Boom Crane Arm (x=38..52, y=2..18) ---
    # Turret base pedestal mounted behind cab (x=45..51, y=11..18)
    cv.rect(45, 11, 51, 18, C("kuro", 0))
    cv.rect(46, 12, 50, 17, C("steel", 3))
    cv.vline(47, 12, 17, C("steel", 5))
    # Main angled hydraulic boom rising up-left (48,12 -> 40,3) + jib arm (40,3 -> 29,4)
    cv.line(48, 12, 41, 3, C("kuro", 0))
    cv.line(49, 12, 42, 3, C("orange", 5))
    cv.line(48, 11, 41, 4, C("orange", 4))
    cv.line(45, 13, 43, 6, C("steel", 5))  # Bright chrome hydraulic ram cylinder!
    # Horizontal outer jib arm reaching left over canisters (x=29..42, y=2..4)
    cv.rect(29, 2, 42, 4, C("kuro", 0))
    cv.hline(30, 41, 3, C("orange", 5))
    cv.p(41, 3, C("steel", 6))  # Knuckle pivot pin
    # Hoist cable & hook tensioned onto rear canister lug (x=30, y=4..7)
    cv.vline(30, 4, 6, C("steel", 5))
    cv.p(30, 7, C("orange", 5))

    # --- C. Armored Navy-Slate Flatbed Deck & Drop-Side Rail (x=3..53, y=18..22) ---
    cv.rect(3, 18, 53, 22, C("navy", 0))
    cv.hline(4, 52, 18, C("tile", 5))  # 3/4 top edge of drop-side rail
    cv.hline(4, 52, 19, C("tile", 3))
    cv.hline(4, 52, 20, C("tile", 4))
    cv.hline(4, 52, 21, C("navy", 2))
    for post_x in (4, 16, 28, 40, 51):
        cv.vline(post_x, 18, 22, C("steel", 4))
        cv.p(post_x, 21, C("orange", 4))  # Tie-down latch
    # Rear amber/cyan tail lamps
    cv.rect(3, 19, 4, 20, C("orange", 5))
    cv.p(3, 21, C("glass", 5))

    # Headache rack / cab protector behind cab (x=52..53, y=8..18)
    cv.vline(52, 8, 18, C("steel", 2))
    cv.vline(53, 8, 18, C("steel", 4))

    # --- D. Armored Navy-Slate Cab (`mc-prop-kr-porter-blue-r` 3/4 proportions, x=54..76, y=6..24) ---
    for y in range(7, 25):
        if y <= 9:
            xr = 67 + (y - 7)
        elif y <= 17:
            xr = 69 + (y - 9)
        else:
            xr = 76 if y <= 22 else 75
        cv.hline(54, xr, y, C("navy", 0))

    # Twin roof amber warning beacons (x=58..60 & x=63..65, y=5..6)
    cv.rect(58, 5, 60, 6, C("orange", 5))
    cv.rect(63, 5, 65, 6, C("glass", 6))

    # 3/4 Cab Roof + Navy-Slate Door & Nose Shading
    for y in range(8, 24):
        xr = 67 + (y - 7) if y <= 9 else (69 + (y - 9) if y <= 17 else 75)
        for x in range(55, xr):
            if y == 8:
                cv.p(x, y, C("tile", 6))
            elif y <= 10:
                cv.p(x, y, C("tile", 5 if (x + y) % 5 != 0 else 4))
            elif y <= 17:
                cv.p(x, y, C("tile", 4))
            elif y == 18:
                cv.p(x, y, C("tile", 5))  # Cab beltline highlight
            elif y <= 21:
                cv.p(x, y, C("tile", 3 if y <= 20 else 2))
            else:
                cv.p(x, y, C("navy", 1))

    # Cab Side Window (x=56..66, y=11..16) + Sloped Front Windshield (x=68..74, y=10..16)
    cv.rect(56, 11, 66, 16, C("navy", 0))
    for y in range(12, 16):
        for x in range(57, 66):
            d = (x - 57) + (y - 12)
            if d in (2, 3, 6):
                cv.p(x, y, C("white", 6) if d == 2 else C("glass", 5))
            else:
                cv.p(x, y, C("glass", 2 if y <= 13 else 1))
    for y in range(10, 17):
        xr = min(74, 68 + (y - 10))
        cv.hline(67, xr, y, C("navy", 0))
        for x in range(68, xr):
            cv.p(x, y, C("white", 6) if (x + y) % 3 == 0 else C("glass", 4))

    # Side mirror, door handle & front bumper/headlamp
    cv.rect(65, 13, 67, 16, C("kuro", 0))
    cv.p(66, 14, C("steel", 4))
    cv.hline(57, 59, 19, C("kuro", 0))
    cv.rect(73, 18, 76, 20, C("white", 6))
    cv.p(73, 18, C("orange", 5))
    cv.p(70, 20, C("orange", 4))
    cv.rect(72, 22, 76, 24, C("kuro", 1))
    cv.p(74, 23, C("orange", 4))

    # --- E. Heavy Cargo Wheels (cx=18, cx=64, cy=25) ---
    for cx in (18, 64):
        cv.hline(cx - 5, cx + 5, 20, C("steel", 4))
        _draw_heavy_wheel(cv, cx, 25, radius=4.6, rim_style="cargo")

    return cv


# ==============================================================================
# 5. hg-f18-veh-recon-moto-pair (2x2 = 32x32px, vehicle, bike-side)
#    게이트 정찰 바이크 한 쌍 — two parked 3/4 tactical hunter motorcycles
#    in matte kuro & cyan trim
# ==============================================================================


def _draw_single_recon_moto(cv: Canvas, ox: int, oy: int, bright_boost: int = 0) -> None:
    """Draw one crisp 25x16 3/4 right-facing tactical hunter motorcycle at (ox, oy)."""
    # Rear & Front wheels (radius ~3.2 at local (5, 12) and (20, 12))
    for wcx in (ox + 5, ox + 20):
        wcy = oy + 12
        for y in range(wcy - 3, wcy + 4):
            for x in range(wcx - 3, wcx + 4):
                d = math.hypot(x - wcx, y - wcy)
                if d <= 3.35:
                    if d >= 2.15:
                        cv.p(x, y, C("kuro", 2 if (x + y) % 2 == 0 and y <= wcy else 0))
                    elif x == wcx and y == wcy:
                        cv.p(x, y, C("glass", 5))  # Cyan hub/caliper accent!
                    else:
                        cv.p(x, y, C("steel", 4 + bright_boost))

    # Rear swingarm & underside engine block (local x=5..18, y=9..12)
    cv.hline(ox + 6, ox + 17, oy + 11, C("kuro", 0))
    cv.rect(ox + 10, oy + 9, ox + 15, oy + 12, C("steel", 2 + bright_boost))
    cv.p(ox + 12, oy + 10, C("glass", 5))  # Glowing cyan mana-motor core!
    # Angled upswept exhaust muffler on rear-left (local x=2..9, y=9..11)
    cv.line(ox + 9, oy + 11, ox + 2, oy + 9, C("steel", 4))
    cv.line(ox + 9, oy + 12, ox + 2, oy + 10, C("kuro", 1))

    # Rear armored tactical pannier case + short sensor antenna (local x=2..8, y=5..9)
    cv.rect(ox + 2, oy + 6, ox + 8, oy + 9, C("kuro", 0))
    cv.rect(ox + 3, oy + 7, ox + 7, oy + 8, C("kuro", 3 + bright_boost))
    cv.p(ox + 3, oy + 7, C("glass", 5))  # Cyan rear telemetry LED
    cv.p(ox + 2, oy + 7, C("orange", 5))  # Amber tail marker
    cv.vline(ox + 3, oy + 2, oy + 6, C("steel", 4))
    cv.p(ox + 3, oy + 1, C("glass", 6))

    # Stepped black tactical saddle (local x=8..13, y=6..8)
    cv.rect(ox + 8, oy + 6, ox + 13, oy + 8, C("kuro", 1))
    cv.hline(ox + 8, ox + 12, oy + 6, C("kuro", 3))

    # Sculpted 3/4 Fuel/Mana Tank + Angular Stealth Fairing (local x=13..21, y=4..9)
    cv.rect(ox + 13, oy + 5, ox + 20, oy + 9, C("kuro", 0))
    cv.hline(ox + 14, ox + 19, oy + 5, C("kuro", 4 + bright_boost))  # 3/4 tank top plane!
    cv.hline(ox + 14, ox + 20, oy + 6, C("glass", 6 if bright_boost else 5))  # Cyan trim!
    cv.hline(ox + 14, ox + 19, oy + 7, C("kuro", 3 + bright_boost))
    cv.hline(ox + 15, ox + 19, oy + 8, C("kuro", 2))

    # Raked front fork, handlebars & cyan stealth windscreen (local x=17..23, y=2..12)
    cv.line(ox + 17, oy + 5, ox + 20, oy + 12, C("steel", 5))
    cv.rect(ox + 16, oy + 3, ox + 18, oy + 4, C("kuro", 2))  # Handlebar + mirror
    cv.p(ox + 16, oy + 2, C("steel", 5))
    # Angled cyan windscreen + twin LED projector headlamp
    cv.line(ox + 19, oy + 3, ox + 22, oy + 6, C("glass", 6))
    cv.line(ox + 18, oy + 3, ox + 21, oy + 6, C("glass", 4))
    cv.rect(ox + 21, oy + 6, ox + 23, oy + 7, C("white", 6))
    cv.p(ox + 22, oy + 7, C("glass", 6))
    # Front fender over front tire
    cv.hline(ox + 19, ox + 22, oy + 8, C("kuro", 3 + bright_boost))

    # Kickstand touching ground
    cv.line(ox + 12, oy + 12, ox + 10, oy + 15, C("steel", 3))


def build_recon_moto_pair() -> Canvas:
    cv = Canvas(32, 32)
    # Staggered 2-bike ground contact shadows
    _draw_vehicle_shadow(cv, 2, 26, 17, 20)
    _draw_vehicle_shadow(cv, 6, 30, 26, 30)

    # Upper/Rear parked recon bike (slightly darker depth plane)
    _draw_single_recon_moto(cv, ox=1, oy=2, bright_boost=0)
    # Lower/Front parked recon bike (crisp foreground highlight)
    _draw_single_recon_moto(cv, ox=6, oy=12, bright_boost=1)

    return cv


# ==============================================================================
# 6. hg-f18-str-blast-wall-h (3x2 = 48x32px, structure)
#    마력 방폭 바리케이드 벽(가로) — sloped steel-and-concrete modular blast
#    barrier with yellow-dark hazard stripes & glowing cyan mana-shield emitters
# ==============================================================================


def build_blast_wall_h() -> Canvas:
    cv = Canvas(48, 32)
    # Ground contact shadow shifted right/down (y=27..30)
    _draw_vehicle_shadow(cv, 2, 46, 27, 30)

    # --- A. 3/4 Sloped Blast Wall Body Outline (x=2..45, y=6..27) ---
    for y in range(6, 28):
        inset = 2 if y <= 8 else (1 if y <= 22 else 0)
        cv.hline(2 + inset, 45 - inset, y, C("concrete", 0))

    # --- B. 3/4 Top Armor Cap Plane (y=7..12 — ~29% of wall height) ---
    for y in range(7, 13):
        inset = 2 if y <= 8 else 1
        for x in range(3 + inset, 45 - inset):
            if y == 7:
                cv.p(x, y, C("steel", 6))
            elif y <= 10:
                cv.p(x, y, C("concrete", 5 if (x + y) % 7 != 0 else 4))
            elif y == 11:
                cv.p(x, y, C("steel", 4))
            else:
                cv.p(x, y, C("steel", 6))  # Front top bevel highlight

    #Glowing cyan top conduit bus linking all 3 shield emitters (x=8..39, y=9)
    cv.hline(8, 39, 8, C("navy", 0))
    cv.hline(8, 39, 9, C("glass", 5))
    cv.hline(8, 39, 10, C("navy", 1))

    # 3 Rooftop Glowing Cyan Mana-Shield Emitter Nodes (x=7..12, 21..26, 35..40, y=3..11)
    for ex0 in (7, 21, 35):
        ex1 = ex0 + 5
        cv.rect(ex0, 4, ex1, 10, C("navy", 0))
        cv.hline(ex0 + 1, ex1 - 1, 3, C("steel", 0))
        cv.hline(ex0 + 1, ex1 - 1, 4, C("steel", 5))
        # Glowing cyan crystal emitter core
        cv.rect(ex0 + 1, 5, ex1 - 1, 8, C("glass", 5))
        cv.rect(ex0 + 2, 5, ex0 + 3, 7, C("white", 6))
        cv.hline(ex0 + 1, ex1 - 1, 9, C("glass", 6))
        cv.hline(ex0 + 1, ex1 - 1, 10, C("steel", 3))

    # --- C. Sloped Steel-and-Concrete Front Blast Face (y=13..27) ---
    # Upper yellow-dark diagonal hazard warning band (x=4..43, y=13..15)
    _draw_hazard_band_h(cv, 4, 43, 13, 15)
    cv.hline(4, 43, 16, C("kuro", 0))

    # Reinforced concrete blast bays (y=17..23)
    for y in range(17, 24):
        for x in range(3, 45):
            n = _hnoise(x, y, 22)
            base = 4 if y <= 18 else (3 if y <= 21 else 2)
            if n < 35:
                base = max(1, base - 1)
            cv.p(x, y, C("concrete", base))

    # 2 Recessed Glowing Cyan Mana-Shield Projector Slots (x=9..20 & x=27..38, y=18..21)
    for sx0, sx1 in ((9, 20), (27, 38)):
        cv.rect(sx0, 18, sx1, 21, C("navy", 0))
        cv.hline(sx0 + 1, sx1 - 1, 19, C("glass", 6))
        cv.hline(sx0 + 1, sx1 - 1, 20, C("glass", 4))
        cv.p(sx0 + 2, 19, C("white", 6))
        cv.p((sx0 + sx1) // 2, 19, C("white", 6))

    # Flared lower concrete-and-steel blast toe with hazard stripes (y=24..27)
    cv.hline(3, 44, 24, C("steel", 5))
    _draw_hazard_band_h(cv, 3, 44, 25, 26)
    cv.hline(2, 45, 27, C("kuro", 1))

    # 4 Heavy Vertical Brushed-Steel Buttress Ribs (x=3..6, 16..18, 29..31, 41..44)
    for bx0, bx1 in ((3, 6), (22, 25), (41, 44)):
        cv.rect(bx0, 12, bx1, 27, C("steel", 0))
        for y in range(12, 27):
            cv.p(bx0 + 1, y, C("steel", 5 if y <= 18 else 4))
            for x in range(bx0 + 2, bx1):
                cv.p(x, y, C("steel", 3 if y <= 20 else 2))
        # Rivet bolts
        cv.p(bx0 + 1, 14, C("white", 5))
        cv.p(bx0 + 1, 22, C("white", 5))

    # Heavy forklift pockets cut into base skirt (x=11..16 & x=31..36, y=26..27)
    for fx0 in (11, 31):
        cv.rect(fx0, 26, fx0 + 5, 27, C("kuro", 0))
        cv.hline(fx0, fx0 + 5, 25, C("steel", 4))

    return cv


# ==============================================================================
# 7. hg-f18-str-blast-wall-v (1x3 = 16x48px, structure)
#    마력 방폭 바리케이드 벽(세로) — vertical segment of reinforced steel-and-concrete
#    blast wall showing 3/4 top cap, emitter nodes & south trapezoidal cross-section
# ==============================================================================


def build_blast_wall_v() -> Canvas:
    cv = Canvas(16, 48)
    # Right-side & south-end ground contact shadow
    cv.rect(13, 6, 15, 45, C("kuro", 0))
    cv.rect(2, 44, 15, 46, C("kuro", 0))
    cv.hline(3, 14, 46, C("asphalt", 0))

    # --- A. Main North-South Wall Extrusion (x=1..13, y=2..36) ---
    cv.rect(1, 2, 13, 36, C("concrete", 0))
    for y in range(3, 36):
        # Left lit sloped concrete/steel flank (x=2..3)
        cv.p(2, y, C("concrete", 5 if y % 6 != 0 else 3))
        cv.p(3, y, C("steel", 5))
        # 3/4 Flat Top Armor Cap (x=4..10)
        for x in range(4, 11):
            cv.p(x, y, C("concrete", 4 if (x + y) % 5 != 0 else 5))
        # Right shaded sloped flank (x=11..12)
        cv.p(11, y, C("steel", 2))
        cv.p(12, y, C("concrete", 1))
        # Side yellow-amber hazard ticks along outer toe (x=1 & x=12)
        if (y // 3) % 2 == 0:
            cv.p(1, y, C("orange", 4))
        else:
            cv.p(1, y, C("kuro", 1))

    # Transverse steel buttress ribs across top cap (y=2..3, y=13..14, y=25..26, y=35..36)
    for ry in (2, 13, 25, 35):
        cv.hline(2, 12, ry, C("steel", 0))
        cv.hline(3, 11, ry + 1, C("steel", 5))

    # Central glowing cyan mana conduit spine along top cap (x=6..8, y=4..34)
    for y in range(4, 35):
        if y not in (13, 14, 25, 26):
            cv.p(6, y, C("navy", 0))
            cv.p(7, y, C("glass", 5))
            cv.p(8, y, C("navy", 0))

    # 3 Rooftop Glowing Cyan Mana-Shield Emitter Nodes (y=5..10, y=17..22, y=28..33)
    for ey0 in (5, 17, 28):
        cv.rect(4, ey0, 10, ey0 + 5, C("navy", 0))
        cv.hline(5, 9, ey0, C("steel", 5))
        cv.rect(5, ey0 + 1, 9, ey0 + 3, C("glass", 5))
        cv.rect(5, ey0 + 1, 6, ey0 + 2, C("white", 6))
        cv.hline(5, 9, ey0 + 4, C("glass", 6))

    # --- B. Visible 3/4 South Trapezoidal Cross-Section End Face (x=1..13, y=36..44) ---
    for y in range(36, 45):
        spread = 1 if y >= 41 else 0
        cv.hline(2 - spread, 12 + spread, y, C("steel", 0))
    # Upper hazard band on south end face (y=37..38)
    _draw_hazard_band_h(cv, 2, 12, 37, 38)
    # Mid concrete + glowing cyan end-cap status core (y=39..41)
    cv.rect(2, 39, 12, 41, C("concrete", 3))
    cv.rect(5, 39, 9, 41, C("navy", 0))
    cv.rect(6, 40, 8, 40, C("glass", 6))
    cv.p(6, 40, C("white", 6))
    # Flared lower hazard toe + forklift pocket (y=42..44)
    _draw_hazard_band_h(cv, 1, 13, 42, 43)
    cv.rect(5, 43, 9, 44, C("kuro", 0))

    return cv


# ==============================================================================
# 8. hg-f18-prop-mana-radar-tripod (2x3 = 32x48px, prop)
#    마력 파장 측정 삼각대 안테나 — armored tripod mast with dish receiver,
#    glowing cyan waveform monitor & battery case
# ==============================================================================


def build_mana_radar_tripod() -> Canvas:
    cv = Canvas(32, 48)
    # Tripod + battery ground contact shadow
    _draw_vehicle_shadow(cv, 3, 29, 43, 46)

    # --- A. Splayed Armored Tripod Legs (y=31..44) ---
    # Left leg (14,32 -> 4,43), Center front leg (14,33 -> 13,45), Right leg (15,32 -> 25,43)
    cv.line(14, 32, 4, 43, C("kuro", 0))
    cv.line(13, 32, 3, 43, C("steel", 5))
    cv.line(15, 32, 5, 43, C("steel", 2))

    cv.line(15, 32, 25, 43, C("kuro", 0))
    cv.line(16, 32, 26, 43, C("steel", 4))

    cv.vline(13, 32, 44, C("steel", 5))
    cv.vline(14, 32, 44, C("steel", 3))
    cv.vline(15, 32, 44, C("kuro", 0))
    # Horizontal spreader brace bar
    cv.hline(8, 21, 38, C("steel", 3))
    cv.hline(8, 21, 39, C("kuro", 0))
    # Anchored rubber/amber tripod foot pads
    for fx, fy in ((3, 43), (13, 44), (25, 43)):
        cv.rect(fx - 1, fy, fx + 2, fy + 1, C("kuro", 1))
        cv.p(fx, fy, C("orange", 4))

    # --- B. Rugged Field Mana-Battery Case at Base Right (x=17..29, y=34..43) ---
    cv.rect(17, 34, 29, 43, C("kuro", 0))
    # 3/4 Top lid of battery case (y=35..37)
    cv.rect(18, 35, 28, 37, C("steel", 5))
    cv.hline(19, 27, 35, C("white", 5))
    cv.rect(21, 34, 25, 35, C("kuro", 2))  # Carry handle
    # Front face of battery case with glowing cyan charge meter & amber hazard corner
    cv.rect(18, 38, 28, 42, C("kuro", 3))
    cv.rect(19, 39, 24, 41, C("navy", 0))
    cv.hline(20, 23, 40, C("glass", 6))  # Cyan charge LEDs
    cv.p(20, 40, C("white", 6))
    cv.rect(26, 39, 27, 41, C("orange", 4))
    # Coiled armored power cable connecting battery to mast monitor
    cv.line(18, 36, 15, 30, C("kuro", 1))
    cv.p(17, 34, C("glass", 5))

    # --- C. Telescoping Center Mast & Glowing Cyan Waveform Monitor (y=17..33) ---
    cv.rect(12, 17, 16, 33, C("kuro", 0))
    cv.vline(13, 17, 33, C("steel", 5))
    cv.vline(14, 17, 33, C("steel", 3))
    cv.vline(15, 17, 33, C("kuro", 2))
    cv.hline(12, 16, 20, C("orange", 4))  # Mast locking collar
    cv.hline(12, 16, 31, C("orange", 4))

    # Clamped Field Waveform Monitor Console (x=5..22, y=21..30) — ZERO text!
    cv.rect(5, 21, 22, 30, C("navy", 0))
    # 3/4 Sun-hood top plane (y=21..23)
    cv.hline(6, 21, 21, C("steel", 5))
    cv.hline(6, 21, 22, C("steel", 3))
    cv.frame(6, 23, 21, 29, C("kuro", 3))
    cv.rect(7, 24, 20, 28, C("ink", 0))
    # Subtle grid + bright cyan/emerald mana-resonance spike waveform
    w_pts = [27, 27, 26, 27, 25, 24, 28, 24, 26, 27, 25, 26, 27, 27]
    for idx, wy in enumerate(w_pts):
        wx = 7 + idx
        cv.p(wx, wy, C("white", 6) if wy == 24 else C("glass", 6))
        if wy + 1 <= 28:
            cv.p_under(wx, wy + 1, C("teal", 4))
    cv.p(8, 29, C("green", 4))   # Ready LED
    cv.p(10, 29, C("orange", 5)) # Calibration LED

    # --- D. 3/4 Parabolic Mana-Radar Dish & Focal Receiver (x=5..27, y=1..18) ---
    # Secondary vertical omni telemetry spire (x=11, y=1..6)
    cv.vline(11, 2, 6, C("steel", 4))
    cv.p(11, 1, C("glass", 6))

    # Concave 3/4 elliptical radar dish angled forward-right (cx=14.5, cy=10.5, rx=8.5, ry=7.5)
    for y in range(3, 19):
        for x in range(5, 24):
            dx = (x - 14.2) / 8.2
            dy = (y - 10.5) / 7.3
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.76:
                    # Outer armored dish rim
                    cv.p(x, y, C("navy", 0) if (dx + dy > 0.4) else C("steel", 5))
                elif d2 >= 0.52:
                    # Concave brushed-platinum dish interior (shaded top-left, lit inner right)
                    cv.p(x, y, C("white", 5 if (dx > -0.1 and dy > -0.2) else 3))
                else:
                    # Inner concentric mana-wave collector ring
                    if 0.20 <= d2 <= 0.32:
                        cv.p(x, y, C("glass", 5))
                    else:
                        cv.p(x, y, C("coolwhite", 5 if dx + dy > 0 else 4))
    # Radial dish structural ribs
    cv.line(14, 4, 14, 17, C("steel", 3))
    cv.line(8, 10, 21, 10, C("steel", 3))

    # Quadrupod feed-horn struts converging forward-right to focal receiver at (25, 9..11)
    cv.line(12, 6, 24, 9, C("steel", 4))
    cv.line(12, 15, 24, 11, C("steel", 3))
    cv.rect(23, 8, 27, 12, C("navy", 0))
    cv.rect(24, 9, 26, 11, C("glass", 6))
    cv.p(25, 9, C("white", 6))  # Brilliant cyan mana focal crystal!

    return cv


# ==============================================================================
# 9. hg-f18-prop-diesel-mana-generator (3x2 = 48x32px, prop)
#    야전 마력 발전기 유닛 — rugged caged industrial generator with glowing
#    blue mana turbine core, exhaust stack & cable reels
# ==============================================================================


def build_diesel_mana_generator() -> Canvas:
    cv = Canvas(48, 32)
    _draw_vehicle_shadow(cv, 3, 46, 27, 30)

    # Heavy steel skid base with anti-vibration pads & forklift slots (x=3..44, y=24..28)
    cv.rect(3, 24, 44, 28, C("kuro", 0))
    cv.hline(4, 43, 25, C("steel", 4))
    cv.hline(4, 43, 26, C("kuro", 2))
    for fx in (9, 26):
        cv.rect(fx, 26, fx + 4, 27, C("kuro", 0))
    for px in (5, 21, 41):
        cv.rect(px, 27, px + 2, 28, C("orange", 4))

    # --- A. Main Armored Generator Housing (x=5..35, y=6..24) ---
    cv.rect(5, 6, 35, 24, C("navy", 0))
    # 3/4 Top Deck Plane (x=6..34, y=7..12 — ~33% of housing height)
    for y in range(7, 13):
        for x in range(6, 35):
            if y == 7:
                cv.p(x, y, C("steel", 6))
            elif y <= 11:
                cv.p(x, y, C("tile", 5 if (x + y) % 4 != 0 else 4))
            else:
                cv.p(x, y, C("steel", 6))
    # Top cooling louver grille (x=16..27, y=8..10) & fuel/mana cap (x=30..32, y=8..10)
    for lx in range(17, 27, 2):
        cv.vline(lx, 8, 10, C("navy", 1))
    cv.rect(29, 8, 32, 10, C("orange", 5))
    cv.p(30, 9, C("kuro", 1))
    # Central crane lifting eye on top
    cv.rect(21, 5, 24, 7, C("orange", 5))
    cv.p(22, 6, C("kuro", 0))

    # --- B. Vertical Muffler Exhaust Stack (x=8..13, y=1..11) ---
    cv.rect(8, 2, 13, 11, C("kuro", 0))
    for y in range(3, 11):
        cv.p(9, y, C("steel", 5))
        # Perforated heat-shield pattern
        cv.p(10, y, C("kuro", 1) if y % 2 == 0 else C("steel", 4))
        cv.p(11, y, C("steel", 3) if y % 2 == 0 else C("kuro", 1))
        cv.p(12, y, C("steel", 2))
    # Angled rain-cap flap at stack top (y=1..2)
    cv.hline(8, 14, 1, C("steel", 6))
    cv.hline(9, 13, 2, C("steel", 4))

    # --- C. Front Generator Body: Gauge Panel + Glowing Blue Mana Turbine Core (y=13..24) ---
    for y in range(13, 25):
        for x in range(6, 35):
            cv.p(x, y, C("tile", 3 if y <= 19 else 2))

    # Left Analog/LED Gauge & Breaker Panel (x=7..14, y=14..22) — ZERO text!
    cv.rect(7, 14, 14, 22, C("kuro", 0))
    cv.rect(8, 15, 13, 19, C("ink", 0))
    cv.rect(9, 16, 10, 17, C("glass", 5))   # Dial 1
    cv.rect(11, 16, 12, 17, C("green", 4))  # Dial 2
    cv.hline(9, 12, 18, C("glass", 6))
    cv.p(9, 21, C("orange", 5))  # Master breaker switch
    cv.p(11, 21, C("green", 4))

    # Center Armored Glowing Blue-Cyan Mana Turbine Core Chamber (x=16..32, y=14..23)
    cv.rect(16, 14, 32, 23, C("navy", 0))
    cv.frame(17, 15, 31, 22, C("steel", 4))
    for y in range(16, 22):
        for x in range(18, 31):
            # Copper/gold stator end-coils at left & right of chamber
            if x in (18, 19, 29, 30):
                cv.p(x, y, C("orange", 5 if y <= 18 else 3))
            else:
                # Spinning luminous sapphire-blue & cyan mana rotor core!
                dist_y = abs(y - 18.5)
                if dist_y < 1.0 and (x % 3 != 0):
                    cv.p(x, y, C("white", 6))
                elif dist_y < 2.0:
                    cv.p(x, y, C("glass", 6 if (x + y) % 2 == 0 else 5))
                else:
                    cv.p(x, y, C("blue", 4 if x < 25 else 3))
    # Protective vertical containment bars over turbine window
    for bx in (21, 24, 27):
        cv.vline(bx, 15, 22, C("steel", 2))

    # --- D. Heavy Side Dual Cable Reels on Right (x=35..45, y=10..24) ---
    # Upper & foreground circular steel cable spools wound with armored mana cables
    cv.rect(35, 11, 45, 24, C("kuro", 0))
    for rcx, rcy in ((39, 15), (40, 20)):
        for y in range(rcy - 4, rcy + 5):
            for x in range(rcx - 4, rcx + 5):
                d = math.hypot(x - rcx, y - rcy)
                if d <= 4.3:
                    if d >= 3.2:
                        cv.p(x, y, C("steel", 5 if (x + y < rcx + rcy) else 3))
                    elif d >= 1.5:
                        # Coiled dark-blue insulated high-voltage mana cable
                        cv.p(x, y, C("blue", 4) if (x + y) % 2 == 0 else C("kuro", 1))
                    else:
                        cv.p(x, y, C("orange", 5))  # Brass/gold reel hub!
    # Coupler plug hanging at bottom-right
    cv.rect(43, 22, 45, 24, C("orange", 5))
    cv.p(44, 23, C("glass", 6))

    # --- E. Rugged Tubular Roll-Cage Frame Wrapping Unit (x=4..36, y=5..25) ---
    # Front roll-bar arch & corner amber safety bumpers
    cv.vline(4, 7, 24, C("kuro", 1))
    cv.vline(5, 7, 24, C("steel", 4))
    cv.vline(34, 7, 24, C("steel", 4))
    cv.vline(35, 7, 24, C("kuro", 1))
    cv.hline(5, 34, 6, C("steel", 5))
    for cx, cy in ((4, 6), (34, 6), (4, 13), (34, 13)):
        cv.rect(cx, cy, cx + 1, cy + 1, C("orange", 5))

    return cv


# ==============================================================================
# 10. hg-f18-prop-decon-arch-shower (3x3 = 48x48px, structure)
#     차원 마기 제독 샤워 게이트 — walk-through stainless steel frame spraying
#     mist nozzles over grated drainage floor mat (ZERO text, ZERO red!)
# ==============================================================================


def build_decon_arch_shower() -> Canvas:
    cv = Canvas(48, 48)
    # Outer ground contact shadow beneath floor basin & side reagent tanks
    _draw_vehicle_shadow(cv, 3, 45, 43, 46)

    # --- A. 3/4 Grated Stainless Drainage Floor Mat (x=4..43, y=30..44) ---
    for y in range(30, 45):
        inset = max(0, (35 - y) // 2)
        cv.hline(4 + inset, 43 - inset, y, C("steel", 0))
        if 31 <= y <= 41:
            for x in range(5 + inset, 43 - inset):
                if x in (5 + inset, 42 - inset) or y == 31:
                    # Raised stainless containment curb
                    cv.p(x, y, C("white", 5 if y <= 34 else 4))
                else:
                    # Recessed drainage grate slots with glowing cyan-teal neutralized runoff!
                    if y % 2 == 0 and x % 3 != 0:
                        cv.p(
                            x,
                            y,
                            C("glass", 4) if (x + y) % 5 == 0 else C("ink", 0),
                        )
                    else:
                        cv.p(x, y, C("steel", 4 if (x + y) % 4 != 0 else 5))
    # Sloped yellow-amber & kuro front safety entry ramp (y=42..44)
    _draw_hazard_band_h(cv, 5, 42, 42, 43)
    cv.hline(4, 43, 44, C("kuro", 1))

    # --- B. Side Pressurized Teal/Emerald Neutralizer Reagent Tanks (x=2..7 & x=40..45, y=17..38) ---
    for tx0, is_left in ((2, True), (40, False)):
        tx1 = tx0 + 5
        cv.rect(tx0, 18, tx1, 38, C("teal", 0))
        cv.hline(tx0 + 1, tx1 - 1, 17, C("steel", 5))
        for y in range(18, 38):
            for x in range(tx0 + 1, tx1):
                if y in (18, 19, 36, 37):
                    cv.p(x, y, C("white", 5 if x <= tx0 + 2 else 3))
                elif y == 27:
                    cv.p(x, y, C("steel", 4))  # Tank clamping strap
                else:
                    # Luminous pressurized purifying reagent cylinder
                    sh = 5 if x == tx0 + 1 else (4 if x <= tx0 + 3 else 2)
                    cv.p(x, y, C("teal", sh))
        # Stainless feed pipe into arch column
        if is_left:
            cv.rect(6, 21, 8, 22, C("steel", 5))
        else:
            cv.rect(39, 21, 41, 22, C("steel", 5))
        cv.vline(tx0 + 2, 14, 17, C("steel", 4))

    # --- C. 3/4 Walk-Through Stainless Steel Portal Columns (x=7..14 & x=33..40, y=9..39) ---
    for px0 in (7, 33):
        px1 = px0 + 7
        cv.rect(px0, 9, px1, 39, C("steel", 0))
        for y in range(10, 39):
            for x in range(px0 + 1, px1):
                # Left lit bevel, brushed platinum front face, inner recessed nozzle channel
                rel = x - px0
                if rel <= 2:
                    cv.p(x, y, C("white", 6 if rel == 1 else 5))
                elif rel <= 5:
                    cv.p(x, y, C("coolwhite", 4 if (y % 8 != 0) else 2))
                else:
                    cv.p(x, y, C("steel", 3))
        # Flanged bolted column baseplate on grate (y=38..40)
        cv.rect(px0 - 1, 38, px1 + 1, 40, C("steel", 0))
        cv.hline(px0, px1, 39, C("white", 5))
        # Vertical glowing cyan UV-sterilizer strip along front face of each pillar
        cv.vline(px0 + 3, 15, 35, C("navy", 0))
        cv.vline(px0 + 4, 15, 35, C("glass", 6))

    # --- D. 3/4 Overhead Stainless Header Arch & Manifold Deck (x=6..41, y=3..14) ---
    cv.rect(6, 4, 41, 14, C("steel", 0))
    # 3/4 Top Roof Deck of Arch (x=7..40, y=5..9 — clear 3/4 overhead plane!)
    for y in range(5, 10):
        for x in range(7, 41):
            if y == 5:
                cv.p(x, y, C("white", 6))
            elif y <= 8:
                cv.p(x, y, C("coolwhite", 5 if (x + y) % 6 != 0 else 4))
            else:
                cv.p(x, y, C("white", 6))
    # Overhead pressurized stainless manifold pipe & emerald/cyan status beacons (y=2..7)
    cv.hline(11, 36, 6, C("steel", 2))
    cv.hline(11, 36, 7, C("white", 6))
    for bx in (9, 37):
        cv.rect(bx, 2, bx + 2, 5, C("teal", 0))
        cv.rect(bx + 1, 3, bx + 1, 4, C("green", 4))
        cv.p(bx + 1, 3, C("white", 6))

    # Front Arch Header Fascia (x=7..40, y=10..13) — pure droplet/shield emblem, ZERO text!
    for y in range(10, 14):
        for x in range(7, 41):
            cv.p(x, y, C("coolwhite", 4 if y <= 11 else 3))
    cv.rect(19, 9, 28, 13, C("teal", 0))
    cv.rect(20, 10, 27, 12, C("navy", 1))
    # Emerald-cyan purifying droplet/diamond pictogram at center (x=22..25, y=10..12)
    cv.hline(23, 24, 10, C("white", 6))
    cv.hline(22, 25, 11, C("green", 4))
    cv.hline(23, 24, 12, C("teal", 5))

    # --- E. Overhead & Side Mist Nozzles + Crisp Binary-Alpha Mist Spray (x=15..32, y=14..37) ---
    # Overhead brass/steel mist nozzles (x=17, 22, 25, 30 at y=14..15)
    for nx in (17, 22, 25, 30):
        cv.p(nx, 14, C("orange", 5))
        cv.p(nx, 15, C("white", 6))
    # Side column inner mist nozzles (y=18, 24, 30 at x=15 & x=32)
    for ny in (18, 24, 30):
        cv.p(15, ny, C("orange", 5))
        cv.p(16, ny, C("white", 6))
        cv.p(32, ny, C("orange", 5))
        cv.p(31, ny, C("white", 6))

    # Crisp pixel-art pressurized purifying mist fans inside open walk-through portal
    mist_coords: list[tuple[int, int, Color]] = [
        # Top-down mist cones
        (17, 16, C("glass", 6)), (16, 17, C("glass", 5)), (18, 17, C("teal", 5)),
        (22, 16, C("white", 6)), (21, 17, C("glass", 6)), (23, 18, C("glass", 5)),
        (25, 16, C("white", 6)), (26, 17, C("glass", 6)), (24, 18, C("teal", 5)),
        (30, 16, C("glass", 6)), (29, 17, C("teal", 5)), (31, 17, C("glass", 5)),
        # Left side nozzle jets (angled inward-down)
        (17, 18, C("white", 6)), (18, 19, C("glass", 6)), (20, 20, C("glass", 5)), (22, 21, C("teal", 4)),
        (17, 24, C("white", 6)), (18, 25, C("glass", 6)), (20, 26, C("teal", 5)), (21, 27, C("glass", 4)),
        (17, 30, C("white", 6)), (18, 31, C("glass", 6)), (20, 32, C("glass", 5)),
        # Right side nozzle jets (angled inward-down)
        (30, 18, C("white", 6)), (29, 19, C("glass", 6)), (27, 20, C("glass", 5)), (25, 21, C("teal", 4)),
        (30, 24, C("white", 6)), (29, 25, C("glass", 6)), (27, 26, C("teal", 5)), (26, 27, C("glass", 4)),
        (30, 30, C("white", 6)), (29, 31, C("glass", 6)), (27, 32, C("glass", 5)),
        # Fine floating purifying mana-mist sparkles above grate
        (23, 23, C("white", 6)), (24, 24, C("glass", 6)),
        (19, 28, C("teal", 5)), (28, 28, C("teal", 5)),
        (23, 29, C("glass", 6)), (25, 33, C("glass", 5)), (22, 34, C("teal", 4)),
    ]
    for mx, my, mcol in mist_coords:
        cv.p(mx, my, mcol)

    return cv


# ==============================================================================
# Metadata (`meta_v22.json`) & Staged Verification Runner
# ==============================================================================

SPRITE_SPECS: list[tuple[str, tuple[int, int], str | None, Callable[[], Canvas], dict[str, object]]] = [
    (
        "hg-f18-veh-armored-apc",
        (80, 32),
        "truck-side",
        build_armored_apc,
        {
            "id": "hg-f18-veh-armored-apc",
            "name": "협회 전술 장갑차",
            "type": "vehicle",
            "w": 5,
            "h": 2,
            "tags": [
                "hunter-gate",
                "vehicle",
                "apc",
                "armored",
                "tactical",
                "association",
                "turret",
            ],
            "description": "상부 회전 포탑 해치와 시안 전술 센서 바, 대구경 오프로드 6륜 타이어 및 경사 반응장갑 차체를 갖춘 헌터 협회 전술 장갑차",
        },
    ),
    (
        "hg-f18-veh-mana-ambulance",
        (80, 32),
        "truck-side",
        build_mana_ambulance,
        {
            "id": "hg-f18-veh-mana-ambulance",
            "name": "이능력 응급 구급밴",
            "type": "vehicle",
            "w": 5,
            "h": 2,
            "tags": [
                "hunter-gate",
                "vehicle",
                "ambulance",
                "medical",
                "trauma",
                "emerald-cross",
                "emergency",
            ],
            "description": "화이트·틸 하이루프 외상 처치 모듈에 에메랄드 그린 십자 엠블럼과 시안 경광등 바, 생체 파형 모니터 창을 갖춘 이능력 응급 구급밴",
        },
    ),
    (
        "hg-f18-veh-guild-supercar",
        (64, 32),
        "car-side",
        build_guild_supercar,
        {
            "id": "hg-f18-veh-guild-supercar",
            "name": "S급 길드마스터 스포츠카",
            "type": "vehicle",
            "w": 4,
            "h": 2,
            "tags": [
                "hunter-gate",
                "vehicle",
                "supercar",
                "coupe",
                "guildmaster",
                "obsidian",
                "gold",
            ],
            "description": "낮게 깔린 옵시디언·골드 에어로 차체와 사선 파노라마 글래스 캐노피, 단조 골드 알로이 림 및 리어 윙을 갖춘 S급 길드마스터 스포츠카",
        },
    ),
    (
        "hg-f18-veh-raid-equipment-truck",
        (80, 32),
        "truck-side",
        build_raid_equipment_truck,
        {
            "id": "hg-f18-veh-raid-equipment-truck",
            "name": "레이드 장비 수송 트럭",
            "type": "vehicle",
            "w": 5,
            "h": 2,
            "tags": [
                "hunter-gate",
                "vehicle",
                "truck",
                "flatbed",
                "raid",
                "mana-core",
                "crane",
            ],
            "description": "봉인된 청색 마력 코어 컨테이너 2기와 유압 굴절 크레인 암을 적재한 네이비 슬레이트 장갑 평판 레이드 장비 수송 트럭",
        },
    ),
    (
        "hg-f18-veh-recon-moto-pair",
        (32, 32),
        "bike-side",
        build_recon_moto_pair,
        {
            "id": "hg-f18-veh-recon-moto-pair",
            "name": "게이트 정찰 바이크 한 쌍",
            "type": "vehicle",
            "w": 2,
            "h": 2,
            "tags": [
                "hunter-gate",
                "vehicle",
                "motorcycle",
                "recon",
                "tactical",
                "bike-pair",
            ],
            "description": "매트 쿠로 스텔스 카울과 시안 마나 트림, 전술 새들백·안테나를 갖추고 나란히 주차된 게이트 정찰 바이크 한 쌍",
        },
    ),
    (
        "hg-f18-str-blast-wall-h",
        (48, 32),
        None,
        build_blast_wall_h,
        {
            "id": "hg-f18-str-blast-wall-h",
            "name": "마력 방폭 바리케이드 벽(가로)",
            "type": "structure",
            "w": 3,
            "h": 2,
            "tags": [
                "hunter-gate",
                "structure",
                "barricade",
                "blast-wall",
                "perimeter",
                "mana-shield",
                "horizontal",
            ],
            "description": "경사 강화 콘크리트·강철 리브 동체에 황흑 경고 사선과 상부 시안 마력 방벽 방출기 3기를 장착한 가로형 방폭 바리케이드 벽",
        },
    ),
    (
        "hg-f18-str-blast-wall-v",
        (16, 48),
        None,
        build_blast_wall_v,
        {
            "id": "hg-f18-str-blast-wall-v",
            "name": "마력 방폭 바리케이드 벽(세로)",
            "type": "structure",
            "w": 1,
            "h": 3,
            "tags": [
                "hunter-gate",
                "structure",
                "barricade",
                "blast-wall",
                "perimeter",
                "mana-shield",
                "vertical",
            ],
            "description": "3/4 상부 장갑 캡과 시안 마력 방출기 노드 3기, 남측 사다리꼴 방폭 단면이 드러나는 세로형 마력 방폭 바리케이드 벽",
        },
    ),
    (
        "hg-f18-prop-mana-radar-tripod",
        (32, 48),
        None,
        build_mana_radar_tripod,
        {
            "id": "hg-f18-prop-mana-radar-tripod",
            "name": "마력 파장 측정 삼각대 안테나",
            "type": "prop",
            "w": 2,
            "h": 3,
            "tags": [
                "hunter-gate",
                "prop",
                "radar",
                "tripod",
                "antenna",
                "mana-sensor",
                "perimeter",
            ],
            "description": "파라볼릭 수신 디쉬와 시안 파형 모니터 콘솔, 야전 배터리 케이스를 갖춘 장갑 삼각대 마력 파장 측정 안테나",
        },
    ),
    (
        "hg-f18-prop-diesel-mana-generator",
        (48, 32),
        None,
        build_diesel_mana_generator,
        {
            "id": "hg-f18-prop-diesel-mana-generator",
            "name": "야전 마력 발전기 유닛",
            "type": "prop",
            "w": 3,
            "h": 2,
            "tags": [
                "hunter-gate",
                "prop",
                "generator",
                "mana-turbine",
                "industrial",
                "cable-reel",
                "perimeter",
            ],
            "description": "롤케이지 보호 프레임 내부에 빛나는 청색 마력 터빈 코어와 수직 배기 연돌, 측면 고압 케이블 릴을 갖춘 야전 마력 발전기 유닛",
        },
    ),
    (
        "hg-f18-prop-decon-arch-shower",
        (48, 48),
        None,
        build_decon_arch_shower,
        {
            "id": "hg-f18-prop-decon-arch-shower",
            "name": "차원 마기 제독 샤워 게이트",
            "type": "structure",
            "w": 3,
            "h": 3,
            "tags": [
                "hunter-gate",
                "structure",
                "decontamination",
                "shower-arch",
                "gate",
                "perimeter",
                "stainless",
            ],
            "description": "배수 그레이트 매트 위로 양측 중화제 탱크와 스테인리스 아치 프레임에서 정화 미스트를 분사하는 워크스루 차원 마기 제독 샤워 게이트",
        },
    ),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--palette",
        type=Path,
        default=PALETTE_PATH,
        help="Locked hunter-gate JSON palette path",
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
        help="Output path for meta_v22.json",
    )
    args = ap.parse_args()

    allowed_rgb = load_palette(args.palette)
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    meta_out = args.meta_out.resolve()
    meta_out.parent.mkdir(parents=True, exist_ok=True)

    meta_entries: list[dict[str, object]] = []

    with tempfile.TemporaryDirectory(prefix="ogv2_v22_hunter_veh_perim_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged: list[tuple[str, Path]] = []
        all_ok = True

        for sprite_id, expected_size, urban_cls, builder_fn, meta_dict in SPRITE_SPECS:
            cv = builder_fn()
            if (cv.w, cv.h) != expected_size:
                raise RuntimeError(
                    f"{sprite_id}: expected {expected_size}, got {(cv.w, cv.h)}"
                )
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
                f"[{status}] {sprite_id + '.png':38s} {rep.width:2d}x{rep.height:<2d} "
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

        for sprite_id, stage_path in staged:
            dest_path = out_dir / f"{sprite_id}.png"
            shutil.copy2(stage_path, dest_path)
            final_rep = verify_sprite(
                dest_path,
                allowed_rgb,
                forbid_pure_black=True,
            )
            if not final_rep.ok:
                raise RuntimeError(
                    f"Post-copy verification failed for {dest_path}: {final_rep.errors}"
                )

    meta_out.write_text(
        json.dumps(meta_entries, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[META] Wrote {len(meta_entries)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
