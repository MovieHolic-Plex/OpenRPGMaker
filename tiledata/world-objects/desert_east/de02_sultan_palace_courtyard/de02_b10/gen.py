#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE02 batch de02_b10.

Slug: de02_sultan_palace_courtyard / Batch: de02_b10
Title: 페르시아 메달리온 카펫·별 타일 모자이크·장미 꽃잎 데칼 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: Flat flush floor decals (all 10 items have decal=True: zero vertical walls, zero floating drop shadows)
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 128) -> None:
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def reg_poly(cx: float, cy: float, r: float, n: int, rot: float = 0.0) -> list[tuple[float, float]]:
    return [
        (cx + r * math.cos(rot + 2.0 * math.pi * i / n), cy + r * math.sin(rot + 2.0 * math.pi * i / n))
        for i in range(n)
    ]


# ---------------------------------------------------------------------------
# 1. de-w02-dec-mos (4x4 = 64x64, Class B, decal=True)
# Flat intricate eight-pointed turquoise, cobalt, and gold Islamic star floor medallion.
# ---------------------------------------------------------------------------
def make_dec_mos() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    cr = R["cream"]
    wh = R["white"]
    tl = R["teal"]
    bl = R["blue"]
    nv = R["navy"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]

    cx, cy = 31.5, 31.5
    # Flush Octagonal Cream-Marble & Brass Outer Border (r=29.5)
    c.poly(reg_poly(cx, cy, 29.5, 8, math.pi / 8.0), cr[2])
    c.poly(reg_poly(cx, cy, 28.5, 8, math.pi / 8.0), cr[5])
    c.poly(reg_poly(cx, cy, 26.2, 8, math.pi / 8.0), yl[3])
    c.poly(reg_poly(cx, cy, 25.0, 8, math.pi / 8.0), nv[2])

    # 16 Radial Alternating Turquoise & Cobalt Zellige Ray Wedges inside Octagon
    for i in range(16):
        a0 = 2.0 * math.pi * i / 16.0
        a1 = 2.0 * math.pi * (i + 1) / 16.0
        col = tl[3] if i % 2 == 0 else bl[2]
        c.poly(
            [
                (cx, cy),
                (cx + 23.5 * math.cos(a0), cy + 23.5 * math.sin(a0)),
                (cx + 23.5 * math.cos(a1), cy + 23.5 * math.sin(a1)),
            ],
            col,
        )
        # Outer jewel tip dots along cobalt ring
        am = (a0 + a1) * 0.5
        jx = int(round(cx + 24.0 * math.cos(am)))
        jy = int(round(cy + 24.0 * math.sin(am)))
        c.px(jx, jy, yl[4] if i % 2 == 0 else wh[5])

    # Grand 8-Pointed Islamic Star (Khatam: two overlapping rotated squares!)
    # White marble strapwork border of 8-pointed star
    for rot in (0.0, math.pi / 4.0):
        c.poly(reg_poly(cx, cy, 22.0, 4, rot), wh[5])
    for rot in (0.0, math.pi / 4.0):
        c.poly(reg_poly(cx, cy, 19.8, 4, rot), tl[4])
    # Interlaced strapwork outlines on the two squares so weave reads authentically
    for rot in (0.0, math.pi / 4.0):
        pts = reg_poly(cx, cy, 21.0, 4, rot)
        for i in range(4):
            x0, y0 = int(round(pts[i][0])), int(round(pts[i][1]))
            x1, y1 = int(round(pts[(i + 1) % 4][0])), int(round(pts[(i + 1) % 4][1]))
            c.line(x0, y0, x1, y1, wh[6])

    # Inner Cobalt Ring + Second Golden 8-Pointed Star
    c.ellipse(cx, cy, 14.2, 14.2, nv[1])
    c.ellipse(cx, cy, 13.0, 13.0, nv[2])
    for rot in (0.0, math.pi / 4.0):
        c.poly(reg_poly(cx, cy, 12.2, 4, rot), yl[3])
    for rot in (0.0, math.pi / 4.0):
        c.poly(reg_poly(cx, cy, 10.2, 4, rot), yl[4])

    # 8 Crimson & Turquoise Jewel Petals around Central Rosette
    for i in range(8):
        ang = 2.0 * math.pi * i / 8.0
        px_x = int(round(cx + 7.2 * math.cos(ang)))
        px_y = int(round(cy + 7.2 * math.sin(ang)))
        c.rect(px_x - 1, px_y - 1, px_x + 1, px_y + 1, rd[3] if i % 2 == 0 else tl[5])

    # Radiant Central Star Heart
    c.ellipse(cx, cy, 5.2, 5.2, nv[2])
    c.ellipse(cx, cy, 3.8, 3.8, tl[4])
    c.rect(30, 30, 33, 33, og[4])
    c.rect(31, 31, 32, 32, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. de-w02-dec-rug (3x4 = 48x64, Class B, decal=True)
# Flat narrow crimson-and-navy Persian hallway runner carpet with ornate geometric border.
# ---------------------------------------------------------------------------
def make_dec_rug() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    rd = R["red"]
    mp = R["maple"]
    nv = R["navy"]
    tl = R["teal"]
    yl = R["yellow"]
    cr = R["cream"]

    # Fine Silk Warp Fringes along Top (y=1..2) and Bottom (y=61..62) Ends
    for x in range(6, 42):
        if x % 2 == 0:
            c.vline(x, 1, 2, cr[5])
            c.vline(x, 61, 62, cr[4])
        else:
            c.px(x, 2, yl[3])
            c.px(x, 61, yl[3])

    # Outer Selvedge & Multi-Guard Geometric Persian Borders (x=5..42, y=3..60)
    c.rect(5, 3, 42, 60, mp[1])
    c.rect(6, 4, 41, 59, rd[2])
    c.frame(7, 5, 40, 58, yl[3])
    # Wide Navy Herati/Vine Guard Border (3px wide band)
    c.rect(8, 6, 39, 57, nv[1])
    for gx in range(9, 39, 4):
        c.px(gx, 7, yl[4])
        c.px(gx + 2, 7, tl[4])
        c.px(gx, 56, yl[4])
        c.px(gx + 2, 56, tl[4])
    for gy in range(9, 56, 4):
        c.px(9, gy, yl[4])
        c.px(9, gy + 2, rd[4])
        c.px(38, gy, yl[4])
        c.px(38, gy + 2, rd[4])

    # Inner Cream & Gold Guard Frame + Deep Royal Crimson Field (x=11..36, y=9..54)
    c.frame(11, 9, 36, 54, cr[5])
    c.rect(12, 10, 35, 53, rd[2])
    c.rect(13, 11, 34, 52, rd[3])

    # Navy & Gold Corner Spandrels at the 4 corners of the crimson field
    for sx, sy in ((12, 10), (32, 10), (12, 50), (32, 50)):
        c.rect(sx, sy, sx + 3, sy + 3, nv[2])
        c.px(sx + 1, sy + 1, yl[4])
        c.px(sx + 2, sy + 2, tl[4])

    # Vertical Pole-Medallion Chain: 3 Linked Persian Diamond Medallions (cy=18, 31.5, 45)
    c.vline(23, 12, 51, yl[3])
    c.vline(24, 12, 51, yl[4])
    for idx, mcy in enumerate((18.0, 31.5, 45.0)):
        rx = 8.5 if idx == 1 else 6.8
        ry = 7.0 if idx == 1 else 5.5
        c.poly([(23.5, mcy - ry), (23.5 + rx, mcy), (23.5, mcy + ry), (23.5 - rx, mcy)], yl[4])
        c.poly(
            [(23.5, mcy - ry + 1.3), (23.5 + rx - 1.5, mcy), (23.5, mcy + ry - 1.3), (23.5 - rx + 1.5, mcy)],
            nv[2],
        )
        c.poly(
            [(23.5, mcy - ry + 3.0), (23.5 + rx - 3.5, mcy), (23.5, mcy + ry - 3.0), (23.5 - rx + 3.5, mcy)],
            tl[4] if idx == 1 else cr[5],
        )
        c.rect(23, int(mcy), 24, int(mcy) + 1, rd[4] if idx != 1 else yl[5])

    # Tiny floral filler motifs flanking the medallions
    for fx, fy in ((15, 24), (32, 24), (15, 38), (32, 38)):
        c.px(fx, fy, cr[5])
        c.px(fx, fy + 1, tl[4])
    return c


# ---------------------------------------------------------------------------
# 3. de-w02-dec-ptl (2x2 = 32x32, Class B, decal=True)
# Soft romantic scatter of pink and crimson rose petals across warm cream stone.
# ---------------------------------------------------------------------------
def make_dec_ptl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    pk = R["pink"]
    rd = R["red"]
    yl = R["yellow"]
    fl = R["foliage"]

    # Transparent floor scatter decal: wind-swirled clusters of blush-pink & damask-crimson rose petals
    large_petals = [
        # (x, y, base_col, hi_col, rim_col, horiz)
        (6, 8, pk[3], pk[5], pk[2], True),
        (11, 11, rd[3], rd[4], rd[2], False),
        (15, 9, pk[4], pk[5], pk[2], True),
        (19, 13, pk[3], pk[5], pk[1], True),
        (13, 16, pk[4], pk[5], pk[3], False),
        (17, 17, rd[3], pk[4], rd[2], True),
        (23, 16, pk[3], pk[5], pk[2], False),
        (9, 20, rd[3], rd[4], rd[1], True),
        (15, 22, pk[4], pk[5], pk[2], True),
        (21, 21, pk[3], pk[5], pk[2], True),
        (25, 24, rd[3], pk[4], rd[2], False),
        (7, 14, pk[4], pk[5], pk[2], False),
    ]
    for x, y, bcol, hcol, rcol, horiz in large_petals:
        if horiz:
            c.rect(x, y, x + 2, y + 1, bcol)
            c.px(x, y, hcol)
            c.px(x + 1, y, hcol)
            c.px(x + 2, y + 1, rcol)
        else:
            c.rect(x, y, x + 1, y + 2, bcol)
            c.px(x, y, hcol)
            c.px(x + 1, y + 2, rcol)

    # Tiny single/pair drifted petals & fragrant golden rose stamens + 2 small green calyx leaves
    for sx, sy, scol in (
        (4, 11, pk[4]), (10, 6, pk[5]), (22, 9, rd[3]), (26, 13, pk[4]),
        (5, 23, pk[4]), (12, 25, rd[4]), (19, 26, pk[5]), (27, 19, pk[3]),
    ):
        c.px(sx, sy, scol)
        c.px(sx + 1, sy, pk[2] if scol != rd[3] else rd[2])

    for gx, gy in ((14, 14), (18, 15), (12, 19)):
        c.px(gx, gy, yl[4])
    # Two tiny detached emerald rose leaves
    c.rect(16, 12, 17, 13, fl[3])
    c.px(16, 12, fl[4])
    c.rect(11, 22, 12, 22, fl[3])
    return c


# ---------------------------------------------------------------------------
# 4. de-w02-dec-str (3x3 = 48x48, Class B, decal=True)
# Flat golden celestial crescent and star emblem inlaid into palace marble floor.
# ---------------------------------------------------------------------------
def make_dec_str() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cr = R["cream"]
    wh = R["white"]
    nv = R["navy"]
    bl = R["blue"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]

    cx, cy = 23.5, 23.5
    # Flush Circular Cream-Marble & Brass Inlaid Floor Roundel (r=20.5)
    c.ellipse(cx, cy, 20.5, 20.5, cr[3])
    c.ellipse(cx, cy, 19.5, 19.5, cr[5])
    c.ellipse_ring(cx, cy, 19.0, 19.0, wh[5], steps=120)
    # 12 Golden Celestial Zodiac Studs around Marble Ring
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        sx = int(round(cx + 17.5 * math.cos(ang)))
        sy = int(round(cy + 17.5 * math.sin(ang)))
        c.px(sx, sy, yl[4] if i % 2 == 0 else tl[4])

    # Brass Ring Bezel + Midnight Lapis-Lazuli Marble Center Disc (r=15.5)
    c.ellipse(cx, cy, 15.8, 15.8, yl[3])
    c.ellipse(cx, cy, 14.6, 14.6, nv[1])
    c.ellipse(cx, cy, 13.5, 13.5, nv[2])

    # Sweeping Inlaid Golden Celestial Crescent Moon (left-bottom embrace)
    c.ellipse(21.5, 24.0, 10.2, 10.2, yl[4])
    c.ellipse(21.8, 24.3, 9.2, 9.2, yl[5])
    # Carve inner lapis hollow of crescent cleanly
    c.ellipse(25.0, 21.8, 8.2, 8.2, nv[2])
    # Subtle golden engraving edge along crescent belly
    c.ellipse_ring(21.5, 24.0, 10.0, 10.0, og[4], steps=96)
    c.ellipse(25.2, 21.6, 8.0, 8.0, nv[2])

    # Radiant 8-Rayed Golden & Mother-of-Pearl Star nestled inside Crescent!
    sx, sy = 27, 20
    c.hline(sx - 4, sx + 4, sy, yl[4])
    c.vline(sx, sy - 4, sy + 4, yl[4])
    c.line(sx - 2, sy - 2, sx + 2, sy + 2, yl[3])
    c.line(sx - 2, sy + 2, sx + 2, sy - 2, yl[3])
    c.rect(sx - 1, sy - 1, sx + 1, sy + 1, yl[5])
    c.px(sx, sy, wh[6])

    # Smaller inlaid turquoise & gold constellation stars on lapis disc
    for tx, ty, tcol in ((19, 14, tl[4]), (33, 26, tl[5]), (24, 13, yl[4]), (34, 17, yl[4])):
        c.px(tx, ty, tcol)
    return c


# ---------------------------------------------------------------------------
# 5. de-w02-dec-til (3x2 = 48x32, Class B, decal=True)
# Weathered mosaic floor tile patch bordered by windblown golden sand.
# ---------------------------------------------------------------------------
def make_dec_til() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    st = R["straw"]
    tl = R["teal"]
    nv = R["navy"]
    og = R["orange"]
    yl = R["yellow"]

    # Irregular Windblown Golden Desert Sand Drift Base (organic silhouette, no boxy frame)
    c.ellipse(23.0, 16.5, 19.5, 11.0, cr[3])
    c.ellipse(16.0, 15.0, 13.0, 9.5, cr[4])
    c.ellipse(31.0, 18.0, 12.5, 8.5, st[4])
    c.ellipse(24.0, 16.0, 16.5, 9.0, cr[5])

    # Exposed Ancient Glazed Turquoise, Cobalt & Terracotta 4x4 Mosaic Tiles emerging through sand!
    tile_coords = [
        (9, 10, tl[3]),  (14, 10, cr[5]), (19, 10, nv[2]), (24, 10, tl[4]),
        (9, 15, cr[5]),  (14, 15, og[3]), (19, 15, tl[4]), (24, 15, cr[5]), (29, 15, nv[2]),
        (14, 20, tl[3]), (19, 20, cr[4]), (24, 20, og[3]), (29, 20, tl[3]),
    ]
    for tx, ty, tcol in tile_coords:
        c.rect(tx, ty, tx + 3, ty + 3, cr[2])  # weathered mortar joint
        c.rect(tx, ty, tx + 2, ty + 2, tcol)
        if tcol in (tl[3], tl[4]):
            c.px(tx, ty, tl[5])
        elif tcol == nv[2]:
            c.px(tx + 1, ty + 1, yl[4])  # tiny gold star center
        elif tcol == og[3]:
            c.px(tx, ty, og[4])

    # Chipped diagonal tile fragments & encroaching wind-rippled golden sand tongues
    c.poly([(27, 9), (37, 12), (35, 16), (28, 14)], cr[5])
    c.hline(30, 38, 13, cr[6])
    c.hline(32, 40, 17, st[5])
    c.hline(8, 14, 22, cr[5])
    c.hline(10, 16, 23, st[4])
    # Loose mosaic tesserae chips scattered onto sand edge
    c.rect(34, 20, 35, 21, tl[3])
    c.rect(11, 21, 12, 21, og[3])
    c.px(37, 15, tl[4])
    return c


# ---------------------------------------------------------------------------
# 6. de-w02-dec-stp (3x2 = 48x32, Class B, decal=True)
# Row of circular turquoise-inlaid sandstone garden stepping stones.
# ---------------------------------------------------------------------------
def make_dec_stp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    wh = R["white"]
    tl = R["teal"]
    nv = R["navy"]
    yl = R["yellow"]
    ms = R["moss"]

    # Three Gently Staggered Flat Circular/Octagonal Garden Stepping Stones (transparent between stones!)
    stones = [
        (9.5, 16.5, 6.8, 5.4),
        (24.0, 14.5, 7.2, 5.8),
        (38.5, 17.0, 6.8, 5.4),
    ]
    for cx, cy, rx, ry in stones:
        # 1px flush stone rim bevel (low-contrast warm sandstone)
        c.ellipse(cx, cy + 0.6, rx, ry, cr[2])
        c.ellipse(cx, cy, rx - 0.5, ry - 0.5, cr[4])
        c.ellipse(cx - 0.3, cy - 0.3, rx - 1.4, ry - 1.2, cr[5])
        # Glazed Turquoise & Gold 4-Pointed Star Mosaic Inlay in center of each stone
        icx, icy = int(round(cx)), int(round(cy))
        c.ellipse(cx, cy, 3.4, 2.5, nv[2])
        c.hline(icx - 2, icx + 2, icy, tl[4])
        c.vline(icx, icy - 1, icy + 1, tl[4])
        c.px(icx - 1, icy, tl[5])
        c.px(icx, icy, yl[4])
        # Sunlit top-left sandstone highlight arc
        c.px(icx - 3, icy - 3, wh[5])
        c.px(icx - 2, icy - 3, cr[6])

    # Tiny natural sandstone pebbles & moss tufts tucked beside stepping stones
    for px_x, px_y, pcol in ((16, 19, cr[3]), (17, 12, ms[3]), (31, 18, ms[3]), (32, 12, cr[4])):
        c.px(px_x, px_y, pcol)
    return c


# ---------------------------------------------------------------------------
# 7. de-w02-dec-inc (2x2 = 32x32, Class B, decal=True)
# Subtle pale incense ash ring accented with dried saffron and pink petals.
# ---------------------------------------------------------------------------
def make_dec_inc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    cr = R["cream"]
    wh = R["white"]
    og = R["orange"]
    rd = R["red"]
    pk = R["pink"]
    yl = R["yellow"]

    cx, cy = 15.5, 15.5
    # Delicate Broken Ring of Pale Silvery-Cream Frankincense Ash (r=7..10)
    for i in range(42):
        if i % 7 == 4:
            continue  # natural soft breaks in ash ring
        ang = 2.0 * math.pi * i / 42.0
        r = 8.5 + 0.8 * math.sin(i * 1.7)
        ax = int(round(cx + r * math.cos(ang)))
        ay = int(round(cy + r * 0.85 * math.sin(ang)))
        c.rect(ax, ay, ax + 1, ay + 1, st[5] if i % 2 == 0 else cr[4])
        if i % 3 == 0:
            c.px(ax, ay, wh[5])

    # Central Soft Ash Dusting & Charred Frankincense Resin Grains
    c.ellipse(cx, cy, 4.2, 3.4, st[4])
    c.ellipse(cx - 0.5, cy - 0.3, 2.8, 2.2, wh[4])
    c.px(15, 15, st[2])  # spent charcoal/resin ember fleck
    c.px(17, 16, st[3])

    # Fragrant Dried Crimson-Orange Saffron Threads & Blush Rose Petals
    for sx0, sy0, sx1, sy1, scol in (
        (11, 13, 13, 14, og[4]),
        (18, 13, 20, 12, rd[3]),
        (14, 18, 16, 19, og[3]),
        (12, 16, 13, 17, yl[4]),
    ):
        c.line(sx0, sy0, sx1, sy1, scol)

    for px_x, px_y, pcol in ((9, 10, pk[4]), (21, 17, pk[4]), (13, 21, pk[3]), (19, 10, pk[5]), (10, 18, pk[5])):
        c.rect(px_x, px_y, px_x + 1, px_y, pcol)
        c.px(px_x, px_y, pk[5])
    return c


# ---------------------------------------------------------------------------
# 8. de-w02-dec-shd (3x2 = 48x32, Class B, decal=True)
# Delicate pale golden geometric mashrabiya sunlit floor lattice shimmer.
# ---------------------------------------------------------------------------
def make_dec_shd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    yl = R["yellow"]
    wh = R["white"]

    # Sheared 3/4 Sunbeam Arched Patch projected onto palace floor from top-left mashrabiya window!
    # Lattice wood shadow bars remain transparent so actual map floor tiles show through as shadow!
    for y in range(4, 28):
        shear = (y - 4) // 3  # oblique top-left sunlight projection angle
        x_left = 5 + shear
        x_right = 35 + shear
        # Arched top edge of projected window (y=4..10)
        if y < 10:
            arch_in = (10 - y) * 2
            x_left += arch_in
            x_right -= arch_in
        if x_left > x_right:
            continue

        for x in range(x_left, x_right + 1):
            ux = x - shear
            uy = y
            # Mashrabiya lattice shadow grid: vertical mullion, horizontal transoms, and diagonal lattice bars
            on_frame = (x in (x_left, x_right)) or (y in (4, 27))
            on_mullion = (ux == 20) or (uy in (12, 20))
            on_diag = ((ux + uy) % 6 == 0) or ((ux - uy) % 6 == 0)
            if on_frame or on_mullion or on_diag:
                # Transparent shadow bar lets floor show cleanly underneath
                continue

            # Warm sunlit golden shimmer cell on floor
            dist_center = abs(ux - 20) + abs(uy - 16)
            if dist_center < 8:
                col = yl[5]
            elif dist_center < 15:
                col = cr[6]
            else:
                col = cr[5]
            c.px(x, y, col)

    # Subtle bright sun-mote sparkles at centers of middle star cells
    for sx, sy in ((21, 15), (27, 15), (23, 18)):
        if c.buf[sy, sx, 3] == 255:
            c.px(sx, sy, wh[6])
    return c


# ---------------------------------------------------------------------------
# 9. de-w02-dec-wat (2x2 = 32x32, Class B, decal=True)
# Glistening clear turquoise fountain splash puddle on pale marble.
# ---------------------------------------------------------------------------
def make_dec_wat() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]

    # Organic Multi-Lobed Fountain Splash Puddle (fluid natural silhouette, zero oval stiffness)
    lobes = [
        (14.5, 16.0, 8.2, 5.2),
        (20.0, 14.5, 5.5, 3.8),
        (10.5, 18.5, 4.8, 3.2),
        (18.5, 19.5, 5.0, 3.0),
    ]
    # Thin wet outer meniscus edge
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx + 0.8, ry + 0.7, gl[3])
    # Clear turquoise water body
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx, ry, tl[4])
    # Brighter shallow sky-reflecting inner pool
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx - 0.4, cy - 0.3, rx - 1.5, ry - 1.2, gl[5])

    # Satellite Splash Droplets scattered around main puddle
    for dx, dy, dr in ((5, 12, 1.4), (26, 11, 1.5), (25, 21, 1.6), (7, 23, 1.2), (16, 8, 1.2)):
        c.ellipse(dx, dy, dr, dr * 0.8, gl[3])
        c.px(int(dx), int(dy), tl[4])
        c.px(int(dx), int(dy), gl[6])

    # Glistening Sunlit Water Ripples & Specular Highlights along Top-Left Meniscus
    c.hline(10, 15, 13, gl[6])
    c.hline(17, 21, 12, gl[6])
    c.hline(13, 18, 17, tl[5])
    c.px(11, 13, wh[6])
    c.px(18, 12, wh[6])
    c.px(9, 17, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. de-w02-dec-gld (2x2 = 32x32, Class B, decal=True)
# Glinting flat scatter of antique gold dinars and tiny white pearls.
# ---------------------------------------------------------------------------
def make_dec_gld() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    rd = R["red"]

    # Flat Stamped Antique Gold Dinar Coins scattered & slightly overlapping on floor
    coins = [
        (8, 10), (12, 12), (10, 14),
        (17, 9), (21, 12), (19, 14),
        (14, 17), (16, 18), (13, 20),
        (23, 18), (25, 20),
        (7, 20), (19, 23), (11, 24),
    ]
    for cx, cy in coins:
        # 3x2 / 4x3 foreshortened 3/4 flat coin disc
        c.rect(cx - 1, cy, cx + 2, cy + 1, og[2])
        c.rect(cx - 1, cy - 1, cx + 1, cy, yl[4])
        c.px(cx, cy, og[3])      # stamped sultan seal impression
        c.px(cx - 1, cy - 1, yl[5])  # gold glint

    # Broken Strand Scatter of Lustrous White Pearls & Loose Turquoise/Ruby Beads
    pearls = [
        (6, 14), (9, 17), (13, 14), (16, 13), (18, 16), (22, 15), (26, 15), (16, 22), (22, 22),
    ]
    for px_x, px_y in pearls:
        c.rect(px_x, px_y, px_x + 1, px_y + 1, cw[3])
        c.px(px_x, px_y, wh[6])
        c.px(px_x + 1, px_y, wh[5])

    # Two tiny spilled royal jewel beads (turquoise & ruby)
    c.rect(15, 11, 16, 11, tl[4])
    c.px(15, 11, tl[5])
    c.rect(20, 19, 21, 19, rd[3])
    c.px(20, 19, rd[4])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w02-dec-mos", 4, 4, "Class B (decal)", make_dec_mos),
    ("de-w02-dec-rug", 3, 4, "Class B (decal)", make_dec_rug),
    ("de-w02-dec-ptl", 2, 2, "Class B (decal)", make_dec_ptl),
    ("de-w02-dec-str", 3, 3, "Class B (decal)", make_dec_str),
    ("de-w02-dec-til", 3, 2, "Class B (decal)", make_dec_til),
    ("de-w02-dec-stp", 3, 2, "Class B (decal)", make_dec_stp),
    ("de-w02-dec-inc", 2, 2, "Class B (decal)", make_dec_inc),
    ("de-w02-dec-shd", 3, 2, "Class B (decal)", make_dec_shd),
    ("de-w02-dec-wat", 2, 2, "Class B (decal)", make_dec_wat),
    ("de-w02-dec-gld", 2, 2, "Class B (decal)", make_dec_gld),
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
    cell_w, cell_h = 340, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE02 Sultan Palace Courtyard - Batch de02_b10 Persian Carpets, Star Medallions & Decals (4x QA | fable-city.json)",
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
            outline=(82, 70, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 276
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (50, 44, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(60, 53, 68, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 72, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(118, 102, 124, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(46, 40, 54, 255), outline=(124, 108, 130, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 224, 255))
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

    verify_against_catalog("de02_b10", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
