#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF02 batch sf02_b01.

Slug: sf02_hangar_cargo_outpost / Batch: sf02_b01
Title: 우주선 격납고·셔틀·정비 크레인·급유기 (10)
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        cut: int,
        col: tuple[int, int, int, int],
    ) -> None:
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def poly(self, pts: list[tuple[int, int]], col: tuple[int, int, int, int]) -> None:
        """Scanline polygon fill + crisp integer edges, strictly no antialiasing."""
        if not pts:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            cy = y + 0.5
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= cy < y2) or (y2 <= cy < y1):
                    t = (cy - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.floor(xs[k] + 0.5))
                xb = int(math.ceil(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)
        for i in range(n):
            self.line(pts[i][0], pts[i][1], pts[(i + 1) % n][0], pts[(i + 1) % n][1], col)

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
# 1. sf-w02-hng-fighter (5x4 = 80x64, Class A)
# Sleek swept-wing white-and-cyan single-seat starfighter parked on landing struts.
# ---------------------------------------------------------------------------
def make_hng_fighter() -> Canvas:
    c = Canvas(5, 4)  # 80x64
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]
    tar = R["tarmac"]

    # Soft bottom-right hangar contact shadow under fuselage, wings, and struts
    c.ellipse(39.0, 55.5, 31.0, 5.2, asp[0])
    c.ellipse(27.0, 57.0, 14.0, 3.8, tar[0])
    c.ellipse(58.0, 56.5, 9.0, 3.0, asp[0])

    # --- Far (Starboard) Swept Delta Wing & Dorsal Tailfin (y=4..22) ---
    # Far swept wing extending up-left in foreshortened 3/4 view
    c.poly([(22, 7), (33, 7), (53, 19), (26, 19)], cwh[0])
    c.poly([(23, 8), (32, 8), (51, 18), (27, 18)], cwh[4])
    c.line(23, 8, 32, 8, whi[6])        # sunlit far wingtip edge
    c.line(32, 8, 51, 18, whi[5])       # sunlit far leading edge
    # Cyan squadron trim stripe on far wing
    c.poly([(26, 10), (31, 10), (43, 17), (37, 17)], tel[3])
    c.line(27, 10, 41, 17, tel[4])
    # Far wingtip laser lance protruding right
    c.hline(28, 39, 7, stl[3])
    c.hline(34, 41, 7, stl[5])
    c.px(42, 7, tel[5])

    # Far starboard landing gear strut peeking beneath hull (x=33..36, y=41..49)
    c.rect(34, 41, 35, 47, stl[2])
    c.rect(32, 47, 37, 49, kur[1])
    c.hline(33, 36, 48, kur[3])

    # --- Twin Vector Thruster Nacelles at Rear-Left (x=3..18, y=19..40) ---
    # Upper-rear nozzle
    c.chamfer_rect(4, 19, 16, 28, 2, kur[1])
    c.rect(6, 20, 15, 23, stl[4])
    c.hline(7, 15, 20, stl[6])
    c.rect(6, 24, 15, 27, stl[2])
    c.vline(4, 21, 26, blu[3])          # standby ion ring glow
    c.vline(5, 22, 25, tel[5])
    # Lower-front nozzle (closer in 3/4 depth)
    c.chamfer_rect(3, 28, 17, 39, 2, kur[1])
    c.rect(5, 29, 16, 33, stl[5])       # 3/4 top surface of lower thruster pod
    c.hline(6, 16, 30, stl[6])
    c.rect(5, 34, 16, 38, stl[2])       # front elevation of thruster pod
    for rx in range(7, 15, 2):
        c.vline(rx, 30, 37, kur[2])     # actuator petal ribs
    c.vline(3, 30, 37, blu[4])
    c.vline(4, 31, 36, gls[6])          # cool cyan standby core

    # --- Twin Cantilevered Vertical Tail Stabilizers (x=10..26, y=5..24) ---
    # Rear starboard fin
    c.poly([(13, 5), (20, 5), (26, 18), (16, 18)], cwh[0])
    c.poly([(14, 6), (19, 6), (25, 17), (17, 17)], whi[4])
    c.line(14, 6, 19, 6, whi[6])
    c.hline(15, 19, 9, tel[3])
    c.px(14, 5, red[4])                 # tail anti-collision beacon
    # Foreground port fin
    c.poly([(9, 9), (17, 9), (25, 24), (13, 24)], whi[0])
    c.poly([(10, 10), (16, 10), (24, 23), (14, 23)], whi[5])
    c.line(10, 10, 16, 10, whi[6])
    c.line(10, 11, 14, 23, whi[6])
    c.poly([(12, 13), (17, 13), (20, 19), (15, 19)], tel[4])
    c.px(10, 9, org[5])                 # amber strobe tip

    # --- Main Sleek Fuselage & Tapered Nosecone (x=14..77, y=18..43) ---
    # Outer material-colored dark-slate contour
    c.poly([
        (14, 21), (36, 18), (56, 20), (73, 26), (77, 30),
        (76, 34), (66, 38), (50, 41), (20, 41), (14, 38),
    ], whi[0])

    # 3/4 Sunlit Dorsal Hull Top Plane (y=19..30 -> ~45% visible top surface!)
    c.poly([
        (15, 22), (36, 19), (56, 21), (72, 27), (75, 30),
        (56, 30), (15, 30),
    ], whi[5])
    # Top-left bright dorsal spine highlight
    c.line(17, 21, 36, 19, whi[6])
    c.line(36, 20, 56, 22, whi[6])
    c.hline(20, 38, 22, whi[6])

    # Cyan energy trim & racing stripe along fuselage shoulder (y=29..31)
    c.hline(16, 69, 29, tel[4])
    c.hline(18, 66, 30, tel[3])
    c.hline(56, 73, 28, tel[4])
    c.hline(22, 37, 28, gls[5])

    # Front Elevation of Fuselage Side & Lower Chine (y=31..40)
    c.poly([
        (15, 31), (75, 31), (75, 33), (65, 37), (50, 40), (20, 40), (15, 37),
    ], cwh[3])
    c.hline(17, 62, 32, whi[4])
    c.hline(18, 52, 38, cwh[1])
    c.hline(20, 50, 39, stl[2])         # armored dark titanium belly keel

    # Nosecone titanium radome cap & twin chin laser barrels (x=68..78, y=27..36)
    c.poly([(70, 26), (77, 30), (76, 34), (69, 36)], stl[2])
    c.poly([(71, 27), (76, 30), (75, 32), (70, 33)], stl[4])
    c.line(71, 27, 76, 30, stl[6])
    c.px(73, 30, tel[5])                # nose optical targeter
    # Chin pulse cannon barrel
    c.hline(64, 73, 37, kur[2])
    c.hline(66, 74, 36, stl[5])

    # Armored Air Intake Cowling on Fuselage Side (x=28..40, y=25..34)
    c.rect(28, 25, 39, 34, stl[1])
    c.rect(29, 26, 38, 29, whi[6])      # intake 3/4 top hood
    c.rect(29, 30, 36, 33, cwh[3])      # intake side fairing
    c.rect(37, 27, 39, 33, kur[0])      # deep dark intake mouth facing right
    c.vline(38, 28, 32, tel[3])         # glowing intake de-icer vane

    # Panel seams & micro-rivets on fuselage
    for sx in (23, 45, 58, 65):
        c.vline(sx, 21, 36, cwh[2])

    # --- Tinted Wrap-Around Bubble Cockpit Canopy (x=39..60, y=16..28) ---
    c.poly([(39, 23), (44, 17), (54, 17), (61, 24), (58, 28), (41, 28)], gls[0])
    c.poly([(41, 23), (45, 18), (53, 18), (59, 24), (57, 27), (42, 27)], gls[2])
    # Pilot ejection-seat headrest & HUD glow visible inside glass
    c.rect(44, 20, 47, 25, kur[2])
    c.hline(44, 46, 20, org[4])         # helmet/seat top accent
    c.rect(53, 22, 55, 24, tel[4])      # glowing cyan HUD glass inside cockpit
    # Sunlit cyan-glass canopy reflection arc (top-left light!)
    c.hline(45, 53, 18, gls[5])
    c.hline(46, 51, 19, gls[6])
    c.line(42, 22, 45, 19, gls[5])
    # White armored canopy arch frame bow
    c.vline(51, 18, 27, whi[5])
    c.vline(52, 18, 27, cwh[2])
    c.hline(41, 58, 27, whi[5])

    # --- Deployed Tricycle Landing Gear Struts & Wheel Chocks (y=38..59) ---
    # 1) Nose landing strut (x=57..62, y=37..56)
    c.rect(58, 37, 60, 52, stl[1])
    c.vline(59, 38, 51, stl[5])         # chrome hydraulic oleo
    c.hline(58, 60, 44, stl[6])         # torque scissor link
    c.rect(56, 52, 62, 56, kur[1])      # nose wheel + landing skid
    c.rect(57, 53, 61, 55, kur[3])
    c.px(59, 54, stl[5])                # wheel hub
    # Yellow-amber hangar wheel chock in front of nose wheel
    c.rect(63, 54, 65, 56, org[2])
    c.hline(63, 65, 54, org[5])

    # 2) Main port landing strut under wing root (x=25..31, y=45..58)
    c.rect(26, 45, 29, 54, stl[1])
    c.vline(27, 46, 53, stl[5])
    c.vline(28, 46, 53, stl[3])
    c.rect(23, 54, 31, 58, kur[1])      # heavy twin-wheel pad
    c.rect(24, 55, 30, 57, kur[3])
    c.hline(25, 29, 55, stl[4])
    # Wheel chock behind main gear
    c.rect(20, 56, 22, 58, org[3])
    c.px(20, 56, org[5])

    # --- Foreground (Port) Swept Delta Wing (x=15..55, y=32..50) ---
    # Drawn over upper strut attachment so wing clearly overhangs the main landing gear!
    c.poly([(24, 32), (53, 33), (35, 48), (16, 48)], whi[0])
    # Broad 3/4 Top Wing Plane (y=33..45)
    c.poly([(25, 33), (51, 34), (35, 45), (17, 45)], whi[5])
    c.line(25, 33, 51, 34, whi[6])      # wing-root fairing highlight
    c.line(17, 45, 25, 33, whi[6])      # trailing edge top-left catchlight
    c.line(35, 45, 51, 34, whi[6])      # swept leading edge highlight
    # Bold cyan-and-blue interceptor chevron marking across wing top
    c.poly([(25, 36), (44, 36), (34, 43), (21, 43)], tel[3])
    c.poly([(27, 37), (41, 37), (34, 41), (24, 41)], tel[4])
    c.hline(28, 38, 37, gls[6])
    # Aileron & flap panel seams on top plane
    c.line(21, 44, 33, 44, cwh[2])
    c.line(31, 34, 24, 44, cwh[2])
    # Amber rescue/step stencil accent
    c.hline(41, 44, 35, org[4])

    # Crisp 3px Front Elevation Wing Thickness & Wingtip Cannon (y=46..48)
    c.hline(16, 35, 46, whi[6])         # upper lip bevel
    c.hline(16, 35, 47, cwh[3])         # vertical wing thickness face
    c.hline(17, 34, 48, stl[1])         # under-wing shadow edge
    c.line(35, 46, 52, 34, cwh[3])      # swept leading-edge thickness
    c.line(35, 47, 52, 35, stl[1])
    # Wingtip heavy pulse-laser cannon lance extending right (x=32..48, y=46..48)
    c.rect(15, 45, 18, 48, stl[2])      # wingtip pod rear fin
    c.px(16, 46, tel[5])                # wingtip nav light (cyan)
    c.hline(34, 47, 46, stl[5])
    c.hline(34, 46, 47, stl[2])
    c.px(48, 46, tel[5])                # muzzle energy tip

    return c


# ---------------------------------------------------------------------------
# 2. sf-w02-hng-loader (3x2 = 48x32, Class A)
# Compact industrial yellow-and-steel cargo forklift tug with magnetic forks.
# ---------------------------------------------------------------------------
def make_hng_loader() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    org = R["orange"]
    cha = R["cha"]
    aka = R["aka"]
    stl = R["steel"]
    kur = R["kuro"]
    tel = R["teal"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow under body and magnetic forks
    c.rect(4, 28, 33, 30, asp[0])
    c.rect(33, 26, 46, 28, asp[0])

    # --- Far Magnetic Fork (3/4 depth upper-right, x=32..45, y=18..21) ---
    c.rect(32, 18, 45, 21, stl[1])
    c.hline(33, 44, 19, stl[5])         # 3/4 top face of far fork blade
    c.hline(33, 44, 20, stl[3])
    c.px(37, 19, tel[4])                # magnetic lock pad
    c.px(42, 19, tel[5])

    # --- Overhead Steel Roll-Cage Canopy (ROPS) & Operator Cab (x=11..29, y=3..20) ---
    # Rear & front roll-cage pillars
    c.rect(12, 6, 14, 18, kur[1])
    c.vline(13, 7, 17, stl[4])
    c.rect(26, 6, 28, 18, kur[1])
    c.vline(27, 7, 17, stl[4])

    # 3/4 Top Roll-Cage Roof Guard (x=11..28, y=3..8 -> 6px deep 3/4 roof plane!)
    c.rect(11, 3, 28, 8, kur[1])
    c.rect(12, 4, 27, 7, stl[4])
    # Slatted sky-guard grille openings on top plane
    for gx in (15, 18, 21, 24):
        c.vline(gx, 5, 6, kur[2])
        c.vline(gx + 1, 5, 6, stl[5])
    c.hline(12, 27, 7, stl[6])          # crisp front roof lip
    c.hline(12, 27, 8, org[4])          # safety amber header trim

    # Blinking amber strobe beacon atop roll-cage (x=14..17, y=1..4)
    c.rect(14, 1, 17, 3, org[2])
    c.rect(15, 1, 16, 2, org[5])
    c.px(15, 1, aka[7])                 # bright beacon core

    # Operator cabin interior: padded dark seat & tilted steering column
    c.rect(15, 11, 19, 18, kur[1])
    c.rect(16, 12, 18, 17, kur[3])      # backrest
    c.hline(16, 20, 17, kur[4])         # seat cushion 3/4 top
    # Steering column & wheel + cyan dash display
    c.line(23, 12, 25, 17, stl[3])
    c.hline(21, 24, 12, kur[2])         # steering wheel rim
    c.px(25, 14, tel[5])                # glowing dash readout

    # --- Heavy Yellow-Amber Counterweight Body & Side Chassis (x=3..30, y=13..26) ---
    c.chamfer_rect(3, 13, 30, 26, 2, org[0])
    # Rear counterweight 3/4 top engine hood (x=4..15, y=14..18 -> 5px top surface!)
    c.rect(4, 14, 15, 18, org[4])
    c.hline(5, 14, 14, org[5])
    c.hline(4, 15, 18, aka[7])          # sunlit hood shoulder bevel
    # Engine cooling louvers on hood top
    for lx in (6, 8, 10, 12):
        c.hline(lx, lx, 16, cha[2])
    # Vertical exhaust stack behind cab (x=10..11, y=7..14)
    c.rect(10, 7, 11, 14, kur[1])
    c.vline(10, 8, 13, stl[4])

    # Lower side sill under cab (x=15..29, y=18..25)
    c.rect(15, 18, 29, 20, org[4])      # step sill 3/4 top ledge
    c.rect(4, 19, 29, 25, org[3])       # front/side painted armor elevation
    c.hline(5, 14, 19, org[4])
    c.hline(5, 28, 25, cha[2])
    # Black-and-amber diagonal hazard chevron strip on rear counterweight (x=5..13, y=21..23)
    c.rect(5, 21, 13, 23, kur[1])
    for hx in range(5, 13, 3):
        c.line(hx, 23, hx + 1, 21, org[5])
    # Recessed step pocket below door
    c.rect(18, 21, 22, 24, kur[1])
    c.hline(19, 21, 23, stl[4])

    # --- Vertical Hydraulic Lift Mast & Front Carriage (x=29..34, y=4..27) ---
    c.rect(30, 4, 33, 27, kur[0])
    c.vline(31, 5, 26, stl[5])          # sunlit heavy I-beam mast rail
    c.vline(32, 5, 26, stl[3])
    # Chrome hydraulic lift cylinder & lift chain
    c.vline(29, 9, 23, stl[6])
    for cy in range(6, 25, 3):
        c.hline(30, 33, cy, stl[2])
    # Work floodlight on mast
    c.rect(33, 9, 35, 11, stl[2])
    c.px(35, 10, gls[6])

    # --- Foreground Magnetic Fork Blade & Electromagnet Nodes (x=33..46, y=22..26) ---
    c.rect(33, 17, 35, 26, stl[2])      # fork backrest carriage plate
    c.vline(34, 18, 25, stl[5])
    c.rect(33, 22, 46, 26, kur[1])
    c.hline(34, 45, 23, stl[6])         # bright 3/4 top plane of near fork
    c.hline(34, 45, 24, stl[4])
    c.hline(34, 45, 25, stl[2])         # front thickness of near fork
    # Glowing cyan electromagnetic clamp nodes embedded in fork top
    for mx in (37, 41, 44):
        c.px(mx, 23, tel[5])
        c.px(mx + 1, 23, gls[6])

    # --- Rugged Heavy-Tread Industrial Wheels (Rear x=6..13, Front x=22..29, y=22..29) ---
    for wx0 in (6, 22):
        c.chamfer_rect(wx0, 22, wx0 + 7, 29, 2, kur[0])
        c.chamfer_rect(wx0 + 1, 23, wx0 + 6, 28, 1, kur[2])
        c.hline(wx0 + 2, wx0 + 5, 23, kur[4])   # tire tread top sheen
        # Heavy bolted yellow-amber wheel hubcap
        c.rect(wx0 + 2, 25, wx0 + 5, 27, org[4])
        c.px(wx0 + 2, 25, org[5])
        c.px(wx0 + 4, 26, kur[1])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w02-hng-fuel (3x2 = 48x32, Class A)
# Wheeled pressurized fuel tender cart with coiled heavy refueling hose and pressure gauge.
# ---------------------------------------------------------------------------
def make_hng_fuel() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    kur = R["kuro"]
    org = R["orange"]
    tel = R["teal"]
    gls = R["glass"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 28, 45, 30, asp[0])

    # --- Wheeled Steel Flatbed Trailer Chassis & Tow Bar (x=1..44, y=20..29) ---
    # Left tow hitch tongue & ring
    c.hline(1, 6, 23, stl[2])
    c.hline(2, 6, 22, stl[5])
    c.frame(1, 22, 3, 24, stl[4])
    c.px(2, 23, None)                   # open hitch eyelet!

    # Flatbed steel deck frame (x=5..44, y=20..25)
    c.rect(5, 20, 44, 25, kur[1])
    c.rect(6, 21, 43, 22, stl[4])       # 3/4 top deck rim
    c.hline(6, 43, 22, stl[5])
    c.rect(6, 23, 43, 24, stl[2])       # front chassis rail
    # Corner amber reflectors
    c.px(7, 23, org[5])
    c.px(42, 23, org[5])

    # Twin cradle saddle supports under tank (x=11..14 and x=26..29)
    for sx in (11, 26):
        c.rect(sx, 18, sx + 3, 22, stl[1])
        c.hline(sx + 1, sx + 2, 20, stl[4])

    # 4 Swivel Industrial Caster Wheels (far rear peek + front pair at x=8..13, x=35..40)
    for wx in (8, 35):
        c.rect(wx + 1, 25, wx + 4, 26, stl[3])  # caster fork
        c.chamfer_rect(wx, 25, wx + 5, 29, 1, kur[0])
        c.rect(wx + 1, 26, wx + 4, 28, kur[3])
        c.px(wx + 2, 27, stl[5])

    # --- Pressurized Cryo-Fuel Capsule Tank (x=6..34, y=5..20) ---
    # Rounded capsule tank silhouette
    c.chamfer_rect(6, 5, 34, 20, 4, cwh[0])
    # 3/4 Cylindrical shading across tank body (top-left light!)
    c.chamfer_rect(7, 6, 33, 19, 3, cwh[3])
    c.hline(9, 31, 6, cwh[4])
    c.hline(8, 32, 7, whi[5])
    c.hline(7, 33, 8, whi[6])           # bright dorsal 3/4 specular band
    c.hline(7, 33, 9, whi[6])
    c.hline(7, 33, 10, whi[5])
    c.hline(7, 33, 11, cwh[4])          # lower top plane transition
    c.hline(7, 33, 16, cwh[2])
    c.hline(8, 32, 17, cwh[1])
    c.hline(9, 31, 18, stl[2])          # deep underside cylinder shadow

    # Vertical hazard orange-amber & cyan cryo-fuel identification bands around cylinder
    for bx, ramp in ((15, org), (23, tel)):
        c.vline(bx, 6, 19, ramp[2])
        c.vline(bx + 1, 6, 19, ramp[3])
        c.vline(bx + 2, 6, 19, ramp[3])
        c.hline(bx, bx + 2, 8, ramp[5])     # band catches cylindrical specular!
        c.hline(bx, bx + 2, 9, ramp[4])
        c.hline(bx, bx + 2, 17, ramp[1])

    # Steel tank retaining straps over saddle cradles (x=12 and x=27)
    for rx in (12, 27):
        c.vline(rx, 6, 19, stl[2])
        c.vline(rx + 1, 6, 19, stl[4])
        c.px(rx + 1, 8, stl[6])

    # Top inspection dome hatch & twin brass/red relief valves (x=17..22, y=2..6)
    c.rect(18, 3, 22, 5, stl[1])
    c.hline(19, 21, 4, stl[5])
    c.px(14, 4, red[4])                 # pressure relief valve wheel
    c.px(14, 5, stl[4])

    # Circular Analog Pressure Gauge Dial mounted on front-center of tank (x=18..22, y=10..14)
    c.chamfer_rect(18, 10, 22, 14, 1, stl[1])
    c.rect(19, 11, 21, 13, whi[6])      # white gauge dial face
    c.px(20, 12, red[4])                # red indicator needle center
    c.px(21, 11, red[3])                # needle tip

    # --- Right: Pump Manifold Block & Coiled Heavy Refueling Hose Reel (x=34..45, y=8..22) ---
    # Pump housing & digital flowmeter
    c.rect(34, 9, 38, 21, stl[1])
    c.rect(35, 10, 37, 12, stl[5])      # pump 3/4 top cap
    c.rect(35, 13, 37, 20, stl[3])
    c.rect(35, 14, 37, 15, gls[1])
    c.px(36, 14, tel[5])                # glowing cyan flowmeter readout

    # Coiled heavy dark-rubber refueling hose rack (x=38..45, y=9..21)
    c.rect(38, 9, 44, 21, kur[0])
    for hx in (39, 41, 43):
        c.vline(hx, 10, 20, kur[3])
        c.px(hx, 10, kur[5])            # top coil sheen
        c.px(hx, 11, kur[4])
        c.px(hx, 19, kur[1])
    for gx in (40, 42):
        c.vline(gx, 10, 20, kur[1])
    # Amber-orange magnetic refueling nozzle gun holstered on right (x=44..46, y=12..18)
    c.rect(44, 12, 46, 16, org[2])
    c.vline(45, 12, 15, org[5])
    c.vline(45, 16, 18, stl[5])         # metal refueling probe tip

    return c


# ---------------------------------------------------------------------------
# 4. sf-w02-hng-gantry (3x3 = 48x48, Class A)
# Mobile steel maintenance scaffolding ladder with safety rails and tool shelf.
# ---------------------------------------------------------------------------
def make_hng_gantry() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    org = R["orange"]
    tel = R["teal"]
    gls = R["glass"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground contact shadow under base frame & casters (leaving truss interior clear!)
    c.rect(4, 44, 45, 46, asp[0])

    # --- Bottom Mobile Outrigger Base Frame & 4 Locking Casters (x=3..44, y=38..45) ---
    # Rear base cross-bar (3/4 depth at y=37..38)
    c.hline(6, 42, 37, stl[1])
    c.hline(6, 42, 38, stl[4])
    # Front base I-beam (y=41..43)
    c.rect(3, 41, 44, 43, stl[1])
    c.hline(4, 43, 41, stl[5])          # 3/4 top edge of front beam
    c.hline(4, 43, 42, stl[3])
    # Side base outriggers connecting rear to front
    c.line(4, 41, 7, 37, stl[4])
    c.line(43, 41, 41, 37, stl[3])
    # Amber safety corner bumpers
    c.rect(3, 41, 5, 43, org[4])
    c.px(3, 41, org[5])
    c.rect(42, 41, 44, 43, org[4])
    c.px(42, 41, org[5])
    # 4 Locking swivel caster wheels
    for wx, wy in ((6, 39), (40, 39), (4, 43), (19, 43), (41, 43)):
        c.rect(wx, wy, wx + 2, wy + 2, kur[1])
        c.px(wx + 1, wy + 1, stl[5])

    # --- Open Steel Support Tower & Cross-Braced Truss Under Platform (x=19..43, y=19..41) ---
    # 4 Vertical steel leg columns (2 rear at x=21,40; 2 front at x=19,42)
    for rx in (21, 40):
        c.vline(rx, 18, 38, stl[2])
        c.vline(rx + 1, 18, 38, stl[1])
    # Diagonal X-bracing trusses (open background!)
    c.line(20, 22, 41, 39, stl[2])
    c.line(41, 22, 20, 39, stl[3])
    c.hline(20, 42, 30, stl[3])         # mid horizontal tie bar
    c.hline(20, 42, 31, stl[1])
    # Foreground vertical legs
    for fx in (19, 42):
        c.vline(fx, 19, 41, stl[1])
        c.vline(fx + 1, 19, 41, stl[5])

    # --- Upper 3/4 Grated Maintenance Platform Deck (x=18..44, y=13..20) ---
    # 7px deep visible 3/4 top grated walkway deck!
    c.rect(18, 13, 44, 20, kur[1])
    c.rect(19, 14, 43, 18, stl[4])
    # Anti-slip perforated diamond-grate pattern on platform top plane
    for gy in (15, 17):
        for gx in range(21, 42, 3):
            c.px(gx, gy, kur[2])
            c.px(gx + 1, gy, ibu[6])
    # Yellow-amber kickboard toe-plate & crisp front deck fascia (y=18..20)
    c.hline(19, 43, 18, org[5])         # sunlit kickboard lip
    c.hline(19, 43, 19, org[3])
    c.hline(18, 44, 20, stl[1])

    # --- Rear & Side Tubular Safety Guardrails around Platform (y=3..18) ---
    # Rear guardrail (y=3..13, x=20..43)
    c.hline(20, 43, 3, org[4])          # rear top safety rail
    c.hline(20, 43, 4, org[2])
    c.hline(20, 43, 8, stl[4])          # rear mid rail
    for px0 in (20, 31, 42):
        c.vline(px0, 4, 13, stl[3])
        c.vline(px0 + 1, 4, 13, stl[1])
    # Right end guardrail connecting rear (y=3) to front (y=8)
    c.line(43, 3, 44, 8, org[5])
    c.vline(43, 8, 18, stl[4])
    c.vline(44, 8, 18, stl[2])

    # --- Angled Boarding Staircase & Twin Handrails on Left (x=4..20, y=8..41) ---
    # Far stair stringer & handrail (3/4 offset up-right by 3px)
    c.line(7, 37, 20, 14, stl[2])
    c.line(7, 29, 20, 4, org[3])        # far sloped safety handrail
    c.vline(7, 29, 37, stl[3])

    # 6 Stepped 3/4 Perforated Steel Stair Treads climbing from (5,38) to (18,16)
    steps = [
        (5, 37), (7, 33), (10, 29), (12, 25), (15, 21), (17, 17),
    ]
    for sx, sy in steps:
        c.rect(sx, sy, sx + 5, sy + 2, kur[1])
        c.hline(sx + 1, sx + 4, sy, ibu[6])     # sunlit 3/4 tread top
        c.hline(sx + 1, sx + 4, sy + 1, stl[3]) # tread front edge

    # Near foreground stair stringer cheek & amber handrail
    c.line(4, 41, 18, 18, stl[1])
    c.line(5, 41, 19, 18, stl[5])       # sunlit steel stringer beam
    c.line(5, 32, 19, 8, org[5])        # bright foreground safety handrail
    c.line(5, 33, 19, 9, org[3])
    c.vline(5, 32, 41, org[4])          # bottom handrail stanchion
    c.vline(12, 20, 29, stl[4])         # mid stanchion

    # --- Foreground Platform Guardrail & Mounted Mechanic Tool Shelf (x=19..44, y=8..19) ---
    c.hline(19, 44, 8, org[5])          # front top safety rail (amber-yellow)
    c.hline(19, 44, 9, org[3])
    c.hline(19, 44, 13, stl[5])         # front mid rail
    for px0 in (19, 31, 43):
        c.vline(px0, 9, 18, stl[5])

    # Hanging steel & red mechanic tool tray clipped onto front guardrail (x=23..38, y=11..17)
    c.rect(23, 11, 38, 17, kur[1])
    c.rect(24, 12, 37, 14, stl[5])      # 3/4 open tray interior
    c.rect(24, 15, 37, 16, stl[3])      # tray front lip
    # Tools & glowing diagnostic worklamp sitting in shelf
    c.rect(25, 11, 27, 13, red[3])      # red mini parts bin
    c.px(26, 11, red[5])
    c.hline(29, 32, 13, ibu[7])         # chrome torque wrench
    c.rect(34, 11, 36, 13, gls[2])      # portable cyan diagnostic lamp
    c.px(35, 12, tel[5])
    c.px(35, 11, gls[6])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w02-hng-beacon (1x2 = 16x32, Class A)
# Sturdy armored landing-pad guide pylon blinking with amber and cyan beacons.
# ---------------------------------------------------------------------------
def make_hng_beacon() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    org = R["orange"]
    aka = R["aka"]
    tel = R["teal"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(8.2, 29.0, 6.2, 2.2, asp[0])

    # --- Bolted Octagonal Deck Flange Base (x=2..13, y=23..29) ---
    c.chamfer_rect(2, 23, 13, 29, 2, kur[1])
    c.chamfer_rect(3, 24, 12, 26, 1, stl[4])    # 3/4 top flange plate
    c.hline(4, 11, 24, stl[5])
    c.hline(3, 12, 27, stl[3])                  # front vertical base rim
    # Amber-and-dark hazard chevron stripes across base front (y=27..28)
    for hx in (4, 7, 10):
        c.px(hx, 27, org[5])
        c.px(hx + 1, 28, org[4])
        c.px(hx + 2, 27, kur[2])
    # 4 Corner anchor bolts
    for bx, by in ((4, 25), (11, 25)):
        c.px(bx, by, ibu[7])

    # --- Armored Titanium Pylon Housing (x=3..12, y=3..24) ---
    c.chamfer_rect(3, 3, 12, 24, 1, kur[1])

    # 3/4 Armored Top Cap & Short Transponder Whip (y=1..6)
    c.vline(7, 1, 3, stl[4])
    c.px(7, 1, ibu[7])                          # antenna tip glint
    c.rect(4, 4, 11, 6, stl[5])                 # 3px 3/4 top cap plane
    c.hline(5, 10, 4, ibu[7])
    c.hline(4, 11, 6, stl[6])                   # crisp front cap edge

    # 1) Upper Blinking Amber Guide Beacon Lens (x=4..11, y=7..12)
    c.rect(4, 7, 11, 12, org[1])
    c.rect(5, 8, 10, 11, org[4])
    c.rect(5, 8, 8, 10, org[5])
    c.px(6, 9, aka[7])                          # vivid warm amber core
    c.px(7, 9, aka[7])
    # Protective vertical roll-bar rib across lens
    c.vline(4, 7, 12, stl[4])
    c.vline(11, 7, 12, stl[2])

    # Mid armored divider collar (y=13..14)
    c.hline(3, 12, 13, stl[5])
    c.hline(3, 12, 14, stl[2])

    # 2) Lower Directional Cyan Approach Beacon Lens (x=4..11, y=15..19)
    c.rect(4, 15, 11, 19, tel[1])
    c.rect(5, 16, 10, 18, tel[4])
    c.rect(5, 16, 8, 17, tel[5])
    c.px(6, 16, gls[6])                         # crisp cyan specular
    c.vline(4, 15, 19, stl[4])
    c.vline(11, 15, 19, stl[2])

    # Lower armored shaft & status LEDs (y=20..24)
    c.rect(4, 20, 11, 24, stl[3])
    c.vline(4, 20, 24, stl[5])
    c.vline(11, 20, 24, stl[2])
    c.rect(6, 21, 9, 23, kur[2])                # recessed service panel
    c.px(7, 22, tel[5])
    c.px(8, 22, org[5])

    return c


# ---------------------------------------------------------------------------
# 6. sf-w02-hng-engine (3x2 = 48x32, Class A)
# Disassembled starship thruster nacelle cradled on a heavy wheeled steel jig.
# ---------------------------------------------------------------------------
def make_hng_engine() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    kur = R["kuro"]
    cha = R["cha"]
    org = R["orange"]
    tel = R["teal"]
    gls = R["glass"]
    til = R["tile"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 28, 44, 30, asp[0])

    # --- Heavy Wheeled Steel Maintenance Cradle Jig (x=5..42, y=19..29) ---
    # Base steel H-frame & parts tray (x=6..41, y=23..26)
    c.rect(6, 23, 41, 26, kur[1])
    c.rect(7, 24, 40, 24, til[4])       # painted blue-slate jig 3/4 top rail
    c.hline(7, 40, 25, til[2])          # jig front elevation rail
    # Coiled yellow diagnostic umbilical cable lying across jig base tray
    for ux in range(18, 28):
        c.px(ux, 24 + (ux % 2), org[4])

    # Twin upright U-cradle stanchions with padded amber clamp jaws (x=11..15 and x=31..35)
    for sx in (11, 31):
        c.rect(sx, 17, sx + 4, 25, til[1])
        c.rect(sx + 1, 18, sx + 3, 24, til[3])
        c.vline(sx + 1, 18, 24, til[5])
        # Amber rubberized cradle pads gripping engine cylinder
        c.hline(sx, sx + 4, 17, org[5])
        c.hline(sx, sx + 4, 18, org[3])

    # 4 Locking heavy jig caster wheels
    for wx in (7, 15, 30, 38):
        c.rect(wx, 26, wx + 2, 29, kur[1])
        c.px(wx + 1, 27, stl[5])

    # --- Disassembled Starship Fusion Thruster Nacelle (x=2..45, y=4..20) ---
    # 1) Left Armored Intake Cowling Ring (x=2..14, y=5..20)
    c.chamfer_rect(2, 5, 14, 20, 2, cwh[0])
    # Dark turbine compressor mouth on left end (3/4 oblique opening x=3..6, y=7..18)
    c.rect(3, 7, 6, 18, kur[0])
    for fy in range(8, 18, 2):
        c.hline(4, 6, fy, stl[4])       # radial titanium fan blades
    c.rect(4, 11, 5, 14, ibu[6])        # central spinner cone
    # White aerospace intake shroud (3/4 sunlit top y=6..11, shaded front y=12..19)
    c.rect(7, 6, 13, 19, cwh[3])
    c.rect(7, 6, 13, 10, whi[5])
    c.hline(7, 13, 7, whi[6])           # dorsal specular
    c.hline(7, 13, 8, whi[6])
    c.hline(7, 13, 18, cwh[1])
    c.vline(13, 6, 19, tel[4])          # cyan cowling trim ring

    # 2) Exposed Open Core Mid-Section (x=14..33, y=5..19) — front armor panel removed!
    # Upper dorsal white armor spine still bolted on top (3/4 top plane y=5..9)
    c.rect(14, 5, 33, 9, whi[0])
    c.rect(15, 6, 32, 8, whi[5])
    c.hline(15, 32, 7, whi[6])
    for rx in range(17, 32, 4):
        c.px(rx, 8, cwh[2])             # unlatched panel fasteners

    # Exposed recessed dark titanium engine core bay (x=14..33, y=9..19)
    c.rect(14, 9, 33, 19, kur[1])
    c.rect(15, 10, 32, 18, stl[2])
    # Glowing cyan magnetic fusion containment coils (3 vertical rings at x=17..19, 22..24, 27..29)
    for cx in (17, 22, 27):
        c.rect(cx, 10, cx + 2, 17, tel[2])
        c.vline(cx + 1, 10, 17, tel[5])
        c.px(cx + 1, 11, gls[6])        # plasma coil sheen
        c.px(cx + 1, 12, gls[6])
    # Braided copper/brass cryo-manifold pipes running horizontally across core
    c.hline(15, 32, 14, cha[6])
    c.hline(15, 32, 15, cha[4])
    c.hline(16, 31, 17, ibu[5])         # stainless high-pressure line

    # 3) Right Stepped Vector Exhaust Bell Nozzle (x=33..45, y=5..20)
    # Heavy titanium mounting flange ring (x=33..36, y=5..20)
    c.rect(33, 5, 36, 20, kur[1])
    c.rect(34, 6, 35, 11, stl[5])
    c.px(34, 7, ibu[7])
    c.rect(34, 12, 35, 19, stl[3])
    # Flared heat-blued vector thrust bell (x=37..45, y=6..19)
    c.poly([(37, 7), (44, 5), (45, 7), (45, 18), (44, 20), (37, 18)], kaw[0])
    c.poly([(38, 8), (44, 6), (44, 11), (38, 12)], kaw[4])   # 3/4 top heat-blued petals
    c.line(38, 8, 44, 7, kaw[6])                             # specular ridge
    c.poly([(38, 13), (44, 12), (44, 19), (38, 17)], kaw[2]) # shaded lower petals
    # Interlocking nozzle actuator ribs
    for py in (9, 12, 15, 17):
        c.hline(38, 44, py, kur[2])
    c.vline(45, 7, 18, kur[2])          # dark nozzle rim opening

    return c


# ---------------------------------------------------------------------------
# 7. sf-w02-hng-tug (3x2 = 48x32, Class A)
# Low-profile armored airport-style space tug vehicle with blinking amber bar.
# ---------------------------------------------------------------------------
def make_hng_tug() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    org = R["orange"]
    aka = R["aka"]
    gls = R["glass"]
    tel = R["teal"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 45, 30, asp[0])

    # Rear tow pintle hitch coupler on right (x=44..46, y=21..24)
    c.rect(44, 21, 46, 24, kur[1])
    c.hline(44, 46, 21, stl[5])
    c.px(45, 22, org[5])                # hitch lock pin

    # --- Ultra-Low-Profile Heavy Armored Pushback Tractor Body (x=2..44, y=9..26) ---
    # Facing LEFT: sloped armored pushback nose at x=2..9, low cockpit x=9..23, wide flat engine deck x=23..44
    c.poly([
        (2, 16), (7, 11), (12, 9), (24, 9), (26, 11), (43, 11),
        (44, 14), (44, 25), (3, 25), (2, 23),
    ], cwh[0])

    # 1) Broad 3/4 Top Plane (Cab Roof y=10..13 + Wide Rear Ballast/Engine Deck y=12..18 -> 40% top!)
    c.rect(12, 10, 23, 13, whi[5])      # cab roof 3/4 top
    c.hline(12, 23, 10, whi[6])
    c.rect(24, 12, 42, 18, cwh[4])      # rear armored engine deck 3/4 top
    c.hline(25, 42, 12, whi[5])
    c.hline(24, 43, 18, whi[6])         # crisp front-top deck bevel!
    # Recessed dark engine cooling grilles & maintenance hatch on rear top deck
    c.rect(27, 13, 34, 16, stl[2])
    for gx in range(28, 34, 2):
        c.vline(gx, 14, 15, kur[1])
    c.frame(36, 13, 40, 16, stl[3])
    c.px(37, 14, org[4])                # fuel/charge cap

    # 2) Blinking Amber Strobe Lightbar atop Cab Roof (x=14..22, y=6..9)
    c.rect(14, 6, 22, 9, org[1])
    c.rect(15, 7, 21, 8, org[5])
    c.px(16, 7, aka[7])                 # bright strobe flash left
    c.px(20, 7, aka[7])                 # bright strobe flash right
    c.vline(18, 7, 8, stl[5])           # center chrome divider

    # 3) Wraparound Tinted Cockpit Windshield & Side Window (x=7..23, y=11..18)
    c.poly([(7, 16), (11, 11), (22, 11), (22, 17), (7, 17)], gls[0])
    c.poly([(8, 16), (12, 12), (21, 12), (21, 16)], gls[2])
    # Sunlit cyan glass diagonal reflection
    c.line(10, 15, 13, 12, gls[5])
    c.line(11, 15, 14, 12, gls[6])
    c.vline(15, 11, 17, whi[5])         # armored A-pillar post

    # 4) Heavy Front Pushback Bumper Block & Side Armor Elevation (y=17..25)
    # Front elevation white/titanium armor & cyan accent stripe
    c.rect(8, 18, 43, 24, whi[4])
    c.hline(9, 43, 19, tel[4])          # crisp cyan fleet stripe along side!
    c.hline(9, 43, 24, stl[2])          # heavy steel rocker sill
    # Massive dark-steel pushback nose bumper (x=2..8, y=15..25)
    c.rect(2, 15, 8, 25, kur[1])
    c.rect(3, 16, 7, 18, stl[4])        # bumper 3/4 top shelf
    # Diagonal amber-and-gunmetal hazard stripes on bumper front/side
    for hy in (19, 22):
        c.hline(3, 7, hy, org[5])
        c.hline(3, 7, hy + 1, org[3])
    # Twin recessed cyan LED headlights on nose
    c.px(3, 17, gls[6])
    c.px(5, 17, tel[5])

    # --- Oversized Deep-Tread Tractor Tires in Flared Wheel Arches (x=9..18 & x=30..39, y=19..29) ---
    for wx0 in (9, 30):
        # Flared dark steel fender arch cutout
        c.chamfer_rect(wx0 - 1, 19, wx0 + 10, 25, 2, stl[1])
        c.hline(wx0 + 1, wx0 + 8, 19, stl[5])
        # Oversized chunky tire
        c.chamfer_rect(wx0, 20, wx0 + 9, 29, 2, kur[0])
        c.chamfer_rect(wx0 + 1, 21, wx0 + 8, 28, 2, kur[2])
        # Ribbed tire shoulder lugs
        for lx in range(wx0 + 2, wx0 + 8, 2):
            c.px(lx, 21, kur[4])
        # Heavy planetary-gear steel wheel hub
        c.rect(wx0 + 3, 23, wx0 + 6, 26, stl[4])
        c.rect(wx0 + 4, 24, wx0 + 5, 25, ibu[6])
        c.px(wx0 + 4, 24, org[4])       # planetary hub cap center

    return c


# ---------------------------------------------------------------------------
# 8. sf-w02-hng-cabinet (2x2 = 32x32, Class A)
# Rolling crimson-and-steel mechanic tool chest topped with diagnostic scanner.
# ---------------------------------------------------------------------------
def make_hng_cabinet() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    red = R["red"]
    mapl = R["maple"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 29, 30, asp[0])

    # 4 Rolling swivel casters under cabinet corners (y=26..29)
    for wx in (5, 22):
        c.rect(wx, 26, wx + 2, 29, kur[1])
        c.px(wx + 1, 27, stl[5])

    # Tubular steel push-handle mounted on right side (x=26..29, y=13..22)
    c.rect(26, 14, 28, 15, stl[3])
    c.rect(26, 20, 28, 21, stl[2])
    c.vline(28, 14, 21, stl[5])
    c.vline(29, 14, 21, stl[2])

    # --- Main Rolling Crimson-and-Steel Tool Chest Body (x=3..26, y=8..27) ---
    c.rect(3, 8, 26, 27, mapl[0])       # material-colored deep crimson outline!

    # 1) 3/4 Recessed Rubber-Matted Worktop Plane (x=4..25, y=9..14 -> 6px deep top!)
    c.hline(4, 25, 8, red[3])           # rear raised tray rim
    c.vline(4, 8, 14, red[4])           # sunlit left raised tray rim
    c.vline(25, 8, 14, mapl[3])         # right raised tray rim
    c.rect(5, 9, 24, 13, kur[2])        # dark anti-slip rubber work mat
    c.hline(5, 24, 9, kur[1])
    c.hline(4, 25, 14, red[5])          # bright sunlit front crimson lip!

    # Chrome spanner wrench & socket resting on left of rubber mat (x=6..12, y=10..12)
    c.hline(7, 11, 11, ibu[7])
    c.px(6, 10, stl[5])
    c.px(6, 12, stl[5])
    c.px(12, 11, stl[6])
    c.px(9, 12, org[5])                 # small amber screwdriver handle

    # 2) Upright Sci-Fi Diagnostic Scanner Terminal on Top-Right (x=14..24, y=2..13)
    c.chamfer_rect(14, 2, 24, 12, 1, kur[1])
    c.hline(15, 23, 3, stl[5])          # scanner 3/4 top bezel
    c.rect(15, 4, 23, 10, gls[0])       # dark screen bezel
    c.rect(16, 5, 22, 9, gls[1])        # backlit blue-cyan LCD screen
    # Glowing cyan diagnostic telemetry waveform & status bars
    c.px(16, 8, tel[4])
    c.px(17, 7, tel[5])
    c.px(18, 6, gls[6])
    c.px(19, 8, tel[4])
    c.px(20, 6, tel[5])
    c.px(21, 5, gls[6])
    c.hline(16, 19, 9, tel[3])
    c.px(22, 9, org[5])                 # amber status dot
    # Scanner weighted base stand + coiled probe lead
    c.rect(16, 11, 22, 12, stl[4])
    c.px(13, 11, kur[1])
    c.px(13, 12, tel[4])

    # 3) Front Elevation: Brushed Steel Corner Pilasters & 4 Stacked Drawers (y=15..26)
    c.rect(4, 15, 25, 26, mapl[3])
    # Brushed steel vertical corner guards (x=4..5 and x=24..25)
    c.vline(4, 15, 26, ibu[6])
    c.vline(5, 15, 26, stl[4])
    c.vline(24, 15, 26, stl[4])
    c.vline(25, 15, 26, stl[2])

    # 4 Graduated crimson tool drawers with full-width aluminum pull bars (x=6..23)
    drawer_rows = [
        (15, 16),
        (18, 19),
        (21, 22),
        (24, 26),
    ]
    for dy0, dy1 in drawer_rows:
        c.rect(6, dy0, 23, dy1, red[3])
        c.hline(7, 22, dy0, ibu[6])     # crisp brushed-aluminum drawer pull strip!
        if dy0 - 1 >= 15:
            c.hline(6, 23, dy0 - 1, mapl[0])  # recessed dark drawer shadow gap
        # Tiny white/cyan drawer index badge on left
        c.hline(7, 8, dy1, whi[5])
    # Central security key-lock cylinder at top-right of drawer bank
    c.px(22, 15, kur[1])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w02-hng-hose (2x2 = 32x32, Class A)
# Industrial wall-mounted steel reel wound with thick yellow power umbilical cable.
# ---------------------------------------------------------------------------
def make_hng_hose() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    org = R["orange"]
    aka = R["aka"]
    cha = R["cha"]
    tel = R["teal"]
    grn = R["green"]
    asp = R["asphalt"]

    # Subtle floor shadow beneath hanging cable coupler & wall bracket
    c.rect(6, 28, 27, 30, asp[0])

    # --- Heavy Bolted Steel Wall Backplate & Top Power Junction Box (x=4..27, y=2..25) ---
    c.chamfer_rect(4, 4, 27, 25, 1, kur[1])
    c.rect(5, 5, 26, 24, stl[2])
    c.hline(5, 26, 5, stl[4])           # 3/4 top edge of wall mounting plate
    c.vline(5, 5, 24, stl[4])
    # 4 Heavy corner mounting hex bolts
    for bx, by in ((6, 6), (25, 6), (6, 23), (25, 23)):
        c.px(bx, by, ibu[7])

    # Armored electrical feed junction box at top-left (x=7..16, y=2..6)
    c.rect(7, 2, 16, 6, kur[1])
    c.rect(8, 3, 15, 4, stl[5])         # 3/4 top plane of junction box
    c.hline(8, 15, 5, stl[3])
    c.px(9, 5, grn[4])                  # live power green LED
    c.px(11, 5, tel[5])                 # telemetry cyan LED
    c.px(13, 5, org[5])                 # load amber LED

    # --- Cantilevered Cylindrical Steel Reel Flanges & Winding Drum (x=6..28, y=7..25) ---
    # Left circular/octagonal steel drum cheek flange (x=6..8, y=7..24)
    c.rect(6, 7, 8, 24, kur[1])
    c.rect(7, 8, 8, 13, ibu[6])         # sunlit upper flange rim
    c.rect(7, 14, 8, 23, stl[3])

    # Right steel drum cheek flange + drive motor gearbox housing (x=23..29, y=7..24)
    c.rect(23, 7, 25, 24, kur[1])
    c.rect(23, 8, 24, 13, stl[5])
    c.rect(23, 14, 24, 23, stl[2])
    # Side motor/hand-crank hub on right (x=25..29, y=12..19)
    c.rect(25, 12, 28, 19, kur[1])
    c.rect(26, 13, 27, 15, stl[5])      # 3/4 top of gearbox
    c.rect(26, 16, 27, 18, stl[3])
    c.rect(28, 15, 29, 18, org[4])      # manual release crank handle

    # --- Thick Coiled Amber-Yellow Power Umbilical Cable on Drum (x=9..22, y=7..24) ---
    c.rect(9, 7, 22, 24, org[0])
    # 5 Thick 2px vertical cable wraps separated by 1px deep inter-coil grooves
    coil_xs = [9, 12, 15, 18, 21]
    for cx in coil_xs:
        w_end = min(22, cx + 1)
        # 3/4 Upper drum arc catching top-left hangar lighting (y=8..13)
        c.rect(cx, 8, w_end, 13, org[4])
        c.hline(cx, w_end, 8, org[3])
        c.hline(cx, w_end, 9, org[5])
        c.px(cx, 10, aka[7])            # bright cylindrical specular glint!
        c.px(cx, 11, org[5])
        # Front vertical coil curvature (y=14..21)
        c.rect(cx, 14, w_end, 20, org[3])
        c.vline(cx, 14, 19, org[4])
        # Shaded bottom underside of drum wraps (y=21..23)
        c.rect(cx, 21, w_end, 23, org[2])
        c.hline(cx, w_end, 23, cha[2])
    # Deep shadow grooves between adjacent heavy umbilical coils
    for gx in (11, 14, 17, 20):
        c.vline(gx, 8, 23, cha[1])
        c.vline(gx, 9, 12, org[2])

    # Horizontal steel cable-guide roller bar across front of reel (x=8..23, y=17..18)
    c.hline(8, 23, 17, ibu[6])
    c.hline(8, 23, 18, stl[2])

    # --- Hanging Umbilical Lead & Heavy Multi-Pin Sci-Fi Power Plug (x=7..18, y=23..29) ---
    # Thick yellow umbilical tail looping down from left of drum
    for lx, ly in [(10, 24), (10, 25), (11, 26), (12, 27), (13, 27)]:
        c.rect(lx, ly, lx + 1, ly + 1, org[4])
        c.px(lx, ly, org[5])
        c.px(lx + 1, ly + 1, org[2])
    # Armored titanium & cyan quick-disconnect umbilical plug head (x=14..19, y=25..29)
    c.rect(14, 25, 19, 29, kur[1])
    c.rect(15, 26, 18, 27, stl[5])
    c.hline(15, 18, 28, stl[3])
    c.vline(17, 26, 28, tel[5])         # glowing cyan coupler lock ring!
    c.vline(19, 26, 28, ibu[6])         # mating nozzle prongs

    return c


# ---------------------------------------------------------------------------
# 10. sf-w02-hng-pad-dc (4x3 = 64x48, Class C, decal=True)
# Walkable weathered yellow-and-white landing pad bracket markings on dark decking.
# ---------------------------------------------------------------------------
def make_hng_pad_dc() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    tar = R["tarmac"]
    asp = R["asphalt"]
    stl = R["steel"]
    lan = R["lane"]
    cwh = R["coolwhite"]
    whi = R["white"]
    org = R["orange"]
    cha = R["cha"]

    # Flat walkable hangar deck plate (chamfered octagon, ZERO vertical height or drop shadow)
    c.chamfer_rect(1, 1, 62, 46, 7, asp[1])
    c.chamfer_rect(2, 2, 61, 45, 6, tar[1])
    c.chamfer_rect(4, 4, 59, 43, 5, tar[2])

    # Subtle recessed modular 16px steel hangar deck plate seams
    for gx in (16, 32, 48):
        c.vline(gx, 3, 44, tar[0])
        c.vline(gx + 1, 4, 43, tar[3])
    for gy in (16, 32):
        c.hline(3, 60, gy, tar[0])
        c.hline(4, 59, gy + 1, tar[3])

    # Subtle thruster exhaust soot darkening near center of pad (calm walkable contrast)
    c.ellipse(31.5, 23.5, 15.0, 10.5, tar[1])
    c.ellipse(31.5, 23.5, 9.5, 6.5, asp[1])

    # --- 4 Bold Weathered Amber-Yellow Corner L-Brackets ---
    # Top-Left corner bracket
    c.poly([(4, 11), (10, 5), (19, 5), (19, 7), (11, 7), (6, 12), (6, 18), (4, 18)], org[3])
    c.hline(10, 18, 5, org[4])
    c.vline(4, 11, 17, org[4])
    # Top-Right corner bracket
    c.poly([(44, 5), (53, 5), (59, 11), (59, 18), (57, 18), (57, 12), (52, 7), (44, 7)], org[3])
    c.hline(45, 53, 5, org[4])
    # Bottom-Left corner bracket
    c.poly([(4, 29), (6, 29), (6, 35), (11, 40), (19, 40), (19, 42), (10, 42), (4, 36)], org[3])
    c.hline(10, 18, 42, cha[5])
    # Bottom-Right corner bracket
    c.poly([(57, 29), (59, 29), (59, 36), (53, 42), (44, 42), (44, 40), (52, 40), (57, 35)], org[3])
    c.hline(45, 53, 42, cha[5])

    # Top & Bottom Center Hazard Chevron Alignment Ticks (x=23..40, y=5..6 and y=41..42)
    for hy in (5, 41):
        c.rect(23, hy, 40, hy + 1, asp[1])
        for hx in range(24, 40, 4):
            c.rect(hx, hy, hx + 1, hy + 1, org[4])
            c.px(hx, hy, org[5])

    # Left & Right Side Alignment Hash Ticks (y=21..26)
    for sx in (5, 57):
        c.rect(sx, 21, sx + 1, 26, org[3])
        c.px(sx, 22, org[4])
        c.px(sx, 25, org[4])

    # Recessed Steel Deck Tie-Down Padeyes in 4 inner corners
    for tx, ty in ((12, 12), (50, 12), (12, 34), (50, 34)):
        c.rect(tx, ty, tx + 2, ty + 2, asp[0])
        c.px(tx + 1, ty + 1, stl[3])

    # --- Painted Weathered White Elliptical Touchdown Ring around Center ---
    for y in range(8, 40):
        for x in range(14, 50):
            dx = (x - 31.5) / 16.5
            dy = (y - 23.5) / 13.0
            d2 = dx * dx + dy * dy
            if 0.80 <= d2 <= 1.04:
                # Leave 4 cardinal compass gaps so it reads as a crisp sci-fi reticle ring!
                if abs(x - 31.5) <= 2.0 or abs(y - 23.5) <= 1.6:
                    continue
                c.px(x, y, lan[4] if (x + y) % 5 != 0 else tar[3])

    # --- Central Painted White "H" Landing Insignia (x=25..38, y=16..31) ---
    # Left vertical stroke (x=25..28, y=16..31)
    c.rect(25, 16, 28, 31, cwh[3])
    c.vline(25, 16, 31, cwh[4])
    c.hline(25, 28, 16, whi[4])
    # Right vertical stroke (x=35..38, y=16..31)
    c.rect(35, 16, 38, 31, cwh[3])
    c.vline(35, 16, 31, cwh[4])
    c.hline(35, 38, 16, whi[4])
    # Center horizontal crossbar (x=29..34, y=22..25)
    c.rect(29, 22, 34, 25, cwh[3])
    c.hline(29, 34, 22, cwh[4])

    # Authentic walkable paint scuffing & skid-mark weathering across paint lines
    scuffs = [
        (13, 6, tar[2]), (16, 6, tar[3]), (48, 6, tar[2]), (57, 14, tar[2]),
        (6, 32, tar[2]), (14, 41, tar[2]), (50, 41, tar[3]), (27, 5, tar[2]),
        (26, 20, lan[3]), (27, 27, tar[3]), (26, 28, lan[2]),
        (36, 19, tar[3]), (37, 29, lan[2]), (31, 24, lan[2]), (32, 23, tar[3]),
    ]
    for sx, sy, scol in scuffs:
        c.px(sx, sy, scol)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w02-hng-fighter", 5, 4, "Class A", make_hng_fighter),
    ("sf-w02-hng-loader", 3, 2, "Class A", make_hng_loader),
    ("sf-w02-hng-fuel", 3, 2, "Class A", make_hng_fuel),
    ("sf-w02-hng-gantry", 3, 3, "Class A", make_hng_gantry),
    ("sf-w02-hng-beacon", 1, 2, "Class A", make_hng_beacon),
    ("sf-w02-hng-engine", 3, 2, "Class A", make_hng_engine),
    ("sf-w02-hng-tug", 3, 2, "Class A", make_hng_tug),
    ("sf-w02-hng-cabinet", 2, 2, "Class A", make_hng_cabinet),
    ("sf-w02-hng-hose", 2, 2, "Class A", make_hng_hose),
    ("sf-w02-hng-pad-dc", 4, 3, "Class C (decal)", make_hng_pad_dc),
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
    cell_w, cell_h = 356, 354
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF02 Hangar, Cargo & Outpost - Batch sf02_b01 Starfighter, Hangar Support & Refueling (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 34, 46, 255), outline=(56, 68, 88, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (258 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(50, 58, 75, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(82, 96, 120, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 47, 62, 255), outline=(86, 100, 126, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 42), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 24), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(150, 166, 190, 255))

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
