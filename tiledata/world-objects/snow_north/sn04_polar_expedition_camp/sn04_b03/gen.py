#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN04 batch sn04_b03.

Slug: sn04_polar_expedition_camp / Batch: sn04_b03
Title: 극지 기상 관측기·설원 망원경·측량 삼각대·탐험 지도대 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: float, col: RGBA) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            self.ellipse(cx, cy, r, r, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
        """1px outer contour on transparent neighbors within bounding box."""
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
# 1. sn-w04-sci-wth (2x3 = 32x48, Class A)
# Louvered white-painted wooden Stevenson weather screen on stilted legs with spinning anemometer.
# ---------------------------------------------------------------------------
def make_sci_wth() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    wd = R["wood"]
    ik = R["ink"]

    # Snow pad beneath stilted stand
    c.ellipse(15.5, 42.0, 12.0, 3.6, cw[3])
    c.ellipse(15.5, 41.2, 11.0, 3.0, wh[5])

    # Four white-painted stilted legs + diagonal X-bracing (y=30..42)
    c.vline(9, 30, 40, cw[2])
    c.vline(22, 30, 40, cw[1])
    c.line(8, 32, 23, 40, cw[2])
    c.line(23, 32, 8, 40, cw[3])
    # Front legs
    c.rect(7, 30, 8, 42, wh[5])
    c.vline(7, 30, 42, wh[6])
    c.rect(23, 30, 24, 42, cw[3])
    # Small wooden reading step-ladder leaning in front (x=11..19, y=33..43)
    c.line(12, 32, 10, 43, ch[5])
    c.line(18, 32, 16, 43, ch[4])
    for sy in (35, 38, 41):
        c.hline(11, 17, sy, ch[6])

    # Louvered Stevenson weather box: 3/4 front face (x=7..20, y=17..30) + right side (x=21..25, y=16..29)
    c.rect(7, 17, 20, 30, wh[5])
    c.poly([(21, 17), (25, 15), (25, 28), (21, 30)], cw[3])
    # Louvered horizontal slat vents on front double doors & shaded right panel
    for ly in range(19, 29, 2):
        c.hline(9, 13, ly, cw[1])
        c.hline(15, 19, ly, cw[1])
        c.hline(9, 13, ly + 1, wh[6])
        c.hline(15, 19, ly + 1, wh[6])
        c.line(22, ly, 24, ly - 1, cw[0])
    # Center door stile & brass padlock latch
    c.vline(14, 18, 29, cw[3])
    c.px(14, 24, og[4])
    c.px(14, 25, og[5])

    # Double-ventilated overhanging pitched white roof (x=5..26, y=12..17)
    c.poly([(5, 16), (9, 12), (26, 12), (22, 16)], wh[6])
    c.hline(5, 22, 16, cw[4])
    c.hline(5, 21, 17, cw[2])
    c.line(22, 16, 26, 13, cw[3])

    # Steel instrument mast & spinning 3-cup brass anemometer above roof (x=13..25, y=3..13)
    c.vline(19, 4, 13, st[4])
    c.vline(18, 5, 13, st[6])
    # Cross arms & 3 hemisphere brass wind cups at y=5..7
    c.hline(14, 24, 6, st[4])
    for cx_cup, cy_cup in ((14, 6), (19, 4), (24, 6)):
        c.rect(cx_cup - 1, cy_cup, cx_cup + 1, cy_cup + 1, og[4])
        c.px(cx_cup - 1, cy_cup, yl[5])
    # Small red wind-vane tail below cups at y=9
    c.hline(16, 22, 9, st[5])
    c.rect(15, 8, 16, 10, R["red"][4])

    c.outline_silhouette(ik[0], 3, 2, 28, 45)
    c.shadow_under(7, 24, 43, 44, cw[0])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w04-sci-tel (2x3 = 32x48, Class A)
# Polished brass refractor telescope angled skyward atop a frost-dusted hardwood tripod.
# ---------------------------------------------------------------------------
def make_sci_tel() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    wd = R["wood"]
    kr = R["kuro"]
    st = R["steel"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Snow pads under tripod feet
    c.ellipse(15.5, 42.0, 12.0, 3.5, cw[3])
    c.ellipse(15.5, 41.2, 11.0, 2.8, wh[5])

    # Back-center hardwood tripod leg
    c.line(15, 22, 16, 41, wd[2])
    c.line(16, 22, 17, 41, wd[3])
    # Front-left & front-right splayed hardwood legs with frost dusting & brass ferrules
    c.thick_line(15, 22, 5, 42, 0.9, ch[5])
    c.line(14, 22, 4, 42, wh[5])  # frost highlight on windward edge
    c.thick_line(16, 22, 26, 42, 0.9, ch[4])
    c.line(16, 22, 25, 42, ch[6])
    # Brass spreader tray & leg tips
    c.hline(10, 21, 32, og[3])
    c.rect(14, 31, 17, 32, og[4])
    for fx, fy in ((5, 42), (16, 41), (26, 42)):
        c.px(fx, fy, og[4])

    # Equatorial brass yoke mount & counterweight shaft (x=12..19, y=16..23)
    c.rect(13, 20, 18, 23, kr[2])
    c.hline(13, 18, 20, st[4])
    # Counterweight rod pointing down-right (16,19 -> 21,25)
    c.line(16, 19, 21, 25, st[4])
    c.rect(19, 23, 21, 25, kr[3])
    c.px(19, 23, st[5])
    # Brass cradle clamp
    c.rect(13, 15, 18, 19, og[3])
    c.hline(14, 17, 15, og[5])

    # Long polished brass refractor tube angled skyward from (6, 24) up-right to (25, 6)
    c.thick_line(7, 23, 24, 7, 2.1, og[3])
    c.thick_line(7, 22, 23, 6, 1.4, og[4])
    c.line(6, 21, 23, 5, og[5])
    c.line(8, 20, 21, 8, yl[5])  # bright specular brass gleam

    # Widened brass dew-shield collar & glinting cyan objective lens at skyward end (22..26, 4..9)
    c.poly([(21, 6), (24, 3), (27, 6), (24, 9)], og[4])
    c.line(21, 6, 24, 3, yl[5])
    # Cyan aurora-reflecting glass objective lens
    c.ellipse(25.2, 5.2, 1.5, 2.0, gl[4])
    c.px(25, 4, gl[6])
    c.px(25, 5, wh[6])

    # Blackened focuser drawtube & brass diagonal eyepiece at lower-left end (4..8, 22..26)
    c.line(7, 23, 5, 25, kr[2])
    c.px(4, 25, og[4])
    c.px(5, 22, og[5])  # focus knob

    # Parallel miniature brass finder-scope riding atop main tube
    c.line(10, 17, 17, 10, og[5])
    c.px(11, 17, kr[2])
    c.px(16, 12, kr[2])

    c.outline_silhouette(ik[0], 2, 1, 29, 45)
    c.shadow_under(5, 26, 43, 44, cw[0])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w04-sci-map (3x2 = 48x32, Class B)
# Sturdy expedition plank table spread with polar fjord maps, brass dividers, and oil lamp.
# ---------------------------------------------------------------------------
def make_sci_map() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    ch = R["cha"]
    yl = R["yellow"]
    cr = R["cream"]
    bl = R["blue"]
    gl = R["glass"]
    rd = R["red"]
    og = R["orange"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Four sturdy timber table legs & stretcher bars resting in snow pads (y=18..27)
    for lx in (7, 39):
        c.rect(lx, 18, lx + 2, 27, wd[3])
        c.vline(lx, 18, 26, cd[4])
        c.hline(lx - 1, lx + 3, 27, wh[5])
    c.vline(11, 18, 24, wd[1])
    c.vline(36, 18, 24, wd[1])
    c.hline(9, 39, 23, wd[2])

    # Broad 3/4 spruce plank tabletop (x=4..43, y=7..19) + front apron (y=19..20)
    c.poly([(7, 7), (41, 7), (43, 18), (4, 18)], cd[4])
    c.hline(7, 41, 7, cd[6])
    c.hline(6, 42, 12, wd[3])  # plank joint
    c.rect(4, 18, 43, 20, wd[3])
    c.hline(4, 43, 18, ch[5])
    # Frost patches on left table corner
    c.hline(7, 11, 7, wh[6])
    c.px(6, 8, wh[5])

    # Unrolled parchment polar fjord nautical chart spread across center (x=10..35, y=8..17)
    c.rect(11, 8, 34, 17, yl[4])
    c.rect(12, 9, 33, 16, yl[5])
    # Curled scroll cylinders on left & right chart margins
    c.vline(10, 8, 17, yl[3])
    c.vline(11, 8, 17, cr[6])
    c.vline(34, 8, 17, cr[5])
    c.vline(35, 8, 17, yl[2])
    # Drawn blue polar sea & branching fjord channels + ice-shelf contour on map
    c.poly([(16, 9), (26, 9), (23, 13), (28, 16), (19, 16), (18, 12)], bl[4])
    c.line(19, 10, 22, 15, gl[5])
    c.poly([(13, 9), (17, 9), (16, 13), (13, 14)], cr[6])  # glacier mass
    # Plotted crimson dashed expedition route & red 'X' pole marker
    for rx, ry in ((14, 15), (17, 14), (21, 13), (25, 12)):
        c.px(rx, ry, rd[3])
    c.px(29, 11, rd[4])
    c.px(31, 11, rd[4])
    c.px(30, 12, rd[3])

    # Round brass expedition compass at front-left (x=7..10, y=14..17)
    c.rect(7, 14, 9, 16, og[4])
    c.px(8, 15, wh[6])
    c.px(8, 14, rd[4])

    # Brass chart dividers standing/resting on right side of map (x=30..33, y=12..16)
    c.line(31, 12, 30, 16, og[4])
    c.line(31, 12, 33, 16, og[3])
    c.px(31, 12, yl[5])

    # Small brass oil lamp perched at top-right table corner (x=37..41, y=4..14)
    c.rect(37, 11, 41, 14, og[3])
    c.hline(38, 40, 11, og[5])
    c.rect(38, 6, 40, 10, og[2])
    c.hline(38, 40, 5, og[4])

    c.outline_silhouette(ik[0], 2, 3, 45, 29)
    c.shadow_under(6, 41, 28, 29, cw[0])

    # AFTER outlining: glowing warm oil-lamp glass chimney & golden light cast onto chart corner!
    c.rect(38, 7, 40, 10, og[4])
    c.vline(39, 7, 9, yl[5])
    c.px(36, 12, og[5])
    c.px(35, 13, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w04-sci-srv (2x3 = 32x48, Class A)
# Brass optical surveyor's theodolite mounted on collapsible red-and-wood tripod.
# ---------------------------------------------------------------------------
def make_sci_srv() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    ch = R["cha"]
    st = R["steel"]
    kr = R["kuro"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Snow base pads
    c.ellipse(15.5, 42.5, 12.0, 3.2, cw[3])
    c.ellipse(15.5, 41.8, 11.0, 2.6, wh[5])

    # Collapsible red-and-birch surveyor tripod legs (apex y=21 -> feet y=42)
    # Back center leg
    c.line(15, 22, 16, 33, rd[2])
    c.line(16, 33, 16, 41, ch[4])
    # Front-left leg: upper red struts (21..32), brass clamp (32), lower birch extension (33..42)
    c.thick_line(14, 22, 9, 32, 0.8, rd[4])
    c.line(13, 22, 8, 32, rd[5])
    c.rect(8, 32, 10, 33, og[4])
    c.thick_line(9, 33, 5, 42, 0.8, yl[4])
    c.px(4, 43, st[5])
    # Front-right leg
    c.thick_line(17, 22, 22, 32, 0.8, rd[3])
    c.rect(21, 32, 23, 33, og[4])
    c.thick_line(22, 33, 26, 42, 0.8, ch[5])
    c.px(27, 43, st[4])

    # Brass plumb-bob suspended on thin cord directly beneath center head (x=15, y=23..36)
    c.vline(15, 23, 33, yl[3])
    c.rect(14, 34, 16, 35, og[4])
    c.px(15, 36, og[5])

    # Tripod head & 3-screw brass leveling tribrach base (x=11..20, y=18..22)
    c.rect(11, 20, 20, 22, kr[3])
    c.hline(12, 19, 20, st[5])
    for sx in (12, 15, 18):
        c.px(sx, 19, og[4])
    c.hline(11, 20, 18, og[4])

    # Brass U-standards & vertical graduated vernier circle (x=12..19, y=9..18)
    c.vline(13, 10, 18, og[4])
    c.vline(18, 10, 18, og[3])
    # Circular brass vertical protractor wheel on right side
    c.ellipse(18.5, 12.5, 3.0, 3.0, og[3])
    c.ellipse(18.5, 12.5, 2.0, 2.0, og[5])
    c.px(18, 12, kr[2])

    # Horizontal optical transit scope barrel (x=8..23, y=10..13) + top spirit bubble level
    c.rect(9, 10, 22, 13, og[4])
    c.hline(9, 22, 10, yl[5])
    c.hline(9, 22, 13, og[2])
    # Spirit level vial on top of scope (x=13..17, y=8..9)
    c.hline(13, 17, 8, gl[5])
    c.px(15, 8, wh[6])
    # Objective lens hood on right (x=22..24) & black eyepiece on left (x=7..8)
    c.rect(22, 9, 24, 14, og[3])
    c.vline(24, 10, 13, gl[5])
    c.px(24, 10, wh[6])
    c.rect(7, 11, 8, 12, kr[2])

    c.outline_silhouette(ik[0], 2, 6, 29, 45)
    c.shadow_under(5, 26, 43, 44, cw[0])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w04-sci-rad (2x4 = 32x64, Class A)
# Guyed timber mast sporting copper dipole wires and small wooden battery box at base.
# ---------------------------------------------------------------------------
def make_sci_rad() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ch = R["cha"]
    wd = R["wood"]
    st = R["steel"]
    kr = R["kuro"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    gr = R["green"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Packed snow platform & timber mast shoe at base (y=52..60)
    c.ellipse(15.5, 56.5, 13.0, 4.2, cw[3])
    c.ellipse(15.5, 55.8, 12.0, 3.6, wh[5])
    c.rect(9, 53, 21, 56, wd[3])
    c.hline(9, 21, 53, ch[5])

    # Steel guy-wires from mid-mast (y=24) down to driven snow stakes at left (3,56) & right (28,56)
    c.line(14, 23, 3, 56, st[4])
    c.line(16, 23, 28, 56, st[3])
    for sx in (3, 28):
        c.vline(sx, 54, 58, wd[2])
        c.rect(sx, 53, sx + (1 if sx < 16 else -1), 54, rd[4])  # red guy-wire safety marker

    # Tall jointed spruce wireless mast (x=13..15, y=4..54)
    c.rect(13, 5, 15, 54, ch[4])
    c.vline(13, 5, 54, ch[6])
    c.vline(15, 5, 54, wd[2])
    # Steel mast splice collars at y=22 and y=38
    for cy in (22, 38):
        c.rect(12, cy, 16, cy + 2, st[4])
        c.px(13, cy + 1, st[6])
    # Lightning finial spike at masthead (y=2..5)
    c.vline(14, 2, 5, og[5])

    # Upper horizontal dipole yardarm (x=4..25, y=8..9) with white ceramic insulators
    c.hline(4, 25, 8, ch[6])
    c.hline(4, 25, 9, wd[3])
    for ix in (4, 9, 20, 25):
        c.rect(ix, 7, ix + 1, 10, wh[6])
        c.px(ix + 1, 10, cw[3])

    # Gleaming copper dipole aerial wires & vertical twin-lead feeder down to radio box
    c.line(5, 11, 14, 15, og[4])
    c.line(25, 11, 15, 15, og[4])
    c.line(5, 7, 14, 4, og[5])
    c.line(25, 7, 14, 4, og[4])
    # Twin copper feeder ladder descending right side of mast into battery/radio chest
    for fy in range(15, 47):
        c.px(18, fy, og[4])
        c.px(20, fy, og[3])
        if fy % 5 == 0:
            c.hline(18, 20, fy, wh[5])  # ceramic spreader bar

    # Brass-bound wooden battery & telegraph receiver chest at right of mast base (x=16..26, y=46..56)
    c.rect(16, 46, 26, 56, wd[2])
    c.rect(17, 46, 25, 50, ch[6])  # 3/4 lid top with light snow dust
    c.hline(18, 23, 46, wh[6])
    c.rect(17, 50, 25, 55, ch[4])  # front face
    # Brass corner bindings, dials & binding terminals
    for bx in (16, 25):
        c.px(bx, 50, og[4])
        c.px(bx, 55, og[4])
    c.px(19, 48, og[5])
    c.px(21, 48, og[5])
    c.rect(18, 51, 20, 53, kr[2])  # meter face

    c.outline_silhouette(ik[0], 1, 1, 30, 61)
    c.shadow_under(6, 26, 58, 59, cw[0])

    # AFTER outlining: glowing warm amber/green telegraph vacuum indicator lamp on chest!
    c.px(23, 52, gr[5])
    c.px(23, 51, yl[5])
    c.px(19, 52, og[5])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w04-sci-cor (3x4 = 48x64, Class A)
# Tall braced tripod ice-core drilling rig extracting a clear cyan glacial ice cylinder.
# ---------------------------------------------------------------------------
def make_sci_cor() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    st = R["steel"]
    kr = R["kuro"]
    ch = R["cha"]
    wd = R["wood"]
    gl = R["glass"]
    og = R["orange"]
    rd = R["red"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Snow apron & ice-chip cuttings mounded around glacial borehole (cy=54)
    c.ellipse(23.5, 54.5, 19.5, 6.2, cw[3])
    c.ellipse(23.5, 53.8, 18.5, 5.5, wh[5])
    # Mound of fresh white ice-auger shavings on right (x=29..38, y=50..55)
    c.ellipse(33.5, 53.0, 4.5, 2.2, wh[6])
    c.ellipse(34.0, 53.8, 4.0, 1.6, cw[4])

    # Steel borehole casing collar sunk into glacier ice (cx=23.5, cy=53.5)
    c.ellipse(23.5, 53.8, 6.2, 2.6, kr[2])
    c.ellipse(23.5, 53.3, 5.5, 2.2, st[4])
    c.ellipse(23.5, 53.5, 4.0, 1.5, gl[1])

    # Back-center tripod derrick leg (from apex (23.5, 6) down to (24, 50))
    c.line(23, 8, 24, 50, wd[2])
    c.line(24, 8, 25, 50, wd[3])

    # Bolted steel horizontal triangular bracing girts at y=21 and y=37 (back bars)
    c.hline(16, 31, 21, st[3])
    c.hline(11, 36, 37, st[3])

    # Hoist cable & spiral-fluted steel core-drill barrel (x=21..26, y=10..33)
    c.vline(23, 9, 15, st[4])
    c.vline(24, 9, 15, kr[3])
    # Steel core barrel body
    c.rect(21, 15, 26, 33, st[3])
    c.vline(21, 15, 33, st[2])
    c.vline(22, 15, 33, st[5])
    c.vline(23, 15, 33, st[6])
    c.vline(26, 15, 33, kr[1])
    # Helical dark auger cutting flutes spiraling down barrel
    for ay in range(17, 33, 4):
        c.line(21, ay, 26, ay + 2, kr[1])
        c.line(21, ay + 1, 26, ay + 3, st[5])
    c.hline(20, 27, 15, og[4])  # brass swivel head

    # Translucent clear cyan glacial ice-core cylinder emerging below barrel into borehole (x=22..25, y=33..53)
    c.rect(22, 33, 25, 53, gl[4])
    c.vline(22, 33, 53, gl[5])
    c.vline(23, 33, 53, gl[6])
    c.vline(25, 33, 53, gl[3])
    # Crystalline pure-white specular gleams & ancient air-bubble strata bands inside ice core
    for iy in (36, 41, 46, 50):
        c.px(23, iy, wh[6])
        c.hline(22, 24, iy + 1, gl[6])

    # Front-left & front-right heavy timber-and-steel tripod legs (apex (23.5,6) -> (6,56) & (41,56))
    c.thick_line(22, 7, 6, 56, 1.1, ch[5])
    c.line(21, 7, 5, 56, ch[6])
    c.line(23, 8, 7, 56, wd[3])

    c.thick_line(25, 7, 41, 56, 1.1, ch[4])
    c.line(25, 7, 40, 56, ch[5])
    c.line(26, 8, 42, 56, wd[2])

    # Front steel horizontal tie-bars & diagonal gussets (leaving center clear to view the cyan ice core!)
    c.hline(16, 20, 22, st[5])
    c.hline(27, 31, 22, st[4])
    c.hline(11, 20, 38, st[5])
    c.hline(27, 36, 38, st[4])

    # Crown pulley block & red top beacon flag at apex (x=20..27, y=3..9)
    c.rect(21, 5, 26, 9, kr[2])
    c.ellipse(23.5, 7.0, 2.2, 2.2, st[5])
    c.px(23, 7, og[4])
    c.vline(23, 2, 5, st[5])
    c.rect(24, 2, 27, 4, rd[4])

    # Geared hand-crank winch mounted on front-left derrick leg (x=8..14, y=38..45)
    c.rect(9, 39, 14, 44, kr[2])
    c.ellipse(11.5, 41.5, 2.0, 2.0, st[4])
    c.line(13, 39, 17, 10, st[4])  # winch cable up to crown sheave
    c.line(8, 41, 6, 38, og[4])  # brass crank handle

    # Anchored steel foot-plates at leg bases
    c.rect(4, 55, 8, 57, st[4])
    c.rect(39, 55, 43, 57, st[3])

    c.outline_silhouette(ik[0], 2, 1, 45, 61)
    c.shadow_under(5, 42, 58, 59, cw[0])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w04-sci-log (2x2 = 32x32, Class B)
# Compact folding wooden field desk with open leather expedition journal and frost lantern.
# ---------------------------------------------------------------------------
def make_sci_log() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ch = R["cha"]
    wd = R["wood"]
    dw = R["darkwood"]
    fl = R["foliage"]
    cr = R["cream"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Folding campaign X-legs resting on snow pads (x=6..25, y=18..27)
    c.line(7, 19, 12, 27, wd[2])
    c.line(12, 19, 7, 27, ch[5])
    c.line(19, 19, 24, 27, wd[2])
    c.line(24, 19, 19, 27, ch[4])
    c.hline(6, 25, 24, wd[3])
    c.hline(5, 9, 27, wh[5])
    c.hline(22, 26, 27, cw[4])

    # Oak campaign field desk box: 3/4 top surface (x=4..27, y=9..18) + drawer front (y=18..21)
    c.poly([(6, 9), (25, 9), (27, 18), (4, 18)], ch[5])
    c.hline(6, 25, 9, ch[7])
    # Dark green baize writing blotter inset
    c.poly([(8, 10), (23, 10), (24, 17), (7, 17)], fl[2])
    # Front drawer apron with brass campaign corners & pull knob
    c.rect(4, 18, 27, 21, ch[4])
    c.hline(4, 27, 21, wd[2])
    for bx in (4, 26):
        c.px(bx, 18, og[4])
        c.px(bx, 20, og[4])
    c.hline(14, 17, 19, og[5])

    # Open leather-bound polar expedition journal (x=8..19, y=10..17)
    c.rect(8, 10, 19, 17, dw[2])
    # Left & right open cream vellum pages
    c.rect(9, 11, 13, 16, cr[6])
    c.rect(14, 11, 18, 16, cr[5])
    c.vline(13, 11, 16, cr[3])  # spine gutter
    # Handwritten ink lines & tiny sketch on pages
    for ly in (12, 14, 15):
        c.hline(10, 12, ly, ik[2])
        c.hline(15, 17, ly, ik[2])
    # Crimson silk bookmark ribbon draping down over front desk edge
    c.vline(12, 16, 20, rd[4])
    c.px(12, 20, rd[5])

    # Glass inkwell & brass dip-pen beside journal (x=20..22, y=14..17)
    c.rect(20, 15, 21, 16, gl[2])
    c.px(20, 14, og[4])
    c.line(21, 16, 23, 13, yl[5])

    # Frosted brass storm lantern perched at back-right corner (x=21..25, y=4..12)
    c.rect(21, 10, 25, 12, og[3])
    c.rect(22, 6, 24, 10, og[2])
    c.hline(21, 25, 6, og[4])
    c.hline(22, 24, 5, wh[5])  # frost cap on lantern hood

    c.outline_silhouette(ik[0], 2, 3, 29, 29)
    c.shadow_under(6, 25, 28, 29, cw[0])

    # AFTER outlining: warm glowing frost-lantern glass & amber reflection on open journal page!
    c.rect(22, 7, 24, 9, og[5])
    c.px(23, 8, yl[5])
    c.px(18, 12, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w04-sci-smp (2x2 = 32x32, Class B)
# Compartmentalized oak field chest displaying labeled ice crystals and dark fjord stones.
# ---------------------------------------------------------------------------
def make_sci_smp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ch = R["cha"]
    wd = R["wood"]
    cr = R["cream"]
    gl = R["glass"]
    sn = R["stone"]
    kr = R["kuro"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Snow pad beneath field chest
    c.ellipse(15.5, 26.0, 13.0, 3.2, cw[3])
    c.ellipse(15.5, 25.3, 12.0, 2.5, wh[5])

    # Open hinged oak chest lid standing upright at back (x=5..26, y=4..13)
    c.rect(5, 4, 26, 13, wd[2])
    c.rect(6, 5, 25, 12, ch[5])
    c.hline(5, 26, 4, ch[6])
    # Snow dusting along top rim of open lid
    c.hline(6, 13, 4, wh[6])
    # Pinned cream specimen index chart & red seal inside lid
    c.rect(8, 6, 17, 11, cr[6])
    c.hline(9, 15, 7, ik[2])
    c.hline(9, 16, 9, ik[2])
    c.px(15, 10, rd[4])
    c.rect(19, 6, 23, 11, cr[5])
    c.hline(20, 22, 8, bl := R["blue"][3])
    # Brass lid-stay struts on left and right
    c.line(6, 10, 5, 15, og[4])
    c.line(25, 10, 26, 15, og[3])

    # Lower compartmentalized specimen chest box: 3/4 tray top (y=13..22) + front oak wall (y=22..26)
    c.poly([(5, 13), (26, 13), (27, 22), (4, 22)], ch[6])
    c.rect(4, 22, 27, 26, ch[4])
    c.hline(4, 27, 22, ch[6])
    c.hline(4, 27, 26, wd[2])
    # Brass corners & center clasp on front face
    for bx in (4, 26):
        c.rect(bx, 22, bx + (1 if bx == 4 else 0), 25, og[3])
    c.rect(14, 22, 17, 25, og[4])
    c.px(15, 23, yl[5])

    # 3x2 wooden compartment grid inside tray (x=6..25, y=14..21)
    c.rect(6, 14, 25, 21, wd[1])
    # Internal oak dividers: horizontal at y=17, verticals at x=12, 19
    c.hline(6, 25, 17, ch[5])
    c.vline(12, 14, 21, ch[5])
    c.vline(19, 14, 21, ch[5])

    # Cell contents + tiny white specimen label tags:
    # Top-left & bottom-left cells: translucent cyan glacial ice crystals
    c.rect(7, 15, 9, 16, gl[5])
    c.px(8, 15, wh[6])
    c.px(10, 16, wh[5])  # label
    c.rect(7, 18, 10, 20, gl[4])
    c.px(8, 18, gl[6])
    c.px(7, 19, wh[6])
    c.px(11, 20, wh[5])

    # Middle cells: dark basalt fjord rock & golden pyrite mineral cluster
    c.rect(14, 15, 16, 16, kr[3])
    c.px(15, 15, sn[5])
    c.px(17, 16, wh[5])
    c.rect(14, 18, 16, 20, sn[2])
    c.px(15, 18, og[5])
    c.px(14, 19, yl[5])
    c.px(17, 20, wh[5])

    # Right cells: spiral arctic fossil & core pebble
    c.rect(21, 15, 23, 16, yl[3])
    c.px(22, 15, yl[5])
    c.px(24, 16, wh[5])
    c.rect(21, 18, 23, 20, kr[2])
    c.px(21, 18, sn[4])
    c.px(24, 20, wh[5])

    c.outline_silhouette(ik[0], 2, 2, 29, 28)
    c.shadow_under(5, 26, 27, 28, cw[0])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w04-sci-bal (2x4 = 32x64, Class A)
# Tethered pale-cream canvas weather balloon floating above a snow-anchored winch.
# ---------------------------------------------------------------------------
def make_sci_bal() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    cr = R["cream"]
    kn = R["kinari"]
    yl = R["yellow"]
    rd = R["red"]
    og = R["orange"]
    ch = R["cha"]
    wd = R["wood"]
    st = R["steel"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Snow-anchored timber winch sledge at base (x=5..26, y=49..60)
    c.ellipse(15.5, 57.5, 12.5, 3.8, cw[3])
    c.ellipse(15.5, 56.8, 11.5, 3.2, wh[5])
    c.rect(7, 53, 24, 57, wd[3])
    c.hline(7, 24, 53, ch[5])
    # Snow banked over sledge ends for ballast
    c.ellipse(8.5, 55.5, 3.0, 1.8, wh[6])
    c.ellipse(22.5, 55.5, 3.0, 1.8, cw[4])

    # Geared steel mooring winch drum & hand crank (x=10..21, y=46..54)
    c.rect(10, 47, 12, 54, kr[2])
    c.rect(19, 47, 21, 54, kr[1])
    # Coiled cable drum between A-frames
    c.rect(12, 48, 19, 52, yl[3])
    for wx in range(13, 19, 2):
        c.vline(wx, 48, 52, yl[4])
    c.hline(12, 19, 48, yl[5])
    # Spur gear & brass crank handle on left
    c.ellipse(10.0, 49.5, 2.2, 2.2, st[4])
    c.line(9, 49, 6, 46, og[4])
    c.px(6, 46, yl[5])

    # Vertical tether line & suspended wicker radiosonde instrument box (y=27..48)
    c.vline(15, 36, 48, yl[4])
    # Small radiosonde instrument basket at y=31..35 with miniature brass anemometer cup
    c.rect(13, 31, 18, 35, ch[5])
    c.hline(13, 18, 31, ch[7])
    c.px(15, 33, rd[4])
    c.px(19, 32, og[5])

    # Shroud lines fanning up from radiosonde ring (15.5, 30) to balloon net skirt
    for sx in (8, 12, 19, 23):
        c.line(15, 30, sx, 21, yl[3])

    # Spherical pale-cream treated-canvas weather balloon (cx=15.5, cy=14.5, rx=10.8, ry=11.2)
    cx, cy, rx, ry = 15.5, 14.5, 10.8, 11.2
    for y in range(3, 27):
        for x in range(4, 28):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r2 = nx * nx + ny * ny
            if r2 > 1.0:
                continue
            nz = math.sqrt(max(0.0, 1.0 - r2))
            light = -0.52 * nx - 0.50 * ny + 0.55 * nz

            # Stitched meridian gore seams & crimson identification belly band
            ang = math.atan2(nz, nx)
            is_gore = abs((ang % 0.55) - 0.27) < 0.045
            is_red_band = abs(ny - 0.08) < 0.13
            is_net = (ny < 0.35) and (((x + y) % 4 == 0) or ((x - y) % 4 == 0)) and (r2 > 0.30)

            if is_red_band:
                col = rd[5] if light > 0.45 else (rd[4] if light > 0.05 else rd[2])
            elif is_net and not is_red_band:
                col = ch[5] if light > 0.1 else ch[3]
            elif is_gore:
                col = cr[4] if light > 0.2 else kn[2]
            else:
                if light > 0.68:
                    col = wh[6]
                elif light > 0.40:
                    col = yl[5]
                elif light > 0.12:
                    col = cr[5]
                elif light > -0.15:
                    col = cr[3]
                else:
                    col = kn[1]
            c.px(x, y, col)

    # Balloon neck inflation collar at bottom pole (x=14..17, y=25..27)
    c.rect(14, 25, 17, 27, ch[4])
    c.hline(14, 17, 26, og[4])

    c.outline_silhouette(ik[0], 2, 1, 29, 61)
    c.shadow_under(7, 24, 58, 59, cw[0])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w04-sci-flg (2x3 = 32x48, Class A)
# Tall red-and-white striped polar survey pole flying a bright crimson expedition pennant.
# ---------------------------------------------------------------------------
def make_sci_flg() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    rd = R["red"]
    mp = R["maple"]
    og = R["orange"]
    yl = R["yellow"]
    sn = R["stone"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Snow drift pad & stacked dark fjord stone cairn anchoring the Pole marker (y=32..44)
    c.ellipse(13.5, 41.5, 11.5, 3.8, cw[3])
    c.ellipse(13.5, 40.8, 10.5, 3.2, wh[5])

    # Guy-cords stabilizing survey pole against blizzards
    c.line(11, 20, 4, 41, yl[3])
    c.line(14, 20, 23, 41, yl[3])
    c.px(4, 41, rd[4])
    c.px(23, 41, rd[4])

    # Stacked stone cairn around base of pole (x=7..19, y=33..42)
    cairn_stones = [
        (9.5, 40.0, 3.0, 2.0), (14.0, 40.5, 3.5, 2.0), (17.5, 39.8, 2.8, 1.8),
        (10.5, 37.5, 2.6, 1.8), (15.5, 37.5, 2.8, 1.8),
        (12.8, 35.2, 2.8, 1.7),
    ]
    for sx, sy, srx, sry in cairn_stones:
        c.ellipse(sx, sy, srx, sry, sn[1])
        c.ellipse(sx - 0.3, sy - 0.3, srx - 0.5, sry - 0.4, sn[3])
        c.px(int(sx - 1), int(sy - 1), wh[5])  # snow dust on cairn stones
    # Brass polar survey benchmark plaque mounted on front stone
    c.rect(12, 39, 15, 41, og[4])
    c.px(13, 39, yl[5])

    # Tall red-and-white striped range/survey pole (x=11..13, y=5..35)
    for y in range(5, 36):
        band_red = ((y - 5) // 4) % 2 == 0
        if band_red:
            c.px(11, y, rd[5])
            c.px(12, y, rd[4])
            c.px(13, y, mp[2])
        else:
            c.px(11, y, wh[6])
            c.px(12, y, wh[5])
            c.px(13, y, cw[3])

    # Polished brass finial sphere & spire at pole apex (x=11..13, y=2..4)
    c.rect(11, 3, 13, 4, og[4])
    c.px(11, 3, yl[5])
    c.px(12, 2, og[5])

    # Bright crimson expedition pennant fluttering dynamically to the right (x=14..29, y=6..15)
    for dx in range(0, 16):
        x = 14 + dx
        t = dx / 15.0
        wave = math.sin(dx * 0.65) * 1.1
        half_h = max(0.4, 4.2 * (1.0 - t * 0.88))
        cy = 10.5 + wave
        y0 = int(round(cy - half_h))
        y1 = int(round(cy + half_h))
        fold_shade = math.cos(dx * 0.65) < -0.25
        for y in range(y0, y1 + 1):
            if y == y0 or y == y1:
                col = og[4] if dx < 12 else rd[5]  # gold border trim along pennant edge
            elif fold_shade:
                col = mp[2]
            else:
                col = rd[4] if y < cy else rd[3]
            c.px(x, y, col)

    # Golden polar star/compass emblem near hoist of pennant (x=16..19, y=9..12)
    c.hline(16, 19, 10, yl[5])
    c.vline(17, 9, 12, yl[5])
    c.px(18, 11, og[5])

    c.outline_silhouette(ik[0], 2, 1, 30, 45)
    c.shadow_under(6, 20, 43, 44, cw[0])
    return c


# ---------------------------------------------------------------------------
# Batch registry & strict QA verification
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w04-sci-wth", 2, 3, "Class A", make_sci_wth),
    ("sn-w04-sci-tel", 2, 3, "Class A", make_sci_tel),
    ("sn-w04-sci-map", 3, 2, "Class B", make_sci_map),
    ("sn-w04-sci-srv", 2, 3, "Class A", make_sci_srv),
    ("sn-w04-sci-rad", 2, 4, "Class A", make_sci_rad),
    ("sn-w04-sci-cor", 3, 4, "Class A", make_sci_cor),
    ("sn-w04-sci-log", 2, 2, "Class B", make_sci_log),
    ("sn-w04-sci-smp", 2, 2, "Class B", make_sci_smp),
    ("sn-w04-sci-bal", 2, 4, "Class A", make_sci_bal),
    ("sn-w04-sci-flg", 2, 3, "Class A", make_sci_flg),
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
    cell_w, cell_h = 336, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 24, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN04 Polar Expedition Camp - Batch sn04_b03 Weather, Telescope & Core Drill (4x QA | snow-north.json)",
        fill=(231, 243, 255, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 36, 54, 255),
            outline=(68, 88, 114, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 276
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 52, 72, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 64, 88, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 92, 120, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 92, 120, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(106, 132, 162, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 48, 68, 255), outline=(112, 140, 172, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 244, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(163, 175, 194, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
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

    verify_against_catalog("sn04_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
