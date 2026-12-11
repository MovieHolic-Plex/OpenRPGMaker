#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC03 batch mc03_b04.

Slug: mc03_quad_plaza_transit_fest / Batch: mc03_b04
Title: 캠퍼스 셔틀버스·자전거 보관대·전동킥보드·정류장 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (anchored to mc-c-campus-bus-shelter & mc-prop-kr-porter-blue-r)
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
BATCH_KEY = "mc03_b04"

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
    """Crisp pixel-art canvas strictly locked to fable-city.json RGBA tuples."""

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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 64) -> None:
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
# 1. mc-w03-trn-bus (5x3 = 80x48, Class C)
# Clean white-and-navy mid-size university shuttle bus with panoramic windows, glowing route LED, and side crest.
# ---------------------------------------------------------------------------
def make_trn_bus() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    wh = R["white"]
    cw = R["coolwhite"]
    nv = R["navy"]
    bl = R["blue"]
    gl = R["glass"]
    kr = R["kuro"]
    st = R["steel"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    sh = R["asphalt"][0]

    # 3/4 Visible Shuttle Bus Roof Plane (x=6..69, y=5..14 -> ~32% top depth!)
    c.poly([(7, 5), (66, 5), (71, 14), (5, 14)], cw[4])
    c.hline(7, 65, 5, wh[6])
    c.rect(7, 6, 65, 12, wh[5])
    # Longitudinal roof ribs
    c.hline(9, 63, 8, cw[3])
    c.hline(9, 63, 11, cw[3])
    # Molded rooftop HVAC air-conditioning pod & escape hatch with 1px drop shadow
    c.rect(17, 6, 33, 11, cw[2])
    c.rect(16, 6, 32, 10, wh[6])
    for gx in (19, 22, 27, 30):
        c.vline(gx, 7, 9, kr[2])
    c.rect(43, 7, 49, 10, cw[3])
    c.rect(43, 7, 48, 9, wh[6])

    # Main Side & Angled 3/4 Front Nose Body (x=4..75, y=14..38)
    c.poly([(4, 14), (71, 14), (75, 22), (75, 37), (4, 37)], wh[5])
    c.hline(5, 70, 14, wh[6])  # bright roof cant-rail highlight

    # Lower Navy & Royal-Blue University Livery Band (y=28..37)
    c.rect(4, 28, 75, 30, bl[4])
    c.hline(4, 74, 28, yl[4])  # crisp gold campus pinstripe
    c.rect(4, 31, 75, 37, nv[2])
    c.rect(4, 35, 75, 37, nv[1])
    # Front & rear dark bumper skirts
    c.rect(4, 35, 8, 38, kr[2])
    c.rect(71, 35, 76, 38, kr[2])

    # Panoramic Tinted Side Windows (x=7..52, y=17..26)
    c.rect(7, 17, 52, 26, kr[1])
    for wx0, wx1 in ((8, 17), (19, 28), (30, 39), (41, 51)):
        c.rect(wx0, 18, wx1, 25, gl[1])
        # Interior navy passenger seat headrests peeking inside
        c.rect(wx0 + 2, 23, wx0 + 4, 25, nv[3])
        c.rect(wx0 + 6, 23, wx0 + 8, 25, nv[2])
        # Diagonal sky reflection across glass
        c.line(wx0 + 1, 24, wx0 + 5, 20, gl[5])
        c.line(wx0 + 2, 24, wx0 + 6, 20, gl[4])

    # Folding Glass Passenger Entry Door (x=54..62, y=17..36)
    c.rect(54, 17, 62, 36, kr[1])
    c.rect(55, 18, 57, 34, gl[2])
    c.rect(59, 18, 61, 34, gl[2])
    c.line(55, 25, 57, 23, gl[5])
    c.hline(55, 61, 27, st[4])

    # Angled 3/4 Front Windshield & Destination Header on Right Nose (x=64..74, y=15..27)
    c.poly([(64, 15), (71, 15), (74, 22), (74, 26), (64, 26)], kr[1])
    c.poly([(65, 18), (71, 18), (73, 22), (73, 25), (65, 25)], gl[2])
    c.line(66, 24, 70, 20, gl[6])
    # Projecting right-front transit side mirror arm
    c.hline(73, 76, 19, kr[2])
    c.vline(76, 19, 22, kr[1])

    # Gold & White University Crest Shield on Side Livery (x=31..37, y=30..35)
    c.poly([(31, 30), (37, 30), (37, 33), (34, 35.5), (31, 33)], yl[4])
    c.rect(32, 31, 36, 33, nv[3])
    c.hline(33, 35, 32, wh[6])
    # Crisp white "SHUTTLE" side lettering dashes (x=39..50, y=32..33)
    for lx in range(39, 51, 2):
        c.px(lx, 32, wh[6])
        c.px(lx, 33, cw[4])

    # Wheel Arches & Heavy Transit Wheels (rear cx=19.5, front cx=64.5, cy=38.0)
    for wcx in (19.5, 64.5):
        c.ellipse(wcx, 37.5, 6.2, 5.5, kr[0])
        c.ellipse(wcx, 38.5, 5.2, 4.8, kr[1])
        c.ellipse(wcx, 38.5, 3.0, 2.8, st[4])
        c.ellipse(wcx - 0.3, 38.3, 1.8, 1.6, st[6])
        c.px(int(wcx), 38, kr[2])

    c.outline_silhouette(kr[0], 2, 3, 78, 44)
    # Solid ground shadow under chassis
    c.shadow_under(6, 76, 41, 44, sh)
    c.rect(10, 41, 72, 43, sh)
    # Re-stamp lower tire treads over shadow strip so wheels sit crisp on road
    for wcx in (19.5, 64.5):
        c.ellipse(wcx, 38.5, 5.0, 4.6, kr[1])
        c.ellipse(wcx, 38.5, 2.8, 2.6, st[5])
        c.px(int(wcx), 38, kr[2])

    # Glowing Route LED Matrix, Headlights & Taillights drawn AFTER outline_silhouette
    # Front destination route LED ("CAMPUS 01") & side route LED box
    c.rect(65, 16, 70, 17, kr[0])
    for rx in (65, 67, 69, 70):
        c.px(rx, 16, og[5] if rx < 69 else yl[5])
    c.rect(42, 18, 49, 19, kr[0])
    for rx in (43, 45, 47, 48):
        c.px(rx, 18, og[5])
    # Bright LED headlights on nose + amber turn signal + red rear brake light
    c.rect(73, 31, 75, 33, wh[6])
    c.px(72, 32, gl[6])
    c.px(73, 34, og[5])
    c.vline(4, 30, 33, rd[4])
    c.px(4, 31, rd[5])

    return c


# ---------------------------------------------------------------------------
# 2. mc-w03-trn-stp (4x3 = 64x48, Class C)
# Modern glass-and-steel campus shuttle bus shelter with bench, backlit route map, and arrival display.
# ---------------------------------------------------------------------------
def make_trn_stp() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kr = R["kuro"]
    st = R["steel"]
    gl = R["glass"]
    nv = R["navy"]
    tl = R["teal"]
    bl = R["blue"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]
    gr = R["green"]
    con = R["concrete"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Raised Concrete Bus-Stop Platform Pad (x=3..60, y=40..44)
    c.rect(3, 40, 60, 42, con[4])
    c.hline(3, 60, 40, con[5])
    c.rect(3, 43, 60, 44, con[2])
    # Yellow tactile safety paving strip along platform edge
    for tx in range(5, 59, 3):
        c.hline(tx, tx + 1, 42, yl[4])

    # 3/4 Tempered-Glass & Dark-Steel Canopy Roof (x=3..60, y=3..16, anchored to mc-c-campus-bus-shelter)
    c.rect(4, 3, 59, 13, st[4])
    c.frame(4, 3, 59, 13, kr[3])
    c.hline(4, 59, 3, st[6])
    # 4 Skylight Glass Bays on 3/4 Canopy Top Plane
    for bx0, bx1 in ((6, 17), (19, 30), (33, 44), (46, 57)):
        c.rect(bx0, 4, bx1, 12, gl[4])
        c.rect(bx0, 9, bx1, 12, gl[3])
        c.line(bx0 + 1, 11, bx0 + 7, 5, gl[6])
        c.line(bx0 + 2, 11, bx0 + 8, 5, wh[6])
    # Teal & Navy Campus Transit Fascia Band (x=3..60, y=14..16)
    c.hline(3, 60, 14, tl[4])
    c.rect(3, 15, 60, 16, nv[2])
    for dx in (7, 11, 14, 17, 20):
        c.px(dx, 15, wh[6])

    # Shelter Steel Pillars & Back/Side Tempered Glass Windbreak Panels (x=5..58, y=17..41)
    c.rect(5, 17, 58, 40, gl[1])
    c.hline(5, 58, 17, kr[0])  # deep canopy overhang shadow
    for px0 in (5, 22, 40, 57):
        c.rect(px0, 17, px0 + 1, 41, kr[2])
        c.vline(px0, 18, 41, st[4])
    # Rear glass windbreak panels & diagonal sky reflections (x=24..56, y=19..38)
    for gx0, gx1 in ((24, 39), (42, 56)):
        c.rect(gx0, 19, gx1, 35, gl[2])
        c.hline(gx0, gx1, 29, st[4])  # mid glass safety rail
        c.line(gx0 + 3, 27, gx0 + 9, 21, gl[5])
        c.line(gx0 + 4, 27, gx0 + 10, 21, gl[6])

    # Left Backlit Campus Shuttle Route Map Lightbox (x=8..20, y=19..36)
    c.rect(8, 19, 20, 36, st[3])
    c.rect(9, 20, 19, 35, cr[6])
    c.rect(9, 20, 19, 22, og[4])  # orange route header
    # Colored campus loop transit lines on backlit map
    c.line(10, 25, 16, 31, bl[4])
    c.line(10, 31, 17, 24, tl[4])
    c.px(13, 28, rd[4])
    for ry in (25, 28, 31, 33):
        c.hline(16, 18, ry, nv[3])

    # Warm Cedar-Wood Slatted Waiting Bench in Front of Glass Wall (x=25..53, y=31..41)
    c.rect(25, 31, 53, 34, cd[4])  # backrest slats
    c.hline(25, 53, 31, cd[6])
    c.hline(25, 53, 33, dw[1])
    c.rect(24, 35, 54, 38, cd[5])  # 3/4 bench seat plane
    c.hline(24, 54, 35, cd[6])
    c.hline(24, 54, 38, cd[3])
    # Bench steel legs
    for lx in (27, 39, 51):
        c.rect(lx, 39, lx + 1, 41, kr[2])
        c.vline(lx, 39, 41, st[4])

    c.outline_silhouette(kr[0], 1, 1, 62, 46)
    c.shadow_under(5, 61, 45, 46, sh)

    # Real-Time LED Bus Arrival Matrix Display & Map Backlight Glints drawn AFTER outline_silhouette
    c.rect(45, 14, 56, 16, kr[0])
    for lx, col in ((46, og[5]), (48, og[5]), (51, gr[5]), (53, yl[5]), (54, yl[5])):
        c.px(lx, 15, col)
    c.px(10, 21, wh[6])
    c.px(12, 21, wh[6])

    return c


# ---------------------------------------------------------------------------
# 3. mc-w03-trn-bik (4x2 = 64x32, Class B)
# Covered steel bicycle rack shelter parked with three colorful commuter bikes.
# ---------------------------------------------------------------------------
def make_trn_bik() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kr = R["kuro"]
    st = R["steel"]
    gl = R["glass"]
    con = R["concrete"]
    rd = R["red"]
    tl = R["teal"]
    yl = R["yellow"]
    bl = R["blue"]
    cd = R["cedar"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Concrete bike parking pad & galvanized wheel-slot rack rail (x=4..59, y=24..28)
    c.rect(4, 24, 59, 26, con[4])
    c.rect(4, 27, 59, 28, con[2])
    c.hline(7, 56, 25, st[3])

    # Rear shelter support posts (x=7, x=56, y=10..24)
    c.vline(7, 10, 24, kr[2])
    c.vline(56, 10, 24, kr[2])

    # Three Parked Colorful Commuter Bicycles in 3/4 Row (x centers ~ 16, 31, 46)
    bikes = [
        (12, rd[3], rd[5]),   # Crimson commuter bike
        (27, tl[3], tl[5]),   # Teal/mint step-through bike
        (42, yl[3], yl[5]),   # Golden-yellow campus bike
    ]
    for bx, f_dark, f_lit in bikes:
        # Rear wheel (bx, y=20..26) & Front wheel (bx+8, y=21..27) in 3/4 diagonal stance
        c.ellipse(bx + 1.0, 23.0, 2.8, 3.2, kr[1])
        c.ellipse(bx + 1.0, 23.0, 1.5, 1.8, st[5])
        c.ellipse(bx + 8.0, 24.0, 2.8, 3.2, kr[1])
        c.ellipse(bx + 8.0, 24.0, 1.5, 1.8, st[5])
        # Steel rack hoop holding front wheel
        c.vline(bx + 9, 21, 26, st[4])
        # Bicycle diamond frame tubes
        c.line(bx + 1, 23, bx + 4, 18, f_dark)
        c.line(bx + 4, 18, bx + 8, 18, f_lit)
        c.line(bx + 4, 23, bx + 8, 18, f_dark)
        c.line(bx + 4, 18, bx + 4, 23, f_lit)
        c.line(bx + 8, 16, bx + 8, 24, f_lit)  # front fork & headtube
        # Brown leather saddle & chrome handlebars + front wire basket
        c.hline(bx + 2, bx + 4, 16, cd[4])
        c.hline(bx + 6, bx + 9, 15, st[6])
        c.rect(bx + 8, 17, bx + 10, 19, st[4])  # basket

    # Front steel shelter posts (x=4..5, x=58..59, y=11..27)
    for px0 in (4, 58):
        c.rect(px0, 11, px0 + 1, 27, kr[2])
        c.vline(px0, 11, 27, st[4])

    # Curved 3/4 Translucent Polycarbonate & Steel Bike Shelter Canopy (x=3..60, y=3..12)
    c.poly([(5, 3), (58, 3), (60, 10), (3, 10)], st[4])
    c.hline(5, 58, 3, st[6])
    for sx0, sx1 in ((6, 17), (19, 30), (33, 44), (46, 57)):
        c.rect(sx0, 4, sx1, 9, gl[4])
        c.line(sx0 + 2, 9, sx0 + 6, 5, wh[6])
        c.line(sx0 + 3, 9, sx0 + 7, 5, gl[6])
    # Front steel fascia beam with blue bike badge
    c.rect(3, 10, 60, 11, kr[3])
    c.hline(3, 60, 10, st[5])
    c.rect(29, 10, 34, 11, bl[4])
    c.hline(30, 33, 10, wh[6])

    c.outline_silhouette(kr[0], 1, 1, 62, 30)
    c.shadow_under(5, 61, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 4. mc-w03-trn-sct (3x2 = 48x32, Class B)
# Solar-accented campus dock lined with three neatly parked teal-and-black electric scooters.
# ---------------------------------------------------------------------------
def make_trn_sct() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kr = R["kuro"]
    st = R["steel"]
    con = R["concrete"]
    tl = R["teal"]
    nv = R["navy"]
    bl = R["blue"]
    gr = R["green"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Low Steel & Concrete Scooter Charging Dock Base (x=4..43, y=23..28)
    c.rect(4, 24, 43, 26, con[4])
    c.hline(4, 43, 24, con[5])
    c.rect(4, 27, 43, 28, kr[2])
    c.rect(14, 22, 42, 24, kr[3])  # charging wheel chock rail

    # Left Solar-Powered Kiosk Totem (x=5..12, y=5..26)
    c.rect(6, 10, 11, 26, kr[2])
    c.vline(6, 10, 26, st[4])
    c.rect(7, 13, 10, 17, gl_col := R["glass"][3])
    c.px(8, 14, wh[6])
    # Tilted 3/4 Blue Photovoltaic Solar Panel on Top (x=4..13, y=4..9)
    c.poly([(5, 4), (13, 4), (12, 9), (4, 9)], st[5])
    c.poly([(6, 5), (12, 5), (11, 8), (5, 8)], nv[2])
    c.hline(6, 11, 6, bl[4])
    c.vline(8, 5, 8, bl[5])
    c.vline(10, 5, 8, bl[4])

    # Three Neatly Docked Teal-and-Charcoal Shared Electric Scooters (x = 16, 25, 34)
    for sx in (16, 25, 34):
        # Front wheel locked in dock chock (sx, y=23..26)
        c.rect(sx, 23, sx + 2, 26, kr[1])
        c.px(sx + 1, 24, tl[4])
        # Tall slightly angled teal/charcoal steering stem (y=9..23)
        c.line(sx + 1, 23, sx + 2, 9, kr[2])
        c.line(sx, 22, sx + 1, 10, tl[4])
        # T-bar handlebars & brake grips (y=8..9)
        c.hline(sx - 1, sx + 4, 9, kr[3])
        c.px(sx - 1, 9, kr[1])
        c.px(sx + 4, 9, kr[1])
        c.px(sx + 2, 8, tl[5])
        # Angled 3/4 footboard deck extending back-right (sx+1..sx+7, y=23..26)
        c.poly([(sx + 1, 23), (sx + 7, 25), (sx + 7, 26), (sx + 1, 24)], kr[2])
        c.line(sx + 1, 24, sx + 6, 26, tl[4])
        # Rear wheel & teal fender (sx+6..sx+8, y=24..27)
        c.rect(sx + 6, 25, sx + 8, 27, kr[1])
        c.hline(sx + 6, sx + 8, 24, tl[5])

    c.outline_silhouette(kr[0], 2, 2, 45, 30)
    c.shadow_under(5, 44, 28, 30, sh)

    # Glowing Green Dock Charging Status LEDs & Scooter Stem Indicators drawn AFTER outline
    for sx in (16, 25, 34):
        c.px(sx + 1, 22, gr[5])
        c.px(sx + 2, 11, wh[6])
    c.px(8, 19, gr[5])

    return c


# ---------------------------------------------------------------------------
# 5. mc-w03-trn-car (3x2 = 48x32, Class B)
# Compact white campus utility and security electric golf cart with roof amber beacon and rear cargo bed.
# ---------------------------------------------------------------------------
def make_trn_car() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]
    nv = R["navy"]
    bl = R["blue"]
    kr = R["kuro"]
    st = R["steel"]
    gl = R["glass"]
    cd = R["cedar"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    sh = R["asphalt"][0]

    # Flat White 3/4 Golf-Cart Sun Canopy Roof (x=15..36, y=5..9)
    c.poly([(16, 5), (34, 5), (36, 9), (14, 9)], wh[5])
    c.hline(16, 34, 5, wh[6])
    c.hline(14, 36, 9, cw[3])

    # Open Cabin Roof Struts, Bench Seat & Steering Wheel (y=10..17)
    c.vline(15, 10, 17, kr[2])
    c.vline(28, 10, 17, kr[2])
    # Sloped clear acrylic windshield on right (x=34..38, y=10..17)
    c.line(34, 10, 38, 17, kr[2])
    c.line(33, 10, 37, 17, gl[5])
    c.line(32, 11, 36, 17, gl[4])
    # Steering column & wheel (x=31..33, y=13..17)
    c.line(34, 17, 31, 14, kr[2])
    c.hline(30, 32, 13, kr[3])
    # Two-tone seat backrest & cushion (x=18..25, y=13..18)
    c.rect(18, 13, 21, 17, cd[4])
    c.vline(18, 13, 16, cd[5])
    c.rect(19, 17, 25, 18, cd[4])

    # Rear Utility Cargo Box Bed on Left (x=4..16, y=14..21) + Orange Safety Cone Inside!
    c.rect(4, 15, 16, 21, st[3])
    c.rect(4, 15, 16, 16, st[5])  # 3/4 cargo rim
    c.rect(6, 16, 15, 17, kr[1])  # cargo bed interior depth
    # Orange traffic cone & toolbox stowed in cargo bed
    c.poly([(8, 16), (10, 12), (12, 16)], og[4])
    c.hline(9, 11, 14, wh[6])

    # White & Navy Campus Security Electric Cart Body (x=15..43, y=17..24)
    c.poly([(15, 18), (37, 17), (43, 19), (43, 24), (15, 24)], wh[5])
    c.hline(16, 26, 18, cw[3])
    c.hline(35, 42, 18, wh[6])
    # Open footwell step in middle of cart (x=24..31, y=18..22)
    c.rect(24, 19, 31, 22, kr[1])
    c.hline(24, 31, 23, kr[3])
    # Navy security stripe & gold badge on front fender
    c.hline(15, 23, 21, nv[3])
    c.hline(32, 43, 21, nv[3])
    c.hline(32, 43, 22, bl[4])
    c.px(36, 21, yl[5])

    # Four Chunky Golf-Cart Tires (rear cx=10.5, front cx=37.5, cy=25.0)
    for wcx in (10.5, 37.5):
        c.ellipse(wcx, 25.0, 3.8, 3.6, kr[0])
        c.ellipse(wcx, 25.2, 3.0, 2.8, kr[2])
        c.ellipse(wcx, 25.2, 1.5, 1.4, st[5])

    c.outline_silhouette(kr[0], 2, 2, 45, 30)
    c.shadow_under(5, 44, 27, 29, sh)

    # Glowing Roof Amber Patrol Beacon, Headlight & Taillight drawn AFTER outline_silhouette
    c.rect(24, 3, 27, 4, og[4])
    c.rect(24, 3, 26, 4, yl[5])
    c.px(25, 3, wh[6])
    c.rect(42, 19, 43, 20, wh[6])
    c.px(4, 18, rd[4])

    return c


# ---------------------------------------------------------------------------
# 6. mc-w03-trn-chg (2x2 = 32x32, Class B)
# Sleek white-and-green electric vehicle charging pedestal with coiled cable and glowing screen.
# ---------------------------------------------------------------------------
def make_trn_chg() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wh = R["white"]
    cw = R["coolwhite"]
    gr = R["green"]
    tl = R["teal"]
    kr = R["kuro"]
    st = R["steel"]
    con = R["concrete"]
    yl = R["yellow"]
    sh = R["asphalt"][0]

    # Concrete island pad + yellow wheel stop accent (x=6..25, y=26..28)
    c.rect(6, 26, 25, 27, con[4])
    c.hline(6, 25, 26, con[5])
    c.hline(6, 25, 28, con[2])
    c.hline(8, 22, 28, yl[4])

    # Sleek White-and-Green EV Charger Tower (x=9..20, y=4..25)
    # 3/4 Eco-Green Crown Cap (y=4..7)
    c.rect(9, 4, 20, 6, gr[3])
    c.hline(9, 20, 4, gr[5])
    c.hline(9, 20, 7, gr[2])
    # Clean white aluminum column body (y=8..25)
    c.rect(9, 8, 20, 25, cw[4])
    c.rect(9, 8, 11, 25, wh[6])
    c.vline(20, 8, 25, cw[2])
    # Dark glass UI bezel on front face (x=11..18, y=9..19)
    c.rect(11, 9, 18, 19, kr[1])
    # Green EV graphic stripe along lower pedestal
    c.rect(11, 21, 18, 22, gr[4])

    # Right-Side Holster & Coiled Black Heavy-Duty Charging Cable + Plug (x=21..25, y=12..23)
    c.rect(21, 13, 22, 16, st[4])  # holster dock
    c.rect(21, 11, 23, 13, gr[4])  # green EV plug handle
    c.px(22, 11, wh[6])
    # Neat oval loops of heavy black charging cord hanging down right side
    c.ellipse_ring(23.0, 18.5, 2.2, 4.0, kr[2], steps=28)
    c.ellipse_ring(22.5, 18.5, 1.8, 3.4, kr[3], steps=24)

    c.outline_silhouette(kr[0], 4, 2, 27, 30)
    c.shadow_under(7, 26, 29, 30, sh)

    # Glowing EV Touchscreen, Eco Status Bar & Top LED Halo drawn AFTER outline_silhouette
    c.hline(10, 19, 6, gr[5])
    c.px(13, 6, wh[6])
    c.rect(12, 11, 17, 15, tl[4])
    c.rect(13, 12, 16, 14, gr[5])
    c.px(13, 12, wh[6])
    c.hline(13, 16, 17, gr[5])  # RFID tap glow

    return c


# ---------------------------------------------------------------------------
# 7. mc-w03-trn-mtr (2x2 = 32x32, Class B)
# Compact retro pastel-blue campus commuter motor scooter with windshield and rear helmet box.
# ---------------------------------------------------------------------------
def make_trn_mtr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    bl = R["blue"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    cd = R["cedar"]
    wd = R["wood"]
    kr = R["kuro"]
    st = R["steel"]
    rd = R["red"]
    yl = R["yellow"]
    sh = R["asphalt"][0]

    # Rear Helmet / Delivery Top-Box on Luggage Rack (x=4..9, y=10..15)
    c.rect(4, 10, 9, 15, cw[4])
    c.rect(4, 10, 9, 12, wh[6])
    c.hline(4, 9, 13, bl[4])
    c.px(4, 13, rd[4])  # rear box reflector
    c.hline(8, 10, 16, st[4])  # chrome luggage rack

    # Tufted Tan-Leather Retro Scooter Saddle (x=9..17, y=14..17)
    c.rect(9, 15, 17, 17, cd[3])
    c.hline(10, 16, 14, cd[5])
    c.px(13, 15, wd[2])

    # Curved Pastel-Blue Rear Cowling, Step-Through Floorboard & Front Leg-Shield (x=6..26, y=13..24)
    # Rear rounded Vespa engine cowling
    c.ellipse(11.5, 20.5, 5.2, 3.2, bl[4])
    c.ellipse(11.2, 19.8, 4.2, 2.2, bl[5])
    c.px(10, 19, gl[6])
    # Step-through dark rubber floorboard (x=15..20, y=22..23)
    c.rect(15, 22, 20, 23, kr[2])
    c.hline(15, 20, 24, bl[3])
    # Sweeping front pastel-blue leg-shield & front mudguard (x=20..27, y=12..23)
    c.poly([(20, 23), (21, 13), (24, 13), (23, 23)], bl[4])
    c.line(21, 13, 20, 22, bl[5])
    c.ellipse(24.5, 21.5, 3.2, 2.2, bl[4])
    c.hline(23, 26, 20, bl[5])

    # Chrome Handlebars, Round Headlight Pod & Clear Upright Windshield (x=19..25, y=5..13)
    c.hline(19, 23, 12, st[5])
    c.px(19, 12, kr[1])  # handgrip
    c.rect(22, 11, 24, 13, bl[5])
    # Upright clear acrylic commuter windshield
    c.poly([(21, 11), (22, 5), (24, 6), (23, 11)], gl[5])
    c.line(22, 5, 21, 10, wh[6])

    # Front & Rear Scooter Wheels + Center Kickstand (rear cx=10.0, front cx=24.5, cy=25.0)
    for wcx in (10.0, 24.5):
        c.ellipse(wcx, 25.2, 3.0, 3.0, kr[1])
        c.ellipse(wcx, 25.2, 1.5, 1.5, st[6])
    c.line(16, 24, 15, 28, kr[2])  # parked kickstand

    c.outline_silhouette(kr[0], 2, 3, 29, 30)
    c.shadow_under(6, 27, 28, 29, sh)

    # Round Vintage Headlight & Rear Taillight Glint drawn AFTER outline_silhouette
    c.px(25, 12, yl[5])
    c.px(24, 11, wh[6])
    c.px(6, 20, rd[4])

    return c


# ---------------------------------------------------------------------------
# 8. mc-w03-trn-pms (1x2 = 16x32, Class A)
# Bright yellow outdoor public bicycle repair stand with hanging air pump and tethered tools.
# ---------------------------------------------------------------------------
def make_trn_pms() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    yl = R["yellow"]
    og = R["orange"]
    kr = R["kuro"]
    st = R["steel"]
    con = R["concrete"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Steel anchor flange plate (x=3..12, y=26..28)
    c.rect(3, 26, 12, 27, st[4])
    c.hline(3, 12, 26, st[5])
    c.hline(3, 12, 28, con[2])

    # Bright Safety-Yellow Public Bike Repair Column (x=5..8, y=6..26)
    c.rect(5, 6, 8, 26, yl[4])
    c.vline(5, 6, 26, yl[5])
    c.vline(8, 6, 26, og[3])
    # Wrench icon badge on yellow post
    c.rect(6, 10, 7, 12, kr[2])
    c.px(6, 11, wh[6])

    # Top 3/4 Projecting Bike-Frame Hanger Arms with Black Rubber Grips (x=3..11, y=5..8)
    c.hline(3, 10, 6, yl[5])
    c.hline(3, 10, 7, og[3])
    c.rect(2, 5, 4, 6, kr[2])   # left rubber frame cradle
    c.rect(9, 6, 11, 7, kr[2])  # right rubber frame cradle

    # Tethered Stainless Multi-Tools Hanging on Left Side (x=2..4, y=13..22)
    c.px(4, 13, st[4])
    c.vline(3, 14, 18, kr[3])   # steel tether cable
    c.vline(2, 18, 21, st[6])   # hanging hex wrench
    c.vline(4, 17, 20, st[5])   # hanging tire lever / spanner

    # Vertical Manual Bicycle Air Pump Mounted on Right Side (x=10..13, y=13..26)
    c.hline(10, 13, 13, kr[2])  # pump T-handle
    c.vline(11, 14, 16, st[6])  # chrome piston rod
    c.rect(10, 17, 12, 26, kr[2])
    c.vline(10, 17, 26, st[4])
    c.px(11, 18, wh[6])         # PSI pressure gauge dial
    c.line(9, 24, 10, 22, kr[1])  # flexible air hose

    c.outline_silhouette(kr[0], 0, 3, 15, 30)
    c.shadow_under(4, 13, 28, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w03-trn-sgn (1x3 = 16x48, Class A)
# Tall steel campus bus-stop signpost topped with a blue shuttle icon disc and timetable panel.
# ---------------------------------------------------------------------------
def make_trn_sgn() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    bl = R["blue"]
    nv = R["navy"]
    st = R["steel"]
    con = R["concrete"]
    kr = R["kuro"]
    og = R["orange"]
    wh = R["white"]
    cw = R["coolwhite"]
    sh = R["asphalt"][0]

    # Heavy Weighted Concrete & Cast-Iron Base Block (x=4..11, y=38..44, anchored to mc-c-campus-bus-shelter)
    c.rect(4, 38, 11, 39, con[5])
    c.rect(4, 40, 11, 44, con[2])
    c.rect(4, 40, 7, 44, con[3])

    # Galvanized Steel Signpost Mast (x=7..8, y=16..38)
    c.vline(7, 16, 38, st[6])
    c.vline(8, 16, 38, st[3])

    # Mid-Post White Timetable & Route Schedule Panel (x=4..11, y=21..31)
    c.rect(4, 21, 11, 31, wh[5])
    c.rect(4, 21, 11, 22, og[4])  # orange route band
    c.hline(4, 11, 31, st[3])
    # Crisp timetable schedule rows
    for ry in (24, 26, 28, 29):
        c.px(5, ry, bl[4])
        c.hline(7, 10, ry, cw[2])

    # Top Circular Blue Shuttle-Bus Icon Disc (cx=7.5, cy=10.5, rx=5.2, ry=5.4)
    c.ellipse(7.5, 10.5, 5.2, 5.4, nv[2])
    c.ellipse(7.3, 10.3, 4.8, 5.0, bl[4])
    c.hline(6, 9, 5, bl[5])
    # Crisp white front-view shuttle bus pictogram inside blue disc (x=5..10, y=8..13)
    c.rect(5, 8, 10, 12, wh[6])
    c.rect(6, 9, 9, 10, bl[3])  # bus windshield
    c.px(5, 11, og[4])          # left headlight dot
    c.px(10, 11, og[4])         # right headlight dot
    c.px(6, 13, wh[5])          # left wheel
    c.px(9, 13, wh[5])          # right wheel

    c.outline_silhouette(kr[0], 1, 3, 14, 46)
    c.shadow_under(5, 13, 44, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 10. mc-w03-trn-prk (3x2 = 48x32, Class B, decal=True)
# Flat painted blue-and-white bicycle parking zone ground stencil markings.
# ---------------------------------------------------------------------------
def make_trn_prk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    bl = R["blue"]
    tl = R["tile"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Flat painted blue-and-white bicycle parking ground stencil (decal=True: ZERO height, ZERO shadow!)
    # Outer crisp white thermoplastic parking zone border (x=3..44, y=3..28)
    c.rect(3, 3, 44, 4, wh[5])
    c.hline(3, 44, 3, wh[6])
    c.rect(3, 27, 44, 28, cw[4])
    c.rect(3, 5, 4, 26, wh[5])
    c.rect(43, 5, 44, 26, cw[4])

    # Painted blue roadway bay interior with subtle asphalt grain (x=5..42, y=5..26)
    c.rect(5, 5, 42, 26, bl[3])
    for y in range(5, 27):
        for x in range(5, 43):
            if (x * 7 + y * 13) % 11 == 0:
                c.px(x, y, tl[3])
            elif (x * 5 + y * 3) % 15 == 0:
                c.px(x, y, bl[4])

    # White stall tick marks along top & bottom borders (3 bike stalls)
    for sx in (17, 30):
        c.vline(sx, 5, 7, wh[5])
        c.vline(sx, 24, 26, cw[4])

    # Stenciled "P" badge in upper-left corner of blue zone (x=7..10, y=7..12)
    c.vline(7, 7, 12, wh[6])
    c.hline(8, 9, 7, wh[6])
    c.hline(8, 9, 9, wh[5])
    c.px(10, 8, wh[5])

    # Crisp White Stenciled Bicycle Pictogram Centered in Zone (x=15..34, y=9..22)
    # Left & right stenciled bicycle wheel rings (cx=19.0, cy=18.0 and cx=30.0, cy=18.0, r=3.4)
    c.ellipse_ring(19.0, 18.0, 3.3, 3.3, wh[6], steps=24)
    c.ellipse_ring(30.0, 18.0, 3.3, 3.3, wh[6], steps=24)
    c.px(19, 18, wh[5])
    c.px(30, 18, wh[5])
    # Stenciled diamond bike frame, seatpost & handlebars
    c.line(19, 18, 23, 13, wh[6])  # seatstay
    c.hline(19, 25, 18, wh[5])     # chainstay
    c.line(23, 12, 25, 18, wh[6])  # seattube
    c.hline(23, 28, 13, wh[6])     # toptube
    c.line(25, 18, 28, 13, wh[5])  # downtube
    c.line(28, 11, 30, 18, wh[6])  # front fork & stem
    c.hline(21, 24, 11, wh[6])     # saddle stencil
    c.hline(27, 29, 10, wh[6])     # handlebar stencil

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w03-trn-bus", 5, 3, "Class C", make_trn_bus),
    ("mc-w03-trn-stp", 4, 3, "Class C", make_trn_stp),
    ("mc-w03-trn-bik", 4, 2, "Class B", make_trn_bik),
    ("mc-w03-trn-sct", 3, 2, "Class B", make_trn_sct),
    ("mc-w03-trn-car", 3, 2, "Class B", make_trn_car),
    ("mc-w03-trn-chg", 2, 2, "Class B", make_trn_chg),
    ("mc-w03-trn-mtr", 2, 2, "Class B", make_trn_mtr),
    ("mc-w03-trn-pms", 1, 2, "Class A", make_trn_pms),
    ("mc-w03-trn-sgn", 1, 3, "Class A", make_trn_sgn),
    ("mc-w03-trn-prk", 3, 2, "Class B (decal)", make_trn_prk),
]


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
    cell_w, cell_h = 380, 400
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC03 Modern Campus - Batch mc03_b04 Campus Shuttle, Bikes & Transit (4x QA | fable-city.json)",
        fill=(235, 232, 242, 255),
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
        stage_zone_h = 296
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
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 41, 56, 255), outline=(112, 118, 144, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w03-", "")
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
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise ValueError(f"{item_id}: failed objectgen_v2 verify: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog(BATCH_KEY, generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
