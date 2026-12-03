#!/usr/bin/env python3
"""1-pass Carbon Medium generator for c18_sf_bldgs2 (6 sci-fi station modules & structures)."""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"

with PALETTE_PATH.open("r", encoding="utf-8") as f:
    RAMPS: dict[str, list[str]] = json.load(f)["ramps"]


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    hex_s = RAMPS[ramp][idx]
    return (int(hex_s[1:3], 16), int(hex_s[3:5], 16), int(hex_s[5:7], 16), 255)


TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                row[x] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def chamfer_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ch: int,
        fill_col: tuple[int, int, int, int],
        outline_tl: tuple[int, int, int, int] | None = None,
        outline_br: tuple[int, int, int, int] | None = None,
    ) -> None:
        def inside(x: int, y: int) -> bool:
            if not (x0 <= x <= x1 and y0 <= y <= y1):
                return False
            dx = min(x - x0, x1 - x)
            dy = min(y - y0, y1 - y)
            if dx < ch and dy < ch and (dx + dy) < ch:
                return False
            return True

        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if not inside(x, y):
                    continue
                is_edge = (
                    not inside(x - 1, y)
                    or not inside(x + 1, y)
                    or not inside(x, y - 1)
                    or not inside(x, y + 1)
                )
                if is_edge and (outline_tl is not None or outline_br is not None):
                    if (not inside(x + 1, y) or not inside(x, y + 1)) and outline_br is not None:
                        self.set(x, y, outline_br)
                    elif outline_tl is not None:
                        self.set(x, y, outline_tl)
                    else:
                        self.set(x, y, fill_col)
                else:
                    self.set(x, y, fill_col)

    def hazard_band(self, x0: int, y0: int, x1: int, y1: int, period: int = 3, right_shade_x: int = 999) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                stripe = ((x + y) // period) % 2 == 0
                if stripe:
                    col = C("yellow", 3) if x >= right_shade_x else C("yellow", 4)
                else:
                    col = C("kuro", 0) if x >= right_shade_x else C("kuro", 1)
                self.set(x, y, col)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        im.putdata(flat)
        im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. sf-ogv2-hab-module.png (64x48, 4x3)
# ---------------------------------------------------------------------------
def build_hab_module() -> Canvas:
    c = Canvas(64, 48)
    sh = C("ink", 0)

    # Ground shadow (bottom-right opaque)
    c.rect(6, 45, 60, 46, sh)
    c.rect(58, 14, 61, 45, sh)
    c.rect(59, 12, 60, 14, sh)
    c.set(62, 43, sh)
    c.set(62, 44, sh)

    # Lower steel chassis & leveling feet (y=41..45)
    c.chamfer_rect(3, 41, 58, 44, 1, C("steel", 2), C("kuro", 2), C("kuro", 1))
    for fx in (6, 26, 50):
        c.rect(fx, 43, fx + 5, 45, C("steel", 3))
        c.hline(fx, fx + 5, 43, C("steel", 5))
        c.hline(fx, fx + 5, 45, C("kuro", 1))
        c.vline(fx + 5, 43, 45, C("kuro", 1))

    # Main facade hull (x=2..59, y=18..42) with rounded prefab vertical corners
    c.rect(2, 18, 59, 42, C("white", 5))
    # Rounded/chamfered left vertical corner column
    c.vline(2, 19, 41, C("coolwhite", 1))
    c.vline(3, 19, 41, C("white", 6))
    c.vline(4, 19, 41, C("white", 6))
    c.vline(5, 19, 41, C("white", 5))
    # Right shaded facade transition + rounded right corner column
    c.rect(34, 19, 54, 41, C("white", 4))
    c.rect(48, 19, 55, 41, C("coolwhite", 4))
    c.vline(56, 19, 41, C("coolwhite", 3))
    c.vline(57, 19, 41, C("coolwhite", 2))
    c.vline(58, 19, 41, C("kawara", 3))
    c.vline(59, 19, 41, C("kuro", 1))
    c.hline(3, 58, 42, C("kuro", 2))

    # Eave overhang shadow on top of facade
    c.hline(3, 58, 19, C("coolwhite", 1))
    c.hline(3, 58, 20, C("coolwhite", 3))

    # Colony blue/slate identification trim band across hull (y=31..33)
    c.hline(4, 57, 31, C("blue", 4))
    c.hline(4, 57, 32, C("blue", 3))
    c.hline(4, 57, 33, C("coolwhite", 2))
    c.hline(48, 57, 31, C("blue", 3))
    c.hline(48, 57, 32, C("blue", 2))

    # Structural center rib & panel seams
    c.vline(32, 20, 41, C("coolwhite", 2))
    c.vline(33, 20, 41, C("white", 6))
    c.vline(7, 20, 41, C("coolwhite", 3))
    c.vline(54, 20, 41, C("coolwhite", 2))

    # Module stencil badge on upper-left wall
    c.rect(6, 23, 8, 25, C("orange", 4))
    c.set(6, 23, C("yellow", 5))
    c.set(8, 25, C("orange", 2))

    # Left Bay: Recessed Glowing Amber Viewport (x=10..29, y=22..35)
    c.chamfer_rect(10, 22, 29, 35, 2, C("kuro", 1), C("kuro", 1), C("steel", 3))
    c.chamfer_rect(11, 23, 28, 34, 1, C("orange", 3), C("orange", 2), C("yellow", 4))
    # Warm cabin lighting gradient inside viewport
    c.rect(12, 24, 27, 26, C("yellow", 5))
    c.rect(12, 27, 27, 29, C("yellow", 4))
    c.rect(12, 30, 27, 32, C("orange", 4))
    c.rect(12, 33, 27, 33, C("orange", 3))
    # Interior cozy silhouettes (plant + desk terminal)
    c.rect(13, 31, 15, 33, C("brick", 3))
    c.rect(13, 29, 15, 30, C("foliage", 4))
    c.set(14, 28, C("foliage", 5))
    c.rect(21, 31, 26, 33, C("cha", 2))
    c.rect(22, 28, 25, 30, C("teal", 4))
    c.set(23, 29, C("glass", 6))
    # Window mullion & crisp specular streak
    c.vline(19, 24, 33, C("kuro", 2))
    c.line(13, 25, 16, 28, C("white", 6))
    c.line(21, 25, 23, 27, C("white", 6))
    # Projecting window sill
    c.hline(10, 29, 35, C("white", 6))
    c.hline(11, 29, 36, C("coolwhite", 1))

    # Lower under-window inspection vent panel (x=12..27, y=38..40)
    c.rect(12, 38, 27, 40, C("coolwhite", 2))
    c.hline(12, 27, 38, C("steel", 3))
    for vx in range(14, 26, 3):
        c.hline(vx, vx + 1, 39, C("kuro", 1))

    # Right Bay: Sealed Airlock Hatch Door (x=35..52, y=21..43)
    c.chamfer_rect(35, 21, 52, 43, 2, C("steel", 2), C("kuro", 1), C("kuro", 1))
    c.chamfer_rect(36, 22, 51, 42, 2, C("steel", 3), C("steel", 5), C("kuro", 2))
    # Overhead clearance LED
    c.hline(41, 46, 22, C("green", 4))
    c.hline(42, 45, 22, C("green", 5))
    # Twin recessed pressure leaves
    c.rect(38, 24, 43, 41, C("steel", 5))
    c.rect(38, 33, 43, 41, C("steel", 4))
    c.rect(45, 24, 49, 41, C("steel", 4))
    c.rect(45, 33, 49, 41, C("steel", 3))
    c.vline(44, 24, 41, C("kuro", 1))
    # Upper peep viewport on hatch
    c.rect(40, 26, 47, 28, C("navy", 0))
    c.hline(41, 46, 27, C("yellow", 4))
    c.set(42, 27, C("white", 6))
    # Central yellow wheel lock
    c.rect(42, 32, 46, 35, C("kuro", 1))
    c.rect(43, 32, 45, 34, C("yellow", 4))
    c.set(43, 32, C("yellow", 5))
    # Door threshold hazard strip + steel entry step
    c.hazard_band(38, 40, 49, 41, period=2)
    c.rect(35, 43, 52, 45, C("steel", 4))
    c.hline(35, 52, 43, C("steel", 6))
    c.hline(35, 52, 45, C("kuro", 1))
    for sx in range(37, 51, 3):
        c.set(sx, 44, C("steel", 2))
    # Side access keypad
    c.rect(53, 30, 54, 33, C("kuro", 1))
    c.set(53, 31, C("teal", 5))
    c.set(54, 32, C("green", 5))

    # -----------------------------------------------------------------------
    # 3/4 Beveled Roof Deck (y=3..18, 16px = 34% height)
    # -----------------------------------------------------------------------
    c.chamfer_rect(2, 3, 59, 18, 3, C("white", 5), C("coolwhite", 1), C("kuro", 1))
    # Sunlit bevel highlights on outer collar
    c.hline(5, 55, 4, C("white", 6))
    c.vline(3, 6, 15, C("white", 6))
    c.vline(57, 6, 15, C("coolwhite", 3))
    c.vline(58, 6, 15, C("kawara", 3))
    # Front projecting cornice (y=16..18)
    c.hline(4, 57, 16, C("white", 6))
    c.hline(3, 58, 17, C("coolwhite", 3))
    c.hline(4, 57, 18, C("kawara", 1))

    # Recessed slate equipment deck (x=6..55, y=6..15)
    c.chamfer_rect(6, 6, 55, 15, 2, C("kawara", 3), C("kawara", 1), C("kawara", 4))
    c.hline(8, 53, 7, C("kawara", 2))
    c.vline(7, 7, 14, C("kawara", 2))
    c.vline(31, 7, 15, C("kawara", 2))
    c.hline(7, 54, 11, C("kawara", 2))

    # Left Roof Feature: Angled Solar Panel Array (x=8..29, y=6..14)
    c.rect(9, 7, 30, 15, C("kuro", 1))  # crisp roof shadow
    c.rect(8, 6, 29, 14, C("coolwhite", 5))
    c.hline(8, 29, 14, C("steel", 3))
    c.vline(29, 6, 14, C("steel", 3))
    c.rect(9, 7, 28, 13, C("navy", 1))
    c.rect(9, 7, 28, 9, C("blue", 2))
    c.rect(9, 10, 28, 12, C("blue", 3))
    # Solar cell busbars & specular glints
    c.hline(9, 28, 10, C("coolwhite", 4))
    c.vline(15, 7, 13, C("coolwhite", 4))
    c.vline(22, 7, 13, C("coolwhite", 4))
    for gx, gy in ((10, 8), (11, 8), (17, 8), (24, 8), (11, 11), (18, 11)):
        c.set(gx, gy, C("glass", 5))
    c.set(10, 7, C("glass", 6))
    c.set(17, 7, C("glass", 6))

    # Right Roof Feature: Vent Dome + Coolant Pipes + Stub Antenna
    # Connecting pipes
    c.hline(30, 35, 9, C("steel", 5))
    c.hline(30, 35, 10, C("kuro", 1))
    c.hline(30, 35, 12, C("steel", 5))
    c.hline(30, 35, 13, C("kuro", 1))

    # Vent dome shadow & octagonal body (x=35..49, y=5..13)
    c.chamfer_rect(36, 6, 50, 14, 2, C("kuro", 1))
    c.chamfer_rect(35, 5, 49, 13, 2, C("coolwhite", 4), C("white", 6), C("kawara", 2))
    c.rect(37, 6, 43, 9, C("white", 6))
    c.rect(44, 6, 47, 10, C("coolwhite", 3))
    # Front vent louvers on dome
    c.rect(38, 10, 46, 12, C("steel", 2))
    for lx in range(39, 46, 2):
        c.vline(lx, 10, 11, C("kuro", 1))
    c.set(47, 8, C("teal", 5))

    # Stub antenna at back-right (x=52, y=1..9)
    c.rect(51, 8, 53, 10, C("steel", 2))
    c.vline(52, 2, 8, C("steel", 5))
    c.vline(53, 4, 8, C("kuro", 1))
    c.set(52, 1, C("orange", 5))
    c.set(52, 2, C("orange", 4))

    return c


# ---------------------------------------------------------------------------
# 2. sf-ogv2-hab-module-3.png (96x64, 6x4)
# ---------------------------------------------------------------------------
def build_hab_module_3() -> Canvas:
    c = Canvas(96, 64)
    sh = C("ink", 0)

    # Ground shadows
    c.rect(4, 59, 92, 60, sh)
    c.rect(31, 60, 66, 62, sh)
    c.rect(91, 16, 94, 60, sh)
    c.rect(92, 14, 93, 16, sh)

    # Wing foundations (y=57..59)
    c.rect(2, 57, 91, 59, C("kuro", 1))
    c.hline(2, 90, 57, C("steel", 3))
    for fx in (5, 22, 70, 84):
        c.rect(fx, 57, fx + 4, 59, C("steel", 3))
        c.hline(fx, fx + 4, 57, C("steel", 5))

    # Left & Right Residential Wings Facade (y=21..56)
    c.rect(2, 21, 31, 56, C("white", 5))
    c.rect(64, 21, 91, 56, C("white", 4))
    c.rect(82, 21, 91, 56, C("coolwhite", 4))
    # Wing eave shadow
    c.hline(3, 30, 22, C("coolwhite", 1))
    c.hline(65, 90, 22, C("coolwhite", 1))

    # Colony Blue Livery Stripes on Wings (upper y=24..26, lower y=48..49)
    for wx0, wx1, shade in ((3, 30, 0), (65, 90, 1)):
        c.hline(wx0, wx1, 24, C("blue", 4 - shade))
        c.hline(wx0, wx1, 25, C("blue", 3 - shade))
        c.hline(wx0, wx1, 26, C("blue", 2))
        c.hline(wx0, wx1, 48, C("blue", 3 - shade))
        c.hline(wx0, wx1, 49, C("blue", 2))

    # Wing unit numbers on blue band
    c.rect(8, 24, 9, 25, C("white", 6))
    c.set(11, 24, C("white", 6))
    c.set(11, 25, C("white", 6))
    c.rect(83, 24, 85, 25, C("white", 5))

    # Helper for rich warm residential bay windows
    def draw_res_window(x0: int, x1: int, y0: int, y1: int, variant: int) -> None:
        c.chamfer_rect(x0, y0, x1, y1, 2, C("navy", 0), C("kuro", 1), C("steel", 3))
        c.rect(x0 + 2, y0 + 2, x1 - 2, y0 + 4, C("yellow", 5))
        c.rect(x0 + 2, y0 + 5, x1 - 2, y0 + 9, C("cream", 5))
        c.rect(x0 + 2, y0 + 10, x1 - 2, y1 - 2, C("orange", 4))
        # Cozy interior furniture
        mid = (x0 + x1) // 2
        if variant == 0:
            # Left bay: lamp, bookshelf, green plant
            c.rect(x0 + 3, y1 - 5, x0 + 6, y1 - 2, C("cha", 3))
            c.rect(x0 + 4, y1 - 7, x0 + 5, y1 - 6, C("yellow", 5))
            c.rect(x1 - 6, y1 - 4, x1 - 4, y1 - 2, C("brick", 3))
            c.rect(x1 - 6, y1 - 6, x1 - 4, y1 - 5, C("foliage", 4))
            c.set(x1 - 5, y1 - 7, C("foliage", 5))
        else:
            # Right bay: wall monitor, desk, hanging plant
            c.rect(x0 + 3, y0 + 4, x0 + 5, y0 + 6, C("foliage", 4))
            c.rect(x0 + 3, y1 - 4, x0 + 7, y1 - 2, C("cha", 2))
            c.rect(x1 - 7, y0 + 6, x1 - 4, y0 + 9, C("teal", 4))
            c.set(x1 - 6, y0 + 7, C("glass", 6))
            c.rect(x1 - 7, y1 - 3, x1 - 3, y1 - 2, C("cha", 3))
        # Mullion crossbars & glass glints
        c.vline(mid, y0 + 2, y1 - 2, C("kuro", 1))
        c.hline(x0 + 2, x1 - 2, y0 + 7, C("cha", 2))
        c.line(x0 + 3, y0 + 3, x0 + 6, y0 + 6, C("white", 6))
        c.line(mid + 2, y0 + 3, mid + 4, y0 + 5, C("white", 6))
        # Sill
        c.hline(x0, x1, y1 + 1, C("white", 6))
        c.hline(x0 + 1, x1, y1 + 2, C("coolwhite", 2))

    draw_res_window(8, 27, 29, 44, 0)
    draw_res_window(68, 86, 29, 44, 1)

    # Lower sub-deck vents & status lights on wings (y=51..55)
    for vx0, vx1 in ((9, 26), (69, 85)):
        c.rect(vx0, 51, vx1, 55, C("coolwhite", 2))
        c.rect(vx0 + 1, 52, vx1 - 5, 54, C("steel", 2))
        for lx in range(vx0 + 2, vx1 - 5, 3):
            c.set(lx, 53, C("kuro", 1))
        c.rect(vx1 - 3, 52, vx1 - 2, 54, C("kuro", 1))
        c.set(vx1 - 3, 52, C("orange", 4))
        c.set(vx1 - 2, 54, C("teal", 5))

    # 4 Structural Beveled Buttress Piers
    for px0, px1, is_right_outer in ((2, 6, False), (29, 33, False), (62, 66, False), (87, 91, True)):
        c.rect(px0, 21, px1, 57, C("coolwhite", 4) if not is_right_outer else C("coolwhite", 2))
        c.vline(px0, 21, 57, C("white", 6) if not is_right_outer else C("coolwhite", 3))
        c.vline(px1, 21, 57, C("kuro", 1) if is_right_outer else C("coolwhite", 2))
        if not is_right_outer:
            c.vline(px0 + 1, 21, 57, C("white", 5))
        for jy in (30, 40, 50):
            c.hline(px0 + 1, px1 - 1, jy, C("kawara", 3))

    # Central Projecting Atrium & Airlock Bay (x=32..63, y=22..61)
    c.rect(33, 22, 62, 58, C("white", 5))
    c.vline(32, 22, 59, C("white", 6))
    c.vline(63, 22, 59, C("kawara", 2))
    c.hline(33, 62, 23, C("coolwhite", 1))
    # Central Blue Livery Fascia
    c.hline(33, 62, 25, C("blue", 4))
    c.hline(33, 62, 26, C("blue", 3))
    c.hline(33, 62, 27, C("blue", 2))
    c.rect(46, 25, 49, 26, C("yellow", 5))

    # Central Atrium Transom Window (x=36..59, y=29..36)
    c.chamfer_rect(36, 29, 59, 36, 1, C("navy", 0), C("kuro", 1), C("steel", 3))
    c.rect(38, 31, 57, 32, C("yellow", 5))
    c.rect(38, 33, 57, 34, C("orange", 4))
    c.vline(44, 31, 34, C("kuro", 1))
    c.vline(51, 31, 34, C("kuro", 1))
    c.set(39, 31, C("white", 6))
    c.set(46, 31, C("white", 6))
    c.hline(36, 59, 37, C("white", 6))

    # Central Colony Airlock Portal (x=36..59, y=39..58)
    c.chamfer_rect(36, 39, 59, 58, 2, C("kuro", 1), C("kuro", 1), C("steel", 3))
    c.chamfer_rect(37, 40, 58, 57, 2, C("steel", 3), C("steel", 5), C("kuro", 2))
    c.hline(45, 50, 40, C("green", 5))
    # Twin titanium airlock doors
    c.rect(40, 42, 46, 57, C("steel", 5))
    c.rect(49, 42, 55, 57, C("steel", 4))
    c.rect(47, 42, 48, 57, C("kuro", 1))
    c.hline(40, 46, 49, C("blue", 3))
    c.hline(49, 55, 49, C("blue", 2))
    c.rect(45, 48, 50, 50, C("yellow", 4))
    c.rect(47, 48, 48, 50, C("kuro", 1))
    c.rect(42, 44, 45, 46, C("glass", 5))
    c.rect(50, 44, 53, 46, C("glass", 4))
    # Side keypad
    c.rect(56, 48, 57, 51, C("kuro", 1))
    c.set(56, 49, C("teal", 5))

    # Projecting 3-step Steel Entry Stair (x=33..62, y=58..61)
    c.rect(33, 58, 62, 61, C("steel", 4))
    for sy_tread in (58, 60):
        c.hline(34, 61, sy_tread, C("steel", 6))
        c.hline(34, 61, sy_tread + 1, C("kuro", 1))
    c.rect(33, 57, 35, 61, C("coolwhite", 4))
    c.rect(60, 57, 62, 61, C("coolwhite", 2))

    # -----------------------------------------------------------------------
    # Terraced Sunlit Rooftop (Wings y=5..21, Central Penthouse y=2..22)
    # -----------------------------------------------------------------------
    # Left & Right Wing Roofs
    for rx0, rx1, is_r in ((2, 30, False), (65, 91, True)):
        c.chamfer_rect(rx0, 5, rx1, 21, 2, C("white", 5) if not is_r else C("coolwhite", 4), C("coolwhite", 1), C("kuro", 1))
        c.hline(rx0 + 2, rx1 - 2, 6, C("white", 6))
        # Recessed terrace slab
        c.rect(rx0 + 3, 7, rx1 - 3, 19, C("kawara", 4))
        c.hline(rx0 + 3, rx1 - 3, 7, C("kawara", 2))
        for gx in range(rx0 + 7, rx1 - 3, 6):
            c.vline(gx, 8, 19, C("kawara", 3))
        c.hline(rx0 + 3, rx1 - 3, 13, C("kawara", 3))
        # Walkway safety rail along front edge (y=16..19)
        for px in range(rx0 + 4, rx1 - 3, 5):
            c.vline(px, 16, 19, C("kuro", 2))
        c.hline(rx0 + 3, rx1 - 3, 16, C("white", 6))
        c.hline(rx0 + 3, rx1 - 3, 18, C("steel", 5))
        # Wing front cornice (y=20..21)
        c.hline(rx0 + 1, rx1 - 1, 20, C("white", 6))
        c.hline(rx0 + 1, rx1 - 1, 21, C("kawara", 2))

    # Twin HVAC Pods on Wing Roofs + Coolant Pipes
    for hx0 in (8, 70):
        c.rect(hx0 + 1, 9, hx0 + 16, 16, C("kuro", 1))  # shadow
        c.rect(hx0, 8, hx0 + 15, 12, C("white", 5))
        c.hline(hx0, hx0 + 15, 8, C("white", 6))
        c.rect(hx0, 13, hx0 + 15, 15, C("steel", 4))
        # Circular fan on top
        c.rect(hx0 + 2, 9, hx0 + 8, 11, C("kuro", 1))
        c.hline(hx0 + 3, hx0 + 7, 10, C("steel", 5))
        c.vline(hx0 + 5, 9, 11, C("steel", 5))
        # Control panel & front louvers
        c.rect(hx0 + 10, 9, hx0 + 13, 11, C("blue", 3))
        c.set(hx0 + 13, 9, C("green", 5))
        for lx in range(hx0 + 2, hx0 + 14, 3):
            c.hline(lx, lx + 1, 14, C("kuro", 1))
    # Coolant pipes connecting HVACs into central raised deck
    c.hline(24, 30, 10, C("coolwhite", 5))
    c.hline(24, 30, 11, C("kuro", 1))
    c.hline(65, 69, 10, C("coolwhite", 5))
    c.hline(65, 69, 11, C("kuro", 1))

    # Central Raised Atrium Roof Terrace (x=30..65, y=2..22)
    c.chamfer_rect(30, 2, 65, 22, 2, C("white", 5), C("coolwhite", 1), C("kuro", 1))
    c.hline(32, 63, 3, C("white", 6))
    c.vline(31, 4, 20, C("white", 6))
    c.rect(33, 5, 62, 19, C("coolwhite", 3))
    c.hline(33, 62, 5, C("kawara", 2))
    # Solar Atrium Skylight (x=36..59, y=6..14)
    c.rect(37, 7, 60, 15, C("kuro", 1))
    c.rect(36, 6, 59, 14, C("navy", 0))
    for sx in (37, 43, 49, 54):
        sw = 4 if sx < 54 else 4
        c.rect(sx, 7, sx + sw, 13, C("glass", 3))
        c.rect(sx, 7, sx + sw, 9, C("glass", 5))
        c.line(sx + 1, 8, sx + 3, 10, C("glass", 6))
    # Central roof walkway rail & projecting cornice
    for px in range(34, 62, 5):
        c.vline(px, 16, 19, C("kuro", 2))
    c.hline(33, 62, 16, C("white", 6))
    c.hline(31, 64, 20, C("white", 6))
    c.hline(31, 64, 21, C("blue", 3))
    c.hline(31, 64, 22, C("kawara", 1))

    return c


# ---------------------------------------------------------------------------
# 3. sf-ogv2-lab-module.png (80x64, 5x4)
# ---------------------------------------------------------------------------
def build_lab_module() -> Canvas:
    c = Canvas(80, 64)
    sh = C("ink", 0)

    # Ground shadows
    c.rect(5, 60, 76, 62, sh)
    c.rect(75, 18, 78, 61, sh)
    c.rect(76, 16, 77, 18, sh)

    # Foundation plinth (y=58..60)
    c.rect(2, 58, 75, 60, C("kuro", 1))
    c.hline(3, 74, 58, C("steel", 4))

    # Right Cryo-Utility & Airlock Bulkhead (x=49..75, y=22..58)
    c.rect(49, 22, 70, 58, C("coolwhite", 4))
    c.hline(50, 70, 23, C("coolwhite", 1))
    c.hline(50, 69, 26, C("teal", 3))
    c.hline(50, 69, 27, C("teal", 2))
    # Exterior vertical insulated Cryo-Column on far right (x=70..75, y=22..57)
    c.rect(70, 22, 75, 57, C("coolwhite", 3))
    c.vline(70, 22, 57, C("kuro", 2))
    c.vline(71, 22, 57, C("white", 6))
    c.vline(72, 22, 57, C("coolwhite", 5))
    c.vline(74, 22, 57, C("tile", 3))
    c.vline(75, 22, 57, C("kuro", 1))
    for cy_band in (28, 38, 48):
        c.hline(71, 74, cy_band, C("teal", 4))
        c.hline(71, 74, cy_band + 1, C("teal", 2))

    # Left Cleanroom Bio-Lab Hull (x=2..50, y=21..58)
    c.rect(2, 21, 50, 58, C("white", 5))
    c.vline(2, 22, 57, C("coolwhite", 1))
    c.vline(3, 22, 57, C("white", 6))
    c.vline(4, 22, 57, C("white", 6))
    c.vline(49, 22, 57, C("coolwhite", 3))
    c.vline(50, 22, 57, C("kawara", 2))
    c.hline(3, 49, 22, C("coolwhite", 1))

    # Cleanroom Cyan Livery Band (y=24..26)
    c.hline(4, 48, 24, C("glass", 5))
    c.hline(4, 48, 25, C("teal", 4))
    c.hline(4, 48, 26, C("teal", 2))

    # Wide Lit Bio-Lab Observation Window (x=8..45, y=29..47)
    c.chamfer_rect(8, 29, 45, 47, 2, C("navy", 0), C("kuro", 1), C("tile", 3))
    c.rect(10, 31, 43, 45, C("teal", 0))
    c.rect(10, 32, 43, 36, C("teal", 1))
    # Overhead cleanroom fluorescent bar
    c.hline(12, 41, 31, C("white", 6))
    c.hline(12, 41, 32, C("glass", 5))

    # Two Glowing Bio-Stasis Cylinders inside window (x=12..18, x=22..28)
    for bx, spec_ramp in ((12, "foliage"), (22, "orange")):
        c.rect(bx, 33, bx + 6, 45, C("teal", 3))
        c.rect(bx + 1, 34, bx + 4, 44, C("teal", 5))
        c.vline(bx + 2, 34, 44, C("glass", 6))
        c.hline(bx, bx + 6, 33, C("steel", 5))
        c.hline(bx, bx + 6, 44, C("steel", 4))
        c.hline(bx, bx + 6, 45, C("kuro", 1))
        # Specimen floating in cylinder
        c.rect(bx + 2, 38, bx + 4, 41, C(spec_ramp, 4))
        c.set(bx + 3, 37, C(spec_ramp, 5))

    # Right Lab Workstation inside window (x=31..42)
    c.rect(31, 41, 42, 42, C("white", 6))
    c.rect(31, 43, 42, 45, C("coolwhite", 2))
    # Dual glowing monitors + microscope
    c.rect(32, 36, 36, 39, C("blue", 4))
    c.rect(33, 37, 35, 38, C("glass", 6))
    c.vline(34, 40, 40, C("steel", 4))
    c.vline(39, 36, 40, C("white", 6))
    c.set(38, 38, C("teal", 5))
    c.hline(38, 40, 40, C("steel", 4))

    # Window mullions, reflections & sterile white sill
    c.vline(20, 31, 45, C("navy", 1))
    c.vline(30, 31, 45, C("navy", 1))
    c.line(11, 34, 14, 37, C("white", 6))
    c.line(33, 33, 36, 36, C("white", 6))
    c.hline(8, 45, 48, C("white", 6))
    c.hline(9, 45, 49, C("coolwhite", 2))

    # Lower Cleanroom Diagnostic Panel & Science Emblem (y=51..56)
    c.rect(9, 51, 15, 56, C("teal", 1))
    c.rect(10, 52, 14, 55, C("teal", 4))
    c.set(12, 53, C("white", 6))
    c.set(11, 54, C("glass", 6))
    c.rect(18, 51, 44, 56, C("coolwhite", 3))
    for lx in range(20, 43, 4):
        c.hline(lx, lx + 2, 53, C("tile", 2))
        c.hline(lx, lx + 2, 55, C("tile", 2))

    # Sealed Decontamination Blast Door on Right Bulkhead (x=52..68, y=31..60)
    c.chamfer_rect(52, 31, 68, 58, 2, C("kuro", 1), C("kuro", 1), C("steel", 3))
    c.hline(56, 64, 32, C("glass", 6))
    c.chamfer_rect(54, 34, 66, 57, 1, C("coolwhite", 4), C("white", 6), C("steel", 3))
    c.rect(59, 37, 61, 43, C("navy", 0))
    c.vline(60, 38, 42, C("teal", 5))
    c.set(60, 38, C("glass", 6))
    # Heavy horizontal blast locking bars
    for by in (46, 51):
        c.hline(55, 65, by, C("steel", 6))
        c.hline(55, 65, by + 1, C("kuro", 2))
    c.hazard_band(54, 55, 66, 56, period=2)
    c.rect(52, 58, 68, 60, C("steel", 4))
    c.hline(52, 68, 58, C("steel", 6))
    c.hline(52, 68, 60, C("kuro", 1))

    # -----------------------------------------------------------------------
    # Sunlit 3/4 Roof Deck (Left y=4..21, Right y=6..21) + Cryo Pipes & Sensor Array
    # -----------------------------------------------------------------------
    # Right bulkhead roof
    c.chamfer_rect(49, 6, 75, 21, 2, C("coolwhite", 4), C("coolwhite", 1), C("kuro", 1))
    c.rect(51, 8, 72, 19, C("tile", 2))
    c.hline(50, 74, 20, C("white", 5))
    c.hline(50, 74, 21, C("kawara", 2))

    # Left cleanroom roof
    c.chamfer_rect(2, 4, 50, 21, 3, C("white", 5), C("coolwhite", 1), C("kuro", 1))
    c.hline(5, 47, 5, C("white", 6))
    c.vline(3, 7, 18, C("white", 6))
    c.chamfer_rect(6, 7, 46, 18, 2, C("tile", 3), C("tile", 1), C("tile", 4))
    for gx in (16, 28, 38):
        c.vline(gx, 8, 18, C("tile", 2))
    # Front roof cornice with cyan line
    c.hline(4, 49, 19, C("white", 6))
    c.hline(4, 49, 20, C("teal", 4))
    c.hline(4, 49, 21, C("kawara", 1))

    # Pressurized Horizontal Cryo-Dewar Tank (x=8..27, y=6..14)
    c.rect(9, 13, 28, 15, C("kuro", 1))  # shadow
    c.chamfer_rect(8, 6, 27, 13, 2, C("coolwhite", 4), C("white", 6), C("tile", 2))
    c.hline(10, 25, 7, C("white", 6))
    c.hline(10, 25, 8, C("white", 6))
    c.hline(9, 26, 11, C("coolwhite", 3))
    c.hline(10, 25, 12, C("tile", 3))
    # End caps & saddle straps
    c.vline(9, 7, 12, C("teal", 4))
    c.vline(26, 7, 12, C("teal", 3))
    c.vline(13, 6, 14, C("steel", 3))
    c.vline(22, 6, 14, C("steel", 3))
    c.rect(17, 8, 18, 10, C("teal", 5))
    c.set(17, 8, C("glass", 6))

    # Cryo-Manifold Box (x=37..45, y=8..16) & Twin Frost-Cyan Coolant Pipes
    c.rect(38, 9, 46, 17, C("kuro", 1))
    c.rect(37, 8, 45, 15, C("coolwhite", 5))
    c.rect(39, 10, 43, 13, C("teal", 4))
    c.set(40, 11, C("glass", 6))

    # Twin cryo pipes from tank -> manifold -> right bulkhead cryo-column
    for py in (9, 13):
        c.hline(27, 37, py, C("glass", 6))
        c.hline(27, 37, py + 1, C("teal", 3))
        c.hline(46, 71, py + 2, C("glass", 6))
        c.hline(46, 71, py + 3, C("teal", 3))
        c.vline(32, py, py + 1, C("white", 6))
        c.vline(54, py + 2, py + 3, C("white", 6))
    # Bend down into exterior cryo-column at x=71..73
    c.rect(71, 11, 73, 22, C("coolwhite", 5))
    c.vline(73, 11, 22, C("teal", 3))

    # Elevated Sensor Array on Right Roof (x=55..70, y=1..17)
    c.rect(60, 15, 65, 17, C("kuro", 1))
    c.vline(61, 2, 16, C("steel", 5))
    c.vline(62, 2, 16, C("kuro", 1))
    c.line(59, 16, 61, 10, C("steel", 4))
    c.line(64, 16, 62, 10, C("kuro", 2))
    # Parabolic radar dish facing upper-left (x=54..60, y=3..9)
    c.chamfer_rect(55, 3, 60, 9, 2, C("coolwhite", 4), C("white", 6), C("tile", 2))
    c.vline(56, 4, 8, C("white", 6))
    c.line(54, 5, 57, 6, C("teal", 4))
    c.set(54, 5, C("glass", 6))
    # Crossbar optical/weather sensors
    c.hline(63, 69, 6, C("steel", 5))
    c.rect(67, 4, 69, 6, C("teal", 5))
    c.set(68, 4, C("glass", 6))
    c.set(61, 1, C("orange", 5))

    return c


# ---------------------------------------------------------------------------
# 4. sf-ogv2-reactor-building.png (80x64, 5x4)
# ---------------------------------------------------------------------------
def build_reactor_building() -> Canvas:
    c = Canvas(80, 64)
    sh = C("ink", 0)

    # Ground shadow
    c.rect(4, 60, 76, 62, sh)
    c.rect(75, 20, 78, 61, sh)
    c.rect(76, 18, 77, 20, sh)

    # Heavy concrete/steel foundation plinth (y=58..60)
    c.rect(2, 58, 75, 60, C("kuro", 1))
    c.hline(3, 74, 58, C("steel", 4))

    # Main Reactor Hall Armored Facade (x=4..73, y=25..58)
    c.rect(4, 25, 73, 58, C("kuro", 2))
    c.rect(4, 25, 48, 58, C("steel", 2))

    # Upper & Lower Diagonal Hazard Stripes
    c.hazard_band(5, 27, 72, 29, period=3, right_shade_x=50)
    c.hazard_band(5, 56, 72, 57, period=3, right_shade_x=50)

    # Left & Right Sub-Bays: Glowing Plasma Conduit Slits & Radiator Fins
    for bx0, bx1 in ((10, 21), (56, 67)):
        c.rect(bx0, 31, bx1, 54, C("kuro", 1))
        # High-voltage warning plaque
        c.rect(bx0 + 1, 32, bx0 + 3, 34, C("yellow", 4))
        c.set(bx0 + 2, 33, C("orange", 3))
        # Vertical glowing cyan plasma busbar slit
        sx = bx0 + 5
        c.rect(sx - 1, 32, sx + 2, 46, C("navy", 0))
        c.vline(sx, 33, 45, C("glass", 6))
        c.vline(sx + 1, 33, 45, C("teal", 4))
        for clamp_y in (36, 40, 44):
            c.hline(sx - 1, sx + 2, clamp_y, C("steel", 4))
        # Heavy transformer cooling fins below
        for fy in range(48, 54, 2):
            c.hline(bx0 + 1, bx1 - 1, fy, C("steel", 3))

    # 4 Heavy Reinforced Sloped Buttress Piers
    for px0, px1, is_right in ((3, 9, False), (22, 28, False), (49, 55, False), (68, 74, True)):
        # Upper pier (y=25..41)
        c.rect(px0 + (1 if not is_right else 0), 25, px1 - (0 if not is_right else 1), 41, C("steel", 3) if is_right else C("steel", 4))
        # Flared lower pier (y=42..59)
        c.rect(px0, 42, px1, 59, C("steel", 2) if is_right else C("steel", 4))
        c.hline(px0, px1, 42, C("steel", 6) if not is_right else C("steel", 4))
        c.vline(px0, 42, 59, C("steel", 6) if not is_right else C("steel", 4))
        c.vline(px0 + 1, 25, 41, C("steel", 6) if not is_right else C("steel", 4))
        c.vline(px1, 25, 59, C("kuro", 1))
        for ry in (33, 46, 53):
            c.hline(px0 + 1, px1 - 1, ry, C("kuro", 2))
            c.set(px0 + 2, ry - 1, C("steel", 5))
            c.set(px1 - 2, ry - 1, C("kuro", 1))

    # Central Reactor Blast Airlock (x=29..48, y=31..61)
    # Armored hood
    c.chamfer_rect(28, 31, 49, 35, 1, C("steel", 4), C("steel", 6), C("kuro", 1))
    c.rect(37, 32, 40, 33, C("orange", 5))
    # Vault portal
    c.rect(29, 35, 48, 58, C("kuro", 1))
    c.chamfer_rect(31, 36, 46, 57, 2, C("steel", 3), C("steel", 5), C("kuro", 2))
    c.vline(38, 36, 57, C("kuro", 1))
    c.vline(39, 36, 57, C("steel", 5))
    # Central yellow radiation-vault locking wheel
    c.chamfer_rect(36, 44, 41, 49, 1, C("yellow", 4), C("yellow", 5), C("orange", 2))
    c.rect(38, 46, 39, 47, C("kuro", 1))
    # Twin vertical cyan telemetry bars flanking vault door
    c.vline(30, 39, 50, C("teal", 4))
    c.set(30, 39, C("glass", 6))
    c.vline(47, 39, 50, C("teal", 4))
    c.set(47, 39, C("glass", 6))
    # Grated entry ramp
    c.rect(29, 58, 48, 61, C("steel", 4))
    c.hline(29, 48, 58, C("steel", 6))
    c.hline(29, 48, 61, C("kuro", 1))
    for rx in range(31, 47, 3):
        c.hline(rx, rx + 1, 59, C("kuro", 2))

    # -----------------------------------------------------------------------
    # Heavy Sloped Steel Roof (y=7..26) + Skylight Dome + Twin Cooling Stacks
    # -----------------------------------------------------------------------
    c.chamfer_rect(3, 7, 74, 26, 4, C("steel", 4), C("kuro", 2), C("kuro", 1))
    # Sunlit left slope, mid deck, shaded right slope
    c.chamfer_rect(5, 8, 27, 23, 2, C("steel", 5))
    c.rect(26, 8, 51, 23, C("steel", 4))
    c.chamfer_rect(51, 8, 72, 23, 2, C("steel", 3))
    c.rect(63, 10, 72, 23, C("steel", 2))
    # Armored plate seams & front eave girder
    c.hline(6, 71, 15, C("kuro", 2))
    c.vline(25, 8, 23, C("kuro", 2))
    c.vline(52, 8, 23, C("kuro", 2))
    c.hline(4, 73, 24, C("steel", 6))
    c.hline(4, 73, 25, C("steel", 3))
    c.hline(4, 73, 26, C("kuro", 1))

    # Central Glowing Cyan Plasma Containment Skylight Dome (x=26..51, y=8..22)
    c.chamfer_rect(26, 9, 52, 23, 3, C("kuro", 1))  # shadow
    c.chamfer_rect(26, 8, 51, 22, 3, C("steel", 3), C("steel", 5), C("kuro", 1))
    #Glowing plasma core layers
    c.chamfer_rect(28, 10, 49, 20, 3, C("teal", 2))
    c.chamfer_rect(30, 11, 47, 19, 2, C("teal", 4))
    c.chamfer_rect(32, 12, 45, 18, 2, C("glass", 5))
    c.rect(35, 13, 42, 17, C("glass", 6))
    c.rect(37, 14, 40, 16, C("white", 6))
    # Geodesic steel containment ribs caging the skylight
    c.vline(38, 10, 20, C("kuro", 1))
    c.vline(39, 10, 20, C("steel", 4))
    c.hline(28, 49, 15, C("kuro", 1))
    c.line(30, 11, 34, 15, C("kuro", 1))
    c.line(47, 11, 43, 15, C("kuro", 1))
    for rx, ry in ((28, 9), (49, 9), (28, 21), (49, 21)):
        c.set(rx, ry, C("steel", 6))

    # Twin Cylindrical Cooling Stacks (Left x=8..22, Right x=55..69, y=1..18)
    for sx0 in (8, 55):
        # Roof collar + shadow
        c.chamfer_rect(sx0, 15, sx0 + 16, 19, 2, C("kuro", 0))
        c.chamfer_rect(sx0 - 1, 14, sx0 + 15, 18, 2, C("steel", 3), C("steel", 5), C("kuro", 1))
        # Vertical cylinder body (y=3..16, width 15: sx0..sx0+14)
        col_strip = [
            C("kuro", 2),
            C("steel", 4),
            C("steel", 6),
            C("coolwhite", 5),
            C("steel", 6),
            C("steel", 5),
            C("steel", 4),
            C("steel", 4),
            C("steel", 3),
            C("steel", 3),
            C("steel", 2),
            C("steel", 2),
            C("steel", 1),
            C("kuro", 1),
            C("kuro", 1),
        ]
        warn_strip = [
            C("red", 1),
            C("orange", 3),
            C("orange", 5),
            C("yellow", 5),
            C("orange", 4),
            C("orange", 4),
            C("orange", 3),
            C("red", 3),
            C("red", 3),
            C("red", 2),
            C("red", 2),
            C("red", 1),
            C("red", 1),
            C("kuro", 1),
            C("kuro", 1),
        ]
        for dx in range(15):
            for y in range(3, 17):
                if (dx in (0, 14)) and y in (3, 16):
                    continue
                c.set(sx0 + dx, y, warn_strip[dx] if y in (6, 7) else col_strip[dx])
        # Reinforcing steel ring at y=11
        c.hline(sx0 + 1, sx0 + 13, 11, C("kuro", 2))
        c.hline(sx0 + 2, sx0 + 6, 11, C("steel", 5))
        # Elliptical top rim & glowing exhaust bore (y=1..4)
        c.chamfer_rect(sx0, 1, sx0 + 14, 5, 2, C("steel", 5), C("steel", 6), C("kuro", 2))
        c.chamfer_rect(sx0 + 2, 2, sx0 + 12, 4, 1, C("kuro", 0))
        c.hline(sx0 + 4, sx0 + 10, 4, C("glass", 3))
        c.hline(sx0 + 5, sx0 + 8, 4, C("teal", 4))

    return c


# ---------------------------------------------------------------------------
# 5. sf-ogv2-radome-tower.png (48x64, 3x4)
# ---------------------------------------------------------------------------
def _geodesic_triangles() -> list[tuple[tuple[float, float, float], tuple[float, float, float], tuple[float, float, float]]]:
    """Generate 2-frequency subdivided icosahedron triangles rotated for 3/4 view."""
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    raw_verts = [
        (-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0),
        (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi),
        (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1),
    ]

    def norm(v: tuple[float, float, float]) -> tuple[float, float, float]:
        l = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
        return (v[0] / l, v[1] / l, v[2] / l)

    verts = [norm(v) for v in raw_verts]
    faces = [
        (0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11),
        (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
        (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9),
        (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1),
    ]

    tris = [(verts[a], verts[b], verts[d]) for (a, b, d) in faces]
    # Subdivide once (80 crisp geodesic facets on sphere -> ~40 visible on hemisphere!)
    sub: list[tuple[tuple[float, float, float], tuple[float, float, float], tuple[float, float, float]]] = []
    for v0, v1, v2 in tris:
        m01 = norm(((v0[0] + v1[0]) * 0.5, (v0[1] + v1[1]) * 0.5, (v0[2] + v1[2]) * 0.5))
        m12 = norm(((v1[0] + v2[0]) * 0.5, (v1[1] + v2[1]) * 0.5, (v1[2] + v2[2]) * 0.5))
        m20 = norm(((v2[0] + v0[0]) * 0.5, (v2[1] + v0[1]) * 0.5, (v2[2] + v0[2]) * 0.5))
        sub.extend([(v0, m01, m20), (v1, m12, m01), (v2, m20, m12), (m01, m12, m20)])

    # Rotate for 3/4 top-down camera (yaw=22 deg, pitch=-20 deg)
    yaw = math.radians(22.0)
    pitch = math.radians(-20.0)
    cy_r, sy_r = math.cos(yaw), math.sin(yaw)
    cp_r, sp_r = math.cos(pitch), math.sin(pitch)

    def rot(v: tuple[float, float, float]) -> tuple[float, float, float]:
        x, y, z = v
        # yaw around Y
        x1 = x * cy_r + z * sy_r
        z1 = -x * sy_r + z * cy_r
        # pitch around X (screen Y points down, so invert y)
        y_scr = -y
        y2 = y_scr * cp_r - z1 * sp_r
        z2 = y_scr * sp_r + z1 * cp_r
        return (x1, y2, z2)

    return [(rot(a), rot(b), rot(d)) for (a, b, d) in sub]


def build_radome_tower() -> Canvas:
    c = Canvas(48, 64)
    sh = C("ink", 0)

    # Octagonal Ground Shadow (bottom-right)
    c.chamfer_rect(8, 56, 45, 62, 3, sh)
    c.rect(37, 52, 43, 57, sh)

    # Flared Octagonal Steel/Concrete Plinth (x=6..39, y=58..61)
    c.chamfer_rect(6, 58, 39, 61, 2, C("steel", 3), C("steel", 5), C("kuro", 1))
    c.rect(7, 58, 15, 60, C("steel", 5))
    c.rect(30, 58, 38, 60, C("steel", 2))
    c.hline(8, 37, 61, C("kuro", 1))

    # Octagonal Armored Steel Pedestal (3 visible faces: Left x=9..15, Center x=16..29, Right x=30..36, y=38..58)
    c.vline(8, 39, 58, C("kuro", 2))
    c.rect(9, 39, 15, 58, C("coolwhite", 3))
    c.vline(9, 39, 58, C("white", 5))
    c.rect(16, 39, 29, 58, C("steel", 4))
    c.vline(16, 39, 58, C("coolwhite", 4))
    c.vline(29, 39, 58, C("kawara", 2))
    c.rect(30, 39, 36, 58, C("kawara", 2))
    c.vline(33, 40, 57, C("steel", 3))  # right power conduit
    c.vline(34, 40, 57, C("kuro", 1))
    c.vline(37, 39, 58, C("kuro", 1))
    # Horizontal armor rib & eave shadow under catwalk
    c.hline(9, 36, 39, C("kuro", 1))
    c.hline(9, 36, 40, C("kawara", 2))
    c.hline(9, 15, 48, C("steel", 4))
    c.hline(30, 36, 48, C("kuro", 2))

    # Service Airlock Hatch on Center Face (x=19..27, y=46..58)
    c.chamfer_rect(19, 46, 27, 58, 1, C("kuro", 1), C("kuro", 1), C("steel", 3))
    c.rect(20, 47, 26, 57, C("steel", 3))
    c.vline(20, 47, 56, C("steel", 5))
    c.rect(22, 49, 24, 51, C("navy", 0))
    c.set(23, 50, C("teal", 5))
    c.hazard_band(20, 56, 26, 57, period=2)
    c.set(28, 51, C("green", 5))

    # -----------------------------------------------------------------------
    # Faceted Spherical Geodesic Radome (center=(22.5, 21.5), R=15.3, y=6..35)
    # -----------------------------------------------------------------------
    cx, cy, rad = 22.5, 21.5, 15.3
    dome_ramp = [
        C("kawara", 2),     # 0 deepest bottom-right shade
        C("kawara", 3),     # 1
        C("coolwhite", 1),  # 2
        C("coolwhite", 2),  # 3
        C("coolwhite", 3),  # 4
        C("white", 4),      # 5
        C("white", 5),      # 6
        C("white", 6),      # 7 brightest upper-left facets
    ]

    tris = _geodesic_triangles()
    # Filter front-facing triangles and precompute 2D projections & flat shading tier
    lx, ly, lz = -0.52, -0.56, 0.64
    front_tris = []
    for idx, (v0, v1, v2) in enumerate(tris):
        # Centroid normal on unit sphere
        nx = (v0[0] + v1[0] + v2[0]) / 3.0
        ny = (v0[1] + v1[1] + v2[1]) / 3.0
        nz = (v0[2] + v1[2] + v2[2]) / 3.0
        nl = math.sqrt(nx * nx + ny * ny + nz * nz)
        nx, ny, nz = nx / nl, ny / nl, nz / nl
        if nz < -0.15:
            continue
        dot = max(0.0, min(1.0, (nx * lx + ny * ly + nz * lz + 0.28) / 1.22))
        tier = min(7, max(0, int(round(dot * 7.0))))
        p0 = (cx + v0[0] * rad, cy + v0[1] * rad)
        p1 = (cx + v1[0] * rad, cy + v1[1] * rad)
        p2 = (cx + v2[0] * rad, cy + v2[1] * rad)
        front_tris.append((nz, idx, tier, nx, ny, p0, p1, p2))
    front_tris.sort(key=lambda t: t[0])  # painter's order back-to-front

    tri_id_grid = [[-1 for _ in range(48)] for _ in range(64)]
    tier_grid = [[0 for _ in range(48)] for _ in range(64)]

    def bary_inside(px: float, py: float, a: tuple[float, float], b: tuple[float, float], d: tuple[float, float]) -> bool:
        def edge(p: tuple[float, float], q: tuple[float, float], r: tuple[float, float]) -> float:
            return (r[0] - p[0]) * (q[1] - p[1]) - (r[1] - p[1]) * (q[0] - p[0])

        e0 = edge(a, b, (px, py))
        e1 = edge(b, d, (px, py))
        e2 = edge(d, a, (px, py))
        return (e0 >= -0.05 and e1 >= -0.05 and e2 >= -0.05) or (e0 <= 0.05 and e1 <= 0.05 and e2 <= 0.05)

    for y in range(6, 36):
        for x in range(6, 40):
            dx = (x + 0.5 - cx) / rad
            dy = (y + 0.5 - cy) / rad
            r2 = dx * dx + dy * dy
            if r2 > 1.0:
                continue
            # Find topmost covering geodesic facet
            chosen_id = -1
            chosen_tier = 4
            chosen_nx, chosen_ny = dx, dy
            for _nz, tid, tier, nx, ny, p0, p1, p2 in front_tris:
                if bary_inside(x + 0.5, y + 0.5, p0, p1, p2):
                    chosen_id = tid
                    chosen_tier = tier
                    chosen_nx, chosen_ny = nx, ny
            if chosen_id == -1:
                # Fallback near silhouette rim
                sz = math.sqrt(max(0.0, 1.0 - r2))
                dot = max(0.0, min(1.0, (dx * lx + dy * ly + sz * lz + 0.28) / 1.22))
                chosen_tier = min(7, max(0, int(round(dot * 7.0))))
                chosen_id = 900 + chosen_tier
            tri_id_grid[y][x] = chosen_id
            tier_grid[y][x] = chosen_tier
            # Accent orange telemetry facet on upper-front-right & blue colony facet on lower-left
            if 0.18 < chosen_nx < 0.48 and -0.35 < chosen_ny < -0.02 and chosen_tier >= 4:
                c.set(x, y, C("orange", 4 if chosen_tier >= 5 else 3))
            elif -0.52 < chosen_nx < -0.22 and 0.05 < chosen_ny < 0.36 and chosen_tier >= 4:
                c.set(x, y, C("blue", 4 if chosen_tier >= 5 else 3))
            else:
                c.set(x, y, dome_ramp[chosen_tier])

    # Crisp 1px geodesic strut lines (1 step darker than local facet) + outer silhouette outline
    for y in range(6, 36):
        for x in range(6, 40):
            tid = tri_id_grid[y][x]
            if tid == -1:
                continue
            on_rim = (
                tri_id_grid[y - 1][x] == -1
                or tri_id_grid[y + 1][x] == -1
                or tri_id_grid[y][x - 1] == -1
                or tri_id_grid[y][x + 1] == -1
            )
            if on_rim:
                if (x - cx) + (y - cy) > 4.0:
                    c.set(x, y, C("kuro", 1))
                elif (x - cx) + (y - cy) > -3.0:
                    c.set(x, y, C("kawara", 2))
                else:
                    c.set(x, y, C("coolwhite", 1))
            else:
                # Internal geodesic facet boundary (check right & bottom neighbor so seams stay thin 1px)
                tr = tri_id_grid[y][x + 1]
                tb = tri_id_grid[y + 1][x]
                if (tr != -1 and tr != tid) or (tb != -1 and tb != tid):
                    local_t = tier_grid[y][x]
                    seam_t = max(0, local_t - 1) if local_t >= 5 else max(0, local_t - 1)
                    c.set(x, y, dome_ramp[seam_t])

    # Apex Dish Beacon on top of Radome (x=19..26, y=1..6)
    c.rect(19, 5, 26, 6, C("steel", 4))
    c.hline(20, 25, 5, C("white", 6))
    c.vline(22, 2, 5, C("steel", 5))
    c.vline(23, 2, 5, C("kuro", 2))
    c.set(22, 1, C("yellow", 5))
    c.set(23, 1, C("orange", 5))
    c.set(22, 2, C("orange", 4))

    # Octagonal Catwalk Ring & Railing around Dome Equator (x=5..40, y=31..38)
    c.chamfer_rect(5, 34, 40, 38, 2, C("steel", 4), C("steel", 6), C("kuro", 1))
    c.rect(6, 35, 14, 37, C("steel", 5))
    c.rect(30, 35, 39, 37, C("steel", 2))
    c.hline(6, 39, 38, C("kuro", 1))
    # Catwalk front guardrail posts & top rail
    for rx in (7, 12, 17, 22, 27, 32, 37):
        c.vline(rx, 32, 35, C("kuro", 2) if rx > 27 else C("steel", 3))
    c.hline(7, 29, 32, C("white", 6))
    c.hline(30, 38, 32, C("steel", 4))
    c.set(6, 33, C("white", 6))
    c.set(39, 33, C("steel", 3))

    # Side Microwave Relay Dish on Left Catwalk (x=2..8, y=27..33)
    c.chamfer_rect(3, 27, 8, 33, 2, C("coolwhite", 4), C("white", 6), C("kawara", 2))
    c.vline(4, 28, 32, C("white", 6))
    c.hline(2, 4, 29, C("steel", 5))
    c.set(2, 29, C("orange", 5))

    # Exterior Caged Ladder climbing Left-Front Pedestal up to Catwalk (x=12..16, y=34..59)
    c.vline(12, 34, 59, C("white", 5))
    c.vline(16, 34, 59, C("steel", 5))
    c.vline(17, 36, 59, C("kuro", 1))
    for ly in range(36, 59, 3):
        c.hline(13, 15, ly, C("coolwhite", 5))
        c.hline(13, 15, ly + 1, C("kuro", 2))
    # Safety cage hoops near top of ladder
    for hy in (35, 39, 43):
        c.hline(11, 16, hy, C("steel", 5))

    return c


# ---------------------------------------------------------------------------
# 6. sf-ogv2-vending-int.png (16x32, 1x2)
# ---------------------------------------------------------------------------
def build_vending_int() -> Canvas:
    c = Canvas(16, 32)
    sh = C("ink", 0)

    # Opaque bottom-right floor shadow
    c.rect(2, 31, 14, 31, sh)
    c.rect(14, 18, 15, 30, sh)
    c.set(14, 17, sh)

    # Outer cabinet silhouette (x=1..13, y=1..30)
    # 1. Beveled Sunlit 3/4 Steel Top (y=1..8, 8px = 27% height)
    c.hline(2, 12, 1, C("kawara", 3))
    c.rect(1, 2, 13, 8, C("coolwhite", 4))
    c.vline(1, 2, 8, C("white", 6))
    c.vline(13, 2, 8, C("kuro", 2))
    # Recessed sunlit top deck (x=2..12, y=2..6)
    c.rect(2, 2, 12, 6, C("steel", 5))
    c.rect(2, 2, 8, 4, C("coolwhite", 5))
    # Top micro-vent & status LED
    c.hline(7, 11, 3, C("kuro", 2))
    c.hline(7, 11, 5, C("steel", 4))
    c.set(3, 3, C("teal", 5))
    # Front beveled roof lip (y=7..8)
    c.hline(1, 12, 7, C("white", 6))
    c.set(13, 7, C("steel", 3))
    c.hline(1, 12, 8, C("blue", 3))
    c.set(13, 8, C("kuro", 1))

    # 2. Warm LED Header Marquee (y=9..11, x=1..13)
    c.vline(1, 9, 29, C("coolwhite", 4))
    c.vline(13, 9, 29, C("kuro", 1))
    c.rect(2, 9, 12, 11, C("orange", 2))
    c.hline(2, 12, 9, C("orange", 4))
    # Tiny glowing synth-coffee mug icon + bright LED text pips
    c.rect(3, 10, 4, 11, C("cream", 6))
    c.set(4, 9, C("yellow", 5))
    c.hline(6, 11, 10, C("yellow", 5))
    c.set(8, 10, C("orange", 3))
    c.set(10, 10, C("orange", 3))

    # 3. Glass Display Showcase (x=2..9, y=12..22) + Right Control Strip (x=10..12)
    c.rect(2, 12, 9, 22, C("navy", 0))
    c.hline(2, 9, 12, C("glass", 4))  # top showcase light
    # Shelf 1 (y=13..14 items, y=15 shelf)
    c.vline(3, 13, 14, C("red", 4))
    c.set(3, 13, C("red", 5))
    c.vline(5, 13, 14, C("teal", 4))
    c.set(5, 13, C("teal", 5))
    c.rect(7, 13, 8, 14, C("yellow", 4))
    c.set(7, 13, C("yellow", 5))
    c.hline(2, 9, 15, C("steel", 4))

    # Shelf 2 (y=16..17 items, y=18 shelf)
    c.rect(3, 16, 4, 17, C("pink", 4))
    c.set(3, 16, C("pink", 5))
    c.vline(6, 16, 17, C("green", 4))
    c.set(6, 16, C("green", 5))
    c.vline(8, 16, 17, C("blue", 4))
    c.set(8, 16, C("blue", 5))
    c.hline(2, 9, 18, C("steel", 4))

    # Shelf 3 (y=19..20 meal cubes, y=21 shelf)
    c.rect(3, 19, 4, 20, C("orange", 4))
    c.set(3, 19, C("cream", 6))
    c.rect(6, 19, 8, 20, C("coolwhite", 5))
    c.set(6, 19, C("white", 6))
    c.set(8, 20, C("teal", 4))
    c.hline(2, 9, 21, C("steel", 4))
    c.hline(2, 9, 22, C("kuro", 1))
    # Glass diagonal glint
    c.set(2, 13, C("white", 6))
    c.set(2, 17, C("glass", 6))

    # Right Control Column (x=10..12, y=12..22)
    c.vline(10, 12, 22, C("steel", 3))
    c.rect(11, 12, 12, 22, C("kuro", 2))
    c.rect(11, 13, 12, 15, C("teal", 4))  # glowing cyan selector screen
    c.set(11, 13, C("glass", 6))
    c.set(11, 17, C("green", 5))           # credit pad
    c.set(11, 19, C("yellow", 4))          # coin/token slot
    c.set(12, 20, C("orange", 4))

    # 4. Lower Dispenser & Illuminated Pickup Tray (y=23..30)
    c.rect(2, 23, 12, 28, C("coolwhite", 4))
    c.rect(9, 23, 12, 28, C("coolwhite", 3))
    c.hline(2, 12, 23, C("blue", 3))
    # Illuminated Pickup Tray (x=3..10, y=25..28)
    c.rect(3, 25, 10, 28, C("kuro", 1))
    c.hline(4, 9, 25, C("yellow", 5))      # warm LED pickup hood light
    c.set(3, 25, C("orange", 4))
    c.set(10, 25, C("orange", 4))
    c.hline(4, 9, 27, C("orange", 3))      # warm lit tray floor
    c.set(6, 26, C("white", 6))            # dispensed synth-coffee cup!
    c.set(6, 27, C("orange", 4))
    c.hline(3, 10, 28, C("steel", 5))      # brushed tray lip

    # Base kickplate & leveling feet (y=29..30)
    c.hline(1, 13, 29, C("kuro", 2))
    c.hline(1, 13, 30, C("kuro", 1))
    c.rect(2, 29, 3, 30, C("steel", 3))
    c.rect(11, 29, 12, 30, C("steel", 2))

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    jobs = {
        "sf-ogv2-hab-module.png": build_hab_module,
        "sf-ogv2-hab-module-3.png": build_hab_module_3,
        "sf-ogv2-lab-module.png": build_lab_module,
        "sf-ogv2-reactor-building.png": build_reactor_building,
        "sf-ogv2-radome-tower.png": build_radome_tower,
        "sf-ogv2-vending-int.png": build_vending_int,
    }
    for filename, fn in jobs.items():
        canvas = fn()
        out_path = OUT_DIR / filename
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
