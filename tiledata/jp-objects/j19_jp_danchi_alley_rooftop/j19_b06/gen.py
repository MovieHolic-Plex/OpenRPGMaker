#!/usr/bin/env python3
"""
1-Pass Blank-Slate pixel-art generator for J19 batch j19_b06:
"주택가·빌딩 옥상(Rooftop) 물탱크·철망·환기탑 (10)"

Locked palette: harness/object-gen-v2/palettes/fable-city.json
Rules:
  - Exact w*16 x h*16 dimensions
  - 100% locked palette (pv=0), binary alpha 0 or 255 (av=0), zero #000000
  - True 3/4 orthographic top-down RPG perspective (top plane + front elevation,
    top-left light source, material-tinted outlines, zero isometric/trapezoid tilt)
  - 100% unmanned
  - jp-j19-roof-puddle-dc (Class C) is a flat walkable ground decal
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def _hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    s = h.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {k: [_hex_to_rgba(c) for c in v] for k, v in data["ramps"].items()}


R = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    """Crisp integer-grid RGBA pixel canvas locked to fable-city.json."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y, x] = c

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
            if xa <= xb:
                self.buf[y, xa : xb + 1] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
            if ya <= yb:
                self.buf[ya : yb + 1, x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        if xa <= xb and ya <= yb:
            self.buf[ya : yb + 1, xa : xb + 1] = c

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.buf[y, x] = c

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        c: tuple[int, int, int, int],
        inner_ratio: float = 0.72,
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        r_in2 = inner_ratio * inner_ratio
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                d2 = nx * nx + ny * ny
                if r_in2 <= d2 <= 1.0:
                    self.buf[y, x] = c

    def ground_shadow(self, x0: int, y0: int, x1: int, y1: int, dark: bool = True) -> None:
        """Opaque cast ground shadow (shifted bottom-right, rounded 1px corners)."""
        c_outer = R["pavement"][1]
        c_core = R["pavement"][0] if dark else R["pavement"][1]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                edge = x == x0 or x == x1 or y == y0 or y == y1
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = c_outer if edge else c_core

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. jp-j19-roof-water-tnk (4x4 = 64x64, Class A)
# Iconic Japanese building rooftop elevated pale-grey fiberglass panel water
# tank on steel legs with side access ladder.
# ---------------------------------------------------------------------------
def draw_roof_water_tnk() -> Canvas:
    cv = Canvas(4, 4)  # 64x64
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    cn = R["concrete"]
    bl = R["blue"]
    rd = R["red"]
    gl = R["glass"]
    yl = R["yellow"]

    # Ground shadow under steel tower + ladder
    cv.ground_shadow(7, 50, 56, 61)
    cv.ground_shadow(51, 56, 61, 61)

    # Rear concrete footings (higher & darker for 3/4 depth)
    for lx in (9, 25, 41):
        cv.rect(lx - 2, 47, lx + 3, 49, cn[3])
        cv.hline(lx - 2, lx + 3, 47, cn[4])
        cv.rect(lx - 2, 50, lx + 3, 52, cn[1])
        cv.frame(lx - 3, 46, lx + 4, 53, cn[0])
        # Rear steel leg rising behind
        cv.rect(lx, 41, lx + 1, 47, st[1])

    # Rear diagonal X-braces (darker steel behind front frame)
    cv.line(11, 43, 24, 53, st[1])
    cv.line(24, 43, 11, 53, st[1])
    cv.line(27, 43, 40, 53, st[1])
    cv.line(40, 43, 27, 53, st[1])

    # Central insulated vertical feed & drain pipes beneath tank
    # Rooftop pipe penetration boot
    cv.rect(28, 53, 35, 56, st[2])
    cv.hline(29, 34, 53, st[4])
    cv.frame(27, 52, 36, 57, st[0])
    # Main insulated riser pipe
    cv.rect(29, 41, 32, 53, wh[2])
    cv.vline(29, 41, 53, wh[4])
    cv.vline(32, 41, 53, cw[0])
    cv.hline(29, 32, 45, st[3])
    cv.hline(29, 32, 49, st[3])
    # Secondary drain steel pipe + blue gate valve wheel
    cv.vline(34, 41, 53, st[3])
    cv.vline(35, 41, 53, st[1])
    cv.rect(35, 46, 37, 48, bl[3])
    cv.px(36, 46, bl[5])
    cv.px(37, 48, bl[1])

    # Front diagonal steel angle-iron X-bracing
    cv.line(9, 44, 25, 56, st[3])
    cv.line(25, 44, 9, 56, st[2])
    cv.line(26, 44, 42, 56, st[3])
    cv.line(42, 44, 26, 56, st[2])

    # Horizontal steel I-beam support skid cradle under FRP tank (y=39..43)
    cv.rect(5, 39, 47, 43, st[2])
    cv.hline(6, 46, 39, st[5])
    cv.hline(6, 46, 40, st[3])
    cv.hline(6, 46, 42, st[1])
    cv.frame(4, 39, 48, 43, st[0])
    # Flange bolt dots along I-beam web
    for bx in range(8, 46, 5):
        cv.px(bx, 41, st[4])

    # Front 3 steel support legs + concrete pedestal pads (lower & brighter)
    for lx in (7, 25, 43):
        # Concrete plinth pad (3/4 top + front)
        cv.rect(lx - 2, 55, lx + 4, 57, cn[5])
        cv.hline(lx - 2, lx + 4, 57, cn[6])
        cv.rect(lx - 2, 58, lx + 4, 60, cn[3])
        cv.frame(lx - 3, 54, lx + 5, 61, cn[0])
        # Steel baseplate
        cv.rect(lx - 1, 54, lx + 3, 55, st[3])
        # Vertical H-column leg
        cv.vline(lx, 43, 54, st[5])
        cv.vline(lx + 1, 43, 54, st[3])
        cv.vline(lx + 2, 43, 54, st[1])
        cv.vline(lx - 1, 43, 54, st[0])

    # --- Main FRP Squared Panel Tank Body (x=5..47, y=5..39) ---
    # Outer material-tinted outline (coolwhite[0] / steel[0])
    cv.rect(5, 5, 47, 39, cw[0])

    # 3/4 Flat Rectangular Top Plane (y=6..16, 11px deep!)
    cv.rect(6, 6, 46, 16, cw[4])
    # Top-left bright sun sheen
    cv.hline(6, 46, 6, wh[6])
    cv.vline(6, 6, 16, wh[5])
    # 3x2 FRP top panel flange seams (columns at x=19, 33; row at y=11)
    for sx in (19, 33):
        cv.vline(sx, 6, 16, cw[2])
        cv.vline(sx + 1, 6, 16, wh[5])
    cv.hline(6, 46, 11, cw[2])
    cv.hline(6, 46, 12, wh[5])
    # Subtle pillow bevel inside each top FRP square
    for px0, px1 in ((8, 17), (21, 31), (35, 44)):
        for py0, py1 in ((7, 10), (13, 15)):
            cv.rect(px0, py0, px1, py1, cw[5])
            cv.hline(px0, px1, py1, cw[3])

    # Raised circular FRP inspection manhole hatch on top-right panel (x=35..44, y=7..14)
    cv.ellipse_fill(39.5, 10.5, 4.5, 3.2, cw[1])
    cv.ellipse_fill(39.5, 10.0, 4.2, 2.7, wh[5])
    cv.ellipse_ring(39.5, 10.0, 4.2, 2.7, cw[2], inner_ratio=0.72)
    cv.px(37, 9, wh[6])
    # Hinge + padlock tab on manhole
    cv.rect(35, 9, 36, 11, st[3])
    cv.px(44, 10, yl[4])

    # Top-left gooseneck air breather vent pipe (x=11..15, y=2..9)
    cv.vline(12, 3, 9, st[5])
    cv.vline(13, 3, 9, st[3])
    cv.vline(11, 3, 9, st[0])
    cv.vline(14, 3, 9, st[0])
    cv.rect(12, 2, 16, 4, st[4])
    cv.hline(12, 16, 2, st[6])
    cv.frame(11, 1, 17, 5, st[0])
    cv.rect(15, 4, 16, 6, st[2])
    cv.px(11, 9, cw[2])

    # Crisp 1px bright front top edge + 1px flange overhang shadow
    cv.hline(6, 46, 17, wh[6])
    cv.hline(6, 46, 18, cw[1])

    # Front Vertical Elevation (y=19..38, 20px tall): 3x2 bolted molded FRP panels
    cv.rect(6, 19, 46, 38, cw[3])
    # Right-side subtle form shading on right column
    cv.rect(34, 19, 46, 38, cw[2])

    col_ranges = [(7, 18), (21, 31), (35, 45)]
    row_ranges = [(20, 27), (30, 37)]

    # Flange ribs between panels
    for sx in (19, 33):
        cv.vline(sx, 19, 38, cw[1])
        cv.vline(sx + 1, 19, 38, cw[4])
        for by in (21, 25, 31, 35):
            cv.px(sx, by, st[2])
    cv.hline(6, 46, 28, cw[1])
    cv.hline(6, 46, 29, cw[4])
    for bx in range(8, 46, 4):
        cv.px(bx, 28, st[2])

    # Molded square cushion bevel inside each of the 6 front FRP panels
    for ci, (x0, x1) in enumerate(col_ranges):
        base_mid = cw[3] if ci < 2 else cw[2]
        hi_c = wh[5] if ci < 2 else cw[4]
        sh_c = cw[1] if ci < 2 else cw[0]
        for y0, y1 in row_ranges:
            cv.frame(x0, y0, x1, y1, sh_c)
            cv.hline(x0 + 1, x1 - 1, y0 + 1, hi_c)
            cv.vline(x0 + 1, y0 + 1, y1 - 1, hi_c)
            cv.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, base_mid)
            cv.hline(x0 + 1, x1 - 1, y1 - 1, cw[2] if ci < 2 else cw[1])

    # Water-level clear sight tube gauge on left column (x=10..12, y=21..36)
    cv.rect(10, 21, 12, 36, st[1])
    cv.vline(11, 22, 35, gl[5])
    cv.vline(11, 27, 35, gl[3])  # water level fill
    cv.px(11, 27, rd[3])  # red float marker

    # Japanese water-tank certification blue label plaque ("受水槽") on middle panel
    cv.rect(23, 22, 29, 25, bl[2])
    cv.hline(24, 28, 23, wh[5])
    cv.hline(24, 27, 24, bl[4])

    # Overflow pipe running down right exterior of tank to ladder side
    cv.rect(47, 14, 49, 15, st[3])
    cv.vline(48, 14, 42, st[4])
    cv.vline(49, 14, 42, st[2])

    # --- Side Steel Access Ladder + Safety Hoop Cage (x=50..59, y=4..59) ---
    # Concrete anchor pad at ladder base
    cv.rect(50, 56, 59, 58, cn[5])
    cv.rect(50, 59, 59, 60, cn[2])
    cv.frame(49, 55, 60, 61, cn[0])

    # Standoff mounting brackets tying ladder to tank/frame
    for by in (15, 28, 41):
        cv.hline(47, 52, by, st[2])
        cv.hline(47, 52, by - 1, st[4])

    # Left & right vertical ladder rails
    for rx in (51, 56):
        cv.vline(rx, 6, 56, st[0])
        cv.vline(rx + 1, 6, 56, st[5])
        cv.vline(rx + 2, 6, 56, st[2])

    # Horizontal rungs every 4px
    for ry in range(10, 55, 4):
        cv.hline(53, 55, ry, st[5])
        cv.hline(53, 55, ry + 1, st[1])

    # Curved top hand-grab arch + safety cage hoops (y=4..22)
    cv.hline(46, 52, 5, st[5])
    cv.hline(46, 52, 6, st[2])
    cv.vline(46, 5, 8, st[3])
    # Safety cage vertical straps on outer right (x=59..60)
    cv.vline(60, 8, 24, st[3])
    cv.vline(61, 9, 23, st[1])
    for hy in (8, 13, 18, 23):
        cv.hline(53, 60, hy, st[4])
        cv.hline(54, 60, hy + 1, st[1])

    return cv


# ---------------------------------------------------------------------------
# 2. jp-j19-roof-chain-fnc (4x3 = 64x48, Class A)
# Tall galvanized chain-link Japanese rooftop perimeter safety fence mounted
# on a concrete parapet wall.
# ---------------------------------------------------------------------------
def draw_roof_chain_fnc() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    cn = R["concrete"]
    st = R["steel"]
    cw = R["coolwhite"]
    md = R["midori"]
    yl = R["yellow"]
    rd = R["red"]
    kr = R["kuro"]
    wh = R["white"]

    # Ground contact shadow along roof deck
    cv.ground_shadow(3, 43, 62, 46)

    # --- Lower Concrete Parapet Wall Base (x=2..61, y=28..44) ---
    # Material outline
    cv.rect(2, 28, 61, 44, cn[0])
    # 3/4 Horizontal Concrete Coping Top Plane (y=29..34, 6px deep! Class A)
    cv.rect(3, 29, 60, 34, cn[5])
    cv.hline(3, 60, 29, cn[6])
    cv.hline(3, 60, 33, cn[4])
    # Coping slab joints
    for jx in (21, 42):
        cv.vline(jx, 29, 34, cn[2])
        cv.vline(jx + 1, 29, 34, cn[6])
    # Crisp 1px bright front coping nose + 1px under-nose drip shadow
    cv.hline(3, 60, 35, cn[6])
    cv.hline(3, 60, 36, cn[1])

    # Vertical Front Parapet Wall Face (y=37..43)
    cv.rect(3, 37, 60, 41, cn[3])
    # Weathering patches & vertical expansion seam
    for wx in (11, 12, 34, 51):
        cv.vline(wx, 37, 40, cn[2])
    for jx in (21, 42):
        cv.vline(jx, 37, 42, cn[1])
    # Green-grey rooftop urethane waterproof baseboard cove flashing (y=42..43)
    cv.hline(3, 60, 42, md[3])
    cv.hline(3, 60, 43, md[1])

    # --- Galvanized Chain-Link Safety Fence (y=2..32) ---
    posts = [5, 23, 40, 58]

    # Woven diamond chain-link mesh between posts (y=8..28)
    # Drawn with open transparent cells (alpha=0) so rooftop/sky shows through cleanly
    for x in range(7, 58):
        if x in (22, 23, 24, 39, 40, 41):
            continue
        for y in range(8, 28):
            if y in (17, 18):
                continue
            # Crisscross 4px diamond lattice
            m1 = (x + y) % 4 == 0
            m2 = (x - y) % 4 == 0
            if m1 and m2:
                cv.px(x, y, cw[5])  # wire knuckle highlight
            elif m1:
                cv.px(x, y, st[4])
            elif m2:
                cv.px(x, y, st[3])

    # Angled anti-climb top extension wires (y=2..5)
    cv.hline(5, 59, 2, st[4])
    cv.hline(5, 59, 4, st[3])

    # Top horizontal tubular steel rail (y=5..7)
    cv.hline(4, 59, 5, st[0])
    cv.hline(4, 59, 6, cw[4])
    cv.hline(4, 59, 7, st[2])

    # Mid horizontal bracing rail (y=17..18)
    cv.hline(5, 59, 17, st[5])
    cv.hline(5, 59, 18, st[1])

    # Bottom tension wire just above coping (y=28)
    cv.hline(5, 59, 28, st[3])

    # 4 Sturdy Galvanized Fence Posts anchored onto center of 3/4 coping top plane
    for px0 in posts:
        # Bolted steel base flange sitting ON y=30..32 of the concrete top plane
        cv.rect(px0 - 2, 30, px0 + 2, 32, st[2])
        cv.hline(px0 - 2, px0 + 2, 30, st[5])
        cv.px(px0 - 2, 31, st[0])
        cv.px(px0 + 2, 31, st[0])
        # Vertical post shaft (y=5..31)
        cv.vline(px0 - 1, 5, 31, st[0])
        cv.vline(px0, 5, 31, cw[5])
        cv.vline(px0 + 1, 5, 31, st[3])
        # Angled top anti-climb arm tilting slightly inward/upward (y=1..5)
        cv.px(px0 - 1, 4, st[4])
        cv.px(px0, 4, st[2])
        cv.px(px0 - 1, 3, cw[4])
        cv.px(px0, 3, st[1])
        cv.px(px0 - 2, 2, cw[5])
        cv.px(px0 - 1, 2, st[3])
        cv.px(px0 - 2, 1, st[0])

    # Rooftop safety warning placard ("危険 / 立入禁止" motif) clipped on center bay (x=27..36, y=13..20)
    cv.rect(27, 13, 36, 20, kr[1])
    cv.rect(28, 14, 35, 19, yl[4])
    cv.hline(28, 35, 14, rd[3])
    cv.hline(28, 35, 15, wh[6])
    cv.hline(29, 34, 17, kr[1])
    cv.px(31, 18, rd[3])
    cv.px(32, 18, kr[1])

    return cv


# ---------------------------------------------------------------------------
# 3. jp-j19-roof-hatch-dr (4x4 = 64x64, Class A)
# Boxy concrete rooftop stairwell access penthouse with weathered blue-grey
# heavy steel exit door and small light.
# ---------------------------------------------------------------------------
def draw_roof_hatch_dr() -> Canvas:
    cv = Canvas(4, 4)  # 64x64
    cn = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    tl = R["tile"]
    gl = R["glass"]
    yl = R["yellow"]
    cr = R["cream"]
    gr = R["green"]
    wh = R["white"]
    md = R["midori"]
    rd = R["red"]

    # Cast ground shadow to right and bottom
    cv.ground_shadow(8, 55, 61, 61)
    cv.ground_shadow(56, 25, 61, 57)

    # --- Penthouse Concrete Structure (x=6..55, y=3..57) ---
    cv.rect(6, 3, 55, 57, cn[0])

    # 3/4 Flat Roof Slab + Perimeter Parapet Curb (y=4..19, 16px deep! Class A)
    # Outer concrete/aluminum coping border
    cv.rect(7, 4, 54, 19, cn[5])
    cv.hline(7, 54, 4, cn[6])
    cv.vline(7, 4, 19, cn[6])
    # Recessed inner tar/urethane waterproofed roof membrane (x=9..52, y=6..17)
    cv.rect(9, 6, 52, 17, pv[2])
    cv.hline(9, 52, 6, cn[1])  # inner north parapet shadow
    cv.vline(9, 6, 17, cn[2])  # inner west parapet shadow
    # Subtle rooftop membrane seam strips & patching
    for sy in (9, 13):
        cv.hline(10, 51, sy, pv[3])
    cv.rect(36, 10, 45, 15, md[2])
    cv.frame(36, 10, 45, 15, pv[1])

    # Small galvanized roof breather mushroom cap on upper-left of slab (x=13..18, y=7..12)
    cv.rect(15, 10, 16, 12, st[1])
    cv.ellipse_fill(15.5, 9.0, 3.0, 2.0, st[4])
    cv.hline(14, 17, 8, st[6])
    cv.px(13, 12, pv[1])
    cv.px(18, 12, pv[1])

    # Overhanging Front Roof Cornice + Soffit Shadow (y=18..22)
    cv.rect(5, 18, 56, 20, cn[5])
    cv.hline(5, 56, 18, cn[6])
    cv.hline(5, 56, 20, cn[3])
    cv.frame(5, 18, 56, 20, cn[0])
    # Deep 2px eave shadow across front elevation
    cv.hline(7, 54, 21, cn[0])
    cv.hline(7, 54, 22, cn[1])

    # --- Front Painted Concrete Wall Elevation (x=7..54, y=23..56) ---
    cv.rect(7, 23, 54, 55, cn[4])
    # Subtle right-side wall shading gradient
    cv.rect(46, 23, 54, 55, cn[3])
    cv.vline(7, 23, 55, cn[5])
    # Formwork panel lines & tie-rod cone dimples
    cv.hline(7, 54, 37, cn[3])
    for tx in (11, 16, 45, 50):
        for ty in (28, 44):
            cv.px(tx, ty, cn[2])
    # Subtle rain drip streaks under cornice
    for rx in (12, 48, 49):
        cv.vline(rx, 23, 27, cn[3])
    # Greenish-grey rooftop waterproof base flashing along wall foot (y=53..56)
    cv.rect(7, 53, 54, 56, md[2])
    cv.hline(7, 54, 53, md[3])
    cv.hline(7, 54, 56, cn[0])

    # --- Heavy Weathered Blue-Grey Steel Exit Door (x=20..41, y=29..55) ---
    # Deep concrete doorway recess reveal
    cv.rect(19, 28, 42, 55, cn[1])
    cv.vline(42, 28, 55, cn[5])
    # Steel door frame
    cv.rect(20, 29, 41, 54, tl[1])
    cv.frame(20, 29, 41, 54, st[0])
    # Blue-grey painted heavy steel door leaf (x=22..39, y=31..53)
    cv.rect(22, 31, 39, 53, tl[3])
    cv.hline(22, 39, 31, tl[5])
    cv.vline(22, 31, 53, tl[4])
    cv.vline(39, 31, 53, tl[2])
    # Door hinges on left
    for hy in (34, 42, 50):
        cv.rect(21, hy, 22, hy + 2, st[4])

    # Small wired-glass vision window (x=27..34, y=34..41)
    cv.frame(26, 33, 35, 42, tl[1])
    cv.rect(27, 34, 34, 41, gl[2])
    cv.line(28, 40, 33, 35, gl[5])
    cv.line(28, 38, 31, 35, gl[6])
    cv.px(33, 40, gl[4])

    # Heavy steel lever handle + lock cylinder on right (x=36..38, y=43..46)
    cv.rect(36, 43, 38, 46, st[2])
    cv.hline(35, 37, 44, st[6])
    cv.px(37, 43, wh[5])

    # Lower door pressure-relief louver vents (x=25..36, y=48..51)
    for ly in (48, 50):
        cv.hline(25, 36, ly, tl[1])
        cv.hline(25, 36, ly + 1, tl[4])

    # High concrete water-stop threshold sill step in front of door (3/4 top + riser, x=17..44, y=54..60)
    cv.rect(17, 54, 44, 56, cn[5])
    cv.hline(17, 44, 54, cn[6])
    cv.hline(17, 44, 56, cn[6])
    cv.rect(17, 57, 44, 59, cn[3])
    cv.frame(16, 54, 45, 60, cn[0])

    # --- Exterior Bulkhead Light, Exit Plaque & Conduit ---
    # Caged bulkhead porch lamp centered above door (x=28..33, y=23..27)
    cv.rect(28, 23, 33, 27, st[1])
    cv.rect(29, 24, 32, 26, yl[4])
    cv.px(30, 24, cr[6])
    cv.px(31, 25, yl[5])
    cv.vline(30, 23, 27, st[3])  # cage bar

    # Green emergency exit / RF sign plaque on right wall (x=44..50, y=31..35)
    cv.frame(44, 31, 50, 35, st[1])
    cv.rect(45, 32, 49, 34, gr[3])
    cv.px(46, 33, wh[6])
    cv.px(47, 33, wh[6])
    cv.px(48, 32, gr[5])

    # Metal conduit pipe + red fire alarm bell on left wall (x=11..16)
    cv.vline(13, 21, 53, st[4])
    cv.vline(14, 21, 53, st[2])
    cv.rect(12, 38, 15, 41, st[3])
    cv.frame(12, 38, 15, 41, st[1])
    # Small red fire alarm bell
    cv.ellipse_fill(13.5, 31.5, 2.2, 2.2, rd[1])
    cv.ellipse_fill(13.3, 31.3, 1.5, 1.5, rd[3])
    cv.px(13, 31, rd[5])

    return cv


# ---------------------------------------------------------------------------
# 4. jp-j19-roof-vent-duct (4x3 = 64x48, Class A)
# Galvanized sheet-metal rooftop exhaust duct run terminating in two spinning
# mushroom turbine roof ventilators.
# ---------------------------------------------------------------------------
def draw_roof_vent_duct() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    cn = R["concrete"]

    # Ground shadow under duct run and riser curb
    cv.ground_shadow(5, 40, 58, 45)

    # Concrete rooftop penetration curb on left where vertical duct elbow enters slab (x=4..16, y=35..44)
    cv.rect(4, 35, 16, 39, cn[5])
    cv.hline(4, 16, 35, cn[6])
    cv.rect(4, 40, 16, 43, cn[3])
    cv.frame(3, 34, 17, 44, cn[0])

    # Three concrete sleeper blocks + steel saddle legs supporting horizontal duct
    for sx in (23, 38, 51):
        cv.rect(sx - 2, 40, sx + 2, 42, cn[4])
        cv.rect(sx - 2, 43, sx + 2, 44, cn[2])
        cv.frame(sx - 3, 39, sx + 3, 44, cn[0])
        cv.rect(sx - 1, 38, sx + 1, 40, st[2])

    # --- Horizontal Rectangular Galvanized Sheet-Metal Duct (x=6..56, y=23..38) ---
    # Left down-turning 90-degree elbow into roof curb (x=6..14, y=23..38)
    cv.rect(5, 23, 56, 38, st[0])

    # 3/4 Flat Rectangular Top Plane of Duct (y=24..30, 7px deep! Class A)
    cv.rect(6, 24, 55, 30, cw[3])
    cv.hline(6, 55, 24, wh[5])
    cv.hline(6, 55, 29, st[4])

    # Crisp 1px bright front corner crease + Front Vertical Duct Face (y=31..37)
    cv.hline(6, 55, 30, cw[5])
    cv.rect(6, 31, 55, 37, st[3])
    cv.hline(6, 55, 31, st[2])
    cv.hline(6, 55, 37, st[1])

    # Left vertical drop-leg extension down into concrete curb (x=6..14, y=37..39)
    cv.rect(6, 36, 14, 38, st[3])
    cv.vline(6, 24, 38, cw[4])
    cv.vline(14, 31, 38, st[2])
    cv.frame(5, 36, 15, 39, st[0])

    # Standing-seam flange ribs along duct (every ~13px) + subtle cross-brake stiffening lines
    flanges = [15, 28, 42, 54]
    for fx in flanges:
        cv.vline(fx, 23, 38, st[1])
        cv.vline(fx + 1, 24, 37, cw[5])
    # Subtle sheet-metal cross-brake X-creases on front panels
    for x0, x1 in ((17, 26), (30, 40), (44, 52)):
        cv.line(x0, 32, x1, 36, st[4])
        cv.line(x0, 36, x1, 32, st[2])

    # Small bolted damper access hatch & yellow airflow arrow sticker on middle front
    cv.rect(32, 33, 37, 36, st[4])
    cv.frame(32, 33, 37, 36, st[1])
    cv.hline(19, 23, 34, R["yellow"][4])

    # --- Two Spinning Rotary Mushroom Turbine Ventilators (x_centers = 25, 46) ---
    for cx in (25, 46):
        # Elliptical branch saddle collar sitting ON the 3/4 top plane of the duct (y=23..28)
        cv.ellipse_fill(cx, 26.2, 5.8, 2.4, st[1])
        cv.ellipse_fill(cx, 25.8, 5.0, 1.9, st[3])
        cv.hline(cx - 4, cx + 4, 24, cw[4])
        # Cylindrical throat neck (y=19..25)
        cv.rect(cx - 4, 19, cx + 4, 25, st[3])
        cv.vline(cx - 4, 19, 25, st[0])
        cv.vline(cx - 3, 19, 25, cw[4])
        cv.vline(cx + 3, 19, 25, st[1])
        cv.vline(cx + 4, 19, 25, st[0])
        cv.hline(cx - 3, cx + 3, 21, st[2])

        # Bulbous Spinning Turbine Head (rx=7.5, y=4..19)
        # Outer dark steel silhouette
        cv.ellipse_fill(cx, 12.0, 7.6, 7.2, st[0])
        # Interior dark air core visible through spinning curved vanes
        cv.ellipse_fill(cx, 12.2, 6.6, 6.0, st[1])

        # Curved vertical turbine vanes shaded from bright top-left to shaded right
        vane_offsets = [
            (-5, cw[4], cw[5]),
            (-3, wh[5], cw[5]),
            (-1, cw[5], st[5]),
            (1, st[5], st[4]),
            (3, st[4], st[3]),
            (5, st[3], st[2]),
        ]
        for dx, c_up, c_lo in vane_offsets:
            for vy in range(9, 18):
                # Slight S-curve spin offset
                curve = -1 if vy < 12 else (1 if vy > 15 else 0)
                vx = cx + dx + (curve if abs(dx) < 5 else 0)
                if (vx - cx) ** 2 / 44.0 + (vy - 12.2) ** 2 / 36.0 <= 1.0:
                    cv.px(vx, vy, c_up if vy < 13 else c_lo)

        # Lower spinning rim ring (y=17..18)
        cv.hline(cx - 5, cx + 5, 18, st[2])
        cv.hline(cx - 4, cx + 2, 17, st[5])

        # 3/4 Elliptical Solid Top Dome Cap (y=4..10, 6px tall ellipse! Class A cylinder rule)
        cv.ellipse_fill(cx, 7.5, 6.2, 3.2, st[0])
        cv.ellipse_fill(cx, 7.5, 5.3, 2.4, cw[4])
        cv.ellipse_fill(cx - 1.0, 7.0, 3.2, 1.4, wh[5])
        # Top center spindle cap nut
        cv.rect(cx - 1, 5, cx + 1, 6, st[4])
        cv.px(cx, 5, wh[6])

    return cv


# ---------------------------------------------------------------------------
# 5. jp-j19-roof-ac-bank (5x3 = 80x48, Class A)
# Industrial row of three large top-discharge commercial HVAC rooftop
# condenser units on steel vibration rails.
# ---------------------------------------------------------------------------
def draw_roof_ac_bank() -> Canvas:
    cv = Canvas(5, 3)  # 80x48
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    cn = R["concrete"]
    kr = R["kuro"]
    tl = R["tile"]
    bl = R["blue"]
    rd = R["red"]
    yl = R["yellow"]
    or_ = R["orange"]

    # Ground cast shadow across full 5-tile width
    cv.ground_shadow(4, 41, 77, 46)

    # 4 Concrete rooftop sleeper curbs under steel vibration skid
    for sx in (8, 27, 47, 66):
        cv.rect(sx - 3, 41, sx + 3, 43, cn[5])
        cv.rect(sx - 3, 44, sx + 3, 45, cn[2])
        cv.frame(sx - 4, 41, sx + 4, 45, cn[0])
        # Yellow anti-vibration spring isolator block
        cv.rect(sx - 1, 39, sx + 1, 41, yl[3])
        cv.px(sx, 39, yl[5])

    # Continuous heavy steel I-beam vibration rail skid (x=3..71, y=38..40)
    cv.rect(3, 38, 71, 40, st[2])
    cv.hline(4, 70, 38, st[5])
    cv.frame(3, 38, 71, 40, st[0])

    # Right-end shared refrigerant pipe manifold & rooftop penetration hood (x=68..76, y=21..43)
    # Rooftop penetration weather hood
    cv.rect(71, 34, 76, 37, st[4])
    cv.hline(71, 76, 34, cw[4])
    cv.rect(71, 38, 76, 43, st[2])
    cv.frame(70, 33, 77, 44, st[0])
    # Insulated copper/foam refrigerant lines bundling from units into hood
    for py, pc in ((24, wh[4]), (28, wh[3]), (31, or_[3])):
        cv.hline(66, 73, py, pc)
        cv.hline(66, 73, py + 1, st[1])
    cv.vline(73, 24, 34, wh[4])
    cv.vline(74, 24, 34, cw[1])
    cv.vline(72, 24, 34, st[0])

    # --- Three Commercial Top-Discharge HVAC Condenser Towers ---
    unit_xs = [5, 26, 47]  # Each unit 20px wide (x0..x0+19), y=5..38
    for idx, ux in enumerate(unit_xs):
        ux1 = ux + 19

        # Outer cabinet outline (material dark steel/coolwhite, zero #000000)
        cv.rect(ux, 5, ux1, 38, st[0])

        # 3/4 Rectangular Top Plane (y=6..15, 10px deep! Class A)
        cv.rect(ux + 1, 6, ux1 - 1, 15, cw[4])
        cv.hline(ux + 1, ux1 - 1, 6, wh[6])
        cv.vline(ux + 1, 6, 15, wh[5])
        cv.vline(ux1 - 1, 6, 15, cw[2])

        # Raised circular/elliptical top-discharge fan shroud + dark fan cavity + wire grille
        fcx = ux + 9.5
        cv.ellipse_fill(fcx, 10.5, 7.2, 4.0, st[1])
        cv.ellipse_fill(fcx, 10.5, 6.0, 3.1, kr[1])
        # Swept fan blades + central hub inside cavity (varied angle per unit for life!)
        cv.px(int(fcx), 10, st[5])
        cv.px(int(fcx) + 1, 10, st[4])
        if idx % 2 == 0:
            cv.hline(int(fcx) - 4, int(fcx) - 1, 10, st[3])
            cv.hline(int(fcx) + 2, int(fcx) + 5, 11, st[3])
            cv.vline(int(fcx), 8, 9, st[4])
            cv.vline(int(fcx) + 1, 11, 12, st[2])
        else:
            cv.line(int(fcx) - 4, 9, int(fcx) + 4, 12, st[3])
            cv.line(int(fcx) - 3, 12, int(fcx) + 3, 9, st[4])
        # Wire safety grille crosshairs & inner ring highlights
        cv.hline(int(fcx) - 5, int(fcx) + 5, 10, st[4])
        cv.px(int(fcx) - 3, 8, cw[4])
        cv.px(int(fcx) + 3, 8, st[4])
        cv.px(int(fcx) - 3, 13, st[3])
        cv.px(int(fcx) + 3, 13, st[3])

        # 1px crisp front top bezel highlight + 1px cabinet seam shadow
        cv.hline(ux + 1, ux1 - 1, 16, wh[6])
        cv.hline(ux + 1, ux1 - 1, 17, st[2])

        # Front Vertical Cabinet Elevation (y=18..37, 20px tall)
        cv.rect(ux + 1, 18, ux1 - 1, 37, cw[3])
        cv.vline(ux + 1, 18, 37, cw[5])
        cv.vline(ux1 - 1, 18, 37, cw[1])
        # Vertical panel division: Left 11px condenser coil louvers, Right 6px service door
        div_x = ux + 12
        cv.vline(div_x, 18, 37, cw[1])
        cv.vline(div_x + 1, 18, 37, cw[4])

        # Left finned coil intake louver grille (upper + lower banks)
        for gy0, gy1 in ((19, 26), (28, 35)):
            cv.rect(ux + 2, gy0, div_x - 1, gy1, tl[1])
            for ly in range(gy0 + 1, gy1, 2):
                cv.hline(ux + 3, div_x - 2, ly, st[3])
            # Faint copper coil glint behind louvers
            cv.px(ux + 4, gy0 + 2, or_[2])
            cv.px(ux + 8, gy0 + 4, tl[3])

        # Right electrical service access panel details
        # Brand inverter badge (blue + red accent)
        cv.rect(div_x + 2, 20, ux1 - 2, 21, bl[3])
        cv.px(div_x + 2, 20, rd[3])
        # High-voltage yellow diamond/triangle sticker
        cv.rect(div_x + 3, 24, div_x + 4, 25, yl[4])
        # Recessed black latch handle
        cv.rect(div_x + 2, 29, div_x + 3, 32, st[1])
        cv.px(div_x + 3, 30, st[4])
        # Bottom base rail trim
        cv.hline(ux + 1, ux1 - 1, 37, st[2])

        # Short pipe jumper connecting unit to rear manifold
        if ux1 < 66:
            cv.hline(ux1 + 1, ux1 + 2, 28, wh[4])
            cv.hline(ux1 + 1, ux1 + 2, 29, st[1])

    return cv


# ---------------------------------------------------------------------------
# 6. jp-j19-roof-antenna-m (3x4 = 48x64, Class A)
# Tall steel tripod rooftop mast mounting a classic Japanese fishbone TV Yagi
# antenna and white BS satellite dish.
# ---------------------------------------------------------------------------
def draw_roof_antenna_m() -> Canvas:
    cv = Canvas(3, 4)  # 48x64
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    cn = R["concrete"]
    kr = R["kuro"]
    bl = R["blue"]
    gr = R["green"]
    or_ = R["orange"]

    # Ground shadow beneath tripod ballast pads + dish shadow patch
    cv.ground_shadow(7, 52, 42, 61)

    # --- 3/4 Concrete Ballast Blocks & Guy-Wire Anchor Pads ---
    # Rear tripod concrete block (higher & slightly darker, x=20..27, y=45..51)
    cv.rect(20, 45, 27, 47, cn[4])
    cv.hline(20, 27, 45, cn[5])
    cv.rect(20, 48, 27, 50, cn[2])
    cv.frame(19, 44, 28, 51, cn[0])

    # Guy-wire steel cables tensioned from mid-mast (x=23, y=26) to front ballast anchor eyes
    cv.line(22, 26, 9, 53, st[3])
    cv.line(25, 26, 38, 53, st[3])
    # Rear tripod steel leg
    cv.line(23, 38, 23, 46, st[1])
    cv.line(24, 38, 24, 46, st[2])

    # Front-left & Front-right concrete ballast blocks (Class A 3/4 top + front, y=53..60)
    for bx in (7, 33):
        cv.rect(bx, 53, bx + 7, 56, cn[5])
        cv.hline(bx, bx + 7, 53, cn[6])
        cv.hline(bx, bx + 7, 56, cn[6])
        cv.rect(bx, 57, bx + 7, 59, cn[3])
        cv.frame(bx - 1, 52, bx + 8, 60, cn[0])
        # Steel anchor bracket on top plane
        cv.rect(bx + 2, 53, bx + 5, 55, st[3])

    # Front steel tripod legs straddling from mast collar (y=38) to front ballast pads (y=54)
    for dx0, dx1 in ((22, 11), (25, 36)):
        cv.line(dx0, 38, dx1, 54, st[0])
        cv.line(dx0, 39, dx1 + (1 if dx1 < 24 else -1), 54, cw[4])
        cv.line(dx0, 40, dx1, 55, st[2])
    # Horizontal tripod tie-bar collar at y=46
    cv.hline(16, 31, 46, st[4])
    cv.hline(16, 31, 47, st[1])

    # Central Galvanized Steel Mast Pole (x=22..25, y=4..49)
    cv.vline(22, 4, 49, st[0])
    cv.vline(23, 4, 49, cw[5])
    cv.vline(24, 4, 49, st[3])
    cv.vline(25, 4, 49, st[1])
    # Black coaxial cable spiraling neatly down mast
    for cy in range(16, 48, 5):
        cv.px(23, cy, kr[1])
        cv.px(24, cy + 1, kr[1])

    # Weatherproof UHF/BS Masthead Booster Box (x=19..27, y=35..42, 3/4 top cap + front)
    cv.rect(19, 35, 27, 37, cw[5])
    cv.rect(19, 38, 27, 41, cw[3])
    cv.frame(18, 34, 28, 42, st[0])
    cv.px(21, 39, gr[4])  # power LED
    cv.hline(23, 26, 39, bl[3])

    # --- Mid-Level White BS/110-CS Parabolic Satellite Dish (x=25..43, y=22..38) ---
    # Rear steel dish mounting bracket behind dish
    cv.rect(25, 29, 28, 32, st[2])
    # Dish outer silhouette (tilted 3/4 oval bowl facing upper-right sky)
    cv.ellipse_fill(34.0, 29.5, 7.8, 7.2, cw[0])
    cv.ellipse_fill(34.0, 29.5, 6.8, 6.2, cw[3])
    # Concave inner parabolic shading (shaded top-left inner rim, bright sun bowl bottom-right + bright top rim)
    cv.ellipse_fill(34.6, 29.8, 5.5, 5.0, wh[5])
    cv.ellipse_fill(35.2, 28.8, 3.6, 3.2, wh[6])
    cv.ellipse_ring(34.0, 29.5, 6.8, 6.2, wh[6], inner_ratio=0.84)
    # Tiny blue BS logo mark near upper center of dish
    cv.hline(33, 35, 27, bl[3])
    cv.px(34, 28, bl[4])
    # Lower LNB feed-arm projecting forward-right from bottom of dish + LNB horn
    cv.line(33, 35, 41, 32, st[2])
    cv.line(33, 36, 41, 33, st[4])
    # LNB converter head aimed back at dish center
    cv.rect(40, 29, 43, 32, wh[5])
    cv.frame(39, 28, 44, 33, cw[0])
    cv.px(40, 30, or_[4])

    # --- Upper Classic Japanese Fishbone TV Yagi-Uda Antenna (x=4..44, y=4..20) ---
    # Angled 3/4 horizontal main boom from rear-left (x=7, y=10) to front-right (x=41, y=14)
    # Rear H-type corner reflector grid (x=4..12, y=4..16)
    cv.line(5, 5, 11, 8, st[3])
    cv.line(5, 14, 11, 17, st[3])
    cv.vline(8, 5, 16, st[4])
    cv.vline(9, 5, 16, st[1])
    for ry in (6, 9, 12, 15):
        cv.line(5, ry, 12, ry + 2, cw[4])

    # Transverse fishbone dipole & director rods crossing boom in 3/4 perspective
    # Each element goes slightly diagonal (up-right to down-left) perpendicular to boom
    elements = [
        (13, 11, 7),   # driven dipole (folded orange/red feed box at center)
        (18, 11, 6),
        (23, 12, 6),
        (28, 12, 5),
        (33, 13, 5),
        (38, 13, 4),
        (42, 14, 3),
    ]
    # Main boom bar
    cv.line(8, 10, 43, 14, st[1])
    cv.line(8, 9, 43, 13, cw[5])

    for idx, (cx, cy, half_l) in enumerate(elements):
        # Transverse rod angled (-dx, +dy) for clean 3/4 fishbone read
        x_up, y_up = cx + half_l // 2 + 1, cy - half_l
        x_dn, y_dn = cx - half_l // 2 - 1, cy + half_l
        cv.line(x_up, y_up + 1, x_dn, y_dn + 1, st[1])
        cv.line(x_up, y_up, x_dn, y_dn, wh[5] if idx % 2 == 0 else cw[4])
        if idx == 0:
            # Red/orange dipole balun feed box at boom junction
            cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, or_[3])
            cv.px(cx, cy - 1, or_[5])

    # Mast clamp bracket holding Yagi boom at (23, 12)
    cv.rect(22, 10, 25, 13, st[2])
    cv.px(23, 11, wh[6])

    return cv


# ---------------------------------------------------------------------------
# 7. jp-j19-roof-solar-pnl (4x3 = 64x48, Class A)
# Array of dark navy-blue gridded photovoltaic solar panels tilted on
# aluminum rooftop mounting frames.
# ---------------------------------------------------------------------------
def draw_roof_solar_pnl() -> Canvas:
    cv = Canvas(4, 3)  # 64x48
    nv = R["navy"]
    bl = R["blue"]
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    cn = R["concrete"]
    or_ = R["orange"]

    # Ground cast shadow under array & concrete ballast sleepers
    cv.ground_shadow(5, 38, 60, 45)

    # 3 Concrete Ballast Sleeper Curbs running front-to-back under aluminum A-frames
    for sx in (9, 31, 53):
        # Rear ballast tail peeking at top-back
        cv.rect(sx - 3, 35, sx + 3, 40, cn[5])
        cv.hline(sx - 3, sx + 3, 40, cn[6])
        cv.rect(sx - 3, 41, sx + 3, 43, cn[3])
        cv.frame(sx - 4, 35, sx + 4, 44, cn[0])
        # Front low aluminum leg bracket bolted to sleeper
        cv.rect(sx - 1, 35, sx + 1, 39, st[4])
        cv.vline(sx - 2, 35, 39, st[0])
        cv.vline(sx + 2, 35, 39, st[1])

    # Under-panel aluminum cross-rail + orange DC micro-inverter conduit (y=35..38)
    cv.hline(6, 57, 36, st[4])
    cv.hline(6, 57, 37, st[1])
    # Small inverter junction box & orange PV cable under center-right
    cv.rect(38, 37, 43, 40, st[2])
    cv.frame(38, 37, 43, 40, st[0])
    cv.hline(35, 38, 38, or_[4])
    cv.hline(44, 50, 38, or_[3])

    # Rear high aluminum support struts + rear header rail peeking cleanly at top edge (y=4..7)
    cv.hline(6, 57, 5, st[3])
    cv.hline(6, 57, 6, st[1])
    for sx in (9, 31, 53):
        cv.rect(sx - 2, 4, sx + 2, 7, st[3])
        cv.hline(sx - 1, sx + 1, 4, cw[5])
        cv.frame(sx - 2, 4, sx + 2, 7, st[0])

    # --- Strict Orthographic Rectangular Tilted Solar Array (x=4..59, y=6..35) ---
    # Zero trapezoid convergence: left (x=4) and right (x=59) edges strictly vertical!
    cv.rect(4, 6, 59, 35, st[0])

    # Top 3/4 anodized aluminum rear frame header plane (y=7..9, 3px deep bevel)
    cv.hline(5, 58, 7, cw[4])
    cv.hline(5, 58, 8, wh[6])
    cv.hline(5, 58, 9, cw[2])

    # Front thick aluminum frame lip + 1px dark under-frame shadow edge (y=33..35)
    cv.hline(5, 58, 33, wh[5])
    cv.hline(5, 58, 34, cw[2])
    cv.hline(4, 59, 35, st[0])

    # 3 Side-by-Side Photovoltaic Modules: (5..21), (23..40), (42..58)
    modules = [(5, 21), (23, 40), (42, 58)]
    # Vertical anodized frame dividers between modules
    for mx0, mx1 in modules:
        cv.vline(mx0, 7, 34, wh[5])
        cv.vline(mx1, 7, 34, cw[3])
    for sep_x in (22, 41):
        cv.vline(sep_x, 6, 35, st[1])

    # Draw deep crystalline silicon cells + silver busbars + sky reflection inside each module
    for mi, (mx0, mx1) in enumerate(modules):
        ix0, ix1 = mx0 + 1, mx1 - 1
        iy0, iy1 = 10, 32
        # Base dark monocrystalline navy-blue silicon
        cv.rect(ix0, iy0, ix1, iy1, nv[2])
        # Subtle vertical tilt gradient (brighter skyward upper rows, deeper lower rows)
        cv.rect(ix0, iy0, ix1, iy0 + 6, bl[2])
        cv.rect(ix0, iy1 - 5, ix1, iy1, nv[1])
        # Inner dark bezel shadow at top & left of glass
        cv.hline(ix0, ix1, iy0, nv[0])
        cv.vline(ix0, iy0, iy1, nv[0])

        # Diagonal glossy tempered-glass sky reflection band sweeping across array
        for y in range(iy0 + 1, iy1 + 1):
            for x in range(ix0 + 1, ix1 + 1):
                diag = (x + y) - (mi * 3)
                if 31 <= diag <= 33:
                    cv.px(x, y, bl[4])
                elif diag == 34:
                    cv.px(x, y, gl[5])
                elif 44 <= diag <= 45:
                    cv.px(x, y, bl[3])

        # Crisp silver photovoltaic cell grid (3 columns x 4 rows per module)
        w_in = ix1 - ix0 + 1
        c1 = ix0 + w_in // 3
        c2 = ix0 + (2 * w_in) // 3
        r_ys = [14, 20, 26]

        for cx in (c1, c2):
            cv.vline(cx, iy0 + 1, iy1, bl[4])
        for ry in r_ys:
            cv.hline(ix0 + 1, ix1, ry, bl[4])

        # Bright monocrystalline cell-corner backsheet diamond dots at grid intersections
        for cx in (c1, c2):
            for ry in r_ys:
                cv.px(cx, ry, wh[5])

    return cv


# ---------------------------------------------------------------------------
# 8. jp-j19-roof-beacon-rd (2x4 = 32x64, Class A)
# Slender galvanized rooftop lightning-rod mast topped with a glowing crimson
# glass aviation obstruction beacon.
# ---------------------------------------------------------------------------
def draw_roof_beacon_rd() -> Canvas:
    cv = Canvas(2, 4)  # 32x64
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    cn = R["concrete"]
    rd = R["red"]
    or_ = R["orange"]
    yl = R["yellow"]
    cr = R["cream"]

    # Ground contact shadow
    cv.ground_shadow(7, 55, 27, 61)

    # --- Heavy Concrete Rooftop Plinth Pedestal (x=7..23, y=48..60, Class A 3/4) ---
    cv.rect(7, 48, 23, 60, cn[0])
    # 5px deep 3/4 horizontal top plane (y=49..53)
    cv.rect(8, 49, 22, 53, cn[5])
    cv.hline(8, 22, 49, cn[6])
    cv.vline(8, 49, 53, cn[6])
    # Crisp 1px front nose + vertical concrete front face (y=54..59)
    cv.hline(8, 22, 54, cn[6])
    cv.rect(8, 55, 22, 59, cn[3])
    cv.hline(8, 22, 55, cn[2])
    cv.vline(21, 55, 59, cn[2])

    # Bolted steel base flange plate sitting ON concrete top plane (x=11..19, y=49..52)
    cv.rect(11, 49, 19, 52, st[3])
    cv.hline(11, 19, 49, st[5])
    cv.px(11, 51, st[0])
    cv.px(19, 51, st[0])
    # Gusset fins stiffening lower mast onto baseplate
    cv.line(13, 44, 11, 50, st[4])
    cv.line(17, 44, 19, 50, st[2])

    # --- Central Galvanized Steel Mast Shaft (x=13..17, y=22..50) ---
    cv.vline(13, 22, 50, st[0])
    cv.vline(14, 22, 50, cw[5])
    cv.vline(15, 22, 50, st[4])
    cv.vline(16, 22, 50, st[2])
    cv.vline(17, 22, 50, st[0])

    # Copper earthing ground tape running down mast & across concrete plinth into roof
    for gy in range(25, 50, 2):
        cv.px(16, gy, or_[3])
    cv.vline(20, 51, 60, or_[3])
    cv.vline(21, 52, 60, or_[1])

    # Alternating steel climbing step pegs along mast
    for sy in (27, 33, 45):
        cv.hline(10, 12, sy, st[5])
        cv.hline(10, 12, sy + 1, st[1])
    for sy in (24, 30):
        cv.hline(18, 20, sy, st[4])
        cv.hline(18, 20, sy + 1, st[1])

    # Weatherproof grey beacon photocell/timer control box (x=17..24, y=35..43)
    cv.rect(17, 35, 24, 43, st[0])
    cv.rect(18, 36, 23, 38, cw[5])  # 3px 3/4 top cap
    cv.rect(18, 39, 23, 42, cw[3])  # front door
    cv.px(20, 40, yl[4])  # high-voltage warning dot
    cv.px(21, 41, rd[3])  # status indicator

    # --- Upper Mast T-Bracket Platform (x=7..24, y=20..23) ---
    cv.rect(7, 20, 24, 22, st[3])
    cv.hline(8, 23, 20, cw[5])
    cv.frame(7, 20, 24, 23, st[0])
    # Diagonal strut under left beacon platform
    cv.line(13, 25, 9, 23, st[3])
    cv.line(17, 25, 22, 23, st[2])

    # --- Right Offset Tall Lightning Arrestor Finial ("避雷針", x=20..24, y=2..20) ---
    cv.vline(21, 9, 20, st[0])
    cv.vline(22, 9, 20, cw[5])
    cv.vline(23, 9, 20, st[2])
    # Brass insulator collar at y=9..10
    cv.rect(21, 9, 23, 10, or_[3])
    cv.px(21, 9, yl[5])
    # Sleek tapered copper-gold triple-prong corona needle spire (y=2..8)
    cv.vline(22, 2, 8, or_[4])
    cv.px(22, 2, cr[6])
    cv.px(22, 3, yl[5])
    cv.px(22, 4, yl[5])
    # Symmetric 3-prong corona discharge fork at y=6..7
    cv.px(20, 6, yl[5])
    cv.px(20, 7, or_[3])
    cv.px(21, 7, or_[4])
    cv.px(23, 7, or_[2])
    cv.px(24, 6, or_[4])
    cv.px(24, 7, or_[2])

    # --- Prominent Glowing Crimson Glass Aviation Obstruction Beacon (x=7..18, y=9..20) ---
    # Cast-aluminum flanged lantern base collar (x=7..18, y=17..20)
    cv.rect(7, 17, 18, 20, st[2])
    cv.hline(8, 17, 17, cw[4])
    cv.frame(7, 17, 18, 20, st[0])

    # Subtle warm crimson halo rim (100% opaque locked palette, zero semi-transparency!)
    cv.ellipse_fill(12.5, 13.5, 5.6, 4.8, rd[0])
    # Rich ruby fresnel glass dome
    cv.ellipse_fill(12.5, 13.5, 4.6, 4.0, rd[2])
    cv.ellipse_fill(12.3, 13.3, 3.6, 3.1, rd[3])
    # Incandescent glowing orange-crimson filament core
    cv.ellipse_fill(12.2, 13.2, 2.4, 2.1, rd[4])
    cv.rect(11, 12, 13, 14, or_[4])
    cv.px(12, 13, yl[5])
    # Specular white-cream glass glint on top-left + subtle fresnel rib
    cv.px(10, 11, cr[6])
    cv.px(11, 11, wh[6])
    cv.hline(9, 16, 15, rd[1])  # horizontal fresnel lens band / guard wire
    cv.px(12, 15, rd[4])
    # Top brass finial cap on beacon dome
    cv.rect(11, 9, 14, 10, st[4])
    cv.px(12, 9, cw[5])

    return cv


# ---------------------------------------------------------------------------
# 9. jp-j19-roof-parapet-c (4x2 = 64x32, Class A)
# Weathered concrete rooftop parapet wall segment topped with aluminum coping
# cap and vertical rainwater drain pipe.
# ---------------------------------------------------------------------------
def draw_roof_parapet_c() -> Canvas:
    cv = Canvas(4, 2)  # 64x32
    cn = R["concrete"]
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    md = R["midori"]
    kr = R["kuro"]

    # Ground contact shadow along inner roof deck edge
    cv.ground_shadow(3, 26, 62, 30)

    # --- Main Concrete Rooftop Parapet Wall (x=2..61, y=3..27) ---
    cv.rect(2, 3, 61, 27, cn[0])

    # 3/4 Extruded Aluminum Coping Cap Top Plane (y=4..11, 8px deep! Class A)
    cv.rect(3, 4, 60, 11, cw[3])
    cv.hline(3, 60, 4, wh[5])
    cv.hline(3, 60, 5, cw[4])
    cv.hline(3, 60, 10, st[4])
    cv.vline(3, 4, 11, cw[5])
    cv.vline(60, 4, 11, st[3])

    # Coping expansion-joint cover straps at x=19, x=39
    for jx in (19, 39):
        cv.vline(jx, 4, 13, st[2])
        cv.vline(jx + 1, 4, 12, wh[5])

    # Crisp 1px bright aluminum front nose (y=12) + 1px front skirt (y=13) + 2px soffit shadow (y=14..15)
    cv.hline(3, 60, 12, wh[6])
    cv.hline(3, 60, 13, st[3])
    cv.hline(3, 60, 14, cn[0])
    cv.hline(3, 60, 15, cn[1])

    # Front Concrete Parapet Wall Elevation (y=16..24, 9px tall)
    cv.rect(3, 16, 60, 23, cn[4])
    cv.hline(3, 60, 16, cn[3])
    # Weathered rainwater streaks & subtle concrete formwork patches
    for wx in (8, 9, 25, 33):
        cv.vline(wx, 16, 20, cn[3])
    cv.rect(12, 19, 16, 22, cn[3])
    cv.vline(20, 16, 24, cn[2])
    cv.vline(40, 16, 24, cn[2])

    # Lower green-grey urethane waterproof cove flashing base (y=24..26)
    cv.hline(3, 60, 24, md[4])
    cv.hline(3, 60, 25, md[3])
    cv.hline(3, 60, 26, md[1])

    # Small mossy damp spot near drain corner
    cv.hline(41, 44, 25, R["moss"][2])
    cv.px(43, 24, R["moss"][3])

    # --- Stainless Scupper Collector Box & Vertical Rainwater Downspout (x=45..56, y=10..30) ---
    # Scupper hopper box ("ルーフドレン桝") mounted beneath coping overhang (x=46..54, y=12..18)
    cv.rect(46, 12, 54, 18, st[0])
    cv.rect(47, 13, 53, 14, cw[4])  # 2px top rim lip
    cv.rect(47, 15, 53, 17, st[3])  # front hopper box
    cv.vline(47, 13, 17, cw[5])
    cv.px(50, 16, st[1])  # overflow weep hole

    # Vertical PVC/steel rainwater drain pipe (x=48..52, y=18..28)
    cv.vline(48, 18, 28, st[0])
    cv.vline(49, 18, 28, cw[4])
    cv.vline(50, 18, 28, cn[4])
    cv.vline(51, 18, 28, st[2])
    cv.vline(52, 18, 28, st[0])
    # Steel pipe clamp band bolted to parapet at y=21
    cv.hline(47, 53, 21, st[4])
    cv.hline(47, 53, 22, st[1])

    # Circular cast-iron rooftop floor drain strainer grate at base (x=45..55, y=26..30)
    cv.ellipse_fill(50.0, 28.0, 5.2, 2.3, st[0])
    cv.ellipse_fill(50.0, 28.0, 4.2, 1.6, kr[2])
    # Grate slots
    for gx in (48, 50, 52):
        cv.px(gx, 28, st[4])
    cv.px(50, 27, cw[3])

    return cv


# ---------------------------------------------------------------------------
# 10. jp-j19-roof-puddle-dc (3x2 = 48x32, Class C)
# Walkable ground decal of green-grey rooftop waterproof coating with a crisp
# sky-reflecting rainwater puddle.
# ---------------------------------------------------------------------------
def draw_roof_puddle_dc() -> Canvas:
    cv = Canvas(3, 2)  # 48x32
    md = R["midori"]
    pv = R["pavement"]
    gl = R["glass"]
    bl = R["blue"]
    cw = R["coolwhite"]
    wh = R["white"]
    ms = R["moss"]

    # Organic worn green-grey urethane rooftop waterproof decal patch (flat, zero walls)
    # Soft scalloped irregular silhouette with transparent outer margin so it blends on any roof floor
    for y in range(2, 30):
        for x in range(2, 46):
            nx = (x - 23.5) / 21.0
            ny = (y - 15.5) / 13.0
            wobble = (
                0.08 * math.sin(x * 0.42 + y * 0.25)
                + 0.06 * math.cos(x * 0.27 - y * 0.52)
            )
            d = nx * nx + ny * ny + wobble
            if d <= 0.96:
                # Calm low-contrast green-grey urethane rooftop coating
                if d > 0.84:
                    c = md[3]
                elif ((x // 4 + y // 4) % 3 == 0) and d < 0.72:
                    c = md[5]
                else:
                    c = md[4]
                cv.px(x, y, c)

    # Rooftop urethane coating expansion seam lines (flat 1px faint grid joints)
    cv.hline(6, 41, 10, md[3])
    cv.vline(17, 4, 27, md[3])

    # Fine weathered hairline cracks radiating on the waterproof slab
    crack_pts_1 = [(6, 17), (8, 17), (9, 16), (11, 16), (12, 15), (14, 15)]
    for idx in range(len(crack_pts_1) - 1):
        cv.line(*crack_pts_1[idx], *crack_pts_1[idx + 1], pv[2])
    cv.px(9, 18, pv[2])
    cv.px(10, 19, md[2])

    crack_pts_2 = [(35, 10), (37, 9), (39, 9), (41, 8)]
    for idx in range(len(crack_pts_2) - 1):
        cv.line(*crack_pts_2[idx], *crack_pts_2[idx + 1], pv[2])
    cv.px(38, 10, md[2])

    # Tiny moss/wear flecks along crack
    cv.px(11, 17, ms[2])
    cv.px(37, 10, ms[2])

    # --- Crisp Sky-Reflecting Rainwater Puddle (organic double-lobed puddle, x=11..38, y=8..24) ---
    def puddle_field(x: int, y: int) -> float:
        # Two merged ellipses forming a natural asymmetric puddle
        d1 = ((x - 21.5) / 10.5) ** 2 + ((y - 16.0) / 6.8) ** 2
        d2 = ((x - 31.0) / 7.2) ** 2 + ((y - 15.0) / 5.2) ** 2
        # Smooth min union
        val = min(d1, d2) - 0.14 * max(0.0, 1.0 - abs(d1 - d2))
        val += 0.05 * math.sin(x * 0.6 + y * 0.4)
        return val

    # Damp darkened wet concrete/urethane ring around puddle perimeter
    for y in range(6, 27):
        for x in range(8, 42):
            pf = puddle_field(x, y)
            if pf <= 1.24 and cv.get_a(x, y) > 0:
                cv.px(x, y, md[2])

    # Water body fill
    for y in range(7, 26):
        for x in range(9, 41):
            pf = puddle_field(x, y)
            if pf <= 1.0:
                # Subtle sky reflection gradient from deeper blue-teal north to brighter sky blue south
                if pf > 0.83:
                    c = gl[3]
                elif y < 14:
                    c = bl[4]
                elif y < 18:
                    c = gl[5]
                else:
                    c = bl[5]
                cv.px(x, y, c)

    # 1px crisp dark wet north meniscus rim (shows 1px shallow depression without vertical wall)
    for y in range(7, 25):
        for x in range(9, 41):
            if puddle_field(x, y) <= 1.0 and puddle_field(x, y - 1) > 1.0:
                cv.px(x, y, md[1])

    # Crisp reflected white cloud puff & sky glint inside puddle
    cloud_blobs = [
        (20.0, 15.5, 4.2, 1.8, cw[5]),
        (24.0, 16.2, 3.0, 1.5, cw[4]),
        (21.0, 15.2, 2.4, 1.0, wh[6]),
        (31.5, 14.8, 2.2, 1.1, gl[6]),
    ]
    for cx, cy, rx, ry, cc in cloud_blobs:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if puddle_field(x, y) <= 0.76:
                    if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                        cv.px(x, y, cc)

    # Secondary tiny satellite droplet puddle on lower left (x=10..13, y=21..23)
    for px0, py0, cc in (
        (10, 22, md[2]),
        (11, 21, md[1]),
        (12, 21, md[1]),
        (11, 22, gl[5]),
        (12, 22, wh[5]),
        (13, 22, md[2]),
        (11, 23, md[2]),
        (12, 23, md[2]),
    ):
        cv.px(px0, py0, cc)

    return cv


GENERATORS: dict[str, Callable[[], Canvas]] = {
    "jp-j19-roof-water-tnk": draw_roof_water_tnk,
    "jp-j19-roof-chain-fnc": draw_roof_chain_fnc,
    "jp-j19-roof-hatch-dr": draw_roof_hatch_dr,
    "jp-j19-roof-vent-duct": draw_roof_vent_duct,
    "jp-j19-roof-ac-bank": draw_roof_ac_bank,
    "jp-j19-roof-antenna-m": draw_roof_antenna_m,
    "jp-j19-roof-solar-pnl": draw_roof_solar_pnl,
    "jp-j19-roof-beacon-rd": draw_roof_beacon_rd,
    "jp-j19-roof-parapet-c": draw_roof_parapet_c,
    "jp-j19-roof-puddle-dc": draw_roof_puddle_dc,
}


def build_preview_4x(items: list[dict]) -> Path:
    """Render 4x nearest-neighbor + 1x inset QA contact sheet to preview_4x.png."""
    cols = 5
    rows = (len(items) + cols - 1) // cols
    cell_w, cell_h = 356, 372
    header_h = 40
    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 28, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 12),
        "J19 Danchi, Alley & Rooftop - Batch j19_b06 Rooftop Water Tank, Fence & Vents (4x QA + 1x | fable-city.json)",
        fill=(226, 232, 240, 255),
    )

    for idx, item in enumerate(items):
        c = idx % cols
        r = idx // cols
        x0 = c * cell_w
        y0 = header_h + r * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(33, 38, 49, 255),
            outline=(62, 71, 88, 255),
        )

        sp_path = PIECES_DIR / f"{item['id']}.png"
        im = Image.open(sp_path).convert("RGBA")
        w, h = im.size
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)

        # Checkerboard stage sized to 4x sprite + 16px margin
        st_w, st_h = w * 4 + 16, h * 4 + 16
        stage_x = x0 + (cell_w - st_w) // 2
        stage_y = y0 + 18 + (256 - st_h) // 2

        checker = Image.new("RGBA", (st_w, st_h), (48, 54, 68, 255))
        cd = ImageDraw.Draw(checker)
        tile_chk = 16
        for cy in range(0, st_h, tile_chk):
            for cx in range(0, st_w, tile_chk):
                if ((cx // tile_chk) + (cy // tile_chk)) % 2 == 1:
                    cd.rectangle(
                        [cx, cy, min(st_w - 1, cx + tile_chk - 1), min(st_h - 1, cy + tile_chk - 1)],
                        fill=(58, 65, 80, 255),
                    )
        # Subtle 16px-grid lines (64px at 4x) inside sprite bounds
        for gx in range(8, st_w - 7, 64):
            cd.line([(gx, 8), (gx, st_h - 9)], fill=(75, 84, 102, 255))
        for gy in range(8, st_h - 7, 64):
            cd.line([(8, gy), (st_w - 9, gy)], fill=(75, 84, 102, 255))
        cd.rectangle([0, 0, st_w - 1, st_h - 1], outline=(98, 108, 128, 255))

        sheet.alpha_composite(checker, (stage_x, stage_y))
        sheet.alpha_composite(im4, (stage_x + 8, stage_y + 8))

        # Bottom label + 1x actual-size inset box
        short_id = item["id"].replace("jp-j19-", "")
        draw.text(
            (x0 + 12, y0 + cell_h - 46),
            f"{idx + 1}. {short_id}",
            fill=(235, 240, 248, 255),
        )
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{item['w']}x{item['h']} ({w}x{h}px) | Class {item['formClass']}",
            fill=(156, 168, 188, 255),
        )

        in_w, in_h = w + 8, h + 8
        in_x = x0 + cell_w - in_w - 14
        in_y = y0 + cell_h - in_h - 12
        draw.rectangle(
            [in_x, in_y, in_x + in_w - 1, in_y + in_h - 1],
            fill=(48, 54, 68, 255),
            outline=(110, 122, 144, 255),
        )
        sheet.alpha_composite(im, (in_x + 4, in_y + 4))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch = cat["batches"]["j19_b06"]
    items = batch["items"]

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    for item in items:
        sid = item["id"]
        fn = GENERATORS[sid]
        cv = fn()
        exp_w, exp_h = item["w"] * 16, item["h"] * 16
        assert (cv.w, cv.h) == (exp_w, exp_h), f"{sid}: got {cv.w}x{cv.h}, expected {exp_w}x{exp_h}"
        out_path = PIECES_DIR / f"{sid}.png"
        cv.save(out_path)
        print(f"Generated {out_path.relative_to(REPO_ROOT)} ({cv.w}x{cv.h})")

    preview = build_preview_4x(items)
    print(f"Wrote QA preview: {preview.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
