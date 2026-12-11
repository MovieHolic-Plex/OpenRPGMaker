#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG02 batch hg02_b03.

World: hunter_gate
Category: hg02_gate_control_urban_raid / Batch: hg02_b03
Title: 던전 브레이크 파괴된 도심 거리 (10)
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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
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


def draw_crystal(c: Canvas, cx: int, cy: int, w: int, h: int, tilt: int = 0) -> None:
    """Draw a 3/4 faceted glowing blue-cyan dungeon crystal."""
    pts = [
        (cx + tilt, cy - h),
        (cx + w, cy - h // 3),
        (cx + w - 1, cy),
        (cx - w + 1, cy),
        (cx - w, cy - h // 3),
    ]
    c.poly(pts, R["blue"][3])
    # Left lit facet
    c.poly([(cx + tilt, cy - h), (cx, cy - h // 4), (cx - w + 1, cy), (cx - w, cy - h // 3)], R["glass"][5])
    # Specular ridge
    c.line(cx + tilt, cy - h, cx - 1, cy - 1, R["glass"][6])
    c.px(cx + tilt, cy - h + 1, R["white"][6])
    # Right shadow facet
    c.poly([(cx + tilt, cy - h), (cx + w, cy - h // 3), (cx + w - 1, cy), (cx, cy - h // 4)], R["blue"][2])


# 1. hg-w02-brk-tax (4x3 = 64x48, A): Overturned orange-and-silver city taxi
def make_brk_tax() -> Canvas:
    c = Canvas(4, 3)
    ink = R["ink"][0]
    # Ground contact shadow & scattered shattered glass
    c.ellipse(32, 36, 27, 9, R["asphalt"][0])
    for gx, gy, gc in [
        (7, 38, R["glass"][5]), (9, 41, R["glass"][6]), (14, 43, R["glass"][4]),
        (49, 42, R["glass"][5]), (54, 39, R["glass"][6]), (57, 35, R["glass"][4]),
        (24, 44, R["glass"][5]), (39, 44, R["orange"][4]),
    ]:
        c.px(gx, gy, gc)

    # Toppled taxi sign cap on asphalt (bottom-left)
    c.rect(8, 39, 14, 42, R["orange"][4])
    c.hline(9, 13, 39, R["orange"][5])
    c.frame(7, 38, 15, 43, ink)

    # Crumpled roof resting on ground (lower front silhouette)
    c.rect(14, 31, 50, 38, R["steel"][2])
    c.hline(16, 48, 37, R["steel"][1])
    # Crushed pillars & shattered window openings (upside down)
    c.rect(18, 28, 46, 35, R["glass"][1])
    for wx in (20, 29, 38):
        c.rect(wx, 29, wx + 6, 34, R["glass"][0])
        c.px(wx + 1, 30, R["glass"][5])
        c.px(wx + 4, 33, R["glass"][4])
    # Pillars
    for px_x in (18, 27, 36, 45):
        c.vline(px_x, 27, 35, R["orange"][3])
        c.vline(px_x + 1, 27, 35, R["orange"][2])

    # Main overturned body (front elevation = inverted doors & fenders)
    # Silver lower trim strip (now upper edge of door panel)
    c.rect(9, 18, 55, 22, R["steel"][5])
    c.hline(10, 54, 18, R["steel"][6])
    # Orange Seoul taxi body doors & quarter panels
    c.rect(8, 22, 56, 29, R["orange"][3])
    c.hline(9, 55, 22, R["orange"][4])
    c.hline(9, 55, 23, R["orange"][4])
    c.hline(10, 54, 28, R["orange"][2])
    c.hline(11, 53, 29, R["orange"][1])
    # Door seams, dented crease & inverted handles
    c.vline(26, 19, 29, R["ink"][1])
    c.vline(38, 19, 29, R["ink"][1])
    c.line(29, 22, 34, 27, R["orange"][1])
    c.line(30, 22, 35, 27, R["orange"][5])
    c.rect(22, 24, 24, 25, R["kuro"][2])
    c.rect(40, 24, 42, 25, R["kuro"][2])
    # Headlight (left) and taillight (right) cracked
    c.rect(8, 21, 10, 25, R["glass"][6])
    c.px(9, 23, R["orange"][5])
    c.rect(54, 21, 56, 25, R["red"][3])
    c.px(55, 22, R["red"][4])

    # Visible TOP plane = upturned dark undercarriage chassis!
    c.poly([(11, 18), (16, 11), (49, 11), (54, 18)], R["kuro"][2])
    c.hline(16, 48, 11, R["steel"][4])
    c.rect(16, 13, 48, 16, R["kuro"][1])
    # Exhaust pipe, muffler & driveshaft details on undercarriage
    c.hline(15, 49, 14, R["steel"][3])
    c.rect(41, 13, 46, 15, R["steel"][4])
    c.hline(18, 45, 16, R["kuro"][3])
    for rx in (20, 28, 36, 44):
        c.vline(rx, 12, 17, R["kuro"][3])

    # Upturned wheels (back pair & front pair sticking up in 3/4)
    # Rear-plane wheels (top)
    for wx in (17, 43):
        c.rect(wx, 7, wx + 7, 11, R["kuro"][1])
        c.hline(wx + 1, wx + 6, 7, R["kuro"][3])
        c.rect(wx + 2, 8, wx + 5, 10, R["steel"][4])
    # Fore-plane upturned wheels (overlapping front-top edge)
    for wx in (14, 41):
        c.rect(wx, 14, wx + 8, 21, R["kuro"][1])
        c.hline(wx + 1, wx + 7, 14, R["kuro"][3])
        c.vline(wx + 1, 15, 19, R["kuro"][2])
        c.rect(wx + 2, 16, wx + 6, 19, R["steel"][4])
        c.px(wx + 3, 17, R["steel"][6])
        c.frame(wx, 14, wx + 8, 21, ink)

    c.auto_outline(ink)
    return c


# 2. hg-w02-brk-sgn (3x3 = 48x48, A): Fallen cracked storefront neon sign
def make_brk_sgn() -> Canvas:
    c = Canvas(3, 3)
    ink = R["ink"][0]
    c.rect(5, 36, 43, 41, R["asphalt"][0])

    # Concrete rubble chunks around fallen sign
    for rx, ry, rw, rh in [(4, 33, 7, 6), (37, 34, 7, 6), (9, 39, 6, 4), (31, 39, 5, 4)]:
        c.rect(rx, ry, rx + rw, ry + rh, R["concrete"][2])
        c.hline(rx, rx + rw - 1, ry, R["concrete"][4])
        c.vline(rx, ry, ry + rh - 1, R["concrete"][3])

    # Trailing severed power cable on left
    c.line(3, 27, 8, 24, R["kuro"][2])
    c.px(3, 28, R["orange"][5])
    c.px(2, 27, R["glass"][5])

    # 3/4 angled fallen lightbox frame:
    # Top plane (tilted convenience-store sign face)
    c.rect(7, 13, 40, 27, R["steel"][4])
    c.hline(7, 40, 13, R["steel"][6])
    c.vline(7, 13, 27, R["steel"][5])
    # Inner acrylic sign face (24H convenience store stripes: blue, teal, orange, white)
    c.rect(9, 15, 38, 25, R["white"][4])
    c.rect(9, 15, 38, 17, R["blue"][3])
    c.hline(9, 38, 15, R["blue"][4])
    c.hline(9, 38, 18, R["teal"][3])
    c.hline(9, 38, 24, R["orange"][4])
    # Dim glowing neon glyph blocks ("24" + bars)
    c.rect(11, 19, 14, 22, R["glass"][5])
    c.px(12, 20, R["white"][6])
    c.rect(16, 19, 19, 22, R["glass"][5])
    c.rect(29, 19, 35, 22, R["blue"][4])
    c.hline(30, 34, 20, R["glass"][6])

    # Shattered dark cavity in center exposing flickering neon tubes
    c.poly([(19, 15), (27, 15), (29, 25), (21, 25)], R["kuro"][1])
    c.line(21, 17, 26, 17, R["glass"][5])
    c.line(22, 21, 27, 21, R["teal"][4])
    c.px(24, 17, R["white"][6])
    # Jagged crack lines across acrylic
    c.line(19, 15, 16, 23, R["ink"][1])
    c.line(28, 16, 32, 24, R["ink"][1])

    # Front elevation of steel sign casing
    c.rect(7, 28, 40, 35, R["steel"][2])
    c.hline(7, 40, 28, R["steel"][3])
    c.hline(7, 40, 35, R["steel"][1])
    # Bent mounting brackets on top-back & front
    for bx in (11, 34):
        c.rect(bx, 9, bx + 3, 13, R["steel"][3])
        c.vline(bx, 9, 13, R["steel"][5])
        c.px(bx + 1, 10, R["kuro"][1])
    for vx in range(12, 37, 6):
        c.rect(vx, 30, vx + 2, 33, R["steel"][1])

    c.auto_outline(ink)
    return c


# 3. hg-w02-brk-lmp (2x4 = 32x64, A): Bent streetlamp pierced by glowing blue crystal
def make_brk_lmp() -> Canvas:
    c = Canvas(2, 4)
    ink = R["ink"][0]
    # Ground shadow & cracked concrete plinth
    c.ellipse(15, 58, 11, 4, R["asphalt"][0])
    c.rect(9, 51, 21, 58, R["concrete"][2])
    c.rect(10, 49, 20, 52, R["concrete"][4])
    c.hline(10, 20, 49, R["concrete"][5])
    c.line(13, 51, 16, 57, R["glass"][5])  # mana crack in base

    # Lower vertical steel pole
    c.rect(13, 30, 16, 49, R["steel"][3])
    c.vline(13, 30, 49, R["steel"][5])
    c.vline(16, 30, 49, R["steel"][1])

    # Bent upper pole tilting right & forward
    for i in range(20):
        px_x = 14 + (i * 5) // 19
        py_y = 30 - i
        c.rect(px_x, py_y, px_x + 2, py_y, R["steel"][3])
        c.px(px_x, py_y, R["steel"][5])
        c.px(px_x + 2, py_y, R["steel"][1])

    # Curved mast arm & dangling cracked LED cobra-head lamp at top
    c.line(19, 11, 25, 8, R["steel"][4])
    c.line(19, 12, 25, 9, R["steel"][2])
    # Lamp head (tilted down)
    c.rect(22, 8, 28, 12, R["steel"][4])
    c.hline(22, 28, 8, R["steel"][6])
    c.rect(23, 12, 27, 14, R["glass"][5])
    c.px(24, 13, R["white"][6])
    # Dangling wire
    c.line(25, 14, 24, 18, R["kuro"][2])

    # Piercing dungeon crystal clusters (mid-shaft & base!)
    draw_crystal(c, 11, 54, 4, 10, tilt=-2)
    draw_crystal(c, 20, 55, 4, 9, tilt=2)
    # Main big crystal erupting through bent joint at y=28..36
    draw_crystal(c, 18, 36, 5, 13, tilt=4)
    draw_crystal(c, 11, 35, 4, 10, tilt=-3)
    draw_crystal(c, 15, 32, 3, 8, tilt=0)

    c.auto_outline(ink)
    return c


# 4. hg-w02-brk-bus (4x3 = 64x48, A): Shattered glass-and-steel city bus shelter
def make_brk_bus() -> Canvas:
    c = Canvas(4, 3)
    ink = R["ink"][0]
    # Sidewalk base platform
    c.rect(4, 34, 59, 43, R["pavement"][2])
    c.rect(5, 31, 58, 36, R["pavement"][4])
    c.hline(5, 58, 31, R["pavement"][5])
    c.hline(4, 59, 43, R["pavement"][1])

    # Back shattered glass walls (3 bays: x=8..21, 22..35, 36..48)
    for bx in (8, 22, 36):
        c.rect(bx, 14, bx + 12, 33, R["glass"][1])
        # Remaining jagged glass shards at corners
        c.poly([(bx + 1, 15), (bx + 6, 15), (bx + 3, 22), (bx + 1, 25)], R["glass"][4])
        c.line(bx + 3, 16, bx + 5, 20, R["glass"][6])
        c.poly([(bx + 8, 32), (bx + 11, 24), (bx + 11, 32)], R["glass"][3])
        c.line(bx + 8, 31, bx + 10, 26, R["glass"][5])

    # Dented steel waiting bench inside shelter
    c.rect(12, 29, 42, 31, R["steel"][4])
    c.hline(12, 42, 29, R["steel"][6])
    for lx in (15, 27, 39):
        c.rect(lx, 32, lx + 1, 35, R["steel"][2])

    # Steel vertical support posts
    for px_x in (7, 21, 35, 48):
        c.rect(px_x, 12, px_x + 1, 36, R["steel"][3])
        c.vline(px_x, 12, 36, R["steel"][5])

    # 3/4 Shelter Canopy Roof (distinct visible top face + front fascia)
    c.poly([(5, 13), (10, 6), (51, 6), (49, 13)], R["steel"][4])
    c.hline(10, 51, 6, R["steel"][6])
    # Translucent dark blue roof skylight panels (one cracked open)
    for rx in (11, 24, 37):
        c.rect(rx, 8, rx + 9, 11, R["glass"][2])
        c.hline(rx, rx + 9, 8, R["glass"][4])
    c.rect(26, 8, 30, 11, R["kuro"][1])  # hole in middle panel
    # Front roof fascia beam (Seoul blue accent strip, dented in middle)
    c.rect(5, 12, 49, 15, R["navy"][2])
    c.hline(5, 49, 12, R["blue"][4])
    c.rect(25, 13, 30, 16, R["steel"][2])  # dent

    # Cracked BIS Route Display Kiosk on right (x=51..58)
    c.rect(51, 11, 58, 37, R["steel"][2])
    c.rect(51, 9, 58, 12, R["steel"][5])
    c.rect(52, 14, 57, 25, R["kuro"][0])
    # Flickering route lines & crack
    c.hline(53, 56, 16, R["orange"][5])
    c.hline(53, 55, 19, R["glass"][5])
    c.px(56, 22, R["red"][4])
    c.line(52, 15, 57, 23, R["glass"][4])

    # Scattered broken glass pixels on platform
    for gx, gy in [(11, 37), (18, 39), (26, 36), (31, 40), (44, 38), (47, 41)]:
        c.px(gx, gy, R["glass"][6])
        c.px(gx + 1, gy, R["glass"][4])

    c.auto_outline(ink)
    return c


# 5. hg-w02-brk-sct (3x2 = 48x32, B): Toppled urban delivery scooter with spilled box
def make_brk_sct() -> Canvas:
    c = Canvas(3, 2)
    ink = R["ink"][0]
    c.ellipse(23, 22, 19, 6, R["asphalt"][0])

    # Front & rear toppled wheels lying flat in 3/4
    c.ellipse(9, 19, 5, 3, R["kuro"][1])
    c.ellipse(9, 18, 3, 2, R["steel"][4])
    c.ellipse(27, 21, 5, 3, R["kuro"][1])
    c.ellipse(27, 20, 3, 2, R["steel"][4])

    # Toppled scooter body (teal-blue & white delivery scooter lying on side)
    # Front fairing & fork (left)
    c.poly([(7, 15), (13, 10), (18, 13), (13, 19)], R["blue"][4])
    c.line(8, 14, 13, 10, R["white"][5])
    # Handlebars bent at top-left
    c.line(12, 7, 15, 13, R["steel"][4])
    c.rect(10, 6, 13, 7, R["kuro"][2])
    c.px(9, 9, R["glass"][5])  # broken mirror

    # Step-through floorboard & seat (center)
    c.rect(15, 14, 24, 19, R["kuro"][2])
    c.hline(15, 23, 14, R["kuro"][4])
    # Rear body cowl
    c.poly([(21, 13), (30, 13), (31, 19), (22, 20)], R["white"][4])
    c.hline(22, 29, 13, R["white"][6])
    c.hline(22, 30, 17, R["blue"][3])
    # Side-facing padded seat
    c.rect(20, 10, 28, 13, R["kuro"][1])
    c.hline(20, 28, 10, R["kuro"][3])

    # Popped-open insulated delivery box on right (x=31..41)
    c.rect(31, 11, 40, 20, R["blue"][3])
    c.rect(31, 9, 40, 12, R["blue"][5])  # top plane of box
    c.hline(32, 39, 9, R["white"][5])
    # Open dark interior & lid swung right
    c.rect(37, 12, 40, 19, R["kuro"][0])
    c.poly([(40, 11), (44, 13), (44, 21), (40, 19)], R["blue"][4])

    # Spilled cardboard delivery parcels on ground
    c.rect(35, 21, 40, 25, R["cha"][5])
    c.hline(35, 40, 21, R["cha"][7])
    c.px(37, 22, R["white"][5])
    c.rect(41, 23, 45, 26, R["cha"][6])
    c.hline(41, 45, 23, R["cha"][7])

    c.auto_outline(ink)
    return c


# 6. hg-w02-brk-trf (3x3 = 48x48, A): Snapped modern traffic signal pole
def make_brk_trf() -> Canvas:
    c = Canvas(3, 3)
    ink = R["ink"][0]
    # Ground shadows
    c.ellipse(12, 39, 8, 4, R["asphalt"][0])
    c.ellipse(31, 36, 13, 6, R["asphalt"][0])

    # Left: bolted steel stump snapped jaggedly at y=22
    c.rect(7, 36, 16, 40, R["concrete"][3])
    c.hline(7, 16, 36, R["concrete"][5])
    c.rect(10, 22, 13, 36, R["steel"][3])
    c.vline(10, 22, 36, R["steel"][5])
    c.vline(13, 23, 36, R["steel"][1])
    # Jagged break top
    c.px(10, 21, R["steel"][5])
    c.px(12, 20, R["steel"][4])

    # Snapped wires bridging stump to fallen mast
    c.line(13, 23, 19, 28, R["kuro"][2])
    c.line(12, 25, 18, 31, R["navy"][2])

    # Fallen horizontal/diagonal signal mast & blue street sign plate
    c.line(17, 27, 39, 17, R["steel"][5])
    c.line(17, 28, 39, 18, R["steel"][3])
    c.line(17, 29, 39, 19, R["steel"][1])
    # Bent blue Korean-style road sign plate attached near top-right
    c.poly([(24, 14), (36, 10), (37, 16), (25, 20)], R["blue"][3])
    c.line(25, 14, 35, 10, R["white"][5])
    c.line(27, 16, 34, 13, R["white"][6])

    # 3-Lens Traffic Signal Head resting in foreground (x=21..42, y=27..39)
    # Top plane of black signal housing
    c.rect(21, 27, 42, 31, R["kuro"][3])
    c.hline(21, 42, 27, R["kuro"][4])
    # Front elevation with 3 hooded lenses
    c.rect(21, 31, 42, 39, R["kuro"][1])
    # Left lens: cracked dark red
    c.ellipse(25, 35, 2.5, 2.5, R["red"][1])
    c.px(24, 34, R["red"][3])
    # Center lens: FLASHING AMBER!
    c.ellipse(32, 35, 2.5, 2.5, R["orange"][4])
    c.rect(31, 34, 33, 36, R["orange"][5])
    c.px(32, 34, R["white"][6])
    # Right lens: shattered dark green
    c.ellipse(38, 35, 2.5, 2.5, R["green"][1])
    c.px(37, 34, R["glass"][4])
    # Visor hoods above lenses
    for vx in (23, 30, 36):
        c.hline(vx, vx + 4, 32, R["kuro"][4])

    c.auto_outline(ink)
    return c


# 7. hg-w02-brk-nws (3x3 = 48x48, A): Damaged sidewalk kiosk with bent shutter
def make_brk_nws() -> Canvas:
    c = Canvas(3, 3)
    ink = R["ink"][0]
    c.rect(5, 38, 43, 42, R["asphalt"][0])

    # 3/4 Kiosk Roof (visible corrugated top plane y=6..15)
    c.poly([(6, 15), (10, 7), (40, 7), (42, 15)], R["steel"][4])
    c.hline(10, 40, 7, R["steel"][6])
    for gx in range(11, 39, 4):
        c.line(gx, 8, gx - 2, 14, R["steel"][3])
    # Dented broken roof sign header
    c.rect(12, 9, 31, 13, R["navy"][2])
    c.hline(12, 31, 9, R["blue"][4])
    c.hline(14, 24, 11, R["white"][5])
    c.rect(27, 10, 30, 12, R["orange"][4])

    # Kiosk body walls (x=7..41, y=15..38)
    c.rect(7, 15, 41, 38, R["steel"][3])
    c.vline(7, 15, 38, R["steel"][5])
    c.vline(41, 15, 38, R["steel"][1])
    # Lower teal-navy apron below counter
    c.rect(8, 29, 40, 37, R["navy"][2])
    c.hline(8, 40, 28, R["steel"][5])  # counter ledge!
    c.hline(8, 40, 29, R["steel"][2])

    # Service window opening (x=11..37, y=17..27)
    c.rect(11, 17, 37, 27, R["kuro"][0])
    # Shelves dimly visible inside
    c.hline(12, 36, 23, R["steel"][2])
    c.rect(14, 20, 17, 22, R["red"][3])
    c.rect(20, 20, 23, 22, R["blue"][4])
    c.rect(31, 24, 34, 27, R["orange"][3])

    # Bent jammed rolling shutter hanging diagonally across upper window
    for sy in range(17, 24):
        end_x = min(37, 24 + (sy - 17) * 2)
        col = R["steel"][4] if sy % 2 == 0 else R["steel"][2]
        c.hline(11, end_x, sy, col)
    c.line(11, 23, 36, 20, R["steel"][5])

    # Scattered newspapers & flyers on ground in front
    for px_x, py_y in [(9, 40), (16, 42), (25, 39), (33, 41), (38, 39)]:
        c.rect(px_x, py_y, px_x + 4, py_y + 2, R["white"][5])
        c.px(px_x + 1, py_y + 1, R["steel"][3])

    c.auto_outline(ink)
    return c


# 8. hg-w02-brk-hyd (2x2 = 32x32, C): Cracked red city fire hydrant + water splash
def make_brk_hyd() -> Canvas:
    c = Canvas(2, 2)
    ink = R["ink"][0]

    # Churning water puddle & white foam ring on ground (binary alpha!)
    c.ellipse(16, 24, 12, 5, R["glass"][3])
    c.ellipse(16, 24, 9, 3.5, R["glass"][4])
    for fx, fy in [(6, 24), (9, 27), (15, 28), (22, 27), (26, 24), (11, 21), (21, 21)]:
        c.px(fx, fy, R["glass"][6])
    for fx, fy in [(8, 25), (17, 27), (24, 25)]:
        c.px(fx, fy, R["white"][6])

    # Hydrant base flange
    c.rect(11, 21, 20, 24, R["red"][1])
    c.hline(11, 20, 21, R["red"][3])
    # Main cylindrical barrel (cracked on right side)
    c.rect(12, 11, 19, 21, R["red"][2])
    c.vline(13, 11, 21, R["red"][4])
    c.vline(14, 11, 21, R["red"][3])
    c.vline(19, 11, 21, R["red"][0])

    # Side outlet nozzle caps (silver)
    c.rect(9, 14, 11, 17, R["steel"][4])
    c.px(9, 14, R["steel"][6])
    # Right side cracked open nozzle!
    c.rect(20, 14, 21, 17, R["steel"][2])

    # Dome bonnet & top pentagon nut (3/4 top visible)
    c.rect(12, 8, 19, 11, R["red"][3])
    c.hline(13, 18, 7, R["red"][4])
    c.rect(14, 5, 17, 7, R["steel"][5])
    c.hline(14, 17, 5, R["white"][6])

    # Pressurized water jet & spray droplets bursting right & up-left!
    c.line(21, 15, 28, 11, R["glass"][6])
    c.line(21, 16, 29, 15, R["white"][6])
    c.line(21, 17, 27, 20, R["glass"][5])
    c.line(12, 13, 6, 10, R["glass"][5])
    for sx, sy in [(29, 9), (26, 8), (30, 14), (5, 12), (7, 16), (25, 18)]:
        c.px(sx, sy, R["white"][6])

    c.auto_outline(ink)
    return c


# 9. hg-w02-brk-rbl (3x2 = 48x32, C): Heap of broken sidewalk slabs + cyan mana glow
def make_brk_rbl() -> Canvas:
    c = Canvas(3, 2)
    ink = R["ink"][0]
    c.ellipse(24, 22, 19, 6, R["asphalt"][0])

    # Glowing cyan mana crevice base underneath slabs
    c.ellipse(24, 21, 14, 4, R["blue"][3])
    c.ellipse(24, 21, 10, 2.5, R["glass"][5])

    # Protruding bent steel rebar rods
    c.line(8, 15, 14, 17, R["steel"][3])
    c.line(34, 12, 41, 10, R["steel"][4])
    c.line(24, 10, 27, 6, R["steel"][4])

    # Back tilted concrete slab
    c.poly([(13, 16), (22, 8), (35, 11), (28, 19)], R["concrete"][4])
    c.poly([(13, 16), (28, 19), (28, 23), (13, 20)], R["concrete"][1])
    c.line(14, 15, 22, 8, R["concrete"][5])

    # Left broken paver slab (3/4 top + front thickness)
    c.poly([(6, 19), (14, 15), (22, 18), (15, 22)], R["pavement"][4])
    c.poly([(6, 19), (15, 22), (15, 25), (6, 22)], R["pavement"][2])
    c.poly([(15, 22), (22, 18), (22, 21), (15, 25)], R["pavement"][1])

    # Right overlapping concrete block
    c.poly([(25, 17), (34, 13), (42, 17), (33, 21)], R["concrete"][5])
    c.poly([(25, 17), (33, 21), (33, 25), (25, 21)], R["concrete"][2])
    c.poly([(33, 21), (42, 17), (42, 21), (33, 25)], R["concrete"][1])

    # Glowing cyan mana seams visible between slabs
    for mx, my in [(18, 21), (19, 20), (20, 20), (23, 19), (24, 20), (24, 22), (25, 23), (16, 18)]:
        c.px(mx, my, R["glass"][6])
    c.px(23, 20, R["white"][6])
    c.px(19, 21, R["white"][6])

    c.auto_outline(ink)
    return c


# 10. hg-w02-brk-fis (4x2 = 64x32, D, decal=True): Cracked asphalt glowing cyan decal
def make_brk_fis() -> Canvas:
    c = Canvas(4, 2)
    # Walkable flat asphalt fracture patch — NO vertical wall, NO drop shadow!
    pts = [
        (5, 15), (12, 8), (26, 6), (42, 7), (56, 10),
        (60, 16), (54, 24), (39, 26), (21, 25), (9, 22),
    ]
    c.poly(pts, R["asphalt"][2])
    # Subtle flat asphalt aggregate texture
    for y in range(6, 27):
        for x in range(5, 61):
            if c.buf[y, x, 3] == 255:
                if (x * 7 + y * 13) % 11 == 0:
                    c.px(x, y, R["asphalt"][3])
                elif (x * 5 + y * 17) % 13 == 0:
                    c.px(x, y, R["asphalt"][1])

    # Outer dark fracture rim -> blue mana -> cyan core -> white nodes
    spine = [(9, 16), (18, 14), (28, 17), (38, 13), (48, 16), (56, 15)]
    branches = [
        [(18, 14), (22, 9), (27, 8)],
        [(28, 17), (24, 22), (19, 23)],
        [(38, 13), (42, 9)],
        [(38, 13), (41, 20), (46, 22)],
    ]
    # Pass 1: deep sapphire halo
    for path in [spine] + branches:
        for i in range(len(path) - 1):
            x0, y0 = path[i]
            x1, y1 = path[i + 1]
            c.line(x0, y0 - 1, x1, y1 - 1, R["blue"][2])
            c.line(x0, y0 + 1, x1, y1 + 1, R["blue"][1])
    # Pass 2: bright cyan fissure core
    for path in [spine] + branches:
        for i in range(len(path) - 1):
            c.line(path[i][0], path[i][1], path[i + 1][0], path[i + 1][1], R["glass"][5])
    # Pass 3: intense mana nexus highlights along main spine
    for nx, ny in [(18, 14), (28, 17), (38, 13), (48, 16)]:
        c.px(nx, ny, R["white"][6])
        c.px(nx + 1, ny, R["glass"][6])
        c.px(nx - 1, ny, R["glass"][6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w02-brk-tax", 4, 3, "formClass A", make_brk_tax),
    ("hg-w02-brk-sgn", 3, 3, "formClass A", make_brk_sgn),
    ("hg-w02-brk-lmp", 2, 4, "formClass A", make_brk_lmp),
    ("hg-w02-brk-bus", 4, 3, "formClass A", make_brk_bus),
    ("hg-w02-brk-sct", 3, 2, "formClass B", make_brk_sct),
    ("hg-w02-brk-trf", 3, 3, "formClass A", make_brk_trf),
    ("hg-w02-brk-nws", 3, 3, "formClass A", make_brk_nws),
    ("hg-w02-brk-hyd", 2, 2, "formClass C", make_brk_hyd),
    ("hg-w02-brk-rbl", 3, 2, "formClass C", make_brk_rbl),
    ("hg-w02-brk-fis", 4, 2, "formClass D (decal)", make_brk_fis),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 320, 330
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG02 Gate Control & Urban Raid - Batch hg02_b03 Dungeon-Break Street Ruins (4x QA + 1x | hunter-gate.json)",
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
