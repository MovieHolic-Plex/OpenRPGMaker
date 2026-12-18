#!/usr/bin/env python3
"""Strict 1-Pass pixel-art generator for WF02 batch wf02_b06.

World: wild_frontier (Phase 3K)
Pack: wf02_ancient_shrine_flora_highland / Batch: wf02_b06
Title: 변방 풍차·농원·과수원·목장 울타리·우편함 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha 0/255, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (clustered serrated vines/shrubs, decal:true stepping stones)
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
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OBJGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "fable-city.json"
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples and binary alpha."""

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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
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

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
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


def stamp_vine_tuft(c: Canvas, tx: int, ty: int, variant: int) -> None:
    """Stamp serrated multi-lobed organic leaf tufts (never smooth ovals)."""
    fol = R["foliage"]
    gn = R["green"]
    pts = (
        [(-1, -1, fol[6]), (0, -1, gn[4]), (-2, 0, fol[5]), (-1, 0, fol[4]), (0, 0, gn[3]),
         (1, 0, fol[2]), (-1, 1, fol[3]), (1, 1, fol[1]), (0, 1, fol[0])]
        if variant % 2 == 0
        else [(0, -1, fol[6]), (1, -1, fol[4]), (-1, 0, gn[4]), (0, 0, fol[4]), (1, 0, fol[3]),
              (2, 0, fol[2]), (0, 1, fol[2]), (-1, 1, fol[3]), (1, 1, fol[0])]
    )
    for dx, dy, col in pts:
        c.px(tx + dx, ty + dy, col)


# ---------------------------------------------------------------------------
# 1. wf-w02-frm-wnd (3x5 = 48x80, formClass C)
# Charming timber-and-stone frontier windmill tower with four cream-canvas lattice sails
# ---------------------------------------------------------------------------
def make_frm_wnd() -> Canvas:
    c = Canvas(3, 5)  # 48x80
    st = R["stone"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    rt = R["rooftile"]
    br = R["brick"]
    yl = R["yellow"]
    sl = R["steel"]
    soi = R["soil"]

    c.shadow_ellipse(24, 75, 17.5, 4.0, soi[0])

    # Cut-stone masonry base drum (x=10..37, y=56..74)
    for y in range(56, 75):
        for x in range(10, 38):
            rel = (x - 10) / 27.0
            mortar = (y % 4 == 0) or ((x + (y // 4) * 3) % 6 == 0)
            if mortar:
                col = st[1]
            elif rel < 0.28:
                col = st[5]
            elif rel < 0.65:
                col = st[4]
            else:
                col = st[2]
            c.px(x, y, col)
    # Stone cornice lip at y=56
    c.hline(9, 38, 56, st[5])
    c.hline(9, 38, 57, st[3])

    # Arched cedar mill doorway at center-front (x=20..27, y=62..74) + leaning flour sack
    c.rect(20, 63, 27, 74, wd[3])
    c.hline(21, 26, 62, wd[3])
    c.vline(23, 62, 74, dw[1])
    c.hline(20, 22, 66, sl[3])
    c.hline(25, 27, 66, sl[3])
    c.px(25, 69, yl[4])
    # Plump burlap flour sack leaning on right stone wall (x=33..39, y=68..74)
    c.ellipse(36, 71, 3.2, 3.0, cr[3])
    c.ellipse(35.5, 70.5, 2.2, 2.0, cr[5])
    c.hline(35, 37, 68, R["red"][3])

    # Tapered timber-clad upper windmill tower (y=27..55, x tapers from 11..36 to 14..33)
    for y in range(27, 56):
        t = (y - 27) / 28.0
        hw = 9 + int(round(t * 3.5))
        x0, x1 = 24 - hw, 24 + hw
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, x1 - x0)
            if x in (x0, x1) or y in (27, 41, 55):
                col = wd[2] if rel > 0.5 else cd[4]
            elif (x - x0) % 4 == 0:
                col = wd[3]
            elif rel < 0.32:
                col = cd[5]
            elif rel < 0.72:
                col = cd[4]
            else:
                col = wd[3]
            c.px(x, y, col)
    # Warm attic loft window at y=44..49
    c.rect(21, 44, 26, 49, dw[1])
    c.rect(22, 45, 25, 48, yl[3])
    c.px(22, 45, yl[5])

    # Conical terracotta-shingled windmill cap dome (y=15..27) + wooden finial
    for y in range(15, 28):
        t = (y - 15) / 12.0
        hw = 2 + int(round(t * 9.5))
        for x in range(24 - hw, 24 + hw + 1):
            rel = (x - (24 - hw)) / max(1, 2 * hw)
            shingle = (x + y) % 3 == 0
            if rel < 0.35:
                col = rt[5] if not shingle else rt[4]
            elif rel < 0.70:
                col = br[4] if not shingle else br[3]
            else:
                col = br[2]
            c.px(x, y, col)
    c.vline(24, 12, 15, cd[5])

    # Four Diagonal X-Oriented Cream-Canvas Lattice Windmill Sails radiating from hub (cx=24, cy=25)
    hc_x, hc_y = 24, 25
    # Four diagonal arm vectors: (-1, -1), (1, -1), (1, 1), (-1, 1)
    arms = [
        (-1, -1, 0, 1),   # Top-left sail
        (1, -1, 1, 1),    # Top-right sail
        (1, 1, 0, -1),    # Bottom-right sail
        (-1, 1, -1, -1),  # Bottom-left sail
    ]
    for dx, dy, px_perp, py_perp in arms:
        # Cream canvas sail sheet offset to trailing side of timber spar (r=5..19, width=5px)
        for r_step in range(5, 20):
            sx = hc_x + dx * r_step
            sy = hc_y + dy * r_step
            for w_step in range(1, 6):
                cx_s = sx + px_perp * w_step
                cy_s = sy + py_perp * w_step
                is_rib = (r_step % 4 == 1) or (w_step == 5)
                if is_rib:
                    c.px(cx_s, cy_s, cd[3])
                else:
                    shade = 6 if (dy < 0 and dx < 0) else (5 if dy < 0 or dx < 0 else 4)
                    c.px(cx_s, cy_s, cr[shade])
        # Main heavy cedar sail spar (r=2..20)
        c.line(hc_x + dx * 2, hc_y + dy * 2, hc_x + dx * 20, hc_y + dy * 20, wd[3])
        c.line(hc_x + dx * 2, hc_y + dy * 2 - 1, hc_x + dx * 19, hc_y + dy * 19 - 1, cd[5])

    # Central iron-and-brass rotor hub boss at (24, 25)
    c.ellipse(hc_x, hc_y, 3.0, 3.0, sl[3])
    c.rect(hc_x - 1, hc_y - 1, hc_x + 1, hc_y + 1, yl[4])
    c.px(hc_x - 1, hc_y - 1, yl[5])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 2. wf-w02-frm-scr (2x3 = 32x48, formClass B)
# Cheerful straw-stuffed frontier field scarecrow wearing a weathered sunhat, plaid shirt, and scarf
# ---------------------------------------------------------------------------
def make_frm_scr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st_straw = R["straw"]
    cr = R["cream"]
    rd = R["red"]
    bl = R["blue"]
    nv = R["navy"]
    fol = R["foliage"]
    yl = R["yellow"]
    soi = R["soil"]

    c.shadow_ellipse(16, 44, 9.5, 2.6, soi[0])

    # Vertical cedar stake planted in earth & grass tuft at foot (x=15..17, y=28..44)
    c.rect(15, 28, 17, 44, wd[3])
    c.vline(15, 28, 44, cd[5])
    c.vline(17, 28, 44, dw[1])
    stamp_vine_tuft(c, 13, 43, 0)
    stamp_vine_tuft(c, 19, 43, 1)
    c.px(12, 42, yl[5])

    # Horizontal outstretched wooden crossbar arm pole (x=3..28, y=19..20)
    c.hline(3, 28, 19, cd[5])
    c.hline(3, 28, 20, wd[3])
    # Golden straw tufts bursting out of left & right sleeve cuffs + tunic hem
    for sx, sy in ((3, 18), (2, 20), (4, 22), (28, 18), (29, 20), (27, 22), (13, 32), (16, 33), (19, 32)):
        c.px(sx, sy, st_straw[5])
        c.px(sx, sy + 1, st_straw[3])

    # Plaid frontier shirt & patched denim-blue waist apron (x=6..25, y=17..31)
    # Outstretched sleeves (x=5..26, y=18..22)
    c.rect(5, 18, 26, 22, bl[3])
    # Torso tunic (x=11..20, y=17..31)
    c.rect(11, 17, 20, 26, bl[3])
    # Plaid red & pale check pattern across shirt + sleeves
    for y in range(18, 26):
        for x in range(5, 27):
            if c.buf[y, x, 3] == 255:
                if y % 3 == 0:
                    c.px(x, y, rd[3])
                elif x % 4 == 0:
                    c.px(x, y, bl[5])
    # Overalls bib & patched lower hem (y=24..31)
    c.rect(12, 25, 19, 31, nv[3])
    c.vline(13, 21, 25, nv[4])
    c.vline(18, 21, 25, nv[4])
    c.rect(16, 27, 18, 29, cr[3])  # burlap patch on overalls

    # Bright crimson scarf knotted at neck with fluttering tail (x=12..23, y=15..20)
    c.hline(12, 19, 16, rd[4])
    c.hline(13, 19, 17, rd[3])
    c.poly([(18, 16), (23, 18), (22, 21), (18, 18)], rd[4])
    c.px(21, 18, rd[5])

    # Plump burlap sack head (cx=15.5, cy=12, rx=4, ry=4) with stitched smile & button eyes
    c.ellipse(15.5, 12, 4.0, 3.8, cr[4])
    c.ellipse(14.8, 11.5, 2.8, 2.6, cr[5])
    c.px(14, 12, dw[1])
    c.px(17, 12, dw[1])
    c.hline(14, 17, 14, wd[2])
    c.px(13, 13, wd[2])
    c.px(18, 13, wd[2])

    # Wide-brimmed conical woven straw sunhat (x=7..24, y=4..10) with crimson hatband
    c.ellipse(15.5, 9, 8.2, 2.0, st_straw[3])
    c.hline(9, 21, 8, st_straw[5])
    c.poly([(10, 8), (21, 8), (16, 3)], st_straw[4])
    c.poly([(10, 8), (16, 8), (15, 3)], st_straw[5])
    c.hline(11, 20, 8, rd[3])

    # Tiny cheerful bluebird perched on right outstretched arm (x=24..26, y=15..17)
    c.rect(24, 16, 26, 17, bl[4])
    c.px(25, 15, bl[5])
    c.px(27, 16, yl[4])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 3. wf-w02-frm-pmp (3x2 = 48x32, formClass B)
# Raised dark-soil garden plot bursting with plump orange pumpkins, green vines, and carrot tops
# ---------------------------------------------------------------------------
def make_frm_pmp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    soi = R["soil"]
    er = R["earth"]
    og = R["orange"]
    yl = R["yellow"]
    fol = R["foliage"]
    gn = R["green"]

    c.shadow_under(4, 43, 28, 29, soi[0])

    # 3/4 Raised cedar-plank garden bed frame (top plane y=6..23, front timber board y=24..27)
    c.poly([(6, 6), (41, 6), (44, 23), (3, 23)], soi[1])
    # Rich dark tilled soil furrows inside bed
    for fy in range(8, 23, 3):
        c.hline(6, 41, fy, soi[2])
        c.hline(6, 41, fy + 1, er[0])
    # Cedar perimeter boards + 4 corner stakes
    c.hline(6, 41, 6, cd[4])
    c.line(6, 6, 3, 23, cd[5])
    c.line(41, 6, 44, 23, wd[3])
    c.hline(3, 44, 23, cd[5])
    c.rect(3, 24, 44, 27, wd[3])
    c.hline(3, 44, 24, cd[4])
    for sx, sy in ((5, 5), (41, 5), (3, 22), (43, 22)):
        c.rect(sx, sy, sx + 1, sy + 2, cd[5])

    # Clustered serrated multi-lobed pumpkin vine leaves sprawling across left half (x=6..25)
    for vx, vy, vv in ((9, 12, 0), (16, 10, 1), (22, 14, 0), (12, 20, 1), (21, 21, 0)):
        stamp_vine_tuft(c, vx, vy, vv)

    # 3 Plump Ribbed Orange Frontier Pumpkins on left half (with vertical ribs & curly green stems)
    def draw_pumpkin(px_c: int, py_c: int, rx: int, ry: int) -> None:
        c.ellipse(px_c, py_c + 1, rx, ry, og[1])
        c.ellipse(px_c, py_c, rx, ry, og[3])
        c.ellipse(px_c - 0.8, py_c - 0.4, rx * 0.72, ry * 0.82, og[4])
        # Vertical pumpkin rib grooves & sunlit crests
        c.vline(px_c - rx // 2, py_c - ry + 1, py_c + ry - 1, og[2])
        c.vline(px_c + rx // 2, py_c - ry + 1, py_c + ry - 1, og[2])
        c.vline(px_c - 1, py_c - ry + 1, py_c + ry - 1, yl[4])
        # Green woody pumpkin stem
        c.vline(px_c, py_c - ry - 1, py_c - ry, fol[4])
        c.px(px_c + 1, py_c - ry - 1, gn[4])

    draw_pumpkin(13, 15, 5, 4)   # Giant prize pumpkin
    draw_pumpkin(21, 18, 4, 3)   # Medium companion pumpkin
    draw_pumpkin(8, 20, 3, 2)    # Small front-left pumpkin

    # Two lush rows of bright orange carrots & feathery serrated green carrot tops on right half (x=27..41)
    carrot_coords = [(28, 12), (33, 12), (38, 12), (29, 19), (34, 19), (39, 19)]
    for cx_c, cy_c in carrot_coords:
        # Orange carrot shoulder peeking out of dark loam
        c.rect(cx_c - 1, cy_c, cx_c + 1, cy_c + 1, og[4])
        c.px(cx_c - 1, cy_c, yl[4])
        c.px(cx_c + 1, cy_c + 1, og[2])
        # Feathery multi-sprig serrated green carrot plume
        for dx, dy, fc in (
            (0, -1, fol[3]), (-1, -2, gn[4]), (1, -2, fol[4]),
            (-2, -3, fol[5]), (0, -3, gn[5]), (2, -3, fol[4]),
            (-1, -4, fol[6]), (1, -4, gn[4]),
        ):
            c.px(cx_c + dx, cy_c + dy, fc)

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 4. wf-w02-frm-fnc (3x2 = 48x32, formClass B)
# Rustic split-rail cedar frontier pasture fence section accented with wildflowers
# ---------------------------------------------------------------------------
def make_frm_fnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st_straw = R["straw"]
    yl = R["yellow"]
    bl = R["blue"]
    wh = R["white"]
    soi = R["soil"]

    c.shadow_under(4, 43, 26, 27, soi[0])

    # Split-cedar horizontal top & bottom rails + X-crossed diagonal braces across two bays (x=7..23, 24..40)
    for x_a, x_b in ((7, 23), (24, 40)):
        # Diagonal X-cross rails inside bay
        c.line(x_a, 12, x_b, 22, wd[3])
        c.line(x_a, 11, x_b, 21, cd[4])
        c.line(x_a, 22, x_b, 12, wd[3])
        c.line(x_a, 21, x_b, 11, cd[5])
        # Top & bottom horizontal split rails
        c.rect(x_a, 10, x_b, 12, wd[3])
        c.hline(x_a, x_b, 10, cd[5])
        c.rect(x_a, 21, x_b, 23, wd[3])
        c.hline(x_a, x_b, 21, cd[4])

    # Three stout vertical cedar log posts (x=4..7, 22..25, 39..42, y=7..26) with 3/4 cut heartwood tops
    for px0 in (4, 22, 39):
        c.rect(px0, 8, px0 + 3, 26, wd[3])
        c.vline(px0, 8, 26, cd[5])
        c.vline(px0 + 1, 8, 26, cd[4])
        c.vline(px0 + 3, 8, 26, dw[1])
        # 3/4 cut log top cap
        c.hline(px0, px0 + 3, 7, R["cream"][4])
        c.hline(px0, px0 + 3, 8, cd[5])
        # Hemp rope lashing knots at rail junctions
        for ry in (11, 22):
            c.hline(px0, px0 + 3, ry, st_straw[4])

    # Clustered serrated grass & meadow wildflower tufts hugging post bases
    for gx, gy, gv, fcol in ((7, 26, 0, yl[5]), (24, 26, 1, bl[5]), (40, 26, 0, wh[6])):
        stamp_vine_tuft(c, gx, gy, gv)
        c.px(gx - 1, gy - 2, fcol)
        c.px(gx + 1, gy - 1, yl[4])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 5. wf-w02-frm-gat (3x2 = 48x32, formClass B)
# Sturdy timber frontier ranch double swing gate between stout post pillars
# ---------------------------------------------------------------------------
def make_frm_gat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["stone"]
    sl = R["steel"]
    yl = R["yellow"]
    soi = R["soil"]

    c.shadow_under(3, 44, 27, 28, soi[0])

    # Twin heavy stone-collared ranch gate pillars on left (x=3..8) & right (x=39..44)
    for px0 in (3, 39):
        # Cut-stone footing collar (y=22..27)
        c.rect(px0, 22, px0 + 5, 27, st[3])
        c.hline(px0, 44 if px0 == 39 else 8, 22, st[5])
        c.vline(px0 + 5, 22, 27, st[1])
        # Stout timber gatepost (y=6..21) + pyramidal cap
        c.rect(px0 + 1, 7, px0 + 4, 21, wd[3])
        c.vline(px0 + 1, 7, 21, cd[5])
        c.vline(px0 + 4, 7, 21, dw[1])
        c.hline(px0, px0 + 5, 6, cd[5])
        c.hline(px0 + 1, px0 + 4, 5, cd[6])

    # Symmetric Double-Leaf Wooden Swing Gate (left leaf x=9..23, right leaf x=24..38, y=10..24)
    for lx0, lx1, is_left in ((9, 23, True), (24, 38, False)):
        # Vertical stile frames of gate leaf
        c.rect(lx0, 10, lx0 + 1, 24, cd[4])
        c.rect(lx1 - 1, 10, lx1, 24, wd[3])
        # Top, middle & bottom horizontal slats
        for ry in (11, 16, 22):
            c.rect(lx0, ry, lx1, ry + 1, cd[4] if ry == 11 else wd[4])
            c.hline(lx0, lx1, ry, cd[5])
        # Vertical picket slats inside leaf
        for vx in range(lx0 + 3, lx1 - 1, 3):
            c.vline(vx, 11, 23, wd[3])
            c.vline(vx - 1, 11, 23, cd[4])
        # Diagonal Z-brace rising from lower outer hinge corner toward central latch
        if is_left:
            c.line(lx0 + 1, 22, lx1 - 1, 12, cd[5])
            c.line(lx0 + 1, 23, lx1 - 1, 13, wd[2])
        else:
            c.line(lx1 - 1, 22, lx0 + 1, 12, cd[5])
            c.line(lx1 - 1, 23, lx0 + 1, 13, wd[2])

    # Forged wrought-iron strap hinges on left & right gateposts (y=12, y=22)
    for hy in (12, 22):
        c.hline(8, 12, hy, sl[3])
        c.px(9, hy, sl[5])
        c.hline(35, 39, hy, sl[3])
        c.px(38, hy, sl[5])

    # Central forged-iron sliding drop-latch bar & brass padlock ring at x=21..26, y=15..19
    c.rect(21, 16, 26, 17, sl[4])
    c.hline(21, 26, 16, sl[6])
    c.px(23, 18, yl[4])
    c.px(24, 18, yl[5])
    c.px(24, 19, yl[3])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 6. wf-w02-frm-mlk (2x2 = 32x32, formClass B)
# Weathered ranch bench holding gleaming tin milk churns, wooden butter churn, and round cheeses
# ---------------------------------------------------------------------------
def make_frm_mlk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    sl = R["steel"]
    cw = R["coolwhite"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    soi = R["soil"]

    c.shadow_under(3, 28, 28, 29, soi[0])

    # 3/4 Sturdy weathered cedar ranch dairy bench (top plane y=17..21, apron & stout legs y=22..28)
    c.poly([(5, 17), (26, 17), (28, 21), (3, 21)], cd[4])
    c.hline(5, 26, 17, cd[5])
    c.rect(3, 22, 28, 24, wd[3])
    c.hline(3, 28, 22, dw[1])
    # Four bench legs + lower stretcher shelf
    c.rect(4, 25, 6, 28, wd[3])
    c.rect(25, 25, 27, 28, wd[2])
    c.hline(6, 25, 26, wd[2])

    # 1) Coopered cedar stave butter churn with vertical wooden dasher pole in center-back (x=13..18, y=4..18)
    c.vline(15, 3, 9, cd[5])  # Wooden plunger stick
    c.vline(16, 3, 9, wd[3])
    c.rect(13, 9, 18, 18, cd[3])
    c.vline(13, 9, 18, cd[5])
    c.vline(18, 9, 18, wd[2])
    c.hline(13, 18, 9, cr[4])
    c.hline(13, 18, 12, sl[3])  # Iron barrel hoops
    c.hline(13, 18, 16, sl[3])

    # 2) Gleaming polished tin/steel Hateno milk churn can on left (x=5..12, y=7..19)
    c.rect(6, 11, 11, 19, sl[4])
    c.vline(6, 11, 19, sl[6])
    c.vline(7, 11, 19, cw[5])
    c.vline(11, 11, 19, sl[2])
    # Tapered shoulder, narrow neck & mushroom lid + side handles
    c.poly([(6, 11), (11, 11), (10, 9), (7, 9)], sl[5])
    c.rect(7, 7, 10, 8, sl[5])
    c.hline(7, 10, 7, cw[5])
    c.px(5, 12, sl[3])
    c.px(12, 12, sl[2])

    # 3) Stacked golden Hateno cheese wheels on right (x=19..26, y=12..19) with cut wedge interior
    # Bottom larger cheese wheel
    c.ellipse(22.5, 18, 4.0, 1.8, og[3])
    c.rect(19, 16, 26, 18, og[3])
    c.ellipse(22.5, 16, 4.0, 1.8, yl[4])
    # Sliced wedge notch revealing creamy pale interior
    c.poly([(22, 16), (26, 16), (25, 18), (22, 18)], cr[5])
    # Upper smaller golden cheese round
    c.rect(20, 13, 24, 15, og[4])
    c.hline(20, 24, 13, yl[5])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 7. wf-w02-frm-wtr (3x4 = 48x64, formClass C)
# Stilted frontier wooden farm water-tower barrel topped with a small spinning metal wind vane
# ---------------------------------------------------------------------------
def make_frm_wtr() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["stone"]
    sl = R["steel"]
    rt = R["rooftile"]
    tl = R["teal"]
    gl = R["glass"]
    rd = R["red"]
    yl = R["yellow"]
    soi = R["soil"]

    c.shadow_ellipse(24, 59, 17.5, 3.8, soi[0])

    # Four stone pier footing blocks + tapered timber stilts & X-bracing (y=36..58)
    for fx0 in (9, 31):
        c.rect(fx0 - 1, 55, fx0 + 3, 58, st[3])
        c.hline(fx0 - 1, fx0 + 3, 55, st[5])
    # Rear inner legs
    c.vline(15, 37, 54, wd[2])
    c.vline(28, 37, 54, wd[2])
    # Front tapered legs
    c.line(13, 36, 10, 55, cd[5])
    c.line(14, 36, 11, 55, wd[3])
    c.line(30, 36, 33, 55, cd[4])
    c.line(31, 36, 34, 55, dw[1])
    # Timber X-crossbracing + horizontal girt beam
    c.hline(11, 32, 45, wd[3])
    c.line(13, 37, 32, 53, wd[3])
    c.line(30, 37, 11, 53, cd[4])

    # Narrow wooden maintenance ladder up left side (x=7..10, y=24..56)
    c.vline(7, 24, 56, cd[5])
    c.vline(10, 24, 56, wd[3])
    for ry in range(27, 55, 4):
        c.hline(8, 9, ry, cd[4])

    # Iron outlet down-pipe, brass valve wheel & overflowing wooden stock trough at right base (x=25..41, y=37..59)
    c.vline(26, 37, 52, sl[4])
    c.vline(27, 37, 52, sl[2])
    c.px(25, 48, rd[4])  # red valve wheel
    # Wooden trough filled with sparkling turquoise spring water
    c.poly([(26, 52), (39, 52), (41, 55), (24, 55)], cd[4])
    c.poly([(27, 53), (38, 53), (39, 54), (26, 54)], tl[4])
    c.hline(29, 36, 53, gl[6])
    c.rect(24, 56, 41, 58, wd[3])
    c.vline(26, 50, 53, gl[5])  # water trickle from pipe

    # Timber tank deck joist platform (x=9..36, y=35..37)
    c.rect(9, 35, 36, 37, wd[3])
    c.hline(9, 36, 35, cd[5])

    # Coopered Redwood/Cedar Cylindrical Water Barrel Tank (x=11..34, y=16..35) with 3 riveted steel hoops
    for y in range(16, 35):
        for x in range(11, 35):
            rel = (x - 11) / 23.0
            stave_seam = (x - 11) % 3 == 0
            if stave_seam:
                col = wd[2]
            elif rel < 0.25:
                col = cd[5]
            elif rel < 0.62:
                col = cd[4]
            elif rel < 0.85:
                col = wd[3]
            else:
                col = dw[2]
            c.px(x, y, col)
    # Three galvanized steel tension hoops with rivets
    for hy in (19, 25, 31):
        c.hline(11, 34, hy, sl[4])
        c.hline(11, 34, hy + 1, sl[2])
        for rx_r in (14, 22, 30):
            c.px(rx_r, hy, sl[6])

    # Conical shingled barrel roof (x=9..36, y=10..16)
    c.poly([(9, 16), (36, 16), (23, 10)], rt[3])
    c.poly([(9, 16), (23, 16), (23, 10)], rt[5])
    c.hline(9, 36, 16, rt[2])

    # Spinning galvanized-steel farm wind-pump rotor & red-striped directional tail vane at top (y=2..10)
    c.vline(23, 6, 10, sl[4])
    # Directional tail fin extending right (x=24..32, y=5..8)
    c.poly([(24, 6), (32, 4), (32, 8), (24, 7)], sl[5])
    c.vline(30, 5, 7, rd[4])
    # Multi-blade steel wind rotor wheel on left-center (cx=20, cy=6, r=4)
    c.ellipse_ring(20, 6, 4.0, 4.0, sl[5], 24)
    for ang_deg in range(0, 360, 45):
        rad = math.radians(ang_deg)
        c.line(20, 6, int(round(20 + 4 * math.cos(rad))), int(round(6 + 4 * math.sin(rad))), sl[6])
    c.px(20, 6, yl[4])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 8. wf-w02-frm-wgn (3x2 = 48x32, formClass B)
# Retired wooden frontier wheelbarrow converted into a cheerful village flowerbed planter
# ---------------------------------------------------------------------------
def make_frm_wgn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    sl = R["steel"]
    soi = R["soil"]
    fol = R["foliage"]
    gn = R["green"]
    pk = R["pink"]
    yl = R["yellow"]
    og = R["orange"]
    bl = R["blue"]
    wh = R["white"]

    c.shadow_under(7, 38, 27, 28, soi[0])

    # Spoked iron-rimmed wooden front wheelbarrow wheel on left (cx=10, cy=22, r=5)
    c.ellipse(10, 22, 5.0, 5.0, sl[2])
    c.ellipse(10, 22, 4.0, 4.0, wd[4])
    c.ellipse(10, 22, 2.5, 2.5, dw[1])
    c.hline(7, 13, 22, cd[5])
    c.vline(10, 19, 25, cd[5])
    c.px(10, 22, yl[4])
    # Wheel axle bracket connecting to barrow nose
    c.line(10, 22, 15, 19, cd[4])

    # Wooden rear rest legs (x=30..33, y=21..27) + twin projecting push handles on right (x=34..43)
    c.rect(30, 21, 32, 27, wd[3])
    c.vline(30, 21, 27, cd[4])
    c.line(33, 15, 42, 14, wd[3])  # rear handle
    c.line(33, 18, 43, 17, cd[5])  # front sunlit handle
    c.line(33, 19, 43, 18, wd[2])

    # Trapezoidal 3/4 weathered cedar barrow planter box (x=13..35, y=12..22)
    c.poly([(14, 12), (35, 12), (33, 21), (16, 21)], wd[3])
    c.poly([(14, 12), (35, 12), (34, 15), (15, 15)], soi[1])  # Dark potting soil visible inside rim
    c.hline(15, 34, 15, cd[5])
    c.hline(16, 33, 18, wd[2])  # Plank seam
    # Iron corner straps
    c.vline(16, 15, 21, sl[3])
    c.vline(33, 15, 21, sl[3])

    # Clustered serrated foliage mound & trailing ivy spilling out of barrow planter
    for fx, fy, fv in ((17, 12, 0), (22, 10, 1), (27, 11, 0), (32, 12, 1), (20, 14, 0), (29, 14, 1)):
        stamp_vine_tuft(c, fx, fy, fv)
    # Trailing green ivy tendrils draping over front plank
    for vx, vlen in ((21, 5), (27, 4)):
        for dy in range(vlen):
            c.px(vx + (dy % 2), 16 + dy, fol[4 if dy < 2 else 3])
            if dy == 2:
                c.px(vx - 1, 16 + dy, gn[4])

    # Cheerful pink geraniums, golden marigolds & sky-blue blooms crowning the planter
    blooms = [
        (17, 10, pk[4], pk[5]),
        (21, 8, yl[4], yl[5]),
        (25, 9, bl[4], wh[6]),
        (29, 9, pk[4], pk[5]),
        (32, 11, og[4], yl[5]),
        (23, 12, pk[3], wh[6]),
    ]
    for bx, by, c_pet, c_hi in blooms:
        c.rect(bx - 1, by - 1, bx + 1, by + 1, c_pet)
        c.px(bx - 1, by - 1, c_hi)
        c.px(bx, by, yl[5])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 9. wf-w02-frm-box (1x2 = 16x32, formClass A)
# Charming painted teal-and-wood rural frontier roadside mailbox with raised red flag
# ---------------------------------------------------------------------------
def make_frm_box() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    tl = R["teal"]
    cr = R["cream"]
    rd = R["red"]
    yl = R["yellow"]
    soi = R["soil"]

    c.shadow_ellipse(8, 29, 5.5, 1.8, soi[0])

    # Stout cedar roadside post (x=7..9, y=14..28) + diagonal wooden knee brace + grass tuft
    c.rect(7, 14, 9, 28, wd[3])
    c.vline(7, 14, 28, cd[5])
    c.vline(9, 14, 28, dw[1])
    c.line(9, 18, 12, 15, cd[4])
    stamp_vine_tuft(c, 6, 28, 0)
    c.px(5, 26, yl[5])

    # Wooden mounting board under mailbox (x=3..13, y=14)
    c.hline(3, 13, 14, cd[5])

    # 3/4 Arched Painted Teal Rural Mailbox (x=3..13, y=7..13)
    # Vaulted teal tin body
    c.rect(3, 9, 13, 13, tl[3])
    c.hline(4, 12, 8, tl[4])
    c.hline(5, 11, 7, tl[5])
    # Front-left cream-painted hinged mail flap door (x=3..6, y=9..13) with brass pull knob
    c.rect(3, 9, 6, 13, cr[4])
    c.hline(4, 5, 8, cr[5])
    c.px(4, 10, yl[4])

    # Upright raised bright crimson mail-alert flag on right side (x=10..12, y=3..11)
    c.vline(10, 3, 11, rd[3])
    c.rect(10, 3, 12, 5, rd[4])
    c.px(10, 3, rd[5])
    c.px(10, 11, yl[4])  # brass pivot rivet

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 10. wf-w02-frm-stp (3x2 = 48x32, formClass B, decal: true)
# Flat path of three natural rounded fieldstone stepping stones inset into lush meadow grass
# ---------------------------------------------------------------------------
def make_frm_stp() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (decal:true -> flat walkable meadow stepping stones, zero vertical wall)
    st = R["stone"]
    fl = R["flagstone"]
    lw = R["lawn"]
    mos = R["moss"]
    fol = R["foliage"]
    wh = R["white"]
    yl = R["yellow"]

    # Three organic staggered fieldstone slabs along gentle meadow path curve
    stones = [
        (11, 18, 6.2, 4.2, st),
        (24, 14, 6.8, 4.5, fl),
        (37, 18, 6.0, 4.0, st),
    ]
    for scx, scy, srx, sry, sr in stones:
        # Low-contrast grass cushion tufts & tiny meadow clovers cradling stone edge
        for ang_deg in (25, 115, 205, 315):
            rad = math.radians(ang_deg)
            gx = int(round(scx + (srx + 1.2) * math.cos(rad)))
            gy = int(round(scy + (sry + 1.0) * math.sin(rad)))
            c.ellipse(gx, gy, 2.0, 1.2, lw[2])
            c.px(gx - 1, gy, lw[3])
            c.px(gx, gy - 1, mos[3])

        # 1px recessed soil/stone seat crease (only 1px flat thickness!)
        c.ellipse(scx + 0.4, scy + 0.8, srx, sry, sr[1])
        # Smooth flat river-worn top face bathed in top-left daylight
        c.ellipse(scx, scy, srx - 0.4, sry - 0.4, sr[3])
        c.ellipse(scx - 0.7, scy - 0.4, srx * 0.75, sry * 0.72, sr[4])
        c.ellipse(scx - 1.3, scy - 0.8, srx * 0.45, sry * 0.42, sr[5])
        # Subtle stone grain fleck
        c.px(int(scx + 2), int(scy + 1), sr[2])

    # Tiny white & yellow clover blossoms in the grass fringes between stepping stones
    c.px(17, 19, wh[6])
    c.px(18, 19, lw[4])
    c.px(31, 13, yl[5])
    c.px(30, 14, fol[4])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wf-w02-frm-wnd", 3, 5, "Class C", make_frm_wnd),
    ("wf-w02-frm-scr", 2, 3, "Class B", make_frm_scr),
    ("wf-w02-frm-pmp", 3, 2, "Class B", make_frm_pmp),
    ("wf-w02-frm-fnc", 3, 2, "Class B", make_frm_fnc),
    ("wf-w02-frm-gat", 3, 2, "Class B", make_frm_gat),
    ("wf-w02-frm-mlk", 2, 2, "Class B", make_frm_mlk),
    ("wf-w02-frm-wtr", 3, 4, "Class C", make_frm_wtr),
    ("wf-w02-frm-wgn", 3, 2, "Class B", make_frm_wgn),
    ("wf-w02-frm-box", 1, 2, "Class A", make_frm_box),
    ("wf-w02-frm-stp", 3, 2, "Class B (decal)", make_frm_stp),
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
    """Render 5x2 4x nearest-neighbor + strictly non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 352, 444
    hdr_h = 38
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 20, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "WF02 Ancient Shrine, Flora & Highland - Batch wf02_b06 Frontier Farm, Windmill & Ranch (4x QA | fable-city.json)",
        fill=(244, 236, 220, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 31, 42, 255),
            outline=(86, 74, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 46, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(62, 55, 68, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 72, 90, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 72, 90, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(116, 102, 122, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 42, 54, 255), outline=(122, 106, 126, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wf-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 48), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 28), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 172, 178, 255))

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
            raise ValueError(f"{item_id}: objectgen_v2 verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("wf02_b06", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
