#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG02 batch hg02_b07.

World: hunter_gate
Category: hg02_gate_control_urban_raid / Batch: hg02_b07
Title: 옥상 헬기장·드론 관제 초소 (10)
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


# 1. hg-w02-rof-bcn (2x2 = 32x32, C): Low-profile armored helipad perimeter beacon glowing green-amber
def make_rof_bcn() -> Canvas:
    c = Canvas(2, 2)
    ink = R["ink"][0]
    c.ellipse(16, 22, 11, 6, R["asphalt"][0])

    # Heavy 3/4 Armored Steel Base Flange with hazard yellow tabs & bolts
    c.ellipse(16, 20, 10, 5, R["steel"][2])
    c.ellipse(16, 18, 10, 5, R["steel"][4])
    for bx, by in [(8, 18), (24, 18), (16, 14), (16, 22)]:
        c.px(bx, by, R["orange"][4])
    for bx, by in [(10, 16), (22, 16), (10, 20), (22, 20)]:
        c.px(bx, by, R["steel"][6])

    # Inner dark collar
    c.ellipse(16, 17, 7, 3.5, R["kuro"][1])

    # Dual-zone glowing Green + Amber Glass Beacon Dome (y=10..18)
    c.ellipse(16, 15, 5.5, 4.5, R["green"][4])
    c.ellipse(15, 14, 4, 3, R["green"][5])
    # Amber tactical strobe side lobe on right half of dome
    c.rect(17, 13, 20, 16, R["orange"][4])
    c.px(18, 14, R["orange"][5])
    # White-hot specular core
    c.rect(14, 12, 16, 13, R["white"][6])

    # Protective armored steel cross-guard ribs over glass dome
    c.line(11, 17, 16, 10, R["steel"][3])
    c.line(16, 10, 21, 17, R["steel"][2])
    c.px(16, 10, R["steel"][6])

    c.auto_outline(ink)
    return c


# 2. hg-w02-rof-drn (3x2 = 48x32, B): Illuminated hexagonal drone pad holding twin-rotor surveillance UAV
def make_rof_drn() -> Canvas:
    c = Canvas(3, 2)
    ink = R["ink"][0]
    c.ellipse(24, 24, 19, 6, R["asphalt"][0])

    # 3/4 Hexagonal Steel Drone Pad (top face y=13..24, front bevel y=24..26)
    hex_top = [(6, 19), (14, 13), (34, 13), (42, 19), (34, 24), (14, 24)]
    c.poly([(6, 21), (14, 26), (34, 26), (42, 21), (42, 19), (34, 24), (14, 24), (6, 19)], R["steel"][2])
    c.poly(hex_top, R["tarmac"][2])
    # Illuminated cyan-teal hexagonal perimeter LED ring!
    c.line(14, 14, 34, 14, R["teal"][5])
    c.line(7, 19, 14, 14, R["glass"][6])
    c.line(34, 14, 41, 19, R["teal"][4])
    c.line(14, 23, 34, 23, R["glass"][5])
    # Painted white pad crosshair / 'H' target under drone
    c.hline(20, 28, 19, R["white"][5])

    # Twin-Rotor Surveillance UAV perched on pad (y=6..19)
    # Landing skids
    c.line(19, 17, 22, 20, R["steel"][4])
    c.line(29, 17, 26, 20, R["steel"][4])
    # Left & Right shrouded ducted rotor pods (3/4 ellipses!)
    for rx in (13, 35):
        c.ellipse(rx, 13, 5.5, 3, R["kuro"][2])
        c.ellipse(rx, 13, 4, 2, R["kuro"][0])
        c.hline(rx - 3, rx + 3, 13, R["steel"][5])  # rotor blade
        c.px(rx, 13, R["glass"][6])  # rotor hub LED
    # Boom arms connecting rotors to central fuselage
    c.hline(17, 31, 13, R["steel"][4])
    # Central white-and-slate surveillance fuselage + cyan optical gimbal nose
    c.poly([(20, 12), (22, 8), (26, 8), (28, 12), (26, 16), (22, 16)], R["coolwhite"][4])
    c.hline(22, 26, 8, R["white"][6])
    c.rect(23, 15, 25, 17, R["kuro"][2])
    c.px(24, 16, R["glass"][6])  # camera lens
    c.px(24, 9, R["red"][4])  # anti-collision strobe

    c.auto_outline(ink)
    return c


# 3. hg-w02-rof-dom (3x3 = 48x48, A): White geodesic rooftop radar radome mounted on steel base
def make_rof_dom() -> Canvas:
    c = Canvas(3, 3)
    ink = R["ink"][0]
    c.ellipse(24, 40, 17, 5, R["asphalt"][0])

    # Octagonal Steel Equipment Plinth Base (y=29..41, x=10..38)
    c.poly([(10, 33), (15, 29), (33, 29), (38, 33)], R["steel"][5])
    c.rect(10, 33, 38, 40, R["steel"][3])
    c.hline(10, 38, 33, R["steel"][5])
    c.hline(10, 38, 40, R["steel"][1])
    # Access hatch, hazard badge & cyan/green telemetry LEDs on plinth front
    c.rect(19, 34, 26, 39, R["steel"][2])
    c.px(25, 36, R["steel"][6])
    c.rect(13, 35, 15, 37, R["orange"][4])
    c.px(30, 35, R["green"][5])
    c.px(32, 35, R["glass"][6])

    # White Spherical Geodesic Radome (center=(24, 21), rx=13, ry=12, clipped at y=32)
    cx, cy, rx, ry = 24, 21, 13.0, 12.0
    for y in range(9, 33):
        for x in range(10, 39):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                # Top-left spherical lighting!
                d_light = (nx + 0.45) ** 2 + (ny + 0.45) ** 2
                if d_light < 0.22:
                    col = R["white"][6]
                elif d_light < 0.75:
                    col = R["white"][5]
                elif d_light < 1.55:
                    col = R["white"][4]
                elif d_light < 2.35:
                    col = R["white"][3]
                else:
                    col = R["white"][2]
                c.px(x, y, col)

    # Crisp Geodesic Triangle Seam Lattice across Radome
    lat_col = R["coolwhite"][2]
    for ly in (15, 21, 27):
        for x in range(11, 38):
            if c.buf[ly, x, 3] == 255:
                c.px(x, ly, lat_col)
    for x0, y0, x1, y1 in [
        (24, 9, 15, 31), (24, 9, 33, 31), (16, 14, 31, 31), (32, 14, 17, 31),
    ]:
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        steps = max(dx, dy, 1)
        for s in range(steps + 1):
            px_x = int(round(x0 + (x1 - x0) * s / steps))
            py_y = int(round(y0 + (y1 - y0) * s / steps))
            if 9 <= py_y <= 31 and c.buf[py_y, px_x, 3] == 255:
                c.px(px_x, py_y, lat_col)

    # Base collar ring & top lightning arrestor rod
    c.hline(12, 36, 32, R["steel"][4])
    c.vline(24, 5, 9, R["steel"][5])
    c.px(24, 5, R["red"][4])

    c.auto_outline(ink)
    return c


# 4. hg-w02-rof-wnd (2x4 = 32x64, A): Metal aviation mast flying orange-and-white striped windsock
def make_rof_wnd() -> Canvas:
    c = Canvas(2, 4)
    ink = R["ink"][0]
    c.ellipse(12, 58, 9, 4, R["asphalt"][0])

    # Bolted Steel Roof Anchor Plate & Diagonal Guy Struts (x=6..18, y=50..59)
    c.poly([(6, 58), (8, 54), (16, 54), (18, 58)], R["steel"][4])
    c.hline(6, 18, 59, R["steel"][2])
    c.line(11, 47, 7, 57, R["steel"][3])
    c.line(12, 47, 16, 57, R["steel"][2])

    # Tall Galvanized Aviation Mast (x=11..12, y=8..57)
    c.vline(11, 8, 57, R["steel"][6])
    c.vline(12, 8, 57, R["steel"][3])
    # Red aviation obstruction beacon at apex
    c.rect(11, 5, 12, 7, R["red"][4])
    c.px(11, 5, R["white"][6])

    # Swivel bracket & hoop at y=13..19
    c.hline(13, 15, 16, R["steel"][5])
    c.vline(15, 13, 19, R["steel"][5])

    # Inflated Tapered 5-Band Orange-and-White Aviation Windsock flying right (x=16..29, y=13..20)
    # 5 alternating bands (orange, white, orange, white, orange) tapering gently downward-right
    bands = [
        (16, 18, 13, 19, R["orange"][4], R["orange"][5]),
        (19, 21, 14, 19, R["white"][4], R["white"][6]),
        (22, 24, 14, 19, R["orange"][4], R["orange"][5]),
        (25, 26, 15, 19, R["white"][4], R["white"][6]),
        (27, 29, 16, 19, R["orange"][3], R["orange"][5]),
    ]
    for x0, x1, y0, y1, body_col, hi_col in bands:
        c.rect(x0, y0, x1, y1, body_col)
        c.hline(x0, x1, y0, hi_col)  # sunlit top fabric ridge

    c.auto_outline(ink)
    return c


# 5. hg-w02-rof-ac (4x3 = 64x48, A): Boxy industrial rooftop HVAC chiller unit with twin fan grilles
def make_rof_ac() -> Canvas:
    c = Canvas(4, 3)
    ink = R["ink"][0]
    c.rect(5, 39, 59, 43, R["asphalt"][0])

    # Vibration-damping steel I-beam skid rails at base
    c.rect(6, 38, 56, 41, R["steel"][2])
    for fx in (10, 26, 40, 53):
        c.rect(fx, 39, fx + 2, 41, R["kuro"][2])

    # 3/4 Top Deck Plane with TWIN Circular Exhaust Fan Shrouds! (y=8..20, x=8..57)
    c.poly([(8, 20), (14, 8), (57, 8), (53, 20)], R["coolwhite"][4])
    c.hline(14, 57, 8, R["white"][6])

    # Twin Circular Fan Wells on Top Face (left center=23,14; right center=41,14)
    for fcx in (23, 41):
        c.ellipse(fcx, 14, 7, 4, R["steel"][4])
        c.ellipse(fcx, 14, 5.5, 3, R["kuro"][1])
        # Fan blades + wire safety cross-grille
        c.line(fcx - 4, 14, fcx + 4, 14, R["steel"][4])
        c.line(fcx, 11, fcx, 17, R["steel"][4])
        c.line(fcx - 3, 12, fcx + 3, 16, R["steel"][3])
        c.px(fcx, 14, R["steel"][6])

    # Front Industrial Chiller Housing Wall (x=8..53, y=20..38)
    c.rect(8, 20, 53, 38, R["coolwhite"][3])
    c.hline(8, 53, 20, R["white"][5])
    # Right 3/4 side wall
    c.poly([(53, 20), (57, 8), (57, 29), (53, 38)], R["coolwhite"][1])

    # Twin dark condenser louver grille bays + central electrical control cabinet
    for gx in (11, 25):
        c.rect(gx, 23, gx + 11, 35, R["steel"][2])
        for ly in range(24, 35, 2):
            c.hline(gx + 1, gx + 10, ly, R["kuro"][1])
    # Electrical Control Box on right-front (x=40..50, y=23..35)
    c.rect(40, 23, 50, 35, R["steel"][4])
    c.frame(40, 23, 50, 35, R["steel"][2])
    c.rect(42, 25, 45, 27, R["orange"][4])  # high-voltage warning decal
    c.px(47, 25, R["green"][5])
    c.px(48, 25, R["glass"][6])
    c.rect(48, 29, 49, 32, R["kuro"][2])  # disconnect switch

    # Insulated coolant manifold pipes exiting left side into roof deck
    c.rect(5, 26, 8, 27, R["steel"][5])
    c.rect(5, 27, 6, 39, R["steel"][4])
    c.px(6, 25, R["red"][4])  # valve wheel

    c.auto_outline(ink)
    return c


# 6. hg-w02-rof-snp (3x2 = 48x32, B): Tactical overwatch crate with spotting scope on mini-tripod
def make_rof_snp() -> Canvas:
    c = Canvas(3, 2)
    ink = R["ink"][0]
    c.rect(6, 24, 42, 28, R["asphalt"][0])

    # Rugged Tactical Overwatch Pelican Crate (x=7..33, y=13..26)
    # 3/4 Top Lid Plane with molded ribs
    c.poly([(7, 17), (11, 13), (33, 13), (31, 17)], R["navy"][3])
    c.hline(11, 33, 13, R["navy"][4])
    for rx in (14, 19, 24, 29):
        c.line(rx, 14, rx - 1, 16, R["navy"][2])
    # Front Crate Elevation with silver latches & Hunter emblem
    c.rect(7, 17, 31, 25, R["kuro"][2])
    c.hline(7, 31, 17, R["steel"][4])
    for lx in (11, 27):
        c.rect(lx, 18, lx + 1, 20, R["steel"][5])
    c.rect(18, 20, 21, 22, R["glass"][5])
    # Right 3/4 crate end
    c.poly([(31, 17), (33, 13), (33, 22), (31, 25)], R["kuro"][1])

    # Secondary laser-telemetry battery pack resting on right of crate (x=35..41, y=18..25)
    c.rect(35, 19, 41, 25, R["steel"][3])
    c.hline(35, 41, 18, R["steel"][5])
    c.px(37, 21, R["glass"][6])
    c.px(39, 21, R["green"][5])

    # Spotting Scope on Mini-Tripod perched atop Overwatch Crate! (x=14..27, y=5..15)
    # Mini-tripod legs standing on crate lid
    c.line(20, 10, 16, 15, R["steel"][4])
    c.line(20, 10, 24, 15, R["steel"][4])
    c.vline(20, 10, 15, R["steel"][5])
    # Matte-black angled spotting scope barrel aimed left-forward
    c.rect(13, 7, 25, 9, R["kuro"][3])
    c.hline(14, 24, 7, R["kuro"][5])
    # Flared objective bell on left with glowing cyan anti-reflective coated lens!
    c.rect(12, 6, 14, 10, R["kuro"][2])
    c.vline(12, 7, 9, R["glass"][6])
    c.px(12, 7, R["white"][6])
    # Angled eyepiece on right
    c.line(25, 7, 27, 5, R["kuro"][4])
    c.px(27, 5, R["glass"][4])

    c.auto_outline(ink)
    return c


# 7. hg-w02-rof-dor (3x3 = 48x48, A): Concrete rooftop stairwell bulkhead with heavy steel exit door
def make_rof_dor() -> Canvas:
    c = Canvas(3, 3)
    ink = R["ink"][0]
    c.rect(6, 40, 42, 44, R["asphalt"][0])

    # Concrete threshold step in front of exit door
    c.poly([(13, 41), (15, 39), (30, 39), (29, 41)], R["concrete"][4])
    c.hline(13, 29, 42, R["concrete"][2])

    # 3/4 Waterproofed Sloped Rooftop Slab of Stairwell Penthouse (y=5..14, x=7..41)
    c.poly([(7, 14), (13, 6), (41, 6), (36, 14)], R["rooftile"][4])
    c.hline(13, 41, 6, R["concrete"][6])
    # Metal flashing trim & rooftop coping overhang
    c.rect(7, 14, 36, 15, R["steel"][5])

    # Front Concrete Bulkhead Wall (x=8..35, y=15..40) & Right 3/4 Depth Wall (x=35..40)
    c.rect(8, 15, 35, 40, R["concrete"][4])
    c.vline(8, 15, 40, R["concrete"][5])
    c.poly([(35, 15), (40, 7), (40, 33), (35, 40)], R["concrete"][2])
    # Small louvered stairwell vent on right side wall
    c.rect(37, 16, 38, 20, R["steel"][2])

    # Glowing Green Emergency EXIT Sign above doorway (x=19..25, y=17..19)
    c.rect(19, 17, 25, 19, R["kuro"][2])
    c.hline(20, 24, 18, R["green"][5])
    c.px(22, 18, R["white"][6])

    # Heavy Brushed-Steel Rooftop Exit Door recessed in concrete frame (x=16..28, y=21..39)
    c.frame(15, 20, 29, 39, R["concrete"][2])
    c.rect(16, 21, 28, 39, R["steel"][3])
    c.vline(16, 21, 39, R["steel"][5])
    # Wire-reinforced glass vision window in upper door
    c.rect(20, 24, 24, 29, R["glass"][3])
    c.px(21, 25, R["glass"][6])
    # Horizontal panic push-bar / lever handle & yellow caution stripe at kickplate
    c.hline(18, 26, 32, R["steel"][6])
    c.hline(17, 27, 38, R["orange"][4])

    c.auto_outline(ink)
    return c


# 8. hg-w02-rof-lgt (3x3 = 48x48, A): Bank of four high-powered stadium floodlights on steel truss
def make_rof_lgt() -> Canvas:
    c = Canvas(3, 3)
    ink = R["ink"][0]
    c.rect(7, 39, 41, 43, R["asphalt"][0])

    # Heavy Rooftop Steel Skid Base & Concrete Ballast Weights (y=35..41)
    c.poly([(8, 39), (12, 34), (38, 34), (40, 39)], R["steel"][3])
    c.rect(8, 39, 40, 41, R["steel"][2])
    # Ballast blocks
    c.rect(11, 35, 17, 38, R["concrete"][3])
    c.hline(11, 17, 35, R["orange"][4])
    c.rect(31, 35, 37, 38, R["concrete"][3])
    c.hline(31, 37, 35, R["orange"][4])

    # Twin Lattice Steel Truss Uprights & Diagonal Cross-Bracing (y=22..38)
    for ux in (15, 32):
        c.rect(ux, 21, ux + 1, 38, R["steel"][4])
        c.vline(ux, 21, 38, R["steel"][6])
    c.line(16, 24, 32, 36, R["steel"][3])
    c.line(32, 24, 16, 36, R["steel"][3])
    # Weatherproof junction box on truss
    c.rect(22, 29, 26, 33, R["navy"][2])
    c.px(24, 30, R["green"][5])

    # 2x2 Bank of Four High-Powered LED Stadium Floodlights! (y=6..23, x=10..38)
    c.frame(10, 6, 38, 23, R["steel"][4])
    c.hline(10, 38, 14, R["steel"][4])
    c.vline(24, 6, 23, R["steel"][4])

    for ly in (7, 15):
        for lx in (11, 25):
            # Dark cooling heatsink housing rim (3/4 top edge visible)
            c.rect(lx, ly, lx + 11, ly + 6, R["kuro"][2])
            c.hline(lx, lx + 11, ly, R["steel"][5])
            # Intensely bright LED reflector array!
            c.rect(lx + 1, ly + 1, lx + 10, ly + 5, R["glass"][6])
            c.rect(lx + 2, ly + 2, lx + 9, ly + 4, R["white"][6])

    c.auto_outline(ink)
    return c


# 9. hg-w02-rof-ral (4x2 = 64x32, B): Clean galvanized rooftop safety railing segment with hazard kickplate
def make_rof_ral() -> Canvas:
    c = Canvas(4, 2)
    ink = R["ink"][0]

    # 4 Bolted Steel Base Flanges in 3/4 perspective (no thick drop wall)
    post_xs = (7, 23, 40, 56)
    for px_x in post_xs:
        c.rect(px_x - 2, 24, px_x + 3, 26, R["steel"][3])
        c.hline(px_x - 2, px_x + 3, 24, R["steel"][5])

    # Yellow-and-Black Hazard Toe-Kickplate along bottom of railing (y=20..23, x=7..57)
    c.rect(7, 20, 57, 23, R["orange"][4])
    c.hline(7, 57, 20, R["orange"][5])
    for hx in range(9, 56, 4):
        c.line(hx, 23, hx + 2, 21, R["kuro"][1])
        c.line(hx + 1, 23, hx + 2, 22, R["kuro"][1])

    # Mid Safety Rail (y=14..15) & Top Brushed Galvanized Handrail (y=7..9)
    c.hline(6, 58, 14, R["steel"][5])
    c.hline(6, 58, 15, R["steel"][3])

    c.hline(5, 59, 7, R["white"][6])
    c.hline(5, 59, 8, R["steel"][5])
    c.hline(5, 59, 9, R["steel"][3])

    # 4 Vertical Galvanized Stanchion Posts overlapping kickplate & mid-rail cleanly
    for px_x in post_xs:
        c.vline(px_x, 8, 25, R["steel"][6])
        c.vline(px_x + 1, 8, 25, R["steel"][3])

    c.auto_outline(ink)
    return c


# 10. hg-w02-rof-hmk (4x3 = 64x48, D, decal=True): Flat painted yellow-and-white rooftop helipad H circle decal
def make_rof_hmk() -> Canvas:
    c = Canvas(4, 3)
    # Walkable flat painted rooftop helipad 'H' circle decal — NO vertical wall, NO drop shadow!
    cx, cy = 31.5, 23.5
    rx_pad, ry_pad = 27.0, 18.5

    # Flat rooftop tarmac pad disc
    c.ellipse(cx, cy, rx_pad, ry_pad, R["tarmac"][2])
    for y in range(4, 44):
        for x in range(4, 60):
            if c.buf[y, x, 3] == 255 and (x * 11 + y * 7) % 17 == 0:
                c.px(x, y, R["tarmac"][1])

    # Outer Dashed Yellow TLOF Ring + Inner Solid White Aiming Circle (3/4 foreshortened ellipse!)
    for y in range(4, 44):
        for x in range(4, 60):
            d = ((x - cx) / 24.5) ** 2 + ((y - cy) / 16.5) ** 2
            if 0.84 <= d <= 1.02:
                # 12 dashed sectors around perimeter
                ang = int((np.arctan2(y - cy, x - cx) + np.pi) * 6.0 / np.pi)
                if ang % 2 == 0:
                    c.px(x, y, R["orange"][5])
            d_in = ((x - cx) / 19.5) ** 2 + ((y - cy) / 13.0) ** 2
            if 0.84 <= d_in <= 1.02:
                c.px(x, y, R["white"][5])

    # Crisp Bold Helipad 'H' Painted in Center (white with thin yellow border accent)
    # Left upright of H (x=23..26, y=16..31)
    c.rect(23, 16, 26, 31, R["white"][6])
    # Right upright of H (x=37..40, y=16..31)
    c.rect(37, 16, 40, 31, R["white"][6])
    # Crossbar of H (x=27..36, y=22..25)
    c.rect(27, 22, 36, 25, R["white"][6])
    # Yellow aviation alignment chevrons top & bottom inside circle
    c.hline(30, 33, 13, R["orange"][4])
    c.hline(30, 33, 34, R["orange"][4])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w02-rof-bcn", 2, 2, "formClass C", make_rof_bcn),
    ("hg-w02-rof-drn", 3, 2, "formClass B", make_rof_drn),
    ("hg-w02-rof-dom", 3, 3, "formClass A", make_rof_dom),
    ("hg-w02-rof-wnd", 2, 4, "formClass A", make_rof_wnd),
    ("hg-w02-rof-ac", 4, 3, "formClass A", make_rof_ac),
    ("hg-w02-rof-snp", 3, 2, "formClass B", make_rof_snp),
    ("hg-w02-rof-dor", 3, 3, "formClass A", make_rof_dor),
    ("hg-w02-rof-lgt", 3, 3, "formClass A", make_rof_lgt),
    ("hg-w02-rof-ral", 4, 2, "formClass B", make_rof_ral),
    ("hg-w02-rof-hmk", 4, 3, "formClass D (decal)", make_rof_hmk),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 320, 330
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG02 Gate Control & Urban Raid - Batch hg02_b07 Rooftop Helipad & Drone Overwatch (4x QA + 1x | hunter-gate.json)",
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
