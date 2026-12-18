#!/usr/bin/env python3
"""1-Pass pixel-art generator for SF04 batch sf04_b05.

Slug: sf04_cryo_reactor_xenolab_fleet / Batch: sf04_b05
Title: 우주항구 격납고 전투기·셔틀 정비대·연료펌프·화물리프트 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left daylight)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "hunter-gate.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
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
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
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

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA | None) -> None:
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w04-hng-fgt (5x3 = 80x48, formClass C)
# Sleek angular white-and-cobalt sci-fi space interceptor starfighter parked on landing struts with glowing cockpit.
# ---------------------------------------------------------------------------
def make_hng_fgt() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    blu = R["blue"]
    org = R["orange"]
    red = R["red"]
    grn = R["green"]
    asp = R["asphalt"]

    # Deployed Rear & Nose Hydraulic Landing Struts + Deck Skids (y=32..42)
    for lx in (21, 56):
        c.rect(lx, 31, lx + 2, 40, stl[4])
        c.rect(lx - 2, 40, lx + 4, 42, kur[2])
        c.hline(lx - 1, lx + 3, 40, ibu[6])

    # Far Folded/Swept Dorsal Wing (3/4 upper plane, x=15..44, y=4..16)
    c.poly([(16, 15), (23, 5), (37, 5), (44, 15)], cwh[4])
    c.poly([(24, 6), (34, 6), (39, 13), (21, 13)], blu[3])  # cobalt squadron panel
    c.hline(23, 37, 5, whi[6])

    # Rear Twin Ion-Thruster Engine Nacelles (x=4..18, y=14..31)
    c.rect(5, 15, 15, 21, kur[3])
    c.hline(6, 15, 15, stl[5])
    c.rect(5, 23, 16, 30, kur[2])
    c.hline(6, 16, 23, stl[4])

    # Sleek Angular White-and-Cobalt Interceptor Fuselage (3/4 dorsal spine + side chine, x=11..75, y=14..32)
    # 3/4 Sunlit Dorsal Spine Plane (y=14..23)
    c.poly([(11, 15), (50, 15), (75, 22), (75, 24), (48, 24), (11, 23)], whi[5])
    # Cobalt-Blue Squadron Livery Stripe along fuselage shoulder
    c.poly([(14, 18), (52, 18), (70, 22), (52, 21), (14, 21)], blu[3])
    c.hline(16, 48, 19, blu[4])
    # Front/Side Lower Chined Hull Elevation (y=23..31)
    c.poly([(12, 23), (50, 23), (75, 24), (66, 29), (46, 31), (12, 30)], cwh[3])
    c.hline(14, 52, 24, whi[6])   # crisp fuselage chine highlight
    # Nose laser cannon barrels (x=72..77, y=24..26)
    c.hline(73, 77, 25, stl[5])

    # Angular Armored Cockpit Canopy Frame (x=36..57, y=13..22)
    c.poly([(36, 18), (42, 13), (52, 14), (57, 20), (49, 22), (37, 21)], gls[2])

    # Near Folded/Swept Wing overhanging lower-front (3/4 top surface + front edge, x=15..47, y=26..38)
    c.poly([(16, 26), (44, 27), (38, 37), (20, 37)], cwh[4])
    c.poly([(20, 28), (39, 29), (35, 35), (22, 35)], blu[3])
    c.hline(18, 42, 27, whi[6])   # wing-fold hinge highlight
    c.hline(20, 38, 37, whi[6])   # crisp front wing leading/tip edge
    c.hline(20, 38, 38, stl[3])
    # Under-wing pulse missile pylon tip peeking out (x=37..43, y=35..36)
    c.hline(38, 43, 35, cwh[5])
    c.px(43, 35, red[4])

    c.outline_silhouette(ink)
    c.shadow_ellipse(40.0, 43.0, 31.0, 3.2, asp[0])

    # Post-outline Glowing Cyan Cockpit Canopy, HUD, Thruster Nozzles & Wingtip Nav Strobes!
    c.poly([(38, 18), (43, 14), (51, 15), (55, 19), (48, 21), (39, 20)], gls[4])
    c.hline(43, 50, 15, whi[6])
    c.hline(41, 52, 17, gls[6])
    c.px(49, 18, org[5])          # pilot holographic HUD reticle glint
    # Mullion arch across canopy
    c.line(46, 14, 45, 21, stl[4])

    # Twin rear ion thruster idle glow & wingtip nav lights
    c.vline(5, 17, 19, gls[6])
    c.vline(5, 25, 28, gls[6])
    c.px(5, 18, whi[6])
    c.px(5, 26, whi[6])
    c.px(24, 5, grn[5])           # starboard green nav strobe
    c.px(21, 37, red[4])          # port red nav strobe
    c.px(63, 25, org[5])          # nose rescue stencil mark
    return c


# ---------------------------------------------------------------------------
# 2. sf-w04-hng-lif (3x2 = 48x32, formClass B)
# Compact industrial yellow-and-slate sci-fi hangar cargo loader mech-forklift carrying an alloy crate.
# ---------------------------------------------------------------------------
def make_hng_lif() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    org = R["orange"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Compact 3/4 Industrial Yellow-and-Slate Hangar Forklift (x=3..28, y=5..28)
    # 3/4 Roll-Cage Roof & Rear Engine Counterweight Hood
    c.rect(7, 6, 23, 9, kur[3])
    c.hline(8, 22, 6, ibu[6])
    # Roll-cage pillars & dark operator cockpit interior (y=9..17)
    c.rect(8, 9, 22, 17, kur[1])
    c.vline(8, 9, 17, kur[3])
    c.vline(22, 9, 17, stl[4])
    c.rect(11, 12, 15, 16, stl[3])    # operator seat
    c.line(18, 15, 20, 12, ibu[6])    # steering column

    # Yellow-Amber Armored Lower Body & Counterweight (x=3..26, y=15..25)
    c.chamfer_rect(3, 15, 26, 25, 1, org[4])
    c.rect(4, 15, 10, 18, org[5])     # 3/4 rear engine hood top
    c.hline(4, 25, 18, cha[7])        # crisp top-front fender edge
    # Diagonal charcoal hazard stripes on rear counterweight
    for hx in (5, 8, 11):
        c.line(hx, 20, hx - 1, 23, kur[1])

    # Front & Rear Heavy Industrial Tread Wheels (x=5..11 & x=19..25, y=22..28)
    for wx in (5, 19):
        c.chamfer_rect(wx, 22, wx + 6, 28, 1, kur[1])
        c.rect(wx + 2, 24, wx + 4, 26, stl[4])
        c.px(wx + 2, 24, whi[5])

    # Vertical Hydraulic Mast (x=27..29, y=4..25) & Steel Fork Tines (x=29..44, y=21..22)
    c.rect(27, 4, 29, 25, stl[3])
    c.vline(27, 4, 25, ibu[6])
    c.rect(29, 21, 44, 22, stl[4])
    c.hline(30, 44, 21, whi[5])

    # Raised 3/4 Brushed-Alloy Cargo Crate resting on forks (x=31..44, y=10..20)
    c.poly([(32, 10), (43, 10), (44, 13), (31, 13)], cwh[4])
    c.hline(32, 43, 10, whi[5])
    c.rect(31, 14, 44, 20, stl[3])
    c.hline(31, 44, 14, whi[6])
    c.vline(35, 15, 19, kur[2])
    c.vline(40, 15, 19, kur[2])

    c.outline_silhouette(ink)
    c.shadow_under(4, 43, 29, 30, asp[0])

    # Post-outline amber roof beacon, forklift headlight & cyan smart-crate tag!
    c.rect(10, 4, 12, 5, org[5])
    c.px(11, 4, whi[6])
    c.px(25, 19, whi[6])              # front LED work-lamp
    c.hline(36, 39, 16, gls[6])       # glowing cyan cargo RFID label
    return c


# ---------------------------------------------------------------------------
# 3. sf-w04-hng-fue (2x3 = 32x48, formClass B)
# Tall armored orange-and-gray starship thruster refueling pump station with coiled braided fuel hose.
# ---------------------------------------------------------------------------
def make_hng_fue() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    grn = R["green"]
    org = R["orange"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Bolted 3/4 Steel Fuel Island Plinth (x=4..26, y=39..44)
    c.chamfer_rect(4, 39, 26, 44, 1, kur[2])
    c.hline(5, 25, 39, ibu[5])
    for hx in range(6, 24, 4):
        c.rect(hx, 42, hx + 1, 43, org[4])

    # Tall 3/4 Armored Orange-and-Slate Thruster Fuel Pump Body (x=5..22, y=5..39)
    # 5px deep 3/4 Top Manifold Cap (y=5..9)
    c.poly([(7, 5), (20, 5), (22, 9), (5, 9)], org[4])
    c.hline(7, 20, 5, org[5])
    c.hline(5, 22, 9, cha[7])
    c.rect(12, 3, 15, 5, stl[4])      # top pressure vent & beacon mount

    # Front pump housing: safety-orange upper cowling + slate-steel lower service bay
    c.rect(5, 10, 22, 26, org[3])
    c.vline(5, 10, 26, org[5])
    c.vline(6, 10, 26, org[4])
    c.rect(5, 27, 22, 38, stl[3])
    c.hline(5, 22, 27, ibu[6])
    for ly in (30, 32, 34, 36):
        c.hline(8, 19, ly, kur[2])

    # Recessed digital fuel meter bezel (x=8..19, y=12..19) & keypad (y=21..24)
    c.rect(8, 12, 19, 19, kur[1])
    c.rect(8, 21, 15, 24, kur[2])

    # Side Bracket & Coiled Braided Steel Thruster Fuel Hose on right (x=22..28, y=15..36)
    c.rect(22, 16, 24, 20, stl[4])
    c.ellipse_ring(25.0, 27.0, 3.0, 7.5, kur[2], 48)
    c.ellipse_ring(25.0, 27.0, 2.4, 6.5, stl[4], 48)
    c.vline(27, 22, 32, ibu[6])       # braided metallic hose sheen
    # Magnetic refueling nozzle docked in holster (x=24..28, y=17..21)
    c.rect(24, 17, 28, 20, stl[5])
    c.hline(25, 28, 17, whi[6])

    c.outline_silhouette(ink)
    c.shadow_under(4, 28, 45, 46, asp[0])

    # Post-outline Digital Liter Readout, Top Beacon & Nozzle Lock LED!
    c.rect(12, 3, 15, 4, org[5])
    c.px(13, 3, whi[6])
    c.rect(9, 13, 18, 18, ink)
    c.hline(10, 16, 14, gls[6])       # glowing cyan liter counter
    c.hline(12, 17, 15, whi[6])
    c.hline(10, 15, 17, grn[5])       # emerald FLOW READY bar
    c.px(17, 22, org[5])
    c.px(26, 18, gls[6])              # magnetic nozzle status LED
    return c


# ---------------------------------------------------------------------------
# 4. sf-w04-hng-crn (4x3 = 64x48, formClass C)
# Yellow steel hangar overhead repair gantry frame hoisting a glowing blue starship thruster core.
# ---------------------------------------------------------------------------
def make_hng_crn() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    blu = R["blue"]
    org = R["orange"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Left & Right 3/4 Rolling Steel Outrigger Bases (x=3..13 & x=50..60, y=38..44)
    for bx0 in (3, 50):
        c.chamfer_rect(bx0, 38, bx0 + 10, 42, 1, kur[3])
        c.hline(bx0 + 1, bx0 + 9, 38, ibu[5])
        # Hazard blocks & twin locking caster wheels
        c.rect(bx0 + 2, 40, bx0 + 4, 41, org[4])
        c.rect(bx0 + 6, 40, bx0 + 8, 41, org[4])
        c.rect(bx0 + 1, 42, bx0 + 3, 44, kur[1])
        c.rect(bx0 + 7, 42, bx0 + 9, 44, kur[1])

    # Left & Right Vertical Industrial Yellow Steel Gantry Columns (x=6..10 & x=53..57, y=9..38)
    for gx in (6, 53):
        c.rect(gx, 9, gx + 4, 38, org[4])
        c.vline(gx, 9, 38, org[5])
        c.vline(gx + 2, 10, 37, kur[2])  # I-beam web recess
        c.vline(gx + 4, 9, 38, org[3])
    # Diagonal upper steel knee-braces
    c.line(11, 15, 16, 10, org[4])
    c.line(11, 16, 17, 10, org[3])
    c.line(52, 15, 47, 10, org[4])
    c.line(52, 16, 46, 10, org[3])

    # Heavy 3/4 Overhead Yellow-and-Slate Gantry Cross-Girder (x=4..59, y=3..10)
    c.poly([(6, 3), (57, 3), (59, 6), (4, 6)], org[5])
    c.hline(6, 57, 3, cha[7])
    c.rect(4, 7, 59, 10, org[4])
    c.hline(5, 58, 8, kur[2])
    # Center rolling hoist trolley winch & twin hoist chains (x=26..37, y=6..18)
    c.rect(26, 6, 37, 12, kur[2])
    c.hline(27, 36, 6, ibu[6])
    c.vline(28, 12, 18, stl[4])
    c.vline(35, 12, 18, stl[4])

    # Suspended Starship Ion-Thruster Engine Core in mid-air! (x=18..45, y=18..31)
    c.chamfer_rect(18, 18, 45, 31, 2, kur[3])
    # Left intake cowling & right flared thruster bell nozzle
    c.rect(18, 19, 22, 30, cwh[4])
    c.vline(18, 20, 29, whi[5])
    c.poly([(40, 19), (45, 17), (45, 32), (40, 30)], stl[4])
    c.hline(23, 39, 19, ibu[6])

    c.outline_silhouette(ink)
    c.shadow_under(3, 14, 45, 46, asp[0])
    c.shadow_under(50, 61, 45, 46, asp[0])
    # Subtle floor shadow directly beneath suspended engine core
    c.shadow_ellipse(31.5, 43.0, 11.0, 2.0, asp[0])

    # Post-outline Radiant Sapphire-Blue & Cyan Plasma Coils inside Suspended Thruster Core!
    for cx0 in (24, 29, 34):
        c.rect(cx0, 21, cx0 + 3, 28, blu[4])
        c.vline(cx0 + 1, 21, 28, gls[6])
        c.vline(cx0 + 2, 22, 27, whi[6])
    # Glowing cyan nozzle aperture & winch laser indicator
    c.vline(45, 20, 29, gls[6])
    c.px(31, 9, org[5])
    return c


# ---------------------------------------------------------------------------
# 5. sf-w04-hng-ctr (3x2 = 48x32, formClass B)
# Reinforced ribbed teal-and-gray interstellar shipping cargo container with amber corner bumpers.
# ---------------------------------------------------------------------------
def make_hng_ctr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    org = R["orange"]
    asp = R["asphalt"]

    # Chunky 3/4 Interstellar Ribbed Cargo Container (x=3..44, y=5..28)
    # 8px deep 3/4 Corrugated Roof Plane (y=5..12)
    c.poly([(5, 5), (42, 5), (44, 12), (3, 12)], tel[2])
    c.hline(5, 42, 5, tel[4])
    for rx in range(8, 41, 4):
        c.line(rx, 6, rx, 11, tel[3])
    c.hline(3, 44, 13, tel[5])   # crisp top-front container chine

    # Front Vertical Corrugated Teal-and-Steel Wall (y=14..28)
    c.rect(3, 14, 44, 27, tel[2])
    for rx in range(7, 42, 4):
        c.vline(rx, 15, 26, tel[1])
        c.vline(rx + 1, 15, 26, tel[3])
    # Reinforced steel waist frame & bottom forklift pockets (y=26..28)
    c.hline(3, 44, 27, kur[2])
    c.rect(11, 26, 16, 28, kur[1])
    c.rect(31, 26, 36, 28, kur[1])
    # Center vertical brushed-steel locking bars
    c.vline(22, 14, 26, ibu[6])
    c.vline(25, 14, 26, stl[4])

    # Heavy Amber-Orange Corner Bumper Castings (all 6 visible 3/4 corners!)
    for bx0, by0 in ((4, 5), (40, 5), (3, 11), (41, 11), (3, 24), (41, 24)):
        c.rect(bx0, by0, bx0 + 3, by0 + 3, org[4])
        c.px(bx0, by0, org[5])

    # Smart-Lock & Barcode Manifest Plate on right panel (x=29..39, y=16..22)
    c.rect(29, 16, 39, 22, kur[2])

    c.outline_silhouette(ink)
    c.shadow_under(4, 44, 29, 30, asp[0])

    # Post-outline Barcode Stencil & Glowing Green/Cyan Smart-Lock Seal!
    c.rect(33, 17, 38, 21, whi[5])
    for bx in (34, 36, 37):
        c.vline(bx, 18, 20, kur[1])
    c.px(30, 18, grn[5])
    c.px(30, 20, gls[6])
    return c


# ---------------------------------------------------------------------------
# 6. sf-w04-hng-tol (2x2 = 32x32, formClass B)
# Rolling crimson-and-steel spaceport mechanic tool chest topped with glowing plasma torch and parts.
# ---------------------------------------------------------------------------
def make_hng_tol() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    gls = R["glass"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]

    # Swivel caster wheels underneath chest (y=26..28)
    c.rect(5, 26, 8, 28, kur[2])
    c.rect(22, 26, 25, 28, kur[2])
    c.px(6, 27, stl[5])
    c.px(23, 27, stl[5])

    # Right tubular steel push-handle (x=26..28, y=12..19)
    c.rect(26, 12, 28, 13, stl[5])
    c.vline(28, 12, 19, ibu[6])
    c.rect(26, 18, 28, 19, stl[4])

    # Rolling Crimson-and-Steel Mechanic Tool Cabinet (x=4..26, y=7..25)
    # 6px deep 3/4 Dark Rubberized Top Worktray (y=7..12)
    c.chamfer_rect(4, 7, 26, 12, 1, stl[4])
    c.rect(5, 8, 25, 11, kur[2])
    c.hline(4, 26, 12, whi[5])

    # Front Crimson Drawer Bank (3 drawers with gleaming aluminum pull rails, y=13..25)
    c.rect(4, 13, 26, 25, red[2])
    c.vline(4, 13, 25, red[4])
    for dy in (14, 18, 22):
        c.rect(6, dy, 24, dy + 2, red[3])
        c.hline(7, 23, dy, ibu[7])   # brushed aluminum drawer handle

    # Tools on Top Worktray: Silver Spanner Wrench (left) + Plasma Welding Torch (right)
    c.line(7, 10, 12, 8, whi[5])
    c.px(7, 10, ibu[6])
    c.rect(16, 6, 21, 10, org[4])        # yellow-orange plasma torch body
    c.hline(21, 24, 8, stl[5])           # torch barrel nozzle

    c.outline_silhouette(ink)
    c.shadow_under(4, 27, 29, 30, asp[0])

    # Post-outline blazing cyan-white plasma pilot flame at torch tip!
    c.px(25, 8, whi[6])
    c.px(24, 7, gls[6])
    c.px(25, 7, gls[5])
    c.px(18, 8, gls[6])                  # torch charge gauge pip
    return c


# ---------------------------------------------------------------------------
# 7. sf-w04-hng-bcn (1x3 = 16x48, formClass A)
# Tapered black-and-yellow hangar landing guide beacon mast flashing bright amber top strobes.
# ---------------------------------------------------------------------------
def make_hng_bcn() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    grn = R["green"]
    org = R["orange"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Bolted 3/4 Octagonal Steel Deck Anchor Base (x=3..12, y=37..44)
    c.chamfer_rect(3, 37, 12, 44, 1, kur[2])
    c.rect(4, 37, 11, 39, stl[4])
    c.hline(5, 10, 37, ibu[6])
    c.hline(4, 11, 40, ibu[5])

    # Tapered Black-and-Yellow Chevron Runway Mast Shaft (x=5..10, y=14..37)
    for y in range(14, 37):
        x0 = 6 if y < 22 else 5
        x1 = 9 if y < 22 else 10
        stripe = ((y - 14) // 3) % 2 == 0
        c.hline(x0, x1, y, org[4] if stripe else kur[1])
        if stripe:
            c.px(x0, y, org[5])

    # Armored Top Strobe Cage Housing (x=4..11, y=4..14)
    c.rect(5, 4, 10, 5, stl[4])
    c.hline(6, 9, 4, ibu[6])
    c.rect(4, 6, 11, 13, org[3])
    c.hline(4, 11, 13, stl[4])

    c.outline_silhouette(ink)
    c.shadow_under(3, 13, 45, 46, asp[0])

    # Post-outline Blazing Bright Amber-White Runway Landing Strobe + Approach Clearance Pip!
    c.rect(5, 6, 10, 11, org[5])
    c.rect(6, 7, 9, 10, cha[7])
    c.rect(7, 8, 8, 9, whi[6])
    # Protective thin steel cage rib across strobe lens
    c.hline(5, 10, 9, org[4])
    c.px(7, 12, grn[5])
    c.px(8, 25, org[5])
    return c


# ---------------------------------------------------------------------------
# 8. sf-w04-hng-mch (3x3 = 48x48, formClass B)
# Yellow industrial sci-fi cargo power-loader exosuit docked upright inside a steel maintenance bay.
# ---------------------------------------------------------------------------
def make_hng_mch() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    gls = R["glass"]
    grn = R["green"]
    org = R["orange"]
    cha = R["cha"]
    asp = R["asphalt"]

    # 3/4 Steel Maintenance Bay Deck Platform & Rear Service Gantry (x=4..43, y=5..44)
    c.poly([(7, 36), (40, 36), (43, 41), (4, 41)], stl[3])
    c.rect(4, 41, 43, 44, kur[2])
    for hx in range(6, 42, 6):
        c.rect(hx, 42, hx + 2, 43, org[4])

    # Left & Right Rear Steel Maintenance Bay Stanchions + Overhead Umbilical Bar
    c.rect(6, 7, 9, 38, stl[3])
    c.vline(6, 7, 38, ibu[5])
    c.rect(38, 7, 41, 38, kur[3])
    c.rect(6, 5, 41, 8, stl[4])
    c.hline(7, 40, 5, ibu[6])

    # Docked Upright Yellow Industrial Bipedal Power-Loader Exosuit (x=10..37, y=8..40)
    # Heavy bipedal hydraulic legs & stomp feet (x=15..21 & x=26..32, y=26..40)
    for lx in (15, 26):
        c.rect(lx + 1, 26, lx + 5, 36, org[4])
        c.vline(lx + 1, 26, 36, org[5])
        c.vline(lx + 3, 27, 35, whi[5])      # chrome hydraulic shin piston
        c.chamfer_rect(lx, 36, lx + 6, 40, 1, kur[2])
        c.hline(lx + 1, lx + 5, 36, ibu[5])

    # Pelvis block & Open Roll-Cage Pilot Torso Cockpit (x=16..31, y=10..26)
    c.rect(17, 23, 30, 26, kur[3])
    c.rect(16, 10, 31, 13, org[5])           # yellow roll-cage canopy roof
    c.hline(17, 30, 10, cha[7])
    c.rect(17, 13, 30, 23, kur[1])           # dark open pilot cage
    c.vline(17, 13, 23, org[4])              # left roll-cage bar
    c.vline(30, 13, 23, org[3])              # right roll-cage bar
    c.rect(20, 15, 27, 21, stl[2])           # padded pilot harness seat
    c.vline(21, 15, 20, org[4])              # safety harness strap
    c.vline(26, 15, 20, org[4])

    # Twin Heavy Articulated Yellow Hydraulic Loader Arms & Steel Cargo Claws (x=10..16 & x=31..37)
    for ax0, is_l in ((10, True), (32, False)):
        c.rect(ax0, 12, ax0 + 5, 24, org[4] if is_l else org[3])
        if is_l:
            c.vline(ax0, 12, 24, org[5])
        c.rect(ax0, 24, ax0 + 5, 30, stl[4])  # twin pincer claw assembly
        c.vline(ax0 + 2, 26, 30, kur[1])      # open claw gap

    c.outline_silhouette(ink)
    c.shadow_under(4, 44, 45, 46, asp[0])

    # Post-outline Mech Roof Beacon, Pilot Cyan HUD & Bay Diagnostic Lights!
    c.rect(22, 8, 25, 9, org[5])
    c.px(23, 8, whi[6])
    c.hline(22, 25, 19, gls[6])              # pilot chest control HUD
    c.px(8, 13, grn[5])
    c.px(39, 13, gls[6])
    return c


# ---------------------------------------------------------------------------
# 9. sf-w04-hng-bar (3x2 = 48x32, formClass B)
# Heavy yellow-and-slate waist-high hangar safety blast barricade with amber warning strip.
# ---------------------------------------------------------------------------
def make_hng_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    org = R["orange"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Heavy Splayed Dark-Slate Stabilizer Feet (x=4..12 & x=35..43, y=24..28)
    c.chamfer_rect(4, 24, 12, 28, 1, kur[2])
    c.chamfer_rect(35, 24, 43, 28, 1, kur[2])

    # Waist-High 3/4 Armored Blast Barricade Wall (x=3..44, y=12..26)
    # 4px deep 3/4 Beveled Top Armor Cap (y=12..15)
    c.poly([(5, 12), (42, 12), (44, 15), (3, 15)], stl[4])
    c.hline(5, 42, 12, ibu[6])
    c.hline(3, 44, 15, ibu[7])

    # Front Heavy Blast Shield Face with Yellow-and-Charcoal Diagonal Chevron Stripes (y=16..25)
    c.rect(3, 16, 44, 25, kur[3])
    for y in range(18, 25):
        for x in range(5, 43):
            stripe = ((x + y) // 4) % 2 == 0
            c.px(x, y, org[4] if stripe else kur[1])
            if stripe and ((x + y) % 4 == 1):
                c.px(x, y, org[5])
    c.hline(3, 44, 25, kur[2])

    # Left & Right Holo-Projector Emitter Posts on top rail (x=7..9 & x=38..40, y=9..12)
    c.rect(7, 9, 9, 12, kur[2])
    c.rect(38, 9, 40, 12, kur[2])

    c.outline_silhouette(ink)
    c.shadow_under(4, 44, 29, 30, asp[0])

    # Post-outline Recessed Amber LED Strip + Projected Holographic Amber Stop-Line Ribbon!
    c.hline(6, 41, 16, org[5])
    c.hline(19, 28, 16, whi[6])

    # Crisp open-air holographic amber HALT / STOP line ribbon floating between emitter posts (y=6..8)
    c.hline(10, 37, 6, org[5])
    c.hline(10, 37, 8, org[5])
    for hx in range(11, 37, 3):
        c.px(hx, 7, whi[6])
    c.px(8, 9, whi[6])
    c.px(39, 9, whi[6])
    return c


# ---------------------------------------------------------------------------
# 10. sf-w04-hng-pad (4x3 = 64x48, formClass C, decal=True)
# Flat painted yellow-and-white circular sci-fi shuttle landing pad zone marking on steel deck.
# ---------------------------------------------------------------------------
def make_hng_pad() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    tar = R["tarmac"]
    lan = R["lane"]
    pav = R["pavement"]
    cwh = R["coolwhite"]
    org = R["orange"]
    gls = R["glass"]

    # Flat flush walkable hangar deck landing pad decal (NO vertical wall, NO cast shadow, NO dark box outline!)
    c.chamfer_rect(2, 3, 61, 44, 5, tar[1])
    c.chamfer_rect(3, 4, 60, 43, 4, tar[2])

    # Low-contrast steel deck plating grid seams & 4 corner tie-down lugs
    for sx in (16, 31, 47):
        c.vline(sx, 5, 42, tar[1])
    for sy in (16, 31):
        c.hline(4, 59, sy, tar[1])
    for cx0, cy0 in ((6, 7), (55, 7), (6, 38), (55, 38)):
        c.rect(cx0, cy0, cx0 + 2, cy0 + 2, pav[2])
        c.px(cx0 + 1, cy0 + 1, tar[0])

    # Painted Yellow-Amber Circular / Elliptical 3/4 Shuttle Touchdown Ring (cx=31.5, cy=23.5, rx=23.0, ry=16.5)
    for y in range(5, 43):
        for x in range(6, 58):
            dx = (x - 31.5) / 23.0
            dy = (y - 23.5) / 16.5
            d2 = dx * dx + dy * dy
            if 0.80 <= d2 <= 1.02:
                # Cardinal stencil breaks at N/S/E/W for crisp sci-fi tarmac look
                if 30 <= x <= 33 or 22 <= y <= 25:
                    continue
                c.px(x, y, org[4] if d2 > 0.90 else org[5])

    # Painted Cool-White Central 'H' Touchdown Stencil (x=23..40, y=14..33)
    # Left vertical bar, right vertical bar, and center crossbar in calm walkable coolwhite/pavement
    c.rect(23, 14, 26, 33, pav[5])
    c.vline(23, 14, 33, cwh[4])
    c.rect(37, 14, 40, 33, pav[5])
    c.vline(37, 14, 33, cwh[4])
    c.rect(27, 22, 36, 25, pav[5])
    c.hline(27, 36, 22, cwh[4])

    # Subtle recessed perimeter approach guidance lights at N/S/E/W breaks
    for lx, ly, lcol in ((31, 7, org[5]), (32, 7, org[5]), (31, 40, org[5]), (32, 40, org[5]), (9, 23, gls[5]), (54, 23, gls[5])):
        c.px(lx, ly, lcol)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w04-hng-fgt", 5, 3, "Class C", make_hng_fgt),
    ("sf-w04-hng-lif", 3, 2, "Class B", make_hng_lif),
    ("sf-w04-hng-fue", 2, 3, "Class B", make_hng_fue),
    ("sf-w04-hng-crn", 4, 3, "Class C", make_hng_crn),
    ("sf-w04-hng-ctr", 3, 2, "Class B", make_hng_ctr),
    ("sf-w04-hng-tol", 2, 2, "Class B", make_hng_tol),
    ("sf-w04-hng-bcn", 1, 3, "Class A", make_hng_bcn),
    ("sf-w04-hng-mch", 3, 3, "Class B", make_hng_mch),
    ("sf-w04-hng-bar", 3, 2, "Class B", make_hng_bar),
    ("sf-w04-hng-pad", 4, 3, "Class C (decal)", make_hng_pad),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite!")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 360, 360
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (14, 20, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF04 Cryo, Reactor, Xenolab & Fleet - Batch sf04_b05 Spaceport Fleet Hangar (4x QA + 1x | hunter-gate.json)",
        fill=(228, 238, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 32, 46, 255),
            outline=(58, 72, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 232
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 46, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 58, 74, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 82, 104, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 82, 104, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 114, 140, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 44, 58, 255), outline=(96, 114, 140, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(154, 170, 192, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("sf04_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
