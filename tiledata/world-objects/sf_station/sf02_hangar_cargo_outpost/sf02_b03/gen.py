#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF02 batch sf02_b03.

Slug: sf02_hangar_cargo_outpost / Batch: sf02_b03
Title: 메카·로봇 정비 베이·드론 공방 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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

Color = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[Color]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[Color]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[Color] = []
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

    def px(self, x: int, y: int, col: Color | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: Color) -> None:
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

    def poly(self, pts: list[tuple[float, float]], col: Color) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(min(ys)))
        y_max = min(self.h - 1, int(max(ys)) + 1)
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    xs.append(x1 + (py - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(round(xs[k]))
                xb = int(round(xs[k + 1])) - 1
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: Color) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w02-mch-bay (4x4 = 64x64, Class A)
# Tall steel mech-bay gantry frame with overhead clamps and glowing calibration floodlights.
# ---------------------------------------------------------------------------
def make_mch_bay() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    pav = R["pavement"]
    asp = R["asphalt"]
    ora = R["orange"]
    gls = R["glass"]
    tel = R["teal"]
    whi = R["white"]
    red = R["red"]
    grn = R["green"]

    # Soft bottom-right ground contact shadow
    c.ellipse(33.5, 57.5, 29.0, 5.2, asp[0])
    c.shadow_under(5, 61, 56, 61, asp[0])
    c.shadow_under(7, 62, 61, 62, pav[0])

    # --- Base Docking Platform (U-shaped 3/4 deck y=45..60) ---
    # Rear bridge pad connecting towers
    c.poly([(5, 45), (58, 45), (61, 52), (2, 52)], kur[1])
    c.poly([(6, 46), (57, 46), (59, 51), (4, 51)], pav[2])
    c.hline(7, 56, 46, pav[4])  # top-left sunlit rear edge
    # Left & right extended mech foot-docking piers (y=48..59)
    # Left pier (x=2..23)
    c.poly([(2, 50), (23, 50), (23, 58), (4, 59), (2, 56)], kur[0])
    c.poly([(3, 50), (22, 50), (22, 55), (3, 55)], pav[3])
    c.hline(4, 21, 50, pav[5])
    c.rect(3, 56, 22, 58, kur[2])  # front elevation of left pier
    # Right pier (x=40..61)
    c.poly([(40, 50), (61, 50), (61, 56), (59, 59), (40, 58)], kur[0])
    c.poly([(41, 50), (60, 50), (60, 55), (41, 55)], pav[3])
    c.hline(42, 59, 50, pav[4])
    c.rect(41, 56, 60, 58, kur[2])  # front elevation of right pier

    # Central recessed pit deck & ramp apron (x=23..40, y=48..59)
    c.rect(23, 48, 40, 57, kur[1])
    c.rect(24, 49, 39, 55, asp[1])
    for gx in range(25, 39, 2):
        c.vline(gx, 50, 54, kur[0])
        c.vline(gx + 1, 50, 54, stl[3])
    # Front hazard-striped threshold lip across piers & pit
    for hx in range(4, 59):
        stripe_col = ora[4] if ((hx + 1) // 3) % 2 == 0 else kur[1]
        if hx <= 22 or hx >= 41:
            c.px(hx, 57, stripe_col)
        else:
            c.px(hx, 56, stripe_col)
            c.px(hx, 57, kur[0])

    # Recessed mech foot-clamp pads on deck
    c.frame(14, 51, 21, 54, kur[1])
    c.rect(15, 52, 20, 53, stl[2])
    c.px(15, 52, tel[4])
    c.frame(42, 51, 49, 54, kur[1])
    c.rect(43, 52, 48, 53, stl[2])
    c.px(48, 52, tel[4])

    # --- Twin Vertical Lattice Gantry Towers (Left x=4..16, Right x=47..59, y=12..54) ---
    for side, tx0 in (("L", 4), ("R", 47)):
        tx1 = tx0 + 12
        # Outer dark-steel outline
        c.rect(tx0, 13, tx1, 53, kur[0])
        # Front-left sunlit column vs right shaded column
        c.rect(tx0 + 1, 14, tx0 + 3, 52, stl[4] if side == "L" else stl[3])
        c.vline(tx0 + 1, 14, 52, stl[5] if side == "L" else stl[4])
        c.rect(tx1 - 3, 14, tx1 - 1, 52, stl[2])
        c.vline(tx1 - 1, 14, 52, kur[2])
        # Open truss interior bay (tx0+4..tx1-4)
        c.rect(tx0 + 4, 14, tx1 - 4, 52, asp[0])
        # Horizontal girder levels + X-bracing
        for gy in (18, 26, 35, 44):
            c.rect(tx0 + 1, gy, tx1 - 1, gy + 1, stl[3])
            c.hline(tx0 + 1, tx1 - 1, gy, stl[5])
        for y_top, y_bot in ((19, 25), (27, 34), (36, 43), (45, 51)):
            c.line(tx0 + 4, y_top, tx1 - 4, y_bot, stl[3])
            c.line(tx1 - 4, y_top, tx0 + 4, y_bot, stl[2])
        # Tower base anchor boots
        c.rect(tx0 - 1, 50, tx1 + 1, 54, kur[1])
        c.rect(tx0, 50, tx1, 52, stl[3])
        c.hline(tx0, tx1, 50, stl[5])
        for bx in (tx0 + 1, tx0 + 6, tx1 - 1):
            c.px(bx, 52, ibu[6])

    # Mid-level inward catwalk service arms & railings (y=29..36)
    # Left catwalk (x=15..23)
    c.rect(15, 31, 23, 35, kur[1])
    c.rect(16, 31, 22, 33, pav[4])  # 3/4 catwalk floor top
    c.hline(16, 22, 29, ora[4])     # safety rail top bar
    c.vline(16, 29, 32, ora[3])
    c.vline(19, 29, 32, ora[3])
    c.vline(22, 29, 32, ora[4])
    # Right catwalk (x=40..48)
    c.rect(40, 31, 48, 35, kur[1])
    c.rect(41, 31, 47, 33, pav[3])
    c.hline(41, 47, 29, ora[4])
    c.vline(41, 29, 32, ora[4])
    c.vline(44, 29, 32, ora[3])
    c.vline(47, 29, 32, ora[3])

    # Hanging yellow power umbilical cables curving down inner tower sides
    for cy, cx_off in ((18, 17), (19, 17), (20, 18), (21, 18), (22, 18), (23, 18), (24, 17), (25, 17)):
        c.px(cx_off, cy, ora[4])
        c.px(cx_off + 1, cy, kur[1])
        c.px(63 - cx_off, cy, ora[3])
        c.px(62 - cx_off, cy, kur[1])

    # --- Overhead Spanning Bridge Gantry (x=2..61, y=2..17) ---
    # Deep 3/4 visible top plane (y=2..9) + detailed front truss elevation (y=10..17)
    c.poly([(5, 2), (58, 2), (61, 9), (2, 9)], kur[0])
    c.poly([(6, 3), (57, 3), (60, 9), (3, 9)], stl[4])
    c.hline(6, 57, 3, stl[6])  # top-left bright roof bevel
    c.hline(4, 59, 9, whi[4])  # crisp front lip highlight of top bridge plane
    # Top catwalk grating & overhead conduit pipes along y=4..8
    c.rect(9, 5, 54, 7, kur[2])
    for rx in range(10, 54, 3):
        c.vline(rx, 5, 7, stl[5])
    # Twin overhead winch motor housings on bridge top (x=18..24 and x=39..45)
    for wx0 in (18, 39):
        c.rect(wx0, 2, wx0 + 6, 7, kur[1])
        c.rect(wx0 + 1, 3, wx0 + 5, 5, ibu[5])
        c.hline(wx0 + 1, wx0 + 5, 3, whi[5])
        c.rect(wx0 + 1, 6, wx0 + 5, 7, stl[2])
        c.px(wx0 + 5, 6, ora[4])

    # Front truss girder elevation (y=10..16)
    c.rect(2, 10, 61, 16, kur[0])
    c.rect(3, 10, 60, 11, stl[3])
    c.rect(3, 15, 60, 16, stl[2])
    c.rect(4, 12, 59, 14, kur[1])
    for tx in range(5, 58, 6):
        c.line(tx, 12, tx + 3, 14, stl[4])
        c.line(tx + 3, 14, tx + 5, 12, stl[3])
    # Center gantry bay number/hazard badge (x=28..35, y=10..15)
    c.rect(27, 10, 36, 15, kur[0])
    c.rect(28, 11, 35, 14, ora[4])
    c.px(29, 12, kur[0])
    c.px(30, 13, kur[0])
    c.px(33, 12, kur[0])
    c.px(34, 13, kur[0])

    # --- Overhead Suspended Mech Collar Docking Clamps (x=21..42, y=17..26) ---
    # Left clamp jaw
    c.rect(22, 17, 26, 21, kur[1])
    c.vline(23, 17, 20, whi[4])  # chrome hydraulic rod
    c.vline(24, 17, 20, stl[3])
    c.poly([(20, 21), (27, 21), (26, 26), (23, 26), (20, 23)], kur[1])
    c.poly([(21, 22), (26, 22), (25, 25), (21, 23)], ibu[4])
    c.px(26, 24, ora[4])
    # Right clamp jaw
    c.rect(37, 17, 41, 21, kur[1])
    c.vline(39, 17, 20, whi[4])
    c.vline(40, 17, 20, stl[3])
    c.poly([(36, 21), (43, 21), (43, 23), (40, 26), (37, 26)], kur[1])
    c.poly([(37, 22), (42, 22), (42, 23), (38, 25)], ibu[4])
    c.px(37, 24, ora[4])
    # Center laser alignment module under bridge
    c.rect(30, 17, 33, 19, kur[1])
    c.hline(31, 32, 18, red[4])

    # --- Four Glowing Cyan Calibration Floodlights ---
    # Upper-left & upper-right under bridge + mid-left & mid-right under catwalks
    flood_coords = [(14, 16), (45, 16), (16, 35), (43, 35)]
    for fx, fy in flood_coords:
        c.rect(fx, fy, fx + 4, fy + 4, kur[0])
        c.rect(fx + 1, fy + 1, fx + 3, fy + 3, gls[5])
        c.px(fx + 1, fy + 1, whi[6])
        c.px(fx + 2, fy + 2, gls[6])
        c.px(fx + 3, fy + 3, tel[4])

    # Tower status beacons (green ready + red safety)
    c.px(6, 15, grn[5])
    c.px(7, 15, grn[4])
    c.px(56, 15, grn[5])
    c.px(57, 15, grn[4])
    c.px(6, 46, red[4])
    c.px(57, 46, red[4])

    return c


# ---------------------------------------------------------------------------
# 2. sf-w02-mch-torso (3x3 = 48x48, Class A)
# Armored white-and-slate bipedal mech cockpit hull suspended on support jacks.
# ---------------------------------------------------------------------------
def make_mch_torso() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    whi = R["white"]
    til = R["tile"]
    ora = R["orange"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    asp = R["asphalt"]
    pav = R["pavement"]

    # Ground contact shadow
    c.ellipse(24.5, 42.0, 20.5, 4.5, asp[0])
    c.shadow_under(6, 44, 42, 45, asp[0])

    # --- Heavy Hydraulic Support Jack Cradle Base (y=33..45) ---
    # 3/4 flat steel cradle frame on floor
    c.poly([(6, 36), (41, 36), (44, 42), (3, 42)], kur[0])
    c.poly([(7, 37), (40, 37), (42, 41), (5, 41)], pav[2])
    c.hline(8, 39, 37, pav[4])
    c.rect(4, 42, 43, 44, kur[2])
    c.hline(4, 43, 44, kur[0])
    # Hazard ticks on cradle front skirt
    for hx in (7, 8, 13, 14, 33, 34, 39, 40):
        c.px(hx, 43, ora[4])
    # Center oil catch-tray & coiled diagnostic cable on cradle floor
    c.rect(16, 38, 31, 41, asp[1])
    c.hline(18, 25, 40, ora[3])
    c.px(26, 39, ora[4])

    # Left & Right Vertical Hydraulic Jack Columns lifting mech underarm/rib mounts (y=22..41)
    for jx in (8, 36):
        # Amber outer jack cylinder
        c.rect(jx, 29, jx + 4, 40, kur[0])
        c.rect(jx + 1, 30, jx + 3, 39, ora[3])
        c.vline(jx + 1, 30, 39, ora[5])
        c.vline(jx + 3, 30, 39, ora[2])
        # Gleaming chrome piston shaft extending up into shoulder/rib cradle
        c.vline(jx + 1, 22, 29, whi[5])
        c.vline(jx + 2, 22, 29, stl[4])
        c.vline(jx + 3, 22, 29, kur[2])
        # Jack saddle pad
        c.rect(jx - 1, 21, jx + 5, 23, kur[1])
        c.hline(jx, jx + 4, 21, stl[5])

    # --- Exposed Mech Waist Rotary Actuator & Spine Pistons (x=17..30, y=28..36) ---
    c.ellipse(23.5, 33.0, 6.2, 3.0, kur[0])
    c.ellipse(23.5, 32.5, 5.2, 2.2, stl[2])
    c.rect(18, 28, 29, 33, kur[1])
    # Twin chrome spine hydraulic pistons
    c.vline(19, 28, 33, whi[4])
    c.vline(20, 28, 33, stl[3])
    c.vline(27, 28, 33, whi[4])
    c.vline(28, 28, 33, stl[3])
    # Central spinal gear ring
    c.rect(22, 29, 25, 34, kur[2])
    c.hline(22, 25, 30, stl[5])
    c.hline(22, 25, 32, stl[4])
    # Dangling disconnected power coupling wires
    c.px(21, 35, ora[4])
    c.px(21, 36, red[4])
    c.px(26, 35, tel[4])

    # --- Armored Mech Upper Torso & Shoulder Pauldrons (y=4..30) ---
    # Left Shoulder Pauldron (x=4..16, y=7..22) - True 3/4 top + angled front armor
    c.poly([(5, 8), (15, 6), (17, 13), (15, 22), (5, 21), (3, 14)], kur[0])
    # 3/4 top plane of left pauldron (y=7..14)
    c.poly([(6, 9), (15, 7), (16, 13), (4, 14)], whi[5])
    c.line(6, 9, 15, 7, whi[6])
    # Front face of left pauldron (y=14..21)
    c.poly([(4, 15), (16, 14), (15, 21), (6, 20)], whi[3])
    c.hline(5, 15, 14, whi[6])  # sharp armor ridge highlight
    # Blue-slate accent stripe & red Squadron chevron on left shoulder
    c.rect(6, 16, 12, 18, til[3])
    c.hline(6, 12, 16, til[5])
    c.px(6, 11, red[3])
    c.px(7, 11, red[4])

    # Right Shoulder Pauldron (x=31..43, y=7..22)
    c.poly([(32, 6), (42, 8), (44, 14), (42, 21), (32, 22), (30, 13)], kur[0])
    # 3/4 top plane of right pauldron
    c.poly([(32, 7), (41, 9), (43, 14), (31, 13)], whi[4])
    c.line(32, 7, 41, 9, whi[5])
    # Front face of right pauldron (slightly more shaded than left due to top-left light)
    c.poly([(31, 14), (43, 15), (41, 20), (32, 21)], whi[2])
    c.hline(32, 42, 14, whi[5])
    c.rect(35, 16, 41, 18, til[2])
    c.hline(35, 41, 16, til[4])
    c.px(40, 11, red[3])
    c.px(41, 11, red[3])

    # Dorsal Backpack Thruster Cowls behind shoulders (y=4..10)
    for bx0 in (13, 29):
        c.rect(bx0, 4, bx0 + 5, 9, kur[0])
        c.rect(bx0 + 1, 5, bx0 + 4, 7, til[3])
        c.hline(bx0 + 1, bx0 + 4, 5, til[5])
        c.hline(bx0 + 1, bx0 + 4, 8, kur[2])

    # Core Chest & Cockpit Hull (x=13..34, y=8..29)
    c.poly([(15, 8), (32, 8), (35, 15), (33, 27), (28, 29), (19, 29), (14, 27), (12, 15)], kur[0])
    # 3/4 Upper Chest Deck / Collar Plate (y=9..15)
    c.poly([(16, 9), (31, 9), (34, 15), (13, 15)], til[4])
    c.hline(16, 31, 9, til[6])
    # White outer chest pectoral armor blocks (left x=13..19, right x=28..34, y=15..25)
    c.rect(13, 15, 19, 25, whi[4])
    c.hline(13, 19, 15, whi[6])
    c.rect(28, 15, 34, 25, whi[3])
    c.hline(28, 34, 15, whi[5])
    # Recessed amber turbine cooling intake vents in chest blocks (y=18..22)
    for vx0 in (14, 29):
        c.rect(vx0, 18, vx0 + 4, 22, kur[0])
        c.hline(vx0 + 1, vx0 + 3, 19, ora[4])
        c.hline(vx0 + 1, vx0 + 3, 21, ora[3])

    # Central Protruding Armored Pilot Cockpit Block (x=19..28, y=14..28)
    c.poly([(20, 14), (27, 14), (29, 19), (27, 28), (20, 28), (18, 19)], kur[0])
    # 3/4 top hood of cockpit block
    c.poly([(20, 15), (27, 15), (28, 19), (19, 19)], til[5])
    c.hline(21, 26, 15, whi[5])
    # Glowing armored panoramic pilot visor slit (y=19..21)
    c.rect(20, 19, 27, 21, gls[2])
    c.hline(20, 26, 20, gls[5])
    c.px(21, 20, whi[6])
    c.px(22, 20, gls[6])
    # Lower crimson pilot hatch door (y=22..27)
    c.rect(20, 22, 27, 27, red[2])
    c.rect(21, 22, 26, 25, red[3])
    c.hline(21, 26, 22, red[4])
    c.hline(22, 25, 26, ora[4])  # emergency release latch

    # --- Mech Head / Sensor Turret Unit (x=19..28, y=3..13) ---
    c.poly([(20, 4), (27, 4), (28, 8), (27, 12), (20, 12), (19, 8)], kur[0])
    # 3/4 helmet crown top plane (y=5..8)
    c.rect(20, 5, 27, 8, whi[5])
    c.hline(21, 26, 5, whi[6])
    c.rect(23, 4, 24, 7, red[3])  # central sensor crest
    # Glowing cyan main combat visor (y=9..10) + chin guard (y=11)
    c.rect(20, 9, 27, 10, gls[4])
    c.hline(21, 25, 9, tel[5])
    c.px(21, 9, whi[6])
    c.hline(21, 26, 11, whi[3])
    # V-fin / twin comms antennas rising from head sides
    c.line(19, 7, 16, 3, whi[5])
    c.px(16, 3, ora[5])
    c.line(28, 7, 31, 3, whi[4])
    c.px(31, 3, ora[4])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w02-mch-arm (2x2 = 32x32, Class A)
# Articulated hydraulic mechanical robot arm mounted on a heavy steel test stand.
# ---------------------------------------------------------------------------
def make_mch_arm() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    whi = R["white"]
    til = R["tile"]
    ora = R["orange"]
    gls = R["glass"]
    tel = R["teal"]
    asp = R["asphalt"]
    pav = R["pavement"]

    # Ground contact shadow
    c.shadow_under(3, 30, 27, 30, asp[0])
    c.shadow_under(5, 29, 30, 30, pav[0])

    # --- Heavy Steel Test Stand Base (x=2..29, y=20..29) ---
    # 3/4 top deck of stand (y=20..25)
    c.poly([(4, 20), (27, 20), (29, 25), (2, 25)], kur[0])
    c.poly([(5, 21), (26, 21), (28, 25), (3, 25)], pav[3])
    c.hline(5, 26, 21, pav[5])
    # Front vertical skirt of stand (y=26..28)
    c.rect(2, 26, 29, 28, kur[1])
    c.rect(3, 26, 28, 27, stl[2])
    for hx in (4, 5, 9, 10, 24, 25):
        c.px(hx, 27, ora[4])
    # Mini diagnostic readout block on stand front-right (x=17..22, y=22..26)
    c.rect(17, 22, 22, 26, kur[0])
    c.rect(18, 23, 21, 25, gls[3])
    c.px(18, 23, tel[5])
    c.px(20, 24, gls[6])

    # Left upright mounting pylon holding the shoulder socket (x=4..10, y=9..23)
    c.rect(4, 10, 10, 23, kur[0])
    c.rect(5, 11, 8, 22, stl[3])
    c.vline(5, 11, 22, stl[5])
    # Mid support cradle fork under forearm (x=16..19, y=17..22)
    c.rect(16, 17, 19, 22, kur[1])
    c.vline(17, 18, 21, stl[4])

    # --- Spare Armored Mech Manipulator Arm (x=5..30, y=3..20) ---
    # 1) Shoulder Armor Block (x=5..14, y=3..13)
    c.poly([(6, 3), (13, 3), (15, 7), (14, 13), (6, 13), (5, 7)], kur[0])
    # 3/4 top cap of shoulder
    c.poly([(7, 4), (12, 4), (14, 7), (6, 7)], whi[5])
    c.hline(7, 12, 4, whi[6])
    # Front shoulder armor & rotary servo drum
    c.rect(6, 8, 13, 12, whi[3])
    c.hline(6, 13, 8, whi[5])
    c.rect(8, 9, 11, 11, til[3])
    c.px(9, 10, ora[4])

    # 2) Exposed Hydraulic Elbow Joint (x=12..18, y=9..16)
    c.rect(12, 10, 17, 15, kur[0])
    c.rect(13, 11, 16, 14, stl[3])
    # Gleaming chrome hydraulic piston bridging shoulder to forearm
    c.line(11, 13, 17, 15, whi[5])
    c.line(11, 14, 17, 16, ora[4])
    c.px(14, 12, stl[6])

    # 3) Armored Forearm Gauntlet (x=15..25, y=7..17)
    c.poly([(16, 7), (24, 8), (25, 12), (24, 17), (15, 16), (15, 11)], kur[0])
    # 3/4 top bevel of forearm gauntlet (y=8..11)
    c.poly([(16, 8), (23, 9), (24, 11), (16, 11)], whi[5])
    c.hline(17, 22, 8, whi[6])
    # Front forearm plate + blue-slate recessed trim (y=12..16)
    c.rect(16, 12, 24, 15, whi[3])
    c.hline(17, 23, 13, til[3])
    c.px(22, 13, tel[5])  # wrist telemetry LED

    # 4) Articulated 3-Finger Mechanical Manipulator Claw (x=24..30, y=8..19)
    # Wrist collar
    c.rect(24, 10, 26, 15, kur[1])
    c.vline(25, 11, 14, stl[4])
    # Upper articulated twin fingers arching right-down
    c.line(26, 10, 29, 9, kur[0])
    c.line(26, 9, 28, 8, stl[5])
    c.line(29, 9, 30, 12, stl[4])
    c.px(30, 13, kur[1])
    # Middle finger
    c.hline(26, 29, 12, stl[5])
    c.hline(26, 29, 13, kur[1])
    c.px(30, 12, whi[4])
    # Lower opposing thumb claw
    c.line(26, 15, 28, 18, kur[0])
    c.line(26, 16, 29, 18, stl[4])
    c.px(29, 17, ora[4])  # grip sensor pad

    return c


# ---------------------------------------------------------------------------
# 4. sf-w02-mch-bot-st (2x3 = 32x48, Class A)
# Vertical illuminated charging alcove holding a parked utility robot frame.
# ---------------------------------------------------------------------------
def make_mch_bot_st() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    til = R["tile"]
    ora = R["orange"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    asp = R["asphalt"]
    pav = R["pavement"]

    # Ground contact shadow
    c.ellipse(16.5, 43.0, 13.5, 3.8, asp[0])
    c.shadow_under(4, 29, 43, 46, asp[0])

    # --- Charging Alcove Housing (x=3..28, y=2..45) ---
    # 1) 3/4 Top Canopy Hood (y=2..11 -> 10px visible top plane!)
    c.poly([(5, 2), (26, 2), (28, 9), (3, 9)], kur[0])
    c.poly([(6, 3), (25, 3), (27, 8), (4, 8)], ibu[5])
    c.hline(6, 25, 3, whi[5])
    # Recessed transformer coil pack on roof top
    c.rect(9, 4, 22, 7, kur[2])
    for rx in range(10, 22, 2):
        c.vline(rx, 5, 6, stl[5])
    # Top status indicator bar
    c.rect(3, 9, 28, 11, kur[1])
    c.hline(4, 27, 9, whi[4])
    c.hline(12, 19, 10, grn[4])
    c.px(13, 10, grn[5])

    # 2) Side Pillars & Backlit Induction Chamber (y=12..40)
    c.rect(3, 12, 28, 40, kur[0])
    # Left & Right armored side pillars
    c.rect(4, 12, 7, 39, stl[3])
    c.vline(4, 12, 39, stl[5])
    c.rect(24, 12, 27, 39, stl[2])
    c.vline(24, 12, 39, stl[4])
    # Vertical segmented charge-level LEDs on pillars
    for ly, lcol in ((15, grn[5]), (19, grn[4]), (23, tel[5]), (27, tel[4]), (31, tel[4]), (35, gls[4])):
        c.px(6, ly, lcol)
        c.px(6, ly + 1, lcol)
        c.px(25, ly, lcol)
        c.px(25, ly + 1, lcol)

    # Recessed glowing alcove back wall (x=8..23, y=12..39)
    c.rect(8, 12, 23, 39, gls[0])
    # Twin vertical cyan induction light strips on back wall
    c.vline(9, 13, 38, gls[3])
    c.vline(10, 14, 37, gls[5])
    c.vline(21, 14, 37, gls[5])
    c.vline(22, 13, 38, gls[3])
    for gy in range(16, 37, 5):
        c.hline(11, 20, gy, gls[1])

    # 3) 3/4 Circular Induction Floor Pad (y=38..45)
    c.poly([(3, 39), (28, 39), (29, 43), (26, 45), (5, 45), (2, 43)], kur[0])
    c.poly([(4, 39), (27, 39), (28, 42), (3, 42)], pav[3])
    c.ellipse(15.5, 40.5, 8.5, 2.2, gls[2])
    c.ellipse(15.5, 40.5, 6.8, 1.4, tel[4])
    c.rect(4, 43, 27, 44, kur[2])
    c.hline(10, 21, 43, ora[4])

    # --- Parked Humanoid Utility Android Inside Alcove (x=9..22, y=14..41) ---
    # Head (x=13..18, y=14..19)
    c.rect(13, 14, 18, 19, kur[0])
    c.rect(14, 15, 17, 18, whi[4])
    c.hline(14, 17, 15, whi[6])  # 3/4 head top highlight
    c.hline(14, 17, 17, tel[5])  # glowing cyan optical visor
    c.px(15, 17, whi[6])
    c.px(12, 16, ora[4])         # ear comms node
    c.px(19, 16, ora[3])

    # Neck & Torso with Industrial Amber Utility Harness (x=11..20, y=20..29)
    c.hline(15, 16, 20, stl[3])
    c.rect(11, 21, 20, 28, kur[0])
    c.rect(12, 21, 19, 27, ora[4])  # amber utility chest vest
    c.hline(12, 19, 21, ora[5])     # 3/4 collarbone top plane
    c.rect(14, 23, 17, 26, kur[1])  # central chest charge socket
    c.rect(15, 24, 16, 25, grn[5])  # active green charging core
    # Umbilical power cord curving from right pillar into chest socket
    c.px(23, 26, kur[1])
    c.px(22, 27, ora[3])
    c.px(21, 27, ora[4])
    c.px(18, 25, ora[4])

    # Articulated Robotic Arms (left x=9..11, right x=20..22, y=21..31)
    c.rect(9, 21, 11, 24, whi[4])   # left shoulder ball
    c.px(9, 21, whi[6])
    c.rect(9, 25, 10, 30, stl[4])   # left forearm
    c.px(9, 31, kur[2])             # clamp hand
    c.rect(20, 21, 22, 24, whi[3])  # right shoulder ball
    c.rect(21, 25, 22, 30, stl[3])  # right forearm
    c.px(22, 31, kur[2])

    # Pelvis & Bipedal Robotic Legs standing on pad (x=12..19, y=29..40)
    c.rect(13, 29, 18, 31, til[3])
    # Left leg (x=12..14)
    c.rect(12, 31, 14, 39, kur[0])
    c.vline(13, 31, 38, whi[4])
    c.px(13, 35, ora[4])            # knee joint cap
    c.rect(12, 39, 14, 40, stl[4])  # foot boot
    # Right leg (x=17..19)
    c.rect(17, 31, 19, 39, kur[0])
    c.vline(18, 31, 38, whi[3])
    c.px(18, 35, ora[3])
    c.rect(17, 39, 19, 40, stl[3])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w02-mch-drone-rk (3x2 = 48x32, Class A)
# Workshop rack lined with three multi-rotor and spherical sci-fi drones and spare parts.
# ---------------------------------------------------------------------------
def make_mch_drone_rk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    whi = R["white"]
    til = R["tile"]
    ora = R["orange"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    red = R["red"]
    grn = R["green"]
    asp = R["asphalt"]
    pav = R["pavement"]

    # Ground contact shadow
    c.shadow_under(4, 46, 28, 30, asp[0])
    c.shadow_under(6, 45, 30, 31, pav[0])

    # --- 2-Tier Steel Workshop Rack Frame (x=2..45, y=7..29) ---
    # Back vertical uprights (x=5, x=42)
    c.rect(4, 6, 6, 26, kur[1])
    c.vline(5, 6, 25, stl[3])
    c.rect(41, 6, 43, 26, kur[1])
    c.vline(42, 6, 25, stl[2])

    # Lower Shelf (3/4 plane y=20..25 + front rail y=26..27)
    c.poly([(4, 20), (43, 20), (45, 25), (2, 25)], kur[0])
    c.poly([(5, 21), (42, 21), (44, 25), (3, 25)], pav[2])
    c.rect(2, 26, 45, 27, stl[2])
    c.hline(2, 45, 27, kur[0])

    # Spare Parts on Lower Shelf (y=19..25):
    # 1) Crimson spare rotor-blade bin (x=6..14, y=19..24)
    c.rect(6, 19, 14, 24, kur[0])
    c.rect(7, 20, 13, 21, red[4])  # 3/4 open bin rim
    c.rect(7, 22, 13, 23, red[2])
    c.line(8, 20, 12, 18, whi[5])  # protruding spare propeller blade
    c.line(10, 20, 13, 19, stl[5])
    # 2) Glowing blue drone battery charging bank (x=17..28, y=19..24)
    c.rect(17, 19, 28, 24, kur[0])
    c.rect(18, 20, 27, 23, stl[2])
    for bx in (19, 22, 25):
        c.rect(bx, 19, bx + 1, 22, blu[4])
        c.px(bx, 19, gls[6])
    # 3) Remote flight controller & spare servo box (x=31..40, y=20..24)
    c.rect(31, 20, 39, 24, kur[1])
    c.rect(32, 21, 38, 22, til[4])
    c.px(33, 21, tel[5])
    c.px(37, 19, whi[4])  # controller antenna

    # Upper Shelf / Drone Docking Deck (3/4 top plane y=9..15 + front lip y=16..17)
    c.poly([(4, 9), (43, 9), (45, 15), (2, 15)], kur[0])
    c.poly([(5, 10), (42, 10), (44, 15), (3, 15)], stl[3])
    c.hline(5, 42, 10, stl[5])
    c.hline(3, 44, 15, stl[5])
    c.rect(2, 16, 45, 17, kur[2])
    # Three recessed magnetic drone charge pads on upper shelf
    for px0 in (7, 20, 33):
        c.rect(px0, 11, px0 + 7, 14, kur[1])
        c.px(px0 + 1, 14, grn[5])

    # Front vertical corner posts (x=2..4, x=43..45, y=14..29)
    c.rect(2, 15, 4, 29, kur[0])
    c.vline(3, 15, 28, stl[5])
    c.rect(43, 15, 45, 29, kur[0])
    c.vline(44, 15, 28, stl[4])

    # --- Three Distinct Sci-Fi Drones Perched on Upper Rack (y=2..14) ---
    # Drone 1 (Left x=4..17, y=4..13): White-and-Cyan Quad-Rotor Recon Drone
    # 4 rotor rings in 3/4 ellipses
    for rx, ry in ((6.5, 6.5), (14.5, 6.5), (6.0, 11.0), (15.0, 11.0)):
        c.ellipse(rx, ry, 2.6, 1.4, kur[1])
        c.ellipse(rx, ry, 1.8, 0.8, stl[5])
    # X-arms & sleek white central fuselage
    c.line(7, 7, 14, 11, stl[4])
    c.line(14, 7, 7, 11, stl[4])
    c.rect(8, 6, 13, 11, kur[0])
    c.rect(9, 7, 12, 9, whi[5])
    c.hline(9, 12, 7, whi[6])
    c.hline(9, 12, 10, tel[5])  # glowing cyan front camera gimbal
    c.px(10, 10, whi[6])

    # Drone 2 (Center x=19..28, y=2..13): Spherical Hover Probe Orb
    c.ellipse(23.5, 7.5, 4.8, 4.8, kur[0])
    c.ellipse(23.5, 7.5, 3.8, 3.8, whi[3])
    c.ellipse(22.5, 5.8, 2.4, 1.8, whi[5])
    c.px(22, 5, whi[6])  # top-left spherical specular highlight
    # Equatorial blue-slate tech band & central glowing cyan optic lens
    c.hline(20, 27, 8, til[2])
    c.rect(22, 7, 25, 10, kur[0])
    c.rect(23, 8, 24, 9, gls[6])
    c.px(23, 8, whi[6])
    # Tiny underside micro-repair prongs resting in cradle
    c.px(22, 12, stl[4])
    c.px(25, 12, stl[4])

    # Drone 3 (Right x=30..43, y=4..13): Amber Heavy Utility / Welder Twin-Duct Drone
    # Twin side ducted thruster pods
    for dx in (30, 39):
        c.rect(dx, 6, dx + 3, 11, kur[0])
        c.rect(dx + 1, 7, dx + 2, 9, stl[4])
        c.hline(dx + 1, dx + 2, 10, gls[5])  # blue thruster glow
    # Heavy amber armored body (x=33..39, y=4..12)
    c.rect(33, 4, 39, 12, kur[0])
    c.rect(34, 5, 38, 8, ora[4])   # 3/4 top hood
    c.hline(34, 38, 5, ora[5])
    c.rect(34, 9, 38, 11, ora[3])  # front elevation
    c.px(36, 10, red[4])           # red laser rangefinder eye
    c.px(35, 10, gls[6])

    return c


# ---------------------------------------------------------------------------
# 6. sf-w02-mch-weld (2x3 = 32x48, Class A)
# Industrial yellow-and-titanium robotic factory arm anchored to a bolted floor base.
# ---------------------------------------------------------------------------
def make_mch_weld() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    whi = R["white"]
    ora = R["orange"]
    cha = R["cha"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    asp = R["asphalt"]
    pav = R["pavement"]

    # Ground contact shadow
    c.ellipse(15.5, 43.0, 12.5, 3.8, asp[0])
    c.shadow_under(5, 28, 43, 46, asp[0])

    # --- Heavy Bolted Octagonal Floor Base & Rotary Turret (x=4..25, y=31..45) ---
    # 3/4 top flange plate (y=34..40)
    c.poly([(7, 34), (22, 34), (25, 39), (22, 44), (7, 44), (4, 39)], kur[0])
    c.poly([(8, 35), (21, 35), (24, 39), (21, 41), (8, 41), (5, 39)], pav[3])
    c.hline(8, 21, 35, pav[5])
    # Front thickness of floor base (y=41..44) with hazard stripes
    c.rect(7, 42, 22, 43, kur[2])
    for hx in (8, 9, 13, 14, 18, 19):
        c.px(hx, 42, ora[4])
    # 6 shiny anchor bolts around flange
    for bx, by in ((6, 39), (9, 36), (20, 36), (23, 39), (9, 41), (20, 41)):
        c.px(bx, by, whi[5])

    # Rotary Waist Turret Drum (x=8..21, y=28..38)
    c.ellipse(14.5, 36.5, 6.2, 2.8, kur[0])
    c.rect(8, 30, 20, 36, kur[0])
    c.rect(9, 31, 19, 35, kur[3])
    c.vline(10, 31, 35, stl[4])
    c.ellipse(14.5, 30.0, 6.0, 2.5, kur[0])
    c.ellipse(14.5, 30.0, 5.0, 1.8, stl[4])  # 3/4 top surface of turret

    # --- Axis-2 Shoulder Housing (x=7..19, y=21..31) ---
    c.rect(8, 21, 18, 30, kur[0])
    c.rect(9, 22, 17, 25, ora[5])   # 3/4 sunlit top plane of shoulder casing
    c.hline(9, 17, 22, cha[7])
    c.rect(9, 26, 17, 29, ora[3])   # front face
    # Big circular dark-titanium servo motor drum on front-left (cx=12, cy=26)
    c.ellipse(12.0, 26.0, 3.2, 3.2, kur[0])
    c.ellipse(12.0, 26.0, 2.2, 2.2, stl[3])
    c.px(11, 25, stl[5])

    # --- Lower Boom Arm angling up-left (from (13,22) to elbow (10,8)) ---
    c.poly([(9, 23), (15, 22), (13, 8), (6, 9)], kur[0])
    c.poly([(10, 22), (14, 21), (12, 9), (7, 10)], ora[4])
    c.line(7, 10, 10, 22, ora[5])   # top-left lit edge of boom
    c.line(8, 10, 11, 22, cha[7])
    c.line(12, 9, 14, 21, ora[2])   # shaded inner edge
    # Black hydraulic cable bundle strapped along boom
    c.line(6, 13, 8, 25, kur[1])
    c.px(7, 16, stl[5])             # silver cable clamp
    c.px(8, 20, stl[5])

    # --- High Elbow Servo Joint (x=6..17, y=3..12) ---
    # Strong 3/4 top cap at apex of robot arm (y=3..7)
    c.poly([(7, 3), (15, 3), (17, 7), (5, 7)], kur[0])
    c.poly([(8, 4), (14, 4), (16, 7), (6, 7)], ora[5])
    c.hline(8, 14, 4, cha[7])
    c.rect(6, 8, 16, 11, ora[3])
    c.ellipse(10.5, 9.0, 2.6, 2.6, kur[0])
    c.ellipse(10.5, 9.0, 1.6, 1.6, stl[4])
    # Looped umbilical conduit arching over top of elbow
    c.hline(10, 15, 2, kur[1])
    c.px(9, 3, kur[1])
    c.px(16, 3, kur[1])

    # --- Upper Forearm Boom extending forward-right (x=14..26, y=6..16) ---
    c.poly([(14, 6), (25, 10), (25, 16), (14, 12)], kur[0])
    # 3/4 top bevel of forearm boom
    c.poly([(15, 7), (24, 10), (24, 12), (15, 9)], ora[5])
    c.line(15, 7, 24, 10, cha[7])
    # Front elevation of forearm boom
    c.poly([(15, 10), (24, 13), (24, 15), (15, 11)], ora[3])
    c.px(19, 11, red[4])            # warning status LED on boom

    # --- 3-Axis Titanium Wrist & Plasma Welding Torch Head (x=22..29, y=12..27) ---
    # Articulated titanium wrist joint
    c.rect(23, 12, 27, 17, kur[0])
    c.rect(24, 13, 26, 16, stl[4])
    c.px(24, 13, whi[5])
    # Angled welding gun body & copper/brass nozzle cone pointing down-left
    c.rect(23, 17, 28, 21, kur[1])
    c.rect(24, 18, 27, 20, stl[3])
    c.px(27, 18, ora[4])            # gas shield regulator
    # Nozzle cone & glowing cyan-white plasma pilot tip (y=22..27)
    c.rect(24, 21, 26, 23, cha[5])
    c.px(25, 24, stl[5])
    # Bright plasma pilot arc glow at tip (binary alpha, locked cyan/white glow halo)
    c.rect(24, 25, 26, 27, gls[4])
    c.px(25, 25, whi[6])
    c.px(25, 26, gls[6])
    c.px(23, 26, tel[4])
    c.px(27, 26, tel[4])

    return c


# ---------------------------------------------------------------------------
# 7. sf-w02-mch-diag (2x2 = 32x32, Class A)
# Wheeled rugged diagnostic terminal displaying a cyan wireframe robot schematic.
# ---------------------------------------------------------------------------
def make_mch_diag() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    ora = R["orange"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    red = R["red"]
    asp = R["asphalt"]
    pav = R["pavement"]

    # Ground contact shadow
    c.shadow_under(5, 28, 28, 30, asp[0])
    c.shadow_under(7, 27, 30, 31, pav[0])

    # Whip comms antenna on top-right rear corner (x=24, y=1..5)
    c.vline(24, 2, 5, stl[4])
    c.px(24, 1, tel[5])

    # --- Upper Rugged Monitor Hood (x=5..26, y=3..16) ---
    # 3/4 Top Bezel Visor (y=3..7 -> 5px visible top plane!)
    c.poly([(7, 3), (24, 3), (26, 7), (5, 7)], kur[0])
    c.poly([(8, 4), (23, 4), (25, 6), (6, 6)], ibu[5])
    c.hline(8, 23, 4, whi[5])
    c.px(9, 5, grn[5])
    c.px(11, 5, ora[4])

    # Screen Casing & Dark Recessed Holographic Screen (x=5..26, y=7..16)
    c.rect(5, 7, 26, 16, kur[0])
    c.vline(6, 7, 16, stl[4])
    c.vline(25, 7, 16, stl[2])
    c.rect(7, 8, 24, 15, gls[0])

    # Crisp Cyan Wireframe Bipedal Mech Schematic on Left Half of Screen (x=9..16, y=8..15)
    c.rect(12, 8, 13, 9, gls[6])      # mech wireframe head
    c.hline(10, 15, 10, tel[5])       # shoulder bar
    c.px(9, 11, tel[4])               # left arm wireframe
    c.px(9, 12, tel[4])
    c.px(16, 11, tel[4])              # right arm wireframe
    c.px(16, 12, ora[4])              # highlighted damaged arm node!
    c.rect(11, 11, 14, 12, gls[5])    # torso frame
    c.px(12, 11, gls[1])              # hollow wireframe interior
    c.px(13, 11, gls[1])
    c.vline(11, 13, 14, tel[5])       # left leg wireframe
    c.vline(14, 13, 14, tel[5])       # right leg wireframe

    # Telemetry Bars & Neural Sync Wave on Right Half of Screen (x=18..23, y=9..14)
    c.hline(18, 22, 9, tel[5])
    c.hline(18, 20, 11, grn[5])
    c.hline(18, 23, 13, ora[4])
    c.px(22, 11, gls[4])

    # --- 3/4 Sloped Control Keyboard & Neural-Sync Deck (x=3..27, y=16..22) ---
    c.poly([(5, 16), (26, 16), (28, 21), (3, 21)], kur[0])
    c.poly([(6, 17), (25, 17), (27, 20), (4, 20)], stl[3])
    c.hline(6, 25, 17, stl[5])
    c.hline(4, 27, 21, whi[3])        # front lip bevel of console deck
    # Backlit keypad matrix + amber trackball + red E-stop button
    for kx in range(7, 18, 2):
        c.px(kx, 18, tel[4])
        c.px(kx, 19, gls[5])
    c.rect(20, 18, 21, 19, ora[4])    # trackball
    c.px(24, 19, red[4])              # E-stop

    # Coiled Neural-Sync Cable hanging on right side hook (x=27..29, y=15..24)
    c.px(27, 15, stl[4])
    c.vline(28, 16, 22, kur[1])
    c.vline(29, 17, 21, tel[3])
    c.px(27, 23, kur[1])

    # --- Rugged Wheeled Lower Cart Chassis & 4 Swivel Casters (y=22..30) ---
    c.rect(5, 22, 26, 27, kur[0])
    c.rect(6, 22, 25, 26, kur[2])
    c.vline(6, 22, 26, stl[4])
    # Recessed drawer & yellow hazard bumper corners
    c.rect(9, 23, 22, 25, kur[1])
    c.hline(13, 18, 24, stl[5])       # drawer pull handle
    c.vline(5, 22, 26, ora[4])
    c.vline(26, 22, 26, ora[3])

    # Four rubberized swivel caster wheels (front-left, front-right, rear hints)
    for wx in (6, 23):
        c.rect(wx, 27, wx + 2, 29, kur[0])
        c.px(wx + 1, 27, stl[5])      # chrome caster fork
        c.px(wx + 1, 28, kur[2])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w02-mch-armor (3x2 = 48x32, Class A)
# Heavy metal parts rack holding curved white armor plates and hydraulic pistons.
# ---------------------------------------------------------------------------
def make_mch_armor() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    whi = R["white"]
    til = R["tile"]
    ora = R["orange"]
    red = R["red"]
    tel = R["teal"]
    asp = R["asphalt"]
    pav = R["pavement"]

    # Ground contact shadow
    c.shadow_under(4, 46, 27, 30, asp[0])
    c.shadow_under(6, 45, 30, 31, pav[0])

    # --- Heavy Steel A-Frame Parts Rack Base & Uprights (x=2..45, y=4..29) ---
    # 3/4 Skid Base Platform (y=22..29)
    c.poly([(4, 22), (43, 22), (45, 26), (2, 26)], kur[0])
    c.poly([(5, 23), (42, 23), (44, 26), (3, 26)], pav[2])
    c.rect(2, 27, 45, 28, kur[2])
    c.hline(2, 45, 29, kur[0])
    # Forklift pockets & hazard ticks on skid front
    c.rect(10, 27, 15, 28, asp[0])
    c.rect(32, 27, 37, 28, asp[0])
    for hx in (4, 5, 22, 23, 41, 42):
        c.px(hx, 27, ora[4])

    # Rear & Middle Divider Frame Uprights
    for ux in (4, 29, 43):
        c.rect(ux, 5, ux + 1, 25, kur[1])
        c.vline(ux, 5, 24, stl[3])

    # 3/4 Overhead Top Clamping Frame Bar (x=3..44, y=3..8 -> 6px deep top plane!)
    c.poly([(5, 3), (43, 3), (44, 7), (3, 7)], kur[0])
    c.poly([(6, 4), (42, 4), (43, 6), (4, 6)], stl[4])
    c.hline(6, 42, 4, stl[6])
    c.hline(3, 44, 7, stl[2])
    # Inventory barcode/status tags on top bar
    c.hline(9, 11, 5, ora[4])
    c.hline(17, 19, 5, ora[4])
    c.hline(35, 37, 5, tel[4])

    # --- Left Bay (x=5..28, y=7..25): 3 Curved Ceramic-White Mech Armor Plates ---
    # Racked side-by-side at a 3/4 angle so each curved top ridge & contoured front face show
    plate_specs = [
        (6, whi[6], whi[4], til[4], red[4]),
        (14, whi[5], whi[3], til[3], red[3]),
        (21, whi[5], whi[3], til[3], ora[4]),
    ]
    for px0, c_top, c_face, c_trim, c_stripe in plate_specs:
        # Curved armor shield silhouette (7px wide, 18px tall, angled 3/4)
        c.poly([
            (px0 + 1, 7), (px0 + 6, 7), (px0 + 7, 12),
            (px0 + 6, 24), (px0 + 1, 25), (px0, 19), (px0, 11)
        ], kur[0])
        # 3/4 curved top shoulder surface of plate (y=8..13)
        c.poly([(px0 + 1, 8), (px0 + 5, 8), (px0 + 6, 12), (px0 + 1, 13)], c_top)
        c.hline(px0 + 2, px0 + 5, 8, whi[6])
        # Contoured front armor face (y=13..24)
        c.poly([(px0 + 1, 13), (px0 + 6, 13), (px0 + 5, 23), (px0 + 1, 24)], c_face)
        # Blue-slate recessed armor panel & squadron trim stripe
        c.rect(px0 + 2, 15, px0 + 5, 19, c_trim)
        c.hline(px0 + 2, px0 + 5, 21, c_stripe)
        # Rubber rack clamping boot at bottom
        c.rect(px0 + 1, 24, px0 + 5, 25, kur[2])

    # --- Right Bay (x=30..43, y=8..25): Hydraulic Actuator Pistons & Joint Gears ---
    # Upper cradle shelf (y=15..16)
    c.rect(30, 15, 43, 16, kur[1])
    c.hline(30, 42, 15, stl[4])
    # Twin heavy chrome-and-amber hydraulic pistons resting horizontally on upper cradle (y=8..14)
    for py in (9, 12):
        # Amber outer hydraulic sleeve (x=31..36)
        c.rect(31, py, 36, py + 2, kur[0])
        c.hline(32, 35, py, ora[5])
        c.hline(32, 35, py + 1, ora[3])
        # Gleaming chrome piston rod (x=36..41) + end clevis eye (x=41..42)
        c.hline(36, 41, py, whi[6])
        c.hline(36, 41, py + 1, stl[4])
        c.rect(41, py, 42, py + 1, kur[2])

    # Lower right bay (y=17..24): Two heavy rotary mech joint gears
    for gx in (33.5, 39.5):
        c.ellipse(gx, 21.0, 2.8, 2.8, kur[0])
        c.ellipse(gx, 21.0, 2.0, 2.0, stl[4])
        c.px(int(gx), 19, whi[5])
        c.px(int(gx), 21, kur[1])

    # Front corner posts locking the rack visually
    c.rect(2, 7, 4, 27, kur[0])
    c.vline(3, 7, 26, stl[5])
    c.rect(28, 7, 30, 27, kur[0])
    c.vline(29, 7, 26, stl[4])
    c.rect(43, 7, 45, 27, kur[0])
    c.vline(44, 7, 26, stl[3])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w02-mch-core (2x2 = 32x32, Class A)
# Armored shock-mounted cradle carrying a glowing blue miniature mech reactor.
# ---------------------------------------------------------------------------
def make_mch_core() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    ora = R["orange"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    asp = R["asphalt"]
    pav = R["pavement"]

    # Ground contact shadow
    c.ellipse(16.5, 27.5, 13.0, 3.5, asp[0])
    c.shadow_under(5, 29, 27, 30, asp[0])

    # --- Heavy Shock-Mounted Cradle Base (x=3..28, y=20..29) ---
    c.poly([(6, 20), (25, 20), (28, 24), (25, 28), (6, 28), (3, 24)], kur[0])
    c.poly([(7, 21), (24, 21), (27, 24), (4, 24)], pav[3])
    # Subtle blue reactor bounce-light in center cradle bowl!
    c.ellipse(15.5, 22.5, 6.5, 1.8, blu[2])
    c.rect(6, 25, 25, 28, kur[2])
    c.hline(7, 24, 25, stl[4])
    # Front pressure readout & coolant couplings
    c.rect(13, 25, 18, 27, kur[0])
    c.hline(14, 17, 26, gls[5])
    c.px(9, 26, ora[4])
    c.px(22, 26, ora[4])

    # Rear Shock-Mount Corner Posts (x=6..8, x=23..25, y=6..21)
    for rx in (6, 23):
        c.rect(rx, 6, rx + 2, 21, kur[1])
        c.vline(rx + 1, 7, 20, stl[3])

    # --- Central Glowing Blue Miniature Mech Fusion Reactor (x=8..23, y=4..23) ---
    # 1) Glowing Sapphire-and-Cyan Plasma Containment Sphere/Cylinder (y=8..22)
    c.ellipse(15.5, 15.0, 7.2, 6.8, kur[0])
    c.ellipse(15.5, 15.0, 6.3, 5.9, blu[1])
    c.ellipse(15.5, 15.0, 5.4, 5.0, blu[3])
    c.ellipse(15.5, 15.0, 4.3, 4.0, blu[4])
    c.ellipse(15.5, 14.8, 3.2, 3.0, gls[5])
    c.ellipse(15.2, 14.5, 2.0, 1.8, gls[6])
    c.rect(14, 13, 16, 15, whi[6])  # brilliant fusion star-hot core!

    # Dark-titanium vertical magnetic containment ribs wrapping plasma chamber
    for mx in (11, 20):
        c.vline(mx, 10, 19, kur[1])
        c.px(mx, 14, stl[4])
    # Equatorial magnetic ring band with bright plasma slits peeking through
    c.hline(9, 22, 15, kur[1])
    for sx in (12, 14, 15, 16, 17, 19):
        c.px(sx, 15, gls[6] if sx in (14, 15, 16) else blu[5])

    # 2) Armored 3/4 Top Containment Cap Dome (x=9..22, y=3..10)
    c.poly([(11, 4), (20, 4), (22, 7), (20, 10), (11, 10), (9, 7)], kur[0])
    c.poly([(12, 5), (19, 5), (21, 7), (19, 9), (12, 9), (10, 7)], ibu[5])
    c.hline(12, 19, 5, whi[5])
    # Central top crane hoist ring & glowing core port
    c.rect(13, 3, 18, 4, kur[1])
    c.hline(14, 17, 3, stl[5])
    c.rect(14, 6, 17, 7, gls[5])
    c.px(15, 6, whi[6])

    # --- Front Left & Right Shock-Absorber Corner Pylons & Cage Bar (y=8..26) ---
    for side, fx in (("L", 3), ("R", 25)):
        c.rect(fx, 8, fx + 3, 25, kur[0])
        # 3/4 top cap of shock pylon
        c.rect(fx + 1, 9, fx + 2, 10, whi[4] if side == "L" else ibu[5])
        c.rect(fx + 1, 11, fx + 2, 24, stl[3] if side == "L" else stl[2])
        # Visible amber coil shock-absorber spring segment (y=16..21)
        for sy in (16, 18, 20):
            c.hline(fx + 1, fx + 2, sy, ora[4])
            c.hline(fx + 1, fx + 2, sy + 1, kur[1])
    # Protective front horizontal crash bar across lower plasma window (y=19)
    c.hline(6, 25, 19, kur[0])
    c.hline(7, 24, 18, stl[4])
    c.px(11, 18, ora[4])
    c.px(20, 18, ora[4])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w02-mch-oil-dc (2x2 = 32x32, Class C, decal=True)
# Walkable workshop floor decal of dark hydraulic fluid sheen and wrench marks.
# Flat on deck: zero vertical extrusion, zero drop shadow.
# ---------------------------------------------------------------------------
def make_mch_oil_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    asp = R["asphalt"]
    pav = R["pavement"]
    stl = R["steel"]
    kaw = R["kawara"]
    gls = R["glass"]
    tel = R["teal"]
    cha = R["cha"]

    # Flat subtle mechanic grease scuffs & metallic wrench scrape marks on deck margin
    scuffs = [
        (4, 9, pav[2]), (5, 9, pav[1]), (6, 10, pav[2]),
        (25, 22, pav[1]), (26, 22, pav[2]), (27, 23, pav[1]), (24, 24, pav[2]),
    ]
    for sx, sy, scol in scuffs:
        c.px(sx, sy, scol)

    # Crisp flat wrench-drop & tool-drag metallic scratch marks (bottom-left & top-right)
    # Bottom-left C-shaped wrench head imprint / scrape (x=4..9, y=22..26)
    c.line(4, 25, 8, 23, stl[3])
    c.line(4, 26, 8, 24, pav[1])
    c.px(9, 22, stl[4])
    c.px(9, 24, stl[3])
    c.px(10, 22, pav[2])
    # Top-right twin socket/spanner scrape streaks (x=22..27, y=5..8)
    c.line(22, 7, 26, 5, stl[3])
    c.line(23, 8, 27, 6, pav[1])
    c.px(26, 5, stl[4])

    # Main organic multi-lobed flat hydraulic fluid puddle (x=6..25, y=8..23)
    # Outer damp oil-film boundary (dark cool slate-navy, flat 0px height)
    c.ellipse(15.0, 15.5, 8.2, 5.8, asp[1])
    c.ellipse(19.5, 13.5, 4.8, 3.6, asp[1])
    c.ellipse(11.5, 18.0, 4.6, 3.3, asp[1])

    # Deep dark hydraulic oil interior (kuro[0..1], never #000000)
    c.ellipse(15.0, 15.5, 7.0, 4.8, kur[1])
    c.ellipse(19.2, 13.6, 3.8, 2.7, kur[1])
    c.ellipse(11.6, 17.8, 3.6, 2.4, kur[1])
    c.ellipse(15.2, 15.3, 5.2, 3.4, kur[0])

    # Subtle iridescent rainbow/cyan-indigo hydraulic oil-film sheen swirls inside puddle
    iridescent = [
        # Indigo-violet sheen arc (kawara)
        (13, 16, kaw[1]), (14, 17, kaw[2]), (15, 17, kaw[2]), (16, 17, kaw[3]),
        (17, 16, kaw[2]), (18, 16, kaw[1]), (11, 18, kaw[2]), (12, 19, kaw[1]),
        # Cool cyan-petrol sheen band (glass / teal)
        (12, 14, gls[1]), (13, 13, gls[2]), (14, 13, gls[3]), (15, 13, tel[1]),
        (16, 14, gls[2]), (18, 13, gls[2]), (19, 12, gls[3]), (20, 13, gls[1]),
        # Faint warm amber-brown oil refraction fleck
        (16, 16, cha[2]), (17, 15, cha[3]),
    ]
    for ix, iy, icol in iridescent:
        c.px(ix, iy, icol)

    # Crisp wet top-left specular fluid reflection crescent (flat liquid glint)
    c.px(12, 12, gls[4])
    c.px(13, 12, stl[5])
    c.px(14, 12, gls[4])
    c.px(18, 12, gls[4])

    # Small satellite hydraulic fluid droplets around main puddle
    c.rect(24, 15, 25, 16, asp[1])
    c.px(24, 15, kur[1])
    c.rect(7, 13, 8, 14, asp[1])
    c.px(8, 13, gls[2])
    c.px(18, 21, asp[1])
    c.px(19, 21, kur[1])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w02-mch-bay", 4, 4, "Class A", make_mch_bay),
    ("sf-w02-mch-torso", 3, 3, "Class A", make_mch_torso),
    ("sf-w02-mch-arm", 2, 2, "Class A", make_mch_arm),
    ("sf-w02-mch-bot-st", 2, 3, "Class A", make_mch_bot_st),
    ("sf-w02-mch-drone-rk", 3, 2, "Class A", make_mch_drone_rk),
    ("sf-w02-mch-weld", 2, 3, "Class A", make_mch_weld),
    ("sf-w02-mch-diag", 2, 2, "Class A", make_mch_diag),
    ("sf-w02-mch-armor", 3, 2, "Class A", make_mch_armor),
    ("sf-w02-mch-core", 2, 2, "Class A", make_mch_core),
    ("sf-w02-mch-oil-dc", 2, 2, "Class C", make_mch_oil_dc),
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
    cell_w, cell_h = 320, 356
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "SF02 Hangar, Cargo & Outpost - Batch sf02_b03 Mech & Robot Bay, Drone Workshop (4x QA + 1x | hunter-gate.json)",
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
        stage_y = y0 + 14 + (260 - sp4.height) // 2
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
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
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
