#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for HG02 batch hg02_b01.

World: hunter_gate / Slug: hg02_gate_control_urban_raid / Batch: hg02_b01
Title: 게이트 통제선·현장 작전 본부 (10)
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
# 1. hg-w02-ctl-pyl (2x3 = 32x48, Class A)
# Tripod field pylon emitting a steady cyan stabilizing field beam.
# ---------------------------------------------------------------------------
def make_ctl_pyl() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    whi, gls, tel, blu, nav, org, asp = (
        R["white"], R["glass"], R["teal"], R["blue"], R["navy"], R["orange"], R["asphalt"]
    )

    # Ground contact shadow
    c.ellipse(15.5, 44.5, 13.0, 2.5, asp[0])

    # --- 1) Deployed 3-Leg Armored Stabilizer Outriggers (x=2..29, y=32..45) ---
    # Left Outrigger Leg
    c.line(11, 33, 3, 43, kur[0])
    c.line(11, 34, 4, 43, stl[4])
    c.rect(2, 43, 6, 45, kur[1])
    c.hline(3, 5, 43, org[4])
    # Right Outrigger Leg
    c.line(20, 33, 28, 43, kur[0])
    c.line(20, 34, 27, 43, stl[3])
    c.rect(25, 43, 29, 45, kur[1])
    c.hline(26, 28, 43, org[4])
    # Center-Front Outrigger Foot
    c.rect(14, 38, 17, 46, kur[0])
    c.rect(14, 43, 17, 45, stl[4])
    c.hline(14, 17, 44, org[5])

    # --- 2) Central Navy-and-Titanium Mana Stabilizer Column (x=9..22, y=10..39) ---
    c.chamfer_rect(9, 10, 22, 39, 2, kur[0])
    # Upper & Lower Navy-Armored Collars
    c.rect(10, 11, 21, 15, nav[2])
    c.hline(10, 21, 11, nav[4])
    c.rect(10, 33, 21, 38, nav[2])
    c.hline(10, 21, 33, stl[5])

    # Exposed Vertical Glowing Cyan Mana-Crystal Stabilizer Core (x=10..21, y=16..32)
    c.rect(10, 16, 21, 32, kur[1])
    c.vline(10, 16, 32, stl[4])
    c.vline(21, 16, 32, stl[2])
    c.rect(12, 16, 19, 32, blu[3])
    c.rect(14, 16, 17, 32, gls[6])
    c.vline(15, 17, 31, whi[6])       # blazing vertical mana filament!
    # 3 Magnetic Containment Rings clamping around crystal core
    for ry in (19, 24, 29):
        c.hline(10, 21, ry, ibu[6])
        c.hline(10, 21, ry + 1, kur[1])

    # --- 3) 3-Prong Crown Emitter Dish & Vertical Stabilizing Field Beam (y=0..11) ---
    # 3/4 Emitter Dish Collar (x=8..23, y=7..11)
    c.ellipse(15.5, 9.0, 7.5, 2.5, stl[4])
    c.ellipse(15.5, 9.0, 5.0, 1.5, gls[6])
    # 3 Emitter Prongs curving up at W, E, N
    c.vline(8, 4, 9, ibu[6])
    c.px(9, 3, whi[6])
    c.vline(23, 4, 9, stl[4])
    c.px(22, 3, gls[6])
    # Steady Vertical Cyan Stabilizing Field Beam & Concentric Field Rings!
    c.rect(14, 0, 17, 9, gls[5])
    c.rect(15, 0, 16, 9, whi[6])
    c.ellipse_ring(15.5, 5.0, 9.5, 2.2, tel[5], steps=36)
    c.ellipse_ring(15.5, 2.0, 6.5, 1.5, gls[6], steps=28)

    return c


# ---------------------------------------------------------------------------
# 2. hg-w02-ctl-tnt (4x3 = 64x48, Class A)
# Navy-and-white pop-up tactical command canopy with table and screens.
# ---------------------------------------------------------------------------
def make_ctl_tnt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi = R["coolwhite"], R["white"]
    nav, blu, gls, tel, org, red, asp = (
        R["navy"], R["blue"], R["glass"], R["teal"], R["orange"], R["red"], R["asphalt"]
    )

    # Ground contact shadow under tent footprint & command table
    c.chamfer_rect(3, 42, 61, 46, 2, asp[0])

    # --- 1) Rear Telescoping Canopy Legs & Rolled Back Curtain (y=18..38) ---
    c.rect(7, 18, 8, 37, stl[3])
    c.rect(55, 18, 56, 37, stl[2])
    # Semi-enclosed navy rear fabric windbreak panel (x=9..54, y=18..28)
    c.rect(9, 18, 54, 27, nav[0])
    c.rect(10, 19, 53, 26, nav[1])

    # --- 2) Interior Tactical Command Folding Table & Screens (x=11..52, y=22..41) ---
    # Folding steel table legs
    c.rect(13, 33, 14, 41, kur[1])
    c.rect(49, 33, 50, 41, kur[1])
    # 3/4 Tactical Folding Table Top & Navy Tablecloth Banner (x=11..52, y=26..36)
    c.rect(11, 26, 52, 36, kur[0])
    c.rect(12, 27, 51, 31, stl[4])    # 5px 3/4 tabletop
    # Front hanging Association navy table banner (y=32..36)
    c.rect(12, 32, 51, 36, nav[2])
    c.hline(12, 51, 32, whi[6])
    c.rect(28, 33, 35, 35, blu[4])    # Hunter Association crest on front drape
    c.hline(30, 33, 34, whi[6])

    # Twin Rugged Gate-Monitoring Laptops & Tactical Map on Table (y=21..30)
    # Laptop 1 (Left, x=15..24, y=22..29)
    c.rect(15, 22, 24, 27, kur[0])
    c.rect(16, 23, 23, 26, gls[1])
    c.hline(17, 22, 24, gls[6])       # gate wave readout
    c.px(20, 25, red[4])
    c.rect(15, 28, 24, 29, stl[3])
    # Center Unrolled Gate Sector Map + Markers (x=26..37, y=28..30)
    c.rect(26, 28, 37, 30, whi[5])
    c.px(31, 29, blu[4])
    c.px(34, 29, red[4])
    # Laptop 2 & Field Radio (Right, x=39..48, y=22..29)
    c.rect(39, 22, 46, 27, kur[0])
    c.rect(40, 23, 45, 26, tel[2])
    c.hline(41, 44, 24, whi[6])
    c.vline(49, 20, 28, kur[1])       # radio whip antenna
    c.rect(48, 26, 50, 29, kur[2])
    c.px(49, 27, org[5])

    # --- 3) Pitched 3/4 Navy-and-White Pop-Up Command Canopy Roof (x=2..61, y=2..19) ---
    # Pyramid/hipped 3/4 canopy roof tapering from eave (x=2..61, y=14) to ridge peak (x=24..39, y=2)
    for y in range(2, 15):
        t = (14 - y)
        inset = int(round(t * 1.65))
        x0, x1 = 2 + inset, 61 - inset
        c.hline(x0, x1, y, nav[0])
        for x in range(x0 + 1, x1):
            # Crisp alternating Navy-and-White radial tactical canopy gore panels!
            rel = (x - 31.5) / max(1.0, (x1 - x0) / 2.0)
            is_white_stripe = abs(rel) < 0.34
            if is_white_stripe:
                col = whi[6] if rel < 0 else cwh[4]
            else:
                col = nav[3] if rel < -0.34 else nav[2]
            c.px(x, y, col)
    # Apex roof cap (x=28..35, y=2..3)
    c.rect(29, 2, 34, 3, ibu[6])

    # Front Valance Banner of Canopy (x=2..61, y=14..19)
    c.rect(2, 14, 61, 19, nav[0])
    c.hline(3, 60, 14, whi[6])        # crisp front eave ridge highlight
    c.rect(3, 15, 60, 18, nav[2])
    # Center white valance patch with glowing cyan Association wings emblem
    c.rect(21, 15, 42, 18, cwh[5])
    c.hline(24, 39, 16, blu[3])
    c.rect(30, 16, 33, 17, gls[6])
    # Hazard reflective tabs at left & right valance corners
    c.rect(4, 16, 8, 17, org[5])
    c.rect(55, 16, 59, 17, org[4])

    # --- 4) Front Telescoping Aluminum Legs & Sandbag Weights (y=19..45) ---
    for lx in (3, 58):
        c.rect(lx, 19, lx + 2, 43, kur[0])
        c.vline(lx + 1, 19, 42, ibu[6])
        # Heavy orange/black anchor weight bags clamped around foot base (y=40..45)
        c.rect(lx - 1, 40, lx + 3, 44, kur[2])
        c.hline(lx, lx + 2, 41, org[4])

    return c


# ---------------------------------------------------------------------------
# 3. hg-w02-ctl-sns (2x3 = 32x48, Class A)
# High-tech tripod mana-density scanner with glowing telemetry screen.
# ---------------------------------------------------------------------------
def make_ctl_sns() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi, gls, tel, blu, nav, org, asp = (
        R["coolwhite"], R["white"], R["glass"], R["teal"], R["blue"], R["navy"], R["orange"], R["asphalt"]
    )

    # Ground contact shadow
    c.ellipse(15.5, 44.5, 11.5, 2.4, asp[0])

    # --- 1) Precision Survey-Yellow & Steel Tripod Legs (x=4..27, y=24..45) ---
    # Left & Right telescopic legs in hazard-amber & dark steel
    c.line(14, 24, 5, 44, kur[0])
    c.line(15, 24, 6, 44, org[4])
    c.line(17, 24, 26, 44, kur[0])
    c.line(16, 24, 25, 44, org[3])
    # Center front leg
    c.rect(15, 24, 16, 45, kur[1])
    c.vline(15, 25, 43, org[5])
    # Pointed steel foot spikes
    c.px(5, 44, whi[6])
    c.px(26, 44, ibu[6])
    c.px(15, 45, whi[6])

    # --- 2) Chest-Height Glowing Telemetry LCD Tablet clamped to Mast (x=8..23, y=18..25) ---
    c.chamfer_rect(8, 18, 23, 25, 1, kur[0])
    c.hline(9, 22, 18, ibu[6])        # 3/4 tablet bezel top
    c.rect(9, 19, 22, 24, gls[0])
    c.frame(9, 19, 22, 24, gls[5])
    # Live mana-density bar graph & numeric readout
    c.hline(11, 16, 20, whi[6])
    c.hline(11, 19, 22, tel[5])
    c.px(20, 20, org[5])

    # --- 3) Upper High-Tech Mana-Density Sensor Head (x=7..24, y=3..17) ---
    # Whip telemetry antenna on right shoulder (x=23, y=0..6)
    c.vline(23, 1, 6, stl[4])
    c.px(23, 0, gls[6])

    c.chamfer_rect(7, 4, 24, 16, 2, kur[0])
    # 4px deep 3/4 White-and-Navy Top Sensor Carapace (y=5..8)
    c.chamfer_rect(8, 5, 23, 8, 1, cwh[5])
    c.hline(9, 22, 5, whi[6])
    c.rect(12, 6, 19, 7, nav[3])
    # Front Optical Mana-Intake Ring & Sapphire Crystal Aperture (y=9..15)
    c.rect(8, 9, 23, 15, nav[2])
    c.vline(8, 9, 15, cwh[4])
    c.ellipse(15.5, 12.0, 4.2, 3.2, kur[0])
    c.ellipse(15.5, 12.0, 3.0, 2.2, blu[4])
    c.ellipse(15.2, 11.8, 1.8, 1.3, gls[6])
    c.px(14, 11, whi[6])              # crystal lens specular glint!
    # Laser alignment emitter dot on left cheek
    c.px(10, 12, tel[5])
    c.px(21, 12, org[5])

    return c


# ---------------------------------------------------------------------------
# 4. hg-w02-ctl-bar (4x2 = 64x32, Class B)
# Yellow-and-black striped crowd barrier printed with Hunter Control tape.
# ---------------------------------------------------------------------------
def make_ctl_bar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi, nav, blu, gls, org, red, asp = (
        R["coolwhite"], R["white"], R["navy"], R["blue"], R["glass"], R["orange"], R["red"], R["asphalt"]
    )

    # Ground contact shadow under A-frame feet & rail
    c.rect(2, 28, 12, 30, asp[0])
    c.rect(51, 28, 61, 30, asp[0])
    c.hline(12, 51, 29, asp[0])

    # --- 1) Left & Right Heavy A-Frame Steel Stanchion Posts & Rubber Feet (x=3..10 & x=53..60) ---
    for px0 in (5, 55):
        # Wide 3/4 rubberized base foot (y=25..29)
        c.chamfer_rect(px0 - 3, 25, px0 + 5, 29, 1, kur[0])
        c.rect(px0 - 2, 26, px0 + 4, 27, kur[2])
        c.hline(px0 - 1, px0 + 3, 26, org[4])
        # Vertical steel post (y=5..26) with flashing amber warning light on top!
        c.rect(px0, 6, px0 + 2, 26, kur[0])
        c.vline(px0 + 1, 7, 25, stl[4])
        c.rect(px0, 4, px0 + 2, 6, org[5])
        c.px(px0 + 1, 4, whi[6])

    # Vertical steel intermediate grille pickets between upper & lower rails (y=15..22)
    for gx in range(11, 53, 5):
        c.vline(gx, 15, 22, kur[1])
        c.vline(gx + 1, 15, 22, stl[3])

    # --- 2) Upper & Lower Horizontal Yellow-and-Black Striped Barrier Rails ---
    # Upper Heavy 3/4 Barrier Plank (x=3..60, y=8..15)
    c.rect(3, 8, 60, 15, kur[0])
    for x in range(4, 60):
        for y in range(9, 15):
            stripe = (((x + y) // 3) % 2 == 0)
            if y <= 10:  # 2px 3/4 top edge plane
                c.px(x, y, org[5] if stripe else kur[3])
            else:        # front vertical plank face
                c.px(x, y, org[4] if stripe else kur[1])

    # Lower Striped Barrier Rail (x=4..59, y=20..24)
    c.rect(4, 20, 59, 24, kur[0])
    for x in range(5, 59):
        stripe = ((x // 3) % 2 == 0)
        c.px(x, 21, org[5] if stripe else kur[2])
        c.px(x, 22, org[4] if stripe else kur[1])
        c.px(x, 23, org[3] if stripe else kur[0])

    # Taut "HUNTER CONTROL" Yellow Caution Tape Ribbon stretched across middle (y=17..18)
    for x in range(7, 57):
        c.px(x, 17, org[5])
        c.px(x, 18, kur[1] if (x % 3 == 1) else org[4])  # printed black letter ticks!

    # --- 3) Central Hunter Association Gate Warning Sign Plaque (x=22..41, y=7..17) ---
    c.chamfer_rect(22, 7, 41, 17, 1, kur[0])
    c.rect(23, 8, 40, 16, nav[2])
    c.frame(23, 8, 40, 16, cwh[5])
    # Warning red triangle + glowing cyan gate symbol & text bars
    c.px(27, 10, red[5])
    c.hline(26, 28, 11, red[4])
    c.hline(25, 29, 12, red[4])
    c.px(27, 11, whi[6])
    c.hline(31, 38, 10, whi[6])
    c.hline(31, 37, 12, gls[6])
    c.hline(26, 37, 14, org[5])

    return c


# ---------------------------------------------------------------------------
# 5. hg-w02-ctl-brd (3x3 = 48x48, Class A)
# Weatherproof tactical whiteboard listing raid party slots and timer.
# ---------------------------------------------------------------------------
def make_ctl_brd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi, nav, blu, gls, tel, red, org, asp = (
        R["coolwhite"], R["white"], R["navy"], R["blue"], R["glass"],
        R["teal"], R["red"], R["orange"], R["asphalt"]
    )

    # Ground contact shadow
    c.rect(4, 44, 43, 46, asp[0])

    # --- 1) Rugged Outdoor Wheeled Frame & Stabilizer Legs (y=35..45) ---
    for lx in (6, 39):
        c.rect(lx - 2, 40, lx + 3, 43, kur[0])
        c.hline(lx - 1, lx + 2, 41, stl[4])
        c.rect(lx - 2, 44, lx - 1, 45, kur[2])
        c.rect(lx + 2, 44, lx + 3, 45, kur[2])
        c.rect(lx, 35, lx + 1, 40, kur[1])
    c.hline(8, 39, 39, kur[2])

    # --- 2) Weatherproof Canopy Hood & Digital Gate Break Countdown Timer (x=3..44, y=2..10) ---
    c.chamfer_rect(3, 2, 44, 10, 1, kur[0])
    # 5px deep 3/4 Navy-and-Steel Rain Hood Top (y=3..7)
    c.rect(4, 3, 43, 6, nav[2])
    c.hline(4, 43, 3, nav[4])
    c.hline(4, 43, 7, ibu[6])
    # Glowing Red LED "GATE BREAK TIMER" Digital Module (x=15..32, y=5..9)
    c.rect(15, 5, 32, 9, kur[0])
    c.frame(15, 5, 32, 9, stl[4])
    # Crisp red digital digits ("04:18")
    for dx in (17, 20, 25, 28):
        c.rect(dx, 6, dx + 1, 8, red[4])
        c.px(dx, 6, red[5])
    c.px(23, 6, whi[6])
    c.px(23, 8, whi[6])

    # --- 3) Tactical Whiteboard Face with Raid Squad Slots & Map (x=4..43, y=10..35) ---
    c.rect(4, 10, 43, 35, kur[1])
    c.rect(5, 10, 6, 34, stl[4])
    c.rect(41, 10, 42, 34, stl[3])
    # Clean porcelain whiteboard surface (x=7..40, y=10..33)
    c.rect(7, 10, 40, 33, cwh[5])
    c.rect(8, 11, 39, 32, whi[6])

    # Left Column (x=9..24): Color-Coded Magnetic Raid Party Roster Slots!
    c.hline(9, 23, 12, nav[3])        # Header bar ("PARTY A - S/A RANK")
    roster = [
        (15, blu[4], cwh[3]),         # Tank Slot 1
        (18, red[4], cwh[3]),         # Strike DPS Slot 2
        (21, red[3], cwh[3]),         # Mage DPS Slot 3
        (24, tel[4], cwh[3]),         # Healer Slot 4
        (27, org[4], cwh[3]),         # Porter / Scout Slot 5
    ]
    for ry, badge_col, txt_col in roster:
        c.rect(9, ry, 11, ry + 1, badge_col)  # magnetic role badge
        c.hline(13, 21, ry, kur[3])           # hunter name ink
        c.px(23, ry, tel[4])                  # green/teal check mark

    # Vertical divider line
    c.vline(25, 12, 31, cwh[3])

    # Right Column (x=27..38): Drawn Gate Boss Map & Entry Route Arrows
    c.ellipse_ring(33.0, 17.5, 4.0, 3.0, blu[4], steps=24)  # drawn gate vortex
    c.px(33, 17, red[4])                                    # boss X marker
    c.line(28, 26, 32, 21, red[4])                          # red assault vector arrow
    c.rect(28, 28, 37, 30, org[5])                          # yellow caution memo

    # Weatherproof Marker & Magnet Tray (y=33..35)
    c.rect(5, 33, 42, 35, stl[4])
    c.hline(5, 42, 33, ibu[6])
    c.hline(11, 15, 34, kur[1])
    c.hline(18, 21, 34, red[4])

    return c


# ---------------------------------------------------------------------------
# 6. hg-w02-ctl-lgt (2x4 = 32x64, Class A)
# Telescoping portable work-light tower with twin bright LED panels.
# ---------------------------------------------------------------------------
def make_ctl_lgt() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi, gls, org, red, tel, asp = (
        R["coolwhite"], R["white"], R["glass"], R["orange"], R["red"], R["teal"], R["asphalt"]
    )

    # Ground contact shadow
    c.chamfer_rect(3, 59, 29, 62, 2, asp[0])

    # --- 1) Wheeled Ballast Generator Box & 4 Outrigger Stabilizer Jacks (y=45..61) ---
    # Side Outrigger Stabilizer Arms & Jack Pads (x=2..6 & x=25..29, y=54..61)
    for ox0, ox1 in ((2, 7), (24, 29)):
        c.hline(ox0, ox1, 55, kur[1])
        c.hline(ox0, ox1, 56, org[4])
        c.vline(ox0 + 1 if ox0 < 10 else ox1 - 1, 55, 60, stl[4])
        c.rect(ox0, 59, ox0 + 3 if ox0 < 10 else ox1, 61, kur[0])

    # Heavy Ballast Base Cabinet (x=7..24, y=45..59)
    c.chamfer_rect(7, 45, 24, 59, 1, kur[0])
    # 5px deep 3/4 Top Deck of Base Box (y=46..50)
    c.rect(8, 46, 23, 49, org[4])
    c.hline(8, 23, 46, org[5])
    c.hline(8, 23, 50, whi[5])
    # Front Cabinet Elevation with Switch Panel & Louvers (y=51..58)
    c.rect(8, 51, 23, 58, kur[2])
    c.vline(8, 51, 58, kur[3])
    c.rect(10, 52, 15, 55, kur[0])
    c.px(11, 53, tel[5])
    c.px(13, 53, red[4])
    for vy in (53, 55, 57):
        c.hline(17, 21, vy, stl[3])
    # Heavy rubber wheels peeking below cabinet (y=59..61)
    c.rect(8, 59, 10, 61, kur[1])
    c.rect(21, 59, 23, 61, kur[1])

    # --- 2) Tall Telescoping Steel Mast & Coiled Power Cord (y=15..47) ---
    # Lower mast stage (y=31..47)
    c.rect(14, 31, 17, 47, kur[0])
    c.vline(15, 31, 47, stl[4])
    c.vline(16, 31, 47, kur[2])
    c.hline(13, 18, 31, org[4])       # yellow mast locking collar!
    # Upper mast stage (y=15..30)
    c.rect(14, 15, 17, 30, kur[1])
    c.vline(15, 15, 30, ibu[6])
    # Coiled black power cord spiraling down mast
    for cy in range(19, 45, 4):
        c.px(13, cy, kur[1])
        c.px(18, cy + 2, kur[1])

    # --- 3) T-Bar Crossarm & Twin Blazing Wide LED Floodlight Panels (x=2..29, y=3..16) ---
    # Horizontal Steel T-Bar Crossarm (x=6..25, y=14..16)
    c.rect(6, 14, 25, 16, kur[0])
    c.hline(7, 24, 15, stl[4])

    # Twin High-Output LED Panels: Left (x=2..14, y=4..14) & Right (x=17..29, y=4..14)
    for px0, px1 in ((2, 14), (17, 29)):
        c.chamfer_rect(px0, 4, px1, 13, 1, kur[0])
        # 3px 3/4 Top Heat-Sink Hood (y=4..6)
        c.rect(px0 + 1, 4, px1 - 1, 6, stl[4])
        c.hline(px0 + 1, px1 - 1, 4, ibu[6])
        # Blazing Multi-Diode Cool-White & Cyan LED Matrix (y=7..12)
        c.rect(px0 + 1, 7, px1 - 1, 12, gls[5])
        c.rect(px0 + 2, 8, px1 - 2, 11, cwh[5])
        for lx in range(px0 + 2, px1 - 1, 2):
            c.px(lx, 8, whi[6])
            c.px(lx, 10, whi[6])
        # Mounting bracket stem down to T-bar
        mx = (px0 + px1) // 2
        c.rect(mx - 1, 13, mx + 1, 14, stl[3])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w02-ctl-gen (3x2 = 48x32, Class B)
# Compact blue-and-black portable power generator with cable reels.
# ---------------------------------------------------------------------------
def make_ctl_gen() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    whi, blu, nav, gls, tel, org, red, asp = (
        R["white"], R["blue"], R["navy"], R["glass"], R["teal"], R["orange"], R["red"], R["asphalt"]
    )

    # Ground contact shadow
    c.chamfer_rect(4, 28, 45, 30, 2, asp[0])
    c.hline(6, 43, 31, asp[1])

    # --- 1) Main Sound-Insulated Blue-and-Black Generator Housing (x=5..36, y=7..28) ---
    c.chamfer_rect(5, 7, 36, 28, 1, kur[0])
    # 7px deep 3/4 Top Tank & Exhaust Plane (y=8..14)
    c.rect(6, 8, 35, 14, blu[3])
    c.hline(6, 35, 8, blu[4])
    c.vline(6, 8, 14, blu[5])
    # Recessed black fuel/mana-cell cap & top exhaust grille
    c.rect(11, 10, 15, 12, kur[0])
    c.rect(12, 10, 14, 11, red[4])    # red fuel cap!
    c.rect(22, 9, 32, 13, kur[1])
    for gx in range(24, 32, 2):
        c.vline(gx, 10, 12, stl[3])
    c.hline(6, 35, 14, ibu[6])        # crisp top-front seam

    # Front Control & Outlet Panel Elevation (y=15..27)
    c.rect(6, 15, 35, 27, kur[2])
    c.rect(6, 15, 14, 26, nav[2])     # left blue acoustic door panel
    c.vline(6, 15, 26, blu[4])
    for ly in (18, 20, 22, 24):
        c.hline(8, 12, ly, nav[0])    # acoustic intake louvers

    # Right Control Face (x=15..34, y=16..26): Digital Voltmeter, Breakers & Covered Outlets
    c.rect(16, 16, 34, 26, kur[1])
    c.rect(17, 17, 23, 19, gls[0])
    c.hline(18, 22, 18, tel[5])       # glowing green/teal voltage readout
    c.px(25, 18, red[4])              # breaker toggle
    c.px(27, 18, org[5])
    # Twin yellow weatherproof 240V twist-lock socket covers
    c.rect(18, 21, 21, 24, org[4])
    c.rect(23, 21, 26, 24, org[4])
    c.rect(29, 21, 32, 24, stl[3])

    # --- 2) Heavy Tubular Steel Roll-Cage Frame around Generator (x=3..37, y=5..29) ---
    # Rear cage bar
    c.hline(5, 36, 5, kur[1])
    c.hline(5, 36, 6, stl[4])
    # Front left & right tubular vertical roll bars + top corner bends
    for rx in (3, 36):
        c.rect(rx, 7, rx + 1, 29, kur[0])
        c.vline(rx + 1, 7, 28, stl[5])
    c.hline(4, 36, 14, stl[5])        # front upper crossbar
    c.hline(4, 36, 28, kur[1])        # bottom skid rail

    # --- 3) Side-Mounted Heavy-Duty Cable Reel Drum on Right (x=37..45, y=11..28) ---
    c.rect(37, 12, 45, 28, kur[0])
    # Circular steel cable reel flanges & wound high-voltage orange power cable!
    c.vline(38, 12, 27, stl[4])
    c.vline(44, 12, 27, stl[3])
    for cy in range(14, 26):
        c.hline(39, 43, cy, org[4] if cy % 2 == 0 else org[3])
    c.hline(39, 43, 15, org[5])
    # Crank handle sticking out on right (x=45..46, y=19..21)
    c.rect(45, 19, 46, 20, ibu[6])

    return c


# ---------------------------------------------------------------------------
# 8. hg-w02-ctl-sat (2x3 = 32x48, Class A)
# Fold-out tactical parabolic dish tripod wired to a rugged laptop.
# ---------------------------------------------------------------------------
def make_ctl_sat() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    cwh, whi, gls, tel, nav, org, asp = (
        R["coolwhite"], R["white"], R["glass"], R["teal"], R["navy"], R["orange"], R["asphalt"]
    )

    # Ground contact shadow under tripod & laptop field case
    c.ellipse(11.5, 43.5, 9.5, 2.2, asp[0])
    c.chamfer_rect(18, 43, 30, 46, 1, asp[0])

    # --- 1) Left Fold-Out Tactical Tripod Mast (x=3..20, y=22..44) ---
    c.line(11, 23, 3, 43, kur[0])
    c.line(11, 24, 4, 43, stl[4])
    c.line(12, 23, 19, 42, kur[0])
    c.line(12, 24, 18, 42, stl[3])
    c.rect(11, 22, 12, 44, kur[1])
    c.vline(11, 23, 44, ibu[6])
    c.hline(7, 15, 33, kur[2])        # tripod spreader brace

    # --- 2) 3/4 Parabolic Satellite Dish & LNB Feed Horn (cx=12.5, cy=12.5) ---
    # Rear dark gimbal mount behind dish
    c.rect(10, 18, 14, 23, kur[2])
    # Outer dish silhouette & concave 3/4 shaded parabolic bowl!
    c.ellipse(12.5, 12.5, 9.2, 8.6, kur[0])
    c.ellipse(12.5, 12.5, 8.3, 7.7, cwh[3])
    # Concave dish interior shading (darker top-left cavity, bright lower-right bowl catchlight!)
    c.ellipse(11.5, 11.5, 6.2, 5.6, cwh[2])
    c.ellipse(13.8, 13.5, 5.5, 5.0, cwh[5])
    c.ellipse(14.5, 14.2, 3.6, 3.2, whi[6])
    # Radial dish panel ribs
    c.line(12, 5, 12, 19, cwh[3])
    c.line(5, 12, 19, 12, cwh[3])
    # Projecting LNB Feed-Horn Strut Arm aimed upper-left (x=6..13, y=7..14)
    c.line(13, 17, 7, 9, kur[1])
    c.line(6, 12, 7, 9, stl[4])
    c.rect(6, 7, 8, 9, kur[0])
    c.px(7, 8, gls[6])                # active satellite lock cyan LED!
    c.px(6, 7, whi[6])

    # Thick Armored Coax Cable looping from dish down to laptop case (x=12..20, y=28..41)
    c.line(12, 28, 16, 40, kur[1])
    c.hline(16, 19, 40, kur[1])

    # --- 3) Right Rugged Field Crate & Open Uplink Laptop (x=19..29, y=30..44) ---
    # Small olive/kuro tactical pelican crate acting as field stand (y=36..44)
    c.chamfer_rect(19, 36, 29, 44, 1, kur[0])
    c.rect(20, 37, 28, 39, nav[2])
    c.rect(20, 40, 28, 43, kur[2])
    c.px(22, 41, org[4])
    c.px(26, 41, org[4])

    # Open Ruggedized Uplink Laptop sitting on crate (x=20..28, y=29..37)
    c.rect(20, 29, 28, 34, kur[0])    # screen lid
    c.rect(21, 30, 27, 33, gls[1])
    c.hline(22, 26, 31, tel[5])       # satellite uplink signal bars
    c.px(25, 32, whi[6])
    c.rect(19, 35, 28, 36, stl[3])    # keyboard base

    return c


# ---------------------------------------------------------------------------
# 9. hg-w02-ctl-box (3x2 = 48x32, Class C)
# Stacked black hard-shell tactical equipment pelican cases.
# ---------------------------------------------------------------------------
def make_ctl_box() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur, stl, ibu = R["kuro"], R["steel"], R["ibushi"]
    whi, nav, blu, gls, org, red, asp = (
        R["white"], R["navy"], R["blue"], R["glass"], R["orange"], R["red"], R["asphalt"]
    )

    # Ground contact shadow
    c.chamfer_rect(3, 28, 46, 30, 2, asp[0])
    c.hline(5, 44, 31, asp[1])

    # --- 1) Bottom Wide Weapons/Sensor Pelican Case (x=3..41, y=16..29) ---
    c.chamfer_rect(3, 16, 41, 29, 1, kur[0])
    # 5px deep 3/4 Ribbed Top Lid (y=17..21)
    c.rect(4, 17, 40, 21, kur[3])
    for rx in range(7, 39, 5):
        c.vline(rx, 17, 21, kur[2])
        c.vline(rx + 1, 17, 21, stl[3])
    c.hline(4, 40, 21, stl[4])
    # Front Case Body, Silver Compression Latches, Folded Handle & Cyan Stencil (y=22..28)
    c.rect(4, 22, 40, 28, kur[2])
    c.hline(4, 40, 22, kur[0])        # lid O-ring seal seam
    for lx in (9, 34):
        c.rect(lx, 21, lx + 2, 24, ibu[6])
    c.rect(19, 24, 25, 26, kur[0])    # molded front carry handle
    c.hline(20, 24, 25, stl[4])
    # Glowing cyan Association stencil badge on lower left
    c.rect(13, 24, 16, 26, blu[4])
    c.px(14, 25, gls[6])

    # --- 2) Right Medium Supply Pelican Case Angled Forward (x=28..45, y=12..27) ---
    c.chamfer_rect(28, 12, 45, 27, 1, kur[0])
    # 5px deep 3/4 Top Lid (y=13..17)
    c.rect(29, 13, 44, 17, nav[2])
    c.hline(29, 44, 13, nav[4])
    for rx in (32, 36, 40):
        c.vline(rx, 14, 16, nav[3])
    c.hline(29, 44, 17, blu[5])
    # Front face with hazard amber tag & silver latches (y=18..26)
    c.rect(29, 18, 44, 26, kur[1])
    c.rect(31, 17, 32, 20, ibu[6])
    c.rect(41, 17, 42, 20, ibu[6])
    c.rect(35, 21, 39, 23, org[5])    # amber hazard sticker
    c.px(37, 22, kur[0])

    # --- 3) Upper-Left Stacked Compact Tactical Case (x=5..26, y=6..18) ---
    c.chamfer_rect(5, 6, 26, 18, 1, kur[0])
    # 5px deep 3/4 Ribbed Matte-Kuro Top Lid (y=7..11)
    c.rect(6, 7, 25, 11, kur[4])
    c.hline(6, 25, 7, stl[4])
    for rx in (9, 13, 18, 22):
        c.vline(rx, 8, 10, kur[2])
    c.hline(6, 25, 11, ibu[6])
    # Front elevation with pressure purge valve, red med/core tag & twin latches (y=12..17)
    c.rect(6, 12, 25, 17, kur[2])
    c.hline(6, 25, 12, kur[0])
    c.rect(8, 12, 9, 14, whi[6])
    c.rect(22, 12, 23, 14, whi[6])
    c.px(15, 14, red[4])              # red pressure valve button
    c.rect(11, 14, 13, 16, gls[5])

    return c


# ---------------------------------------------------------------------------
# 10. hg-w02-ctl-lin (4x2 = 64x32, Class D, decal=true)
# Flat yellow-and-black hazard zone tape stripe decal (calm walkable contrast).
# ---------------------------------------------------------------------------
def make_ctl_lin() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    tar, pav, lan = R["tarmac"], R["pavement"], R["lane"]
    cha, org = R["cha"], R["orange"]

    # Flat road/asphalt perimeter strip with calm hazard marking (x=1..62, y=7..24)
    c.chamfer_rect(1, 7, 62, 24, 1, tar[1])
    c.rect(2, 8, 61, 23, tar[2])

    # Dashed white/silver outer lane guide ticks (y=9 and y=22)
    for dx in range(4, 59, 8):
        c.hline(dx, dx + 4, 9, lan[3])
        c.hline(dx, dx + 4, 22, lan[2])

    # Central Painted / Taped Diagonal Yellow-Ochre & Dark-Slate Hazard Band (y=12..19)
    c.rect(2, 11, 61, 20, tar[0])
    for x in range(3, 61):
        for y in range(12, 20):
            stripe = (((x + y) // 4) % 2 == 0)
            if stripe:
                c.px(x, y, cha[6] if y in (13, 14) else org[3])
            else:
                c.px(x, y, tar[1] if y < 18 else tar[0])

    # Subtle asphalt wear grain flecks across tape so it sits flush on pavement
    for wx, wy in [(12, 15), (27, 17), (41, 14), (53, 16)]:
        c.px(wx, wy, pav[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w02-ctl-pyl", 2, 3, "Class A", make_ctl_pyl),
    ("hg-w02-ctl-tnt", 4, 3, "Class A", make_ctl_tnt),
    ("hg-w02-ctl-sns", 2, 3, "Class A", make_ctl_sns),
    ("hg-w02-ctl-bar", 4, 2, "Class B", make_ctl_bar),
    ("hg-w02-ctl-brd", 3, 3, "Class A", make_ctl_brd),
    ("hg-w02-ctl-lgt", 2, 4, "Class A", make_ctl_lgt),
    ("hg-w02-ctl-gen", 3, 2, "Class B", make_ctl_gen),
    ("hg-w02-ctl-sat", 2, 3, "Class A", make_ctl_sat),
    ("hg-w02-ctl-box", 3, 2, "Class C", make_ctl_box),
    ("hg-w02-ctl-lin", 4, 2, "Class D (decal)", make_ctl_lin),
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
        "HG02 Gate Control & Urban Raid - Batch hg02_b01 Gate Perimeter & Field Ops HQ (4x QA + 1x | hunter-gate.json)",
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
