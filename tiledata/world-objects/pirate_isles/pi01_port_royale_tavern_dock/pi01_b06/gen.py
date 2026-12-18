#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI01 batch pi01_b06.

Slug: pi01_port_royale_tavern_dock / Batch: pi01_b06
Title: 밀수품 시장·암시장 향신료·비단·보석·지도상인 가판 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm top-left daylight)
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

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "pirate-isles.json"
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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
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


def draw_wicker_basket(c: Canvas, cx: int, cy: int, rx: int, spice_ramp: list[RGBA]) -> None:
    st = R["straw"]
    cd = R["cedar"]
    dw = R["darkwood"]
    c.ellipse(cx, cy + 2, rx, 2.6, cd[2])
    c.ellipse(cx, cy + 1, rx, 2.5, st[2])
    for x in range(cx - rx + 1, cx + rx, 2):
        c.px(x, cy + 2, st[4])
    c.ellipse(cx, cy, rx - 0.5, 2.0, dw[2])
    h_cone = max(2, rx)
    for dy in range(h_cone + 1):
        y = cy - dy
        w_row = max(0, rx - 1 - int(dy * (rx - 1) / max(h_cone, 1)))
        for dx in range(-w_row, w_row + 1):
            if dx < -w_row // 3 or dy >= h_cone - 1:
                col = spice_ramp[min(len(spice_ramp) - 1, 4)]
            elif dx <= w_row // 3:
                col = spice_ramp[min(len(spice_ramp) - 1, 3)]
            else:
                col = spice_ramp[min(len(spice_ramp) - 1, 2)]
            c.px(cx + dx, y, col)
    c.px(cx - 1, cy - h_cone + 1, spice_ramp[min(len(spice_ramp) - 1, 5)])
    c.hline(cx - rx + 2, cx + rx - 2, cy + 2, st[3])


def draw_tattered_awning(
    c: Canvas,
    x_top0: int,
    x_top1: int,
    x_bot0: int,
    x_bot1: int,
    y_top: int,
    y_eave: int,
    stripe_w: int,
    ramps_cycle: list[list[RGBA]],
) -> None:
    span_y = max(1, y_eave - y_top)
    for y in range(y_top, y_eave + 1):
        t = (y - y_top) / span_y
        xl = int(round(x_top0 + (x_bot0 - x_top0) * t))
        xr = int(round(x_top1 + (x_bot1 - x_top1) * t))
        cx_row = 0.5 * (xl + xr)
        half_w = max(1.0, 0.5 * (xr - xl))
        for x in range(xl, xr + 1):
            norm = (x - cx_row) / half_w
            s_idx = int(math.floor((norm + 1.0) * ((x_bot1 - x_bot0) / (2.0 * stripe_w))))
            ramp = ramps_cycle[s_idx % len(ramps_cycle)]
            if y <= y_top + 1:
                shade = min(len(ramp) - 1, 5)
            elif t < 0.48:
                shade = min(len(ramp) - 1, 4 if norm < 0.35 else 3)
            elif t < 0.85:
                shade = 3 if norm < 0.25 else 2
            else:
                shade = 2
            c.px(x, y, ramp[shade])
    c.hline(x_top0, x_top1, y_top, R["cedar"][5])
    c.hline(x_bot0, x_bot1, y_eave, R["wood"][1])
    # Tattered pirate valance with irregular ragged notches
    for x in range(x_bot0, x_bot1 + 1):
        s_idx = ((x - x_bot0) // stripe_w) % len(ramps_cycle)
        ramp = ramps_cycle[s_idx]
        notch = (x * 5 + 3) % 7
        drop = 1 if notch == 0 else (3 if notch in (2, 3, 5) else 2)
        for dy in range(1, drop + 1):
            c.px(x, y_eave + dy, ramp[2 if dy < drop else 1])


# ---------------------------------------------------------------------------
# 1. pi-w01-mkt-spc (3x3 = 48x48, formClass B)
# Tattered crimson-and-cream striped awning stall displaying brimming baskets of saffron, cinnamon, and cloves.
# ---------------------------------------------------------------------------
def make_mkt_spc() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    mp = R["maple"]

    # Rear timber posts & shaded back shelf with coffee/spice jars
    c.rect(7, 13, 40, 23, dw[1])
    c.hline(8, 39, 19, wd[3])
    for jx, jcol in ((11, rd[3]), (17, yl[3]), (23, R["teal"][3]), (29, og[3]), (35, cr[4])):
        c.rect(jx, 15, jx + 2, 18, jcol)
        c.hline(jx, jx + 2, 14, yl[4])

    # 3/4 Counter top plane (y=21..30) and weathered front planks (y=31..42)
    c.poly([(5, 21), (42, 21), (44, 30), (3, 30)], cd[4])
    c.hline(5, 42, 21, cd[5])
    c.hline(3, 44, 30, wd[2])
    c.rect(4, 31, 43, 42, wd[3])
    c.hline(4, 43, 31, dw[2])
    for px0 in (11, 20, 28, 36):
        c.vline(px0, 32, 41, wd[2])
    c.hline(5, 42, 36, wd[2])
    # Crimson smuggler runner cloth over front center
    c.rect(17, 30, 30, 40, rd[2])
    c.frame(18, 31, 29, 38, yl[3])
    for tx in range(18, 30, 2):
        c.px(tx, 40, yl[4])

    # Brimming spice & coffee baskets on 3/4 counter top
    draw_wicker_basket(c, 12, 24, 4, og)   # Saffron
    draw_wicker_basket(c, 24, 24, 4, ch)   # Cinnamon bark
    draw_wicker_basket(c, 36, 24, 4, yl)   # Turmeric/ginger
    draw_wicker_basket(c, 10, 28, 4, mp)   # Cloves
    draw_wicker_basket(c, 22, 28, 4, rd)   # Chili spice
    # Tied cinnamon stick bundles & burlap coffee sack on front-right
    c.rect(31, 27, 39, 29, ch[4])
    c.hline(31, 39, 27, ch[6])
    c.vline(34, 27, 29, yl[4])
    c.vline(37, 27, 29, yl[4])

    # Burlap coffee sack leaning against front-left post
    c.ellipse(9, 41, 4, 3, cr[3])
    c.ellipse(9, 39, 3, 1.5, dw[3])

    # Front timber canopy posts
    c.rect(4, 13, 6, 42, wd[4])
    c.vline(4, 13, 42, cd[5])
    c.rect(41, 13, 43, 42, wd[3])
    c.vline(41, 13, 42, cd[4])

    # Tattered crimson-and-cream striped awning + canvas patch
    draw_tattered_awning(c, 6, 41, 2, 45, 3, 13, 4, [rd, cr])
    c.rect(28, 6, 33, 9, R["straw"][4])
    c.frame(28, 6, 33, 9, cd[2])

    c.shadow_under(4, 43, 43, 44, R["stone"][1])
    c.outline_silhouette(wd[0])
    c.px_if_opaque(11, 22, og[5])
    c.px_if_opaque(23, 34, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. pi-w01-mkt-jwl (3x2 = 48x32, formClass B)
# Velvet-draped black-market merchant booth glittering with pearl strands, gold ingots, and jeweler loupe.
# ---------------------------------------------------------------------------
def make_mkt_jwl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    rd = R["red"]
    mp = R["maple"]
    yl = R["yellow"]
    og = R["orange"]
    fl = R["foliage"]
    kn = R["kinari"]

    # 3/4 Dark mahogany booth table: top plane (y=7..17), velvet front skirt (y=18..28)
    c.poly([(6, 7), (41, 7), (44, 17), (3, 17)], mp[2])
    c.poly([(8, 8), (39, 8), (41, 16), (6, 16)], rd[1])
    c.hline(6, 41, 7, fw[4])
    c.hline(3, 44, 17, dw[2])

    # Carved mahogany legs at corners
    c.rect(4, 18, 7, 28, dw[3])
    c.vline(4, 18, 28, fw[3])
    c.rect(40, 18, 43, 28, dw[2])
    c.vline(40, 18, 28, wd[4])

    # Velvet front drape (crimson side swags + emerald center panel + gold fringe)
    c.rect(7, 18, 40, 26, rd[2])
    c.rect(16, 18, 31, 27, fl[2])
    c.frame(16, 18, 31, 26, yl[3])
    c.hline(7, 40, 18, mp[1])
    for fx in range(8, 40, 2):
        c.px(fx, 27 if (fx < 16 or fx > 31) else 28, yl[4])

    # Left: Stacked pyramid of gleaming gold bullion ingots (x=8..17, y=9..15)
    for ix, iy in ((8, 13), (13, 13), (10, 10)):
        c.rect(ix, iy, ix + 4, iy + 2, og[3])
        c.hline(ix, ix + 4, iy, yl[4])
        c.px(ix + 1, iy, yl[5])

    # Center: Black-velvet bust pad draped with double pearl necklace strands (x=19..29, y=8..15)
    c.poly([(20, 9), (28, 9), (29, 15), (19, 15)], R["navy"][0])
    for px0, py0 in ((21, 10), (22, 12), (24, 13), (26, 12), (27, 10), (22, 10), (24, 11), (26, 10)):
        c.px(px0, py0, kn[5])
    # Emerald & ruby pendant centerpiece
    c.px(24, 14, fl[5])

    # Right: Open ironbound jewel box overflowing with emeralds & rubies + brass loupe (x=31..40)
    c.rect(32, 6, 39, 9, dw[3])
    c.frame(32, 6, 39, 9, yl[3])
    c.rect(32, 10, 39, 14, wd[3])
    c.px(34, 11, fl[5])
    c.px(35, 12, fl[4])
    c.px(37, 11, rd[4])
    c.px(36, 12, yl[4])
    # Jeweler brass loupe & tweezers at front-left/right
    c.ellipse(16, 15, 1.6, 1.4, yl[4])
    c.px(16, 15, R["glass"][5])
    c.line(30, 14, 32, 16, yl[3])

    c.shadow_under(4, 43, 29, 29, R["stone"][1])
    c.outline_silhouette(dw[0])

    # Post-outline jewel, pearl & bullion specular glints
    c.px_if_opaque(11, 10, R["white"][6])
    c.px_if_opaque(24, 13, R["white"][6])
    c.px_if_opaque(24, 14, fl[6])
    c.px_if_opaque(34, 11, fl[6])
    c.px_if_opaque(37, 11, rd[5])
    c.px_if_opaque(16, 15, R["glass"][6])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w01-mkt-slk (3x2 = 48x32, formClass B)
# Timber bazaar stall stacked with rolled teal, crimson, and gold silk bolts and porcelain vases.
# ---------------------------------------------------------------------------
def make_mkt_slk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    tl = R["teal"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    bl = R["blue"]
    cw = R["coolwhite"]
    cr = R["cream"]

    # Raised rear timber rack posts (y=4..14)
    c.rect(6, 4, 8, 16, wd[3])
    c.rect(30, 4, 32, 16, wd[3])
    c.hline(6, 32, 6, cd[4])

    # 3/4 Timber stall table (top y=11..19, front & trestle legs y=20..28)
    c.poly([(5, 11), (42, 11), (44, 19), (3, 19)], cd[4])
    c.hline(5, 42, 11, cd[5])
    c.rect(4, 20, 43, 24, wd[3])
    c.hline(4, 43, 20, dw[2])
    c.rect(5, 25, 8, 28, wd[2])
    c.rect(22, 25, 25, 28, wd[2])
    c.rect(39, 25, 42, 28, wd[2])

    def draw_silk_bolt(x0: int, y0: int, length: int, ramp: list[RGBA], ribbon: RGBA) -> None:
        # Angled 3/4 cylindrical fabric bolt with visible spiral end on front-left
        c.rect(x0, y0, x0 + length, y0 + 3, ramp[3])
        c.hline(x0, x0 + length, y0, ramp[4])
        c.hline(x0, x0 + length, y0 + 3, ramp[2])
        c.vline(x0 + length // 2, y0, y0 + 3, ribbon)
        # Spiral fabric core end
        c.rect(x0 - 1, y0 + 1, x0 + 1, y0 + 3, cr[5])
        c.px(x0, y0 + 2, ramp[2])

    # Stacked pyramid of exotic East-Indies silk bolts (left & center)
    draw_silk_bolt(8, 14, 12, tl, yl[4])
    draw_silk_bolt(22, 14, 10, rd, yl[4])
    draw_silk_bolt(9, 10, 11, og, rd[3])
    draw_silk_bolt(21, 10, 10, bl, yl[4])
    draw_silk_bolt(13, 6, 12, rd, yl[5])
    draw_silk_bolt(14, 16, 12, yl, tl[3])

    # Unrolled lustrous turquoise-and-gold silk drape cascading over front-left edge
    c.poly([(7, 17), (16, 17), (15, 27), (6, 26)], tl[3])
    c.vline(8, 17, 26, tl[4])
    c.vline(12, 17, 26, tl[4])
    c.vline(10, 18, 26, tl[2])
    c.hline(6, 15, 26, yl[4])

    # Right side: Pair of blue-and-white trade porcelain vases (x=34..42, y=6..18)
    # Tall cobalt dragon vase
    c.ellipse(36.5, 14, 3, 3.5, cw[4])
    c.ellipse(36, 13.5, 2, 2.5, cw[5])
    c.rect(35, 8, 38, 10, cw[4])
    c.hline(35, 38, 8, bl[3])
    c.px(35, 13, bl[3])
    c.px(37, 14, bl[3])
    c.px(36, 15, bl[2])
    # Smaller celadon/porcelain ginger jar with gold lid
    c.ellipse(41, 16, 2.5, 2.2, cw[5])
    c.px(40, 16, bl[3])
    c.px(42, 16, bl[3])
    c.hline(40, 42, 13, yl[4])

    c.shadow_under(5, 42, 29, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(36, 12, R["white"][6])
    c.px_if_opaque(15, 7, rd[5])
    return c


# ---------------------------------------------------------------------------
# 4. pi-w01-mkt-fsh (3x2 = 48x32, formClass B)
# Slanted wet timber fishmonger table overflowing with silver tuna, red lobsters, and baskets of oysters.
# ---------------------------------------------------------------------------
def make_mkt_fsh() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    gl = R["glass"]
    cw = R["coolwhite"]
    st = R["steel"]
    nv = R["navy"]
    rd = R["red"]
    kn = R["kinari"]

    # Slanted wet driftwood trough table (top y=5..19, front wet apron & legs y=20..28)
    c.poly([(5, 5), (42, 5), (44, 19), (3, 19)], cd[3])
    c.rect(4, 20, 43, 24, wd[3])
    c.hline(3, 44, 19, cd[4])
    c.hline(4, 43, 20, dw[2])
    # Wet drip streaks down front apron
    for dx in (10, 18, 27, 36):
        c.vline(dx, 21, 23, gl[3])
    c.rect(5, 25, 8, 28, wd[2])
    c.rect(39, 25, 42, 28, wd[2])
    # Wooden brine bucket under table center
    c.rect(20, 23, 26, 28, cd[2])
    c.hline(20, 26, 25, st[2])
    c.hline(21, 25, 23, gl[4])

    # Crushed sea-ice bed filling slanted trough (x=6..41, y=7..18)
    c.poly([(7, 7), (40, 7), (42, 18), (5, 18)], gl[5])
    for iy in range(7, 18):
        for ix in range(6, 42):
            if c.get_alpha(ix, iy) == 255:
                v = (ix * 11 + iy * 7) % 6
                if v in (0, 1):
                    c.px(ix, iy, cw[5])
                elif v == 2:
                    c.px(ix, iy, gl[4])

    # Two plump silver-blue harbor tunas on left-center ice (x=7..23)
    for tx, ty in ((14, 10), (15, 15)):
        c.ellipse(tx, ty, 5.5, 2.2, st[4])
        c.hline(tx - 4, tx + 3, ty - 1, nv[3])
        c.hline(tx - 3, tx + 3, ty + 1, cw[5])
        # Forked tail fin on left
        c.px(tx - 6, ty - 1, nv[2])
        c.px(tx - 6, ty + 1, nv[2])
        c.px(tx - 5, ty, st[3])
        # Fish eye on right
        c.px(tx + 4, ty, dw[0])

    # Pair of bright crimson Caribbean spiny lobsters (x=24..34, y=8..17)
    for lx, ly in ((27, 10), (29, 15)):
        c.ellipse(lx, ly, 3.2, 1.6, rd[3])
        c.hline(lx - 2, lx + 2, ly - 1, rd[4])
        # Segmented tail & claws + antennae
        c.px(lx - 4, ly, rd[2])
        c.px(lx + 4, ly - 1, rd[3])
        c.px(lx + 4, ly + 1, rd[3])
        c.line(lx + 4, ly, lx + 6, ly - 1, R["orange"][4])

    # Right compartment & front-right basket brimming with grey-pearl oysters (x=34..42)
    for ox, oy in ((36, 9), (39, 10), (35, 13), (38, 13), (40, 15), (36, 16)):
        c.rect(ox, oy, ox + 1, oy + 1, R["stone"][3])
        c.px(ox, oy, kn[4])

    # Iron fish cleaver stuck into front-left corner block
    c.rect(5, 15, 8, 17, st[5])
    c.hline(3, 5, 16, wd[4])

    c.shadow_under(5, 42, 29, 29, R["stone"][1])
    c.outline_silhouette(wd[0])
    # Crisp ice & silver scale glints
    c.px_if_opaque(13, 10, R["white"][6])
    c.px_if_opaque(14, 15, R["white"][6])
    c.px_if_opaque(22, 12, R["white"][6])
    c.px_if_opaque(27, 9, rd[5])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w01-mkt-frt (3x2 = 48x32, formClass B)
# Thatched bamboo fruit stand heaped with golden pineapples, green coconuts, mangoes, and banana bunches.
# ---------------------------------------------------------------------------
def make_mkt_frt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["straw"]
    cd = R["cedar"]
    wd = R["wood"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    gn = R["green"]
    fl = R["foliage"]

    # Mini thatched palm-frond header brow + bamboo poles (y=3..9)
    c.rect(5, 6, 7, 28, st[3])
    c.rect(40, 6, 42, 28, st[3])
    c.poly([(6, 3), (41, 3), (44, 8), (3, 8)], st[4])
    for tx in range(4, 44, 2):
        c.vline(tx, 4, 8, st[3] if (tx % 4 == 0) else yl[3])
        c.px(tx, 9, st[2])
    c.hline(6, 41, 3, st[5])

    # Slanted bamboo crate display bed (y=11..22) + woven front apron (y=23..28)
    c.poly([(5, 11), (42, 11), (43, 22), (4, 22)], cd[3])
    c.rect(5, 23, 42, 26, st[2])
    for wx in range(6, 42, 3):
        c.hline(wx, wx + 1, 24, st[4])
    c.hline(4, 43, 22, st[4])
    c.vline(17, 11, 22, st[4])
    c.vline(30, 11, 22, st[4])

    # Bin 1 (Left x=6..16): Golden pineapples with emerald spiky leaf crowns
    for px0, py0 in ((9, 15), (14, 15), (8, 19), (13, 19)):
        c.ellipse(px0, py0, 2.2, 2.5, og[3])
        c.px(px0 - 1, py0 - 1, yl[4])
        c.px(px0 + 1, py0, og[4])
        # Spiky green crown
        c.px(px0, py0 - 3, fl[4])
        c.px(px0 - 1, py0 - 4, fl[5])
        c.px(px0 + 1, py0 - 4, fl[3])

    # Bin 2 (Center x=18..29): Husked green coconuts + 1 split white coconut & blush mangoes
    for cx0, cy0 in ((20, 14), (24, 14), (27, 15), (20, 19)):
        c.ellipse(cx0, cy0, 2.2, 2.0, gn[3])
        c.px(cx0 - 1, cy0 - 1, gn[4])
    # Split coconut showing bright white meat
    c.ellipse(24, 19, 2.3, 1.8, wd[3])
    c.ellipse(24, 19, 1.5, 1.1, R["white"][6])
    # Ripe mangoes
    for mx, my in ((27, 19), (28, 17)):
        c.ellipse(mx, my, 1.8, 1.4, og[4])
        c.px(mx - 1, my, rd[4])

    # Bin 3 (Right x=31..41): Curved golden banana bunches
    for bx, by in ((33, 13), (38, 13), (33, 18), (38, 18)):
        c.hline(bx - 1, bx + 2, by, yl[4])
        c.hline(bx, bx + 2, by + 1, yl[5])
        c.px(bx - 1, by - 1, gn[4])
        c.px(bx + 2, by + 2, og[3])

    c.shadow_under(5, 42, 29, 29, R["stone"][1])
    c.outline_silhouette(wd[0])
    return c


# ---------------------------------------------------------------------------
# 6. pi-w01-mkt-map (3x2 = 48x32, formClass B)
# Wood-and-canvas navigator stall displaying rolled charts, brass sextants, hourglasses, and telescopes.
# ---------------------------------------------------------------------------
def make_mkt_map() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    rd = R["red"]

    # 3/4 Navigator teak table (top y=9..19, X-trestle & canvas front y=20..28)
    c.poly([(8, 9), (42, 9), (44, 19), (6, 19)], fw[3])
    c.hline(8, 42, 9, fw[4])
    c.hline(6, 44, 19, dw[2])
    c.rect(8, 20, 42, 23, wd[3])
    # X-frame folding campaign legs + canvas pouch
    c.line(9, 21, 14, 28, wd[4])
    c.line(14, 21, 9, 28, wd[2])
    c.line(36, 21, 41, 28, wd[4])
    c.line(41, 21, 36, 28, wd[2])
    c.rect(17, 21, 33, 26, cr[2])
    c.hline(17, 33, 21, cr[4])
    # Compass emblem on front canvas skirt
    c.px(25, 23, rd[3])
    c.px(24, 24, yl[4])
    c.px(26, 24, yl[4])

    # Left: Oak barrel-tub standing beside/on left holding rolled parchment chart tubes (x=3..12, y=6..28)
    c.rect(3, 15, 10, 28, wd[3])
    c.vline(4, 15, 28, fw[4])
    c.hline(3, 10, 18, R["steel"][2])
    c.hline(3, 10, 25, R["steel"][2])
    c.ellipse(6.5, 15, 3.5, 1.5, dw[1])
    # Sticking-up rolled sea chart scrolls tied with red ribbons
    for sx, sy in ((4, 7), (7, 6), (9, 8)):
        c.rect(sx, sy, sx + 1, 15, cr[5])
        c.px(sx, sy, cr[6])
        c.hline(sx, sx + 1, sy + 4, rd[3])

    # Center on table: Unrolled parchment sea chart with teal island & red X/wax seal (x=13..27, y=10..18)
    c.poly([(14, 10), (26, 10), (27, 17), (13, 17)], cr[5])
    c.hline(14, 26, 10, cr[6])
    c.px(17, 13, tl[4])
    c.px(18, 13, tl[3])
    c.px(21, 14, tl[4])
    c.px(23, 12, rd[3])  # Wax seal / X mark
    c.line(16, 15, 22, 12, cd[2])  # Rhumb line

    # Right on table: Brass sextant, extendable spyglass telescope & twin-bulb hourglass (x=29..42)
    # Brass sextant arc
    c.poly([(29, 15), (33, 11), (34, 16)], yl[4])
    c.px(31, 14, dw[1])
    # Extendable brass & mahogany spyglass
    c.line(30, 17, 38, 15, yl[4])
    c.line(30, 18, 34, 17, fw[2])
    c.px(39, 15, gl[5])
    # Twin-globe hourglass at back-right
    c.rect(38, 8, 41, 13, gl[5])
    c.hline(38, 41, 8, yl[4])
    c.hline(38, 41, 13, yl[4])
    c.px(39, 10, og[4])
    c.px(40, 12, og[4])

    c.shadow_under(3, 42, 29, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(32, 12, R["white"][6])
    c.px_if_opaque(39, 15, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w01-mkt-rum (2x2 = 32x32, formClass B)
# Wheeled wooden port drink cart topped with rum jugs, lime basket, and wooden mugs.
# ---------------------------------------------------------------------------
def make_mkt_rum() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    rt = R["rooftile"]
    gn = R["green"]
    yl = R["yellow"]
    st = R["steel"]
    gl = R["glass"]

    # Partial rear wheel rim
    c.ellipse_ring(16, 20, 4.5, 4.0, wd[2], 32)

    # Top cargo on cart bed:
    # 1) Small iron-hooped rum barrel on left with brass tap (x=4..13, y=7..16)
    c.ellipse(8.5, 12, 4.5, 4.2, fw[3])
    c.ellipse(8, 11, 3.5, 3.0, fw[4])
    c.vline(6, 8, 15, st[2])
    c.vline(11, 8, 15, st[2])
    c.px(4, 13, yl[4])  # Brass spigot

    # 2) Twin glazed amber/sea-green rum demijohn jugs in center (x=13..20, y=6..16)
    c.ellipse(16, 13, 3.0, 3.2, rt[3])
    c.ellipse(15.5, 12.5, 1.8, 2.0, rt[5])
    c.rect(15, 8, 17, 10, rt[4])
    c.hline(15, 17, 7, cd[5])  # Cork stopper
    # Green glass sugarcane rum bottle
    c.rect(19, 10, 21, 16, gl[3])
    c.vline(19, 10, 16, gl[5])
    c.px(20, 8, gl[4])
    c.px(20, 7, cd[5])

    # 3) Wicker bowl of fresh green limes & wooden tasting mugs on right (x=21..27)
    c.ellipse(24, 15, 3, 1.8, R["straw"][3])
    c.px(23, 14, gn[4])
    c.px(25, 14, gn[5])
    c.px(24, 13, gn[4])
    # Wooden mug with rum foam
    c.rect(12, 13, 14, 16, cd[4])
    c.hline(12, 14, 13, R["cream"][5])

    # 3/4 Cart bed & side rails + push handle on right (y=15..20)
    c.poly([(3, 16), (25, 16), (27, 14), (5, 14)], cd[4])
    c.rect(3, 17, 26, 19, wd[3])
    c.hline(3, 26, 17, cd[5])
    c.line(26, 16, 29, 14, wd[4])
    c.line(26, 18, 29, 16, wd[2])

    # Left wooden support leg (x=5..6, y=20..28)
    c.rect(5, 20, 6, 28, wd[3])

    # Foreground spoked wooden wheel (cx=16, cy=23, r=5)
    c.ellipse(16, 23, 5, 5, st[2])
    c.ellipse(16, 23, 3.8, 3.8, wd[4])
    c.ellipse(16, 23, 2.4, 2.4, dw[1])
    c.hline(13, 19, 23, cd[4])
    c.vline(16, 20, 26, cd[4])
    c.px(16, 23, yl[4])

    c.shadow_under(5, 25, 29, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(15, 12, yl[5])
    c.px_if_opaque(19, 11, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 8. pi-w01-mkt-pot (2x2 = 32x32, formClass B)
# Driftwood port table showcasing pink coral branches, giant clam shells, and colored glass perfume flasks.
# ---------------------------------------------------------------------------
def make_mkt_pot() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    wd = R["wood"]
    pk = R["pink"]
    rd = R["red"]
    kn = R["kinari"]
    tl = R["teal"]
    rt = R["rooftile"]
    yl = R["yellow"]

    # Sun-bleached driftwood 3/4 table (top y=13..20, lashed legs y=21..28)
    c.poly([(4, 13), (27, 13), (29, 20), (2, 20)], cd[5])
    for py in (15, 18):
        c.hline(4, 28, py, cd[3])
    c.hline(4, 27, 13, cd[6])
    c.rect(3, 21, 28, 23, cd[3])
    # Crooked driftwood legs with rope lashings
    c.rect(4, 23, 6, 28, cd[4])
    c.rect(25, 23, 27, 28, cd[4])
    c.hline(4, 6, 24, R["straw"][4])
    c.hline(25, 27, 24, R["straw"][4])

    # Left: Branching vivid pink Caribbean staghorn coral (x=5..12, y=5..16)
    c.rect(7, 15, 10, 16, kn[3])
    c.line(8, 15, 8, 8, pk[3])
    c.line(9, 15, 9, 9, pk[2])
    c.line(8, 11, 5, 7, pk[4])
    c.line(8, 9, 6, 5, pk[5])
    c.line(9, 11, 12, 8, pk[4])
    c.line(9, 8, 11, 5, rd[4])

    # Center: Open fluted giant clam shell revealing mother-of-pearl & pearl (x=12..20, y=9..18)
    c.ellipse(16, 12, 4, 2.5, kn[4])  # Upper fluted shell valve standing open
    c.hline(13, 19, 10, kn[5])
    c.ellipse(16, 16, 4.2, 2.2, kn[4])  # Lower shell valve
    c.ellipse(16, 15.5, 3.0, 1.5, pk[4])  # Pink nacre interior
    c.rect(15, 15, 16, 16, R["white"][6])  # Lustrous giant pearl

    # Right: Turquoise & amber blown-glass perfume flasks (x=21..27, y=8..17)
    c.ellipse(23, 15, 2.0, 2.2, tl[3])
    c.px(22, 14, tl[5])
    c.px(23, 12, tl[4])
    c.px(23, 11, yl[4])

    c.ellipse(26, 16, 1.8, 1.8, rt[4])
    c.px(26, 14, rt[5])
    c.px(26, 13, yl[5])

    c.shadow_under(4, 27, 29, 29, R["stone"][1])
    c.outline_silhouette(wd[0])
    c.px_if_opaque(15, 15, R["white"][6])
    c.px_if_opaque(22, 14, R["white"][6])
    c.px_if_opaque(25, 15, rt[6])
    return c


# ---------------------------------------------------------------------------
# 9. pi-w01-mkt-cge (2x3 = 32x48, formClass B)
# Tall ornate domed brass tropical birdcage on tripod stand housing a bright green-and-gold parrot.
# ---------------------------------------------------------------------------
def make_mkt_cge() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    yl = R["yellow"]
    og = R["orange"]
    gn = R["green"]
    rd = R["red"]

    # Turned mahogany & brass tripod stand at bottom (y=30..44)
    c.rect(15, 28, 16, 38, fw[3])
    c.vline(15, 28, 38, fw[4])
    c.hline(14, 17, 33, yl[4])
    # Three cabriole tripod legs
    c.line(15, 38, 9, 44, fw[4])
    c.line(15, 39, 10, 44, wd[2])
    c.line(16, 38, 22, 44, fw[3])
    c.line(16, 39, 21, 44, wd[2])
    c.vline(16, 39, 43, wd[2])
    c.px(9, 44, yl[4])
    c.px(22, 44, yl[4])

    # Tall arched brass suspension shepherd-hook rising behind/left & curving over top (y=3..28)
    c.vline(7, 8, 34, wd[3])
    c.vline(6, 8, 34, fw[4])
    c.line(7, 34, 15, 36, wd[3])
    c.line(7, 8, 11, 4, yl[4])
    c.hline(11, 16, 4, yl[4])
    c.vline(16, 5, 7, yl[3])

    # Ornate Domed Brass Birdcage (x=10..23, y=8..28)
    # Dark interior silhouette behind brass bars so bright parrot pops clearly
    c.ellipse(16.5, 13, 5.5, 5.0, dw[1])
    c.rect(11, 13, 22, 25, dw[1])

    # Bright emerald-green, gold & scarlet tropical parrot perched inside on wooden bar
    c.hline(12, 21, 21, cd_col := R["cedar"][4])
    _ = cd_col
    # Parrot tail, body, wing, head & hooked beak
    c.line(16, 21, 15, 25, rd[4])
    c.line(17, 21, 16, 24, gn[3])
    c.ellipse(16.5, 18, 2.4, 3.0, gn[4])
    c.ellipse(16, 18, 1.5, 2.0, yl[4])  # Golden wing patch
    c.ellipse(17, 14.5, 1.8, 1.8, gn[5])  # Head
    c.px(19, 14, og[5])  # Curved beak
    c.px(19, 15, yl[3])
    c.px(17, 14, dw[0])  # Eye

    # Brass dome arch, vertical cage bars & circular brass base tray
    c.ellipse_ring(16.5, 13, 6.0, 5.2, yl[4], 48)
    c.rect(16, 7, 17, 8, yl[5])  # Crown ring
    for bx in (11, 13, 15, 18, 20, 22):
        y_top_bar = 10 if bx in (13, 15, 18, 20) else 13
        col_bar = yl[4] if bx < 18 else yl[3]
        c.vline(bx, y_top_bar, 25, col_bar)
    c.hline(10, 23, 15, yl[4])
    # Brass base tray & bottom finial tassel
    c.rect(10, 25, 23, 27, og[3])
    c.hline(10, 23, 25, yl[4])
    c.px(16, 28, yl[5])

    c.shadow_under(8, 23, 45, 45, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(13, 9, R["white"][6])
    c.px_if_opaque(16, 7, R["white"][6])
    c.px_if_opaque(11, 25, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. pi-w01-mkt-tnt (4x3 = 64x48, formClass C)
# Patched cream-canvas ship-sail shade canopy stretched over four lashed driftwood market poles.
# ---------------------------------------------------------------------------
def make_mkt_tnt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    cr = R["cream"]
    kn = R["kinari"]
    st = R["straw"]
    br = R["brick"]
    yl = R["yellow"]

    # Rear two driftwood spar poles (shorter y for 3/4 depth: x=11, 50, y=15..35)
    for rx_p in (11, 50):
        c.ellipse(rx_p + 1, 35, 3, 1.5, st[2])  # Rope-and-stone anchor base
        c.rect(rx_p, 15, rx_p + 2, 34, wd[3])
        c.vline(rx_p, 15, 34, cd[4])

    # Rear cross-rope & hanging maritime rope swag
    c.hline(12, 51, 16, st[3])

    # Front two tall driftwood poles + coiled rope bases (x=6, 55, y=15..43)
    for fx_p in (6, 55):
        c.ellipse(fx_p + 1, 43, 3.5, 1.8, st[3])
        c.hline(fx_p - 1, fx_p + 3, 42, st[4])
        c.rect(fx_p, 14, fx_p + 2, 42, cd[3])
        c.vline(fx_p, 14, 42, cd[5])
        c.vline(fx_p + 2, 14, 42, wd[2])
        # Hemp lashings near top
        c.hline(fx_p - 1, fx_p + 3, 16, st[4])
        c.hline(fx_p - 1, fx_p + 3, 17, st[2])

    # Hanging brass storm lantern under front-center sail spar
    c.vline(31, 16, 18, dw[2])
    c.rect(30, 19, 32, 22, yl[3])
    c.px(31, 23, wd[2])

    # 3/4 Billowing Ship-Sail Canvas Roof (top ridge x=9..54 at y=3, front eave x=3..60 at y=16)
    for y in range(3, 17):
        t = (y - 3) / 13.0
        xl = int(round(9 + (3 - 9) * t))
        xr = int(round(54 + (60 - 54) * t))
        # Slight catenary sag in middle of ridge/eave
        for x in range(xl, xr + 1):
            norm_x = (x - 31.5) / 28.0
            if y <= 4:
                col = cr[6] if norm_x < 0.2 else cr[5]
            elif t < 0.55:
                col = cr[5] if norm_x < 0.15 else cr[4]
            elif t < 0.85:
                col = cr[4] if norm_x < 0.0 else kn[3]
            else:
                col = cr[3]
            # Vertical stitched sail-panel seams every 9px
            if (x - xl) % 9 == 0 and xl + 2 < x < xr - 2:
                col = kn[2]
            c.px(x, y, col)

    # Stitched red-canvas & tan burlap patches sewn onto old ship sail
    c.poly([(16, 6), (24, 6), (23, 11), (15, 11)], br[4])
    c.hline(16, 24, 6, br[5])
    for sx in range(16, 24, 2):
        c.px(sx, 11, st[5])
    c.rect(41, 8, 48, 13, st[4])
    c.frame(41, 8, 48, 13, cd[3])

    # Brass sail grommet eyelets & ragged/roped front hem along y=15..18
    for gx in range(6, 59, 6):
        c.px(gx, 15, yl[4])
    for x in range(4, 60):
        sag = 1 if (12 < x < 28 or 35 < x < 51) else 0
        if (x * 3) % 11 == 0:
            sag += 1  # Tattered canvas flap
        for dy in range(1, sag + 2):
            c.px(x, 16 + dy, cr[2] if dy == sag + 1 else cr[3])

    # Spar finials poking out at four corners + diagonal guy-rope stubs
    for cx_f in (9, 53):
        c.rect(cx_f, 2, cx_f + 1, 3, cd[5])
    c.line(3, 16, 1, 20, st[3])
    c.line(60, 16, 62, 20, st[3])

    c.shadow_under(4, 11, 44, 45, R["stone"][1])
    c.shadow_under(53, 59, 44, 45, R["stone"][1])
    c.outline_silhouette(wd[0])

    # Glowing ship lantern flame post-outline
    c.px_if_opaque(31, 20, yl[5])
    c.px_if_opaque(31, 21, R["rooftile"][6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w01-mkt-spc", 3, 3, "formClass B", make_mkt_spc),
    ("pi-w01-mkt-jwl", 3, 2, "formClass B", make_mkt_jwl),
    ("pi-w01-mkt-slk", 3, 2, "formClass B", make_mkt_slk),
    ("pi-w01-mkt-fsh", 3, 2, "formClass B", make_mkt_fsh),
    ("pi-w01-mkt-frt", 3, 2, "formClass B", make_mkt_frt),
    ("pi-w01-mkt-map", 3, 2, "formClass B", make_mkt_map),
    ("pi-w01-mkt-rum", 2, 2, "formClass B", make_mkt_rum),
    ("pi-w01-mkt-pot", 2, 2, "formClass B", make_mkt_pot),
    ("pi-w01-mkt-cge", 2, 3, "formClass B", make_mkt_cge),
    ("pi-w01-mkt-tnt", 4, 3, "formClass C", make_mkt_tnt),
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
    cols, rows = 5, 2
    cell_w, cell_h = 336, 424
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (19, 25, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI01 Port Royale Tavern & Dock - Batch pi01_b06 Smuggler Market Stalls (4x QA | pirate-isles.json)",
        fill=(238, 232, 218, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 37, 50, 255),
            outline=(68, 82, 102, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 324
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 54, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 65, 80, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 88, 106, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 88, 106, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(102, 118, 138, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 48, 62, 255), outline=(112, 128, 148, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(240, 236, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(166, 180, 196, 255))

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

    verify_against_catalog("pi01_b06", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
