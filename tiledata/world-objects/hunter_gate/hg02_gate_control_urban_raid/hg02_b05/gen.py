#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG02 batch hg02_b05.

World: hunter_gate
Category: hg02_gate_control_urban_raid / Batch: hg02_b05
Title: 도심 대피소·재난 구호 본부 (10)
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


# 1. hg-w02-evc-cot (4x2 = 64x32, B): Pair of neat blue folding disaster-relief cots
def make_evc_cot() -> Canvas:
    c = Canvas(4, 2)
    ink = R["ink"][0]

    for ox in (4, 34):
        c.rect(ox + 1, 24, ox + 24, 27, R["asphalt"][0])
        # Aluminum X-folding legs below frame
        for lx in (ox + 3, ox + 12, ox + 21):
            c.line(lx - 1, 19, lx + 2, 26, R["steel"][4])
            c.line(lx + 2, 19, lx - 1, 26, R["steel"][5])
            c.px(lx - 1, 26, R["kuro"][2])
            c.px(lx + 2, 26, R["kuro"][2])

        # 3/4 Cot Canvas Top Plane (x=ox..ox+25, y=9..18)
        c.poly([(ox, 18), (ox + 3, 9), (ox + 25, 9), (ox + 23, 18)], R["blue"][3])
        c.hline(ox + 3, ox + 25, 9, R["steel"][5])
        c.hline(ox, ox + 23, 18, R["steel"][5])
        # Center fabric tension seam
        c.hline(ox + 3, ox + 22, 13, R["blue"][4])
        c.hline(ox + 2, ox + 22, 16, R["blue"][2])
        # Front skirt & side aluminum rail
        c.rect(ox, 19, ox + 23, 20, R["blue"][1])

        # Neat white pillow at left head end
        c.rect(ox + 3, 10, ox + 8, 16, R["white"][5])
        c.hline(ox + 3, ox + 8, 10, R["white"][6])
        c.hline(ox + 3, ox + 8, 16, R["white"][3])

        # Folded slate-navy relief blanket at right foot end
        c.rect(ox + 15, 10, ox + 22, 17, R["navy"][4])
        c.hline(ox + 15, ox + 22, 10, R["navy"][5])
        c.hline(ox + 15, ox + 22, 14, R["white"][5])  # relief stripe
        c.hline(ox + 15, ox + 22, 17, R["navy"][2])

    c.auto_outline(ink)
    return c


# 2. hg-w02-evc-wtr (3x2 = 48x32, C): Wooden pallet stacked high with bottled water packs
def make_evc_wtr() -> Canvas:
    c = Canvas(3, 2)
    ink = R["ink"][0]
    c.rect(6, 25, 42, 28, R["asphalt"][0])

    # Slatted Wooden Shipping Pallet at base (y=21..26)
    c.poly([(6, 23), (10, 19), (40, 19), (42, 23)], R["cha"][6])
    c.rect(6, 23, 42, 26, R["cha"][4])
    c.hline(6, 42, 23, R["cha"][7])
    for fk in (11, 23, 34):
        c.rect(fk, 24, fk + 4, 25, R["wood"][1])

    # Two tiers of shrink-wrapped bottled water packs!
    # Lower tier: 3 packs across (x=8..18, 19..29, 30..40, y=13..22)
    for px_x in (8, 19, 30):
        c.rect(px_x, 14, px_x + 9, 22, R["glass"][4])
        # Individual vertical water bottles + white/blue label band
        for bx in (px_x + 1, px_x + 4, px_x + 7):
            c.vline(bx, 14, 21, R["glass"][6])
            c.vline(bx + 1, 14, 21, R["glass"][3])
        c.hline(px_x, px_x + 9, 18, R["blue"][4])
        c.hline(px_x + 1, px_x + 8, 19, R["white"][5])
        # Shrink-wrap specular highlights
        c.px(px_x + 1, 15, R["white"][6])

    # Upper tier: 2 packs centered on top (x=12..23, 25..36, y=5..14)
    for px_x in (12, 25):
        # 3/4 Top plane with 3x2 grid of blue bottle caps!
        c.poly([(px_x, 9), (px_x + 2, 5), (px_x + 11, 5), (px_x + 10, 9)], R["glass"][5])
        for cx in (px_x + 2, px_x + 5, px_x + 8):
            c.px(cx, 6, R["blue"][4])
            c.px(cx - 1, 8, R["blue"][5])
        # Front face of upper water pack
        c.rect(px_x, 9, px_x + 10, 14, R["glass"][4])
        for bx in (px_x + 1, px_x + 4, px_x + 7):
            c.vline(bx, 9, 13, R["glass"][6])
        c.hline(px_x, px_x + 10, 12, R["blue"][4])
        c.px(px_x + 1, 10, R["white"][6])

    c.auto_outline(ink)
    return c


# 3. hg-w02-evc-dsk (4x2 = 64x32, B): Folding table with blue cloth banner, laptop, aid boxes
def make_evc_dsk() -> Canvas:
    c = Canvas(4, 2)
    ink = R["ink"][0]
    c.rect(6, 25, 58, 28, R["asphalt"][0])

    # Steel folding table legs visible at bottom corners
    for lx in (8, 54):
        c.rect(lx, 23, lx + 1, 26, R["steel"][3])

    # 3/4 White Folding Tabletop Plane (y=9..15, x=6..57)
    c.poly([(6, 15), (10, 9), (54, 9), (58, 15)], R["white"][5])
    c.hline(10, 54, 9, R["white"][6])
    c.hline(6, 58, 15, R["white"][3])

    # Draped Royal-Blue Relief Cloth Banner along front & sides (y=16..25)
    c.rect(6, 16, 58, 25, R["blue"][3])
    c.hline(6, 58, 16, R["blue"][4])
    c.hline(6, 58, 25, R["blue"][1])
    # Cloth vertical folds
    for fx in (13, 21, 43, 51):
        c.vline(fx, 17, 24, R["blue"][2])
    # Crisp white banner panel in center with red/blue relief emblem & text line
    c.rect(23, 18, 41, 23, R["white"][6])
    c.hline(25, 27, 20, R["red"][3])
    c.vline(26, 19, 21, R["red"][3])
    c.hline(30, 39, 19, R["blue"][4])
    c.hline(30, 37, 21, R["navy"][3])

    # Items on Tabletop:
    # 1) Open rugged laptop on left-center (x=14..23, y=5..13)
    c.rect(15, 5, 22, 10, R["kuro"][2])
    c.rect(16, 6, 21, 9, R["glass"][5])
    c.px(17, 7, R["white"][6])
    c.poly([(14, 12), (15, 10), (22, 10), (23, 12)], R["steel"][4])
    # 2) Sign-in clipboard & pen in middle (x=28..34)
    c.rect(28, 11, 33, 14, R["white"][6])
    c.hline(29, 32, 12, R["steel"][3])
    c.px(35, 12, R["blue"][4])
    # 3) Pair of aid supply boxes on right (x=42..53)
    c.rect(42, 7, 48, 13, R["cha"][6])
    c.hline(42, 48, 7, R["cha"][7])
    c.hline(42, 48, 10, R["blue"][4])
    c.rect(49, 9, 54, 14, R["white"][5])
    c.px(51, 11, R["red"][3])

    c.auto_outline(ink)
    return c


# 4. hg-w02-evc-chg (2x3 = 32x48, A): Portable disaster charging station tower with green ports
def make_evc_chg() -> Canvas:
    c = Canvas(2, 3)
    ink = R["ink"][0]
    c.ellipse(16, 42, 10, 4, R["asphalt"][0])

    # Heavy steel base plate
    c.poly([(7, 41), (10, 37), (22, 37), (25, 41)], R["steel"][4])
    c.rect(7, 41, 25, 43, R["steel"][2])
    c.hline(7, 25, 41, R["steel"][5])

    # Kiosk Tower Body (3/4 top cap + clean white/steel front & right side)
    c.poly([(9, 9), (12, 6), (22, 6), (20, 9)], R["coolwhite"][5])
    c.rect(9, 9, 20, 39, R["coolwhite"][4])
    c.vline(9, 9, 39, R["white"][6])
    # Right side plane for 3/4 depth
    c.poly([(20, 9), (22, 6), (22, 37), (20, 39)], R["coolwhite"][2])

    # Blue Header Sign with bright amber-yellow lightning bolt icon
    c.rect(10, 10, 19, 16, R["blue"][3])
    c.hline(10, 19, 10, R["blue"][5])
    c.px(15, 11, R["orange"][5])
    c.hline(14, 15, 12, R["orange"][5])
    c.hline(14, 16, 13, R["white"][6])
    c.px(14, 14, R["orange"][5])

    # Two tiers of charging cubbies with glowing green port LEDs!
    for cy in (19, 27):
        c.rect(10, cy, 19, cy + 5, R["kuro"][1])
        c.hline(10, cy + 5, 19, R["steel"][5])  # shelf ledge
        for px_x in (11, 14, 17):
            c.px(px_x, cy + 1, R["green"][5])  # glowing green port
            c.rect(px_x, cy + 3, px_x + 1, cy + 4, R["steel"][4])  # resting phone

    # Lower power panel vent
    for vy in (35, 37):
        c.hline(11, 18, vy, R["coolwhite"][2])

    c.auto_outline(ink)
    return c


# 5. hg-w02-evc-med (4x3 = 64x48, A): White pop-up emergency first-aid tent with red cross
def make_evc_med() -> Canvas:
    c = Canvas(4, 3)
    ink = R["ink"][0]
    c.rect(5, 39, 59, 43, R["asphalt"][0])

    # Dark interior visible inside open front tent bay
    c.rect(9, 21, 54, 39, R["navy"][0])
    # White medical triage table & red first-aid kit inside!
    c.rect(18, 30, 39, 33, R["white"][4])
    c.hline(18, 39, 30, R["white"][6])
    c.rect(18, 34, 39, 38, R["blue"][2])
    c.rect(25, 27, 30, 30, R["red"][3])
    c.px(27, 28, R["white"][6])
    # Side canvas flaps (left & right tent walls)
    c.rect(7, 21, 13, 40, R["white"][3])
    c.vline(7, 21, 40, R["white"][5])
    c.rect(50, 21, 56, 40, R["white"][2])
    # Red cross badge on left tent flap
    c.hline(9, 11, 28, R["red"][3])
    c.vline(10, 27, 29, R["red"][3])

    # 3/4 Pop-Up Peaked Canopy Roof (y=5..17) + Front Valance Skirt (y=17..22)
    # Left roof slope (brightest top-left key light)
    c.poly([(5, 17), (14, 9), (32, 5), (32, 17)], R["white"][5])
    c.line(5, 17, 14, 9, R["white"][6])
    c.line(14, 9, 32, 5, R["white"][6])
    # Right roof slope (slightly cooler shade)
    c.poly([(32, 5), (50, 9), (58, 17), (32, 17)], R["white"][4])
    c.line(32, 5, 32, 17, R["white"][6])  # center ridge highlight

    # Front Roof Valance Banner with Red Cross Emblem + Red Trim Stripe
    c.rect(5, 17, 58, 22, R["white"][5])
    c.hline(5, 58, 17, R["white"][6])
    c.hline(5, 58, 22, R["red"][3])
    # Crisp Red Cross in center of valance (x=29..34, y=18..21)
    c.rect(31, 18, 32, 21, R["red"][3])
    c.rect(29, 19, 34, 20, R["red"][3])
    # Neat blue/red medical header bars flanking cross
    c.hline(14, 25, 19, R["red"][3])
    c.hline(38, 49, 19, R["red"][3])

    # Aluminum corner poles & sandbag weights at base
    for px_x in (7, 56):
        c.vline(px_x, 22, 41, R["steel"][5])
        c.rect(px_x - 1, 39, px_x + 2, 42, R["orange"][4])  # yellow anchor weight bag

    c.auto_outline(ink)
    return c


# 6. hg-w02-evc-spk (2x4 = 32x64, A): Portable tripod mast topped with four white PA loudspeakers
def make_evc_spk() -> Canvas:
    c = Canvas(2, 4)
    ink = R["ink"][0]
    c.ellipse(16, 58, 11, 4, R["asphalt"][0])

    # Wide steel tripod legs at bottom (y=45..58)
    c.line(15, 45, 7, 58, R["steel"][5])
    c.line(16, 45, 25, 58, R["steel"][3])
    c.vline(15, 45, 59, R["steel"][4])
    c.hline(10, 22, 52, R["steel"][3])
    # Yellow rubber safety feet
    for fx, fy in [(6, 58), (15, 59), (24, 58)]:
        c.rect(fx, fy, fx + 2, fy + 1, R["orange"][4])

    # Weatherproof PA amplifier & battery box clamped mid-mast (y=38..45)
    c.rect(12, 38, 19, 45, R["navy"][2])
    c.hline(12, 19, 38, R["steel"][5])
    c.px(14, 40, R["green"][5])
    c.px(16, 40, R["glass"][6])

    # Telescoping chrome mast (y=15..38)
    c.rect(15, 15, 16, 38, R["steel"][4])
    c.vline(15, 15, 38, R["steel"][6])
    c.hline(14, 17, 26, R["kuro"][2])  # locking collar

    # Crossbar & 4 White PA Horn Loudspeakers at top (y=5..17)
    c.hline(9, 22, 14, R["steel"][4])
    # Top-left & Top-right back horns
    c.poly([(6, 6), (11, 6), (14, 10), (9, 11)], R["white"][5])
    c.px(7, 8, R["kuro"][2])
    c.poly([(20, 6), (25, 6), (22, 11), (17, 10)], R["white"][4])
    c.px(24, 8, R["kuro"][2])
    # Front-left & Front-right main PA horns (3/4 open bells visible!)
    c.poly([(5, 12), (13, 11), (13, 16), (5, 18)], R["white"][5])
    c.hline(5, 13, 12, R["white"][6])
    c.rect(6, 13, 8, 16, R["kuro"][2])
    c.px(7, 14, R["steel"][4])

    c.poly([(18, 11), (26, 12), (26, 18), (18, 16)], R["white"][4])
    c.hline(18, 26, 11, R["white"][6])
    c.rect(23, 13, 25, 16, R["kuro"][2])
    c.px(24, 14, R["steel"][4])

    c.auto_outline(ink)
    return c


# 7. hg-w02-evc-box (3x2 = 48x32, C): Stacked cardboard relief cartons with neat blue stripes
def make_evc_box() -> Canvas:
    c = Canvas(3, 2)
    ink = R["ink"][0]
    c.rect(5, 25, 43, 28, R["asphalt"][0])

    def draw_carton(x0: int, y0: int, w: int, h: int) -> None:
        # 3/4 Top flaps plane
        c.poly([(x0, y0 + 4), (x0 + 3, y0), (x0 + w + 2, y0), (x0 + w, y0 + 4)], R["cha"][7])
        c.hline(x0 + 2, x0 + w, y0 + 2, R["kinari"][4])  # packing tape seam
        # Front face
        c.rect(x0, y0 + 4, x0 + w, y0 + 4 + h, R["cha"][5])
        c.vline(x0, y0 + 4, y0 + 4 + h, R["cha"][6])
        # Neat blue relief identification stripe + white shipping label
        mid_y = y0 + 4 + h // 2
        c.hline(x0 + 1, x0 + w - 1, mid_y, R["blue"][3])
        c.hline(x0 + 1, x0 + w - 1, mid_y + 1, R["blue"][4])
        c.rect(x0 + 2, y0 + 5, x0 + 5, y0 + 6, R["white"][6])
        # Right 3/4 side depth
        c.poly(
            [(x0 + w, y0 + 4), (x0 + w + 2, y0), (x0 + w + 2, y0 + h), (x0 + w, y0 + 4 + h)],
            R["cha"][4],
        )

    # Bottom row: 3 relief cartons
    draw_carton(6, 14, 11, 9)
    draw_carton(19, 15, 11, 9)
    draw_carton(31, 14, 10, 9)
    # Upper row: 2 stacked relief cartons + folded blue relief blanket on right
    draw_carton(11, 5, 11, 8)
    draw_carton(24, 6, 10, 8)
    # Folded blue thermal blanket resting on rightmost lower carton
    c.rect(33, 11, 40, 14, R["blue"][4])
    c.hline(33, 40, 11, R["blue"][5])
    c.hline(33, 40, 13, R["white"][5])

    c.auto_outline(ink)
    return c


# 8. hg-w02-evc-brd (3x3 = 48x48, A): Standing panel board covered in neat white evacuation schedules
def make_evc_brd() -> Canvas:
    c = Canvas(3, 3)
    ink = R["ink"][0]
    c.rect(6, 40, 42, 43, R["asphalt"][0])

    # Standing aluminum T-legs & feet (left & right)
    for lx in (9, 38):
        c.rect(lx, 8, lx + 1, 41, R["steel"][4])
        c.vline(lx, 8, 41, R["steel"][6])
        c.poly([(lx - 3, 42), (lx, 39), (lx + 4, 39), (lx + 2, 42)], R["steel"][4])

    # 3/4 Board Frame & Navy Backing Panel (x=10..38, y=7..33)
    c.hline(9, 39, 7, R["steel"][6])  # top bezel
    c.rect(11, 8, 37, 33, R["navy"][1])
    c.frame(10, 8, 38, 33, R["steel"][5])

    # Blue Shelter Notice Header Banner across top of board
    c.rect(12, 9, 36, 13, R["blue"][3])
    c.hline(14, 28, 11, R["white"][6])
    c.rect(31, 10, 34, 12, R["orange"][4])

    # Neat pinned white evacuation schedule sheets & zone map
    # Sheet 1 (top-left)
    c.rect(13, 15, 20, 22, R["white"][6])
    c.hline(14, 19, 17, R["steel"][3])
    c.hline(14, 18, 19, R["steel"][3])
    c.px(16, 15, R["red"][4])  # red pin
    # Sheet 2 (top-center)
    c.rect(22, 15, 28, 23, R["white"][5])
    c.hline(23, 27, 17, R["blue"][4])
    c.hline(23, 27, 20, R["steel"][3])
    # Evacuation Map (top-right, cyan/blue zone diagram)
    c.rect(30, 15, 35, 23, R["coolwhite"][5])
    c.rect(31, 17, 34, 21, R["blue"][4])
    c.px(32, 19, R["orange"][5])
    # Bottom row of missing-person / shuttle timetable cards
    for sx, col in [(13, R["white"][5]), (19, R["orange"][5]), (25, R["white"][6]), (31, R["white"][5])]:
        c.rect(sx, 25, sx + 4, 30, col)
        c.hline(sx + 1, sx + 3, 27, R["steel"][2])

    c.auto_outline(ink)
    return c


# 9. hg-w02-evc-toi (2x3 = 32x48, A): Clean blue molded portable disaster restroom cabin
def make_evc_toi() -> Canvas:
    c = Canvas(2, 3)
    ink = R["ink"][0]
    c.rect(6, 41, 26, 44, R["asphalt"][0])

    # Molded dark skid base
    c.rect(7, 39, 25, 42, R["kuro"][2])
    c.hline(7, 25, 39, R["steel"][4])

    # Black vent pipe protruding behind left roof corner
    c.rect(8, 5, 9, 10, R["kuro"][2])

    # 3/4 Translucent White Molded Dome Roof (y=7..13, x=7..25)
    c.poly([(7, 13), (10, 7), (24, 7), (25, 13)], R["white"][5])
    c.hline(10, 24, 7, R["white"][6])
    c.hline(8, 24, 12, R["white"][3])

    # Clean Molded Blue Cabin Body (front x=7..22, right 3/4 side x=22..25)
    c.rect(7, 13, 22, 39, R["blue"][3])
    c.vline(7, 13, 39, R["blue"][5])
    c.poly([(22, 13), (25, 11), (25, 38), (22, 39)], R["blue"][1])

    # Upper louver vent slots above door
    for vx in range(9, 21, 3):
        c.px(vx, 14, R["navy"][0])
        c.px(vx + 1, 14, R["navy"][0])

    # Recessed Front Door with molded panel, handle & green/white vacancy indicator
    c.rect(9, 16, 20, 38, R["blue"][4])
    c.frame(9, 16, 20, 38, R["blue"][2])
    # Restroom pictogram plate in upper door
    c.rect(13, 19, 16, 23, R["white"][6])
    c.px(14, 20, R["blue"][3])
    c.vline(14, 21, 22, R["blue"][3])
    # Door handle & green vacant indicator on right edge
    c.rect(18, 26, 19, 29, R["steel"][5])
    c.px(18, 25, R["green"][5])
    # Molded lower door rib
    c.rect(11, 31, 18, 35, R["blue"][3])

    c.auto_outline(ink)
    return c


# 10. hg-w02-evc-tap (3x2 = 48x32, D, decal=True): Flat yellow-and-white shelter zone floor tape decal
def make_evc_tap() -> Canvas:
    c = Canvas(3, 2)
    # Walkable flat shelter bay floor tape boundary — NO vertical wall, NO drop shadow!
    # Subtle flat interior shelter floor pad inside tape bay
    c.rect(5, 5, 42, 26, R["pavement"][2])
    for gx in (17, 30):
        c.vline(gx, 6, 25, R["pavement"][1])
    c.hline(6, 41, 15, R["pavement"][1])

    # Crisp Yellow-and-White striped perimeter floor tape (2px wide flat tape)
    for x in range(4, 44):
        col = R["orange"][5] if (x // 3) % 2 == 0 else R["white"][6]
        c.px(x, 4, col)
        c.px(x, 5, col)
        c.px(x, 26, col)
        c.px(x, 27, col)
    for y in range(4, 28):
        col = R["orange"][5] if (y // 3) % 2 == 0 else R["white"][6]
        c.px(4, y, col)
        c.px(5, y, col)
        c.px(42, y, col)
        c.px(43, y, col)

    # Flat white stenciled bay marker ("A-1" + directional chevron) in center
    # 'A'
    c.rect(16, 12, 19, 18, R["white"][5])
    c.rect(17, 13, 18, 14, R["pavement"][2])
    c.rect(17, 16, 18, 18, R["pavement"][2])
    # '-'
    c.hline(21, 23, 15, R["white"][5])
    # '1'
    c.vline(26, 12, 18, R["white"][5])
    c.hline(25, 27, 18, R["white"][5])
    # Small yellow safety chevron on right
    c.line(32, 13, 35, 15, R["orange"][5])
    c.line(35, 15, 32, 17, R["orange"][5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w02-evc-cot", 4, 2, "formClass B", make_evc_cot),
    ("hg-w02-evc-wtr", 3, 2, "formClass C", make_evc_wtr),
    ("hg-w02-evc-dsk", 4, 2, "formClass B", make_evc_dsk),
    ("hg-w02-evc-chg", 2, 3, "formClass A", make_evc_chg),
    ("hg-w02-evc-med", 4, 3, "formClass A", make_evc_med),
    ("hg-w02-evc-spk", 2, 4, "formClass A", make_evc_spk),
    ("hg-w02-evc-box", 3, 2, "formClass C", make_evc_box),
    ("hg-w02-evc-brd", 3, 3, "formClass A", make_evc_brd),
    ("hg-w02-evc-toi", 2, 3, "formClass A", make_evc_toi),
    ("hg-w02-evc-tap", 3, 2, "formClass D (decal)", make_evc_tap),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 320, 330
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG02 Gate Control & Urban Raid - Batch hg02_b05 Urban Evacuation & Relief HQ (4x QA + 1x | hunter-gate.json)",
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
