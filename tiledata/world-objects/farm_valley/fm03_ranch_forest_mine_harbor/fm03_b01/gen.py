#!/usr/bin/env python3
"""1-Pass pixel-art generator for FM03 batch fm03_b01.

World: farm_valley
Wave: fm03_ranch_forest_mine_harbor / Batch: fm03_b01
Title: 시골 광산·광차·원석·캠프 설비 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct visible top face + front elevation,
             warm top-left key light; Class C decal lies flat and walkable on ground).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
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
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def outline_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def poly(self, pts: list[tuple[int, int]], col: RGBA, outline: RGBA | None = None) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if min(y1, y2) <= y < max(y1, y2):
                    x_int = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                    xs.append(x_int)
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(round(xs[k]))
                xb = int(round(xs[k + 1]))
                self.hline(xa, xb, y, col)
        if outline is not None:
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                self.line(x1, y1, x2, y2, outline)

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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def auto_outline(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
        """Add 4-neighbor exterior outline around opaque pixels without touching interiors."""
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] != 0:
                    continue
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                        self.buf[y, x] = col
                        break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Shared directional material helpers (strictly planar, top-left warm light)
# ---------------------------------------------------------------------------
def fill_timber(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    tone: str = "cha",
    vertical: bool = False,
    light_bias: int = 0,
    seed: int = 3,
) -> None:
    """Fill a planar wood surface with directional top-left light and subtle grain."""
    ramp = R[tone]
    n = len(ramp)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            fx = (x - x0) / max(1, x1 - x0)
            fy = (y - y0) / max(1, y1 - y0)
            idx = int(round((n - 2) - (0.65 * fx + 0.75 * fy) * 1.5)) + light_bias
            if vertical:
                if (x - x0) > 0 and (x - x0) % 4 == 0:
                    idx -= 1
                elif ((y + x * 3 + seed) % 9) == 0:
                    idx += 1
            else:
                if (y - y0) > 0 and (y - y0) % 3 == 0:
                    idx -= 1
                elif ((x + y * 5 + seed) % 11) == 0:
                    idx += 1
            idx = max(1, min(n - 1, idx))
            c.px(x, y, ramp[idx])


def draw_ore_nugget(
    c: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    cols: list[RGBA],
    spec: RGBA,
    outline: RGBA,
) -> None:
    """Draw a crisp planar-faceted mineral chunk (cols = [shadow, mid, bright])."""
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            # Octagonal/angular diamond metric mix so chunks look faceted, not blurry circles
            dx = (x - cx) / max(1.0, float(rx))
            dy = (y - cy) / max(1.0, float(ry))
            dist = 0.65 * (dx * dx + dy * dy) + 0.35 * (abs(dx) + abs(dy))
            if dist <= 1.05:
                if dist >= 0.84:
                    c.px(x, y, outline)
                else:
                    # Directional top-left planar split
                    d_light = dx * 0.75 + dy * 0.85
                    if d_light < -0.25:
                        c.px(x, y, cols[2])
                    elif d_light < 0.28:
                        c.px(x, y, cols[1])
                    else:
                        c.px(x, y, cols[0])
    c.px(cx - max(1, rx // 3), cy - max(1, ry // 3), spec)


# ---------------------------------------------------------------------------
# 1. fm-w03-min-cart.png — 48x32 (3x2, Class A)
# 광산 철제 레일 광석 광차 수레
# ---------------------------------------------------------------------------
def make_min_cart() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    wod = R["wood"]
    dw = R["darkwood"]
    aka = R["aka"]
    mpl = R["maple"]
    yel = R["yellow"]
    cw = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    stn = R["stone"]

    # Ground rail bed & 5 timber sleepers under the cart (x=2..45, y=25..30)
    c.shadow_under(3, 44, 29, 30, dw[0])
    for tx in (5, 13, 22, 31, 39):
        c.outline_rect(tx, 25, tx + 3, 30, dw[1])
        c.rect(tx + 1, 26, tx + 2, 28, cha[5])
        c.hline(tx + 1, tx + 2, 29, wod[2])

    # Back & front narrow-gauge steel rails under wheels
    c.hline(2, 45, 25, stl[4])
    c.hline(2, 45, 26, kur[2])
    c.hline(2, 45, 28, stl[5])
    c.hline(2, 45, 29, kur[1])
    c.px(2, 28, kur[0])
    c.px(45, 28, kur[0])

    # Heavy forged iron chassis beam & side couplers (y=20..24)
    c.outline_rect(9, 21, 38, 24, kur[0])
    c.rect(10, 22, 37, 23, kur[2])
    c.hline(10, 36, 22, kur[4])
    # Left & right coupling bumper hitches + link ring
    c.outline_rect(3, 18, 7, 20, kur[0])
    c.hline(4, 6, 19, stl[4])
    c.px(2, 19, kur[1])
    c.px(3, 19, stl[5])
    c.outline_rect(40, 18, 44, 20, kur[0])
    c.hline(41, 43, 19, stl[3])
    c.px(45, 19, kur[1])

    # Rear wheel glimpses peeking behind front wheels
    for rwx in (12, 31):
        c.rect(rwx, 23, rwx + 4, 25, kur[1])

    # Brimming Ore Mound heaped inside & above the open 3/4 tub (x=7..40, y=2..12)
    # Base dark crushed slate/coal bed filling tub opening
    c.poly([(8, 11), (14, 5), (25, 3), (35, 5), (39, 11)], stn[1], outline=kur[0])
    c.poly([(10, 11), (16, 6), (25, 4), (34, 6), (37, 11)], stn[2])

    # Distinct glistening mineral chunks (Copper, Blue-Grey Iron, White Quartz)
    # Back-center gleaming iron chunk
    draw_ore_nugget(c, 22, 6, 4, 3, [ibu[2], ibu[4], ibu[6]], stl[6], kur[0])
    # Left bright reddish-orange native copper chunks
    draw_ore_nugget(c, 13, 8, 4, 3, [mpl[2], mpl[4], aka[6]], yel[5], dw[1])
    draw_ore_nugget(c, 18, 9, 3, 3, [aka[3], aka[5], aka[7]], yel[5], dw[1])
    # Center-top jagged white quartz crystal spires jutting upward!
    c.poly([(24, 9), (26, 2), (29, 8)], cw[4], outline=kur[1])
    c.line(25, 8, 26, 3, wht[6])
    c.line(27, 8, 28, 6, gls[4])
    c.poly([(28, 10), (31, 4), (33, 9)], cw[3], outline=kur[1])
    c.line(29, 9, 31, 5, wht[6])
    # Right iron & copper ore chunks
    draw_ore_nugget(c, 35, 8, 4, 3, [stl[2], stl[4], stl[6]], wht[5], kur[0])
    draw_ore_nugget(c, 31, 10, 3, 2, [mpl[3], aka[5], aka[6]], yel[5], dw[1])
    draw_ore_nugget(c, 23, 10, 4, 2, [ibu[3], stl[4], stl[6]], wht[6], kur[0])
    draw_ore_nugget(c, 10, 10, 3, 2, [ibu[2], ibu[4], ibu[5]], stl[6], kur[0])

    # 3/4 Open Top Rim of the Iron Minecart Tub (x=5..42, y=6..13)
    # Back rim rail behind the ore peaks (only visible at corners)
    c.hline(6, 10, 6, stl[4])
    c.hline(37, 41, 6, stl[3])
    c.hline(6, 9, 5, kur[0])
    c.hline(38, 41, 5, kur[0])
    # Angled 3/4 left & right tub side rims (flaring forward from x=6..41 at y=6 to x=5..42 at y=12)
    c.line(6, 6, 5, 12, kur[0])
    c.line(7, 6, 6, 12, stl[5])
    c.line(8, 7, 7, 12, stl[3])
    c.line(41, 6, 42, 12, kur[0])
    c.line(40, 6, 41, 12, stl[4])
    c.line(39, 7, 40, 12, kur[3])

    # Trapezoidal Riveted Cast-Iron Front Tub Body (y=12..22, tapering x=5..42 -> x=8..39)
    # Rolled heavy front top lip (y=12..13)
    c.hline(5, 42, 11, kur[0])
    c.hline(5, 42, 12, stl[5])
    c.hline(6, 26, 12, stl[6])  # top-left bright rolled steel gleam
    c.hline(5, 42, 13, stl[3])
    c.px(4, 12, kur[0])
    c.px(4, 13, kur[0])
    c.px(43, 12, kur[0])
    c.px(43, 13, kur[0])

    # Front iron plate tapering downward (y=14..22)
    for y in range(14, 23):
        inset = (y - 14) // 3
        xl = 6 + inset
        xr = 41 - inset
        c.px(xl - 1, y, kur[0])
        c.px(xr + 1, y, kur[0])
        for x in range(xl, xr + 1):
            if y == 14:
                col = kur[1]  # crisp lip overhang shadow
            elif y == 22:
                col = kur[0]
            else:
                # Planar 3-panel top-left directional metal shading
                if x < 17:
                    col = stl[4] if y < 18 else kur[4]
                elif x <= 30:
                    col = kur[4] if y < 19 else kur[3]
                else:
                    col = kur[3] if y < 18 else kur[2]
            c.px(x, y, col)

    # Vertical riveted iron reinforcing ribs & corner brackets on tub front
    for sx in (17, 29):
        c.vline(sx, 14, 21, kur[1])
        c.vline(sx + 1, 14, 21, stl[4] if sx == 17 else stl[3])
        for ry in (15, 18, 20):
            c.px(sx + 1, ry, stl[6])
            c.px(sx + 1, ry + 1, kur[1])
    # Corner rivets along top & bottom edges of side panels
    for rx in (9, 13, 21, 26, 33, 37):
        c.px(rx, 15, stl[5] if rx < 28 else stl[4])
        c.px(rx, 20, stl[4] if rx < 28 else kur[4])

    # Two Flanged Cast-Iron Minecart Wheels in foreground (cx=14 and cx=33, cy=25)
    for wcx in (14, 33):
        c.ellipse(wcx, 25, 4.2, 4.2, kur[0])
        c.ellipse(wcx, 25, 3.2, 3.2, stl[4])
        # Sunlit top-left flange arc
        c.px(wcx - 2, 23, stl[6])
        c.px(wcx - 1, 22, stl[6])
        c.px(wcx, 22, stl[5])
        c.px(wcx - 3, 24, stl[5])
        # Recessed inner wheel web & spokes
        c.rect(wcx - 2, 24, wcx + 2, 26, kur[2])
        c.rect(wcx - 1, 23, wcx + 1, 27, kur[2])
        c.px(wcx - 1, 24, kur[4])
        c.px(wcx + 1, 26, kur[1])
        # Bright grease-cap axle hub
        c.rect(wcx, 25, wcx, 25, stl[6])
        c.px(wcx - 1, 25, stl[5])

    return c


# ---------------------------------------------------------------------------
# 2. fm-w03-min-ore-cu.png — 32x32 (2x2, Class B)
# 광산 붉은 구리 원석 광맥 바위
# ---------------------------------------------------------------------------
def make_min_ore_cu() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    pav = R["pavement"]
    kur = R["kuro"]
    dw = R["darkwood"]
    aka = R["aka"]
    mpl = R["maple"]
    yel = R["yellow"]
    tel = R["teal"]

    # Ground contact shadow
    c.ellipse(16, 26, 12.5, 3.5, kur[0])

    # Stepped 3/4 Angular Mine Rock Boulder (distinct top table + left sunlit + front + right shaded planes)
    # Outer rock mass base
    c.poly([(4, 23), (3, 14), (8, 5), (17, 3), (25, 7), (28, 16), (27, 25), (19, 28), (9, 28)], stn[2], outline=kur[0])
    # Top 3/4 crown plateau (x=7..23, y=4..12) — strongly lit from top-left
    c.poly([(8, 10), (9, 5), (17, 4), (23, 7), (21, 12), (12, 13)], stn[4])
    c.poly([(9, 9), (10, 5), (16, 4), (19, 7), (14, 10)], stn[5])
    c.hline(11, 16, 5, stn[6])
    c.px(10, 6, stn[6])

    # Left sunlit vertical-sloped cliff facet
    c.poly([(4, 22), (4, 14), (8, 9), (12, 13), (11, 25), (7, 26)], stn[3])
    c.line(5, 14, 8, 10, stn[5])
    c.line(11, 13, 10, 24, stn[4])

    # Front central fracture plane
    c.poly([(12, 13), (21, 12), (21, 26), (18, 27), (10, 27)], pav[2])
    c.line(12, 13, 20, 12, stn[5])  # sharp front ledge brow highlight!
    c.line(15, 15, 13, 25, stn[1])  # crisp diagonal rock cleft

    # Right shaded escarpment plane
    c.poly([(21, 12), (24, 7), (27, 16), (26, 24), (20, 27)], stn[1])
    c.poly([(24, 14), (27, 16), (26, 24), (22, 26)], pav[0])

    # Gleaming Native Reddish-Orange Copper Veins & Protruding Ore Clusters!
    # 1) Major top-crown copper outcrop (x=11..18, y=5..11)
    c.poly([(11, 9), (13, 6), (18, 6), (19, 9), (15, 11)], aka[2], outline=dw[1])
    c.poly([(12, 9), (13, 6), (17, 6), (17, 9), (14, 10)], mpl[4])
    c.rect(13, 6, 16, 8, aka[6])
    c.hline(13, 15, 6, aka[7])
    c.px(14, 7, yel[5])
    c.px(11, 10, tel[2])  # tiny authentic verdigris mineral fleck at rock seam

    # 2) Thick diagonal front copper ore vein & chunky nodule cluster (x=9..20, y=13..23)
    c.line(15, 11, 14, 14, mpl[4])
    c.line(16, 11, 15, 14, aka[6])
    c.poly([(10, 19), (12, 14), (18, 14), (20, 18), (17, 23), (12, 23)], aka[1], outline=dw[1])
    c.poly([(11, 18), (13, 15), (18, 15), (19, 18), (16, 22), (12, 21)], mpl[4])
    c.poly([(12, 17), (13, 15), (17, 15), (16, 19), (13, 19)], aka[6])
    c.hline(13, 16, 15, aka[7])
    c.px(14, 16, yel[5])
    c.px(16, 17, aka[7])
    c.px(19, 19, tel[2])

    # 3) Upper-right secondary copper seam (x=20..25, y=9..15)
    c.poly([(21, 12), (22, 9), (25, 10), (25, 14), (22, 15)], mpl[2], outline=dw[1])
    c.rect(22, 10, 24, 13, mpl[4])
    c.px(22, 10, aka[6])
    c.px(23, 11, aka[7])

    # 4) Lower-left copper pocket (x=6..10, y=19..24)
    c.poly([(6, 22), (7, 19), (10, 20), (9, 24)], mpl[3], outline=dw[1])
    c.rect(7, 20, 9, 22, aka[5])
    c.px(7, 20, aka[7])

    # Loose rock & gleaming copper shard at front-right base (x=23..28, y=25..29)
    c.outline_rect(23, 25, 28, 29, kur[0])
    c.rect(24, 26, 27, 28, stn[2])
    c.rect(24, 26, 26, 27, aka[6])
    c.px(24, 26, yel[5])
    # Small rock pebble on front-left
    c.outline_rect(4, 25, 8, 28, kur[0])
    c.rect(5, 26, 7, 27, stn[3])
    c.px(5, 26, aka[5])

    return c


# ---------------------------------------------------------------------------
# 3. fm-w03-min-ore-au.png — 32x32 (2x2, Class B)
# 광산 황금·수정 원석 광맥 바위
# ---------------------------------------------------------------------------
def make_min_ore_au() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    asp = R["asphalt"]
    kur = R["kuro"]
    pav = R["pavement"]
    cha = R["cha"]
    yel = R["yellow"]
    cw = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    ink = R["ink"]

    # Ground contact shadow
    c.ellipse(16, 27, 13.0, 3.2, kur[0])

    # Dark Granite Boulder Body (deep slate-charcoal granite so gold & white quartz pop brilliantly!)
    c.poly([(3, 23), (4, 13), (8, 6), (16, 4), (25, 6), (29, 15), (28, 25), (21, 28), (8, 28)], kur[2], outline=kur[0])
    # 3/4 Top sunlit granite dome/table (x=7..22, y=5..13)
    c.poly([(8, 11), (9, 6), (16, 5), (22, 7), (20, 13), (11, 13)], kur[4])
    c.poly([(9, 9), (10, 6), (15, 5), (17, 8), (12, 10)], kur[5])
    c.hline(10, 15, 6, pav[4])

    # Left granite shoulder facet
    c.poly([(4, 22), (5, 13), (8, 10), (11, 13), (10, 26), (5, 25)], kur[3])
    c.line(5, 13, 8, 10, kur[5])

    # Front dark granite face & right deep shadow flank
    c.poly([(11, 13), (20, 13), (20, 27), (10, 27)], asp[2])
    c.line(11, 13, 19, 13, kur[5])
    c.poly([(20, 13), (24, 7), (28, 15), (27, 25), (20, 27)], asp[1])
    c.line(16, 15, 18, 26, asp[0])

    # Sparkling White Quartz Crystal Prisms erupting from upper-right & lower-left!
    # Main tall quartz spire (x=17..23, y=2..12)
    c.poly([(17, 11), (19, 3), (22, 4), (23, 11)], cw[3], outline=ink[1])
    c.poly([(18, 10), (19, 3), (20, 3), (20, 10)], wht[6])  # sunlit left crystal facet
    c.vline(21, 4, 10, cw[4])
    c.vline(22, 5, 10, gls[4])  # cool crystalline right shadow facet
    # Angled side quartz point jutting right (x=22..28, y=5..12)
    c.poly([(22, 11), (26, 5), (28, 7), (24, 12)], cw[3], outline=ink[1])
    c.line(22, 10, 26, 6, wht[6])
    c.line(23, 11, 27, 7, gls[5])
    # Lower-left crisp quartz crystal pair (x=3..10, y=15..23)
    c.poly([(7, 22), (4, 16), (6, 15), (10, 20)], cw[4], outline=ink[1])
    c.line(5, 16, 8, 20, wht[6])
    c.line(6, 16, 9, 20, gls[4])

    # Bright Gleaming Gold Nuggets & Rich Gold Veins!
    # 1) Upper-left crown gold nugget cluster (x=8..15, y=6..12)
    draw_ore_nugget(c, 11, 9, 4, 3, [cha[4], cha[6], yel[4]], yel[5], cha[1])
    c.px(10, 8, wht[6])  # dazzling gold-quartz pinpoint sparkle
    c.rect(13, 8, 15, 10, cha[7])
    c.px(14, 8, yel[5])

    # 2) Rich center-front gold motherlode vein & nuggets (x=11..20, y=14..24)
    c.line(13, 11, 14, 15, cha[7])
    c.line(14, 11, 15, 15, yel[3])
    draw_ore_nugget(c, 15, 18, 4, 4, [cha[4], cha[7], yel[4]], yel[5], cha[1])
    c.rect(13, 16, 15, 18, yel[5])
    c.px(14, 17, wht[6])
    draw_ore_nugget(c, 18, 21, 3, 2, [cha[4], cha[6], cha[7]], yel[5], cha[1])

    # 3) Right-side gold pocket below quartz cluster (x=21..26, y=15..20)
    draw_ore_nugget(c, 23, 17, 3, 2, [cha[3], cha[6], yel[4]], yel[5], cha[1])

    # 4) Loose gold-and-quartz chunk resting at front-right foot (x=23..29, y=24..29)
    c.outline_rect(23, 25, 28, 29, kur[0])
    c.rect(24, 26, 27, 28, asp[2])
    c.rect(24, 25, 25, 27, wht[6])
    c.px(25, 26, gls[5])
    c.rect(26, 26, 27, 28, cha[7])
    c.px(26, 26, yel[5])

    return c


# ---------------------------------------------------------------------------
# 4. fm-w03-min-beam.png — 64x48 (4x3, Class A)
# 광산 갱도 통나무 버팀목 아치
# ---------------------------------------------------------------------------
def make_min_beam() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    ced = R["cedar"]
    kur = R["kuro"]
    stl = R["steel"]
    stn = R["stone"]
    aka = R["aka"]
    yel = R["yellow"]
    wht = R["white"]
    strw = R["straw"]

    # Ground contact shadows under left and right support piers
    c.shadow_under(5, 22, 44, 46, dw[0])
    c.shadow_under(41, 58, 44, 46, dw[0])

    # Recessed roof lagging planks & rear depth posts behind the main arch (3/4 tunnel portal depth!)
    for lx in (13, 20, 27, 34, 41, 47):
        # Lagging plank ends projecting rearward at top (y=1..3) and peeking under cap beam (y=16..18)
        c.outline_rect(lx, 1, lx + 4, 4, dw[0])
        c.rect(lx + 1, 2, lx + 3, 3, wod[3])
        c.hline(lx + 1, lx + 3, 2, wod[4])
        c.rect(lx, 16, lx + 4, 18, dw[1])
        c.hline(lx + 1, lx + 3, 17, dw[2])

    # Recessed secondary inner tunnel posts (giving clear 3/4 corridor depth)
    c.rect(17, 17, 20, 41, dw[1])
    c.vline(18, 17, 40, dw[2])
    c.vline(19, 17, 40, dw[3])
    c.rect(43, 17, 46, 41, dw[1])
    c.vline(44, 17, 40, dw[3])
    c.vline(45, 17, 40, dw[2])

    # Diagonal 45-degree Timber Knee Braces (left & right corners under crossbeam)
    # Left brace: from (15, 29) up-right to (26, 16)
    c.poly([(15, 26), (23, 16), (28, 16), (15, 31)], cha[4], outline=dw[0])
    c.line(16, 26, 24, 17, cha[6])  # sunlit upper chamfer of left brace
    c.line(16, 30, 27, 17, wod[2])
    # Right brace: from (48, 29) up-left to (37, 16)
    c.poly([(48, 26), (40, 16), (35, 16), (48, 31)], cha[3], outline=dw[0])
    c.line(47, 26, 39, 17, cha[5])  # inner edge catching lantern light!
    c.line(47, 30, 36, 17, dw[2])

    # Left & Right Heavy Vertical Timber Support Posts (with visible front + inner 3/4 side planes!)
    # Left Post (x=8..17, y=16..43): front face x=8..14, shaded inner side face x=15..17
    c.outline_rect(8, 16, 17, 43, dw[0])
    fill_timber(c, 9, 17, 14, 42, tone="cha", vertical=True, light_bias=1, seed=5)
    c.vline(9, 17, 42, cha[6])
    fill_timber(c, 15, 17, 16, 42, tone="wood", vertical=True, light_bias=-1, seed=2)
    c.vline(14, 17, 42, cha[5])

    # Right Post (x=46..55, y=16..43): lit inner side face x=46..48, front face x=49..55
    c.outline_rect(46, 16, 55, 43, dw[0])
    fill_timber(c, 47, 17, 48, 42, tone="cha", vertical=True, light_bias=1, seed=4)
    fill_timber(c, 49, 17, 54, 42, tone="cha", vertical=True, light_bias=0, seed=9)
    c.vline(49, 17, 42, cha[6])
    c.vline(54, 17, 42, wod[2])

    #Massive Top Crossbeam / Cap Timber (x=3..60, y=3..16)
    # 1) Distinct 3/4 Visible Top Plane (x=3..60, y=3..9, 7px deep!)
    c.outline_rect(3, 3, 60, 16, dw[0])
    fill_timber(c, 4, 4, 59, 9, tone="cha", vertical=False, light_bias=2, seed=11)
    c.hline(4, 59, 4, cha[7])  # sunlit top-back timber arris
    c.hline(4, 44, 9, cha[7])  # crisp front crown bevel dividing top face from front face!
    c.hline(45, 59, 9, cha[6])
    # 2) Front Face of Top Crossbeam (x=4..59, y=10..15)
    fill_timber(c, 4, 10, 59, 15, tone="cha", vertical=False, light_bias=0, seed=7)
    c.hline(4, 59, 15, wod[2])
    # Cut end-grain detail on left overhang (x=4..6) and right overhang (x=57..59)
    c.rect(4, 5, 6, 14, ced[4])
    c.vline(4, 5, 14, ced[5])
    c.px(5, 9, cha[4])
    c.vline(7, 4, 15, dw[1])
    c.rect(57, 10, 59, 14, wod[3])
    c.vline(56, 4, 15, dw[1])

    # Heavy Forged Iron Gusset Brackets & Bolts clamping Posts to Crossbeam
    for bx0, bx1 in ((8, 17), (46, 55)):
        # Iron T/L strap across beam-to-post joint (y=12..20)
        c.outline_rect(bx0, 12, bx1, 19, kur[0])
        c.rect(bx0 + 1, 13, bx1 - 1, 18, kur[2])
        c.hline(bx0 + 1, bx1 - 1, 13, stl[4])
        c.hline(bx0 + 1, bx1 - 1, 16, kur[1])
        for rx in (bx0 + 2, bx1 - 2):
            c.px(rx, 14, stl[6])
            c.px(rx, 17, stl[5])
        # Lower iron collar strap near base (y=36..38)
        c.outline_rect(bx0, 36, bx1, 38, kur[0])
        c.hline(bx0 + 1, bx1 - 1, 37, kur[3])
        c.px(bx0 + 2, 37, stl[5])
        c.px(bx1 - 2, 37, stl[4])

    # Stone Plinth Footings & Timber Wedges anchoring both posts (y=40..46)
    for fx0, fx1 in ((6, 20), (43, 57)):
        c.outline_rect(fx0, 40, fx1, 45, kur[0])
        c.rect(fx0 + 1, 41, fx1 - 1, 42, stn[4])  # 3/4 stone footing top ledge
        c.hline(fx0 + 1, fx1 - 3, 41, stn[5])
        c.rect(fx0 + 1, 43, fx1 - 1, 44, stn[2])  # front stone face
        c.vline(fx0 + (fx1 - fx0) // 2, 41, 44, stn[1])
    # Extra mine floor details at base: wooden wedge + small coiled rope on left, rock chunks on right
    c.outline_rect(3, 42, 7, 45, dw[0])
    c.rect(4, 43, 6, 44, strw[4])
    c.px(4, 43, strw[5])
    c.outline_rect(56, 42, 60, 45, kur[0])
    c.rect(57, 43, 59, 44, stn[3])
    c.px(57, 43, stn[5])

    # Hanging Warm Glowing Brass Mining Lantern (suspended at cx=30, y=15..32)
    # Warm golden bounce light on underside of crossbeam above lantern!
    c.hline(26, 34, 15, aka[6])
    c.hline(28, 32, 15, yel[4])
    # Iron ring & chain at x=30, y=16..20
    c.vline(30, 16, 20, kur[1])
    c.px(30, 17, stl[5])
    c.px(30, 19, stl[5])
    # Wire bail handle (x=27..33, y=19..22)
    c.hline(28, 32, 19, cha[6])
    c.vline(27, 20, 22, cha[5])
    c.vline(33, 20, 22, cha[4])
    # Stepped brass chimney hood (x=27..33, y=21..23)
    c.outline_rect(28, 20, 32, 22, dw[1])
    c.hline(29, 31, 21, yel[4])
    c.outline_rect(26, 22, 34, 24, dw[1])
    c.hline(27, 33, 23, cha[7])
    c.px(27, 23, yel[5])
    # Glowing glass lantern globe (x=27..33, y=24..29)
    c.outline_rect(27, 24, 33, 30, dw[1])
    c.rect(28, 25, 32, 29, aka[6])
    c.rect(29, 25, 31, 28, yel[5])
    c.rect(29, 26, 31, 27, wht[6])  # incandescent flame core!
    c.px(30, 25, wht[6])
    # Thin protective brass guard wire across globe
    c.px(28, 27, cha[5])
    c.px(32, 27, cha[5])
    # Brass oil fount base (x=26..34, y=30..32)
    c.outline_rect(26, 30, 34, 32, dw[1])
    c.hline(27, 33, 31, cha[6])
    c.px(27, 31, yel[4])
    c.px(33, 31, cha[4])

    return c


# ---------------------------------------------------------------------------
# 5. fm-w03-min-furn.png — 32x48 (2x3, Class A)
# 광산 입구 소형 주철 용광로
# ---------------------------------------------------------------------------
def make_min_furn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    flg = R["flagstone"]
    kur = R["kuro"]
    stl = R["steel"]
    aka = R["aka"]
    mpl = R["maple"]
    yel = R["yellow"]
    cha = R["cha"]
    wht = R["white"]
    dw = R["darkwood"]

    # Ground shadow under heavy stone hearth apron
    c.shadow_under(3, 29, 45, 46, kur[0])

    # Raised Stone Hearth Apron Base (x=2..29, y=38..45)
    c.outline_rect(2, 38, 29, 45, kur[0])
    # 3/4 Top stone threshold surface (y=39..42)
    c.rect(3, 39, 28, 42, stn[4])
    c.hline(3, 28, 39, stn[5])
    # Front stone curb (y=43..44)
    c.rect(3, 43, 28, 44, stn[2])
    for jx in (9, 16, 23):
        c.vline(jx, 43, 44, stn[1])
        c.vline(jx, 39, 42, stn[3])

    # Stout Masonry Stone & Cast-Iron Furnace Body (x=4..27, y=12..40)
    # 1) 3/4 Domed/Stepped Top Masonry Shoulder Collar (x=5..26, y=11..19)
    c.poly([(5, 18), (7, 12), (12, 10), (19, 10), (24, 12), (26, 18), (24, 20), (7, 20)], stn[4], outline=kur[0])
    c.poly([(7, 16), (8, 12), (13, 11), (18, 11), (20, 15), (10, 17)], stn[5])
    c.hline(9, 16, 11, stn[6])

    # 2) Cast-Iron Exhaust Chimney Pipe rising from center of 3/4 top dome (x=11..20, y=2..14)
    # Cylindrical chimney shaft (x=11..20, y=5..14)
    c.outline_rect(11, 5, 20, 14, kur[0])
    for cx in range(12, 20):
        if cx <= 13:
            col = stl[5]
        elif cx <= 15:
            col = stl[4]
        elif cx <= 17:
            col = kur[4]
        else:
            col = kur[2]
        c.vline(cx, 6, 13, col)
    # Riveted base collar ring where chimney meets stone dome (y=13..14)
    c.outline_rect(10, 13, 21, 15, kur[0])
    c.hline(11, 20, 14, kur[3])
    c.px(12, 14, stl[6])
    c.px(16, 14, stl[5])
    c.px(19, 14, stl[4])
    # 3/4 Open Flanged Cast-Iron Chimney Rim at top (x=10..21, y=2..6) with hot flue glow!
    c.outline_rect(10, 2, 21, 6, kur[0])
    c.rect(11, 3, 20, 5, stl[4])
    c.hline(11, 18, 3, stl[6])
    # Open flue mouth showing glowing embers inside
    c.rect(12, 3, 19, 4, kur[1])
    c.hline(13, 17, 4, mpl[4])
    c.px(15, 4, aka[6])
    c.px(14, 3, mpl[3])

    # 3) Main Stone-Block Smelting Chamber Body (x=4..27, y=18..40)
    c.outline_rect(4, 18, 27, 40, kur[0])
    for y in range(19, 40):
        for x in range(5, 27):
            # Cylindrical-octagonal directional stone shading (top-left warm light)
            if x <= 8:
                col = stn[4] if y < 30 else stn[3]
            elif x <= 14:
                col = stn[4] if y < 24 else flg[3]
            elif x <= 21:
                col = flg[2]
            else:
                col = stn[1]
            c.px(x, y, col)

    # Dressed stone block mortar lines (staggered ashlar courses)
    for row_idx, my in enumerate((23, 27, 31, 35)):
        c.hline(5, 26, my, stn[1])
        offset = 4 if (row_idx % 2 == 0) else 0
        for mx in range(7 + offset, 26, 7):
            c.vline(mx, my - 3, my, stn[1])
            if mx + 1 < 25:
                c.px(mx + 1, my + 1, stn[5] if mx < 16 else stn[3])

    # Heavy Riveted Cast-Iron Tension Hoops wrapping the furnace (y=18..20 and y=37..39)
    for hy in (18, 37):
        c.outline_rect(3, hy, 28, hy + 2, kur[0])
        c.hline(4, 27, hy + 1, kur[3])
        c.hline(4, 14, hy + 1, stl[4])
        for rx in (6, 11, 16, 21, 25):
            c.px(rx, hy + 1, stl[6] if rx < 18 else stl[4])

    # Vertical iron side brackets at left & right edges
    c.vline(5, 21, 36, kur[3])
    c.vline(26, 21, 36, kur[1])

    # 4) Arched Cast-Iron Smelting Firebox & Blazing Orange Grate (x=8..23, y=23..37)
    # Thick iron arch surround
    c.poly([(8, 37), (8, 26), (11, 23), (20, 23), (23, 26), (23, 37)], kur[2], outline=kur[0])
    c.line(9, 26, 11, 24, stl[5])
    c.hline(12, 18, 24, stl[5])
    c.vline(9, 27, 36, stl[4])
    c.px(9, 28, stl[6])
    c.px(22, 28, stl[4])

    # Blazing incandescent orange-gold smelting fire inside grate (x=10..21, y=25..36)
    c.poly([(10, 36), (10, 27), (12, 25), (19, 25), (21, 27), (21, 36)], mpl[3])
    c.rect(11, 26, 20, 35, mpl[5])
    c.rect(11, 27, 19, 34, aka[6])
    c.rect(12, 28, 18, 34, aka[7])
    c.rect(13, 29, 17, 33, yel[5])
    c.rect(14, 30, 16, 32, wht[6])  # white-hot molten core!
    c.px(13, 27, yel[4])
    c.px(17, 27, yel[4])

    # Crisp dark cast-iron grate teeth silhouetted over the glowing fire!
    for gx in (12, 15, 18):
        c.vline(gx, 30, 36, kur[0])
    c.hline(10, 21, 33, kur[1])
    c.hline(10, 21, 36, kur[0])

    # Warm orange firelight spill onto the stone hearth apron right in front of the grate!
    c.rect(10, 40, 20, 41, aka[5])
    c.hline(12, 18, 40, aka[6])
    c.hline(14, 16, 40, yel[4])

    # Freshly smelted copper/gold ingot stacked on right corner of hearth apron (x=21..28, y=39..43)
    c.outline_rect(21, 39, 28, 43, dw[1])
    c.hline(22, 27, 40, aka[7])  # top gleaming copper ingot face
    c.px(22, 40, yel[5])
    c.hline(22, 27, 41, aka[5])
    c.hline(22, 27, 42, mpl[4])

    return c


# ---------------------------------------------------------------------------
# 6. fm-w03-min-crates.png — 32x32 (2x2, Class A)
# 광부 곡괭이·랜턴·다이너마이트 상자
# ---------------------------------------------------------------------------
def make_min_crates() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    ced = R["cedar"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    aka = R["aka"]
    wht = R["white"]
    strw = R["straw"]
    stl = R["steel"]
    kur = R["kuro"]

    # Ground contact shadow
    c.shadow_under(3, 29, 27, 29, dw[0])

    # 1) Main Wooden Mining Supply Crate (x=2..22, y=7..27)
    # 3/4 Top Plane of Crate (x=2..22, y=7..14): left half planked lid, right half open compartment with Dynamite!
    c.outline_rect(2, 7, 22, 27, dw[0])
    fill_timber(c, 3, 8, 12, 13, tone="cha", vertical=False, light_bias=2, seed=4)
    c.hline(3, 21, 8, cha[7])
    # Open dynamite compartment on top-right of crate (x=12..21, y=8..13)
    c.rect(12, 9, 20, 13, dw[1])
    # 3 Bundled Red Dynamite Sticks protruding slightly at 3/4 angle (x=13..20, y=5..13)
    for dx, top_y in ((13, 6), (16, 5), (19, 6)):
        c.outline_rect(dx - 1, top_y, dx + 2, 13, dw[0])
        c.vline(dx, top_y + 1, 12, red[4])
        c.vline(dx + 1, top_y + 1, 12, mpl[4])
        c.px(dx, top_y + 1, red[5])  # top paper cap highlight
        # Black/dark binding tape band across sticks
        c.hline(dx, dx + 1, 10, kur[1])
    # Curled pale hemp dynamite fuses sparking/curling at top!
    c.px(14, 4, strw[5])
    c.px(15, 3, strw[4])
    c.px(17, 3, strw[5])
    c.px(18, 2, yel[4])
    c.px(20, 4, strw[4])

    # Crate front rim bar (y=14)
    c.hline(3, 21, 14, cha[6])
    c.hline(3, 13, 14, cha[7])

    # Crate Front Elevation (x=3..21, y=15..26) with corner stiles, slats & diagonal brace
    fill_timber(c, 3, 15, 21, 26, tone="cha", vertical=False, light_bias=0, seed=8)
    c.hline(3, 21, 15, wod[2])  # rim shadow
    # Horizontal plank seams
    c.hline(5, 19, 19, wod[2])
    c.hline(5, 19, 23, wod[2])
    # Left & right vertical corner frame stiles
    fill_timber(c, 3, 15, 5, 26, tone="cha", vertical=True, light_bias=1)
    fill_timber(c, 19, 15, 21, 26, tone="cha", vertical=True, light_bias=0)
    c.vline(6, 15, 26, dw[2])
    c.vline(18, 15, 26, dw[2])
    # Red Danger / TNT diamond warning label painted on crate front (x=9..15, y=17..23)
    c.poly([(12, 17), (15, 20), (12, 23), (9, 20)], red[3], outline=dw[1])
    c.hline(11, 13, 20, yel[5])
    c.px(12, 19, yel[5])
    # Iron corner nails
    for nx, ny in ((4, 16), (20, 16), (4, 25), (20, 25)):
        c.px(nx, ny, stl[5])

    # 2) Brass & Glass Oil Lamp perched on top-left corner of crate (x=4..10, y=1..11)
    c.px(7, 1, cha[6])  # top ring
    c.outline_rect(5, 2, 9, 4, dw[1])
    c.hline(6, 8, 3, cha[7])
    # Glowing glass lamp chimney
    c.outline_rect(5, 4, 9, 8, dw[1])
    c.rect(6, 5, 8, 7, aka[6])
    c.rect(6, 5, 7, 7, yel[5])
    c.px(7, 6, wht[6])
    # Brass oil reservoir base resting on crate lid
    c.outline_rect(4, 8, 10, 11, dw[0])
    c.hline(5, 9, 9, cha[7])
    c.px(5, 9, yel[5])
    c.hline(5, 9, 10, cha[5])

    # 3) Coiled Hemp Rope resting in front-right foreground (x=17..29, y=20..30)
    c.ellipse(23, 25, 6.2, 4.3, dw[0])
    c.ellipse(23, 25, 5.2, 3.3, strw[3])
    # Concentric rope coil rings & sunlit top-left strands
    c.ellipse(23, 24.6, 4.6, 2.8, strw[4])
    c.hline(20, 25, 22, strw[5])
    c.hline(19, 26, 23, ced[5])
    c.hline(20, 26, 27, strw[2])
    # Hollow dark center of rope coil
    c.rect(21, 24, 25, 25, dw[0])
    c.hline(22, 24, 24, wod[2])
    # Loose rope tail sticking out front-left (x=15..18, y=27..29)
    c.outline_rect(15, 27, 18, 29, dw[0])
    c.hline(16, 17, 28, strw[5])

    # 4) Forged Iron Pickaxe leaning diagonally on right side (x=15..30, y=3..29)
    # Sturdy ash-oak handle angling from upper-right socket (25, 7) down-left to ground (16, 28)
    for step in range(22):
        hx = int(round(25 - step * 9 / 21.0))
        hy = 7 + step
        c.px(hx - 1, hy, dw[0])
        c.px(hx + 2, hy, dw[0])
        c.px(hx, hy, cha[7] if step < 12 else cha[6])
        c.px(hx + 1, hy, cha[4])
    c.hline(15, 17, 29, dw[0])
    # Wooden handle tip peeking above iron collar
    c.outline_rect(24, 4, 27, 7, dw[0])
    c.rect(25, 5, 26, 6, cha[7])

    # Curved Double-Pointed Forged Steel Pickaxe Head (x=18..30, y=5..13)
    # Left pick point curving left-upward (x=18..24, y=5..8)
    c.poly([(18, 6), (22, 5), (25, 7), (24, 9), (20, 8)], stl[4], outline=kur[0])
    c.line(19, 6, 23, 6, stl[6])
    c.px(18, 6, wht[5])  # sharp gleaming steel tip!
    # Right pick point curving right-downward (x=25..30, y=7..14)
    c.poly([(25, 7), (28, 8), (30, 13), (28, 13), (25, 9)], stl[3], outline=kur[0])
    c.line(26, 8, 29, 12, stl[5])
    c.px(30, 13, stl[6])
    # Central iron socket eye clamping around handle (x=23..27, y=6..10)
    c.outline_rect(23, 6, 27, 10, kur[0])
    c.rect(24, 7, 26, 9, kur[3])
    c.hline(24, 26, 7, stl[5])
    c.px(24, 7, stl[6])

    return c


# ---------------------------------------------------------------------------
# 7. fm-w03-min-gem.png — 32x32 (2x2, Class B)
# 광산 보랏빛 자수정 거대 정동석
# ---------------------------------------------------------------------------
def make_min_gem() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    pav = R["pavement"]
    kur = R["kuro"]
    rft = R["rooftile"]
    brk = R["brick"]
    pnk = R["pink"]
    nvy = R["navy"]
    cw = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]

    # Ground contact shadow
    c.ellipse(16, 27, 12.5, 3.3, kur[0])

    # 1) Outer Rugged Stone Geode Shell (3/4 top dome + thick broken rock bowl walls)
    c.poly([(3, 21), (3, 12), (7, 5), (15, 3), (24, 5), (28, 12), (28, 22), (23, 28), (9, 28)], stn[2], outline=kur[0])
    # Sunlit 3/4 top-left rough stone rind dome (y=4..11)
    c.poly([(5, 12), (8, 5), (15, 4), (23, 6), (20, 9), (8, 11)], stn[4])
    c.hline(10, 17, 5, stn[5])
    c.hline(8, 13, 6, stn[5])
    # Left thick rough rind wall
    c.poly([(4, 21), (4, 12), (7, 9), (8, 23), (6, 24)], stn[3])
    # Right & bottom shaded rough stone shell
    c.poly([(24, 7), (27, 12), (27, 22), (22, 27), (21, 10)], pav[1])
    c.poly([(8, 24), (23, 24), (22, 27), (9, 27)], stn[2])

    # 2) Concentric White Quartz / Chalcedony Agate Rim lining the cracked geode opening!
    c.poly([(6, 19), (6, 11), (10, 7), (21, 7), (25, 11), (25, 20), (21, 25), (10, 25)], gls[4], outline=kur[1])
    c.poly([(7, 19), (7, 11), (11, 8), (20, 8), (24, 12), (24, 19), (20, 24), (11, 24)], cw[5])
    # Bright white quartz druzy top-left rim highlights
    c.line(7, 12, 11, 8, wht[6])
    c.hline(11, 18, 8, wht[6])
    c.line(10, 24, 20, 24, cw[4])

    # 3) Deep Hollow Amethyst Crystal Cavity (x=8..23, y=9..23)
    c.poly([(8, 18), (8, 12), (11, 9), (20, 9), (23, 12), (23, 19), (19, 23), (12, 23)], rft[0])
    c.poly([(10, 18), (10, 12), (13, 10), (19, 10), (21, 13), (21, 18), (18, 21), (13, 21)], brk[0])

    # 4) Dazzling Multi-Faceted Violet Amethyst Crystal Prisms inside the hollow!
    # Helper to draw sharp 3-facet hexagonal amethyst crystal prism
    def crystal(x_tip: int, y_tip: int, x_l: int, x_r: int, y_base: int) -> None:
        xm = (x_l + x_r) // 2
        # Left sunlit orchid-lavender facet
        c.poly([(x_l, y_base), (x_tip, y_tip), (xm, y_base)], pnk[4])
        # Right rich violet-plum shaded facet
        c.poly([(xm, y_base), (x_tip, y_tip), (x_r, y_base)], pnk[2])
        # Deep indigo-violet outer right edge for crystal depth
        c.line(x_tip, y_tip, x_r, y_base, nvy[2])
        # Crisp bright top-left edge highlight
        c.line(x_l, y_base - 1, x_tip, y_tip, pnk[5])
        c.px(x_tip, y_tip, wht[6])

    # Back row crystal spires
    crystal(12, 10, 9, 14, 17)
    crystal(19, 10, 16, 22, 17)
    # Tall central hero amethyst prism!
    crystal(16, 9, 13, 19, 20)
    c.line(15, 11, 15, 18, pnk[5])
    c.line(16, 11, 16, 19, pnk[3])
    c.line(17, 12, 17, 19, rft[1])
    # Foreground left & right crystal points jutting inward from lower rim
    crystal(11, 14, 9, 14, 21)
    crystal(20, 14, 17, 22, 21)
    crystal(15, 16, 13, 18, 22)

    # Pure white 4-point star sparkles on crystal tips (no noisy speckles, crisp pixel craft!)
    c.px(16, 10, wht[6])
    c.px(15, 10, wht[6])
    c.px(12, 11, wht[6])
    c.px(20, 14, pnk[5])
    c.px(14, 21, nvy[4])  # cool periwinkle crystal bounce reflection

    # Two fallen amethyst & stone shards on ground at front-left & front-right
    c.outline_rect(3, 25, 7, 29, kur[0])
    c.rect(4, 26, 6, 28, pnk[3])
    c.px(4, 26, pnk[5])
    c.px(5, 26, wht[6])
    c.outline_rect(24, 25, 28, 28, kur[0])
    c.rect(25, 26, 27, 27, stn[3])
    c.px(25, 26, pnk[4])

    return c


# ---------------------------------------------------------------------------
# 8. fm-w03-min-lift.png — 48x48 (3x3, Class A)
# 갱도 목재 도르래 승강기 윈치
# ---------------------------------------------------------------------------
def make_min_lift() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    ced = R["cedar"]
    strw = R["straw"]
    kur = R["kuro"]
    asp = R["asphalt"]
    stl = R["steel"]
    aka = R["aka"]
    yel = R["yellow"]
    stn = R["stone"]

    # Ground contact shadow around timber mine-shaft collar
    c.shadow_under(4, 43, 44, 46, dw[0])

    # 1) Square Notched-Timber Mine Shaft Pit Collar on Ground (x=5..42, y=25..45)
    # Back horizontal log sill (x=7..40, y=25..29)
    c.outline_rect(7, 25, 40, 29, dw[0])
    fill_timber(c, 8, 26, 39, 27, tone="cha", light_bias=1, seed=3)
    c.hline(8, 39, 28, wod[2])

    # Deep Vertical Mine Shaft Abyss Opening (x=11..36, y=29..38)
    c.rect(11, 29, 36, 38, kur[0])
    c.rect(12, 30, 35, 37, asp[0])
    # Shaded subterranean rock wall & wooden ladder top peeking inside left shaft wall!
    c.rect(12, 29, 18, 37, asp[1])
    c.vline(13, 29, 37, wod[3])
    c.vline(17, 29, 37, wod[3])
    c.hline(14, 16, 31, cha[4])
    c.hline(14, 16, 35, cha[3])

    # Left & Right 3/4 Side Timber Sills flanking the shaft (x=6..11 and x=36..41, y=27..41)
    c.outline_rect(6, 27, 11, 40, dw[0])
    fill_timber(c, 7, 28, 10, 39, tone="cha", vertical=True, light_bias=1)
    c.vline(10, 28, 39, wod[2])
    c.outline_rect(36, 27, 41, 40, dw[0])
    fill_timber(c, 37, 28, 40, 39, tone="cha", vertical=True, light_bias=0)
    c.vline(37, 28, 39, cha[6])

    # 2) Rear A-Frame Struts & Top Timber Tie-Beam (giving strong 3D gantry volume!)
    # Left & right rear angled A-frame legs (y=7..27)
    c.poly([(9, 27), (10, 7), (13, 7), (12, 27)], wod[3], outline=dw[0])
    c.poly([(35, 27), (34, 7), (37, 7), (38, 27)], wod[2], outline=dw[0])

    # Upper 3/4 Top Cross Tie-Beam connecting the A-frames above the winch drum (x=7..40, y=3..9)
    c.outline_rect(7, 3, 40, 9, dw[0])
    fill_timber(c, 8, 4, 39, 6, tone="cha", light_bias=2, seed=6)
    c.hline(8, 39, 4, cha[7])  # visible 3/4 top face
    c.hline(8, 39, 7, cha[5])  # front face of upper tie-beam
    c.hline(8, 39, 8, wod[2])
    # Forged center guide pulley bracket hung under top beam (x=22..25, y=9..11)
    c.outline_rect(22, 9, 25, 11, kur[0])
    c.rect(23, 9, 24, 10, stl[5])

    # 3) Horizontal Winch Axle, Iron Ratchet Gear & Coiled Rope Drum (y=11..19)
    # Forged steel axle rod spanning x=5..43 at y=14..15
    c.outline_rect(5, 14, 43, 16, kur[0])
    c.hline(6, 42, 15, stl[4])
    c.hline(6, 20, 14, stl[6])

    # Cylindrical Timber Drum tightly wrapped in Coiled Hemp Rope (x=14..33, y=11..19)
    c.outline_rect(14, 11, 33, 19, dw[0])
    # Wooden drum flange cheeks on left (x=14..15) and right (x=32..33)
    c.rect(14, 10, 16, 20, dw[0])
    c.vline(15, 11, 19, cha[6])
    c.rect(31, 10, 33, 20, dw[0])
    c.vline(32, 11, 19, cha[5])
    # Iron toothed ratchet wheel beside right drum flange (x=33..34, y=11..19)
    c.vline(34, 11, 19, kur[1])
    for gy in (11, 13, 15, 17, 19):
        c.px(34, gy, stl[5])

    # 7 distinct vertical rope coils wound tightly around the winch drum (x=17..30, y=11..19)
    for rx in range(17, 31):
        coil_groove = (rx - 17) % 2 == 1
        c.px(rx, 11, dw[0])
        c.px(rx, 12, strw[5] if not coil_groove else strw[4])
        c.px(rx, 13, ced[5] if not coil_groove else strw[3])
        c.px(rx, 14, strw[4] if not coil_groove else strw[3])
        c.px(rx, 15, strw[3] if not coil_groove else strw[2])
        c.px(rx, 16, strw[3] if not coil_groove else strw[1])
        c.px(rx, 17, strw[2] if not coil_groove else strw[1])
        c.px(rx, 18, strw[1])
        c.px(rx, 19, dw[0])

    # Front A-Frame Vertical Timber Standards straddling left (x=8..12) and right (x=35..39)
    for px0, bias in ((8, 1), (35, 0)):
        c.outline_rect(px0, 7, px0 + 4, 38, dw[0])
        fill_timber(c, px0 + 1, 8, px0 + 3, 37, tone="cha", vertical=True, light_bias=bias)
        c.vline(px0 + 1, 8, 37, cha[6])
        # Forged iron axle bearing pillow-block plate at y=13..17
        c.outline_rect(px0, 13, px0 + 4, 17, kur[0])
        c.rect(px0 + 1, 14, px0 + 3, 16, kur[3])
        c.px(px0 + 2, 15, stl[6])

    # 4) Forged Iron Hand Crank Arm & Wooden Grip on right side (x=40..46, y=14..24)
    c.outline_rect(40, 14, 42, 23, kur[0])
    c.vline(41, 15, 22, stl[5])
    c.px(41, 15, stl[6])
    # Horizontal wooden hand grip jutting right (x=41..46, y=20..23)
    c.outline_rect(41, 20, 46, 23, dw[0])
    c.hline(42, 45, 21, cha[7])
    c.hline(42, 45, 22, cha[5])

    # 5) Taut Hoist Rope & Iron-Banded Ore Bucket emerging from the shaft! (x=19..29, y=19..38)
    # Taut vertical hemp rope from center of drum (x=23..24, y=19..24)
    c.vline(23, 19, 24, dw[1])
    c.vline(24, 19, 24, strw[5])
    c.vline(25, 19, 24, dw[1])
    # Iron swivel hook & arched bucket bail (x=19..29, y=23..28)
    c.px(24, 24, stl[6])
    c.hline(21, 27, 24, kur[0])
    c.hline(21, 27, 25, stl[5])
    c.vline(20, 25, 28, stl[5])
    c.vline(28, 25, 28, stl[4])
    c.vline(19, 25, 28, kur[0])
    c.vline(29, 25, 28, kur[0])

    # 3/4 Wooden & Iron-Hooped Ore Bucket filled with Gold & Copper Ore (x=19..29, y=27..38)
    c.outline_rect(19, 27, 29, 38, dw[0])
    # Brimming gold & copper ore inside 3/4 bucket mouth (y=27..30)
    c.rect(20, 27, 28, 30, aka[5])
    c.px(21, 27, yel[5])
    c.px(22, 28, cha[7])
    c.px(24, 27, aka[7])
    c.px(25, 28, yel[5])
    c.px(27, 28, aka[6])
    # Bucket wooden staves (y=31..37)
    fill_timber(c, 20, 31, 28, 37, tone="cha", vertical=True, light_bias=1)
    # Two dark iron bucket hoops (y=31 and y=36)
    c.hline(20, 28, 31, kur[3])
    c.px(21, 31, stl[5])
    c.hline(20, 28, 36, kur[2])
    c.px(21, 36, stl[4])

    # 6) Front Heavy Notched Log Shaft Curb in foreground (x=4..43, y=38..45)
    c.outline_rect(4, 38, 43, 45, dw[0])
    # Distinct 3/4 Top Face of front log sill (y=39..40)
    fill_timber(c, 5, 39, 42, 40, tone="cha", light_bias=2, seed=12)
    c.hline(5, 42, 39, cha[7])
    # Front Face of notched log sill (y=41..44)
    fill_timber(c, 8, 41, 39, 44, tone="cha", light_bias=0, seed=5)
    c.hline(8, 39, 44, wod[2])
    # Circular log end-grain rings on left (x=5..7) and right (x=40..42) notched ends + iron spikes
    c.rect(5, 40, 7, 44, ced[5])
    c.px(6, 42, cha[4])
    c.vline(8, 39, 44, dw[1])
    c.rect(40, 40, 42, 44, ced[4])
    c.px(41, 42, cha[4])
    c.vline(39, 39, 44, dw[1])
    c.px(10, 40, stl[6])
    c.px(37, 40, stl[5])
    # Small rock anchor stones at outer corners
    c.outline_rect(3, 42, 6, 45, kur[0])
    c.rect(4, 43, 5, 44, stn[3])
    c.outline_rect(41, 42, 44, 45, kur[0])
    c.rect(42, 43, 43, 44, stn[2])

    return c


# ---------------------------------------------------------------------------
# 9. fm-w03-min-sign.png — 32x32 (2x2, Class A)
# 광산 입구 해골·주의 목재 경고판
# ---------------------------------------------------------------------------
def make_min_sign() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    ced = R["cedar"]
    stn = R["stone"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    crm = R["cream"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]

    # Ground contact shadow & wedged mine rocks anchoring the post (x=6..25, y=24..30)
    c.ellipse(16, 28, 9.5, 2.5, dw[0])

    # Crooked / Leaning Timber Post (top x=14..18 at y=2..6, bottom shifting to x=13..17 at y=20..28)
    # Post top (3/4 visible angled end-grain cap!)
    c.outline_rect(14, 2, 19, 6, dw[0])
    c.rect(15, 3, 18, 4, ced[6])  # bright 3/4 top cut end-grain
    c.px(17, 3, ced[4])
    c.hline(15, 18, 5, cha[5])
    # Lower post shaft leaning 1px left below the sign (x=13..18, y=20..28)
    c.outline_rect(13, 20, 18, 28, dw[0])
    fill_timber(c, 14, 21, 16, 27, tone="cha", vertical=True, light_bias=1)
    c.vline(17, 21, 27, wod[2])  # visible 3/4 right side thickness of post

    # Wedged mine stones around post base (y=24..29)
    c.outline_rect(8, 25, 14, 29, kur[0])
    c.rect(9, 26, 13, 28, stn[4])
    c.hline(9, 12, 26, stn[5])
    c.outline_rect(17, 24, 23, 29, kur[0])
    c.rect(18, 25, 22, 28, stn[2])
    c.hline(18, 21, 25, stn[4])
    c.outline_rect(13, 26, 18, 30, kur[0])
    c.rect(14, 27, 17, 29, stn[3])

    # Weathered Wooden Warning Signboard nailed slightly askew (tilted 1px down toward right!)
    # Left half: y=6..20, Right half: y=7..21 (unmistakable crooked charm!)
    for x in range(3, 29):
        dy = 0 if x < 16 else 1
        yt = 6 + dy
        yb = 20 + dy
        # Chipped weathered notch on top-right edge (x=24..25) and split gap on bottom-left (x=7)
        if x in (24, 25):
            yt += 1
        c.px(x, yt - 1, dw[0])
        c.px(x, yb + 1, dw[0])
        # Visible 2px 3/4 top plank thickness of the signboard!
        c.px(x, yt, ced[5] if x < 20 else ced[4])
        c.px(x, yt + 1, cha[6] if x < 20 else cha[5])
        # Front weathered wood plank body
        for y in range(yt + 2, yb + 1):
            rel_y = y - (yt + 2)
            if rel_y in (4, 8):
                col = wod[2]  # horizontal plank seam
            else:
                col = ced[4] if (x + y) % 7 != 0 else cha[5]
                if x > 22:
                    col = ced[3]
            c.px(x, y, col)
    # Left & right vertical edges + 1px 3/4 right-side board thickness (x=28..29)
    c.vline(2, 6, 20, dw[0])
    c.vline(28, 8, 21, wod[2])
    c.vline(29, 7, 21, dw[0])

    # Painted Dark-Red Hazard Plaque Patch in center of board (x=6..25, y=9..19)
    c.outline_rect(6, 9, 25, 19, dw[1])
    c.rect(7, 10, 24, 18, mpl[1])
    # Yellow-and-red hazard corner stripes on left (x=7..8) and right (x=23..24)
    for hy in range(10, 19):
        stripe_col = yel[4] if (hy % 2 == 0) else red[3]
        c.px(7, hy, stripe_col)
        c.px(8, hy, yel[5] if (hy % 2 == 1) else mpl[3])
        c.px(23, hy, stripe_col)
        c.px(24, hy, mpl[2] if (hy % 2 == 0) else yel[3])

    # Crisp Pixel-Art White Skull & Crossbone Tips in center (x=10..21, y=10..18)
    # Crossed bone ends peeking diagonally at 4 corners behind skull
    for bx, by in ((10, 11), (11, 12), (21, 11), (20, 12), (10, 17), (11, 16), (21, 17), (20, 16)):
        c.px(bx, by, crm[5])
    c.px(10, 10, wht[6])
    c.px(21, 10, crm[4])
    c.px(10, 18, wht[6])
    c.px(21, 18, crm[4])

    # Rounded Skull Cranium (x=13..18, y=10..15) + Jaw/Teeth (x=14..17, y=16..17)
    c.rect(14, 10, 17, 15, wht[6])
    c.rect(13, 11, 18, 14, wht[6])
    c.vline(18, 11, 14, crm[4])  # subtle right-side skull shading
    c.px(17, 15, crm[4])
    # Two crisp 2x2 dark eye sockets
    c.rect(13, 12, 14, 13, kur[0])
    c.rect(17, 12, 18, 13, kur[0])
    # Dark nasal hollow
    c.px(15, 14, dw[0])
    c.px(16, 14, dw[0])
    # 3 distinct skull teeth along jaw (y=16..17)
    c.px(14, 16, wht[6])
    c.px(14, 17, crm[5])
    c.px(15, 16, dw[0])
    c.px(16, 16, wht[6])
    c.px(16, 17, crm[4])
    c.px(17, 16, dw[0])
    c.px(18, 16, crm[4])

    # Silver iron nail heads top & bottom pinning sign to post
    c.px(16, 8, stl[6])
    c.px(15, 20, stl[5])

    return c


# ---------------------------------------------------------------------------
# 10. fm-w03-min-rail-dc.png — 64x16 (4x1, Class C, decal=true)
# 광산 목재 침목·철제 선로(바닥) — Walkable horizontal narrow-gauge steel tracks
# ---------------------------------------------------------------------------
def make_min_rail_dc() -> Canvas:
    c = Canvas(4, 1)  # 64x16
    wod = R["wood"]
    flw = R["floorwood"]
    dw = R["darkwood"]
    stl = R["steel"]
    kur = R["kuro"]
    stn = R["stone"]
    sol = R["soil"]

    # Subtle crushed mine ballast pebbles tucked between ties (walkable low-contrast floor feel,
    # keeping y=0 and y=15 mostly transparent for organic decal blending on any floor)
    pebble_coords = [
        (6, 2), (7, 7), (6, 13), (14, 6), (15, 9), (14, 13),
        (22, 2), (23, 8), (22, 13), (30, 6), (31, 8), (30, 2),
        (38, 7), (39, 13), (46, 2), (47, 8), (54, 7), (55, 13), (62, 6), (63, 9),
    ]
    for idx, (px_x, px_y) in enumerate(pebble_coords):
        col = stn[2] if idx % 3 == 0 else (sol[2] if idx % 2 == 0 else stn[3])
        c.px(px_x, px_y, col)
        if px_x + 1 < 64 and idx % 2 == 0:
            c.px(px_x + 1, px_y, stn[1])

    # 8 Evenly Spaced Weathered Timber Ties (Sleepers) every 8px across 64px (seamless horizontal repeat!)
    for i in range(8):
        tx0 = i * 8 + 1  # 1..5, 9..13, ..., 57..61
        tx1 = tx0 + 4
        c.outline_rect(tx0, 1, tx1, 14, dw[1])
        for y in range(2, 13):
            for x in range(tx0 + 1, tx1):
                # Calm weathered wood tie shading (top-left gentle light)
                if x == tx0 + 1:
                    col = flw[3] if (y + i) % 5 != 0 else flw[4]
                elif x == tx0 + 2:
                    col = wod[4] if (y + i * 2) % 4 != 0 else flw[3]
                else:
                    col = wod[3]
                c.px(x, y, col)
        # 1px front/bottom thickness bevel of timber sleeper at y=13
        c.hline(tx0 + 1, tx1 - 1, 13, wod[2])

    # Two Parallel Narrow-Gauge Steel Rails spanning seamlessly x=0..63!
    # Upper rail (y=3..5) and Lower rail (y=10..12)
    for ry in (3, 10):
        c.hline(0, 63, ry, stl[5])      # sunlit upper edge of steel rail head
        c.hline(0, 63, ry + 1, stl[3])  # steel rail crown (calm walkable mid-steel)
        c.hline(0, 63, ry + 2, kur[1])  # crisp rail web underside shadow

    # Forged iron tie-plates & rail spikes where rails cross each sleeper
    for i in range(8):
        tx0 = i * 8 + 1
        for ry in (3, 10):
            # Tie plate flange pixels above and below rail on the wood tie
            c.px(tx0 + 1, ry - 1, kur[2])
            c.px(tx0 + 3, ry - 1, stl[4])  # spike head glint
            c.px(tx0 + 1, ry + 3, stl[3])
            c.px(tx0 + 3, ry + 3, kur[1])

    # Subtle bolted fishplate rail joints every 32px (x=15..16 and x=47..48)
    for jx in (15, 47):
        for ry in (3, 10):
            c.px(jx, ry, stl[4])
            c.px(jx + 1, ry, stl[6])
            c.px(jx, ry + 1, kur[3])

    return c


# ---------------------------------------------------------------------------
# Strict palette/alpha self-verification & 4x QA sheet builder
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w03-min-cart", 3, 2, "Class A", make_min_cart),
    ("fm-w03-min-ore-cu", 2, 2, "Class B", make_min_ore_cu),
    ("fm-w03-min-ore-au", 2, 2, "Class B", make_min_ore_au),
    ("fm-w03-min-beam", 4, 3, "Class A", make_min_beam),
    ("fm-w03-min-furn", 2, 3, "Class A", make_min_furn),
    ("fm-w03-min-crates", 2, 2, "Class A", make_min_crates),
    ("fm-w03-min-gem", 2, 2, "Class B", make_min_gem),
    ("fm-w03-min-lift", 3, 3, "Class A", make_min_lift),
    ("fm-w03-min-sign", 2, 2, "Class A", make_min_sign),
    ("fm-w03-min-rail-dc", 4, 1, "Class C (decal)", make_min_rail_dc),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite"
    uniq = {tuple(int(v) for v in row) for row in np.unique(opaque, axis=0)}
    assert (0, 0, 0) not in uniq, f"{name}: pure black #000000 forbidden"
    off = uniq - allowed_rgbs
    assert not off, f"{name}: off-palette RGBs {off}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 290
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 26, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM03 Farm Valley Ranch/Forest/Mine/Harbor - Batch fm03_b01 Country Mine & Ore Props (4x QA + 1x | farm-valley.json)",
        fill=(228, 236, 240, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 38, 46, 255),
            outline=(58, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (204 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 54, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 63, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 78, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 78, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(86, 98, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 52, 62, 255),
            outline=(88, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 242, 246, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(154, 168, 184, 255),
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
