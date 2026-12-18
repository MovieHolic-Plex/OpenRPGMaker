#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for HG02 batch hg02_b02.

World: hunter_gate / Slug: hg02_gate_control_urban_raid / Batch: hg02_b02
Title: 레드게이트 비상 봉쇄선·군경 지원 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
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
            self.buf[y, x] = (0, 0, 0, 0) if col is None else col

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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. hg-w02-red-van (4x3 = 64x48, Class A)
# Matte-black armored tactical response van with blue-red roof lightbar.
# ---------------------------------------------------------------------------
def make_red_van() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    whi, gls, blu, nav, red, org, asp = (
        R["white"], R["glass"], R["blue"], R["navy"], R["red"], R["orange"], R["asphalt"]
    )

    # Solid 3/4 vehicle ground contact shadow
    c.chamfer_rect(4, 41, 61, 45, 3, asp[0])
    c.hline(8, 58, 46, asp[1])

    # --- 1) Armored Matte-Black Van Hull Silhouette (x=2..60, y=8..40) ---
    # Rear & Cargo Box Main Hull (x=15..60, y=8..39)
    c.chamfer_rect(14, 8, 60, 39, 2, kur[0])
    # Sloped Armored Cab Nose & Hood on Left (x=2..18, y=15..39)
    for y in range(15, 25):
        nx0 = 3 + max(0, (23 - y))
        c.hline(nx0, 18, y, kur[0])
    c.chamfer_rect(2, 23, 18, 39, 1, kur[0])

    # --- 2) 11px Deep 3/4 Roof Plane & Equipment (x=15..58, y=9..19) ---
    c.chamfer_rect(15, 9, 58, 19, 1, kur[3])
    c.hline(16, 57, 9, kur[4])
    # Structural armored roof ribs, turret hatch & comm radar pod
    for rx in (28, 38, 48):
        c.vline(rx, 10, 18, kur[2])
    # Circular SWAT roof hatch (x=30..36, y=12..16)
    c.rect(30, 12, 36, 16, kur[1])
    c.frame(30, 12, 36, 16, stl[4])
    # Rear satellite/mana sensor box + whip antenna (x=49..55, y=11..16)
    c.rect(49, 11, 55, 16, kur[2])
    c.hline(50, 54, 12, stl[4])
    c.vline(53, 3, 11, stl[3])

    # Blazing Blue-and-Crimson Emergency Roof Lightbar (x=17..26, y=6..10)
    c.rect(17, 6, 26, 10, kur[0])
    c.rect(18, 7, 21, 9, blu[4])      # Sapphire police strobe left
    c.px(19, 7, whi[6])
    c.px(20, 8, gls[6])
    c.rect(22, 7, 25, 9, red[4])      # Crimson alert strobe right
    c.px(24, 7, whi[6])
    c.px(23, 8, red[5])

    # Crisp 1px roof cant-rail highlight (y=19)
    c.hline(16, 58, 19, stl[4])

    # --- 3) 3/4 Sloped Armored Hood, Bull-Bar & Ballistic Windshield (x=3..20, y=13..38) ---
    # Angled Ballistic Windshield & Left Driver Side Armor Window (y=13..24)
    for y in range(13, 23):
        wx0 = 7 + max(0, (21 - y))
        c.hline(wx0, 15, y, gls[2])
    c.line(10, 21, 14, 15, whi[6])    # diagonal windshield reflection!
    # Driver side armored cab window (x=16..24, y=21..26)
    c.rect(16, 21, 24, 26, gls[1])
    c.frame(16, 21, 24, 26, kur[1])
    c.line(18, 25, 21, 22, gls[5])

    # 3/4 Armored Hood Top Plane (x=4..14, y=22..26)
    c.rect(4, 23, 14, 26, kur[3])
    c.hline(5, 13, 23, stl[4])
    # Heavy Front Bull-Bar Bumper, Grille & Blazing LED Headlights (x=2..9, y=27..37)
    c.rect(2, 27, 8, 37, kur[1])
    c.vline(2, 28, 36, stl[4])        # steel ramming bull-bar
    c.rect(5, 28, 8, 30, gls[6])      # LED headlight
    c.px(6, 29, whi[6])
    c.px(6, 33, org[5])               # amber fog/turn signal

    # --- 4) Side Armored Body Elevation, Gun Ports, SWAT Crest & Sliding Door (y=20..38) ---
    c.rect(9, 27, 59, 37, kur[2])
    c.rect(25, 20, 59, 37, kur[2])
    # Recessed dark armor beltline & 3 ballistic firing-port slits (x=27..56, y=22..25)
    c.hline(26, 58, 27, kur[1])
    for px_port in (29, 39, 49):
        c.rect(px_port, 22, px_port + 5, 24, kur[0])
        c.hline(px_port + 1, px_port + 4, 23, gls[4])
    # Sliding tactical troop door seam (x=27..37, y=20..36)
    c.frame(27, 21, 37, 36, kur[1])
    c.hline(34, 36, 29, ibu[6])       # heavy door latch

    # Crisp Blue-and-White Hunter Response Tactical Stripe & Stencil along flank (y=29..31)
    c.hline(16, 57, 29, blu[4])
    c.hline(16, 57, 30, nav[3])
    c.hline(41, 49, 29, whi[6])       # "RED-GATE UNIT" stencil
    c.px(58, 28, red[4])              # rear brake taillight
    c.px(58, 29, red[5])

    # Diamond-plate steel running board step (y=37..38)
    c.hline(19, 47, 37, stl[3])

    # --- 5) Heavy Flared Wheel Arches & Deep-Tread Tactical Tires ---
    for wx in (14, 49):
        # Flared trapezoidal wheel arch
        c.chamfer_rect(wx - 5, 32, wx + 5, 39, 2, kur[0])
        # Heavy tactical tire & brushed alloy armored hubcap (cx=wx, cy=38)
        c.ellipse(float(wx), 38.5, 4.5, 4.5, kur[0])
        c.ellipse(float(wx), 38.5, 3.6, 3.6, kur[1])
        c.ellipse(float(wx), 38.5, 2.1, 2.1, stl[4])
        c.px(wx, 38, ibu[6])

    return c


# ---------------------------------------------------------------------------
# 2. hg-w02-red-tur (2x3 = 32x48, Class A)
# Automated tripod sentry turret with glowing blue targeting optics.
# ---------------------------------------------------------------------------
def make_red_tur() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    whi, gls, tel, blu, org, red, asp = (
        R["white"], R["glass"], R["teal"], R["blue"], R["orange"], R["red"], R["asphalt"]
    )

    # Ground contact shadow
    c.ellipse(16.0, 44.5, 13.0, 2.5, asp[0])

    # --- 1) Anchored 3-Leg Armored Spider-Tripod Base (x=2..29, y=28..45) ---
    # Left Front Spider Leg
    c.line(12, 29, 4, 39, kur[0])
    c.line(12, 30, 5, 39, stl[4])
    c.rect(2, 39, 6, 44, kur[1])
    c.hline(3, 5, 43, org[4])
    # Right Front Spider Leg
    c.line(19, 29, 27, 39, kur[0])
    c.line(19, 30, 26, 39, stl[3])
    c.rect(25, 39, 29, 44, kur[1])
    c.hline(26, 28, 43, org[4])
    # Center Heavy Anchor Spade Leg
    c.rect(14, 30, 17, 45, kur[0])
    c.vline(15, 31, 44, stl[4])
    c.hline(13, 18, 44, ibu[6])

    # Azimuth Rotary Servo Ring & Mana-Cell Drum Magazine (x=10..21, y=24..31)
    c.chamfer_rect(10, 24, 21, 31, 1, kur[0])
    c.rect(11, 25, 20, 27, stl[3])
    c.hline(12, 19, 28, gls[5])       # mana ammo feed belt glow!

    # --- 2) Rotating Armored Sentry Weapon Pod (x=8..26, y=7..24) ---
    c.chamfer_rect(8, 7, 26, 24, 2, kur[0])
    # 6px deep 3/4 Sloped Top Armor Carapace (y=8..13)
    c.chamfer_rect(9, 8, 25, 13, 1, kur[3])
    c.hline(10, 24, 8, stl[4])
    c.rect(18, 9, 23, 11, org[4])     # tactical autonomous unit stencil
    c.hline(9, 25, 13, ibu[6])

    # Pod Side/Front Housing & Battery Core (y=14..23)
    c.rect(9, 14, 25, 23, kur[2])
    c.rect(19, 16, 24, 21, kur[1])
    c.hline(20, 23, 18, tel[5])

    # --- 3) Glowing Blue Targeting Optics Dome & Twin Mana-Pulse Barrels ---
    # Upper-Left Optical Sensor Pod (x=9..16, y=10..15)
    c.rect(9, 10, 16, 15, kur[0])
    c.rect(10, 11, 13, 14, blu[4])
    c.rect(11, 12, 12, 13, gls[6])
    c.px(11, 12, whi[6])              # primary sapphire targeting eye!
    c.px(15, 12, red[5])              # red laser rangefinder diode

    # Twin Heavy Mana-Pulse Barrels projecting forward-left (x=1..14, y=16..22)
    # Upper Barrel
    c.rect(2, 16, 14, 18, kur[0])
    c.hline(3, 13, 17, stl[4])
    c.hline(5, 10, 17, gls[6])        # glowing cyan barrel cooling rail!
    c.px(1, 17, whi[6])               # muzzle flash suppressor tip
    # Lower Barrel
    c.rect(3, 19, 14, 21, kur[0])
    c.hline(4, 13, 20, stl[3])
    c.hline(6, 11, 20, gls[5])

    return c


# ---------------------------------------------------------------------------
# 3. hg-w02-red-blk (4x2 = 64x32, Class B)
# Heavy beveled concrete jersey barrier with yellow reflective stripes.
# ---------------------------------------------------------------------------
def make_red_blk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    con, pav, kur, stl = R["concrete"], R["pavement"], R["kuro"], R["steel"]
    org, whi, asp = R["orange"], R["white"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(3, 28, 61, 30, 1, asp[0])
    c.hline(5, 59, 31, asp[1])

    # Steel Rebar Crane Lifting Loops on Top Crest (x=15..18 & x=45..48, y=4..6)
    for lx in (15, 45):
        c.frame(lx, 4, lx + 3, 6, stl[3])
        c.hline(lx + 1, lx + 2, 4, stl[5])

    # --- 1) Authentic 3/4 K-Rail Concrete Jersey Barrier Profile (x=2..61, y=6..28) ---
    # 5px Deep Narrow 3/4 Top Crest Plane (x=5..58, y=6..10)
    c.chamfer_rect(5, 6, 58, 10, 1, con[1])
    c.rect(6, 7, 57, 9, con[5])
    c.hline(6, 57, 7, con[6])         # sunlit top-back edge
    c.hline(6, 57, 10, whi[5])        # crisp front-top concrete bevel!

    # Upper Vertical Stem Face (x=5..58, y=11..18)
    c.rect(5, 11, 58, 18, con[0])
    c.rect(6, 11, 57, 18, con[3])
    c.vline(6, 11, 18, con[4])

    # Outward-Flared Sloped Lower Jersey Skirt (y=19..24, widening from x=5..58 to x=2..61!)
    for idx, y in enumerate(range(19, 25)):
        flare = min(3, (idx + 2) // 2)
        x0, x1 = 5 - flare, 58 + flare
        c.hline(x0, x1, y, con[0])
        c.hline(x0 + 1, x1 - 1, y, con[4] if idx < 3 else con[3])
        c.px(x0 + 1, y, con[5])

    # Wide Vertical Concrete Footing & Forklift Scupper Slots (x=2..61, y=25..28)
    c.rect(2, 25, 61, 28, con[0])
    c.rect(3, 25, 60, 27, con[2])
    c.hline(3, 60, 25, con[4])
    # Twin dark forklift/drainage slots under base
    c.rect(16, 26, 23, 28, asp[0])
    c.rect(40, 26, 47, 28, asp[0])

    # Precast Concrete Segment Seam & Subtle Weathering Pits
    c.vline(31, 7, 27, con[1])
    c.vline(32, 7, 27, con[4])
    for px_c, py_c in [(11, 13), (25, 22), (38, 15), (52, 21)]:
        c.px(px_c, py_c, con[2])

    # --- 2) Bolted Yellow-and-Black Reflective Hazard Chevron Plaques (y=13..17) ---
    for px0, px1 in ((9, 27), (36, 54)):
        c.rect(px0, 13, px1, 17, kur[0])
        for x in range(px0 + 1, px1):
            for y in range(14, 17):
                stripe = (((x - y) // 2) % 2 == 0)
                c.px(x, y, org[5] if (stripe and y == 14) else (org[4] if stripe else kur[1]))

    return c


# ---------------------------------------------------------------------------
# 4. hg-w02-red-srn (2x3 = 32x48, Class A)
# Tall emergency alert pole flashing a bright crimson beacon light.
# ---------------------------------------------------------------------------
def make_red_srn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi, red, org, gls, asp = R["coolwhite"], R["white"], R["red"], R["orange"], R["glass"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(6, 44, 26, 46, 2, asp[0])
    c.hline(8, 24, 47, asp[1])

    # --- 1) Heavy Hazard-Striped Bollard Base Pedestal (x=8..23, y=34..45) ---
    c.chamfer_rect(8, 34, 23, 45, 2, kur[0])
    c.rect(9, 35, 22, 37, stl[4])     # 3/4 top cap of concrete/steel base
    c.hline(9, 22, 37, whi[5])
    for y in range(38, 44):
        for x in range(9, 23):
            stripe = (((x + y) // 2) % 2 == 0)
            c.px(x, y, org[4] if stripe else kur[1])
    c.hline(8, 23, 44, kur[1])

    # --- 2) Galvanized Steel Pole & Red Emergency Alarm Box (x=14..17, y=10..35) ---
    c.rect(14, 10, 17, 35, kur[0])
    c.vline(15, 10, 35, ibu[6])
    c.vline(16, 10, 35, stl[3])

    # Mounted Red Emergency Override Call Box (x=11..20, y=22..30)
    c.rect(11, 22, 20, 30, red[0])
    c.rect(12, 23, 19, 29, red[3])
    c.hline(12, 19, 23, red[4])       # 3/4 top hood of box
    c.rect(14, 25, 17, 27, whi[6])    # break-glass panic button
    c.px(15, 26, red[5])

    # Twin Lateral PA Civil-Defense Siren Horns (x=5..13 & x=18..26, y=12..18)
    # Left Horn flared outward
    c.rect(10, 14, 14, 16, stl[3])
    c.rect(5, 12, 10, 18, kur[0])
    c.rect(6, 13, 9, 17, cwh[4])
    c.vline(6, 13, 17, kur[2])        # dark horn throat opening
    # Right Horn flared outward
    c.rect(17, 14, 21, 16, stl[3])
    c.rect(21, 12, 26, 18, kur[0])
    c.rect(22, 13, 25, 17, cwh[3])
    c.vline(25, 13, 17, kur[1])

    # --- 3) Caged Blazing Crimson Rotary Emergency Beacon at Apex (x=10..21, y=1..11) ---
    # Chrome beacon base collar (y=9..11)
    c.rect(11, 9, 20, 11, kur[1])
    c.hline(12, 19, 10, ibu[6])

    # Crimson Glass Dome & Blazing Core (x=11..20, y=2..9)
    c.chamfer_rect(11, 2, 20, 9, 2, red[1])
    c.chamfer_rect(12, 3, 19, 8, 1, red[3])
    c.rect(13, 4, 18, 7, red[4])
    c.rect(14, 4, 16, 6, red[5])
    c.rect(14, 5, 15, 6, whi[6])      # blinding rotary strobe core!
    # Protective wire guard ribs & subtle red halo ticks
    c.hline(11, 20, 6, red[2])
    c.px(9, 5, red[4])
    c.px(22, 5, red[4])
    c.px(15, 0, red[4])

    return c


# ---------------------------------------------------------------------------
# 5. hg-w02-red-tnt (4x3 = 64x48, Class A)
# Inflatable white-and-red emergency medical response shelter.
# ---------------------------------------------------------------------------
def make_red_tnt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur, stl = R["kuro"], R["steel"]
    cwh, whi = R["coolwhite"], R["white"]
    red, mpl, org, gls, asp = R["red"], R["maple"], R["orange"], R["glass"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(3, 43, 61, 46, 2, asp[0])

    # --- 1) 3/4 Arched Barrel Roof & Pneumatic Red Structural Ribs (x=3..60, y=3..43) ---
    # Yellow inflatable hazmat decontamination spill berm along perimeter base (y=41..44)
    c.chamfer_rect(3, 41, 60, 44, 1, kur[0])
    c.rect(4, 42, 59, 43, org[4])
    c.hline(5, 58, 42, org[5])

    # Main 3/4 Arched White Shelter Envelope (y=4..41)
    for y in range(4, 24):
        # Smooth barrel-vault arch curve for 3/4 roof + upper side curvature
        dy = (23 - y) / 19.0
        inset = int(round((dy ** 1.7) * 9.0))
        x0, x1 = 4 + inset, 59 - inset
        c.hline(x0, x1, y, cwh[1])
        # Top-left sunlit white vinyl shading across barrel roof
        for x in range(x0 + 1, x1):
            if y < 11:
                col = whi[6] if x < 38 else cwh[5]
            elif y < 18:
                col = cwh[5] if x < 34 else cwh[4]
            else:
                col = cwh[4] if x < 32 else cwh[3]
            c.px(x, y, col)

    # Vertical Front & Lower Side Wall Fabric (x=4..59, y=22..41)
    c.rect(4, 22, 59, 41, cwh[0])
    c.rect(5, 22, 58, 40, cwh[3])
    c.rect(5, 22, 22, 40, cwh[4])     # brighter left wall plane

    # --- 2) Thick Segmented Red Pneumatic Arch Ribs framing the Shelter! ---
    # Front Pneumatic Arch Collar (outer border arch + inner arch) & Rear Roof Rib Bands
    # 3 Transverse Red Pneumatic Roof Arch Bands visible across 3/4 roof plane
    for rx0, rx1 in ((4, 7), (20, 22), (41, 43), (56, 59)):
        for y in range(5, 42):
            dy = max(0.0, (23 - y) / 19.0)
            inset = int(round((dy ** 1.7) * 9.0))
            ax0 = max(4 + inset, rx0 + (inset // 2 if rx0 < 30 else -inset // 2))
            ax1 = min(59 - inset, ax0 + 2)
            if ax0 <= ax1:
                c.hline(ax0, ax1, y, mpl[3] if y > 22 else red[3])
                c.px(ax0, y, red[4])

    # Crisp Front Red Pneumatic Archway Frame spanning top ridge (y=18..22) down left/right jambs!
    c.hline(7, 56, 19, red[2])
    c.hline(6, 57, 20, red[4])
    c.hline(6, 57, 21, mpl[3])

    # Bold Red Emergency Medical Cross Painted on 3/4 Roof Slope (x=28..35, y=8..14)!
    c.rect(30, 8, 33, 14, red[3])
    c.rect(28, 10, 35, 12, red[3])
    c.hline(30, 33, 8, red[4])

    # --- 3) Front Airlock Zippered Vinyl Doorway, Clear PVC Windows & Red Crosses (y=22..41) ---
    # Twin Red Medical Cross Emblems flanking the airlock door
    for cx_m in (12, 49):
        c.rect(cx_m, 26, cx_m + 2, 32, red[3])
        c.rect(cx_m - 2, 28, cx_m + 4, 30, red[3])
        c.px(cx_m + 1, 29, red[4])

    # Central Zippered Airlock Flap & Dual Translucent Blue-Tinted PVC Inspection Windows (x=22..41, y=23..41)
    c.rect(22, 23, 41, 41, kur[1])
    c.rect(23, 24, 40, 41, cwh[4])
    c.vline(31, 24, 41, kur[0])       # heavy center airlock zipper seam!
    c.vline(32, 24, 41, stl[3])
    # Left & Right clear PVC airlock windows
    for wx0 in (25, 34):
        c.rect(wx0, 26, wx0 + 4, 32, gls[3])
        c.frame(wx0, 26, wx0 + 4, 32, stl[2])
        c.line(wx0 + 1, 30, wx0 + 3, 27, whi[6])

    # Orange air-pump inflation hose valve at front-left base (x=7..11, y=38..42)
    c.rect(8, 38, 10, 40, kur[1])
    c.px(9, 39, org[5])

    return c


# ---------------------------------------------------------------------------
# 6. hg-w02-red-amm (3x2 = 48x32, Class C)
# Reinforced dark-gray ammo crates stamped with glowing cyan emblems.
# ---------------------------------------------------------------------------
def make_red_amm() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    whi, gls, tel, blu, org, asp = R["white"], R["glass"], R["teal"], R["blue"], R["orange"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(3, 28, 46, 30, 2, asp[0])
    c.hline(5, 44, 31, asp[1])

    # --- 1) Rear-Right Open Mana-Cartridge Ammo Crate showing Glowing Rounds! (x=22..45, y=6..25) ---
    c.chamfer_rect(22, 6, 45, 25, 1, kur[0])
    # Open 3/4 Crate Rim & Cellular Matrix of Glowing Cyan-Tipped Mana Shells (y=7..15)
    c.rect(23, 7, 44, 15, stl[3])
    c.rect(25, 8, 42, 14, kur[0])
    # 2x5 rack of brass-and-cyan mana-piercing rounds visible inside!
    for ry in (9, 12):
        for rx in range(26, 42, 3):
            c.px(rx, ry, whi[6])      # glowing mana warhead tip
            c.px(rx + 1, ry, gls[6])
            c.px(rx, ry + 1, org[4])  # brass cartridge casing
            c.px(rx + 1, ry + 1, blu[4])
    c.hline(23, 44, 15, ibu[6])
    # Front face of rear crate (y=16..24)
    c.rect(23, 16, 44, 24, kur[2])
    c.rect(35, 18, 41, 22, kur[1])
    c.hline(36, 40, 20, gls[6])       # cyan caliber stencil

    # --- 2) Primary Front Sealed Heavy Armored Munition Crate (x=3..33, y=11..29) ---
    c.chamfer_rect(3, 11, 33, 29, 1, kur[0])
    # 7px deep 3/4 Ribbed Dark-Steel Lid Plane (y=12..18)
    c.rect(4, 12, 32, 18, stl[2])
    c.hline(4, 32, 12, stl[4])
    # Reinforced steel corner plates & recessed ribs on lid
    for rx in (9, 15, 21, 27):
        c.vline(rx, 13, 17, kur[2])
        c.vline(rx + 1, 13, 17, stl[3])
    for cx0 in (4, 29):
        c.rect(cx0, 12, cx0 + 3, 14, stl[4])
        c.rect(cx0, 16, cx0 + 3, 18, stl[4])
    c.hline(4, 32, 18, ibu[6])

    # Front Armored Elevation, Heavy Clasp Latches & Glowing Cyan Mana-Bullet Emblem (y=19..28)
    c.rect(4, 19, 32, 28, kur[2])
    c.hline(4, 32, 19, kur[0])
    c.vline(4, 19, 28, stl[3])
    # Twin silver toggle latches (x=8..9 & x=27..28)
    for lx in (8, 27):
        c.rect(lx, 18, lx + 1, 21, whi[6])
        c.px(lx, 22, stl[4])
    # Rope/steel side grab handle glimpse on left
    c.vline(5, 22, 25, org[4])

    # Stamped Glowing Cyan Mana-Crystal & Cartridge Emblem in Center (x=13..23, y=21..26)
    c.rect(13, 21, 23, 26, kur[1])
    c.frame(13, 21, 23, 26, blu[3])
    c.hline(15, 20, 23, gls[6])       # glowing cyan bullet silhouette
    c.px(21, 23, whi[6])
    c.hline(15, 19, 24, tel[5])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w02-red-snd (4x2 = 64x32, Class B)
# Stacked olive tactical sandbags protecting an urban firing line.
# ---------------------------------------------------------------------------
def make_red_snd() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    mos, mid = R["moss"], R["midori"]
    kur, stl, cha, asp = R["kuro"], R["steel"], R["cha"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(3, 28, 61, 30, 2, asp[0])
    c.hline(6, 58, 31, asp[1])

    # Helper to draw an individual plump 3/4 tied olive tactical sandbag!
    def draw_sandbag(bx0: int, by0: int, bw: int = 12, bh: int = 6, shade: int = 0) -> None:
        bx1 = bx0 + bw - 1
        by1 = by0 + bh - 1
        c.chamfer_rect(bx0, by0, bx1, by1, 1, mos[0])
        # 3/4 Rounded Top Belly of Sandbag
        top_col = mid[5 - shade]
        hi_col = mid[6 - shade]
        mid_col = mos[3 - min(1, shade)]
        low_col = mos[1]
        c.rect(bx0 + 1, by0 + 1, bx1 - 2, by0 + 2, top_col)
        c.hline(bx0 + 2, bx1 - 3, by0 + 1, hi_col)
        # Front curved bulge & bottom crease shadow
        c.rect(bx0 + 1, by0 + 3, bx1 - 2, by1 - 1, mid_col)
        c.hline(bx0 + 2, bx1 - 2, by1 - 1, low_col)
        # Cinched cord tie & flared burlap ear on right end of bag!
        c.vline(bx1 - 2, by0 + 1, by1 - 1, cha[5])
        c.rect(bx1 - 1, by0 + 2, bx1, by1 - 2, top_col)

    # --- Course 1 (Bottom Foundation Row: 5 full sandbags across x=2..61, y=22..28) ---
    for i, sx in enumerate((2, 14, 26, 38, 50)):
        draw_sandbag(sx, 22, 12, 7, shade=1 if i % 2 else 0)

    # --- Course 2 (Staggered Middle Row: x=5..58, y=17..23) ---
    for i, sx in enumerate((4, 16, 28, 40, 49)):
        w = 10 if sx == 49 else 12
        draw_sandbag(sx, 17, w, 6, shade=0 if i % 2 else 1)

    # --- Course 3 (Upper Breastwork Row: x=3..59, y=12..18) ---
    for sx in (3, 15, 37, 48):
        draw_sandbag(sx, 12, 12, 6, shade=0)
    # Center Rifleman Embrasure Support Plate inside firing notch (x=27..37, y=12..17)
    c.rect(27, 13, 37, 17, kur[1])
    c.hline(27, 37, 13, stl[4])       # steel bipod rest plate!

    # --- Course 4 (Top Left & Right Firing Parapet Cap Bags, leaving Center Embrasure Open! y=7..13) ---
    draw_sandbag(5, 7, 12, 6, shade=0)
    draw_sandbag(16, 8, 11, 5, shade=0)
    draw_sandbag(38, 8, 11, 5, shade=0)
    draw_sandbag(47, 7, 12, 6, shade=0)

    return c


# ---------------------------------------------------------------------------
# 8. hg-w02-red-shd (3x2 = 48x32, Class B)
# Metal rack lined with transparent reinforced ballistic shields.
# ---------------------------------------------------------------------------
def make_red_shd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    whi, gls, blu, org, asp = R["white"], R["glass"], R["blue"], R["orange"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(3, 28, 45, 30, 2, asp[0])
    c.hline(5, 43, 31, asp[1])

    # --- 1) Wheeled Dark-Steel A-Frame Deployment Rack (x=3..44, y=10..29) ---
    # Rear upper crossbar behind shields
    c.hline(5, 42, 11, kur[2])
    # Base steel rails, divider slots & caster wheels (y=24..29)
    c.rect(3, 24, 44, 27, kur[0])
    c.hline(4, 43, 25, stl[4])
    c.hline(4, 43, 26, kur[2])
    for wx in (5, 41):
        c.rect(wx, 28, wx + 2, 29, kur[1])
    # Left & Right upright steel rack side frames (x=3..5 & x=42..44, y=10..27)
    for rx in (3, 42):
        c.rect(rx, 10, rx + 2, 27, kur[0])
        c.vline(rx + 1, 11, 26, stl[4])
        c.px(rx + 1, 10, org[5])

    # --- 2) 4 Curved Reinforced Polycarbonate SWAT/Hunter Ballistic Shields (y=4..26) ---
    shield_xs = [6, 15, 24, 33]
    for idx, sx in enumerate(shield_xs):
        sx1 = sx + 8
        # Curved 3/4 Riot Shield Outer Rim & Top/Bottom Matte-Kuro Armor Bumpers
        c.chamfer_rect(sx, 4, sx1, 26, 1, kur[0])
        # 3px 3/4 Curved Top Armor Cap (y=5..7)
        c.rect(sx + 1, 5, sx1 - 1, 7, kur[3])
        c.hline(sx + 1, sx1 - 1, 5, stl[4])
        # Thick Translucent-Look Sapphire Polycarbonate Shield Body (y=8..22)
        c.rect(sx + 1, 8, sx1 - 1, 22, gls[2])
        c.vline(sx + 1, 8, 22, gls[4])
        # Reinforced armored viewport visor frame at eye level (y=9..12)
        c.frame(sx + 1, 9, sx1 - 1, 12, kur[2])
        c.rect(sx + 2, 10, sx1 - 2, 11, gls[5])
        # Crisp diagonal ballistic polycarbonate specular reflection!
        c.line(sx + 2, 20, sx1 - 2, 14, gls[5])
        c.line(sx + 2, 19, sx + 5, 16, whi[6])
        # Bold white/blue "HUNTER / SWAT" tactical stencil band across mid-shield (y=15..16)
        c.hline(sx + 2, sx1 - 2, 15, blu[4])
        c.hline(sx + 2, sx1 - 3, 16, whi[6])
        # Bottom rubberized kick-bumper (y=23..25)
        c.rect(sx + 1, 23, sx1 - 1, 25, kur[2])

    # Front retaining lock bar across lower rack (y=23)
    c.hline(4, 43, 23, ibu[6])

    return c


# ---------------------------------------------------------------------------
# 9. hg-w02-red-com (3x2 = 48x32, Class B)
# Rugged fold-out military field desk with encrypted radios.
# ---------------------------------------------------------------------------
def make_red_com() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    mos, mid = R["moss"], R["midori"]
    whi, gls, tel, org, red, asp = R["white"], R["glass"], R["teal"], R["orange"], R["red"], R["asphalt"]

    # Ground contact shadow
    c.chamfer_rect(4, 28, 44, 30, 2, asp[0])

    # --- 1) Fold-Out Tubular Scissor Steel Legs & Lower Radio Battery Crate (y=18..29) ---
    # Left X-folding tubular legs (x=5..12, y=19..29)
    c.line(5, 19, 12, 29, kur[0])
    c.line(6, 19, 12, 28, stl[4])
    c.line(12, 19, 5, 29, kur[0])
    c.line(11, 19, 5, 28, stl[3])
    # Right X-folding tubular legs (x=35..42, y=19..29)
    c.line(35, 19, 42, 29, kur[0])
    c.line(36, 19, 42, 28, stl[4])
    c.line(42, 19, 35, 29, kur[0])
    c.line(41, 19, 35, 28, stl[3])

    # Heavy olive battery power unit resting on lower stretcher bar (x=17..30, y=22..28)
    c.hline(9, 38, 26, kur[2])
    c.rect(18, 21, 29, 27, kur[0])
    c.rect(19, 22, 28, 26, mos[2])
    c.hline(20, 23, 24, org[5])
    c.px(26, 24, tel[5])

    # --- 2) Rugged Olive-Drab & Steel Fold-Out Field Tabletop (x=3..44, y=10..19) ---
    c.chamfer_rect(3, 10, 44, 19, 1, kur[0])
    # 7px deep 3/4 Olive-Drab Armored Worktop (y=11..17)
    c.rect(4, 11, 43, 17, mos[2])
    c.hline(4, 43, 11, mos[4])
    c.vline(4, 11, 17, mid[5])
    # Reinforced steel corner latches on field desk
    for cx0 in (4, 41):
        c.rect(cx0, 11, cx0 + 2, 12, stl[4])
        c.rect(cx0, 16, cx0 + 2, 18, stl[4])
    c.hline(7, 40, 17, mid[5])
    c.hline(4, 43, 18, kur[2])

    # --- 3) Twin Heavy Encrypted Military Transceiver Radios & Whip Antennas (y=1..16) ---
    # Tall twin whip antennas on left & center-right (y=1..9)
    c.vline(8, 1, 8, kur[1])
    c.px(8, 0, red[4])
    c.vline(21, 2, 8, stl[4])
    c.px(21, 1, gls[6])

    # Left Heavy Military Manpack Transceiver Radio (x=6..22, y=6..15)
    c.chamfer_rect(6, 6, 22, 15, 1, kur[0])
    c.rect(7, 7, 21, 9, mos[3])       # 3/4 olive radio top with carry guard handles
    c.hline(7, 21, 7, mid[5])
    c.rect(7, 10, 21, 14, kur[2])     # front encrypted frequency panel
    # Glowing green/teal frequency matrix & rotary tuning dials
    c.rect(8, 11, 14, 13, tel[1])
    c.hline(9, 13, 12, tel[5])
    c.px(16, 11, stl[5])
    c.px(19, 11, stl[5])
    c.px(19, 13, red[5])              # red "CRYPTO LOCK" LED
    # Coiled black handset & cord resting in front (x=14..18, y=15..16)
    c.hline(14, 18, 16, kur[0])

    # Right Ruggedized Tactical Red-Gate Map Slate & Field Headset (x=25..41, y=9..16)
    c.rect(25, 9, 35, 15, kur[0])
    c.rect(26, 10, 34, 14, gls[0])
    c.hline(27, 33, 11, gls[5])
    c.rect(29, 12, 31, 13, red[4])    # red gate breach zone!
    # Tactical headset on far right (x=37..41, y=12..15)
    c.hline(38, 40, 12, kur[1])
    c.px(37, 13, mos[3])
    c.px(41, 13, mos[3])
    c.px(38, 14, org[5])

    return c


# ---------------------------------------------------------------------------
# 10. hg-w02-red-flr (3x2 = 48x32, Class D, decal=true)
# Flat red emergency flare markers on scorched asphalt decal (100% binary alpha).
# ---------------------------------------------------------------------------
def make_red_flr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tar, asp, pav = R["tarmac"], R["asphalt"], R["pavement"]
    red, mpl, org, whi = R["red"], R["maple"], R["orange"], R["white"]

    # Flat organic scorched asphalt road patch (x=3..44, y=5..26 — non-rectangular organic edges!)
    c.ellipse(23.5, 15.5, 19.5, 9.8, tar[2])
    c.ellipse(17.0, 14.5, 12.0, 7.5, tar[1])
    c.ellipse(30.0, 17.0, 12.5, 7.2, tar[1])

    # Helper to draw a burning road-flare stick + scorched soot pool + warm crimson road reflection
    def draw_road_flare(fx: int, fy: int, dx_dir: int) -> None:
        # Dark scorch & crimson road glow pool on asphalt around burning tip
        tip_x = fx + (5 * dx_dir)
        c.ellipse(float(tip_x), float(fy), 4.8, 2.8, mpl[1])
        c.ellipse(float(tip_x), float(fy), 3.0, 1.8, red[2])
        # Red cardboard/plastic flare casing stick lying flat on asphalt
        x_start, x_end = min(fx, fx + 4 * dx_dir), max(fx, fx + 4 * dx_dir)
        c.hline(x_start, x_end, fy, red[3])
        c.hline(x_start, x_end, fy + 1, mpl[2])
        c.px(fx, fy, pav[2])          # grey striker end cap
        # Blazing magnesium flare flame & white-hot sparks at tip!
        c.rect(tip_x - 1, fy - 1, tip_x + 1, fy + 1, red[4])
        c.px(tip_x, fy, whi[6])
        c.px(tip_x, fy - 1, org[5])
        c.px(tip_x + dx_dir, fy - 1, red[5])
        # Ash/smoke trail wisps drifting upper-right
        c.px(tip_x + 1, fy - 2, pav[3])
        c.px(tip_x + 2, fy - 3, tar[4])

    # 3 Dropped Emergency Road Flares marking the Red-Gate Perimeter!
    draw_road_flare(10, 13, 1)
    draw_road_flare(31, 11, -1)
    draw_road_flare(23, 19, 1)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w02-red-van", 4, 3, "Class A", make_red_van),
    ("hg-w02-red-tur", 2, 3, "Class A", make_red_tur),
    ("hg-w02-red-blk", 4, 2, "Class B", make_red_blk),
    ("hg-w02-red-srn", 2, 3, "Class A", make_red_srn),
    ("hg-w02-red-tnt", 4, 3, "Class A", make_red_tnt),
    ("hg-w02-red-amm", 3, 2, "Class C", make_red_amm),
    ("hg-w02-red-snd", 4, 2, "Class B", make_red_snd),
    ("hg-w02-red-shd", 3, 2, "Class B", make_red_shd),
    ("hg-w02-red-com", 3, 2, "Class B", make_red_com),
    ("hg-w02-red-flr", 3, 2, "Class D (decal)", make_red_flr),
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
    cols, rows = 5, 2
    cell_w, cell_h = 300, 330
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG02 Gate Control & Urban Raid - Batch hg02_b02 Red-Gate Emergency Blockade & SWAT (4x QA + 1x | hunter-gate.json)",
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
        stage_y = y0 + 10 + (260 - sp4.height) // 2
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
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 47, 62, 255), outline=(86, 100, 126, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w02-", "")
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
