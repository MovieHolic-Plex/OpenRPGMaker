#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Batch c13_b01 — 신호등·가로등·전봇대·도로조명 10종 (Class C 3/4 Orthographic).

Locked 100% to harness/object-gen-v2/palettes/fable-city.json:
- palette_violations == 0
- alpha_violations == 0 (binary alpha 0 or 255 only)
- pure black #000000 == 0px
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
CATALOG_PATH = HERE.parent / "catalog.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hv = h.lstrip("#")
            r = int(hv[0:2], 16)
            g = int(hv[2:4], 16)
            b = int(hv[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden in {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


PAL = load_palette()


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PAL[ramp][idx]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if col is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def set_bg(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        """Set pixel only if currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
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
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: tuple[int, int, int, int],
        bg_only: bool = False,
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    if bg_only:
                        self.set_bg(x, y, col)
                    else:
                        self.set(x, y, col)

    def contact_shadow(self, cx: float, cy: float, rx: float, ry: float) -> None:
        """Opaque 2-tone ground contact shadow biased toward bottom-right (top-left sun)."""
        self.ellipse_fill(cx + 0.6, cy + 0.4, rx, ry, C("asphalt", 2), bg_only=True)
        self.ellipse_fill(cx, cy, max(1.5, rx - 1.3), max(1.0, ry - 0.5), C("asphalt", 1), bg_only=True)

    def v_cylinder(
        self,
        x0: int,
        y0: int,
        y1: int,
        cols: list[tuple[int, int, int, int]],
    ) -> None:
        """Draw vertical cylindrical pole segment using left-to-right shading tuple list."""
        for dx, col in enumerate(cols):
            self.vline(x0 + dx, y0, y1, col)

    def concrete_plinth_34(self, cx: int, y_top: int, half_w: int, h_front: int = 3) -> None:
        """3/4 octagonal/cylindrical grounded concrete base with top bevel, front face & bolts."""
        # Top flat 3/4 oval/octagonal plane (3px deep)
        self.hline(cx - half_w + 1, cx + half_w - 1, y_top, C("concrete", 1))
        self.hline(cx - half_w, cx + half_w, y_top + 1, C("concrete", 5))
        self.set(cx - half_w, y_top + 1, C("concrete", 2))
        self.set(cx + half_w, y_top + 1, C("concrete", 1))
        self.hline(cx - half_w, cx + half_w, y_top + 2, C("concrete", 4))
        self.set(cx - half_w, y_top + 2, C("concrete", 2))
        self.set(cx + half_w, y_top + 2, C("concrete", 1))
        # Front edge highlight
        self.hline(cx - half_w + 1, cx + half_w - 1, y_top + 2, C("concrete", 5))
        self.set(cx + half_w - 1, y_top + 2, C("concrete", 3))
        # Vertical front cylinder face
        for dy in range(h_front):
            y = y_top + 3 + dy
            for x in range(cx - half_w, cx + half_w + 1):
                if x == cx - half_w:
                    self.set(x, y, C("concrete", 1))
                elif x == cx + half_w:
                    self.set(x, y, C("concrete", 0))
                elif x < cx:
                    self.set(x, y, C("concrete", 3))
                elif x == cx:
                    self.set(x, y, C("concrete", 2))
                else:
                    self.set(x, y, C("concrete", 1))
        # Bottom rounded rim
        yb = y_top + 3 + h_front
        self.hline(cx - half_w + 1, cx + half_w - 1, yb, C("concrete", 0))

    def draw_lens(
        self,
        cx: int,
        cy: int,
        lit_ramp: str,
        visor_col: tuple[int, int, int, int],
        visor_hi: tuple[int, int, int, int],
        core_col: tuple[int, int, int, int] | None = None,
    ) -> None:
        """Draw a crisp 5x5 glowing traffic signal lens with 3/4 top curved sun-visor hood."""
        # Top curved sun visor hood
        self.hline(cx - 1, cx + 1, cy - 3, visor_hi)
        self.set(cx - 2, cy - 2, visor_hi)
        self.hline(cx - 1, cx + 1, cy - 2, visor_col)
        self.set(cx + 2, cy - 2, C("kuro", 0))

        # Lens body (radius ~2)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2:
                    continue
                if dy == -2:
                    # Under-visor shadow rim
                    self.set(cx + dx, cy + dy, C(lit_ramp, 1))
                elif abs(dx) == 2 or dy == 2:
                    self.set(cx + dx, cy + dy, C(lit_ramp, 2))
                else:
                    self.set(cx + dx, cy + dy, C(lit_ramp, 4))

        # Glowing hot center + upper-left specular
        self.set(cx, cy, C(lit_ramp, 5))
        self.set(cx - 1, cy, C(lit_ramp, 5))
        self.set(cx, cy - 1, C(lit_ramp, 4))
        self.set(cx - 1, cy - 1, core_col if core_col else C(lit_ramp, 5))


def gen_traffic_light_v() -> Image.Image:
    """1. mo2k-c13-traffic-light-v (32x64, 2x4, Class C)"""
    cv = Canvas(32, 64)

    # Contact shadow grounded under pole and overhanging signal head
    cv.contact_shadow(13.5, 60.0, 8.5, 2.3)

    # Concrete plinth + steel anchor flange at x=10 (cx=10)
    cv.concrete_plinth_34(10, 54, half_w=4, h_front=3)
    # Steel bolt flange plate on top of concrete plinth
    cv.hline(8, 12, 53, C("kuro", 2))
    cv.hline(8, 12, 54, C("steel", 3))
    cv.set(8, 54, C("steel", 5))
    cv.set(12, 54, C("kuro", 1))

    # Main charcoal-steel vertical cylindrical mast (4px wide: x=9..12, y=6..53)
    mast_cols = [C("kuro", 1), C("kuro", 5), C("kuro", 3), C("kuro", 0)]
    cv.v_cylinder(9, 6, 53, mast_cols)
    # Specular upper gleam along left-center of mast
    cv.vline(10, 7, 26, C("steel", 4))
    # 3/4 rounded pole top cap
    cv.hline(9, 12, 5, C("steel", 5))
    cv.hline(10, 11, 4, C("steel", 6))
    cv.set(9, 5, C("kuro", 2))
    cv.set(12, 5, C("kuro", 1))

    # Small steel signal controller cabinet on left side of pole (y=36..46, x=4..8)
    # 3/4 top face (3px)
    cv.hline(5, 8, 35, C("steel", 1))
    cv.hline(4, 8, 36, C("steel", 5))
    cv.hline(4, 8, 37, C("steel", 6))
    cv.set(4, 36, C("steel", 2))
    # Front cabinet body
    cv.rect(4, 38, 8, 45, C("steel", 3))
    cv.vline(4, 37, 45, C("steel", 1))
    cv.vline(8, 38, 45, C("steel", 2))
    cv.hline(4, 8, 46, C("steel", 0))
    # Handle & yellow high-voltage badge
    cv.set(6, 40, C("yellow", 4))
    cv.vline(7, 41, 43, C("steel", 1))

    # Acoustic crosswalk push-button unit mounted on front of pole (y=46..50, x=9..12)
    cv.rect(9, 46, 12, 50, C("yellow", 3))
    cv.vline(9, 46, 50, C("yellow", 1))
    cv.vline(12, 46, 50, C("yellow", 0))
    cv.hline(10, 11, 46, C("yellow", 5))
    cv.hline(10, 11, 47, C("blue", 3))
    cv.set(10, 49, C("steel", 5))

    # Upper & lower horizontal mounting brackets to vehicle signal head (x=13..16)
    for by in (12, 29):
        cv.hline(13, 16, by - 1, C("kuro", 5))
        cv.hline(13, 16, by, C("kuro", 2))
        cv.hline(13, 16, by + 1, C("kuro", 0))
        # Pole collar ring
        cv.hline(8, 12, by, C("kuro", 4))
        cv.set(8, by, C("kuro", 1))
        cv.set(12, by, C("kuro", 0))

    # Vertical 3-lens vehicle traffic signal head (x=16..27, y=7..33)
    # 3/4 Top plane of signal box (3px deep: y=7..9)
    cv.hline(17, 26, 7, C("kuro", 1))
    cv.rect(17, 8, 26, 9, C("kuro", 4))
    cv.hline(17, 26, 9, C("kuro", 5))
    cv.set(16, 8, C("kuro", 1))
    cv.set(27, 8, C("kuro", 0))
    # Front housing body (y=10..32)
    cv.rect(16, 10, 27, 32, C("kuro", 1))
    cv.vline(16, 9, 32, C("kuro", 2))
    cv.vline(17, 10, 31, C("kuro", 2))
    cv.vline(27, 9, 32, C("kuro", 0))
    cv.hline(17, 26, 33, C("kuro", 0))

    # Three glowing lenses: Red (y=14), Amber (y=21), Green (y=28)
    cv.draw_lens(22, 14, "red", C("kuro", 2), C("kuro", 4), C("orange", 5))
    cv.draw_lens(22, 21, "orange", C("kuro", 2), C("kuro", 4), C("yellow", 5))
    cv.draw_lens(22, 28, "green", C("kuro", 2), C("kuro", 4), C("teal", 5))

    # Pedestrian crosswalk signal box mounted below on right side (x=14..22, y=36..48)
    cv.hline(13, 14, 41, C("kuro", 4))
    cv.hline(13, 14, 42, C("kuro", 1))
    # 3/4 top plane (2px)
    cv.hline(15, 21, 36, C("kuro", 4))
    cv.hline(15, 21, 37, C("kuro", 5))
    cv.rect(14, 38, 22, 48, C("kuro", 0))
    cv.vline(14, 37, 47, C("kuro", 2))
    cv.hline(15, 21, 48, C("kuro", 0))
    # Upper dim red standing-man compartment (y=39..42)
    cv.rect(16, 39, 20, 42, C("kuro", 1))
    cv.set(18, 39, C("red", 3))
    cv.vline(18, 40, 42, C("red", 2))
    cv.set(17, 40, C("red", 2))
    cv.set(19, 40, C("red", 2))
    # Lower glowing green walking-person compartment (y=44..47)
    cv.rect(16, 43, 20, 47, C("green", 0))
    cv.set(18, 43, C("teal", 5))
    cv.set(18, 44, C("green", 5))
    cv.set(17, 45, C("green", 4))
    cv.set(19, 44, C("green", 4))
    cv.set(17, 46, C("green", 5))
    cv.set(19, 46, C("teal", 5))

    return cv.im


def gen_traffic_light_h() -> Image.Image:
    """2. mo2k-c13-traffic-light-h (64x48, 4x3, Class C)"""
    cv = Canvas(64, 48)

    # Contact shadow under left mast + subtle projected shadow oval under cantilevered arm
    cv.contact_shadow(11.0, 44.0, 7.5, 2.2)
    cv.ellipse_fill(41.0, 44.5, 13.0, 1.3, C("asphalt", 2), bg_only=True)

    # Left mast grounded concrete & steel anchor base (cx=10, y=38..44)
    cv.concrete_plinth_34(10, 38, half_w=5, h_front=3)
    cv.hline(7, 13, 38, C("steel", 4))
    cv.set(7, 38, C("steel", 2))
    cv.set(13, 38, C("steel", 1))

    # Tapered sleek brushed-steel boulevard mast:
    # Lower 5px shaft (x=8..12, y=22..37) -> Upper 4px shaft (x=9..12, y=4..21)
    cv.v_cylinder(8, 22, 37, [C("steel", 1), C("steel", 5), C("steel", 4), C("steel", 2), C("steel", 0)])
    cv.hline(8, 12, 22, C("steel", 5))
    cv.v_cylinder(9, 5, 21, [C("steel", 1), C("steel", 5), C("steel", 3), C("steel", 0)])
    # Mast rounded finial cap
    cv.hline(9, 12, 4, C("steel", 5))
    cv.hline(10, 11, 3, C("steel", 6))

    # Pedestrian box & yellow button on lower left mast for boulevard realism
    cv.rect(4, 24, 7, 31, C("kuro", 1))
    cv.hline(4, 7, 23, C("kuro", 4))
    cv.vline(4, 24, 31, C("kuro", 2))
    cv.set(5, 25, C("red", 2))
    cv.set(6, 25, C("red", 2))
    cv.rect(5, 28, 6, 30, C("green", 4))
    cv.set(5, 28, C("teal", 5))
    # Yellow push button on mast
    cv.rect(9, 32, 11, 35, C("yellow", 4))
    cv.set(10, 33, C("blue", 3))

    # Cantilevered horizontal twin-pipe arm assembly extending right (x=13..58)
    # Upper diagonal tension stay rod from mast top (12, 5) to (29, 10)
    cv.line(12, 5, 29, 10, C("steel", 3))
    cv.line(12, 6, 27, 10, C("steel", 1))
    # Main upper horizontal cylindrical arm beam (y=10..11, x=13..57)
    cv.hline(13, 57, 10, C("steel", 5))
    cv.hline(13, 57, 11, C("steel", 3))
    # Parallel lower twin-pipe truss bar between mast and signal box (x=13..27, y=15..16)
    cv.hline(13, 27, 15, C("steel", 4))
    cv.hline(13, 27, 16, C("steel", 1))
    # Collar gusset where twin arm meets mast
    cv.rect(8, 9, 13, 17, C("steel", 2))
    cv.hline(8, 13, 9, C("steel", 5))
    cv.vline(8, 9, 17, C("steel", 1))
    cv.hline(8, 13, 17, C("steel", 0))
    cv.rect(10, 12, 12, 14, C("kuro", 1))

    # Korean blue intersection road-name plaque mounted on arm (x=15..25, y=8..15)
    cv.hline(15, 25, 8, C("coolwhite", 5))
    cv.rect(15, 9, 25, 14, C("blue", 2))
    cv.vline(15, 9, 14, C("coolwhite", 4))
    cv.vline(25, 9, 14, C("navy", 1))
    cv.hline(15, 25, 15, C("navy", 0))
    # Crisp white road-name pixel lettering + arrow inside blue sign
    cv.hline(17, 23, 9, C("blue", 3))
    for px in (17, 19, 21, 23):
        cv.set(px, 11, C("white", 6))
        cv.set(px, 12, C("coolwhite", 4))
    cv.set(18, 11, C("white", 5))
    cv.set(22, 12, C("white", 5))

    # Horizontal 4-lens Korean signal head (x=27..59, y=10..22)
    # 3/4 Top plane of signal housing (3px deep: y=10..12)
    cv.hline(28, 58, 10, C("kuro", 1))
    cv.rect(28, 11, 58, 12, C("kuro", 4))
    cv.hline(28, 58, 12, C("kuro", 5))
    # Front dark charcoal signal body (y=13..21) with rounded corners
    cv.rect(27, 13, 59, 21, C("kuro", 1))
    cv.vline(27, 12, 20, C("kuro", 2))
    cv.vline(59, 12, 20, C("kuro", 0))
    cv.hline(28, 58, 22, C("kuro", 0))

    # Lens 1 (x=32, y=17): Glowing Red
    cv.draw_lens(32, 17, "red", C("kuro", 2), C("kuro", 5), C("orange", 5))
    # Lens 2 (x=39, y=17): Glowing Amber
    cv.draw_lens(39, 17, "orange", C("kuro", 2), C("kuro", 5), C("yellow", 5))
    # Lens 3 (x=47, y=17): Dark lens with glowing Green Left-Turn Arrow (←)
    cv.hline(46, 48, 14, C("kuro", 5))
    cv.set(45, 15, C("kuro", 4))
    cv.hline(46, 48, 15, C("kuro", 2))
    cv.set(49, 15, C("kuro", 0))
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 2:
                continue
            cv.set(47 + dx, 17 + dy, C("kuro", 0))
    # Crisp green left-arrow inside Lens 3
    cv.hline(45, 49, 17, C("teal", 5))
    cv.set(46, 16, C("green", 5))
    cv.set(46, 18, C("green", 5))
    cv.set(47, 15, C("green", 3))
    cv.set(47, 19, C("green", 3))
    # Lens 4 (x=54, y=17): Glowing Emerald Green
    cv.draw_lens(54, 17, "green", C("kuro", 2), C("kuro", 5), C("teal", 5))

    return cv.im


def gen_ped_signal_post() -> Image.Image:
    """3. mo2k-c13-ped-signal-post (16x48, 1x3, Class C)"""
    cv = Canvas(16, 48)

    # Ground contact shadow
    cv.contact_shadow(8.5, 44.2, 5.2, 1.9)

    # Compact grounded concrete & steel curb plinth (cx=7, y=40..44)
    cv.concrete_plinth_34(7, 40, half_w=3, h_front=2)

    # Brushed galvanized steel post (x=6..9, y=24..40)
    cv.v_cylinder(6, 24, 40, [C("steel", 1), C("steel", 5), C("steel", 3), C("steel", 0)])

    # Pedestrian crosswalk signal housing + countdown timer (x=3..12, y=3..24)
    # 3/4 Top plane (3px deep: y=3..5)
    cv.hline(4, 11, 3, C("kuro", 1))
    cv.rect(4, 4, 11, 5, C("kuro", 4))
    cv.hline(4, 11, 5, C("kuro", 5))
    cv.set(3, 4, C("kuro", 2))
    cv.set(12, 4, C("kuro", 0))

    # Front signal housing (y=6..24)
    cv.rect(3, 6, 12, 24, C("kuro", 1))
    cv.vline(3, 5, 23, C("kuro", 2))
    cv.vline(12, 5, 23, C("kuro", 0))
    cv.hline(4, 11, 24, C("kuro", 0))

    # Compartment 1 (y=7..11): Unlit/standby red standing figure with visor
    cv.hline(5, 10, 6, C("kuro", 4))
    cv.rect(4, 7, 11, 11, C("kuro", 0))
    cv.set(7, 7, C("red", 3))
    cv.set(8, 7, C("red", 2))
    cv.hline(6, 9, 8, C("red", 2))
    cv.rect(7, 8, 8, 9, C("red", 3))
    cv.rect(7, 10, 8, 11, C("red", 2))

    # Compartment 2 (y=13..18): Bright glowing green walking-person icon with visor
    cv.hline(5, 10, 12, C("kuro", 4))
    cv.rect(4, 13, 11, 18, C("green", 0))
    # Head
    cv.set(8, 13, C("teal", 5))
    cv.set(7, 13, C("green", 4))
    # Torso & swinging arms
    cv.set(7, 14, C("teal", 5))
    cv.set(8, 14, C("green", 5))
    cv.set(6, 15, C("green", 5))
    cv.set(9, 15, C("green", 5))
    cv.set(7, 15, C("teal", 5))
    # Striding legs
    cv.set(6, 16, C("green", 5))
    cv.set(8, 16, C("teal", 5))
    cv.set(5, 17, C("green", 4))
    cv.set(9, 17, C("teal", 5))

    # Compartment 3 (y=20..23): Crisp green LED countdown digits ("14")
    cv.hline(5, 10, 19, C("kuro", 3))
    cv.rect(4, 20, 11, 23, C("kuro", 0))
    # Digit '1' at x=6
    cv.vline(6, 20, 22, C("teal", 5))
    # Digit '4' at x=8..10
    cv.vline(8, 20, 21, C("green", 5))
    cv.hline(8, 10, 21, C("teal", 5))
    cv.vline(10, 20, 22, C("teal", 5))

    # Korean yellow acoustic push-button unit at waist height (x=5..10, y=29..35)
    cv.hline(5, 10, 29, C("yellow", 5))
    cv.rect(5, 30, 10, 35, C("yellow", 3))
    cv.vline(5, 29, 35, C("yellow", 2))
    cv.vline(10, 29, 35, C("yellow", 0))
    cv.hline(6, 9, 30, C("blue", 3))
    cv.set(7, 32, C("white", 6))
    cv.set(8, 32, C("steel", 4))
    cv.hline(6, 9, 34, C("yellow", 1))

    return cv.im


def gen_streetlight_mod() -> Image.Image:
    """4. mo2k-c13-streetlight-mod (32x64, 2x4, Class C)"""
    cv = Canvas(32, 64)

    # Ground contact shadow
    cv.contact_shadow(12.5, 60.0, 8.5, 2.2)

    # Stepped architectural matte-charcoal & concrete base at cx=8 (y=52..60)
    cv.concrete_plinth_34(8, 56, half_w=4, h_front=2)
    # Tapered lower dark-iron sleeve (x=6..10, y=50..56)
    cv.hline(6, 10, 50, C("kuro", 5))
    for y in range(51, 57):
        cv.set(6, y, C("kuro", 1))
        cv.set(7, y, C("kuro", 4))
        cv.set(8, y, C("kuro", 3))
        cv.set(9, y, C("kuro", 2))
        cv.set(10, y, C("kuro", 0))
    # Small maintenance panel hatch & silver band (y=44..48)
    cv.v_cylinder(7, 13, 49, [C("kuro", 1), C("kuro", 5), C("kuro", 3), C("kuro", 0)])
    cv.hline(7, 10, 38, C("steel", 4))
    cv.vline(8, 44, 47, C("kuro", 2))
    cv.set(8, 45, C("steel", 4))

    # Graceful curved bracket arm rising from mast (x=7..10, y=13) up to cobra-head (x=19, y=6)
    arm_pts = [
        (8, 13), (8, 12), (9, 11), (9, 10), (10, 9), (11, 8),
        (12, 7), (13, 7), (14, 6), (15, 6), (16, 6), (17, 6), (18, 6),
    ]
    for ax, ay in arm_pts:
        cv.set(ax, ay - 1, C("kuro", 5))
        cv.set(ax, ay, C("kuro", 3))
        cv.set(ax, ay + 1, C("kuro", 0))
    # Secondary lower curved brace from (10, 18) to (16, 8)
    cv.line(10, 17, 16, 8, C("kuro", 2))
    cv.line(10, 18, 16, 9, C("kuro", 0))

    # Modern aerodynamic LED cobra-head luminaire (x=17..29, y=5..12)
    # 3/4 Top sleek metallic shell (y=5..8)
    cv.hline(19, 27, 5, C("kuro", 2))
    cv.hline(18, 28, 6, C("steel", 5))
    cv.hline(17, 29, 7, C("kuro", 5))
    cv.hline(17, 29, 8, C("kuro", 3))
    cv.set(17, 7, C("kuro", 2))
    cv.set(29, 7, C("kuro", 1))
    cv.set(29, 8, C("kuro", 0))
    # Side bevel & warm golden glowing LED panel underside (y=9..12)
    cv.hline(18, 29, 9, C("kuro", 1))
    cv.hline(19, 28, 9, C("orange", 4))
    cv.hline(20, 27, 10, C("yellow", 5))
    cv.hline(21, 26, 10, C("cream", 6))
    cv.hline(20, 27, 11, C("orange", 5))
    cv.hline(21, 26, 11, C("yellow", 5))
    # Crisp warm halo rim directly hugging the lamp diffuser
    cv.hline(21, 26, 12, C("orange", 3))
    cv.set(19, 10, C("orange", 3))
    cv.set(28, 10, C("orange", 3))

    return cv.im


def gen_streetlight_dbl() -> Image.Image:
    """5. mo2k-c13-streetlight-dbl (32x64, 2x4, Class C)"""
    cv = Canvas(32, 64)

    # Symmetrical contact shadow centered around cx=15.5
    cv.contact_shadow(16.0, 60.2, 8.5, 2.2)

    # Grounded stone/concrete octagonal median plinth (x=10..21, y=56..60)
    cv.hline(11, 20, 56, C("concrete", 1))
    cv.hline(10, 21, 57, C("concrete", 5))
    cv.hline(10, 21, 58, C("concrete", 4))
    cv.set(10, 57, C("concrete", 2))
    cv.set(21, 57, C("concrete", 1))
    for y in (59, 60):
        for x in range(10, 22):
            if x in (10, 21):
                cv.set(x, y, C("concrete", 0))
            elif x < 16:
                cv.set(x, y, C("concrete", 3))
            else:
                cv.set(x, y, C("concrete", 1))

    # Cast-iron fluted lower base (x=12..19, y=47..56)
    cv.hline(12, 19, 47, C("ibushi", 5))
    cv.hline(12, 19, 48, C("ibushi", 2))
    flute_cols = [
        C("kuro", 1), C("ibushi", 5), C("kuro", 2), C("ibushi", 4),
        C("kuro", 1), C("ibushi", 3), C("kuro", 1), C("kuro", 0),
    ]
    for y in range(49, 57):
        for dx, col in enumerate(flute_cols):
            cv.set(12 + dx, y, col)
    cv.hline(11, 20, 55, C("ibushi", 4))
    cv.hline(11, 20, 56, C("kuro", 0))

    # Central cylindrical iron mast (x=14..17, y=7..46)
    cv.v_cylinder(14, 7, 46, [C("kuro", 1), C("ibushi", 5), C("kuro", 3), C("kuro", 0)])
    # Ornamental mid collar rings
    for ry in (16, 32):
        cv.hline(13, 18, ry, C("ibushi", 5))
        cv.hline(13, 18, ry + 1, C("kuro", 1))
    # Central finial spire (y=3..6)
    cv.hline(14, 17, 6, C("ibushi", 5))
    cv.hline(15, 16, 4, C("ibushi", 6))
    cv.hline(15, 16, 5, C("ibushi", 4))
    cv.set(15, 3, C("yellow", 4))
    cv.set(16, 3, C("yellow", 3))

    # Symmetrical twin arched arms branching left (x=5..13) and right (x=18..26)
    left_arm = [(13, 10), (12, 8), (11, 7), (10, 6), (9, 6), (8, 6), (7, 7), (6, 8), (5, 10)]
    for ax, ay in left_arm:
        rx = 31 - ax
        # Left arm
        cv.set(ax, ay, C("ibushi", 5))
        cv.set(ax, ay + 1, C("kuro", 1))
        # Right arm
        cv.set(rx, ay, C("ibushi", 4))
        cv.set(rx, ay + 1, C("kuro", 0))

    # Decorative scroll under-braces (y=11..15)
    cv.line(13, 15, 9, 10, C("kuro", 2))
    cv.line(18, 15, 22, 10, C("kuro", 1))
    cv.set(11, 13, C("yellow", 3))
    cv.set(20, 13, C("yellow", 2))

    # Twin pendant glowing glass diffusers centered at cx=5.5 (x=2..9) and cx=25.5 (x=22..29)
    for lx in (2, 22):
        # 3/4 dark-iron bell cap (y=10..13)
        cv.hline(lx + 2, lx + 5, 10, C("ibushi", 5))
        cv.hline(lx + 1, lx + 6, 11, C("ibushi", 4))
        cv.hline(lx, lx + 7, 12, C("ibushi", 5))
        cv.hline(lx, lx + 7, 13, C("kuro", 0))
        # Warm glowing frosted glass diffuser bowl (y=14..18)
        cv.hline(lx + 1, lx + 6, 14, C("yellow", 5))
        cv.hline(lx + 2, lx + 5, 14, C("cream", 6))
        cv.hline(lx + 1, lx + 6, 15, C("orange", 5))
        cv.hline(lx + 2, lx + 5, 15, C("cream", 6))
        cv.hline(lx + 1, lx + 6, 16, C("orange", 4))
        cv.hline(lx + 2, lx + 5, 16, C("yellow", 5))
        cv.hline(lx + 2, lx + 5, 17, C("orange", 4))
        cv.hline(lx + 3, lx + 4, 18, C("orange", 2))

    return cv.im


def gen_antique_lamp_st() -> Image.Image:
    """6. mo2k-c13-antique-lamp-st (16x64, 1x4, Class C)"""
    cv = Canvas(16, 64)

    # Ground contact shadow
    cv.contact_shadow(8.5, 60.2, 5.5, 2.0)

    # Historic wrought-iron tiered pedestal base (x=3..12, y=47..60)
    # Bottom stone/iron plinth (y=57..60)
    cv.hline(3, 12, 57, C("ibushi", 4))
    cv.rect(3, 58, 12, 59, C("kuro", 2))
    cv.vline(3, 57, 59, C("kuro", 1))
    cv.vline(4, 58, 59, C("ibushi", 3))
    cv.vline(12, 57, 59, C("kuro", 0))
    cv.hline(4, 11, 60, C("kuro", 0))

    # Fluted bell pedestal (x=4..11, y=49..56)
    cv.hline(5, 10, 48, C("yellow", 3))  # Warm antique brass collar ring
    cv.hline(4, 11, 49, C("ibushi", 5))
    ped_cols = [C("kuro", 1), C("ibushi", 4), C("kuro", 2), C("ibushi", 3), C("kuro", 1), C("ibushi", 2), C("kuro", 1), C("kuro", 0)]
    for y in range(50, 57):
        for dx, col in enumerate(ped_cols):
            cv.set(4 + dx, y, col)
    # Recessed decorative bronze plaque on pedestal front
    cv.rect(6, 52, 9, 54, C("yellow", 2))
    cv.set(7, 52, C("yellow", 4))

    # Slender wrought-iron fluted shaft (x=6..9, y=20..47)
    cv.v_cylinder(6, 20, 47, [C("kuro", 1), C("ibushi", 4), C("kuro", 2), C("kuro", 0)])
    # Classic ladder-rest crossbar & brass ring at y=22..23
    cv.hline(2, 13, 22, C("ibushi", 5))
    cv.hline(2, 13, 23, C("kuro", 1))
    cv.set(2, 22, C("yellow", 4))
    cv.set(13, 22, C("yellow", 3))
    cv.hline(5, 10, 35, C("ibushi", 4))

    # Top hexagonal wrought-iron lantern with glowing warm-amber glass (x=3..12, y=2..19)
    # Finial spike (y=2..3)
    cv.hline(7, 8, 2, C("yellow", 4))
    cv.hline(7, 8, 3, C("ibushi", 5))
    # 3/4 Pitched hexagonal lantern roof cap (y=4..8)
    cv.hline(6, 9, 4, C("ibushi", 5))
    cv.hline(5, 10, 5, C("ibushi", 4))
    cv.set(5, 5, C("ibushi", 6))
    cv.hline(4, 11, 6, C("ibushi", 3))
    cv.hline(4, 5, 6, C("ibushi", 5))
    cv.hline(3, 12, 7, C("ibushi", 5))
    cv.set(12, 7, C("kuro", 1))
    cv.hline(3, 12, 8, C("kuro", 0))

    # Hexagonal glowing glass lantern body (y=9..16, x=4..11)
    for y in range(9, 17):
        inset = 1 if y >= 15 else 0
        x_l = 4 + inset
        x_r = 11 - inset
        for x in range(x_l, x_r + 1):
            if x in (x_l, x_r):
                cv.set(x, y, C("kuro", 1) if x == x_l else C("kuro", 0))
            else:
                cv.set(x, y, C("orange", 4))
    # Central iron mullion bar (subtle dark-bronze vertical rib at x=8? Or keep glass glowing with 2 side ribs so core shines!)
    # Let's place glowing hot bulb flame core at x=7..8, y=11..14 and subtle dark mullion ticks at top/bottom so the 3 panes read clearly!
    cv.rect(6, 10, 9, 14, C("yellow", 5))
    cv.rect(7, 11, 8, 13, C("cream", 6))
    cv.set(6, 9, C("orange", 5))
    cv.set(9, 9, C("orange", 3))
    # Vertical iron mullion frame accents on left-center & right-center
    for y in (9, 10, 15, 16):
        cv.set(6, y, C("kuro", 2))
        cv.set(9, y, C("kuro", 1))

    # Lower lantern cradle & scroll brackets (y=17..19)
    cv.hline(5, 10, 17, C("ibushi", 4))
    cv.hline(5, 10, 18, C("kuro", 1))
    cv.hline(6, 9, 19, C("yellow", 3))

    return cv.im


def gen_utility_pole_tr() -> Image.Image:
    """7. mo2k-c13-utility-pole-tr (32x64, 2x4, Class C)"""
    cv = Canvas(32, 64)

    # Contact shadow for main concrete pole + guy-wire anchor on right
    cv.contact_shadow(15.5, 60.0, 9.5, 2.3)

    # Grounded concrete collar around pole base (cx=14, y=57..60)
    cv.hline(11, 17, 57, C("concrete", 4))
    cv.rect(11, 58, 17, 60, C("concrete", 2))
    cv.vline(11, 57, 60, C("concrete", 1))
    cv.vline(17, 57, 60, C("concrete", 0))
    cv.hline(12, 16, 60, C("concrete", 0))

    # Main East-Asian spun-concrete utility pole (x=12..16 lower, x=13..16 upper, y=3..58)
    cv.v_cylinder(12, 30, 57, [C("concrete", 1), C("concrete", 5), C("concrete", 4), C("concrete", 2), C("concrete", 0)])
    cv.v_cylinder(12, 4, 29, [C("concrete", 1), C("concrete", 5), C("concrete", 3), C("concrete", 0)])
    # 3/4 elliptical concrete top cap (y=3..4)
    cv.hline(13, 15, 3, C("concrete", 6))
    cv.hline(12, 15, 4, C("concrete", 5))
    cv.set(12, 4, C("concrete", 3))

    # Yellow & dark-charcoal diagonal safety warning band wrapped around lower pole (y=43..51)
    for y in range(43, 52):
        for x in range(12, 17):
            stripe = ((x + y) // 2) % 2 == 0
            if x == 12:
                cv.set(x, y, C("yellow", 2) if stripe else C("kuro", 1))
            elif x == 16:
                cv.set(x, y, C("yellow", 1) if stripe else C("kuro", 0))
            elif x == 13:
                cv.set(x, y, C("yellow", 5) if stripe else C("kuro", 2))
            else:
                cv.set(x, y, C("yellow", 4) if stripe else C("kuro", 1))

    # Alternating steel climbing foot-pegs along pole sides (y=33..41)
    for py, px in ((33, 11), (36, 17), (39, 11), (42, 17)):
        cv.set(px, py, C("steel", 4))
        cv.set(px, py + 1, C("steel", 1))

    # Two galvanized steel crossarms near top (y=7..8 and y=13..14, x=3..25)
    for cy in (7, 13):
        # Diagonal V-braces under crossarm
        cv.line(9, cy + 1, 12, cy + 4, C("steel", 2))
        cv.line(19, cy + 1, 16, cy + 4, C("steel", 1))
        # Crossarm bar (2px tall: 3/4 top highlight + front face)
        cv.hline(3, 25, cy, C("steel", 5))
        cv.hline(3, 25, cy + 1, C("steel", 2))
        cv.set(3, cy, C("steel", 3))
        cv.set(25, cy + 1, C("steel", 0))
        # Pole clamp bolt
        cv.rect(13, cy, 15, cy + 1, C("steel", 4))
        cv.set(14, cy, C("steel", 6))
        # White ceramic & blue-glass pin insulators on top of crossarm
        for ix in (4, 8, 20, 24):
            cv.set(ix, cy - 2, C("coolwhite", 5))
            cv.set(ix, cy - 1, C("glass", 4) if ix in (8, 20) else C("coolwhite", 3))

    # Steel hanger bands for twin cylindrical transformers (y=20, y=28)
    cv.hline(11, 17, 20, C("steel", 4))
    cv.hline(11, 17, 28, C("steel", 2))

    # Twin grey cylindrical KEPCO-style transformers (left x=4..11, right x=17..24, y=18..30)
    for tx in (4, 17):
        # High-voltage brown porcelain bushings poking above lid (y=16..18)
        for bx in (tx + 2, tx + 5):
            cv.set(bx, 16, C("steel", 5))
            cv.set(bx, 17, C("cha", 4))
            cv.set(bx, 18, C("cha", 2))
        # Thin dark jumper wires connecting bushings up to lower crossarm
        cv.line(tx + 2, 15, tx + 3, 14, C("kuro", 2))
        cv.line(tx + 5, 15, tx + 6, 14, C("kuro", 1))

        # 3/4 Elliptical transformer top lid (3px deep: y=18..20)
        cv.hline(tx + 1, tx + 6, 18, C("steel", 5))
        cv.hline(tx, tx + 7, 19, C("steel", 6))
        cv.set(tx, 19, C("steel", 3))
        cv.set(tx + 7, 19, C("steel", 2))
        cv.hline(tx, tx + 7, 20, C("steel", 4))
        cv.hline(tx + 1, tx + 6, 20, C("steel", 5))

        # Cylindrical ribbed transformer tank body (y=21..29)
        tank_cols = [
            C("steel", 1), C("steel", 4), C("steel", 5), C("steel", 3),
            C("steel", 4), C("steel", 2), C("steel", 1), C("steel", 0),
        ]
        for y in range(21, 30):
            for dx, col in enumerate(tank_cols):
                cv.set(tx + dx, y, col)
        # Bottom rounded rim
        cv.hline(tx + 1, tx + 6, 30, C("steel", 0))
        # Crisp yellow/blue KEPCO kVA stencil badge on front of transformer
        cv.rect(tx + 2, 23, tx + 5, 25, C("coolwhite", 4))
        cv.set(tx + 2, 24, C("blue", 3))
        cv.set(tx + 4, 24, C("red", 3))

    # Upper steel guy-wire clamp band on pole + bare cable from (16, 31) to (20, 39)
    cv.hline(12, 16, 31, C("steel", 4))
    cv.hline(12, 16, 32, C("steel", 1))
    cv.line(16, 31, 20, 39, C("steel", 3))
    # Bright-yellow cylindrical guy-wire guard sleeve sloping from (20, 39) down to concrete anchor (25, 59)
    for step in range(21):
        gy = 39 + step
        gx = 20 + (step * 5) // 20
        cv.set(gx - 1, gy, C("yellow", 2))
        cv.set(gx, gy, C("yellow", 5))
        cv.set(gx + 1, gy, C("yellow", 3))
    # Concrete guy-wire ground anchor block at (24..27, 58..60)
    cv.hline(24, 27, 58, C("concrete", 5))
    cv.rect(24, 59, 27, 60, C("concrete", 2))
    cv.set(27, 59, C("concrete", 0))
    cv.set(27, 60, C("concrete", 0))

    return cv.im


def gen_solar_park_lamp() -> Image.Image:
    """8. mo2k-c13-solar-park-lamp (16x48, 1x3, Class C)"""
    cv = Canvas(16, 48)

    # Ground contact shadow
    cv.contact_shadow(8.5, 44.2, 5.2, 1.9)

    # Modern circular stone & steel base (cx=7.5 -> x=4..11, y=40..44)
    cv.hline(5, 10, 40, C("concrete", 5))
    cv.hline(4, 11, 41, C("concrete", 4))
    cv.set(4, 41, C("concrete", 2))
    cv.set(11, 41, C("concrete", 1))
    cv.rect(4, 42, 11, 43, C("concrete", 2))
    cv.vline(5, 42, 43, C("concrete", 3))
    cv.vline(11, 42, 43, C("concrete", 0))
    cv.hline(5, 10, 44, C("concrete", 0))

    # Brushed aluminum & charcoal cylindrical smart post (x=6..9, y=16..40)
    cv.v_cylinder(6, 16, 40, [C("kuro", 1), C("steel", 5), C("steel", 3), C("kuro", 0)])
    # Eco-smart glowing teal status ring & sensor eye (y=26..28)
    cv.hline(6, 9, 26, C("teal", 4))
    cv.set(7, 26, C("teal", 5))
    cv.hline(6, 9, 27, C("teal", 2))

    # Warm 360-degree circular LED disc luminaire below solar head (x=3..12, y=11..15)
    # 3/4 metallic disc hood (y=11..12)
    cv.hline(4, 11, 11, C("steel", 5))
    cv.hline(3, 12, 12, C("kuro", 4))
    cv.set(3, 12, C("kuro", 2))
    cv.set(12, 12, C("kuro", 0))
    # Glowing warm LED ring diffuser (y=13..15)
    cv.hline(3, 12, 13, C("yellow", 5))
    cv.hline(5, 10, 13, C("cream", 6))
    cv.hline(4, 11, 14, C("orange", 4))
    cv.hline(6, 9, 14, C("yellow", 5))
    cv.hline(6, 9, 15, C("kuro", 2))

    # Neck pivot bracket (x=7..8, y=9..10)
    cv.rect(7, 9, 8, 10, C("kuro", 2))

    # Tilted rectangular blue photovoltaic solar panel on top (x=2..13, y=2..9)
    # Crisp 3/4 orthographic tilted rectangular panel (NO trapezoid: vertical left/right sides x=2..13!)
    # Aluminum top edge & 1px 3/4 thickness lip at bottom
    cv.hline(2, 13, 2, C("steel", 5))
    cv.hline(2, 13, 9, C("steel", 2))
    cv.vline(2, 2, 9, C("steel", 4))
    cv.vline(13, 2, 9, C("steel", 1))
    # Deep monocrystalline blue solar cells (x=3..12, y=3..8)
    for y in range(3, 9):
        for x in range(3, 13):
            # Subtle diagonal solar glass reflection
            if x + y in (8, 9):
                cv.set(x, y, C("blue", 4))
            elif x + y == 10:
                cv.set(x, y, C("blue", 3))
            elif y <= 5:
                cv.set(x, y, C("blue", 2))
            else:
                cv.set(x, y, C("navy", 2))
    # Crisp photovoltaic cell silver/cyan busbar grid lines
    cv.hline(3, 12, 5, C("glass", 5))
    cv.vline(6, 3, 8, C("blue", 4))
    cv.vline(9, 3, 8, C("blue", 4))
    cv.set(6, 5, C("coolwhite", 5))
    cv.set(9, 5, C("coolwhite", 5))
    # Bottom bezel shadow
    cv.hline(3, 12, 8, C("navy", 1))

    return cv.im


def gen_street_banner_pl() -> Image.Image:
    """9. mo2k-c13-street-banner-pl (32x64, 2x4, Class C)"""
    cv = Canvas(32, 64)

    # Ground contact shadow
    cv.contact_shadow(16.2, 60.2, 8.5, 2.2)

    # Decorative boulevard stone & dark-iron pedestal base (cx=15.5 -> x=11..20, y=51..60)
    cv.hline(12, 19, 57, C("concrete", 5))
    cv.rect(11, 58, 20, 60, C("concrete", 3))
    cv.vline(11, 58, 60, C("concrete", 1))
    cv.vline(20, 58, 60, C("concrete", 0))
    cv.hline(12, 19, 60, C("concrete", 0))

    # Dark navy-charcoal ornamental sleeve (x=12..19, y=50..57)
    cv.hline(12, 19, 50, C("ibushi", 5))
    for y in range(51, 58):
        cv.set(12, y, C("navy", 0))
        cv.set(13, y, C("kuro", 4))
        cv.set(14, y, C("navy", 2))
        cv.set(15, y, C("navy", 1))
        cv.set(16, y, C("kuro", 2))
        cv.set(17, y, C("navy", 1))
        cv.set(18, y, C("navy", 0))
        cv.set(19, y, C("kuro", 0))

    # Central cylindrical boulevard lamppost shaft (x=14..17, y=12..49)
    cv.v_cylinder(14, 12, 49, [C("kuro", 1), C("kuro", 5), C("navy", 1), C("kuro", 0)])

    # Top glowing warm acorn/globe boulevard luminaire (x=12..19, y=2..12)
    cv.hline(15, 16, 2, C("yellow", 4))
    cv.hline(14, 17, 3, C("kuro", 4))
    # Warm glowing glass globe (y=4..10)
    for y, (xl, xr) in enumerate([(13, 18), (12, 19), (12, 19), (12, 19), (12, 19), (13, 18), (14, 17)], start=4):
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 10:
                cv.set(x, y, C("orange", 4))
            else:
                cv.set(x, y, C("yellow", 5))
    cv.rect(14, 5, 16, 8, C("cream", 6))
    cv.set(13, 5, C("cream", 6))
    # Brass & iron globe cradle collar (y=11..12)
    cv.hline(13, 18, 11, C("yellow", 3))
    cv.hline(13, 18, 12, C("kuro", 2))

    # Twin horizontal stainless banner brackets (top y=16, bottom y=43)
    for by in (16, 43):
        cv.hline(4, 13, by, C("steel", 5))
        cv.hline(18, 27, by, C("steel", 4))
        cv.set(4, by, C("yellow", 4))
        cv.set(27, by, C("yellow", 3))
        # Center pole clamp ring
        cv.hline(13, 18, by, C("steel", 5))
        cv.hline(13, 18, by + 1, C("kuro", 1))

    # Left vertical festival banner (x=5..12, y=17..42) — Vibrant Festival Red & Gold/Cream
    for y in range(17, 43):
        for x in range(5, 13):
            # Cloth vertical wave shading
            if x == 5:
                col = C("red", 2)
            elif x in (6, 7):
                col = C("red", 4)
            elif x in (8, 9):
                col = C("red", 3)
            elif x in (10, 11):
                col = C("red", 2)
            else:
                col = C("red", 1)
            cv.set(x, y, col)
    # Gold/cream festival header band, wave emblem & swallowtail/border accent on left banner
    cv.hline(6, 11, 19, C("yellow", 4))
    cv.hline(6, 11, 39, C("yellow", 4))
    # Stylized golden sun/blossom emblem (y=23..28)
    cv.rect(7, 24, 10, 27, C("yellow", 5))
    cv.rect(8, 25, 9, 26, C("cream", 6))
    cv.set(8, 23, C("yellow", 4))
    cv.set(9, 28, C("yellow", 4))
    # Crisp vertical cream festival typography bars (y=31..36)
    cv.vline(8, 31, 36, C("cream", 6))
    cv.set(7, 32, C("cream", 5))
    cv.set(9, 34, C("cream", 5))
    cv.set(10, 36, C("yellow", 4))

    # Right vertical festival banner (x=19..26, y=17..42) — Vibrant Emerald Teal & Cream/Coral
    for y in range(17, 43):
        for x in range(19, 27):
            if x == 19:
                col = C("teal", 2)
            elif x in (20, 21):
                col = C("teal", 4)
            elif x in (22, 23):
                col = C("teal", 3)
            elif x in (24, 25):
                col = C("teal", 2)
            else:
                col = C("teal", 1)
            cv.set(x, y, col)
    # Cream/gold border bands & dynamic festival wave/diamond motif on right banner
    cv.hline(20, 25, 19, C("teal", 5))
    cv.hline(20, 25, 39, C("teal", 5))
    # Diamond/star festival icon (y=23..28)
    cv.hline(22, 23, 23, C("cream", 6))
    cv.hline(21, 24, 24, C("cream", 6))
    cv.hline(20, 25, 25, C("yellow", 5))
    cv.hline(21, 24, 26, C("orange", 4))
    cv.hline(22, 23, 27, C("orange", 4))
    # Flowing diagonal ribbon wave (y=31..36)
    cv.line(20, 35, 25, 31, C("cream", 6))
    cv.line(20, 36, 25, 32, C("teal", 5))

    return cv.im


def _point_in_poly(px: float, py: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi):
            inside = not inside
        j = i
    return inside


def gen_crosswalk_shade() -> Image.Image:
    """10. mo2k-c13-crosswalk-shade (48x48, 3x3, Class C)"""
    cv = Canvas(48, 48)

    # Wide cool oval ground shadow cast by the giant summer sun-shelter canopy
    cv.ellipse_fill(24.8, 42.5, 17.5, 3.8, C("asphalt", 2), bg_only=True)
    cv.ellipse_fill(23.8, 42.2, 12.8, 2.8, C("asphalt", 1), bg_only=True)

    # Heavy octagonal concrete street ballast block at cx=23.5 (x=16..31, y=37..44)
    # 3/4 Top plane of concrete base (y=37..40)
    cv.hline(18, 29, 37, C("concrete", 2))
    cv.hline(17, 30, 38, C("concrete", 5))
    cv.hline(16, 31, 39, C("concrete", 5))
    cv.set(16, 39, C("concrete", 3))
    cv.set(31, 39, C("concrete", 2))
    cv.hline(16, 31, 40, C("concrete", 4))
    cv.hline(18, 29, 40, C("concrete", 5))
    # Vertical front facets of octagonal concrete block (y=41..43)
    for y in range(41, 44):
        for x in range(16, 32):
            if x == 16:
                cv.set(x, y, C("concrete", 1))
            elif x == 31:
                cv.set(x, y, C("concrete", 0))
            elif x < 21:
                cv.set(x, y, C("concrete", 3))
            elif x < 27:
                cv.set(x, y, C("concrete", 2))
            else:
                cv.set(x, y, C("concrete", 1))
    cv.hline(18, 29, 44, C("concrete", 0))
    # Yellow/charcoal safety collar ring at mast base (x=21..26, y=38..39)
    cv.hline(21, 26, 38, C("yellow", 4))
    cv.set(22, 38, C("kuro", 1))
    cv.set(25, 38, C("kuro", 1))
    cv.hline(21, 26, 39, C("kuro", 1))
    cv.set(22, 39, C("yellow", 3))
    cv.set(25, 39, C("yellow", 3))

    # Sturdy powder-coated steel central mast (x=22..25, y=23..37)
    cv.v_cylinder(22, 23, 37, [C("kuro", 1), C("steel", 4), C("steel", 2), C("kuro", 0)])
    # Hand-crank winch gearbox & folding handle on right side of mast (y=31..34)
    cv.rect(25, 31, 27, 33, C("steel", 3))
    cv.set(26, 31, C("steel", 5))
    cv.vline(27, 32, 34, C("kuro", 1))
    cv.set(28, 34, C("yellow", 4))

    # Under-canopy steel stretcher struts meeting sliding runner hub on mast at (22..25, 26)
    cv.hline(21, 26, 26, C("kuro", 2))
    cv.line(12, 23, 22, 26, C("steel", 2))
    cv.line(18, 23, 22, 25, C("steel", 3))
    cv.line(29, 23, 25, 25, C("steel", 1))
    cv.line(35, 23, 25, 26, C("kuro", 2))

    # True 3/4 conical octagonal canopy silhouette!
    # Crown apex at (23.5, 6.0); 8 foreshortened octagonal perimeter vertices sloping outward & downward:
    apex = (23.5, 6.5)
    v_bl = (14.0, 8.0)    # Back-left
    v_br = (33.0, 8.0)    # Back-right
    v_ml = (5.0, 12.5)    # Mid-back-left
    v_mr = (42.0, 12.5)   # Mid-back-right
    v_fl = (3.0, 16.5)    # Front-left corner
    v_fcl = (15.0, 20.0)  # Front-center-left corner
    v_fcr = (32.0, 20.0)  # Front-center-right corner
    v_fr = (44.0, 16.5)   # Front-right corner

    # 8 triangular roof gores around apex (lit from top-left -> shadow on right/back-right)
    gores = [
        ([apex, v_bl, v_br], C("green", 3)),    # Back gore
        ([apex, v_ml, v_bl], C("green", 4)),    # Upper-left gore (brightest sun)
        ([apex, v_fl, v_ml], C("green", 4)),    # Mid-left gore (bright sun)
        ([apex, v_fcl, v_fl], C("green", 3)),   # Front-left gore
        ([apex, v_fcr, v_fcl], C("green", 2)),  # Front-center gore
        ([apex, v_fr, v_fcr], C("green", 1)),   # Front-right gore
        ([apex, v_mr, v_fr], C("green", 0)),    # Mid-right gore (deep shade)
        ([apex, v_br, v_mr], C("green", 1)),    # Upper-right gore
    ]

    for y in range(6, 22):
        for x in range(2, 46):
            px_f, py_f = x + 0.5, y + 0.5
            for tri, gcol in gores:
                if _point_in_poly(px_f, py_f, tri):
                    col = gcol
                    # Soft sun-kissed sheen near upper-left slope
                    if gcol == C("green", 4) and 10 <= x <= 21 and 8 <= y <= 14 and ((x + y) % 3 != 0):
                        col = C("midori", 5)
                    cv.set(x, y, col)
                    break

    # Crisp radial umbrella rib seams from crown (23, 7) to the 8 octagonal vertices
    rib_targets = [
        (14, 8, C("midori", 5)),
        (33, 8, C("green", 2)),
        (5, 12, C("midori", 6)),
        (42, 12, C("green", 1)),
        (3, 16, C("green", 4)),
        (15, 20, C("green", 4)),
        (32, 20, C("green", 1)),
        (44, 16, C("foliage", 0)),
    ]
    for rx_i, ry_i, rcol in rib_targets:
        cv.line(23, 7, rx_i, ry_i, rcol)

    # Outer back/side canopy silhouette darkening so edges read super clean
    cv.line(14, 8, 5, 12, C("green", 2))
    cv.line(5, 12, 3, 16, C("green", 2))
    cv.line(33, 8, 42, 12, C("foliage", 0))
    cv.line(42, 12, 44, 16, C("foliage", 0))

    # Hanging front octagonal valance flaps (4px drop along the 3 front facets)
    # 1) Left-front valance flap: x=3..14, y_top slopes 16 -> 20
    for x in range(3, 15):
        y_top = 16 + round((x - 3) * 3.5 / 11.0)
        cv.set(x, y_top, C("midori", 5))      # Lit front eave fold
        cv.set(x, y_top + 1, C("green", 3))
        cv.set(x, y_top + 2, C("coolwhite", 5))  # Municipal reflective white safety stripe
        cv.set(x, y_top + 3, C("green", 1))
        cv.set(x, y_top + 4, C("kuro", 0))       # Dark under-flap shadow rim

    # 2) Center-front valance flap: x=15..32, y_top=20
    for x in range(15, 33):
        cv.set(x, 20, C("green", 3))
        cv.set(x, 21, C("green", 2) if x < 24 else C("green", 1))
        cv.set(x, 22, C("coolwhite", 5) if x < 26 else C("coolwhite", 3))
        cv.set(x, 23, C("green", 1) if x < 24 else C("green", 0))
        cv.set(x, 24, C("kuro", 0))
    # Small municipal emblem badge on center valance (x=22..25, y=21..22)
    cv.set(23, 21, C("yellow", 4))
    cv.set(24, 21, C("teal", 4))
    # Notched slits separating the 3 hanging valance flaps
    cv.vline(15, 22, 24, C("kuro", 0))
    cv.vline(32, 22, 24, C("kuro", 0))

    # 3) Right-front valance flap: x=33..44, y_top slopes 20 -> 16
    for x in range(33, 45):
        y_top = 20 - round((x - 33) * 3.5 / 11.0)
        cv.set(x, y_top, C("green", 2))
        cv.set(x, y_top + 1, C("green", 0))
        cv.set(x, y_top + 2, C("coolwhite", 3))
        cv.set(x, y_top + 3, C("foliage", 0))
        cv.set(x, y_top + 4, C("kuro", 0))

    # Upper double-tier wind-vent cap (풍구, iconic Korean crosswalk sun-shelter crown: x=18..29, y=4..8)
    cv.hline(21, 26, 4, C("midori", 5))
    cv.hline(19, 28, 5, C("green", 4))
    cv.set(27, 5, C("green", 2))
    cv.set(28, 5, C("green", 1))
    cv.hline(17, 30, 6, C("green", 3))
    cv.hline(17, 23, 6, C("midori", 5))
    cv.hline(26, 30, 6, C("green", 1))
    cv.hline(18, 29, 7, C("foliage", 0))  # Crisp vent gap shadow under upper tier
    # Top steel finial cap
    cv.hline(23, 24, 3, C("steel", 5))
    cv.set(24, 3, C("steel", 3))

    return cv.im


GENERATORS = [
    ("mo2k-c13-traffic-light-v", (32, 64), "교차로 수직 신호등", gen_traffic_light_v),
    ("mo2k-c13-traffic-light-h", (64, 48), "대로변 4구 가로 신호등", gen_traffic_light_h),
    ("mo2k-c13-ped-signal-post", (16, 48), "보행자 신호등", gen_ped_signal_post),
    ("mo2k-c13-streetlight-mod", (32, 64), "모던 LED 가로등", gen_streetlight_mod),
    ("mo2k-c13-streetlight-dbl", (32, 64), "양면 트윈 가로등", gen_streetlight_dbl),
    ("mo2k-c13-antique-lamp-st", (16, 64), "클래식 장식 가로등", gen_antique_lamp_st),
    ("mo2k-c13-utility-pole-tr", (32, 64), "콘크리트 전봇대·변압기", gen_utility_pole_tr),
    ("mo2k-c13-solar-park-lamp", (16, 48), "태양광 보행로 등", gen_solar_park_lamp),
    ("mo2k-c13-street-banner-pl", (32, 64), "거리 축제 배너 가로등", gen_street_banner_pl),
    ("mo2k-c13-crosswalk-shade", (48, 48), "횡단보도 그늘막 파라솔", gen_crosswalk_shade),
]


def build_preview_4x(rendered: list[tuple[str, tuple[int, int], str, Image.Image]]) -> None:
    """Render a clean 5x2 4x nearest-neighbor QA contact sheet with 16px grid guides."""
    scale = 4
    cols = 5
    rows = 2
    cell_w = 300
    cell_h = 330
    pad = 20
    header_h = 48

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 32, 46, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 16),
        "Modern Objects 2000 - c13_b01 (Street Signals, Streetlights, Utility Pole & Shade Canopy) [4x QA | fable-city locked]",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (sid, (ew, eh), label_ko, im) in enumerate(rendered):
        c = idx % cols
        r = idx // cols
        cx0 = pad + c * cell_w
        cy0 = header_h + pad + r * cell_h

        # Card box
        draw.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6],
            fill=(50, 48, 64, 255),
            outline=(88, 86, 106, 255),
            width=1,
        )

        # Checker + 16px tile grid stage centered in card
        sw, sh = ew * scale, eh * scale
        sx0 = cx0 + (cell_w - sw) // 2
        sy0 = cy0 + 36 + (264 - sh) // 2

        for ty in range(0, sh, 16):
            for tx in range(0, sw, 16):
                chk = ((tx // 16) + (ty // 16)) % 2 == 0
                bg = (72, 70, 86, 255) if chk else (62, 60, 76, 255)
                draw.rectangle(
                    [sx0 + tx, sy0 + ty, min(sx0 + sw - 1, sx0 + tx + 15), min(sy0 + sh - 1, sy0 + ty + 15)],
                    fill=bg,
                )
        # 16px (64px at 4x) tile grid lines
        for gx in range(0, sw + 1, 16 * scale):
            draw.line([sx0 + gx, sy0, sx0 + gx, sy0 + sh], fill=(104, 102, 120, 255), width=1)
        for gy in range(0, sh + 1, 16 * scale):
            draw.line([sx0, sy0 + gy, sx0 + sw, sy0 + gy], fill=(104, 102, 120, 255), width=1)

        up = im.resize((sw, sh), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (sx0, sy0))

        # 1x thumbnail in top-right corner of card
        sheet.alpha_composite(im, (cx0 + cell_w - ew - 14, cy0 + 12))

        # Labels
        short_id = sid.replace("mo2k-c13-", "")
        draw.text((cx0 + 12, cy0 + 10), f"{idx + 1}. {short_id}", fill=(250, 243, 220, 255), font=font)
        draw.text(
            (cx0 + 12, cy0 + 24),
            f"{ew // 16}x{eh // 16} ({ew}x{eh}px) Class C",
            fill=(164, 220, 192, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    # Cross-check against catalog.json
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    expected = {it["id"]: (it["w"] * 16, it["h"] * 16) for it in cat["batches"]["c13_b01"]["items"]}

    allowed_rgb = {
        (col[0], col[1], col[2])
        for cols in PAL.values()
        for col in cols
    }

    rendered: list[tuple[str, tuple[int, int], str, Image.Image]] = []
    for sid, dims, label_ko, fn in GENERATORS:
        assert expected[sid] == dims, f"Dimension mismatch for {sid}: {dims} vs {expected[sid]}"
        im = fn()
        assert im.size == dims, f"Image size mismatch for {sid}: {im.size} vs {dims}"

        # Self-audit binary alpha, locked palette, zero pure black
        px = im.load()
        opaque = 0
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                assert a in (0, 255), f"Alpha violation at {sid} ({x},{y}): a={a}"
                if a == 255:
                    opaque += 1
                    assert (r, g, b) != (0, 0, 0), f"Pure black at {sid} ({x},{y})"
                    assert (r, g, b) in allowed_rgb, f"Palette violation at {sid} ({x},{y}): {(r, g, b)}"

        out_path = PIECES_DIR / f"{sid}.png"
        im.save(out_path)
        rendered.append((sid, dims, label_ko, im))
        print(f"[c13_b01] wrote {out_path.name} ({dims[0]}x{dims[1]}, opaque={opaque}px)")

    build_preview_4x(rendered)
    print(f"[c13_b01] wrote 4x QA contact sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
