#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC01 batch mc01_b09.

Slug: mc01_academic_labs_studios / Batch: mc01_b09
Title: 교무실·학생회실 회의테이블·복사기·사물함·트로피장 (10)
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

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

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

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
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
# 1. mc-w01-off-tbl (5x3 = 80x48, Class C)
# Large polished-oak student council conference table with notebooks, water pitchers, and gavel.
# ---------------------------------------------------------------------------
def make_off_tbl() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    st = R["steel"]
    gl = R["glass"]
    nv = R["navy"]
    bl = R["blue"]
    rd = R["red"]
    yl = R["yellow"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Twin Heavy Sculpted Oak & Brushed-Steel Pedestal Columns under Conference Table (y=26..44)
    c.rect(25, 33, 54, 37, dw[2])  # central stretcher beam
    c.hline(25, 54, 33, wd[3])
    for px0 in (17, 54):
        # Elliptical brushed-steel floor footplate (y=41..44)
        c.ellipse(px0 + 4.0, 42.5, 7.0, 2.2, st[3])
        c.ellipse(px0 + 4.0, 42.0, 6.0, 1.6, st[5])
        # Fluted oak pedestal drum (x=px0..px0+8, y=27..42)
        c.rect(px0, 27, px0 + 8, 42, wd[2])
        c.vline(px0 + 1, 28, 41, cd[4])
        c.vline(px0 + 2, 28, 41, cd[3])
        c.vline(px0 + 6, 28, 41, dw[2])
        c.hline(px0, px0 + 8, 28, dw[0])  # deep eave shadow under table slab

    # Grand 3/4 Oval / Boat-Shaped Polished-Oak Conference Table Slab (x=3..76, y=5..28)
    # Front 3px vertical oak apron thickness (y=17..29 ellipse lower rim)
    c.ellipse(39.5, 19.0, 36.5, 10.5, wd[2])
    c.ellipse(39.5, 18.0, 36.5, 10.2, fw[3])
    # Wide 3/4 Top Polished Honey-Oak Plane (cx=39.5, cy=16.0, rx=36.5, ry=10.0 -> 20px deep!)
    c.ellipse(39.5, 16.0, 36.5, 10.0, cd[3])
    c.ellipse(39.0, 15.6, 34.5, 8.8, cd[4])
    c.ellipse(37.5, 14.8, 28.0, 6.8, cd[5])
    # Subtle wood plank grain lines across tabletop
    for gy in (11, 16, 21):
        c.hline(12, 67, gy, cd[3])

    # Recessed Dark-Walnut & Brushed-Steel Central AV Inlay Strip (x=24..55, y=14..18)
    c.chamfer_rect(24, 14, 55, 18, 1, dw[2])
    c.frame(24, 14, 55, 18, wd[3])
    c.rect(28, 15, 32, 17, st[4])  # pop-up power/mic hatch
    c.rect(47, 15, 51, 17, st[4])

    # Props on Student Council Table:
    # 1) Head-Left Chair Spot (x=8..17, y=13..19): Council President's Wooden Gavel, Sounding Block & Crest Binder
    c.ellipse(11.5, 16.5, 2.2, 1.2, dw[3])  # round wooden sounding block
    c.hline(10, 12, 16, wd[4])
    # Gavel resting beside block
    c.line(12, 14, 15, 17, cd[5])           # gavel handle
    c.rect(11, 13, 13, 14, wd[3])           # mallet head
    c.px(12, 13, yl[4])                     # brass gavel band
    # Navy Student Council Charter Binder
    c.rect(14, 17, 19, 20, nv[3])
    c.px(16, 18, yl[4])                     # gold campus crest on binder

    # 2) Centerpiece (x=35..44, y=11..18): Silver Tray with Twin Glass Water Pitchers & Tumblers
    c.ellipse(39.5, 16.0, 5.5, 2.0, st[4])
    c.ellipse(39.5, 15.8, 4.5, 1.5, st[6])
    for wx in (37, 42):
        c.rect(wx, 11, wx + 2, 15, gl[4])
        c.vline(wx, 11, 15, gl[6])
        c.hline(wx, wx + 2, 12, wh[6])      # water/ice meniscus
        c.px(wx + 3, 12, gl[4])             # pitcher handle
    c.px(35, 15, gl[6])                     # water glass
    c.px(44, 16, gl[6])

    # 3) Six Council Member Place Settings (top row y=8..11, bottom row y=20..23)
    # Top row notebooks & folders
    c.rect(21, 9, 26, 11, wh[5])
    c.hline(22, 25, 10, bl[3])
    c.rect(37, 8, 42, 10, bl[3])
    c.hline(38, 41, 9, wh[6])
    c.rect(52, 9, 57, 11, wh[6])
    c.px(58, 10, rd[3])
    # Bottom row open notebooks, red budget folder & white place cards
    c.rect(22, 20, 27, 23, wh[6])
    c.hline(23, 26, 21, nv[3])
    c.rect(37, 21, 43, 24, rd[3])
    c.hline(38, 42, 22, wh[5])
    c.rect(52, 20, 57, 23, wh[6])
    c.hline(53, 56, 21, bl[4])
    # Head-Right Vice-President Laptop / Tablet (x=62..69, y=14..18)
    c.rect(62, 14, 68, 18, st[3])
    c.rect(63, 15, 67, 17, gl[5])

    c.outline_silhouette(dw[0], 2, 4, 77, 45)
    c.shadow_ellipse(40.0, 43.2, 30.0, 2.8, sh)
    return c


# ---------------------------------------------------------------------------
# 2. mc-w01-off-dsk (3x2 = 48x32, Class B)
# Standard gray-and-birch faculty office desk stacked with graded exam papers, inbox tray, and PC.
# ---------------------------------------------------------------------------
def make_off_dsk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ib = R["ibushi"]
    st = R["steel"]
    cd = R["cedar"]
    wd = R["wood"]
    kr = R["kuro"]
    gl = R["glass"]
    bl = R["blue"]
    rd = R["red"]
    tl = R["teal"]
    yl = R["yellow"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Putty-Gray Steel Faculty Desk Pedestal & Modesty Backplate (x=5..42, y=17..29)
    c.rect(5, 17, 28, 25, ib[3])   # recessed kneehole modesty back
    c.rect(5, 17, 6, 29, ib[5])    # left steel side panel leg
    c.vline(5, 17, 28, ib[6])
    # Center shallow pencil drawer under desktop (x=7..27, y=17..19)
    c.rect(7, 17, 27, 19, ib[5])
    c.hline(15, 19, 18, ib[2])

    # Right 3-Drawer Lockable Steel Filing Pedestal (x=28..42, y=17..28)
    c.rect(28, 17, 42, 28, ib[5])
    c.vline(42, 17, 28, ib[3])
    for dy in (18, 21, 24):
        c.hline(29, 41, dy, ib[6])
        c.hline(33, 37, dy + 1, ib[2])
        c.hline(29, 41, dy + 2, ib[4])
    c.px(40, 18, st[6])            # top drawer key cylinder
    c.rect(28, 28, 42, 29, kr[2])  # pedestal base runner

    # 3/4 Pale-Birch Laminate Desktop Plane (x=3..44, y=7..16 -> 10px deep!)
    c.rect(3, 7, 44, 16, cd[4])
    c.rect(4, 8, 43, 14, cd[5])
    c.hline(3, 44, 7, cd[6])
    c.vline(3, 7, 15, cd[6])
    c.hline(3, 44, 15, cd[4])
    c.hline(3, 44, 16, wd[3])

    # Props on Faculty Desk:
    # 1) Left: Two-tier metal document inbox tray (x=5..13, y=5..13)
    c.rect(5, 9, 13, 13, st[3])
    c.rect(6, 10, 12, 12, wh[5])   # lower inbox papers
    c.rect(5, 5, 13, 8, st[4])
    c.hline(5, 13, 5, st[6])
    c.rect(6, 6, 12, 7, wh[6])     # upper inbox forms

    # 2) Center: Tall stack of white Graded Exam Papers with red ink marks! (x=15..22, y=7..14)
    c.rect(15, 9, 22, 14, wh[4])   # thick paper stack edge
    c.rect(15, 7, 22, 12, wh[6])   # top exam sheet
    c.hline(16, 19, 8, kr[3])      # student name header
    c.px(20, 8, rd[3])             # red "A+" / 100 circle grade!
    c.px(21, 8, rd[4])
    c.px(17, 10, rd[3])            # red checkmark
    c.line(23, 11, 24, 14, rd[3])  # red grading pen beside stack

    # 3) Right: Faculty PC Monitor, Keyboard & Teal Coffee Mug (x=26..42, y=2..15)
    c.rect(30, 10, 33, 12, kr[2])  # monitor stand
    c.rect(26, 2, 37, 10, kr[1])
    c.hline(26, 37, 2, kr[4])
    c.rect(27, 3, 36, 9, bl[2])    # gradebook spreadsheet UI
    c.rect(26, 13, 35, 14, kr[2])  # keyboard
    # Ceramic mug + yellow sticky note on monitor bezel
    c.px(36, 9, yl[5])
    c.rect(39, 10, 41, 13, tl[4])
    c.hline(39, 41, 10, wh[6])

    c.outline_silhouette(kr[0], 2, 1, 45, 30)
    c.shadow_under(5, 44, 29, 30, sh)

    # Crisp glowing gradebook spreadsheet rows on faculty monitor AFTER outline
    c.hline(27, 36, 3, bl[4])
    c.hline(28, 35, 5, wh[6])
    c.hline(28, 34, 7, gl[6])

    return c


# ---------------------------------------------------------------------------
# 3. mc-w01-off-trp (3x3 = 48x48, Class B)
# Illuminated oak-and-glass hallway trophy display case packed with gold cups, plaques, and pennants.
# ---------------------------------------------------------------------------
def make_off_trp() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    nv = R["navy"]
    gl = R["glass"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["steel"]
    rd = R["red"]
    bl = R["blue"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # 3/4 Honey-Oak Cornice Crown Top Plane (x=3..44, y=3..8 -> 6px deep top plane!)
    c.rect(3, 3, 44, 8, cd[3])
    c.rect(4, 4, 43, 7, cd[4])
    c.hline(3, 44, 3, cd[5])
    c.vline(3, 3, 8, cd[5])
    c.hline(3, 44, 9, fw[4])
    c.hline(4, 43, 10, wd[2])

    # Main Oak Showcase Cabinet Body (x=4..43, y=10..44)
    c.rect(4, 10, 43, 44, wd[2])
    c.vline(4, 10, 44, cd[5])
    c.vline(5, 10, 44, cd[3])
    c.vline(42, 10, 44, cd[3])

    # Illuminated Deep-Navy Velvet Display Interior behind Sliding Glass (x=6..41, y=11..36)
    c.rect(6, 11, 41, 36, nv[1])
    c.rect(7, 12, 40, 23, nv[2])

    # Upper Shelf (y=12..23):
    # 1) Left: Crimson & Gold Campus Pennant Banner + Silver Trophy Cup
    c.poly([(8, 13), (15, 15), (8, 17)], rd[3])
    c.vline(8, 13, 17, yl[4])
    # Silver cup (x=11..15, y=17..23)
    c.rect(12, 22, 14, 23, dw[2])
    c.vline(13, 20, 21, st[5])
    c.rect(11, 17, 15, 19, st[5])
    c.vline(12, 17, 19, wh[6])

    # 2) Center: Grand Two-Handled Gold Championship Cup! (x=19..28, y=13..23)
    c.rect(21, 21, 26, 23, dw[2])   # walnut plinth
    c.hline(22, 25, 22, yl[4])      # gold nameplate
    c.rect(23, 19, 24, 20, yl[4])   # stem
    c.rect(21, 14, 26, 18, yl[4])   # gleaming gold chalice bowl
    c.vline(22, 14, 18, yl[5])
    c.vline(25, 14, 18, og[3])
    # Cup handles
    c.vline(19, 15, 17, yl[4])
    c.px(20, 15, yl[5])
    c.px(20, 17, yl[3])
    c.vline(28, 15, 17, yl[3])
    c.px(27, 15, yl[4])
    c.px(27, 17, og[3])

    # 3) Right: Blue/Gold Pennant + Brass Shield Plaque (x=31..39, y=13..23)
    c.poly([(39, 13), (32, 15), (39, 17)], bl[4])
    c.vline(39, 13, 17, yl[4])
    c.rect(32, 18, 37, 23, wd[3])
    c.rect(33, 19, 36, 22, yl[4])

    # Glass Middle Shelf Plank (y=24)
    c.hline(6, 41, 24, gl[5])

    # Lower Shelf (y=25..36): Walnut & Gold Award Plaques, Medals & Framed Team Photo
    # Left walnut shield plaque (x=8..14, y=28..35)
    c.rect(8, 28, 14, 35, wd[3])
    c.rect(9, 29, 13, 33, yl[4])
    # Center framed championship photo & twin mini gold cups (x=17..30, y=27..35)
    c.rect(20, 27, 27, 34, wh[5])
    c.rect(21, 28, 26, 32, bl[3])
    c.hline(21, 26, 33, cd[4])
    c.rect(17, 31, 18, 35, yl[4])
    c.rect(29, 31, 30, 35, yl[4])
    # Right Gold Star / Laurel Medal Box (x=33..39, y=29..35)
    c.rect(33, 29, 39, 35, rd[2])
    c.rect(35, 31, 37, 33, yl[5])

    # Sliding Glass Door Overlap Seam (x=23..24) & Diagonal Glass Reflections
    c.vline(23, 11, 36, gl[4])
    c.vline(24, 11, 36, st[4])
    c.line(8, 21, 15, 14, gl[5])
    c.line(28, 33, 35, 26, gl[5])

    # Lower Oak Base Doors (y=37..43) & Bracket Feet (y=44..45)
    c.hline(6, 41, 37, cd[5])
    c.rect(6, 38, 22, 43, cd[3])
    c.rect(25, 38, 41, 43, cd[3])
    c.hline(19, 21, 40, yl[4])
    c.hline(26, 28, 40, yl[4])
    c.rect(4, 44, 8, 45, wd[3])
    c.rect(39, 44, 43, 45, wd[2])

    c.outline_silhouette(dw[0], 2, 2, 45, 46)
    c.shadow_under(5, 45, 45, 46, sh)

    # Warm LED interior ceiling downlights & gold cup specular sparkles AFTER outline
    for lx in (11, 23, 35):
        c.hline(lx - 1, lx + 1, 11, wh[6])
        c.hline(lx - 2, lx + 2, 12, yl[5])
    c.px(22, 15, wh[6])
    c.px(36, 31, wh[6])

    return c


# ---------------------------------------------------------------------------
# 4. mc-w01-off-shr (2x2 = 32x32, Class B)
# Office paper shredder standing next to a four-drawer steel vertical filing cabinet.
# ---------------------------------------------------------------------------
def make_off_shr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ib = R["ibushi"]
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    kr = R["kuro"]
    yl = R["yellow"]
    gr = R["green"]
    rd = R["red"]
    sh = R["asphalt"][0]

    # --- Right Unit: Tall 4-Drawer Putty-Gray Steel Vertical Filing Cabinet (x=15..28, y=2..29) ---
    # 3/4 Top Steel Slab (x=15..28, y=2..6 -> 5px deep!)
    c.rect(15, 2, 28, 6, ib[5])
    c.rect(16, 3, 27, 5, ib[6])
    c.hline(15, 28, 2, wh[5])
    # Manila folder stack resting on top of filing cabinet (x=17..24, y=2..4)
    c.rect(17, 2, 24, 4, yl[4])
    c.hline(17, 23, 2, yl[5])

    # Filing cabinet body & 4 vertical file drawers (y=7..28)
    c.rect(15, 6, 28, 28, ib[4])
    c.vline(15, 6, 28, ib[6])
    c.vline(28, 6, 28, ib[2])
    for dy in (7, 12, 17, 22):
        c.rect(16, dy, 27, dy + 4, ib[5])
        c.hline(16, dy, 27, ib[6])
        c.hline(16, dy + 4, 27, ib[2])
        # Chrome index label holder + drawer pull
        c.rect(20, dy + 1, 23, dy + 2, wh[6])
        c.hline(19, dy + 3, 24, st[4])
    c.px(26, 8, st[6])  # plunger lock
    c.rect(15, 28, 28, 29, kr[2])

    # --- Left Unit: Rolling Office Paper Shredder with Paper Feeding In (x=3..13, y=10..29) ---
    # Half-inserted white sheet feeding vertically into shredder slot! (x=6..10, y=10..14)
    c.rect(6, 10, 10, 14, wh[6])
    c.hline(7, 9, 11, ib[4])

    # 3/4 Dark Charcoal Shredder Feed-Throat Head (x=3..13, y=13..17)
    c.chamfer_rect(3, 13, 13, 17, 1, kr[2])
    c.hline(4, 12, 13, kr[4])
    c.hline(5, 11, 15, kr[0])  # dark blade feed slot

    # White-Enamel Shredder Waste Bin Body (x=3..13, y=18..28)
    c.rect(3, 18, 13, 28, cw[4])
    c.vline(3, 18, 28, wh[6])
    c.vline(13, 18, 28, cw[2])
    # Dark vertical confetti-level inspection window showing shredded white paper strips! (x=6..10, y=20..26)
    c.rect(6, 20, 10, 26, kr[1])
    for sx, sy in ((7, 23), (8, 24), (9, 23), (7, 25), (8, 25), (9, 25)):
        c.px(sx, sy, wh[5])
    # Shredder mini casters
    c.px(4, 29, kr[2])
    c.px(12, 29, kr[2])

    c.outline_silhouette(kr[0], 2, 1, 29, 30)
    c.shadow_under(4, 29, 29, 30, sh)

    # Shredder ready green LED & reverse red button AFTER outline
    c.px(5, 16, gr[5])
    c.px(11, 16, rd[4])

    return c


# ---------------------------------------------------------------------------
# 5. mc-w01-off-cork (3x2 = 48x32, Class B, hang=True)
# Wide framed cork campus bulletin board densely pinned with colorful club flyers and event notices.
# ---------------------------------------------------------------------------
def make_off_cork() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    ch = R["cha"]
    st = R["steel"]
    wh = R["white"]
    yl = R["yellow"]
    pk = R["pink"]
    gl = R["glass"]
    gr = R["green"]
    bl = R["blue"]
    rd = R["red"]
    og = R["orange"]

    # 3/4 Oak & Brushed-Aluminum Cornered Bulletin Board Frame (NO ground shadow because hang=True!)
    c.hline(2, 45, 3, cd[5])  # top 3/4 frame thickness edge
    c.rect(2, 4, 45, 28, cd[4])
    c.frame(2, 4, 45, 28, wd[3])
    c.frame(3, 5, 44, 27, dw[2])
    # Brushed-aluminum corner mitered caps
    for cx0, cy0 in ((2, 3), (44, 3), (2, 27), (44, 27)):
        c.rect(cx0, cy0, cx0 + 1, cy0 + 1, st[5])

    # Textured Natural Cork Interior (x=4..43, y=6..26)
    c.rect(4, 6, 43, 26, ch[5])
    for y in range(6, 27):
        for x in range(4, 44):
            h = (x * 7 + y * 13) % 11
            if h == 0:
                c.px(x, y, ch[4])
            elif h == 1:
                c.px(x, y, ch[6])

    # Densely Pinned Campus Club Flyers, Event Posters & Sticky Notes:
    # 1) Large White & Blue Music Festival Poster (x=6..14, y=8..17)
    c.rect(7, 9, 15, 18, ch[3])    # paper drop shadow on cork
    c.rect(6, 8, 14, 17, wh[6])
    c.rect(7, 9, 13, 11, bl[4])    # blue banner header
    c.rect(8, 13, 12, 15, yl[4])   # poster graphic
    c.px(10, 8, rd[4])             # red thumbtack!

    # 2) Pink Drama Club Flyer (x=16..22, y=7..14)
    c.rect(17, 8, 23, 15, ch[3])
    c.rect(16, 7, 22, 14, pk[4])
    c.hline(17, 21, 9, pk[2])
    c.hline(17, 20, 11, wh[6])
    c.px(19, 7, bl[4])             # blue thumbtack

    # 3) Yellow Sticky Notes & Cyan Science Talk Notice (x=24..33, y=8..16)
    c.rect(25, 9, 33, 16, ch[3])
    c.rect(24, 8, 32, 15, gl[6])
    c.hline(25, 31, 9, bl[3])
    c.hline(25, 30, 11, bl[4])
    c.rect(22, 15, 25, 18, yl[5])  # yellow Post-it overlapping corner
    c.px(28, 8, rd[4])

    # 4) Right Orange Sports Tournament Bracket Poster (x=34..41, y=7..17)
    c.rect(35, 8, 42, 18, ch[3])
    c.rect(34, 7, 41, 17, og[5])
    c.hline(35, 40, 8, rd[3])
    c.frame(36, 10, 39, 14, wh[6])
    c.px(37, 7, gr[4])

    # 5) Bottom Row Notices: Tear-off Guitar Lesson Tabs, Green Eco Club, Academic Schedule
    # Tear-off tab flyer (x=7..13, y=19..25)
    c.rect(7, 19, 13, 24, wh[5])
    c.hline(8, 12, 20, rd[3])
    for tx in range(7, 14, 2):
        c.px(tx, 25, wh[6])        # little tear-off phone number tabs!
    c.px(10, 19, yl[4])

    # Green Eco-Volunteer Card (x=16..23, y=19..25)
    c.rect(16, 19, 23, 25, gr[5])
    c.hline(17, 22, 20, gr[2])
    c.hline(17, 21, 22, wh[6])
    c.px(19, 19, rd[4])

    # Official White Exam Timetable Sheet (x=26..35, y=18..25)
    c.rect(27, 19, 36, 25, ch[3])
    c.rect(26, 18, 35, 25, wh[6])
    c.hline(27, 34, 20, st[4])
    c.hline(27, 34, 22, st[4])
    c.vline(30, 19, 24, st[4])
    c.px(27, 18, bl[4])
    c.px(34, 18, bl[4])

    # Small yellow & pink sticky notes bottom-right (x=37..41, y=19..25)
    c.rect(37, 19, 41, 22, yl[4])
    c.rect(38, 22, 41, 25, pk[4])

    c.outline_silhouette(dw[0], 1, 2, 46, 29)
    return c


# ---------------------------------------------------------------------------
# 6. mc-w01-off-wtr (1x2 = 16x32, Class A)
# White upright office hot-and-cold water dispenser topped with an inverted clear blue water jug.
# ---------------------------------------------------------------------------
def make_off_wtr() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    bl = R["blue"]
    st = R["steel"]
    kr = R["kuro"]
    rd = R["red"]
    gr = R["green"]
    sh = R["asphalt"][0]

    # Inverted Clear Sky-Blue 5-Gallon Polycarbonate Water Jug at Top (x=4..11, y=2..11)
    c.chamfer_rect(4, 2, 11, 10, 1, gl[4])
    c.rect(5, 3, 10, 9, bl[4])
    c.hline(5, 9, 3, gl[6])        # 3/4 water meniscus & top dome sheen
    # Molded horizontal bottle ribs & vertical highlight
    c.hline(4, 11, 6, bl[3])
    c.hline(4, 11, 8, bl[3])
    c.vline(5, 3, 9, gl[6])
    c.rect(6, 10, 9, 11, bl[3])    # bottle neck seated into cooler collar

    # Upright White-Enamel Water Dispenser Cabinet (x=3..12, y=11..29)
    # 3/4 Top collar plane (y=11..13)
    c.rect(3, 11, 12, 13, cw[5])
    c.hline(3, 12, 11, wh[6])
    # Main dispenser body (y=14..28)
    c.rect(3, 14, 12, 28, cw[4])
    c.vline(3, 12, 28, wh[6])
    c.vline(12, 12, 28, cw[2])

    # Recessed Charcoal Spout Alcove with Red Hot & Blue Cold Taps (x=4..11, y=15..20)
    c.rect(4, 15, 11, 20, kr[1])
    c.vline(6, 16, 17, rd[4])      # hot water tap
    c.vline(9, 16, 17, bl[4])      # cold water tap
    c.hline(4, 11, 20, st[5])      # stainless drip tray grate

    # Side-mounted white paper-cup dispenser tube on right side (x=12..13, y=15..21)
    c.rect(12, 15, 13, 21, wh[5])
    c.px(12, 15, st[4])

    # Lower cabinet storage panel seam (y=22..27) + dark base feet (y=29)
    c.frame(4, 22, 11, 27, cw[3])
    c.rect(3, 28, 12, 29, kr[2])

    c.outline_silhouette(kr[1], 2, 1, 14, 30)
    c.shadow_under(3, 13, 29, 30, sh)

    # Sparkling air bubble inside water jug & heating/cooling LEDs AFTER outline
    c.px(7, 5, wh[6])
    c.px(6, 14, rd[4])
    c.px(9, 14, gr[5])

    return c


# ---------------------------------------------------------------------------
# 7. mc-w01-off-cof (2x2 = 32x32, Class B)
# Small breakroom wooden counter topped with a stainless coffee brewer, mug rack, and sugar caddy.
# ---------------------------------------------------------------------------
def make_off_cof() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    st = R["steel"]
    kr = R["kuro"]
    gl = R["glass"]
    rd = R["red"]
    bl = R["blue"]
    yl = R["yellow"]
    pk = R["pink"]
    gr = R["green"]
    og = R["orange"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Breakroom Wooden Base Cabinet (x=4..27, y=15..29)
    c.rect(4, 15, 27, 28, cd[3])
    c.hline(4, 27, 15, dw[0])
    # Twin cupboard doors storing coffee beans & paper cups (y=16..27)
    c.rect(5, 16, 15, 27, cd[4])
    c.frame(5, 16, 15, 27, wd[3])
    c.rect(16, 16, 26, 27, cd[3])
    c.frame(16, 16, 26, 27, wd[3])
    c.vline(13, 20, 22, st[5])
    c.vline(18, 20, 22, st[5])
    c.rect(4, 28, 27, 29, dw[1])

    # 3/4 Dark-Slate Breakroom Countertop Plane (x=3..28, y=9..14 -> 6px deep!)
    c.rect(3, 9, 28, 14, kr[3])
    c.rect(4, 9, 27, 13, kr[4])
    c.hline(3, 28, 9, st[5])
    c.hline(3, 28, 14, cd[5])

    # 1) Left: Brushed-Stainless Espresso & Drip Coffee Brewer with Glass Carafe (x=5..14, y=3..13)
    c.rect(5, 3, 13, 13, st[4])
    c.rect(5, 3, 13, 6, st[5])     # upper water tank & brewer head
    c.hline(5, 13, 3, wh[5])
    c.rect(6, 7, 12, 12, kr[1])    # recessed warming bay
    # Glass coffee pot filled with rich dark roast coffee!
    c.rect(7, 8, 11, 12, gl[4])
    c.rect(7, 10, 11, 12, dw[1])   # brewed dark coffee inside pot
    c.hline(7, 11, 8, og[4])       # orange carafe rim
    c.vline(12, 9, 11, kr[2])      # pot handle

    # 2) Center: Wooden Mug Tree / Rack holding colorful ceramic mugs (x=16..21, y=3..12)
    c.hline(17, 20, 12, wd[3])
    c.vline(18, 3, 12, cd[4])
    c.rect(15, 5, 17, 7, rd[3])    # red mug left
    c.rect(19, 6, 21, 8, bl[4])    # blue mug right
    c.rect(16, 9, 17, 11, wh[6])   # white mug lower-left

    # 3) Right: Wooden Sugar, Creamer & Stirrer Caddy (x=22..26, y=8..13)
    c.rect(22, 10, 26, 13, wd[3])
    c.hline(22, 26, 10, cd[5])
    c.px(23, 9, wh[6])             # white sugar packet
    c.px(24, 9, pk[4])             # pink sweetener packet
    c.px(25, 9, yl[4])             # creamer pod
    c.vline(26, 8, 9, cd[6])       # wooden stir sticks

    c.outline_silhouette(dw[0], 2, 2, 29, 30)
    c.shadow_under(5, 28, 29, 30, sh)

    # Brewer green ready LED & hotplate orange glow AFTER outline
    c.px(6, 5, gr[5])
    c.px(8, 5, rd[4])
    c.hline(8, 10, 12, og[4])

    return c


# ---------------------------------------------------------------------------
# 8. mc-w01-off-saf (2x2 = 32x32, Class B)
# Heavy dark-gray steel administrative office floor safe with chrome combination dial and handle.
# ---------------------------------------------------------------------------
def make_off_saf() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kr = R["kuro"]
    st = R["steel"]
    mp = R["maple"]
    yl = R["yellow"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Heavy 3/4 Armored Dark-Steel Top Plane (x=4..27, y=4..10 -> 7px deep!)
    c.rect(4, 4, 27, 10, kr[3])
    c.rect(5, 5, 26, 9, kr[4])
    c.hline(4, 27, 4, st[5])
    c.vline(4, 4, 10, st[4])
    # Corner armor rivets on top slab
    for rx, ry in ((5, 5), (26, 5), (5, 9), (26, 9)):
        c.px(rx, ry, st[6])
    # Burgundy Confidential Ledger Binder resting on top-left of safe (x=7..15, y=3..8)
    c.rect(7, 4, 15, 8, mp[3])
    c.hline(7, 15, 4, mp[4])
    c.hline(8, 14, 7, wh[5])       # white ledger pages
    c.px(11, 5, yl[4])             # gold seal stamp

    # Armored Front Vault Body (x=4..27, y=10..28)
    c.rect(4, 10, 27, 28, kr[2])
    c.hline(4, 27, 10, st[5])
    c.vline(4, 10, 28, st[3])
    c.vline(27, 10, 28, kr[1])

    # Thick Recessed Vault Door + External Barrel Hinges on Right (x=7..24, y=12..26)
    c.rect(7, 12, 24, 26, kr[3])
    c.frame(7, 12, 24, 26, kr[1])
    c.hline(8, 23, 13, st[4])
    # Heavy external steel barrel hinges on right stile (x=24..25)
    c.rect(24, 14, 25, 16, st[5])
    c.rect(24, 22, 25, 24, st[5])

    # Brass Administrative Nameplate Plaque upper-left of door (x=9..13, y=14..15)
    c.rect(9, 14, 13, 15, yl[4])
    c.px(9, 14, yl[5])

    # Three-Spoke Chrome Vault Locking Handle on left (x=9..12, y=18..21)
    c.rect(10, 19, 11, 20, st[6])
    c.px(10, 18, wh[6])
    c.px(9, 21, st[5])
    c.px(12, 21, st[5])

    # Round Chrome Combination Dial on right-center (x=15..20, y=17..22)
    c.ellipse(17.5, 19.5, 2.8, 2.8, st[5])
    c.ellipse(17.5, 19.5, 1.5, 1.5, kr[1])
    c.px(16, 17, wh[6])
    c.px(17, 19, st[6])

    # Heavy Bolted Steel Safe Feet (y=28..29)
    c.rect(5, 28, 9, 29, kr[1])
    c.hline(5, 8, 28, st[4])
    c.rect(22, 28, 26, 29, kr[1])
    c.hline(22, 25, 28, st[3])

    c.outline_silhouette(kr[0], 3, 3, 28, 30)
    c.shadow_under(5, 28, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w01-off-mail (3x3 = 48x48, Class B)
# Grid of wooden faculty mailbox cubbies stuffed with envelopes, notices, and colored folders.
# ---------------------------------------------------------------------------
def make_off_mail() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    bl = R["blue"]
    yl = R["yellow"]
    pk = R["pink"]
    tl = R["teal"]
    rd = R["red"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # 3/4 Oak Mailroom Sorting Cabinet Top Plane (x=4..43, y=4..9 -> 6px deep!)
    c.rect(4, 4, 43, 9, cd[3])
    c.rect(5, 5, 42, 8, cd[4])
    c.hline(4, 43, 4, cd[5])
    c.vline(4, 4, 9, cd[5])
    # Blue plastic incoming campus mail tray on top-left of cabinet (x=7..16, y=2..7)
    c.rect(7, 3, 16, 7, bl[3])
    c.hline(7, 16, 3, bl[4])
    c.rect(9, 2, 14, 5, wh[6])     # white mail bundle peeking from tray

    # Main Oak Pigeonhole Frame (x=4..43, y=9..44)
    c.rect(4, 9, 43, 44, wd[2])
    c.hline(4, 43, 9, fw[4])
    c.vline(4, 9, 44, cd[5])
    c.vline(5, 9, 44, cd[3])
    c.vline(42, 9, 44, cd[3])

    # 4 Columns x 5 Rows = 20 Faculty Mailbox Cubbies!
    cols_x = [(6, 13), (15, 22), (25, 32), (34, 41)]
    rows_y = [15, 21, 27, 33, 39]

    # Vertical oak dividers between columns (x=14, x=23..24, x=33)
    c.vline(14, 10, 39, cd[3])
    c.rect(23, 10, 24, 39, cd[4])
    c.vline(33, 10, 39, cd[3])

    mail_contents = [
        wh[6], yl[4], bl[4], None,
        pk[4], wh[5], tl[4], yl[4],
        wh[6], rd[3], None, bl[4],
        yl[5], wh[6], pk[3], wh[5],
        tl[4], yl[4], wh[6], rd[4],
    ]

    idx = 0
    for r_i, sy in enumerate(rows_y):
        ty = sy - 4
        for c_i, (cx0, cx1) in enumerate(cols_x):
            # Dark recessed pigeonhole interior
            c.rect(cx0, ty, cx1, sy - 1, dw[1])
            c.hline(cx0, cx1, ty, dw[0])

            mcol = mail_contents[idx % len(mail_contents)]
            if mcol is not None:
                # Stuffed flat envelopes, manila packets, or protruding colored folders!
                c.rect(cx0 + 1, ty + 2, cx1 - 1, sy - 1, mcol)
                c.hline(cx0 + 1, cx1 - 2, ty + 2, wh[6] if mcol != wh[6] else yl[4])
                if (idx % 3) == 0:
                    # Second stacked letter or red urgent slip peeking above
                    c.hline(cx0 + 2, cx1 - 1, ty + 1, wh[5])
            # Shelf plank + tiny white faculty name tag centered on shelf lip
            c.hline(cx0, cx1, sy, cd[4])
            mx = (cx0 + cx1) // 2
            c.hline(mx - 1, mx + 1, sy, wh[5])
            idx += 1

    # Lower Oak Parcel Drawer Apron (y=40..43) & Plinth Feet (y=44..45)
    c.rect(6, 40, 22, 43, cd[3])
    c.rect(25, 40, 41, 43, cd[3])
    c.hline(13, 15, 41, yl[4])
    c.hline(32, 34, 41, yl[4])
    c.rect(4, 44, 8, 45, wd[3])
    c.rect(39, 44, 43, 45, wd[2])

    c.outline_silhouette(dw[0], 3, 1, 44, 46)
    c.shadow_under(5, 45, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 10. mc-w01-off-flg (2x3 = 32x48, Class B)
# Pair of indoor ceremonial wooden flagpoles with brass finials draping navy campus crest banner and pennant.
# ---------------------------------------------------------------------------
def make_off_flg() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    yl = R["yellow"]
    og = R["orange"]
    nv = R["navy"]
    bl = R["blue"]
    rd = R["red"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Twin Tiered Circular Mahogany & Brass Ceremonial Floor Bases (cx=9.5 & cx=22.5, y=40..45)
    for bx in (9.5, 22.5):
        c.ellipse(bx, 43.0, 4.8, 2.0, dw[2])
        c.ellipse(bx, 42.3, 4.0, 1.5, wd[3])
        c.ellipse(bx, 41.7, 2.2, 1.0, yl[4])
        c.px(int(bx) - 1, 41, yl[5])

    # Left & Right Polished Wooden Flagpoles (x=9 and x=22, y=5..41) + Brass Spear Finials (y=2..5)
    for px_f in (9, 22):
        c.vline(px_f, 5, 41, wd[4])
        c.vline(px_f + 1, 5, 41, dw[2])
        # Gleaming brass finial spearhead at top
        c.px(px_f, 2, wh[6])
        c.hline(px_f, px_f + 1, 3, yl[5])
        c.hline(px_f - 1, px_f + 2, 4, yl[4])
        c.hline(px_f, px_f + 1, 5, og[3])

    # Left Banner (x=4..14, y=7..33): Draped Deep-Navy Campus Crest Ceremonial Flag with Gold Fringe!
    c.poly([(9, 7), (14, 11), (13, 32), (5, 33), (4, 13)], nv[2])
    c.poly([(9, 7), (11, 10), (10, 31), (5, 32), (5, 13)], nv[3])
    c.vline(6, 13, 30, nv[4])      # sunlit left drape pleat
    c.vline(11, 12, 30, nv[1])     # deep fold crease
    # Gold fringe trim along draped hem & diagonal edge
    c.line(4, 13, 4, 32, yl[4])
    c.hline(5, 13, 33, yl[4])
    # Gold Campus Shield Crest & White Open-Book Motif on Navy Flag (x=7..11, y=17..22)
    c.rect(7, 17, 11, 21, yl[4])
    c.px(9, 22, yl[4])
    c.rect(8, 18, 10, 20, wh[6])
    c.px(9, 19, bl[3])
    # Braided gold ceremonial tassel cord hanging from finial (x=9..12, y=7..15)
    c.line(10, 7, 12, 14, yl[5])
    c.px(12, 15, og[4])

    # Right Banner (x=17..27, y=7..33): Draped Ceremonial White/Crimson/Blue Academy Flag & Pennant!
    c.poly([(22, 7), (27, 12), (26, 32), (18, 33), (17, 12)], wh[4])
    c.poly([(22, 7), (24, 11), (23, 31), (18, 32), (18, 12)], wh[6])
    c.vline(24, 12, 31, wh[3])     # drape shadow fold
    # Ceremonial crimson & royal-blue diagonal emblem / sash stripes on white banner
    c.rect(20, 16, 23, 18, rd[3])
    c.rect(20, 19, 23, 21, bl[3])
    # Gold fringe border & braided gold tassel cord
    c.vline(27, 13, 31, yl[4])
    c.hline(18, 26, 33, yl[4])
    c.line(23, 7, 25, 14, yl[5])
    c.px(25, 15, cd[5])

    c.outline_silhouette(dw[0], 3, 1, 28, 46)
    c.shadow_ellipse(10.0, 44.2, 5.2, 1.8, sh)
    c.shadow_ellipse(23.0, 44.2, 5.2, 1.8, sh)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w01-off-tbl", 5, 3, "Class C", make_off_tbl),
    ("mc-w01-off-dsk", 3, 2, "Class B", make_off_dsk),
    ("mc-w01-off-trp", 3, 3, "Class B", make_off_trp),
    ("mc-w01-off-shr", 2, 2, "Class B", make_off_shr),
    ("mc-w01-off-cork", 3, 2, "Class B (hang)", make_off_cork),
    ("mc-w01-off-wtr", 1, 2, "Class A", make_off_wtr),
    ("mc-w01-off-cof", 2, 2, "Class B", make_off_cof),
    ("mc-w01-off-saf", 2, 2, "Class B", make_off_saf),
    ("mc-w01-off-mail", 3, 3, "Class B", make_off_mail),
    ("mc-w01-off-flg", 2, 3, "Class B", make_off_flg),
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
    cell_w, cell_h = 368, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 21, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC01 Modern Campus - Batch mc01_b09 Faculty & Student Council Office (4x QA | fable-city.json)",
        fill=(235, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 32, 44, 255),
            outline=(70, 76, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 248
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 60, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 82, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 82, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 112, 138, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 43, 58, 255), outline=(112, 120, 146, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 178, 200, 255))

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
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: objectgen_v2 verify failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("mc01_b09", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
