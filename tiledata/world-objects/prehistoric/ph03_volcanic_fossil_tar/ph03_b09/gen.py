#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH03 batch ph03_b09.

Slug: ph03_volcanic_fossil_tar / Batch: ph03_b09
Title: 적토 협곡 기암·풍화 바위 아치·선인장·건조 관목 (10)
Palette: harness/object-gen-v2/palettes/prehistoric.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (respecting decal=True)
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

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

    def disk(self, cx: float, cy: float, r: float, col: RGBA) -> None:
        x_min = max(0, int(math.floor(cx - r - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + r + 1)))
        y_min = max(0, int(math.floor(cy - r - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + r + 1)))
        rr = r * r
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= rr:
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
            yc = y + 0.01
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[j]))
                xb = int(math.floor(xs[j + 1]))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def poly_outline(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        for i in range(len(pts)):
            p0 = pts[i]
            p1 = pts[(i + 1) % len(pts)]
            self.line(p0[0], p0[1], p1[0], p1[1], col)

    def shadow_under(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
                    self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w03-cyn-hod (3x4 = 48x64, Class A)
# Wind-carved red-ochre canyon hoodoo pillar topped by a wide flat sandstone caprock.
# ---------------------------------------------------------------------------
def make_cyn_hod() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    aka = R["aka"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    asp = R["asphalt"]

    # Stepped Red-Sandstone Talus & Apron Base (x=6..41, y=50..60)
    c.ellipse(24.0, 56.5, 17.5, 4.2, aka[0])
    c.ellipse(23.5, 55.5, 16.0, 3.5, aka[3])
    c.ellipse(23.5, 54.0, 13.5, 2.8, cha[5])

    # Wind-carved Striped Red-Ochre Hoodoo Column (pinched neck under caprock + bulbous horizontal ribs)
    for y in range(17, 55):
        if y < 25:
            # Pinched wind-abraded mudstone neck
            rad = 6.2 + 0.35 * abs(y - 21)
        elif y < 38:
            # Middle bulbous sandstone bulge
            rad = 8.5 + 2.2 * math.sin((y - 25) / 13.0 * math.pi)
        else:
            # Flaring lower pedestal skirt
            rad = 9.0 + (y - 38) * 0.38
        rad += 0.45 * math.sin(y * 1.1)
        x0 = int(round(23.5 - rad - 1))
        x1 = int(round(23.5 + rad + 1))
        c.hline(x0, x1, y, aka[0])

    # Horizontal sedimentary strata bands across hoodoo shaft
    for y in range(17, 55):
        if y < 25:
            rad = 6.0 + 0.35 * abs(y - 21)
        elif y < 38:
            rad = 8.3 + 2.2 * math.sin((y - 25) / 13.0 * math.pi)
        else:
            rad = 8.8 + (y - 38) * 0.38
        rad += 0.45 * math.sin(y * 1.1)
        x0 = int(round(23.5 - rad))
        x1 = int(round(23.5 + rad))
        band = (y // 3) % 4
        for x in range(x0, x1 + 1):
            rel = (x - 23.5) / max(rad, 1.0)
            if y <= 20:
                # Deep cast shadow directly beneath wide overhanging caprock!
                col = aka[1] if rel < 0 else mpl[0]
            elif band == 0:
                col = red[4] if rel < -0.25 else red[3] if rel < 0.3 else mpl[2]
            elif band == 1:
                col = cha[6] if rel < -0.25 else cha[5] if rel < 0.3 else cha[3]
            elif band == 2:
                col = aka[6] if rel < -0.25 else aka[4] if rel < 0.3 else aka[2]
            else:
                col = red[3] if rel < -0.25 else aka[3] if rel < 0.3 else mpl[1]
            c.px(x, y, col)

    # Wide Flat Overhanging Hard-Sandstone Caprock (x=6..41, y=3..18)
    cap_bot = [
        (11, 4), (26, 3), (38, 5), (42, 10),
        (40, 16), (33, 18), (14, 18), (7, 16), (6, 10),
    ]
    cap_top = [
        (11, 4), (26, 3), (38, 5), (41, 9),
        (35, 11), (13, 11), (7, 9),
    ]
    c.poly(cap_bot, aka[3])
    c.hline(8, 39, 13, red[3])
    c.hline(9, 38, 15, aka[2])
    c.poly([(33, 10), (41, 10), (40, 16), (33, 17)], aka[2])  # shaded right caprock face
    c.poly(cap_top, aka[6])
    c.poly([(12, 4), (26, 4), (31, 8), (26, 10), (12, 10), (8, 8)], cha[7])
    c.hline(12, 35, 11, aka[7])  # crisp 1px front caprock lip
    c.poly_outline(cap_bot, aka[0])

    # Loose red sandstone cobbles around base
    for rx, ry in [(10, 57), (17, 59), (32, 58), (38, 56)]:
        c.rect(rx, ry, rx + 2, ry + 1, aka[5])
        c.px(rx, ry, aka[7])

    c.shadow_under(24.5, 58.5, 18.5, 3.8, asp[0])
    return c


# ---------------------------------------------------------------------------
# 2. ph-w03-cyn-arc (4x3 = 64x48, Class A)
# Striated terracotta-ochre natural sandstone arch bridging red gravel.
# ---------------------------------------------------------------------------
def make_cyn_arc() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    aka = R["aka"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    mid = R["midori"]
    asp = R["asphalt"]

    # Red gravel pads beneath left & right arch piers (keeping central archway open!)
    c.ellipse(13.0, 41.5, 10.5, 3.8, aka[1])
    c.ellipse(13.0, 40.8, 8.8, 2.8, aka[3])
    c.ellipse(50.5, 41.5, 10.5, 3.8, aka[1])
    c.ellipse(50.5, 40.8, 8.8, 2.8, aka[3])

    # Outer & Inner Arch Polygon Path (x=4..59, y=4..42, open central span x=20..43, y=19..42)
    arch_poly = [
        (10, 8), (22, 4), (41, 4), (53, 8), (59, 16),
        (59, 39), (54, 42), (44, 42), (43, 27), (39, 20),
        (32, 18), (24, 20), (20, 27), (19, 42), (9, 42),
        (4, 39), (4, 16),
    ]
    c.poly(arch_poly, aka[3])

    # Horizontal Sedimentary Terracotta-Ochre Strata across entire arch elevation
    for y in range(11, 42):
        band = (y // 3) % 4
        col_l = cha[6] if band == 0 else aka[5] if band == 1 else red[3] if band == 2 else aka[4]
        col_r = cha[4] if band == 0 else aka[3] if band == 1 else mpl[2] if band == 2 else aka[2]
        for x in range(5, 59):
            if c.buf[y, x, 3] == 255:
                c.px(x, y, col_l if x < 34 else col_r)

    # 3/4 Sunlit Sandstone Bridge Deck Top Plane (y=4..12)
    top_deck = [
        (10, 8), (22, 4), (41, 4), (53, 8),
        (56, 12), (42, 11), (21, 11), (7, 12),
    ]
    c.poly(top_deck, aka[6])
    c.poly([(13, 8), (23, 5), (39, 5), (45, 9), (21, 10)], cha[7])
    c.hline(19, 44, 11, aka[7])  # crisp 1px front bridge deck lip

    # Deeply Shaded Underside Arch Soffit Thickness (3/4 inner vault ceiling!)
    soffit = [(20, 29), (23, 21), (32, 18), (40, 21), (43, 29), (41, 23), (32, 20), (22, 23)]
    c.poly(soffit, mpl[1])
    c.poly_outline(arch_poly, aka[0])

    # Tiny desert scrub tufts at pier bases
    for sx, sy in [(8, 41), (18, 42), (45, 42), (55, 40)]:
        c.px(sx, sy, mid[3])
        c.px(sx - 1, sy - 1, mid[5])

    c.shadow_under(13.5, 43.0, 11.0, 3.0, asp[0])
    c.shadow_under(51.0, 43.0, 11.0, 3.0, asp[0])
    return c


# ---------------------------------------------------------------------------
# 3. ph-w03-cyn-mes (4x2 = 64x32, Class B)
# Stepped horizontal strata of sun-baked crimson and ochre canyon sandstone.
# ---------------------------------------------------------------------------
def make_cyn_mes() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    aka = R["aka"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    asp = R["asphalt"]

    # Lower Broad Canyon Sandstone Terrace (x=3..60, y=10..28)
    low_bot = [
        (8, 11), (54, 11), (60, 15), (59, 25),
        (52, 28), (11, 28), (4, 25), (3, 15),
    ]
    low_top = [
        (8, 11), (54, 11), (59, 15), (56, 19),
        (7, 19), (4, 15),
    ]
    c.poly(low_bot, aka[2])
    # Horizontal crimson & ochre strata bands on lower cliff face (y=19..27)
    c.hline(5, 57, 20, red[3])
    c.hline(5, 57, 21, cha[5])
    c.hline(5, 57, 23, aka[4])
    c.hline(6, 56, 25, mpl[2])
    c.hline(8, 54, 27, aka[1])
    for vx in (17, 33, 47):
        c.vline(vx, 19, 27, aka[0])
    c.poly(low_top, aka[5])
    c.hline(7, 55, 19, aka[7])
    c.poly_outline(low_bot, aka[0])

    # Upper Stepped Sun-Baked Ochre Bench on Left-Center (x=9..45, y=3..17)
    up_bot = [(13, 4), (40, 4), (45, 8), (44, 15), (39, 17), (12, 17), (9, 14), (9, 8)]
    up_top = [(13, 4), (40, 4), (44, 8), (41, 11), (12, 11), (10, 8)]
    c.poly(up_bot, red[2])
    c.hline(10, 43, 13, cha[5])
    c.hline(10, 43, 15, aka[3])
    c.poly(up_top, cha[6])
    c.poly([(14, 5), (36, 5), (37, 9), (13, 9)], cha[7])
    c.hline(12, 41, 11, aka[7])
    c.poly_outline(up_bot, aka[0])

    c.shadow_under(32.0, 27.8, 28.5, 3.0, asp[0])
    return c


# ---------------------------------------------------------------------------
# 4. ph-w03-cyn-shb (2x2 = 32x32, Class B)
# Gnarled olive-sage desert scrub bush with dry ochre twigs and tiny thorns.
# ---------------------------------------------------------------------------
def make_cyn_shb() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    mid = R["midori"]
    mos = R["moss"]
    cha = R["cha"]
    wd = R["wood"]
    stw = R["straw"]
    aka = R["aka"]
    asp = R["asphalt"]

    # Red desert sand & pebble base
    c.ellipse(16.0, 25.5, 10.5, 3.0, aka[2])
    c.ellipse(15.5, 25.0, 8.0, 2.0, aka[4])

    # Multi-clustered Olive-Sage Desert Scrub Leaf Clusters (non-circular, organic 2-4px clusters!)
    clusters = [
        (10, 14, 4.0), (16, 11, 4.4), (22, 14, 4.0),
        (7, 18, 3.2), (14, 17, 3.8), (20, 18, 3.6), (25, 18, 3.0),
    ]
    for cx_l, cy_l, r_l in clusters:
        c.disk(cx_l, cy_l, r_l + 0.6, mid[0])
    for cx_l, cy_l, r_l in clusters:
        c.disk(cx_l + 0.3, cy_l + 0.4, r_l - 0.2, mid[2])
        c.disk(cx_l - 0.4, cy_l - 0.4, max(1.2, r_l - 1.1), mid[4])
        c.px(int(cx_l - 1), int(cy_l - 1), mid[5])
    for hx, hy in [(14, 8), (16, 8), (9, 11), (21, 11), (6, 16)]:
        c.px(hx, hy, mos[5])

    # Gnarled Ochre-Wood Trunk & Spiky Thorny Twigs poking through scrub
    branches = [
        ((16, 25), (15, 19)),
        ((15, 21), (10, 16)),
        ((15, 20), (21, 16)),
        ((10, 16), (5, 12)),
        ((21, 16), (26, 12)),
        ((15, 19), (16, 13)),
    ]
    for (x0, y0), (x1, y1) in branches:
        c.line(x0 + 1, y0, x1 + 1, y1, wd[1])
        c.line(x0, y0, x1, y1, cha[5])
    # Tiny sharp pale desert thorns jutting off twigs
    for tx, ty in [(5, 11), (8, 13), (16, 6), (24, 11), (27, 13), (4, 18), (27, 18)]:
        c.px(tx, ty, stw[5])

    c.shadow_under(16.5, 26.8, 11.5, 2.8, asp[0])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w03-cyn-agv (2x2 = 32x32, Class B)
# Spiky rosette of blue-green leathery prehistoric desert succulent blades.
# ---------------------------------------------------------------------------
def make_cyn_agv() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    tel = R["teal"]
    mos = R["moss"]
    mid = R["midori"]
    cha = R["cha"]
    aka = R["aka"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Red canyon gravel & woody cycad/agave root caudex (y=19..27)
    c.ellipse(16.0, 25.0, 11.5, 3.2, aka[2])
    c.ellipse(16.0, 22.5, 5.2, 3.0, cha[2])
    c.ellipse(16.0, 22.0, 4.2, 2.2, cha[4])

    def blade(tx: int, ty: int, w_base: int, is_front: bool) -> None:
        bx, by = 16, 20 if is_front else 18
        dx = tx - bx
        dy = ty - by
        ln = max(1.0, math.hypot(dx, dy))
        px_u = -dy / ln * w_base
        py_u = dx / ln * w_base
        pts = [
            (bx - px_u, by - py_u),
            (bx + px_u, by + py_u),
            (tx, ty),
        ]
        c.poly(pts, mos[4] if is_front else tel[2])
        c.line(bx, by, tx, ty, mos[5] if is_front else tel[4])
        c.line(int(round(bx - px_u)), int(round(by - py_u)), tx, ty, tel[0])
        c.line(int(round(bx + px_u)), int(round(by + py_u)), tx, ty, tel[0])
        # Sharp reddish-ivory terminal spine at blade tip!
        c.px(tx, ty, crm[5])

    # Back Ring of Radiating Blue-Green Succulent Blades
    for tx, ty in [(6, 11), (11, 5), (16, 4), (21, 5), (26, 11), (4, 17), (28, 17)]:
        blade(tx, ty, 2, False)

    # Foreground Ring of Thick Fleshy Rosette Blades
    for tx, ty in [(5, 22), (10, 26), (16, 27), (22, 26), (27, 22), (13, 9), (19, 9)]:
        blade(tx, ty, 2, True)

    # Central tightly furled apical bud cone
    c.poly([(14, 18), (16, 10), (18, 18)], mid[5])
    c.px(16, 9, crm[6])

    c.shadow_under(16.5, 26.8, 12.0, 2.8, asp[0])
    return c


# ---------------------------------------------------------------------------
# 6. ph-w03-cyn-trp (2x3 = 32x48, Class A)
# Twisted sun-bleached driftwood snag perched among red canyon pebbles.
# ---------------------------------------------------------------------------
def make_cyn_trp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    crm = R["cream"]
    stw = R["straw"]
    wd = R["wood"]
    cha = R["cha"]
    aka = R["aka"]
    asp = R["asphalt"]
    whi = R["white"]

    # Clustered Red Canyon Cobbles around base (y=36..45)
    c.ellipse(16.0, 41.5, 12.0, 3.8, aka[1])
    c.ellipse(15.5, 40.8, 10.2, 2.8, aka[4])
    for rx, ry in [(6, 41), (22, 42), (25, 39)]:
        c.rect(rx, ry, rx + 2, ry + 1, aka[5])
        c.px(rx, ry, aka[6])

    def snag_limb(pts: list[tuple[float, float]], rads: list[float]) -> None:
        samples: list[tuple[float, float, float]] = []
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            r0, r1 = rads[i], rads[i + 1]
            for s in range(18):
                t = s / 18.0
                samples.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t))
        samples.append((pts[-1][0], pts[-1][1], rads[-1]))
        for x, y, r in samples:
            c.disk(x, y, r + 0.85, wd[1])
        for x, y, r in samples:
            c.disk(x + 0.3, y + 0.3, max(0.4, r), stw[2])
        for idx, (x, y, r) in enumerate(samples):
            # Spiraling wind-carved driftwood grain
            twist = math.sin(idx * 0.45) * 0.45
            c.disk(x - 0.2 + twist, y - 0.2, max(0.35, r - 0.35), crm[4])
            if r >= 0.8:
                c.px(int(round(x - 0.5 + twist)), int(round(y - 0.4)), crm[6])

    # Clawed Driftwood Roots + Gnarled S-Twisted Trunk + Twin Skyward Wind-Blasted Branches
    snag_limb([(14.0, 37.0), (9.5, 40.5), (6.0, 42.5)], [2.0, 1.3, 0.5])
    snag_limb([(18.0, 37.0), (22.5, 40.5), (26.0, 42.0)], [2.0, 1.3, 0.5])
    # Main twisted trunk
    snag_limb(
        [(16.0, 38.0), (13.5, 30.0), (16.5, 21.0), (14.5, 13.0), (11.0, 5.5)],
        [3.2, 2.8, 2.4, 1.7, 0.5],
    )
    # Sweeping right deadwood bough & jagged fork
    snag_limb([(16.0, 22.0), (22.0, 17.5), (26.0, 10.5)], [2.0, 1.4, 0.5])
    snag_limb([(14.0, 28.0), (8.0, 24.0), (5.5, 19.5)], [1.6, 1.0, 0.45])

    # Dark hollow knot-hole on mid-trunk + crisp bleached highlights
    c.ellipse(15.5, 25.0, 1.4, 1.8, wd[0])
    c.px(11, 5, whi[6])
    c.px(26, 10, whi[6])

    c.shadow_under(16.5, 43.0, 12.5, 3.0, asp[0])
    return c


# ---------------------------------------------------------------------------
# 7. ph-w03-cyn-cairn (2x2 = 32x32, Class B)
# Stacked flat red sandstone slabs forming an ancient desert trail cairn.
# ---------------------------------------------------------------------------
def make_cyn_cairn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    aka = R["aka"]
    cha = R["cha"]
    red = R["red"]
    stw = R["straw"]
    asp = R["asphalt"]

    # Base gravel & dry grass blade
    c.ellipse(16.0, 26.0, 11.5, 2.8, aka[1])
    c.line(7, 26, 5, 22, stw[4])

    # 5 Balanced Flat 3/4 Red-Ochre Sandstone Slabs (bottom -> top)
    slabs = [
        # (cx, y_top, w_half, d_top, h_edge, use_ochre)
        (16, 20, 10, 4, 3, False),
        (15, 16, 8, 3, 3, True),
        (16, 12, 6, 3, 2, False),
        (16, 9, 4, 2, 2, True),
        (15, 5, 3, 2, 2, False),
    ]
    for cx_s, yt, wh, dt, he, is_ochre in slabs:
        ramp = cha if is_ochre else aka
        bot_p = [
            (cx_s - wh + 1, yt),
            (cx_s + wh - 1, yt),
            (cx_s + wh, yt + dt),
            (cx_s + wh - 1, yt + dt + he),
            (cx_s - wh + 1, yt + dt + he),
            (cx_s - wh, yt + dt),
        ]
        top_p = [
            (cx_s - wh + 1, yt),
            (cx_s + wh - 1, yt),
            (cx_s + wh, yt + dt - 1),
            (cx_s - wh, yt + dt - 1),
        ]
        c.poly(bot_p, ramp[3] if is_ochre else red[2])
        c.poly(top_p, ramp[6])
        c.hline(cx_s - wh + 1, cx_s + wh - 1, yt + dt - 1, ramp[7])
        c.poly_outline(bot_p, aka[0])

    c.shadow_under(16.5, 27.0, 12.0, 2.8, asp[0])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w03-cyn-crk (3x2 = 48x32, Class B, decal=True)
# Sun-baked polygonal cracked ochre mudflat crust.
# ---------------------------------------------------------------------------
def make_cyn_crk() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (FLAT FLOOR DECAL: desiccated mudflat polygon crust)
    cha = R["cha"]
    stw = R["straw"]
    sol = R["soil"]
    crm = R["cream"]

    # Flat organic sun-baked ochre clay patch hugging ground
    patch = [
        (9, 4), (24, 3), (39, 4), (45, 10), (45, 21),
        (39, 27), (24, 28), (9, 27), (3, 21), (3, 10),
    ]
    c.poly([(x, y + 1) for x, y in patch], cha[2])
    c.poly(patch, cha[5])
    c.poly([(10, 6), (38, 6), (42, 12), (41, 20), (36, 25), (11, 25), (6, 19), (6, 11)], cha[6])
    c.poly_outline(patch, cha[1])

    # Polygonal Desiccation Mud-Crack Network (Voronoi-like vertices + curled pale edges)
    nodes = {
        0: (11, 8), 1: (22, 7), 2: (34, 8),
        3: (7, 15), 4: (16, 14), 5: (27, 13), 6: (39, 14),
        7: (11, 22), 8: (21, 21), 9: (32, 21), 10: (41, 21),
        11: (16, 26), 12: (28, 26), 13: (20, 4), 14: (35, 4),
    }
    edges = [
        (13, 1), (14, 2), (0, 1), (1, 2),
        (0, 3), (0, 4), (1, 4), (1, 5), (2, 5), (2, 6),
        (3, 7), (4, 7), (4, 8), (5, 8), (5, 9), (6, 9), (6, 10),
        (7, 11), (8, 11), (8, 12), (9, 12),
    ]
    # Curled-up pale sun-bleached clay polygon margins first
    for u, v in edges:
        x0, y0 = nodes[u]
        x1, y1 = nodes[v]
        c.line(x0 + 1, y0 + 1, x1 + 1, y1 + 1, cha[7])
        c.px((x0 + x1) // 2 + 1, (y0 + y1) // 2 + 1, crm[5])
    # Deep dark shrinkage fissures
    for u, v in edges:
        x0, y0 = nodes[u]
        x1, y1 = nodes[v]
        c.line(x0, y0, x1, y1, sol[0])

    # Subtle dusty texture dots inside clay plates
    for dx, dy in [(13, 11), (24, 10), (34, 17), (15, 18), (26, 17)]:
        c.px(dx, dy, stw[4])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w03-cyn-skl (2x2 = 32x32, Class B)
# Sun-bleached horned skull resting beside dry canyon grass and red gravel.
# ---------------------------------------------------------------------------
def make_cyn_skl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    crm = R["cream"]
    stw = R["straw"]
    wd = R["wood"]
    sol = R["soil"]
    aka = R["aka"]
    cha = R["cha"]
    yel = R["yellow"]
    asp = R["asphalt"]
    whi = R["white"]

    # Red Canyon Sand Drift & Gravel Base (x=3..28, y=16..28)
    c.ellipse(16.0, 23.5, 12.5, 4.8, aka[2])
    c.ellipse(15.5, 22.8, 10.8, 3.8, aka[4])

    # Dry Golden Canyon Grass Clump on back-right (x=21..28, y=8..21)
    for gx, gy_t in [(22, 10), (24, 8), (26, 11), (27, 14)]:
        c.line(23, 20, gx, gy_t, yel[2])
        c.px(gx, gy_t, yel[5])

    # Sweeping Ridged Desert Bighorn Horns (back horn + foreground horn)
    for hx0, hy0, mx, my, tx, ty, col_h in [
        (15, 12, 19, 6, 24, 9, stw[3]),
        (11, 13, 6, 7, 4, 14, stw[4]),
    ]:
        c.line(hx0, hy0 + 1, mx, my + 1, wd[1])
        c.line(mx, my + 1, tx, ty + 1, wd[1])
        c.line(hx0, hy0, mx, my, col_h)
        c.line(mx, my, tx, ty, stw[2])
        c.px(mx, my, crm[5])

    # Sun-Bleached 3/4 Skull Half-Buried at Tilt in Red Sand (x=8..23, y=11..24)
    skull = [(10, 12), (16, 11), (22, 17), (23, 22), (16, 23), (9, 19)]
    c.poly(skull, crm[4])
    c.poly([(11, 12), (16, 12), (21, 17), (18, 19), (11, 16)], crm[6])
    c.rect(13, 15, 15, 17, sol[0])  # dark sand-filled eye orbit
    c.px(20, 20, sol[0])            # nasal cavity
    c.poly_outline(skull, wd[1])
    c.px(13, 12, whi[6])
    c.px(15, 13, whi[6])

    # Overlapping wind-blown red sand ripple partially burying snout & cheek
    c.hline(11, 24, 23, aka[5])
    c.hline(13, 23, 24, cha[4])

    c.shadow_under(16.5, 26.8, 12.8, 3.0, asp[0])
    return c


# ---------------------------------------------------------------------------
# 10. ph-w03-cyn-oas (3x3 = 48x48, Class B)
# Tiny shaded canyon water seep ringed by bright emerald sedge and red boulders.
# ---------------------------------------------------------------------------
def make_cyn_oas() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    aka = R["aka"]
    cha = R["cha"]
    red = R["red"]
    tel = R["teal"]
    gls = R["glass"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    wd = R["wood"]
    asp = R["asphalt"]
    whi = R["white"]

    # Red-Sandstone Canyon Cradle Boulders framing back & sides of water seep
    def red_boulder(cx_b: int, cy_b: int, rx: int, ry_t: int, hf: int) -> None:
        bot = [
            (cx_b - rx + 2, cy_b - ry_t),
            (cx_b + rx - 2, cy_b - ry_t),
            (cx_b + rx, cy_b),
            (cx_b + rx - 1, cy_b + hf),
            (cx_b - rx + 1, cy_b + hf),
            (cx_b - rx, cy_b),
        ]
        top = [
            (cx_b - rx + 2, cy_b - ry_t),
            (cx_b + rx - 2, cy_b - ry_t),
            (cx_b + rx - 1, cy_b),
            (cx_b - rx + 1, cy_b),
        ]
        c.poly(bot, red[2])
        c.hline(cx_b - rx + 1, cx_b + rx - 1, cy_b + 2, cha[4])
        c.poly(top, aka[5])
        c.hline(cx_b - rx + 2, cx_b + rx - 2, cy_b, aka[7])
        c.poly_outline(bot, aka[0])

    # Back boulders & weeping spring rock
    red_boulder(25, 13, 10, 4, 9)
    red_boulder(12, 19, 7, 4, 8)
    red_boulder(37, 20, 7, 4, 8)
    # Dark wet mineral seep trickling down center boulder into pool
    c.vline(25, 14, 23, aka[1])
    c.vline(26, 15, 23, tel[3])

    # Clear Shaded Turquoise-Emerald Canyon Seep Pool (x=9..39, y=22..41)
    c.ellipse(24.0, 32.0, 15.5, 8.5, aka[1])
    c.ellipse(24.0, 32.5, 14.2, 7.2, tel[1])
    c.ellipse(24.0, 33.0, 12.2, 5.8, tel[3])
    c.ellipse(23.0, 33.2, 8.5, 3.8, gls[5])

    # Compact Prehistoric Fan-Palm / Cycad Cluster on back-left bank (x=5..21, y=5..24)
    c.vline(12, 14, 23, wd[2])
    c.vline(11, 14, 23, cha[4])
    fronds = [(-7, -4), (-6, -8), (-2, -10), (3, -9), (7, -6), (8, -2), (-7, 1)]
    for dx, dy in fronds:
        c.line(12, 14, 12 + dx, 14 + dy, fol[2])
        c.line(11, 13, 11 + dx, 13 + dy, lwn[4])
        c.px(11 + dx, 13 + dy, grn[5])

    # Bright Emerald Sedge Grass Tufts & Foreground Red Cobbles ringing water's edge
    for sx, sy in [(9, 29), (12, 37), (35, 28), (37, 36), (22, 41)]:
        c.line(sx, sy, sx - 2, sy - 4, fol[3])
        c.line(sx, sy, sx, sy - 5, grn[4])
        c.line(sx, sy, sx + 2, sy - 4, lwn[5])
    red_boulder(15, 39, 5, 2, 3)
    red_boulder(32, 40, 5, 2, 3)

    # Shimmering pool ripples AFTER outlining
    c.hline(19, 25, 32, gls[6])
    c.hline(23, 28, 35, whi[6])
    c.px(26, 22, whi[6])

    c.shadow_under(24.5, 42.5, 19.5, 3.5, asp[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w03-cyn-hod", 3, 4, "Class A", make_cyn_hod),
    ("ph-w03-cyn-arc", 4, 3, "Class A", make_cyn_arc),
    ("ph-w03-cyn-mes", 4, 2, "Class B", make_cyn_mes),
    ("ph-w03-cyn-shb", 2, 2, "Class B", make_cyn_shb),
    ("ph-w03-cyn-agv", 2, 2, "Class B", make_cyn_agv),
    ("ph-w03-cyn-trp", 2, 3, "Class A", make_cyn_trp),
    ("ph-w03-cyn-cairn", 2, 2, "Class B", make_cyn_cairn),
    ("ph-w03-cyn-crk", 3, 2, "Class B (decal)", make_cyn_crk),
    ("ph-w03-cyn-skl", 2, 2, "Class B", make_cyn_skl),
    ("ph-w03-cyn-oas", 3, 3, "Class B", make_cyn_oas),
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


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly non-overlapping 1x inset QA sheet."""
    cols, rows = 5, 2
    cell_w, cell_h = 336, 368
    stage_box_h = 264
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH03 Volcanic, Fossil & Tar - Batch ph03_b09 Red-Ochre Canyon Hoodoos, Arches & Desert Flora (4x QA | prehistoric.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 46, 255),
            outline=(56, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (stage_box_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(82, 96, 120, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 16
        iy = y0 + cell_h - sh - 14
        if iy - 4 <= stage_y + sp4.height:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(40, 47, 62, 255),
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(150, 166, 190, 255))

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
