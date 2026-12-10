#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF02 batch sf02_b10.

Slug: sf02_hangar_cargo_outpost / Batch: sf02_b10
Title: 우주선 외부 설비·선외 구조물·통신 안테나 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(
        self, x0: int, y0: int, x1: int, y1: int, cut: int, col: tuple[int, int, int, int]
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = min(x - x0, x1 - x)
                dy = min(y - y0, y1 - y)
                if dx + dy >= cut:
                    self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w02-ext-dish (3x3 = 48x48, Class A)
# Articulated white deep-space satellite dish mounted on an armored hull turret base.
# ---------------------------------------------------------------------------
def make_ext_dish() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    asp = R["asphalt"]
    org = R["orange"]
    cha = R["cha"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    til = R["tile"]

    # Soft bottom-right hull contact shadow
    c.ellipse(26, 42, 16, 4.5, asp[0])
    c.ellipse(25, 41, 15, 4.0, asp[1])

    # Armored octagonal hull turret base (x=9..38, y=31..44)
    c.chamfer_rect(9, 34, 38, 44, 4, stl[0])
    c.chamfer_rect(10, 35, 37, 43, 3, stl[2])
    # Front elevation armor plates on base skirt (y=36..43)
    c.rect(14, 37, 33, 43, stl[3])
    c.hline(14, 33, 37, ibu[5])
    c.hline(14, 33, 43, stl[1])
    # Corner anchor bolting lugs
    for lx0, lx1 in ((9, 12), (35, 38)):
        c.rect(lx0, 39, lx1, 42, stl[1])
        c.rect(lx0 + 1, 39, lx1 - 1, 41, ibu[4])
        c.px(lx0 + 1, 39, ibu[6])
    # Azimuth gear teeth & front telemetry junction panel
    for gx in range(13, 35, 3):
        c.px(gx, 36, stl[1])
        c.px(gx + 1, 36, ibu[5])
    c.rect(19, 38, 28, 42, stl[1])
    c.rect(20, 39, 27, 41, kur[2])
    c.px(21, 40, tel[4])
    c.px(22, 40, gls[6])
    c.px(25, 40, org[4])
    c.px(26, 40, org[5])

    # 3/4 Top plane of armored turret base ring (cy=34, rx=13, ry=4.5)
    c.ellipse(23.5, 34, 13.5, 4.6, stl[1])
    c.ellipse(23.5, 34, 12.4, 3.8, cwh[3])
    c.ellipse(23.0, 33.6, 11.2, 3.2, wht[5])
    c.ellipse(23.5, 34, 8.2, 2.5, stl[2])
    c.ellipse(23.5, 34, 7.0, 2.0, ibu[4])

    # Articulated U-yoke elevation gimbal & twin hydraulic struts (y=24..34)
    c.rect(16, 26, 19, 34, stl[1])
    c.rect(17, 27, 18, 33, ibu[5])
    c.rect(28, 26, 31, 34, stl[1])
    c.rect(29, 27, 30, 33, stl[4])
    c.rect(19, 31, 28, 33, stl[2])
    c.hline(19, 28, 31, ibu[5])
    # Hydraulic elevation pistons
    c.line(14, 34, 17, 25, stl[2])
    c.line(15, 34, 18, 25, ibu[6])
    c.line(32, 34, 29, 25, stl[3])
    c.px(16, 28, org[4])
    c.px(31, 28, org[3])

    # Parabolic deep-space dish bowl tilted up-left in 3/4 perspective
    # Back/lower rim thickness shadow (slightly offset down-right)
    c.ellipse(24.5, 17.5, 19.2, 12.6, stl[1])
    c.ellipse(24.2, 17.0, 18.8, 12.3, til[2])

    # Main parabolic reflector ellipse (cx=23.5, cy=15.5, rx=18.8, ry=12.0)
    cx, cy, rx, ry = 23.5, 15.5, 18.8, 12.0
    for y in range(2, 30):
        for x in range(3, 44):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                dist = math.sqrt(d2)
                if dist > 0.91:
                    # Material-colored outer contour (cool slate/white-dark, never pure black)
                    col = cwh[0] if (dx + dy) < 0 else stl[1]
                elif dist > 0.81:
                    # Raised outer armor rim collar (sunlit top-left, shaded bottom-right)
                    col = wht[6] if (dx + dy) < -0.15 else (wht[4] if (dx + dy) < 0.35 else cwh[2])
                else:
                    # Concave inner parabolic bowl: top-left sunlight strikes the inner lower-right wall
                    # while upper-left inner recess has soft concave shadow!
                    concave_light = (dx * 0.55 + dy * 0.65)
                    if concave_light < -0.32:
                        col = cwh[2]
                    elif concave_light < -0.05:
                        col = cwh[3]
                    elif concave_light < 0.24:
                        col = wht[4]
                    elif concave_light < 0.48:
                        col = wht[5]
                    else:
                        col = wht[6]
                c.px(x, y, col)

    # Radial structural gore ribs inside the dish bowl (8 spokes)
    rib_ends = [
        (8, 15), (12, 8), (23, 5), (35, 8),
        (39, 15), (35, 23), (24, 25), (12, 23),
    ]
    for rx1, ry1 in rib_ends:
        c.line(23, 16, rx1, ry1, cwh[2])
    # Concentric stiffener ring inside dish
    for deg in range(0, 360, 5):
        rad = math.radians(deg)
        px_x = int(round(cx + math.cos(rad) * 11.5))
        px_y = int(round(cy + math.sin(rad) * 7.2))
        c.px(px_x, px_y, cwh[2] if deg < 180 else wht[5])

    # Orange/gold spacecraft markings on dish rim quadrants
    c.rect(6, 14, 8, 16, org[4])
    c.px(7, 14, org[5])
    c.rect(39, 15, 41, 17, org[3])
    c.rect(22, 4, 25, 5, org[4])

    # Central gold-copper Cassegrain feed cone & armored hub (cx=23, cy=16)
    c.ellipse(23.5, 16.5, 5.2, 3.6, stl[1])
    c.ellipse(23.5, 16.2, 4.3, 2.9, cha[4])
    c.ellipse(23.2, 15.9, 3.2, 2.1, org[4])
    c.ellipse(23.0, 15.6, 1.8, 1.3, gls[2])
    c.px(22, 15, org[5])

    # Tripod feed-horn struts converging to focal sub-reflector (up-left at x=21, y=9)
    # Strut shadows on dish first
    c.line(11, 22, 22, 12, cwh[1])
    c.line(36, 21, 23, 12, cwh[1])
    # Crisp titanium tripod struts
    c.line(9, 19, 20, 9, stl[2])
    c.line(10, 19, 20, 10, ibu[6])
    c.line(37, 18, 23, 9, stl[2])
    c.line(36, 18, 23, 10, ibu[5])
    c.line(23, 5, 21, 8, ibu[6])

    # Focal sub-reflector & deep-space cyan telemetry transceiver pod (x=18..24, y=6..11)
    c.rect(19, 7, 24, 11, stl[1])
    c.rect(20, 8, 23, 10, wht[5])
    c.hline(20, 22, 8, wht[6])
    # Glowing cyan transceiver emitter & red aviation/orbital strobe tip
    c.rect(20, 9, 22, 10, gls[5])
    c.px(21, 9, gls[6])
    c.px(21, 5, stl[2])
    c.px(21, 6, red[4])
    c.px(22, 6, red[5])

    return c


# ---------------------------------------------------------------------------
# 2. sf-w02-ext-thrust (2x2 = 32x32, Class A)
# Quad-nozzle titanium maneuvering thruster cluster bolted to heavy hull plating.
# ---------------------------------------------------------------------------
def make_ext_thrust() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    asp = R["asphalt"]
    org = R["orange"]
    cha = R["cha"]
    gls = R["glass"]
    til = R["tile"]

    # Soft bottom-right hull contact shadow
    c.chamfer_rect(8, 25, 28, 30, 4, asp[0])
    c.chamfer_rect(9, 26, 27, 29, 3, asp[1])

    # Left & Right lateral conical RCS thruster bells (protruding past hull block!)
    # Left nozzle bell (x=1..8, y=13..22)
    for dx_i, x in enumerate(range(1, 9)):
        half_h = 4 - (dx_i // 3)
        yc = 17
        c.vline(x, yc - half_h - 1, yc + half_h + 1, stl[0])
        c.vline(x, yc - half_h, yc + half_h, ibu[3] if dx_i % 2 == 0 else stl[3])
        c.px(x, yc - half_h, ibu[6])
        c.px(x, yc - half_h + 1, ibu[5])
        c.px(x, yc + half_h, stl[1])
    # Left nozzle open dark lip
    c.vline(1, 14, 20, stl[1])
    c.vline(2, 15, 19, kur[0])
    c.px(2, 17, gls[3])

    # Right nozzle bell (x=23..30, y=13..22)
    for dx_i, x in enumerate(range(30, 22, -1)):
        half_h = 4 - (dx_i // 3)
        yc = 17
        c.vline(x, yc - half_h - 1, yc + half_h + 1, stl[0])
        c.vline(x, yc - half_h, yc + half_h, stl[2] if dx_i % 2 == 0 else stl[3])
        c.px(x, yc - half_h, ibu[5])
        c.px(x, yc + half_h, kur[1])
    c.vline(30, 14, 20, stl[1])
    c.vline(29, 15, 19, kur[0])
    c.px(29, 17, gls[3])

    # Octagonal heavy hull mounting flange & central thruster pod (x=6..25, y=6..25)
    c.chamfer_rect(6, 6, 25, 25, 4, stl[0])
    c.chamfer_rect(7, 7, 24, 24, 3, stl[2])

    # 3/4 Top armored thermal shroud plane (y=7..14 -> ~35% height)
    c.chamfer_rect(8, 7, 23, 14, 3, wht[4])
    c.hline(10, 21, 7, wht[6])
    c.hline(9, 22, 8, wht[5])
    c.hline(8, 23, 13, wht[5])
    c.hline(8, 23, 14, stl[1])  # crisp front step overhang shadow
    # Orange RCS hazard markings on top cowling corners
    c.rect(8, 10, 10, 12, org[4])
    c.px(8, 10, org[5])
    c.rect(21, 10, 23, 12, org[3])

    # Top-pointing vertical vernier RCS nozzle bell (cx=15.5, y=1..9)
    c.ellipse(15.5, 4.0, 5.2, 2.8, stl[0])
    c.rect(11, 4, 20, 8, stl[2])
    c.vline(12, 4, 8, ibu[5])
    c.vline(13, 4, 8, ibu[6])
    c.vline(18, 4, 8, stl[3])
    c.vline(19, 4, 8, stl[1])
    c.hline(11, 20, 8, stl[1])
    # Open 3/4 elliptical exhaust throat at top
    c.ellipse(15.5, 3.5, 4.5, 2.2, ibu[5])
    c.ellipse(15.5, 3.5, 3.4, 1.5, kur[0])
    c.px(15, 3, gls[3])
    c.px(16, 3, gls[4])

    # Front central titanium manifold block & copper propellant feed lines (y=15..23)
    c.rect(9, 15, 22, 23, til[2])
    c.frame(9, 15, 22, 23, stl[1])
    # Copper hydrazine propellant lines feeding left/right/bottom nozzles
    c.hline(8, 23, 16, cha[5])
    c.hline(8, 23, 17, cha[3])
    c.px(11, 16, cha[6])
    c.px(20, 16, cha[6])
    # Corner hex bolts on hull flange
    for bx, by in ((8, 8), (23, 8), (8, 22), (23, 22)):
        c.px(bx, by, ibu[6])
        c.px(bx, by + 1, stl[1])

    # Front/Bottom 4th attitude thruster nozzle bell (x=10..21, y=19..29)
    for dy_i, y in enumerate(range(19, 28)):
        grow = dy_i // 2
        x0 = 12 - grow
        x1 = 19 + grow
        c.hline(x0 - 1, x1 + 1, y, stl[0])
        shade = ibu[5] if dy_i % 2 == 0 else stl[3]
        c.hline(x0, x1, y, shade)
        c.px(x0, y, ibu[6])
        c.px(x0 + 1, y, ibu[5])
        c.px(x1, y, stl[1])
    # Forward-angled elliptical mouth of bottom nozzle (y=26..29)
    c.ellipse(15.5, 27.2, 6.2, 2.6, stl[0])
    c.ellipse(15.5, 27.2, 5.3, 2.0, ibu[5])
    c.ellipse(15.5, 27.3, 4.1, 1.4, kur[0])
    c.px(15, 27, gls[4])
    c.px(16, 27, gls[5])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w02-ext-rad (4x2 = 64x32, Class A)
# Accordion-folded white-and-copper spacecraft thermal radiator panel array.
# ---------------------------------------------------------------------------
def make_ext_rad() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    asp = R["asphalt"]
    org = R["orange"]
    cha = R["cha"]
    aka = R["aka"]
    gls = R["glass"]

    # Soft bottom-right hull contact shadow following sawtooth footprint
    c.rect(4, 27, 14, 30, asp[0])
    c.rect(14, 27, 62, 29, asp[0])
    c.hline(6, 61, 30, asp[1])

    # Left armored coolant manifold & deployment hinge housing (x=2..13, y=5..28)
    c.chamfer_rect(2, 5, 13, 28, 2, stl[0])
    # 3/4 Top manifold cap (y=6..12 -> 7px visible top plane)
    c.rect(3, 6, 12, 11, wht[5])
    c.hline(4, 11, 6, wht[6])
    c.hline(3, 12, 11, wht[6])
    c.hline(3, 12, 12, stl[1])
    # Top circular coolant valve cap & orange warning stripe
    c.rect(5, 7, 9, 9, stl[2])
    c.rect(6, 7, 8, 8, cha[5])
    c.hline(3, 12, 10, org[4])

    # Front elevation of manifold block (y=13..27)
    c.rect(3, 13, 12, 27, stl[3])
    c.vline(3, 13, 26, ibu[5])
    c.vline(12, 13, 26, stl[1])
    # Twin copper heat-exchanger headers + cyan pressure gauge
    c.rect(5, 14, 10, 17, stl[1])
    c.rect(6, 15, 9, 16, gls[5])
    c.px(6, 15, gls[6])
    c.hline(5, 13, 19, cha[5])
    c.hline(5, 13, 20, org[3])
    c.hline(5, 13, 23, cha[5])
    c.hline(5, 13, 24, org[3])
    # Base mounting bolts
    c.px(4, 26, ibu[6])
    c.px(11, 26, ibu[6])

    # Support standoff feet under radiator boom (x=35..38 and x=56..59)
    for fx in (35, 56):
        c.rect(fx, 25, fx + 3, 28, stl[1])
        c.rect(fx + 1, 25, fx + 2, 27, ibu[4])

    # Accordion-folded 6-pleat white & copper thermal radiator array (x=13..60, y=4..26)
    # 6 panels, each 8px wide: alternating forward-slanted sunlit pleat & backward-slanted shaded pleat!
    for p in range(6):
        x0 = 13 + p * 8
        x1 = x0 + 7
        sunlit = (p % 2 == 0)

        for dx in range(8):
            x = x0 + dx
            # Sawtooth 3/4 accordion fold shift: y shifts by 0..3px across each 8px pleat
            shift = (dx // 2) if sunlit else ((7 - dx) // 2)
            yt = 4 + shift          # top back edge (4..7)
            yf = yt + 5             # 3/4 top thickness/fold plane (5px deep!)
            yb = 23 + shift         # bottom front edge (23..26)

            # Outer material-colored outline
            c.px(x, yt - 1, cwh[0] if sunlit else stl[1])
            c.px(x, yb + 1, stl[0])

            # 3/4 Top pleat rim & copper coolant jumper manifold
            for y in range(yt, yf):
                if y == yt:
                    c.px(x, y, wht[6] if sunlit else cwh[3])
                elif y == yf - 1:
                    c.px(x, y, wht[6] if sunlit else cwh[4])
                else:
                    c.px(x, y, wht[5] if sunlit else cwh[2])

            # Copper manifold jumper tube running across top plane center
            c.px(x, yt + 2, cha[6] if sunlit else cha[4])
            c.px(x, yt + 3, org[3] if sunlit else aka[3])

            # Step shadow under top hinge bar
            c.px(x, yf, cwh[1] if sunlit else stl[2])

            # Front vertical thermal radiator fin face (yf+1 .. yb)
            for y in range(yf + 1, yb + 1):
                rel_y = y - (yf + 1)
                if y == yb:
                    c.px(x, y, stl[3] if sunlit else stl[1])
                elif rel_y in (2, 3, 6, 7, 10, 11):
                    # Embedded copper micro-channel heat-rejection strips!
                    if 1 <= dx <= 6:
                        if rel_y in (2, 6, 10):
                            c.px(x, y, cha[6] if sunlit else cha[4])
                        else:
                            c.px(x, y, org[3] if sunlit else cha[3])
                    else:
                        c.px(x, y, wht[5] if sunlit else cwh[2])
                else:
                    # Ceramic white thermal radiator coating
                    c.px(x, y, wht[5] if sunlit else cwh[2])

        # Crisp fold crease line between accordion panels
        crease_col = wht[6] if not sunlit else stl[2]
        c.vline(x0, 5, 24, crease_col)

    # Right end-cap structural deployment bar & tie-down clamp (x=61..62, y=6..25)
    c.vline(61, 6, 25, stl[2])
    c.vline(62, 7, 24, stl[0])
    c.px(61, 8, org[4])
    c.px(61, 22, org[4])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w02-ext-hatch (3x2 = 48x32, Class A)
# Circular armored escape-pod launch ring set into reinforced hull deck.
# ---------------------------------------------------------------------------
def make_ext_hatch() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    asp = R["asphalt"]
    org = R["orange"]
    gls = R["glass"]
    til = R["tile"]
    grn = R["green"]

    # Soft bottom-right hull contact shadow under raised coaming & side latch pods
    c.ellipse(25, 21, 21, 9.5, asp[0])
    c.rect(4, 21, 45, 27, asp[0])
    c.ellipse(25, 21, 19.5, 8.8, asp[1])

    # Left & Right pneumatic umbilical disconnect boxes flanking the launch ring
    for bx0, bx1, is_left in ((2, 8, True), (39, 45, False)):
        c.chamfer_rect(bx0, 11, bx1, 23, 1, stl[0])
        # 3/4 top cap (y=12..16)
        c.rect(bx0 + 1, 12, bx1 - 1, 15, wht[5] if is_left else cwh[3])
        c.hline(bx0 + 1, bx1 - 1, 12, wht[6] if is_left else cwh[4])
        c.hline(bx0 + 1, bx1 - 1, 16, stl[1])
        # Front face (y=17..22)
        c.rect(bx0 + 1, 17, bx1 - 1, 22, stl[3] if is_left else stl[2])
        c.px(bx0 + 2, 19, grn[4] if is_left else org[4])
        c.px(bx0 + 3, 19, grn[5] if is_left else org[5])
        c.hline(bx0 + 2, bx1 - 2, 21, org[3])

    # Cylindrical front elevation wall of the raised armored launch coaming (y=14..28)
    cx, cy = 23.5, 13.5
    rx_out, ry_out = 18.2, 9.2
    skirt_h = 6
    for x in range(5, 43):
        dx = (x - cx) / rx_out
        if abs(dx) <= 1.0:
            y_rim = int(round(cy + math.sqrt(max(0.0, 1.0 - dx * dx)) * ry_out))
            for dy in range(1, skirt_h + 1):
                y = y_rim + dy
                if dy == skirt_h:
                    col = stl[0]
                elif abs(x - cx) < 1.5 or abs(x - 13) <= 1 or abs(x - 34) <= 1:
                    # Vertical armored stiffener ribs on front cylinder skirt
                    col = ibu[5] if x < cx else stl[2]
                elif dy in (2, 3) and (15 <= x <= 20 or 27 <= x <= 32):
                    # High-visibility orange/dark hazard chevrons on front coaming!
                    col = org[4] if ((x + dy) % 3 != 0) else kur[1]
                else:
                    col = stl[4] if dx < -0.25 else (stl[3] if dx < 0.35 else stl[2])
                c.px(x, y, col)

    # 3/4 Top plane of circular armored docking collar (cx=23.5, cy=13.5)
    for y in range(3, 25):
        for x in range(4, 44):
            dx = (x - cx) / rx_out
            dy = (y - cy) / ry_out
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.0:
                if d > 0.90:
                    # Outer collar contour
                    col = cwh[0] if (dx + dy) < 0 else stl[0]
                elif d > 0.63:
                    # Raised white-and-titanium armored launch ring top surface
                    col = wht[6] if (dx + dy) < -0.35 else (wht[5] if (dx + dy) < 0.25 else cwh[3])
                elif d > 0.54:
                    # Inner recessed vertical lip wall (back wall shaded, front lip sunlit!)
                    col = stl[1] if dy < 0.1 else ibu[6]
                else:
                    # Sunken 6-petal titanium blast-iris hatch doors inside launch tube
                    ang = math.degrees(math.atan2(dy, dx)) % 360
                    # 6 radial iris seam lines every 60 degrees
                    seam_dist = min(ang % 60, 60 - (ang % 60))
                    if seam_dist < 5.5 and d > 0.18:
                        col = kur[1]
                    else:
                        sector = int(ang // 60)
                        if sector in (2, 3):
                            col = til[4]
                        elif sector in (1, 4):
                            col = til[3]
                        else:
                            col = til[2]
                c.px(x, y, col)

    # 8 Heavy magnetic pod-release clamps spaced around the circular collar rim
    clamp_angles = [0, 45, 90, 135, 180, 225, 270, 315]
    for deg in clamp_angles:
        rad = math.radians(deg)
        kx = int(round(cx + math.cos(rad) * 14.2))
        ky = int(round(cy + math.sin(rad) * 7.1))
        c.rect(kx - 1, ky - 1, kx + 1, ky + 1, stl[2])
        c.px(kx - 1, ky - 1, ibu[6])
        if deg in (90, 270):
            c.px(kx, ky, org[4])

    # Central reinforced escape-pod observation viewport glowing deep sapphire-cyan
    c.ellipse(23.5, 14.0, 4.2, 2.3, stl[1])
    c.ellipse(23.5, 14.0, 3.1, 1.6, gls[3])
    c.ellipse(23.2, 13.8, 2.0, 1.0, gls[5])
    c.px(22, 13, gls[6])
    c.px(23, 13, wht[6])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w02-ext-mast (2x3 = 32x48, Class A)
# Sleek multi-probe scientific sensor spire blinking with cyan telemetry tips.
# ---------------------------------------------------------------------------
def make_ext_mast() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    asp = R["asphalt"]
    org = R["orange"]
    cha = R["cha"]
    gls = R["glass"]
    tel = R["teal"]

    # Soft bottom-right hull contact shadow
    c.ellipse(17, 43, 10, 3.2, asp[0])
    c.ellipse(16.5, 42.5, 9, 2.6, asp[1])

    # Octagonal armored hull pedestal base (x=7..24, y=34..44)
    c.chamfer_rect(7, 34, 24, 44, 3, stl[0])
    # 3/4 Top sloped flange cap (y=35..39)
    c.chamfer_rect(8, 35, 23, 39, 2, wht[4])
    c.hline(10, 21, 35, wht[6])
    c.hline(9, 22, 36, wht[5])
    c.hline(8, 23, 39, wht[6])
    c.hline(8, 23, 40, stl[1])
    # Front base junction collar & cyan telemetry bar (y=41..43)
    c.rect(9, 41, 22, 43, stl[3])
    c.vline(9, 41, 43, ibu[5])
    c.rect(12, 41, 19, 42, kur[1])
    c.px(13, 41, tel[4])
    c.px(14, 41, gls[6])
    c.px(16, 41, tel[5])
    c.px(18, 41, org[4])
    # Anchor bolts
    c.px(8, 42, ibu[6])
    c.px(23, 42, ibu[5])

    # Diagonal mast stabilizer gusset struts at base (y=29..36)
    c.line(10, 36, 14, 29, stl[2])
    c.line(11, 36, 14, 30, ibu[5])
    c.line(21, 36, 17, 29, stl[2])
    c.line(20, 36, 17, 30, stl[4])

    # Central precision lattice/tubular titanium sensor spire (x=14..17, y=7..37)
    c.rect(14, 10, 17, 37, stl[1])
    c.vline(15, 10, 36, wht[5])
    c.vline(16, 10, 36, cwh[3])
    # Structural collar rings along spire
    for cy_ring in (14, 21, 28, 34):
        c.rect(13, cy_ring, 18, cy_ring + 1, stl[1])
        c.hline(14, 17, cy_ring, ibu[6])

    # Crown apex plasma/radiation needle & glowing cyan telemetry tip (y=2..10)
    c.vline(15, 4, 10, ibu[6])
    c.vline(16, 5, 10, stl[3])
    # Ion-collector toroid rings near apex
    c.hline(13, 18, 8, ibu[5])
    c.hline(14, 17, 6, ibu[6])
    # Luminous cyan apex beacon
    c.rect(14, 2, 17, 4, gls[4])
    c.rect(15, 2, 16, 3, gls[6])
    c.px(15, 1, tel[5])

    # Upper-Left Boom: Cosmic-ray / solar-wind drum & upturned cyan probe (x=3..14, y=10..17)
    c.hline(5, 13, 14, stl[1])
    c.hline(5, 13, 13, ibu[5])
    # Cylindrical white-and-gold foil sensor canister (x=6..10, y=11..16)
    c.rect(6, 11, 10, 16, stl[1])
    c.rect(7, 12, 9, 15, wht[5])
    c.px(7, 12, wht[6])
    c.vline(8, 12, 15, cha[6])  # gold kapton radiation foil band
    # Upturned outer probe tip at x=3..4
    c.vline(4, 10, 14, ibu[5])
    c.rect(3, 8, 5, 10, gls[4])
    c.px(4, 8, tel[5])
    c.px(4, 9, gls[6])

    # Mid-Right Boom: Magnetometer sphere & particle spectrometer (x=18..28, y=18..24)
    c.hline(18, 26, 21, ibu[5])
    c.hline(18, 26, 22, stl[1])
    # Spherical titanium magnetometer head at x=25..29
    c.ellipse(26.5, 21.0, 2.6, 2.6, stl[1])
    c.ellipse(26.3, 20.8, 1.8, 1.8, ibu[6])
    c.px(26, 20, wht[6])
    c.px(28, 18, tel[5])  # glowing cyan tip spike above sphere
    c.px(28, 19, gls[6])
    # Spectrometer box on inner right boom (x=19..22, y=19..23)
    c.rect(19, 19, 22, 23, stl[2])
    c.rect(20, 20, 21, 21, gls[6])

    # Lower Cross-Arms: Left gold micrometeoroid acoustic plate + Right telemetry dishlet (y=26..31)
    c.hline(6, 13, 28, ibu[5])
    c.hline(6, 13, 29, stl[1])
    # Tilted gold sensor vane on left (x=4..8, y=26..30)
    c.rect(4, 26, 8, 30, stl[1])
    c.rect(5, 27, 7, 29, cha[5])
    c.px(5, 27, org[5])
    # Right mini telemetry pod (x=18..25, y=27..30)
    c.hline(18, 23, 28, ibu[5])
    c.hline(18, 23, 29, stl[1])
    c.rect(22, 26, 26, 30, stl[1])
    c.rect(23, 27, 25, 29, wht[5])
    c.px(25, 28, tel[5])
    c.px(24, 28, gls[6])

    return c


# ---------------------------------------------------------------------------
# 6. sf-w02-ext-tank (3x3 = 48x48, Class A)
# Ribbed spherical white-and-orange orbital propellant tank in a truss frame.
# ---------------------------------------------------------------------------
def make_ext_tank() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    asp = R["asphalt"]
    org = R["orange"]
    cha = R["cha"]
    gls = R["glass"]

    # Soft bottom-right hull contact shadow under truss frame & sphere
    c.chamfer_rect(8, 41, 43, 46, 4, asp[0])
    c.ellipse(25, 42, 16, 4, asp[1])

    # Rear upper truss frame girders (drawn behind sphere, y=8..20)
    c.rect(8, 8, 39, 10, stl[1])
    c.hline(9, 38, 8, stl[4])
    # Rear corner columns & rear X-braces
    c.rect(8, 8, 10, 42, stl[1])
    c.rect(37, 8, 39, 42, stl[1])
    c.line(10, 10, 20, 18, stl[2])
    c.line(37, 10, 27, 18, stl[2])

    # Spherical white-and-orange LH2 cryogenic propellant tank (cx=23.5, cy=23.5, r=15.6)
    cx, cy, rad = 23.5, 23.5, 15.6
    for y in range(7, 41):
        for x in range(7, 41):
            dx = (x - cx) / rad
            dy = (y - cy) / rad
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                dz = math.sqrt(max(0.0, 1.0 - d2))
                dist = math.sqrt(d2)
                # Top-left directional light vector (-0.52, -0.55, 0.65)
                lit = (-0.52 * dx) + (-0.55 * dy) + (0.65 * dz)

                # 3/4 foreshortened equatorial orange thermal-insulation band
                eq_y = dy - 0.14 * dz  # curves slightly downward in front for 3/4 view!
                is_orange_band = (-0.24 <= eq_y <= 0.22)
                is_band_border = (-0.29 <= eq_y < -0.24) or (0.22 < eq_y <= 0.27)
                # Meridian structural ribs (3 curved vertical longitudes)
                lon = math.atan2(dx, max(0.05, dz))
                is_rib = any(abs(lon - target) < 0.09 for target in (-0.72, 0.0, 0.72))

                if dist > 0.93:
                    col = org[0] if is_orange_band else stl[1]
                elif is_band_border:
                    col = stl[2] if lit < 0.2 else stl[4]
                elif is_orange_band:
                    if is_rib:
                        col = org[5] if lit > 0.35 else (org[3] if lit > -0.05 else org[1])
                    else:
                        if lit > 0.58:
                            col = org[5]
                        elif lit > 0.28:
                            col = org[4]
                        elif lit > -0.05:
                            col = org[3]
                        elif lit > -0.32:
                            col = org[2]
                        else:
                            col = org[1]
                else:
                    if is_rib:
                        col = wht[6] if lit > 0.4 else (cwh[2] if lit > 0.0 else stl[3])
                    else:
                        if lit > 0.68:
                            col = wht[6]
                        elif lit > 0.38:
                            col = wht[5]
                        elif lit > 0.10:
                            col = wht[4]
                        elif lit > -0.18:
                            col = cwh[2]
                        elif lit > -0.40:
                            col = cwh[1]
                        else:
                            col = stl[2]
                c.px(x, y, col)

    # Top polar cryo-valve dome & pressure-relief cap (cx=23.5, y=5..10)
    c.ellipse(23.5, 8.0, 5.5, 2.2, stl[1])
    c.ellipse(23.5, 7.6, 4.5, 1.7, ibu[5])
    c.rect(21, 4, 26, 7, stl[1])
    c.rect(22, 5, 25, 6, cha[5])
    c.px(22, 5, org[5])

    # Foreground 3/4 structural truss cradle columns, lower ring girder & bolted footpads
    # Front-Left & Front-Right heavy vertical truss columns (x=5..8 and x=39..42, y=13..44)
    for px0, is_left in ((5, True), (39, False)):
        c.rect(px0, 13, px0 + 3, 44, stl[0])
        c.vline(px0 + 1, 14, 43, ibu[5] if is_left else stl[4])
        c.vline(px0 + 2, 14, 43, stl[3] if is_left else stl[2])
        # Diagonal connecting gussets from rear columns (8 / 37) to front columns (5 / 42)
        c.line(8 if is_left else 38, 9, px0 + 1, 14, ibu[5])
        # Bolted deck footpad (y=41..44)
        c.rect(px0 - 1, 41, px0 + 4, 44, stl[1])
        c.hline(px0, px0 + 3, 41, ibu[6] if is_left else ibu[5])
        c.hline(px0, px0 + 3, 42, stl[3])
        c.px(px0, 43, ibu[6])
        c.px(px0 + 3, 43, ibu[5])

    # Front horizontal mid-ring cradle bar & lower cross-girder (y=28..30 and y=39..41)
    c.rect(8, 28, 39, 30, stl[1])
    c.hline(8, 39, 28, ibu[5])
    c.hline(8, 39, 29, stl[3])
    # Rivet spacing along front cradle girder
    for rx_i in range(10, 38, 5):
        c.px(rx_i, 29, ibu[6])

    # Lower diagonal truss X-struts below cradle ring (y=30..41)
    c.line(8, 30, 19, 40, stl[2])
    c.line(9, 30, 20, 40, ibu[5])
    c.line(39, 30, 28, 40, stl[2])
    c.line(38, 30, 27, 40, stl[4])
    c.rect(8, 39, 39, 41, stl[1])
    c.hline(8, 39, 39, stl[4])

    # Insulated cryo feed pipe descending on right to front telemetry valve manifold (x=30..38, y=34..43)
    c.vline(35, 11, 34, stl[1])
    c.vline(34, 11, 34, cha[5])
    c.rect(29, 34, 37, 43, stl[0])
    c.rect(30, 35, 36, 42, wht[4])
    c.hline(30, 36, 35, wht[6])
    c.rect(31, 37, 35, 40, kur[1])
    c.px(32, 38, gls[6])
    c.px(33, 38, gls[5])
    c.px(34, 39, org[4])

    return c


# ---------------------------------------------------------------------------
# 7. sf-w02-ext-light (2x3 = 32x48, Class A)
# Armored floodlight mast casting bright cool-white work illumination.
# ---------------------------------------------------------------------------
def make_ext_light() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    asp = R["asphalt"]
    org = R["orange"]
    gls = R["glass"]
    grn = R["green"]

    # Soft bottom-right hull contact shadow
    c.chamfer_rect(8, 41, 27, 46, 3, asp[0])
    c.chamfer_rect(9, 42, 26, 45, 2, asp[1])

    # Armored ballast & battery pedestal base (x=6..25, y=32..44)
    c.chamfer_rect(6, 32, 25, 44, 3, stl[0])
    # 3/4 Top plane of ballast housing (y=33..37 -> 5px deep visible top)
    c.chamfer_rect(7, 33, 24, 37, 2, wht[4])
    c.hline(9, 22, 33, wht[6])
    c.hline(8, 23, 34, wht[5])
    c.hline(7, 24, 37, wht[6])
    c.hline(7, 24, 38, stl[1])

    # Front elevation of base (y=39..43) with hazard chevrons & breaker LED
    c.rect(7, 39, 24, 43, stl[3])
    c.vline(7, 39, 43, ibu[5])
    c.vline(24, 39, 43, stl[1])
    # Outrigger tripod stabilizing feet on left & right (x=4..6 and x=25..27)
    c.rect(4, 40, 6, 43, stl[1])
    c.rect(5, 40, 6, 42, ibu[5])
    c.rect(25, 40, 27, 43, stl[1])
    c.rect(25, 40, 26, 42, stl[3])
    # Orange/dark industrial warning stripe & green power indicator
    for sx in range(9, 18):
        c.px(sx, 41, org[4] if sx % 2 == 0 else kur[1])
        c.px(sx, 42, org[3] if sx % 2 == 1 else kur[1])
    c.rect(19, 40, 22, 42, kur[1])
    c.px(20, 41, grn[4])
    c.px(21, 41, grn[5])

    # Telescoping steel mast & coiled power cable (x=13..18, y=18..35)
    c.rect(13, 24, 18, 35, stl[1])
    c.vline(14, 24, 35, ibu[6])
    c.vline(15, 24, 35, ibu[4])
    c.vline(16, 24, 35, stl[3])
    c.vline(17, 24, 35, stl[2])
    # Upper inner telescoping pole (x=14..17, y=18..24)
    c.rect(14, 18, 17, 24, stl[1])
    c.vline(15, 18, 24, wht[5])
    c.vline(16, 18, 24, ibu[4])
    # Locking clamp collar with amber latch lever at y=24..25
    c.rect(12, 24, 19, 25, stl[1])
    c.hline(13, 18, 24, ibu[6])
    c.px(19, 24, org[4])
    # Coiled power conduit wrapping mast
    for cy_c in (27, 30, 33):
        c.hline(12, 18, cy_c, kur[2])
        c.px(12, cy_c, stl[3])

    # Wide U-shaped elevation gimbal bracket supporting twin floodlight head (x=6..25, y=15..20)
    c.rect(7, 19, 24, 20, stl[1])
    c.hline(8, 23, 19, ibu[5])
    c.rect(4, 11, 6, 19, stl[1])
    c.vline(5, 12, 18, ibu[5])
    c.rect(25, 11, 27, 19, stl[1])
    c.vline(26, 12, 18, stl[3])

    # Twin-bank armored LED floodlight head (x=5..26, y=4..17)
    c.chamfer_rect(5, 4, 26, 17, 2, stl[0])
    # 3/4 Top armored heat-sink hood (y=5..9 -> ~36% of lamp head height!)
    c.rect(6, 5, 25, 9, wht[4])
    c.hline(7, 24, 5, wht[6])
    c.hline(6, 25, 9, wht[6])
    # Cooling heat-sink fin grooves on top hood
    for fx in range(8, 24, 3):
        c.vline(fx, 6, 8, cwh[1])
        c.vline(fx + 1, 6, 8, wht[5])
    # Top amber warning strobe beacon (x=14..17, y=2..4)
    c.rect(14, 2, 17, 4, stl[1])
    c.rect(15, 2, 16, 3, org[4])
    c.px(15, 2, org[5])

    # Front twin recessed blazing cool-white LED emitter matrices (y=10..16)
    c.hline(6, 25, 10, stl[1])  # glare visor shadow
    c.rect(6, 11, 25, 16, stl[2])
    # Left & Right LED array cavities (x=7..14 and x=17..24, y=11..15)
    for lx0 in (7, 17):
        c.rect(lx0, 11, lx0 + 7, 15, gls[2])
        c.rect(lx0 + 1, 11, lx0 + 6, 14, gls[5])
        # Blazing cool-white LED emitter diodes (2 rows x 3 cells)
        for ex in (lx0 + 1, lx0 + 3, lx0 + 5):
            c.px(ex, 12, wht[6])
            c.px(ex + 1, 12, gls[6])
            c.px(ex, 14, gls[6])
            c.px(ex + 1, 14, wht[6])
        # Bottom reflector bevel
        c.hline(lx0 + 1, lx0 + 6, 15, cwh[4])

    # Center armored divider bar between twin lamp banks
    c.rect(15, 11, 16, 16, stl[2])
    c.vline(15, 11, 15, ibu[5])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w02-ext-rail (4x1 = 64x16, Class A)
# Yellow-and-titanium EVA grab-rail bar bolted across exterior hull plates.
# ---------------------------------------------------------------------------
def make_ext_rail() -> Canvas:
    c = Canvas(4, 1)  # 64x16
    wht = R["white"]
    stl = R["steel"]
    ibu = R["ibushi"]
    asp = R["asphalt"]
    org = R["orange"]
    cha = R["cha"]
    gls = R["glass"]

    # Suspended hull cast shadow underneath the elevated grab-rail spans (y=12..14)
    # Drawn discontinuously/contoured so silhouette is non-rectangular & clearly elevated!
    c.hline(5, 59, 13, asp[0])
    c.hline(6, 58, 14, asp[1])

    # 4 Bolted titanium hull stanchion base plates (x=5..10, 21..26, 37..42, 53..58, y=8..14)
    stanchions = (5, 21, 37, 53)
    for sx in stanchions:
        c.chamfer_rect(sx, 8, sx + 5, 14, 1, stl[0])
        # 3/4 top flange of mounting foot (y=9..11)
        c.rect(sx + 1, 9, sx + 4, 11, ibu[5])
        c.hline(sx + 1, sx + 4, 9, ibu[6])
        # Front edge of mounting foot (y=12..13)
        c.rect(sx + 1, 12, sx + 4, 13, stl[3])
        c.px(sx + 1, 10, wht[6])  # left bolt head
        c.px(sx + 4, 10, stl[2])  # right bolt head

    # Secondary lower titanium tether guide rod spanning between stanchions (y=9..10)
    for x in range(11, 53):
        if not any(sx <= x <= sx + 5 for sx in stanchions):
            c.px(x, 9, ibu[5])
            c.px(x, 10, stl[1])

    # Primary elevated 3/4 cylindrical Yellow-Gold EVA Grab-Rail Bar (x=2..61, y=2..7)
    # Note: in hunter-gate.json, R["orange"][4..5] & R["cha"][6..7] provide true golden hazard yellow!
    # Rounded end-caps turning down into outer stanchions at x=2..5 and x=58..61
    c.chamfer_rect(2, 3, 61, 7, 1, stl[0])
    for x in range(3, 61):
        c.px(x, 2, org[1])      # dark warm-metal upper contour (never #000000)
        c.px(x, 3, org[5])      # sunlit 3/4 top plane highlight (#f6cc7c bright golden yellow)
        c.px(x, 4, cha[7])      # upper-front bevel (#e8c890 pale safety yellow)
        c.px(x, 5, org[4])      # front cylinder core (#e8a448)
        c.px(x, 6, org[3])      # lower cylinder curvature (#d07a2c)
        c.px(x, 7, stl[1])      # bottom shadow contour

    # Crisp dark diagonal EVA grip bands / tactile knurling markers between stanchions
    for gx in (14, 17, 29, 33, 45, 48):
        c.px(gx, 3, stl[3])
        c.px(gx, 4, stl[2])
        c.px(gx, 5, stl[1])
        c.px(gx, 6, stl[0])

    # Brushed titanium saddle clamps wrapping over the grab-rail at all 4 stanchions
    for sx in stanchions:
        cx0, cx1 = sx + 1, sx + 4
        c.rect(cx0, 2, cx1, 8, stl[1])
        c.rect(cx0 + 1, 2, cx1 - 1, 7, ibu[5])
        c.hline(cx0 + 1, cx1 - 1, 3, wht[6])  # bright top clamp highlight
        c.hline(cx0 + 1, cx1 - 1, 6, stl[3])
        # End-post cyan LED locator pips on outermost stanchions
        if sx in (5, 53):
            c.px(cx0 + 1, 5, gls[6])

    # Clipped EVA astronaut tether D-ring / carabiner hanging at x=30..33, y=6..11
    c.frame(30, 6, 33, 11, stl[1])
    c.vline(30, 7, 10, ibu[6])
    c.hline(31, 32, 11, ibu[5])
    c.px(32, 8, org[5])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w02-ext-box (2x2 = 32x32, Class A)
# Rugged riveted metallic hull junction box with heavy insulated conduits.
# ---------------------------------------------------------------------------
def make_ext_box() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wht = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    asp = R["asphalt"]
    org = R["orange"]
    cha = R["cha"]
    gls = R["glass"]
    grn = R["green"]

    # Soft bottom-right hull contact shadow
    c.chamfer_rect(7, 24, 29, 30, 3, asp[0])
    c.rect(8, 25, 28, 29, asp[1])

    # Top waterproof brass/steel cable entry glands protruding above lid (y=1..5)
    for gx in (9, 17):
        c.rect(gx, 1, gx + 3, 5, stl[0])
        c.rect(gx + 1, 1, gx + 2, 2, kur[2])  # heavy black-slate cable entering top
        c.rect(gx + 1, 3, gx + 2, 4, cha[5])  # brass/copper compression gland nut
        c.px(gx + 1, 3, cha[7])

    # Left thick ribbed insulated power conduit elbow (x=1..6, y=13..25)
    c.rect(2, 13, 6, 17, stl[0])
    c.rect(3, 14, 5, 16, cha[5])  # brass side gland nut
    c.rect(1, 15, 4, 25, stl[0])
    for cy_r in range(16, 25):
        c.hline(2, 3, cy_r, kur[3] if cy_r % 2 == 0 else kur[1])
        c.px(2, cy_r, ibu[4] if cy_r % 2 == 0 else kur[2])
    c.rect(1, 24, 4, 26, stl[2])  # hull deck entry collar

    # Right twin armored conduits exiting side & bottom-right (x=24..30, y=15..28)
    c.rect(24, 15, 28, 22, stl[0])
    c.rect(25, 16, 27, 17, cha[5])
    c.rect(25, 20, 27, 21, cha[4])
    # Twin vertical elbow pipes into hull deck
    for px_c in (26, 29):
        c.vline(px_c - 1, 17, 27, stl[0])
        c.vline(px_c, 17, 27, ibu[5] if px_c == 26 else stl[3])
        c.px(px_c, 22, org[4])  # orange conduit ID band

    # Side bolted hull mounting ears (x=4..5 and x=24..25 at y=8..10 and y=21..23)
    for ey in (8, 21):
        c.rect(3, ey, 5, ey + 2, stl[1])
        c.px(4, ey + 1, ibu[6])
        c.rect(24, ey, 26, ey + 2, stl[1])
        c.px(25, ey + 1, ibu[5])

    # Main armored chamfered junction box enclosure (x=5..24, y=4..26)
    c.chamfer_rect(5, 4, 24, 26, 2, stl[0])

    # 3/4 Top sloped weatherproof armor lid (y=5..12 -> ~36% of enclosure height!)
    c.chamfer_rect(6, 5, 23, 12, 1, cwh[3])
    c.hline(7, 22, 5, wht[6])
    c.hline(6, 23, 6, cwh[4])
    # Raised inner stamped rib on top lid
    c.rect(8, 7, 21, 10, cwh[4])
    c.hline(8, 21, 7, wht[6])
    c.hline(6, 23, 11, wht[5])  # crisp front lid lip highlight
    c.hline(6, 23, 12, stl[1])  # overhang drip shadow
    # Top corner hex rivets
    for rx_t in (7, 22):
        c.px(rx_t, 6, stl[2])
        c.px(rx_t, 10, stl[2])

    # Front gasketed high-voltage access door (x=6..23, y=13..25)
    c.rect(6, 13, 23, 25, stl[2])
    c.frame(7, 14, 22, 24, kur[1])  # recessed waterproof neoprene gasket seam
    c.rect(8, 15, 21, 23, stl[4])
    c.hline(8, 21, 15, ibu[6])
    c.vline(8, 15, 23, ibu[5])

    # Corner rivets on front door
    for rx_f, ry_f in ((9, 16), (20, 16), (9, 22), (20, 22)):
        c.px(rx_f, ry_f, stl[2])

    # High-voltage orange hazard diamond/placard on left of door (x=10..14, y=17..21)
    c.rect(10, 17, 14, 21, kur[1])
    c.rect(11, 18, 13, 20, org[4])
    c.px(12, 18, org[5])
    c.px(12, 19, wht[6])

    # Digital telemetry & live bus-bar LEDs on right of door (x=16..19, y=17..21)
    c.rect(16, 17, 19, 21, kur[1])
    c.px(17, 18, gls[6])
    c.px(18, 18, gls[5])
    c.px(17, 20, grn[5])
    c.px(18, 20, org[4])

    # Heavy compression latches on right door edge (x=22..23)
    c.rect(22, 16, 23, 18, ibu[6])
    c.rect(22, 21, 23, 23, ibu[6])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w02-ext-vent-dc (2x2 = 32x32, Class C, decal=True)
# Walkable recessed hull vent louver decal with crisp metallic rivets.
# ---------------------------------------------------------------------------
def make_ext_vent_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    org = R["orange"]
    gls = R["glass"]
    til = R["tile"]

    # Walkable flush octagonal hull panel decal (x=2..29, y=2..29, chamfer=3, zero tall drop shadow)
    c.chamfer_rect(2, 2, 29, 29, 3, stl[1])
    # Notched alignment cutouts at mid-top & mid-bottom so silhouette is distinctly contoured
    c.rect(14, 2, 17, 2, stl[2])
    c.px(15, 2, None)
    c.px(16, 2, None)
    c.px(15, 29, None)
    c.px(16, 29, None)

    # Flush brushed titanium outer bezel plate (x=3..28, y=3..28)
    c.chamfer_rect(3, 3, 28, 28, 2, stl[4])
    # Subtle flush top-left bevel catchlight & bottom-right flush seam
    c.hline(5, 14, 3, ibu[6])
    c.hline(17, 26, 3, ibu[6])
    c.vline(3, 5, 26, ibu[5])
    c.hline(5, 14, 28, stl[2])
    c.hline(17, 26, 28, stl[2])
    c.vline(28, 5, 26, stl[2])

    # Crisp sunken hull rivets around perimeter bezel (dark pit + 1px bottom-right catchlight)
    rivets = [
        (5, 5), (11, 4), (20, 4), (26, 5),
        (4, 11), (27, 11), (4, 20), (27, 20),
        (5, 26), (11, 27), (20, 27), (26, 26),
    ]
    for rx, ry in rivets:
        c.px(rx, ry, stl[1])
        c.px(rx + 1, ry, ibu[6])

    # Maintenance alignment ticks on left & right bezel edges (low-contrast flush amber)
    c.rect(3, 15, 4, 16, org[3])
    c.rect(27, 15, 28, 16, org[3])

    # Dual recessed exhaust louver bays (left x=6..14, right x=17..25, y=6..25)
    for bx0, bx1 in ((6, 14), (17, 25)):
        # Sunken cavity dark top/left inner rim & sunlit bottom/right inner rim
        c.rect(bx0, 6, bx1, 25, kur[1])
        c.hline(bx0, bx1, 6, stl[0])
        c.vline(bx0, 6, 25, stl[0])
        c.hline(bx0 + 1, bx1, 25, ibu[5])
        c.vline(bx1, 7, 25, ibu[4])

        # 6 Angled horizontal titanium louver blades inside each recessed bay
        for ly in (8, 11, 14, 17, 20, 23):
            # Angled blade top catchlight + mid-slate body + deep exhaust slit underneath
            c.hline(bx0 + 1, bx1 - 1, ly, ibu[5])
            c.hline(bx0 + 1, bx1 - 1, ly + 1, til[3])
            c.hline(bx0 + 1, bx1 - 1, ly + 2, kur[0])
            # Faint sub-deck cool machinery shimmer deep inside center slits
            if ly in (14, 17):
                c.px(bx0 + 4, ly + 2, gls[2])
                c.px(bx0 + 5, ly + 2, gls[1])

    # Central flush structural mullion bar dividing the two louver bays (x=15..16, y=6..25)
    c.rect(15, 6, 16, 25, stl[4])
    c.vline(15, 6, 25, ibu[5])
    for my in (9, 15, 22):
        c.px(15, my, stl[1])
        c.px(16, my, ibu[6])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w02-ext-dish", 3, 3, "Class A", make_ext_dish),
    ("sf-w02-ext-thrust", 2, 2, "Class A", make_ext_thrust),
    ("sf-w02-ext-rad", 4, 2, "Class A", make_ext_rad),
    ("sf-w02-ext-hatch", 3, 2, "Class A", make_ext_hatch),
    ("sf-w02-ext-mast", 2, 3, "Class A", make_ext_mast),
    ("sf-w02-ext-tank", 3, 3, "Class A", make_ext_tank),
    ("sf-w02-ext-light", 2, 3, "Class A", make_ext_light),
    ("sf-w02-ext-rail", 4, 1, "Class A", make_ext_rail),
    ("sf-w02-ext-box", 2, 2, "Class A", make_ext_box),
    ("sf-w02-ext-vent-dc", 2, 2, "Class C (decal)", make_ext_vent_dc),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF02 Hangar, Cargo & Outpost - Batch sf02_b10 Spacecraft Exterior, Hull & Antennas (4x QA + 1x | hunter-gate.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 37, 49, 255),
            outline=(58, 66, 84, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 61, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(84, 94, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 50, 64, 255),
            outline=(88, 98, 122, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
