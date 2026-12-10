#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF02 batch sf02_b04.

Slug: sf02_hangar_cargo_outpost / Batch: sf02_b04
Title: 행성 전초기지·탐사 로버·채굴 드릴 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible top plane + detailed front elevation, top-left light)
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

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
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

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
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

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            yc = y + 0.5
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    t = (yc - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)
        for i in range(n):
            self.line(pts[i][0], pts[i][1], pts[(i + 1) % n][0], pts[(i + 1) % n][1], col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w02-out-rover (4x3 = 64x48, Class A)
# Rugged white-and-orange six-wheeled planetary exploration rover with solar
# deck and sensor mast.
# ---------------------------------------------------------------------------
def make_out_rover() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    kur = R["kuro"]
    ora = R["orange"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    red = R["red"]
    grn = R["green"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.ellipse(33.5, 41.0, 27.5, 4.5, asp[0])
    c.ellipse(34.5, 42.0, 26.0, 3.2, asp[1])
    c.ellipse(33.0, 40.5, 25.0, 3.5, asp[0])

    # 3 Far-side outrigger planetary wheels peeking behind chassis in 3/4 view
    for fcx in (12, 29, 47):
        c.ellipse(fcx, 17.5, 4.6, 3.4, kur[0])
        c.ellipse(fcx, 17.5, 3.8, 2.6, kur[2])
        for tx in range(fcx - 3, fcx + 4, 2):
            c.px(tx, 15, kur[4])
            c.px(tx, 16, stl[3])
        c.hline(fcx - 1, fcx + 1, 17, ora[2])

    # Rear whip antenna (left rear)
    c.vline(9, 5, 16, stl[2])
    c.vline(9, 6, 12, stl[5])
    c.px(9, 4, ora[4])
    c.px(9, 3, ora[5])

    # Rear cargo bumper & sample canister rack (x=4..10, y=21..33)
    c.rect(4, 22, 9, 32, stl[1])
    c.rect(5, 23, 8, 31, stl[3])
    c.hline(5, 8, 23, stl[5])
    c.rect(5, 25, 7, 29, ora[3])
    c.px(6, 26, ora[5])

    # Main Rover Chassis Silhouette (chamfered 3/4 hull, x=8..58, y=14..35)
    hull_pts = [
        (10, 16), (35, 16), (38, 14), (51, 14),
        (58, 20), (60, 26), (59, 33), (53, 35),
        (10, 35), (8, 32), (8, 19),
    ]
    c.poly(hull_pts, stl[0])

    # --- 3/4 TOP PLANE: Rear Solar Deck (x=9..35, y=16..25) ---
    c.rect(9, 17, 35, 25, whi[4])
    c.hline(10, 34, 17, whi[6])
    c.vline(9, 17, 24, whi[5])
    c.hline(9, 35, 25, cwh[2])

    # Dual inset deep-blue photovoltaic solar panels on rear deck
    for sx0, sx1 in ((11, 21), (23, 33)):
        c.rect(sx0, 18, sx1, 24, nav[0])
        c.rect(sx0 + 1, 19, sx1 - 1, 23, blu[2])
        # Sunlit specular diagonal & cell grid
        c.hline(sx0 + 1, sx1 - 1, 19, blu[4])
        c.vline(sx0 + 1, 19, 22, blu[3])
        mid_x = (sx0 + sx1) // 2
        c.vline(mid_x, 19, 23, stl[4])
        c.hline(sx0 + 1, sx1 - 1, 21, blu[1])
        c.px(sx0 + 2, 20, gls[5])
        c.px(sx0 + 3, 20, blu[5])
        c.px(mid_x + 2, 22, blu[3])

    # Orange safety roll-cage & tie-down rail around solar deck
    c.hline(10, 34, 16, ora[4])
    c.px(10, 17, ora[5])
    c.px(22, 16, stl[4])
    c.px(34, 17, ora[3])
    c.hline(10, 34, 25, ora[3])

    # --- 3/4 TOP PLANE: Forward Pressurized Cab Roof (x=36..57, y=14..25) ---
    cab_roof = [(36, 16), (39, 15), (50, 15), (55, 19), (55, 24), (36, 24)]
    c.poly(cab_roof, whi[5])
    c.hline(39, 49, 15, whi[6])
    c.hline(37, 51, 16, whi[6])
    # Orange expedition stripe over cab roof
    c.rect(37, 17, 38, 23, ora[4])
    c.vline(37, 17, 20, ora[5])
    # Circular EVA top airlock hatch (x=42..48, y=17..22)
    c.ellipse(45.0, 19.5, 3.2, 2.3, stl[2])
    c.ellipse(45.0, 19.5, 2.2, 1.4, whi[4])
    c.px(44, 19, whi[6])
    c.px(47, 20, ora[4])

    # Angled 3/4 Armored Panoramic Cyan Windshield (x=49..58, y=18..26)
    wind_pts = [(50, 17), (54, 18), (58, 22), (58, 26), (50, 26), (49, 23)]
    c.poly(wind_pts, gls[0])
    in_wind = [(50, 18), (54, 19), (57, 22), (57, 25), (50, 25)]
    c.poly(in_wind, gls[3])
    # Specular sky reflection & armored center mullion
    c.line(51, 19, 55, 21, gls[5])
    c.line(51, 20, 53, 21, whi[6])
    c.vline(54, 19, 25, stl[1])
    c.hline(50, 57, 25, gls[5])

    # --- FRONT / SIDE ELEVATION OF HULL (y=26..35) ---
    c.rect(9, 26, 58, 34, whi[3])
    c.hline(9, 57, 26, whi[5])  # crisp 3/4 front chine highlight
    c.hline(9, 57, 33, cwh[1])
    c.hline(9, 56, 34, stl[1])

    # High-visibility orange planetary expedition band & side bay doors
    c.rect(10, 28, 53, 30, ora[3])
    c.hline(10, 48, 28, ora[4])
    c.hline(10, 22, 28, ora[5])
    # Vertical module panel seams & equipment bay latches
    for px_seam in (19, 28, 36, 46):
        c.vline(px_seam, 26, 33, stl[2])
        c.vline(px_seam + 1, 26, 32, whi[4])
    # Diagnostic status panel on mid hull
    c.rect(38, 28, 43, 31, stl[1])
    c.px(39, 29, grn[4])
    c.px(40, 29, gls[5])
    c.px(41, 29, gls[4])
    c.px(39, 30, ora[4])

    # Forward Nose Bumper, Sample Scoop & Twin Headlights (x=54..60, y=25..34)
    c.rect(54, 27, 59, 33, stl[2])
    c.hline(55, 59, 27, stl[4])
    c.rect(56, 28, 59, 29, gls[6])  # bright cyan-white LED floodlight
    c.px(55, 28, ora[5])  # amber fog beacon
    c.rect(56, 31, 60, 33, stl[1])  # front rock guard bar
    c.hline(57, 60, 31, ora[4])

    # --- ARTICULATED STEREO-CAMERA & LIDAR SENSOR MAST (x=34..42, y=3..17) ---
    # Mast base collar
    c.rect(36, 14, 40, 17, stl[2])
    c.hline(37, 39, 14, stl[5])
    # Vertical titanium mast column + cabling
    c.rect(37, 7, 39, 14, stl[3])
    c.vline(37, 7, 14, stl[5])
    c.vline(39, 7, 14, stl[1])
    c.vline(36, 9, 14, ora[3])
    # Pan-tilt white sensor head (x=34..42, y=3..7)
    c.rect(34, 3, 42, 7, stl[0])
    c.rect(35, 4, 41, 6, whi[5])
    c.hline(35, 41, 3, whi[6])  # top sunlit plane of camera head
    c.px(34, 3, stl[1])
    c.px(42, 3, stl[1])
    # Stereo cyan lenses + red laser ChemCam eye
    c.px(36, 5, gls[2])
    c.px(37, 5, gls[6])
    c.px(39, 5, red[4])
    c.px(40, 5, gls[5])
    c.px(38, 2, ora[5])  # tiny top beacon stud

    # --- ROCKER-BOGIE TITANIUM SUSPENSION STRUTS & 3 FOREGROUND WHEELS ---
    # Dark wheel-well recesses
    for wcx in (14, 31, 48):
        c.ellipse(wcx, 35.5, 6.2, 4.5, kur[0])

    # Articulated titanium rocker-bogie linkage bars connecting axles
    c.line(14, 35, 22, 31, stl[4])
    c.line(14, 36, 22, 32, stl[1])
    c.line(31, 35, 22, 31, stl[4])
    c.line(31, 36, 22, 32, stl[1])
    c.line(23, 31, 39, 31, stl[5])
    c.line(23, 32, 39, 32, stl[2])
    c.line(39, 31, 48, 35, stl[4])
    c.line(39, 32, 48, 36, stl[1])
    # Pivot joints
    for jx in (22, 39):
        c.rect(jx - 1, 30, jx + 1, 32, stl[2])
        c.px(jx, 31, ora[4])

    # 3 Heavy Ribbed Foreground Planetary Wheels
    for wcx in (14, 31, 48):
        # Outer tire silhouette (soft dark kuro[0], never #000000)
        c.ellipse(wcx, 37.5, 5.4, 5.4, kur[0])
        # Tire rubber wall & 3/4 top tread shoulder
        c.ellipse(wcx, 37.5, 4.5, 4.5, kur[2])
        c.ellipse(wcx - 0.4, 37.0, 3.8, 3.8, kur[3])
        # Deep cleated tread notches around circumference
        for dx, dy, col in [
            (-4, -3, kur[5]), (-2, -5, kur[5]), (0, -5, stl[4]), (2, -4, kur[4]),
            (-5, -1, kur[4]), (-5, 1, kur[3]), (4, -1, kur[2]), (4, 2, kur[1]),
            (-2, 4, kur[1]), (1, 4, kur[1]),
        ]:
            c.px(wcx + dx, int(37.5 + dy), col)
        # Brushed titanium wheel rim
        c.ellipse(wcx, 37.5, 2.7, 2.7, stl[4])
        c.ellipse(wcx, 37.5, 2.0, 2.0, stl[2])
        # Signature orange planetary drive hubcap
        c.rect(wcx - 1, 37, wcx + 1, 38, ora[3])
        c.px(wcx - 1, 37, ora[5])
        c.px(wcx, 37, ora[4])

    return c


# ---------------------------------------------------------------------------
# 2. sf-w02-out-drill (3x3 = 48x48, Class A)
# Heavy tripod planetary mining rig driving a steel auger drill into rocky ground.
# ---------------------------------------------------------------------------
def make_out_drill() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stl = R["steel"]
    whi = R["white"]
    ora = R["orange"]
    kur = R["kuro"]
    stn = R["stone"]
    ear = R["earth"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    asp = R["asphalt"]

    # Borehole crater & ground contact shadows under tripod pads
    c.ellipse(23.5, 39.5, 13.5, 5.2, asp[0])
    c.ellipse(7.0, 41.5, 5.5, 2.8, asp[0])
    c.ellipse(40.5, 41.5, 5.5, 2.8, asp[0])
    c.ellipse(31.0, 33.5, 4.8, 2.2, asp[0])

    # Cracked rocky regolith collar around drill entry
    c.ellipse(23.5, 39.0, 11.0, 4.2, stn[1])
    c.ellipse(23.5, 38.8, 9.2, 3.4, ear[1])
    c.ellipse(23.5, 39.0, 6.8, 2.5, stn[0])
    c.ellipse(23.5, 39.2, 4.6, 1.7, kur[0])  # deep borehole shaft

    # Excavated rock chunks & glowing cyan mineral flecks ejected around collar
    for rx, ry, rc in [
        (13, 38, stn[4]), (14, 38, stn[2]), (15, 41, ear[3]), (16, 41, stn[1]),
        (18, 42, gls[5]), (19, 42, tel[3]), (28, 42, stn[4]), (29, 42, stn[2]),
        (31, 40, gls[6]), (32, 40, tel[4]), (34, 38, ear[3]), (20, 36, stn[4]),
        (27, 36, ear[4]), (22, 43, stn[3]), (25, 43, gls[4]),
    ]:
        c.px(rx, ry, rc)

    # Rear-center/right stabilizer tripod leg (drawn behind auger)
    c.line(26, 16, 32, 32, stl[1])
    c.line(27, 16, 33, 32, stl[3])
    c.line(28, 16, 34, 32, stl[2])
    c.rect(30, 31, 35, 34, stl[1])
    c.hline(31, 34, 32, stl[4])

    # Horizontal lower drill guide ring & cross-brace (y=29..31)
    c.hline(13, 34, 29, stl[3])
    c.hline(13, 34, 30, stl[1])
    c.rect(19, 28, 28, 31, stl[2])
    c.hline(20, 27, 28, stl[5])

    # Twin vertical steel guide rods flanking auger
    for gx, hi, sh in ((18, stl[5], stl[2]), (29, stl[4], stl[1])):
        c.vline(gx, 17, 35, hi)
        c.vline(gx + (1 if gx < 24 else -1), 17, 35, sh)

    # Central Helical Steel Auger Drill Bit (x=21..26, y=18..40)
    c.rect(21, 18, 26, 39, stl[1])
    c.rect(22, 18, 25, 39, stl[3])
    c.vline(22, 18, 39, stl[5])
    # Spiral cutting flutes & sharp sunlit teeth every 4px
    for fy in range(19, 39, 4):
        c.line(20, fy + 1, 27, fy - 1, stl[0])
        c.line(20, fy + 2, 27, fy, stl[5])
        c.px(21, fy + 2, whi[6])
        c.px(22, fy + 1, whi[5])
        c.px(26, fy, stl[4])
        c.px(27, fy + 1, stl[1])
    # Drill tip biting into dark shaft
    c.hline(22, 25, 39, stl[4])
    c.hline(23, 24, 40, whi[5])

    # Front-Left Heavy Hydraulic Tripod Leg ((16,15) -> (6,40))
    leg_l = [(15, 14), (18, 15), (9, 40), (5, 39)]
    c.poly(leg_l, stl[0])
    c.line(16, 15, 6, 39, stl[5])
    c.line(17, 15, 7, 39, stl[3])
    c.line(18, 16, 8, 39, stl[1])
    # Orange hydraulic cylinder sleeve on upper-mid left leg
    for i in range(7):
        lx = 14 - i // 2
        ly = 18 + i
        c.hline(lx - 1, lx + 1, ly, ora[4] if i % 2 == 0 else ora[3])
        c.px(lx - 1, ly, ora[5])
    # Left bolted footpad (x=2..11, y=38..42)
    c.rect(2, 39, 11, 42, stl[0])
    c.rect(3, 39, 10, 41, stl[3])
    c.hline(3, 10, 39, stl[5])
    c.px(4, 40, ora[4])
    c.px(9, 40, ora[3])

    # Front-Right Heavy Hydraulic Tripod Leg ((31,15) -> (41,40))
    leg_r = [(29, 15), (32, 14), (42, 39), (38, 40)]
    c.poly(leg_r, stl[0])
    c.line(30, 15, 39, 39, stl[4])
    c.line(31, 15, 40, 39, stl[2])
    c.line(32, 16, 41, 39, stl[1])
    # Orange hydraulic cylinder sleeve on right leg
    for i in range(7):
        rx = 33 + i // 2
        ry = 18 + i
        c.hline(rx - 1, rx + 1, ry, ora[3] if i % 2 == 0 else ora[2])
        c.px(rx - 1, ry, ora[4])
    # Right bolted footpad (x=36..45, y=38..42)
    c.rect(36, 39, 45, 42, stl[0])
    c.rect(37, 39, 44, 41, stl[2])
    c.hline(37, 44, 39, stl[4])
    c.px(38, 40, ora[4])
    c.px(43, 40, ora[2])

    # --- UPPER MOTOR HEAD & GEARBOX (x=13..34, y=3..18) ---
    # Looped dark hydraulic umbilical hose on left
    c.line(13, 8, 10, 11, kur[1])
    c.line(10, 11, 12, 15, kur[1])
    c.px(11, 10, kur[3])

    # Motor housing outer frame
    c.rect(14, 4, 33, 18, stl[0])
    # 3/4 Top Plane of Drive Motor (x=15..32, y=4..9)
    c.rect(15, 5, 32, 9, whi[4])
    c.hline(16, 31, 4, whi[6])
    c.hline(15, 32, 5, whi[5])
    # Orange armored shoulder caps on top plane
    c.rect(15, 5, 18, 9, ora[4])
    c.vline(15, 5, 8, ora[5])
    c.rect(29, 5, 32, 9, ora[3])
    # Recessed top turbine exhaust grille
    c.rect(20, 6, 27, 8, kur[1])
    for vx in range(21, 27, 2):
        c.vline(vx, 6, 8, stl[4])
    # Top amber warning beacon (x=23..24, y=2..4)
    c.rect(22, 2, 25, 4, stl[1])
    c.rect(23, 2, 24, 3, ora[5])
    c.px(23, 2, whi[6])

    # Front Elevation of Gearbox (x=15..32, y=10..17)
    c.hline(15, 32, 10, whi[6])  # front upper bevel highlight
    c.rect(15, 11, 32, 17, ora[3])
    c.rect(15, 11, 18, 17, ora[4])
    c.rect(29, 11, 32, 17, ora[2])
    c.hline(15, 32, 17, stl[1])
    # Central armored telemetry panel & glowing cyan torque gauge
    c.rect(19, 11, 28, 16, stl[1])
    c.rect(20, 12, 25, 15, gls[1])
    c.hline(21, 24, 13, gls[5])
    c.px(21, 14, gls[4])
    c.px(23, 14, tel[4])
    c.px(27, 12, grn[4])
    c.px(27, 14, ora[5])

    # Lower rotary chuck collar (x=19..28, y=18..20)
    c.rect(19, 18, 28, 20, stl[2])
    c.hline(20, 27, 18, stl[5])
    c.hline(20, 27, 20, stl[0])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w02-out-habitat (4x3 = 64x48, Class A)
# Pressurized inflatable white-and-silver hexagonal planetary outpost dome
# with airlock hatch.
# ---------------------------------------------------------------------------
def make_out_habitat() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    kur = R["kuro"]
    ora = R["orange"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    grn = R["green"]
    asp = R["asphalt"]

    # Ground contact shadow under hexagonal dome & protruding airlock
    c.ellipse(32.5, 38.0, 28.5, 6.5, asp[0])
    c.ellipse(33.5, 39.0, 27.0, 5.5, asp[1])
    c.rect(22, 42, 43, 45, asp[0])

    # External right-side ECU life-support & oxygen tank module (x=50..59, y=25..38)
    c.rect(50, 25, 59, 38, stl[0])
    c.rect(51, 26, 58, 29, whi[4])  # 3/4 top of ECU box
    c.hline(51, 58, 26, whi[6])
    c.rect(51, 30, 58, 37, stl[2])
    c.rect(52, 31, 54, 36, tel[3])  # O2 cryo cylinder
    c.vline(52, 31, 35, tel[5])
    c.rect(56, 31, 57, 36, ora[3])  # reserve tank
    c.px(56, 31, ora[5])

    # Hexagonal Anchored Foundation Skirt (x=5..56, y=32..40)
    skirt_pts = [(5, 31), (16, 37), (46, 37), (56, 31), (56, 35), (46, 41), (16, 41), (5, 35)]
    c.poly(skirt_pts, stl[1])
    c.line(6, 32, 16, 38, stl[4])
    c.hline(17, 45, 38, stl[3])
    c.line(46, 38, 55, 32, stl[2])

    # --- HEXAGONAL PRESSURIZED DOME BODY ---
    # Outer soft dark steel/coolwhite silhouette
    dome_sil = [
        (19, 5), (43, 5), (53, 12), (56, 22),
        (56, 31), (46, 37), (16, 37), (5, 31),
        (5, 21), (9, 12),
    ]
    c.poly(dome_sil, stl[0])

    # Left sun-facing wall facet (brightest)
    facet_l = [(6, 21), (10, 13), (18, 17), (19, 36), (16, 36), (6, 30)]
    c.poly(facet_l, whi[5])
    # Quilted inflatable horizontal bladder seams on left facet
    for qy in (21, 26, 31):
        c.line(6, qy, 18, qy + 3, cwh[3])
        c.line(6, qy + 1, 18, qy + 4, whi[6])

    # Center front wall facet (behind airlock, visible above/beside it)
    facet_c = [(19, 17), (43, 17), (43, 36), (19, 36)]
    c.poly(facet_c, whi[4])
    for qy in (20, 25):
        c.hline(19, 43, qy, cwh[2])
        c.hline(19, 43, qy + 1, whi[5])

    # Right shaded wall facet (3/4 turn away from top-left light)
    facet_r = [(44, 17), (52, 13), (55, 21), (55, 30), (46, 36), (44, 36)]
    c.poly(facet_r, cwh[2])
    for qy in (21, 26, 31):
        c.line(44, qy + 3, 55, qy, cwh[0])
        c.line(44, qy + 4, 55, qy + 1, cwh[3])

    # --- 3/4 TOP HEXAGONAL GEODESIC CROWN (y=5..17) ---
    top_crown = [(19, 6), (43, 6), (51, 12), (43, 17), (19, 17), (10, 12)]
    c.poly(top_crown, whi[5])
    # Top-left bright sunlit half of crown
    top_lit = [(19, 6), (34, 6), (31, 11), (19, 16), (11, 12)]
    c.poly(top_lit, whi[6])
    # Top-right softly shaded facet of crown
    top_shd = [(35, 6), (43, 6), (51, 12), (43, 16), (32, 11)]
    c.poly(top_shd, cwh[4])

    # Silver structural geodesic rib seams & tension ring
    c.line(10, 12, 19, 17, stl[3])
    c.hline(19, 43, 17, stl[4])
    c.line(43, 17, 52, 12, stl[2])
    c.vline(19, 17, 36, stl[3])
    c.vline(43, 17, 36, stl[2])
    # Radial crown ribs meeting at central apex hub (31, 11)
    c.line(19, 6, 31, 11, stl[4])
    c.line(43, 6, 31, 11, stl[3])
    c.line(10, 12, 31, 11, stl[4])
    c.line(51, 12, 31, 11, stl[3])
    c.line(19, 17, 31, 11, stl[4])
    c.line(43, 17, 31, 11, stl[3])

    # Central apex environmental sensor & solar vent blister (x=27..35, y=9..13)
    c.ellipse(31.0, 11.0, 4.2, 2.3, stl[2])
    c.ellipse(31.0, 11.0, 3.0, 1.5, blu[2])
    c.hline(29, 32, 10, blu[4])
    c.px(30, 10, gls[6])

    # Left facet circular pressurized porthole window (cx=13, cy=25)
    c.ellipse(13.0, 25.5, 3.3, 3.3, stl[1])
    c.ellipse(13.0, 25.5, 2.3, 2.3, gls[3])
    c.px(12, 24, gls[6])
    c.px(13, 25, gls[5])
    c.px(14, 27, gls[1])

    # Orange ground-anchor tie-down clamps around dome skirt
    for ax, ay in [(7, 33), (16, 38), (46, 38), (53, 33)]:
        c.rect(ax, ay, ax + 2, ay + 2, ora[3])
        c.px(ax, ay, ora[5])

    # --- PROTRUDING FRONT AIRLOCK HATCH MODULE (x=21..41, y=20..44) ---
    # Airlock outer shell
    air_pts = [(23, 20), (39, 20), (41, 25), (41, 41), (39, 44), (23, 44), (21, 41), (21, 25)]
    c.poly(air_pts, stl[0])

    # 3/4 Sloped Airlock Roof (x=22..40, y=21..26)
    roof_pts = [(24, 21), (38, 21), (40, 25), (22, 25)]
    c.poly(roof_pts, whi[5])
    c.hline(24, 38, 21, whi[6])
    c.hline(22, 40, 25, whi[6])
    # Orange airlock status beacon bar on roof brow
    c.rect(28, 23, 34, 24, ora[4])
    c.hline(29, 32, 23, ora[5])

    # Airlock Front Armored Bulkhead Frame (x=22..40, y=26..41)
    c.rect(22, 26, 40, 41, stl[3])
    c.vline(22, 26, 40, stl[5])
    c.vline(40, 26, 40, stl[1])
    # Orange corner hazard chevrons
    c.rect(23, 27, 24, 29, ora[4])
    c.rect(38, 27, 39, 29, ora[3])

    # Recessed Sliding Twin Blast Door (x=25..37, y=28..40)
    c.rect(25, 28, 37, 40, stl[1])
    c.rect(26, 29, 36, 39, cwh[3])
    c.vline(26, 29, 39, whi[5])
    c.vline(31, 29, 39, kur[1])  # central interlocking airlock door seam
    c.vline(32, 29, 39, whi[4])

    # Glowing Cyan Airlock Viewport Window (x=28..34, y=30..34)
    c.rect(28, 30, 34, 34, stl[0])
    c.rect(29, 31, 33, 33, gls[3])
    c.hline(29, 32, 31, gls[6])
    c.px(30, 32, gls[5])

    # Biometric keypad & green ready indicator on right jamb
    c.rect(38, 33, 39, 36, kur[1])
    c.px(38, 33, grn[4])
    c.px(38, 35, gls[5])

    # Ribbed Steel Entry Ramp / Threshold Step (x=23..39, y=41..44)
    c.rect(23, 41, 39, 43, stl[4])
    c.hline(24, 38, 41, stl[6])
    for rx in range(25, 38, 2):
        c.px(rx, 42, stl[1])
    c.hline(24, 38, 43, ora[3])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w02-out-relay (2x4 = 32x64, Class A)
# Tall lattice planetary communications mast with dish array and blinking red beacon.
# ---------------------------------------------------------------------------
def make_out_relay() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    stl = R["steel"]
    whi = R["white"]
    cwh = R["coolwhite"]
    con = R["concrete"]
    kur = R["kuro"]
    ora = R["orange"]
    red = R["red"]
    pnk = R["pink"]
    gls = R["glass"]
    grn = R["green"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(16.5, 59.5, 13.0, 3.2, asp[0])
    c.rect(6, 59, 28, 61, asp[0])

    # --- BASE CONCRETE-AND-STEEL TRANSCEIVER PLINTH (x=4..27, y=46..60) ---
    plinth = [(6, 46), (25, 46), (27, 50), (27, 59), (25, 60), (6, 60), (4, 59), (4, 50)]
    c.poly(plinth, stl[0])
    # 3/4 Top Deck of Plinth (y=47..51)
    top_pl = [(7, 47), (24, 47), (26, 50), (5, 50)]
    c.poly(top_pl, con[5])
    c.hline(7, 24, 47, con[6])
    c.hline(5, 26, 51, stl[5])  # crisp top-front lip
    # Orange corner anchor clamps on plinth deck
    c.px(6, 49, ora[4])
    c.px(25, 49, ora[3])

    # Front Elevation of Base Transceiver Cabinet (y=52..59)
    c.rect(5, 52, 26, 59, stl[2])
    c.vline(5, 52, 59, stl[4])
    c.rect(8, 53, 18, 58, whi[3])
    c.hline(8, 18, 53, whi[5])
    # Telemetry screen & blinking status LEDs
    c.rect(10, 54, 15, 56, gls[1])
    c.hline(11, 14, 54, gls[5])
    c.px(11, 55, gls[4])
    c.px(17, 54, grn[4])
    c.px(17, 56, ora[4])
    # Right power conduit & louver vents
    c.vline(20, 47, 58, ora[3])
    c.vline(21, 52, 58, ora[2])
    for vy in (54, 56, 58):
        c.hline(23, 25, vy, kur[1])

    # --- OPEN-TRUSS STEEL LATTICE MAST (y=9..49) ---
    # Tapering from x=10..21 at y=49 to x=13..18 at y=10
    def lx_at(y: int) -> int:
        return int(round(13 - (y - 10) * 3.0 / 39.0))

    def rx_at(y: int) -> int:
        return int(round(18 + (y - 10) * 3.0 / 39.0))

    # Rear darker diagonal truss bars (leaving transparent sky holes!)
    for y0 in range(11, 47, 6):
        y1 = min(49, y0 + 6)
        c.line(lx_at(y0) + 1, y0, rx_at(y1) - 1, y1, stl[1])
        c.line(rx_at(y0) - 1, y0, lx_at(y1) + 1, y1, stl[1])

    # Central orange coaxial waveguide conduit running up inside the mast
    c.vline(16, 12, 48, ora[3])
    c.vline(15, 18, 48, kur[2])

    # Foreground diagonal X-braces & horizontal girt rings
    for y0 in range(11, 48, 6):
        y1 = min(49, y0 + 6)
        c.hline(lx_at(y0), rx_at(y0), y0, stl[4])
        c.line(lx_at(y0), y0, rx_at(y1), y1, stl[4])
        c.line(rx_at(y0), y0, lx_at(y1), y1, stl[2])

    # Main corner steel chord legs (sunlit left leg, shaded right leg)
    c.line(13, 10, 10, 49, stl[0])
    c.line(14, 10, 11, 49, stl[5])
    c.line(18, 10, 21, 49, stl[0])
    c.line(17, 10, 20, 49, stl[3])

    # Mast base anchor shoes on plinth top
    c.rect(9, 48, 12, 50, stl[2])
    c.px(10, 48, stl[5])
    c.rect(19, 48, 22, 50, stl[1])
    c.px(20, 48, stl[4])

    # --- UPPER 3/4 MAINTENANCE COLLAR PLATFORM (x=7..24, y=19..23) ---
    c.rect(7, 20, 24, 23, stl[1])
    c.rect(8, 20, 23, 21, stl[5])  # 3/4 top grating
    for gx in range(9, 23, 2):
        c.px(gx, 21, kur[1])
    c.hline(7, 24, 19, ora[4])  # safety handrail
    c.vline(7, 19, 22, ora[5])
    c.vline(24, 19, 22, ora[3])

    # --- SECONDARY UPPER-RIGHT HIGH-GAIN RELAY DRUM DISH (cx=23, cy=15) ---
    c.hline(18, 21, 15, stl[3])
    c.ellipse(23.5, 15.0, 4.5, 4.8, stl[1])
    c.ellipse(23.2, 15.0, 3.5, 3.8, whi[5])
    c.ellipse(23.0, 15.0, 2.2, 2.5, cwh[3])
    c.px(22, 13, whi[6])
    c.px(23, 15, gls[5])  # cyan transceiver core
    c.px(24, 15, stl[1])

    # --- PRIMARY PARABOLIC DEEP-SPACE DISH (cx=10, cy=31, rx=7.2, ry=7.6) ---
    # Mounting bracket to mast
    c.rect(12, 29, 16, 33, stl[2])
    # Outer dish rim
    c.ellipse(9.8, 31.0, 7.0, 7.5, stl[0])
    c.ellipse(9.8, 31.0, 6.1, 6.6, whi[4])
    # Sunlit upper-left concave bowl & shaded inner right curve
    c.ellipse(10.5, 31.5, 4.8, 5.2, cwh[3])
    c.ellipse(9.0, 30.0, 4.2, 4.5, whi[5])
    c.ellipse(8.2, 29.0, 2.5, 2.8, whi[6])
    # Concentric reflector rib & center hub
    c.rect(9, 30, 11, 32, stl[2])
    # Tripod feed-horn struts projecting forward-left to receiver tip at (5, 28)
    c.line(9, 26, 5, 28, stl[3])
    c.line(10, 35, 5, 28, stl[2])
    c.line(13, 31, 5, 28, stl[4])
    c.rect(4, 27, 6, 29, ora[4])
    c.px(4, 27, ora[5])
    c.px(5, 28, gls[6])

    # --- TOP OMNI DIPOLES & BLINKING RED AVIATION BEACON (y=1..11) ---
    # Horizontal dipole crossbar at y=10
    c.hline(5, 26, 10, stl[3])
    c.hline(5, 13, 10, stl[5])
    c.vline(5, 8, 12, stl[5])
    c.vline(26, 8, 12, stl[4])

    # Central spire & red strobe lantern (x=13..18, y=2..9)
    c.rect(14, 6, 17, 10, stl[2])
    c.vline(15, 6, 9, stl[5])
    # Glowing crimson beacon housing
    c.rect(14, 2, 17, 6, red[1])
    c.rect(14, 3, 17, 5, red[3])
    c.rect(15, 3, 16, 4, pnk[4])
    c.px(15, 3, whi[6])  # hot specular flash
    # Radial beacon rays (opaque crisp pixel cross-glints)
    c.px(12, 4, red[4])
    c.px(13, 4, red[5])
    c.px(18, 4, red[5])
    c.px(19, 4, red[3])
    c.px(15, 1, red[4])
    c.px(16, 1, red[3])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w02-out-solar (4x2 = 64x32, Class A)
# Dual-wing deep-blue photovoltaic solar array angled toward sunlight on
# steel struts.
# ---------------------------------------------------------------------------
def make_out_solar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    stl = R["steel"]
    whi = R["white"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    ora = R["orange"]
    grn = R["green"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadows beneath central pedestal & wing support struts
    c.rect(5, 26, 60, 29, asp[0])
    c.hline(7, 58, 30, asp[1])
    c.rect(25, 25, 39, 30, asp[0])

    # Outer folding steel A-frame support struts under wings (x=11..15 and x=48..52)
    for sx in (13, 50):
        c.line(sx, 19, sx - 2, 27, stl[4])
        c.line(sx, 19, sx + 2, 27, stl[2])
        c.rect(sx - 3, 27, sx + 3, 28, stl[1])
        c.hline(sx - 2, sx + 2, 27, stl[4])

    # Central Rotary Gimbal Pedestal & Inverter Box (x=27..36, y=13..29)
    c.rect(26, 26, 37, 29, stl[0])
    c.rect(27, 26, 36, 28, stl[3])
    c.hline(27, 36, 26, stl[5])
    c.px(28, 27, ora[4])
    c.px(35, 27, ora[3])

    # Inverter housing column
    c.rect(28, 15, 35, 26, stl[0])
    c.rect(29, 16, 34, 25, whi[4])
    c.vline(29, 16, 25, whi[6])
    c.vline(34, 16, 25, cwh[2])
    # Orange high-voltage chevron stripe & green charge bar
    c.hline(29, 34, 22, ora[4])
    c.hline(29, 34, 23, ora[2])
    c.rect(30, 18, 33, 20, kur[1])
    c.px(31, 19, grn[4])
    c.px(32, 19, gls[5])

    # Horizontal rotary torque tube linking left & right wings (x=25..38, y=11..14)
    c.rect(25, 11, 38, 14, stl[1])
    c.hline(25, 38, 12, stl[5])
    c.rect(30, 10, 33, 15, stl[2])
    c.hline(30, 33, 11, ora[4])

    # Helper to draw one angled 3/4 photovoltaic wing
    def draw_wing(x_top0: int, x_top1: int, shift_front: int) -> None:
        # Angled 3/4 top face (y=4..19) + 2px front aluminum bezel thickness (y=20..21)
        xb0 = x_top0 + shift_front
        xb1 = x_top1 + shift_front
        # Outer dark steel frame
        wing_pts = [(x_top0, 4), (x_top1, 4), (xb1, 19), (xb1, 21), (xb0, 21), (xb0, 19)]
        c.poly(wing_pts, stl[0])
        # Brushed white-aluminum top bezel border
        top_face = [(x_top0 + 1, 5), (x_top1 - 1, 5), (xb1 - 1, 19), (xb0 + 1, 19)]
        c.poly(top_face, whi[5])
        c.hline(x_top0 + 1, x_top1 - 1, 4, whi[6])
        # 2px front edge thickness showing 3/4 slab depth
        c.hline(xb0 + 1, xb1 - 1, 19, whi[6])
        c.hline(xb0 + 1, xb1 - 1, 20, stl[3])
        c.hline(xb0 + 1, xb1 - 1, 21, stl[1])
        # Corner orange bumper clips
        c.px(xb0 + 1, 20, ora[4])
        c.px(xb1 - 1, 20, ora[4])

        # Deep-blue photovoltaic cell bed (y=6..18)
        for py in range(6, 19):
            t = (py - 6) / 12.0
            rx0 = int(round(x_top0 + 2 + t * shift_front))
            rx1 = int(round(x_top1 - 2 + t * shift_front))
            base_col = blu[2] if py < 11 else (blu[1] if py < 16 else nav[1])
            c.hline(rx0, rx1, py, base_col)
            # Subtle crystalline wafer sheen gradient
            for px in range(rx0, rx1 + 1):
                diag = (px - rx0) + (py - 6) * 2
                if 5 <= diag <= 9:
                    c.px(px, py, blu[4])
                elif diag in (4, 10, 18, 19):
                    c.px(px, py, blu[3])
                elif diag == 7:
                    c.px(px, py, gls[5])

        # Crisp silver busbar grid (3 columns x 2 rows per wing)
        mid_y = 12
        t_mid = (mid_y - 6) / 12.0
        mx0 = int(round(x_top0 + 2 + t_mid * shift_front))
        mx1 = int(round(x_top1 - 2 + t_mid * shift_front))
        c.hline(mx0, mx1, mid_y, stl[5])

        span = (x_top1 - 2) - (x_top0 + 2)
        for frac in (1 / 3.0, 2 / 3.0):
            gx_t = int(round(x_top0 + 2 + span * frac))
            gx_b = gx_t + shift_front
            c.line(gx_t, 6, gx_b, 18, blu[5])
            # Crossbar solder nodes
            c.px(int(round(gx_t + t_mid * shift_front)), mid_y, whi[6])

    # Left wing (x=2..26 -> 3..27) & Right wing (x=36..60 -> 37..61)
    draw_wing(2, 26, 1)
    draw_wing(36, 60, 1)

    return c


# ---------------------------------------------------------------------------
# 6. sf-w02-out-atmo (3x3 = 48x48, Class A)
# Cylindrical industrial terraforming atmospheric processor venting cool
# clean vapor.
# ---------------------------------------------------------------------------
def make_out_atmo() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    con = R["concrete"]
    kur = R["kuro"]
    ora = R["orange"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(25.0, 42.0, 20.5, 4.2, asp[0])
    c.rect(7, 42, 44, 45, asp[0])

    # --- OCTAGONAL CONCRETE & STEEL EQUIPMENT PAD (x=5..43, y=35..44) ---
    pad_pts = [(8, 35), (40, 35), (43, 38), (43, 42), (40, 44), (8, 44), (5, 42), (5, 38)]
    c.poly(pad_pts, stl[0])
    pad_top = [(9, 36), (39, 36), (42, 39), (6, 39)]
    c.poly(pad_top, con[4])
    c.hline(9, 39, 36, con[5])
    c.hline(6, 42, 40, stl[4])
    c.hline(7, 41, 41, con[2])
    c.hline(8, 40, 42, stl[1])
    # Orange hazard corner curbs on pad
    for hx in (7, 11, 36, 40):
        c.rect(hx, 40, hx + 1, 42, ora[4] if hx < 24 else ora[3])

    # --- RIGHT AUXILIARY CRYO-OXYGEN CONDENSER TANK (x=34..42, y=21..40) ---
    c.rect(34, 22, 42, 39, stl[0])
    for tx, col in enumerate([tel[3], tel[5], whi[5], cwh[3], tel[3], tel[2], tel[1]], start=35):
        c.vline(tx, 23, 38, col)
    # Elliptical 3/4 tank dome top
    c.ellipse(38.0, 22.5, 4.0, 2.0, stl[0])
    c.ellipse(38.0, 22.5, 3.1, 1.3, whi[5])
    c.px(37, 22, whi[6])
    # Tank horizontal straps & pipe manifold connecting to main tower
    c.hline(35, 41, 28, stl[2])
    c.hline(35, 41, 34, stl[2])
    c.rect(31, 29, 35, 31, stl[4])
    c.hline(31, 35, 31, stl[1])

    # --- MAIN CYLINDRICAL ATMOSPHERIC SCRUBBER TOWER (x=12..33, y=12..40) ---
    c.rect(12, 14, 33, 39, stl[0])
    # Smooth 20px cylindrical 3D shading ramp across x=13..32
    cyl_cols = [
        cwh[2], cwh[4], whi[5], whi[6], whi[6], whi[5], whi[5], whi[4],
        cwh[4], cwh[3], cwh[3], cwh[2], cwh[2], stl[4], stl[3], stl[2],
        stl[2], stl[1], stl[2], stl[1],
    ]
    for idx, cx in enumerate(range(13, 33)):
        c.vline(cx, 15, 39, cyl_cols[idx])

    # Curved base flange collar (y=38..40)
    c.ellipse(22.5, 38.5, 10.6, 2.5, stl[1])
    c.ellipse(22.5, 38.0, 9.8, 1.8, stl[4])

    # Upper & lower dark armored air-intake louver bands
    for by in (20, 32):
        c.rect(13, by, 32, by + 2, kur[1])
        c.hline(13, 32, by, stl[2])
        for lx in range(14, 32, 2):
            c.vline(lx, by + 1, by + 2, stl[4] if lx < 23 else stl[2])

    # Glowing Cyan Catalytic Oxygenation Chamber Window Band (y=25..28)
    c.rect(13, 25, 32, 28, stl[1])
    c.rect(14, 26, 31, 27, gls[3])
    c.hline(15, 24, 26, gls[6])
    c.hline(16, 26, 27, tel[4])
    # Vertical structural ribs over cyan ring
    for rx in (14, 19, 25, 30):
        c.vline(rx, 16, 38, stl[3] if rx < 23 else stl[1])

    # High-vis orange terraforming corp stripe on cylinder front
    c.rect(20, 17, 24, 19, ora[4])
    c.hline(20, 23, 17, ora[5])

    # --- 3/4 TOP ELLIPTICAL TURBINE EXHAUST CROWN (cx=22.5, cy=14.0) ---
    c.ellipse(22.5, 14.2, 10.6, 4.2, stl[0])
    c.ellipse(22.5, 14.0, 9.7, 3.5, whi[5])
    c.ellipse(22.0, 13.7, 9.0, 3.0, whi[6])
    # Recessed dark exhaust turbine vortex
    c.ellipse(22.5, 14.0, 7.2, 2.4, kur[1])
    c.ellipse(22.5, 14.1, 5.5, 1.7, gls[2])
    # Radial turbine blades & center hub
    for bx in (17, 19, 21, 24, 26, 28):
        c.px(bx, 14, stl[4])
    c.rect(22, 13, 23, 14, gls[5])

    # --- COOL CLEAN OXYGENATED VAPOR PLUME VENTING UPWARD (y=1..12) ---
    # Soft cool-toned pixel clouds (strictly binary alpha, soft pale-cyan/white ramp)
    puffs = [
        (22.5, 10.0, 4.8, 2.2, gls[4]),
        (22.0, 9.8, 3.8, 1.7, gls[6]),
        (25.0, 7.2, 5.2, 2.5, cwh[3]),
        (24.5, 7.0, 4.2, 1.9, gls[6]),
        (24.0, 6.8, 2.8, 1.2, whi[6]),
        (20.0, 5.2, 4.0, 2.1, gls[5]),
        (19.6, 5.0, 2.8, 1.4, whi[6]),
        (27.5, 3.8, 4.2, 2.0, gls[4]),
        (27.0, 3.6, 3.1, 1.4, gls[6]),
        (26.5, 3.5, 1.8, 0.9, whi[6]),
        (22.5, 2.2, 2.6, 1.3, gls[5]),
        (22.2, 2.0, 1.6, 0.9, whi[6]),
    ]
    for pcx, pcy, prx, pry, pcol in puffs:
        c.ellipse(pcx, pcy, prx, pry, pcol)

    # --- FRONT-LEFT OPERATOR CONTROL CONSOLE (x=7..15, y=30..41) ---
    c.rect(7, 30, 15, 41, stl[0])
    c.rect(8, 31, 14, 34, whi[5])  # 3/4 sloped console face
    c.rect(9, 31, 13, 33, gls[2])
    c.hline(9, 12, 31, gls[6])
    c.px(13, 33, grn[4])
    c.rect(8, 35, 14, 40, stl[3])
    c.vline(8, 35, 40, stl[5])
    c.hline(9, 13, 37, ora[4])

    return c


# ---------------------------------------------------------------------------
# 7. sf-w02-out-beacon (1x2 = 16x32, Class A)
# Compact tripod survey beacon flashing cyan over rocky alien terrain.
# ---------------------------------------------------------------------------
def make_out_beacon() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    stl = R["steel"]
    whi = R["white"]
    ora = R["orange"]
    gls = R["glass"]
    tel = R["teal"]
    stn = R["stone"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow & small alien regolith stones
    c.ellipse(8.0, 28.5, 6.2, 2.2, asp[0])
    c.rect(2, 27, 4, 28, stn[2])
    c.px(2, 27, stn[4])
    c.rect(12, 28, 13, 29, stn[1])
    c.px(12, 28, stn[3])

    # 3 Splayed Titanium Tripod Legs (y=19..29)
    # Left leg
    c.line(6, 19, 2, 27, stl[0])
    c.line(6, 20, 3, 27, stl[5])
    c.rect(1, 27, 3, 28, ora[4])
    # Right leg
    c.line(9, 19, 13, 27, stl[0])
    c.line(9, 20, 12, 27, stl[3])
    c.rect(12, 27, 14, 28, ora[3])
    # Front-center leg (slightly lower in 3/4 depth)
    c.rect(7, 20, 8, 29, stl[1])
    c.vline(7, 20, 28, stl[5])
    c.rect(6, 28, 9, 30, stl[0])
    c.hline(7, 8, 29, ora[4])

    # Central Armored Transponder & Battery Canister (x=5..10, y=11..20)
    c.rect(5, 11, 10, 20, stl[0])
    # 3/4 top collar of battery canister
    c.hline(6, 9, 11, whi[6])
    c.hline(6, 9, 12, whi[5])
    # White & high-vis orange canister body
    c.rect(6, 13, 9, 19, whi[4])
    c.vline(6, 13, 19, whi[5])
    c.rect(6, 15, 9, 17, ora[3])
    c.vline(6, 15, 17, ora[5])
    c.px(8, 18, tel[4])

    # Luminous Cyan Survey Lantern Head (x=4..11, y=4..11)
    c.rect(4, 5, 11, 10, stl[1])
    c.hline(5, 10, 4, stl[4])  # top cap
    c.hline(6, 9, 4, whi[5])
    # Glowing cyan faceted beacon lens
    c.rect(5, 6, 10, 9, tel[3])
    c.rect(6, 6, 9, 9, gls[5])
    c.rect(6, 7, 8, 8, whi[6])  # bright flash core
    c.px(9, 8, gls[6])
    # Protective corner cage bars & crisp cyan flare pixels
    c.vline(4, 6, 9, stl[3])
    c.vline(11, 6, 9, stl[2])
    c.px(3, 7, gls[5])
    c.px(12, 7, gls[4])

    # Short top whip antenna (x=8, y=1..3)
    c.vline(8, 1, 3, stl[4])
    c.px(8, 1, ora[5])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w02-out-ore-cr (2x2 = 32x32, Class A)
# Open reinforced mining bin brimming with raw glowing cyan crystal ore chunks.
# ---------------------------------------------------------------------------
def make_out_ore_cr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stl = R["steel"]
    whi = R["white"]
    ora = R["orange"]
    kur = R["kuro"]
    stn = R["stone"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 27, 29, 29, asp[0])
    c.hline(5, 28, 30, asp[1])

    # --- REINFORCED MINING SKIP BIN BODY (x=2..29, y=8..28) ---
    bin_pts = [(4, 8), (27, 8), (29, 14), (29, 26), (27, 28), (4, 28), (2, 26), (2, 14)]
    c.poly(bin_pts, stl[0])

    # 3/4 Open Top Rim Collar (y=9..16)
    rim_outer = [(5, 9), (26, 9), (28, 15), (3, 15)]
    c.poly(rim_outer, stl[4])
    c.hline(5, 26, 9, stl[6])
    # Dark crushed basalt/regolith ore bed inside open top
    rim_inner = [(6, 10), (25, 10), (26, 14), (5, 14)]
    c.poly(rim_inner, kur[1])
    for rx, ry, rc in [
        (7, 13, stn[2]), (8, 14, stn[1]), (12, 14, stn[3]), (19, 14, stn[2]),
        (23, 13, stn[1]), (24, 14, stn[3]), (15, 11, stn[2]),
    ]:
        c.px(rx, ry, rc)

    # --- RAW GLOWING CYAN CRYSTAL ORE SHARDS ERUPTING ABOVE RIM (y=3..15) ---
    def shard(pts: list[tuple[int, int]], dark_c: RGBA, mid_c: RGBA, hi_c: RGBA, tip_x: int, tip_y: int) -> None:
        c.poly(pts, dark_c)
        # Left sunlit facet
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        cx_s = sum(xs) // len(xs)
        lit_pts = [pts[0], (cx_s, max(ys)), pts[-1]] if len(pts) >= 3 else pts
        c.poly(lit_pts, mid_c)
        c.line(tip_x, tip_y, min(xs) + 1, max(ys) - 1, hi_c)
        c.px(tip_x, tip_y, whi[6])

    # Back-row sapphire/teal crystals
    shard([(9, 6), (12, 11), (11, 13), (7, 12)], blu[1], blu[3], gls[5], 9, 6)
    shard([(21, 5), (24, 11), (22, 13), (18, 11)], tel[1], tel[3], tel[5], 21, 5)
    # Tall central flagship cyan crystal prism (tip at y=3!)
    c.poly([(15, 3), (19, 9), (18, 14), (13, 14), (12, 9)], gls[2])
    c.poly([(15, 3), (16, 14), (13, 14), (12, 9)], gls[5])
    c.line(15, 3, 13, 9, whi[6])
    c.vline(15, 4, 12, gls[6])
    c.line(16, 5, 18, 10, tel[3])
    # Foreground smaller crystal clusters
    c.poly([(7, 9), (10, 12), (9, 14), (6, 13)], tel[2])
    c.line(7, 9, 7, 12, gls[6])
    c.px(7, 9, whi[6])

    c.poly([(19, 8), (22, 11), (21, 14), (17, 14)], gls[3])
    c.line(19, 8, 18, 13, gls[6])
    c.px(19, 8, whi[6])

    c.poly([(24, 9), (26, 12), (25, 14), (22, 13)], blu[3])
    c.px(24, 9, gls[6])

    # Front lip of steel bin overlapping crystal bases cleanly at y=15..16
    c.hline(3, 28, 15, stl[5])
    c.hline(3, 28, 16, stl[1])
    # Reflected cyan crystal glow on top steel lip
    c.hline(12, 20, 15, gls[5])

    # 4 Orange Corner Lifting Lugs on Bin Rim
    for lx, ly in [(3, 9), (26, 9), (2, 14), (27, 14)]:
        c.rect(lx, ly, lx + 2, ly + 1, ora[4])
        c.px(lx, ly, ora[5])

    # --- FRONT CORRUGATED ARMORED ELEVATION (y=17..28) ---
    c.rect(3, 17, 28, 27, stl[2])
    # Weathered industrial orange side panels with vertical steel ribs
    c.rect(4, 18, 27, 24, ora[3])
    c.hline(4, 27, 18, ora[4])
    c.hline(4, 15, 18, ora[5])
    for rx in (9, 15, 21):
        c.vline(rx, 17, 25, stl[1])
        c.vline(rx + 1, 17, 25, stl[4])
    # Glowing cyan ore-grade manifest badge on center panel
    c.rect(11, 20, 14, 22, kur[1])
    c.hline(12, 13, 21, gls[5])

    # Heavy steel base skirt with forklift tine pockets (y=25..27)
    c.rect(3, 25, 28, 27, stl[3])
    c.hline(4, 27, 25, stl[4])
    c.rect(6, 26, 10, 27, kur[0])
    c.rect(21, 26, 25, 27, kur[0])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w02-out-fence (4x2 = 64x32, Class A)
# Armored perimeter fence posts projecting faint twin cyan energy barrier wires.
# ---------------------------------------------------------------------------
def make_out_fence() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    stl = R["steel"]
    whi = R["white"]
    cwh = R["coolwhite"]
    ora = R["orange"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadows beneath the 3 armored perimeter pylons
    for px0 in (3, 27, 51):
        c.ellipse(px0 + 5.5, 28.0, 6.2, 2.5, asp[0])
        c.hline(px0 + 1, px0 + 10, 29, asp[1])

    # --- TWIN CYAN LASER / ENERGY BARRIER BEAMS (y=12..14 & y=19..21) ---
    for sx0, sx1 in ((11, 27), (36, 51)):
        for by in (13, 20):
            # Crisp 3px energy beam (strictly opaque palette colors: outer sapphire/teal aura + hot cyan/white core)
            c.hline(sx0, sx1, by - 1, blu[3])
            c.hline(sx0, sx1, by + 1, tel[2])
            c.hline(sx0, sx1, by, gls[6])
            # Harmonic pulse nodes along beam
            mid = (sx0 + sx1) // 2
            c.px(mid, by, whi[6])
            c.px(mid - 1, by, whi[6])
            c.px(mid, by - 1, gls[5])
            c.px(mid, by + 1, gls[4])
            c.px(sx0 + 1, by, whi[6])
            c.px(sx1 - 1, by, whi[6])
        # Subtle reflected cyan glint on ground shadow midway
        c.px((sx0 + sx1) // 2, 28, tel[1])

    # --- THREE ARMORED PERIMETER EMITTER PYLONS (x=3..11, 27..36, 51..60) ---
    for idx, px0 in enumerate((3, 27, 51)):
        pw = 9 if idx != 1 else 10
        px1 = px0 + pw - 1

        # Heavy bolted octagonal steel base plinth (y=23..28)
        c.rect(px0, 23, px1, 28, stl[0])
        c.rect(px0 + 1, 23, px1 - 1, 27, stl[3])
        c.hline(px0 + 1, px1 - 1, 23, stl[5])
        c.hline(px0 + 1, px1 - 1, 27, stl[1])
        c.px(px0 + 1, 25, ora[4])
        c.px(px1 - 1, 25, ora[3])

        # Vertical armored column (y=6..23)
        c.rect(px0 + 1, 6, px1 - 1, 23, stl[0])
        # 3/4 Top Cap (y=6..10)
        c.rect(px0 + 2, 6, px1 - 2, 9, whi[5])
        c.hline(px0 + 2, px1 - 2, 6, whi[6])
        c.hline(px0 + 2, px1 - 2, 10, whi[6])  # front brow highlight
        # Top status beacon LED
        c.rect(px0 + 4, 7, px1 - 4, 8, ora[5] if idx != 1 else gls[5])

        # Front elevation of pylon shaft (y=11..22)
        c.rect(px0 + 2, 11, px1 - 2, 22, whi[3])
        c.vline(px0 + 2, 11, 22, whi[5])
        c.vline(px1 - 2, 11, 22, cwh[1])
        # High-visibility orange hazard stripe band at y=16..17
        c.rect(px0 + 2, 16, px1 - 2, 17, ora[3])
        c.px(px0 + 2, 16, ora[5])
        c.px(px0 + 3, 16, ora[4])

        # Side laser emitter lens blisters at y=12..14 and y=19..21
        if idx in (1, 2):  # left-facing emitter lenses
            for ey in (13, 20):
                c.rect(px0, ey - 1, px0 + 1, ey + 1, stl[1])
                c.px(px0, ey, gls[6])
                c.px(px0 + 1, ey, gls[4])
        if idx in (0, 1):  # right-facing emitter lenses
            for ey in (13, 20):
                c.rect(px1 - 1, ey - 1, px1, ey + 1, stl[1])
                c.px(px1, ey, gls[6])
                c.px(px1 - 1, ey, gls[4])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w02-out-tire-dc (3x2 = 48x32, Class C, decal=True)
# Walkable dust decal showing crisp ribbed planetary rover tread marks.
# ---------------------------------------------------------------------------
def make_out_tire_dc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    pav = R["pavement"]
    ear = R["earth"]

    # Flat walkable ground decal (Class C: lies flat on ground, zero wall, zero drop shadow)
    # Two parallel wide 6-wheel rover track ruts: upper y=4..12, lower y=19..27
    for rut_idx, ry0 in enumerate((4, 19)):
        ry1 = ry0 + 8
        for x in range(2, 46):
            # Organic tapered & weathered track ends so it never looks like a rigid rectangle
            if x < 5:
                margin = 5 - x
            elif x > 42:
                margin = x - 42
            else:
                # Subtle natural regolith edge wobble
                margin = 1 if ((x + rut_idx * 3) % 7 == 0) else 0

            ya = ry0 + margin
            yb = ry1 - margin
            if ya > yb:
                continue

            # Displaced outer regolith dust shoulders (top-left sunlit ridge, bottom inner shadow)
            if margin <= 1:
                c.px(x, ya, stn[5] if x % 3 != 0 else ear[4])
                c.px(x, yb, stn[2] if x % 2 == 0 else pav[2])

            # Compacted rut floor
            if ya + 1 <= yb - 1:
                c.vline(x, ya + 1, yb - 1, pav[2] if (x + rut_idx) % 5 != 0 else stn[2])
                c.px(x, ya + 1, stn[1])  # upper inner rut shadow crease
                c.px(x, yb - 1, stn[4])  # lower inner lip catching top-left sun

        # Crisp repeating chevron rover cleat tread impressions every 4px
        for tx in range(5, 43, 4):
            mid_y = ry0 + 4
            # Chevron V-cleat pointing right (rover driving direction)
            for dy in (-2, -1, 0, 1, 2):
                cx = tx + (2 - abs(dy)) // 2
                # Deep compressed tread groove
                c.px(cx, mid_y + dy, stn[0] if abs(dy) <= 1 else pav[1])
                # Crisp 1px sunlit displaced regolith ridge right behind each cleat
                c.px(cx + 1, mid_y + dy, stn[5] if dy >= 0 else ear[4])
            # Center longitudinal wheel rib groove
            c.px(tx - 1, mid_y, pav[3])

    # Scattered small displaced regolith dust granules & pebbles near tracks (non-rectangular breakup)
    pebbles = [
        (6, 2, stn[4]), (13, 3, ear[3]), (22, 2, stn[3]), (34, 3, stn[4]), (41, 2, pav[3]),
        (9, 14, stn[3]), (10, 14, stn[1]), (19, 15, ear[3]), (27, 14, stn[4]), (37, 16, stn[2]),
        (8, 29, stn[3]), (17, 29, ear[4]), (29, 29, stn[2]), (30, 29, stn[4]), (40, 28, pav[3]),
    ]
    for px, py, pcol in pebbles:
        c.px(px, py, pcol)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w02-out-rover", 4, 3, "Class A", make_out_rover),
    ("sf-w02-out-drill", 3, 3, "Class A", make_out_drill),
    ("sf-w02-out-habitat", 4, 3, "Class A", make_out_habitat),
    ("sf-w02-out-relay", 2, 4, "Class A", make_out_relay),
    ("sf-w02-out-solar", 4, 2, "Class A", make_out_solar),
    ("sf-w02-out-atmo", 3, 3, "Class A", make_out_atmo),
    ("sf-w02-out-beacon", 1, 2, "Class A", make_out_beacon),
    ("sf-w02-out-ore-cr", 2, 2, "Class A", make_out_ore_cr),
    ("sf-w02-out-fence", 4, 2, "Class A", make_out_fence),
    ("sf-w02-out-tire-dc", 3, 2, "Class C (decal)", make_out_tire_dc),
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
    cell_w, cell_h = 310, 340
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 25, 35, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "SF02 Hangar, Cargo & Outpost - Batch sf02_b04 Planetary Outpost, Rover & Mining Rig (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(30, 36, 48, 255), outline=(58, 68, 88, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        # Checkerboard stage sized to 4x sprite (clear of bottom footer & 1x inset, fits up to 4-tile 256px height)
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (262 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 60, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 96, 120, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 48, 62, 255), outline=(88, 100, 126, 255))
        sheet.alpha_composite(sp, (ix, iy))

        # Labels
        short_id = item_id.replace("sf-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 241, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 23), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 168, 190, 255))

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
