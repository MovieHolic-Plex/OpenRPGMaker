#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC01 batch mc01_b01.

Slug: mc01_academic_labs_studios / Batch: mc01_b01
Title: 대형 계단 강의실 교탁·칠판·학생 책상·프로젝터 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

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
# 1. mc-w01-lec-pod (3x2 = 48x32, Class B)
# Modern oak and brushed-steel university lecture podium with gooseneck
# microphone, recessed monitor, and side laptop shelf.
# ---------------------------------------------------------------------------
def make_lec_pod() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    st = R["steel"]
    ku = R["kuro"]
    wh = R["white"]
    gl = R["glass"]
    bl = R["blue"]
    nv = R["navy"]
    yl = R["yellow"]
    rd = R["red"]
    gn = R["green"]
    sh = R["asphalt"][0]

    # Heavy brushed-steel plinth base (x=6..34, y=27..28)
    c.rect(6, 27, 34, 28, st[2])
    c.hline(7, 33, 27, st[4])

    # Front elevation body: oak side columns + brushed-steel center front panel (y=15..26)
    c.rect(7, 15, 11, 26, cd[3])
    c.vline(7, 15, 26, cd[5])
    c.vline(11, 15, 26, wd[2])
    c.rect(29, 15, 33, 26, cd[2])
    c.vline(29, 15, 26, cd[4])
    c.vline(33, 15, 26, wd[1])

    # Brushed-steel front modesty panel (x=12..28, y=15..26)
    c.rect(12, 15, 28, 26, st[3])
    c.hline(12, 28, 15, st[1])  # under-lip eave shadow
    for sy in (17, 19, 21, 23, 25):
        c.hline(13, 27, sy, st[4])
    c.vline(14, 16, 26, st[5])
    c.vline(15, 16, 26, st[5])
    # University crest shield emblem in center of steel front
    c.rect(18, 18, 22, 22, nv[2])
    c.frame(18, 18, 22, 22, yl[3])
    c.px(20, 23, yl[3])
    c.px(19, 20, yl[4])
    c.px(20, 19, wh[6])
    c.px(21, 20, yl[3])

    # Fold-out right side laptop shelf (x=34..43, y=11..17) + steel support bracket
    c.line(34, 20, 41, 16, st[2])
    c.line(34, 19, 41, 15, st[4])
    c.rect(34, 11, 43, 15, cd[4])
    c.hline(34, 43, 11, cd[6])
    c.hline(34, 43, 15, wd[3])
    c.hline(34, 43, 16, wd[1])
    # Silver notebook laptop sitting on side shelf (x=35..42, y=7..14)
    c.rect(36, 11, 42, 13, st[5])  # keyboard deck
    c.hline(37, 41, 12, ku[3])
    c.poly([(36, 11), (42, 11), (43, 7), (37, 7)], ku[2])  # angled screen lid

    # Main 3/4 Slanted Oak Podium Top Deck (x=6..34, y=6..14)
    # Raised back privacy lip (y=5..6)
    c.rect(6, 5, 34, 6, cd[5])
    c.hline(6, 34, 5, cd[6])
    # Oak reading surface
    c.rect(6, 7, 34, 13, cd[4])
    c.vline(6, 6, 13, cd[5])
    c.vline(34, 6, 13, cd[2])
    # Subtle wood grain streaks on top deck
    c.hline(8, 14, 9, cd[3])
    c.hline(25, 32, 11, cd[3])
    # Front oak bullnose ledge (y=14)
    c.hline(6, 34, 14, cd[2])
    c.hline(7, 25, 13, cd[5])

    # Recessed touchscreen monitor inlaid into left-center of podium top (x=12..23, y=7..12)
    c.rect(12, 7, 23, 12, ku[1])
    c.frame(12, 7, 23, 12, st[2])
    c.rect(13, 8, 22, 11, nv[1])

    # AV touch button strip below monitor
    for bx in (14, 16, 18, 20):
        c.px(bx, 12, st[5])

    # Printed lecture notes & pen on right of podium top (x=25..31, y=8..12)
    c.rect(25, 8, 30, 12, wh[5])
    c.hline(25, 29, 8, wh[6])
    c.hline(26, 29, 9, st[4])
    c.hline(26, 28, 11, st[4])
    c.vline(32, 9, 12, bl[3])  # blue pen

    # Gooseneck microphone curving up from top-left mount (x=9..13, y=2..8)
    c.rect(8, 7, 10, 9, ku[2])
    c.px(9, 7, st[4])
    c.vline(9, 4, 6, ku[3])
    c.px(10, 3, ku[4])
    c.hline(11, 13, 3, ku[2])  # mic capsule + foam windscreen
    c.px(13, 4, ku[3])

    c.outline_silhouette(dw[0], 4, 1, 45, 30)
    c.shadow_under(7, 36, 29, 30, sh)

    # Glowing highlights drawn AFTER outline so dark contour never crushes glow
    # Podium recessed screen slide UI
    c.rect(14, 9, 17, 10, gl[5])
    c.px(14, 9, wh[6])
    c.hline(19, 21, 9, gn[4])
    c.hline(19, 21, 10, yl[4])
    # Laptop glowing screen on side shelf
    c.rect(38, 8, 41, 10, bl[4])
    c.px(38, 8, gl[6])
    # Microphone live red ring & AV power LED
    c.px(11, 3, rd[4])
    c.px(21, 12, gn[4])
    return c


# ---------------------------------------------------------------------------
# 2. mc-w01-lec-brd (4x2 = 64x32, Class B, hang=True)
# Wide classroom green chalkboard in aluminum frame with chalk tray,
# colored chalk sticks, and sliding rail.
# ---------------------------------------------------------------------------
def make_lec_brd() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    st = R["steel"]
    cw = R["coolwhite"]
    md = R["midori"]
    gn = R["green"]
    wh = R["white"]
    yl = R["yellow"]
    pk = R["pink"]
    bl = R["blue"]
    cd = R["cedar"]
    ku = R["kuro"]

    # Upper aluminum sliding track & roller brackets (x=2..61, y=2..5)
    c.rect(2, 2, 61, 4, st[3])
    c.hline(2, 61, 2, cw[4])  # 3/4 top edge of sliding rail
    c.hline(2, 61, 4, st[1])
    for rx in (11, 28, 35, 51):
        c.rect(rx, 2, rx + 2, 5, st[5])
        c.px(rx + 1, 3, ku[1])

    # Outer brushed-aluminum board frame (x=2..61, y=5..26)
    c.rect(2, 5, 61, 26, st[4])
    c.hline(2, 61, 5, cw[5])  # top-left sunlit aluminum bevel
    c.vline(2, 5, 26, cw[4])
    c.vline(61, 5, 26, st[2])
    c.hline(3, 60, 6, st[2])

    # Left Fixed Slate-Green Chalkboard Leaf (x=4..31, y=7..25)
    c.rect(4, 7, 31, 25, md[2])
    c.hline(4, 31, 7, md[1])
    c.vline(4, 7, 25, md[1])
    # Chalk dust eraser smudges on left leaf
    c.rect(7, 10, 17, 16, md[3])
    c.rect(19, 14, 27, 21, md[3])
    c.hline(9, 14, 12, md[4])

    # Center aluminum sliding mullion overlapping slightly forward (x=31..33, y=6..25)
    c.rect(31, 6, 33, 25, st[5])
    c.vline(31, 6, 25, cw[4])
    c.vline(33, 6, 25, st[2])
    c.vline(34, 7, 25, md[0])  # cast drop shadow from front sliding leaf onto right leaf!

    # Right Sliding Slate-Green Chalkboard Leaf (x=35..59, y=7..25)
    c.rect(35, 7, 59, 25, md[2])
    c.hline(35, 59, 7, md[3])
    c.rect(39, 11, 52, 19, md[3])
    c.hline(41, 48, 14, md[4])

    # Crisp academic chalk diagrams & equations!
    # Left board: x-y coordinate axes + sine/parabola curve + integral formula
    c.vline(8, 9, 22, wh[4])
    c.hline(7, 22, 20, wh[4])
    # Yellow chalk curve
    for cx_p, cy_p in ((9, 19), (11, 16), (13, 13), (15, 12), (17, 14), (19, 17), (21, 15)):
        c.px(cx_p, cy_p, yl[4])
    # Dotted projection lines & equation lines
    c.px(15, 15, pk[4])
    c.px(15, 18, pk[4])
    c.hline(23, 28, 10, wh[5])
    c.hline(24, 29, 12, yl[4])
    c.hline(23, 27, 15, wh[4])
    c.hline(24, 29, 17, gn[5])

    # Right board: right-triangle geometry + bulleted theorem lines
    c.line(38, 21, 46, 21, wh[5])
    c.line(46, 21, 46, 11, wh[5])
    c.line(38, 21, 46, 11, pk[4])
    c.frame(44, 19, 46, 21, yl[4])  # right-angle square symbol
    c.hline(49, 56, 10, yl[5])
    c.hline(49, 57, 13, wh[5])
    c.hline(49, 55, 15, wh[4])
    c.hline(49, 57, 18, bl[5])
    c.hline(49, 54, 20, wh[4])

    # Projecting 3/4 Aluminum Chalk Tray along bottom (x=2..61, y=26..28)
    c.hline(2, 61, 26, cw[5])  # visible top shelf of chalk ledge
    c.hline(2, 61, 27, st[4])
    c.hline(2, 61, 28, st[2])

    # Colored chalk sticks & wooden felt eraser resting in tray
    c.hline(10, 12, 25, wh[6])  # white chalk
    c.hline(15, 17, 25, yl[4])  # yellow chalk
    c.hline(19, 20, 25, pk[4])  # pink chalk
    c.hline(48, 50, 25, bl[4])  # blue chalk
    # Classic chalkboard eraser (wooden handle + dark felt base) at x=38..43
    c.rect(38, 24, 43, 24, cd[4])
    c.rect(38, 25, 43, 25, ku[2])

    # Wall-mounted object (hang=True): material-matched steel outline, ZERO ground cast shadow
    c.outline_silhouette(st[0], 1, 1, 62, 29)
    return c


# ---------------------------------------------------------------------------
# 3. mc-w01-lec-dsk (3x2 = 48x32, Class B)
# Two-seat tiered university lecture desk with light birch top, steel frame,
# and folded notebooks.
# ---------------------------------------------------------------------------
def make_lec_dsk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    st = R["steel"]
    ib = R["ibushi"]
    wh = R["white"]
    bl = R["blue"]
    rd = R["red"]
    yl = R["yellow"]
    gl = R["glass"]
    sh = R["asphalt"][0]

    # Rear recessed leg feet for 3/4 depth
    c.rect(8, 22, 9, 25, st[1])
    c.rect(38, 22, 39, 25, st[1])

    # Perforated steel modesty front baffle panel (x=7..40, y=17..23)
    c.rect(7, 17, 40, 23, ib[3])
    c.hline(7, 40, 17, st[1])  # eave shadow under birch lip
    c.hline(7, 40, 23, st[2])
    # Modesty panel ventilation slots
    for vx in range(11, 38, 4):
        c.hline(vx, vx + 1, 19, st[1])
        c.hline(vx, vx + 1, 21, st[1])

    # Under-desk wire book shelf peek (y=24)
    for wx in range(10, 39, 3):
        c.px(wx, 24, st[4])

    # Heavy tubular steel T-legs on left and right (x=5..7 & x=40..42, y=16..28)
    for lx in (5, 40):
        c.rect(lx, 16, lx + 2, 28, st[3])
        c.vline(lx, 16, 27, st[5])
        c.vline(lx + 2, 16, 27, st[1])
        # T-foot floor glide
        c.rect(lx - 1, 27, lx + 3, 28, st[2])
        c.hline(lx - 1, lx + 2, 27, st[5])

    # Wide 3/4 Light-Birch Tabletop (x=3..44, y=6..15 -> 9px top plane + 2px front lip)
    c.rect(3, 6, 44, 14, cr[5])
    c.hline(3, 44, 6, cr[6])  # top-left sunlit edge
    c.vline(3, 6, 14, cr[6])
    c.vline(44, 6, 14, cr[3])
    # Subtle warm birch wood grain lines
    c.hline(6, 20, 8, cr[4])
    c.hline(25, 41, 10, cr[4])
    c.hline(8, 35, 13, cr[4])
    # Center seat divider groove & pencil groove near back
    c.hline(6, 21, 7, cd[4])
    c.hline(26, 41, 7, cd[4])
    # Warm birch front bevel edge (y=15..16)
    c.hline(3, 44, 15, cd[4])
    c.hline(3, 44, 16, wd[3])

    # Student Seat 1 (Left, x=8..20): Open spiral-bound blue notebook + yellow pencil
    c.rect(8, 9, 13, 13, bl[3])   # blue cover folded back
    c.rect(13, 9, 18, 13, wh[6])  # crisp white ruled page
    c.vline(13, 9, 13, st[2])     # spiral wire spine
    c.hline(14, 17, 10, st[4])
    c.hline(14, 16, 12, st[4])
    c.hline(19, 21, 11, yl[4])    # yellow pencil

    # Student Seat 2 (Right, x=27..41): Closed crimson textbook + open notepad + water tumbler
    c.rect(27, 8, 33, 12, rd[2])
    c.hline(27, 33, 8, rd[4])
    c.hline(27, 33, 12, wh[5])    # book page fore-edge
    c.rect(34, 9, 39, 13, wh[5])  # folded syllabus sheet
    c.hline(35, 38, 10, bl[4])
    c.hline(35, 37, 12, st[4])
    # Stainless insulated tumbler cup at top-right corner
    c.rect(41, 7, 42, 11, gl[4])
    c.hline(41, 42, 7, wh[6])

    c.outline_silhouette(st[0], 2, 5, 45, 29)
    c.shadow_under(5, 44, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 4. mc-w01-lec-chr (2x2 = 32x32, Class B)
# Campus lecture chair with cushioned navy seat and flip-up wooden tablet
# writing arm.
# ---------------------------------------------------------------------------
def make_lec_chr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    nv = R["navy"]
    bl = R["blue"]
    cd = R["cedar"]
    wd = R["wood"]
    st = R["steel"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Rear steel legs (3/4 offset) + under-seat chrome wire book basket
    c.vline(9, 20, 26, st[2])
    c.vline(20, 20, 26, st[1])
    c.hline(9, 21, 24, st[4])
    c.hline(10, 20, 25, st[3])

    # Curved steel backrest uprights (x=8, x=20, y=5..17)
    c.vline(8, 6, 17, st[4])
    c.vline(20, 6, 17, st[2])

    # Cushioned navy ergonomic backrest (x=7..21, y=4..12)
    c.rect(7, 5, 21, 12, nv[2])
    c.hline(8, 20, 4, nv[4])  # 3/4 top edge of cushion
    c.rect(8, 6, 19, 10, nv[3])
    c.hline(9, 16, 6, bl[4])  # top-left fabric highlight
    c.hline(8, 20, 12, nv[1])

    # 3/4 Cushioned Navy Seat Pad (x=7..21, y=16..21)
    c.rect(7, 16, 21, 20, nv[2])
    c.rect(8, 16, 19, 19, nv[3])
    c.hline(8, 17, 16, bl[4])
    c.hline(7, 21, 21, nv[0])  # seat front thickness

    # Front tubular steel legs (x=7..8 & x=20..21, y=21..28)
    c.rect(7, 22, 8, 28, st[4])
    c.vline(8, 22, 28, st[2])
    c.rect(20, 22, 21, 28, st[3])
    c.vline(21, 22, 28, st[1])
    # Rubber floor glides
    c.hline(7, 8, 28, nv[0])
    c.hline(20, 21, 28, nv[0])

    # Right-side steel support tube rising to flip-up wooden tablet writing arm (x=16..26, y=12..18)
    c.vline(22, 16, 22, st[4])
    c.vline(23, 17, 22, st[2])
    # Kidney-shaped oak/birch writing tablet surface in 3/4 view (x=16..26, y=12..17)
    c.poly([(18, 12), (25, 12), (26, 16), (16, 16)], cd[5])
    c.hline(18, 25, 12, cd[6])
    c.hline(16, 26, 16, cd[3])
    c.hline(16, 26, 17, wd[2])  # tablet wooden front thickness
    # Small white index card resting on tablet arm
    c.rect(19, 13, 23, 15, wh[6])
    c.px(20, 14, bl[3])

    c.outline_silhouette(st[0], 5, 3, 28, 29)
    c.shadow_under(8, 24, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 5. mc-w01-lec-prj (2x2 = 32x32, Class B)
# Rolling steel audiovisual cart holding a digital projector, laptop,
# coiled HDMI cable, and power strip.
# ---------------------------------------------------------------------------
def make_lec_prj() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["steel"]
    ku = R["kuro"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    bl = R["blue"]
    og = R["orange"]
    rd = R["red"]
    gn = R["green"]
    sh = R["asphalt"][0]

    # Rear caster wheels
    for wx in (8, 22):
        c.rect(wx, 25, wx + 1, 27, ku[1])

    # Lower steel shelf (x=6..25, y=20..24)
    c.rect(6, 20, 25, 23, ku[3])
    c.hline(6, 25, 20, ku[4])
    c.hline(6, 25, 24, ku[1])
    # Surge protector power strip (white/orange) + speaker box on lower shelf
    c.rect(8, 20, 15, 22, wh[5])
    c.hline(8, 15, 22, og[3])
    c.rect(17, 18, 23, 22, ku[2])
    c.rect(18, 19, 22, 21, ku[4])

    # Four corner vertical steel posts (y=11..26) + push handle on left (x=3..5)
    for px_c in (6, 24):
        c.rect(px_c, 12, px_c + 1, 26, st[3])
        c.vline(px_c, 12, 26, st[5])
    c.hline(3, 5, 11, st[5])
    c.hline(3, 5, 14, st[3])
    c.vline(3, 11, 14, st[6])

    # Coiled blue/black HDMI cable loop hanging on right post hook (x=25..28, y=13..20)
    c.ellipse_ring(26.5, 17.0, 1.8, 3.0, bl[2], steps=24)
    c.vline(28, 15, 19, bl[4])

    # Upper 3/4 Steel AV Shelf Tray (x=5..26, y=9..13)
    c.rect(5, 9, 26, 12, ku[3])
    c.hline(5, 26, 9, st[5])
    c.vline(5, 9, 12, st[4])
    c.hline(5, 26, 13, ku[1])

    # Front caster wheels (y=26..28)
    for wx in (6, 24):
        c.rect(wx, 27, wx + 1, 28, ku[2])
        c.px(wx, 27, st[5])

    # Digital LCD Projector on left of top shelf (x=7..16, y=5..11)
    c.rect(7, 5, 16, 8, cw[5])   # projector top casing
    c.hline(7, 16, 5, wh[6])
    c.rect(7, 9, 16, 11, cw[3])  # projector front face
    c.hline(8, 11, 6, ku[3])     # top vent & focus ring
    # Recessed dark lens barrel on front-left
    c.rect(8, 8, 11, 11, ku[1])
    c.rect(9, 9, 10, 10, gl[3])

    # Presenter laptop on right of top shelf (x=18..25, y=4..11)
    c.rect(18, 9, 25, 11, st[4])
    c.poly([(18, 9), (25, 9), (25, 4), (18, 4)], ku[2])

    c.outline_silhouette(ku[0], 2, 3, 29, 29)
    c.shadow_under(6, 27, 29, 30, sh)

    # Glowing highlights AFTER outline
    c.px(9, 9, wh[6])            # bright projector lens glint
    c.px(10, 10, gl[6])
    c.px(14, 7, gn[4])           # projector status LED
    c.rect(19, 5, 24, 8, bl[4])  # glowing laptop presentation slide
    c.hline(20, 23, 6, wh[6])
    c.px(9, 21, rd[4])           # glowing power strip switch LED
    return c


# ---------------------------------------------------------------------------
# 6. mc-w01-lec-scr (3x3 = 48x48, Class B)
# Freestanding portable projection screen on tripod stand displaying a crisp
# academic bar chart.
# ---------------------------------------------------------------------------
def make_lec_scr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ku = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    tl = R["teal"]
    og = R["orange"]
    rd = R["red"]
    sh = R["asphalt"][0]

    # Folding black steel tripod base & center mast at bottom (y=35..45)
    c.rect(23, 35, 24, 44, ku[2])
    c.vline(23, 35, 43, st[4])
    # Left & right splayed tripod legs
    c.line(23, 39, 12, 45, ku[2])
    c.line(23, 38, 12, 44, st[4])
    c.line(24, 39, 35, 45, ku[1])
    c.line(24, 38, 35, 44, ku[3])
    # Rubber tripod feet
    c.rect(11, 44, 12, 45, ku[1])
    c.rect(35, 44, 36, 45, ku[1])
    c.rect(23, 44, 24, 45, ku[1])

    # Top mast hook peeking above screen (x=22..25, y=2..4)
    c.rect(23, 2, 24, 5, st[4])
    c.hline(22, 25, 2, st[5])

    # Upper steel pull-bar slat (x=6..41, y=4..5)
    c.rect(6, 4, 41, 5, ku[2])
    c.hline(6, 41, 4, st[5])

    # Lower octagonal steel roller housing tube (x=5..42, y=34..37)
    c.rect(5, 34, 42, 37, ku[2])
    c.hline(5, 42, 34, st[4])
    c.hline(5, 42, 35, ku[3])
    c.hline(5, 42, 37, ku[1])
    # Chrome endcaps & center locking collar
    c.rect(5, 34, 6, 37, st[5])
    c.rect(41, 34, 42, 37, st[3])
    c.rect(22, 34, 25, 38, st[4])

    # Projection Screen Canvas (x=7..40, y=6..33)
    # Black masking border around matte-white screen
    c.rect(7, 6, 40, 33, ku[1])
    c.rect(9, 8, 38, 31, wh[6])
    # Subtle top & right screen roll shading
    c.hline(9, 38, 8, cw[4])
    c.vline(38, 8, 31, cw[4])

    # Crisp Projected Academic Slide: Title header + 4-color Bar Chart + Legend!
    c.hline(12, 27, 10, ku[2])   # Slide headline
    c.hline(12, 21, 12, st[4])   # Subtitle

    # Chart axes (x=13..34, y=15..28)
    c.vline(13, 15, 28, st[3])
    c.hline(13, 35, 28, st[3])
    # Subtle horizontal gridlines
    for gy in (18, 21, 24):
        for gx in range(14, 35, 2):
            c.px(gx, gy, cw[3])

    # Four vibrant academic data bars with 3/4 shading
    # Bar 1: Blue (x=15..18, y=21..27)
    c.rect(15, 21, 18, 27, bl[3])
    c.vline(15, 21, 27, bl[4])
    # Bar 2: Teal (x=20..23, y=18..27)
    c.rect(20, 18, 23, 27, tl[3])
    c.vline(20, 18, 27, tl[4])
    # Bar 3: Orange (x=25..28, y=16..27)
    c.rect(25, 16, 28, 27, og[3])
    c.vline(25, 16, 27, og[4])
    # Bar 4: Crimson Red (x=30..33, y=20..27)
    c.rect(30, 20, 33, 27, rd[3])
    c.vline(30, 20, 27, rd[4])

    c.outline_silhouette(ku[0], 4, 1, 43, 46)
    c.shadow_under(11, 37, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 7. mc-w01-lec-cab (2x3 = 32x48, Class B)
# Tall light-gray steel classroom cabinet with open upper shelf holding
# stacked syllabi and binders.
# ---------------------------------------------------------------------------
def make_lec_cab() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ib = R["ibushi"]
    cw = R["coolwhite"]
    st = R["steel"]
    wh = R["white"]
    bl = R["blue"]
    rd = R["red"]
    gn = R["green"]
    yl = R["yellow"]
    nv = R["navy"]
    sh = R["asphalt"][0]

    # 3/4 Steel Cabinet Top Plane (x=4..27, y=3..8 -> 6px deep top slab)
    c.rect(4, 3, 27, 8, cw[4])
    c.hline(4, 27, 3, cw[5])
    c.vline(4, 3, 8, cw[5])
    c.rect(6, 4, 25, 7, ib[6])
    # Top cornice front edge (y=9)
    c.hline(4, 27, 9, ib[5])

    # Main Steel Cabinet Chassis (x=4..27, y=10..44)
    c.rect(4, 10, 27, 44, ib[5])
    c.vline(4, 10, 44, cw[4])   # sunlit left cheek
    c.vline(27, 10, 44, ib[3])  # shaded right cheek

    # Open Upper Bookcase Bay (x=6..25, y=11..25) divided into 2 shelves
    c.rect(6, 11, 25, 25, ib[1])
    c.hline(6, 25, 11, ib[0])   # deep top recess shadow
    c.hline(6, 25, 18, ib[5])   # middle steel shelf lip
    c.hline(6, 25, 19, ib[0])

    # Top open shelf (y=12..17): Standing colorful ring binders with white spine labels!
    binders = [
        (7, 8, bl[2], bl[4]),
        (9, 10, bl[3], bl[4]),
        (11, 12, rd[2], rd[4]),
        (13, 14, gn[2], gn[4]),
        (15, 16, nv[2], nv[4]),
        (17, 18, yl[2], yl[4]),
    ]
    for bx0, bx1, b_sh, b_hi in binders:
        c.rect(bx0, 12, bx1, 17, b_sh)
        c.vline(bx0, 12, 17, b_hi)
        c.px(bx0, 14, wh[6])  # binder spine label tag
    # Stack of white syllabus handouts on right of top shelf (x=20..24, y=14..17)
    c.rect(20, 14, 24, 17, wh[4])
    c.hline(20, 24, 14, wh[6])
    c.hline(20, 24, 16, wh[5])

    # Second open shelf (y=20..24): Two neat syllabus paper stacks + horizontal folders
    c.rect(7, 21, 13, 24, wh[4])
    c.hline(7, 13, 21, wh[6])
    c.hline(8, 12, 20, bl[4])   # blue cover sheet on stack
    c.rect(15, 22, 20, 24, wh[5])
    c.hline(15, 20, 21, rd[3])  # red folder on stack
    # Upright archive box on right
    c.rect(22, 20, 24, 24, cw[3])
    c.px(23, 22, st[2])

    # Mid waist rail (y=26)
    c.hline(4, 27, 26, cw[4])

    # Lower Lockable Double Steel Doors (x=6..15 & x=16..25, y=27..42)
    c.rect(6, 27, 15, 42, ib[4])
    c.frame(6, 27, 15, 42, ib[3])
    c.vline(6, 27, 42, cw[4])
    c.rect(16, 27, 25, 42, ib[4])
    c.frame(16, 27, 25, 42, ib[3])
    c.vline(15, 27, 42, ib[1])  # center door seam

    # Recessed vertical door handles & key lock
    c.rect(13, 33, 14, 36, ib[2])
    c.vline(14, 33, 36, cw[5])
    c.rect(17, 33, 18, 36, ib[2])
    c.vline(17, 33, 36, cw[5])
    c.px(17, 31, st[6])  # chrome cylinder lock

    # Louver vents near bottom of doors
    for ly in (39, 41):
        c.hline(8, 12, ly, ib[2])
        c.hline(19, 23, ly, ib[2])

    # Recessed dark steel kick-toe base (y=43..44)
    c.rect(5, 43, 26, 44, ib[2])

    c.outline_silhouette(ib[0], 3, 2, 28, 45)
    c.shadow_under(5, 29, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 8. mc-w01-lec-clk (1x1 = 16x16, Class A, hang=True)
# Classic round white-faced campus wall clock with dark rim and crisp black hands.
# ---------------------------------------------------------------------------
def make_lec_clk() -> Canvas:
    c = Canvas(1, 1)  # 16x16
    ku = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    rd = R["red"]

    # Slight 3/4 cylindrical casing depth shifted 1px bottom-right + sunlit top-left rim
    c.ellipse(8.0, 8.0, 6.2, 6.2, ku[1])
    c.ellipse(7.5, 7.5, 6.0, 6.0, ku[3])
    # Top-left metallic bezel highlight
    for hx, hy in ((4, 3), (5, 2), (6, 2), (7, 2), (3, 4), (2, 5), (2, 6)):
        c.px(hx, hy, st[5])

    # Crisp white analog clock face
    c.ellipse(7.5, 7.5, 4.7, 4.7, wh[6])
    # Subtle inner bezel top shadow for recessed glass depth
    for sx, sy in ((6, 3), (7, 3), (8, 3), (4, 5), (3, 6), (3, 7)):
        c.px(sx, sy, cw[3])

    # Cardinal 12 / 3 / 6 / 9 hour ticks
    c.px(7, 3, ku[2])
    c.px(8, 3, ku[2])
    c.px(11, 7, ku[2])
    c.px(7, 11, ku[2])
    c.px(3, 7, ku[2])

    # Crisp dark hands (10:10 academic lecture position) + red second hand
    c.line(7, 7, 5, 5, ku[0])   # hour hand -> 10
    c.line(8, 7, 10, 5, ku[0])  # minute hand -> 2
    c.line(7, 8, 6, 10, rd[3])  # red second hand -> 7
    c.px(7, 7, ku[0])           # center pin

    # Glass specular glint
    c.px(5, 4, wh[6])

    # Wall-mounted (hang=True): zero ground shadow
    c.outline_silhouette(ku[0], 0, 0, 15, 15)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w01-lec-spk (1x2 = 16x32, Class A, hang=True)
# Angled black wall-mounted classroom PA loudspeaker on steel bracket.
# ---------------------------------------------------------------------------
def make_lec_spk() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    ku = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    gn = R["green"]

    # Rear steel wall mounting plate & U-yoke bracket arms (y=4..25)
    c.rect(5, 4, 10, 6, st[3])
    c.hline(5, 10, 4, st[5])
    # Side U-bracket arms & pivot knobs at x=2 and x=13
    c.vline(2, 13, 18, st[4])
    c.px(2, 15, st[6])
    c.vline(13, 13, 18, st[2])
    c.px(13, 15, st[4])
    c.hline(3, 12, 5, st[4])

    # 3/4 Slanted Top Baffle of PA Loudspeaker Enclosure (x=3..12, y=6..10)
    c.poly([(4, 6), (11, 6), (12, 10), (3, 10)], ku[4])
    c.hline(4, 11, 6, ku[5])
    c.hline(3, 12, 10, ku[6])  # bright front-top bevel edge

    # Angled Front Acoustic Enclosure Body (x=3..12, y=11..26)
    c.rect(3, 11, 12, 26, ku[2])
    c.vline(3, 11, 26, ku[4])   # lit left edge
    c.vline(12, 11, 26, ku[1])  # shaded right edge

    # Recessed Perforated Front Mesh Grille (x=4..11, y=12..24)
    c.rect(4, 12, 11, 24, ku[1])
    # Subtle acoustic tweeter (upper) & woofer cone (lower) visible through mesh
    c.ellipse(7.5, 14.5, 1.8, 1.4, ku[3])
    c.px(7, 14, ku[5])
    c.ellipse(7.5, 20.0, 2.8, 2.8, ku[2])
    c.ellipse_ring(7.5, 20.0, 2.6, 2.6, ku[3], steps=20)
    c.px(7, 19, ku[4])
    # Perforated mesh texture dots
    for my in range(12, 25, 2):
        for mx in range(4, 12, 2):
            c.px(mx, my, ku[3])

    # Bottom silver manufacturer badge plate (x=7..8, y=25)
    c.hline(7, 8, 25, st[6])

    # Wall-mounted (hang=True): zero ground shadow
    c.outline_silhouette(ku[0], 0, 2, 15, 28)

    # Tiny green active PA indicator LED drawn AFTER outline
    c.px(5, 25, gn[4])
    c.px(7, 25, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. mc-w01-lec-bin (2x2 = 32x32, Class B)
# Dual-compartment indoor campus recycling bin labeled with blue paper and
# green plastic lids.
# ---------------------------------------------------------------------------
def make_lec_bin() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cw = R["coolwhite"]
    ib = R["ibushi"]
    st = R["steel"]
    bl = R["blue"]
    gn = R["green"]
    wh = R["white"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Brushed-steel / light-gray dual bin body (x=4..27, y=12..28)
    c.rect(4, 12, 15, 27, cw[4])   # Left compartment (Paper)
    c.vline(4, 12, 27, cw[5])
    c.rect(16, 12, 27, 27, cw[3])  # Right compartment (Plastic)
    c.vline(27, 12, 27, ib[3])
    c.vline(15, 12, 27, ib[2])     # Center seam
    c.hline(4, 27, 12, ib[2])      # Shadow directly under overhanging lids

    # Recessed dark steel kick base (y=27..28)
    c.rect(5, 27, 26, 28, st[2])

    # Left Molded 3/4 Blue Paper Lid (x=3..15, y=6..11)
    c.rect(4, 6, 15, 10, bl[4])
    c.hline(4, 15, 6, bl[5])
    c.vline(3, 7, 11, bl[4])
    c.hline(3, 15, 11, bl[2])  # lid front lip
    # Narrow mail/paper drop slot on blue lid top
    c.hline(6, 13, 8, ku[0])
    c.hline(6, 13, 9, bl[1])

    # Right Molded 3/4 Green Plastic/Bottle Lid (x=16..28, y=6..11)
    c.rect(16, 6, 27, 10, gn[3])
    c.hline(16, 27, 6, gn[4])
    c.vline(28, 7, 11, gn[2])
    c.hline(16, 28, 11, gn[1])  # lid front lip
    # Round bottle/can drop hole on green lid top
    c.ellipse(21.5, 8.2, 2.2, 1.3, ku[0])

    # Front Classification Sign Placards!
    # Left Blue Sign (Paper icon: crisp white sheet with folded corner)
    c.rect(6, 15, 13, 23, bl[3])
    c.hline(6, 13, 15, bl[4])
    c.rect(8, 17, 11, 21, wh[6])
    c.px(11, 17, bl[4])  # dog-ear corner
    c.hline(9, 10, 19, bl[3])

    # Right Green Sign (Plastic bottle / recycle triangle icon)
    c.rect(18, 15, 25, 23, gn[2])
    c.hline(18, 25, 15, gn[4])
    # Crisp white bottle/recycle icon
    c.px(21, 17, wh[6])
    c.px(22, 17, wh[6])
    c.px(20, 19, wh[6])
    c.px(23, 19, wh[6])
    c.hline(20, 23, 21, wh[6])

    c.outline_silhouette(st[0], 2, 5, 29, 29)
    c.shadow_under(5, 28, 29, 30, sh)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w01-lec-pod", 3, 2, "Class B", make_lec_pod),
    ("mc-w01-lec-brd", 4, 2, "Class B (hang)", make_lec_brd),
    ("mc-w01-lec-dsk", 3, 2, "Class B", make_lec_dsk),
    ("mc-w01-lec-chr", 2, 2, "Class B", make_lec_chr),
    ("mc-w01-lec-prj", 2, 2, "Class B", make_lec_prj),
    ("mc-w01-lec-scr", 3, 3, "Class B", make_lec_scr),
    ("mc-w01-lec-cab", 2, 3, "Class B", make_lec_cab),
    ("mc-w01-lec-clk", 1, 1, "Class A (hang)", make_lec_clk),
    ("mc-w01-lec-spk", 1, 2, "Class A (hang)", make_lec_spk),
    ("mc-w01-lec-bin", 2, 2, "Class B", make_lec_bin),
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
    cell_w, cell_h = 360, 380
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC01 Modern Campus - Batch mc01_b01 Tiered Lecture Hall (4x QA | fable-city.json)",
        fill=(235, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 30, 42, 255),
            outline=(70, 74, 94, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 268
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 47, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 79, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 79, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 110, 134, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 41, 56, 255), outline=(112, 118, 144, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 236, 246, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 174, 196, 255))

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
        generated.append((item_id, wt, ht, fcls, out_path))
        uniq = len(np.unique(canvas.buf[canvas.buf[:, :, 3] == 255][:, :3], axis=0))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {uniq} colors, pv=0, av=0, blk=0)")

    verify_against_catalog("mc01_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
