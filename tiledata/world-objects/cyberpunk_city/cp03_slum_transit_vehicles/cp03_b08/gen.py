#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Cyberpunk City batch cp03_b08.

World: cyberpunk_city / Wave: cp03_slum_transit_vehicles / Batch: cp03_b08
Title: 로봇 공방·안드로이드 수리점·배터리샵 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct top plane + front elevation, top-left light + neon accents)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. cp-w03-bot-crad (2x3 = 32x48, Class A)
# Illuminated steel service rig holding a sleek white-and-chrome humanoid droid chassis.
# ---------------------------------------------------------------------------
def make_bot_crad() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]
    cwh = R["coolwhite"]
    org = R["orange"]
    yel = R["yellow"]
    grn = R["green"]
    red = R["red"]
    nav = R["navy"]
    asp = R["asphalt"]

    # Ground contact shadow + cyan worklight floor spill
    c.rect(3, 44, 28, 46, asp[0])
    c.hline(5, 26, 47, asp[1])
    c.hline(9, 22, 45, gls[1])

    # --- 1) Lower 3/4 Steel Docking Platform (x=3..28, y=35..44) ---
    c.rect(3, 35, 28, 44, kur[0])
    c.px(3, 35, None)
    c.px(28, 35, None)
    c.px(3, 44, None)
    c.px(28, 44, None)
    # 3/4 Top deck plane (y=36..40)
    c.rect(4, 36, 27, 40, stl[2])
    c.hline(5, 26, 36, stl[4])
    c.vline(4, 36, 40, stl[4])
    # Illuminated circular droid footplate ring on deck
    c.rect(8, 37, 23, 39, kur[1])
    c.hline(9, 22, 37, gls[4])
    c.hline(10, 21, 39, tea[4])
    # Front vertical skirt with hazard chevrons (y=41..43)
    c.rect(4, 41, 27, 43, kur[2])
    c.hline(4, 27, 41, stl[4])
    for hx in range(6, 25, 4):
        c.px(hx, 42, yel[4])
        c.px(hx + 1, 43, yel[3])
    # Corner leveling feet
    c.rect(4, 43, 6, 44, kur[0])
    c.rect(25, 43, 27, 44, kur[0])

    # --- 2) Twin Vertical Gantry Columns & Rear Cross-Frame (y=11..36) ---
    # Rear dark structural back-brace & cable conduit
    c.rect(8, 12, 23, 35, nav[0])
    c.rect(9, 13, 22, 34, kur[1])
    c.vline(11, 13, 34, gls[2])
    c.vline(20, 13, 34, gls[2])
    for gy in range(16, 34, 4):
        c.hline(9, 22, gy, kur[2])

    # Left steel gantry pillar (x=4..7, y=11..36)
    c.rect(4, 11, 7, 36, kur[0])
    c.rect(5, 12, 6, 35, stl[4])
    c.vline(5, 12, 35, ibu[6])
    for py in range(14, 34, 5):
        c.px(6, py, kur[2])

    # Right steel gantry pillar (x=24..27, y=11..36)
    c.rect(24, 11, 27, 36, kur[0])
    c.rect(25, 12, 26, 35, stl[2])
    c.vline(25, 12, 35, stl[4])
    for py in range(14, 34, 5):
        c.px(26, py, kur[1])

    # --- 3) Overhead 3/4 Gantry Arch & Floodlights (x=3..28, y=2..12) ---
    c.rect(3, 2, 28, 12, kur[0])
    c.px(3, 2, None)
    c.px(28, 2, None)
    # Visible 3/4 top roof plate (y=3..7)
    c.rect(4, 3, 27, 7, stl[4])
    c.hline(5, 25, 3, ibu[6])
    c.vline(4, 3, 7, ibu[6])
    c.hline(4, 27, 7, stl[5])
    # Top power transformer box & orange/cyan umbilical leads
    c.rect(11, 2, 20, 6, kur[1])
    c.rect(12, 3, 19, 5, kaw[3])
    c.hline(12, 18, 3, stl[5])
    c.px(8, 5, org[4])
    c.px(9, 5, org[4])
    c.px(22, 5, tea[4])
    c.px(23, 5, gls[5])
    # Front header beam (y=8..11) + recessed worklight strip
    c.rect(4, 8, 27, 11, kur[2])
    c.hline(5, 26, 8, stl[3])
    c.hline(8, 14, 10, whi[6])
    c.hline(17, 23, 10, whi[6])
    c.hline(8, 23, 11, gls[6])
    c.px(5, 9, grn[5])
    c.px(26, 9, org[4])

    # --- 4) Sleek White-and-Chrome Humanoid Droid Chassis (x=9..22, y=12..38) ---
    # Head / Cranium (x=13..18, y=12..17)
    c.rect(13, 12, 18, 17, kur[0])
    c.rect(14, 13, 17, 16, cwh[4])
    c.hline(14, 16, 13, whi[6])
    c.px(14, 14, whi[6])
    # Glowing cyan optic visor
    c.hline(14, 17, 15, gls[6])
    c.px(15, 15, whi[6])
    # Chrome neck pistons (y=18)
    c.hline(14, 17, 18, stl[3])
    c.px(15, 18, stl[6])

    # Torso & Chest Armor (x=11..20, y=19..24)
    c.rect(11, 19, 20, 24, kur[0])
    c.rect(12, 19, 19, 23, cwh[4])
    c.hline(12, 17, 19, whi[6])
    c.vline(12, 19, 22, whi[6])
    c.vline(19, 20, 23, cwh[2])
    # Glowing cyan sternum power core
    c.rect(15, 20, 16, 21, gls[6])
    c.px(15, 20, whi[6])
    c.px(14, 21, tea[4])
    c.px(17, 21, tea[4])

    # Open Abdomen Maintenance Cavity (x=12..19, y=24..27)
    c.rect(12, 24, 19, 27, kur[0])
    c.rect(13, 24, 18, 26, kur[2])
    c.vline(15, 24, 26, stl[5])   # chrome spinal rod
    c.px(14, 25, org[4])          # copper power bus
    c.px(14, 26, org[5])
    c.px(17, 25, tea[4])          # cyan fiber bus
    c.px(17, 26, gls[6])

    # Yellow Hydraulic Service Clamps holding droid waist from gantry pillars
    c.hline(7, 12, 23, yel[4])
    c.hline(7, 12, 24, org[3])
    c.hline(19, 24, 23, yel[4])
    c.hline(19, 24, 24, org[3])

    # Articulated Arms (left exposed chrome actuator, right white plating)
    # Left arm (x=9..11, y=19..30)
    c.rect(9, 19, 11, 30, kur[0])
    c.rect(10, 20, 10, 23, whi[6])   # white shoulder pauldron
    c.px(10, 24, kur[2])             # elbow joint
    c.vline(10, 25, 28, stl[5])      # exposed chrome forearm piston
    c.px(10, 29, stl[6])             # mechanical hand
    # Right arm (x=20..22, y=19..30)
    c.rect(20, 19, 22, 30, kur[0])
    c.rect(21, 20, 21, 23, cwh[3])
    c.px(21, 24, kur[2])
    c.vline(21, 25, 28, cwh[4])
    c.px(21, 29, stl[4])

    # Pelvis & Droid Legs anchored in floor dock (x=12..19, y=28..38)
    c.rect(12, 27, 19, 29, cwh[3])
    c.hline(13, 17, 28, whi[5])
    c.vline(15, 28, 29, kur[1])
    c.vline(16, 28, 29, kur[1])
    # Left leg (x=12..15, y=30..38)
    c.rect(12, 30, 15, 38, kur[0])
    c.rect(13, 30, 14, 32, cwh[5])
    c.hline(13, 14, 33, stl[3])      # knee servo
    c.rect(13, 34, 14, 37, whi[5])
    c.hline(12, 15, 38, stl[4])      # clamp boot
    # Right leg (x=16..19, y=30..38)
    c.rect(16, 30, 19, 38, kur[0])
    c.rect(17, 30, 18, 32, cwh[3])
    c.hline(17, 18, 33, stl[2])
    c.rect(17, 34, 18, 37, cwh[4])
    c.hline(16, 19, 38, stl[3])

    # Side-mounted Swing Diagnostic Monitor on Left Pillar (x=1..7, y=15..21)
    c.rect(1, 15, 7, 21, kur[0])
    c.rect(2, 16, 6, 20, nav[1])
    c.hline(2, 6, 16, stl[4])
    c.px(3, 18, grn[5])
    c.px(4, 17, grn[5])
    c.px(5, 18, gls[6])
    c.px(3, 19, tea[4])
    c.px(5, 19, yel[5])

    # Braided orange & cyan diagnostic cable snaking from chest cavity to right pillar
    c.line(18, 26, 24, 31, org[4])
    c.line(18, 27, 24, 32, gls[5])

    return c


# ---------------------------------------------------------------------------
# 2. cp-w03-bot-pet (2x2 = 32x32, Class A)
# Charging pad cradling a compact yellow-and-black quadruped cyber robot dog.
# ---------------------------------------------------------------------------
def make_bot_pet() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tea = R["teal"]
    yel = R["yellow"]
    org = R["orange"]
    grn = R["green"]
    red = R["red"]
    whi = R["white"]
    nav = R["navy"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 28, 28, 29, asp[0])
    c.hline(5, 26, 30, asp[1])

    # --- 1) Rear Dock Terminal Bollard (x=8..25, y=10..17) ---
    c.rect(9, 10, 24, 17, kur[0])
    c.px(9, 10, None)
    c.px(24, 10, None)
    c.rect(10, 11, 23, 13, stl[4])
    c.hline(10, 22, 11, ibu[6])
    c.rect(10, 14, 23, 16, kur[2])
    c.hline(12, 17, 15, grn[5])
    c.hline(19, 21, 15, gls[6])

    # --- 2) Low 3/4 Inductive Charging Pad (x=2..29, y=17..28) ---
    c.rect(2, 17, 29, 28, kur[0])
    for cx, cy in ((2, 17), (3, 17), (29, 17), (28, 17), (2, 28), (29, 28)):
        c.px(cx, cy, None)
    # 3/4 Top pad surface (y=18..24)
    c.rect(3, 18, 28, 24, kur[2])
    c.hline(4, 27, 18, stl[3])
    c.vline(3, 18, 24, stl[3])
    # Glowing cyan inductive charge loop recessed into deck
    c.frame(6, 19, 25, 23, gls[4])
    c.hline(8, 23, 19, gls[6])
    c.hline(8, 23, 23, tea[4])
    c.rect(7, 20, 24, 22, nav[0])
    # Front beveled apron (y=25..27) with hazard corners & charge LEDs
    c.rect(3, 25, 28, 27, kur[1])
    c.hline(3, 28, 25, stl[4])
    c.rect(4, 26, 6, 27, yel[4])
    c.rect(25, 26, 27, 27, yel[3])
    c.hline(12, 15, 26, grn[5])
    c.hline(17, 20, 26, gls[6])

    # Coiled power cable exiting right edge
    c.px(29, 22, org[4])
    c.px(30, 23, org[3])
    c.px(30, 24, kur[1])

    # --- 3) Quadruped Yellow-and-Dark Cyber Guard Dog (x=5..26, y=6..24) ---
    # Rear legs (drawn behind torso for crisp 3/4 overlap)
    # Rear-left leg (background, x=19..21, y=14..21)
    c.rect(19, 14, 21, 21, kur[0])
    c.vline(20, 15, 17, yel[3])
    c.px(20, 18, stl[4])
    c.vline(20, 19, 20, kur[2])
    c.hline(19, 21, 21, gls[5])
    # Front-right back-side leg (x=11..13, y=14..21)
    c.rect(11, 14, 13, 21, kur[0])
    c.vline(12, 15, 17, yel[3])
    c.px(12, 18, stl[4])
    c.vline(12, 19, 20, kur[2])

    # Main Quadruped Torso Chassis (x=9..24, y=8..15)
    c.rect(9, 8, 24, 15, kur[0])
    c.px(9, 8, None)
    c.px(24, 8, None)
    # 3/4 Top dorsal yellow armor plate (y=9..11)
    c.rect(10, 9, 23, 11, yel[4])
    c.hline(10, 21, 9, yel[5])
    # Dark tactical spine slot + cooling vents on dorsal deck
    c.hline(13, 20, 10, kur[1])
    c.px(15, 10, stl[5])
    c.px(18, 10, stl[5])
    # Side torso elevation (y=12..14): industrial yellow with black hazard stripe & chrome battery latch
    c.rect(10, 12, 23, 14, org[3])
    c.hline(10, 22, 12, yel[4])
    c.rect(14, 13, 19, 14, kur[1])
    c.px(15, 13, gls[6])
    c.px(17, 13, yel[5])
    # Stubby cyber-tail antenna at rear (x=24..26, y=7..9)
    c.line(23, 9, 25, 7, kur[0])
    c.px(25, 6, gls[6])

    # Articulated Sensor Head & Neck (facing 3/4 front-left, x=4..11, y=6..13)
    c.rect(8, 9, 10, 12, kur[1])  # neck servo
    c.rect(4, 7, 10, 12, kur[0])
    c.px(4, 7, None)
    c.rect(5, 8, 9, 11, yel[4])
    c.hline(5, 9, 8, yel[5])
    # Top 360-degree micro-LiDAR puck (x=6..8, y=5..7)
    c.rect(6, 5, 8, 7, kur[0])
    c.hline(6, 8, 6, stl[5])
    c.px(7, 6, gls[6])
    # Front dark visor face with glowing stereo tactical optics
    c.rect(5, 9, 7, 11, kur[1])
    c.px(5, 10, red[4])
    c.px(6, 10, yel[5])
    c.px(7, 10, gls[6])

    # Foreground Articulated Cybernetic Legs planted on dock pads
    # Front-left foreground leg (x=7..10, y=14..23)
    c.rect(7, 14, 10, 18, kur[0])
    c.rect(8, 14, 9, 17, yel[4])
    c.px(8, 14, yel[5])
    c.rect(7, 18, 9, 23, kur[0])
    c.px(8, 18, stl[5])           # knee actuator
    c.vline(8, 19, 21, stl[4])    # chrome shin strut
    c.hline(7, 9, 22, kur[2])     # rubberized paw
    c.px(8, 23, gls[6])           # contact glow

    # Rear-right foreground leg (x=21..24, y=14..23)
    c.rect(21, 14, 24, 18, kur[0])
    c.rect(22, 14, 23, 17, yel[4])
    c.px(22, 14, yel[5])
    c.rect(21, 18, 23, 23, kur[0])
    c.px(22, 18, stl[5])
    c.vline(22, 19, 21, stl[4])
    c.hline(21, 23, 22, kur[2])
    c.px(22, 23, gls[6])

    return c


# ---------------------------------------------------------------------------
# 3. cp-w03-bot-part (3x3 = 48x48, Class A)
# Metal workshop shelving stocked with labeled bins of actuators, hands, and sensors.
# ---------------------------------------------------------------------------
def make_bot_part() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    gls = R["glass"]
    tea = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    grn = R["green"]
    whi = R["white"]
    cwh = R["coolwhite"]
    ced = R["cedar"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 44, 44, 46, asp[0])
    c.hline(6, 42, 47, asp[1])

    # --- 1) Industrial Steel Rack Frame & 3/4 Top Deck (x=3..44, y=4..45) ---
    c.rect(3, 4, 44, 44, kur[0])
    # Top 3/4 shelf plane (y=5..11)
    c.rect(4, 5, 43, 11, stl[3])
    c.hline(5, 42, 5, ibu[6])
    c.vline(4, 5, 11, ibu[6])
    c.hline(4, 43, 11, stl[5])
    c.hline(4, 43, 12, kur[2])

    # Items stored on top 3/4 roof shelf (y=1..10):
    # Left: molded polymer servo crate (x=6..15, y=2..9)
    c.rect(6, 2, 15, 9, kur[0])
    c.rect(7, 3, 14, 5, kaw[4])
    c.hline(7, 13, 3, kaw[6])
    c.rect(7, 6, 14, 8, kaw[2])
    c.hline(9, 12, 7, yel[4])
    # Center: upright spare silver droid forearm + splayed hand & cable coil (x=18..29, y=1..9)
    c.rect(18, 5, 24, 9, kur[0])
    c.rect(19, 6, 23, 8, org[4])   # copper cable spool
    c.hline(19, 22, 6, yel[5])
    c.rect(25, 1, 30, 9, kur[0])
    c.vline(27, 2, 8, stl[5])      # upright chrome droid arm
    c.px(26, 2, whi[6])
    c.px(28, 2, stl[6])
    c.px(29, 3, stl[5])
    c.hline(26, 29, 8, kur[2])
    # Right: domed optical radar head module (x=33..41, y=3..9)
    c.rect(33, 3, 41, 9, kur[0])
    c.rect(34, 4, 40, 8, cwh[4])
    c.hline(34, 39, 4, whi[6])
    c.hline(35, 39, 6, gls[6])
    c.px(37, 6, red[4])

    # Dark interior backing & vertical slotted angle-iron corner posts
    c.rect(6, 13, 41, 42, nav[0])
    # Left front angle post (x=4..5, y=5..44)
    c.rect(4, 11, 5, 44, stl[4])
    c.vline(4, 11, 44, ibu[6])
    for hy in range(13, 43, 3):
        c.px(5, hy, kur[1])
    # Center vertical divider post (x=23..24, y=12..43)
    c.rect(23, 12, 24, 43, stl[2])
    c.vline(23, 12, 43, stl[4])
    # Right front angle post (x=42..43, y=5..44)
    c.rect(42, 11, 43, 44, stl[2])
    c.vline(42, 11, 44, stl[3])
    for hy in range(13, 43, 3):
        c.px(43, hy, kur[0])

    # --- 2) Upper Bay (y=13..21): Articulated Hands & Optical Sensor Bins ---
    # Bin 1 (Blue parts bin with silver cyber hands protruding, x=7..14, y=14..20)
    c.rect(7, 15, 14, 20, kur[0])
    c.rect(8, 16, 13, 20, blu[3])
    c.hline(8, 13, 16, blu[4])
    c.hline(9, 12, 18, whi[6])     # white barcode label
    # Silver hands sticking up
    c.vline(9, 13, 15, stl[6])
    c.px(8, 14, whi[6])
    c.vline(11, 13, 15, stl[5])
    c.px(12, 14, stl[6])

    # Bin 2 (Yellow bin with glowing optic eye pods, x=15..22, y=14..20)
    c.rect(15, 15, 22, 20, kur[0])
    c.rect(16, 16, 21, 20, yel[3])
    c.hline(16, 21, 16, yel[4])
    c.hline(17, 20, 18, whi[6])
    c.px(17, 14, gls[6])
    c.px(18, 14, whi[6])
    c.px(20, 14, red[4])
    c.px(19, 15, stl[5])

    # Bin 3 (Teal bin with servo ball-joints, x=25..32, y=14..20)
    c.rect(25, 15, 32, 20, kur[0])
    c.rect(26, 16, 31, 20, tea[2])
    c.hline(26, 31, 16, tea[4])
    c.hline(27, 30, 18, whi[6])
    c.rect(27, 14, 28, 15, stl[5])
    c.rect(30, 14, 31, 15, org[4])

    # Bin 4 (Blue sensor array bin, x=33..40, y=14..20)
    c.rect(33, 15, 40, 20, kur[0])
    c.rect(34, 16, 39, 20, blu[2])
    c.hline(34, 39, 16, blu[4])
    c.hline(35, 38, 18, whi[6])
    c.px(35, 14, grn[5])
    c.px(37, 14, gls[6])
    c.px(38, 15, stl[5])

    # Shelf Beam 1 (y=21..22) with barcode tags
    c.hline(6, 41, 21, stl[5])
    c.hline(6, 41, 22, kur[2])
    c.hline(10, 13, 21, yel[4])
    c.hline(28, 31, 21, gls[5])

    # --- 3) Middle Bay (y=23..31): Copper-Wound Servo Motors & Hydraulic Actuators ---
    # Left compartment: three cylindrical servo motors with copper coils & chrome shafts (x=7..22, y=24..31)
    for mx in (7, 12, 17):
        c.rect(mx, 25, mx + 4, 31, kur[0])
        c.rect(mx + 1, 26, mx + 3, 30, stl[4])
        c.vline(mx + 1, 26, 30, whi[6])
        c.hline(mx + 1, mx + 3, 28, org[4])
        c.px(mx + 2, 28, org[5])
        c.px(mx + 2, 24, stl[6])   # top pinion gear shaft
    # Right compartment: articulated chrome knee/elbow piston rack + green controller box (x=25..40, y=24..31)
    c.rect(25, 25, 33, 31, kur[0])
    c.rect(26, 26, 32, 30, kur[2])
    c.hline(26, 32, 27, stl[5])
    c.hline(27, 31, 29, yel[4])
    c.px(28, 26, whi[6])
    c.rect(34, 24, 40, 31, kur[0])
    c.rect(35, 25, 39, 30, tea[3])
    c.hline(35, 39, 25, tea[5])
    c.px(36, 27, whi[6])
    c.px(38, 27, grn[5])
    c.hline(36, 38, 29, whi[6])

    # Shelf Beam 2 (y=32..33)
    c.hline(6, 41, 32, stl[5])
    c.hline(6, 41, 33, kur[2])
    c.hline(16, 19, 32, whi[6])
    c.hline(34, 37, 32, yel[4])

    # --- 4) Lower Bay (y=34..42): Heavy Actuator Totes & Spare Limb Crate ---
    # Heavy red hazard parts crate (x=7..17, y=35..41)
    c.rect(7, 35, 17, 41, kur[0])
    c.rect(8, 36, 16, 40, red[3])
    c.hline(8, 16, 36, red[4])
    c.hline(10, 14, 38, whi[6])
    c.hline(9, 15, 35, stl[5])     # protruding chrome leg struts
    # Center gunmetal gear tote (x=18..22 & 25..31)
    c.rect(18, 36, 22, 41, kur[0])
    c.rect(19, 37, 21, 40, kaw[4])
    c.px(20, 35, yel[4])
    c.rect(25, 35, 33, 41, kur[0])
    c.rect(26, 36, 32, 40, kaw[3])
    c.hline(26, 32, 36, kaw[5])
    c.hline(28, 30, 38, yel[4])
    c.px(27, 35, stl[6])
    c.px(30, 35, org[4])
    # Right dark crate with glowing cyan battery/sensor modules (x=34..40, y=35..41)
    c.rect(34, 35, 40, 41, kur[0])
    c.rect(35, 36, 39, 40, kur[2])
    c.hline(36, 38, 37, gls[6])
    c.hline(36, 38, 39, tea[4])

    # Bottom steel base beam & rubber feet (y=42..45)
    c.hline(4, 43, 42, stl[4])
    c.hline(4, 43, 43, kur[1])
    c.rect(4, 43, 6, 45, kur[0])
    c.rect(23, 43, 24, 45, kur[0])
    c.rect(41, 43, 43, 45, kur[0])

    return c


# ---------------------------------------------------------------------------
# 4. cp-w03-bot-bnch (3x2 = 48x32, Class A)
# ESD-safe electronics workbench with magnifying lamp, hot-air rework gun, and PCB.
# ---------------------------------------------------------------------------
def make_bot_bnch() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    gls = R["glass"]
    tea = R["teal"]
    mid = R["midori"]
    grn = R["green"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    blu = R["blue"]
    nav = R["navy"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 28, 44, 29, asp[0])
    c.hline(5, 42, 30, asp[1])

    # --- 1) Rear Instrument Shelf & Precision Rework Gear (x=3..44, y=3..11) ---
    c.rect(3, 6, 44, 11, kur[0])
    c.rect(4, 7, 43, 10, stl[3])
    c.hline(4, 43, 7, stl[5])

    # Digital Oscilloscope on top-left (x=5..16, y=2..9)
    c.rect(5, 2, 16, 9, kur[0])
    c.rect(6, 3, 15, 4, cwh[4])
    c.hline(6, 14, 3, whi[6])
    c.rect(6, 5, 12, 8, nav[0])    # scope CRT/OLED screen
    c.px(7, 7, grn[5])
    c.px(8, 6, grn[5])
    c.px(9, 7, gls[6])
    c.px(10, 6, grn[5])
    c.px(11, 7, grn[5])
    c.rect(13, 5, 15, 8, stl[3])   # rotary encoder knobs
    c.px(14, 5, yel[4])
    c.px(14, 7, gls[5])

    # Hot-Air SMD Rework Station in center-left (x=18..26, y=3..9)
    c.rect(18, 3, 26, 9, kur[0])
    c.rect(19, 4, 25, 5, kur[2])
    c.hline(19, 24, 4, stl[4])
    c.rect(19, 6, 25, 8, kur[1])
    c.hline(20, 22, 6, red[4])     # glowing red temp LED readout
    c.px(24, 6, org[5])
    c.px(20, 8, yel[4])
    c.px(23, 8, grn[5])

    # Solder wire reel & flux bottles (x=28..35, y=4..9)
    c.rect(28, 4, 31, 9, kur[0])
    c.rect(29, 5, 30, 8, yel[4])   # solder spool
    c.rect(32, 5, 35, 9, kur[0])
    c.rect(33, 6, 34, 8, gls[5])   # blue-cyan flux bottle
    c.px(33, 5, whi[6])

    # --- 2) Main 3/4 Workbench Tabletop & Anti-Static ESD Mat (x=2..45, y=10..21) ---
    c.rect(2, 10, 45, 21, kur[0])
    c.px(2, 10, None)
    c.px(45, 10, None)
    # Brushed steel bench top plane (y=11..19)
    c.rect(3, 11, 44, 19, stl[4])
    c.hline(4, 43, 11, ibu[6])
    c.vline(3, 11, 19, ibu[6])
    c.hline(3, 44, 20, stl[2])

    # Green-Teal ESD-Safe Mat laid on tabletop (x=6..41, y=12..18)
    c.rect(6, 12, 41, 18, tea[1])
    c.frame(6, 12, 41, 18, tea[3])
    c.hline(7, 40, 12, tea[4])
    for gx in range(10, 40, 4):
        c.px(gx, 14, tea[2])
        c.px(gx, 16, tea[2])
    c.px(7, 17, yel[4])            # corner ESD grounding snap

    # Cybernetic Neural PCB under rework (x=14..26, y=13..17)
    c.rect(14, 13, 26, 17, mid[1])
    c.frame(14, 13, 26, 17, grn[3])
    c.rect(17, 14, 20, 16, kur[0]) # central QFP processor chip
    c.px(18, 15, stl[4])
    c.hline(15, 16, 14, yel[5])    # gold traces & pins
    c.hline(21, 24, 14, yel[4])
    c.hline(21, 25, 16, gls[6])
    c.px(15, 16, red[4])           # tiny diagnostic SMD LED

    # Hot-Air Rework Wand & Cord resting beside PCB (x=9..18, y=9..16)
    c.line(21, 9, 11, 13, kur[1])  # flexible silicone hose
    c.line(10, 14, 14, 15, stl[5]) # hot-air nozzle wand aimed near chip
    c.px(14, 15, org[5])           # glowing hot nozzle tip

    # Precision Tweezers & Micro-Screw Tray on right of mat (x=28..35, y=14..17)
    c.rect(28, 14, 32, 17, kur[1])
    c.px(29, 15, stl[6])
    c.px(31, 15, yel[5])
    c.px(29, 16, gls[5])
    c.line(34, 14, 36, 17, stl[6]) # fine ESD tweezers

    # Articulated Illuminated Magnifying Ring-Lamp Arm arching from right rear (x=34..43, y=1..14)
    c.rect(40, 7, 43, 11, kur[0])  # bench clamp
    c.rect(41, 8, 42, 10, stl[4])
    c.line(42, 7, 39, 2, stl[5])   # lower boom strut
    c.line(39, 2, 33, 5, ibu[6])   # upper boom strut
    c.px(39, 2, yel[4])            # tension knob
    # Glowing circular magnifying lens head hovering at x=28..35, y=5..9
    c.rect(28, 5, 35, 9, kur[0])
    c.px(28, 5, None)
    c.px(35, 5, None)
    c.px(28, 9, None)
    c.px(35, 9, None)
    c.rect(29, 6, 34, 8, whi[6])
    c.rect(30, 6, 33, 8, gls[5])
    c.px(30, 6, whi[6])
    c.px(31, 7, gls[6])

    # --- 3) Front Bench Drawers, Kneehole & Tool Locker (x=3..44, y=21..28) ---
    # Left drawer pedestal (x=4..17, y=21..28)
    c.rect(4, 21, 17, 28, kur[0])
    c.rect(5, 22, 16, 24, kaw[3])
    c.hline(9, 12, 23, stl[6])     # chrome drawer pull
    c.rect(5, 25, 16, 27, kaw[2])
    c.hline(9, 12, 26, stl[5])
    c.px(6, 22, yel[4])            # ESD badge

    # Center kneehole recess with rear brace & power strip (x=18..30, y=21..27)
    c.rect(18, 21, 30, 25, kur[0])
    c.rect(18, 22, 30, 24, kur[1])
    c.hline(20, 28, 23, stl[2])
    c.px(22, 23, org[4])
    c.px(24, 23, grn[5])

    # Right locker cabinet (x=31..43, y=21..28)
    c.rect(31, 21, 43, 28, kur[0])
    c.rect(32, 22, 42, 27, kaw[2])
    c.vline(32, 22, 27, kaw[4])
    c.vline(34, 23, 25, stl[5])    # vertical handle
    c.hline(37, 40, 23, yel[4])    # caution label
    c.px(40, 26, gls[6])

    return c


# ---------------------------------------------------------------------------
# 5. cp-w03-bot-3d (3x3 = 48x48, Class A)
# Glass-fronted industrial additive printer glowing orange inside as it prints a part.
# ---------------------------------------------------------------------------
def make_bot_3d() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    gls = R["glass"]
    tea = R["teal"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    grn = R["green"]
    nav = R["navy"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow + warm amber chamber glow spill on floor
    c.rect(4, 44, 44, 46, asp[0])
    c.hline(6, 42, 47, asp[1])
    c.hline(9, 27, 45, org[0])

    # --- 1) Main Industrial Enclosure Silhouette & 3/4 Roof Plane (x=3..44, y=3..44) ---
    c.rect(3, 4, 44, 44, kur[0])
    c.px(3, 4, None)
    c.px(44, 4, None)

    # 3/4 Top Roof Deck (y=5..12): light industrial cool-white & brushed steel panels
    c.rect(4, 5, 43, 12, cwh[3])
    c.hline(5, 42, 5, whi[6])
    c.vline(4, 5, 12, whi[6])
    c.hline(4, 43, 12, cwh[5])
    c.vline(30, 5, 12, stl[3])     # seam separating chamber & control bay

    # Rooftop Titanium-Powder Hopper Cylinders (x=8..23, y=1..9)
    for hx in (8, 16):
        c.rect(hx, 2, hx + 6, 9, kur[0])
        c.rect(hx + 1, 3, hx + 5, 4, stl[5])
        c.hline(hx + 1, hx + 4, 3, whi[6])
        c.rect(hx + 1, 5, hx + 5, 8, stl[3])
        c.vline(hx + 2, 5, 8, stl[5])
        c.vline(hx + 4, 6, 7, org[4])  # amber powder level sight-glass

    # Rooftop Fume Scrubber & Status Stack Tower on right (x=32..41, y=1..9)
    c.rect(32, 4, 40, 9, kur[0])
    c.rect(33, 5, 39, 8, kaw[3])
    c.hline(34, 38, 6, kur[1])
    c.hline(34, 38, 8, kur[1])
    # Amber/Green status tower beacon (x=5..7, y=0..4)
    c.rect(5, 0, 7, 5, kur[0])
    c.px(6, 1, org[5])
    c.px(6, 2, yel[5])
    c.px(6, 3, grn[5])

    # --- 2) Front Header Bar & Machine Bezel (y=13..16) ---
    c.rect(4, 13, 43, 16, kur[2])
    c.hline(4, 43, 13, stl[4])
    c.hline(6, 16, 14, org[4])     # orange industrial accent bar
    c.hline(18, 28, 14, whi[5])
    c.hline(32, 41, 14, gls[5])

    # --- 3) Left Main Front Elevation & Glowing Orange Print Chamber (x=4..30, y=17..35) ---
    c.rect(4, 17, 30, 35, cwh[4])
    c.vline(4, 17, 35, whi[6])
    c.vline(30, 17, 35, stl[2])

    # Heavy Beveled Chamber Viewing Window (x=6..28, y=17..34)
    c.rect(6, 17, 28, 34, kur[0])
    c.frame(7, 18, 27, 33, kur[2])
    # Glowing heated orange/amber interior chamber walls
    c.rect(8, 19, 26, 32, org[1])
    c.rect(9, 20, 25, 31, org[2])
    c.rect(11, 22, 23, 30, org[3])
    # Vertical chamber guide lead-screws on left & right interior
    c.vline(9, 19, 32, stl[3])
    c.vline(25, 19, 32, stl[3])

    # Overhead X-Y Laser Sintering Gantry & Print Head (y=19..22)
    c.hline(8, 26, 20, stl[4])
    c.rect(15, 19, 19, 22, kur[1])
    c.rect(16, 20, 18, 21, stl[5])
    c.px(17, 22, whi[6])           # laser emitter lens

    # Active Pinpoint Laser Beam + Sintering Sparks hitting the printed part!
    c.vline(17, 23, 26, yel[5])
    c.px(17, 26, whi[6])           # white-hot focal point
    c.px(15, 25, yel[5])           # flying spark left
    c.px(19, 24, org[5])           # flying spark right
    c.px(20, 26, yel[5])

    # Partially Printed Titanium Droid Torso/Gear Lattice on Build Plate (x=13..21, y=26..31)
    c.hline(10, 24, 31, stl[4])    # heated build plate
    c.hline(10, 24, 32, kur[1])
    # Glowing molten top print layer
    c.hline(14, 20, 26, org[5])
    c.hline(15, 19, 26, yel[5])
    # Sintered metallic lattice below
    c.rect(13, 27, 21, 30, stl[4])
    c.vline(14, 27, 30, stl[6])
    c.px(16, 28, org[3])           # hollow lattice pocket
    c.px(18, 28, org[3])
    c.px(17, 29, whi[6])

    # Tempered glass specular reflection streaks across upper-left window corner
    c.line(9, 22, 12, 19, org[5])
    c.line(10, 23, 13, 20, yel[5])
    c.px(10, 20, whi[6])

    # --- 4) Right Side HMI Touchscreen & Control Console (x=31..43, y=17..35) ---
    c.rect(31, 17, 43, 35, kaw[3])
    c.vline(43, 17, 35, kaw[1])
    # Touchscreen HMI display (x=33..41, y=18..25)
    c.rect(33, 18, 41, 25, kur[0])
    c.rect(34, 19, 40, 24, nav[0])
    c.rect(35, 20, 38, 22, gls[5]) # cyan 3D wireframe slice preview
    c.px(36, 20, whi[6])
    c.hline(34, 39, 23, org[4])    # orange print progress bar 75%
    # Emergency stop mushroom button & pressure gauges (y=27..33)
    c.rect(33, 27, 36, 30, yel[4])
    c.rect(34, 28, 35, 29, red[4]) # red E-stop
    c.rect(38, 27, 41, 30, kur[1])
    c.px(39, 28, whi[6])           # argon pressure dial
    c.px(40, 29, grn[5])
    c.hline(33, 41, 32, kur[1])
    c.hline(33, 41, 34, kur[1])

    # --- 5) Lower Powder-Recovery Service Cabinet & Feet (x=4..43, y=36..44) ---
    c.hline(4, 43, 36, kur[0])
    c.rect(4, 37, 29, 43, kaw[2])
    c.hline(5, 28, 37, stl[4])
    c.vline(17, 37, 43, kur[0])    # double cabinet door seam
    c.vline(15, 39, 41, stl[5])    # latches
    c.vline(19, 39, 41, stl[5])
    # Louvered cooling grille & hazard stripe on right base (x=31..43, y=37..43)
    c.rect(31, 37, 43, 43, kur[2])
    for ly in (38, 40):
        c.hline(33, 41, ly, kur[0])
    for hx in range(6, 28, 4):
        c.px(hx, 42, yel[4])
        c.px(hx + 1, 43, org[4])
    # Heavy leveling feet
    c.rect(4, 43, 7, 44, kur[0])
    c.rect(40, 43, 43, 44, kur[0])

    return c


# ---------------------------------------------------------------------------
# 6. cp-w03-bot-chg (3x2 = 48x32, Class A)
# Low charging dock lined with three cute round glowing-eyed utility bots.
# ---------------------------------------------------------------------------
def make_bot_chg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    gls = R["glass"]
    tea = R["teal"]
    grn = R["green"]
    yel = R["yellow"]
    org = R["orange"]
    pnk = R["pink"]
    nav = R["navy"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 28, 44, 29, asp[0])
    c.hline(5, 42, 30, asp[1])

    # --- 1) Rear Multi-Bay Power Rail & Status Header (x=3..44, y=5..15) ---
    c.rect(3, 5, 44, 15, kur[0])
    c.px(3, 5, None)
    c.px(44, 5, None)
    # 3/4 Top rail cap (y=6..8)
    c.rect(4, 6, 43, 8, stl[4])
    c.hline(5, 42, 6, ibu[6])
    c.vline(4, 6, 8, ibu[6])
    # Power bus conduit & indicator strip on front face of backrail (y=9..14)
    c.rect(4, 9, 43, 14, kur[2])
    c.hline(4, 43, 9, stl[2])
    # Three bay charge indicator bars (Bay 1: 100% green, Bay 2: 85% cyan, Bay 3: charging amber)
    c.rect(8, 10, 13, 11, grn[5])
    c.rect(21, 10, 26, 11, gls[6])
    c.rect(34, 10, 39, 11, org[4])
    c.px(34, 10, yel[5])
    # Dividers between bays
    c.vline(17, 9, 15, stl[3])
    c.vline(30, 9, 15, stl[3])

    # --- 2) Low 3/4 Sloped Charging Pad Deck (x=2..45, y=15..28) ---
    c.rect(2, 15, 45, 28, kur[0])
    c.px(2, 15, None)
    c.px(45, 15, None)
    c.px(2, 28, None)
    c.px(45, 28, None)
    c.rect(3, 16, 44, 25, kur[1])
    c.vline(3, 16, 25, stl[3])
    c.vline(17, 16, 25, kur[2])
    c.vline(30, 16, 25, kur[2])
    # Recessed inductive dock rings under each bay
    for bx, glow in ((5, grn[4]), (18, gls[5]), (31, org[4])):
        c.frame(bx, 18, bx + 10, 24, glow)
    # Front beveled rubber ramp edge (y=26..27) with yellow guide ticks
    c.hline(3, 44, 26, stl[4])
    c.hline(3, 44, 27, kur[2])
    for gx in (6, 14, 19, 27, 32, 40):
        c.px(gx, 26, yel[4])

    # --- 3) Three Cute Round Glowing-Eyed Utility Bots Docked in Bays ---
    # Bot 1 (Left Bay, x=5..15, y=12..24): Clean White & Teal Sweeper Bot
    c.ellipse(10.0, 18.0, 5.2, 5.5, kur[0])
    c.ellipse(10.0, 17.5, 4.2, 4.4, cwh[4])
    c.ellipse(9.2, 15.6, 2.6, 1.8, whi[6])   # crisp top-left dome highlight
    c.hline(6, 14, 21, tea[4])               # teal bumper trim band
    # Curved dark visor face with two cute glowing cyan eyes
    c.rect(7, 17, 13, 20, nav[0])
    c.rect(8, 18, 9, 19, gls[6])
    c.px(8, 18, whi[6])
    c.rect(11, 18, 12, 19, gls[6])
    c.px(11, 18, whi[6])
    # Tiny side sweeper brush whisker
    c.px(5, 22, tea[5])
    c.px(15, 22, tea[5])

    # Bot 2 (Center Bay, x=18..29, y=11..24): Yellow Courier Pod Bot with Antenna
    c.vline(24, 9, 11, stl[5])               # stubby courier antenna
    c.px(24, 9, gls[6])
    c.ellipse(23.5, 18.0, 5.4, 5.6, kur[0])
    c.ellipse(23.5, 17.5, 4.4, 4.5, yel[4])
    c.hline(21, 25, 14, yel[5])              # top cargo hatch lid highlight
    c.hline(21, 26, 15, org[3])              # cargo hatch seam
    c.hline(19, 28, 21, kur[2])              # rubber bumper
    # Dark visor with cheerful glowing green eyes
    c.rect(20, 17, 27, 20, kur[0])
    c.rect(21, 18, 22, 19, grn[5])
    c.px(21, 18, whi[6])
    c.rect(25, 18, 26, 19, grn[5])
    c.px(25, 18, whi[6])

    # Bot 3 (Right Bay, x=31..42, y=12..24): Gunmetal & Pink-Amber Helper Bot
    c.ellipse(36.5, 18.0, 5.2, 5.5, kur[0])
    c.ellipse(36.5, 17.5, 4.2, 4.4, kaw[5])
    c.ellipse(35.5, 15.6, 2.5, 1.8, ibu[7])  # chrome dome highlight
    c.hline(35, 38, 13, stl[6])              # top carry handle bar
    c.hline(32, 41, 21, org[4])              # orange accent ring
    # Dark visor with glowing pink-magenta eyes
    c.rect(33, 17, 40, 20, nav[0])
    c.rect(34, 18, 35, 19, pnk[5])
    c.px(34, 18, whi[6])
    c.rect(38, 18, 39, 19, pnk[5])
    c.px(38, 18, whi[6])

    return c


# ---------------------------------------------------------------------------
# 7. cp-w03-bot-head (3x2 = 48x32, Class A)
# Glass display case holding chrome synthetic heads and glowing camera eye modules.
# ---------------------------------------------------------------------------
def make_bot_head() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    gls = R["glass"]
    tea = R["teal"]
    nav = R["navy"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    grn = R["green"]
    pnk = R["pink"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow + cyan under-cabinet glow
    c.rect(3, 28, 44, 29, asp[0])
    c.hline(5, 42, 30, asp[1])
    c.hline(10, 37, 29, gls[1])

    # --- 1) Outer Vitrine Frame & 3/4 Glass Top Plane (x=2..45, y=3..28) ---
    c.rect(2, 3, 45, 28, kur[0])
    c.px(2, 3, None)
    c.px(45, 3, None)

    # 3/4 Top Glass Roof Lid (y=4..10) framed in dark anodized steel
    c.rect(3, 4, 44, 10, gls[2])
    c.frame(3, 4, 44, 10, stl[3])
    c.hline(4, 43, 4, ibu[6])
    c.vline(3, 4, 10, ibu[6])
    c.hline(4, 43, 5, gls[4])
    # Crisp diagonal glass reflection streaks on top plane
    c.line(8, 9, 13, 5, gls[6])
    c.line(9, 9, 14, 5, whi[6])
    c.line(29, 9, 34, 5, gls[5])
    # Front upper aluminum light-bar rail (y=10)
    c.hline(3, 44, 10, stl[5])

    # --- 2) Illuminated Front Showcase Window & Contents (x=3..44, y=11..21) ---
    c.rect(3, 11, 44, 21, gls[0])
    c.vline(3, 11, 21, stl[4])
    c.vline(44, 11, 21, stl[2])
    # Internal LED top strip glow + dark velvet display shelf floor
    c.hline(4, 43, 11, gls[4])
    c.rect(4, 19, 43, 21, nav[1])
    c.hline(4, 43, 19, gls[3])

    # Item A (Left Stand, x=7..15, y=12..20): Polished Chrome Synthetic Android Head
    c.rect(9, 19, 13, 20, kur[2])  # pedestal stand
    c.rect(8, 12, 14, 18, kur[0])
    c.px(8, 12, None)
    c.px(14, 12, None)
    c.rect(9, 13, 13, 17, stl[5])
    c.hline(9, 12, 13, whi[6])     # chrome brow highlight
    c.vline(9, 13, 16, whi[6])
    c.vline(13, 14, 17, stl[3])
    # Glowing cyan visor optic slit
    c.hline(9, 13, 15, gls[6])
    c.px(10, 15, whi[6])
    c.px(11, 17, kur[1])           # synthetic mouth seam
    c.rect(14, 19, 16, 20, whi[6]) # tiny spec plaque

    # Item B (Center Stand, x=19..27, y=11..20): White Porcelain Droid Head with Bionic Red/Amber Eyes
    c.rect(21, 19, 25, 20, kur[2])
    c.rect(20, 11, 26, 18, kur[0])
    c.px(20, 11, None)
    c.px(26, 11, None)
    c.rect(21, 12, 25, 17, cwh[5])
    c.hline(21, 24, 12, whi[6])
    c.vline(21, 12, 16, whi[6])
    c.vline(25, 13, 17, stl[4])    # exposed chrome right temple panel
    c.px(25, 14, org[4])
    # Twin glowing red/amber optical lenses
    c.px(22, 15, red[4])
    c.px(24, 15, yel[5])
    c.px(23, 17, cwh[2])

    # Item C (Right Velvet Tray, x=30..42, y=13..20): Optical Camera Eye Modules & Sensor Lenses
    c.rect(30, 16, 42, 20, kur[0])
    c.rect(31, 17, 41, 19, kur[2])
    # Three precision camera eye spheres / multi-lens pods on velvet tray
    # Pod 1: cyan-white ocular globe
    c.rect(31, 14, 34, 17, kur[0])
    c.rect(32, 15, 33, 16, whi[6])
    c.px(33, 15, gls[6])
    # Pod 2: gold-ringed green night-vision lens module
    c.rect(35, 13, 38, 17, kur[0])
    c.rect(36, 14, 37, 16, yel[4])
    c.px(36, 15, grn[5])
    c.px(37, 14, whi[6])
    # Pod 3: magenta-red targeting camera cluster
    c.rect(39, 14, 42, 17, kur[0])
    c.rect(40, 15, 41, 16, stl[5])
    c.px(40, 15, pnk[5])
    c.px(41, 16, red[4])

    # Subtle front glass reflection ticks
    c.line(5, 15, 7, 13, gls[5])
    c.px(41, 12, whi[6])
    c.px(40, 13, gls[5])

    # --- 3) Lower Brushed-Steel Cabinet Base with Neon Cyan Trim (y=22..28) ---
    c.hline(3, 44, 22, stl[5])
    c.hline(4, 43, 23, gls[6])     # glowing cyan accent strip
    c.rect(3, 24, 44, 27, kaw[2])
    c.vline(3, 24, 27, kaw[4])
    c.vline(24, 24, 27, kur[0])    # sliding cabinet seam
    c.px(22, 25, stl[6])           # cylinder lock
    c.px(26, 25, stl[6])
    c.hline(4, 43, 27, kur[1])

    return c


# ---------------------------------------------------------------------------
# 8. cp-w03-bot-arm (2x2 = 32x32, Class A)
# Mounted articulated silver prosthetic arm connected to glowing telemetry wires.
# ---------------------------------------------------------------------------
def make_bot_arm() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    gls = R["glass"]
    tea = R["teal"]
    pnk = R["pink"]
    org = R["orange"]
    yel = R["yellow"]
    grn = R["green"]
    red = R["red"]
    nav = R["navy"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 28, 28, 29, asp[0])
    c.hline(5, 26, 30, asp[1])

    # --- 1) Compact Heavy Calibration Test Bench (x=3..28, y=15..28) ---
    c.rect(3, 15, 28, 28, kur[0])
    c.px(3, 15, None)
    c.px(28, 15, None)
    # 3/4 Top Slotted Steel Fixture Plate (y=16..21)
    c.rect(4, 16, 27, 21, stl[3])
    c.hline(5, 26, 16, ibu[6])
    c.vline(4, 16, 21, ibu[6])
    c.hline(6, 17, 18, kur[2])     # T-slot grooves
    c.hline(6, 17, 20, kur[2])
    # Front vertical cabinet apron & sturdy steel legs (y=22..27)
    c.rect(4, 22, 27, 27, kaw[2])
    c.hline(4, 27, 22, stl[5])
    c.rect(6, 24, 14, 26, kur[1])  # recessed panel with hazard badge
    c.px(7, 25, yel[4])
    c.px(8, 25, yel[4])
    c.px(12, 25, grn[5])
    c.rect(17, 24, 25, 26, kur[1])
    c.hline(19, 23, 25, gls[5])

    # Telemetry Analyzer Box bolted on right side of bench top (x=19..27, y=12..19)
    c.rect(19, 12, 27, 19, kur[0])
    c.rect(20, 13, 26, 14, stl[4])
    c.hline(20, 25, 13, whi[6])
    c.rect(20, 15, 26, 18, nav[0])
    c.px(21, 16, gls[6])
    c.px(22, 15, grn[5])
    c.px(23, 16, pnk[5])
    c.px(24, 15, yel[5])
    c.px(25, 17, red[4])

    # --- 2) Mounted Articulated Silver Cybernetic Prosthetic Arm (x=6..21, y=2..20) ---
    # Heavy circular rotary torque collar bolted to bench (x=6..14, y=16..20)
    c.rect(6, 16, 14, 20, kur[0])
    c.rect(7, 17, 13, 19, kur[2])
    c.hline(8, 12, 17, stl[5])
    c.hline(8, 12, 19, gls[5])     # glowing cyan torque sensor ring

    # Lower vertical/angled forearm strut & exposed hydraulic piston (x=8..13, y=9..17)
    c.rect(8, 9, 13, 17, kur[0])
    c.rect(9, 10, 11, 16, stl[5])  # main brushed-silver radius plating
    c.vline(9, 10, 16, whi[6])     # crisp top-left chrome highlight
    c.vline(12, 11, 16, stl[3])    # secondary ulna piston
    c.px(11, 13, org[4])           # copper servo coil accent
    c.px(11, 14, kur[1])

    # Elbow / Wrist rotary cuff joint (x=9..14, y=7..10)
    c.rect(9, 7, 14, 10, kur[0])
    c.rect(10, 8, 13, 9, kur[2])
    c.px(10, 8, yel[4])            # yellow calibration mark
    c.px(12, 8, gls[6])

    # Articulated Silver-White Cybernetic Hand & Splayed Fingers (x=10..19, y=2..8)
    # Palm assembly (x=11..16, y=5..8)
    c.rect(11, 5, 16, 8, kur[0])
    c.rect(12, 5, 15, 7, cwh[5])
    c.px(12, 5, whi[6])
    c.px(14, 6, gls[6])            # glowing palm sensor node
    # Opposable cyber-thumb on left (x=9..11, y=4..6)
    c.rect(9, 4, 11, 6, kur[0])
    c.px(10, 5, whi[6])
    c.px(9, 4, gls[6])
    # Four articulated fingers fanning upward-right (y=1..5)
    for fx, fy, tip_c in ((12, 2, whi[6]), (14, 1, whi[6]), (16, 2, cwh[5]), (18, 3, stl[5])):
        c.vline(fx, fy, 5, kur[0])
        c.vline(fx, fy + 1, 4, tip_c)
        c.px(fx, fy, gls[6])       # glowing cyan tactile fingertip

    # --- 3) Glowing Telemetry Fiber-Optic Wires Connecting Arm to Analyzer ---
    # Cyan wire from wrist to analyzer
    c.line(13, 9, 19, 14, gls[6])
    # Magenta wire from mid-forearm to analyzer
    c.line(12, 12, 19, 16, pnk[4])
    # Amber wire from lower actuator port to analyzer
    c.line(13, 15, 19, 17, org[4])

    return c


# ---------------------------------------------------------------------------
# 9. cp-w03-bot-cell (2x3 = 32x48, Class A)
# Illuminated retail stand stocked with glowing cyan and amber energy packs.
# ---------------------------------------------------------------------------
def make_bot_cell() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    gls = R["glass"]
    tea = R["teal"]
    org = R["orange"]
    yel = R["yellow"]
    grn = R["green"]
    nav = R["navy"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow + dual cyan/amber floor glow
    c.rect(3, 44, 28, 46, asp[0])
    c.hline(5, 26, 47, asp[1])
    c.hline(7, 15, 45, gls[1])
    c.hline(16, 24, 45, org[0])

    # --- 1) Tall Retail Kiosk Body & 3/4 Canopy Header (x=3..28, y=2..44) ---
    c.rect(3, 2, 28, 44, kur[0])
    c.px(3, 2, None)
    c.px(28, 2, None)

    # 3/4 Top Steel Hood Plane (y=3..6)
    c.rect(4, 3, 27, 6, kaw[3])
    c.hline(5, 26, 3, ibu[6])
    c.vline(4, 3, 6, ibu[6])
    c.hline(4, 27, 6, stl[5])

    # Illuminated Battery Marquee Signboard (x=4..27, y=7..12)
    c.rect(4, 7, 27, 12, nav[0])
    c.frame(4, 7, 27, 12, gls[5])
    c.hline(4, 18, 7, gls[6])
    # Glowing battery + lightning icon on left (x=6..13, y=8..11)
    c.rect(6, 8, 12, 11, org[4])
    c.px(13, 9, yel[5])
    c.px(13, 10, yel[5])
    c.px(8, 9, whi[6])
    c.px(9, 9, yel[5])
    c.px(9, 10, whi[6])
    c.px(10, 10, yel[5])
    # Neon cyan level bars on right (x=16..25, y=9..10)
    c.hline(16, 25, 9, whi[6])
    c.hline(16, 23, 10, gls[6])

    # Vertical structural side pillars with cyan LED edge piping (y=13..41)
    c.rect(4, 13, 5, 41, stl[4])
    c.vline(4, 13, 41, ibu[6])
    c.vline(6, 13, 40, gls[5])
    c.rect(26, 13, 27, 41, stl[2])
    c.vline(25, 13, 40, gls[4])

    # Dark backlit display interior
    c.rect(7, 13, 24, 40, nav[0])

    # --- 2) Shelf 1 (y=13..20): Four Cylindrical Cyan Lithium-Plasma Cells ---
    for cx in (8, 12, 16, 20):
        c.rect(cx, 14, cx + 3, 20, kur[0])
        c.hline(cx + 1, cx + 2, 14, stl[5])    # positive terminal cap
        c.rect(cx + 1, 15, cx + 2, 19, tea[4]) # plasma core
        c.vline(cx + 1, 15, 18, gls[6])
        c.px(cx + 1, 15, whi[6])               # bright specular
    # Shelf 1 lip & price tags (y=21..22)
    c.hline(6, 25, 21, stl[5])
    c.hline(6, 25, 22, kur[2])
    c.hline(9, 11, 21, yel[4])
    c.hline(19, 21, 21, whi[6])

    # --- 3) Shelf 2 (y=23..30): Three Medium Amber-Plasma Packs & One Cyan Pack ---
    for idx, cx in enumerate((8, 13, 18)):
        c.rect(cx, 24, cx + 4, 30, kur[0])
        c.rect(cx + 1, 24, cx + 3, 29, kur[2])
        if idx < 2:
            c.rect(cx + 1, 25, cx + 3, 28, org[4])
            c.hline(cx + 1, cx + 2, 25, yel[5])
            c.px(cx + 1, 26, whi[6])
        else:
            c.rect(cx + 1, 25, cx + 3, 28, gls[5])
            c.hline(cx + 1, cx + 2, 25, whi[6])
    # Slim bonus cell on right (x=23..24)
    c.vline(23, 25, 29, org[5])
    c.px(23, 25, yel[5])

    # Shelf 2 lip & tags (y=31..32)
    c.hline(6, 25, 31, stl[5])
    c.hline(6, 25, 32, kur[2])
    c.hline(10, 13, 31, yel[4])
    c.hline(18, 21, 31, grn[5])

    # --- 4) Shelf 3 (y=33..40): Two Heavy Dual-Core Industrial Battery Blocks ---
    # Left heavy cyan dual-cell block (x=8..15, y=33..40)
    c.rect(8, 33, 15, 40, kur[0])
    c.hline(10, 13, 33, stl[5])    # top carry handle
    c.rect(9, 34, 14, 39, kur[2])
    c.rect(10, 35, 11, 38, gls[6])
    c.px(10, 35, whi[6])
    c.rect(12, 35, 13, 38, tea[4])
    # Right heavy amber dual-cell block (x=16..23, y=33..40)
    c.rect(16, 33, 23, 40, kur[0])
    c.hline(18, 21, 33, stl[5])
    c.rect(17, 34, 22, 39, kur[2])
    c.rect(18, 35, 19, 38, yel[5])
    c.px(18, 35, whi[6])
    c.rect(20, 35, 21, 38, org[4])

    # --- 5) Grounded Plinth Base & Caution Stripe (y=41..44) ---
    c.hline(4, 27, 41, stl[4])
    c.rect(4, 42, 27, 43, kur[2])
    for hx in range(6, 26, 4):
        c.px(hx, 42, yel[4])
        c.px(hx + 1, 43, org[4])

    return c


# ---------------------------------------------------------------------------
# 10. cp-w03-bot-grid (3x2 = 48x32, Class C, decal)
# Walkable dark teal-grid ESD workshop floor mat.
# ---------------------------------------------------------------------------
def make_bot_grid() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    tea = R["teal"]
    mid = R["midori"]
    yel = R["yellow"]
    org = R["orange"]

    # Flat walkable Class C decal (no vertical elevation, no drop shadow)
    # Outer beveled anti-fatigue rubber mat silhouette (x=1..46, y=1..30) with chamfered corners
    c.rect(1, 1, 46, 30, kur[0])
    for cx, cy in (
        (1, 1), (2, 1), (1, 2),
        (46, 1), (45, 1), (46, 2),
        (1, 30), (2, 30), (1, 29),
        (46, 30), (45, 30), (46, 29),
    ):
        c.px(cx, cy, None)

    # Interlocking rubber bevel border (x=2..45, y=2..29) with top-left subtle sheen
    c.rect(2, 2, 45, 29, kur[1])
    c.hline(3, 43, 2, kur[2])
    c.vline(2, 3, 27, kur[2])
    # Subtle rubber interlock teeth notches along outer edge
    for tx in range(8, 42, 6):
        c.px(tx, 1, kur[1])
        c.px(tx, 30, kur[1])
    for ty in range(7, 26, 6):
        c.px(1, ty, kur[1])
        c.px(46, ty, kur[1])

    # Muted yellow ESD corner safety chevrons flush on beveled rubber rim
    for hx in (4, 6, 39, 41):
        c.px(hx, 2, yel[3])
        c.px(hx + 1, 3, org[2])
        c.px(hx, 29, yel[2])
        c.px(hx + 1, 28, org[2])

    # --- Main Dark Teal ESD Dissipative Conductive Surface (x=4..43, y=4..27) ---
    c.rect(4, 4, 43, 27, tea[0])
    c.frame(4, 4, 43, 27, tea[1])

    # Subtle lived-in workshop wear patches (flat dark midori/slate scuffs)
    c.rect(11, 9, 18, 14, mid[0])
    c.rect(28, 17, 36, 22, mid[1])

    # Precision anti-static conductive teal grid (6px x 5px cell pitch)
    for gx in range(9, 40, 6):
        c.vline(gx, 5, 26, tea[1])
    for gy in range(8, 25, 5):
        c.hline(5, 42, gy, tea[1])
    # Crisp conductive intersection micro-dots
    for gx in range(9, 40, 6):
        for gy in range(8, 25, 5):
            c.px(gx, gy, tea[3])

    # Center Droid Calibration Stance Reticle printed flush on mat (x=19..28, y=11..20)
    c.hline(20, 22, 11, tea[3])
    c.hline(25, 27, 11, tea[3])
    c.hline(20, 22, 20, tea[3])
    c.hline(25, 27, 20, tea[3])
    c.vline(19, 12, 14, tea[3])
    c.vline(19, 17, 19, tea[3])
    c.vline(28, 12, 14, tea[3])
    c.vline(28, 17, 19, tea[3])
    c.hline(23, 24, 15, gls[4])
    c.hline(23, 24, 16, tea[2])

    # Corner brass/yellow ESD grounding snap stud (top-left x=5..6, y=5..6) & flat ground lead
    c.rect(5, 5, 6, 6, yel[4])
    c.px(5, 5, yel[5])
    c.hline(2, 4, 5, stl[3])

    # Tiny flush printed ESD spec badge at bottom-right corner of mat (x=36..41, y=24..25)
    c.rect(36, 24, 41, 25, tea[2])
    c.px(37, 24, yel[4])
    c.px(39, 24, tea[4])
    c.px(40, 24, tea[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("cp-w03-bot-crad", 2, 3, "Class A", make_bot_crad),
    ("cp-w03-bot-pet", 2, 2, "Class A", make_bot_pet),
    ("cp-w03-bot-part", 3, 3, "Class A", make_bot_part),
    ("cp-w03-bot-bnch", 3, 2, "Class A", make_bot_bnch),
    ("cp-w03-bot-3d", 3, 3, "Class A", make_bot_3d),
    ("cp-w03-bot-chg", 3, 2, "Class A", make_bot_chg),
    ("cp-w03-bot-head", 3, 2, "Class A", make_bot_head),
    ("cp-w03-bot-arm", 2, 2, "Class A", make_bot_arm),
    ("cp-w03-bot-cell", 2, 3, "Class A", make_bot_cell),
    ("cp-w03-bot-grid", 3, 2, "Class C (decal)", make_bot_grid),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 18, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Cyberpunk City cp03_slum_transit_vehicles - Batch cp03_b08 Robot Workshop, Android Repair & Battery Shop (4x QA + 1x)",
        fill=(232, 238, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 28, 44, 255), outline=(64, 66, 96, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 42, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 52, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 70, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 70, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(90, 96, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 42, 62, 255), outline=(92, 98, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("cp-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(158, 168, 196, 255))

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
