#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG02 batch hg02_b04.

World: hunter_gate
Category: hg02_gate_control_urban_raid / Batch: hg02_b04
Title: 채굴팀·전리품 수거 차량·장비 (10)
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
    c.ellipse(cx, cy, r, r, R["kuro"][1])
    c.ellipse(cx, cy, r - 1, r - 1, R["kuro"][2])
    c.ellipse(cx, cy, max(1, r - 2), max(1, r - 2), R["steel"][4])
    c.px(cx, cy, R["steel"][6])


def draw_ore_chunk(c: Canvas, cx: int, cy: int, r: int = 3) -> None:
    c.ellipse(cx, cy, r, max(2, r - 1), R["blue"][3])
    c.rect(cx - r + 1, cy - r + 1, cx, cy, R["glass"][5])
    c.px(cx - 1, cy - 1, R["white"][6])
    c.px(cx + 1, cy + 1, R["blue"][1])


# 1. hg-w02-min-trk (4x3 = 64x48, A): Heavy yellow-and-slate dump truck with glowing blue mana ore
def make_min_trk() -> Canvas:
    c = Canvas(4, 3)
    ink = R["ink"][0]
    c.rect(6, 38, 58, 43, R["asphalt"][0])

    # Heavy slate chassis & bumper
    c.rect(5, 31, 58, 36, R["steel"][1])
    c.rect(4, 29, 8, 35, R["steel"][2])  # heavy front bumper
    c.px(5, 30, R["white"][6])  # headlight

    # Left Cab (x=6..23) — 3/4 top roof + front/side elevation
    # Cab roof top plane
    c.poly([(8, 15), (12, 10), (22, 10), (22, 15)], R["orange"][5])
    c.rect(14, 8, 17, 9, R["orange"][4])  # amber beacon
    # Cab front & side body
    c.rect(6, 15, 22, 32, R["orange"][3])
    c.hline(7, 22, 15, R["orange"][4])
    # Angled dark tinted windshield & side door window
    c.poly([(7, 16), (11, 16), (11, 22), (6, 22)], R["glass"][2])
    c.line(8, 17, 10, 19, R["glass"][5])
    c.rect(13, 16, 20, 22, R["glass"][1])
    c.line(14, 17, 17, 20, R["glass"][4])
    # Door seam & slate lower step skirt
    c.vline(12, 15, 31, R["orange"][1])
    c.rect(14, 25, 16, 25, R["kuro"][2])
    c.rect(6, 29, 22, 32, R["steel"][2])

    # Hydraulic hoist cylinder between cab & dump bed
    c.rect(22, 14, 24, 31, R["steel"][4])
    c.vline(23, 14, 31, R["steel"][6])

    # Right Dump Bed (x=24..59) — 3/4 open top rim filled with glowing mana ore + ribbed yellow side!
    # Headboard canopy overhang above cab
    c.poly([(19, 10), (24, 7), (27, 7), (25, 11)], R["orange"][4])
    # Dump bed interior & ore heap (visible top plane y=8..18)
    c.poly([(25, 17), (28, 9), (56, 9), (59, 17)], R["steel"][2])
    for ox, oy, orad in [
        (31, 14, 4), (37, 12, 4), (43, 14, 5), (49, 12, 4), (53, 15, 3),
        (34, 15, 3), (40, 15, 4), (47, 15, 4),
    ]:
        draw_ore_chunk(c, ox, oy, orad)

    # Dump bed front side wall with heavy vertical structural ribs
    c.rect(25, 17, 59, 31, R["orange"][3])
    c.hline(25, 59, 17, R["orange"][5])
    c.hline(25, 59, 30, R["orange"][1])
    for rx in range(29, 57, 6):
        c.vline(rx, 18, 30, R["orange"][4])
        c.vline(rx + 1, 18, 30, R["orange"][1])
    # Slate hazard badge on dump side
    c.rect(37, 21, 45, 25, R["navy"][2])
    c.hline(38, 44, 23, R["glass"][5])

    # Heavy mining wheels (front + dual tandem rear)
    for wx in (14, 41, 51):
        c.ellipse(wx, 36, 6, 5, R["kuro"][0])
        draw_wheel(c, wx, 36, 5)

    c.auto_outline(ink)
    return c


# 2. hg-w02-min-trl (4x3 = 64x48, A): Reinforced flatbed cargo trailer with heavy steel tie-down chains
def make_min_trl() -> Canvas:
    c = Canvas(4, 3)
    ink = R["ink"][0]
    c.rect(5, 37, 59, 42, R["asphalt"][0])

    # Gooseneck hitch on left (x=4..14) + front support jack legs
    c.poly([(4, 24), (10, 19), (15, 19), (15, 26), (4, 27)], R["steel"][3])
    c.hline(10, 15, 19, R["steel"][5])
    c.rect(12, 26, 14, 38, R["steel"][2])
    c.hline(11, 15, 38, R["steel"][4])

    # Main 3/4 Flatbed Deck (visible top plane y=17..27, front beam y=27..33)
    c.poly([(14, 27), (18, 17), (56, 17), (60, 27)], R["steel"][3])
    # Timber/steel deck planks across top plane
    for py_y in range(19, 27, 2):
        c.hline(17, 57, py_y, R["wood"][4] if py_y % 4 == 1 else R["steel"][2])
    c.hline(18, 56, 17, R["steel"][5])

    # Reinforced cargo load on flatbed: strapped mana-beast armored crate / containment cradle
    c.poly([(22, 23), (25, 13), (47, 13), (49, 23)], R["navy"][3])
    c.rect(22, 16, 49, 24, R["navy"][2])
    c.hline(25, 47, 13, R["navy"][4])
    c.rect(31, 18, 40, 21, R["glass"][4])
    c.hline(32, 39, 19, R["glass"][6])
    # Crisscrossing heavy steel tie-down chains over load to deck D-rings!
    for cx0, cx1 in [(24, 30), (34, 40), (43, 48)]:
        c.line(cx0, 27, cx0 + 3, 13, R["steel"][6])
        c.line(cx0 + 1, 27, cx0 + 4, 13, R["steel"][2])
        c.px(cx0, 28, R["orange"][4])  # ratchet binder

    # Side I-beam chassis with hazard yellow-black chevron stripes
    c.rect(14, 27, 60, 32, R["steel"][2])
    c.hline(14, 60, 27, R["steel"][5])
    for hx in range(16, 58, 4):
        c.rect(hx, 29, hx + 1, 30, R["orange"][4])
        c.rect(hx + 2, 29, hx + 3, 30, R["kuro"][1])
    c.px(59, 29, R["red"][4])  # rear marker lamp

    # Twin rear trailer wheels
    for wx in (44, 53):
        draw_wheel(c, wx, 35, 4)

    c.auto_outline(ink)
    return c


# 3. hg-w02-min-crn (3x3 = 48x48, A): Compact yellow hydraulic hoist rig lifting mana-core crate
def make_min_crn() -> Canvas:
    c = Canvas(3, 3)
    ink = R["ink"][0]
    c.rect(5, 38, 43, 43, R["asphalt"][0])

    # Stabilizer outrigger base & wheeled chassis (left-bottom x=6..27)
    c.rect(7, 34, 27, 39, R["kuro"][2])
    c.hline(7, 27, 34, R["steel"][4])
    # Outrigger feet with yellow pads
    for ox in (5, 26):
        c.rect(ox, 37, ox + 3, 41, R["orange"][4])
        c.hline(ox, ox + 3, 37, R["orange"][5])
    draw_wheel(c, 13, 39, 3)
    draw_wheel(c, 22, 39, 3)

    # Turntable & yellow hydraulic motor housing (3/4 box)
    c.rect(8, 23, 21, 34, R["orange"][3])
    c.poly([(8, 23), (11, 19), (22, 19), (21, 23)], R["orange"][5])
    c.rect(10, 26, 15, 31, R["kuro"][2])  # vent grille
    c.vline(19, 24, 33, R["orange"][1])

    # Hydraulic ram + angled telescoping yellow boom arm reaching up-right (to x=36, y=7)
    c.line(18, 26, 26, 14, R["steel"][5])  # silver piston
    for d in range(-1, 2):
        col = R["orange"][5] if d == -1 else (R["orange"][3] if d == 0 else R["orange"][1])
        c.line(14, 21 + d, 36, 7 + d, col)
    # Boom tip pulley head
    c.rect(35, 6, 38, 10, R["kuro"][2])
    c.px(36, 7, R["steel"][5])

    # Steel hoist cable & hook suspending sealed mana-core crate (x=29..42, y=22..35)
    c.vline(36, 10, 20, R["steel"][4])
    c.rect(35, 19, 37, 21, R["orange"][4])  # hook block

    # Suspended Sealed Mana-Core Crate (3/4 cube)
    c.poly([(30, 24), (33, 21), (42, 21), (40, 24)], R["navy"][4])
    c.rect(30, 24, 41, 34, R["navy"][2])
    c.frame(30, 24, 41, 34, R["steel"][4])
    # Glowing cyan mana core window inside crate
    c.rect(33, 27, 38, 31, R["glass"][5])
    c.rect(34, 28, 37, 30, R["glass"][6])
    c.px(35, 28, R["white"][6])

    c.auto_outline(ink)
    return c


# 4. hg-w02-min-tnk (3x2 = 48x32, B): Steel cage holding pressurized blue-striped mana-gas cylinders
def make_min_tnk() -> Canvas:
    c = Canvas(3, 2)
    ink = R["ink"][0]
    c.rect(6, 25, 42, 28, R["asphalt"][0])

    # Back cage frame bar
    c.hline(9, 39, 7, R["steel"][4])

    # 5 upright pressurized mana-gas cylinders inside cage
    for tx in (11, 17, 23, 29, 35):
        # Brass/silver valve & gauge at top
        c.rect(tx + 1, 5, tx + 2, 7, R["steel"][5])
        c.px(tx + 2, 5, R["orange"][5])
        # Rounded dome shoulder (sapphire blue)
        c.rect(tx, 8, tx + 3, 11, R["blue"][3])
        c.vline(tx + 1, 8, 11, R["blue"][5])
        # Brushed steel body with glowing cyan mana-level stripe
        c.rect(tx, 12, tx + 3, 23, R["coolwhite"][3])
        c.vline(tx + 1, 12, 23, R["coolwhite"][5])
        c.vline(tx + 3, 12, 23, R["steel"][2])
        c.hline(tx, tx + 3, 15, R["glass"][5])
        c.hline(tx, tx + 3, 16, R["blue"][3])

    # 3/4 Steel Cage Pallet Base & Front Guard Bars
    c.rect(7, 23, 41, 26, R["steel"][2])
    c.hline(7, 41, 23, R["steel"][5])
    # Forklift pockets
    c.rect(12, 25, 17, 26, R["kuro"][1])
    c.rect(31, 25, 36, 26, R["kuro"][1])
    # Corner posts & front horizontal retaining rail
    for px_x in (7, 40):
        c.rect(px_x, 9, px_x + 1, 24, R["steel"][4])
        c.vline(px_x, 9, 24, R["steel"][6])
    c.hline(7, 41, 14, R["steel"][5])
    c.hline(7, 41, 15, R["steel"][2])
    # Small hazard yellow placard on front rail
    c.rect(22, 13, 26, 16, R["orange"][4])
    c.px(24, 14, R["kuro"][1])

    c.auto_outline(ink)
    return c


# 5. hg-w02-min-tol (3x3 = 48x48, A): Field rack with pneumatic drills, pickaxes, helmets
def make_min_tol() -> Canvas:
    c = Canvas(3, 3)
    ink = R["ink"][0]
    c.rect(6, 39, 42, 43, R["asphalt"][0])

    # 3/4 Steel A-frame tool rack structure
    # Base tray (top plane + front lip)
    c.poly([(7, 36), (10, 32), (38, 32), (41, 36)], R["steel"][3])
    c.rect(7, 36, 41, 40, R["steel"][2])
    c.hline(7, 41, 36, R["steel"][5])
    # Vertical side uprights & top helmet shelf
    for sx in (8, 39):
        c.rect(sx, 11, sx + 1, 39, R["steel"][4])
        c.vline(sx, 11, 39, R["steel"][6])
    # Top shelf (3/4 plane y=11..15)
    c.poly([(8, 15), (10, 11), (38, 11), (40, 15)], R["steel"][4])
    c.hline(8, 40, 15, R["steel"][2])
    # Middle tool crossbar
    c.rect(9, 23, 39, 24, R["steel"][4])

    # 3 Mining Hardhats on top shelf (with cyan headlamp LEDs)
    for hx, hcol in [(14, R["orange"][4]), (24, R["white"][5]), (34, R["orange"][4])]:
        c.ellipse(hx, 11, 3.5, 2.5, hcol)
        c.hline(hx - 4, hx + 4, 12, hcol)
        c.px(hx, 10, R["white"][6])
        c.px(hx, 11, R["glass"][6])  # headlamp

    # Left half: 2 Mana-tipped Pickaxes hanging vertically
    for px_x in (14, 21):
        c.vline(px_x, 19, 35, R["wood"][5])
        c.vline(px_x + 1, 19, 35, R["wood"][3])
        # Curved steel & glowing cyan crystal pick head
        c.hline(px_x - 3, px_x + 4, 19, R["steel"][5])
        c.px(px_x - 4, 20, R["glass"][6])
        c.px(px_x + 5, 20, R["glass"][6])

    # Right half: 2 Heavy Pneumatic Rock Drills + coiled yellow air hose
    for dx in (28, 34):
        # T-handle
        c.hline(dx - 2, dx + 2, 18, R["kuro"][2])
        # Yellow pneumatic motor body
        c.rect(dx - 1, 19, dx + 2, 26, R["orange"][4])
        c.vline(dx - 1, 19, 26, R["orange"][5])
        # Steel drill bit reaching base tray
        c.vline(dx, 27, 36, R["steel"][5])
        c.px(dx, 35, R["glass"][5])
    # Coiled air hose on right side
    c.ellipse(38, 30, 3, 4, R["orange"][3])
    c.ellipse(38, 30, 1.5, 2.5, R["kuro"][1])

    c.auto_outline(ink)
    return c


# 6. hg-w02-min-cnt (4x3 = 64x48, A): Heavy navy cargo container stamped with Hunter Mining Guild stencil
def make_min_cnt() -> Canvas:
    c = Canvas(4, 3)
    ink = R["ink"][0]
    c.rect(5, 38, 59, 43, R["asphalt"][0])

    # 3/4 Top Roof Plane (y=8..18, x=6..58)
    c.poly([(6, 18), (12, 8), (58, 8), (53, 18)], R["navy"][3])
    c.hline(12, 58, 8, R["navy"][5])
    # Roof corrugation ribs
    for rx in range(14, 55, 4):
        c.line(rx, 9, rx - 4, 17, R["navy"][4])
        c.line(rx + 1, 9, rx - 3, 17, R["navy"][2])

    # Front Long Wall (x=6..53, y=18..39)
    c.rect(6, 18, 53, 39, R["navy"][2])
    c.hline(6, 53, 18, R["navy"][4])
    c.hline(6, 53, 39, R["navy"][0])
    # Vertical corrugated panels
    for vx in range(9, 51, 3):
        c.vline(vx, 20, 37, R["navy"][3])
        c.vline(vx + 1, 20, 37, R["navy"][1])

    # Stenciled Hunter Mining Guild plate & emblem in center of front wall
    c.rect(18, 23, 41, 33, R["navy"][1])
    c.frame(18, 23, 41, 33, R["steel"][4])
    # Cyan mana diamond emblem + white stencil bars + hazard stripe
    c.poly([(23, 25), (26, 28), (23, 31), (20, 28)], R["glass"][5])
    c.px(23, 28, R["white"][6])
    c.hline(29, 38, 26, R["white"][5])
    c.hline(29, 36, 28, R["white"][4])
    c.hline(29, 39, 31, R["orange"][4])

    # Right End Double Cargo Doors in 3/4 perspective (x=53..58)
    c.poly([(53, 18), (58, 8), (58, 29), (53, 39)], R["navy"][1])
    # Steel locking bars & digital seal LED on doors
    c.line(55, 15, 55, 35, R["steel"][5])
    c.line(57, 11, 57, 31, R["steel"][4])
    c.px(54, 24, R["glass"][6])  # mana seal LED

    # Corner ISO steel castings
    for cx, cy in [(6, 18), (52, 18), (6, 38), (52, 38), (12, 8), (57, 8)]:
        c.rect(cx, cy, cx + 1, cy + 1, R["steel"][5])

    c.auto_outline(ink)
    return c


# 7. hg-w02-min-scl (3x2 = 48x32, B): Low industrial steel weighbridge platform with readout post
def make_min_scl() -> Canvas:
    c = Canvas(3, 2)
    ink = R["ink"][0]
    c.rect(5, 24, 43, 28, R["asphalt"][0])

    # Low 3/4 Diamond-Plate Steel Weighbridge Platform (x=5..38, y=15..25)
    c.poly([(5, 22), (10, 15), (35, 15), (38, 22)], R["steel"][4])
    c.hline(10, 35, 15, R["steel"][6])
    # Diamond plate pixel stipple
    for y in range(16, 22):
        for x in range(9, 36):
            if c.buf[y, x, 3] == 255 and (x + y) % 3 == 0:
                c.px(x, y, R["steel"][5])
    # Front bevel skirt with hazard yellow-black stripes
    c.rect(5, 22, 38, 25, R["steel"][2])
    for hx in range(7, 36, 4):
        c.rect(hx, 23, hx + 1, 24, R["orange"][4])
        c.rect(hx + 2, 23, hx + 3, 24, R["kuro"][1])

    # Small sample tray of glowing blue mana ore being weighed on platform!
    c.rect(16, 15, 27, 19, R["kuro"][2])
    c.hline(16, 27, 15, R["steel"][5])
    draw_ore_chunk(c, 19, 14, 3)
    draw_ore_chunk(c, 24, 14, 3)

    # Digital Readout Post on back-right (x=37..43, y=4..25)
    c.rect(39, 10, 41, 25, R["steel"][3])
    c.vline(39, 10, 25, R["steel"][5])
    # Angled digital display head
    c.rect(36, 4, 43, 10, R["kuro"][2])
    c.hline(36, 43, 4, R["steel"][5])
    c.rect(37, 6, 42, 9, R["kuro"][0])
    c.hline(38, 41, 7, R["glass"][6])  # glowing cyan digits
    c.px(41, 8, R["green"][4])

    c.auto_outline(ink)
    return c


# 8. hg-w02-min-wnc (3x2 = 48x32, B): Wheeled motorized cable winch for hauling heavy dungeon loot
def make_min_wnc() -> Canvas:
    c = Canvas(3, 2)
    ink = R["ink"][0]
    c.rect(7, 24, 41, 28, R["asphalt"][0])

    # Tubular steel cart frame & push handle on left
    c.line(7, 10, 11, 20, R["steel"][5])
    c.hline(6, 9, 10, R["kuro"][2])
    c.rect(10, 20, 39, 23, R["steel"][2])
    c.hline(10, 39, 20, R["steel"][5])

    # Yellow electric motor housing on left (x=11..20, y=12..20)
    c.rect(11, 13, 20, 20, R["orange"][3])
    c.poly([(11, 13), (13, 10), (21, 10), (20, 13)], R["orange"][5])
    for vy in (15, 17, 19):
        c.hline(13, 18, vy, R["orange"][1])
    c.px(19, 14, R["glass"][6])  # power LED

    # Large Steel Cable Drum Spool in center-right (x=22..35, y=9..20)
    # Left & right circular flanges
    c.rect(22, 9, 23, 20, R["steel"][4])
    c.vline(22, 9, 20, R["steel"][6])
    c.rect(34, 9, 35, 20, R["steel"][4])
    c.vline(34, 9, 20, R["steel"][6])
    # Wound steel cable ribs on drum
    c.rect(24, 10, 33, 19, R["steel"][3])
    c.hline(24, 33, 10, R["steel"][5])
    for cx in range(25, 33, 2):
        c.vline(cx, 10, 19, R["steel"][5])
        c.vline(cx + 1, 10, 19, R["steel"][1])

    # Fairlead roller & forged heavy tow hook trailing right
    c.rect(36, 14, 39, 19, R["steel"][4])
    c.line(39, 16, 42, 22, R["steel"][5])
    c.rect(41, 22, 44, 25, R["orange"][4])
    c.px(43, 24, R["kuro"][1])

    # 4 heavy cart wheels
    draw_wheel(c, 15, 24, 3)
    draw_wheel(c, 34, 24, 3)

    c.auto_outline(ink)
    return c


# 9. hg-w02-min-cnv (4x2 = 64x32, B): Fold-out inclined conveyor belt carrying blue mana shards
def make_min_cnv() -> Canvas:
    c = Canvas(4, 2)
    ink = R["ink"][0]
    c.rect(6, 25, 57, 28, R["asphalt"][0])

    # Folding steel A-frame support legs & caster wheels underneath inclined conveyor
    c.line(16, 21, 14, 26, R["steel"][4])
    c.line(22, 20, 25, 26, R["steel"][3])
    c.line(42, 14, 39, 26, R["steel"][4])
    c.line(46, 13, 50, 26, R["steel"][3])
    c.hline(14, 50, 25, R["steel"][2])
    draw_wheel(c, 15, 26, 2)
    draw_wheel(c, 49, 26, 2)

    # Inclined 3/4 Conveyor Belt Track (from low left x=7,y=19..24 up to high right x=57,y=7..12)
    # Dark rubber belt top plane
    c.poly([(8, 19), (54, 7), (57, 11), (11, 23)], R["kuro"][2])
    # Belt cleats + glittering blue mana shards riding up the belt!
    for step in range(7):
        bx = 13 + step * 6
        by = 20 - (step * 11) // 6
        c.line(bx, by - 1, bx + 2, by + 1, R["kuro"][4])
        if step % 2 == 0:
            draw_ore_chunk(c, bx + 2, by - 1, 2)
        else:
            c.rect(bx + 1, by - 2, bx + 2, by - 1, R["glass"][6])
            c.px(bx + 1, by - 2, R["white"][6])

    # Yellow side guard frame along front edge of conveyor
    c.poly([(8, 22), (56, 10), (56, 13), (8, 25)], R["orange"][4])
    c.line(8, 22, 56, 10, R["orange"][5])
    c.line(8, 25, 56, 13, R["orange"][2])

    # Left feed hopper funnel
    c.poly([(5, 15), (14, 13), (13, 20), (7, 21)], R["steel"][4])
    c.line(5, 15, 14, 13, R["steel"][6])
    draw_ore_chunk(c, 10, 16, 2)

    # Right discharge chute & falling mana sparkle
    c.rect(55, 9, 59, 14, R["steel"][3])
    c.px(58, 16, R["glass"][6])
    c.px(57, 19, R["blue"][4])

    c.auto_outline(ink)
    return c


# 10. hg-w02-min-dst (3x2 = 48x32, D, decal=True): Flat sparkling blue mana-dust and tire grime decal
def make_min_dst() -> Canvas:
    c = Canvas(3, 2)
    # Walkable flat ground decal — NO vertical wall, NO drop shadow!
    # Dual heavy truck tire grime tracks running gently diagonally
    for y_base in (9, 20):
        for x in range(5, 43):
            y = y_base + (x - 24) // 10
            c.vline(x, y - 2, y + 2, R["tarmac"][1])
            if x % 3 == 0:
                c.px(x, y - 2, R["asphalt"][3])
                c.px(x, y + 2, R["asphalt"][3])
                c.px(x + 1, y, R["asphalt"][0])

    # Scattered drifts of sapphire & cyan mana ore dust across tracks
    dust_blobs = [(14, 14, 5, 3), (25, 16, 8, 4), (35, 13, 5, 3), (20, 21, 4, 2)]
    for cx, cy, rx, ry in dust_blobs:
        c.ellipse(cx, cy, rx, ry, R["blue"][2])
        c.ellipse(cx, cy, max(1, rx - 2), max(1, ry - 1), R["blue"][4])

    for sx, sy, col in [
        (12, 13, R["glass"][5]), (15, 15, R["glass"][6]), (19, 12, R["blue"][4]),
        (23, 15, R["glass"][6]), (25, 16, R["white"][6]), (28, 17, R["glass"][5]),
        (31, 14, R["blue"][5]), (35, 13, R["white"][6]), (38, 15, R["glass"][5]),
        (18, 21, R["glass"][5]), (22, 20, R["glass"][6]), (29, 21, R["blue"][4]),
    ]:
        c.px(sx, sy, col)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w02-min-trk", 4, 3, "formClass A", make_min_trk),
    ("hg-w02-min-trl", 4, 3, "formClass A", make_min_trl),
    ("hg-w02-min-crn", 3, 3, "formClass A", make_min_crn),
    ("hg-w02-min-tnk", 3, 2, "formClass B", make_min_tnk),
    ("hg-w02-min-tol", 3, 3, "formClass A", make_min_tol),
    ("hg-w02-min-cnt", 4, 3, "formClass A", make_min_cnt),
    ("hg-w02-min-scl", 3, 2, "formClass B", make_min_scl),
    ("hg-w02-min-wnc", 3, 2, "formClass B", make_min_wnc),
    ("hg-w02-min-cnv", 4, 2, "formClass B", make_min_cnv),
    ("hg-w02-min-dst", 3, 2, "formClass D (decal)", make_min_dst),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 320, 330
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG02 Gate Control & Urban Raid - Batch hg02_b04 Mana-Mining Trucks & Loot Rig (4x QA + 1x | hunter-gate.json)",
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
