#!/usr/bin/env python3
"""Pure 1-Pass generator for Wave 03 Korean Urban Vehicles (ogv2-urban-std-v2).

Produces 8 unified 3/4 top-down Korean urban vehicles locked strictly to
`fable-city.json` (`pv=0`, binary alpha `av=0`, `pure_black=0`, `unique_colors >= 24`,
zero ASCII/English letters, every 16x16 cell non-empty):
  - car-side   (4x2, 64x32): sedan-white-r, sedan-black-l, taxi-orange-r, suv-navy-l
  - truck-side (5x2, 80x32): bongo-white-l
  - bus-side   (6x2, 96x32): city-bus-r
  - car-nose   (2x3, 32x48): sedan-gray-nose, taxi-orange-nose
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/modern-city/ogv2-urban-std-v2/pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)) for h in hexes
        ]
    return ramps


class Canvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int]]]) -> None:
        self.w = w
        self.h = h
        self.ramps = ramps
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.im.load()

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = self.ramps[ramp]
        r, g, b = arr[max(0, min(len(arr) - 1, idx))]
        return (r, g, b, 255)

    def px(self, x: int, y: int, ramp: str, idx: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = self.c(ramp, idx)

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, ramp: str, idx: int) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        col = self.c(ramp, idx)
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.pix[x, y] = col

    def vline(self, x: int, y0: int, y1: int, ramp: str, idx: int) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        col = self.c(ramp, idx)
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h - 1, y1) + 1):
                self.pix[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, ramp, idx)

    def frame(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        self.hline(x0, x1, y0, ramp, idx)
        self.hline(x0, x1, y1, ramp, idx)
        self.vline(x0, y0, y1, ramp, idx)
        self.vline(x1, y0, y1, ramp, idx)

    def save(self, out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.im.save(out_path, format="PNG")


# ---------------------------------------------------------------------------
# Shared 3/4 Components: Shadows, Wheels, Glass Reflections, Rooftop HVAC
# ---------------------------------------------------------------------------

def draw_side_ground_shadow(cv: Canvas, x0: int, x1: int) -> None:
    """Canonical 2-step dark asphalt ground contact shadow at y=27..30 (+1px SE)."""
    cv.hline(x0 + 2, x1 - 1, 26, "asphalt", 1)
    cv.rect(x0 + 1, 27, x1, 29, "asphalt", 0)
    cv.px(x0, 28, "asphalt", 1)
    cv.px(x1 + 1, 27, "asphalt", 1)
    cv.px(x1 + 1, 28, "asphalt", 1)
    cv.px(x1, 29, "asphalt", 1)
    cv.hline(x0 + 2, x1 - 1, 30, "asphalt", 1)


def draw_car_wheel(cv: Canvas, cx: int, luxury: bool = False, suv: bool = False) -> None:
    """8x8 passenger-car / SUV tire (x=cx-3..cx+4, y=22..29) + 4x4 alloy rim."""
    if suv:
        # Squared muscular dark-cladded SUV fender arch
        cv.hline(cx - 4, cx + 5, 19, "asphalt", 2)
        cv.hline(cx - 5, cx + 6, 20, "asphalt", 1)
        cv.hline(cx - 4, cx + 5, 21, "kuro", 0)
        cv.px(cx - 5, 21, "asphalt", 0)
        cv.px(cx + 6, 21, "asphalt", 0)
        for wy in range(22, 26):
            cv.px(cx - 6, wy, "asphalt", 1 if wy <= 23 else 0)
            cv.px(cx - 5, wy, "asphalt", 0)
            cv.px(cx - 4, wy, "kuro", 0)
            cv.px(cx + 5, wy, "kuro", 0)
            cv.px(cx + 6, wy, "asphalt", 0)
    else:
        cv.hline(cx - 3, cx + 4, 21, "kuro", 0)
        cv.px(cx - 4, 22, "kuro", 0)
        cv.px(cx + 5, 22, "kuro", 0)
        for wy in range(23, 26):
            cv.px(cx - 4, wy, "kuro", 0)
            cv.px(cx + 5, wy, "kuro", 0)

    spans = {
        22: (cx - 1, cx + 2),
        23: (cx - 2, cx + 3),
        24: (cx - 3, cx + 4),
        25: (cx - 3, cx + 4),
        26: (cx - 3, cx + 4),
        27: (cx - 3, cx + 4),
        28: (cx - 2, cx + 3),
        29: (cx - 1, cx + 2),
    }
    for wy, (lx, rx) in spans.items():
        for wx in range(lx, rx + 1):
            if wy <= 23 and wx <= cx + 1:
                cv.px(wx, wy, "kuro", 2)
            elif wy == 24 and wx == lx + 1:
                cv.px(wx, wy, "kuro", 2)
            elif wy >= 28 or wx == lx or wx == rx:
                cv.px(wx, wy, "kuro", 0)
            else:
                cv.px(wx, wy, "kuro", 1)

    if luxury:
        rim = [
            (("white", 6), ("steel", 5), ("steel", 6), ("steel", 4)),
            (("steel", 5), ("kuro", 2), ("white", 5), ("steel", 3)),
            (("steel", 6), ("steel", 5), ("kuro", 1), ("steel", 4)),
            (("steel", 4), ("steel", 5), ("steel", 3), ("steel", 2)),
        ]
    elif suv:
        rim = [
            (("white", 6), ("steel", 5), ("steel", 6), ("steel", 4)),
            (("steel", 6), ("kuro", 1), ("white", 6), ("steel", 3)),
            (("steel", 5), ("steel", 6), ("kuro", 1), ("steel", 4)),
            (("steel", 3), ("steel", 4), ("steel", 5), ("steel", 2)),
        ]
    else:
        rim = [
            (("steel", 6), ("white", 6), ("steel", 5), ("steel", 4)),
            (("white", 5), ("kuro", 2), ("steel", 6), ("steel", 3)),
            (("steel", 5), ("steel", 6), ("kuro", 2), ("steel", 4)),
            (("steel", 4), ("steel", 3), ("steel", 5), ("steel", 2)),
        ]
    for dy, row in enumerate(rim):
        for dx, (rmp, ridx) in enumerate(row):
            cv.px(cx - 1 + dx, 24 + dy, rmp, ridx)


def draw_heavy_wheel(cv: Canvas, cx: int, dual_rear: bool = False) -> None:
    """9x9 heavy-duty truck/bus wheel (x=cx-4..cx+4, y=21..29) + 5x5 steel hub."""
    cv.hline(cx - 3, cx + 3, 20, "kuro", 0)
    cv.hline(cx - 4, cx + 4, 21, "kuro", 0)
    for wy in range(22, 26):
        cv.px(cx - 5, wy, "kuro", 0)
        cv.px(cx + 5, wy, "kuro", 0)

    spans = {
        21: (cx - 2, cx + 2),
        22: (cx - 3, cx + 3),
        23: (cx - 4, cx + 4),
        24: (cx - 4, cx + 4),
        25: (cx - 4, cx + 4),
        26: (cx - 4, cx + 4),
        27: (cx - 4, cx + 4),
        28: (cx - 3, cx + 3),
        29: (cx - 2, cx + 2),
    }
    for wy, (lx, rx) in spans.items():
        for wx in range(lx, rx + 1):
            if wy <= 23 and wx <= cx:
                cv.px(wx, wy, "kuro", 2)
            elif wy >= 28 or wx == lx or wx == rx:
                cv.px(wx, wy, "kuro", 0)
            else:
                cv.px(wx, wy, "kuro", 1)

    for wy in range(23, 28):
        for wx in range(cx - 2, cx + 3):
            if (wx in (cx - 2, cx + 2)) and (wy in (23, 27)):
                continue
            if dual_rear:
                if wx == cx and wy == 25:
                    cv.px(wx, wy, "white", 6)
                elif abs(wx - cx) + abs(wy - 25) == 1:
                    cv.px(wx, wy, "kuro", 1)
                elif wx <= cx and wy <= 25:
                    cv.px(wx, wy, "steel", 5)
                else:
                    cv.px(wx, wy, "steel", 3)
            else:
                if wx == cx and wy == 25:
                    cv.px(wx, wy, "kuro", 1)
                elif wx <= cx and wy <= 25:
                    cv.px(wx, wy, "steel", 6 if (wx == cx - 1 and wy == 24) else 5)
                else:
                    cv.px(wx, wy, "steel", 3)


def paint_cabin_window(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    gleam_x: int,
    *,
    dark_tint: bool = False,
    headrest_x: int | None = None,
) -> None:
    """Fill a side window pane with 3/4 sky reflection, interior headrest, and depth."""
    for y in range(y0, y1 + 1):
        dy = y - y0
        for x in range(x0, x1 + 1):
            if y == y0:
                cv.px(x, y, "glass", 2 if not dark_tint else 1)
            elif y == y1:
                cv.px(x, y, "navy", 0)
            else:
                cv.px(x, y, "glass", 0 if dark_tint else 1)

            if headrest_x is not None and headrest_x <= x <= headrest_x + 1:
                if y == y1 - 2:
                    cv.px(x, y, "coolwhite" if not dark_tint else "kawara", 3)
                elif y == y1 - 1:
                    cv.px(x, y, "navy", 2)

            rel = (x - gleam_x) + dy
            if rel in (0, 1):
                cv.px(x, y, "glass", 6 if (rel == 0 and y <= y0 + 1) else 5)
            elif rel == 2:
                cv.px(x, y, "glass", 3)
            elif rel == 4 and y < y1:
                cv.px(x, y, "glass", 4 if y == y0 else 3)


# ---------------------------------------------------------------------------
# 1. mc-prop-kr-sedan-white-r.png (64x32, 4x2 car-side, facing RIGHT)
# ---------------------------------------------------------------------------

def gen_sedan_white_r(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    cv = Canvas(64, 32, ramps)
    draw_side_ground_shadow(cv, 3, 60)

    # 1) 8px 3/4 Pearl-White Roof Top Plane (y=3..10, x=13..43) + Cylindrical NW Sheen
    cv.hline(17, 39, 3, "coolwhite", 0)
    cv.px(16, 3, "coolwhite", 1)
    cv.px(40, 3, "coolwhite", 1)
    # Shark-fin roof antenna integrated on rear roof crown (x=16..17, y=3..4)
    cv.px(17, 3, "kuro", 2)
    cv.px(16, 4, "white", 6)

    for y, (lx, rx) in [
        (4, (15, 41)),
        (5, (14, 42)),
        (6, (14, 42)),
        (7, (13, 43)),
        (8, (13, 43)),
        (9, (12, 44)),
        (10, (12, 44)),
    ]:
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                cv.px(x, y, "coolwhite", 1 if y <= 7 else 2)
            elif y == 4:
                cv.px(x, y, "white", 6 if x <= 36 else 5)
            elif y == 5:
                cv.px(x, y, "white", 6 if x <= 32 else 5)
            elif y in (6, 7):
                cv.px(x, y, "coolwhite", 5 if x <= 30 else 4)
            elif y == 8:
                cv.px(x, y, "coolwhite", 4)
            elif y == 9:
                # Subtle roof drip-molding channel before near cant-rail
                cv.px(x, y, "coolwhite", 3 if 15 <= x <= 41 else 4)
            else:
                # Near roof cant-rail specular highlight (y=10)
                cv.px(x, y, "white", 6 if x <= 40 else 5)

    # Dark Panoramic Sunroof inset on 3/4 roof top plane (x=21..36, y=5..8)
    cv.frame(21, 5, 36, 8, "ink", 0)
    cv.rect(22, 6, 35, 8, "glass", 0)
    cv.hline(22, 35, 6, "glass", 1)
    cv.vline(29, 5, 8, "kuro", 1)  # Sliding glass division bar
    for gx, gy, gi in [(24, 6, 5), (25, 6, 4), (23, 7, 4), (24, 7, 3), (22, 8, 3), (32, 6, 4), (31, 7, 3)]:
        cv.px(gx, gy, "glass", gi)

    # 2) Sloped 3/4 Rear Backlight (x=11..15, y=5..12) & Raked 3/4 Front Windshield (x=41..48, y=4..13)
    for y in range(5, 13):
        dy = y - 5
        rx0 = 14 - (dy // 2)
        rx1 = 15 - (dy // 3)
        cv.px(rx0 - 1, y, "coolwhite", 1 if y <= 10 else 4)
        for wx in range(rx0, rx1 + 1):
            cv.px(wx, y, "glass", 3 if (wx == rx0 and y <= 9) else 1)
        cv.px(rx1 + 1, y, "coolwhite", 5 if y <= 9 else 4)

    for y in range(4, 14):
        dy = y - 4
        fx0 = 41 + (dy // 2)
        fx1 = 43 + (dy * 2 // 3)
        cv.px(fx0 - 1, y, "white" if y <= 9 else "coolwhite", 6 if y <= 9 else 5)  # Near A-pillar
        for wx in range(fx0, fx1 + 1):
            diag = (wx - fx0) + (dy % 4)
            if y >= 12 and wx >= fx1 - 1:
                cv.px(wx, y, "kuro", 1)  # Recessed wiper cowl
            elif wx == fx0 + 1 and y <= 10:
                cv.px(wx, y, "glass", 6)
            elif diag in (2, 3):
                cv.px(wx, y, "glass", 4)
            else:
                cv.px(wx, y, "glass", 2 if y <= 9 else 1)
        cv.px(fx1 + 1, y, "kuro" if y <= 10 else "coolwhite", 0 if y <= 10 else 1)

    # 3) 5px 3/4 Trunk Top Plane (left x=4..13, y=11..15) & 5px 3/4 Hood Top Plane (right x=46..59, y=11..15)
    # Trunk top plane (y=11..15)
    cv.hline(6, 10, 11, "coolwhite", 1)
    cv.hline(5, 11, 12, "white", 6)
    cv.px(4, 12, "red", 4)  # Far rear corner taillight peek on 3/4 trunk!
    cv.hline(4, 12, 13, "coolwhite", 5)
    cv.px(11, 13, "coolwhite", 3)
    cv.hline(4, 13, 14, "coolwhite", 4)
    cv.hline(4, 13, 15, "white", 6)  # Crisp near trunk/fender crown
    cv.px(3, 13, "coolwhite", 1)
    cv.px(3, 14, "coolwhite", 0)
    cv.px(3, 15, "coolwhite", 0)

    # Sculpted 3/4 Hood top plane (y=11..15, x=46..59)
    cv.hline(49, 56, 11, "coolwhite", 1)
    cv.hline(48, 58, 12, "white", 6)
    cv.px(57, 12, "glass", 6)        # Far right headlamp crown peek
    cv.px(58, 12, "coolwhite", 1)
    cv.hline(47, 59, 13, "coolwhite", 5)
    cv.hline(49, 56, 13, "kawara", 6)  # Sculpted longitudinal power-dome crease
    cv.hline(46, 59, 14, "coolwhite", 4)
    cv.hline(49, 57, 14, "white", 6)   # Power-dome specular ridge
    cv.hline(46, 59, 15, "white", 6)   # Crisp near front-fender crown
    cv.px(59, 13, "coolwhite", 1)
    cv.px(59, 14, "coolwhite", 1)
    cv.px(60, 14, "coolwhite", 0)
    cv.px(60, 15, "coolwhite", 0)

    # 4) Side Cabin Greenhouse (x=14..45, y=11..15) + Chrome Beltline (y=16)
    cv.rect(14, 11, 45, 15, "kuro", 0)
    paint_cabin_window(cv, 16, 12, 28, 15, gleam_x=20, headrest_x=19)
    paint_cabin_window(cv, 31, 12, 44, 15, gleam_x=35, headrest_x=34)
    cv.px(15, 13, "glass", 2)
    cv.px(15, 14, "glass", 1)
    cv.hline(14, 45, 16, "steel", 6)
    cv.hline(18, 42, 16, "white", 6)

    # Aero pearl-white side mirror with LED turn repeater (x=42..45, y=14..16)
    cv.rect(42, 14, 45, 15, "kuro", 0)
    cv.hline(43, 44, 14, "white", 6)
    cv.px(45, 14, "orange", 4)
    cv.px(44, 16, "coolwhite", 3)

    # 5) Sculpted Pearl-White Doors, Rocker Sill, Lamps & Korean Plate (y=16..25, x=3..60)
    for y in range(16, 26):
        for x in range(3, 61):
            if y == 16 and 14 <= x <= 45:
                continue
            if x in (3, 60):
                cv.px(x, y, "coolwhite", 0 if y <= 23 else 1)
            elif y == 16:
                cv.px(x, y, "coolwhite", 5)
            elif y == 17:
                cv.px(x, y, "coolwhite", 4)
            elif y in (18, 19):
                cv.px(x, y, "kawara", 7 if y == 18 else 6)
            elif y == 20:
                cv.px(x, y, "coolwhite", 2)  # Dynamic sculpted character crease shadow
            elif y == 21:
                cv.px(x, y, "coolwhite", 5)  # Character crease catchlight
            elif y == 22:
                cv.px(x, y, "coolwhite", 3)
            elif y == 23:
                cv.px(x, y, "coolwhite", 2)
            elif y == 24:
                cv.px(x, y, "steel", 4 if 19 <= x <= 43 else 3)
            else:
                cv.px(x, y, "kuro", 1)

    # Door shutlines & brushed-silver pull handles
    for sx in (17, 30, 45):
        cv.vline(sx, 17, 23, "coolwhite", 1)
    for hx in (20, 34):
        cv.hline(hx, hx + 2, 18, "white", 6)
        cv.hline(hx, hx + 2, 19, "coolwhite", 2)

    # Left Rear Crimson LED Taillight & Chrome Diffuser
    cv.rect(3, 16, 7, 18, "aka", 2)
    cv.hline(4, 7, 16, "red", 5)
    cv.hline(3, 6, 17, "pink", 4)
    cv.hline(4, 6, 18, "red", 3)
    cv.rect(3, 23, 7, 25, "kuro", 1)
    cv.hline(4, 6, 24, "steel", 5)

    # Right Nose Parametric LED Headlamp, Sport Intake & White Korean Plate Accent
    cv.rect(55, 16, 60, 18, "kuro", 0)
    cv.hline(56, 59, 16, "white", 6)
    cv.px(55, 16, "orange", 4)
    cv.hline(56, 60, 17, "glass", 6)
    cv.hline(57, 59, 18, "glass", 4)
    cv.rect(56, 21, 60, 24, "kuro", 0)
    cv.hline(57, 59, 23, "steel", 4)
    # Crisp white Korean passenger plate corner with blue left hologram accent
    cv.rect(58, 19, 60, 20, "white", 6)
    cv.px(58, 19, "blue", 4)
    cv.px(58, 20, "blue", 3)

    # 6) 8x8 Multi-Spoke Alloy Wheels
    draw_car_wheel(cv, 14)
    draw_car_wheel(cv, 49)
    return cv


# ---------------------------------------------------------------------------
# 2. mc-prop-kr-sedan-black-l.png (64x32, 4x2 car-side, facing LEFT)
# ---------------------------------------------------------------------------

def gen_sedan_black_l(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    cv = Canvas(64, 32, ramps)
    draw_side_ground_shadow(cv, 3, 60)

    # 1) 8px 3/4 Obsidian-Black Executive Roof Top Plane (y=3..10, x=19..50)
    cv.hline(23, 46, 3, "ink", 0)
    cv.px(45, 3, "kuro", 4)  # Shark-fin GPS antenna crown
    cv.px(46, 3, "kuro", 2)

    for y, (lx, rx) in [
        (4, (21, 48)),
        (5, (20, 49)),
        (6, (20, 49)),
        (7, (19, 50)),
        (8, (19, 50)),
        (9, (19, 50)),
    ]:
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                cv.px(x, y, "ink", 0)
            elif y == 4:
                # Specular top-left sky sheen band across obsidian roof
                cv.px(x, y, "ibushi" if x <= 36 else "steel", 5 if x <= 36 else 4)
            elif y == 5:
                cv.px(x, y, "steel" if x <= 33 else "kawara", 4 if x <= 33 else 3)
            elif y in (6, 7):
                cv.px(x, y, "kuro", 3 if x <= 35 else 2)
            elif y == 8:
                cv.px(x, y, "kuro", 2)
            else:
                cv.px(x, y, "kuro", 1)

    # Tinted Executive Sunroof inset on 3/4 obsidian roof (x=25..40, y=5..8)
    cv.frame(25, 5, 40, 8, "ink", 0)
    cv.rect(26, 6, 39, 8, "navy", 0)
    cv.hline(26, 39, 6, "glass", 0)
    for gx, gy, gi in [(28, 6, 4), (29, 6, 3), (27, 7, 3), (28, 7, 2), (35, 6, 3)]:
        cv.px(gx, gy, "glass", gi)

    # Satin-chrome upper window DLO trim (y=10)
    cv.hline(19, 49, 10, "steel", 5)
    cv.hline(21, 41, 10, "steel", 6)

    # 2) Raked 3/4 Front Windshield on Left (x=15..22, y=4..13) & Rear Backlight on Right (x=48..52, y=5..12)
    for y in range(4, 14):
        dy = y - 4
        fx0 = 20 - (dy * 2 // 3)
        fx1 = 22 - (dy // 2)
        cv.px(fx0 - 1, y, "ink" if y <= 10 else "kuro", 0 if y <= 10 else 2)
        for wx in range(fx0, fx1 + 1):
            if y >= 12 and wx <= fx0 + 1:
                cv.px(wx, y, "kuro", 1)
            elif wx == fx0 + 1 and y <= 10:
                cv.px(wx, y, "glass", 6)
            elif (wx + dy) % 3 == 0:
                cv.px(wx, y, "glass", 4)
            else:
                cv.px(wx, y, "glass", 2 if y <= 9 else 1)
        cv.px(fx1 + 1, y, "steel" if y <= 9 else "kuro", 4 if y <= 9 else 3)

    for y in range(5, 13):
        dy = y - 5
        rx0 = 48 + (dy // 3)
        rx1 = 49 + (dy // 2)
        cv.px(rx0 - 1, y, "kuro", 3 if y <= 9 else 2)
        for wx in range(rx0, rx1 + 1):
            cv.px(wx, y, "glass", 2 if y <= 8 else 1)
        cv.px(rx1 + 1, y, "kuro", 1 if y <= 10 else 3)

    # 3) 5px 3/4 Executive Hood (left x=4..18, y=11..15) & 5px 3/4 Trunk (right x=50..59, y=11..15)
    # Left 3/4 Hood top plane with top-left NW specular lighting!
    cv.hline(6, 14, 11, "kuro", 1)
    cv.hline(5, 16, 12, "ibushi", 5)
    cv.hline(6, 13, 12, "steel", 5)
    cv.px(5, 12, "white", 6)           # Far-left quad headlamp top glint
    cv.hline(4, 17, 13, "kawara", 3)
    cv.hline(6, 15, 13, "kuro", 2)     # Sculpted hood valley
    cv.hline(4, 18, 14, "ibushi", 4)   # Power-dome specular ridge
    cv.hline(4, 18, 15, "steel", 4)    # Crisp near fender crown
    cv.px(3, 13, "ink", 0)
    cv.px(3, 14, "ink", 0)
    cv.px(3, 15, "ink", 0)

    # Right 3/4 Trunk top plane (y=11..15, x=50..59)
    cv.hline(52, 57, 11, "kuro", 1)
    cv.hline(51, 58, 12, "ibushi", 4)
    cv.px(58, 12, "red", 4)            # Far-right taillight corner peek
    cv.hline(50, 59, 13, "kuro", 3)
    cv.hline(50, 59, 14, "kuro", 2)
    cv.hline(50, 59, 15, "ibushi", 4)  # Near rear-fender ridge
    cv.px(60, 14, "ink", 0)
    cv.px(60, 15, "ink", 0)

    # 4) Privacy-Tinted Side Cabin Windows + Satin-Chrome Hofmeister Kink (x=19..50, y=11..16)
    cv.rect(19, 11, 49, 15, "ink", 0)
    paint_cabin_window(cv, 20, 12, 32, 15, gleam_x=23, dark_tint=True, headrest_x=28)
    paint_cabin_window(cv, 35, 12, 47, 15, gleam_x=38, dark_tint=True, headrest_x=43)
    cv.px(48, 13, "glass", 2)
    cv.px(48, 14, "steel", 5)
    cv.vline(49, 11, 15, "steel", 5)
    cv.hline(18, 50, 16, "steel", 5)
    cv.hline(21, 43, 16, "steel", 6)

    # Executive side mirror with satin-chrome spear & amber LED (x=18..21, y=14..16)
    cv.rect(18, 14, 21, 15, "ink", 0)
    cv.hline(19, 20, 14, "ibushi", 5)
    cv.px(18, 14, "orange", 4)
    cv.px(20, 16, "kuro", 2)

    # 5) Sculpted Obsidian Doors, Lower Chrome Garnish, Quad LED Lamps & Plate (y=17..25)
    for y in range(17, 26):
        for x in range(3, 61):
            if x in (3, 60):
                cv.px(x, y, "ink", 0)
            elif y == 17:
                cv.px(x, y, "kuro", 3 if x <= 40 else 2)
            elif y == 18:
                cv.px(x, y, "kuro", 2)
            elif y in (19, 20):
                cv.px(x, y, "kuro", 1)
            elif y == 21:
                cv.px(x, y, "kawara", 2 if 18 <= x <= 45 else 1)  # Subtle lower door horizon reflection
            elif y == 22:
                cv.px(x, y, "kuro", 1)
            elif y == 23:
                cv.px(x, y, "steel" if 20 <= x <= 43 else "kuro", 5 if 20 <= x <= 43 else 0)
            else:
                cv.px(x, y, "ink" if y == 25 else "kuro", 0)

    for sx in (18, 33, 46):
        cv.vline(sx, 17, 23, "ink", 0)
    for hx in (27, 40):
        cv.hline(hx, hx + 2, 18, "steel", 6)

    # Left Nose Genesis Twin-Line Quad LED Headlamps, Crest Grille & White Plate Peek
    cv.hline(4, 8, 16, "white", 6)
    cv.px(8, 16, "orange", 4)
    cv.hline(4, 8, 17, "ink", 0)
    cv.hline(4, 8, 18, "glass", 6)
    cv.px(5, 18, "white", 6)
    cv.vline(3, 17, 22, "steel", 4)
    cv.px(4, 19, "steel", 5)
    cv.rect(3, 20, 4, 21, "white", 6)
    cv.px(3, 21, "blue", 4)

    # Right Rear Twin-Line Crimson LED Taillights & Chrome Exhaust Tip
    cv.hline(55, 60, 16, "red", 5)
    cv.hline(56, 60, 17, "aka", 1)
    cv.hline(55, 60, 18, "red", 4)
    cv.px(56, 16, "pink", 4)
    cv.hline(56, 59, 24, "steel", 5)

    # 6) Luxury Turbine Alloy Wheels
    draw_car_wheel(cv, 13, luxury=True)
    draw_car_wheel(cv, 49, luxury=True)
    return cv


# ---------------------------------------------------------------------------
# 3. mc-prop-kr-taxi-orange-r.png (64x32, 4x2 car-side, facing RIGHT)
# ---------------------------------------------------------------------------

def gen_taxi_orange_r(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    cv = Canvas(64, 32, ramps)
    draw_side_ground_shadow(cv, 3, 60)

    # 1) 8px 3/4 Seoul Orange/Amber Taxi Roof Top Plane (y=4..11, x=13..44)
    cv.hline(17, 39, 4, "orange", 0)
    cv.px(16, 4, "rooftile", 2)
    cv.px(40, 4, "rooftile", 2)

    for y, (lx, rx) in [
        (5, (15, 41)),
        (6, (14, 42)),
        (7, (14, 42)),
        (8, (13, 43)),
        (9, (13, 43)),
        (10, (12, 44)),
        (11, (12, 44)),
    ]:
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                cv.px(x, y, "orange", 1 if y <= 8 else 2)
            elif y == 5:
                cv.px(x, y, "yellow" if x <= 32 else "orange", 5)
            elif y == 6:
                cv.px(x, y, "orange", 5 if x <= 35 else 4)
            elif y in (7, 8):
                cv.px(x, y, "orange", 4)
            elif y == 9:
                cv.px(x, y, "rooftile", 5 if x <= 34 else 4)
            elif y == 10:
                cv.px(x, y, "orange", 3)  # Roof drip groove
            else:
                cv.px(x, y, "orange", 5)  # Near roof cant-rail highlight (y=11)

    # 3D Illuminated '택시' Roof Cap Lantern (y=1..5, x=23..35) + Roof Cast Shadow (y=6)
    cv.hline(25, 36, 6, "rooftile", 3)    # Cast shadow on 3/4 orange roof
    cv.hline(25, 33, 1, "steel", 4)       # Top cap crest
    cv.hline(24, 34, 2, "cream", 6)       # Sunlit 3/4 top face of lantern
    cv.px(24, 2, "blue", 4)
    cv.px(34, 2, "blue", 3)
    cv.rect(23, 3, 35, 4, "cream", 6)     # Lit warm-cream sign face
    cv.hline(24, 34, 4, "yellow", 5)
    # Blue end-caps & crisp pixel Korean '택시' strokes (symmetrical, zero ASCII)
    cv.vline(23, 3, 4, "blue", 4)
    cv.vline(24, 3, 4, "blue", 3)
    cv.vline(34, 3, 4, "blue", 3)
    cv.vline(35, 3, 4, "blue", 2)
    for gx in (26, 27, 30, 31):
        cv.px(gx, 3, "navy", 2)
    cv.px(26, 4, "blue", 3)
    cv.px(31, 4, "blue", 3)
    cv.hline(24, 34, 5, "kuro", 0)        # Dark mounting pad on roof

    # 2) Sloped 3/4 Rear Glass (x=10..14, y=6..12) & Raked 3/4 Front Windshield (x=41..49, y=5..14)
    for y in range(6, 13):
        dy = y - 6
        rx0 = 13 - (dy // 2)
        cv.px(rx0 - 1, y, "orange", 0)
        cv.px(rx0, y, "glass", 2 if y <= 9 else 1)
        cv.px(rx0 + 1, y, "orange", 4)

    for y in range(5, 15):
        dy = y - 5
        fx0 = 41 + (dy // 2)
        fx1 = 43 + (dy * 3 // 4)
        cv.px(fx0 - 1, y, "orange", 5 if y <= 10 else 4)
        for wx in range(fx0, fx1 + 1):
            if y >= 13:
                cv.px(wx, y, "kuro", 1)
            elif wx == fx0 + 1 and y <= 10:
                cv.px(wx, y, "glass", 6)
            else:
                cv.px(wx, y, "glass", 2 if y <= 9 else 1)
        cv.px(fx1 + 1, y, "kuro", 0)
    # Glowing green '빈차' vacant indicator inside lower passenger windshield!
    cv.px(45, 12, "foliage", 6)
    cv.px(46, 12, "foliage", 5)

    # 3) 5px 3/4 Orange Trunk Top Plane (x=4..13, y=11..15) & 5px 3/4 Orange Hood Top Plane (x=46..59, y=11..15)
    cv.hline(6, 12, 11, "orange", 0)
    cv.hline(5, 12, 12, "yellow", 5)
    cv.px(4, 12, "red", 4)
    cv.hline(4, 12, 13, "orange", 4)
    cv.hline(4, 13, 14, "rooftile", 5)
    cv.hline(4, 13, 15, "orange", 5)
    cv.px(3, 14, "orange", 0)
    cv.px(3, 15, "orange", 0)

    cv.hline(47, 56, 11, "orange", 0)
    cv.hline(47, 58, 12, "yellow", 5)
    cv.px(57, 12, "glass", 6)
    cv.px(58, 12, "orange", 1)
    cv.hline(47, 59, 13, "orange", 4)
    cv.hline(49, 56, 13, "rooftile", 4)  # Sculpted hood power crease
    cv.hline(46, 59, 14, "orange", 4)
    cv.hline(49, 57, 14, "orange", 5)
    cv.hline(46, 59, 15, "orange", 5)
    cv.px(59, 13, "orange", 1)
    cv.px(60, 14, "orange", 0)
    cv.px(60, 15, "orange", 0)

    # 4) Cabin Side Windows (x=14..45, y=12..16) + Orange Side Mirror
    cv.rect(14, 12, 45, 16, "kuro", 0)
    paint_cabin_window(cv, 16, 13, 28, 16, gleam_x=19, headrest_x=20)
    paint_cabin_window(cv, 31, 13, 44, 16, gleam_x=34, headrest_x=35)
    cv.px(15, 14, "glass", 2)
    cv.px(15, 15, "glass", 1)

    cv.rect(42, 15, 45, 16, "kuro", 0)
    cv.hline(43, 44, 15, "orange", 5)
    cv.px(45, 15, "yellow", 5)

    # 5) Seoul Orange Taxi Doors, Municipal Medallion & Yellow Commercial Plate (y=17..25)
    for y in range(17, 26):
        for x in range(3, 61):
            if x in (3, 60):
                cv.px(x, y, "orange", 0)
            elif y == 17:
                cv.px(x, y, "orange", 5 if 12 <= x <= 55 else 4)
            elif y == 18:
                cv.px(x, y, "orange", 3)
            elif y == 19:
                cv.px(x, y, "rooftile", 4)
            elif y == 20:
                cv.px(x, y, "cream" if 18 <= x <= 44 else "orange", 6 if 18 <= x <= 44 else 3)
            elif y in (21, 22):
                cv.px(x, y, "orange", 2 if y == 21 else 3)
            elif y == 23:
                cv.px(x, y, "orange", 2)
            elif y == 24:
                cv.px(x, y, "orange", 1)
            else:
                cv.px(x, y, "kuro", 1)

    # Seoul municipal taxi door badge (x=28..31, y=19..21)
    cv.rect(28, 19, 31, 21, "cream", 6)
    cv.rect(29, 20, 30, 20, "blue", 3)

    for sx in (17, 45):
        cv.vline(sx, 17, 23, "orange", 1)
    cv.vline(30, 17, 18, "orange", 1)
    cv.vline(30, 22, 23, "orange", 1)
    for hx in (20, 34):
        cv.hline(hx, hx + 2, 18, "steel", 5)

    # Left Taillight + Rear Yellow Commercial Plate Peek
    cv.rect(3, 16, 7, 18, "red", 4)
    cv.hline(4, 6, 16, "red", 5)
    cv.px(3, 19, "yellow", 5)
    cv.px(4, 19, "yellow", 4)
    cv.rect(3, 23, 6, 25, "kuro", 1)

    # Right Nose LED Headlamp + Yellow Commercial Taxi License Plate Accent
    cv.rect(55, 16, 60, 18, "kuro", 0)
    cv.hline(56, 59, 16, "white", 6)
    cv.hline(56, 60, 17, "glass", 6)
    cv.px(55, 17, "yellow", 5)
    cv.rect(57, 21, 60, 24, "kuro", 0)
    cv.rect(58, 19, 60, 20, "yellow", 5)
    cv.px(58, 20, "yellow", 4)
    cv.px(60, 20, "kuro", 1)

    draw_car_wheel(cv, 14)
    draw_car_wheel(cv, 49)
    return cv


# ---------------------------------------------------------------------------
# 4. mc-prop-kr-suv-navy-l.png (64x32, 4x2 car-side, facing LEFT)
# ---------------------------------------------------------------------------

def gen_suv_navy_l(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    cv = Canvas(64, 32, ramps)
    draw_side_ground_shadow(cv, 2, 61)

    # 1) 9px 3/4 Deep-Navy SUV Roof Top Plane (y=3..11, x=18..60) + Silver Roof Rails + Sunroof
    cv.hline(22, 59, 3, "navy", 0)
    # Far raised anodized silver roof rail along y=3..4 (x=24..56)
    cv.hline(24, 56, 3, "steel", 5)
    for rx in (25, 40, 55):
        cv.px(rx, 4, "kuro", 1)

    for y in range(4, 12):
        lx = 21 - ((y - 4) // 2)
        rx = 60
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                cv.px(x, y, "navy", 0 if y <= 7 else 1)
            elif y == 4:
                cv.px(x, y, "blue", 5 if x <= 44 else 4)
            elif y in (5, 6):
                cv.px(x, y, "blue", 4 if x <= 40 else 3)
            elif y in (7, 8):
                cv.px(x, y, "navy", 4)
            elif y == 9:
                cv.px(x, y, "navy", 3)
            elif y == 10:
                cv.px(x, y, "navy", 4)
            else:
                # Near roof cant-rail highlight (y=11)
                cv.px(x, y, "blue", 5 if x <= 50 else 4)

    # Rear roof aerodynamic spoiler wing on right hatch (x=58..61, y=4..6)
    cv.hline(58, 61, 4, "blue", 4)
    cv.hline(59, 61, 5, "navy", 2)
    cv.px(61, 5, "red", 5)  # High-mount LED brake tip

    # Wide Dark Panoramic Sunroof inset on 3/4 SUV roof (x=25..47, y=5..8)
    cv.frame(25, 5, 47, 8, "ink", 0)
    cv.rect(26, 6, 46, 8, "navy", 0)
    cv.hline(26, 46, 6, "glass", 0)
    cv.vline(36, 5, 8, "kuro", 1)
    for gx, gy, gi in [(28, 6, 5), (29, 6, 4), (27, 7, 4), (28, 7, 3), (39, 6, 4), (38, 7, 3)]:
        cv.px(gx, gy, "glass", gi)

    # Near raised anodized silver roof rail mounted on roof (x=22..56, y=9..10)
    cv.hline(22, 56, 9, "steel", 6)
    cv.hline(23, 46, 9, "coolwhite", 5)
    for rx in (23, 39, 55):
        cv.px(rx, 9, "steel", 4)
        cv.px(rx, 10, "kuro", 1)

    # 2) Raked 3/4 Front SUV Windshield on Left (x=14..21, y=4..14)
    for y in range(4, 15):
        dy = y - 4
        fx0 = 20 - (dy * 2 // 3)
        fx1 = 22 - (dy // 2)
        cv.px(fx0 - 1, y, "navy", 0)
        for wx in range(fx0, fx1 + 1):
            if y >= 13:
                cv.px(wx, y, "kuro", 1)
            elif wx == fx0 + 1 and y <= 10:
                cv.px(wx, y, "glass", 6)
            else:
                cv.px(wx, y, "glass", 2 if y <= 9 else 1)
        cv.px(fx1 + 1, y, "blue", 4 if y >= 8 else 3)

    # 3) 5px 3/4 Muscular Clamshell Navy Hood Top Plane (left x=3..17, y=11..15)
    cv.hline(5, 16, 11, "navy", 0)
    cv.hline(4, 16, 12, "blue", 5)
    cv.px(4, 12, "white", 6)          # Far-left DRL crown peek
    cv.hline(3, 17, 13, "blue", 4)
    cv.hline(5, 15, 13, "tile", 5)    # Metallic cobalt sky sheen along power dome
    cv.hline(3, 17, 14, "navy", 4)
    cv.hline(3, 17, 15, "blue", 5)    # Crisp near clamshell hood edge
    cv.px(2, 13, "navy", 0)
    cv.px(2, 14, "navy", 0)
    cv.px(2, 15, "navy", 0)

    # 4) Tall 3-Bay Privacy-Tinted SUV Greenhouse + Signature Silver C-Pillar Fin (y=12..16)
    cv.rect(18, 12, 60, 16, "ink", 0)
    paint_cabin_window(cv, 19, 12, 30, 16, gleam_x=22, dark_tint=True, headrest_x=27)
    paint_cabin_window(cv, 33, 12, 43, 16, gleam_x=36, dark_tint=True, headrest_x=40)
    paint_cabin_window(cv, 47, 12, 56, 16, gleam_x=50, dark_tint=True)
    cv.vline(44, 12, 16, "white", 6)
    cv.vline(45, 12, 16, "steel", 4)
    # Rear wrap-around tailgate glass (x=58..60, y=7..16)
    cv.rect(58, 7, 59, 15, "glass", 1)
    cv.vline(60, 7, 15, "kuro", 0)

    # Muscular navy side mirror (x=18..21, y=15..16)
    cv.rect(18, 15, 21, 16, "navy", 3)
    cv.hline(18, 20, 15, "blue", 5)
    cv.px(18, 16, "orange", 4)

    # 5) Deep-Navy SUV Body, Rugged Lower Cladding & Brushed Silver Skid Plates (y=17..25)
    for y in range(17, 26):
        for x in range(2, 62):
            if x in (2, 61):
                cv.px(x, y, "navy" if y <= 22 else "kuro", 0)
            elif y == 17:
                cv.px(x, y, "blue", 4 if x <= 46 else 3)
            elif y in (18, 19):
                cv.px(x, y, "navy", 3)
            elif y == 20:
                cv.px(x, y, "navy", 2)
            elif y == 21:
                cv.px(x, y, "blue", 3 if 20 <= x <= 42 else 2)
            elif y == 22:
                cv.px(x, y, "navy", 1)
            elif y in (23, 24):
                cv.px(x, y, "asphalt", 1)
            else:
                cv.px(x, y, "asphalt", 0)

    # Brushed silver rocker garnish & front/rear skid plates
    cv.hline(20, 42, 24, "steel", 5)
    cv.rect(3, 24, 7, 25, "steel", 5)
    cv.rect(56, 24, 60, 25, "steel", 5)

    for sx in (18, 32, 45):
        cv.vline(sx, 17, 22, "navy", 1)
    for hx in (27, 40):
        cv.hline(hx, hx + 2, 18, "steel", 6)

    # Left Nose Boomerang LED DRL + Projector Pod + White Plate Corner
    cv.hline(3, 7, 16, "white", 6)
    cv.rect(4, 17, 6, 19, "glass", 5)
    cv.px(4, 18, "white", 6)
    cv.vline(2, 17, 22, "kuro", 0)
    cv.rect(2, 20, 3, 21, "white", 6)
    cv.px(2, 21, "blue", 4)

    # Right Vertical Crimson SUV Taillights
    cv.rect(58, 16, 61, 20, "red", 4)
    cv.vline(59, 16, 19, "red", 5)
    cv.px(60, 17, "pink", 4)
    cv.px(60, 19, "orange", 4)

    # 6) Squared Rugged Cladding SUV Wheels
    draw_car_wheel(cv, 13, suv=True)
    draw_car_wheel(cv, 49, suv=True)
    return cv


# ---------------------------------------------------------------------------
# 5. mc-prop-kr-bongo-white-l.png (80x32, 5x2 truck-side, facing LEFT)
# ---------------------------------------------------------------------------

def gen_bongo_white_l(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    cv = Canvas(80, 32, ramps)
    draw_side_ground_shadow(cv, 3, 77)

    # 1) 10px 3/4 White Refrigerated Box Roof Top Plane (y=2..11, x=27..76) + Transverse Structural Ribs
    for y in range(2, 12):
        for x in range(27, 77):
            if y == 2 and x in (27, 76):
                continue
            if y == 2:
                cv.px(x, y, "steel", 3 if 29 <= x <= 74 else 5)
            elif x in (27, 76):
                cv.px(x, y, "steel", 5 if y in (3, 11) else 4)
            elif y == 11:
                # Near anodized aluminum cant-rail extrusion
                cv.px(x, y, "steel" if x % 8 == 0 else "white", 5 if x % 8 == 0 else 6)
            elif (x - 27) in (7, 15, 23, 31, 39, 46):
                # Transverse structural ribs across 3/4 reefer roof plane!
                cv.px(x, y, "coolwhite", 2 if y >= 6 else 3)
            elif (x - 27) in (8, 16, 24, 32, 40, 47):
                cv.px(x, y, "white", 6 if y <= 8 else 5)
            elif y in (3, 4):
                cv.px(x, y, "white", 6 if x <= 62 else 5)
            elif y in (5, 6, 7):
                cv.px(x, y, "coolwhite", 5)
            elif y in (8, 9):
                cv.px(x, y, "coolwhite", 4)
            else:
                cv.px(x, y, "coolwhite", 3)

    # Corner clearance LEDs on roof cant-rail
    cv.px(28, 11, "orange", 4)
    cv.px(75, 11, "red", 5)

    # 2) Insulated Reefer Box Side Wall (y=12..23, x=27..76) + Cold-Chain Snowflake & Wave Stripe
    cv.hline(28, 75, 12, "coolwhite", 2)  # Crisp 1px under-rail shadow separating 3/4 roof from side!
    for y in range(13, 23):
        for x in range(28, 73):
            if (x - 28) % 9 == 0:
                cv.px(x, y, "coolwhite", 3)  # Insulated vertical panel seam
            elif y <= 19:
                cv.px(x, y, "coolwhite", 5 if x <= 55 else 4)
            else:
                cv.px(x, y, "coolwhite", 3 if y == 22 else 4)
    cv.hline(27, 76, 23, "steel", 4)      # Aluminum bottom rub-rail
    cv.vline(27, 3, 23, "steel", 5)       # Front aluminum corner post
    cv.vline(26, 9, 23, "kuro", 0)        # Cab-to-box shadow gap

    # Curbside insulated reefer door (x=30..39, y=13..22) with stainless cam-lock rod
    cv.frame(30, 13, 39, 22, "steel", 3)
    cv.vline(37, 13, 22, "steel", 5)
    cv.hline(35, 37, 18, "kuro", 1)

    # Blue Cold-Chain Snowflake Emblem (x=43..49, y=14..20) + Flowing Wave Stripe (x=51..71, y=15..19)
    cv.rect(43, 14, 49, 20, "blue", 3)
    cv.frame(43, 14, 49, 20, "blue", 2)
    cv.hline(44, 48, 17, "white", 6)
    cv.vline(46, 15, 19, "white", 6)
    for sx, sy in [(44, 15), (48, 15), (44, 19), (48, 19), (45, 16), (47, 16), (45, 18), (47, 18)]:
        cv.px(sx, sy, "glass", 6)

    for x in range(51, 72):
        wave = 1 if ((x - 51) // 5) % 2 == 1 else 0
        cv.px(x, 15 + wave, "blue", 4)
        cv.px(x, 16 + wave, "blue", 3)
        cv.px(x, 17 + wave, "teal", 4)
        cv.px(x, 18 + wave, "glass", 5)

    # Rear Stainless Door Frame & Vertical Cam-Lock Rods (x=73..76, y=3..23)
    cv.vline(73, 12, 22, "steel", 4)
    cv.vline(74, 3, 23, "steel", 6)
    cv.vline(75, 3, 23, "coolwhite", 3)
    cv.vline(76, 4, 23, "coolwhite", 1)
    for ly in (14, 18, 21):
        cv.px(73, ly, "kuro", 1)

    # 3) Front Nose-Mounted Thermo-King Cooling Unit (x=19..26, y=3..9) Above 3/4 Cab Roof!
    cv.hline(21, 26, 3, "steel", 3)
    cv.hline(20, 26, 4, "white", 6)       # 3/4 top surface of Thermo-King pod
    cv.hline(19, 26, 5, "coolwhite", 5)
    cv.rect(19, 6, 26, 8, "coolwhite", 4)
    cv.hline(19, 26, 9, "kuro", 1)        # Shadow onto cab roof
    cv.rect(20, 6, 23, 8, "kuro", 0)      # Condenser louver grille
    cv.px(21, 6, "blue", 4)               # Thermo-King blue/teal badge
    cv.px(22, 7, "teal", 5)
    cv.px(25, 7, "steel", 3)

    # 4) Left-Facing 3/4 Bongo Cab Roof (y=6..12, x=9..25) + Windshield + Snub Nose (x=3..25)
    cv.hline(12, 18, 6, "coolwhite", 1)
    for y in range(7, 13):
        lx = 11 - ((y - 7) // 2)
        rx = 25 if y >= 10 else 18
        for x in range(lx, rx + 1):
            if x == lx:
                cv.px(x, y, "coolwhite", 1)
            elif y == 7:
                cv.px(x, y, "white", 6)
            elif y == 12:
                cv.px(x, y, "white", 6)   # Near cab roof drip rail
            elif y in (9, 11) and 12 <= x <= 23:
                cv.px(x, y, "coolwhite", 3)  # Stamped cab roof rib
            else:
                cv.px(x, y, "coolwhite", 5 if x <= 19 else 4)

    # Raked 3/4 COE front windshield (x=4..11, y=7..16) + snub 3/4 hood lip (x=3..8, y=12..16)
    for y in range(7, 16):
        dy = y - 7
        fx0 = max(5, 10 - (dy * 2 // 3))
        fx1 = 12 - (dy // 2)
        cv.px(fx0 - 1, y, "kuro", 0)
        for wx in range(fx0, fx1 + 1):
            cv.px(wx, y, "glass", 6 if (wx == fx0 + 1 and y <= 12) else 2)

    # Snub 3/4 front cowl/hood top plane on left (x=3..8, y=12..16)
    cv.hline(5, 8, 12, "coolwhite", 1)
    cv.hline(4, 8, 13, "white", 6)
    cv.hline(4, 9, 14, "coolwhite", 5)
    cv.hline(3, 9, 15, "white", 6)

    # Cab door & signature dipped Bongo side window (x=9..25, y=13..17)
    cv.rect(9, 13, 25, 17, "coolwhite", 4)
    cv.rect(11, 13, 23, 17, "kuro", 0)
    paint_cabin_window(cv, 12, 14, 22, 16, gleam_x=15)
    cv.rect(11, 15, 14, 17, "glass", 1)
    cv.px(12, 16, "glass", 5)
    # Gantried black commercial mirror (x=8..10, y=13..16)
    cv.rect(8, 13, 10, 16, "kuro", 0)
    cv.vline(9, 14, 15, "kuro", 2)

    # Lower Cab Body, Stacked Headlamp, Commercial Plate & Underrun Chassis
    cv.hline(4, 25, 18, "white", 6)
    cv.rect(4, 19, 25, 22, "coolwhite", 4)
    cv.rect(4, 23, 25, 25, "coolwhite", 2)
    cv.vline(3, 16, 22, "coolwhite", 0)
    cv.vline(10, 18, 24, "coolwhite", 2)
    cv.hline(20, 22, 19, "kuro", 1)
    cv.hline(9, 10, 20, "orange", 4)

    cv.rect(3, 16, 5, 16, "orange", 4)
    cv.rect(3, 17, 5, 20, "white", 6)
    cv.px(4, 19, "glass", 5)
    cv.rect(3, 22, 7, 25, "kuro", 0)
    cv.px(5, 23, "yellow", 4)
    cv.rect(3, 23, 4, 24, "yellow", 5)    # Commercial yellow plate peek

    # Underbody stainless fuel tank, yellow wheel chock, side guard & rear tail-lamps
    cv.hline(28, 76, 24, "kuro", 1)
    cv.rect(36, 24, 47, 26, "steel", 4)
    cv.hline(36, 47, 24, "steel", 5)
    cv.hline(29, 35, 24, "steel", 4)
    cv.rect(30, 24, 32, 25, "yellow", 4)
    cv.px(31, 24, "yellow", 5)
    cv.rect(73, 24, 76, 25, "kuro", 1)
    cv.px(75, 24, "orange", 4)
    cv.px(76, 24, "red", 5)

    draw_heavy_wheel(cv, 16, dual_rear=False)
    draw_heavy_wheel(cv, 59, dual_rear=True)
    return cv


# ---------------------------------------------------------------------------
# 6. mc-prop-kr-city-bus-r.png (96x32, 6x2 bus-side, facing RIGHT)
# ---------------------------------------------------------------------------

def _draw_bus_hvac_pod_r(cv: Canvas, x0: int, x1: int) -> None:
    """Sculpted 3-louver 3/4 rooftop HVAC pod (y=2..8) matching wm_unified_buses_4dir.py."""
    cv.rect(x0 + 1, 3, x1 + 1, 8, "coolwhite", 2)  # SE roof drop shadow
    cv.frame(x0, 2, x1, 7, "steel", 2)
    cv.hline(x0 + 1, x1 - 1, 2, "white", 6)
    cv.rect(x0 + 1, 3, x1 - 1, 5, "coolwhite", 5)
    # 3 recessed top condenser fan louver grilles visible in 3/4 view!
    step = (x1 - x0 - 3) // 3
    for k in range(3):
        fx = x0 + 2 + k * step
        cv.rect(fx, 3, fx + 3, 5, "navy", 1)
        cv.hline(fx, fx + 2, 4, "steel", 4)
        cv.px(fx + 1, 5, "kuro", 0)
    # South bevel with trunk-blue fleet stripe (y=6)
    cv.hline(x0 + 1, x1 - 1, 6, "blue", 4)


def _draw_bus_hatch(cv: Canvas, x0: int) -> None:
    """7x4 3/4 rooftop emergency escape hatch (y=5..8)."""
    cv.rect(x0 + 1, 6, x0 + 7, 9, "coolwhite", 2)
    cv.frame(x0, 5, x0 + 6, 8, "steel", 3)
    cv.rect(x0 + 1, 6, x0 + 5, 7, "coolwhite", 5)
    cv.hline(x0 + 1, x0 + 5, 6, "white", 6)
    cv.hline(x0 + 2, x0 + 4, 7, "steel", 4)


def gen_city_bus_r(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    cv = Canvas(96, 32, ramps)
    draw_side_ground_shadow(cv, 2, 93)

    # 1) 10px 3/4 Trunk-Blue City Bus Roof Top Plane (y=2..11, x=3..92)
    for y in range(3, 12):
        lx = 5 if y in (3, 4) else (4 if y == 5 else 3)
        rx = 89 if y in (3, 4) else (91 if y == 5 else 92)
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 3:
                cv.px(x, y, "navy" if y <= 5 else "kuro", 0)
            elif y == 4:
                # Far trunk-blue roof cant-rail border
                cv.px(x, y, "blue", 4)
            elif y == 5:
                cv.px(x, y, "white", 6 if x <= 84 else 5)
            elif y in (6, 7):
                cv.px(x, y, "coolwhite", 5)
            elif y == 8:
                cv.px(x, y, "coolwhite", 4 if (x % 16 != 0) else 3)
            elif y == 9:
                cv.px(x, y, "coolwhite", 3)
            elif y == 10:
                # Near trunk-blue roof cant-rail border
                cv.px(x, y, "blue", 5 if x <= 80 else 4)
            else:
                # Crisp white/silver upper window brow (y=11)
                cv.px(x, y, "white", 6 if x <= 85 else 5)

    # 2 Sculpted 3-Louver Rooftop HVAC Pods + 2 Escape Hatches on 3/4 Roof!
    _draw_bus_hatch(cv, 10)
    _draw_bus_hvac_pod_r(cv, 20, 39)
    _draw_bus_hatch(cv, 43)
    _draw_bus_hvac_pod_r(cv, 54, 73)

    # Front Destination LED Route Header on Upper-Right Brow (x=87..92, y=9..11)
    cv.rect(87, 9, 92, 11, "kuro", 0)
    cv.px(88, 10, "orange", 5)
    cv.px(90, 10, "yellow", 5)
    cv.px(91, 10, "teal", 4)

    # 2) Panoramic Flush Window Band (y=12..18, x=2..93)
    cv.rect(3, 12, 92, 18, "kuro", 0)
    cv.vline(2, 6, 18, "blue", 2)  # Rear corner C-pillar

    window_bays = [
        (5, 15, 7, 10),
        (17, 28, 20, 23),
        (30, 42, 33, 36),
        (56, 65, 58, 61),
        (67, 76, 70, None),
    ]
    for wx0, wx1, gx, hx in window_bays:
        paint_cabin_window(cv, wx0, 13, wx1, 17, gleam_x=gx, dark_tint=True, headrest_x=hx)

    # Side Amber LED Route Sign inside side window bay (x=67..75, y=13..15)
    cv.rect(67, 13, 75, 15, "kuro", 0)
    for dx, rmp in [(68, "yellow"), (70, "yellow"), (71, "orange"), (73, "yellow"), (74, "orange")]:
        cv.px(dx, 14, rmp, 5 if rmp == "yellow" else 4)

    # Angled 3/4 Front Transit Windshield on Right (x=87..93, y=12..19) + Gantried Horn Mirror
    for y in range(12, 20):
        rx = 92 if y <= 14 else 93
        for wx in range(87, rx + 1):
            cv.px(wx, y, "glass", 6 if (wx + y - 12 in (90, 91)) else 2)
        cv.px(rx, y, "kuro", 0)
    cv.hline(92, 94, 11, "white", 6)
    cv.rect(94, 12, 95, 15, "kuro", 0)
    cv.vline(94, 13, 14, "blue", 4)

    # 3) Seoul Deep-Cobalt Trunk Bus Lower Body Livery (y=19..26, x=2..93)
    cv.hline(3, 92, 19, "white", 6)       # Crisp Seoul trunk-bus white beltline
    cv.hline(3, 92, 20, "blue", 5)
    cv.hline(3, 92, 21, "blue", 4)
    cv.rect(3, 22, 92, 24, "blue", 3)
    cv.hline(3, 92, 25, "navy", 2)
    cv.hline(4, 91, 26, "navy", 1)
    cv.vline(2, 19, 25, "navy", 0)
    cv.vline(93, 19, 25, "navy", 0)

    # Rear engine cooling louvers & side amber marker reflectors
    for ly in (21, 23, 25):
        cv.hline(6, 14, ly, "navy", 1)
    for mx in (16, 40, 62, 76):
        cv.px(mx, 23, "orange", 4)

    # 4) Two Full-Height Glass Transit Doors (center x=44..54, front x=78..86)
    for dx0, dx1 in [(44, 54), (78, 86)]:
        cv.rect(dx0, 12, dx1, 25, "kuro", 0)
        mid = (dx0 + dx1) // 2
        paint_cabin_window(cv, dx0 + 1, 13, mid - 1, 23, gleam_x=dx0 + 2)
        paint_cabin_window(cv, mid + 1, 13, dx1 - 1, 23, gleam_x=mid + 2)
        cv.hline(dx0 + 1, mid - 1, 19, "yellow", 4)
        cv.hline(mid + 1, dx1 - 1, 19, "yellow", 4)
        cv.hline(dx0 + 1, dx1 - 1, 24, "steel", 4)
        cv.hline(dx0, dx1, 25, "kuro", 1)

    # Rear Vertical LED Taillights & Front Projector Headlamps + Commercial Yellow Plate
    cv.vline(2, 19, 22, "red", 5)
    cv.vline(3, 19, 21, "red", 4)
    cv.px(3, 22, "orange", 4)
    cv.px(3, 23, "white", 6)

    cv.rect(89, 21, 92, 22, "white", 6)
    cv.px(89, 21, "orange", 4)
    cv.px(92, 22, "glass", 6)
    cv.rect(91, 23, 93, 24, "yellow", 5)
    cv.px(90, 24, "yellow", 4)

    draw_heavy_wheel(cv, 23, dual_rear=True)
    draw_heavy_wheel(cv, 69, dual_rear=False)
    return cv


# ---------------------------------------------------------------------------
# 7-8. Vertical Nose Cars (32x48, 2x3 car-nose) — wh_vqa_vehicles_nose Craft!
# ---------------------------------------------------------------------------

def _draw_nose_shadow_2step(cv: Canvas, x_left: int, x_right_body: int, y_top: int, y_bot: int) -> None:
    """Canonical 2-step opaque asphalt right & bottom cast shadow."""
    sx0 = x_right_body + 1
    sx1 = x_right_body + 2
    for y in range(y_top, y_bot + 1):
        cv.px(sx0, y, "asphalt", 0)
        if y >= y_top + 2:
            cv.px(sx1, y, "asphalt", 1)
    cv.hline(x_left + 2, sx0, y_bot, "asphalt", 0)
    cv.hline(x_left + 3, sx1, y_bot + 1, "asphalt", 1)


def gen_sedan_gray_nose(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    """32x48 (2x3) Titanium-Gray Korean Sedan Nose with sunroof, diagonal dome & LEDs."""
    cv = Canvas(32, 48, ramps)
    _draw_nose_shadow_2step(cv, x_left=3, x_right_body=28, y_top=10, y_bot=45)

    # 1) Rear Trunk Crown + Rear Backlight Sliver + Shark-Fin Antenna (y=5..8, x=5..26)
    cv.hline(7, 24, 5, "kawara", 1)
    cv.hline(6, 25, 6, "kawara", 5)
    cv.px(6, 6, "red", 4)
    cv.px(25, 6, "aka", 2)
    cv.rect(5, 7, 26, 8, "kuro", 1)
    cv.rect(7, 7, 24, 8, "glass", 1)
    cv.hline(9, 13, 7, "glass", 3)
    cv.vline(15, 6, 8, "steel", 6)
    cv.vline(16, 6, 8, "kawara", 2)

    # 2) 3/4 Gunmetal/Titanium-Gray Roof Plane (y=9..18, x=4..27) + Satin Chrome Trim + Sunroof
    for y in range(9, 19):
        dy = y - 9
        cv.px(4, y, "kawara", 0)
        cv.px(5, y, "glass", 2)        # Left side-window flank sliver
        cv.px(6, y, "steel", 6 if y <= 15 else 5)  # Satin-chrome roof rail trim
        cv.px(25, y, "steel", 3)
        cv.px(26, y, "glass", 1)       # Right side-window flank sliver
        cv.px(27, y, "kuro", 0)
        for x in range(7, 25):
            if y == 9:
                cv.px(x, y, "kawara", 5 if x < 18 else 3)
            elif y == 18:
                cv.px(x, y, "coolwhite" if x < 17 else "kawara", 5)
            elif 9 <= x <= 22 and 11 <= y <= 15:
                # Sleek recessed tinted sunroof with diagonal sky glint
                if x in (9, 22) or y in (11, 15):
                    cv.px(x, y, "ink", 0)
                elif (x - 10) + (y - 12) in (2, 3):
                    cv.px(x, y, "glass", 4 if (x - 10) + (y - 12) == 2 else 3)
                else:
                    cv.px(x, y, "glass" if y <= 13 else "navy", 0)
            else:
                # Smooth diagonal NW-to-SE metallic gunmetal-gray sheen
                shade = x + dy // 2
                if shade <= 15:
                    cv.px(x, y, "kawara", 5)
                elif shade <= 20:
                    cv.px(x, y, "kawara", 4)
                elif shade <= 24:
                    cv.px(x, y, "ibushi", 4)
                else:
                    cv.px(x, y, "ibushi", 3)

    # 3) Sloped Panoramic Windshield (y=19..27, x=4..27) + Side Mirrors
    for y in range(19, 28):
        dy = y - 19
        for x in range(4, 28):
            if x == 4:
                cv.px(x, y, "kawara", 4 if y >= 22 else 3)
            elif x == 27:
                cv.px(x, y, "kuro", 0)
            elif x == 26:
                cv.px(x, y, "ibushi", 2)
            elif x == 5 or y == 19:
                cv.px(x, y, "ink", 0)
            elif y == 27:
                cv.px(x, y, "kuro", 3 if x in (8, 9, 10, 18, 19, 20) else 0)
            else:
                diag = (x - 6) + dy
                if y == 20 and 15 <= x <= 16:
                    cv.px(x, y, "kuro", 2)  # ADAS camera housing
                elif y >= 24 and 18 <= x <= 23:
                    cv.px(x, y, "kawara" if (y == 24 and 19 <= x <= 22) else "navy", 3 if y == 24 else 0)
                elif diag in (3, 4, 5):
                    cv.px(x, y, "glass", 6 if diag == 4 else 5)
                elif diag in (10, 11):
                    cv.px(x, y, "glass", 5 if diag == 10 else 4)
                else:
                    cv.px(x, y, "glass", 2 if y <= 22 else 1)

    # Body-colored aero side mirrors with LED repeaters (x=1..3 & x=28..30, y=23..25)
    cv.rect(1, 23, 3, 25, "kawara", 4)
    cv.hline(1, 3, 23, "steel", 5)
    cv.px(1, 24, "orange", 4)
    cv.hline(2, 4, 25, "kuro", 0)
    cv.rect(28, 23, 30, 25, "ibushi", 2)
    cv.px(30, 24, "orange", 4)
    cv.hline(27, 29, 25, "kuro", 0)

    # 4) Sculpted 3/4 Gunmetal-Gray Hood Top Plane (y=28..35, x=3..28)
    for y in range(28, 36):
        dy = y - 28
        for x in range(3, 29):
            if x == 3:
                cv.px(x, y, "kawara", 1)
            elif x == 28:
                cv.px(x, y, "kuro", 0)
            elif y == 28 and 4 <= x <= 27:
                cv.px(x, y, "steel", 6 if x < 18 else 4)
            elif x == 8:
                cv.px(x, y, "coolwhite" if y <= 31 else "steel", 5)   # Left sculpted power-dome crease
            elif x == 23:
                cv.px(x, y, "ibushi", 2)                              # Right sculpted hood crease
            else:
                shade = x + dy
                if shade <= 16:
                    cv.px(x, y, "kawara", 5)
                elif shade <= 22:
                    cv.px(x, y, "kawara", 4)
                elif shade <= 27:
                    cv.px(x, y, "ibushi", 4)
                else:
                    cv.px(x, y, "ibushi", 3 if x < 26 else 2)

    # Brushed chrome emblem on hood nose (x=14..17, y=34)
    cv.hline(14, 17, 34, "white", 6)

    # 5) Parametric Dark Grille, Sharp LED Headlamps & White Korean Plate (y=35..43)
    for y in range(35, 44):
        for x in range(3, 29):
            if x in (3, 28) or y == 43:
                cv.px(x, y, "kuro", 0)
            else:
                cv.px(x, y, "ibushi", 3 if x < 16 else 2)

    for lx0, lx1, is_left in ((4, 8, True), (23, 27, False)):
        for x in range(lx0, lx1 + 1):
            cv.px(x, 35, "orange" if x in (4, 27) else "white", 4 if x in (4, 27) else 6)
            cv.px(x, 36, "glass", 6 if (lx0 + 1 <= x <= lx1 - 1) else 4)
            cv.px(x, 37, "white" if x in (lx0 + 2,) else "glass", 6 if x in (lx0 + 2,) else (5 if is_left else 4))

    # Wide Dark-Chrome Parametric Grille (x=9..22, y=35..41)
    for y in range(35, 42):
        gx0 = 9 + (1 if y >= 40 else 0)
        gx1 = 22 - (1 if y >= 40 else 0)
        for x in range(gx0, gx1 + 1):
            if y == 35 or x in (gx0, gx1):
                cv.px(x, y, "steel", 4 if x < 17 else 2)
            elif (x + y) % 2 == 0:
                cv.px(x, y, "steel" if x < 16 else "kuro", 3 if x < 16 else 2)
            else:
                cv.px(x, y, "ink", 0)

    # Crisp White Korean Front License Plate with Blue Hologram Strip (x=11..20, y=39..40)
    cv.rect(10, 39, 21, 41, "kuro", 0)
    cv.hline(11, 20, 39, "white", 6)
    cv.hline(11, 20, 40, "coolwhite", 5)
    cv.px(11, 39, "blue", 4)
    cv.px(11, 40, "blue", 3)
    for dx in (13, 15, 17, 19):
        cv.px(dx, 40, "kuro", 2)

    # Lower sporty intakes & brushed silver splitter (y=41..42)
    cv.rect(4, 40, 8, 42, "kuro", 0)
    cv.hline(5, 7, 41, "steel", 4)
    cv.rect(23, 40, 27, 42, "kuro", 0)
    cv.hline(24, 26, 41, "steel", 3)
    cv.hline(8, 23, 42, "steel", 5)
    cv.hline(9, 16, 42, "white", 6)

    # 6) Front Tires & Undercarriage (y=43..46)
    for tx0, tx1 in ((3, 7), (24, 28)):
        for y in range(43, 47):
            for x in range(tx0, tx1 + 1):
                if y == 46 and x in (tx0, tx1):
                    continue
                tread = (x in (tx0 + 1, tx1 - 1)) and y <= 45
                cv.px(x, y, "kuro", 2 if tread else 0)
    cv.hline(8, 23, 44, "ink", 0)
    return cv


def gen_taxi_orange_nose(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    """32x48 (2x3) Seoul Orange Taxi Nose with 3D '택시' lantern, '빈차' LED & yellow plate."""
    cv = Canvas(32, 48, ramps)
    _draw_nose_shadow_2step(cv, x_left=3, x_right_body=28, y_top=10, y_bot=45)

    # 1) Rear Trunk Crown & Rear Backlight Sliver (y=5..8, x=5..26)
    cv.hline(7, 24, 5, "orange", 0)
    cv.hline(6, 25, 6, "yellow", 5)
    cv.px(6, 6, "red", 4)
    cv.px(25, 6, "red", 3)
    cv.rect(5, 7, 26, 8, "kuro", 1)
    cv.rect(7, 7, 24, 8, "glass", 1)
    cv.hline(9, 13, 7, "glass", 3)

    # 2) 3/4 Seoul Orange Roof Top Plane (y=9..18, x=4..27) + 1px Side-Window Flanks
    for y in range(9, 19):
        dy = y - 9
        cv.px(4, y, "orange", 0)
        cv.px(5, y, "glass", 2)
        cv.px(6, y, "yellow" if y <= 14 else "orange", 5)
        cv.px(25, y, "rooftile", 4)
        cv.px(26, y, "glass", 1)
        cv.px(27, y, "orange", 0)
        for x in range(7, 25):
            if y == 9:
                cv.px(x, y, "yellow" if x < 18 else "orange", 5)
            elif y == 18:
                cv.px(x, y, "yellow" if x < 17 else "orange", 5)
            else:
                shade = x + dy // 2
                if shade <= 16:
                    cv.px(x, y, "orange", 5)
                elif shade <= 22:
                    cv.px(x, y, "orange", 4)
                else:
                    cv.px(x, y, "rooftile", 5 if shade <= 25 else 4)

    # Sculpted 3D Illuminated '택시' Roof Cap Lantern (x=10..21, y=11..16) + SE Roof Shadow
    cv.rect(11, 12, 22, 17, "rooftile", 3)   # SE drop shadow on orange roof
    cv.hline(11, 20, 11, "steel", 4)         # Top cap crest
    cv.hline(10, 21, 12, "white", 6)         # Sunlit 3/4 top face of sign
    cv.rect(10, 13, 21, 15, "cream", 6)      # Illuminated sign face
    cv.hline(11, 20, 15, "yellow", 5)
    cv.vline(10, 13, 15, "blue", 4)          # Blue end-cap left
    cv.vline(21, 13, 15, "blue", 3)          # Blue end-cap right
    # Symmetrical crisp pixel Korean '택시' strokes (zero English!)
    for gx in (13, 14, 17, 18):
        cv.px(gx, 13, "navy", 2)
    cv.px(13, 14, "blue", 3)
    cv.px(15, 14, "blue", 4)
    cv.px(18, 14, "blue", 3)
    cv.hline(10, 21, 16, "kuro", 0)          # Dark rubber roof mounting pad

    # 3) Panoramic Windshield (y=19..27, x=4..27) + Green '빈차' LED + Side Mirrors
    for y in range(19, 28):
        dy = y - 19
        for x in range(4, 28):
            if x == 4:
                cv.px(x, y, "orange", 5 if y >= 22 else 4)
            elif x == 27:
                cv.px(x, y, "orange", 0)
            elif x == 26:
                cv.px(x, y, "rooftile", 4)
            elif x == 5 or y == 19:
                cv.px(x, y, "kuro", 0)
            elif y == 27:
                cv.px(x, y, "kuro", 2 if x in (8, 9, 10, 18, 19, 20) else 0)
            else:
                diag = (x - 6) + dy
                if y == 20 and 15 <= x <= 16:
                    cv.px(x, y, "kuro", 2)
                elif y in (25, 26) and 7 <= x <= 8:
                    # Glowing green '빈차' vacant indicator in passenger corner!
                    cv.px(x, y, "foliage", 6 if (x == 7 and y == 25) else 5)
                elif y >= 24 and 18 <= x <= 23:
                    cv.px(x, y, "kuro", 2 if y == 24 else 0)
                elif diag in (3, 4, 5):
                    cv.px(x, y, "glass", 6 if diag == 4 else 5)
                elif diag in (10, 11):
                    cv.px(x, y, "glass", 5 if diag == 10 else 4)
                else:
                    cv.px(x, y, "glass", 2 if y <= 22 else 1)

    cv.rect(1, 23, 3, 25, "orange", 4)
    cv.hline(1, 3, 23, "yellow", 5)
    cv.hline(2, 4, 25, "kuro", 0)
    cv.rect(28, 23, 30, 25, "rooftile", 4)
    cv.hline(28, 29, 23, "orange", 4)
    cv.hline(27, 29, 25, "kuro", 0)

    # 4) Sculpted 3/4 Orange Hood Top Plane (y=28..35, x=3..28)
    for y in range(28, 36):
        dy = y - 28
        for x in range(3, 29):
            if x == 3:
                cv.px(x, y, "orange", 1)
            elif x == 28:
                cv.px(x, y, "orange", 0)
            elif y == 28 and 4 <= x <= 27:
                cv.px(x, y, "yellow" if x < 18 else "orange", 5)
            elif x == 8:
                cv.px(x, y, "yellow", 5)     # Left hood power crease
            elif x == 23:
                cv.px(x, y, "rooftile", 3)   # Right hood crease
            else:
                shade = x + dy
                if shade <= 16:
                    cv.px(x, y, "orange", 5)
                elif shade <= 23:
                    cv.px(x, y, "orange", 4)
                else:
                    cv.px(x, y, "rooftile", 4 if shade <= 28 else 3)

    cv.hline(14, 17, 34, "steel", 6)

    # 5) Sharp LED Headlamps, Parametric Grille & Yellow Commercial Taxi Plate (y=35..43)
    for y in range(35, 44):
        for x in range(3, 29):
            if x in (3, 28) or y == 43:
                cv.px(x, y, "kuro", 0)
            else:
                cv.px(x, y, "orange" if x < 16 else "rooftile", 3)

    for lx0, lx1 in ((4, 8), (23, 27)):
        for x in range(lx0, lx1 + 1):
            cv.px(x, 35, "white", 6)
            cv.px(x, 36, "glass", 6 if (lx0 + 1 <= x <= lx1 - 1) else 5)
            cv.px(x, 37, "yellow" if x in (4, 27) else "glass", 5 if x in (4, 27) else 4)

    for y in range(35, 42):
        gx0 = 9 + (1 if y >= 40 else 0)
        gx1 = 22 - (1 if y >= 40 else 0)
        for x in range(gx0, gx1 + 1):
            if y == 35 or x in (gx0, gx1):
                cv.px(x, y, "kuro", 1)
            elif (x + y) % 2 == 0:
                cv.px(x, y, "steel", 2)
            else:
                cv.px(x, y, "ink", 0)

    # Yellow Korean Commercial Taxi License Plate (x=11..20, y=39..40)
    cv.rect(10, 39, 21, 41, "kuro", 0)
    cv.hline(11, 20, 39, "yellow", 5)
    cv.hline(11, 20, 40, "yellow", 4)
    for dx in (12, 14, 17, 19):
        cv.px(dx, 40, "kuro", 1)

    cv.rect(4, 40, 8, 42, "kuro", 0)
    cv.px(5, 41, "yellow", 5)
    cv.rect(23, 40, 27, 42, "kuro", 0)
    cv.px(26, 41, "yellow", 4)
    cv.hline(8, 23, 42, "steel", 4)

    # 6) Front Tires & Undercarriage (y=43..46)
    for tx0, tx1 in ((3, 7), (24, 28)):
        for y in range(43, 47):
            for x in range(tx0, tx1 + 1):
                if y == 46 and x in (tx0, tx1):
                    continue
                tread = (x in (tx0 + 1, tx1 - 1)) and y <= 45
                cv.px(x, y, "kuro", 2 if tread else 0)
    cv.hline(8, 23, 44, "ink", 0)
    return cv


def _assert_all_cells_nonempty(im: Image.Image, filename: str) -> None:
    w, h = im.size
    empty = []
    for ry in range(h // 16):
        for rx in range(w // 16):
            if im.crop((rx * 16, ry * 16, (rx + 1) * 16, (ry + 1) * 16)).getbbox() is None:
                empty.append((rx, ry))
    if empty:
        raise AssertionError(f"{filename} has empty 16x16 cells: {empty}")


def main() -> None:
    ramps = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)
    targets = [
        ("mc-prop-kr-sedan-white-r.png", gen_sedan_white_r, "car-side"),
        ("mc-prop-kr-sedan-black-l.png", gen_sedan_black_l, "car-side"),
        ("mc-prop-kr-taxi-orange-r.png", gen_taxi_orange_r, "car-side"),
        ("mc-prop-kr-suv-navy-l.png", gen_suv_navy_l, "car-side"),
        ("mc-prop-kr-bongo-white-l.png", gen_bongo_white_l, "truck-side"),
        ("mc-prop-kr-city-bus-r.png", gen_city_bus_r, "bus-side"),
        ("mc-prop-kr-sedan-gray-nose.png", gen_sedan_gray_nose, "car-nose"),
        ("mc-prop-kr-taxi-orange-nose.png", gen_taxi_orange_nose, "car-nose"),
    ]
    for filename, builder, ucls in targets:
        cv = builder(ramps)
        out_path = OUT_DIR / filename
        cv.save(out_path)
        _assert_all_cells_nonempty(cv.im, filename)
        rep = verify_sprite(
            out_path,
            allowed_rgb,
            forbid_pure_black=True,
            urban_class=ucls,
        )
        if not rep.ok or rep.unique_colors < 24:
            raise AssertionError(
                f"{filename} FAILED verify: errors={rep.errors}, unique_colors={rep.unique_colors}"
            )
        print(
            f"[PASS] {filename:32s} {rep.width:2d}x{rep.height:2d}  "
            f"colors={rep.unique_colors:2d}  pv={rep.palette_violations}  "
            f"av={rep.alpha_violations}  pure_black={rep.pure_black_pixels}  "
            f"sha256={rep.pixel_sha256[:12]}..."
        )


if __name__ == "__main__":
    main()
