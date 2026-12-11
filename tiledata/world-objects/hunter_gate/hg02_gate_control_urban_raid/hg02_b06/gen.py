#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG02 batch hg02_b06.

World: hunter_gate
Category: hg02_gate_control_urban_raid / Batch: hg02_b06
Title: 헌터 전용 차량·이동 작전차 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting;
             formClass D decals lie flat and walkable on ground).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for _p in (OBJGEN_ROOT, OBJGEN_ROOT / "src"):
    if _p.exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "hunter-gate.json"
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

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
                if ((x - cx) / max(rx, 0.5)) ** 2 + ((y - cy) / max(ry, 0.5)) ** 2 <= 1.0:
                    self.px(x, y, col)

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min, y_max = max(0, min(ys)), min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if min(y1, y2) <= y < max(y1, y2):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.hline(int(round(xs[j])), int(round(xs[j + 1])), y, col)

    def auto_outline(self, col: RGBA) -> None:
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_wheel(c: Canvas, cx: int, cy: int, r: int = 4) -> None:
    c.ellipse(cx, cy, r, r, R["kuro"][0])
    c.ellipse(cx, cy, r - 1, r - 1, R["kuro"][2])
    c.ellipse(cx, cy, max(1, r - 2), max(1, r - 2), R["steel"][4])
    c.px(cx, cy, R["steel"][6])


# 1. hg-w02-veh-suv (4x3 = 64x48, A): Sleek armored matte-black guild SUV with tinted glass & roof rack
def make_veh_suv() -> Canvas:
    c = Canvas(4, 3)
    ink = R["ink"][0]
    c.ellipse(32, 38, 26, 6, R["asphalt"][0])

    # 3/4 Roof Plane & Tactical Roof Rack (y=9..16, x=21..54)
    c.poly([(21, 15), (25, 10), (52, 10), (55, 15)], R["kuro"][3])
    c.hline(25, 52, 10, R["kuro"][5])
    # Roof rack rails + low-profile gear box + cyan tactical lightbar
    c.frame(26, 9, 50, 13, R["steel"][3])
    c.rect(32, 8, 46, 12, R["kuro"][2])
    c.hline(33, 45, 8, R["kuro"][4])
    c.rect(24, 9, 28, 10, R["glass"][6])  # roof LED bar

    # 3/4 Hood Top Plane (left nose x=7..21, y=19..24)
    c.poly([(7, 23), (12, 19), (21, 18), (19, 23)], R["kuro"][3])
    c.line(8, 22, 12, 19, R["kuro"][5])

    # Armored Cabin Greenhouse & Dark Tinted Glass (y=15..23)
    c.poly([(17, 23), (21, 15), (55, 15), (57, 23)], R["kuro"][2])
    # Angled windshield
    c.poly([(17, 22), (21, 16), (25, 16), (22, 22)], R["glass"][2])
    c.line(19, 21, 22, 17, R["glass"][5])
    # Side tinted windows (3 bays)
    for wx, ww in [(26, 8), (36, 8), (46, 7)]:
        c.rect(wx, 16, wx + ww, 22, R["glass"][1])
        c.line(wx + 1, 17, wx + 4, 20, R["glass"][3])

    # Main Armored Matte-Black Lower Body (x=6..58, y=23..35)
    c.rect(6, 23, 58, 35, R["kuro"][2])
    c.hline(7, 57, 23, R["kuro"][4])  # crisp armored shoulder crease
    c.hline(7, 57, 34, R["steel"][2])  # running board step
    # Front steel bullbar & sharp cyan LED DRL headlights
    c.rect(5, 25, 7, 34, R["steel"][3])
    c.rect(7, 25, 10, 27, R["glass"][6])
    c.px(8, 26, R["white"][6])
    # Rear brake light
    c.rect(56, 25, 58, 28, R["red"][4])
    # Door panel lines, handles & subtle Guild cyan emblem on front door
    c.vline(25, 23, 33, R["kuro"][0])
    c.vline(35, 16, 33, R["kuro"][0])
    c.vline(45, 16, 33, R["kuro"][0])
    c.rect(28, 27, 30, 29, R["glass"][5])  # guild badge
    c.hline(32, 34, 25, R["steel"][4])
    c.hline(42, 44, 25, R["steel"][4])

    # Flared tactical wheel arches & wheels
    for wx in (16, 47):
        c.ellipse(wx, 35, 6, 5, R["kuro"][0])
        draw_wheel(c, wx, 36, 5)

    c.auto_outline(ink)
    return c


# 2. hg-w02-veh-cmd (4x3 = 64x48, A): High-tech white-and-navy mobile lab truck with roof sensor array
def make_veh_cmd() -> Canvas:
    c = Canvas(4, 3)
    ink = R["ink"][0]
    c.rect(6, 38, 58, 43, R["asphalt"][0])

    # Left Truck Cab (x=6..21, y=15..35)
    c.poly([(8, 17), (12, 13), (21, 13), (21, 17)], R["white"][6])
    c.rect(6, 17, 21, 35, R["white"][4])
    c.rect(6, 29, 21, 35, R["navy"][2])
    c.poly([(7, 23), (10, 18), (13, 18), (12, 23)], R["glass"][2])
    c.line(9, 22, 11, 19, R["glass"][5])
    c.rect(14, 18, 19, 23, R["glass"][1])
    c.rect(6, 27, 8, 29, R["glass"][6])  # headlight

    # Right Mobile Lab Box Body (x=22..59, y=10..35)
    # 3/4 Roof Top Plane
    c.poly([(22, 15), (26, 9), (58, 9), (56, 15)], R["white"][5])
    c.hline(26, 58, 9, R["white"][6])
    # Roof Sensor Array: AC unit, parabolic mana dish & dual telemetry masts!
    c.rect(28, 8, 35, 12, R["steel"][4])
    c.hline(28, 35, 8, R["steel"][6])
    # Parabolic radar dish
    c.ellipse(44, 8, 5, 3, R["white"][6])
    c.ellipse(44, 8, 3, 2, R["steel"][4])
    c.px(44, 6, R["glass"][6])
    # Dual telemetry sensor rods
    for mx in (51, 55):
        c.vline(mx, 4, 11, R["steel"][5])
        c.px(mx, 4, R["glass"][6])

    # Box Lab Front Side Wall (white upper + cyan stripe + navy lower skirt)
    c.rect(22, 15, 57, 35, R["white"][4])
    c.hline(22, 57, 15, R["white"][6])
    c.hline(22, 57, 26, R["glass"][5])  # cyan telemetry stripe
    c.hline(22, 57, 27, R["blue"][4])
    c.rect(22, 28, 57, 35, R["navy"][2])
    # External telemetry monitor hatch & compartment doors
    c.rect(27, 18, 35, 24, R["kuro"][1])
    c.rect(28, 19, 34, 23, R["glass"][4])
    c.hline(29, 33, 21, R["glass"][6])
    c.frame(41, 18, 48, 33, R["steel"][3])  # lab side door
    c.px(42, 25, R["steel"][5])
    # Right 3/4 rear edge
    c.poly([(57, 15), (59, 10), (59, 32), (57, 35)], R["white"][2])

    # Wheels
    for wx in (14, 47):
        draw_wheel(c, wx, 36, 5)

    c.auto_outline(ink)
    return c


# 3. hg-w02-veh-bik (3x2 = 48x32, B): Sleek black-and-cyan sport motorcycle
def make_veh_bik() -> Canvas:
    c = Canvas(3, 2)
    ink = R["ink"][0]
    c.ellipse(24, 25, 17, 3.5, R["asphalt"][0])

    # Kickstand
    c.line(23, 21, 21, 26, R["steel"][3])

    # Front & Rear Sport Wheels
    draw_wheel(c, 11, 21, 5)
    draw_wheel(c, 36, 21, 5)

    # Front fork & cyan brake caliper
    c.line(15, 11, 11, 21, R["steel"][5])
    c.px(12, 20, R["glass"][5])

    # Rear swingarm & brushed titanium exhaust muffler
    c.line(26, 20, 36, 21, R["steel"][4])
    c.line(27, 21, 39, 17, R["steel"][5])
    c.line(28, 22, 39, 18, R["steel"][3])

    # Sculpted Matte-Black & Cyan Reinforced Sport Fairing!
    # Angled dark cyan bubble windscreen
    c.poly([(13, 12), (17, 7), (20, 9), (16, 13)], R["glass"][4])
    c.line(14, 11, 17, 7, R["glass"][6])
    # Clip-on handlebar & mirror
    c.px(16, 6, R["kuro"][3])
    c.rect(17, 9, 19, 11, R["steel"][4])

    # Front nose cowl & tank top plane
    c.poly([(9, 15), (15, 11), (26, 11), (25, 17), (14, 19)], R["kuro"][2])
    c.hline(16, 25, 11, R["kuro"][4])  # sculpted fuel tank top
    # Glowing cyan hunter accent slashes across fairing
    c.line(10, 15, 15, 13, R["glass"][6])  # sharp LED headlight slash
    c.line(16, 15, 24, 13, R["glass"][5])
    c.line(17, 17, 23, 16, R["blue"][4])

    # Engine block detail below tank
    c.rect(19, 18, 25, 21, R["steel"][3])
    c.px(21, 19, R["steel"][5])

    # Stepped black saddle & upswept sharp tail cowl
    c.poly([(25, 14), (31, 14), (31, 16), (25, 16)], R["kuro"][1])
    c.poly([(30, 14), (39, 11), (40, 13), (31, 16)], R["kuro"][3])
    c.line(31, 14, 39, 11, R["glass"][5])
    c.px(40, 12, R["red"][4])  # LED tail light

    c.auto_outline(ink)
    return c


# 4. hg-w02-veh-arm (4x3 = 64x48, A): Reinforced silver-and-navy armored crystal transport van
def make_veh_arm() -> Canvas:
    c = Canvas(4, 3)
    ink = R["ink"][0]
    c.rect(6, 38, 58, 43, R["asphalt"][0])

    # 3/4 Beveled Platinum-Silver Armored Roof (y=9..16, x=14..57)
    c.poly([(14, 16), (19, 9), (56, 9), (55, 16)], R["steel"][5])
    c.hline(19, 56, 9, R["steel"][6])
    # Circular armored roof turret hatch + cyan strobe beacon
    c.ellipse(27, 12, 4, 2, R["steel"][4])
    c.frame(44, 10, 50, 13, R["steel"][3])
    c.rect(20, 8, 22, 9, R["glass"][6])

    # Sloped Armored Nose Hood & Heavy Ram Bumper (left x=5..16)
    c.poly([(7, 24), (14, 16), (18, 16), (18, 25)], R["steel"][4])
    # Narrow armored ballistic windshield slit
    c.poly([(11, 22), (14, 18), (17, 18), (16, 22)], R["glass"][3])
    c.px(14, 19, R["glass"][6])
    # Heavy ram bumper
    c.rect(4, 27, 8, 35, R["kuro"][2])
    c.px(7, 26, R["white"][6])

    # Upper Brushed-Silver Armor Plates (y=16..26, x=16..57)
    c.rect(16, 16, 56, 26, R["steel"][4])
    c.hline(16, 56, 16, R["steel"][6])
    # Riveted armor panel seams & 3 narrow glowing cyan gun-port vision slits!
    for sx in (24, 36, 48):
        c.vline(sx, 17, 34, R["steel"][2])
    for gx in (19, 30, 42):
        c.rect(gx, 19, gx + 4, 21, R["glass"][2])
        c.hline(gx + 1, gx + 3, 20, R["glass"][5])
    # Heavy vault door seam & spin lock wheel in center
    c.frame(27, 18, 34, 33, R["steel"][2])
    c.px(32, 25, R["steel"][6])

    # Lower Deep-Navy Ballistic Skirt (y=26..35, x=6..57)
    c.rect(6, 26, 56, 35, R["navy"][2])
    c.hline(6, 56, 26, R["blue"][4])
    c.hline(6, 56, 34, R["navy"][0])
    # Right 3/4 rear beveled wall
    c.poly([(56, 16), (58, 11), (58, 32), (56, 35)], R["steel"][2])

    # Heavy armored wheels
    for wx in (15, 46):
        draw_wheel(c, wx, 36, 5)

    c.auto_outline(ink)
    return c


# 5. hg-w02-veh-drn (3x2 = 48x32, B): Deployable steel launch deck carrying sleek black recon UAV
def make_veh_drn() -> Canvas:
    c = Canvas(3, 2)
    ink = R["ink"][0]
    c.rect(5, 24, 43, 28, R["asphalt"][0])

    # 3/4 Deployable Steel Launch Deck (y=14..25, x=5..42)
    c.poly([(5, 22), (10, 14), (38, 14), (43, 22)], R["steel"][3])
    c.hline(10, 38, 14, R["steel"][5])
    # Illuminated cyan catapult launch rail down center of deck
    c.line(11, 18, 37, 18, R["kuro"][1])
    for lx in range(13, 36, 4):
        c.px(lx, 18, R["glass"][6])
    # Front skirt with yellow hazard stripes & corner leveling jacks
    c.rect(5, 22, 43, 25, R["steel"][2])
    for hx in range(9, 39, 4):
        c.rect(hx, 23, hx + 1, 24, R["orange"][4])
    for jx in (6, 41):
        c.rect(jx, 21, jx + 1, 26, R["kuro"][2])
        c.px(jx, 26, R["orange"][4])

    # Sleek Matte-Black Recon UAV perched on launch rail (y=6..18, x=13..35)
    # Swept stealth delta wings
    c.poly([(14, 13), (26, 7), (33, 12), (24, 17)], R["kuro"][2])
    c.line(15, 12, 26, 7, R["kuro"][4])
    # Central fuselage spine & V-tail fins
    c.poly([(13, 13), (28, 10), (34, 11), (19, 14)], R["kuro"][3])
    c.line(31, 7, 33, 11, R["kuro"][4])
    c.line(34, 8, 35, 12, R["kuro"][3])
    # Glowing cyan optical gimbal sensor at nose & wingtip strobes
    c.rect(13, 12, 15, 13, R["glass"][6])
    c.px(13, 12, R["white"][6])
    c.px(26, 7, R["glass"][5])
    c.px(24, 17, R["glass"][5])

    c.auto_outline(ink)
    return c


# 6. hg-w02-veh-rck (3x2 = 48x32, C): Rolling metal rack with heavy tactical tires and hydraulic jack
def make_veh_rck() -> Canvas:
    c = Canvas(3, 2)
    ink = R["ink"][0]
    c.rect(5, 25, 43, 28, R["asphalt"][0])

    # Rolling Steel Tire Rack on left-center (x=6..32, y=7..26)
    # Rear upright & crossbar
    c.hline(8, 30, 12, R["steel"][3])
    # 4 upright heavy off-road tactical tires standing side-by-side in 3/4!
    for tx in (9, 15, 21, 27):
        # 3/4 rounded tire tread top & front
        c.rect(tx, 8, tx + 4, 22, R["kuro"][1])
        c.hline(tx + 1, tx + 3, 7, R["kuro"][3])
        # Chunky off-road tread ribs
        for ty in range(9, 22, 2):
            c.px(tx + 1, ty, R["kuro"][3])
            c.px(tx + 3, ty + 1, R["kuro"][2])
        # Hint of alloy rim on right-most tire side face
        if tx == 27:
            c.poly([(31, 9), (33, 11), (33, 20), (31, 22)], R["kuro"][2])
            c.rect(31, 13, 32, 18, R["steel"][4])

    # Front rack frame & caster wheels
    c.rect(6, 7, 7, 24, R["steel"][4])
    c.vline(6, 7, 24, R["steel"][6])
    c.rect(32, 7, 33, 24, R["steel"][4])
    c.hline(6, 33, 22, R["steel"][5])
    c.hline(6, 33, 16, R["steel"][4])
    c.rect(7, 25, 8, 26, R["kuro"][2])
    c.rect(31, 25, 32, 26, R["kuro"][2])

    # Compact Red/Orange Hydraulic Floor Jack on right (x=35..43, y=13..26)
    # Long steel pump handle sticking up-right
    c.line(37, 21, 42, 10, R["steel"][5])
    c.px(42, 10, R["kuro"][2])
    # Red hydraulic jack chassis & silver lifting saddle pad
    c.rect(35, 21, 42, 25, R["red"][3])
    c.hline(35, 42, 21, R["red"][4])
    c.rect(36, 19, 38, 20, R["steel"][6])  # lift pad
    c.px(36, 26, R["steel"][4])
    c.px(41, 26, R["steel"][4])

    c.auto_outline(ink)
    return c


# 7. hg-w02-veh-pmp (2x3 = 32x48, A): Compact dual-nozzle roadside refueling and battery boost unit
def make_veh_pmp() -> Canvas:
    c = Canvas(2, 3)
    ink = R["ink"][0]
    c.ellipse(16, 42, 11, 4, R["asphalt"][0])

    # Concrete/steel island plinth
    c.poly([(6, 41), (9, 37), (23, 37), (26, 41)], R["steel"][3])
    c.rect(6, 41, 26, 43, R["steel"][1])
    c.hline(6, 26, 41, R["orange"][4])

    # Dual-Fuel & Mana-Charge Dispenser Pedestal (x=10..21, y=7..39)
    # 3/4 Top Canopy Cap
    c.poly([(9, 10), (12, 6), (23, 6), (22, 10)], R["navy"][4])
    c.hline(12, 23, 6, R["steel"][6])
    # Front body (brushed steel upper + navy lower)
    c.rect(10, 10, 21, 23, R["steel"][4])
    c.vline(10, 10, 39, R["steel"][6])
    c.rect(10, 24, 21, 39, R["navy"][2])
    c.hline(10, 21, 24, R["glass"][5])

    # Illuminated Digital Meter Screen
    c.rect(12, 12, 19, 17, R["kuro"][0])
    c.hline(13, 18, 14, R["glass"][6])
    c.hline(13, 16, 15, R["orange"][5])
    # Dual selector buttons (amber fuel / cyan mana)
    c.rect(12, 19, 14, 21, R["orange"][4])
    c.rect(17, 19, 19, 21, R["glass"][5])

    # Left holster: Amber Fuel Nozzle & looped black hose
    c.rect(8, 21, 9, 25, R["orange"][4])
    c.line(7, 25, 7, 34, R["kuro"][2])
    c.line(7, 34, 9, 36, R["kuro"][2])

    # Right holster: Glowing Cyan Mana-Boost Plug & coiled cable!
    c.rect(22, 21, 23, 25, R["glass"][5])
    c.px(22, 22, R["white"][6])
    c.line(24, 25, 24, 34, R["blue"][3])
    c.line(24, 34, 22, 36, R["glass"][5])

    c.auto_outline(ink)
    return c


# 8. hg-w02-veh-bol (3x2 = 48x32, B): Row of raised brushed-steel hydraulic security bollards with LED rings
def make_veh_bol() -> Canvas:
    c = Canvas(3, 2)
    ink = R["ink"][0]

    for bx in (9, 22, 35):
        # Ground socket plate in 3/4
        c.ellipse(bx + 2, 24, 5, 2.5, R["kuro"][2])
        c.hline(bx - 2, bx + 6, 23, R["orange"][4])

        # Cylindrical Brushed-Steel Hydraulic Bollard Post (y=8..23)
        c.rect(bx, 9, bx + 4, 23, R["steel"][4])
        c.vline(bx, 9, 23, R["steel"][5])
        c.vline(bx + 1, 9, 23, R["steel"][6])  # bright specular highlight stripe
        c.vline(bx + 4, 9, 23, R["steel"][2])

        # Glowing Cyan LED Collar Ring near top!
        c.hline(bx, bx + 4, 11, R["glass"][6])
        c.px(bx + 1, 11, R["white"][6])
        c.hline(bx, bx + 4, 12, R["blue"][4])

        # 3/4 Beveled Top Cap
        c.hline(bx, bx + 4, 8, R["steel"][5])
        c.hline(bx + 1, bx + 3, 7, R["white"][6])

    c.auto_outline(ink)
    return c


# 9. hg-w02-veh-cas (3x2 = 48x32, C): Aerodynamic black hard-shell roof cargo pod resting on stands
def make_veh_cas() -> Canvas:
    c = Canvas(3, 2)
    ink = R["ink"][0]
    c.rect(6, 24, 42, 27, R["asphalt"][0])

    # Pair of folding aluminum sawhorse stands underneath pod
    for sx in (13, 33):
        c.line(sx, 18, sx - 3, 26, R["steel"][5])
        c.line(sx + 2, 18, sx + 5, 26, R["steel"][3])
        c.hline(sx - 2, sx + 4, 23, R["steel"][4])

    # Sculpted Aerodynamic Matte-Black Roof Cargo Pod (x=6..42, y=8..19)
    # 3/4 Upper Glossy Shell Dome
    c.poly([(6, 15), (12, 9), (35, 8), (42, 13), (41, 16), (8, 17)], R["kuro"][2])
    c.poly([(10, 13), (15, 9), (34, 9), (38, 12), (14, 13)], R["kuro"][3])
    # Crisp aerodynamic top highlight crease
    c.hline(16, 33, 9, R["kuro"][5])
    c.hline(14, 28, 10, R["kuro"][4])

    # Lower clamshell tub & silver weatherseal seam
    c.poly([(7, 16), (41, 15), (39, 19), (9, 19)], R["kuro"][1])
    c.line(7, 16, 41, 15, R["steel"][4])
    # Keyed dual latches & cyan Hunter Guild stripe emblem
    c.rect(17, 15, 18, 16, R["steel"][6])
    c.rect(31, 15, 32, 16, R["steel"][6])
    c.hline(22, 27, 13, R["glass"][5])
    c.px(23, 13, R["white"][6])

    c.auto_outline(ink)
    return c


# 10. hg-w02-veh-skd (4x2 = 64x32, D, decal=True): Flat tire skid marks and faint scorch tracks decal
def make_veh_skd() -> Canvas:
    c = Canvas(4, 2)
    # Walkable flat tire skid & mana-scorch decal — NO vertical wall, NO drop shadow!
    # Dual curved emergency-braking rubber tire tracks sweeping across 64x32
    for offset_y in (0, 11):
        for x in range(5, 59):
            # Gentle S-drift curve
            curve = int(round(3.5 * np.sin((x - 5) / 14.0)))
            y = 9 + offset_y + curve
            c.px(x, y - 1, R["asphalt"][1])
            c.px(x, y, R["kuro"][1])
            c.px(x, y + 1, R["kuro"][0])
            if x % 2 == 0:
                c.px(x, y + 2, R["asphalt"][2])
            # Tread rib gaps & faint blue mana-brake scorch sparks near heavy braking end (x>36)
            if x > 36 and x % 5 == 0:
                c.px(x, y, R["blue"][2])
            if x > 44 and x % 7 == 0:
                c.px(x + 1, y - 1, R["glass"][5])

    # Small scorched asphalt smear at braking climax on right
    c.ellipse(52, 16, 5, 2, R["asphalt"][0])
    c.px(51, 16, R["blue"][3])
    c.px(53, 15, R["glass"][5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w02-veh-suv", 4, 3, "formClass A", make_veh_suv),
    ("hg-w02-veh-cmd", 4, 3, "formClass A", make_veh_cmd),
    ("hg-w02-veh-bik", 3, 2, "formClass B", make_veh_bik),
    ("hg-w02-veh-arm", 4, 3, "formClass A", make_veh_arm),
    ("hg-w02-veh-drn", 3, 2, "formClass B", make_veh_drn),
    ("hg-w02-veh-rck", 3, 2, "formClass C", make_veh_rck),
    ("hg-w02-veh-pmp", 2, 3, "formClass A", make_veh_pmp),
    ("hg-w02-veh-bol", 3, 2, "formClass B", make_veh_bol),
    ("hg-w02-veh-cas", 3, 2, "formClass C", make_veh_cas),
    ("hg-w02-veh-skd", 4, 2, "formClass D (decal)", make_veh_skd),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 320, 330
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG02 Gate Control & Urban Raid - Batch hg02_b06 Hunter Guild Tactical Vehicles (4x QA + 1x | hunter-gate.json)",
        fill=(230, 238, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 34, 46, 255),
            outline=(58, 74, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 10 + (260 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 50, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 60, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 84, 106, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 84, 106, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(88, 108, 134, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(36, 46, 60, 255),
            outline=(88, 108, 134, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 243, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(156, 174, 196, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verification: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
