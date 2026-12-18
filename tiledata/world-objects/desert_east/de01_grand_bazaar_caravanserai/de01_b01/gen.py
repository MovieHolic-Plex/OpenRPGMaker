#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE01 batch de01_b01.

Slug: de01_grand_bazaar_caravanserai / Batch: de01_b01
Title: 향신료·차·말린과일 사막 대바자르 천막 노점 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm top-left sunlight)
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

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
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


def draw_spice_basket(c: Canvas, cx: int, cy: int, rx: int, spice_ramp: list[RGBA]) -> None:
    """Draw a 3/4 woven wicker basket brimming with a conical sunlit spice mound."""
    st = R["straw"]
    cd = R["cedar"]
    dw = R["darkwood"]
    # Basket front belly & rim
    c.ellipse(cx, cy + 2, rx, 3, cd[2])
    c.ellipse(cx, cy + 1, rx, 3, st[2])
    for x in range(cx - rx + 1, cx + rx, 2):
        c.px(x, cy + 3, cd[1])
        c.px(x, cy + 2, st[4])
    c.ellipse(cx, cy, rx, 2.5, dw[2])
    # Conical spice pyramid rising above basket rim
    h_cone = rx + 1
    for dy in range(h_cone + 1):
        y = cy - dy
        w_row = max(0, rx - 1 - int(dy * (rx - 1) / max(h_cone, 1)))
        for dx in range(-w_row, w_row + 1):
            x = cx + dx
            # Top-left sunlit shading
            if dx < -w_row // 3 or dy >= h_cone - 1:
                col = spice_ramp[min(len(spice_ramp) - 1, 4)]
            elif dx <= w_row // 3:
                col = spice_ramp[3]
            else:
                col = spice_ramp[2]
            c.px(x, y, col)
    # Granular spice texture speckles
    c.px(cx - 1, cy - h_cone + 1, spice_ramp[min(len(spice_ramp) - 1, 5)])
    c.px(cx - 2, cy - 2, spice_ramp[min(len(spice_ramp) - 1, 5)])
    c.px(cx + 2, cy - 1, spice_ramp[1])
    # Basket front lip highlight
    c.hline(cx - rx + 2, cx + rx - 2, cy + 2, st[3])


def draw_striped_awning(
    c: Canvas,
    x_top0: int,
    x_top1: int,
    x_bot0: int,
    x_bot1: int,
    y_top: int,
    y_eave: int,
    stripe_w: int,
    ramps_cycle: list[list[RGBA]],
    tassel_col: RGBA,
) -> None:
    """Draw a 3/4 sloped bazaar awning with visible top roof plane and scalloped valance."""
    ink = R["ink"][1]
    span_y = max(1, y_eave - y_top)
    for y in range(y_top, y_eave + 1):
        t = (y - y_top) / span_y
        xl = int(round(x_top0 + (x_bot0 - x_top0) * t))
        xr = int(round(x_top1 + (x_bot1 - x_top1) * t))
        for x in range(xl, xr + 1):
            # Perspective stripe index mapped back toward ridge center
            cx_row = 0.5 * (xl + xr)
            half_w = max(1.0, 0.5 * (xr - xl))
            norm = (x - cx_row) / half_w  # -1..1
            s_idx = int(math.floor((norm + 1.0) * ((x_bot1 - x_bot0) / (2.0 * stripe_w))))
            ramp = ramps_cycle[s_idx % len(ramps_cycle)]
            # Warm top-left light across roof plane
            if y <= y_top + 1:
                shade = min(len(ramp) - 1, 5)
            elif t < 0.45:
                shade = min(len(ramp) - 1, 4 if norm < 0.35 else 3)
            elif t < 0.85:
                shade = 3 if norm < 0.3 else 2
            else:
                shade = 2
            c.px(x, y, ramp[shade])
    # Ridge timber bar
    c.hline(x_top0, x_top1, y_top, R["cedar"][5])
    c.hline(x_top0, x_top1, y_top + 1, R["cedar"][3])
    # Eave seam
    c.hline(x_bot0, x_bot1, y_eave, ink)
    # Scalloped front valance (3px drop with tassels)
    for x in range(x_bot0, x_bot1 + 1):
        s_idx = ((x - x_bot0) // stripe_w) % len(ramps_cycle)
        ramp = ramps_cycle[s_idx]
        mod = (x - x_bot0) % stripe_w
        drop = 3 if (1 <= mod <= stripe_w - 2) else 2
        for dy in range(1, drop + 1):
            c.px(x, y_eave + dy, ramp[2 if dy < drop else 1])
        if mod == stripe_w // 2:
            c.px(x, y_eave + drop + 1, tassel_col)


# ---------------------------------------------------------------------------
# 1. de-w01-bzr-spc (4x3 = 64x48, Class A)
# Striped crimson-and-gold awning bazaar stall showcasing mounds of saffron, turmeric, and paprika in woven baskets.
# ---------------------------------------------------------------------------
def make_bzr_spc() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    mp = R["maple"]
    gn = R["green"]

    # Rear timber posts & dark stall interior backdrop
    c.rect(8, 13, 55, 25, dw[1])
    c.rect(8, 13, 10, 26, wd[2])
    c.rect(53, 13, 55, 26, wd[2])
    # Rear spice shelf jars inside stall shadow
    for sx, col_jar in ((14, rd[3]), (20, yl[3]), (26, og[3]), (36, R["teal"][3]), (42, cr[4]), (48, rd[4])):
        c.rect(sx, 17, sx + 3, 21, col_jar)
        c.hline(sx, sx + 3, 16, yl[4])

    # 3/4 Counter box: top plane y=22..32, front facade y=33..43
    c.poly([(6, 22), (57, 22), (59, 32), (4, 32)], cd[4])
    c.hline(6, 57, 22, cd[5])
    c.hline(4, 59, 32, cd[2])
    # Counter front elevation
    c.rect(5, 33, 58, 43, wd[3])
    c.hline(5, 58, 33, dw[2])
    c.hline(5, 58, 43, dw[1])
    # Carved wooden side panels on counter front
    c.rect(8, 35, 19, 41, wd[4])
    c.frame(8, 35, 19, 41, wd[2])
    c.rect(44, 35, 55, 41, wd[4])
    c.frame(44, 35, 55, 41, wd[2])
    # Ornate crimson & gold Persian runner draped over center front of counter
    c.rect(23, 31, 40, 42, rd[2])
    c.frame(24, 32, 39, 40, yl[3])
    c.rect(26, 34, 37, 38, rd[3])
    for tx in range(24, 40, 3):
        c.px(tx, 42, yl[4])
    c.px(31, 36, yl[4])
    c.px(32, 36, R["teal"][4])

    # Six woven spice baskets in 2 staggered rows on the 3/4 counter top plane
    draw_spice_basket(c, 15, 25, 5, yl)   # Turmeric (bright gold)
    draw_spice_basket(c, 31, 25, 5, rd)   # Paprika (crimson)
    draw_spice_basket(c, 47, 25, 5, gn)   # Cardamom (green)
    draw_spice_basket(c, 12, 30, 5, og)   # Saffron (vivid orange)
    draw_spice_basket(c, 26, 30, 5, mp)   # Sumac (deep ruby)
    draw_spice_basket(c, 40, 30, 5, yl)   # Curry gold
    draw_spice_basket(c, 52, 30, 4, rd)   # Chili red

    # Small overflow burlap spice sack at front-left base
    c.ellipse(8, 42, 4, 3, cr[3])
    c.ellipse(8, 40, 3, 1.5, og[4])

    # Front timber canopy posts
    c.rect(5, 15, 7, 43, wd[4])
    c.vline(5, 15, 43, cd[5])
    c.vline(7, 15, 43, wd[2])
    c.rect(56, 15, 58, 43, wd[3])
    c.vline(56, 15, 43, cd[4])
    c.vline(58, 15, 43, wd[1])

    # Striped crimson, gold, and cream awning roof (y=3..14) + valance
    draw_striped_awning(c, 7, 56, 3, 60, 3, 14, 5, [rd, yl, cr], yl[4])

    c.shadow_under(5, 58, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline warm brass scoop & lantern glints
    c.px_if_opaque(14, 28, yl[5])
    c.px_if_opaque(28, 28, yl[5])
    c.px_if_opaque(31, 36, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. de-w01-bzr-tea (4x3 = 64x48, Class A)
# Teal-canopy Silk Road tea merchant booth lined with painted spice tins and gleaming brass samovars.
# ---------------------------------------------------------------------------
def make_bzr_tea() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    bl = R["blue"]

    # Back cabinet & tea tin shelves under canopy
    c.rect(8, 14, 55, 25, dw[2])
    c.hline(9, 54, 19, cd[3])
    c.hline(9, 54, 24, cd[3])
    # Painted tea & spice tins on upper & lower shelves
    tin_specs = [
        (11, 15, tl), (16, 15, rd), (21, 15, bl), (26, 15, yl), (31, 15, tl), (36, 15, rd),
        (12, 20, og), (18, 20, tl), (24, 20, rd), (30, 20, bl), (36, 20, cr),
    ]
    for tx, ty, tr in tin_specs:
        c.rect(tx, ty, tx + 3, ty + 3, tr[3])
        c.vline(tx, ty, ty + 3, tr[4])
        c.hline(tx, tx + 3, ty, yl[4])
        c.px(tx + 1, ty + 2, cr[5])

    # 3/4 Counter top plane (y=24..32) and turquoise-inlaid cedar front (y=33..43)
    c.poly([(6, 24), (57, 24), (59, 32), (4, 32)], cd[4])
    c.hline(6, 57, 24, cd[5])
    c.rect(5, 33, 58, 43, wd[3])
    c.hline(5, 58, 33, dw[2])
    for px0 in (9, 22, 35, 47):
        c.rect(px0, 35, px0 + 8, 41, tl[2])
        c.frame(px0, 35, px0 + 8, 41, cd[4])
        c.px(px0 + 4, 38, yl[4])

    # Open wooden tea caddies on left of counter top showing green & black tea leaves
    for bx, leaf_r in ((10, R["moss"]), (19, R["cha"]), (28, R["foliage"])):
        c.rect(bx, 26, bx + 6, 30, wd[2])
        c.frame(bx, 26, bx + 6, 30, cd[5])
        c.rect(bx + 1, 27, bx + 5, 29, leaf_r[2])
        c.px(bx + 2, 27, leaf_r[4])

    # Brass tea tray with delicate glass/porcelain cups in center-right (x=36..44, y=27..31)
    c.ellipse(40, 29, 4.5, 2, yl[3])
    for cx_cup in (38, 40, 42):
        c.rect(cx_cup, 27, cx_cup + 1, 29, cr[6])
        c.px(cx_cup, 28, og[3])

    # Large gleaming Brass Samovar on right side of counter (x=45..54, y=16..31)
    c.rect(48, 29, 51, 31, yl[2])
    c.hline(46, 53, 31, yl[3])
    c.ellipse(49.5, 24, 4, 4.5, yl[3])
    c.ellipse(48.5, 23, 2.5, 3, yl[4])
    # Samovar handles, tap spigot, and crown teapot
    c.vline(44, 22, 25, yl[2])
    c.vline(55, 22, 25, yl[2])
    c.px(47, 27, og[2])
    c.rect(48, 17, 51, 19, yl[4])
    c.ellipse(49.5, 16, 2, 1.5, og[4])

    # Front timber canopy posts
    c.rect(5, 14, 7, 43, wd[4])
    c.vline(5, 14, 43, cd[5])
    c.rect(56, 14, 58, 43, wd[3])
    c.vline(56, 14, 43, cd[4])

    # Hanging mini brass lanterns under awning corners
    for lx in (10, 53):
        c.vline(lx, 15, 17, dw[2])
        c.rect(lx - 1, 18, lx + 1, 20, yl[3])

    # Teal, cream, and gold striped canopy roof (y=3..14)
    draw_striped_awning(c, 7, 56, 3, 60, 3, 14, 5, [tl, cr, tl, yl], yl[4])

    c.shadow_under(5, 58, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline warm brass & lantern glints
    c.px_if_opaque(48, 22, R["white"][6])
    c.px_if_opaque(49, 23, yl[5])
    c.px_if_opaque(49, 17, yl[5])
    c.px_if_opaque(10, 19, yl[5])
    c.px_if_opaque(53, 19, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. de-w01-bzr-frt (3x3 = 48x48, Class A)
# Sunlit sandstone-and-wood fruit stand piled high with crimson pomegranates, figs, and golden dates.
# ---------------------------------------------------------------------------
def make_bzr_frt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    rd = R["red"]
    pk = R["pink"]
    mp = R["maple"]
    og = R["orange"]
    yl = R["yellow"]

    # Compact upper sun-shade header & support posts
    c.rect(5, 10, 7, 36, wd[4])
    c.rect(40, 10, 42, 36, wd[3])
    draw_striped_awning(c, 6, 41, 3, 44, 3, 10, 4, [og, cr], rd[3])

    # Stepped sandstone plinth base (y=34..43)
    c.rect(4, 34, 43, 43, cr[3])
    c.hline(4, 43, 34, cr[5])
    c.hline(4, 43, 35, cr[4])
    c.hline(4, 43, 43, cr[1])
    for bx in (14, 24, 34):
        c.vline(bx, 35, 42, cr[2])
    c.hline(4, 43, 39, cr[2])

    # Upper & lower tilted cedar fruit crate tiers (y=14..33)
    c.rect(6, 15, 41, 23, wd[3])
    c.frame(6, 15, 41, 23, cd[4])
    c.vline(18, 15, 23, cd[4])
    c.vline(29, 15, 23, cd[4])

    c.rect(4, 24, 43, 33, wd[3])
    c.frame(4, 24, 43, 33, cd[5])
    c.vline(17, 24, 33, cd[4])
    c.vline(30, 24, 33, cd[4])

    # Upper-left bin: Crimson Pomegranates (x=7..17, y=14..22)
    for px0, py0 in ((9, 16), (13, 16), (15, 19), (8, 19), (12, 20)):
        c.ellipse(px0, py0, 2, 2, rd[3])
        c.px(px0 - 1, py0 - 1, rd[5])
        c.px(px0, py0 - 2, yl[4])

    # Upper-center bin: Purple/Pink Figs (x=19..28, y=14..22)
    for fx, fy in ((21, 16), (25, 16), (27, 19), (20, 20), (24, 20)):
        c.ellipse(fx, fy, 2, 2, mp[2])
        c.px(fx, fy - 1, pk[3])
        c.px(fx, fy - 2, R["foliage"][4])

    # Upper-right bin: Golden Dates (x=30..40, y=14..22)
    for dx0, dy0 in ((32, 16), (35, 16), (38, 17), (31, 19), (34, 20), (38, 20)):
        c.ellipse(dx0, dy0, 2, 1.4, og[3])
        c.px(dx0 - 1, dy0, yl[4])

    # Lower-left bin: Split & whole ruby pomegranates (x=5..16, y=24..32)
    for px0, py0 in ((7, 26), (11, 26), (14, 27), (7, 30), (14, 30)):
        c.ellipse(px0, py0, 2.2, 2.2, rd[2])
        c.px(px0 - 1, py0 - 1, rd[4])
    # Split open pomegranate showing ruby seeds & cream rind
    c.ellipse(11, 30, 2.5, 2, cr[5])
    c.ellipse(11, 30, 1.5, 1.2, rd[3])
    c.px(11, 30, pk[5])

    # Lower-center bin: Amber Honey Dates mound (x=18..29, y=24..32)
    c.rect(19, 25, 28, 31, R["floorwood"][2])
    for dx0, dy0 in ((20, 26), (23, 25), (26, 26), (21, 28), (25, 28), (20, 30), (24, 30), (27, 30)):
        c.hline(dx0, dx0 + 1, dy0, og[4])
        c.px(dx0, dy0, yl[4])

    # Lower-right bin: Fresh Green & Purple Figs (x=31..42, y=24..32)
    for fx, fy, col_a, col_b in (
        (33, 26, R["moss"][3], R["moss"][5]),
        (37, 26, mp[2], pk[4]),
        (40, 27, R["moss"][3], R["moss"][5]),
        (33, 30, mp[3], pk[4]),
        (37, 30, R["moss"][4], yl[4]),
        (40, 30, mp[2], pk[3]),
    ):
        c.ellipse(fx, fy, 2, 2, col_a)
        c.px(fx - 1, fy - 1, col_b)

    # Front woven palm-leaf basket of dates sitting on ground at right (x=32..42, y=38..44)
    draw_spice_basket(c, 37, 41, 5, og)

    c.shadow_under(4, 43, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 4. de-w01-bzr-sck (2x2 = 32x32, Class B)
# Cluster of four rolled burlap bazaar sacks brimming with vibrant red, yellow, and orange spices.
# ---------------------------------------------------------------------------
def make_bzr_sck() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    cr = R["cream"]
    cd = R["cedar"]
    st = R["straw"]
    yl = R["yellow"]
    rd = R["red"]
    og = R["orange"]
    gn = R["green"]

    def draw_sack(cx: int, y_top: int, y_bot: int, rx: int, spice: list[RGBA], scoop: bool = False) -> None:
        # Plump burlap sack body
        mid_y = (y_top + y_bot) // 2 + 1
        c.ellipse(cx, mid_y + 1, rx, (y_bot - y_top) * 0.48, cd[2])
        c.ellipse(cx - 1, mid_y, rx - 1, (y_bot - y_top) * 0.42, cr[3])
        c.ellipse(cx - 2, mid_y - 1, max(2, rx - 3), (y_bot - y_top) * 0.3, cr[4])
        # Burlap cross-stitch lines
        c.vline(cx + rx - 3, y_top + 4, y_bot - 2, cd[1])
        for sy in range(y_top + 5, y_bot - 2, 2):
            c.px(cx + rx - 4, sy, st[3])
        # Rolled burlap collar cuff
        c.ellipse(cx, y_top + 2, rx, 3, st[3])
        c.ellipse(cx, y_top + 1, rx - 1, 2.5, cr[5])
        c.ellipse(cx, y_top + 1, rx - 2, 1.8, cd[1])
        # Conical overflowing spice mound
        for dy in range(4):
            y = y_top + 1 - dy
            w_row = max(1, rx - 2 - dy)
            for dx in range(-w_row, w_row + 1):
                shade = 5 if (dx < 0 and dy >= 2) else (4 if dx <= 1 else 2)
                c.px(cx + dx, y, spice[min(len(spice) - 1, shade)])
        if scoop:
            # Tiny cedar spice scoop stuck into mound
            c.line(cx + 2, y_top - 1, cx + 5, y_top - 4, cd[5])
            c.px(cx + 1, y_top, cd[4])

    # Back two sacks (turmeric yellow left, paprika crimson right)
    draw_sack(10, 6, 21, 6, yl, scoop=False)
    draw_sack(21, 7, 22, 6, rd, scoop=False)
    # Front two sacks (saffron orange front-left with wooden scoop, green pistachio/herb front-right)
    draw_sack(9, 14, 28, 6, og, scoop=True)
    draw_sack(21, 15, 29, 6, gn, scoop=False)

    c.shadow_under(4, 27, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 5. de-w01-bzr-scl (2x2 = 32x32, Class B)
# Low wooden merchant stand holding a twin-pan polished brass spice balance and stacked weights.
# ---------------------------------------------------------------------------
def make_bzr_scl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]

    # 3/4 Low carved cedar merchant table (top plane y=17..22, front apron & legs y=23..29)
    c.poly([(4, 17), (27, 17), (29, 22), (2, 22)], cd[4])
    c.hline(4, 27, 17, cd[5])
    c.hline(2, 29, 22, wd[2])
    c.rect(3, 23, 28, 26, wd[3])
    c.rect(6, 24, 25, 25, wd[4])
    # Short carved feet
    c.rect(3, 27, 6, 29, wd[2])
    c.rect(25, 27, 28, 29, wd[2])

    # Brass scale central base & vertical pillar (x=15..16, y=4..19)
    c.ellipse(15.5, 19, 3.5, 1.5, yl[2])
    c.ellipse(15.5, 18.5, 2.5, 1, yl[4])
    c.rect(15, 5, 16, 18, yl[3])
    c.vline(15, 5, 18, yl[4])
    c.px(15, 3, yl[4])
    c.px(16, 3, yl[3])
    c.hline(14, 17, 4, yl[4])

    # Brass balance beam (slightly tilted: left pan weighted with saffron/paprika)
    c.line(7, 7, 24, 6, yl[4])
    c.line(7, 8, 24, 7, yl[2])

    # Left pan chain & gleaming brass dish with red-orange spice mound (cx=8, cy=15)
    c.line(7, 8, 5, 14, cd[3])
    c.line(8, 8, 10, 14, cd[3])
    c.ellipse(7.5, 15, 3.5, 1.6, yl[3])
    c.hline(5, 10, 14, rd[3])
    c.hline(6, 9, 13, og[4])
    c.px(7, 12, og[5])

    # Right pan chain & gleaming brass dish holding brass cylinder weights (cx=23.5, cy=14)
    c.line(23, 7, 21, 13, cd[3])
    c.line(24, 7, 26, 13, cd[3])
    c.ellipse(23.5, 14, 3.5, 1.6, yl[3])
    c.rect(22, 12, 23, 13, yl[4])
    c.px(25, 13, R["steel"][4])

    # Graduated row of stacked brass weights on front table top
    for wx, wh in ((5, 2), (8, 2), (11, 1), (20, 2), (23, 1)):
        c.rect(wx, 21 - wh, wx + 1, 21, yl[3])
        c.px(wx, 21 - wh, yl[5])

    c.shadow_under(3, 28, 30, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline polished brass specular glints
    c.px_if_opaque(15, 4, R["white"][6])
    c.px_if_opaque(15, 9, yl[5])
    c.px_if_opaque(6, 15, yl[5])
    c.px_if_opaque(22, 14, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. de-w01-bzr-jar (2x2 = 32x32, Class B)
# Trio of wide-bellied glazed ochre-and-teal amphorae tied with red cloth covers.
# ---------------------------------------------------------------------------
def make_bzr_jar() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    br = R["brick"]
    rt = R["rooftile"]
    tl = R["teal"]
    rd = R["red"]
    yl = R["yellow"]
    cr = R["cream"]

    def draw_amphora(cx: int, y_top: int, y_bot: int, rx: int, body_r: list[RGBA], glaze_r: list[RGBA], cloth_r: list[RGBA]) -> None:
        h = y_bot - y_top
        cy = y_top + int(h * 0.56)
        ry = h * 0.42
        # Amphora handles
        c.ellipse_ring(cx - rx + 1, y_top + 5, 2, 3, body_r[3], 32)
        c.ellipse_ring(cx + rx - 1, y_top + 5, 2, 3, body_r[2], 32)
        # Main terracotta/ochre belly
        c.ellipse(cx, cy, rx, ry, body_r[3])
        c.ellipse(cx - 1, cy - 1, max(2, rx - 1.5), max(2, ry - 1), body_r[4])
        c.ellipse(cx - 2, cy - 2, max(1.2, rx - 3), max(1.2, ry - 2.5), body_r[5])
        # Glazed upper shoulder band + painted wave drips
        for y in range(int(cy - ry), cy):
            for x in range(cx - rx, cx + rx + 1):
                if c.get_alpha(x, y) == 255 and (y < cy - 2 or (x + y) % 3 == 0):
                    shade = 4 if x < cx else 3
                    c.px(x, y, glaze_r[shade])
        # Narrow neck & tied cloth cover
        c.rect(cx - 3, y_top + 1, cx + 3, y_top + 4, cloth_r[3])
        c.hline(cx - 4, cx + 4, y_top + 3, yl[4])  # Gold twine tie
        c.hline(cx - 3, cx + 2, y_top, cloth_r[4])
        c.px(cx - 4, y_top + 4, cloth_r[2])
        c.px(cx + 4, y_top + 4, cloth_r[2])
        # Foot base
        c.hline(cx - rx // 2, cx + rx // 2, y_bot, body_r[2])

    # Back-left tall ochre & teal amphora
    draw_amphora(10, 4, 24, 6, rt, tl, rd)
    # Back-right turquoise-glazed amphora with cream cloth
    draw_amphora(22, 6, 25, 5, br, tl, cr)
    # Foreground wide honey/olive-oil terracotta amphora with red cloth cover
    draw_amphora(15, 11, 29, 6, br, rt, rd)

    c.shadow_under(5, 26, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # Glaze & oil sheen highlights
    c.px_if_opaque(8, 10, tl[5])
    c.px_if_opaque(13, 17, rt[6])
    c.px_if_opaque(20, 12, tl[5])
    return c


# ---------------------------------------------------------------------------
# 7. de-w01-bzr-nut (3x2 = 48x32, Class B)
# Slanted wooden market tray rack filled with golden nuts, raisins, and dried apricots.
# ---------------------------------------------------------------------------
def make_bzr_nut() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    gn = R["green"]
    og = R["orange"]
    yl = R["yellow"]
    mp = R["maple"]
    pk = R["pink"]
    fw = R["floorwood"]

    # Slanted 3/4 cedar rack outer frame (top y=4..21, front wooden apron & legs y=22..29)
    c.poly([(5, 4), (42, 4), (44, 21), (3, 21)], cd[4])
    c.rect(4, 22, 43, 26, wd[3])
    c.hline(3, 44, 21, cd[5])
    c.hline(4, 43, 22, dw[2])
    # Rack legs & cross stretcher
    c.rect(5, 27, 8, 29, wd[2])
    c.rect(39, 27, 42, 29, wd[2])
    c.rect(22, 27, 25, 29, wd[2])

    # 2x3 Compartment tray grid inside slanted top plane
    trays = [
        # Upper row (y=6..12)
        (6, 6, 17, 12, gn[3], gn[5], cr[5]),     # Pistachios in pale shells
        (19, 6, 28, 12, fw[3], cd[5], yl[4]),    # Roasted golden almonds
        (30, 6, 41, 12, mp[1], mp[3], pk[3]),    # Dark ruby raisins
        # Lower row (y=14..20)
        (5, 14, 17, 20, og[3], og[4], yl[4]),    # Dried golden apricots
        (19, 14, 28, 20, cr[3], cr[5], cd[4]),   # Pale cashews & pine nuts
        (30, 14, 42, 20, fw[2], og[3], yl[3]),   # Honeyed dates & walnuts
    ]
    for x0, y0, x1, y1, base_c, mid_c, hi_c in trays:
        c.rect(x0, y0, x1, y1, dw[2])
        c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, base_c)
        for y in range(y0 + 1, y1):
            for x in range(x0 + 1, x1):
                h_val = (x * 7 + y * 13) % 5
                if h_val in (0, 1):
                    c.px(x, y, mid_c)
                elif h_val == 2 and (x + y) % 2 == 0:
                    c.px(x, y, hi_c)

    # Cedar divider ribs highlighted on top-left
    c.hline(5, 42, 5, cd[5])
    c.hline(4, 43, 13, cd[5])
    c.vline(18, 5, 20, cd[5])
    c.vline(29, 5, 20, cd[5])

    # Rolled parchment nut cones & brass scoop on front-right rail
    c.poly([(39, 19), (43, 17), (42, 22)], cr[6])
    c.line(13, 18, 16, 15, yl[4])

    c.shadow_under(4, 43, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)
    c.px_if_opaque(15, 16, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. de-w01-bzr-can (4x3 = 64x48, Class A)
# Four-post timber bazaar shade canopy draped with terracotta-and-cream striped woven fabric.
# ---------------------------------------------------------------------------
def make_bzr_can() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    br = R["brick"]
    rt = R["rooftile"]
    yl = R["yellow"]

    # Rear two cedar posts + carved sandstone plinth blocks (shorter/higher y for 3/4 depth)
    for rx_post in (11, 50):
        c.rect(rx_post - 1, 33, rx_post + 3, 36, cr[2])
        c.hline(rx_post - 1, rx_post + 3, 33, cr[4])
        c.rect(rx_post, 16, rx_post + 2, 32, wd[2])
        c.vline(rx_post, 16, 32, cd[3])

    # Rear crossbeam & draped corner fabric ties
    c.hline(11, 52, 17, wd[2])
    c.poly([(11, 17), (17, 17), (13, 23)], br[2])
    c.poly([(52, 17), (46, 17), (50, 23)], br[2])

    # Front two tall cedar posts + sandstone plinth blocks (y=17..44)
    for fx_post in (6, 55):
        c.rect(fx_post - 1, 40, fx_post + 3, 44, cr[3])
        c.hline(fx_post - 1, fx_post + 3, 40, cr[5])
        c.rect(fx_post, 16, fx_post + 2, 39, wd[4])
        c.vline(fx_post, 16, 39, cd[5])
        c.vline(fx_post + 2, 16, 39, wd[2])
        # Draped striped fabric tie-backs wrapping upper front posts
        c.poly([(fx_post, 17), (fx_post + 5 if fx_post < 30 else fx_post - 3, 17), (fx_post + 1, 25)], br[4])
        c.hline(fx_post, fx_post + 2, 23, yl[4])

    # Small hanging pierced-brass bazaar lantern under center front beam
    c.vline(31, 17, 19, dw[2])
    c.rect(30, 20, 32, 23, yl[3])
    c.px(31, 24, yl[2])

    # Terracotta-and-cream striped woven shade roof (y=3..16)
    draw_striped_awning(c, 9, 54, 3, 60, 3, 16, 5, [br, cr, rt, cr], yl[4])
    # Corner rope lashings & timber finials at roof corners
    for cx_fin in (9, 54):
        c.rect(cx_fin, 2, cx_fin + 1, 3, cd[5])

    c.shadow_under(5, 10, 44, 45, R["stone"][1])
    c.shadow_under(54, 59, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)

    # Warm glowing center pixel inside hanging lantern
    c.px_if_opaque(31, 21, yl[5])
    c.px_if_opaque(31, 22, R["orange"][5])
    return c


# ---------------------------------------------------------------------------
# 9. de-w01-bzr-crt (3x2 = 48x32, Class B)
# Two-wheeled wooden Silk Road merchant barrow loaded with stenciled tea chests and sacks.
# ---------------------------------------------------------------------------
def make_bzr_crt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    tl = R["teal"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    st = R["steel"]

    # Partial rear spoked wheel peeking behind cart bed
    c.ellipse_ring(23, 18, 5, 4, wd[2], 36)

    # Cargo on cart bed (drawn before front rail & front wheel):
    # 1) Left stenciled cedar tea chest (x=7..19, y=5..16)
    c.poly([(7, 8), (17, 8), (19, 5), (9, 5)], cd[5])
    c.rect(7, 9, 17, 16, cd[3])
    c.poly([(17, 8), (19, 5), (19, 14), (17, 16)], cd[2])
    # Brass corner brackets & teal stencil mark
    for bx, by in ((7, 9), (16, 9), (7, 15), (16, 15)):
        c.px(bx, by, yl[4])
    c.rect(10, 11, 14, 13, tl[2])
    c.px(12, 12, cr[5])

    # 2) Middle crimson-banded spice chest (x=18..28, y=7..17)
    c.poly([(18, 10), (26, 10), (28, 7), (20, 7)], wd[5])
    c.rect(18, 11, 26, 17, wd[4])
    c.hline(18, 26, 13, rd[3])
    c.px(22, 13, yl[4])

    # 3) Plump tied saffron spice sack on right of bed (x=27..35, y=9..17)
    c.ellipse(31, 14, 4.5, 4, cr[3])
    c.ellipse(30, 13, 3, 2.5, cr[4])
    c.hline(29, 33, 10, rd[3])
    c.hline(29, 32, 9, og[4])

    # Hemp rope lashing across cargo
    c.line(11, 6, 15, 16, R["straw"][4])
    c.line(22, 8, 25, 17, R["straw"][4])

    # 3/4 Wooden barrow bed & slatted side rail + twin push handles extending right
    c.poly([(5, 16), (35, 16), (37, 13), (7, 13)], wd[4])
    c.rect(5, 17, 36, 20, wd[3])
    c.hline(5, 36, 17, cd[5])
    # Slatted side rail upright posts
    for px0 in range(7, 35, 5):
        c.vline(px0, 14, 19, cd[4])
    c.hline(6, 35, 14, cd[5])

    # Projecting rear & front wooden handles (right side x=35..44)
    c.line(36, 14, 43, 13, wd[3])
    c.line(35, 18, 44, 17, cd[4])
    c.line(35, 19, 44, 18, wd[2])

    # Front wooden prop leg (left x=8..10, y=21..28)
    c.rect(8, 21, 10, 28, wd[3])
    c.vline(8, 21, 28, cd[4])

    # Foreground spoked wooden wheel with iron tire (cx=20, cy=23, r=5.5)
    c.ellipse(20, 23, 5.5, 5.5, st[2])
    c.ellipse(20, 23, 4.3, 4.3, wd[4])
    c.ellipse(20, 23, 3.0, 3.0, dw[1])
    # Wheel spokes & brass hub
    c.hline(16, 24, 23, cd[4])
    c.vline(20, 19, 27, cd[4])
    c.line(17, 20, 23, 26, cd[3])
    c.line(17, 26, 23, 20, cd[3])
    c.rect(19, 22, 21, 24, yl[3])

    c.shadow_under(7, 36, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)
    c.px_if_opaque(20, 22, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. de-w01-bzr-sgn (2x3 = 32x48, Class A)
# Ornamental wrought-iron street sign hanging a hammered golden desert teapot.
# ---------------------------------------------------------------------------
def make_bzr_sgn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    st = R["steel"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]

    # Stepped carved sandstone & turquoise-tile street plinth (x=3..13, y=36..44)
    c.rect(3, 40, 13, 44, cr[3])
    c.hline(3, 13, 40, cr[5])
    c.rect(4, 36, 12, 39, cr[4])
    c.rect(6, 37, 10, 38, tl[3])
    c.px(7, 37, tl[5])

    # Tall carved cedar & wrought-iron vertical post (x=6..9, y=5..35)
    c.rect(6, 6, 9, 35, wd[3])
    c.vline(6, 6, 35, cd[5])
    c.vline(7, 6, 35, cd[4])
    # Iron collar bands & brass finial spearhead on post top
    for cy_band in (10, 17, 28):
        c.hline(6, 9, cy_band, st[3])
    c.rect(7, 3, 8, 5, yl[4])
    c.px(7, 2, yl[5])

    # Ornamental wrought-iron scrollwork arm extending right (x=10..28, y=7..15)
    c.hline(10, 27, 8, st[3])
    c.hline(10, 27, 9, st[1])
    # Diagonal iron brace + arabesque scroll curls
    c.line(10, 16, 19, 9, st[2])
    c.ellipse_ring(14, 12, 2, 2, st[3], 24)
    c.ellipse_ring(23, 6, 2, 2, st[3], 24)
    c.px(28, 7, yl[4])

    # Twin brass hanging chains (y=10..17)
    c.vline(17, 10, 17, yl[3])
    c.vline(23, 10, 17, yl[3])

    # Hammered Golden Desert Teapot (Dallah / Silk Road ewer, x=12..28, y=17..33)
    # Pear-shaped golden belly + flared foot
    c.ellipse(20, 27, 5, 4.5, yl[3])
    c.ellipse(19, 26, 3.5, 3, yl[4])
    c.rect(18, 20, 22, 23, yl[3])
    c.vline(19, 20, 23, yl[4])
    # Domed lid & tall brass spire finial
    c.ellipse(20, 19, 3, 1.5, og[4])
    c.vline(20, 16, 18, yl[4])
    # Flared pedestal foot + crimson tassel hanging beneath
    c.poly([(18, 31), (22, 31), (23, 33), (17, 33)], og[3])
    c.vline(20, 34, 37, R["red"][3])
    c.px(20, 38, yl[4])

    # Sweeping curved swan-neck spout on left (x=12..16, y=20..27)
    c.line(16, 27, 13, 23, yl[3])
    c.line(16, 26, 13, 21, yl[4])
    c.px(12, 21, yl[5])

    # Ornate C-scroll handle on right (x=24..28, y=21..29)
    c.line(23, 21, 27, 22, og[3])
    c.vline(27, 22, 27, yl[3])
    c.line(27, 27, 24, 29, og[3])

    # Embossed turquoise jewel & copper belt across teapot belly
    c.hline(16, 24, 27, og[3])
    c.px(20, 27, tl[4])

    c.shadow_under(3, 14, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline hammered gold specular gleams
    c.px_if_opaque(18, 25, R["white"][6])
    c.px_if_opaque(19, 25, yl[5])
    c.px_if_opaque(19, 21, yl[5])
    c.px_if_opaque(7, 3, R["white"][6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w01-bzr-spc", 4, 3, "Class A", make_bzr_spc),
    ("de-w01-bzr-tea", 4, 3, "Class A", make_bzr_tea),
    ("de-w01-bzr-frt", 3, 3, "Class A", make_bzr_frt),
    ("de-w01-bzr-sck", 2, 2, "Class B", make_bzr_sck),
    ("de-w01-bzr-scl", 2, 2, "Class B", make_bzr_scl),
    ("de-w01-bzr-jar", 2, 2, "Class B", make_bzr_jar),
    ("de-w01-bzr-nut", 3, 2, "Class B", make_bzr_nut),
    ("de-w01-bzr-can", 4, 3, "Class A", make_bzr_can),
    ("de-w01-bzr-crt", 3, 2, "Class B", make_bzr_crt),
    ("de-w01-bzr-sgn", 2, 3, "Class A", make_bzr_sgn),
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
    cell_w, cell_h = 320, 368
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 19, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE01 Grand Bazaar & Caravanserai - Batch de01_b01 Spice, Tea & Fruit Stalls (4x QA | fable-city.json)",
        fill=(244, 234, 216, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 29, 38, 255),
            outline=(86, 70, 78, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 260
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 44, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(62, 53, 64, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 70, 84, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 70, 84, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(116, 98, 106, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 40, 50, 255), outline=(122, 102, 110, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 168, 160, 255))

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

    verify_against_catalog("de01_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
