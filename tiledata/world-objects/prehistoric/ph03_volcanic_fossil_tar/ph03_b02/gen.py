#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH03 batch ph03_b02.

Slug: ph03_volcanic_fossil_tar / Batch: ph03_b02
Title: 용암 분기공·유황 온천·간헐천·열수 분출구 (10)
Palette: harness/object-gen-v2/palettes/prehistoric.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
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
            rgb: RGBA = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 80) -> None:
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
                xa = int(math.ceil(xs[j] - 0.5))
                xb = int(math.floor(xs[j + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if self.buf[y, x, 3] == 0:
                    dx = (x - cx) / max(rx, 0.1)
                    dy = (y - cy) / max(ry, 0.1)
                    if dx * dx + dy * dy <= 1.0:
                        self.px(x, y, col)

    def outline_mask(self, col: RGBA) -> None:
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 0:
                    has_nb = (
                        (x > 0 and snap[y, x - 1] > 0)
                        or (x + 1 < self.w and snap[y, x + 1] > 0)
                        or (y > 0 and snap[y - 1, x] > 0)
                        or (y + 1 < self.h and snap[y + 1, x] > 0)
                    )
                    if has_nb:
                        self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w03-lav-vnt (3x3 = 48x48, Class B)
# Craggy basalt cone crater brimming with molten orange-yellow magma.
# ---------------------------------------------------------------------------
def make_lav_vnt() -> Canvas:
    c = Canvas(3, 3)
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    red = R["red"]
    org = R["orange"]
    rft = R["rooftile"]
    crm = R["cream"]

    # Flared craggy basalt spatter-cone slopes (y=14..42)
    for y in range(15, 43):
        t = (y - 15) / 27.0
        rx = 11.5 + 8.5 * (t ** 0.9) + 0.6 * math.sin(y * 0.8)
        x0 = int(round(24 - rx))
        x1 = int(round(24 + rx))
        for x in range(x0, x1 + 1):
            rel = (x - 24) / max(1.0, rx)
            ridge = 0.22 * math.sin((x - 24) * 0.95 + y * 0.15)
            v = rel + ridge
            if v < -0.4:
                col = stn[3]
            elif v < 0.1:
                col = asp[2]
            elif v < 0.5:
                col = kur[2]
            else:
                col = kur[1]
            c.px(x, y, col)

    # 3/4 Jagged volcanic crater rim crown (y=11..22)
    c.ellipse(24.0, 16.5, 12.8, 5.8, stn[3])
    c.ellipse(24.0, 16.8, 10.6, 4.6, kur[1])  # inner north crater wall

    c.outline_mask(kur[0])
    c.shadow_ellipse(24.5, 41.5, 20.5, 4.5, kur[0])

    # Molten magma pool brimming inside crater + lava overflow tongue + embers (AFTER outline!)
    c.ellipse(24.0, 17.8, 9.6, 3.8, red[2])
    c.ellipse(24.0, 18.0, 8.2, 3.0, red[4])
    c.ellipse(23.8, 18.0, 6.2, 2.2, org[4])
    c.ellipse(23.5, 18.0, 3.8, 1.4, rft[6])
    c.px(23, 18, crm[6])
    c.px(25, 17, crm[6])

    # Molten overflow stream spilling through front rim notch (x=22..26, y=21..37)
    c.poly([(22, 20), (26, 20), (27, 36), (24, 39), (21, 35)], red[2])
    c.poly([(23, 20), (25, 20), (25, 35), (24, 37), (23, 34)], org[4])
    c.vline(24, 20, 33, rft[6])

    # Glowing rising sparks & magma heat glints on rim
    for sx, sy, col in [
        (18, 9, org[4]), (22, 6, rft[6]), (27, 8, org[5]), (30, 11, red[4]),
        (24, 11, org[5]), (15, 15, red[3]), (33, 16, red[3]),
    ]:
        c.px(sx, sy, col)

    return c


# ---------------------------------------------------------------------------
# 2. ph-w03-lav-gey (3x4 = 48x64, Class A)
# Pale mineral-encrusted geyser cone erupting a bright plume of white-cyan steam.
# ---------------------------------------------------------------------------
def make_lav_gey() -> Canvas:
    c = Canvas(3, 4)
    crm = R["cream"]
    kin = R["kinari"]
    cha = R["cha"]
    stn = R["stone"]
    kur = R["kuro"]
    tel = R["teal"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    whi = R["white"]

    # Terraced mineral silica sinter geyser cone base (y=36..58)
    sinter_tiers = [
        (54, 19.5, 4.8, kin[2], crm[4]),
        (50, 16.5, 4.2, cha[5], crm[5]),
        (46, 13.8, 3.8, kin[3], crm[5]),
        (42, 11.2, 3.4, cha[6], crm[6]),
        (38, 9.0, 2.8, kin[4], whi[5]),
    ]
    for cy, rx, ry, c_shd, c_lit in sinter_tiers:
        c.ellipse(24.0, cy + 1.5, rx, ry, stn[1])
        c.ellipse(24.0, cy, rx, ry, c_shd)
        c.ellipse(23.2, cy - 0.5, rx * 0.85, ry * 0.8, c_lit)

    # 3/4 Boiling cyan geyser vent basin at top of sinter cone (y=35..40)
    c.ellipse(24.0, 37.5, 6.8, 2.3, stn[2])
    c.ellipse(24.0, 37.8, 5.5, 1.8, tel[3])

    c.outline_mask(stn[0])
    c.shadow_ellipse(25.0, 58.0, 20.0, 4.5, kur[0])

    # Erupting column of boiling cyan water & billowing white steam clouds (AFTER rock outline!)
    # Lower boiling water jet core (y=16..38)
    c.poly([(20, 38), (28, 38), (30, 18), (18, 18)], gls[4])
    c.poly([(21, 38), (27, 38), (28, 16), (20, 16)], tel[5])
    c.poly([(22, 38), (26, 38), (26, 15), (22, 15)], whi[6])

    # Multi-lobed billowing steam clouds expanding upward (y=3..28)
    puffs = [
        (24, 24, 8.5, 5.5),
        (17, 19, 6.5, 4.8),
        (31, 20, 6.5, 4.8),
        (24, 14, 9.5, 6.2),
        (16, 11, 6.2, 4.5),
        (32, 12, 6.2, 4.5),
        (23, 7, 7.5, 4.8),
    ]
    for px, py, prx, pry in puffs:
        c.ellipse(px + 0.6, py + 0.8, prx, pry, gls[4])
        c.ellipse(px, py, prx - 0.5, pry - 0.4, cwh[4])
        c.ellipse(px - 0.8, py - 0.7, prx * 0.75, pry * 0.72, whi[5])
        c.ellipse(px - 1.3, py - 1.1, prx * 0.45, pry * 0.45, whi[6])

    # Splashing cyan-white hot water droplets around jet
    for dx, dy, col in [(13, 28, gls[6]), (35, 27, gls[6]), (15, 33, whi[6]), (33, 32, tel[5]), (11, 16, whi[5]), (37, 17, cwh[5])]:
        c.px(dx, dy, col)

    return c


# ---------------------------------------------------------------------------
# 3. ph-w03-lav-sul (3x2 = 48x32, Class B)
# Steaming rocky fissure ringed with bright yellow crystalline sulfur deposits.
# ---------------------------------------------------------------------------
def make_lav_sul() -> Canvas:
    c = Canvas(3, 2)
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    yel = R["yellow"]
    rft = R["rooftile"]
    org = R["orange"]
    crm = R["cream"]

    # Fractured volcanic basalt mound (x=4..43, y=9..27)
    c.ellipse(24.0, 20.0, 19.5, 7.5, kur[1])
    c.ellipse(23.5, 18.5, 17.5, 6.5, asp[2])
    c.ellipse(23.0, 17.0, 14.5, 5.2, stn[2])

    # Deep steaming fumarole fissure splitting the 3/4 mound top
    c.poly([(11, 18), (19, 15), (29, 16), (37, 18), (32, 21), (22, 21), (14, 20)], kur[0])

    # Jagged clusters of bright yellow crystalline sulfur ringing the fissure lips
    crystals = [
        (13, 16, 3), (17, 14, 4), (22, 14, 4), (27, 14, 4), (32, 15, 3), (36, 17, 3),
        (15, 21, 3), (20, 22, 4), (26, 22, 4), (31, 21, 3),
    ]
    for cx, cy, h in crystals:
        c.poly([(cx - 2, cy + 1), (cx, cy - h), (cx + 2, cy + 1)], org[4])
        c.poly([(cx - 2, cy + 1), (cx, cy - h), (cx, cy + 1)], rft[6])
        c.px(cx - 1, cy - h + 1, crm[6])
        c.px(cx, cy, yel[4])

    c.outline_mask(kur[0])
    c.shadow_ellipse(24.5, 25.5, 20.0, 4.5, kur[0])

    # Wispy yellow-white sulfur vapor plumes drifting up from fissure (AFTER outline!)
    vapors = [(19, 16), (24, 17), (29, 17)]
    for vx, vy in vapors:
        c.px(vx, vy, org[4])
        for step in range(1, 11):
            sx = vx + int(round(1.3 * math.sin(step * 0.8 + vx)))
            sy = vy - step
            if sy >= 2:
                c.px(sx, sy, crm[5] if step > 5 else rft[6])
                if step % 3 == 0:
                    c.px(sx + 1, sy, yel[4])

    return c


# ---------------------------------------------------------------------------
# 4. ph-w03-lav-spa (4x3 = 64x48, Class B)
# Steaming terraced mineral hot spring glowing vibrant cyan-teal with ochre rim.
# ---------------------------------------------------------------------------
def make_lav_spa() -> Canvas:
    c = Canvas(4, 3)
    kur = R["kuro"]
    stn = R["stone"]
    cha = R["cha"]
    org = R["orange"]
    rft = R["rooftile"]
    yel = R["yellow"]
    tel = R["teal"]
    gls = R["glass"]
    fol = R["foliage"]
    whi = R["white"]
    cwh = R["coolwhite"]

    # Outer volcanic rock & sinter terrace rim (x=4..59, y=10..42)
    c.ellipse(32.0, 28.0, 27.5, 13.5, stn[1])
    c.ellipse(31.5, 26.5, 26.0, 12.5, cha[3])
    # Golden-ochre thermophilic mineral mat framing the 3/4 spring basin
    c.ellipse(31.5, 25.5, 23.8, 11.0, org[3])
    c.ellipse(31.5, 25.2, 22.2, 10.0, rft[5])
    c.ellipse(31.5, 25.0, 20.5, 9.0, yel[4])

    # 3/4 North inner mineral sinter shelf drop-off
    c.ellipse(31.5, 25.2, 19.2, 8.2, cha[4])

    # Vibrant glowing turquoise-cyan geothermal hot spring water
    c.ellipse(31.5, 26.2, 18.6, 7.5, fol[4])
    c.ellipse(31.5, 26.5, 16.5, 6.6, tel[3])
    c.ellipse(31.5, 26.8, 13.5, 5.3, tel[4])
    c.ellipse(31.5, 27.0, 9.5, 3.6, gls[5])
    c.ellipse(31.5, 27.0, 5.5, 2.0, gls[6])

    # Crisp horizontal water ripples & mineral boulders at corners
    c.hline(23, 39, 25, whi[5])
    c.hline(26, 36, 29, gls[6])
    for bx, by, rx, ry in [(10, 21, 4.5, 3.2), (53, 22, 4.2, 3.0), (14, 36, 4.0, 2.6)]:
        c.ellipse(bx, by, rx, ry, stn[2])
        c.ellipse(bx - 0.6, by - 0.6, rx * 0.7, ry * 0.65, stn[4])

    c.outline_mask(kur[0])
    c.shadow_ellipse(32.5, 39.5, 27.5, 5.5, kur[0])

    # Delicate rising geothermal steam wisps above the cyan pool (AFTER outline!)
    for sx_base, top_y in [(22, 5), (31, 3), (41, 6)]:
        for y in range(top_y, 24):
            wx = sx_base + int(round(1.6 * math.sin((y - top_y) * 0.55 + sx_base)))
            if (y + sx_base) % 2 == 0:
                c.px(wx, y, whi[6] if y < 14 else gls[6])
                c.px(wx + 1, y, cwh[4])

    return c


# ---------------------------------------------------------------------------
# 5. ph-w03-lav-mud (3x2 = 48x32, Class B)
# Grey volcanic mudpot bubbling with concentric rings and faint steam wisps.
# ---------------------------------------------------------------------------
def make_lav_mud() -> Canvas:
    c = Canvas(3, 2)
    kur = R["kuro"]
    stn = R["stone"]
    con = R["concrete"]
    ibu = R["ibushi"]
    whi = R["white"]

    # Raised baked-clay volcanic mud crater rim (x=4..43, y=7..28)
    c.ellipse(24.0, 18.5, 19.5, 9.2, stn[1])
    c.ellipse(23.5, 17.2, 17.8, 8.0, ibu[3])
    c.ellipse(23.0, 16.2, 15.8, 6.8, ibu[5])

    # 3/4 North inner mud crater shadow wall
    c.ellipse(24.0, 16.8, 13.8, 5.8, stn[1])

    # Simmering viscous grey volcanic mud pool
    c.ellipse(24.0, 17.8, 13.0, 5.0, ibu[2])
    c.ellipse(24.0, 18.0, 11.2, 4.2, ibu[3])

    # Concentric mud-pot bubble rings + glossy swelling mud blisters
    c.ellipse_ring(19.5, 18.0, 4.5, 1.8, ibu[5], steps=40)
    c.ellipse(19.5, 17.6, 2.3, 1.3, ibu[4])
    c.px(19, 17, ibu[6])

    c.ellipse_ring(29.0, 18.2, 3.8, 1.5, con[4], steps=36)
    c.ellipse(29.0, 17.8, 1.8, 1.1, ibu[5])
    c.px(28, 17, whi[5])

    # Spattered grey mud droplets around rim
    for mx, my in [(9, 14), (38, 14), (13, 24), (35, 24)]:
        c.px(mx, my, ibu[5])
        c.px(mx + 1, my, stn[2])

    c.outline_mask(kur[0])
    c.shadow_ellipse(24.5, 25.5, 19.8, 4.8, kur[0])

    # Faint steam wisps drifting above mud blisters (AFTER outline)
    for sx, sy in [(19, 13), (20, 10), (19, 7), (29, 14), (30, 11), (29, 8)]:
        c.px(sx, sy, ibu[6])

    return c


# ---------------------------------------------------------------------------
# 6. ph-w03-lav-fis (4x2 = 64x32, Class B, decal=True)
# Jagged glowing magma crack splitting dark volcanic basalt ground.
# ---------------------------------------------------------------------------
def make_lav_fis() -> Canvas:
    c = Canvas(4, 2)
    kur = R["kuro"]
    asp = R["asphalt"]
    red = R["red"]
    org = R["orange"]
    rft = R["rooftile"]
    whi = R["white"]

    # Flat jagged scorched basalt ground fracture apron (decal: true)
    spine = [
        (5, 18), (13, 14), (21, 17), (30, 13), (39, 18), (48, 14), (58, 17),
    ]
    branch1 = [(21, 17), (26, 24), (32, 26)]
    branch2 = [(39, 18), (44, 8), (50, 7)]

    # Draw outer scorched basalt apron first
    for chain, rad in [(spine, 5), (branch1, 3), (branch2, 3)]:
        for i in range(len(chain) - 1):
            x0, y0 = chain[i]
            x1, y1 = chain[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                cx = x0 + (x1 - x0) * s / steps
                cy = y0 + (y1 - y0) * s / steps
                c.ellipse(cx, cy, rad + 1.5, rad * 0.75 + 1.0, kur[1])
                c.ellipse(cx, cy - 0.3, rad, rad * 0.65, asp[2])

    # Carve 3/4 dark north basalt thickness wall + molten magma channel inside
    for chain, rad in [(spine, 2.8), (branch1, 1.6), (branch2, 1.6)]:
        for i in range(len(chain) - 1):
            x0, y0 = chain[i]
            x1, y1 = chain[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                cx = x0 + (x1 - x0) * s / steps
                cy = y0 + (y1 - y0) * s / steps
                c.ellipse(cx, cy - 1.0, rad, rad * 0.6, kur[0])
                c.ellipse(cx, cy + 0.5, rad * 0.9, rad * 0.55, red[3])
                c.ellipse(cx, cy + 0.7, rad * 0.6, rad * 0.38, org[4])

    # White-hot & bright yellow magma core thread + glowing surface ember sparks
    for i in range(len(spine) - 1):
        x0, y0 = spine[i]
        x1, y1 = spine[i + 1]
        c.line(x0, y0 + 1, x1, y1 + 1, rft[6])
    for hx, hy in [(14, 15), (21, 18), (30, 14), (39, 19), (48, 15)]:
        c.px(hx, hy, whi[6])
    for ex, ey, col in [(17, 9, org[4]), (34, 8, red[4]), (23, 26, org[5]), (53, 22, red[4])]:
        c.px(ex, ey, col)

    return c


# ---------------------------------------------------------------------------
# 7. ph-w03-lav-ter (4x3 = 64x48, Class B)
# Cream-and-ochre travertine sinter terraces holding shallow steaming teal pools.
# ---------------------------------------------------------------------------
def make_lav_ter() -> Canvas:
    c = Canvas(4, 3)
    crm = R["cream"]
    kin = R["kinari"]
    cha = R["cha"]
    yel = R["yellow"]
    tel = R["teal"]
    gls = R["glass"]
    whi = R["white"]
    stn = R["stone"]
    kur = R["kuro"]

    def sinter_basin(cx: float, cy: float, rx: float, ry: float, drop_h: int) -> None:
        # Vertical fluted travertine curtain riser front wall
        for h in range(drop_h, 0, -1):
            c.ellipse(cx, cy + h, rx, ry, cha[4] if h > drop_h // 2 else crm[3])
        # Vertical sinter drip flutes across the front riser
        for fx in range(int(cx - rx + 2), int(cx + rx - 1), 3):
            y_rim = int(round(cy + ry * math.sqrt(max(0.0, 1.0 - ((fx - cx) / rx) ** 2))))
            c.vline(fx, y_rim, y_rim + drop_h - 1, crm[5] if fx < cx else cha[5])
            c.vline(fx + 1, y_rim + 1, y_rim + drop_h - 1, kin[2])
        # 3/4 Cream-and-ochre travertine rim top plane
        c.ellipse(cx, cy, rx, ry, crm[5])
        c.ellipse(cx, cy + 0.3, rx - 1.5, ry - 0.9, yel[4])
        # Shallow glowing cyan-teal geothermal pool inside basin
        c.ellipse(cx, cy + 0.6, rx - 2.6, ry - 1.5, tel[3])
        c.ellipse(cx - 0.5, cy + 0.8, (rx - 2.6) * 0.72, (ry - 1.5) * 0.7, gls[5])
        c.hline(int(cx - rx * 0.4), int(cx + rx * 0.3), int(cy + 1), whi[5])

    # Back-to-front cascading scalloped travertine pools
    sinter_basin(21.0, 32.0, 14.5, 5.5, 6)
    sinter_basin(42.5, 31.5, 14.0, 5.5, 6)
    sinter_basin(32.0, 35.5, 13.0, 5.0, 5)
    sinter_basin(19.5, 22.0, 13.0, 5.0, 6)
    sinter_basin(43.0, 22.5, 12.5, 4.8, 6)
    sinter_basin(31.0, 13.5, 15.5, 5.8, 7)

    c.outline_mask(stn[0])
    c.shadow_ellipse(32.5, 41.5, 27.5, 5.0, kur[0])

    # Delicate geothermal steam curls rising from upper & lower pools (AFTER outline)
    for sx, sy in [(27, 9), (28, 6), (27, 4), (43, 18), (44, 15), (21, 28), (20, 25)]:
        c.px(sx, sy, whi[6])
        c.px(sx + 1, sy, gls[6])

    return c


# ---------------------------------------------------------------------------
# 8. ph-w03-lav-cnd (2x2 = 32x32, Class B)
# Cracked teardrop volcanic bomb boulder still glowing red-orange in its seams.
# ---------------------------------------------------------------------------
def make_lav_cnd() -> Canvas:
    c = Canvas(2, 2)
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    brk = R["brick"]
    red = R["red"]
    org = R["orange"]
    rft = R["rooftile"]

    # Scorched ash impact crater rim on ground
    c.ellipse(16.0, 22.5, 12.5, 5.5, kur[1])
    c.ellipse(15.5, 21.8, 10.5, 4.5, asp[1])

    # Aerodynamic 3/4 teardrop volcanic bomb boulder (blunt head front-left, tapered tail top-right)
    c.poly([(6, 17), (10, 10), (19, 7), (26, 9), (25, 17), (19, 24), (9, 24)], kur[2])
    # 3/4 Top breadcrust basalt shell plane
    c.poly([(8, 15), (11, 10), (19, 8), (24, 10), (21, 15), (12, 16)], asp[3])
    c.poly([(10, 13), (13, 10), (19, 9), (21, 12), (14, 14)], stn[3])

    c.outline_mask(kur[0])
    c.shadow_ellipse(16.5, 24.5, 12.5, 4.5, kur[0])

    # Incandescent breadcrust cooling cracks glowing red-orange-yellow (AFTER outline!)
    seams = [
        [(9, 17), (15, 15), (22, 11)],
        [(15, 15), (16, 22)],
        [(13, 11), (18, 15), (22, 18)],
    ]
    for chain in seams:
        for i in range(len(chain) - 1):
            x0, y0 = chain[i]
            x1, y1 = chain[i + 1]
            c.line(x0, y0 + 1, x1, y1 + 1, brk[2])
            c.line(x0, y0, x1, y1, org[4])
    for hx, hy in [(15, 15), (18, 15), (16, 18)]:
        c.px(hx, hy, rft[6])
    # Tiny rising sparks
    c.px(13, 6, org[5])
    c.px(21, 5, red[4])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w03-lav-chm (2x3 = 32x48, Class A)
# Tall hollow dark fumarole chimney venting yellowish volcanic haze.
# ---------------------------------------------------------------------------
def make_lav_chm() -> Canvas:
    c = Canvas(2, 3)
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    yel = R["yellow"]
    rft = R["rooftile"]
    stw = R["straw"]
    crm = R["cream"]

    # Tall tapered hollow basalt fumarole stack (y=16..43)
    for y in range(17, 44):
        t = (y - 17) / 26.0
        rx = 5.2 + 6.5 * (t ** 1.1) + 0.5 * math.sin(y * 0.9)
        x0 = int(round(16 - rx))
        x1 = int(round(16 + rx))
        for x in range(x0, x1 + 1):
            rel = (x - 16) / max(1.0, rx)
            crag = 0.2 * math.sin(x * 1.3 + y * 0.4)
            v = rel + crag
            if v < -0.38:
                col = stn[3]
            elif v < 0.12:
                col = asp[2]
            else:
                col = kur[1]
            c.px(x, y, col)

    # 3/4 Sulfur-crusted open chimney throat at top (y=15..20)
    c.ellipse(16.0, 17.5, 5.8, 2.5, yel[4])
    c.ellipse(15.6, 17.2, 5.0, 2.0, rft[6])
    c.ellipse(16.0, 17.8, 3.6, 1.3, kur[0])
    # Sulfur drip streaks down upper chimney lip
    c.vline(13, 19, 23, yel[4])
    c.vline(18, 19, 25, yel[3])

    c.outline_mask(kur[0])
    c.shadow_ellipse(16.8, 43.5, 12.5, 3.5, kur[0])

    # Billowing yellowish volcanic fumarole haze drifting skyward (AFTER rock outline!)
    haze_puffs = [
        (16, 13, 3.8, 2.6, yel[3], rft[6]),
        (18, 9, 4.8, 3.2, stw[3], yel[4]),
        (15, 5, 4.2, 2.8, stw[4], crm[5]),
    ]
    for px, py, rx, ry, c_lo, c_hi in haze_puffs:
        c.ellipse(px, py, rx, ry, c_lo)
        c.ellipse(px - 0.7, py - 0.5, rx * 0.68, ry * 0.65, c_hi)

    return c


# ---------------------------------------------------------------------------
# 10. ph-w03-lav-ash (3x2 = 48x32, Class B)
# Wind-rippled drift of fine charcoal volcanic ash embedded with pale charred twigs.
# ---------------------------------------------------------------------------
def make_lav_ash() -> Canvas:
    c = Canvas(3, 2)
    kur = R["kuro"]
    asp = R["asphalt"]
    pav = R["pavement"]
    stn = R["stone"]
    crm = R["cream"]
    dkw = R["darkwood"]
    red = R["red"]

    # Sculpted 3/4 crescent volcanic ash drift dune (x=4..43, y=8..27)
    for y in range(8, 27):
        for x in range(4, 44):
            dx = (x - 24.0) / 19.5
            dy = (y - 18.5) / 9.2
            r = math.sqrt(dx * dx + dy * dy)
            if r <= 1.0:
                crest_y = 15.5 + 2.5 * math.sin((x - 10) * 0.14)
                if y < crest_y:
                    # Sunlit windward 3/4 upper ash slope with fine diagonal wind ripples
                    ripple = ((x + y * 2) % 5 == 0)
                    col = pav[3] if not ripple else stn[3]
                    if r > 0.8:
                        col = asp[2]
                elif abs(y - crest_y) <= 1.0:
                    col = stn[4]  # sharp wind-blown dune crest line
                else:
                    # Shaded leeward slip-face front slope
                    col = asp[1] if (x + y) % 4 != 0 else kur[2]
                c.px(x, y, col)

    # Half-buried pale ash-bleached & charred prehistoric twigs protruding from the drift
    c.line(13, 20, 8, 12, dkw[1])
    c.line(13, 19, 8, 11, crm[4])
    c.line(10, 14, 13, 10, crm[5])  # forked bleached branch
    c.line(31, 21, 38, 14, dkw[1])
    c.line(31, 20, 38, 13, stn[5])

    # Small pale pumice pebbles resting at base of ash drift
    for px, py in [(18, 24), (27, 25), (35, 23)]:
        c.px(px, py, stn[5])
        c.px(px + 1, py, kur[1])

    c.outline_mask(kur[0])
    c.shadow_ellipse(24.5, 25.5, 20.0, 4.2, kur[0])
    # Single faint dying red coal tip on charred branch AFTER outline
    c.px(38, 13, red[4])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w03-lav-vnt", 3, 3, "Class B", make_lav_vnt),
    ("ph-w03-lav-gey", 3, 4, "Class A", make_lav_gey),
    ("ph-w03-lav-sul", 3, 2, "Class B", make_lav_sul),
    ("ph-w03-lav-spa", 4, 3, "Class B", make_lav_spa),
    ("ph-w03-lav-mud", 3, 2, "Class B", make_lav_mud),
    ("ph-w03-lav-fis", 4, 2, "Class B (decal)", make_lav_fis),
    ("ph-w03-lav-ter", 4, 3, "Class B", make_lav_ter),
    ("ph-w03-lav-cnd", 2, 2, "Class B", make_lav_cnd),
    ("ph-w03-lav-chm", 2, 3, "Class A", make_lav_chm),
    ("ph-w03-lav-ash", 3, 2, "Class B", make_lav_ash),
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
            raise ValueError(f"{name}: pure #000000 pixel!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly separated 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 344, 368
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 20, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH03 Volcanic, Fossil & Tar - Batch ph03_b02 Magma Vents, Geysers & Sulfur Hot Springs (4x QA | prehistoric.json)",
        fill=(238, 236, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 30, 38, 255), outline=(70, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.Resampling.NEAREST)

        stage_area_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (stage_area_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 44, 56, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(56, 54, 68, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(76, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(76, 72, 92, 255))

        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(list(box4), outline=(98, 94, 118, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        footer_top = y0 + 12 + stage_area_h + 10
        ix = x0 + cell_w - sw - 16
        iy = footer_top + max(0, (68 - sh) // 2)
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap = not (box1[2] < box4[0] or box1[0] > box4[2] or box1[3] < box4[1] or box1[1] > box4[3])
        if overlap:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x sprite box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(42, 40, 52, 255), outline=(102, 96, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w03-", "")
        draw.text((x0 + 14, footer_top + 12), f"{idx + 1}. {short_id}", fill=(242, 240, 248, 255))
        draw.text((x0 + 14, footer_top + 30), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(174, 168, 194, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
