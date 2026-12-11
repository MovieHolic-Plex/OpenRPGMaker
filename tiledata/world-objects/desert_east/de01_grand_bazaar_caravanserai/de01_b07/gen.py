#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE01 batch de01_b07.

Slug: de01_grand_bazaar_caravanserai / Batch: de01_b07
Title: 보석상·향수병·천문학 도구·고서·양피지 상점 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_NAME = "de01_b07"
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
# 1. de-w01-shp-prf (3x3 = 48x48, Class A)
# Ornate rose-curtained perfumer stall glittering with faceted pink, gold, and cyan glass flacons.
# ---------------------------------------------------------------------------
def make_shp_prf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    cd = R["cedar"]
    wd = R["wood"]
    pk = R["pink"]
    mp = R["maple"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    cr = R["cream"]
    wh = R["white"]

    c.shadow_under(5, 43, 43, 44, wd[0])

    # Back interior shadow backdrop & shelf (y=12..25)
    c.rect(7, 11, 40, 26, mp[0])
    c.rect(9, 17, 38, 19, cd[3])
    c.hline(9, 38, 17, cd[5])

    # Rear-shelf perfume bottles (pink, gold, cyan)
    for bx, col_a, col_b in ((12, pk[3], pk[5]), (17, yl[3], yl[5]), (23, tl[3], tl[5]), (29, pk[2], pk[4]), (34, gl[3], gl[6])):
        c.ellipse(bx, 15, 2.0, 2.0, col_a)
        c.px(bx - 1, 14, col_b)
        c.px(bx, 12, yl[4])

    # Four carved cedar posts & top canopy roof plane (y=3..12)
    c.poly([(4, 9), (43, 9), (40, 4), (7, 4)], pk[2])
    # Striped rose-pink & cream silk roof top plane (3/4 top visible!)
    for sx in range(7, 40, 4):
        col_top = pk[4] if ((sx - 7) // 4) % 2 == 0 else cr[5]
        c.poly([(sx, 9), (min(40, sx + 3), 9), (min(39, sx + 3), 4), (max(7, sx), 4)], col_top)
    c.hline(7, 40, 4, cr[6])
    # Scalloped rose & gold valance front (y=10..13)
    c.rect(4, 9, 43, 12, pk[3])
    c.hline(4, 43, 9, yl[4])
    for vx in range(5, 42, 4):
        c.hline(vx, vx + 2, 13, pk[2])
        c.px(vx + 1, 14, yl[4])

    # Tied-back rose silk curtains on left and right posts (y=13..28)
    c.poly([(4, 13), (10, 13), (8, 22), (7, 27), (4, 27)], pk[3])
    c.vline(5, 14, 25, pk[4])
    c.hline(4, 8, 22, yl[4])
    c.poly([(37, 13), (43, 13), (43, 27), (40, 27), (39, 22)], pk[2])
    c.vline(41, 14, 25, pk[3])
    c.hline(39, 43, 22, yl[4])

    # Counter top plane (x=4..43, y=24..33) + carved front apron (y=34..43)
    c.chamfer_rect(4, 24, 43, 43, 1, wd[2])
    c.rect(5, 24, 42, 32, cr[5])
    c.hline(5, 42, 24, cr[6])
    c.frame(6, 25, 41, 31, pk[3])
    # Carved cedar & rose-velvet front elevation (y=33..42)
    c.rect(5, 33, 42, 42, cd[3])
    c.hline(5, 42, 33, cd[5])
    for px_p in (10, 21, 32):
        c.rect(px_p, 35, px_p + 6, 40, mp[2])
        c.frame(px_p, 35, px_p + 6, 40, yl[3])
        c.px(px_p + 3, 37, pk[4])

    # Foreground faceted glass perfume flacons on counter top plane (y=20..30)
    flacons = (
        (11, 28, pk[3], pk[5], yl[4]),
        (17, 29, tl[3], tl[5], yl[5]),
        (23, 27, yl[3], yl[5], pk[4]),
        (29, 29, gl[4], gl[6], yl[4]),
        (35, 28, pk[2], pk[4], yl[5]),
    )
    for fx, fy, body_c, hi_c, cap_c in flacons:
        c.chamfer_rect(fx - 2, fy - 3, fx + 2, fy, 1, body_c)
        c.px(fx - 1, fy - 2, hi_c)
        c.px(fx, fy - 4, yl[3])
        c.px(fx, fy - 5, cap_c)

    c.outline_silhouette(ink)

    # Crisp glass sparkle highlights after outline
    for gx, gy in ((10, 26), (16, 27), (22, 25), (28, 27), (34, 26)):
        c.px(gx, gy, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. de-w01-shp-ast (3x2 = 48x32, Class B)
# Scholar's bazaar display bench showcasing brass astrolabes, hourglasses, and star globes.
# ---------------------------------------------------------------------------
def make_shp_ast() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    cd = R["cedar"]
    wd = R["wood"]
    nv = R["navy"]
    bl = R["blue"]
    yl = R["yellow"]
    orng = R["orange"]
    gl = R["glass"]
    cr = R["cream"]

    c.shadow_under(5, 43, 28, 29, wd[0])

    # Carved cedar scholar bench: top plane (x=4..43, y=12..19) + front apron & legs (y=20..28)
    for lx in (5, 23, 40):
        c.rect(lx, 20, lx + 2, 28, wd[2])
        c.vline(lx, 20, 28, cd[4])
    c.chamfer_rect(4, 12, 43, 23, 1, wd[2])
    c.rect(5, 12, 42, 19, nv[2])
    c.frame(5, 12, 42, 19, yl[3])
    c.hline(5, 42, 12, yl[4])
    # Front carved rail
    c.rect(5, 20, 42, 22, cd[3])
    for sx in range(8, 40, 5):
        c.px(sx, 21, yl[4])

    # Left: Upright pierced brass astrolabe on pedestal (cx=13, y=4..17)
    c.ellipse(13, 16.5, 3.2, 1.3, yl[3])
    c.vline(13, 13, 16, yl[4])
    c.ellipse(13, 9, 4.5, 4.5, orng[3])
    c.ellipse(13, 9, 3.4, 3.4, nv[1])
    c.ellipse_ring(13, 9, 4.2, 4.2, yl[4])
    c.line(10, 11, 16, 7, yl[5])
    c.hline(10, 16, 9, yl[3])
    c.px(13, 4, yl[5])

    # Center: Brass & aqua-glass twin-bulb hourglass + small pocket compass (x=21..30, y=6..17)
    c.hline(22, 27, 7, yl[4])
    c.hline(22, 27, 16, yl[3])
    c.vline(22, 7, 16, orng[3])
    c.vline(27, 7, 16, yl[4])
    # Upper & lower glass bulbs
    c.poly([(23, 8), (26, 8), (25, 11), (24, 11)], gl[4])
    c.poly([(24, 12), (25, 12), (26, 15), (23, 15)], gl[4])
    c.px(23, 9, gl[6])
    c.hline(23, 26, 15, yl[4])
    c.px(24, 13, yl[5])
    # Pocket brass compass beside hourglass
    c.ellipse(30, 16.5, 2.0, 1.2, yl[4])
    c.px(30, 16, cr[5])

    # Right: Lapis-blue celestial star globe in brass meridian cradle (cx=36, y=4..17)
    c.ellipse(36, 16.5, 3.5, 1.4, yl[2])
    c.vline(36, 14, 16, yl[4])
    c.ellipse(36, 9.5, 4.4, 4.4, bl[2])
    c.ellipse(35.3, 8.8, 3.2, 3.2, bl[3])
    c.ellipse(34.6, 8.0, 1.8, 1.8, bl[4])
    # Brass meridian ring & golden constellation dots
    c.ellipse_ring(36, 9.5, 4.6, 2.0, yl[4])
    for sx, sy in ((35, 7), (37, 8), (34, 10), (37, 11)):
        c.px(sx, sy, yl[5])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 3. de-w01-shp-bks (3x3 = 48x48, Class A)
# Shaded cedar bookstall stacked with leather-bound Arabic folios, inkwells, and reed pens.
# ---------------------------------------------------------------------------
def make_shp_bks() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    cd = R["cedar"]
    wd = R["wood"]
    tl = R["teal"]
    cr = R["cream"]
    rd = R["red"]
    bl = R["blue"]
    yl = R["yellow"]
    ch = R["cha"]
    sw = R["straw"]

    c.shadow_under(5, 43, 43, 44, wd[0])

    # Back wooden bookcase wall & upright cedar posts (x=5..42, y=11..26)
    c.rect(6, 11, 41, 26, wd[1])
    c.rect(7, 18, 40, 20, cd[3])
    # Upright gold-tooled Arabic leather folios on upper back shelf (y=12..18)
    book_cols = (rd[3], bl[3], ch[4], tl[3], rd[2], ch[3], bl[2], rd[4], tl[2], ch[5])
    for idx, bx in enumerate(range(9, 39, 3)):
        bcol = book_cols[idx % len(book_cols)]
        c.rect(bx, 12 + (idx % 2), bx + 2, 18, bcol)
        c.px(bx + 1, 14, yl[4])
        c.px(bx + 1, 16, yl[3])

    # Slanted teal-and-cream striped bazaar shade roof top plane (y=3..11)
    for sx in range(5, 42, 4):
        scol = tl[3] if ((sx - 5) // 4) % 2 == 0 else cr[4]
        shi = tl[4] if ((sx - 5) // 4) % 2 == 0 else cr[5]
        c.poly([(sx, 10), (min(42, sx + 3), 10), (min(40, sx + 3), 3), (max(7, sx), 3)], scol)
        c.hline(max(7, sx), min(40, sx + 2), 4, shi)
    c.hline(5, 42, 10, yl[4])
    for vx in range(6, 42, 4):
        c.hline(vx, vx + 2, 11, tl[2])

    # Side posts
    c.rect(5, 11, 7, 26, cd[3])
    c.rect(40, 11, 42, 26, cd[2])

    # Wide front desk top plane (x=4..43, y=24..33) + lower book cubby elevation (y=34..43)
    c.chamfer_rect(4, 24, 43, 43, 1, wd[2])
    c.rect(5, 24, 42, 32, cd[4])
    c.hline(5, 42, 24, cd[6])
    c.hline(5, 42, 33, wd[2])

    # Lower front shelf cubbies filled with horizontal folio stacks & scroll tubes (y=35..42)
    c.rect(7, 35, 22, 41, wd[1])
    c.rect(25, 35, 40, 41, wd[1])
    c.rect(8, 36, 15, 38, rd[3])
    c.hline(9, 14, 37, cr[5])
    c.rect(8, 39, 16, 41, bl[3])
    c.hline(9, 15, 40, cr[4])
    for sx_c, sy_c in ((19, 37), (19, 40), (28, 37), (32, 37), (36, 37), (30, 40), (34, 40)):
        c.ellipse(sx_c, sy_c, 1.5, 1.3, cr[4])
        c.px(sx_c, sy_c, cr[6])

    # On the desk top plane:
    # Left: Stacked leather folios with gold clasp (x=7..15, y=22..30)
    c.rect(7, 26, 15, 30, ch[3])
    c.hline(8, 14, 29, cr[5])
    c.rect(8, 23, 15, 26, rd[3])
    c.rect(9, 23, 14, 25, rd[4])
    c.px(11, 24, yl[5])

    # Center: Open illuminated Arabic manuscript folio (x=18..30, y=25..31)
    c.rect(18, 25, 30, 31, rd[2])
    c.rect(19, 25, 23, 30, cr[5])
    c.rect(25, 25, 29, 30, cr[5])
    c.vline(24, 25, 30, cr[3])
    # Illuminated lapis & gold frontispiece + Arabic script lines
    c.rect(20, 26, 22, 28, bl[3])
    c.px(21, 27, yl[5])
    c.hline(26, 28, 26, rd[3])
    c.hline(26, 28, 28, wd[2])
    c.hline(20, 22, 29, wd[2])

    # Right: Rolled scrolls + cobalt inkwell & reed pen (x=32..40, y=22..30)
    c.rect(32, 25, 36, 30, cr[4])
    c.hline(32, 36, 25, cr[6])
    c.vline(34, 25, 30, rd[4])
    c.ellipse(39, 28, 1.8, 1.8, bl[3])
    c.px(38, 27, bl[5])
    c.line(39, 27, 42, 22, sw[5])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 4. de-w01-shp-inc (3x2 = 48x32, Class B)
# Aromatic bazaar table piled with golden frankincense resin tears and smoking brass censers.
# ---------------------------------------------------------------------------
def make_shp_inc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    cd = R["cedar"]
    wd = R["wood"]
    yl = R["yellow"]
    orng = R["orange"]
    br = R["brick"]
    cr = R["cream"]
    tl = R["teal"]
    wh = R["white"]

    c.shadow_under(5, 43, 28, 29, wd[0])

    # Carved cedar aromatic table: top plane (x=4..43, y=12..19) + arched legs (y=20..28)
    for lx in (5, 40):
        c.rect(lx, 19, lx + 2, 28, wd[2])
        c.vline(lx, 19, 28, cd[4])
    c.chamfer_rect(4, 12, 43, 22, 1, wd[2])
    c.rect(5, 12, 42, 18, cd[4])
    c.hline(5, 42, 12, cd[6])
    c.rect(6, 13, 41, 17, tl[2])
    c.rect(5, 19, 42, 21, cd[2])
    for ax in range(9, 40, 6):
        c.px(ax, 20, yl[4])

    # Center-left bowl of golden frankincense resin tears (cx=19, cy=15)
    c.ellipse(19, 15.5, 4.5, 2.2, wd[2])
    for fx, fy, fcol in ((17, 14, yl[4]), (19, 13, cr[5]), (21, 14, yl[5]), (18, 15, cr[6]), (20, 15, orng[4])):
        c.ellipse(fx, fy, 1.5, 1.1, fcol)

    # Center-right bowl of dark amber myrrh resin chunks (cx=29, cy=15)
    c.ellipse(29, 15.5, 4.5, 2.2, wd[2])
    for mx, my, mcol in ((27, 14, br[3]), (29, 13, orng[3]), (31, 14, br[4]), (28, 15, orng[4]), (30, 15, br[2])):
        c.ellipse(mx, my, 1.5, 1.1, mcol)

    # Left & Right ornate footed brass incense censers (cx=10 and cx=38)
    for cx in (10, 38):
        c.ellipse(cx, 16.5, 2.8, 1.2, yl[2])
        c.vline(cx, 14, 16, yl[4])
        c.ellipse(cx, 12.5, 3.2, 2.2, orng[3])
        c.ellipse(cx - 0.5, 11.8, 2.4, 1.6, yl[4])
        # Pierced domed lid & spire
        c.poly([(cx - 2.5, 11), (cx + 2.5, 11), (cx + 1, 8), (cx - 1, 8)], yl[3])
        c.px(cx - 1, 9, yl[5])
        c.px(cx, 7, yl[5])

    c.outline_silhouette(ink)

    # Fragrant pale white smoke wisps rising AFTER outline
    for cx in (10, 38):
        c.px(cx, 5, wh[5])
        c.px(cx + 1, 4, wh[6])
        c.px(cx, 2, wh[4])
    return c


# ---------------------------------------------------------------------------
# 5. de-w01-shp-jew (2x2 = 32x32, Class B)
# Rich crimson-velvet bust stand and open casket sparkling with gold filigree necklaces.
# ---------------------------------------------------------------------------
def make_shp_jew() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    cd = R["cedar"]
    wd = R["wood"]
    rd = R["red"]
    mp = R["maple"]
    yl = R["yellow"]
    orng = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    wh = R["white"]

    c.shadow_under(4, 28, 28, 29, wd[0])

    # Velvet-draped gilded showcase pedestal (x=3..28, y=16..28)
    c.chamfer_rect(3, 16, 28, 28, 1, wd[2])
    c.rect(4, 16, 27, 22, mp[2])
    c.hline(4, 27, 16, rd[4])
    c.rect(4, 23, 27, 27, cd[3])
    c.frame(4, 23, 27, 27, yl[3])
    c.px(15, 25, yl[5])

    # Left: Crimson-velvet jewelry bust stand with gold & turquoise necklace (cx=9, y=5..20)
    c.ellipse(9, 19.5, 3.0, 1.3, yl[3])
    c.poly([(5, 11), (13, 11), (11, 18), (7, 18)], rd[2])
    c.poly([(6, 11), (10, 11), (9, 17), (7, 17)], rd[3])
    c.rect(8, 7, 10, 11, rd[3])
    c.px(8, 7, rd[4])
    # Gold filigree collar & turquoise pendant
    c.ellipse_ring(9, 12, 3.2, 2.2, yl[4])
    c.px(7, 13, yl[5])
    c.px(11, 13, yl[5])
    c.px(9, 14, tl[5])
    c.px(9, 15, yl[5])

    # Right: Open brass-bound treasure casket overflowing with gold & gems (x=15..26, y=7..21)
    # Raised open lid at back (y=7..13)
    c.chamfer_rect(15, 7, 26, 13, 1, cd[2])
    c.rect(16, 8, 25, 12, mp[1])
    c.frame(15, 7, 26, 13, yl[3])
    # Casket lower box (y=13..21)
    c.rect(15, 13, 26, 21, cd[3])
    c.frame(15, 13, 26, 21, yl[4])
    c.rect(16, 13, 25, 16, rd[2])
    # Heaped gold filigree necklaces, lapis & ruby jewels, dangling gold chain
    for gx, gy, gcol in ((17, 14, yl[4]), (19, 13, tl[4]), (21, 14, yl[5]), (23, 14, rd[4]), (18, 15, bl[4]), (22, 15, orng[4]), (24, 15, yl[4])):
        c.px(gx, gy, gcol)
    # Dangling gold chain over front rim
    c.px(19, 16, yl[4])
    c.px(20, 17, yl[5])
    c.px(21, 17, yl[4])
    c.px(20, 18, tl[5])

    c.outline_silhouette(ink)

    # Jewel sparkles after outline
    c.px(9, 13, wh[6])
    c.px(21, 13, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. de-w01-shp-scr (2x2 = 32x32, Class B)
# Low portable scribe desk with unrolled parchment, cobalt ink pot, and brass seal stamp.
# ---------------------------------------------------------------------------
def make_shp_scr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    bl = R["blue"]
    yl = R["yellow"]
    rd = R["red"]
    sw = R["straw"]

    c.shadow_under(4, 28, 27, 28, wd[0])

    # Low floor-sitting cedar scribe desk: top plane (x=3..28, y=9..19) + drawer apron & short legs (y=20..27)
    for lx in (4, 25):
        c.rect(lx, 20, lx + 2, 27, wd[2])
        c.vline(lx, 20, 27, cd[4])
    c.chamfer_rect(3, 9, 28, 23, 1, wd[2])
    c.rect(4, 9, 27, 18, cd[4])
    c.hline(4, 27, 9, cd[6])
    # Front drawer panel with brass knob
    c.rect(5, 19, 26, 22, cd[2])
    c.frame(8, 19, 23, 22, wd[1])
    c.px(15, 20, yl[5])
    c.px(16, 20, yl[3])

    # Unrolled Arabic parchment scroll on left/center of desk (x=6..18, y=8..20)
    # Top rolled scroll cylinder
    c.rect(6, 8, 18, 10, cr[4])
    c.hline(6, 18, 8, cr[6])
    c.px(6, 9, cd[3])
    c.px(18, 9, cd[3])
    # Flat parchment sheet + lower curl overhanging front edge slightly
    c.rect(7, 10, 17, 18, cr[5])
    c.rect(7, 18, 17, 20, cr[3])
    c.hline(7, 17, 19, cr[5])
    # Fine calligraphy lines & crimson wax seal
    c.hline(9, 15, 12, rd[3])
    c.hline(9, 15, 14, wd[2])
    c.hline(10, 15, 16, wd[2])
    c.ellipse(15, 17, 1.3, 1.1, rd[3])
    c.px(15, 17, rd[4])

    # Right side of desk: Cobalt ceramic ink pot + diagonal reed pen + upright brass seal stamp
    c.ellipse(22, 13, 2.2, 1.9, bl[2])
    c.ellipse(21.5, 12.5, 1.6, 1.3, bl[4])
    c.px(22, 12, ink)
    # Reed qalam pen resting across inkpot
    c.line(22, 12, 27, 6, sw[5])
    c.line(22, 13, 26, 8, cd[4])
    # Upright brass seal stamp (x=23..25, y=14..17)
    c.ellipse(24, 17, 1.6, 1.0, yl[3])
    c.rect(23, 14, 25, 16, yl[4])
    c.px(24, 13, yl[5])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 7. de-w01-shp-clk (2x3 = 32x48, Class A)
# Carved cedar shop cabinet displaying gleaming brass hourglasses and miniature water clock.
# ---------------------------------------------------------------------------
def make_shp_clk() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    cd = R["cedar"]
    wd = R["wood"]
    yl = R["yellow"]
    orng = R["orange"]
    gl = R["glass"]
    tl = R["teal"]
    pk = R["pink"]
    cr = R["cream"]

    c.shadow_under(5, 27, 43, 44, wd[0])

    # Tall carved cedar cabinet with visible 3/4 top cornice + Moorish arch crest (x=5..26, y=3..43)
    # Pointed arch crown & stepped top roof ledge (y=3..11)
    c.poly([(9, 8), (22, 8), (18, 4), (13, 4)], cd[3])
    c.hline(13, 18, 4, cd[5])
    c.px(15, 6, tl[4])
    c.px(16, 6, yl[5])
    # Visible 3/4 top plane of cabinet cornice (y=8..12)
    c.poly([(5, 11), (26, 11), (24, 8), (7, 8)], cd[5])
    c.hline(5, 26, 11, yl[4])

    # Main cabinet body & base drawer (y=12..43)
    c.rect(5, 12, 26, 43, wd[2])
    c.rect(6, 12, 25, 42, cd[3])
    c.vline(6, 12, 42, cd[5])
    # Base drawer (y=37..41)
    c.rect(8, 37, 23, 41, cd[2])
    c.frame(8, 37, 23, 41, wd[1])
    c.px(15, 39, yl[5])
    c.px(16, 39, yl[4])

    # Upper display alcove: Miniature brass & aqua-glass clepsydra water clock (y=13..24)
    c.rect(8, 13, 23, 24, wd[0])
    c.hline(8, 23, 24, cd[5])
    # Water clock tower on left-center + dial on right
    c.rect(10, 15, 15, 23, gl[3])
    c.rect(11, 18, 14, 22, gl[5])
    c.vline(11, 16, 22, gl[6])
    c.hline(10, 15, 15, yl[4])
    c.hline(10, 15, 23, yl[3])
    # Brass clockwork dial & float arm
    c.line(13, 17, 19, 17, yl[4])
    c.ellipse(19, 19, 2.5, 2.5, yl[4])
    c.px(19, 19, cr[5])
    c.vline(19, 21, 23, orng[3])

    # Lower display alcove: Trio of brass & colored-sand hourglasses (y=26..35)
    c.rect(8, 26, 23, 35, wd[0])
    c.hline(8, 23, 35, cd[5])
    for hx, sand_c in ((10, pk[4]), (15, yl[4]), (20, cr[5])):
        c.hline(hx - 1, hx + 2, 28, yl[4])
        c.hline(hx - 1, hx + 2, 34, yl[3])
        c.rect(hx, 29, hx + 1, 30, gl[5])
        c.rect(hx, 32, hx + 1, 33, sand_c)
        c.px(hx, 31, yl[5])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 8. de-w01-shp-mir (2x2 = 32x32, Class B)
# Velvet bazaar tray displaying ornate silver hand mirrors, combs, and kohl flasks.
# ---------------------------------------------------------------------------
def make_shp_mir() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    cd = R["cedar"]
    wd = R["wood"]
    mp = R["maple"]
    cw = R["coolwhite"]
    gl = R["glass"]
    tl = R["teal"]
    pk = R["pink"]
    cr = R["cream"]
    bl = R["blue"]
    yl = R["yellow"]

    c.shadow_under(4, 28, 27, 28, wd[0])

    # Velvet-lined gilded bazaar tray table (x=3..28, y=11..27)
    for lx in (4, 25):
        c.rect(lx, 20, lx + 2, 27, wd[2])
        c.vline(lx, 20, 27, cd[4])
    c.chamfer_rect(3, 11, 28, 22, 2, cd[3])
    c.chamfer_rect(4, 12, 27, 19, 1, mp[2])
    c.hline(5, 26, 11, yl[4])
    c.hline(4, 27, 20, cd[5])

    # Left: Ornate silver & mother-of-pearl oval hand mirror (cx=10, y=6..19)
    c.ellipse(10, 11, 4.4, 4.8, cw[3])
    c.ellipse_ring(10, 11, 4.2, 4.6, cw[5])
    # Mother-of-pearl nacre inlay dots
    for nx, ny, ncol in ((7, 9, tl[5]), (13, 9, pk[5]), (7, 13, pk[5]), (13, 13, tl[5]), (10, 6, cw[5])):
        c.px(nx, ny, ncol)
    # Beveled reflective mirror glass with diagonal sheen
    c.ellipse(10, 11, 2.8, 3.2, gl[4])
    c.line(8, 12, 11, 9, gl[6])
    c.px(9, 10, cw[5])
    # Silver mirror handle extending down-left
    c.line(9, 15, 7, 19, cw[4])
    c.line(10, 15, 8, 19, cw[2])

    # Center: Carved ivory comb (x=14..19, y=14..18)
    c.rect(14, 14, 19, 16, cr[5])
    c.hline(14, 19, 14, cr[6])
    for tx in range(14, 20, 2):
        c.vline(tx, 16, 18, cr[4])

    # Right: Pair of brass-and-lapis kohl flasks with wand (x=21..26, y=8..18)
    c.ellipse(22, 15, 2.0, 2.5, bl[3])
    c.px(21, 14, bl[5])
    c.vline(22, 10, 13, yl[4])
    c.px(22, 9, yl[5])
    c.line(22, 9, 25, 7, yl[5])
    # Second smaller rose/gold kohl bottle
    c.ellipse(25, 16.5, 1.5, 1.8, pk[3])
    c.px(25, 14, yl[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 9. de-w01-shp-sft (3x2 = 48x32, Class B)
# Heavy iron-bound moneychanger table with brass coin scale, stacked gold dinars, and strongbox.
# ---------------------------------------------------------------------------
def make_shp_sft() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ku = R["kuro"]
    md = R["midori"]
    yl = R["yellow"]
    orng = R["orange"]
    cw = R["coolwhite"]

    c.shadow_under(5, 43, 28, 29, dw[0])

    # Heavy iron-bound table: top plane (x=4..43, y=11..19) + studded front & stout legs (y=20..28)
    for lx in (5, 22, 40):
        c.rect(lx, 20, lx + 3, 28, dw[2])
        c.vline(lx, 20, 28, ku[4])
    c.chamfer_rect(4, 11, 43, 23, 1, dw[2])
    c.rect(5, 11, 42, 18, wd[4])
    c.hline(5, 42, 11, cd[5])
    # Green baize counting cloth inset
    c.rect(7, 12, 40, 17, md[3])
    c.hline(7, 40, 12, md[2])
    # Iron corner straps & rivets along front elevation
    c.rect(4, 19, 43, 22, ku[2])
    c.hline(4, 43, 19, ku[4])
    for rx in range(7, 42, 5):
        c.px(rx, 20, yl[4])

    # Left: Iron-bound strongbox chest on table (x=7..16, y=7..16)
    c.chamfer_rect(7, 7, 16, 16, 1, dw[2])
    c.rect(8, 7, 15, 11, dw[4])
    c.hline(8, 15, 7, cd[4])
    c.vline(8, 7, 16, ku[4])
    c.vline(15, 7, 16, ku[3])
    c.rect(11, 11, 12, 13, yl[4])
    c.px(11, 11, yl[5])

    # Center: Precision twin-pan brass coin scale (cx=24, y=4..16)
    c.ellipse(24, 16, 2.5, 1.1, yl[3])
    c.vline(24, 5, 16, yl[4])
    c.hline(19, 29, 6, yl[5])
    c.px(24, 4, yl[5])
    # Left & right suspended brass coin pans
    for px_pan in (19, 29):
        c.line(px_pan, 6, px_pan - 1, 12, yl[3])
        c.line(px_pan, 6, px_pan + 1, 12, yl[3])
        c.hline(px_pan - 2, px_pan + 2, 13, yl[4])
        c.px(px_pan, 12, yl[5])

    # Right: Stacked gold dinar & silver dirham columns + small abacus (x=33..41, y=9..17)
    for gx, top_y, col_main, col_hi in ((33, 11, yl[3], yl[5]), (36, 12, yl[4], yl[5]), (39, 13, cw[3], cw[5])):
        c.rect(gx, top_y, gx + 1, 16, col_main)
        c.px(gx, top_y, col_hi)
        c.px(gx + 1, top_y + 2, orng[3] if col_main != cw[3] else cw[2])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 10. de-w01-shp-sgn (2x3 = 32x48, Class A)
# Wrought-iron desert shop sign displaying a gilded crescent moon and eight-pointed star.
# ---------------------------------------------------------------------------
def make_shp_sgn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    cr = R["cream"]
    st = R["stone"]
    tl = R["teal"]
    ku = R["kuro"]
    nv = R["navy"]
    yl = R["yellow"]
    orng = R["orange"]
    wh = R["white"]

    c.shadow_ellipse(11, 44, 7, 2.2, st[0])

    # Carved sandstone & teal-tile 3/4 street plinth base (x=5..15, y=34..44)
    c.chamfer_rect(5, 34, 15, 43, 1, st[2])
    c.rect(6, 34, 14, 37, cr[4])
    c.hline(6, 14, 34, cr[5])
    c.rect(6, 38, 14, 42, cr[3])
    c.hline(7, 13, 40, tl[3])
    c.px(8, 40, tl[5])

    # Tall fluted wrought-iron post (x=9..11, y=5..35) with brass collars
    c.rect(9, 6, 11, 35, ku[2])
    c.vline(9, 6, 35, ku[5])
    for cy_col in (10, 22, 33):
        c.hline(8, 12, cy_col, yl[4])
    # Finial spear-bud at top of post
    c.ellipse(10, 5, 1.8, 2.0, yl[4])
    c.px(9, 4, yl[5])

    # Scrolled wrought-iron horizontal bracket arm & spiral curls (x=12..27, y=7..14)
    c.rect(12, 8, 27, 9, ku[3])
    c.hline(12, 27, 8, ku[5])
    c.line(12, 14, 17, 9, ku[4])
    c.ellipse_ring(15, 12, 2.0, 2.0, ku[4])
    c.ellipse_ring(25, 11, 1.8, 1.8, ku[4])
    # Hanging chains at x=16 and x=24
    c.vline(16, 10, 15, yl[3])
    c.vline(24, 10, 15, yl[3])

    # Hanging astrological medallion sign (cx=20, cy=23, r=7.5)
    c.ellipse(20, 23, 7.6, 7.6, yl[3])
    c.ellipse(20, 23, 6.4, 6.4, nv[1])
    c.ellipse_ring(20, 23, 7.2, 7.2, yl[4])

    # Gilded crescent moon on left-bottom of medallion
    for y in range(18, 29):
        for x in range(15, 25):
            in_outer = ((x - 19.2) / 4.5) ** 2 + ((y - 23.2) / 4.5) ** 2 <= 1.0
            in_cut = ((x - 21.0) / 3.6) ** 2 + ((y - 22.4) / 3.6) ** 2 <= 1.0
            if in_outer and not in_cut:
                c.px(x, y, yl[4] if x + y < 43 else orng[3])
    c.px(16, 21, yl[5])
    c.px(16, 22, yl[5])

    # Crisp 8-pointed golden star nestled inside crescent (cx=22, cy=22)
    c.hline(20, 24, 22, yl[5])
    c.vline(22, 20, 24, yl[5])
    c.px(21, 21, yl[4])
    c.px(23, 21, yl[4])
    c.px(21, 23, yl[4])
    c.px(23, 23, yl[4])

    # Dangling brass teardrop charm below medallion
    c.vline(20, 31, 34, yl[4])
    c.px(20, 34, yl[5])

    c.outline_silhouette(ink)
    c.px(22, 22, wh[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w01-shp-prf", 3, 3, "Class A", make_shp_prf),
    ("de-w01-shp-ast", 3, 2, "Class B", make_shp_ast),
    ("de-w01-shp-bks", 3, 3, "Class A", make_shp_bks),
    ("de-w01-shp-inc", 3, 2, "Class B", make_shp_inc),
    ("de-w01-shp-jew", 2, 2, "Class B", make_shp_jew),
    ("de-w01-shp-scr", 2, 2, "Class B", make_shp_scr),
    ("de-w01-shp-clk", 2, 3, "Class A", make_shp_clk),
    ("de-w01-shp-mir", 2, 2, "Class B", make_shp_mir),
    ("de-w01-shp-sft", 3, 2, "Class B", make_shp_sft),
    ("de-w01-shp-sgn", 2, 3, "Class A", make_shp_sgn),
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
    cell_w, cell_h = 336, 368
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 20, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        f"DE01 Grand Bazaar & Caravanserai - Batch {BATCH_NAME} Perfumer, Scholar & Jeweler (4x QA | fable-city.json)",
        fill=(244, 236, 220, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 30, 40, 255),
            outline=(84, 72, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 260
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 46, 56, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(62, 55, 66, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 74, 88, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 74, 88, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(116, 102, 112, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 42, 52, 255), outline=(122, 106, 116, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 170, 166, 255))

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

    verify_against_catalog(BATCH_NAME, generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
