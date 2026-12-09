#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for J20 batch j20_b05.

Batch: j20_b05 — Summer Nagashi-Somen Chute, Mountain Stream, Camp Deck,
Cedar & Kakigori Bench (10 sprites).
Palette: strictly locked to harness/object-gen-v2/palettes/fable-city.json
(pv=0, av=0, pure_black=0, binary alpha 0 or 255).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Iterable, Sequence

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps(path: Path) -> dict[str, list[RGBA]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


P = load_ramps(PALETTE_PATH)


class Canvas:
    """Strict integer pixel canvas with locked RGBA palette colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf = np.zeros((h, w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y, x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            r, g, b, a = self.buf[y, x]
            return (int(r), int(g), int(b), int(a))
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if y < 0 or y >= self.h:
            return
        xa, xb = sorted((int(x0), int(x1)))
        xa = max(0, xa)
        xb = min(self.w - 1, xb)
        if xa <= xb:
            self.buf[y, xa : xb + 1] = c

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if x < 0 or x >= self.w:
            return
        ya, yb = sorted((int(y0), int(y1)))
        ya = max(0, ya)
        yb = min(self.h - 1, yb)
        if ya <= yb:
            self.buf[ya : yb + 1, x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        xa, xb = sorted((int(x0), int(x1)))
        ya, yb = sorted((int(y0), int(y1)))
        xa, xb = max(0, xa), min(self.w - 1, xb)
        ya, yb = max(0, ya), min(self.h - 1, yb)
        if xa <= xb and ya <= yb:
            self.buf[ya : yb + 1, xa : xb + 1] = c

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        if rx <= 0 or ry <= 0:
            return
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / ry
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                if dx * dx + dy * dy <= 1.0:
                    self.buf[y, x] = c

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA, thick: int = 1) -> None:
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            if thick <= 1:
                self.px(x0, y0, c)
            else:
                r = thick // 2
                for oy in range(-r, thick - r):
                    for ox in range(-r, thick - r):
                        self.px(x0 + ox, y0 + oy, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ground_shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float) -> None:
        c_outer = P["asphalt"][1]
        c_inner = P["asphalt"][0]
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.5, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                d2 = dx * dx + dy * dy
                if d2 <= 0.72:
                    self.buf[y, x] = c_inner
                elif d2 <= 1.0 and ((x + y) % 2 == 0 or d2 <= 0.86):
                    self.buf[y, x] = c_outer

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. jp-j20-nagashi-somen (5x3 = 80x48, Class A)
# ---------------------------------------------------------------------------
def gen_nagashi_somen() -> Canvas:
    c = Canvas(80, 48)
    fol = P["foliage"]
    grn = P["green"]
    strw = P["straw"]
    crm = P["cream"]
    gls = P["glass"]
    tl = P["teal"]
    cw = P["coolwhite"]
    wh = P["white"]
    ced = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    stn = P["stone"]
    nvy = P["navy"]

    # Ground shadows under feed stand, 3 bamboo trestles, dipping stool, and catch tub
    c.ground_shadow_ellipse(9, 41, 6.5, 2.5)
    for tx in (21, 38, 53):
        c.ground_shadow_ellipse(tx, 41, 6.0, 2.3)
    c.ground_shadow_ellipse(30, 43, 6.5, 2.2)
    c.ground_shadow_ellipse(67, 42, 9.0, 3.5)

    # Chute Y baseline gently stepping down left -> right (4 bamboo internode sections)
    def chute_y(x: int) -> int:
        if x < 25:
            return 13
        if x < 38:
            return 14
        if x < 51:
            return 15
        return 16

    # Back legs of the 3 crossed bamboo X-trestles (behind chute, darker & higher)
    trestles = [(21, 13), (38, 14), (53, 15)]
    for xc, yc in trestles:
        # Crossed upper bamboo tripod ears rising 3px above chute back rim
        c.line(xc - 5, yc - 3, xc + 5, 39, fol[1], thick=1)
        c.line(xc - 4, yc - 3, xc + 6, 39, fol[3], thick=1)
        c.px(xc - 5, yc - 3, strw[4])
        c.px(xc - 4, yc - 3, strw[3])
        # Back-right to bottom-left brace leg
        c.line(xc + 4, yc - 3, xc - 5, 38, fol[1], thick=1)
        c.line(xc + 5, yc - 3, xc - 4, 38, fol[2], thick=1)
        c.px(xc + 4, yc - 3, strw[4])
        c.px(xc + 5, yc - 3, strw[3])

    # Left headwater upright green bamboo column & stone base (x=4..12, y=5..41)
    c.rect(4, 36, 12, 40, stn[2])
    c.hline(5, 11, 35, stn[4])
    c.hline(4, 12, 36, stn[3])
    c.hline(4, 12, 40, stn[0])
    # Bamboo vertical water standpipe (x=6..10, y=6..36)
    for y in range(7, 36):
        c.px(6, y, fol[1])
        c.px(7, y, fol[4])
        c.px(8, y, grn[4])
        c.px(9, y, fol[3])
        c.px(10, y, fol[0])
    for ny in (13, 21, 29):
        c.hline(6, 10, ny, fol[5])
        c.hline(6, 10, ny + 1, fol[1])
    # Top 3/4 oval bamboo node cap
    c.hline(7, 9, 5, fol[1])
    c.hline(6, 10, 6, strw[4])
    c.hline(7, 9, 7, strw[2])

    # Main split-green-bamboo flowing noodle chute (x=11..63)
    for x in range(11, 64):
        y0 = chute_y(x)
        # Back outer green rim + split bamboo back pith edge
        c.px(x, y0, fol[1])
        c.px(x, y0 + 1, strw[4] if x % 5 != 0 else strw[3])
        c.px(x, y0 + 2, strw[2])
        # Open 3/4 water channel interior (5px deep!)
        c.px(x, y0 + 3, tl[2])
        c.px(x, y0 + 4, gls[3])
        c.px(x, y0 + 5, gls[4])
        c.px(x, y0 + 6, tl[3])
        # Shimmering horizontal water highlights
        if (x + y0) % 7 in (0, 1, 2):
            c.px(x, y0 + 4, gls[5])
        if (x * 3 + 2) % 11 in (0, 1):
            c.px(x, y0 + 5, cw[5])
        # Front split pith rim
        c.px(x, y0 + 7, crm[5] if x % 4 != 0 else strw[4])
        # Rounded green bamboo outer front cylinder belly (4px tall)
        c.px(x, y0 + 8, fol[5])
        c.px(x, y0 + 9, grn[3])
        c.px(x, y0 + 10, fol[2])
        c.px(x, y0 + 11, fol[0])

    # Left end cap of bamboo chute (x=11)
    y_l = chute_y(11)
    c.vline(10, y_l + 1, y_l + 10, fol[1])
    c.vline(11, y_l + 1, y_l + 8, strw[3])

    # Bamboo culm node joints along the chute
    for nx in (25, 38, 51):
        yn = chute_y(nx)
        c.px(nx, yn + 1, crm[5])
        c.px(nx, yn + 2, strw[3])
        c.px(nx, yn + 7, crm[6])
        c.vline(nx, yn + 8, yn + 10, fol[5])
        c.vline(nx + 1, yn + 8, yn + 11, fol[1])

    # Drifting white somen noodle wisps inside the flowing water!
    noodle_clusters = [(19, 17), (31, 18), (45, 19), (56, 20)]
    for nx, ny in noodle_clusters:
        c.hline(nx, nx + 4, ny, wh[6])
        c.hline(nx + 1, nx + 5, ny + 1, crm[6])
        c.px(nx + 2, ny - 1, wh[5])
        # Tiny chopped green scallion garnish dot
        c.px(nx + 3, ny, grn[4])

    # Angled feeder bamboo spout pouring water into left end of chute (x=9..16, y=9..17)
    for i, sx in enumerate(range(9, 17)):
        sy = 9 + (i // 3)
        c.px(sx, sy, fol[1])
        c.px(sx, sy + 1, fol[5])
        c.px(sx, sy + 2, grn[3])
        c.px(sx, sy + 3, fol[1])
    c.vline(16, 12, 13, strw[4])
    # Sparkling pouring water stream from feeder into chute
    c.vline(16, 13, 17, cw[5])
    c.vline(17, 13, 18, gls[5])
    c.px(15, 17, wh[6])
    c.px(18, 17, cw[4])

    # Front legs of the 3 crossed bamboo X-trestles + black palm-twine lashings
    for xc, yc in trestles:
        # Front-left lower leg coming forward
        c.line(xc - 2, yc + 11, xc - 6, 41, fol[2], thick=1)
        c.line(xc - 1, yc + 11, xc - 5, 41, fol[4], thick=1)
        # Front-right lower leg coming forward
        c.line(xc + 1, yc + 11, xc + 5, 41, fol[4], thick=1)
        c.line(xc + 2, yc + 11, xc + 6, 41, fol[2], thick=1)
        # Upper tips rising slightly in front/side of chute rim with black shuro-nawa rope knot
        c.rect(xc - 2, yc + 9, xc + 2, yc + 12, P["kuro"][1])
        c.px(xc, yc + 10, P["kuro"][3])
        c.px(xc - 4, 34, fol[5])
        c.px(xc + 4, 34, fol[5])

    # Right-side Cedar Water Catch-Tub (oke, x=59..75, y=24..43, Class A cylinder!)
    # Outer dark rim & vertical cedar staves
    for y in range(29, 42):
        for x in range(60, 75):
            dx = (x - 67.0) / 7.5
            # Curved cylinder shading + stave seams
            if x in (60, 74):
                col = wd[0]
            elif x in (63, 67, 71):
                col = wd[2]
            elif dx < -0.35:
                col = ced[5]
            elif dx < 0.25:
                col = ced[4]
            else:
                col = ced[2]
            c.px(x, y, col)
    # Bottom curved tub edge
    c.hline(61, 73, 42, wd[1])
    c.hline(62, 72, 43, wd[0])
    # Two dark braided bamboo/copper hoops around the cedar tub
    for hy in (34, 39):
        c.hline(60, 74, hy, dw[2])
        c.hline(61, 73, hy + 1, dw[1])
        c.hline(62, 66, hy, wd[4])
    # Wide 3/4 elliptical tub top rim & cool water surface (y=24..31, 8px tall ellipse!)
    c.ellipse(67, 28, 8.0, 4.0, wd[1])
    c.ellipse(67, 28, 7.2, 3.3, ced[5])
    c.ellipse(67, 28.3, 6.0, 2.4, tl[2])
    c.ellipse(67, 28.5, 5.2, 1.9, gls[4])
    c.hline(65, 70, 28, gls[6])

    # Round woven bamboo zaru drain basket resting on left half of tub rim (x=60..68, y=25..30)
    c.ellipse(64, 27.5, 4.2, 2.3, strw[1])
    c.ellipse(64, 27.5, 3.4, 1.7, strw[4])
    for zx in range(61, 68):
        for zy in range(26, 29):
            if (zx + zy) % 2 == 0 and c.get(zx, zy) == strw[4]:
                c.px(zx, zy, strw[3])
    # Small white somen mound caught on the zaru
    c.hline(63, 65, 27, wh[6])
    c.px(64, 26, crm[6])

    # Waterfall splash pouring from right end of bamboo chute (x=62..65, y=20..27)
    c.vline(63, 20, 26, gls[5])
    c.vline(64, 21, 27, cw[5])
    c.vline(65, 22, 26, gls[4])
    c.px(62, 25, wh[6])
    c.px(66, 26, cw[5])
    c.px(68, 27, wh[6])

    # Foreground low wooden tray-stool with 2 indigo tsuyu cups & chopsticks (x=24..36, y=34..43)
    # 3/4 wooden top (4px deep) + front edge + legs
    c.rect(24, 35, 36, 38, ced[4])
    c.hline(24, 36, 35, wd[2])
    c.hline(25, 35, 36, ced[5])
    c.hline(24, 36, 39, ced[3])
    c.hline(24, 36, 40, wd[1])
    c.rect(25, 41, 26, 43, wd[2])
    c.rect(34, 41, 35, 43, wd[1])
    # Two indigo soba-choko dipping cups
    for cx0 in (26, 30):
        c.rect(cx0, 33, cx0 + 2, 36, nvy[2])
        c.hline(cx0, cx0 + 2, 33, wh[5])
        c.px(cx0 + 1, 33, dw[2])  # dark soy tsuyu broth inside!
        c.px(cx0, 34, nvy[4])
    # Pair of bamboo chopsticks resting neatly on right side of tray
    c.hline(32, 36, 37, strw[5])
    c.hline(32, 36, 38, strw[4])

    return c


# ---------------------------------------------------------------------------
# 2. jp-j20-river-camp-dck (4x2 = 64x32, Class A)
# ---------------------------------------------------------------------------
def gen_river_camp_dck() -> Canvas:
    c = Canvas(64, 32)
    ced = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    stn = P["stone"]
    ms = P["moss"]
    mid = P["midori"]
    stl = P["steel"]
    red = P["red"]
    yel = P["yellow"]
    org = P["orange"]
    crm = P["cream"]
    blu = P["blue"]

    # Ground contact shadow beneath entire riverside timber deck
    c.rect(4, 28, 60, 30, P["asphalt"][0])
    c.hline(3, 61, 29, P["asphalt"][1])
    c.rect(4, 28, 59, 29, P["asphalt"][0])

    # Four stone/timber deck footing blocks (y=26..29)
    for fx in (6, 22, 39, 55):
        c.rect(fx, 26, fx + 3, 29, stn[2])
        c.vline(fx, 26, 28, stn[4])
        c.vline(fx + 3, 26, 29, stn[0])

    # Strict orthographic 3/4 rectangular riverside timber deck (x=3..60, y=12..26)
    c.frame(3, 12, 60, 26, wd[0])
    # 11px deep 3/4 horizontal cedar plank top plane (y=13..23)
    plank_rows = [(13, 14), (16, 17), (19, 20), (22, 23)]
    for idx, (ya, yb) in enumerate(plank_rows):
        c.hline(4, 59, ya, ced[4] if idx % 2 == 0 else ced[5])
        c.hline(4, 59, yb, ced[3] if idx % 2 == 0 else ced[4])
        if yb + 1 <= 23:
            c.hline(4, 59, yb + 1, wd[2])  # horizontal plank seam
        # Subtle vertical plank butt joints & nail dots
        jx = 18 + (idx * 13) % 28
        c.vline(jx, ya, yb, wd[2])
        c.px(jx - 2, ya, wd[3])
        c.px(jx + 2, yb, wd[3])
    # Sunlit front deck bullnose lip (y=24) + vertical front fascia beam (y=25..26)
    c.hline(4, 59, 24, ced[6])
    c.hline(4, 59, 25, wd[3])
    c.hline(4, 59, 26, wd[1])
    # Left & right vertical clean deck borders
    c.vline(3, 12, 26, wd[1])
    c.vline(60, 12, 26, wd[0])

    # Cast shadows of chairs & camp table on the timber deck planks
    c.rect(8, 17, 21, 21, wd[2])
    c.rect(25, 18, 39, 22, wd[2])
    c.rect(43, 17, 56, 21, wd[2])

    def draw_camp_chair(x0: int, towel: bool = False) -> None:
        # Folding aluminum frame back & front legs (3/4 depth offset: back=y18, front=y21)
        c.vline(x0 + 2, 13, 18, stl[2])
        c.vline(x0 + 11, 13, 18, stl[1])
        # Front legs & X-brace
        c.vline(x0 + 1, 12, 21, stl[4])
        c.vline(x0 + 12, 12, 21, stl[3])
        c.line(x0 + 2, 16, x0 + 11, 20, stl[2])
        c.line(x0 + 11, 16, x0 + 2, 20, stl[3])
        # Top wooden stretcher bar of backrest
        c.hline(x0 + 1, x0 + 12, 3, wd[1])
        c.hline(x0 + 2, x0 + 11, 4, ced[5])
        # Taut olive-green canvas backrest (y=5..11)
        c.rect(x0 + 2, 5, x0 + 11, 11, ms[3])
        c.vline(x0 + 2, 5, 11, ms[1])
        c.vline(x0 + 11, 5, 11, ms[1])
        c.rect(x0 + 3, 5, x0 + 8, 9, ms[4])
        c.hline(x0 + 3, x0 + 10, 11, ms[2])
        # Center canvas seam stitch detail
        c.hline(x0 + 4, x0 + 9, 8, mid[3])
        # 3/4 horizontal olive canvas seat plane (4px deep: y=12..15) + front edge (y=16)
        c.rect(x0 + 2, 12, x0 + 11, 15, ms[3])
        c.hline(x0 + 3, x0 + 10, 12, ms[2])
        c.hline(x0 + 3, x0 + 9, 13, ms[4])
        c.hline(x0 + 2, x0 + 11, 15, mid[4])
        c.hline(x0 + 2, x0 + 11, 16, ms[1])
        # Natural wood flat armrests on left & right (3/4 top strip!)
        c.rect(x0, 10, x0 + 2, 13, ced[5])
        c.vline(x0, 10, 13, wd[2])
        c.px(x0 + 1, 10, ced[6])
        c.rect(x0 + 11, 10, x0 + 13, 13, ced[4])
        c.vline(x0 + 13, 10, 13, wd[1])
        c.px(x0 + 12, 10, ced[5])

        if towel:
            # Neatly folded striped camp towel draped over upper-right backrest corner
            c.rect(x0 + 7, 3, x0 + 11, 8, crm[5])
            c.hline(x0 + 7, x0 + 11, 3, crm[6])
            c.hline(x0 + 7, x0 + 11, 6, blu[4])
            c.hline(x0 + 7, x0 + 11, 8, crm[3])
            c.vline(x0 + 11, 4, 8, crm[2])

    # Left & Right unmanned olive canvas camp chairs
    draw_camp_chair(7, towel=False)
    draw_camp_chair(43, towel=True)

    # Center Folding Roll-Top Wooden Camp Table (x=25..38, y=11..22)
    # Folding steel X-legs under table
    c.line(27, 16, 36, 21, stl[2])
    c.line(36, 16, 27, 21, stl[3])
    c.vline(26, 16, 22, stl[4])
    c.vline(37, 16, 22, stl[2])
    # 5px deep 3/4 slatted roll-top wood tabletop (y=11..15) + front trim (y=16)
    c.rect(25, 11, 38, 15, ced[4])
    c.frame(25, 11, 38, 15, wd[2])
    for sx in range(26, 38):
        col = ced[5] if sx % 2 == 0 else ced[4]
        c.vline(sx, 12, 14, col)
    c.hline(26, 37, 15, ced[6])
    c.hline(25, 38, 16, wd[1])

    # Glowing Camp Gas/LED Lantern on left of table (x=27..31, y=4..13)
    c.hline(28, 30, 3, stl[3])  # wire bail handle top
    c.px(27, 4, stl[3])
    c.px(31, 4, stl[2])
    # Crimson enameled ventilator hood (y=5..6)
    c.hline(28, 30, 5, red[4])
    c.hline(27, 31, 6, red[3])
    # Glowing amber glass globe (y=7..10)
    c.rect(28, 7, 30, 10, yel[4])
    c.px(29, 8, yel[5])
    c.px(29, 9, wh_or := P["white"][6])
    c.vline(27, 7, 10, org[3])
    c.vline(31, 7, 10, org[2])
    # Brass/red fount tank base (y=11..12)
    c.hline(27, 31, 11, red[3])
    c.hline(27, 31, 12, red[1])
    c.px(28, 11, red[4])

    # Stainless camp mug on right of table (x=34..37, y=10..13)
    c.rect(34, 10, 36, 13, stl[5])
    c.vline(36, 10, 13, stl[3])
    c.hline(34, 36, 10, stl[6])
    c.px(35, 10, dw[3])  # hot coffee inside
    c.px(37, 11, stl[4])  # cup handle
    c.px(37, 12, stl[3])

    return c


# ---------------------------------------------------------------------------
# 3. jp-j20-beach-umb-mat (4x3 = 64x48, Class A)
# ---------------------------------------------------------------------------
def gen_beach_umb_mat() -> Canvas:
    c = Canvas(64, 48)
    strw = P["straw"]
    crm = P["cream"]
    blu = P["blue"]
    nvy = P["navy"]
    cw = P["coolwhite"]
    wh = P["white"]
    stl = P["steel"]
    ced = P["cedar"]
    wd = P["wood"]
    red = P["red"]
    fol = P["foliage"]
    gls = P["glass"]
    yel = P["yellow"]

    # Ground contact shadow beneath the woven straw goza mat
    c.rect(6, 43, 59, 45, P["asphalt"][0])
    c.hline(5, 60, 44, P["asphalt"][1])

    # Strict orthographic 3/4 rectangular woven straw mat (x=5..58, y=24..43)
    c.frame(5, 24, 58, 43, wd[1])
    # Left & right patterned indigo cotton brocade hems (heri, x=6..8 & x=55..57)
    for y in range(25, 43):
        for hx in (6, 7, 8):
            c.px(hx, y, blu[3] if (hx + y) % 2 == 0 else nvy[2])
        for hx in (55, 56, 57):
            c.px(hx, y, blu[2] if (hx + y) % 2 == 0 else nvy[1])

    # Rush-straw weave interior (x=9..54, y=25..42) with cool umbrella cast shadow!
    sh_cx, sh_cy, sh_rx, sh_ry = 24.5, 33.5, 14.5, 6.8
    for y in range(25, 43):
        for x in range(9, 55):
            d2 = ((x - sh_cx) / sh_rx) ** 2 + ((y - sh_cy) / sh_ry) ** 2
            weave = ((x // 3) + y) % 3
            if d2 <= 0.85:
                # Cool shaded straw directly beneath parasol canopy
                col = strw[1] if weave == 0 else (strw[2] if weave == 1 else crm[1])
            elif d2 <= 1.05:
                col = strw[2] if weave == 0 else strw[3]
            else:
                # Sunlit golden summer straw
                col = strw[4] if weave == 0 else (strw[5] if weave == 1 else crm[4])
            c.px(x, y, col)
    # Crisp front woven mat thickness (y=42..43)
    c.hline(6, 57, 42, strw[3])
    c.hline(9, 36, 42, strw[2])
    c.hline(5, 58, 43, strw[0])

    # Props on the mat (100% unmanned):
    # 1) Woven beach tote basket bag on sunlit right side (x=42..53, y=23..37, Class A)
    c.rect(42, 36, 54, 38, strw[1])  # bag shadow on mat
    # Arched navy shoulder straps (back strap + front strap)
    c.hline(45, 49, 21, nvy[2])
    c.vline(45, 22, 25, nvy[2])
    c.vline(49, 22, 25, nvy[2])
    # 4px 3/4 open top plane of tote bag (y=24..27)
    c.rect(42, 24, 52, 27, wd[2])
    c.frame(42, 24, 52, 27, wd[1])
    # Rolled sky-blue beach towel & yellow sunscreen peeking out of tote top!
    c.rect(43, 24, 47, 26, blu[4])
    c.hline(44, 46, 24, blu[5])
    c.rect(49, 23, 51, 26, yel[4])
    c.px(50, 22, wh[6])
    # Woven basket front elevation (y=28..35) + navy canvas bottom base (y=35..36)
    for y in range(28, 35):
        for x in range(42, 53):
            if x == 42:
                col = ced[2]
            elif x == 52:
                col = wd[1]
            else:
                col = ced[5] if (x + y) % 2 == 0 else strw[3]
            c.px(x, y, col)
    c.rect(42, 35, 52, 36, nvy[2])
    c.hline(43, 48, 35, nvy[3])
    # Front navy handle loop attached to front face
    c.vline(45, 27, 30, nvy[3])
    c.vline(49, 27, 30, nvy[2])

    # 2) Round white summer plate with watermelon slice & chilled Ramune bottle (x=30..39, y=31..39)
    c.ellipse(34, 36.5, 4.2, 2.2, cw[2])
    c.ellipse(34, 36.2, 3.6, 1.8, wh[6])
    # Red watermelon wedge + green rind
    c.hline(32, 35, 36, fol[4])
    c.hline(32, 35, 35, red[4])
    c.hline(33, 34, 34, red[5])
    c.px(34, 35, wd[0])  # tiny seed
    # Chilled cyan glass Ramune bottle standing beside plate (x=38..40, y=30..37)
    c.rect(38, 32, 40, 37, gls[4])
    c.vline(38, 32, 36, gls[6])
    c.vline(40, 33, 37, gls[2])
    c.rect(38, 30, 39, 31, blu[4])
    c.px(39, 30, cw[5])

    # 3) Pair of red-strap summer beach sandals parked near front-left (x=10..17, y=37..41)
    for sx in (10, 14):
        c.rect(sx, 37, sx + 2, 40, strw[4])
        c.hline(sx, sx + 2, 41, wd[1])
        c.hline(sx, sx + 2, 38, red[4])
        c.px(sx + 1, 37, red[5])

    # Umbrella pole & base collar planted on the mat (x=23..26, y=20..35)
    c.ellipse(24.5, 34.5, 3.2, 1.6, cw[1])
    c.ellipse(24.5, 34.0, 2.5, 1.2, cw[4])
    for y in range(20, 35):
        c.px(23, y, stl[2])
        c.px(24, y, stl[6])
        c.px(25, y, stl[4])
        c.px(26, y, stl[1])

    # Blue-and-White Striped 7-Gore Domed Summer Parasol Canopy (x=5..44, y=2..22)
    cx = 24.5
    rx = 19.5
    # Under-canopy dark hollow shadow first so front valance overhangs cleanly
    c.ellipse(cx, 19.5, 18.2, 3.0, nvy[0])

    # 7 spherical meridian gore panels aligned directly with 7 scalloped valance hangs!
    n_gores = 7
    for y in range(3, 22):
        # Horizontal radius of canopy dome at row y
        t_y = max(0.0, (y - 3.5) / 15.5)
        row_rx = rx * math.sin(min(1.0, math.sqrt(t_y)) * (math.pi / 2.0))
        if y >= 17:
            row_rx = rx
        if row_rx < 1.2:
            continue

        for x in range(5, 45):
            u = (x - cx) / row_rx  # -1..+1 across dome width at this y!
            if abs(u) > 1.0:
                continue

            dx_full = (x - cx) / rx
            top_y = 3.6 + 9.6 * (dx_full * dx_full)
            # 7 crisp valance scallops synced with u in [-1, 1]
            gore_f = (u + 1.0) * 0.5 * n_gores  # 0..7
            gore_idx = min(n_gores - 1, max(0, int(math.floor(gore_f))))
            gore_frac = gore_f - gore_idx  # 0..1 within this gore panel
            arch = 1.4 * math.sin(gore_frac * math.pi)  # rounded hang per gore!
            bot_y = 18.4 + 1.6 * (1.0 - dx_full * dx_full) + arch
            if y < top_y or y > bot_y:
                continue

            is_blue = (gore_idx % 2 == 0)
            on_rib = (gore_frac < 0.09 or gore_frac > 0.91) and y >= 6
            light = -0.52 * u - 0.42 * ((y - 10.5) / 9.0)
            is_valance = (y >= bot_y - 2.3)

            if is_blue:
                if is_valance:
                    col = blu[2] if u > 0.15 else blu[3]
                elif light > 0.24:
                    col = blu[5]
                elif light > -0.06:
                    col = blu[4]
                elif light > -0.34:
                    col = blu[3]
                else:
                    col = blu[2]
                if on_rib and not is_valance:
                    col = blu[2] if light > 0 else blu[1]
            else:
                if is_valance:
                    col = cw[3] if u > 0.15 else wh[5]
                elif light > 0.20:
                    col = wh[6]
                elif light > -0.08:
                    col = wh[5]
                elif light > -0.34:
                    col = cw[4]
                else:
                    col = cw[2]
                if on_rib and not is_valance:
                    col = cw[3] if light > 0 else cw[1]

            # Clean material-locked outer dome contour & valance crease line
            if y <= top_y + 0.85 or abs(u) >= 0.95:
                col = blu[1] if is_blue else cw[1]
            elif abs(y - (bot_y - 2.4)) < 0.52:
                col = blu[1] if is_blue else cw[2]

            c.px(x, y, col)

    # Top silver finial cap at parasol crown (x=23..26, y=2..4)
    c.hline(24, 25, 2, stl[5])
    c.hline(23, 26, 3, wh[6])
    c.hline(24, 25, 4, stl[3])

    return c


# ---------------------------------------------------------------------------
# 4. jp-j20-stream-wood-br (4x2 = 64x32, Class A)
# ---------------------------------------------------------------------------
def gen_stream_wood_br() -> Canvas:
    c = Canvas(64, 32)
    ced = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    strw = P["straw"]
    crm = P["cream"]
    stn = P["stone"]
    ibu = P["ibushi"]
    kaw = P["kawara"]
    ms = P["moss"]
    tl = P["teal"]
    gls = P["glass"]
    cw = P["coolwhite"]

    # Flowing clear mountain stream underneath bridge center (x=8..55, y=21..30)
    for y in range(22, 30):
        for x in range(8, 56):
            dist_edge = min(x - 8, 55 - x)
            if dist_edge < 2 and (y < 24 or y > 28):
                continue
            if y <= 24:
                col = tl[0]  # deep bridge under-shadow on water
            elif y <= 26:
                col = tl[2] if (x + y) % 5 != 0 else gls[3]
            elif y <= 28:
                col = gls[4] if (x * 2 + y) % 6 != 0 else tl[3]
            else:
                col = tl[2]
            c.px(x, y, col)
    # Crisp white stream riffles & foam around center boulder pier
    for rx, ry in [(14, 26), (18, 28), (24, 27), (38, 27), (44, 26), (48, 28)]:
        c.hline(rx, rx + 3, ry, gls[6])
        c.px(rx + 1, ry, cw[5])

    # Central river boulder support pier under bridge beams (x=28..35, y=22..29)
    c.ellipse(31.5, 26.0, 4.2, 3.0, kaw[1])
    c.ellipse(31.5, 25.5, 3.5, 2.3, ibu[3])
    c.hline(30, 33, 24, ibu[5])
    c.hline(27, 36, 29, cw[5])  # water splash line around pier base
    c.px(28, 28, gls[5])
    c.px(35, 28, gls[5])

    # Left & Right mossy stone riverbank abutments (x=1..10 & x=53..62, y=10..29)
    def draw_stone_bank(x0: int, x1: int, left_side: bool) -> None:
        cx_b = (x0 + x1) / 2.0
        c.ground_shadow_ellipse(cx_b, 28.5, 5.2, 2.0)
        # Organic clustered riverbank boulders supporting the bridge ends
        c.ellipse(cx_b, 20.5, 5.0, 7.2, kaw[1])
        c.ellipse(cx_b, 19.8, 4.3, 6.4, kaw[2])
        c.ellipse(cx_b - 0.3, 15.2, 3.8, 2.8, ibu[5])  # 3/4 flat top boulder shelf
        c.hline(x0 + 2, x1 - 2, 13, ibu[6])
        # Lower companion riverside boulder & emerald moss tufts
        bx = x0 + 3.0 if left_side else x1 - 3.0
        c.ellipse(bx, 24.5, 3.2, 3.0, stn[1])
        c.ellipse(bx, 24.0, 2.5, 2.2, stn[4])
        c.px(int(bx - 1), 23, stn[5])
        c.ellipse(cx_b + (0.8 if left_side else -0.8), 14.5, 2.2, 1.3, ms[3])
        c.px(int(cx_b), 14, ms[4])
        c.hline(x0 + 2, x0 + 5, 19, ms[2])

    draw_stone_bank(1, 10, True)
    draw_stone_bank(53, 62, False)

    # Longitudinal round timber stringer log beams underneath planks (x=6..57, y=20..24)
    c.hline(6, 57, 21, dw[2])
    c.hline(5, 58, 22, wd[3])
    c.hline(5, 58, 23, wd[2])
    c.hline(6, 57, 24, dw[1])
    # Round log end cuts visible on left & right ends
    for lx in (5, 58):
        c.rect(lx, 21, lx + (1 if lx == 5 else 0), 23, crm[3])
        c.px(lx, 22, ced[4])

    # 3/4 Walkable Rustic Plank Deck (10 cross-laid rough timber planks, x=6..57, y=10..20)
    for i in range(10):
        px0 = 7 + i * 5
        px1 = px0 + 3
        # Slight natural rustic plank length variation (±1px at back edge)
        ya = 10 + (i % 2)
        yb = 20
        # Dark gap between planks
        if i > 0:
            c.vline(px0 - 1, ya, yb, dw[1])
        # Plank 3/4 top surface (10px deep!)
        tone_hi = ced[5] if i % 3 != 1 else wd[5]
        tone_mid = ced[4] if i % 3 != 1 else wd[4]
        tone_sh = ced[3] if i % 3 != 1 else wd[3]
        c.rect(px0, ya, px1, yb - 1, tone_mid)
        c.vline(px0, ya + 1, yb - 2, tone_hi)
        c.vline(px1, ya + 1, yb - 2, tone_sh)
        c.hline(px0, px1, ya, wd[1])  # back edge of plank
        # Wood grain & peg dots
        c.px(px0 + 1, ya + 2, dw[3])
        c.px(px0 + 2, yb - 3, dw[3])
        c.vline(px0 + 2, ya + 4, ya + 6, tone_sh)
        # Crisp sunlit front plank thickness lip (y=20) + dark soffit shadow (y=21)
        c.hline(px0, px1, 20, ced[6] if i % 2 == 0 else ced[5])
        c.hline(px0, px1, 21, dw[1])

    # Low front rustic curb/guard log lashed along front edge of planks (x=7..56, y=18..19)
    c.hline(7, 56, 18, ced[5])
    c.hline(7, 56, 19, wd[2])
    for kx in (9, 31, 53):
        c.rect(kx, 18, kx + 1, 19, strw[4])  # hemp rope tie

    # Back Single Rope Handrail on 3 Sturdy Rustic Timber Posts (y=2..12)
    posts_x = [8, 30, 52]
    # Draw sagging braided hemp rope first between posts so knots wrap cleanly over posts
    for seg_a, seg_b in [(9, 31), (31, 53)]:
        span = seg_b - seg_a
        for x in range(seg_a, seg_b + 1):
            t = (x - seg_a) / span
            sag = int(round(3.2 * 4.0 * t * (1.0 - t)))  # dips 3px at mid-span!
            ry = 4 + sag
            c.px(x, ry, strw[5])
            c.px(x, ry + 1, strw[2] if x % 2 == 0 else strw[3])
            # Subtle rope shadow on back of bridge planks
            if 11 <= ry + 6 <= 14:
                c.px(x, 12, wd[2])

    for px0 in posts_x:
        # Post body (3px wide x 10px tall, y=2..12)
        c.rect(px0, 3, px0 + 2, 12, wd[3])
        c.vline(px0, 3, 11, ced[5])
        c.vline(px0 + 2, 3, 12, dw[2])
        # 3/4 oval cut-wood post cap (y=2..3)
        c.hline(px0, px0 + 2, 2, crm[4])
        c.px(px0 + 1, 2, crm[5])
        c.hline(px0, px0 + 2, 3, ced[4])
        # Braided hemp rope knot wrapped around post at y=4..5
        c.hline(px0, px0 + 2, 4, strw[5])
        c.hline(px0, px0 + 2, 5, strw[3])
        c.hline(px0, px0 + 2, 12, dw[1])

    return c


# ---------------------------------------------------------------------------
# 5. jp-j20-river-cairn-st (3x2 = 48x32, Class B)
# ---------------------------------------------------------------------------
def gen_river_cairn_st() -> Canvas:
    c = Canvas(48, 32)
    kaw = P["kawara"]
    ibu = P["ibushi"]
    stn = P["stone"]
    ms = P["moss"]
    fol = P["foliage"]
    grn = P["green"]
    yel = P["yellow"]
    crm = P["cream"]

    # Ground contact shadow
    c.ground_shadow_ellipse(24, 27.5, 19.0, 3.0)

    # Streamside summer grass tufts (back-left & right, drawn behind boulders)
    left_blades = [(4, 24, 3, 15), (6, 24, 5, 12), (8, 24, 7, 14), (9, 23, 11, 13)]
    right_blades = [(36, 25, 35, 15), (38, 25, 39, 12), (40, 25, 42, 14), (42, 26, 44, 17)]
    for idx, (x0, y0, x1, y1) in enumerate(left_blades + right_blades):
        col = fol[4] if idx % 2 == 0 else grn[3]
        c.line(x0, y0, x1, y1, col)
        c.px(x1, y1, fol[5])
        c.px(x0, y0, fol[1])
    # Tiny golden streamside wildflower buds
    c.px(5, 12, yel[5])
    c.px(6, 13, yel[3])
    c.px(39, 12, yel[5])
    c.px(42, 14, yel[4])

    # Right companion smooth river boulder (x=28..42, y=18..27)
    c.ellipse(35.0, 23.0, 7.2, 4.5, kaw[1])
    c.ellipse(35.0, 22.6, 6.4, 3.8, kaw[3])
    c.ellipse(34.2, 21.0, 4.8, 2.2, ibu[5])  # 3/4 sunlit top plane
    c.hline(32, 36, 20, ibu[6])
    c.hline(30, 40, 27, kaw[0])

    # Main broad flat-topped river pedestal boulder (x=6..31, y=15..28)
    # Outer silhouette & shaded wet stone belly
    c.ellipse(18.5, 22.0, 12.5, 6.0, kaw[0])
    c.ellipse(18.5, 21.8, 11.7, 5.3, kaw[2])
    c.ellipse(18.5, 21.0, 11.2, 4.6, ibu[3])
    # Broad smooth 3/4 sunlit flat top plane (y=16..21, 6px deep!)
    c.ellipse(18.2, 18.8, 9.8, 3.0, ibu[5])
    c.ellipse(17.2, 18.2, 7.8, 2.1, ibu[6])
    c.hline(12, 22, 17, ibu[7])
    # Subtle mineral striation & moss cushion on right shoulder of main boulder
    c.hline(10, 15, 21, ibu[4])
    c.hline(23, 27, 20, ms[3])
    c.hline(24, 28, 21, ms[2])
    c.px(25, 19, ms[4])
    # Shaded lower rock face & water-worn crevices
    c.hline(9, 27, 25, kaw[2])
    c.hline(11, 26, 26, kaw[1])

    # Foreground small water-worn river cobbles
    c.ellipse(9.5, 26.0, 3.6, 2.0, stn[1])
    c.ellipse(9.3, 25.7, 2.8, 1.4, stn[4])
    c.px(8, 25, stn[6])

    c.ellipse(27.0, 26.8, 3.2, 1.8, kaw[1])
    c.ellipse(26.8, 26.5, 2.4, 1.2, ibu[4])
    c.px(26, 26, ibu[6])

    # Contact shadow of cairn onto the flat sunlit boulder top
    c.ellipse(19.5, 17.8, 5.8, 1.5, ibu[3])
    c.hline(15, 24, 17, kaw[2])

    # Delicately balanced 5-stone wishing cairn (x=13..24, y=3..17)
    # Stone 1 (wide flat river slate base: 12x4 px, y=14..17)
    c.ellipse(18.5, 15.6, 5.6, 2.0, kaw[1])
    c.ellipse(18.3, 15.3, 4.8, 1.5, kaw[4])
    c.hline(15, 20, 14, kaw[6])

    # Stone 2 (warm pale tan river pebble: 9x3.5 px, y=11..14)
    c.ellipse(18.8, 12.6, 4.4, 1.8, stn[2])
    c.ellipse(18.6, 12.3, 3.6, 1.3, stn[5])
    c.hline(16, 20, 11, stn[6])

    # Stone 3 (cool blue-grey smooth pebble: 7x3 px, y=8..10)
    c.ellipse(18.3, 9.4, 3.4, 1.5, ibu[2])
    c.ellipse(18.1, 9.2, 2.7, 1.1, ibu[5])
    c.hline(16, 19, 8, ibu[7])

    # Stone 4 (warm cream-grey oval stone slightly offset: 5x3 px, y=5..7)
    c.ellipse(18.7, 6.5, 2.5, 1.4, stn[2])
    c.hline(17, 20, 6, stn[5])
    c.hline(17, 19, 5, crm[5])

    # Stone 5 (delicate tiny top capstone: 3x2 px, y=3..4)
    c.hline(17, 19, 4, ibu[4])
    c.hline(17, 19, 3, ibu[7])
    c.px(19, 4, ibu[2])

    # Tiny foreground grass shoots wrapping base
    c.line(13, 28, 12, 25, fol[3])
    c.px(12, 25, fol[5])
    c.line(33, 28, 34, 25, grn[3])
    c.px(34, 25, fol[5])

    return c


# ---------------------------------------------------------------------------
# 6. jp-j20-summer-cedar-t (3x4 = 48x64, Class B, tree-boulevard)
# ---------------------------------------------------------------------------
def gen_summer_cedar_t() -> Canvas:
    c = Canvas(48, 64)
    fol = P["foliage"]
    grn = P["green"]
    tl = P["teal"]
    mid = P["midori"]
    brk = P["brick"]
    ced = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    ms = P["moss"]

    # 2-tier opaque ground shadow beneath boulevard-scale mountain cedar
    c.ground_shadow_ellipse(24.5, 58.0, 16.5, 4.0)

    # Straight, fibrous reddish-brown Japanese Cedar (Sugi) trunk & buttress roots (y=38..60)
    for y in range(38, 56):
        # Slight natural taper from 8px wide mid-trunk to 12px wide at root crown
        spread = max(0, (y - 48) // 2)
        xl = 20 - spread
        xr = 27 + spread
        for x in range(xl, xr + 1):
            rel = (x - xl) / max(1, (xr - xl))
            # Fibrous vertical cedar bark striations
            stripe = (x * 3 + (y // 5)) % 4
            if x == xl:
                col = wd[1]
            elif x == xr:
                col = dw[0]
            elif rel < 0.30:
                col = ced[4] if stripe != 0 else brk[4]
            elif rel < 0.58:
                col = brk[3] if stripe % 2 == 0 else ced[2]
            elif rel < 0.82:
                col = brk[2] if stripe != 1 else wd[2]
            else:
                col = brk[1]
            c.px(x, y, col)

    # Flared gnarled cedar buttress root toes (y=55..60)
    roots = [
        (14, 59, 19, 54, ced[3], brk[2]),
        (18, 60, 22, 55, brk[3], brk[1]),
        (25, 60, 25, 55, brk[2], wd[1]),
        (33, 59, 28, 54, brk[1], dw[1]),
    ]
    for rx0, ry0, rx1, ry1, c_hi, c_lo in roots:
        c.line(rx0, ry0, rx1, ry1, c_lo, thick=2)
        c.line(rx0, ry0 - 1, rx1, ry1 - 1, c_hi, thick=1)
    # Velvet green forest moss patches on root knuckles
    for mx, my in [(16, 57), (17, 58), (20, 58), (21, 59), (28, 57), (29, 58)]:
        c.px(mx, my, ms[3] if (mx + my) % 2 == 0 else ms[4])
        c.px(mx, my + 1, ms[2])

    # Multi-clustered Japanese Mountain Cedar (Sugi) evergreen foliage!
    # Built from 4 overlapping pyramidal-domed bough tiers (16 distinct needle clusters, NO lollipop!)
    def draw_cedar_bough(cx: float, cy: float, rx: float, ry: float, tier_bias: int = 0) -> None:
        x0 = max(1, int(math.floor(cx - rx - 2)))
        x1 = min(46, int(math.ceil(cx + rx + 2)))
        y0 = max(1, int(math.floor(cy - ry - 2)))
        y1 = min(48, int(math.ceil(cy + ry + 2)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / ry
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                # Serrated conifer needle silhouette modulation (no smooth plastic circles!)
                ang_k = int((x * 7 + y * 3) % 5)
                jag = -0.10 if ang_k == 0 else (0.08 if ang_k == 2 else 0.0)
                # Conifer boughs droop slightly at outer tips and Sweep horizontally
                droop = 0.12 * (dx * dx)
                d2 = dx * dx + (dy - droop) * (dy - droop) + jag
                if d2 > 1.0:
                    continue

                # Top-left sun + clustered internal needle clump pockets (2~4px needle tufts)
                clump = (((x // 2) * 5 + (y // 2) * 3) % 4) * 0.08
                light = -0.45 * dx - 0.62 * dy + 0.08 * tier_bias - clump

                if d2 > 0.84 and dy > 0.15:
                    col = fol[0]  # crisp dark evergreen underside silhouette
                elif dy > 0.52:
                    col = tl[0] if dx > 0 else fol[1]
                elif light > 0.36:
                    col = fol[5] if (x + y) % 3 != 0 else fol[6]
                elif light > 0.14:
                    col = fol[4] if (x // 2 + y) % 2 == 0 else grn[3]
                elif light > -0.10:
                    col = grn[2] if (x + y // 2) % 2 == 0 else fol[3]
                elif light > -0.32:
                    col = fol[2] if (x + y) % 2 == 0 else tl[1]
                else:
                    col = fol[1] if dx < 0.2 else tl[0]
                c.px(x, y, col)

        # Crisp upward/outward serrated cedar needle tips along upper-left & side rims
        for k in range(-int(rx) + 1, int(rx), 3):
            tx = int(round(cx + k))
            ty = int(round(cy - ry * math.sqrt(max(0.0, 1.0 - (k / rx) ** 2))))
            if 1 <= tx <= 46 and 1 <= ty <= 46:
                tip_c = fol[5] if k <= 1 else (grn[3] if k <= 4 else fol[2])
                c.px(tx, ty, tip_c)
                if k % 2 == 0 and ty - 1 >= 1:
                    c.px(tx, ty - 1, fol[4] if k <= 0 else fol[2])

    # Deep interior core shadow & glimpses of inner reddish cedar limbs
    c.ellipse(24.0, 26.5, 13.5, 17.5, fol[0])
    c.ellipse(23.5, 34.5, 16.5, 10.0, tl[0])
    c.line(23, 39, 17, 29, brk[2], thick=2)
    c.line(24, 37, 31, 27, wd[2], thick=2)

    # Rich asymmetric multi-clustered Japanese Mountain Cedar (Sugi) foliage!
    # 15 organic overlapping bough clusters at staggered heights & widths (zero horizontal banding!)
    bough_clusters = [
        # Lowest asymmetrical sweeping boughs (left droops lower, right reaches wider)
        (10.5, 38.5, 7.2, 5.4, -1),
        (36.8, 36.8, 7.6, 5.5, -2),
        (18.5, 41.0, 7.5, 5.2, -1),
        (29.8, 39.8, 7.4, 5.0, -2),
        # Lower-mid lush bough pockets
        (9.8, 29.8, 6.8, 5.2, 0),
        (37.2, 28.2, 7.0, 5.0, -1),
        (27.5, 31.8, 7.8, 5.4, -1),
        (17.2, 31.0, 7.6, 5.4, 0),
        # Upper-mid staggered evergreen clouds
        (13.2, 21.2, 6.8, 5.0, 1),
        (33.5, 20.4, 6.8, 4.8, 0),
        (24.8, 23.5, 7.6, 5.2, 0),
        (19.5, 18.8, 6.8, 4.8, 1),
        # Upper crown & majestic multi-tufted cedar spire
        (17.5, 12.2, 5.8, 4.6, 1),
        (29.2, 12.8, 5.8, 4.5, 0),
        (23.2, 7.8, 5.6, 4.8, 2),
    ]
    for idx, (bcx, bcy, brx, bry, bias) in enumerate(bough_clusters):
        # Cast deep conifer bough pocket shadow directly beneath each overlapping cluster
        if idx >= 4:
            c.ellipse(bcx + 0.6, bcy + bry * 0.68, brx * 0.78, bry * 0.42, fol[0])
        draw_cedar_bough(bcx, bcy, brx, bry, tier_bias=bias)

    # Glimpses of reddish-brown cedar inner branch forks inside deep canopy clefts
    for bx, by in [(16, 35), (17, 35), (29, 34), (30, 34), (22, 26), (23, 26)]:
        c.px(bx, by, brk[2] if bx % 2 == 0 else wd[2])

    # Spire apex needle tufts (y=2..5)
    c.hline(21, 24, 3, fol[5])
    c.hline(22, 23, 2, fol[6])
    c.px(25, 3, grn[3])

    # Extra crisp sunlit top-left needle micro-clusters & deep organic bough shadow pockets
    sun_tufts = [
        (19, 6), (14, 10), (10, 19), (7, 28), (7, 37),
        (17, 17), (15, 28), (16, 38), (23, 21), (26, 29),
    ]
    for sx, sy in sun_tufts:
        c.hline(sx, sx + 2, sy, fol[5])
        c.px(sx + 1, sy - 1, fol[6])

    shadow_notches = [
        (14, 35), (24, 36), (32, 33), (15, 25), (28, 26), (21, 15), (27, 16),
    ]
    for nx, ny in shadow_notches:
        c.hline(nx, nx + 2, ny, fol[0])
        c.px(nx + 1, ny + 1, tl[0])

    return c


# ---------------------------------------------------------------------------
# 7. jp-j20-kakigori-bnch (3x3 = 48x48, Class A)
# ---------------------------------------------------------------------------
def gen_kakigori_bnch() -> Canvas:
    c = Canvas(48, 48)
    ced = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    stn = P["stone"]
    red = P["red"]
    pnk = P["pink"]
    blu = P["blue"]
    cw = P["coolwhite"]
    wh = P["white"]
    fol = P["foliage"]
    strw = P["straw"]
    gls = P["glass"]
    yel = P["yellow"]

    # Ground shadows under shelter posts & summer rest bench
    c.ground_shadow_ellipse(6.0, 43.0, 4.0, 1.8)
    c.ground_shadow_ellipse(30.0, 43.5, 15.0, 2.5)

    # Left & Right stone post plinths + weathered cedar shelter posts (x=4..6 & x=41..43)
    for px0 in (4, 41):
        # Stone plinth base (y=40..43)
        c.rect(px0 - 1, 40, px0 + 3, 43, stn[3])
        c.hline(px0 - 1, px0 + 3, 40, stn[5])
        c.hline(px0 - 1, px0 + 3, 43, stn[0])
        # Vertical cedar timber post (y=11..39)
        c.vline(px0, 11, 39, ced[4])
        c.vline(px0 + 1, 11, 39, wd[4])
        c.vline(px0 + 2, 11, 39, wd[1])

    # Back upper horizontal tie-beam & diagonal corner braces (y=12..17)
    c.rect(7, 12, 40, 14, wd[2])
    c.hline(7, 40, 14, wd[1])
    c.line(7, 17, 10, 14, wd[3])
    c.line(40, 17, 37, 14, wd[2])

    # 3/4 Pitched Wooden Plank Sun-Shade Eaves Roof (x=2..45, y=3..11, Class A!)
    c.hline(3, 44, 3, wd[1])  # back roof ridge
    # 6px deep visible 3/4 sloped cedar plank roof top plane (y=4..9)
    for y in range(4, 10):
        tone = ced[5] if y <= 6 else ced[4]
        c.hline(2, 45, y, tone)
    # Vertical wooden batten ribs across the 3/4 roof plane
    for rx in range(5, 44, 6):
        c.vline(rx, 4, 9, ced[6])
        c.vline(rx + 1, 4, 9, wd[2])
    c.vline(2, 4, 10, wd[2])
    c.vline(45, 4, 10, wd[0])
    # Crisp 1px bright front fascia lip (y=10) + 1px dark under-eave shadow (y=11)
    c.hline(2, 45, 10, ced[6])
    c.hline(2, 45, 11, dw[1])

    # Hanging White-and-Blue '氷' (Shaved Ice) Summer Pennant Banner (x=6..19, y=12..31)
    # Green bamboo horizontal hanger rod
    c.hline(5, 21, 12, fol[4])
    c.px(5, 12, strw[4])
    c.px(21, 12, strw[4])
    # Banner cloth body (x=7..19, y=13..30, 13x18 px)
    c.rect(7, 13, 19, 28, wh[6])
    # Subtle soft cloth contour & right-side breeze fold shading (NO black box!)
    c.vline(7, 13, 29, cw[2])
    c.vline(19, 13, 29, cw[1])
    c.vline(18, 14, 28, wh[5])
    # Fluttering split bottom banner fringe / tails (y=29..31)
    for bx in (8, 9, 11, 12, 14, 15, 17, 18):
        c.px(bx, 29, wh[5])
    for bx in (8, 12, 15, 18):
        c.px(bx, 30, cw[3])
    # Top & bottom sky-blue wavy water motif borders on the banner
    for bx in range(8, 19):
        wy_top = 14 if bx % 3 != 1 else 13
        c.px(bx, wy_top, blu[4])
        wy_bot = 27 if (bx + 1) % 3 != 1 else 28
        c.px(bx, wy_bot, blu[4])
        if bx % 2 == 0:
            c.px(bx, 28, blu[3])

    # Bold Crisp Crimson Kanji '氷' (x=9..17, y=16..25, 9x10 px!)
    k_red = red[3]
    k_hi = red[4]
    # Center vertical stroke + left bottom hook
    c.vline(13, 16, 25, k_red)
    c.px(13, 16, k_hi)
    c.px(12, 25, k_red)
    # Top-left ice droplet dot
    c.px(10, 17, k_hi)
    c.px(11, 18, k_red)
    # Left 'フ' stroke
    c.hline(9, 11, 20, k_red)
    c.px(11, 21, k_red)
    c.px(10, 22, k_red)
    c.px(9, 23, k_red)
    c.px(9, 24, k_hi)
    # Right upper-right short flick + sweeping lower-right stroke
    c.px(17, 18, k_hi)
    c.px(16, 19, k_red)
    c.px(15, 20, k_red)
    c.px(14, 20, k_red)
    c.px(15, 21, k_red)
    c.px(16, 22, k_red)
    c.px(17, 23, k_red)
    c.px(17, 24, k_hi)

    # Shaded Wooden Summer Rest Bench (Endai, x=15..43, y=27..43, Class A!)
    # Recessed back bench legs (darker & ending higher at y=40 for 3/4 depth)
    for lx in (17, 29, 39):
        c.rect(lx, 35, lx + 1, 40, dw[1])
    # 6px deep 3/4 slatted wooden bench seat plane (x=15..43, y=27..32)
    c.frame(15, 27, 43, 33, wd[1])
    for sy in (28, 30, 32):
        c.hline(16, 42, sy, ced[4] if sy != 32 else ced[5])
    for sy in (29, 31):
        c.hline(16, 42, sy, wd[3])
    # Front wooden seat edge (y=33) + shaded wooden apron (y=34..35)
    c.hline(16, 42, 33, ced[6])
    c.hline(15, 43, 34, wd[2])
    c.hline(15, 43, 35, wd[0])
    # Front bench legs + horizontal stretcher bar (y=36..43)
    for lx in (16, 28, 40):
        c.vline(lx, 36, 43, ced[4])
        c.vline(lx + 1, 36, 43, wd[2])
    c.hline(17, 40, 39, wd[2])

    # Traditional crimson summer felt mat (hi-mosen) draped over left-center of bench (x=18..31, y=27..35)
    c.rect(18, 27, 31, 32, red[3])
    c.rect(19, 28, 30, 31, red[4])
    c.hline(18, 31, 33, red[5])  # sunlit front crease
    c.hline(18, 31, 34, red[2])  # 2px front cloth overhang
    c.hline(18, 31, 35, red[0])
    c.vline(18, 28, 34, yel[3])  # gold brocade hem trim
    c.vline(31, 28, 34, yel[2])

    # Unmanned Summer Treats on Bench:
    # 1) Round uchiwa summer hand-fan lying flat on the crimson cloth (x=21..26, y=28..31)
    c.ellipse(24.0, 29.5, 2.4, 1.4, wh[6])
    c.hline(23, 25, 29, blu[4])  # blue wave motif on fan
    c.hline(20, 21, 30, strw[4])  # bamboo fan handle

    # 2) Dark wood tray holding a glass bowl of Strawberry Kakigori shaved ice! (x=33..41, y=21..31)
    c.rect(33, 28, 41, 31, dw[2])
    c.hline(34, 40, 29, wd[4])
    # Fluted glass kakigori coupe bowl (x=35..39, y=26..29)
    c.hline(35, 39, 27, gls[5])
    c.hline(36, 38, 28, gls[4])
    c.hline(36, 38, 29, cw[5])
    # Fluffy mound of white shaved ice topped with bright strawberry red syrup (y=22..26)
    c.hline(35, 39, 26, wh[6])
    c.hline(35, 39, 25, wh[5])
    c.hline(36, 38, 25, pnk[4])
    c.hline(36, 38, 24, red[4])
    c.px(37, 23, red[5])
    # Tiny silver spoon sticking out on right
    c.px(40, 24, P["steel"][6])
    c.px(39, 25, P["steel"][4])

    return c


# ---------------------------------------------------------------------------
# 8. jp-j20-spring-wakimiz (3x3 = 48x48, Class A)
# ---------------------------------------------------------------------------
def gen_spring_wakimiz() -> Canvas:
    c = Canvas(48, 48)
    kaw = P["kawara"]
    ibu = P["ibushi"]
    stn = P["stone"]
    ms = P["moss"]
    fol = P["foliage"]
    grn = P["green"]
    ced = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    crm = P["cream"]
    tl = P["teal"]
    gls = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]

    # Ground shadow & wet stepping stones in front of mountain water trough
    c.ground_shadow_ellipse(24.0, 42.5, 18.5, 3.5)
    for sx, sy, rx in [(15.0, 44.0, 4.2), (31.0, 44.2, 4.0)]:
        c.ellipse(sx, sy, rx, 1.8, kaw[1])
        c.ellipse(sx, sy - 0.3, rx - 0.8, 1.2, kaw[4])
        c.hline(int(sx - 2), int(sx + 1), int(sy - 1), ibu[5])

    # Craggy Asymmetric Multi-Boulder Mountain Spring Outcrop behind trough (x=6..41, y=3..25)
    def draw_crag_boulder(x0: int, y0: int, x1: int, y1: int, top_h: int) -> None:
        # Chiseled 3/4 angular mountain rock block with flat top shelf + vertical clefts
        for y in range(y0, y1 + 1):
            taper = 2 if y in (y0, y1) else (1 if y == y0 + 1 else 0)
            xa, xb = x0 + taper, x1 - taper
            if xa > xb:
                continue
            for x in range(xa, xb + 1):
                if x == xa or y == y0:
                    col = kaw[1]
                elif x == xb or y == y1:
                    col = kaw[0]
                elif y <= y0 + top_h:
                    col = ibu[5] if (x - xa) < (xb - xa) * 0.65 else ibu[4]
                elif y == y0 + top_h + 1:
                    col = ibu[6] if (x - xa) < (xb - xa) * 0.55 else ibu[3]
                else:
                    col = kaw[3] if (x - xa) < (xb - xa) * 0.45 else kaw[2]
                c.px(x, y, col)

    # Back-left tall mossy crag (x=10..27, y=3..24), right stepped boulder (x=24..39, y=7..24),
    # and two flanking low mossy shoulder boulders (x=6..16, y=13..24 & x=32..41, y=14..24)
    draw_crag_boulder(11, 3, 27, 23, top_h=4)
    draw_crag_boulder(25, 7, 38, 23, top_h=4)
    draw_crag_boulder(6, 13, 17, 24, top_h=3)
    draw_crag_boulder(31, 14, 41, 24, top_h=3)
    # Vertical dark rock fracture lines separating the boulders
    c.vline(25, 8, 17, kaw[1])
    c.vline(16, 14, 22, kaw[1])
    c.vline(32, 15, 22, kaw[0])

    # Lush irregular velvet moss garlands draping rock shelves & crevices
    moss_clusters = [
        (13, 4, 22, 6),
        (18, 6, 24, 8),
        (27, 8, 35, 10),
        (8, 14, 14, 16),
        (33, 15, 39, 17),
    ]
    for mx0, my0, mx1, my1 in moss_clusters:
        for my in range(my0, my1 + 1):
            for mx in range(mx0, mx1 + 1):
                if (mx == mx0 or mx == mx1) and my == my0:
                    continue
                tone = ms[4] if (my == my0 and mx < (mx0 + mx1) // 2) else (ms[3] if (mx + my) % 2 == 0 else ms[2])
                c.px(mx, my, tone)
            # Hanging moss tendrils over rock edge
            c.px(mx0 + 2, my1 + 1, ms[2])
            if mx1 - mx0 >= 6:
                c.px(mx1 - 2, my1 + 1, ms[1])

    # Small mountain fern fronds sprouting from outer rock crevices
    for fx, dx in [(7, -1), (40, 1)]:
        c.line(fx, 22, fx + 3 * dx, 17, fol[3])
        c.line(fx, 22, fx + 4 * dx, 20, grn[3])
        c.px(fx + 3 * dx, 17, fol[5])
        c.px(fx + 4 * dx, 20, fol[4])

    # Recessed dark wet spring alcove carved between the boulders (x=19..27, y=13..23)
    c.ellipse(23.0, 18.0, 4.3, 4.0, kaw[0])
    c.ellipse(23.0, 18.5, 3.2, 3.0, tl[0])

    # Hewn Cedar Mountain Water Trough (Mizufune, x=7..40, y=24..42, Class A!)
    # Strict orthographic 3/4 rectangular wooden basin (34x19 px)
    c.frame(7, 24, 40, 42, dw[1])
    # Thick 3px hewn cedar back & side top rims (y=24..34)
    c.rect(8, 24, 39, 26, ced[4])
    c.hline(8, 39, 24, wd[2])
    c.hline(9, 38, 25, ced[5])
    c.rect(8, 25, 10, 34, ced[4])
    c.vline(8, 25, 34, wd[2])
    c.rect(37, 25, 39, 34, ced[3])
    c.vline(39, 25, 34, wd[1])

    # Deep 8px 3/4 crystal-clear spring water interior (x=11..36, y=26..33)
    c.hline(11, 36, 26, dw[2])  # inner back timber lip above water
    for y in range(27, 34):
        for x in range(11, 37):
            dist = math.hypot((x - 23.0), (y - 30.0) * 1.6)
            if y == 27 or x == 11:
                col = tl[1]
            elif abs(dist - 3.2) < 0.7 or abs(dist - 6.2) < 0.65:
                col = gls[5] if y >= 29 else tl[4]
            elif dist < 2.2:
                col = gls[6]
            elif y <= 29:
                col = tl[2]
            else:
                col = gls[3] if (x + y) % 3 != 0 else tl[3]
            c.px(x, y, col)

    # Thick 2px sunlit front hewn-cedar trough rim (y=34..35)
    c.hline(8, 39, 34, ced[6])
    c.hline(8, 39, 35, ced[4])
    # Wet darker overflow notch on center of front rim
    c.hline(21, 25, 34, ced[3])
    c.hline(22, 24, 35, wd[3])

    # 6px vertical front weathered cedar plank elevation (y=36..41)
    for y in range(36, 42):
        tone = wd[3] if y in (36, 39) else (ced[2] if y in (37, 38) else wd[2])
        c.hline(8, 39, y, tone)
    c.hline(8, 39, 38, wd[1])  # horizontal log joint seam
    # Dark wet drip streak & damp green moss growing along lower front corners of trough
    c.rect(22, 36, 24, 41, wd[1])
    c.px(23, 37, gls[3])
    for mx, my in [(9, 40), (10, 41), (11, 41), (12, 40), (35, 41), (36, 40), (37, 41), (38, 40)]:
        c.px(mx, my, ms[3] if (mx + my) % 2 == 0 else ms[2])

    # Angled Green Bamboo Spring Pipe & Gushing Water Stream (x=21..25, y=15..30)
    for dy, by in enumerate(range(15, 20)):
        c.px(21, by, fol[1])
        c.px(22, by, fol[5])
        c.px(23, by, grn[3])
        c.px(24, by, fol[2])
    c.hline(22, 24, 19, P["straw"][4])  # cut bamboo spout lip
    # Sparkling falling water column plunging into trough water (y=20..30)
    for wy in range(20, 30):
        c.px(22, wy, cw[5] if wy % 2 == 0 else wh[6])
        c.px(23, wy, gls[5])
        if wy % 3 == 1:
            c.px(24, wy, gls[4])
    # White splash droplets at impact point (23, 30)
    c.px(21, 29, wh[6])
    c.px(25, 29, wh[6])
    c.hline(21, 25, 30, cw[5])

    # Traditional Hinoki Wood Ladle (Hishaku) resting across right rim (x=29..43, y=22..30)
    # Long slender wooden handle angling up-right
    c.line(33, 27, 43, 22, crm[5])
    c.line(33, 28, 43, 23, ced[4])
    # Small cylindrical wooden dipper cup (x=29..33, y=26..30)
    c.rect(29, 27, 33, 30, ced[5])
    c.vline(29, 27, 30, ced[3])
    c.vline(33, 27, 30, wd[2])
    c.hline(29, 33, 26, crm[6])  # 3/4 oval cup top rim
    c.hline(30, 32, 27, gls[5])  # clear water inside ladle cup!
    c.hline(29, 33, 30, wd[2])

    return c


# ---------------------------------------------------------------------------
# 9. jp-j20-bug-net-stump (2x3 = 32x48, Class A)
# ---------------------------------------------------------------------------
def gen_bug_net_stump() -> Canvas:
    c = Canvas(32, 48)
    ced = P["cedar"]
    brk = P["brick"]
    wd = P["wood"]
    dw = P["darkwood"]
    crm = P["cream"]
    strw = P["straw"]
    ms = P["moss"]
    fol = P["foliage"]
    grn = P["green"]
    mid = P["midori"]
    gls = P["glass"]
    cw = P["coolwhite"]
    stl = P["steel"]
    red = P["red"]
    org = P["orange"]
    wh = P["white"]

    # Ground contact shadow beneath stump & net handle base
    c.ground_shadow_ellipse(17.0, 42.5, 12.5, 3.2)

    # Back grass shoots behind stump
    for gx, gy in [(8, 22), (27, 24), (29, 38)]:
        c.vline(gx, gy, gy + 4, fol[3])
        c.px(gx, gy, fol[5])

    # Mossy Reddish-Brown Cedar Tree Stump (x=7..29, y=19..43, Class A cylinder!)
    # Cylinder body & flaring roots (y=24..42)
    for y in range(24, 42):
        flare = max(0, (y - 34) // 2)
        xl = 9 - flare
        xr = 26 + flare
        for x in range(xl, xr + 1):
            rel = (x - xl) / max(1, xr - xl)
            furrow = (x * 3 + (y // 4)) % 4
            if x == xl:
                col = wd[1]
            elif x == xr:
                col = dw[0]
            elif rel < 0.28:
                col = ced[4] if furrow != 0 else brk[4]
            elif rel < 0.58:
                col = brk[3] if furrow % 2 == 0 else wd[3]
            elif rel < 0.82:
                col = brk[2] if furrow != 1 else wd[2]
            else:
                col = brk[1]
            c.px(x, y, col)

    # Flared root toes along stump base (y=40..43)
    c.rect(7, 40, 11, 42, ced[3])
    c.hline(7, 11, 43, wd[1])
    c.rect(15, 41, 20, 43, brk[2])
    c.hline(15, 20, 43, dw[1])
    c.rect(24, 40, 28, 42, brk[1])
    c.hline(24, 28, 43, dw[0])

    # Lush green forest moss cushions on lower bark & roots
    for mx, my in [
        (9, 37), (10, 38), (11, 39), (12, 38), (10, 40), (11, 41),
        (22, 37), (23, 38), (24, 39), (25, 39), (23, 40), (24, 41),
    ]:
        c.px(mx, my, ms[4] if (mx + my) % 2 == 0 else ms[3])
        c.px(mx, my + 1, ms[2])

    # Tiny golden shelf mushrooms on right bark (x=26..28, y=33..35)
    c.hline(26, 28, 33, org[5])
    c.hline(26, 28, 34, crm[4])
    c.hline(25, 27, 35, org[4])

    # Wide 3/4 Elliptical Cut-Wood Stump Top (cx=17.5, cy=23.5, rx=9.0, ry=4.2 -> 9px tall!)
    c.ellipse(17.5, 23.5, 9.0, 4.2, brk[2])  # outer reddish bark rim
    c.ellipse(17.5, 23.4, 7.8, 3.4, crm[4])  # bright sapwood cut surface
    # Concentric annual growth rings
    c.ellipse(17.5, 23.4, 6.0, 2.5, ced[5])
    c.ellipse(17.5, 23.4, 4.6, 1.9, crm[4])
    c.ellipse(17.5, 23.4, 2.8, 1.1, ced[4])
    c.px(17, 23, ced[2])  # heartwood pith center
    # Subtle V-notch bark crack on front rim
    c.px(14, 27, wd[2])
    c.px(14, 28, dw[1])

    # Plastic Summer Insect Keeper Box (Mushikago) sitting on stump top (x=15..25, y=13..23)
    c.rect(15, 22, 25, 24, ced[3])  # box contact shadow on cut stump
    # Translucent pale-cyan lattice plastic body (x=16..24, y=17..22)
    c.rect(16, 17, 24, 22, gls[5])
    c.vline(16, 17, 22, gls[3])
    c.vline(24, 17, 22, gls[2])
    c.hline(16, 24, 22, gls[2])
    # Vertical cage grille bars + tiny oak twig inside (no face/person!)
    for gx in (18, 20, 22):
        c.vline(gx, 17, 21, cw[5] if gx == 18 else gls[4])
    c.line(18, 21, 22, 19, wd[3])  # small perch twig inside cage
    # Vivid lime-green 3/4 molded plastic lid (x=15..25, y=13..16, 4px deep top!)
    c.rect(15, 13, 25, 16, grn[4])
    c.hline(16, 24, 13, fol[6])
    c.hline(15, 25, 16, grn[2])
    c.vline(15, 14, 16, grn[3])
    c.vline(25, 14, 16, grn[1])
    # Clear flip-top hatch window in center of lid (x=18..22, y=14..15)
    c.rect(18, 14, 22, 15, cw[5])
    c.px(19, 14, wh[6])
    # Red nylon shoulder carry strap looped neatly down right side of stump
    c.px(25, 15, red[4])
    c.vline(26, 16, 21, red[4])
    c.px(25, 22, red[3])
    c.px(24, 22, red[2])

    # Leaning Bamboo-Handle Green Butterfly/Dragonfly Net on Left (x=2..16, y=3..43)
    # 1) Billowing airy emerald mesh net bag draping upper-left behind wire hoop (x=2..13, y=4..16)
    c.ellipse(7.5, 10.0, 5.2, 5.2, grn[3])
    c.ellipse(5.0, 11.2, 3.0, 3.4, grn[2])
    for y in range(4, 17):
        for x in range(2, 14):
            cur = c.get(x, y)
            if cur == CLEAR:
                continue
            # Woven gossamer net mesh lattice pattern (100% opaque binary alpha!)
            if x == 2 or y == 16 or (x <= 4 and y >= 13):
                c.px(x, y, grn[2])
            elif (x + y) % 2 == 0:
                c.px(x, y, fol[6] if (x + y) < 15 else grn[4])
            else:
                c.px(x, y, mid[5] if y <= 9 else grn[3])

    # 2) Crisp white cloth sleeve & aluminum elliptical wire net hoop (cx=11.0, cy=10.5)
    for deg in range(0, 360, 4):
        rad = math.radians(deg)
        hx = int(round(11.0 + 4.0 * math.cos(rad)))
        hy = int(round(10.5 + 5.8 * math.sin(rad)))
        ix = int(round(11.0 + 3.2 * math.cos(rad)))
        iy = int(round(10.5 + 4.9 * math.sin(rad)))
        c.px(ix, iy, grn[1])  # crisp inner hoop seam separating wire rim from mesh bag
        h_col = wh[6] if (155 < deg < 315) else (cw[4] if deg < 90 else stl[3])
        c.px(hx, hy, h_col)

    # Metal ferrule collar joining hoop to bamboo pole at (10..11, 16..17)
    c.rect(10, 16, 11, 17, stl[4])
    c.px(10, 16, stl[6])

    # 3) Long segmented golden bamboo handle leaning from (10, 18) down to ground at (5, 43)
    for step, py in enumerate(range(18, 44)):
        px_f = 10.2 - (step * 5.2 / 25.0)
        px_i = int(round(px_f))
        is_node = (step % 7 == 4)
        if is_node:
            c.px(px_i, py, crm[5])
            c.px(px_i + 1, py, ced[3])
        else:
            c.px(px_i, py, strw[5])
            c.px(px_i + 1, py, strw[2])
        # Subtle shadow cast by pole onto left edge of stump
        if 24 <= py <= 38 and c.get(px_i + 2, py) != CLEAR:
            c.px(px_i + 2, py, wd[1])
    # Dark rubber tip & clover tuft at base of bamboo pole
    c.rect(5, 42, 6, 43, dw[2])
    c.px(8, 43, fol[4])
    c.px(9, 42, wh[5])

    return c


# ---------------------------------------------------------------------------
# 10. jp-j20-pebble-str-dc (4x2 = 64x32, Class C walkable ground decal)
# ---------------------------------------------------------------------------
def gen_pebble_str_dc() -> Canvas:
    c = Canvas(64, 32)
    tl = P["teal"]
    gls = P["glass"]
    cw = P["coolwhite"]
    lne = P["lane"]
    ibu = P["ibushi"]
    stn = P["stone"]
    crm = P["cream"]
    ms = P["moss"]
    til = P["tile"]

    # Organic meandering S-curve shallow river-riffle shoal silhouette (transparent outer boundary!)
    water_lobes = [
        (13.5, 18.0, 10.5, 5.8),
        (25.0, 15.0, 11.5, 6.8),
        (37.5, 17.5, 12.0, 6.8),
        (50.0, 15.0, 10.5, 5.8),
        (31.0, 20.5, 9.0, 4.8),
    ]
    for y in range(4, 28):
        for x in range(3, 61):
            # Smoothly blend lobes into an organic stream patch
            min_d2 = min(((x - lx) / lrx) ** 2 + ((y - ly) / lry) ** 2 for lx, ly, lrx, lry in water_lobes)
            wobble = 0.06 * math.sin(x * 0.45 + y * 0.7)
            d = min_d2 + wobble
            if d > 1.0:
                continue
            if d > 0.78:
                # Shallow wet stream edge
                col = gls[4] if (x // 2 + y) % 2 == 0 else tl[3]
            elif d > 0.42:
                col = tl[3] if (x // 3 + y) % 3 != 0 else gls[3]
            else:
                # Slightly deeper cool mountain riffle center
                col = gls[3] if (x // 4 + y) % 2 == 0 else tl[2]
            c.px(x, y, col)

    # Submerged smooth stream-bed pebbles (muted cool blue-grey stones visible under water)
    submerged = [
        (11, 16, 2.6, 1.5, til[4], til[5]),
        (19, 13, 3.0, 1.6, til[3], til[4]),
        (25, 20, 3.2, 1.7, til[3], gls[4]),
        (33, 12, 2.8, 1.5, til[4], til[5]),
        (37, 19, 3.4, 1.8, til[3], til[4]),
        (45, 14, 2.8, 1.5, til[4], gls[4]),
        (52, 18, 2.6, 1.5, til[4], til[5]),
        (28, 16, 2.4, 1.3, til[3], gls[4]),
    ]
    for px0, py0, rx, ry, c_base, c_top in submerged:
        c.ellipse(px0, py0, rx, ry, c_base)
        c.hline(int(px0 - rx * 0.5), int(px0 + rx * 0.3), int(py0 - 0.5), c_top)

    # Half-emerged & sun-dappled river pebbles (calm walkable contrast, smooth rounded 3/4 ovals!)
    emerged_pebbles = [
        # (cx, cy, rx, ry, body_c, top_c, hi_c, has_moss)
        (8.5, 18.0, 3.2, 1.9, lne[1], lne[3], lne[5], False),
        (14.5, 19.5, 4.0, 2.2, ibu[3], ibu[4], ibu[5], True),
        (21.5, 16.0, 3.5, 2.0, stn[3], stn[4], stn[5], False),
        (17.0, 11.5, 2.8, 1.6, lne[2], lne[4], lne[5], False),
        (29.0, 13.0, 4.2, 2.3, ibu[3], ibu[4], ibu[5], False),
        (34.5, 16.5, 4.6, 2.4, lne[1], lne[3], lne[5], True),
        (26.5, 22.5, 3.2, 1.8, stn[3], crm[2], crm[3], False),
        (41.5, 12.0, 3.3, 1.8, lne[2], lne[4], lne[5], False),
        (43.0, 18.5, 4.2, 2.2, stn[3], stn[4], stn[5], False),
        (50.0, 15.5, 3.8, 2.1, ibu[3], ibu[4], ibu[5], True),
        (55.5, 18.5, 3.0, 1.7, lne[1], lne[3], lne[5], False),
        (38.5, 22.0, 3.0, 1.7, lne[2], lne[4], lne[5], False),
        (48.0, 21.5, 2.6, 1.5, stn[3], crm[2], crm[3], False),
    ]
    for cx, cy, rx, ry, c_body, c_top, c_hi, mossy in emerged_pebbles:
        # Cool water-ring meniscus around emerged stone base
        c.ellipse(cx + 0.3, cy + 0.5, rx + 0.8, ry + 0.5, gls[5])
        c.ellipse(cx, cy, rx, ry, c_body)
        c.ellipse(cx - 0.3, cy - 0.3, rx * 0.78, ry * 0.72, c_top)
        c.hline(int(cx - rx * 0.45), int(cx + rx * 0.15), int(cy - 0.6), c_hi)
        if mossy:
            c.hline(int(cx + 0.3), int(cx + rx * 0.55), int(cy + 0.2), ms[3])
            c.px(int(cx + 0.5), int(cy - 0.3), ms[4])

    # Crisp horizontal sun-dappled water surface ripples & caustic glints
    ripples = [
        (9, 14, 4), (16, 15, 3), (23, 12, 4), (22, 19, 4),
        (30, 19, 3), (35, 11, 4), (39, 15, 3), (45, 16, 3),
        (42, 22, 4), (51, 20, 3), (54, 14, 3), (12, 22, 3),
    ]
    for rx0, ry0, rlen in ripples:
        for dx in range(rlen):
            if c.get(rx0 + dx, ry0) != CLEAR:
                c.px(rx0 + dx, ry0, cw[4] if dx == 1 else gls[5])

    return c


# ---------------------------------------------------------------------------
# QA Sheet Builder (4x nearest-neighbor on dark checker + 1x inset)
# ---------------------------------------------------------------------------
def build_preview_4x(items: Sequence[dict], pieces_dir: Path, out_path: Path) -> None:
    cols = 5
    rows = (len(items) + cols - 1) // cols
    card_w, card_h = 312, 316
    pad = 12
    header_h = 34
    W = pad * 2 + cols * card_w + (cols - 1) * 10
    H = header_h + pad + rows * card_h + (rows - 1) * 10

    sheet = Image.new("RGBA", (W, H), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    title = (
        "J20 Japanese Seasons & Nature Vignette - Batch j20_b05 "
        "Summer Nagashi-Somen, Stream, Camp & Cedar (4x QA + 1x | fable-city.json)"
    )
    draw.text((pad + 2, 10), title, fill=(218, 226, 238, 255))

    for idx, item in enumerate(items):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * (card_w + 10)
        y0 = header_h + row * (card_h + 10)

        # Card background & border
        draw.rectangle([x0, y0, x0 + card_w - 1, y0 + card_h - 1], fill=(25, 30, 41, 255), outline=(49, 58, 76, 255))

        sp_path = pieces_dir / f"{item['id']}.png"
        sp = Image.open(sp_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        # Checkerboard stage sized around 4x sprite
        stg_w = min(card_w - 28, sw * 4 + 24)
        stg_h = min(card_h - 68, sh * 4 + 24)
        sx0 = x0 + (card_w - stg_w) // 2
        sy0 = y0 + 14 + (card_h - 76 - stg_h) // 2

        chk = Image.new("RGBA", (stg_w, stg_h), (29, 35, 48, 255))
        cdraw = ImageDraw.Draw(chk)
        step = 8
        for cy in range(0, stg_h, step):
            for cx in range(0, stg_w, step):
                if ((cx // step) + (cy // step)) % 2 == 1:
                    cdraw.rectangle([cx, cy, min(stg_w - 1, cx + step - 1), min(stg_h - 1, cy + step - 1)], fill=(35, 42, 57, 255))
        cdraw.rectangle([0, 0, stg_w - 1, stg_h - 1], outline=(56, 66, 86, 255))
        sheet.alpha_composite(chk, (sx0, sy0))

        # Paste 4x sprite centered in checkerboard stage
        px = sx0 + (stg_w - sp4.width) // 2
        py = sy0 + (stg_h - sp4.height) // 2
        sheet.alpha_composite(sp4, (px, py))

        # 1x inset box at bottom-right
        in_w = max(46, sw + 14)
        in_h = max(36, sh + 12)
        ix0 = x0 + card_w - in_w - 10
        iy0 = y0 + card_h - in_h - 10
        draw.rectangle([ix0, iy0, ix0 + in_w - 1, iy0 + in_h - 1], fill=(21, 26, 36, 255), outline=(66, 77, 99, 255))
        sheet.alpha_composite(sp, (ix0 + (in_w - sw) // 2, iy0 + (in_h - sh) // 2))

        # Labels at bottom-left
        short_name = item["id"].replace("jp-j20-", "")
        extra = f" | {item['urbanClass']}" if item.get("urbanClass") else (" | ground decal" if item["formClass"] == "C" else "")
        meta = f"{item['w']}x{item['h']} ({sw}x{sh}px) | Class {item['formClass']}{extra}"
        draw.text((x0 + 10, y0 + card_h - 38), f"{idx + 1}. {short_name}", fill=(235, 240, 248, 255))
        draw.text((x0 + 10, y0 + card_h - 22), meta, fill=(146, 158, 179, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


GENERATORS = {
    "jp-j20-nagashi-somen": gen_nagashi_somen,
    "jp-j20-river-camp-dck": gen_river_camp_dck,
    "jp-j20-beach-umb-mat": gen_beach_umb_mat,
    "jp-j20-stream-wood-br": gen_stream_wood_br,
    "jp-j20-river-cairn-st": gen_river_cairn_st,
    "jp-j20-summer-cedar-t": gen_summer_cedar_t,
    "jp-j20-kakigori-bnch": gen_kakigori_bnch,
    "jp-j20-spring-wakimiz": gen_spring_wakimiz,
    "jp-j20-bug-net-stump": gen_bug_net_stump,
    "jp-j20-pebble-str-dc": gen_pebble_str_dc,
}


def main() -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    items = catalog["batches"]["j20_b05"]["items"]
    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    for item in items:
        item_id = item["id"]
        exp_w, exp_h = item["w"] * 16, item["h"] * 16
        fn = GENERATORS[item_id]
        canvas = fn()
        assert (canvas.w, canvas.h) == (exp_w, exp_h), (
            f"{item_id}: expected {exp_w}x{exp_h}, got {canvas.w}x{canvas.h}"
        )
        out_png = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_png)
        print(f"Generated {out_png.relative_to(REPO_ROOT)} ({exp_w}x{exp_h})")

    build_preview_4x(items, PIECES_DIR, PREVIEW_PATH)
    print(f"Generated {PREVIEW_PATH.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
