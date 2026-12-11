#!/usr/bin/env python3
"""Strict 1-Pass pixel-art generator for FM04 batch fm04_b01.

World: farm_valley
Collection: fm04_winery_festival_apiary / Batch: fm04_b01
Title: 포도원 와이너리 압착기·오크통·포도덩굴 아치·시음대 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (strictly locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down view, warm top-left daylight.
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
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
REPO_ROOT = BATCH_DIR.parents[4]
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OBJGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "farm-valley.json"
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
    """Pixel-art canvas locked strictly to palette RGBA tuples."""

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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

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


def fill_oak_plane(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    tone: str = "cha",
    vertical: bool = False,
    bias: int = 0,
) -> None:
    ramp = R[tone]
    n = len(ramp)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            fx = (x - x0) / max(1, x1 - x0)
            fy = (y - y0) / max(1, y1 - y0)
            idx = int(round((n - 2) - (0.6 * fx + 0.8 * fy) * 1.6)) + bias
            if vertical:
                if (x - x0) > 0 and (x - x0) % 3 == 0:
                    idx -= 1
            else:
                if (y - y0) > 0 and (y - y0) % 3 == 0:
                    idx -= 1
            idx = max(1, min(n - 1, idx))
            c.px(x, y, ramp[idx])


def draw_grape_bunch(c: Canvas, top_x: int, top_y: int, size: str = "md", green: bool = False) -> None:
    """Draw a tapered multi-berry grape cluster (strictly irregular berry arrangement)."""
    rt = R["rooftile"]
    pk = R["pink"]
    nv = R["navy"]
    gr = R["green"]
    fl = R["foliage"]
    if green:
        c_dark, c_mid, c_lit, c_hi = fl[2], gr[3], gr[4], gr[5]
    else:
        c_dark, c_mid, c_lit, c_hi = rt[0], rt[1], pk[1], nv[4]

    if size == "sm":
        rows = [(-1, 1), (-1, 1), (0, 0)]
    elif size == "lg":
        rows = [(-2, 2), (-3, 2), (-2, 2), (-2, 1), (-1, 1), (-1, 0), (0, 0)]
    else:
        rows = [(-2, 1), (-2, 2), (-1, 1), (-1, 0), (0, 0)]

    for dy, (xa, xb) in enumerate(rows):
        for dx in range(xa, xb + 1):
            bx, by = top_x + dx, top_y + dy
            berry_mod = (dx * 3 + dy * 5) % 4
            if dx <= xa and dy <= 2:
                col = c_hi if berry_mod == 0 else c_lit
            elif berry_mod == 1:
                col = c_lit
            elif berry_mod == 2:
                col = c_mid
            else:
                col = c_dark if dx >= xb else c_mid
            c.px(bx, by, col)


def draw_serrated_vine_foliage(
    c: Canvas,
    clusters: list[tuple[int, int, int, int]],
    clip_y_max: int = 45,
) -> None:
    """Sculpt clustered irregular multi-lobed serrated grapevine foliage (ZERO smooth ovals)."""
    fl = R["foliage"]
    gr = R["green"]
    md = R["midori"]
    pts: dict[tuple[int, int], tuple[int, int]] = {}

    for idx, (cx, cy, rx, ry) in enumerate(clusters):
        for dy in range(-ry - 2, ry + 3):
            for dx in range(-rx - 2, rx + 3):
                x, y = cx + dx, cy + dy
                if not (1 <= x <= c.w - 2 and 1 <= y <= clip_y_max):
                    continue
                # Serrated 5-tooth grape-leaf angular modulation
                tooth = ((dx * 11 + dy * 7 + idx * 5) % 7) - 3
                lobe = 1.0 + 0.16 * tooth - 0.08 * ((abs(dx) + abs(dy)) % 2)
                dist = (dx * dx) / max(1.0, float(rx * rx)) + (dy * dy) / max(1.0, float(ry * ry))
                if dist <= lobe:
                    pts[(x, y)] = (cx, cy)
        # Explicit serrated leaf tips jutting asymmetrically
        serrations = [
            (-rx - 1, -1),
            (-rx, -ry),
            (0, -ry - 1),
            (rx + 1, -1),
            (rx, ry),
            (-rx + 1, ry + 1),
            (1, ry + 1),
        ]
        for sdx, sdy in serrations:
            sx, sy = cx + sdx, cy + sdy
            if 1 <= sx <= c.w - 2 and 1 <= sy <= clip_y_max:
                pts[(sx, sy)] = (cx, cy)

    for (x, y), (cx, cy) in pts.items():
        up = (x, y - 1) in pts
        dn = (x, y + 1) in pts
        lf = (x - 1, y) in pts
        rt_n = (x + 1, y) in pts
        light = (cx - x) * 0.9 + (cy - y) * 1.3
        h = (x * 5 + y * 3) % 5

        if not dn and up:
            col = fl[1] if h != 0 else fl[0]
        elif not rt_n and y >= cy:
            col = fl[2]
        elif not up and x <= cx + 1:
            col = gr[5] if h in (0, 2) else fl[5]
        elif not lf and y <= cy:
            col = gr[4] if h != 1 else fl[5]
        elif light >= 1.7:
            col = gr[5] if h == 0 else (gr[4] if h in (1, 2) else fl[5])
        elif light >= 0.2:
            col = fl[4] if h != 3 else gr[3]
        elif light >= -1.3:
            col = fl[3] if h != 2 else md[3]
        else:
            col = fl[1] if h in (0, 3) else fl[2]
        c.px(x, y, col)


# ---------------------------------------------------------------------------
# 1. fm-w04-win-prs (2x3 = 32x48, Class B)
# Traditional slatted-oak screw vineyard grape press dripping purple wine must
# ---------------------------------------------------------------------------
def make_win_prs() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    st = R["steel"]
    kr = R["kuro"]
    rt = R["rooftile"]
    pk = R["pink"]
    br = R["brick"]

    # Sturdy timber trestle legs & catching tub at bottom (y=33..45)
    c.rect(5, 36, 8, 44, wd[2])
    c.vline(5, 36, 44, cd[3])
    c.rect(23, 36, 26, 44, dw[3])
    c.vline(23, 36, 44, wd[3])

    # Small oak must-catching bucket below spout (x=11..20, y=38..45)
    c.ellipse(15.5, 44.0, 4.5, 1.8, wd[2])
    c.rect(11, 39, 20, 44, wd[3])
    for bx in range(12, 20, 2):
        c.vline(bx, 39, 44, ch[4] if bx < 16 else wd[4])
    c.hline(11, 20, 41, st[2])
    c.hline(11, 20, 43, st[1])
    # 3/4 bucket top rim & gleaming purple wine must pool inside
    c.ellipse(15.5, 39.0, 4.6, 2.0, cd[4])
    c.ellipse(15.5, 39.2, 3.6, 1.3, rt[1])
    c.px(14, 39, pk[2])
    c.px(15, 39, pk[3])

    # Heavy circular oak catchment platter deck & front pouring spout (y=31..37)
    c.ellipse(15.5, 34.0, 11.5, 3.8, dw[3])
    c.ellipse(15.5, 32.8, 11.5, 3.6, wd[4])
    c.ellipse(15.5, 32.4, 10.2, 2.8, rt[1])  # rich wine juice channel around basket
    # Front wooden pouring lip + dripping purple must stream into bucket
    c.rect(14, 34, 17, 37, cd[3])
    c.vline(15, 34, 39, rt[2])
    c.px(16, 36, pk[2])
    c.px(15, 38, pk[3])

    # Slatted cylindrical oak stave press basket (x=7..24, y=17..33)
    for x in range(7, 25):
        rel = (x - 7) / 17.0
        is_gap = (x - 7) % 3 == 2
        if is_gap:
            # Crushed purple grape pulp peeking through stave gaps!
            col = rt[1] if rel < 0.6 else br[1]
            c.vline(x, 19, 32, col)
            if x in (9, 15, 18):
                c.px(x, 27, pk[2])
                c.px(x, 30, rt[2])
        else:
            if rel < 0.25:
                scol = ch[6]
            elif rel < 0.55:
                scol = ch[5]
            elif rel < 0.8:
                scol = ch[4]
            else:
                scol = wd[3]
            c.vline(x, 18, 32, scol)

    # Twin wrought-iron Forged Hoops with rivets clamping the stave basket
    for hy in (21, 29):
        c.hline(7, 24, hy, kr[2])
        c.hline(8, 23, hy + 1, st[3])
        c.px(10, hy, st[5])
        c.px(16, hy + 1, st[5])
        c.px(21, hy, kr[1])

    # 3/4 Top Opening of Slatted Press Basket + Half-moon Oak Press Blocks & Crushed Grapes (y=14..19)
    c.ellipse(15.5, 17.5, 8.8, 3.2, cd[5])
    c.ellipse(15.5, 17.7, 7.6, 2.4, rt[1])
    # Crushed grape mound + oak pressing half-discs inside top plane
    for gx, gy, gc in ((10, 17, pk[1]), (12, 18, rt[2]), (19, 17, pk[2]), (21, 18, rt[1]), (14, 19, pk[3])):
        c.px(gx, gy, gc)
    c.rect(11, 16, 20, 18, ch[5])
    c.hline(11, 20, 16, ch[7])

    # Heavy Timber Arch Yoke Posts & Crossbeam framing the screw press (y=8..33)
    c.rect(5, 10, 7, 33, wd[3])
    c.vline(5, 10, 33, cd[5])
    c.rect(24, 10, 26, 33, dw[4])
    c.vline(24, 10, 33, wd[4])
    # Massive 3/4 top crossbeam (x=4..27, y=8..12)
    c.rect(4, 8, 27, 9, cd[6])
    c.rect(4, 10, 27, 12, wd[4])
    c.hline(4, 27, 12, dw[2])

    # Central Threaded Iron Press Screw + Cast-Iron Capstan Turn-Bar (y=3..17)
    for sy in range(3, 17):
        c.px(15, sy, st[5] if sy % 2 == 0 else st[3])
        c.px(16, sy, kr[2] if sy % 2 == 0 else st[2])
    # Iron collar nut & wooden T-handle lever arms at top (x=7..24, y=4..6)
    c.rect(13, 6, 18, 8, st[3])
    c.hline(13, 18, 6, st[5])
    c.line(7, 4, 24, 6, kr[3])
    c.line(7, 5, 24, 7, st[4])
    # Wooden grip knobs at ends of screw handle
    c.rect(6, 3, 8, 5, ch[6])
    c.rect(23, 5, 25, 7, ch[5])

    c.shadow_under(5, 26, 44, 46, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 2. fm-w04-win-keg (3x2 = 48x32, Class B)
# Sturdy timber cellar rack cradling four banded oak wine barrels with brass taps
# ---------------------------------------------------------------------------
def make_win_keg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    st = R["steel"]
    kr = R["kuro"]
    rt = R["rooftile"]
    pk = R["pink"]

    # Timber cellar saddle-rack posts & crossbeams (x=3..44, y=14..29)
    c.rect(4, 15, 43, 28, dw[2])
    # Lower timber cradle beam
    fill_oak_plane(c, 3, 24, 44, 27, tone="wood", bias=0)
    c.hline(3, 44, 24, cd[4])
    # Vertical rack legs (left, center, right)
    for lx in (5, 22, 40):
        c.rect(lx, 13, lx + 2, 29, wd[3])
        c.vline(lx, 13, 29, cd[4])
    # Upper saddle beam
    fill_oak_plane(c, 4, 14, 43, 16, tone="wood", bias=1)

    def draw_barrel(cx: int, cy: int, rx: int, ry_front: int) -> None:
        # 3/4 Top-rear rounded barrel body receding upward-back (depth 6px)
        for d in range(6, 0, -1):
            bcol = ch[6] if d >= 4 else ch[5]
            c.ellipse(cx, cy - d, rx - (6 - d) * 0.15, ry_front - 0.5, bcol)
        # Iron hoops curving across 3/4 barrel top back
        for d in (5, 2):
            c.ellipse(cx, cy - d, rx, ry_front - 0.4, st[3])
            c.ellipse(cx, cy - d + 0.6, rx - 0.3, ry_front - 0.6, ch[5])
        # Stave plank lines on barrel top
        for sx in range(cx - rx + 2, cx + rx - 1, 3):
            c.line(sx, cy - 6, sx, cy - 1, wd[4])
        # Top red bung stopper on upper barrel stave
        c.rect(cx - 1, cy - 5, cx, cy - 4, rt[2])

        # Circular 3/4 front barrel head face (recessed stave chime + coopered head planks)
        c.ellipse(cx, cy + 1, rx, ry_front, wd[3])          # outer chime rim
        c.ellipse(cx, cy + 1, rx - 0.8, ry_front - 0.6, st[2])  # iron head hoop
        c.ellipse(cx, cy + 1, rx - 1.6, ry_front - 1.3, ch[4])  # recessed oak head
        # Coopered horizontal plank seams & sunlit top bevel on head
        c.hline(cx - rx + 3, cx + rx - 3, cy - 1, ch[6])
        c.hline(cx - rx + 3, cx + rx - 3, cy + 1, wd[3])
        c.hline(cx - rx + 3, cx + rx - 3, cy + 3, wd[2])
        # Wine vintage chalk/wax stamp & gleaming brass spigot tap protruding at bottom center!
        c.px(cx - 2, cy, rt[2])
        c.px(cx + 2, cy, rt[2])
        c.rect(cx - 1, cy + 1, cx + 1, cy + 3, yl[4])  # brass tap collar
        c.px(cx, cy + 1, yl[5])                         # brass T-key gleam
        c.px(cx, cy + 4, ch[6])                         # downward spout tip
        c.px(cx, cy + 5, pk[2])                         # tiny ruby wine drop!

    # Bottom tier: two large oak barrels (left cx=14, right cx=33, cy=21)
    draw_barrel(14, 21, 8, 6)
    draw_barrel(33, 21, 8, 6)

    # Top tier: two oak barrels nestled onto upper saddle rack (left cx=14, right cx=33, cy=10)
    draw_barrel(14, 10, 7, 5)
    draw_barrel(33, 10, 7, 5)

    # Small ceramic tasting cup catching drips at bottom right
    c.rect(32, 27, 35, 29, R["cream"][5])
    c.hline(32, 35, 27, rt[2])

    c.shadow_under(4, 43, 29, 30, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 3. fm-w04-win-arc (4x3 = 64x48, Class C)
# Rustic cedar vineyard pergola arbor draped with irregular leafy grapevine clusters & purple grapes
# CRITICAL FOLIAGE RULE: Clustered irregular multi-lobed serrated organic foliage!
# ---------------------------------------------------------------------------
def make_win_arc() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    stn = R["stone"]
    fl = R["foliage"]

    # Rear pergola posts in 3/4 perspective (set higher & slightly inset: y=10..38)
    for rx in (12, 48):
        # Fieldstone plinth base for rear post
        c.rect(rx - 1, 35, rx + 4, 39, stn[2])
        c.hline(rx - 1, rx + 4, 35, stn[4])
        # Cedar post shaft
        c.rect(rx, 11, rx + 3, 35, wd[2])
        c.vline(rx, 11, 35, wd[4])

    # Front cedar pergola posts with stone bases (x=6..9 and x=54..57, y=14..44)
    for fx in (6, 54):
        c.rect(fx - 1, 40, fx + 4, 45, stn[3])
        c.hline(fx - 1, fx + 4, 40, stn[5])
        c.hline(fx - 1, fx + 4, 45, stn[1])
        c.rect(fx, 14, fx + 3, 40, wd[3])
        c.vline(fx, 14, 40, cd[5])
        c.vline(fx + 1, 14, 40, ch[5])
        # Diagonal knee-brace corbels under pergola beam
        if fx < 32:
            c.line(fx + 3, 21, fx + 9, 15, cd[4])
            c.line(fx + 3, 22, fx + 10, 15, wd[3])
        else:
            c.line(fx, 21, fx - 6, 15, cd[4])
            c.line(fx, 22, fx - 7, 15, wd[3])

    # 3/4 Top Pergola Trellis Roof Grid (receding from front beam y=14 up to rear beam y=6)
    # Rear tie-beam
    c.rect(8, 7, 55, 9, wd[3])
    c.hline(8, 55, 7, cd[5])
    # Side rafters connecting rear to front
    c.poly([(11, 7), (15, 7), (10, 15), (6, 15)], cd[4])
    c.poly([(48, 7), (52, 7), (57, 15), (53, 15)], cd[4])
    # Seven projecting purlin rafters across top plane (with notched rafter tails!)
    for px_i in range(4, 60, 7):
        c.rect(px_i, 5, px_i + 2, 16, ch[5])
        c.vline(px_i, 5, 16, cd[6])
        c.px(px_i + 1, 16, wd[2])
    # Front main crossbeam with carved notched ends (x=2..61, y=13..15)
    c.rect(2, 13, 61, 15, wd[4])
    c.hline(2, 61, 13, cd[6])
    c.hline(2, 61, 15, dw[2])

    # Gnarled woody grapevines spiraling up both cedar posts into canopy!
    for vy in range(16, 40):
        off_l = int(round(math.sin(vy * 0.45) * 1.6))
        c.px(8 + off_l, vy, wd[2])
        c.px(9 + off_l, vy, ch[4])
        off_r = int(round(math.cos(vy * 0.45) * 1.6))
        c.px(55 + off_r, vy, wd[2])
        c.px(54 + off_r, vy, ch[4])

    # Irregular multi-lobed serrated grapevine foliage clusters cascading across trellis & posts
    # (Leaves center archway x=16..47 below y=22 open for clean RPG walk-under readability!)
    vine_lobes = [
        (9, 10, 5, 4),
        (16, 8, 5, 4),
        (23, 11, 6, 4),
        (31, 8, 6, 4),
        (39, 10, 6, 4),
        (47, 8, 5, 4),
        (54, 11, 5, 4),
        (7, 16, 4, 4),
        (13, 15, 4, 3),
        (27, 14, 5, 3),
        (36, 14, 4, 3),
        (50, 15, 4, 3),
        (56, 17, 4, 4),
        (8, 23, 3, 4),
        (55, 24, 3, 4),
    ]
    draw_serrated_vine_foliage(c, vine_lobes, clip_y_max=32)

    # Curled vine tendrils hanging delicately under arch
    for tx, ty in ((19, 16), (20, 17), (43, 16), (42, 17), (32, 16)):
        c.px(tx, ty, fl[4])

    # Plump hanging purple & muscat-green grape clusters dangling under the pergola beam!
    draw_grape_bunch(c, 14, 16, "lg", green=False)
    draw_grape_bunch(c, 22, 15, "md", green=True)
    draw_grape_bunch(c, 29, 16, "lg", green=False)
    draw_grape_bunch(c, 37, 15, "md", green=False)
    draw_grape_bunch(c, 45, 16, "lg", green=False)
    draw_grape_bunch(c, 51, 17, "sm", green=True)
    draw_grape_bunch(c, 9, 21, "md", green=False)
    draw_grape_bunch(c, 54, 21, "md", green=False)

    c.shadow_under(5, 11, 45, 46, stn[1])
    c.shadow_under(53, 59, 45, 46, stn[1])
    c.shadow_under(11, 16, 39, 40, stn[1])
    c.shadow_under(47, 52, 39, 40, stn[1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 4. fm-w04-win-bar (4x2 = 64x32, Class B)
# Warm oak vineyard tasting counter displaying dark-green wine bottles, ruby goblets, and golden cheese
# ---------------------------------------------------------------------------
def make_win_bar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    fl = R["foliage"]
    gr = R["green"]
    gl = R["glass"]
    rt = R["rooftile"]
    pk = R["pink"]
    wh = R["white"]
    st = R["stone"]

    # Base plinth kickboard (x=3..60, y=26..29)
    c.rect(4, 26, 59, 29, dw[2])
    c.hline(4, 59, 29, dw[1])

    # Warm paneled oak front counter facade (x=3..60, y=14..26) — 3 carved recessed panels
    fill_oak_plane(c, 3, 14, 60, 26, tone="wood", vertical=True, bias=1)
    for px0, px1 in ((6, 20), (24, 39), (43, 57)):
        c.frame(px0, 16, px1, 24, dw[2])
        fill_oak_plane(c, px0 + 1, 17, px1 - 1, 23, tone="cha", vertical=False, bias=-1)
        c.hline(px0 + 1, px1 - 1, 23, cd[4])
    # Center panel grape-cluster brass medallion emblem
    c.px(31, 19, yl[5])
    c.px(32, 19, yl[4])
    c.px(31, 20, yl[4])
    c.px(32, 20, ch[6])
    c.px(31, 21, ch[5])

    # 3/4 Top Polished Butcher-Block Oak Tasting Countertop (x=2..61, y=7..14)
    fill_oak_plane(c, 2, 7, 61, 12, tone="cedar", vertical=False, bias=1)
    c.hline(2, 61, 7, cd[6])
    c.hline(2, 61, 13, wd[4])
    c.hline(2, 61, 14, dw[3])

    # White linen tasting runner mat in center-right (x=22..44, y=8..12)
    c.rect(22, 8, 44, 12, wh[5])
    c.hline(22, 44, 12, rt[3])  # burgundy hem stripe

    # Left cluster: 3 dark-green vintage wine bottles with crimson wax necks & cream labels (y=1..11)
    for bx, bh in ((7, 2), (12, 1), (17, 3)):
        # Bottle body
        c.rect(bx, bh + 4, bx + 3, 11, fl[1])
        c.vline(bx, bh + 4, 11, fl[3])
        c.vline(bx + 1, bh + 4, 11, gr[4])  # sunlit green glass gleam
        # Cream vintage label with tiny red crest
        c.rect(bx + 1, bh + 6, bx + 2, bh + 8, wh[5])
        c.px(bx + 1, bh + 7, rt[2])
        # Bottle neck + crimson wax capsule
        c.rect(bx + 1, bh + 1, bx + 2, bh + 3, fl[2])
        c.rect(bx + 1, bh, bx + 2, bh + 1, rt[3])

    # Center cluster: 3 crystal stemmed goblets poured with ruby & white wine (x=25, 31, 37)
    for gx, is_red in ((25, True), (31, True), (37, False)):
        # Bowl
        c.rect(gx, 5, gx + 2, 7, gl[5])
        wcol = rt[2] if is_red else yl[4]
        whi_g = pk[3] if is_red else yl[5]
        c.hline(gx, gx + 2, 6, wcol)
        c.px(gx, 5, wh[6])
        c.px(gx + 1, 6, whi_g)
        # Stem & foot
        c.px(gx + 1, 8, gl[5])
        c.hline(gx, gx + 2, 9, gl[4])

    # Right cluster: Wooden paddle board with golden cheese wheel + wedge + purple grapes (x=46..58, y=5..11)
    c.rect(46, 8, 58, 11, ch[4])
    c.hline(46, 58, 8, ch[6])
    # Plump golden cheese wheel with cut wedge
    c.ellipse(50.5, 7.5, 3.2, 2.0, ch[5])
    c.ellipse(50.5, 6.8, 3.2, 1.8, yl[5])
    c.px(51, 7, yl[3])
    c.px(54, 8, yl[5])  # cheese slice wedge
    c.px(54, 9, ch[6])
    # Mini grape garnish on platter
    draw_grape_bunch(c, 56, 7, "sm", green=False)

    c.shadow_under(3, 60, 29, 30, st[1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 5. fm-w04-win-shf (3x3 = 48x48, Class B)
# Floor-to-ceiling diamond-grid oak wine cellar rack stocked with crimson-sealed bottles
# ---------------------------------------------------------------------------
def make_win_shf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    fl = R["foliage"]
    gr = R["green"]
    rt = R["rooftile"]
    pk = R["pink"]
    yl = R["yellow"]
    wh = R["white"]
    st = R["stone"]

    # 3/4 Top cornice board of tall oak wine cabinet (x=4..43, y=3..8)
    fill_oak_plane(c, 4, 3, 43, 7, tone="cedar", bias=1)
    c.hline(4, 43, 3, cd[6])
    c.hline(4, 43, 8, wd[4])

    # Recessed dark cellar cabinet backplane (x=6..41, y=9..42)
    c.rect(6, 9, 41, 42, dw[1])

    # Diamond X-grid oak lattice dividers across cabinet interior!
    for offset in range(-28, 40, 8):
        for dy in range(0, 34):
            x_d1 = 7 + offset + dy
            x_d2 = 40 - offset - dy
            y_d = 9 + dy
            if 7 <= x_d1 <= 40:
                c.px(x_d1, y_d, ch[5])
                if 7 <= x_d1 + 1 <= 40:
                    c.px(x_d1 + 1, y_d, wd[3])
            if 7 <= x_d2 <= 40:
                c.px(x_d2, y_d, ch[4])
                if 7 <= x_d2 - 1 <= 40:
                    c.px(x_d2 - 1, y_d, wd[2])

    # Stocked horizontal wine bottle necks & shoulders protruding in 3/4 depth from diamond cubbies!
    rows_y = [12, 16, 20, 24, 28, 32, 36, 40]
    for r_idx, ry in enumerate(rows_y):
        start_x = 10 if r_idx % 2 == 0 else 14
        for bx in range(start_x, 39, 8):
            # Leave 2 cubbies empty so diamond lattice structure reads unmistakably!
            if (r_idx == 2 and bx == 26) or (r_idx == 5 and bx == 14):
                continue
            # Dark green glass bottle shoulder recessed in cubby
            c.rect(bx - 2, ry - 1, bx + 2, ry + 1, fl[2])
            c.px(bx - 1, ry - 1, gr[4])
            # Protruding bottle neck & crimson or gold foil wax seal cap
            seal_gold = ((r_idx + bx) % 5 == 0)
            scol = yl[4] if seal_gold else rt[2]
            shicol = yl[5] if seal_gold else pk[3]
            c.rect(bx - 1, ry - 1, bx, ry, scol)
            c.px(bx - 1, ry - 1, shicol)

    # Outer heavy oak cabinet side stiles, upper arch frieze & bottom plinth feet (y=8..45)
    fill_oak_plane(c, 4, 8, 6, 44, tone="wood", vertical=True, bias=1)
    fill_oak_plane(c, 41, 8, 43, 44, tone="wood", vertical=True, bias=0)
    c.rect(4, 8, 43, 10, wd[4])
    c.hline(4, 43, 8, cd[5])
    # Brass cellar plaque at top center + couple of standing bottles on top cornice
    c.rect(21, 9, 26, 10, yl[4])
    c.px(22, 9, wh[5])
    # Standing decanter & wine bottle on top shelf (x=11..18, y=1..5)
    c.rect(12, 2, 14, 5, fl[2])
    c.px(12, 3, gr[4])
    c.px(13, 1, rt[3])
    # Bottom cabinet base rail & bracket feet
    c.rect(4, 42, 43, 44, wd[3])
    c.hline(4, 43, 42, cd[4])
    c.rect(5, 44, 9, 45, dw[3])
    c.rect(38, 44, 42, 45, dw[3])

    c.shadow_under(5, 42, 45, 46, st[1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 6. fm-w04-win-vat (2x2 = 32x32, Class B)
# Wide iron-hooped oak fermentation vat brimming with crushed purple vineyard grapes + paddle
# ---------------------------------------------------------------------------
def make_win_vat() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    st = R["steel"]
    kr = R["kuro"]
    rt = R["rooftile"]
    pk = R["pink"]
    nv = R["navy"]
    fl = R["foliage"]

    # Wide round oak stave vat front elevation (x=3..27, y=11..27)
    c.ellipse(15.0, 26.0, 12.0, 3.8, wd[3])
    for x in range(3, 28):
        rel = (x - 3) / 24.0
        arc_drop = int(round(math.sin((1.0 - abs(rel - 0.5) * 2.0) * 1.4) * 2.0))
        y_bot = 25 + arc_drop
        if (x - 3) % 3 == 0 and 4 < x < 26:
            col = dw[3]  # stave seam
        elif rel < 0.25:
            col = ch[6]
        elif rel < 0.58:
            col = ch[5]
        elif rel < 0.82:
            col = ch[4]
        else:
            col = wd[3]
        c.vline(x, 12, y_bot, col)

    # Two curved riveted iron bands hugging vat cylinder
    for hy in (17, 23):
        for x in range(3, 28):
            rel = abs((x - 15.0) / 12.0)
            dy = int(round((1.0 - rel * rel) * 2.2))
            hcol = st[4] if x < 14 else (st[3] if x < 21 else kr[2])
            c.px(x, hy + dy, hcol)
            c.px(x, hy + dy + 1, kr[1])
        c.px(9, hy + 2, st[5])
        c.px(20, hy + 2, st[4])

    # 3/4 Top Oval Rim of Oak Vat (cx=15, cy=11, rx=12, ry=4.5)
    c.ellipse(15.0, 11.0, 12.2, 4.8, cd[5])
    c.ellipse(15.0, 11.2, 10.6, 3.7, rt[0])

    # Brimming mound of crushed purple grapes, froth bubbles, & green grape leaves inside vat!
    for y in range(8, 15):
        for x in range(5, 26):
            dx = (x - 15.0) / 10.2
            dy = (y - 11.0) / 3.4
            if dx * dx + dy * dy <= 1.0:
                m = (x * 7 + y * 5) % 6
                if m == 0:
                    gcol = pk[3]  # bright lavender must foam highlight
                elif m in (1, 2):
                    gcol = pk[1]
                elif m == 3:
                    gcol = rt[2]
                elif m == 4:
                    gcol = nv[3]
                else:
                    gcol = rt[1]
                c.px(x, y, gcol)
    # Couple of fresh green grape leaves floating on must surface
    c.px(10, 10, fl[5])
    c.px(11, 10, fl[4])
    c.px(10, 11, fl[3])

    # Long wooden punch-down stirring paddle leaning diagonally out of vat (top-right x=28, y=2)
    c.line(17, 11, 28, 2, ch[6])
    c.line(18, 11, 28, 3, wd[4])
    c.px(17, 11, pk[2])  # wine-stained paddle neck

    c.shadow_under(4, 26, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 7. fm-w04-win-crt (3x2 = 48x32, Class B)
# Weathered wooden vineyard harvest cart loaded with wicker baskets overflowing with purple & green grapes
# ---------------------------------------------------------------------------
def make_win_crt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    sw = R["straw"]
    st = R["steel"]
    fl = R["foliage"]
    gr = R["green"]

    # Rear spoked wheel peeking behind cart bed (cx=17, cy=23)
    c.ellipse(17.0, 23.0, 4.5, 4.5, dw[2])
    c.ellipse(17.0, 23.0, 2.8, 2.8, wd[2])

    # Right push-handles & front wooden support leg prop (x=35..45, y=14..28)
    c.line(34, 17, 45, 13, cd[5])
    c.line(34, 18, 45, 14, wd[4])
    c.line(32, 15, 43, 11, cd[4])
    # Wooden support leg resting on ground at right
    c.rect(34, 21, 36, 28, wd[3])
    c.vline(34, 21, 28, cd[4])

    # 3/4 Slatted Wooden Cart Bed Box (x=5..36, y=12..23)
    # Interior bed floor & back sideboard
    fill_oak_plane(c, 6, 11, 35, 16, tone="wood", bias=0)
    c.hline(6, 35, 11, cd[5])

    # Three woven wicker harvest baskets packed inside cart bed, overflowing with purple & muscat grapes!
    baskets = [(11, 12, False), (20, 11, True), (29, 12, False)]
    for bcx, bcy, is_green in baskets:
        # Wicker basket body
        c.rect(bcx - 4, bcy, bcx + 4, bcy + 5, sw[3])
        for wx in range(bcx - 4, bcx + 5):
            for wy in range(bcy, bcy + 5):
                if (wx + wy) % 2 == 0:
                    c.px(wx, wy, sw[4] if wx < bcx + 1 else sw[2])
        c.hline(bcx - 4, bcx + 4, bcy, sw[5])
        # Overflowing grape cluster mound + jagged leaf sprigs
        draw_grape_bunch(c, bcx - 1, bcy - 4, "md", green=is_green)
        draw_grape_bunch(c, bcx + 2, bcy - 3, "sm", green=not is_green if bcx == 20 else is_green)
        c.px(bcx - 3, bcy - 2, gr[5])
        c.px(bcx - 2, bcy - 3, fl[4])
        c.px(bcx + 3, bcy - 2, fl[4])

    # Front slatted wooden cart sideboard overlapping bottom of baskets (x=5..36, y=16..22)
    fill_oak_plane(c, 5, 16, 36, 22, tone="cha", bias=0)
    c.hline(5, 36, 16, cd[6])
    c.hline(5, 36, 19, dw[2])  # horizontal slat gap
    c.hline(5, 36, 22, dw[3])
    # Iron corner brackets on cart body
    for kx in (6, 20, 35):
        c.vline(kx, 16, 22, st[3])

    # Dangling purple grape cluster spilling over front cart rail!
    draw_grape_bunch(c, 13, 16, "sm", green=False)

    # Front large spoked wooden cart wheel with iron tire rim (cx=18, cy=24, r=5.2)
    wx_c, wy_c = 18, 24
    c.ellipse(wx_c, wy_c, 5.4, 5.4, st[2])
    c.ellipse(wx_c, wy_c, 4.4, 4.4, ch[5])
    c.ellipse(wx_c, wy_c, 3.0, 3.0, dw[1])  # open wheel interior cutouts
    # Clear transparent gaps between spokes for authentic wheel look, then redraw spokes
    for dy in (-2, 2):
        for dx in (-2, 2):
            c.px(wx_c + dx, wy_c + dy, wd[2])
    c.hline(wx_c - 3, wx_c + 3, wy_c, ch[6])
    c.vline(wx_c, wy_c - 3, wy_c + 3, ch[6])
    c.rect(wx_c - 1, wy_c - 1, wx_c + 1, wy_c + 1, st[4])  # iron axle hub

    c.shadow_under(11, 37, 28, 30, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 8. fm-w04-win-chs (3x3 = 48x48, Class B)
# Pine dairy aging rack lined with plump golden-waxed farmhouse cheese wheels and cloth wraps
# ---------------------------------------------------------------------------
def make_win_chs() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    ak = R["aka"]
    rt = R["rooftile"]
    cr = R["cream"]
    st = R["stone"]

    # Rear timber posts of open 4-tier pine aging rack (x=7, 40)
    c.rect(7, 4, 9, 42, wd[2])
    c.rect(38, 4, 40, 42, wd[2])
    # Dark interior shadow backdrop behind shelves so golden cheeses pop crisply
    c.rect(8, 7, 39, 41, dw[2])

    def draw_cheese_wheel(cx: int, sy: int, rx: int, kind: str = "gold") -> None:
        if kind == "redwax":
            c_side, c_top, c_hi = rt[2], rt[3], R["red"][4]
        elif kind == "cloth":
            c_side, c_top, c_hi = cr[3], cr[5], cr[6]
        elif kind == "amber":
            c_side, c_top, c_hi = ak[4], ak[6], ak[7]
        else:
            c_side, c_top, c_hi = ch[5], yl[4], yl[5]

        # Drum front cylinder (height 3px) + 3/4 oval top plane
        c.rect(cx - rx, sy - 3, cx + rx, sy - 1, c_side)
        c.vline(cx - rx + 1, sy - 3, sy - 1, c_top)
        c.ellipse(cx, sy - 3.5, rx, 1.8, c_top)
        c.hline(cx - rx + 1, cx, sy - 4, c_hi)
        # Cut wedge notch on one special wheel to reveal creamy interior!
        if kind == "cut":
            c.rect(cx - rx, sy - 3, cx + rx, sy - 1, ak[4])
            c.ellipse(cx, sy - 3.5, rx, 1.8, ak[6])
            c.rect(cx + 1, sy - 3, cx + 3, sy - 1, yl[5])
            c.px(cx + 2, sy - 2, ch[6])

    # 4 Pine Shelf Tiers (bottom to top so upper tiers overlap cleanly in 3/4)
    tiers = [
        (41, [(14, 4, "gold"), (24, 5, "redwax"), (34, 4, "cloth")]),
        (31, [(13, 4, "amber"), (23, 4, "gold"), (33, 4, "cut")]),
        (21, [(14, 4, "cloth"), (24, 5, "gold"), (34, 4, "amber")]),
        (11, [(14, 4, "redwax"), (24, 4, "gold"), (33, 4, "gold")]),
    ]
    for sy, wheels in tiers:
        # 3/4 pine shelf board (depth 3px + 2px front lip)
        fill_oak_plane(c, 5, sy - 2, 42, sy, tone="cedar", bias=1)
        c.hline(5, 42, sy + 1, wd[3])
        # Cheesecloth runner strip under cheeses
        c.hline(9, 38, sy - 1, cr[4])
        for wcx, wrx, wkind in wheels:
            draw_cheese_wheel(wcx, sy, wrx, wkind)
        # Tiny hanging paper aging tag pinned to front shelf edge
        c.rect(19, sy + 1, 20, sy + 2, cr[6])

    # Front pine upright posts framing the 4-tier shelves (x=4..6 and x=41..43, y=3..45)
    fill_oak_plane(c, 4, 3, 6, 45, tone="cedar", vertical=True, bias=1)
    fill_oak_plane(c, 41, 3, 43, 45, tone="cedar", vertical=True, bias=0)
    c.rect(4, 3, 6, 4, cd[6])
    c.rect(41, 3, 43, 4, cd[5])

    c.shadow_under(4, 43, 45, 46, st[1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 9. fm-w04-win-jam (3x2 = 48x32, Class B)
# Gingham-trimmed farm-store display stand stocked with red strawberry jam, peach, and honey jars
# ---------------------------------------------------------------------------
def make_win_jam() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    rd = R["red"]
    ak = R["aka"]
    yl = R["yellow"]
    wh = R["white"]
    gl = R["glass"]
    st = R["stone"]

    # Stepped 2-tier rustic cedar farm-stand table (x=4..43, y=9..29)
    # Front timber legs
    c.rect(5, 21, 7, 29, wd[3])
    c.vline(5, 21, 29, cd[5])
    c.rect(40, 21, 42, 29, wd[3])
    c.vline(40, 21, 29, cd[4])
    # Underneath wicker/crate storage shelf (x=8..39, y=23..27)
    fill_oak_plane(c, 8, 24, 39, 27, tone="wood", bias=0)
    c.rect(11, 22, 19, 26, ch[5])  # spare wooden jar crate underneath
    c.rect(28, 22, 36, 26, ch[4])

    # Red-and-white gingham cloth skirt draping front counter edge (x=4..43, y=17..21)
    for y in range(17, 22):
        for x in range(4, 44):
            # Scalloped bottom hem at y=21
            if y == 21 and (x % 4 == 0):
                continue
            gx = (x // 2) % 2
            gy = ((y - 17) // 2) % 2
            if gx == 0 and gy == 0:
                col = wh[6]
            elif gx == 1 and gy == 1:
                col = rd[3]
            else:
                col = rd[5]
            c.px(x, y, col)

    # Lower 3/4 display tier shelf (y=13..16) & upper riser shelf (y=7..12)
    fill_oak_plane(c, 4, 13, 43, 16, tone="cedar", bias=1)
    fill_oak_plane(c, 6, 7, 41, 11, tone="cedar", bias=1)
    c.hline(6, 41, 12, wd[3])
    # Tiny chalkboard price sign at top center ("JAM")
    c.rect(20, 2, 27, 6, wd[4])
    c.rect(21, 3, 26, 5, R["kuro"][1])
    c.hline(22, 25, 4, wh[5])

    def draw_preserve_jar(jx: int, jy: int, flavor: str) -> None:
        if flavor == "strawberry":
            f_dark, f_lit, cap_c = rd[2], rd[4], rd[3]
        elif flavor == "peach":
            f_dark, f_lit, cap_c = ak[4], ak[6], rd[4]
        else:  # golden honey
            f_dark, f_lit, cap_c = ch[5], yl[5], yl[4]

        # Glass jar body (4x5)
        c.rect(jx, jy - 4, jx + 3, jy, f_dark)
        c.vline(jx + 1, jy - 4, jy, f_lit)
        c.px(jx, jy - 3, gl[6])  # crisp glass specular highlight
        # Cream paper belly label
        c.rect(jx + 1, jy - 2, jx + 2, jy - 1, wh[5])
        # Gingham cloth bonnet lid tied with twine
        c.rect(jx, jy - 6, jx + 3, jy - 5, wh[6])
        c.px(jx + 1, jy - 6, cap_c)
        c.px(jx + 3, jy - 6, cap_c)
        c.hline(jx - 1, jx + 4, jy - 5, cap_c)

    # Upper tier jars: strawberry (left), honey (center-left & center-right), peach (right)
    for jx, flv in ((8, "strawberry"), (14, "strawberry"), (30, "peach"), (36, "honey")):
        draw_preserve_jar(jx, 9, flv)

    # Lower front tier jars: colorful row of preserves & golden honey
    for jx, flv in ((7, "strawberry"), (13, "peach"), (19, "honey"), (25, "honey"), (31, "peach"), (37, "strawberry")):
        draw_preserve_jar(jx, 15, flv)

    c.shadow_under(5, 42, 29, 30, st[1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 10. fm-w04-win-mat (3x2 = 48x32, Class B, decal: true)
# Flat woven natural coir doormat printed with a purple grape-cluster farm emblem
# Ground decal: flat walkable floor object, low-relief 1px braided edge, no vertical front wall!
# ---------------------------------------------------------------------------
def make_win_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ch = R["cha"]
    sw = R["straw"]
    wd = R["wood"]
    rt = R["rooftile"]
    pk = R["pink"]
    fl = R["foliage"]
    gr = R["green"]

    # Rounded-corner woven coir doormat footprint (x=4..43, y=5..26)
    x0, y0, x1, y1 = 4, 5, 43, 26
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            # Chamfer 4 corners by 1px for natural braided rug shape
            if (x in (x0, x1)) and (y in (y0, y1)):
                continue
            # Outer 1px dark natural-rubber/braided coir binding
            if x == x0 or y == y0:
                col = ch[4]
            elif x == x1 or y == y1:
                col = wd[3]
            # Inner printed burgundy-purple border frame at 3px inset
            elif (x in (x0 + 3, x1 - 3) and y0 + 3 <= y <= y1 - 3) or (
                y in (y0 + 3, y1 - 3) and x0 + 3 <= x <= x1 - 3
            ):
                col = rt[1] if (x + y) % 3 != 0 else rt[2]
            else:
                # Subtle low-contrast woven coir herringbone texture
                wv = ((x * 3 + y * 2) % 4)
                if wv == 0:
                    col = ch[6]
                elif wv in (1, 2):
                    col = sw[3]
                else:
                    col = ch[5]
            c.px(x, y, col)

    # Tiny braided coir fringe tassels on left & right ends
    for fy in range(y0 + 2, y1 - 1, 2):
        c.px(x0 - 1, fy, sw[3])
        c.px(x1 + 1, fy, ch[4])

    # Printed purple grape-cluster & serrated vine-leaf winery emblem dyed onto center coir!
    # Curving vine stem
    c.line(18, 12, 29, 11, fl[2])
    c.px(23, 12, fl[2])
    # Serrated printed vine leaves flanking grape bunch
    for lx, ly in ((17, 13), (18, 13), (19, 14), (16, 14), (28, 12), (29, 13), (30, 12), (28, 14)):
        c.px(lx, ly, gr[2] if (lx + ly) % 2 == 0 else fl[3])
    # Central dyed purple grape cluster (x=21..26, y=13..20)
    berry_rows = [
        (13, 21, 26),
        (14, 20, 27),
        (15, 20, 26),
        (16, 21, 26),
        (17, 21, 25),
        (18, 22, 25),
        (19, 22, 24),
        (20, 23, 23),
    ]
    for gy, gxa, gxb in berry_rows:
        for gx in range(gxa, gxb + 1):
            c.px(gx, gy, pk[1] if (gx + gy) % 2 == 0 else rt[1])

    # Flanking tiny diamond flourish marks on left & right of emblem
    for fx_c in (12, 35):
        c.px(fx_c, 15, rt[1])
        c.px(fx_c - 1, 16, rt[2])
        c.px(fx_c + 1, 16, rt[2])
        c.px(fx_c, 17, rt[1])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w04-win-prs", 2, 3, "Class B", make_win_prs),
    ("fm-w04-win-keg", 3, 2, "Class B", make_win_keg),
    ("fm-w04-win-arc", 4, 3, "Class C", make_win_arc),
    ("fm-w04-win-bar", 4, 2, "Class B", make_win_bar),
    ("fm-w04-win-shf", 3, 3, "Class B", make_win_shf),
    ("fm-w04-win-vat", 2, 2, "Class B", make_win_vat),
    ("fm-w04-win-crt", 3, 2, "Class B", make_win_crt),
    ("fm-w04-win-chs", 3, 3, "Class B", make_win_chs),
    ("fm-w04-win-jam", 3, 2, "Class B", make_win_jam),
    ("fm-w04-win-mat", 3, 2, "Class B (decal)", make_win_mat),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly non-overlapping 1x inset QA sheet."""
    cols, rows = 5, 2
    cell_w, cell_h = 360, 380
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM04 Winery, Festival & Apiary - Batch fm04_b01 Vineyard Winery & Cellar (4x QA + 1x | farm-valley.json)",
        fill=(240, 238, 230, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(30, 36, 46, 255),
            outline=(70, 80, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 52, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(56, 65, 79, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(80, 92, 108, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(80, 92, 108, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(112, 124, 142, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(40, 48, 60, 255), outline=(112, 124, 142, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(242, 238, 230, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(168, 178, 192, 255))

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
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("fm04_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
