#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM01 batch gm01_b08.

Slug: gm01_victorian_manor_salon / Batch: gm01_b08
Title: 귀족 온실·검은장미 분재·대리석 분수·철제 티세트 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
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


# ---------------------------------------------------------------------------
# 1. gm-w01-cns-tbl (3x2 = 48x32, Class B)
# Filigree black wrought-iron conservatory table set with dark-rose vase and silver teacups.
# ---------------------------------------------------------------------------
def make_cns_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kr = R["kuro"]
    st = R["steel"]
    gl = R["glass"]
    wh = R["white"]
    rd = R["red"]
    ik = R["ink"]
    fl = R["foliage"]
    ch = R["cha"]

    # Scrolled wrought-iron curved legs & central ring stretcher (y=17..28)
    # Back inset legs (higher & darker for 3/4 depth)
    c.line(16, 18, 15, 25, kr[1])
    c.line(31, 18, 32, 25, kr[1])
    # Central iron ring stretcher under glass top
    c.ellipse_ring(23.5, 23.5, 7.5, 2.2, kr[2])
    # Front left & right scrolled cabriole legs
    c.line(11, 18, 9, 28, kr[3])
    c.line(12, 18, 10, 28, kr[2])
    c.px(8, 28, st[4])  # scrolled foot curl
    c.line(36, 18, 38, 28, kr[2])
    c.line(35, 18, 37, 28, kr[1])
    c.px(39, 28, kr[3])
    # Center front filigree bracket drop
    c.vline(23, 20, 27, kr[2])
    c.vline(24, 20, 27, kr[1])

    # Wide 3/4 oval wrought-iron & frosted glass tabletop (cx=23.5, cy=14.5, rx=16.5, ry=5.5)
    c.ellipse(23.5, 15.3, 16.5, 5.5, kr[1])  # 1px front iron rim thickness
    c.ellipse(23.5, 14.3, 16.5, 5.4, kr[3])
    c.ellipse(23.5, 14.3, 14.8, 4.3, gl[3])  # cool conservatory glass top
    # Diagonal glass sheen & filigree iron radial web muntins
    c.line(13, 13, 20, 11, gl[5])
    c.line(15, 14, 23, 11, gl[6])
    c.line(9, 14, 38, 14, kr[2])
    c.line(23, 10, 23, 18, kr[2])
    c.ellipse_ring(23.5, 14.3, 8.5, 2.5, kr[2])
    c.ellipse_ring(23.5, 14.3, 16.2, 5.2, st[4], steps=64)

    # Silver tea service on right & left of glass tabletop:
    # Gleaming silver teapot on right (x=28..34, y=10..15)
    c.ellipse(31.0, 13.0, 2.6, 2.0, st[5])
    c.px(30, 12, wh[6])
    c.px(31, 10, ch[6])  # brass finial on lid
    c.px(28, 12, st[6])  # spout
    c.px(34, 12, st[4])  # handle
    # Two delicate porcelain teacups on saucers (left x=13..17, front-center x=24..27)
    c.ellipse(15.0, 14.5, 2.2, 1.0, st[5])
    c.rect(14, 13, 16, 14, wh[6])
    c.px(15, 13, rd[3])  # rose hip tea inside cup!

    c.ellipse(25.5, 16.0, 2.0, 0.9, st[5])
    c.rect(25, 14, 26, 15, wh[6])

    # Tall cut-crystal vase in center-left holding crimson & black gothic roses (x=18..24, y=4..14)
    c.rect(20, 9, 22, 14, gl[5])
    c.vline(20, 9, 14, wh[6])
    c.vline(22, 9, 14, gl[3])
    # Foliage leaves
    c.px(18, 8, fl[4])
    c.px(19, 7, fl[5])
    c.px(23, 8, fl[3])
    c.px(24, 7, fl[4])
    # Midnight-black rose bloom (x=18..20, y=4..6) & blood-crimson rose bloom (x=21..23, y=5..7)
    c.rect(18, 4, 20, 6, ik[1])
    c.px(19, 4, st[4])  # moonlit black-petal rim
    c.px(19, 5, ik[0])
    c.rect(21, 5, 23, 7, rd[3])
    c.px(22, 5, rd[5])
    c.px(22, 6, rd[1])

    c.outline_silhouette(kr[0], 5, 3, 42, 30)
    c.shadow_ellipse(23.5, 28.0, 13.5, 2.0, kr[0])
    return c


# ---------------------------------------------------------------------------
# 2. gm-w01-cns-ros (2x3 = 32x48, Class A)
# Fluted pale-stone conservatory planter overflowing with deep crimson and midnight-ink roses.
# ---------------------------------------------------------------------------
def make_cns_ros() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    sn = R["stone"]
    wh = R["white"]
    sl = R["soil"]
    fl = R["foliage"]
    gr = R["green"]
    rd = R["red"]
    mp = R["maple"]
    ik = R["ink"]
    kw = R["kawara"]
    kr = R["kuro"]

    # Classical fluted pale-marble pedestal urn planter (x=6..25, y=25..45)
    # Stepped square stone plinth base (x=8..23, y=41..45)
    c.rect(8, 41, 23, 43, sn[4])
    c.hline(8, 23, 41, sn[6])
    c.rect(7, 43, 24, 45, sn[2])
    c.hline(7, 24, 43, sn[4])
    # Narrowed waist stem (x=12..19, y=37..41)
    c.rect(12, 37, 19, 41, sn[3])
    c.vline(13, 37, 40, sn[5])
    c.vline(18, 37, 40, sn[1])
    c.hline(11, 20, 39, sn[4])

    # Fluted stone urn bowl (x=7..24, y=27..37)
    c.poly([(7, 27), (24, 27), (21, 37), (10, 37)], sn[4])
    for fx in range(9, 23, 3):
        c.vline(fx, 28, 36, sn[6] if fx < 16 else sn[3])
        c.vline(fx + 1, 28, 36, sn[2] if fx < 18 else sn[1])
    # Stone urn 3/4 ellipse rim & dark soil bed (y=24..28)
    c.ellipse(15.5, 26.5, 9.5, 2.8, sn[5])
    c.ellipse(15.5, 26.0, 9.5, 2.5, wh[5])
    c.ellipse(15.5, 26.0, 7.5, 1.7, sl[1])

    # Sculpted multi-cluster thorny rose bush canopy (x=4..27, y=4..27) — cluster foliage, never smooth sphere!
    leaf_clusters = [
        (15, 16, 7.5, 7.5, fl[1]),
        (11, 14, 4.5, 4.2, fl[2]),
        (20, 15, 4.8, 4.4, fl[1]),
        (15, 10, 5.2, 4.5, fl[2]),
        (9, 20, 4.2, 3.6, fl[3]),
        (21, 21, 4.2, 3.5, fl[2]),
        (13, 13, 4.0, 3.5, fl[4]),
        (16, 8, 3.8, 3.0, fl[4]),
    ]
    for cx, cy, rx, ry, col in leaf_clusters:
        c.ellipse(cx, cy, rx, ry, col)

    # Thorny woody stems at base & cascading vine down front-left of urn
    c.line(14, 26, 12, 19, sl[0])
    c.line(17, 26, 19, 19, sl[0])
    # Cascading vine over left stone rim (x=8..12, y=25..35)
    c.line(10, 25, 9, 34, fl[2])
    c.px(8, 29, fl[4])
    c.px(10, 31, gr[3])
    c.rect(8, 33, 10, 35, rd[3])  # trailing crimson rosebud!
    c.px(8, 33, rd[5])

    # Highlighted top-left serrated rose leaves
    for lx, ly in ((8, 13), (11, 9), (15, 6), (19, 9), (7, 19), (14, 17)):
        c.hline(lx, lx + 1, ly, fl[5])
        c.px(lx, ly + 1, gr[3])

    # Helper for layered spiral rose blossoms (crimson vs midnight-ink black!)
    crimson_roses = [(11, 11), (19, 12), (14, 19), (22, 19), (9, 22)]
    for rx, ry in crimson_roses:
        c.rect(rx - 1, ry - 1, rx + 2, ry + 1, mp[1])
        c.hline(rx - 1, rx, ry - 1, rd[4])
        c.px(rx - 1, ry - 1, rd[5])
        c.px(rx + 1, ry, rd[3])
        c.px(rx, ry, mp[0])  # deep spiral center
        c.px(rx + 2, ry - 1, rd[2])

    black_roses = [(15, 8), (15, 14), (9, 16), (19, 17), (18, 23)]
    for rx, ry in black_roses:
        c.rect(rx - 1, ry - 1, rx + 2, ry + 1, ik[0])
        c.px(rx - 1, ry - 1, kw[5])  # silver-moonlit black velvet petal edge!
        c.px(rx, ry - 1, kw[3])
        c.px(rx + 1, ry, ik[2])
        c.px(rx - 1, ry + 1, ik[1])

    c.outline_silhouette(kr[0], 3, 3, 28, 46)
    c.shadow_under(7, 25, 45, 46, kr[0])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w01-cns-plm (3x4 = 48x64, Class A)
# Tall dark-emerald parlour kentia palm fanning feathery leaves from an ornate urn.
# ---------------------------------------------------------------------------
def make_cns_plm() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    nv = R["navy"]
    bl = R["blue"]
    ch = R["cha"]
    og = R["orange"]
    dw = R["darkwood"]
    wd = R["wood"]
    sl = R["soil"]
    fl = R["foliage"]
    gr = R["green"]
    ms = R["moss"]
    kr = R["kuro"]

    # Carved mahogany 4-legged plant stand at bottom (x=14..33, y=55..61)
    c.rect(15, 55, 32, 57, dw[2])
    c.hline(15, 32, 55, wd[4])
    c.rect(15, 57, 17, 61, dw[2])
    c.vline(15, 57, 60, wd[3])
    c.rect(30, 57, 32, 61, dw[1])
    c.rect(18, 57, 19, 59, dw[1])  # back inset legs
    c.rect(28, 57, 29, 59, dw[1])

    # Ornate cobalt-blue & gilded Victorian ceramic cachepot urn (x=14..33, y=42..55)
    c.poly([(14, 44), (33, 44), (30, 55), (17, 55)], nv[2])
    # Left cobalt ceramic glaze highlight & right deep navy shadow
    c.poly([(15, 44), (22, 44), (21, 55), (17, 55)], bl[2])
    c.vline(17, 45, 54, bl[4])
    c.vline(18, 45, 53, bl[5])
    # Gilded baroque frieze band across urn belly
    c.hline(15, 32, 48, ch[5])
    c.hline(16, 31, 49, og[4])
    for gx in range(17, 31, 3):
        c.px(gx, 48, ch[7])
    # 3/4 gilded ceramic ellipse rim & dark soil bed (y=42..45)
    c.ellipse(23.5, 43.5, 9.5, 2.5, ch[6])
    c.ellipse(23.5, 43.5, 7.8, 1.7, sl[1])

    # Ringed Kentia palm canes rising from pot center (x=21..26, y=24..43)
    for sx, top_y, lean in ((22, 24, -2), (24, 21, 0), (26, 25, 2)):
        c.line(sx, 43, sx + lean, top_y, ms[2])
        for ry in range(top_y + 3, 43, 4):
            c.px(sx + int(lean * (43 - ry) / 20), ry, ms[4])

    # Helper to draw graceful arching pinnate palm frond with feathery drooping leaflets!
    def draw_frond(x0: int, y0: int, xm: int, ym: int, x1: int, y1: int, spine_col: RGBA, leaf_hi: RGBA, leaf_lo: RGBA, leaflet_len: int) -> None:
        steps = 22
        prev_x, prev_y = x0, y0
        for i in range(1, steps + 1):
            t = i / steps
            # Quadratic Bezier spine
            bx = int(round((1 - t) ** 2 * x0 + 2 * (1 - t) * t * xm + t ** 2 * x1))
            by = int(round((1 - t) ** 2 * y0 + 2 * (1 - t) * t * ym + t ** 2 * y1))
            c.line(prev_x, prev_y, bx, by, spine_col)
            if 3 <= i <= steps - 1 and i % 2 == 1:
                llen = max(2, int(round(leaflet_len * math.sin(t * math.pi))))
                # Drooping pinnate leaflets on both sides of arching spine
                dx_dir = 1 if x1 >= x0 else -1
                c.line(bx, by, bx - dx_dir, by + llen, leaf_lo)
                c.line(bx, by, bx + dx_dir * 2, by + llen - 1, leaf_hi)
            prev_x, prev_y = bx, by

    # Back shaded fronds first
    draw_frond(23, 25, 13, 12, 4, 21, fl[1], fl[2], fl[0], 5)
    draw_frond(25, 25, 35, 12, 43, 22, fl[1], fl[2], fl[0], 5)
    draw_frond(24, 21, 20, 7, 11, 9, fl[2], fl[3], fl[1], 5)
    draw_frond(24, 21, 29, 7, 38, 10, fl[2], fl[3], fl[1], 5)

    # Mid & foreground lit arching Kentia fronds (top-left conservatory sunlight!)
    draw_frond(22, 28, 10, 22, 3, 33, fl[3], fl[5], fl[2], 6)
    draw_frond(26, 28, 37, 23, 44, 34, fl[2], fl[4], fl[1], 6)
    draw_frond(23, 23, 14, 14, 6, 26, fl[4], fl[6], gr[2], 6)
    draw_frond(25, 23, 34, 15, 41, 27, fl[3], gr[3], fl[2], 6)
    # Central crown spear & high arch frond
    draw_frond(24, 20, 23, 5, 17, 4, fl[4], fl[6], fl[3], 4)
    draw_frond(24, 20, 27, 6, 33, 6, fl[3], fl[5], fl[2], 4)
    # Young base fronds near urn rim
    draw_frond(22, 38, 14, 34, 9, 41, fl[3], gr[3], fl[1], 4)
    draw_frond(25, 38, 33, 35, 38, 41, fl[2], fl[4], fl[1], 4)

    c.outline_silhouette(kr[0], 2, 2, 45, 62)
    c.shadow_under(15, 33, 61, 62, kr[0])
    return c


# ---------------------------------------------------------------------------
# 4. gm-w01-cns-bnk (3x2 = 48x32, Class B)
# Weathered cedar conservatory potting bench lined with terracotta pots, shears, and rare seeds.
# ---------------------------------------------------------------------------
def make_cns_bnk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    sl = R["soil"]
    br = R["brick"]
    ch = R["cha"]
    gl = R["glass"]
    gr = R["green"]
    fl = R["foliage"]
    st = R["steel"]
    cr = R["cream"]
    rd = R["red"]
    kr = R["kuro"]

    # Lower slatted cedar shelf & 4 legs (x=4..43, y=19..29)
    c.rect(6, 24, 41, 26, cd[1])
    c.hline(6, 41, 24, cd[3])
    # Stacked terracotta pots & soil bag on lower shelf
    c.rect(10, 20, 15, 24, ch[4])
    c.hline(9, 16, 20, ch[5])
    c.ellipse(31.0, 22.5, 5.5, 2.2, sl[2])  # potting compost sack

    # Four weathered cedar legs
    for lx in (4, 41):
        c.rect(lx, 17, lx + 2, 29, cd[2])
        c.vline(lx, 17, 28, cd[4])
    c.rect(8, 19, 9, 27, wd[1])
    c.rect(38, 19, 39, 27, wd[1])

    # Raised back apothecary shelf rail (x=4..43, y=4..9)
    c.rect(4, 4, 43, 9, cd[2])
    c.hline(4, 43, 4, cd[5])
    # Glass specimen jars & seed packets on raised back ledge
    c.rect(8, 2, 11, 6, gl[4])
    c.vline(8, 3, 6, gl[6])
    c.hline(8, 11, 2, ch[5])  # cork stopper
    c.rect(14, 3, 17, 6, gl[3])
    c.px(15, 4, rd[3])  # preserved crimson specimen
    c.hline(14, 17, 3, ch[5])
    # Rare seed packets leaning on back right
    c.rect(32, 3, 35, 6, cr[5])
    c.px(33, 4, rd[3])
    c.rect(37, 3, 40, 6, cr[4])
    c.px(38, 4, fl[3])

    # 8px deep 3/4 weathered cedar plank tabletop (x=3..44, y=9..16) + front apron (y=17..19)
    c.rect(3, 9, 44, 16, cd[3])
    c.hline(3, 44, 9, cd[5])
    # Plank grain lines
    c.hline(4, 43, 12, cd[2])
    c.hline(3, 44, 16, cd[4])  # front lip
    c.rect(3, 17, 44, 19, cd[1])
    c.hline(5, 42, 18, wd[3])

    # Tabletop props:
    # 1) Nested terracotta pots on left (x=7..14, y=9..14)
    c.poly([(7, 10), (13, 10), (12, 15), (8, 15)], ch[5])
    c.hline(7, 13, 10, ch[6])
    c.ellipse(10.0, 10.0, 2.5, 0.9, sl[1])

    # 2) Rich mound of dark potting soil in center with fresh green seedling in small pot (x=18..29, y=7..15)
    c.ellipse(23.5, 13.5, 5.2, 2.0, sl[0])
    c.ellipse(23.0, 13.2, 3.5, 1.3, sl[1])
    c.rect(21, 9, 25, 12, br[3])  # terracotta seedling pot
    c.hline(20, 26, 9, ch[5])
    c.vline(23, 6, 9, gr[3])  # sprouting stem & twin leaves
    c.hline(21, 22, 6, gr[5])
    c.hline(24, 25, 7, fl[4])

    # 3) Steel pruning shears & brass hand trowel on right (x=32..41, y=11..15)
    c.line(32, 14, 36, 11, st[5])
    c.line(33, 11, 36, 14, st[6])
    c.px(32, 14, rd[2])  # leather handle grip
    c.px(33, 11, rd[2])
    c.rect(38, 12, 40, 14, ch[6])  # brass trowel blade
    c.px(41, 11, dw[2])

    c.outline_silhouette(dw[0], 2, 1, 45, 30)
    c.shadow_under(4, 44, 29, 30, kr[0])
    return c


# ---------------------------------------------------------------------------
# 5. gm-w01-cns-trr (2x3 = 32x48, Class A)
# Victorian Wardian brass-and-glass tabletop fern terrarium on carved mahogany stand.
# ---------------------------------------------------------------------------
def make_cns_trr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    og = R["orange"]
    gl = R["glass"]
    fl = R["foliage"]
    gr = R["green"]
    ms = R["moss"]
    sl = R["soil"]
    rd = R["red"]
    kr = R["kuro"]

    # Carved mahogany stand (x=5..26, y=26..45)
    # Back inset legs & X-stretcher
    c.rect(8, 32, 9, 42, dw[1])
    c.rect(22, 32, 23, 42, dw[1])
    c.line(7, 41, 24, 39, wd[2])
    c.line(7, 39, 24, 41, wd[2])
    c.rect(14, 39, 17, 41, ch[5])  # brass center finial on stretcher

    # 5px deep 3/4 mahogany stand top platform (x=5..26, y=26..30) + carved apron (y=31..32)
    c.rect(5, 26, 26, 30, fw[2])
    c.hline(5, 26, 26, fw[4])
    c.hline(5, 26, 30, fw[3])
    c.rect(5, 31, 26, 32, dw[2])
    # Front fluted mahogany legs (y=33..45)
    c.rect(6, 33, 8, 45, wd[2])
    c.vline(6, 33, 44, fw[3])
    c.rect(23, 33, 25, 45, dw[2])
    c.vline(23, 33, 44, wd[3])

    # Victorian Wardian hexagonal/cathedral brass-and-glass terrarium case (x=6..25, y=3..28)
    # Brass base tray sitting on mahogany top (x=6..25, y=25..28)
    c.chamfer_rect(6, 25, 25, 28, 2, ch[4])
    c.hline(8, 23, 25, sl[1])
    c.hline(7, 24, 27, ch[6])

    # Glass walls filled with cool humid conservatory tint (x=7..24, y=12..25)
    c.rect(7, 12, 24, 25, gl[2])
    # Cathedral pitched glass roof (y=5..12)
    roof_pts = [(15, 5), (16, 5), (25, 12), (6, 12)]
    c.poly(roof_pts, gl[3])

    # Lush miniature ferns, moss & crimson begonia inside glass before front brass mullions!
    c.ellipse(15.5, 24.0, 7.0, 2.0, ms[2])
    c.ellipse(13.0, 23.5, 4.0, 1.5, ms[4])
    # Fern fronds fanning inside terrarium
    c.line(15, 23, 10, 16, fl[4])
    c.line(15, 23, 13, 14, gr[3])
    c.line(16, 23, 18, 14, fl[5])
    c.line(16, 23, 21, 17, fl[3])
    for fx, fy in ((11, 17), (13, 15), (17, 15), (20, 18), (15, 17)):
        c.px(fx, fy, gr[4])
    # Tiny crimson jewel-orchid / begonia bloom inside right
    c.rect(18, 21, 19, 22, rd[3])
    c.px(18, 21, rd[5])

    # Diagonal crystal glass specular highlights
    c.line(9, 19, 13, 14, gl[6])
    c.line(10, 21, 15, 15, gl[5])
    c.line(11, 10, 14, 7, gl[6])

    # Antique brass Wardian mullions & spire finial (3/4 hexagonal facets: x=7, 12, 19, 24)
    c.vline(7, 12, 26, ch[6])
    c.vline(12, 12, 26, ch[7])  # front-left hexagonal brass rib
    c.vline(19, 12, 26, og[4])  # front-right hexagonal brass rib
    c.vline(24, 12, 26, ch[4])
    c.hline(6, 25, 12, ch[6])   # brass eave cornice
    # Roof brass ribs converging to spire apex
    c.line(6, 12, 15, 5, ch[6])
    c.line(12, 12, 15, 5, ch[7])
    c.line(19, 12, 16, 5, og[4])
    c.line(25, 12, 16, 5, ch[4])
    # Brass spire finial at top (x=15..16, y=2..5)
    c.rect(15, 3, 16, 5, ch[6])
    c.px(15, 2, ch[7])

    c.outline_silhouette(dw[0], 4, 1, 27, 46)
    c.shadow_under(6, 26, 45, 46, kr[0])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w01-cns-fnt (3x3 = 48x48, Class A)
# Carved stone conservatory lion-head wall fountain trickling cool cyan water into mossy basin.
# ---------------------------------------------------------------------------
def make_cns_fnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    sn = R["stone"]
    pv = R["pavement"]
    wh = R["white"]
    gl = R["glass"]
    ms = R["moss"]
    fl = R["foliage"]
    kr = R["kuro"]

    # Architectural carved stone backplate stele (x=11..36, y=3..28)
    # 5px 3/4 stone coping cap at top (x=10..37, y=3..7)
    c.chamfer_rect(10, 3, 37, 7, 2, sn[4])
    c.hline(12, 35, 3, sn[6])
    c.hline(10, 37, 7, sn[5])
    c.hline(10, 37, 8, pv[1])  # eave shadow

    # Stone backplate body with recessed gothic arch molding (x=11..36, y=9..27)
    c.rect(11, 9, 36, 27, sn[3])
    c.vline(11, 9, 27, sn[5])
    c.vline(36, 9, 27, sn[1])
    c.frame(14, 10, 33, 26, sn[2])
    c.rect(15, 11, 32, 25, pv[2])
    # Damp conservatory moss patches clinging to upper stone corners
    c.ellipse(14.0, 9.5, 2.5, 1.5, ms[3])
    c.px(13, 9, fl[4])
    c.ellipse(33.5, 11.0, 2.2, 2.0, ms[2])
    c.px(33, 10, ms[4])

    # Sculpted stone lion-head gargoyle spout in center of backplate (x=19..28, y=11..20)
    c.ellipse(23.5, 15.5, 4.5, 4.2, sn[4])  # mane wreath
    c.ellipse(23.0, 15.0, 3.0, 2.8, sn[5])  # brow & muzzle
    c.px(22, 13, sn[6])
    c.px(25, 13, sn[5])
    c.px(22, 14, pv[0])  # deep-set stone eyes
    c.px(25, 14, pv[0])
    c.rect(22, 17, 25, 19, pv[1])  # open stone jaws

    # Lower semi-octagonal 3/4 carved stone catch-basin & fluted pedestal (x=5..42, y=25..45)
    # Pedestal foot & mossy front apron (y=34..45)
    c.chamfer_rect(8, 41, 39, 45, 2, sn[2])
    c.hline(10, 37, 41, sn[4])
    c.poly([(7, 34), (40, 34), (37, 41), (10, 41)], sn[3])
    for fx in range(11, 37, 4):
        c.vline(fx, 35, 40, sn[5] if fx < 24 else sn[2])
        c.vline(fx + 1, 35, 40, pv[1])

    # Wide 3/4 stone basin rim & cool cyan rippling water pool (x=5..42, y=25..34)
    c.chamfer_rect(5, 25, 42, 34, 4, sn[4])
    c.hline(9, 38, 25, sn[6])
    c.hline(9, 38, 34, sn[5])
    # Deep water interior (x=8..39, y=27..32)
    c.chamfer_rect(8, 27, 39, 32, 2, gl[3])
    c.hline(10, 37, 27, pv[1])  # inner stone rim shadow over water
    c.hline(10, 37, 28, gl[2])

    # Sparkling vertical water stream pouring from lion's mouth into basin + concentric ripples!
    c.vline(23, 18, 30, gl[5])
    c.vline(24, 18, 30, wh[6])
    c.ellipse_ring(23.5, 30.0, 5.5, 1.5, gl[5], steps=36)
    c.ellipse_ring(23.5, 30.0, 2.8, 0.9, wh[6], steps=24)

    # Trailing emerald moss & ivy draped over front basin lip (left & right)
    c.poly([(9, 32), (14, 32), (12, 39), (10, 38)], ms[3])
    c.px(11, 33, fl[4])
    c.px(10, 36, ms[4])
    c.poly([(33, 33), (37, 33), (36, 38), (34, 37)], ms[2])
    c.px(35, 34, ms[4])

    c.outline_silhouette(kr[0], 4, 2, 43, 46)
    c.shadow_under(8, 40, 45, 46, kr[0])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w01-cns-cag (2x3 = 32x48, Class A)
# Tall black-and-brass gothic-arched conservatory aviary cage hung with ivy tendrils.
# ---------------------------------------------------------------------------
def make_cns_cag() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    st = R["steel"]
    ch = R["cha"]
    og = R["orange"]
    ik = R["ink"]
    fl = R["foliage"]
    gr = R["green"]
    rd = R["red"]

    # Wrought-iron 4-legged pedestal base (x=7..24, y=35..45)
    c.rect(14, 35, 17, 43, kr[2])
    c.vline(14, 35, 43, st[4])
    c.hline(13, 18, 39, ch[5])  # brass node ring
    # Back & front scrolled iron feet
    c.line(14, 41, 9, 43, kr[1])
    c.line(17, 41, 22, 43, kr[1])
    c.line(14, 42, 8, 45, kr[3])
    c.px(7, 45, ch[5])
    c.line(17, 42, 23, 45, kr[2])
    c.px(24, 45, ch[5])

    # 5px deep 3/4 octagonal iron & brass seed-catcher tray (x=6..25, y=30..35)
    c.chamfer_rect(6, 30, 25, 34, 2, kr[2])
    c.hline(8, 23, 30, st[4])
    c.hline(7, 24, 33, ch[5])  # brass gallery band
    c.hline(7, 24, 34, kr[1])

    # Gothic pointed-arch aviary cage dome & vertical wire chamber (x=7..24, y=5..30)
    # Airy dark-slate interior backdrop so silver/brass wires & bird pop crisply!
    c.rect(8, 14, 23, 30, ik[0])
    dome_pts = [(15, 5), (16, 5), (23, 14), (8, 14)]
    c.poly(dome_pts, ik[0])

    # Brass swing perch & perched gothic crimson-breasted finch/raven inside cage (y=17..23)
    c.vline(15, 11, 16, ch[4])
    c.hline(12, 19, 21, ch[6])  # wooden/brass perch bar
    # Tiny perched bird facing left
    c.ellipse(15.5, 19.0, 2.0, 1.8, kr[3])
    c.px(14, 18, st[5])
    c.px(15, 20, rd[3])  # crimson breast
    c.px(13, 18, og[4])  # tiny golden beak
    c.line(17, 20, 19, 22, kr[2])  # tail feather

    # Vertical wrought-iron & brass wire bars (x=7..24, y=14..30)
    for bx in (7, 10, 13, 16, 19, 22, 24):
        col = st[4] if bx <= 13 else kr[3]
        c.vline(bx, 14, 30, col)
    # Brass horizontal hoop rings at y=14 and y=23
    c.hline(7, 24, 14, ch[6])
    c.hline(7, 24, 23, ch[5])

    # Pointed ogee gothic spire ribs converging to brass ring finial (y=2..14)
    for bx in (7, 11, 15, 20, 24):
        c.line(bx, 14, 15 if bx <= 15 else 16, 5, st[4] if bx <= 15 else kr[3])
    c.rect(15, 3, 16, 5, ch[6])
    c.hline(14, 17, 2, ch[7])  # top hanging ring

    # Trailing emerald conservatory ivy tendrils wrapping spire & left tray rim!
    c.line(13, 8, 8, 16, fl[3])
    c.line(8, 16, 7, 26, fl[4])
    c.line(7, 26, 9, 36, gr[3])
    for ix, iy in ((11, 10), (9, 14), (7, 19), (8, 24), (7, 29), (9, 33)):
        c.rect(ix, iy, ix + 1, iy + 1, fl[5] if ix <= 9 else gr[3])
    # Small ivy sprig on right shoulder
    c.line(21, 12, 24, 18, fl[2])
    c.rect(23, 15, 24, 16, fl[4])

    c.outline_silhouette(kr[0], 5, 1, 26, 46)
    c.shadow_under(7, 25, 45, 46, kr[0])
    return c


# ---------------------------------------------------------------------------
# 8. gm-w01-cns-bnc (3x2 = 48x32, Class B)
# Scrollwork black wrought-iron conservatory garden bench cushioned in burgundy velvet.
# ---------------------------------------------------------------------------
def make_cns_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kr = R["kuro"]
    st = R["steel"]
    mp = R["maple"]
    rd = R["red"]
    fl = R["foliage"]
    gr = R["green"]
    ch = R["cha"]

    # Back inset wrought-iron legs
    c.rect(9, 21, 10, 26, kr[1])
    c.rect(37, 21, 38, 26, kr[1])

    # Gothic pointed-arch filigree wrought-iron backrest (x=6..41, y=4..15)
    c.rect(6, 5, 7, 16, kr[3])
    c.vline(6, 5, 15, st[4])
    c.rect(40, 5, 41, 16, kr[2])
    c.hline(7, 40, 5, st[4])  # top crest rail
    c.hline(7, 40, 6, kr[2])
    # Brass finials atop backrest posts
    c.px(6, 4, ch[6])
    c.px(40, 4, ch[6])
    # Pointed gothic lancet iron arches across open backrest
    for ax in range(9, 38, 5):
        c.vline(ax, 7, 14, kr[2])
        c.vline(ax + 4, 7, 14, kr[2])
        c.px(ax + 1, 7, st[3])
        c.px(ax + 2, 6, st[4])
        c.px(ax + 3, 7, kr[3])

    # 6px deep 3/4 tufted burgundy-velvet seat cushion (x=7..40, y=15..20)
    c.rect(7, 15, 40, 20, mp[2])
    c.hline(7, 40, 15, rd[3])
    c.hline(8, 39, 16, mp[3])
    for tx in range(11, 38, 5):
        c.px(tx, 17, mp[0])
        c.px(tx + 1, 16, rd[4])
    c.hline(7, 40, 20, mp[4])  # plush front cushion roll

    # Scrolled wrought-iron armrests (left x=4..7, right x=40..43, y=11..21) & front seat apron
    c.hline(4, 7, 12, st[4])
    c.vline(4, 12, 21, kr[3])
    c.vline(5, 13, 21, kr[2])
    c.hline(40, 43, 12, kr[3])
    c.vline(43, 12, 21, kr[2])
    c.vline(42, 13, 21, kr[1])

    c.rect(5, 21, 42, 22, kr[2])
    c.hline(6, 41, 21, st[3])
    # Front scrolled wrought-iron legs (y=23..29)
    c.rect(6, 23, 8, 29, kr[2])
    c.vline(6, 23, 28, st[4])
    c.px(5, 28, kr[3])
    c.rect(39, 23, 41, 29, kr[1])
    c.vline(39, 23, 28, kr[3])
    c.px(42, 28, kr[2])

    # Twining rose vines & crimson blossoms wrapped around left armrest & right backrest arch!
    c.line(4, 24, 6, 13, fl[3])
    c.line(6, 13, 11, 6, fl[4])
    for lx, ly in ((5, 18), (5, 14), (8, 9), (10, 7)):
        c.px(lx, ly, gr[4])
    c.rect(5, 11, 6, 12, rd[3])  # crimson rose on left armrest
    c.px(5, 11, rd[5])
    c.rect(9, 5, 10, 6, rd[2])
    c.px(9, 5, rd[4])

    # Right backrest climbing rose vine
    c.line(41, 15, 36, 6, fl[3])
    c.px(38, 10, fl[5])
    c.rect(36, 5, 37, 6, rd[3])
    c.px(36, 5, rd[5])

    c.outline_silhouette(kr[0], 3, 3, 44, 30)
    c.shadow_under(6, 42, 29, 30, kr[0])
    return c


# ---------------------------------------------------------------------------
# 9. gm-w01-cns-orc (3x3 = 48x48, Class A)
# Stepped wrought-iron conservatory plant stand holding exotic purple orchids and nightshade.
# ---------------------------------------------------------------------------
def make_cns_orc() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kr = R["kuro"]
    st = R["steel"]
    pk = R["pink"]
    mp = R["maple"]
    rd = R["red"]
    nv = R["navy"]
    tl = R["tile"]
    fl = R["foliage"]
    gr = R["green"]
    ch = R["cha"]
    og = R["orange"]
    wh = R["white"]

    # Three-tier stepped wrought-iron frame (back highest, middle, front lowest — unmistakable 3/4 steps!)
    # Side iron scroll frames & legs
    c.rect(6, 15, 7, 45, kr[2])
    c.rect(40, 15, 41, 45, kr[1])
    c.rect(5, 34, 6, 45, kr[3])
    c.vline(5, 34, 44, st[4])
    c.rect(41, 34, 42, 45, kr[2])

    # Tier 1 (Top/Back shelf: x=7..40, y=15..19 — 5px 3/4 iron slat plane)
    c.rect(7, 15, 40, 19, kr[2])
    c.hline(7, 40, 15, st[4])
    c.hline(7, 40, 19, st[3])

    # Tier 2 (Middle shelf: x=6..41, y=25..29 — 5px 3/4 iron slat plane)
    c.rect(6, 25, 41, 29, kr[2])
    c.hline(6, 41, 25, st[4])
    c.hline(6, 41, 29, st[3])

    # Tier 3 (Front/Bottom shelf: x=5..42, y=35..39 — 5px 3/4 iron slat plane)
    c.rect(5, 35, 42, 39, kr[2])
    c.hline(5, 42, 35, st[4])
    c.hline(5, 42, 39, st[4])
    # Scrolled front iron apron under bottom shelf (y=40..42)
    c.hline(7, 40, 40, kr[1])
    for sx in range(10, 39, 6):
        c.px(sx, 41, kr[3])

    # --- Exotic Botanical Specimens ---
    # TOP TIER (y=3..17):
    # 1) Tall cascading Violet-Magenta Phalaenopsis Orchid (left, x=9..18)
    c.rect(11, 12, 15, 17, wh[4])  # white ceramic orchid pot
    c.hline(10, 16, 12, wh[6])
    c.hline(9, 17, 11, fl[3])      # broad orchid basal leaves
    c.line(13, 11, 11, 4, fl[4])   # arching flower spike
    c.line(11, 4, 17, 6, fl[4])
    for ox, oy in ((11, 5), (14, 4), (17, 6), (15, 8)):
        c.rect(ox - 1, oy, ox + 1, oy + 1, pk[3])
        c.px(ox, oy, pk[5])
        c.px(ox, oy + 1, mp[2])  # deep magenta lip

    # 2) Deadly Nightshade (Atropa belladonna) with dark indigo berries & violet bells (center, x=21..28)
    c.rect(22, 12, 26, 17, tl[2])
    c.hline(21, 27, 12, tl[4])
    c.ellipse(24.0, 8.5, 4.0, 3.5, fl[2])
    c.ellipse(23.2, 7.8, 2.5, 2.2, fl[4])
    for bx, by in ((22, 7), (25, 8), (24, 10)):
        c.px(bx, by, nv[4])      # glossy nightshade berry
    c.px(26, 6, pk[4])           # violet bellflower

    # 3) Royal Plum Dendrobium Orchid (right, x=31..39)
    c.rect(32, 12, 36, 17, ch[4])
    c.hline(31, 37, 12, ch[6])
    c.line(34, 11, 37, 4, gr[3])
    for ox, oy in ((35, 8), (36, 6), (37, 4), (33, 6)):
        c.rect(ox, oy, ox + 1, oy + 1, mp[3])
        c.px(ox, oy, pk[4])

    # MIDDLE TIER (y=18..27):
    # 4) Tropical Nepenthes Carnivorous Pitcher Plant (left-center, x=9..20)
    c.rect(12, 22, 17, 27, ch[4])
    c.hline(11, 18, 22, ch[5])
    c.ellipse(14.5, 20.5, 4.0, 1.8, gr[3])
    # Hanging crimson-spotted pitchers dangling over shelf edge!
    for px_x, py_y in ((9, 23), (19, 24)):
        c.line(14, 20, px_x, py_y - 1, gr[3])
        c.rect(px_x, py_y, px_x + 1, py_y + 3, rd[2])
        c.px(px_x, py_y, og[4])  # pitcher peristome collar
        c.px(px_x, py_y - 1, gr[4])  # pitcher lid

    # 5) Spotted Purple Lady-Slipper Orchid (right-center, x=25..37)
    c.rect(28, 22, 34, 27, tl[3])
    c.hline(27, 35, 22, tl[5])
    c.hline(26, 36, 21, fl[4])
    c.vline(30, 17, 21, fl[3])
    c.vline(33, 18, 21, fl[3])
    c.rect(29, 16, 31, 18, pk[3])
    c.px(30, 17, mp[4])
    c.rect(33, 17, 35, 19, pk[4])

    # FRONT BOTTOM TIER (y=28..38):
    # 6) Crimson-jawed Venus Flytrap pot (left, x=8..17)
    c.rect(10, 33, 15, 37, ch[5])
    c.hline(9, 16, 33, og[4])
    for tx, ty in ((9, 30), (13, 29), (16, 31)):
        c.line(12, 33, tx, ty + 1, gr[4])
        c.rect(tx - 1, ty, tx + 1, ty + 1, gr[4])
        c.px(tx, ty, rd[3])  # red flytrap mouth!
        c.px(tx - 1, ty - 1, gr[5])

    # 7) Gothic Black-Velvet & Burgundy Calathea foliage pot (center, x=20..28)
    c.rect(21, 33, 27, 37, wh[4])
    c.hline(20, 28, 33, wh[6])
    c.ellipse(24.0, 30.5, 4.5, 2.5, mp[1])
    c.px(22, 30, rd[4])
    c.px(25, 29, pk[4])
    c.px(24, 31, fl[3])

    # 8) Glowing Sundew / Violet Jewel Pot (right, x=31..39)
    c.rect(32, 33, 37, 37, ch[4])
    c.hline(31, 38, 33, ch[6])
    c.ellipse(34.5, 31.0, 3.5, 2.0, fl[3])
    for sx, sy in ((32, 30), (35, 29), (37, 31)):
        c.px(sx, sy, pk[5])
        c.px(sx, sy + 1, rd[3])

    c.outline_silhouette(kr[0], 4, 2, 43, 46)
    c.shadow_under(6, 42, 45, 46, kr[0])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w01-cns-can (2x2 = 32x32, Class B)
# Polished long-spout copper watering can beside wicker basket of pruning tools.
# ---------------------------------------------------------------------------
def make_cns_can() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    og = R["orange"]
    ch = R["cha"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    st = R["steel"]
    rd = R["red"]
    fl = R["foliage"]
    cr = R["cream"]
    kr = R["kuro"]

    # 1) Gleaming copper Victorian long-spout watering can on left (x=3..17, y=8..28)
    # Cylindrical copper body (x=7..15, y=15..27)
    c.rect(7, 16, 15, 27, og[3])
    c.vline(8, 16, 27, og[4])
    c.vline(9, 16, 27, ch[7])  # vertical hammered-copper specular highlight!
    c.vline(14, 16, 27, og[1])
    c.ellipse(11.0, 27.0, 4.0, 1.4, og[2])
    c.hline(7, 15, 21, ch[6])  # embossed brass belly band
    # 3/4 ellipse top opening with half-hood splash shield
    c.ellipse(11.0, 15.5, 4.2, 1.8, og[4])
    c.ellipse(12.2, 15.5, 2.2, 1.0, dw[1])  # dark open fill hole on back half
    c.px(9, 15, ch[7])

    # Arched top brass carry handle & rear grip loop
    c.hline(9, 13, 11, ch[6])
    c.vline(8, 12, 15, ch[6])
    c.vline(14, 12, 15, ch[5])
    c.hline(15, 17, 18, og[3])  # rear side handle
    c.vline(17, 18, 23, og[2])
    c.hline(15, 17, 23, og[2])

    # Long slender angled spout rising from lower front-left to oval brass rose sprinkler (x=3..7, y=10..24)
    c.line(7, 24, 4, 12, og[3])
    c.line(7, 23, 5, 12, og[4])
    c.line(6, 16, 8, 16, ch[5])  # spout brace strut!
    # Brass sprinkler rose head at tip (x=3..5, y=10..12)
    c.ellipse(4.0, 11.0, 1.5, 1.5, ch[6])
    c.px(3, 10, ch[7])

    # 2) Woven willow wicker pruning trug basket on right (x=16..28, y=11..28)
    # Basket body (x=17..28, y=18..28) with checkerboard wicker weave
    c.poly([(17, 19), (28, 19), (27, 28), (18, 28)], cd[2])
    for wy in range(20, 28):
        for wx in range(18, 28):
            if (wx + wy) % 2 == 0:
                c.px(wx, wy, cd[4] if wx < 23 else cd[3])
            else:
                c.px(wx, wy, wd[2])
    # 3/4 wicker rim & dark basket interior (y=17..20)
    c.ellipse(22.5, 18.5, 5.8, 2.0, cd[4])
    c.ellipse(22.5, 18.5, 4.5, 1.3, dw[1])

    # Contents inside wicker basket:
    # Freshly cut crimson roses & emerald stems on left of basket
    c.px(19, 17, fl[4])
    c.px(20, 16, fl[5])
    c.rect(18, 15, 19, 16, rd[3])
    c.px(18, 15, rd[5])
    c.px(21, 17, rd[4])
    # Steel pruning secateurs & cream linen glove draped on right of basket
    c.line(23, 18, 26, 14, st[5])
    c.line(24, 18, 27, 15, st[6])
    c.rect(25, 18, 27, 21, cr[5])  # draped gardening glove cuff
    c.px(26, 21, cr[3])

    # Arched wicker carry handle over basket (x=21..24, y=11..18)
    c.vline(22, 12, 18, cd[4])
    c.vline(23, 12, 18, cd[2])
    c.hline(22, 23, 11, cd[5])

    c.outline_silhouette(dw[0], 2, 8, 29, 30)
    c.shadow_under(6, 28, 28, 30, kr[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w01-cns-tbl", 3, 2, "Class B", make_cns_tbl),
    ("gm-w01-cns-ros", 2, 3, "Class A", make_cns_ros),
    ("gm-w01-cns-plm", 3, 4, "Class A", make_cns_plm),
    ("gm-w01-cns-bnk", 3, 2, "Class B", make_cns_bnk),
    ("gm-w01-cns-trr", 2, 3, "Class A", make_cns_trr),
    ("gm-w01-cns-fnt", 3, 3, "Class A", make_cns_fnt),
    ("gm-w01-cns-cag", 2, 3, "Class A", make_cns_cag),
    ("gm-w01-cns-bnc", 3, 2, "Class B", make_cns_bnc),
    ("gm-w01-cns-orc", 3, 3, "Class A", make_cns_orc),
    ("gm-w01-cns-can", 2, 2, "Class B", make_cns_can),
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
    cell_w, cell_h = 328, 376
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 16, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM01 Gothic Manor Salon - Batch gm01_b08 Conservatory & Black-Rose Props (4x QA | gothic-manor.json)",
        fill=(232, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 25, 38, 255),
            outline=(70, 66, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 40, 56, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 50, 68, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 70, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 70, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(108, 102, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(40, 36, 52, 255), outline=(114, 108, 136, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 240, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 168, 192, 255))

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

    verify_against_catalog("gm01_b08", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
