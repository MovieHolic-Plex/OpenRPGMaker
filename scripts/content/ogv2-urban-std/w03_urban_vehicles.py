#!/usr/bin/env python3
"""Pure 1-Pass generator for Wave 03 Korean Urban Vehicles (ogv2-urban-std-v2).

Produces 8 Porter-anchored standardized city vehicles locked to `fable-city.json`
with strict binary alpha (`av=0`), zero palette violations (`pv=0`), and zero
`#000000` pixels (`pure_black=0`):
  - car-side   (4x2, 64x32): sedan-white-r, sedan-black-l, taxi-orange-r, suv-navy-l
  - truck-side (5x2, 80x32): bongo-white-l
  - bus-side   (6x2, 96x32): city-bus-r
  - car-nose   (2x3, 32x48): sedan-gray-nose, taxi-orange-nose
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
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
        r, g, b = self.ramps[ramp][idx]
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

    def save(self, out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.im.save(out_path, format="PNG")


# ---------------------------------------------------------------------------
# Shared Porter-anchored components (shadows, wheels, glass reflections)
# ---------------------------------------------------------------------------

def draw_side_ground_shadow(cv: Canvas, x0: int, x1: int) -> None:
    """Two-step dark asphalt ground contact shadow shifted +1px bottom-right."""
    cv.hline(x0 + 2, x1 - 1, 26, "asphalt", 1)
    cv.rect(x0 + 1, 27, x1, 29, "asphalt", 0)
    cv.px(x0, 28, "asphalt", 1)
    cv.px(x1 + 1, 27, "asphalt", 1)
    cv.px(x1 + 1, 28, "asphalt", 1)
    cv.px(x1, 29, "asphalt", 1)
    cv.hline(x0 + 2, x1 - 1, 30, "asphalt", 1)


def draw_car_wheel(cv: Canvas, cx: int, luxury: bool = False, suv: bool = False) -> None:
    """8px passenger-car / SUV tire (x=cx-3..cx+4, y=22..29) + 4x4 alloy rim."""
    # Wheel-well arch shadow (1px dark rubber/fender gap)
    if suv:
        # Squared rugged SUV cladding fender arch
        cv.hline(cx - 4, cx + 5, 20, "asphalt", 1)
        cv.hline(cx - 5, cx + 6, 21, "asphalt", 0)
        for wy in range(22, 26):
            cv.px(cx - 5, wy, "asphalt", 1)
            cv.px(cx - 4, wy, "kuro", 0)
            cv.px(cx + 5, wy, "kuro", 0)
            cv.px(cx + 6, wy, "asphalt", 0)
    else:
        cv.hline(cx - 2, cx + 3, 21, "kuro", 0)
        cv.px(cx - 3, 22, "kuro", 0)
        cv.px(cx + 4, 22, "kuro", 0)
        for wy in range(23, 26):
            cv.px(cx - 4, wy, "kuro", 0)
            cv.px(cx + 5, wy, "kuro", 0)

    # 8x8 tire silhouette (row widths 4, 6, 8, 8, 8, 8, 6, 4)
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
            # Top-left rubber sheen in kuro[2], mid tire kuro[1], lower/outer kuro[0]
            if wy <= 24 and wx <= cx + 1:
                cv.px(wx, wy, "kuro", 2)
            elif wy >= 28 or wx == lx or wx == rx:
                cv.px(wx, wy, "kuro", 0)
            else:
                cv.px(wx, wy, "kuro", 1)

    # 4x4 alloy rim at (cx-1..cx+2, y=24..27)
    if luxury:
        # Multi-spoke executive turbine rim
        cv.px(cx - 1, 24, "steel", 6)
        cv.px(cx, 24, "steel", 5)
        cv.px(cx + 1, 24, "steel", 6)
        cv.px(cx + 2, 24, "steel", 4)
        cv.px(cx - 1, 25, "steel", 5)
        cv.px(cx, 25, "kuro", 2)
        cv.px(cx + 1, 25, "steel", 6)
        cv.px(cx + 2, 25, "steel", 3)
        cv.px(cx - 1, 26, "steel", 6)
        cv.px(cx, 26, "steel", 5)
        cv.px(cx + 1, 26, "kuro", 2)
        cv.px(cx + 2, 26, "steel", 4)
        cv.px(cx - 1, 27, "steel", 4)
        cv.px(cx, 27, "steel", 5)
        cv.px(cx + 1, 27, "steel", 3)
        cv.px(cx + 2, 27, "steel", 3)
    else:
        # Crisp 5-spoke silver alloy wheel matching Porter aesthetic
        cv.px(cx - 1, 24, "steel", 6)
        cv.px(cx, 24, "steel", 5)
        cv.px(cx + 1, 24, "steel", 5)
        cv.px(cx + 2, 24, "steel", 4)
        cv.px(cx - 1, 25, "steel", 5)
        cv.px(cx, 25, "steel", 6)
        cv.px(cx + 1, 25, "kuro", 2)
        cv.px(cx + 2, 25, "steel", 3)
        cv.px(cx - 1, 26, "steel", 5)
        cv.px(cx, 26, "kuro", 2)
        cv.px(cx + 1, 26, "steel", 4)
        cv.px(cx + 2, 26, "steel", 3)
        cv.px(cx - 1, 27, "steel", 4)
        cv.px(cx, 27, "steel", 3)
        cv.px(cx + 1, 27, "steel", 3)
        cv.px(cx + 2, 27, "steel", 2)


def draw_heavy_wheel(cv: Canvas, cx: int, dual_rear: bool = False) -> None:
    """9px Porter/bus heavy-duty wheel (x=cx-4..cx+4, y=21..29) + 5x5 steel hub."""
    cv.hline(cx - 2, cx + 2, 20, "kuro", 0)
    cv.hline(cx - 3, cx + 3, 21, "kuro", 0)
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

    # 5x5 steel wheel hub (x=cx-2..cx+2, y=23..27)
    for wy in range(23, 28):
        for wx in range(cx - 2, cx + 3):
            if (wx in (cx - 2, cx + 2)) and (wy in (23, 27)):
                continue
            if dual_rear:
                # Deep dished dual rear truck/bus hub with lug ring
                if wx == cx and wy == 25:
                    cv.px(wx, wy, "steel", 5)
                elif abs(wx - cx) + abs(wy - 25) == 1:
                    cv.px(wx, wy, "kuro", 1)
                elif wx <= cx and wy <= 25:
                    cv.px(wx, wy, "steel", 5)
                else:
                    cv.px(wx, wy, "steel", 3)
            else:
                if wx == cx and wy == 25:
                    cv.px(wx, wy, "kuro", 2)
                elif wx <= cx and wy <= 25:
                    cv.px(wx, wy, "steel", 5)
                else:
                    cv.px(wx, wy, "steel", 3)


def paint_window_glass(cv: Canvas, x0: int, y0: int, x1: int, y1: int, gleam_x: int, dark_tint: bool = False) -> None:
    """Fill a window pane with 3/4 sky gradient and crisp diagonal sky reflections."""
    for y in range(y0, y1 + 1):
        dy = y - y0
        for x in range(x0, x1 + 1):
            base_idx = 0 if (dark_tint and y > y0 + 1) else (2 if y <= y0 + 1 else 1)
            cv.px(x, y, "glass", base_idx)
            rel = (x - gleam_x) + dy
            if rel in (0, 1):
                cv.px(x, y, "glass", 6 if rel == 0 and y <= y0 + 2 else 5)
            elif rel == 4:
                cv.px(x, y, "glass", 4)


# ---------------------------------------------------------------------------
# 1. mc-prop-kr-sedan-white-r.png (64x32, 4x2 car-side, facing RIGHT)
# ---------------------------------------------------------------------------

def gen_sedan_white_r(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    cv = Canvas(64, 32, ramps)
    draw_side_ground_shadow(cv, 3, 60)

    # 3/4 Roof & C-pillar / A-pillar silhouette (y=5..16)
    cv.hline(18, 39, 5, "coolwhite", 0)
    cv.hline(16, 41, 6, "white", 6)
    cv.px(15, 6, "coolwhite", 1)
    cv.px(42, 6, "coolwhite", 1)
    for y, lx, rx in [(7, 15, 43), (8, 14, 44), (9, 13, 45), (10, 12, 46)]:
        cv.hline(lx, rx, y, "coolwhite", 4)
        cv.px(lx - 1, y, "coolwhite", 1)
        cv.px(rx + 1, y, "coolwhite", 1)

    # Panoramic dark sunroof inset on 3/4 roof plane (x=22..35, y=6..9)
    cv.rect(22, 6, 35, 9, "kuro", 1)
    cv.rect(23, 7, 34, 8, "glass", 0)
    cv.hline(25, 28, 7, "glass", 3)
    cv.hline(24, 27, 8, "glass", 2)
    cv.hline(17, 40, 10, "white", 6)  # Near roof cant-rail highlight

    # Cabin greenhouse + raked front & rear windshields (y=11..16)
    for y in range(11, 17):
        dy = y - 11
        lx = 11 - (dy // 2)
        rx = 46 + (dy // 2)
        cv.hline(lx, rx, y, "coolwhite", 4)
        cv.px(lx - 1, y, "coolwhite", 0)

    # Rear glass peek (left slope) & front raked windshield (right slope)
    for y in range(7, 15):
        wy_off = y - 7
        # Front 3/4 windshield (x=41..47)
        fx0 = 40 + (wy_off // 2)
        fx1 = 43 + (wy_off * 3 // 4)
        for wx in range(fx0, fx1 + 1):
            cv.px(wx, y, "glass", 5 if (wx - fx0 == 1 and y <= 11) else 2)
        cv.px(fx1 + 1, y, "kuro", 1)

    # Side windows (rear door x=15..28, front door x=31..43, y=11..16)
    cv.rect(14, 11, 44, 16, "kuro", 1)
    paint_window_glass(cv, 16, 12, 28, 15, gleam_x=20)
    paint_window_glass(cv, 31, 12, 43, 15, gleam_x=35)
    # Rear quarter triangle
    cv.px(15, 13, "glass", 2)
    cv.px(15, 14, "glass", 1)
    cv.px(15, 15, "glass", 1)
    # Chrome lower window beltline
    cv.hline(15, 44, 16, "steel", 5)

    # Trunk deck (left x=4..12, y=13..16) & Sculpted Hood (right x=46..59, y=13..16)
    cv.hline(5, 11, 13, "coolwhite", 1)
    cv.hline(4, 12, 14, "white", 6)
    cv.rect(4, 15, 13, 16, "coolwhite", 4)
    cv.px(3, 15, "coolwhite", 0)
    cv.px(3, 16, "coolwhite", 0)

    cv.hline(48, 57, 13, "coolwhite", 1)
    cv.hline(47, 58, 14, "white", 6)
    cv.hline(47, 59, 15, "coolwhite", 4)
    cv.hline(46, 59, 16, "coolwhite", 5)
    cv.px(59, 14, "coolwhite", 0)
    cv.px(60, 15, "coolwhite", 0)
    cv.px(60, 16, "coolwhite", 0)

    # White aero side mirror at A-pillar (x=42..44, y=15..16)
    cv.px(41, 15, "kuro", 1)
    cv.rect(42, 15, 44, 16, "white", 6)
    cv.px(44, 16, "coolwhite", 2)

    # Main Lower Body & Doors (x=3..60, y=17..25)
    cv.hline(4, 59, 17, "white", 6)
    cv.rect(4, 18, 59, 20, "coolwhite", 4)
    cv.hline(6, 56, 21, "coolwhite", 2)   # Dynamic sculpted character crease shadow
    cv.hline(6, 56, 22, "coolwhite", 5)   # Character crease catchlight
    cv.hline(4, 59, 23, "coolwhite", 3)
    cv.hline(4, 59, 24, "coolwhite", 2)
    cv.hline(5, 58, 25, "coolwhite", 0)

    # Outer front/rear bumper contours
    for y in range(17, 25):
        cv.px(3, y, "coolwhite", 0)
        cv.px(60, y, "coolwhite", 0)

    # Door shutlines & silver pull handles
    for sx in (17, 30, 45):
        cv.vline(sx, 17, 24, "coolwhite", 1)
    for hx in (20, 34):
        cv.hline(hx, hx + 2, 18, "steel", 5)
        cv.px(hx + 1, 19, "coolwhite", 2)

    # Left Rear Taillight & Diffuser
    cv.rect(3, 16, 6, 18, "red", 3)
    cv.hline(4, 6, 17, "red", 5)
    cv.px(3, 17, "red", 2)
    cv.rect(3, 23, 6, 25, "kuro", 1)
    cv.px(5, 24, "steel", 5)  # Exhaust garnish

    # Right Nose LED Headlight, Sport Intake & White Korean Plate Corner
    cv.rect(55, 16, 59, 18, "glass", 5)
    cv.hline(56, 59, 17, "white", 6)
    cv.px(55, 17, "orange", 4)
    cv.rect(57, 21, 60, 24, "kuro", 1)
    cv.rect(59, 19, 60, 20, "white", 6)
    cv.px(59, 20, "blue", 3)

    # 8px Passenger Car Wheels
    draw_car_wheel(cv, 14)
    draw_car_wheel(cv, 49)
    return cv


# ---------------------------------------------------------------------------
# 2. mc-prop-kr-sedan-black-l.png (64x32, 4x2 car-side, facing LEFT)
# ---------------------------------------------------------------------------

def gen_sedan_black_l(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    cv = Canvas(64, 32, ramps)
    draw_side_ground_shadow(cv, 3, 60)

    # Executive 3/4 Obsidian Roof (x=22..47, y=5..10) + shark-fin antenna
    cv.px(45, 4, "kuro", 3)
    cv.hline(44, 46, 5, "kuro", 4)
    cv.hline(23, 46, 5, "kuro", 0)
    cv.hline(21, 48, 6, "kuro", 5)  # Sunlit metallic roof edge
    for y, lx, rx in [(7, 20, 49), (8, 19, 50), (9, 18, 51)]:
        cv.hline(lx, rx, y, "kuro", 4 if y <= 8 else 3)
        cv.px(lx - 1, y, "kuro", 0)
        cv.px(rx + 1, y, "kuro", 0)

    # Bright Chrome Window Surround Trim (steel[5..6]) + Greenhouse (y=10..16)
    cv.hline(19, 50, 10, "steel", 6)
    for y in range(11, 17):
        dy = y - 11
        lx = 17 - (dy // 2)
        rx = 51 + (dy // 2)
        cv.hline(lx, rx, y, "kuro", 2)

    # Front raked windshield on left (x=15..22, y=7..15)
    for y in range(7, 15):
        wy_off = y - 7
        fx0 = 20 - (wy_off * 3 // 4)
        fx1 = 23 - (wy_off // 2)
        for wx in range(fx0, fx1 + 1):
            cv.px(wx, y, "glass", 6 if (wx == fx0 + 1 and y <= 11) else 2)
        cv.px(fx0 - 1, y, "kuro", 0)

    # Side privacy glass with Hofmeister chrome kink (x=19..49, y=11..16)
    cv.rect(19, 11, 49, 15, "kuro", 0)
    paint_window_glass(cv, 20, 12, 32, 15, gleam_x=23, dark_tint=True)
    paint_window_glass(cv, 35, 12, 47, 15, gleam_x=38, dark_tint=True)
    cv.px(48, 13, "glass", 2)
    cv.px(48, 14, "steel", 5)
    cv.vline(49, 11, 15, "steel", 5)
    cv.hline(19, 50, 16, "steel", 6)  # Chrome beltline molding

    # Long Executive Hood on Left (x=4..17, y=13..16) & Rear Deck on Right (x=51..59, y=13..16)
    cv.hline(6, 15, 13, "kuro", 0)
    cv.hline(4, 16, 14, "kuro", 5)
    cv.hline(4, 17, 15, "kuro", 3)
    cv.hline(4, 18, 16, "kuro", 4)
    cv.px(3, 15, "kuro", 0)
    cv.px(3, 16, "kuro", 0)

    cv.hline(52, 58, 13, "kuro", 0)
    cv.hline(51, 59, 14, "kuro", 4)
    cv.rect(51, 15, 59, 16, "kuro", 2)
    cv.px(60, 15, "kuro", 0)
    cv.px(60, 16, "kuro", 0)

    # Side Mirror with Amber LED Repeater (x=19..21, y=15..16)
    cv.rect(19, 15, 21, 16, "kuro", 1)
    cv.px(19, 15, "yellow", 4)
    cv.px(20, 15, "kuro", 4)

    # Sculpted Obsidian Doors & Lower Chrome Garnish (x=3..60, y=17..25)
    cv.hline(4, 59, 17, "kuro", 4)
    cv.hline(4, 59, 18, "kuro", 3)
    cv.rect(4, 19, 59, 21, "kuro", 1)
    cv.hline(6, 57, 22, "kuro", 2)
    cv.hline(4, 59, 23, "kuro", 1)
    cv.hline(20, 43, 23, "steel", 5)  # Executive lower door chrome trim
    cv.hline(4, 59, 24, "kuro", 0)
    cv.hline(5, 58, 25, "kuro", 0)
    for y in range(17, 25):
        cv.px(3, y, "kuro", 0)
        cv.px(60, y, "kuro", 0)

    # Door shutlines & chrome flush handles
    for sx in (18, 33, 46):
        cv.vline(sx, 17, 24, "kuro", 0)
    for hx in (27, 40):
        cv.hline(hx, hx + 2, 18, "steel", 6)

    # Left Nose Twin-Line LED Headlamp, Crest Grille & White Plate Peek
    cv.hline(4, 8, 17, "white", 6)
    cv.hline(5, 8, 18, "orange", 4)
    cv.hline(4, 8, 19, "glass", 6)
    cv.vline(3, 18, 22, "steel", 4)
    cv.px(4, 20, "steel", 5)
    cv.vline(3, 21, 22, "white", 6)

    # Right Rear Crimson LED Taillight Bar & Chrome Exhaust Tip
    cv.hline(55, 60, 16, "red", 5)
    cv.hline(56, 60, 17, "red", 2)
    cv.hline(55, 60, 18, "red", 4)
    cv.hline(57, 59, 24, "steel", 5)

    # Multi-Spoke Executive Alloy Wheels
    draw_car_wheel(cv, 13, luxury=True)
    draw_car_wheel(cv, 49, luxury=True)
    return cv


# ---------------------------------------------------------------------------
# 3. mc-prop-kr-taxi-orange-r.png (64x32, 4x2 car-side, facing RIGHT)
# ---------------------------------------------------------------------------

def gen_taxi_orange_r(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    cv = Canvas(64, 32, ramps)
    draw_side_ground_shadow(cv, 3, 60)

    # Seoul Pastel-Terracotta / Tangerine 3/4 Roof (x=16..41, y=6..10)
    cv.hline(18, 39, 5, "orange", 0)
    cv.hline(16, 41, 6, "orange", 5)
    for y, lx, rx in [(7, 15, 43), (8, 14, 44), (9, 13, 45)]:
        cv.hline(lx, rx, y, "orange", 4)
        cv.px(lx - 1, y, "orange", 0)
        cv.px(rx + 1, y, "orange", 0)
    cv.hline(13, 45, 10, "orange", 5)

    # Iconic Illuminated Cream/Blue '택시' Roof Cap Lantern (x=24..34, y=2..7)
    cv.hline(26, 32, 2, "steel", 2)
    cv.hline(25, 33, 3, "cream", 6)
    cv.rect(24, 4, 34, 6, "cream", 5)
    cv.px(24, 4, "blue", 3)
    cv.px(24, 5, "blue", 2)
    cv.px(34, 4, "blue", 3)
    cv.px(34, 5, "blue", 2)
    # Crisp blue '택시' glyph strokes on lit cream sign
    for gx in (27, 29, 31):
        cv.px(gx, 4, "blue", 3)
        cv.px(gx, 5, "blue", 2)
    cv.hline(24, 34, 6, "cream", 4)
    cv.hline(25, 33, 7, "kuro", 1)  # Mounting pad on roof

    # Raked Front Windshield (x=40..47, y=7..15) + Green Vacant Indicator
    for y in range(7, 15):
        wy_off = y - 7
        fx0 = 40 + (wy_off // 2)
        fx1 = 43 + (wy_off * 3 // 4)
        for wx in range(fx0, fx1 + 1):
            cv.px(wx, y, "glass", 5 if (wx - fx0 == 1 and y <= 11) else 2)
        cv.px(fx1 + 1, y, "kuro", 1)
    cv.px(45, 14, "foliage", 5)  # Green '빈차' LED inside windshield

    # Cabin Side Windows (y=11..16)
    for y in range(11, 17):
        dy = y - 11
        cv.hline(11 - (dy // 2), 46 + (dy // 2), y, "orange", 4)
        cv.px(10 - (dy // 2), y, "orange", 0)
    cv.rect(14, 11, 44, 16, "kuro", 1)
    paint_window_glass(cv, 16, 12, 28, 15, gleam_x=19)
    paint_window_glass(cv, 31, 12, 43, 15, gleam_x=34)
    cv.px(15, 14, "glass", 1)
    cv.px(15, 15, "glass", 1)

    # Trunk Deck (x=4..12) & Hood (x=46..59)
    cv.hline(5, 11, 13, "orange", 0)
    cv.hline(4, 12, 14, "orange", 5)
    cv.rect(4, 15, 13, 16, "orange", 3)
    cv.px(3, 15, "orange", 0)
    cv.px(3, 16, "orange", 0)

    cv.hline(48, 57, 13, "orange", 0)
    cv.hline(47, 58, 14, "orange", 5)
    cv.hline(47, 59, 15, "orange", 4)
    cv.hline(46, 59, 16, "orange", 4)
    cv.px(59, 14, "orange", 0)
    cv.px(60, 15, "orange", 0)
    cv.px(60, 16, "orange", 0)

    # Side mirror
    cv.px(41, 15, "kuro", 1)
    cv.rect(42, 15, 44, 16, "orange", 5)
    cv.px(44, 16, "orange", 2)

    # Orange Taxi Doors, Corporate Stripe & Municipal Badge (y=17..25)
    cv.hline(4, 59, 17, "orange", 5)
    cv.hline(4, 59, 18, "orange", 3)
    cv.hline(4, 59, 19, "rooftile", 4)
    cv.hline(4, 59, 20, "orange", 3)
    cv.hline(19, 44, 20, "cream", 6)     # Corporate cream livery stripe
    cv.rect(29, 19, 31, 21, "cream", 6)  # Seoul Haechi/taxi door medallion
    cv.px(30, 20, "blue", 3)
    cv.hline(4, 59, 21, "orange", 2)
    cv.hline(4, 59, 22, "orange", 3)
    cv.hline(4, 59, 23, "orange", 2)
    cv.hline(4, 59, 24, "orange", 1)
    cv.hline(5, 58, 25, "orange", 0)
    for y in range(17, 25):
        cv.px(3, y, "orange", 0)
        cv.px(60, y, "orange", 0)

    # Door shutlines & silver handles
    for sx in (17, 30, 45):
        if sx != 30:
            cv.vline(sx, 17, 24, "orange", 1)
    cv.vline(30, 17, 18, "orange", 1)
    cv.vline(30, 22, 24, "orange", 1)
    for hx in (20, 34):
        cv.hline(hx, hx + 2, 18, "steel", 5)

    # Left Taillight & Right Nose Headlamp + Yellow Commercial License Plate
    cv.rect(3, 16, 6, 18, "red", 3)
    cv.hline(4, 6, 17, "red", 5)
    cv.rect(3, 23, 6, 25, "kuro", 1)

    cv.rect(55, 16, 59, 18, "glass", 5)
    cv.hline(56, 59, 17, "white", 6)
    cv.px(55, 18, "yellow", 4)
    cv.rect(57, 21, 60, 24, "kuro", 1)
    cv.rect(59, 19, 60, 20, "yellow", 5)
    cv.px(59, 20, "yellow", 4)

    draw_car_wheel(cv, 14)
    draw_car_wheel(cv, 49)
    return cv


# ---------------------------------------------------------------------------
# 4. mc-prop-kr-suv-navy-l.png (64x32, 4x2 car-side, facing LEFT)
# ---------------------------------------------------------------------------

def gen_suv_navy_l(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    cv = Canvas(64, 32, ramps)
    draw_side_ground_shadow(cv, 2, 61)

    # Boxy Two-Box Korean Family SUV Roof (x=21..59, y=5..10) + Silver Roof Rails
    cv.hline(22, 59, 5, "navy", 0)
    cv.hline(21, 60, 6, "navy", 5)
    cv.hline(20, 60, 7, "navy", 4)
    cv.hline(19, 60, 8, "navy", 4)
    cv.hline(18, 60, 9, "navy", 3)
    cv.hline(18, 60, 10, "navy", 5)
    # Rear roof spoiler lip on right hatch (x=58..61, y=5..6)
    cv.hline(58, 61, 5, "navy", 4)
    cv.px(61, 6, "navy", 1)

    # Raised Silver Roof Rails (far rail y=4..5, near rail y=9..10)
    cv.hline(24, 56, 4, "steel", 5)
    for rx in (25, 40, 55):
        cv.px(rx, 5, "kuro", 1)
    cv.hline(23, 56, 9, "steel", 6)
    for rx in (24, 40, 55):
        cv.px(rx, 10, "kuro", 1)

    # Raked Front Windshield on Left (x=14..21, y=6..15)
    for y in range(6, 16):
        wy_off = y - 6
        fx0 = 20 - (wy_off * 2 // 3)
        fx1 = 22 - (wy_off // 2)
        for wx in range(fx0, fx1 + 1):
            cv.px(wx, y, "glass", 5 if (wx == fx0 + 1 and y <= 11) else 2)
        cv.px(fx0 - 1, y, "navy", 0)

    # Tall 3-Window Privacy-Tinted Greenhouse (x=17..58, y=11..16)
    cv.rect(17, 11, 60, 16, "navy", 3)
    cv.rect(18, 11, 57, 16, "kuro", 0)
    paint_window_glass(cv, 19, 12, 30, 15, gleam_x=22, dark_tint=True)  # Front door glass
    paint_window_glass(cv, 33, 12, 43, 15, gleam_x=36, dark_tint=True)  # Rear door glass
    paint_window_glass(cv, 47, 12, 56, 15, gleam_x=50, dark_tint=True)  # 3rd-row cargo glass
    # Signature Korean SUV silver C-pillar garnish fin at x=44..45
    cv.vline(44, 11, 16, "steel", 5)
    cv.vline(45, 11, 15, "steel", 4)
    # Rear hatch wrap-around glass on right (x=58..60, y=8..15)
    cv.rect(58, 8, 60, 15, "glass", 1)
    cv.vline(60, 8, 15, "kuro", 0)

    # Muscular Clamshell Hood on Left (x=3..17, y=13..16)
    cv.hline(4, 15, 13, "navy", 0)
    cv.hline(3, 16, 14, "navy", 5)
    cv.hline(3, 17, 15, "navy", 4)
    cv.hline(3, 17, 16, "navy", 3)
    cv.px(2, 15, "navy", 0)
    cv.px(2, 16, "navy", 0)

    # Navy side mirror (x=18..20, y=15..16)
    cv.rect(18, 15, 20, 16, "navy", 4)
    cv.px(18, 15, "white", 6)
    cv.px(20, 16, "kuro", 0)

    # Deep Navy SUV Body, Rugged Cladding Sill & Silver Skid Plates (x=2..61, y=17..25)
    cv.hline(3, 60, 17, "navy", 5)
    cv.rect(3, 18, 60, 20, "navy", 3)
    cv.hline(3, 60, 21, "navy", 2)
    cv.hline(3, 60, 22, "navy", 1)
    # Dark rugged lower cladding + silver skid-plate garnish
    cv.rect(3, 23, 60, 25, "asphalt", 1)
    cv.hline(4, 59, 25, "asphalt", 0)
    cv.hline(20, 42, 24, "steel", 5)  # Side silver rocker garnish
    cv.rect(3, 24, 7, 25, "steel", 5)   # Front silver skid plate
    cv.rect(56, 24, 60, 25, "steel", 5) # Rear silver skid plate
    for y in range(17, 25):
        cv.px(2, y, "navy", 0)
        cv.px(61, y, "navy", 0)

    # Door shutlines & silver handles
    for sx in (18, 32, 45):
        cv.vline(sx, 17, 22, "navy", 1)
    for hx in (27, 40):
        cv.hline(hx, hx + 2, 18, "steel", 5)

    # Left T-Shaped LED Headlights & Dark Grille; Right Vertical SUV Taillights
    cv.hline(3, 7, 16, "white", 6)
    cv.rect(4, 17, 6, 19, "glass", 5)
    cv.px(4, 18, "white", 6)
    cv.vline(2, 17, 22, "kuro", 1)
    cv.vline(2, 21, 22, "white", 6)

    cv.rect(58, 16, 60, 20, "red", 4)
    cv.vline(59, 16, 19, "red", 5)
    cv.px(60, 18, "orange", 4)

    # Squared Cladding SUV Wheels
    draw_car_wheel(cv, 13, suv=True)
    draw_car_wheel(cv, 49, suv=True)
    return cv


# ---------------------------------------------------------------------------
# 5. mc-prop-kr-bongo-white-l.png (80x32, 5x2 truck-side, facing LEFT)
# ---------------------------------------------------------------------------

def gen_bongo_white_l(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    cv = Canvas(80, 32, ramps)
    draw_side_ground_shadow(cv, 3, 77)

    # --- Insulated High-Cube White Corrugated Reefer Box (x=27..76, y=2..22) ---
    cv.hline(28, 75, 2, "coolwhite", 0)
    cv.hline(27, 75, 3, "white", 6)  # Sunlit 3/4 box roof front/left edge
    cv.rect(27, 4, 75, 7, "coolwhite", 4)
    for rx in range(33, 73, 8):
        cv.vline(rx, 4, 7, "coolwhite", 3)  # Roof insulated panel seams
    cv.hline(27, 76, 8, "steel", 5)         # Anodized aluminum roof cant-rail
    cv.px(28, 8, "orange", 4)               # Front clearance marker LED
    cv.px(75, 8, "red", 4)                  # Rear clearance marker LED

    # Insulated box side wall (y=9..22, x=27..76)
    cv.rect(27, 9, 75, 21, "white", 5)
    for rx in range(33, 71, 6):
        cv.vline(rx, 9, 21, "coolwhite", 3)  # Subtle vertical corrugated ribs
    cv.hline(27, 75, 20, "coolwhite", 3)
    cv.hline(27, 75, 21, "coolwhite", 2)
    cv.hline(27, 76, 22, "steel", 4)        # Aluminum bottom rub-rail
    cv.vline(27, 3, 22, "steel", 5)         # Front aluminum corner post
    cv.vline(26, 9, 23, "kuro", 1)          # Shadow gap between cab & box

    # Fresh-Cold-Chain Blue/Teal Livery Stripe + Crisp Snowflake Emblem
    cv.hline(29, 71, 13, "blue", 3)
    cv.hline(29, 71, 14, "teal", 3)
    cv.hline(29, 71, 15, "teal", 4)
    # Pixel snowflake/ice badge at x=34..38, y=11..15
    cv.rect(34, 11, 38, 15, "blue", 2)
    cv.hline(34, 38, 13, "white", 6)
    cv.vline(36, 11, 15, "white", 6)
    cv.px(35, 12, "teal", 5)
    cv.px(37, 12, "teal", 5)
    cv.px(35, 14, "teal", 5)
    cv.px(37, 14, "teal", 5)

    # Rear Stainless Door Frame & Vertical Cam-Lock Rods (x=72..76, y=8..22)
    cv.vline(72, 9, 21, "coolwhite", 2)
    cv.vline(73, 8, 22, "steel", 5)
    cv.vline(74, 8, 22, "steel", 6)  # Vertical stainless locking bar
    for ly in (10, 15, 20):
        cv.px(73, ly, "steel", 2)    # Cam-lock handle latches
    cv.vline(75, 3, 22, "coolwhite", 2)
    cv.vline(76, 4, 22, "coolwhite", 0)

    # --- Nose-Mounted Aerodynamic Thermo-Cooler Unit (x=19..26, y=3..8) ---
    cv.hline(21, 26, 3, "coolwhite", 0)
    cv.hline(20, 26, 4, "white", 6)
    cv.rect(19, 5, 26, 7, "coolwhite", 4)
    cv.hline(20, 26, 8, "steel", 3)
    cv.px(19, 4, "coolwhite", 1)
    # Condenser grille & blue cooling fan badge
    cv.rect(20, 5, 23, 7, "kuro", 1)
    cv.px(21, 6, "blue", 3)
    cv.px(22, 6, "teal", 4)
    cv.px(25, 6, "steel", 2)

    # --- Cab-Over-Engine White Bongo/Porter Cab on Left (x=3..25, y=5..25) ---
    # Exact mirror of mc-prop-kr-porter-blue-r cab proportions!
    cv.hline(11, 24, 5, "coolwhite", 0)
    cv.hline(10, 25, 6, "white", 6)
    for y in range(7, 11):
        lx = 10 - ((y - 6) // 2)
        cv.hline(lx, 25, y, "coolwhite", 4)
        if y in (7, 9):
            cv.hline(12, 22, y, "coolwhite", 3)  # Stamped cab roof ribs

    # Raked COE front windshield (x=4..10, y=6..16)
    for y in range(6, 17):
        wy_off = y - 6
        fx0 = 9 - (wy_off // 2)
        fx1 = fx0 + 2
        cv.px(fx0 - 1, y, "kuro", 0)
        for wx in range(fx0, fx1 + 1):
            cv.px(wx, y, "glass", 6 if (wy_off in (2, 3) and wx == fx0) else 2)

    # Cab door & dipped Bongo/Porter side window (x=9..25, y=11..16)
    cv.rect(8, 11, 25, 16, "coolwhite", 4)
    cv.rect(11, 11, 23, 16, "kuro", 1)
    paint_window_glass(cv, 12, 12, 22, 15, gleam_x=15)
    # Dipped front corner of cab window
    cv.rect(10, 14, 13, 16, "glass", 1)
    cv.px(11, 15, "glass", 4)

    # Black commercial side mirror at A-pillar (x=8..10, y=13..16)
    cv.rect(8, 13, 10, 16, "kuro", 0)
    cv.vline(9, 14, 15, "kuro", 2)

    # Lower COE Cab Body, Headlamp, Door Handle & Front Bumper (x=3..25, y=17..25)
    cv.hline(4, 25, 17, "white", 6)
    cv.rect(4, 18, 25, 21, "coolwhite", 4)
    cv.rect(4, 22, 25, 23, "coolwhite", 3)
    cv.rect(5, 24, 25, 25, "coolwhite", 1)
    cv.vline(3, 16, 21, "coolwhite", 0)
    cv.vline(10, 17, 24, "coolwhite", 2)  # Front door seam

    # Horizontal door handle & side amber repeater (matching Porter!)
    cv.hline(20, 22, 19, "kuro", 1)
    cv.hline(9, 10, 20, "orange", 4)

    # Vertical stacked COE headlight (amber blinker top + white/glass beam)
    cv.rect(3, 16, 5, 16, "orange", 4)
    cv.rect(3, 17, 5, 20, "coolwhite", 5)
    cv.px(4, 18, "white", 6)
    cv.px(3, 19, "glass", 5)
    # Dark front bumper + yellow fog lamp
    cv.rect(3, 22, 7, 25, "kuro", 1)
    cv.px(5, 23, "yellow", 4)
    cv.px(3, 23, "white", 6)  # Front plate edge

    # --- Underbody Chassis, Stainless Fuel Tank, Side Guard & Wheel Chock ---
    cv.hline(28, 76, 23, "kuro", 1)
    # Side underrun guard rails + stainless fuel tank (x=29..50, y=23..26)
    cv.rect(36, 23, 47, 26, "steel", 4)
    cv.hline(36, 47, 24, "steel", 5)
    cv.px(40, 25, "kuro", 1)
    cv.hline(29, 35, 24, "steel", 4)
    cv.hline(29, 35, 26, "steel", 3)
    # Yellow safety wheel chock stowed in bracket (x=30..32, y=24..25)
    cv.rect(30, 24, 32, 25, "yellow", 4)
    cv.px(31, 24, "yellow", 5)

    # Rear bumper, mudflap & tail-lamp cluster (x=65..76, y=23..26)
    cv.vline(65, 23, 27, "kuro", 0)
    cv.vline(66, 23, 26, "kuro", 1)
    cv.rect(73, 23, 76, 25, "kuro", 1)
    cv.px(75, 23, "orange", 4)
    cv.px(76, 23, "red", 5)
    cv.px(76, 24, "red", 4)

    # 9px Heavy-Duty Porter/Bongo Wheels (front cx=16, dual rear cx=59)
    draw_heavy_wheel(cv, 16, dual_rear=False)
    draw_heavy_wheel(cv, 59, dual_rear=True)
    return cv


# ---------------------------------------------------------------------------
# 6. mc-prop-kr-city-bus-r.png (96x32, 6x2 bus-side, facing RIGHT)
# ---------------------------------------------------------------------------

def gen_city_bus_r(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    cv = Canvas(96, 32, ramps)
    draw_side_ground_shadow(cv, 2, 93)

    # --- 3/4 White/Silver Bus Roof (x=3..91, y=4..10) ---
    cv.hline(5, 89, 4, "coolwhite", 0)
    cv.hline(4, 90, 5, "white", 6)
    cv.rect(3, 6, 91, 8, "coolwhite", 4)
    cv.hline(3, 91, 9, "coolwhite", 5)
    cv.hline(3, 92, 10, "blue", 5)  # Cobalt roof cant-rail header

    # Streamlined Rooftop Pod 1: Front/Mid CNG Tank Shroud (x=16..42, y=2..6)
    cv.hline(18, 40, 2, "coolwhite", 1)
    cv.hline(17, 41, 3, "white", 6)
    cv.rect(16, 4, 42, 5, "coolwhite", 5)
    cv.hline(16, 42, 6, "coolwhite", 3)
    cv.px(17, 5, "steel", 3)
    cv.px(41, 5, "steel", 3)

    # Streamlined Rooftop Pod 2: Rear AC Condenser Unit (x=53..76, y=3..7)
    cv.hline(55, 74, 3, "coolwhite", 1)
    cv.rect(53, 4, 76, 6, "coolwhite", 5)
    cv.hline(53, 76, 7, "coolwhite", 3)
    for fx in (57, 63, 69):
        cv.rect(fx, 4, fx + 3, 5, "kuro", 1)  # 3 dark AC condenser fan grilles
        cv.px(fx + 1, 5, "steel", 3)

    # Upper Front Destination Header LED Sign (x=88..92, y=8..10)
    cv.rect(88, 8, 92, 10, "kuro", 0)
    cv.px(89, 9, "orange", 5)
    cv.px(90, 9, "yellow", 5)
    cv.px(91, 9, "orange", 4)

    # --- Panoramic Flush Window Band (y=11..19, x=2..93) ---
    cv.rect(3, 11, 92, 19, "kuro", 0)
    cv.vline(2, 6, 19, "blue", 1)  # Rear corner pillar

    # Passenger panoramic window bays with diagonal sky reflections
    window_bays = [
        (5, 15, 7),
        (17, 28, 20),
        (30, 42, 33),
        (56, 65, 58),
        (67, 76, 70),
    ]
    for wx0, wx1, gx in window_bays:
        paint_window_glass(cv, wx0, 12, wx1, 18, gleam_x=gx, dark_tint=True)

    # Glowing Amber LED Route Sign inside side window bay (x=67..75, y=12..14)
    cv.rect(67, 12, 75, 14, "kuro", 0)
    for dx, col_i in [(68, 5), (70, 5), (71, 4), (73, 5), (74, 4)]:
        cv.px(dx, 13, "orange" if col_i == 4 else "yellow", col_i)

    # Driver's Angled Panoramic Front Windshield on Right (x=87..93, y=11..19)
    for y in range(11, 20):
        rx = 92 if y <= 14 else 93
        for wx in range(87, rx + 1):
            cv.px(wx, y, "glass", 5 if (wx + y - 11 in (90, 91)) else 2)
        cv.px(rx, y, "kuro", 0)
    # Extended transit bus right horn mirror arm (x=93..95, y=11..15)
    cv.hline(92, 94, 11, "kuro", 0)
    cv.rect(94, 12, 95, 15, "kuro", 0)
    cv.vline(94, 13, 14, "kuro", 2)

    # --- Seoul Deep-Cobalt Trunk Bus Lower Body (y=20..26, x=2..93) ---
    cv.hline(3, 92, 20, "coolwhite", 5)  # Crisp Seoul trunk-bus silver beltline trim
    cv.hline(3, 92, 21, "blue", 4)
    cv.rect(3, 22, 92, 24, "blue", 3)
    cv.hline(3, 92, 25, "blue", 2)
    cv.hline(4, 91, 26, "navy", 1)
    cv.vline(2, 20, 25, "navy", 0)
    cv.vline(93, 20, 25, "navy", 0)

    # Rear engine compartment louvers (left x=6..14, y=22..24)
    for ly in (22, 24):
        cv.hline(6, 14, ly, "navy", 1)
    # Side amber marker reflectors
    for mx in (16, 40, 62, 76):
        cv.px(mx, 23, "orange", 4)

    # --- Two Full-Height Bi-Fold Glass Transit Doors (center x=44..54, front x=78..86) ---
    for dx0, dx1 in [(44, 54), (78, 86)]:
        cv.rect(dx0, 11, dx1, 25, "kuro", 0)
        mid = (dx0 + dx1) // 2
        paint_window_glass(cv, dx0 + 1, 12, mid - 1, 23, gleam_x=dx0 + 2)
        paint_window_glass(cv, mid + 1, 12, dx1 - 1, 23, gleam_x=mid + 2)
        # Yellow interior handrail peek & dark low-floor step sill
        cv.hline(dx0 + 1, mid - 1, 19, "yellow", 4)
        cv.hline(mid + 1, dx1 - 1, 19, "yellow", 4)
        cv.hline(dx0 + 1, dx1 - 1, 24, "steel", 3)
        cv.hline(dx0, dx1, 25, "kuro", 1)

    # Rear Taillight Stack (left) & Front LED Headlights + Yellow Bus Plate (right)
    cv.vline(2, 19, 21, "red", 5)
    cv.vline(3, 19, 21, "red", 4)
    cv.px(3, 22, "orange", 4)
    cv.px(3, 23, "white", 5)

    cv.rect(89, 21, 92, 22, "white", 6)
    cv.px(89, 21, "orange", 4)
    cv.px(92, 22, "glass", 5)
    cv.rect(91, 23, 93, 24, "yellow", 5)  # Commercial yellow license plate corner
    cv.px(90, 24, "yellow", 4)             # Fog lamp

    # 9px Heavy-Duty Transit Wheels (rear dual cx=23, front steer cx=69)
    draw_heavy_wheel(cv, 23, dual_rear=True)
    draw_heavy_wheel(cv, 69, dual_rear=False)
    return cv


# ---------------------------------------------------------------------------
# Shared Nose-View Helper & 7-8. car-nose (32x48, 2x3)
# ---------------------------------------------------------------------------

def draw_car_nose_base(
    cv: Canvas,
    *,
    body_ramp: str,
    c_outline: int,
    c_dark: int,
    c_mid: int,
    c_lit: int,
    c_spec: int,
    commercial_plate: bool,
    taxi_sign: bool,
) -> None:
    """Draw a 26px-wide (x=3..28) 3/4 front-parked Korean passenger sedan."""
    # Ground Contact Shadow & Right Drop Shadow (matching mc-prop-kr-porter-nose)
    cv.rect(4, 45, 28, 46, "asphalt", 0)
    cv.hline(5, 29, 46, "asphalt", 1)
    cv.vline(29, 13, 45, "asphalt", 1)

    # 1. Rear Trunk Deck visible in 3/4 top-down (y=5..9, x=5..26)
    cv.hline(7, 24, 5, body_ramp, c_outline)
    cv.hline(6, 25, 6, body_ramp, c_spec)
    cv.rect(5, 7, 26, 8, body_ramp, c_mid)
    cv.px(4, 7, body_ramp, c_outline)
    cv.px(27, 7, body_ramp, c_outline)
    cv.px(4, 8, body_ramp, c_outline)
    cv.px(27, 8, body_ramp, c_outline)
    # Subtle red rear taillight corner peeks
    cv.px(5, 7, "red", 4)
    cv.px(26, 7, "red", 3)

    # 2. Dark Rear Window (y=9..12, x=6..25) + Shark-Fin Antenna
    cv.rect(5, 9, 26, 12, body_ramp, c_mid)
    cv.rect(6, 9, 25, 12, "kuro", 0)
    cv.rect(7, 10, 24, 11, "glass", 1)
    cv.hline(9, 12, 10, "glass", 4)
    cv.hline(8, 11, 11, "glass", 3)
    cv.px(15, 9, "kuro", 2)
    cv.px(16, 9, body_ramp, c_spec)
    for y in range(9, 13):
        cv.px(4, y, body_ramp, c_outline)
        cv.px(27, y, body_ramp, c_outline)

    # 3. 3/4 Roof Top Plane (y=13..22, x=4..27) + Side Greenhouse Slivers
    for y in range(13, 23):
        cv.px(3, y, body_ramp, c_outline)
        cv.px(4, y, "glass", 2)             # Left side window sliver
        cv.px(5, y, body_ramp, c_spec)      # Left roof rail highlight
        cv.hline(6, 17, y, body_ramp, c_lit)
        cv.hline(18, 25, y, body_ramp, c_mid)
        cv.px(26, y, body_ramp, c_dark)     # Right roof rail shade
        cv.px(27, y, "glass", 1)            # Right side window sliver
        cv.px(28, y, body_ramp, c_outline)
        # Subtle longitudinal roof channel seams
        cv.px(7, y, body_ramp, c_mid)
        cv.px(24, y, body_ramp, c_dark)
    cv.hline(6, 25, 13, body_ramp, c_spec)
    cv.hline(6, 25, 22, body_ramp, c_spec)  # Front roof header highlight

    # Optional Iconic Seoul '택시' Lit Roof Sign (y=14..19, x=10..21)
    if taxi_sign:
        # Soft bottom-right roof shadow under sign
        cv.hline(11, 22, 19, body_ramp, c_dark)
        cv.vline(22, 15, 19, body_ramp, c_dark)
        cv.hline(11, 20, 14, "steel", 3)
        cv.rect(10, 15, 21, 18, "cream", 6)
        cv.hline(10, 21, 18, "cream", 4)
        cv.hline(10, 21, 19, "kuro", 1)     # Rubber mounting base
        # Blue end-caps & crisp '택시' pixel strokes
        cv.vline(10, 15, 17, "blue", 3)
        cv.vline(21, 15, 17, "blue", 2)
        for gx in (13, 14, 17, 18):
            cv.px(gx, 16, "blue", 3)
        cv.px(13, 17, "blue", 2)
        cv.px(18, 17, "blue", 2)

    # 4. Raked Front Windshield (y=23..31, x=4..27) + Side Mirrors
    cv.rect(4, 23, 27, 31, "kuro", 0)
    for y in range(24, 31):
        dy = y - 24
        cv.px(3, y, body_ramp, c_outline)
        cv.px(4, y, body_ramp, c_lit)       # Left A-pillar
        cv.px(27, y, body_ramp, c_dark)     # Right A-pillar
        cv.px(28, y, body_ramp, c_outline)
        for x in range(5, 27):
            cv.px(x, y, "glass", 2 if y <= 26 else 1)
            # Twin crisp diagonal sky reflections matching porter-nose!
            s1 = (x - 6) + dy
            if s1 in (4, 5, 6):
                cv.px(x, y, "glass", 6 if s1 == 5 else 5)
            elif s1 in (10, 11):
                cv.px(x, y, "glass", 5 if s1 == 10 else 4)

    # Interior rearview mirror, LHD steering wheel hump & wiper blades
    cv.hline(14, 17, 24, "kuro", 1)
    cv.hline(19, 23, 29, "kuro", 2)  # LHD driver steering wheel rim
    cv.hline(19, 23, 30, "kuro", 0)
    cv.hline(7, 13, 31, "kuro", 0)
    cv.hline(16, 24, 31, "kuro", 0)

    # Taxi glowing green vacant ('빈차') indicator dot in passenger corner!
    if taxi_sign:
        cv.rect(7, 29, 8, 30, "foliage", 5)
        cv.px(7, 29, "foliage", 6)

    # Side Mirrors sticking out at x=1..3 and x=28..30 (y=26..29)
    cv.hline(2, 3, 26, "kuro", 0)
    cv.rect(1, 27, 3, 29, "kuro", 0)
    cv.px(1, 27, body_ramp, c_lit)
    cv.px(2, 27, body_ramp, c_spec)
    cv.px(2, 28, body_ramp, c_mid)

    cv.hline(28, 29, 26, "kuro", 0)
    cv.rect(28, 27, 30, 29, "kuro", 0)
    cv.px(29, 27, body_ramp, c_mid)
    cv.px(29, 28, body_ramp, c_dark)

    # 5. Sculpted Hood (y=32..38, x=3..28)
    cv.hline(4, 27, 32, body_ramp, c_spec)
    for y in range(33, 39):
        cv.px(3, y, body_ramp, c_outline)
        cv.hline(4, 7, y, body_ramp, c_lit)
        cv.px(8, y, body_ramp, c_spec)      # Left hood power crease
        cv.hline(9, 18, y, body_ramp, c_lit if y <= 35 else c_mid)
        cv.hline(19, 22, y, body_ramp, c_mid)
        cv.px(23, y, body_ramp, c_dark)     # Right hood power crease
        cv.hline(24, 27, y, body_ramp, c_dark if y >= 36 else c_mid)
        cv.px(28, y, body_ramp, c_outline)
    # Hood manufacturer emblem at (15..16, 37)
    cv.hline(15, 16, 37, "steel", 6)

    # 6. Front Fascia: Angular LED Headlights, Hexagonal Grille & Korean License Plate (y=39..43)
    for y in range(39, 44):
        cv.px(3, y, body_ramp, c_outline)
        cv.px(28, y, body_ramp, c_outline)
        cv.hline(4, 27, y, body_ramp, c_mid if y <= 40 else c_dark)

    # Left & Right Sharp LED Headlights (x=4..8 and x=23..27, y=38..40)
    cv.hline(4, 8, 38, "white", 6)
    cv.px(4, 38, "orange", 4)
    cv.rect(4, 39, 8, 40, "glass", 5)
    cv.hline(5, 7, 39, "white", 6)
    cv.px(8, 40, "glass", 2)

    cv.hline(23, 27, 38, "white", 6)
    cv.px(27, 38, "orange", 4)
    cv.rect(23, 39, 27, 40, "glass", 5)
    cv.hline(24, 26, 39, "white", 6)
    cv.px(23, 40, "glass", 2)

    # Dark Parametric / Hexagonal Grille (x=9..22, y=39..43)
    cv.rect(9, 39, 22, 43, "kuro", 0)
    for gy in (39, 40):
        for gx in range(10, 22):
            cv.px(gx, gy, "steel" if (gx + gy) % 2 == 0 else "kuro", 2 if (gx + gy) % 2 == 0 else 1)

    # Korean Front License Plate (x=11..20, y=41..42)
    if commercial_plate:
        # Yellow Korean commercial taxi license plate
        cv.rect(11, 41, 20, 42, "yellow", 5)
        cv.hline(11, 20, 42, "yellow", 4)
        for px_x in (12, 14, 17, 19):
            cv.px(px_x, 41, "kuro", 1)
    else:
        # Crisp white modern Korean passenger license plate with blue left strip
        cv.rect(11, 41, 20, 42, "white", 6)
        cv.vline(11, 41, 42, "blue", 3)
        for px_x in (13, 15, 17, 19):
            cv.px(px_x, 41, "kuro", 2)

    # Lower bumper corner intakes & splitter lip (y=42..43)
    cv.rect(4, 42, 7, 43, "kuro", 1)
    cv.px(5, 42, "yellow", 4)
    cv.rect(24, 42, 27, 43, "kuro", 1)
    cv.px(26, 42, "yellow", 4)
    cv.hline(9, 22, 43, "steel", 3)

    # 7. Front Tires (x=3..7 and x=24..28, y=43..46)
    cv.rect(3, 43, 7, 46, "kuro", 0)
    cv.vline(4, 43, 45, "kuro", 2)
    cv.vline(5, 44, 45, "kuro", 1)

    cv.rect(24, 43, 28, 46, "kuro", 0)
    cv.vline(25, 43, 45, "kuro", 2)
    cv.vline(26, 44, 45, "kuro", 1)

    # Dark underbody shadow bar between tires at y=44
    cv.hline(8, 23, 44, "kuro", 0)


def gen_sedan_gray_nose(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    cv = Canvas(32, 48, ramps)
    draw_car_nose_base(
        cv,
        body_ramp="ibushi",
        c_outline=0,
        c_dark=3,
        c_mid=4,
        c_lit=5,
        c_spec=6,
        commercial_plate=False,
        taxi_sign=False,
    )
    return cv


def gen_taxi_orange_nose(ramps: dict[str, list[tuple[int, int, int]]]) -> Canvas:
    cv = Canvas(32, 48, ramps)
    draw_car_nose_base(
        cv,
        body_ramp="orange",
        c_outline=0,
        c_dark=2,
        c_mid=3,
        c_lit=4,
        c_spec=5,
        commercial_plate=True,
        taxi_sign=True,
    )
    return cv


def main() -> None:
    ramps = load_ramps(PALETTE_PATH)
    targets = [
        ("mc-prop-kr-sedan-white-r.png", gen_sedan_white_r),
        ("mc-prop-kr-sedan-black-l.png", gen_sedan_black_l),
        ("mc-prop-kr-taxi-orange-r.png", gen_taxi_orange_r),
        ("mc-prop-kr-suv-navy-l.png", gen_suv_navy_l),
        ("mc-prop-kr-bongo-white-l.png", gen_bongo_white_l),
        ("mc-prop-kr-city-bus-r.png", gen_city_bus_r),
        ("mc-prop-kr-sedan-gray-nose.png", gen_sedan_gray_nose),
        ("mc-prop-kr-taxi-orange-nose.png", gen_taxi_orange_nose),
    ]
    for filename, builder in targets:
        cv = builder(ramps)
        out_path = OUT_DIR / filename
        cv.save(out_path)
        print(f"Wrote {out_path.relative_to(ROOT)} ({cv.w}x{cv.h})")


if __name__ == "__main__":
    main()
