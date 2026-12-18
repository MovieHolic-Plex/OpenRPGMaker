#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF02 batch sf02_b08.

Slug: sf02_hangar_cargo_outpost / Batch: sf02_b08
Title: 우주 교통·호버 바이크·셔틀 정류장·모노레일 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane 25-45% + front elevation, top-left light)
"""
from __future__ import annotations

import json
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w02-trn-bike (3x2 = 48x32, Class A)
# Sleek aerodynamic white-and-cyan hoverbike floating slightly above soft blue thrusters.
# ---------------------------------------------------------------------------
def make_trn_bike() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wht = R["white"]
    ibu = R["ibushi"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]

    # Floating deck contact shadow + soft blue repulsor thruster pools (y=26..30)
    c.ellipse(24.0, 28.5, 17.5, 2.2, asp[0])
    c.ellipse(24.0, 28.5, 14.5, 1.5, asp[1])
    for tx in (12.0, 35.5):
        c.ellipse(tx, 28.0, 5.5, 1.8, blu[1])
        c.ellipse(tx, 28.0, 4.0, 1.2, gls[3])
        c.hline(int(tx - 2), int(tx + 2), 28, gls[5])

    # Rear swept tail fin & thruster nacelle (x=3..18, y=8..23)
    # Tail upper fin silhouette (swept back)
    c.hline(4, 13, 8, stl[2])
    c.hline(3, 15, 9, wht[5])
    c.hline(4, 16, 10, wht[6])
    c.hline(5, 17, 11, wht[4])
    c.hline(6, 17, 12, tel[4])   # cyan livery stripe
    c.hline(6, 18, 13, wht[3])
    c.hline(7, 18, 14, stl[1])
    # Tail brake LED tip
    c.px(3, 10, red[4])
    c.px(3, 11, red[5])
    c.px(4, 11, red[3])

    # Rear repulsor pod housing (x=7..18, y=15..23)
    c.ellipse(12.5, 19.5, 6.0, 4.2, kur[1])
    c.ellipse(12.5, 19.0, 5.0, 3.3, ibu[3])
    c.hline(9, 16, 16, ibu[5])  # top-left sunlit pod rim
    c.ellipse(12.5, 20.0, 3.6, 2.1, blu[1])
    c.ellipse(12.5, 20.0, 2.4, 1.3, gls[5])
    c.hline(11, 14, 20, wht[6])  # bright thruster core
    c.hline(8, 16, 23, kur[0])   # lower dark contour

    # Central dipped ergonomic saddle & reactor spine (x=17..29, y=12..23)
    # 3/4 Seat top plane (y=12..15)
    c.hline(18, 26, 12, kur[2])
    c.rect(18, 13, 27, 15, kur[3])
    c.hline(19, 25, 13, kur[4])  # sunlit seat bolster
    c.hline(18, 27, 15, kur[1])
    # Central engine chassis & glowing cyan plasma conduit (y=16..23)
    c.rect(17, 16, 29, 22, kur[1])
    c.hline(18, 28, 16, ibu[4])
    c.rect(19, 17, 27, 19, wht[4])
    c.hline(19, 27, 18, tel[4])
    c.hline(20, 26, 19, gls[6])  # bright cyan energy core line
    # Footpeg & lower fairing rail
    c.hline(18, 29, 21, ibu[2])
    c.hline(19, 28, 22, kur[0])
    c.rect(21, 20, 23, 21, ibu[5])  # alloy footpeg

    # Forward sculpted aerodynamic cowling, bubble windscreen & forks (x=27..45, y=6..23)
    # Tinted wraparound windscreen (x=27..34, y=6..11)
    c.hline(28, 31, 6, gls[2])
    c.hline(27, 33, 7, gls[3])
    c.hline(27, 34, 8, gls[4])
    c.hline(28, 35, 9, gls[2])
    c.hline(29, 35, 10, gls[1])
    c.line(29, 7, 32, 9, gls[6])  # crisp windscreen specular glint
    # Handlebars & glowing HUD behind screen (x=26..29, y=8..12)
    c.px(26, 9, kur[2])
    c.px(27, 10, ibu[5])
    c.px(28, 11, gls[6])  # cyan rider HUD

    # 3/4 Nose fairing top plane (x=30..43, y=9..14)
    c.hline(32, 38, 9, stl[2])
    c.hline(31, 41, 10, wht[6])
    c.hline(30, 43, 11, wht[6])
    c.hline(29, 44, 12, wht[5])
    c.hline(29, 44, 13, tel[4])  # swept cyan nose stripe
    c.hline(30, 45, 14, wht[4])
    c.hline(31, 44, 15, wht[2])
    c.hline(32, 42, 16, stl[1])
    # Twin laser-cyan nose headlights (x=43..45, y=12..14)
    c.px(44, 12, gls[6])
    c.px(45, 13, wht[6])
    c.px(44, 13, tel[5])
    c.px(42, 15, org[4])  # amber side turn marker

    # Twin forward thrust-fork arms & front repulsor pod (x=30..43, y=16..23)
    c.ellipse(36.0, 19.8, 6.2, 3.8, kur[1])
    c.ellipse(36.0, 19.3, 5.2, 3.0, ibu[4])
    c.hline(32, 40, 17, wht[5])
    c.line(29, 14, 34, 19, ibu[6])  # gleaming front fork strut
    c.line(29, 15, 34, 20, stl[2])
    c.ellipse(36.0, 20.2, 3.6, 1.9, blu[1])
    c.ellipse(36.0, 20.2, 2.4, 1.2, gls[5])
    c.hline(35, 38, 20, wht[6])
    c.hline(32, 40, 23, kur[0])

    return c


# ---------------------------------------------------------------------------
# 2. sf-w02-trn-car (4x2 = 64x32, Class A)
# Futuristic streamlined silver-and-blue hovercar with tinted wraparound canopy.
# ---------------------------------------------------------------------------
def make_trn_car() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ibu = R["ibushi"]
    wht = R["white"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]

    # Floating shadow + sapphire repulsor underglow (y=27..30)
    c.ellipse(31.5, 28.5, 26.5, 2.2, asp[0])
    c.ellipse(31.5, 28.5, 22.5, 1.4, asp[1])
    for tx in (15.5, 48.0):
        c.ellipse(tx, 28.2, 6.5, 1.6, blu[1])
        c.ellipse(tx, 28.2, 4.5, 1.1, gls[4])
        c.hline(int(tx - 2), int(tx + 2), 28, gls[6])

    # Streamlined fastback upper cabin & roof (x=14..45, y=5..14)
    # 3/4 Roof top plane (y=5..9)
    c.hline(19, 37, 5, stl[2])
    c.hline(17, 39, 6, ibu[6])
    c.rect(16, 7, 41, 9, ibu[7])
    # Panoramic dark-sapphire glass sunroof inset on roof top
    c.rect(22, 7, 35, 8, gls[1])
    c.hline(23, 33, 7, gls[3])
    c.hline(25, 29, 8, gls[5])

    # Wraparound tinted glass canopy (x=15..46, y=9..15)
    for dy, (xl, xr) in enumerate([(15, 42), (14, 44), (14, 45), (15, 46), (16, 46), (17, 45)]):
        y = 9 + dy
        c.hline(xl, xr, y, gls[1] if dy < 3 else gls[0])
    # Side window & front windshield glass shading + specular sky streaks
    c.rect(18, 10, 35, 13, gls[2])
    c.rect(37, 10, 44, 14, gls[3])
    c.line(21, 10, 25, 13, gls[5])
    c.line(22, 10, 26, 13, gls[4])
    c.line(39, 10, 43, 13, gls[6])
    c.line(40, 10, 44, 13, wht[6])
    # Brushed platinum A/B/C roof pillars
    c.line(15, 9, 18, 14, ibu[5])
    c.vline(28, 9, 14, ibu[3])
    c.line(35, 9, 37, 14, ibu[6])

    # Sculpted 3/4 Hood (front right, x=45..59, y=11..16) & Rear Fastback Deck (x=4..16, y=10..15)
    # Rear fastback deck + active aero spoiler
    c.hline(5, 14, 10, stl[2])
    c.hline(4, 15, 11, ibu[6])
    c.rect(4, 12, 16, 14, ibu[5])
    c.hline(5, 15, 12, wht[5])
    c.hline(3, 6, 10, blu[3])   # rear aero winglet
    c.hline(3, 6, 11, ibu[7])

    # Front sculpted hood top plane (x=44..59, y=11..16)
    c.hline(45, 53, 11, stl[2])
    c.hline(45, 56, 12, ibu[6])
    c.hline(45, 58, 13, ibu[7])
    c.hline(44, 59, 14, wht[6])  # sunlit hood crease
    c.hline(43, 60, 15, ibu[5])
    c.hline(46, 57, 13, blu[4])  # sapphire hood aero spear

    # Main lower fuselage flank (x=3..60, y=15..25)
    c.rect(4, 15, 59, 23, ibu[4])
    c.hline(5, 58, 15, ibu[6])  # crisp upper shoulder highlight
    c.hline(4, 59, 16, blu[4])  # signature sapphire-blue beltline trim
    c.hline(5, 58, 17, blu[2])
    c.rect(6, 18, 57, 21, ibu[5])
    c.rect(6, 22, 57, 23, ibu[3])
    c.hline(6, 57, 24, stl[1])
    c.hline(8, 55, 25, kur[0])

    # Sculpted door seam, air intake gill & flush cyan handle
    c.vline(22, 16, 23, stl[2])
    c.vline(37, 16, 23, stl[2])
    c.hline(25, 27, 18, gls[6])  # flush glowing door handle
    # Side aero gill behind front pod
    c.vline(40, 18, 21, kur[1])
    c.vline(41, 18, 21, tel[4])

    # Front & Rear Wheelless Repulsor Turbine Pods (x=9..21 and x=42..54, y=18..25)
    for px0, px1 in ((9, 21), (42, 54)):
        c.rect(px0, 19, px1, 25, kur[1])
        c.hline(px0 + 1, px1 - 1, 18, ibu[6])  # flared fender arch highlight
        c.hline(px0, px1, 19, ibu[3])
        c.rect(px0 + 2, 20, px1 - 2, 23, kur[2])
        # Louvered magnetic coils + glowing cyan levitation strip
        for lx in range(px0 + 3, px1 - 2, 2):
            c.vline(lx, 20, 22, ibu[4])
        c.hline(px0 + 2, px1 - 2, 23, tel[4])
        c.hline(px0 + 3, px1 - 3, 24, gls[6])
        c.hline(px0 + 1, px1 - 1, 25, kur[0])

    # Rear LED tailbar (left) & Front laser headlamps + splitter (right)
    c.rect(3, 14, 5, 16, red[4])
    c.px(3, 15, red[5])
    c.px(4, 17, org[4])

    c.rect(58, 16, 60, 17, gls[6])
    c.px(60, 16, wht[6])
    c.hline(56, 60, 18, blu[4])
    c.hline(55, 59, 22, kur[1])  # front carbon chin splitter
    c.hline(56, 60, 23, ibu[4])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w02-trn-bus (4x2 = 64x32, Class A)
# Clean boxy white-and-cyan automated orbital transit shuttle with wide windows.
# ---------------------------------------------------------------------------
def make_trn_bus() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wht = R["white"]
    ibu = R["ibushi"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    red = R["red"]
    org = R["orange"]
    grn = R["green"]
    asp = R["asphalt"]

    # Ground hover shadow + 3 magnetic hover cushion glows (y=27..30)
    c.rect(6, 28, 58, 30, asp[0])
    c.hline(8, 56, 30, asp[1])
    for hx in (14, 31, 48):
        c.rect(hx - 3, 28, hx + 3, 29, blu[1])
        c.hline(hx - 2, hx + 2, 28, gls[5])

    # Chamfered capsule body contour (x=3..60, y=3..27)
    c.rect(5, 4, 58, 26, stl[1])
    c.rect(4, 6, 59, 25, stl[1])
    c.rect(3, 9, 60, 23, stl[1])

    # 3/4 Roof top plane (x=5..58, y=4..10 -> 7px visible roof ~30% height)
    c.hline(6, 57, 4, stl[2])
    c.rect(6, 5, 57, 9, wht[5])
    c.hline(6, 57, 5, wht[4])
    c.hline(5, 58, 9, tel[4])   # cyan perimeter roof crown stripe
    c.hline(5, 58, 10, wht[6])  # crisp sunlit roof front edge

    # Raised autonomous HVAC & LIDAR sensor pod on roof (x=23..40, y=2..7)
    c.rect(23, 2, 40, 6, stl[2])
    c.rect(24, 3, 39, 5, ibu[6])
    c.hline(24, 39, 6, ibu[3])
    for vx in (26, 28, 30):
        c.vline(vx, 4, 5, stl[2])  # HVAC vents
    c.rect(35, 3, 38, 5, kur[1])   # autonomous LIDAR puck
    c.hline(36, 37, 4, tel[5])
    # Twin tinted roof skylights flanking HVAC pod
    c.rect(11, 6, 19, 8, gls[2])
    c.hline(12, 17, 6, gls[4])
    c.rect(44, 6, 52, 8, gls[2])
    c.hline(45, 50, 6, gls[4])

    # Upper panoramic window band + destination LED matrix (y=11..18)
    c.rect(4, 11, 59, 18, kur[1])
    # Left & Right wide observation windows (x=7..23 and x=39..50)
    for wx0, wx1 in ((7, 23), (39, 50)):
        c.rect(wx0, 12, wx1, 17, gls[1])
        c.hline(wx0, wx1, 12, gls[0])
        # Visible interior passenger headrests / grab bars
        for sx in range(wx0 + 2, wx1 - 1, 5):
            c.rect(sx, 15, sx + 2, 17, gls[2])
            c.px(sx + 1, 13, ibu[4])
        # Diagonal sky reflection streaks
        c.line(wx0 + 2, 12, wx0 + 6, 16, gls[5])
        c.line(wx0 + 3, 12, wx0 + 7, 16, gls[4])
        c.hline(wx0, wx1, 18, ibu[4])  # metallic window sill

    # Wraparound automated front sensor windshield (right end, x=52..59, y=11..17)
    c.rect(52, 12, 59, 17, gls[2])
    c.rect(54, 12, 59, 16, gls[3])
    c.line(55, 12, 58, 15, gls[6])
    c.px(57, 16, tel[5])  # autonomous optical nav eye

    # Rear wrap window (left end, x=4..5, y=12..17)
    c.rect(4, 12, 5, 17, gls[2])

    # Central double-leaf sliding glass transit doors (x=25..37, y=11..25)
    c.rect(25, 9, 37, 11, kur[0])  # overhead electronic route sign box
    for gx in (27, 29, 30, 32, 34, 35):
        c.px(gx, 10, org[5] if gx < 31 else gls[6])  # route number + glyph pixels

    # Lower aerospace-white hull panels (y=19..25) around doors
    for lx0, lx1 in ((4, 24), (38, 59)):
        c.rect(lx0, 19, lx1, 24, wht[5])
        c.hline(lx0, lx1, 19, wht[6])
        c.hline(lx0, lx1, 21, tel[4])  # crisp cyan orbital transit belt stripe
        c.hline(lx0, lx1, 22, gls[4])
        c.hline(lx0, lx1, 24, wht[3])

    # Sliding double doors detail (x=25..37, y=12..25)
    c.rect(25, 12, 37, 25, ibu[2])
    c.rect(26, 12, 30, 24, wht[4])
    c.rect(32, 12, 36, 24, wht[4])
    c.vline(31, 12, 25, kur[0])     # center rubber door seal seam
    c.rect(27, 13, 29, 19, gls[2])  # left door glass
    c.rect(33, 13, 35, 19, gls[2])  # right door glass
    c.line(27, 14, 29, 16, gls[5])
    c.line(33, 14, 35, 16, gls[5])
    c.hline(26, 30, 21, tel[4])
    c.hline(32, 36, 21, tel[4])
    c.px(24, 16, grn[4])  # green door-open touch button

    # Dark titanium lower hover-bumper skirt & lights (y=25..27)
    c.rect(5, 25, 58, 26, kur[2])
    c.hline(7, 56, 27, kur[0])
    for mx in (12, 21, 41, 50):
        c.px(mx, 25, org[4])  # amber safety clearance LEDs
    # Rear red tail lamp & front bright headlamps
    c.rect(3, 19, 4, 21, red[4])
    c.px(3, 20, red[5])
    c.rect(59, 20, 60, 22, gls[6])
    c.px(60, 21, wht[6])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w02-trn-stop (4x3 = 64x48, Class A)
# Curved glass-and-titanium transit stop shelter with glowing holographic route map.
# ---------------------------------------------------------------------------
def make_trn_stop() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ibu = R["ibushi"]
    wht = R["white"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    org = R["orange"]
    pav = R["pavement"]
    asp = R["asphalt"]

    # Ground contact shadow & raised boarding platform deck (x=2..61, y=35..46)
    c.rect(4, 45, 62, 46, asp[0])
    c.rect(2, 35, 61, 44, stl[1])
    c.rect(3, 36, 60, 41, pav[4])
    c.hline(3, 60, 36, pav[5])
    # Deck tile expansion grid lines
    for gx in (15, 31, 47):
        c.vline(gx, 36, 41, pav[2])
    c.hline(3, 60, 39, pav[3])
    # Tactile amber platform safety warning strip along front edge (y=42)
    c.hline(3, 60, 42, pav[2])
    for tx in range(4, 59, 3):
        c.hline(tx, tx + 1, 42, org[4])
    # Platform front curb fascia (y=43..44)
    c.hline(3, 60, 43, stl[3])
    c.hline(3, 60, 44, kur[1])

    # Shelter Back Structural Frame, Windbreak Glass & Holographic Route Map (y=18..38)
    # Rear dark glass windbreak bays: left (x=9..23), holo map center (x=24..40), right (x=41..54)
    for wx0, wx1 in ((9, 23), (41, 54)):
        c.rect(wx0, 19, wx1, 36, gls[1])
        c.hline(wx0, wx1, 19, gls[0])
        c.rect(wx0 + 1, 20, wx1 - 1, 34, gls[2])
        # Diagonal laminated glass reflections
        c.line(wx0 + 2, 21, wx0 + 8, 27, gls[5])
        c.line(wx0 + 3, 21, wx0 + 9, 27, gls[4])
        c.line(wx0 + 6, 28, wx0 + 10, 32, gls[4])
        # Horizontal brushed-steel waist crash bar
        c.hline(wx0, wx1, 29, ibu[5])
        c.hline(wx0, wx1, 30, stl[2])
        c.hline(wx0, wx1, 36, ibu[3])

    # Center Glowing Holographic Route Map Display (x=24..40, y=19..36)
    c.rect(24, 19, 40, 36, kur[1])
    c.frame(25, 20, 39, 35, ibu[4])
    c.rect(26, 21, 38, 34, nav[0])
    # Subtle holo grid lines
    for hy in (24, 28, 32):
        c.hline(26, 38, hy, nav[1])
    for hx in (29, 33, 36):
        c.vline(hx, 21, 34, nav[1])
    # Luminous orbital loop & branching monorail lines
    c.hline(27, 37, 26, tel[4])      # main cyan horizontal trunk line
    c.hline(28, 35, 27, gls[5])
    c.line(28, 32, 33, 22, blu[4])   # diagonal sapphire orbital transfer line
    c.line(33, 26, 37, 31, tel[5])   # lower branch
    # Glowing station transfer nodes
    for nx, ny, ncol in [(28, 26, wht[6]), (32, 26, org[5]), (36, 26, wht[6]), (33, 22, gls[6]), (37, 31, org[4])]:
        c.px(nx, ny, ncol)
    # Holo header title strip
    c.hline(27, 33, 22, gls[6])

    # Main vertical titanium support columns (x=6..8, 23..24, 40..41, 55..57)
    for cx0, cx1 in ((6, 8), (55, 57)):
        c.rect(cx0, 18, cx1, 39, stl[1])
        c.vline(cx0, 18, 38, ibu[6])
        c.vline(cx0 + 1, 18, 38, ibu[4])
        c.rect(cx0 - 1, 38, cx1 + 1, 39, stl[3])  # column base plate
    c.vline(24, 19, 37, ibu[5])
    c.vline(40, 19, 37, ibu[4])

    # Left Cantilevered Passenger Bench (x=10..22, y=32..38)
    c.shadow_under(10, 22, 38, 38, pav[2])
    c.rect(10, 33, 22, 36, stl[2])
    c.rect(10, 33, 22, 34, ibu[6])  # 3/4 seat top plane
    c.hline(11, 21, 35, tel[4])     # cyan under-seat edge LED
    c.vline(12, 36, 38, stl[1])
    c.vline(20, 36, 38, stl[1])

    # Right Compact Cylindrical Recycle/Info Pod (x=45..51, y=31..39)
    c.rect(45, 31, 51, 38, stl[1])
    c.rect(46, 31, 50, 33, ibu[6])  # top lid
    c.rect(46, 34, 50, 38, ibu[4])
    c.hline(47, 49, 32, kur[0])     # disposal slot
    c.hline(46, 50, 35, tel[4])

    # Curved Glass-and-Titanium Dome Canopy Roof (x=2..61, y=3..19 -> ~36% height!)
    # Arch curve profile: center rises to y=3, outer eaves dip to y=6..19
    for x in range(3, 61):
        dx = abs(x - 31.5) / 29.0
        arch = int(round(3.2 * (dx * dx)))  # 0 at center -> 3 at outer eaves
        yt = 3 + arch
        yb = 16 + (arch // 2)
        c. px(x, yt, stl[2])
        for y in range(yt + 1, yb):
            # Laminated sky-glass shading from rear to front of dome
            t = (y - yt) / max(1, (yb - yt))
            col = gls[4] if t < 0.35 else (gls[3] if t < 0.7 else gls[5])
            c.px(x, y, col)
        # Front cantilevered titanium fascia beam + cyan LED under-strip
        c.px(x, yb, ibu[7])
        c.px(x, yb + 1, ibu[4])
        c.px(x, yb + 2, tel[4] if 6 <= x <= 57 else stl[2])

    # Horizontal purlin mullions across curved glass dome
    for x in range(5, 59):
        dx = abs(x - 31.5) / 29.0
        arch = int(round(3.2 * (dx * dx)))
        c.px(x, 7 + arch, gls[2])
        c.px(x, 12 + (arch * 2) // 3, gls[2])
        if 10 <= x <= 20 or 42 <= x <= 50:
            c.px(x, 5 + arch, gls[6])  # bright top-left sky sheen on glass vault

    # 4 Structural Curved Titanium Arch Ribs over the glass dome
    for rx in (6, 23, 40, 56):
        for rdx, rcol in ((-1, ibu[6]), (0, wht[5]), (1, stl[2])):
            x = rx + rdx
            dx = abs(x - 31.5) / 29.0
            arch = int(round(3.2 * (dx * dx)))
            c.vline(x, 3 + arch, 17 + (arch // 2), rcol)

    # Central station emblem badge on front canopy fascia (x=27..36, y=15..18)
    c.rect(27, 15, 36, 18, kur[1])
    c.rect(28, 16, 35, 17, blu[4])
    c.hline(30, 33, 16, wht[6])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w02-trn-charge (2x2 = 32x32, Class A)
# Sleek twin-port futuristic vehicle energy charging pylon with blue charge bar.
# ---------------------------------------------------------------------------
def make_trn_charge() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wht = R["white"]
    ibu = R["ibushi"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow (y=28..30)
    c.rect(7, 28, 27, 30, asp[0])
    c.hline(8, 26, 30, asp[1])

    # Chamfered armored mounting island pad (x=5..26, y=23..29)
    c.rect(6, 23, 25, 29, stl[1])
    c.rect(5, 24, 26, 28, stl[1])
    c.rect(6, 24, 25, 26, stl[4])  # 3/4 base top bevel
    c.hline(7, 24, 24, ibu[6])
    c.hline(6, 25, 27, stl[2])
    c.hline(6, 25, 28, kur[1])
    # Amber safety corner anchor bolts
    c.px(7, 25, org[4])
    c.px(24, 25, org[4])

    # Coiled power umbilical cables hanging from left & right ports (x=3..7 and x=24..28)
    for side_x, loop_x in ((5, 4), (26, 27)):
        c.vline(loop_x, 15, 23, kur[1])
        c.vline(side_x, 19, 24, kur[2])
        c.px(loop_x, 23, kur[0])

    # Twin side coupler holster pods (x=4..8 and x=23..27, y=10..19)
    for hx0, hx1, lit in ((4, 7, True), (24, 27, False)):
        c.rect(hx0, 10, hx1, 19, kur[1])
        c.rect(hx0 + 1, 11, hx1 - 1, 18, ibu[4] if lit else ibu[2])
        # Glowing twin-port magnetic coupler nozzle
        c.rect(hx0 + 1, 13, hx1 - 1, 15, gls[5] if lit else blu[4])
        c.px(hx0 + 1, 13, wht[6])

    # Main central charging pylon body (x=8..23, y=3..25)
    c.rect(9, 3, 22, 25, stl[1])
    c.rect(8, 4, 23, 24, stl[1])

    # 3/4 Slanted Top Crown & Wireless Induction Dome (x=9..22, y=4..10 -> ~32% height)
    c.rect(9, 4, 22, 9, wht[5])
    c.hline(10, 21, 4, wht[6])
    c.hline(9, 22, 9, wht[6])  # crisp front crown lip
    # Recessed sapphire wireless emitter ring on top plane
    c.rect(12, 5, 19, 8, blu[2])
    c.rect(13, 6, 18, 7, gls[5])
    c.hline(14, 17, 6, wht[6])

    # Front Elevation of Pylon (x=9..22, y=10..24)
    c.rect(9, 10, 22, 24, wht[4])
    c.vline(9, 10, 24, wht[5])   # top-left lit bevel
    c.vline(22, 10, 24, wht[2])  # right shaded bevel
    c.hline(9, 22, 10, stl[2])   # under-crown shadow line

    # Upper mini OLED status screen (x=11..20, y=11..13)
    c.rect(11, 11, 20, 13, kur[0])
    c.hline(12, 17, 12, gls[6])
    c.px(19, 12, tel[5])

    # Signature vertical segmented Blue Charge Bar (x=14..17, y=15..23)
    c.rect(13, 14, 18, 24, kur[1])
    for sy, scol in [(15, gls[6]), (17, gls[5]), (19, blu[4]), (21, blu[4]), (23, blu[3])]:
        c.hline(14, 17, sy, scol)
        c.px(15, sy, wht[6] if sy <= 17 else gls[5])
    # flanking white panel seam details & NFC badge
    c.px(11, 17, tel[4])
    c.px(11, 18, tel[5])
    c.vline(20, 16, 22, ibu[3])

    return c


# ---------------------------------------------------------------------------
# 6. sf-w02-trn-ticket (2x3 = 32x48, Class A)
# Modern white-and-slate transit ticket machine with illuminated route touchscreen.
# ---------------------------------------------------------------------------
def make_trn_ticket() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wht = R["white"]
    ibu = R["ibushi"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    org = R["orange"]
    grn = R["green"]
    asp = R["asphalt"]

    # Ground contact shadow (y=44..46)
    c.rect(7, 44, 28, 46, asp[0])
    c.hline(8, 27, 46, asp[1])

    # Main Kiosk Silhouette (x=5..26, y=4..44) with ergonomic overhang & shelf step
    c.rect(6, 4, 25, 44, stl[1])
    c.rect(5, 5, 26, 15, stl[1])   # proud upper canopy hood
    c.rect(5, 28, 26, 32, stl[1])  # proud payment counter ledge

    # 3/4 Top Canopy Plane (x=6..25, y=5..11 -> 7px top plane ~25% height)
    c.rect(6, 5, 25, 10, wht[5])
    c.hline(6, 25, 5, wht[4])
    c.hline(6, 25, 10, wht[6])     # crisp front canopy lip
    c.rect(9, 6, 22, 8, ibu[4])    # brushed slate roof access inset
    c.hline(10, 21, 6, ibu[6])

    # Illuminated Top Header Marquee (x=6..25, y=11..14)
    c.rect(6, 11, 25, 14, nav[0])
    c.hline(7, 24, 12, blu[4])
    for tx in (8, 10, 12, 14, 16, 18, 21, 23):
        c.px(tx, 13, wht[6] if tx < 19 else tel[5])

    # Recessed Slate Side Cheeks & Illuminated Route Touchscreen (x=6..25, y=15..27)
    c.rect(6, 15, 25, 27, kur[2])
    c.vline(6, 15, 27, wht[5])     # white side wing left
    c.vline(7, 15, 27, wht[4])
    c.vline(24, 15, 27, wht[3])    # white side wing right
    c.vline(25, 15, 27, stl[2])

    # Touchscreen display bezel & backlit route map UI (x=8..23, y=16..26)
    c.rect(8, 16, 23, 26, kur[0])
    c.rect(9, 17, 22, 25, nav[1])
    # Top UI header bar inside screen
    c.hline(9, 22, 17, blu[4])
    # Orbital map graphic on left of touchscreen + fare buttons on right
    c.frame(10, 19, 16, 24, tel[4])
    c.px(13, 19, wht[6])
    c.px(16, 21, org[5])
    c.line(11, 23, 15, 20, gls[6])
    # Fare selection touch buttons on right (x=18..21)
    c.rect(18, 19, 21, 20, gls[5])
    c.rect(18, 22, 21, 23, tel[4])
    c.hline(18, 21, 25, org[4])

    # Jutting 3/4 Payment Counter Shelf (x=6..25, y=28..31)
    c.rect(6, 28, 25, 30, wht[6])  # sunlit shelf top plane
    c.hline(6, 25, 28, ibu[5])
    c.hline(6, 25, 31, stl[2])     # shelf front lip
    # Contactless cyan NFC tap pad & card slot on shelf
    c.rect(19, 29, 23, 30, tel[4])
    c.px(21, 29, wht[6])
    c.hline(9, 13, 29, kur[0])     # smartcard insert slot
    c.px(14, 29, grn[5])           # green ready LED

    # Lower Front Panel: Ticket Dispenser Mouth & Slate Maintenance Vault (y=32..44)
    c.rect(7, 32, 24, 41, wht[4])
    c.vline(7, 32, 41, wht[5])
    c.vline(24, 32, 41, wht[2])
    # Recessed ticket/receipt dispenser pocket (x=9..18, y=33..36)
    c.rect(9, 33, 18, 36, kur[0])
    c.hline(9, 18, 36, ibu[5])     # sunlit lower pocket lip
    c.rect(12, 34, 15, 35, wht[6]) # printed transit pass peeking out!
    c.px(13, 34, tel[4])
    # Coin/token return cup on right
    c.rect(20, 34, 22, 36, kur[1])
    c.px(21, 36, ibu[5])

    # Lower slate accent panel & floor kickplate (y=38..44)
    c.rect(8, 38, 23, 41, ibu[3])
    c.hline(8, 23, 38, tel[4])     # cyan accent trim
    c.px(21, 40, kur[1])           # maintenance keyhole
    c.rect(6, 42, 25, 44, kur[1])
    c.hline(7, 24, 42, stl[3])

    return c


# ---------------------------------------------------------------------------
# 7. sf-w02-trn-turnst (3x2 = 48x32, Class A)
# Pair of brushed-steel transit turnstiles with glowing cyan tap-pass pads.
# ---------------------------------------------------------------------------
def make_trn_turnst() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ibu = R["ibushi"]
    wht = R["white"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    pav = R["pavement"]
    asp = R["asphalt"]

    # Central walkthrough threshold mat & lane sensor plate (x=16..31, y=22..28)
    c.rect(16, 22, 31, 28, pav[1])
    c.rect(17, 23, 30, 27, pav[2])
    # Subtle glowing cyan lane guide chevron on threshold
    c.hline(22, 25, 24, gls[3])
    c.hline(21, 26, 25, tel[4])
    c.px(23, 23, gls[5])
    c.px(24, 23, gls[5])

    # Translucent-look Cyan Optical Barrier Paddles extending into aisle (y=13..23)
    # Left wing (x=17..22) & Right wing (x=25..30) with 2px center seam (x=23..24)
    for bx0, bx1, hinge_x in ((17, 22, 17), (25, 30, 30)):
        c.rect(bx0, 14, bx1, 22, gls[3])
        c.hline(bx0, bx1, 13, gls[6])  # bright top laser edge
        c.hline(bx0, bx1, 14, tel[4])
        c.hline(bx0, bx1, 22, tel[5])  # bright bottom laser edge
        c.vline(bx1 if hinge_x == 17 else bx0, 14, 21, wht[6])  # glowing inner blade edge
        c.vline(hinge_x, 15, 21, kur[1])  # mechanical pivot clamp

    # Pair of Bullet-Nosed Brushed-Steel Turnstile Pedestals: Left (x=4..16) & Right (x=31..43)
    for px0, px1 in ((4, 16), (31, 43)):
        # Contact shadow bottom-right of each pedestal
        c.shadow_under(px0 + 2, px1 + 2, 28, 30, asp[0])
        c.shadow_under(px0 + 3, px1 + 1, 30, 30, asp[1])

        # Rounded bullet-nose outer contour (y=5..28)
        c.rect(px0 + 1, 5, px1 - 1, 28, stl[1])
        c.rect(px0, 7, px1, 27, stl[1])

        # 3/4 Top Deck of Turnstile Cabinet (y=6..14 -> 9px visible top ~38% height!)
        c.rect(px0 + 2, 6, px1 - 2, 13, ibu[6])
        c.rect(px0 + 1, 7, px1 - 1, 12, ibu[6])
        c.hline(px0 + 2, px1 - 2, 6, ibu[5])
        c.vline(px0 + 1, 7, 12, ibu[7])  # top-left brushed highlight

        # Sleek dark glass reader inlay along center of top deck
        c.rect(px0 + 3, 7, px1 - 3, 12, kur[1])
        c.hline(px0 + 4, px1 - 4, 7, kur[2])

        # Glowing Cyan Tap-Pass Pad at front angled nose of top deck (y=9..13)
        c.rect(px0 + 4, 9, px1 - 4, 12, tel[3])
        c.rect(px0 + 5, 10, px1 - 5, 11, gls[6])
        c.px((px0 + px1) // 2, 10, wht[6])  # crisp contactless wave center dot

        # Crisp sunlit front nose bezel below top deck (y=14)
        c.hline(px0 + 1, px1 - 1, 14, wht[5])

        # Front Bullet Nose Elevation (y=15..28)
        for x in range(px0 + 1, px1):
            t = (x - px0) / (px1 - px0)
            bcol = ibu[6] if t < 0.3 else (ibu[5] if t < 0.65 else ibu[3])
            c.vline(x, 15, 25, bcol)

        # Front dark status window with glowing green/cyan entry arrow (y=17..22)
        cx = (px0 + px1) // 2
        c.rect(cx - 3, 17, cx + 3, 22, kur[0])
        c.hline(cx - 2, cx + 2, 17, stl[2])
        # Downward/forward green-cyan boarding arrow LED
        c.vline(cx, 18, 21, grn[5])
        c.px(cx - 1, 20, tel[5])
        c.px(cx + 1, 20, tel[5])
        c.px(cx, 21, wht[6])

        # Recessed dark stainless base plinth (y=26..28)
        c.hline(px0 + 1, px1 - 1, 26, kur[2])
        c.hline(px0 + 1, px1 - 1, 27, kur[1])
        c.hline(px0 + 2, px1 - 2, 28, kur[0])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w02-trn-board (3x3 = 48x48, Class A)
# Tall futuristic departure board listing orbital shuttle schedules in crisp cyan rows.
# ---------------------------------------------------------------------------
def make_trn_board() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ibu = R["ibushi"]
    wht = R["white"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    tel = R["teal"]
    org = R["orange"]
    grn = R["green"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadows under twin support legs & sign span (y=44..46)
    c.rect(4, 44, 45, 46, asp[0])
    c.hline(6, 44, 46, asp[1])

    # Twin heavy titanium support columns & splayed floor pedestals (x=3..11 and x=36..44)
    for lx0, lx1 in ((4, 9), (38, 43)):
        # Vertical column shaft (y=10..40)
        c.rect(lx0, 10, lx1, 40, stl[1])
        c.vline(lx0 + 1, 10, 40, ibu[6])
        c.vline(lx0 + 2, 10, 40, ibu[4])
        c.vline(lx1 - 1, 10, 40, stl[2])
        # Splayed 3/4 armored foot pedestal (y=39..45)
        c.rect(lx0 - 1, 39, lx1 + 1, 44, stl[1])
        c.rect(lx0, 40, lx1, 42, ibu[5])  # foot top bevel
        c.hline(lx0, lx1, 40, ibu[6])
        c.hline(lx0, lx1, 43, stl[2])
        c.px(lx0, 42, org[4])             # amber anchor bolt
        c.px(lx1, 42, org[4])

    # Lower cross-brace & scrolling transit ticker bar (x=10..37, y=38..41)
    c.rect(10, 38, 37, 41, kur[1])
    c.hline(10, 37, 38, ibu[4])
    for tx in range(12, 36, 3):
        c.hline(tx, tx + 1, 40, tel[4] if tx % 2 == 0 else gls[5])

    # Overhanging 3/4 Top Header Canopy & Digital Clock Pod (x=3..44, y=2..12 -> ~25% height)
    c.rect(3, 4, 44, 11, stl[1])
    c.rect(4, 5, 43, 9, ibu[5])     # 3/4 flat top roof plane of board
    c.hline(4, 43, 5, ibu[4])
    c.hline(4, 43, 9, ibu[7])       # crisp sunlit front lip
    c.hline(4, 43, 10, tel[4])      # cyan LED under-canopy accent bar

    # Central raised digital orbital clock module on roof (x=17..30, y=2..7)
    c.rect(17, 2, 30, 7, stl[1])
    c.rect(18, 3, 29, 4, ibu[6])
    c.rect(18, 5, 29, 7, kur[0])
    for cx in (19, 21, 22, 25, 26, 28):
        c.px(cx, 6, gls[6])
    c.px(23, 6, org[5])  # colon blink

    # Main Departure Matrix Display Housing (x=8..39, y=11..37)
    c.rect(8, 11, 39, 37, stl[2])
    c.frame(9, 12, 38, 36, ibu[5])
    c.rect(10, 13, 37, 35, nav[0])

    # Top Title Banner inside screen ("DEPARTURES / ORBITAL") (y=13..15)
    c.rect(10, 13, 37, 15, blu[2])
    c.hline(11, 14, 14, org[5])  # shuttle departure glyph
    for hx in range(16, 35, 2):
        c.px(hx, 14, wht[6])

    # Column header divider (y=16)
    c.hline(10, 37, 16, blu[4])

    # 5 Crisp Cyan Orbital Shuttle Schedule Rows (y=18..34)
    rows_spec = [
        (18, [2, 4, 3], grn[5]),  # Row 1: ON TIME (green)
        (22, [3, 2, 4], org[5]),  # Row 2: BOARDING (amber)
        (26, [2, 3, 2], tel[5]),  # Row 3: GATE 04 (cyan)
        (30, [4, 2, 3], grn[4]),  # Row 4: ON TIME (green)
        (34, [2, 4, 2], red[4]),  # Row 5: DELAYED (crimson)
    ]
    for ry, word_lens, badge_col in rows_spec:
        # Subtle dark row backing & scanline
        if ry + 1 <= 35:
            c.hline(10, 37, ry + 1, gls[0])
        # Flight ID code (x=11..14)
        c.hline(11, 13, ry, gls[6])
        c.px(14, ry, tel[4])
        # Destination text clusters in crisp cyan (x=16..29)
        wx = 16
        for wlen in word_lens:
            if wx + wlen - 1 <= 29:
                c.hline(wx, wx + wlen - 1, ry, gls[5] if wlen % 2 == 0 else tel[5])
            wx += wlen + 1
        # Status badge pill on right (x=31..36)
        c.hline(31, 36, ry, badge_col)
        c.px(32, ry, wht[6] if badge_col != red[4] else red[5])

    # Subtle diagonal glass sheen across matrix screen
    c.line(12, 17, 19, 24, gls[3])
    c.line(26, 25, 32, 31, gls[2])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w02-trn-luggage (2x2 = 32x32, Class A)
# Hovering airport-style luggage sled stacked with sleek metallic space suitcases.
# ---------------------------------------------------------------------------
def make_trn_luggage() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ibu = R["ibushi"]
    wht = R["white"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    org = R["orange"]
    asp = R["asphalt"]

    # Floating shadow + twin cyan repulsor emitters under sled (y=27..30)
    c.ellipse(16.0, 28.5, 11.5, 1.8, asp[0])
    for tx in (10.0, 22.0):
        c.ellipse(tx, 28.2, 3.5, 1.2, blu[1])
        c.hline(int(tx - 1), int(tx + 1), 28, gls[6])

    # Hovering Sled Base Platform (x=3..28, y=20..26)
    c.rect(4, 20, 27, 26, stl[1])
    c.rect(3, 21, 28, 25, stl[1])
    c.rect(4, 21, 27, 23, ibu[5])   # 3/4 sled deck top rim
    c.hline(5, 26, 21, ibu[6])
    c.hline(4, 27, 24, ibu[3])      # front sled bumper fascia
    c.hline(4, 27, 25, kur[1])
    # Amber corner bumper guards & front autonomous follow-sensor eye
    c.rect(3, 23, 5, 24, org[4])
    c.rect(26, 23, 28, 24, org[4])
    c.rect(22, 24, 24, 25, tel[5])  # cyan optical follow sensor
    c.px(23, 24, wht[6])

    # Upright curved chrome push/guide handle arch on left (x=4..7, y=6..22)
    c.vline(4, 7, 22, stl[2])
    c.vline(5, 6, 22, ibu[7])
    c.vline(6, 7, 21, stl[3])
    c.hline(5, 7, 6, ibu[6])
    c.px(7, 7, gls[6])  # autonomous status beacon on handle tip

    # Suitcase 1 (Bottom large ribbed silver-titanium space trunk: x=8..26, y=14..22)
    c.rect(8, 14, 26, 22, stl[1])
    c.rect(9, 15, 25, 17, ibu[6])   # 3/4 top lid
    c.rect(9, 18, 25, 21, ibu[4])   # front ribbed wall
    c.hline(9, 25, 17, wht[5])      # lid front bevel
    for rx in (11, 14, 20, 23):
        c.vline(rx, 18, 21, ibu[5]) # vertical aluminum strength ribs
    # Reinforced dark corner bumpers & central glowing cyan biometric latch
    for cx in (9, 25):
        c.px(cx, 15, kur[2])
        c.px(cx, 21, kur[2])
    c.rect(16, 17, 18, 19, kur[1])
    c.px(17, 18, tel[5])

    # Suitcase 2 (Upper-left sapphire-blue hard-shell carry-on pod: x=9..18, y=7..14)
    c.rect(9, 7, 18, 14, blu[0])
    c.rect(10, 8, 17, 10, blu[5])   # 3/4 top plane
    c.hline(10, 17, 10, gls[6])     # front top edge glint
    c.rect(10, 11, 17, 13, blu[3])  # front face
    c.vline(13, 8, 13, org[4])      # orange cargo security strap!
    c.px(13, 9, org[5])

    # Suitcase 3 (Upper-right compact white-and-amber tech case: x=18..25, y=9..14)
    c.rect(18, 9, 25, 14, stl[1])
    c.rect(19, 10, 24, 11, wht[6])  # 3/4 top plane
    c.rect(19, 12, 24, 13, wht[4])  # front face
    c.hline(21, 22, 12, org[5])     # amber clasp

    return c


# ---------------------------------------------------------------------------
# 10. sf-w02-trn-lane-dc (4x1 = 64x16, Class C, decal=True)
# Walkable deck roadway decal of crisp dashed cyan hover-lane markers.
# ---------------------------------------------------------------------------
def make_trn_lane_dc() -> Canvas:
    c = Canvas(4, 1)  # 64x16
    tar = R["tarmac"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tel = R["teal"]
    wht = R["white"]
    org = R["orange"]

    # Flat walkable Class C deck decal (y=2..13, leaving y=0..1 and y=14..15 transparent
    # so it overlays cleanly on hangar/station deck tiles; seamless horizontal x=0..63!)
    c.hline(0, 63, 2, stl[1])
    c.hline(0, 63, 3, stl[4])   # sunlit upper flush titanium rail
    c.rect(0, 4, 63, 11, tar[1])
    c.hline(0, 63, 4, tar[0])   # recessed channel top inner shadow
    c.hline(0, 63, 11, tar[2])  # recessed channel lower inner bevel
    c.hline(0, 63, 12, stl[3])  # lower flush titanium rail
    c.hline(0, 63, 13, tar[0])

    # Deck plate expansion seams & flush rivets every 16px (x=0, 16, 32, 48)
    for sx in (0, 16, 32, 48):
        c.vline(sx, 2, 13, tar[0])
        c.px((sx + 1) % 64, 3, ibu[6])
        c.px((sx + 1) % 64, 12, stl[4])
        # Tiny recessed amber micro-reflector stud in inter-dash gap
        gx = (sx + 15) % 64
        c.px(gx, 7, org[3])
        c.px(gx, 8, org[4])

    # 4 Crisp Dashed Luminous Cyan Hover-Lane Markers (one per 16px tile)
    for seg in range(4):
        dx0 = seg * 16 + 2
        dx1 = dx0 + 11  # 12px wide dash (x=2..13, 18..29, 34..45, 50..61)
        # Beveled dark optical lens housing flush in deck
        c.rect(dx0, 5, dx1, 10, gls[1])
        c.hline(dx0 + 1, dx1 - 1, 5, gls[2])
        c.hline(dx0 + 1, dx1 - 1, 10, gls[2])

        # Luminous cyan dashed strip + forward hover-flow chevron core
        c.rect(dx0 + 1, 6, dx1 - 2, 9, tel[3])
        c.rect(dx0 + 2, 7, dx1 - 2, 8, gls[5])
        c.hline(dx0 + 3, dx1 - 4, 7, gls[6])
        c.hline(dx0 + 4, dx1 - 5, 7, wht[6])  # high-visibility core bar
        # Forward chevron tip pointing right inside lens
        c.px(dx1 - 3, 6, tel[5])
        c.px(dx1 - 2, 7, wht[6])
        c.px(dx1 - 2, 8, gls[6])
        c.px(dx1 - 3, 9, tel[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w02-trn-bike", 3, 2, "Class A", make_trn_bike),
    ("sf-w02-trn-car", 4, 2, "Class A", make_trn_car),
    ("sf-w02-trn-bus", 4, 2, "Class A", make_trn_bus),
    ("sf-w02-trn-stop", 4, 3, "Class A", make_trn_stop),
    ("sf-w02-trn-charge", 2, 2, "Class A", make_trn_charge),
    ("sf-w02-trn-ticket", 2, 3, "Class A", make_trn_ticket),
    ("sf-w02-trn-turnst", 3, 2, "Class A", make_trn_turnst),
    ("sf-w02-trn-board", 3, 3, "Class A", make_trn_board),
    ("sf-w02-trn-luggage", 2, 2, "Class A", make_trn_luggage),
    ("sf-w02-trn-lane-dc", 4, 1, "Class C (decal)", make_trn_lane_dc),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF02 Hangar, Cargo & Outpost - Batch sf02_b08 Space Transit, Hoverbikes, Shuttle Stop & Monorail (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 35, 49, 255), outline=(56, 70, 94, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 50, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(50, 59, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 76, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 76, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(82, 98, 124, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 48, 64, 255), outline=(86, 102, 128, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(150, 166, 190, 255))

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
