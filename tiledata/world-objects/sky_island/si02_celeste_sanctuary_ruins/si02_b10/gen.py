#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI02 batch si02_b10.

Slug: si02_celeste_sanctuary_ruins / Batch: si02_b10
Title: 대리석 태양 모자이크·에테르 마법진·별자리 바닥 데칼 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
Perspective: Flat walkable floor decals (all 10 items have decal: true)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 160) -> None:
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


# ---------------------------------------------------------------------------
# 1. si-w02-dec-sun (4x4 = 64x64, Class B, decal: true)
# Flat circular white-marble plaza medallion inlaid with radiant gold-and-azure sunburst.
# ---------------------------------------------------------------------------
def make_dec_sun() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    ink = R["ink"]

    cx, cy = 31.5, 31.5
    # Flush outer stone kerb border + sunlit white-marble mosaic ring (r=28.5)
    c.ellipse(cx, cy, 29.2, 29.2, ink[2])
    c.ellipse(cx, cy, 28.2, 28.2, wh[5])
    # Radial ashlar marble joint lines across outer marble ring (r=23..28)
    for k in range(16):
        ang = 2.0 * math.pi * k / 16.0
        x0 = int(round(cx + 22.0 * math.cos(ang)))
        y0 = int(round(cy + 22.0 * math.sin(ang)))
        x1 = int(round(cx + 28.0 * math.cos(ang)))
        y1 = int(round(cy + 28.0 * math.sin(ang)))
        c.line(x0, y0, x1, y1, cw[3])
    c.ellipse_ring(cx, cy, 27.6, 27.6, wh[6], 180)

    # Golden Greek-key mosaic border band (r=20.5 .. 23.5)
    c.ellipse(cx, cy, 23.5, 23.5, og[4])
    c.ellipse(cx, cy, 22.3, 22.3, nv[2])
    for k in range(24):
        ang = 2.0 * math.pi * k / 24.0
        px_g = int(round(cx + 21.4 * math.cos(ang)))
        py_g = int(round(cy + 21.4 * math.sin(ang)))
        c.px(px_g, py_g, yl[5] if k % 2 == 0 else og[4])

    # Deep royal-azure lapis lazuli mosaic field (r=20.2)
    c.ellipse(cx, cy, 20.2, 20.2, bl[2])
    c.ellipse(cx, cy, 18.8, 18.8, bl[3])
    # Subtle mosaic tesserae texture in azure ring
    for y in range(12, 52, 2):
        for x in range(12, 52, 2):
            r = math.hypot(x - cx, y - cy)
            if 9.0 <= r <= 18.5 and (x + y) % 4 == 0:
                c.px(x, y, bl[2] if (x // 2) % 2 == 0 else bl[4])
    c.ellipse_ring(cx, cy, 20.0, 20.0, yl[5], 160)

    # 8 secondary diagonal golden rays + 8 primary cardinal/intercardinal sunburst triangles
    for k in range(16):
        ang = 2.0 * math.pi * k / 16.0
        r_tip = 19.0 if k % 2 == 0 else 14.5
        half_ang = 0.14 if k % 2 == 0 else 0.09
        tip = (cx + r_tip * math.cos(ang), cy + r_tip * math.sin(ang))
        b_left = (cx + 6.5 * math.cos(ang - half_ang), cy + 6.5 * math.sin(ang - half_ang))
        b_right = (cx + 6.5 * math.cos(ang + half_ang), cy + 6.5 * math.sin(ang + half_ang))
        c.poly([tip, b_left, (cx, cy)], yl[5] if k % 2 == 0 else yl[4])
        c.poly([tip, (cx, cy), b_right], og[4] if k % 2 == 0 else og[3])

    # White-marble & burnished-gold central sun disc with cyan star heart
    c.ellipse(cx, cy, 8.2, 8.2, wh[6])
    c.ellipse(cx, cy, 7.0, 7.0, og[4])
    c.ellipse(cx - 0.5, cy - 0.5, 5.2, 5.2, yl[5])
    c.ellipse(cx, cy, 2.6, 2.6, tl[4])
    c.rect(31, 31, 32, 32, tl[5])
    c.px(31, 31, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. si-w02-dec-rng (4x4 = 64x64, Class B, decal: true)
# Flat glowing cyan geometric celestial magic circle with winged cardinal sigils.
# ---------------------------------------------------------------------------
def make_dec_rng() -> Canvas:
    c = Canvas(4, 4)  # 64x64 (transparent-floor glowing cyan geometric magic circle!)
    wh = R["white"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]

    cx, cy = 31.5, 31.5

    # Soft dark-teal outer aura track so bright cyan lines pop against both light marble and dark floors
    for rad in (27.5, 22.5, 11.5):
        c.ellipse_ring(cx, cy, rad + 0.8, rad + 0.8, tl[1], 180)
        c.ellipse_ring(cx, cy, rad - 0.8, rad - 0.8, tl[1], 180)

    # Inscribed interlocking twin squares (octagram star) in glowing cyan
    for rot_deg in (0.0, 45.0):
        pts: list[tuple[int, int]] = []
        for k in range(4):
            ang = math.radians(rot_deg + k * 90.0)
            pts.append((int(round(cx + 21.5 * math.cos(ang))), int(round(cy + 21.5 * math.sin(ang)))))
        for k in range(4):
            x0, y0 = pts[k]
            x1, y1 = pts[(k + 1) % 4]
            # Subtle aura under geometric chord
            c.line(x0, y0 + 1, x1, y1 + 1, tl[2])
            c.line(x0, y0, x1, y1, tl[5] if rot_deg == 0.0 else tl[4])

    # Crisp luminous cyan concentric circles
    c.ellipse_ring(cx, cy, 27.5, 27.5, tl[5], 200)
    c.ellipse_ring(cx, cy, 22.5, 22.5, tl[4], 180)
    c.ellipse_ring(cx, cy, 11.5, 11.5, tl[5], 120)
    c.ellipse_ring(cx, cy, 6.0, 6.0, gl[6], 72)

    # 16 glowing celestial rune ticks between outer rings (r=25.0)
    for k in range(16):
        if k % 4 == 0:
            continue  # reserved for winged cardinal sigils
        ang = 2.0 * math.pi * k / 16.0
        rx_p = int(round(cx + 25.0 * math.cos(ang)))
        ry_p = int(round(cy + 25.0 * math.sin(ang)))
        c.px(rx_p, ry_p, wh[6] if k % 2 == 0 else tl[5])
        c.px(rx_p + (1 if k < 8 else -1), ry_p, tl[3])

    # Four winged cardinal sigils at North, South, East, West!
    cardinals = [
        (31, 4, True),    # North
        (31, 59, True),   # South
        (4, 31, False),   # West
        (59, 31, False),  # East
    ]
    for sx, sy, is_vert in cardinals:
        c.ellipse(sx + 0.5, sy + 0.5, 3.2, 3.2, tl[1])
        if is_vert:
            # Spread cyan wings left & right of golden star node
            c.hline(sx - 5, sx + 6, sy, tl[5])
            c.hline(sx - 4, sx + 5, sy + (1 if sy < 32 else -1), tl[4])
            c.px(sx - 6, sy - (1 if sy < 32 else -1), wh[6])
            c.px(sx + 7, sy - (1 if sy < 32 else -1), wh[6])
        else:
            # Spread cyan wings up & down of golden star node
            c.vline(sx, sy - 5, sy + 6, tl[5])
            c.vline(sx + (1 if sx < 32 else -1), sy - 4, sy + 5, tl[4])
            c.px(sx - (1 if sx < 32 else -1), sy - 6, wh[6])
            c.px(sx - (1 if sx < 32 else -1), sy + 7, wh[6])
        # Golden cardinal star core
        c.rect(sx, sy, sx + 1, sy + 1, yl[5])
        c.px(sx, sy, wh[6])
        c.px(sx - 1, sy, og[4])

    # Central radiant 4-point celestial star seal
    c.hline(25, 38, 31, tl[5])
    c.hline(25, 38, 32, tl[4])
    c.vline(31, 25, 38, tl[5])
    c.vline(32, 25, 38, tl[4])
    c.ellipse(cx, cy, 2.5, 2.5, tl[5])
    c.rect(31, 31, 32, 32, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. si-w02-dec-str (3x3 = 48x48, Class B, decal: true)
# Flat deep-navy marble floor inlay tracing golden constellation lines and bright stars.
# ---------------------------------------------------------------------------
def make_dec_str() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    ink = R["ink"]

    # Flat octagonal white-marble & gold bezel inlaid flush into floor (x=3..44, y=3..44)
    c.chamfer_rect(3, 3, 44, 44, 9, ink[2])
    c.chamfer_rect(4, 4, 43, 43, 8, wh[5])
    c.hline(12, 35, 4, wh[6])
    c.chamfer_rect(6, 6, 41, 41, 7, og[4])
    c.chamfer_rect(7, 7, 40, 40, 6, nv[0])

    # Polished midnight-navy stone interior with subtle astral nebula vein swirls
    c.chamfer_rect(8, 8, 39, 39, 6, nv[1])
    c.ellipse(20.0, 19.0, 9.0, 6.0, nv[2])
    c.ellipse(29.0, 29.0, 8.5, 5.5, nv[2])
    c.ellipse(24.0, 24.0, 6.5, 4.5, bl[1])
    # Faint background starfield specks
    for bx, by in ((12, 16), (17, 33), (24, 12), (34, 18), (33, 34), (13, 27), (27, 22)):
        c.px(bx, by, nv[4])

    # Golden inlaid constellation lines (Celestial Cygnus / Winged Cross & Crown)
    stars = [
        (14, 13, True),   # 0: NW wingtip
        (21, 19, False),  # 1: upper hub
        (31, 13, True),   # 2: NE crown star
        (35, 21, False),  # 3: E wingtip
        (25, 25, True),   # 4: Polaris heart star!
        (14, 29, False),  # 5: W tail
        (22, 34, True),   # 6: S anchor
        (33, 32, False),  # 7: SE star
    ]
    edges = [(0, 1), (1, 2), (2, 3), (1, 4), (3, 4), (4, 5), (4, 6), (6, 7), (4, 7)]
    for i0, i1 in edges:
        x0, y0, _ = stars[i0]
        x1, y1, _ = stars[i1]
        c.line(x0, y0, x1, y1, og[4])

    # Fine golden ecliptic ring arc inlaid across stone
    c.ellipse_ring(23.5, 23.5, 13.5, 13.5, nv[3], 80)

    # Bright golden & cyan-white inlaid stars at constellation vertices
    for sx, sy, is_major in stars:
        if is_major:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                c.px(sx + dx, sy + dy, yl[5])
            c.px(sx, sy, wh[6])
            c.px(sx + 2, sy, og[4])
            c.px(sx - 2, sy, og[4])
        else:
            c.px(sx, sy, tl[5])
            c.px(sx + 1, sy, yl[4])

    # Marble bezel ashlar seam ticks
    for j in (16, 31):
        c.vline(j, 4, 5, cw[3])
        c.vline(j, 42, 43, cw[3])
        c.hline(4, 5, j, cw[3])
        c.hline(42, 43, j, cw[3])
    return c


# ---------------------------------------------------------------------------
# 4. si-w02-dec-wng (3x2 = 48x32, Class B, decal: true)
# Flat carved gold-and-white spread-wing crest inlaid into temple flagstones.
# ---------------------------------------------------------------------------
def make_dec_wng() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    tl = R["teal"]
    ink = R["ink"]

    # Flush chamfered temple flagstone plaque (x=3..44, y=4..27)
    c.chamfer_rect(3, 4, 44, 27, 4, ink[2])
    c.chamfer_rect(4, 5, 43, 26, 3, wh[4])
    c.hline(7, 40, 5, wh[6])
    # Subtle flagstone paver grid lines across marble slab
    for gx in (15, 32):
        c.vline(gx, 5, 26, cw[3])
    c.hline(4, 43, 15, cw[3])
    # Inlaid gold inner border frame
    c.chamfer_rect(6, 7, 41, 24, 2, og[4])
    c.chamfer_rect(7, 8, 40, 23, 2, bl[2])

    # Symmetrical inlaid white-marble & gold spread wings across royal-azure field!
    for side in (-1, 1):
        cx_b = 23 if side < 0 else 24
        plumes = [
            (15, 10, wh[6]),
            (14, 13, yl[5]),
            (12, 16, wh[5]),
            (9, 19, yl[4]),
            (6, 21, og[4]),
        ]
        for plen, py, pcol in plumes:
            x_end = cx_b + side * plen
            c.hline(cx_b + side * 3, x_end, py, pcol)
            c.hline(cx_b + side * 3, x_end - side, py + 1, og[4] if pcol == wh[6] else cw[3])

    # Central golden halo & cyan star shield emblem (cx=23.5, cy=15.5)
    c.ellipse(23.5, 15.5, 4.5, 5.2, og[4])
    c.ellipse(23.5, 15.5, 3.3, 4.0, yl[5])
    c.vline(23, 10, 21, wh[6])
    c.vline(24, 10, 21, yl[5])
    c.rect(22, 14, 25, 17, tl[4])
    c.rect(23, 15, 24, 16, tl[5])
    c.px(23, 15, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. si-w02-dec-crk (3x2 = 48x32, Class B, decal: true)
# Weathered cracks across pale marble pavers sprouting bright emerald moss.
# ---------------------------------------------------------------------------
def make_dec_crk() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (organic cracked marble paver & moss floor overlay decal!)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    gn = R["green"]
    fl = R["foliage"]
    pk = R["pink"]
    yl = R["yellow"]

    # Weathered pale-marble paver patch with irregular broken edges (no blocky box!)
    pavers = [
        [(6, 8), (21, 6), (22, 15), (8, 17)],
        [(23, 7), (40, 8), (41, 16), (24, 15)],
        [(9, 18), (24, 16), (25, 25), (11, 24)],
        [(26, 17), (42, 17), (39, 25), (26, 26)],
    ]
    for idx, pts in enumerate(pavers):
        c.poly(pts, wh[4] if idx % 2 == 0 else cw[3])
        c.line(int(pts[0][0]), int(pts[0][1]), int(pts[1][0]), int(pts[1][1]), wh[5])

    # Branching weathered dark fissures splitting across the marble pavers
    fissures = [
        (7, 13, 19, 15),
        (19, 15, 28, 12),
        (28, 12, 39, 14),
        (19, 15, 25, 21),
        (25, 21, 36, 23),
        (19, 15, 13, 23),
        (28, 12, 32, 7),
    ]
    for x0, y0, x1, y1 in fissures:
        c.line(x0, y0, x1, y1, st[0])
        c.line(x0, y0 + 1, x1, y1 + 1, wh[6])  # sunlit bottom crack lip!
        c.line(x0, y0 - 1, x1, y1 - 1, st[2])

    # Sprouting bright emerald moss & tiny clover blossoms along the cracks
    moss_spots = [
        (19, 15, 3.2, 2.2, pk[5]),
        (28, 12, 2.8, 2.0, yl[5]),
        (25, 21, 3.5, 2.2, pk[5]),
        (13, 14, 2.2, 1.6, None),
        (35, 13, 2.4, 1.6, None),
        (14, 22, 2.5, 1.8, yl[5]),
        (34, 23, 2.6, 1.8, None),
    ]
    for mx, my, rx, ry, fcol in moss_spots:
        c.ellipse(mx, my, rx, ry, fl[2])
        c.ellipse(mx - 0.3, my - 0.3, max(1.0, rx - 0.8), max(1.0, ry - 0.6), gn[3])
        c.px(int(mx - 1), int(my - 1), gn[5])
        c.px(int(mx), int(my), gn[4])
        if fcol is not None:
            c.px(int(mx + 1), int(my), fcol)

    c.outline_silhouette(cw[1])
    return c


# ---------------------------------------------------------------------------
# 6. si-w02-dec-cmp (3x3 = 48x48, Class B, decal: true)
# Flat eight-point gilded brass compass rose inlaid into white plaza stone.
# ---------------------------------------------------------------------------
def make_dec_cmp() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    tl = R["teal"]
    ink = R["ink"]

    cx, cy = 23.5, 23.5
    # Circular white plaza stone medallion base (r=21.0)
    c.ellipse(cx, cy, 21.5, 21.5, ink[2])
    c.ellipse(cx, cy, 20.5, 20.5, wh[5])
    c.ellipse_ring(cx, cy, 20.0, 20.0, wh[6], 140)

    # Graduated brass azimuth degree ring (r=16.5..18.2)
    c.ellipse_ring(cx, cy, 18.0, 18.0, og[4], 120)
    for k in range(16):
        ang = 2.0 * math.pi * k / 16.0
        x0 = int(round(cx + 16.0 * math.cos(ang)))
        y0 = int(round(cy + 16.0 * math.sin(ang)))
        x1 = int(round(cx + 18.2 * math.cos(ang)))
        y1 = int(round(cy + 18.2 * math.sin(ang)))
        c.line(x0, y0, x1, y1, og[3] if k % 2 else yl[5])

    # Inner deep-azure & cool marble compass dial (r=15.2)
    c.ellipse(cx, cy, 15.2, 15.2, bl[2])
    c.ellipse(cx, cy, 11.5, 11.5, wh[4])
    c.ellipse_ring(cx, cy, 11.5, 11.5, og[4], 96)

    # Secondary 4 intercardinal compass points (NE, SE, SW, NW — r=14.0)
    for k in range(4):
        ang = math.radians(45.0 + k * 90.0)
        tip = (cx + 14.0 * math.cos(ang), cy + 14.0 * math.sin(ang))
        left_b = (cx + 3.6 * math.cos(ang - 0.55), cy + 3.6 * math.sin(ang - 0.55))
        right_b = (cx + 3.6 * math.cos(ang + 0.55), cy + 3.6 * math.sin(ang + 0.55))
        c.poly([tip, left_b, (cx, cy)], yl[4])
        c.poly([tip, (cx, cy), right_b], og[3])

    # Primary 4 cardinal gilded brass compass points (N, E, S, W — r=19.2) with split-facet shading!
    for k in range(4):
        ang = math.radians(k * 90.0 - 90.0)
        tip = (cx + 19.2 * math.cos(ang), cy + 19.2 * math.sin(ang))
        left_b = (cx + 4.4 * math.cos(ang - 0.52), cy + 4.4 * math.sin(ang - 0.52))
        right_b = (cx + 4.4 * math.cos(ang + 0.52), cy + 4.4 * math.sin(ang + 0.52))
        c.poly([tip, left_b, (cx, cy)], yl[5])
        c.poly([tip, (cx, cy), right_b], og[4])

    # Central gilded ring & cyan sunstone pivot
    c.ellipse(cx, cy, 3.4, 3.4, og[3])
    c.ellipse(cx, cy, 2.4, 2.4, tl[4])
    c.rect(23, 23, 24, 24, tl[5])
    c.px(23, 23, wh[6])
    return c


# ---------------------------------------------------------------------------
# 7. si-w02-dec-shd (2x2 = 32x32, Class B, decal: true)
# Delicate sparkling cyan crystal dust and tiny shards scattered across stone.
# ---------------------------------------------------------------------------
def make_dec_shd() -> Canvas:
    c = Canvas(2, 2)  # 32x32 (transparent scatter of sparkling cyan crystal dust & shards!)
    wh = R["white"]
    tl = R["teal"]
    gl = R["glass"]

    # Soft dark-teal crystal dust clusters forming a graceful sweeping arc
    dust_beds = [
        (10, 19, 3.2, 1.8),
        (16, 15, 4.0, 2.2),
        (22, 12, 3.0, 1.8),
        (19, 22, 2.8, 1.6),
    ]
    for dx, dy, rx, ry in dust_beds:
        c.ellipse(dx, dy, rx, ry, tl[2])
        c.ellipse(dx - 0.4, dy - 0.3, max(1.0, rx - 1.0), max(0.8, ry - 0.6), tl[3])

    # Four tiny faceted cyan crystal prism shards with crisp white highlights & contact shadow
    shards = [
        [(8, 19), (11, 16), (12, 19)],
        [(15, 16), (17, 11), (19, 15), (17, 17)],
        [(21, 13), (24, 10), (25, 13)],
        [(18, 22), (21, 20), (22, 23)],
    ]
    for spts in shards:
        # 1px ground shadow under shard
        c.hline(int(spts[0][0]), int(spts[-1][0]), int(spts[-1][1]) + 1, tl[0])
        c.poly(spts, tl[4])
        c.line(int(spts[0][0]), int(spts[0][1]), int(spts[1][0]), int(spts[1][1]), wh[6])
        c.px(int(spts[1][0]), int(spts[1][1]) + 1, tl[5])

    # Fine sparkling crystal powder & starlight glints scattered around
    powder = [
        (6, 21, tl[4]), (7, 17, gl[6]), (13, 14, wh[6]), (14, 20, tl[5]),
        (16, 21, gl[6]), (20, 17, tl[5]), (24, 16, tl[4]), (26, 11, wh[6]),
        (12, 11, tl[4]), (23, 21, tl[5]), (10, 23, gl[5]), (16, 9, tl[5]),
    ]
    for px_d, py_d, pcol in powder:
        c.px(px_d, py_d, pcol)
    return c


# ---------------------------------------------------------------------------
# 8. si-w02-dec-pth (3x2 = 48x32, Class B, decal: true)
# Row of smooth floating white-marble stepping slabs bordered in gold.
# ---------------------------------------------------------------------------
def make_dec_pth() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    ink = R["ink"]

    # Three staggered smooth chamfered white-marble stepping slabs bordered in gold
    slabs = [
        (3, 8, 14, 23),
        (18, 6, 29, 21),
        (33, 9, 44, 24),
    ]
    for x0, y0, x1, y1 in slabs:
        # Subtle 1px bottom bevel so stepping slab reads crisply on clouds or grass
        c.chamfer_rect(x0, y0 + 1, x1, y1 + 1, 2, cw[1])
        c.chamfer_rect(x0, y0, x1, y1, 2, wh[5])
        c.hline(x0 + 2, x1 - 2, y0, wh[6])
        # Gold inlay frame inside each stepping slab
        c.frame(x0 + 2, y0 + 2, x1 - 2, y1 - 2, og[4])
        c.hline(x0 + 2, x1 - 3, y0 + 2, yl[5])
        c.vline(x0 + 2, y0 + 2, y1 - 3, yl[5])
        # Tiny luminous cyan wing-star rune dot in center of each slab
        mx = (x0 + x1) // 2
        my = (y0 + y1) // 2
        c.rect(mx, my, mx + 1, my + 1, tl[4])
        c.px(mx, my, tl[5])

    c.outline_silhouette(ink[2])
    return c


# ---------------------------------------------------------------------------
# 9. si-w02-dec-lvs (2x2 = 32x32, Class B, decal: true)
# Soft scatter of pale pink blossoms and golden leaves over sunlit marble.
# ---------------------------------------------------------------------------
def make_dec_lvs() -> Canvas:
    c = Canvas(2, 2)  # 32x32 (transparent scatter of pink blossoms & golden leaves!)
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    pk = R["pink"]

    # Four 4-petal pale-pink sanctuary blossoms
    blossoms = [(9, 10), (21, 8), (15, 19), (24, 21)]
    for bx, by in blossoms:
        c.px(bx, by + 2, cw[1])  # soft contact shadow
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            c.px(bx + dx, by + dy, pk[4])
        c.px(bx - 1, by - 1, pk[5])
        c.px(bx + 1, by - 1, wh[6])
        c.px(bx, by, yl[5])

    # Seven wind-drifted golden celestial leaves (2..3px angled leaf shapes)
    leaves = [
        (6, 17, 1), (13, 13, -1), (19, 14, 1), (26, 14, -1),
        (8, 23, 1), (18, 25, -1), (14, 6, 1),
    ]
    for lx, ly, tilt in leaves:
        c.px(lx, ly + 1, cw[2])
        c.px(lx, ly, og[4])
        c.px(lx + tilt, ly, yl[5])
        c.px(lx - tilt, ly + 1, og[3])

    # Single drifted pale-pink petals
    for px_p, py_p in ((11, 18), (22, 17), (12, 25), (25, 10), (6, 12)):
        c.px(px_p, py_p, pk[5])
        c.px(px_p + 1, py_p, pk[3])
    return c


# ---------------------------------------------------------------------------
# 10. si-w02-dec-sig (2x2 = 32x32, Class B, decal: true)
# Single radiant cyan celestial glyph etched cleanly into square white tile.
# ---------------------------------------------------------------------------
def make_dec_sig() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    ink = R["ink"]

    # Crisp square chamfered white-marble sanctuary floor tile (x=3..28, y=3..28)
    c.chamfer_rect(3, 3, 28, 28, 2, ink[2])
    c.chamfer_rect(4, 4, 27, 27, 2, wh[5])
    c.hline(6, 25, 4, wh[6])
    c.vline(4, 6, 25, wh[6])
    c.hline(6, 25, 27, cw[2])
    c.vline(27, 6, 25, cw[2])

    # Fine inlaid gold corner L-brackets framing the glyph
    for cx_c, dx in ((6, 1), (25, -1)):
        for cy_c, dy in ((6, 1), (25, -1)):
            c.hline(cx_c, cx_c + dx * 3, cy_c, yl[5] if dy > 0 else og[4])
            c.vline(cx_c, cy_c, cy_c + dy * 3, yl[5] if dx > 0 else og[4])

    # Etched channel shadow + radiant cyan celestial wing-star glyph in center (cx=15.5, cy=15.5)
    c.ellipse_ring(15.5, 15.5, 7.2, 7.2, cw[2], 64)
    c.ellipse_ring(15.5, 15.5, 6.2, 6.2, tl[4], 64)

    # Radiant cyan cross & diamond celestial glyph
    c.vline(15, 7, 24, tl[5])
    c.vline(16, 7, 24, tl[4])
    c.hline(7, 24, 15, tl[5])
    c.hline(7, 24, 16, tl[4])
    # Sweeping etched rune wing arcs on left & right
    c.line(10, 12, 13, 15, gl[6])
    c.line(10, 19, 13, 16, tl[4])
    c.line(21, 12, 18, 15, gl[6])
    c.line(21, 19, 18, 16, tl[4])
    # Bright white-cyan glyph heart
    c.rect(14, 14, 17, 17, tl[5])
    c.rect(15, 15, 16, 16, wh[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w02-dec-sun", 4, 4, "Class B (decal)", make_dec_sun),
    ("si-w02-dec-rng", 4, 4, "Class B (decal)", make_dec_rng),
    ("si-w02-dec-str", 3, 3, "Class B (decal)", make_dec_str),
    ("si-w02-dec-wng", 3, 2, "Class B (decal)", make_dec_wng),
    ("si-w02-dec-crk", 3, 2, "Class B (decal)", make_dec_crk),
    ("si-w02-dec-cmp", 3, 3, "Class B (decal)", make_dec_cmp),
    ("si-w02-dec-shd", 2, 2, "Class B (decal)", make_dec_shd),
    ("si-w02-dec-pth", 3, 2, "Class B (decal)", make_dec_pth),
    ("si-w02-dec-lvs", 2, 2, "Class B (decal)", make_dec_lvs),
    ("si-w02-dec-sig", 2, 2, "Class B (decal)", make_dec_sig),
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
    cell_w, cell_h = 340, 396
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 24, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI02 Celeste Sanctuary & Ruins - Batch si02_b10 Marble Mosaics, Magic Circles & Decals (4x QA | sky-island.json)",
        fill=(232, 242, 254, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 35, 52, 255),
            outline=(64, 86, 114, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 284
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 52, 72, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 64, 86, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 88, 116, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 88, 116, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 124, 156, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 64, 255), outline=(102, 132, 166, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 244, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 188, 214, 255))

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

    verify_against_catalog("si02_b10", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
