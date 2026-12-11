#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE02 batch de02_b03.

Slug: de02_sultan_palace_courtyard / Batch: de02_b03
Title: 궁전 연회장 낮은 원탁·비단 방석·은쟁반·과일 탑 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left warm sunlight)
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

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: int, col: RGBA) -> None:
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
        self,
        col: RGBA,
        x0: int = 0,
        y0: int = 0,
        x1: int | None = None,
        y1: int | None = None,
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
# 1. de-w02-bnq-tbl (4x3 = 64x48, Class B)
# Wide low inlaid cedar royal banquet table laden with roast platters, fruits, and golden ewers.
# ---------------------------------------------------------------------------
def make_bnq_tbl() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    cd = R["cedar"]
    wd = R["wood"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    tl = R["teal"]
    gr = R["green"]
    wh = R["white"]
    cr = R["cream"]
    ik = R["ink"]

    # Low turned gilded-cedar legs & scalloped Moorish front apron (y=30..42)
    for lx in (8, 22, 39, 53):
        c.rect(lx, 34, lx + 3, 42, wd[2])
        c.vline(lx + 1, 34, 41, cd[4])
        c.hline(lx, lx + 3, 41, yl[4])
    c.chamfer_rect(5, 29, 58, 36, 4, wd[2])
    c.hline(8, 55, 33, yl[3])
    for ax in range(12, 53, 6):
        c.px(ax, 34, tl[4])
        c.px(ax + 3, 34, yl[4])

    # Broad 3/4 chamfered cedar tabletop with pearl & gold geometric border (x=4..59, y=11..31)
    c.chamfer_rect(4, 11, 59, 31, 5, cd[3])
    c.chamfer_rect(5, 12, 58, 29, 5, cd[4])
    c.chamfer_rect(7, 13, 56, 27, 4, cd[5])
    # Mother-of-pearl & gold inlay border ring
    for px0 in range(10, 54, 4):
        c.px(px0, 13, wh[6])
        c.px(px0 + 2, 13, yl[4])
        c.px(px0, 29, wh[5])
        c.px(px0 + 2, 29, yl[3])

    # Turquoise & gold silk banquet runner down center (x=21..42, y=11..35)
    c.rect(21, 11, 42, 35, tl[2])
    c.rect(22, 12, 41, 30, tl[3])
    c.vline(22, 11, 34, yl[4])
    c.vline(41, 11, 34, yl[3])
    for fx in range(23, 41, 2):
        c.px(fx, 35, yl[4])

    # Centerpiece: Gleaming golden platter with glazed roast meat & herb garnish (cx=31.5, cy=20.0)
    c.ellipse(31.5, 20.5, 9.2, 4.8, yl[3])
    c.ellipse(31.5, 20.0, 7.8, 3.8, yl[4])
    # Roast crown with emerald herbs
    c.ellipse(31.5, 19.2, 6.2, 3.2, og[2])
    c.ellipse(30.8, 18.6, 4.8, 2.4, og[3])
    c.ellipse(30.2, 18.0, 2.8, 1.4, og[4])
    for hx, hy in ((26, 20), (29, 22), (34, 22), (37, 20)):
        c.px(hx, hy, gr[4])
        c.px(hx + 1, hy, rd[4])

    # Left: Chased silver-gold fruit bowl piled with figs, grapes & pomegranates (cx=14.0, cy=19.0)
    c.ellipse(14.0, 20.5, 5.2, 2.8, yl[3])
    c.ellipse(14.0, 19.5, 4.5, 2.2, yl[4])
    c.ellipse(12.5, 18.0, 2.0, 1.6, rd[4])   # Ruby pomegranate
    c.ellipse(15.5, 18.2, 2.2, 1.5, mp[3])   # Purple figs
    c.ellipse(14.0, 16.8, 2.4, 1.4, gr[4])   # Emerald grapes
    c.px(12, 17, rd[5])
    c.px(14, 16, gr[5])

    # Flatbread stack & small spice saucer (front-left & front-right)
    c.ellipse(16.5, 25.5, 3.4, 1.8, cr[4])
    c.ellipse(16.2, 24.8, 3.0, 1.5, cr[6])
    c.ellipse(45.0, 25.5, 3.2, 1.7, yl[4])
    c.ellipse(45.0, 25.2, 2.0, 1.0, rd[4])

    # Right: Tall slender golden sherbet ewer (x=47..52, y=7..21) & jeweled goblets
    c.ellipse(49.5, 18.5, 3.0, 3.2, yl[3])
    c.ellipse(49.0, 18.0, 2.2, 2.4, yl[4])
    c.rect(49, 10, 50, 16, yl[4])
    c.hline(48, 51, 10, yl[4])
    c.line(48, 15, 45, 11, yl[4])  # Spout
    c.line(51, 12, 53, 15, yl[3])  # Handle
    c.line(53, 15, 51, 18, yl[2])
    c.px(49, 18, tl[4])
    # Golden goblets around table
    for gx, gy in ((22, 14), (41, 14), (24, 26), (53, 23)):
        c.rect(gx, gy, gx + 1, gy + 2, yl[4])
        c.px(gx, gy, rd[4])
        c.px(gx, gy + 3, yl[3])

    c.outline_silhouette(wd[0], 3, 6, 60, 43)
    c.shadow_under(8, 57, 43, 44, ik[1])

    # Post-outline golden specular gleams
    c.px(49, 9, yl[5])
    c.px(49, 17, yl[5])
    c.px(25, 19, yl[5])
    c.px(30, 17, og[5])
    return c


# ---------------------------------------------------------------------------
# 2. de-w02-bnq-div (4x2 = 64x32, Class B)
# Plush turquoise-and-gold brocade royal banquet divan heaped with crimson cushions.
# ---------------------------------------------------------------------------
def make_bnq_div() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cd = R["cedar"]
    wd = R["wood"]
    tl = R["teal"]
    rd = R["red"]
    mp = R["maple"]
    og = R["orange"]
    yl = R["yellow"]
    ik = R["ink"]

    # Scrolled gilded-cedar base apron & turned brass bun feet (y=22..28)
    for fx in (7, 23, 39, 54):
        c.rect(fx, 25, fx + 3, 28, yl[2])
        c.px(fx + 1, 26, yl[4])
    c.rect(7, 22, 56, 25, wd[2])
    c.hline(8, 55, 23, yl[3])
    for gx in range(11, 53, 5):
        c.px(gx, 24, yl[4])

    # Quilted turquoise-and-gold brocade arched backrest (x=9..54, y=4..16)
    c.chamfer_rect(9, 6, 54, 16, 3, tl[2])
    c.ellipse(31.5, 7.0, 14.0, 3.2, tl[3])
    c.chamfer_rect(10, 7, 53, 15, 2, tl[3])
    c.hline(12, 51, 5, yl[4])
    for tx in range(13, 51, 5):
        c.px(tx, 9, tl[5])
        c.px(tx + 2, 8, yl[4])

    # Deep 3/4 turquoise silk seat mattress (x=9..54, y=15..22)
    c.rect(9, 15, 54, 22, tl[2])
    c.rect(10, 15, 53, 20, tl[4])
    c.hline(11, 52, 21, yl[3])

    # Outward-curving gilded scroll armrests (left x=4..10, right x=53..59)
    for ax0, ax1, is_left in ((4, 10, True), (53, 59, False)):
        c.chamfer_rect(ax0, 12, ax1, 24, 2, wd[3] if is_left else wd[2])
        c.frame(ax0 + 1, 13, ax1 - 1, 23, yl[4] if is_left else yl[3])
        # Plush silk arm bolster tucked inside armrest
        bx = ax1 - 2 if is_left else ax0 + 1
        c.rect(bx - 1, 14, bx + 1, 20, rd[3])
        c.px(bx, 15, rd[5])

    # Row of 4 plump crimson & saffron embroidered cushions along backrest (y=8..18)
    pillows = [
        (14, 21, rd[2], rd[4], yl[4]),
        (23, 30, og[2], og[4], yl[5]),
        (33, 40, rd[2], rd[4], yl[4]),
        (42, 49, og[2], og[4], yl[5]),
    ]
    for px0, px1, c_sh, c_hi, c_trim in pillows:
        c.chamfer_rect(px0, 9, px1, 17, 2, c_sh)
        c.chamfer_rect(px0 + 1, 9, px1 - 1, 15, 1, c_hi)
        c.px((px0 + px1) // 2, 13, c_trim)
        c.px(px0, 9, yl[4])
        c.px(px1, 9, yl[4])

    c.outline_silhouette(wd[0], 3, 3, 60, 29)
    c.shadow_under(7, 58, 29, 30, ik[1])

    c.px(31, 4, yl[5])
    c.px(5, 13, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. de-w02-bnq-frt (2x2 = 32x32, Class B)
# Opulent tiered gilded banquet centerpiece overflowing with grapes, figs, and pomegranates.
# ---------------------------------------------------------------------------
def make_bnq_frt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    gr = R["green"]
    pk = R["pink"]
    ik = R["ink"]

    # Pedestal foot (y=24..28)
    c.ellipse(15.5, 26.5, 6.2, 2.0, yl[2])
    c.ellipse(15.5, 25.5, 5.0, 1.5, yl[4])
    c.rect(14, 21, 17, 25, yl[3])

    # Tier 1: Wide lower golden dish overflowing with pomegranates & apricots (y=16..23)
    c.ellipse(15.5, 20.5, 10.5, 3.6, yl[2])
    c.ellipse(15.5, 19.2, 10.2, 3.0, yl[4])
    # Ruby pomegranates, purple figs, golden apricots
    fruits_t1 = [
        (8, 18, rd[3], rd[5]), (11, 19, og[3], og[5]), (14, 19, rd[3], rd[4]),
        (18, 19, mp[3], pk[4]), (21, 18, og[4], yl[5]), (23, 18, rd[3], rd[5]),
    ]
    for fx, fy, f0, f1 in fruits_t1:
        c.ellipse(fx, fy, 2.1, 1.7, f0)
        c.px(fx - 1, fy - 1, f1)
    # Cascading emerald grape bunch hanging over left rim
    for gx, gy in ((9, 20), (10, 21), (9, 22), (11, 20)):
        c.px(gx, gy, gr[4])
    c.px(9, 20, gr[5])

    # Central stem + Tier 2 middle golden dish (y=11..17)
    c.rect(14, 14, 17, 19, yl[3])
    c.ellipse(15.5, 13.8, 7.5, 2.6, yl[3])
    c.ellipse(15.5, 12.8, 7.2, 2.0, yl[4])
    for fx, fy, f0, f1 in ((11, 12, gr[3], gr[5]), (14, 12, mp[3], pk[4]), (17, 12, rd[3], rd[5]), (20, 12, gr[3], gr[4])):
        c.ellipse(fx, fy, 1.8, 1.4, f0)
        c.px(fx, fy - 1, f1)
    # Purple grape cluster spilling right
    for gx, gy in ((20, 14), (21, 15), (20, 16)):
        c.px(gx, gy, mp[3])
        c.px(gx, gy - 1, pk[3])

    # Tier 3 top dish & crescent finial (y=3..10)
    c.rect(15, 8, 16, 12, yl[4])
    c.ellipse(15.5, 7.8, 4.5, 1.7, yl[4])
    c.ellipse(14.5, 6.8, 1.6, 1.3, rd[4])
    c.ellipse(17.0, 6.8, 1.6, 1.3, og[4])
    c.vline(15, 3, 6, yl[4])

    c.outline_silhouette(yl[0], 3, 2, 28, 29)
    c.shadow_ellipse(16.5, 27.8, 7.2, 2.0, ik[1])

    c.px(15, 3, yl[5])
    c.px(7, 19, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. de-w02-bnq-ewr (2x2 = 32x32, Class B)
# Carved inlaid octangular side stand holding tall golden sherbet ewer and jeweled goblets.
# ---------------------------------------------------------------------------
def make_bnq_ewr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    wd = R["wood"]
    wh = R["white"]
    cw = R["coolwhite"]
    yl = R["yellow"]
    tl = R["teal"]
    rd = R["red"]
    ik = R["ink"]

    # Carved octagonal pearl-inlaid cedar side stand (x=5..26, y=13..28)
    c.chamfer_rect(6, 18, 25, 28, 3, wd[2])
    c.chamfer_rect(7, 19, 24, 27, 3, cd[2])
    # Pierced Moorish arches between legs at bottom
    for ax in (9, 15, 21):
        c.rect(ax, 25, ax + 1, 28, None)
    # 3/4 Octagonal inlaid tabletop (y=13..19)
    c.chamfer_rect(5, 13, 26, 19, 4, cd[4])
    c.chamfer_rect(6, 14, 25, 18, 4, cd[5])
    # Mother-of-pearl star points around rim
    for px0 in (9, 13, 18, 22):
        c.px(px0, 14, wh[6])
        c.px(px0, 18, wh[5])
        c.px(px0, 22, wh[5])

    # Chased silver serving tray on tabletop (cx=15.5, cy=16.0)
    c.ellipse(15.5, 16.0, 7.8, 2.4, cw[3])
    c.ellipse(15.5, 15.8, 6.8, 1.9, cw[5])

    # Tall graceful golden sherbet ewer (x=11..18, y=3..16)
    c.ellipse(14.5, 12.5, 3.4, 3.6, yl[2])
    c.ellipse(14.0, 12.2, 2.5, 2.8, yl[4])
    c.rect(13, 6, 15, 10, yl[4])
    c.hline(12, 16, 6, yl[4])
    c.px(14, 4, yl[4])
    c.px(14, 5, yl[3])
    # Long S-curved spout on left & scrolled handle on right
    c.line(12, 12, 9, 8, yl[4])
    c.px(8, 8, yl[5])
    c.line(16, 7, 18, 10, yl[3])
    c.line(18, 10, 16, 14, yl[2])
    # Turquoise & ruby jewels on ewer belly
    c.px(14, 12, tl[4])
    c.px(13, 12, tl[5])

    # Twin jeweled golden goblets on tray (x=8, x=21)
    for gx in (8, 21):
        c.rect(gx, 12, gx + 2, 14, yl[4])
        c.px(gx + 1, 13, rd[4])
        c.vline(gx + 1, 14, 16, yl[3])
        c.hline(gx, gx + 2, 16, yl[4])

    c.outline_silhouette(wd[0], 4, 2, 27, 29)
    c.shadow_under(8, 25, 28, 29, ik[1])

    c.px(14, 4, yl[5])
    c.px(13, 10, yl[5])
    return c


# ---------------------------------------------------------------------------
# 5. de-w02-bnq-plw (3x2 = 48x32, Class B)
# Inviting cluster of plump crimson, turquoise, and saffron embroidered floor seating pillows.
# ---------------------------------------------------------------------------
def make_bnq_plw() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tl = R["teal"]
    rd = R["red"]
    mp = R["maple"]
    og = R["orange"]
    yl = R["yellow"]
    ik = R["ink"]

    # 1) Rear-left plump turquoise brocade square pillow (x=5..23, y=6..20)
    c.chamfer_rect(5, 6, 23, 20, 3, tl[1])
    c.chamfer_rect(6, 6, 22, 18, 3, tl[3])
    c.chamfer_rect(7, 7, 19, 15, 2, tl[4])
    c.frame(8, 8, 20, 16, yl[3])
    c.rect(13, 11, 15, 13, yl[4])
    c.px(14, 12, rd[4])
    for tx, ty in ((5, 6), (23, 6), (4, 19)):
        c.px(tx, ty, yl[4])

    # 2) Rear-right saffron-amber silk round pleated ottoman pouf (cx=33.5, cy=15.0)
    c.ellipse(33.5, 16.5, 9.5, 6.2, og[2])
    c.ellipse(33.5, 14.8, 9.2, 5.5, og[3])
    c.ellipse(32.2, 13.8, 7.0, 4.0, og[4])
    # Radial silk pleats & central turquoise jewel button
    for px1, py1 in ((25, 14), (29, 10), (38, 10), (42, 15), (38, 19), (29, 19)):
        c.line(33, 14, px1, py1, og[2] if px1 > 33 else yl[4])
    c.rect(32, 13, 34, 15, yl[4])
    c.px(33, 14, tl[4])

    # 3) Foreground center-left plush crimson velvet floor pillow (x=13..32, y=14..27)
    c.chamfer_rect(13, 14, 32, 27, 3, mp[2])
    c.chamfer_rect(14, 14, 31, 25, 3, rd[3])
    c.chamfer_rect(15, 15, 28, 22, 2, rd[4])
    c.hline(17, 26, 15, rd[5])
    # Woven gold border & center star embroidery
    c.frame(16, 16, 29, 23, yl[3])
    c.px(22, 19, yl[5])
    c.px(21, 19, yl[4])
    c.px(23, 19, yl[4])
    c.px(22, 18, tl[4])
    c.px(22, 20, tl[4])
    # Corner golden tassels
    for tx, ty in ((12, 14), (32, 14), (12, 26), (32, 26)):
        c.rect(tx, ty, tx + 1, ty + 1, yl[4])

    c.outline_silhouette(mp[0], 3, 5, 44, 28)
    c.shadow_under(6, 42, 28, 29, ik[1])

    c.px(12, 14, yl[5])
    c.px(32, 14, yl[5])
    c.px(5, 6, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. de-w02-bnq-shf (3x3 = 48x48, Class A)
# Arched gilded-cedar royal sideboard displaying gleaming hammered gold platters and amphorae.
# ---------------------------------------------------------------------------
def make_bnq_shf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cd = R["cedar"]
    wd = R["wood"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    nv = R["navy"]
    rd = R["red"]
    ik = R["ink"]

    # 3/4 Upper hutch roof slab & golden crest cornice (x=7..40, y=4..10)
    c.poly([(7, 8), (11, 4), (36, 4), (40, 8)], cd[5])
    c.hline(11, 36, 4, cd[6])
    c.rect(6, 8, 41, 10, yl[3])
    c.hline(7, 40, 8, yl[4])

    # Upper arched display hutch body (x=7..40, y=10..27)
    c.rect(7, 10, 40, 27, wd[3])
    c.vline(8, 10, 27, cd[4])
    c.vline(23, 10, 27, yl[3])  # Center divider column
    # Twin horseshoe-arched display niches backed in deep lapis blue
    for nx0, nx1 in ((10, 21), (26, 37)):
        mid = (nx0 + nx1) // 2
        c.rect(nx0, 13, nx1, 26, nv[1])
        c.ellipse(mid, 14.5, 4.8, 3.0, nv[2])
        c.hline(nx0, nx1, 20, cd[4])  # Middle shelf

    # Left niche: Upright hammered-gold sun platter + turquoise spice jar
    c.ellipse(15.5, 16.0, 3.8, 3.5, yl[3])
    c.ellipse(15.0, 15.8, 2.5, 2.3, yl[4])
    c.rect(12, 22, 14, 25, tl[3])
    c.px(13, 21, yl[4])
    c.rect(17, 22, 19, 25, rd[3])
    c.px(18, 23, yl[4])

    # Right niche: Hammered-gold platter + slender golden amphora & cobalt jar
    c.ellipse(31.5, 16.0, 3.8, 3.5, yl[3])
    c.ellipse(31.0, 15.8, 2.5, 2.3, yl[4])
    c.rect(28, 21, 30, 25, yl[4])
    c.px(29, 20, yl[5])
    c.rect(33, 22, 35, 25, bl[4])
    c.px(34, 21, yl[4])

    # Lower 3/4 wider sideboard counter & double carved doors (x=5..42, y=27..44)
    c.poly([(5, 31), (8, 27), (39, 27), (42, 31)], cd[5])
    c.hline(5, 42, 31, yl[4])
    # Saffron spice bowl sitting on counter edge
    c.ellipse(23.5, 29.0, 3.5, 1.5, yl[3])
    c.ellipse(23.5, 28.4, 2.5, 1.0, og[4])

    c.rect(6, 32, 41, 42, wd[2])
    # Left & right carved arabesque doors
    for dx0, dx1 in ((8, 22), (25, 39)):
        c.rect(dx0, 33, dx1, 40, cd[3])
        c.frame(dx0, 33, dx1, 40, yl[3])
        mx = (dx0 + dx1) // 2
        c.rect(mx - 1, 36, mx + 1, 37, tl[4])
        c.px(mx, 36, yl[4])
    c.px(21, 36, yl[5])
    c.px(26, 36, yl[5])
    # Bracket feet
    for fx in (6, 22, 38):
        c.rect(fx, 42, fx + 3, 44, yl[2])
        c.px(fx + 1, 42, yl[4])

    c.outline_silhouette(wd[0], 4, 3, 43, 45)
    c.shadow_under(7, 43, 45, 46, ik[1])

    c.px(14, 15, yl[5])
    c.px(30, 15, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. de-w02-bnq-crt (2x2 = 32x32, Class B)
# Ornate gilded rolling palace serving trolley carrying covered brass domes and tea service.
# ---------------------------------------------------------------------------
def make_bnq_crt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    wd = R["wood"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    ik = R["ink"]

    # Curved gilded push-handle on left & 4 upright corner posts (y=9..25)
    c.line(6, 12, 3, 10, yl[4])
    c.vline(3, 10, 14, yl[4])
    c.line(3, 14, 6, 15, yl[3])
    for px0 in (6, 25):
        c.vline(px0, 11, 25, yl[3])
        c.vline(px0 + 1, 11, 25, yl[2])

    # Lower 3/4 inlaid tray shelf + sweetmeat bowls (x=6..26, y=19..23)
    c.rect(6, 19, 26, 23, cd[3])
    c.rect(7, 19, 25, 21, cd[4])
    c.hline(6, 26, 22, yl[3])
    c.rect(10, 17, 13, 20, tl[3])
    c.px(11, 17, tl[5])
    c.ellipse(19.5, 19.0, 3.0, 1.3, wh[5])
    c.ellipse(19.5, 18.5, 2.0, 0.9, og[4])

    # Upper 3/4 gilded gallery tray shelf (x=6..26, y=10..15)
    c.rect(6, 10, 26, 15, cd[4])
    c.rect(7, 10, 25, 13, cd[5])
    c.hline(6, 26, 10, yl[4])
    c.hline(6, 26, 14, yl[3])

    # Covered golden cloche dome dish on upper-left (cx=12.0, y=5..12)
    c.ellipse(12.0, 11.5, 4.5, 1.6, yl[4])
    c.ellipse(12.0, 9.5, 3.8, 2.8, yl[3])
    c.ellipse(11.2, 9.0, 2.5, 2.0, yl[4])
    c.px(12, 6, yl[4])

    # Moroccan mint-tea pot & glowing cyan glass cup on upper-right (x=18..24)
    c.ellipse(20.5, 10.0, 2.2, 2.4, yl[3])
    c.ellipse(20.0, 9.8, 1.5, 1.8, yl[4])
    c.px(20, 7, yl[4])
    c.line(18, 9, 17, 8, yl[4])  # Tea spout
    c.px(22, 9, yl[2])           # Handle
    c.rect(23, 10, 24, 12, gl[5])
    c.px(23, 10, wh[6])

    # Rolling spoked golden brass wheels at front (cx=10, cy=25 and cx=22, cy=25)
    for wx in (10, 22):
        c.ellipse(wx, 25.5, 3.0, 3.0, yl[2])
        c.ellipse(wx, 25.5, 1.8, 1.8, wd[1])
        c.px(wx, 25, yl[4])
        c.hline(wx - 2, wx + 2, 25, yl[3])
        c.vline(wx, 23, 28, yl[3])

    c.outline_silhouette(wd[0], 2, 4, 28, 29)
    c.shadow_under(6, 26, 28, 29, ik[1])

    c.px(12, 6, yl[5])
    c.px(11, 8, yl[5])
    c.px(20, 7, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. de-w02-bnq-cnd (1x3 = 16x48, Class A)
# Tall gleaming brass palace banquet candelabrum bearing seven flickering ivory candles.
# ---------------------------------------------------------------------------
def make_bnq_cnd() -> Canvas:
    c = Canvas(1, 3)  # 16x48 (strictly within 16px width!)
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    tl = R["teal"]
    cr = R["cream"]
    wh = R["white"]
    ik = R["ink"]

    # Domed gilded-brass & turquoise pedestal base (x=3..12, y=39..45)
    c.ellipse(7.5, 43.5, 4.5, 1.8, yl[2])
    c.ellipse(7.5, 42.2, 3.8, 1.5, yl[4])
    c.rect(6, 39, 9, 42, tl[3])
    c.px(7, 40, tl[5])

    # Slender turned brass column with ruby glass knop (x=6..9, y=18..39)
    c.rect(7, 18, 8, 39, yl[3])
    c.vline(7, 18, 39, yl[4])
    for ky, kcol in ((24, rd[4]), (31, yl[4]), (36, tl[4])):
        c.rect(6, ky, 9, ky + 1, yl[3])
        c.px(7, ky, kcol)

    # Branching 7-arm golden candelabrum arcs (x=2..13, y=13..21)
    c.hline(2, 13, 17, yl[3])
    c.hline(4, 11, 19, yl[3])
    c.vline(2, 14, 17, yl[4])
    c.vline(13, 14, 17, yl[2])
    c.vline(4, 13, 19, yl[4])
    c.vline(11, 13, 19, yl[2])
    c.vline(6, 12, 17, yl[4])
    c.vline(9, 12, 17, yl[3])

    # 7 staggered ivory wax candles across x={2, 4, 6, 7/8, 9, 11, 13}
    candles = [
        (2, 10, 14),
        (4, 9, 13),
        (6, 8, 12),
        (7, 6, 11),   # Center tallest candle (2px wide 7..8)
        (9, 8, 12),
        (11, 9, 13),
        (13, 10, 14),
    ]
    for cx0, y_top, y_bot in candles:
        c.vline(cx0, y_top, y_bot, cr[6] if cx0 <= 8 else cr[4])
        c.px(cx0, y_bot, yl[4])
    c.vline(8, 6, 11, cr[5])

    c.outline_silhouette(yl[0], 1, 5, 14, 46)
    c.shadow_under(4, 13, 45, 46, ik[1])

    # Post-outline 7 flickering warm candle flames (glowing cleanly at top!)
    for cx0, y_top, _y_bot in candles:
        c.px(cx0, y_top - 1, yl[5])
        c.px(cx0, y_top - 2, og[4])
    c.px(8, 5, yl[5])
    c.px(7, 4, wh[6])
    c.px(8, 3, og[4])
    return c


# ---------------------------------------------------------------------------
# 9. de-w02-bnq-fnt (2x2 = 32x32, Class B)
# Delicate chased silver rosewater table fountain sprinkled with floating pink rose petals.
# ---------------------------------------------------------------------------
def make_bnq_fnt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    pk = R["pink"]
    rd = R["red"]
    yl = R["yellow"]
    st = R["stone"]
    ik = R["ink"]

    # Chased silver & gold pedestal base (y=23..28)
    c.ellipse(15.5, 26.2, 6.2, 2.2, cw[2])
    c.ellipse(15.5, 25.0, 5.2, 1.8, cw[4])
    c.hline(12, 19, 25, yl[4])
    c.rect(13, 21, 18, 25, cw[3])

    # Wide scalloped 3/4 silver basin filled with shimmering rosewater (cx=15.5, cy=18.0)
    c.ellipse(15.5, 19.5, 11.2, 4.5, cw[2])
    c.ellipse(15.5, 17.8, 11.2, 4.0, cw[5])
    c.ellipse(15.0, 17.5, 10.0, 3.4, wh[6])
    c.ellipse(15.5, 17.8, 9.2, 3.0, gl[4])
    c.ellipse(15.0, 17.8, 7.2, 2.2, gl[5])

    # Floating pink Damascus rose petals on the water surface
    for px0, py0, pcol in (
        (9, 17, pk[4]), (11, 19, pk[5]), (15, 20, rd[4]),
        (19, 19, pk[4]), (21, 17, pk[5]), (13, 16, pk[3]),
    ):
        c.px(px0, py0, pcol)
        c.px(px0 + 1, py0, pk[5] if pcol != pk[5] else wh[6])

    # Upper silver lotus tier & cascading threads of rosewater (y=6..17)
    c.rect(14, 12, 17, 17, cw[4])
    c.vline(15, 12, 17, wh[6])
    c.ellipse(15.5, 11.2, 5.5, 2.0, cw[5])
    c.ellipse(15.5, 10.8, 4.2, 1.3, gl[5])
    for wx in (11, 14, 17, 20):
        c.vline(wx, 12, 17, gl[6])
    c.rect(15, 6, 16, 10, yl[4])

    c.outline_silhouette(st[0], 3, 5, 28, 29)
    c.shadow_ellipse(16.5, 27.8, 7.2, 2.0, ik[1])

    # Post-outline bubbling crown spray & silver glints
    c.px(15, 4, wh[6])
    c.px(16, 4, gl[6])
    c.px(13, 5, gl[6])
    c.px(18, 5, gl[6])
    c.px(6, 17, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. de-w02-bnq-rug (5x3 = 80x48, Class B, decal=True)
# Flat magnificent royal-blue and crimson palace medallion carpet bordered in gold.
# ---------------------------------------------------------------------------
def make_bnq_rug() -> Canvas:
    c = Canvas(5, 3)  # 80x48 (ground decal: flat royal carpet, NO floating drop shadow)
    nv = R["navy"]
    bl = R["blue"]
    tl = R["teal"]
    rd = R["red"]
    mp = R["maple"]
    yl = R["yellow"]
    cr = R["cream"]

    # Main flat carpet body (x=4..75, y=4..43) + golden silk fringes on short left/right ends
    for fy in range(5, 43, 2):
        c.hline(1, 3, fy, cr[5])
        c.px(2, fy, yl[4])
        c.hline(76, 78, fy, cr[4])
        c.px(77, fy, yl[3])
        c.px(3, fy + 1, yl[3])
        c.px(76, fy + 1, yl[2])

    # Outer royal-navy border & woven gold guard stripes
    c.rect(4, 4, 75, 43, nv[1])
    c.frame(5, 5, 74, 42, yl[3])
    c.rect(6, 6, 73, 41, nv[2])
    # Repeating golden & turquoise lotus palmette border motifs
    for bx in range(8, 72, 4):
        c.px(bx, 7, yl[4])
        c.px(bx + 2, 8, tl[4])
        c.px(bx, 40, yl[3])
        c.px(bx + 2, 39, tl[3])
    for by in range(10, 39, 4):
        c.px(7, by, yl[4])
        c.px(8, by + 2, tl[4])
        c.px(72, by, yl[3])
        c.px(71, by + 2, tl[3])

    # Inner golden guard frame + rich crimson velvet carpet field (x=10..69, y=10..37)
    c.frame(10, 10, 69, 37, yl[4])
    c.rect(11, 11, 68, 36, mp[2])
    c.rect(12, 12, 67, 35, rd[2])

    # Four royal-blue & turquoise corner spandrel quarter-medallions
    for cx0, cy0 in ((11, 11), (68, 11), (11, 36), (68, 36)):
        sx = 1 if cx0 < 40 else -1
        sy = 1 if cy0 < 24 else -1
        c.poly(
            [(cx0, cy0), (cx0 + sx * 10, cy0), (cx0, cy0 + sy * 7)],
            bl[2],
        )
        c.line(cx0 + sx * 10, cy0, cx0, cy0 + sy * 7, yl[4])
        c.px(cx0 + sx * 3, cy0 + sy * 2, tl[4])

    # Subtle woven arabesque floral vines across crimson field
    for vx in (21, 58):
        for vy in (17, 23, 30):
            c.px(vx, vy, rd[3])
            c.px(vx + 1, vy, yl[3])
            c.px(vx, vy + 1, tl[3])

    # Grand central Persian scalloped medallion (cx=39.5, cy=23.5)
    c.ellipse(39.5, 23.5, 17.5, 9.5, yl[3])
    c.ellipse(39.5, 23.5, 16.0, 8.4, nv[2])
    c.ellipse(39.5, 23.5, 12.5, 6.5, bl[3])
    c.ellipse(39.5, 23.5, 8.8, 4.6, tl[3])
    c.ellipse(39.5, 23.5, 5.0, 2.7, yl[4])
    c.ellipse(39.5, 23.5, 2.5, 1.4, rd[3])
    # Pendant finials extending left & right from central medallion
    for px0, dir_x in ((20, -1), (59, 1)):
        c.poly([(px0, 23.5), (px0 + dir_x * 4, 21), (px0 + dir_x * 6, 23.5), (px0 + dir_x * 4, 26)], yl[4])
        c.px(px0 + dir_x * 4, 23, tl[4])

    # Crisp subtle edge border (no floating shadow on floor decal)
    c.frame(4, 4, 75, 43, nv[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w02-bnq-tbl", 4, 3, "Class B", make_bnq_tbl),
    ("de-w02-bnq-div", 4, 2, "Class B", make_bnq_div),
    ("de-w02-bnq-frt", 2, 2, "Class B", make_bnq_frt),
    ("de-w02-bnq-ewr", 2, 2, "Class B", make_bnq_ewr),
    ("de-w02-bnq-plw", 3, 2, "Class B", make_bnq_plw),
    ("de-w02-bnq-shf", 3, 3, "Class A", make_bnq_shf),
    ("de-w02-bnq-crt", 2, 2, "Class B", make_bnq_crt),
    ("de-w02-bnq-cnd", 1, 3, "Class A", make_bnq_cnd),
    ("de-w02-bnq-fnt", 2, 2, "Class B", make_bnq_fnt),
    ("de-w02-bnq-rug", 5, 3, "Class B (decal)", make_bnq_rug),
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
    cell_w, cell_h = 368, 412
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE02 Sultan Palace Courtyard - Batch de02_b03 Royal Banquet Hall & Feast (4x QA | fable-city.json)",
        fill=(244, 236, 220, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(34, 29, 42, 255),
            outline=(84, 72, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 304
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (50, 44, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(60, 53, 72, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(118, 104, 126, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(46, 40, 56, 255), outline=(124, 110, 134, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(244, 236, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 172, 192, 255))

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

    verify_against_catalog("de02_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
