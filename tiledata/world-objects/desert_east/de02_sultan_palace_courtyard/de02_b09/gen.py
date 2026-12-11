#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE02 batch de02_b09.

Slug: de02_sultan_palace_courtyard / Batch: de02_b09
Title: 궁전 정원 석류나무·오렌지 화분·공작새 횃대·모자이크 길 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down; courtyard trees feature multi-lobed clustered foliage.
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
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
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


def draw_leaf_lobe(c: Canvas, cx: int, cy: int, r: int, shade_shift: int = 0) -> None:
    """Sculpt one multi-tufted organic leaf puff (keyaki-style 2-4px leaf clusters, never a smooth oval)."""
    fl = R["foliage"]
    gr = R["green"]
    # Scalloped peripheral sub-tufts creating jagged organic leaf silhouette
    offsets = [
        (-r + 1, -1, max(2, r - 2), fl[min(5, 3 + shade_shift)]),
        (r - 1, 0, max(2, r - 2), fl[max(1, 2 + shade_shift)]),
        (0, -r + 1, max(2, r - 2), fl[min(5, 4 + shade_shift)]),
        (-1, r - 1, max(2, r - 2), fl[max(1, 1 + shade_shift)]),
        (-r // 2 - 1, -r // 2, max(2, r - 2), gr[min(4, 3 + shade_shift)]),
        (r // 2 + 1, r // 2, max(2, r - 2), fl[max(0, 1 + shade_shift)]),
    ]
    # Dark underside crevice base
    c.ellipse(cx + 0.5, cy + 1.0, r + 0.4, r - 0.3, fl[max(0, 1 + shade_shift)])
    for ox, oy, sr, col in offsets:
        c.ellipse(cx + ox, cy + oy, sr, sr - 0.3, col)
    # Jagged 2-3px leaf tips jutting organically around the lobe
    for tx, ty, tcol in (
        (cx - r - 1, cy - 1, fl[min(5, 3 + shade_shift)]),
        (cx - r, cy - 2, fl[min(5, 4 + shade_shift)]),
        (cx - 2, cy - r - 1, fl[min(6, 5 + shade_shift)]),
        (cx + 2, cy - r, gr[min(4, 3 + shade_shift)]),
        (cx + r + 1, cy, fl[max(1, 2 + shade_shift)]),
        (cx + r, cy + 2, fl[max(0, 1 + shade_shift)]),
        (cx - 1, cy + r, fl[max(0, 1 + shade_shift)]),
    ):
        c.px(tx, ty, tcol)
    # Inner top-left sunlit leaf clusters (2-3px discrete leaf clumps, not smooth gradient)
    for lx, ly in ((cx - 2, cy - 2), (cx + 1, cy - 3), (cx - 4, cy)):
        c.rect(lx, ly, lx + 1, ly + 1, fl[min(5, 4 + shade_shift)])
        c.px(lx, ly, fl[min(6, 5 + shade_shift)])
    # Deep leaf crevice dimples inside the puff
    c.px(cx + 2, cy + 2, fl[max(0, 1 + shade_shift)])
    c.px(cx - 1, cy + 3, fl[max(0, 1 + shade_shift)])
    c.px(cx + 3, cy - 1, gr[max(1, 2 + shade_shift)])


# ---------------------------------------------------------------------------
# 1. de-w02-gdn-pom (3x4 = 48x64, Class A)
# Lush courtyard pomegranate tree with clustered multi-lobed emerald foliage and bright crimson fruits.
# ---------------------------------------------------------------------------
def make_gdn_pom() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    sl = R["soil"]
    cr = R["cream"]
    tl = R["teal"]
    yl = R["yellow"]
    fl = R["foliage"]
    rd = R["red"]
    mp = R["maple"]
    pk = R["pink"]
    ink = R["ink"]

    # Octagonal Sandstone & Turquoise-Tile Courtyard Tree Curb (y=51..60)
    c.chamfer_rect(10, 51, 37, 56, 4, cr[5])
    c.chamfer_rect(12, 52, 35, 55, 3, sl[1])
    c.hline(14, 33, 53, sl[2])
    # Front curb stone face with turquoise tile band
    c.chamfer_rect(10, 56, 37, 60, 2, cr[3])
    c.hline(13, 34, 56, cr[6])
    for tx in range(14, 34, 4):
        c.rect(tx, 58, tx + 1, 59, tl[4])
        c.px(tx + 2, 58, yl[4])

    # Gnarled Multi-Stemmed Pomegranate Trunk & Forked Limbs (y=34..54)
    c.rect(21, 39, 26, 54, wd[3])
    c.vline(21, 40, 54, cd[4])
    c.vline(22, 39, 53, wd[4])
    c.vline(26, 39, 54, wd[1])
    # Bark knots & flared root buttress
    c.rect(19, 52, 27, 54, wd[3])
    c.px(20, 53, cd[4])
    c.px(24, 46, dw[1])
    # Forked branches reaching into canopy crevices
    c.line(22, 40, 15, 33, wd[3])
    c.line(21, 40, 14, 33, cd[4])
    c.line(25, 40, 32, 33, wd[2])

    # Multi-Lobed Clustered Organic Pomegranate Canopy (9 distinct overlapping leaf puffs!)
    # Layer 1: Deep lower/rear shadow lobes
    draw_leaf_lobe(c, 13, 31, 6, shade_shift=-1)
    draw_leaf_lobe(c, 35, 31, 6, shade_shift=-1)
    draw_leaf_lobe(c, 24, 34, 6, shade_shift=-1)
    # Carve deep dark valley crevices above lower lobes before layering mid lobes
    c.hline(16, 21, 29, fl[0])
    c.hline(27, 32, 29, fl[0])

    # Layer 2: Broad mid-canopy spreading lobes (left sunlit, right shaded)
    draw_leaf_lobe(c, 11, 22, 6, shade_shift=0)
    draw_leaf_lobe(c, 37, 22, 6, shade_shift=-1)
    draw_leaf_lobe(c, 24, 24, 7, shade_shift=0)
    # Distinct crevice valleys separating mid and crown puffs
    for vx, vy in ((16, 19), (17, 20), (30, 20), (31, 21), (22, 29), (26, 29)):
        c.px(vx, vy, fl[0])
        c.px(vx, vy + 1, fl[1])

    # Layer 3: Upper sunlit crown lobes (top-left brightest)
    draw_leaf_lobe(c, 16, 14, 6, shade_shift=1)
    draw_leaf_lobe(c, 31, 15, 6, shade_shift=0)
    draw_leaf_lobe(c, 23, 10, 6, shade_shift=1)

    # Outline tree & planter silhouette cleanly with deep forest/wood tone
    c.outline_silhouette(fl[0], 0, 0, 47, 42)
    c.outline_silhouette(dw[1], 0, 41, 47, 62)

    # Plump Hanging Crimson Pomegranates nestled among leaf lobes (drawn crisply with calyx!)
    pomegranates = [
        (11, 25), (18, 17), (28, 13), (35, 24), (22, 27), (15, 33), (31, 32), (25, 20)
    ]
    for fx, fy in pomegranates:
        c.rect(fx - 1, fy - 1, fx + 1, fy + 1, rd[2])
        c.rect(fx - 1, fy - 1, fx, fy, rd[4])
        c.px(fx - 1, fy - 1, pk[5])  # sunlit ruby skin glint
        c.px(fx + 1, fy + 1, mp[2])  # shaded fruit underside
        c.px(fx, fy + 2, rd[3])      # signature pomegranate calyx crown tip!

    c.shadow_under(12, 40, 60, 62, ink[0])
    return c


# ---------------------------------------------------------------------------
# 2. de-w02-gdn-org (2x3 = 32x48, Class A)
# Ornamental dwarf citrus tree heavy with bright orange fruits in a glazed turquoise pot.
# ---------------------------------------------------------------------------
def make_gdn_org() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    sl = R["soil"]
    tl = R["teal"]
    nv = R["navy"]
    yl = R["yellow"]
    og = R["orange"]
    fl = R["foliage"]
    wh = R["white"]
    ink = R["ink"]

    # Glazed Turquoise & Gold Palace Ceramic Planter Pot (y=30..44)
    # 3/4 Elliptical Rim & Dark Soil Bed
    c.ellipse(15.5, 32.0, 7.5, 2.6, tl[4])
    c.ellipse(15.5, 32.0, 5.8, 1.8, sl[1])
    # Flared ceramic pot body with gold chevron band
    c.poly([(8, 32), (23, 32), (21, 42), (10, 42)], tl[3])
    c.poly([(9, 33), (14, 33), (13, 42), (10, 42)], tl[4])
    c.poly([(19, 33), (23, 32), (21, 42), (18, 42)], tl[2])
    c.hline(9, 22, 36, nv[2])
    for gx in range(10, 22, 3):
        c.px(gx, 36, yl[4])
        c.px(gx + 1, 37, yl[3])
    # Molded foot ring
    c.rect(10, 42, 21, 44, yl[3])
    c.hline(10, 16, 42, yl[4])

    # Slender Woody Citrus Trunk & Branches (y=22..32)
    c.rect(14, 23, 17, 32, wd[3])
    c.vline(14, 24, 32, cd[4])
    c.vline(17, 24, 32, wd[1])

    # Multi-Lobed Clustered Dwarf Citrus Canopy (6 overlapping scalloped puffs, y=4..26)
    draw_leaf_lobe(c, 9, 20, 5, shade_shift=-1)
    draw_leaf_lobe(c, 22, 20, 5, shade_shift=-1)
    draw_leaf_lobe(c, 15, 21, 5, shade_shift=0)
    c.px(12, 18, fl[0])
    c.px(19, 18, fl[0])
    draw_leaf_lobe(c, 11, 13, 5, shade_shift=1)
    draw_leaf_lobe(c, 20, 14, 5, shade_shift=0)
    draw_leaf_lobe(c, 15, 8, 5, shade_shift=1)

    c.outline_silhouette(fl[0], 0, 0, 31, 27)
    c.outline_silhouette(dw[1], 0, 27, 31, 46)

    # Bright Golden Oranges & Fragrant White Citrus Blossoms
    for ox, oy in ((9, 18), (14, 14), (21, 16), (17, 9), (12, 22), (20, 22)):
        c.rect(ox, oy, ox + 1, oy + 1, og[4])
        c.px(ox, oy, yl[4])
        c.px(ox + 1, oy + 1, og[3])
    # Tiny white 3-pixel citrus flowers
    for bx, by in ((11, 9), (18, 13), (15, 19)):
        c.px(bx, by, wh[6])
        c.px(bx + 1, by, yl[5])

    c.shadow_ellipse(16.5, 44.5, 7.5, 2.0, ink[0])
    return c


# ---------------------------------------------------------------------------
# 3. de-w02-gdn-pea (2x3 = 32x48, Class A)
# Carved marble-and-gold garden perch stand accented with turquoise feather motif.
# ---------------------------------------------------------------------------
def make_gdn_pea() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    cr = R["cream"]
    wh = R["white"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    nv = R["navy"]
    ink = R["ink"]

    # Stepped 3/4 Octagonal Cream-Marble & Turquoise Tile Pedestal Base (y=38..45)
    c.chamfer_rect(6, 41, 25, 44, 2, cr[3])
    c.chamfer_rect(7, 39, 24, 42, 2, wh[5])
    c.hline(9, 22, 39, wh[6])
    for tx in range(9, 23, 4):
        c.px(tx, 43, tl[4])
        c.px(tx + 1, 43, yl[4])

    # Slender Fluted Cream-Marble Shaft with Gilded Rings (y=21..39)
    c.rect(13, 21, 18, 39, cr[4])
    c.vline(13, 21, 39, wh[5])
    c.vline(14, 21, 39, wh[6])
    c.vline(18, 21, 39, cr[2])
    c.hline(12, 19, 30, yl[4])
    c.hline(12, 19, 38, yl[3])

    # Horizontal Gilded Cedar/Brass Royal Perch Bar & Twin Feeding Cups (y=19..26)
    c.rect(4, 19, 27, 21, yl[3])
    c.hline(4, 27, 19, yl[4])
    # Left & right turquoise-enamel nectar/seed cups at perch ends
    for cx0 in (3, 25):
        c.rect(cx0, 17, cx0 + 3, 20, tl[4])
        c.hline(cx0, cx0 + 3, 17, yl[4])
        c.vline(cx0 + 1, 21, 24, yl[3])  # hanging golden tassel chain
        c.px(cx0 + 1, 25, tl[4])

    # Moorish Gilded Arch Hoop & Fanning Turquoise Peacock-Eye Crest above Perch (y=3..19)
    # Open gilded arch ring rising from perch bar
    c.vline(8, 11, 19, yl[4])
    c.vline(23, 11, 19, yl[3])
    c.line(8, 11, 13, 7, yl[4])
    c.line(23, 11, 18, 7, yl[3])
    c.hline(13, 18, 7, yl[4])

    # Fanning Peacock Feather Medallion Crest crowning the arch (y=2..9)
    for fx, fy in ((11, 5), (13, 3), (15, 2), (16, 2), (18, 3), (20, 5)):
        c.vline(fx, fy, 7, tl[3])
        c.px(fx, fy, tl[5])
        c.px(fx, fy + 1, nv[3])  # peacock eye-spot!
        c.px(fx, fy + 2, yl[4])
    c.ellipse(15.5, 7.0, 2.5, 1.8, yl[4])
    c.px(15, 7, bl[4])
    c.px(16, 7, tl[5])

    c.outline_silhouette(st[1])
    c.px(15, 2, yl[5])
    c.px(13, 19, yl[5])
    c.shadow_under(8, 27, 44, 46, ink[0])
    return c


# ---------------------------------------------------------------------------
# 4. de-w02-gdn-cyp (2x5 = 32x80, Class A)
# Slender classical Mediterranean courtyard cypress composed of rich layered emerald needle tufts.
# ---------------------------------------------------------------------------
def make_gdn_cyp() -> Canvas:
    c = Canvas(2, 5)  # 32x80
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    sl = R["soil"]
    cr = R["cream"]
    tl = R["teal"]
    yl = R["yellow"]
    fl = R["foliage"]
    gr = R["green"]
    md = R["midori"]
    ink = R["ink"]

    # Compact Octagonal Sandstone & Turquoise Courtyard Curb at Base (y=69..76)
    c.chamfer_rect(6, 69, 25, 73, 3, cr[5])
    c.chamfer_rect(8, 70, 23, 72, 2, sl[1])
    c.chamfer_rect(6, 73, 25, 76, 2, cr[3])
    c.hline(8, 23, 73, cr[6])
    for tx in range(9, 23, 4):
        c.px(tx, 75, tl[4])
        c.px(tx + 1, 75, yl[4])

    # Short Sturdy Cypress Trunk emerging from soil (y=61..71)
    c.rect(14, 61, 17, 71, wd[3])
    c.vline(14, 62, 71, cd[4])
    c.vline(17, 62, 71, wd[1])

    # Slender Flame-Tapered Cypress Canopy built from Staggered Overlapping Organic Needle Tufts!
    # Asymmetrical staggered plume positions prevent flat horizontal stripes while keeping tall flame taper.
    tufts = [
        # (cx, cy, rx, ry, shade)  -- bottom-to-top staggered flame tufts
        (12, 58, 4, 5, 0),  (19, 58, 4, 5, -1), (15, 59, 4, 4, -1),
        (10, 51, 4, 5, 0),  (21, 52, 4, 5, -1), (16, 52, 4, 5, 0),
        (10, 44, 4, 5, 1),  (21, 45, 4, 5, -1), (15, 46, 5, 5, 0),
        (11, 37, 4, 5, 1),  (20, 38, 4, 5, -1), (16, 39, 4, 5, 0),
        (11, 30, 4, 5, 1),  (19, 31, 4, 5, -1), (15, 32, 4, 4, 0),
        (12, 24, 3, 4, 1),  (19, 25, 3, 4, -1), (15, 25, 4, 4, 0),
        (13, 18, 3, 4, 1),  (18, 19, 3, 4, 0),  (15, 19, 3, 4, 1),
        (14, 13, 3, 4, 1),  (17, 14, 2, 4, 0),
        (15, 9,  2, 3, 1),  (16, 10, 2, 3, 0),
    ]
    for cx, cy, rx, ry, sh in tufts:
        # Dark tucked shadow pocket under each overlapping needle plume
        c.ellipse(cx + 0.5, cy + 1.5, rx, ry - 0.5, fl[0] if cx >= 16 else fl[1])
        # Upward flame-pointed needle body
        body_col = fl[min(4, 3 + sh)] if cx <= 15 else (gr[2] if cx == 16 else fl[1])
        hi_col = fl[min(5, 4 + sh)] if cx <= 15 else md[2]
        c.ellipse(cx, cy, rx - 0.3, ry - 0.6, body_col)
        c.poly([(cx - rx + 1, cy), (cx, cy - ry - 1), (cx + rx - 1, cy)], body_col)
        # Sunlit upper-left vertical needle ridge + deep crevice nick
        c.vline(cx - 1, cy - ry + 1, cy + 1, hi_col)
        c.px(cx, cy - ry, hi_col)
        c.px(cx + 1, cy + 2, fl[0])

    # Wispy Flame-Tipped Cypress Apex Spire (y=2..7)
    c.vline(15, 2, 7, fl[4])
    c.vline(16, 4, 7, fl[2])
    c.px(15, 2, fl[5])
    c.px(14, 5, fl[5])

    c.outline_silhouette(fl[0], 0, 0, 31, 64)
    c.outline_silhouette(dw[1], 0, 64, 31, 78)
    c.shadow_under(8, 27, 76, 78, ink[0])
    return c


# ---------------------------------------------------------------------------
# 5. de-w02-gdn-jas (3x2 = 48x32, Class B)
# Tiled sandstone courtyard planter overflowing with fragrant creamy-white jasmine blossoms.
# ---------------------------------------------------------------------------
def make_gdn_jas() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["stone"]
    cr = R["cream"]
    wh = R["white"]
    sl = R["soil"]
    tl = R["teal"]
    nv = R["navy"]
    yl = R["yellow"]
    fl = R["foliage"]
    gr = R["green"]
    ink = R["ink"]

    # Class B Tiled Sandstone Courtyard Planter Box (y=15..28)
    # 3/4 Top Stone Rim & Earth Bed
    c.rect(4, 15, 43, 19, cr[5])
    c.rect(6, 16, 41, 18, sl[1])
    c.hline(4, 43, 19, wh[6])  # front stone lip
    # Front Sandstone Elevation with 4 Glazed Zellige Star Tile Panels (y=20..27)
    c.rect(5, 20, 42, 27, cr[3])
    c.vline(5, 20, 27, cr[5])
    for tx in (8, 17, 26, 35):
        c.rect(tx, 21, tx + 5, 25, nv[2])
        c.rect(tx + 1, 22, tx + 4, 24, tl[4])
        c.rect(tx + 2, 22, tx + 3, 24, yl[4])
    # Stone bracket feet
    c.rect(5, 27, 9, 28, cr[4])
    c.rect(38, 27, 42, 28, cr[2])

    # Billowing Multi-Clustered Jasmine Shrub overflowing the Planter Rim (y=5..22)
    for cx, cy, r, sh in (
        (10, 14, 5, 0),
        (37, 14, 5, -1),
        (18, 13, 5, 0),
        (29, 13, 5, 0),
        (14, 10, 4, 1),
        (23, 9, 5, 1),
        (33, 10, 4, 0),
    ):
        draw_leaf_lobe(c, cx, cy, r, shade_shift=sh)

    # Trailing emerald jasmine vines cascading over front planter lip
    for vx in (14, 32):
        c.rect(vx, 18, vx + 2, 22, fl[2])
        c.px(vx, 19, fl[4])
        c.px(vx + 1, 23, gr[3])

    c.outline_silhouette(fl[0], 0, 0, 47, 18)
    c.outline_silhouette(st[1], 0, 18, 47, 29)

    # Fragrant Star-Shaped Creamy-White Jasmine Blossoms dotted richly across foliage
    blossoms = [
        (9, 12), (14, 8), (19, 13), (23, 8), (27, 12), (33, 9), (38, 13),
        (12, 16), (22, 15), (31, 16), (15, 21), (32, 20),
    ]
    for bx, by in blossoms:
        c.px(bx, by, yl[4])      # golden jasmine center
        c.px(bx - 1, by, wh[6])  # star petals
        c.px(bx + 1, by, cr[6])
        c.px(bx, by - 1, wh[6])
        c.px(bx, by + 1, cr[5])

    c.shadow_under(7, 44, 29, 30, ink[0])
    return c


# ---------------------------------------------------------------------------
# 6. de-w02-gdn-ros (3x4 = 48x64, Class A)
# Gilded wrought-iron palace garden arch trellised with lush pink Damascus roses.
# ---------------------------------------------------------------------------
def make_gdn_ros() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    st = R["stone"]
    cr = R["cream"]
    wh = R["white"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    fl = R["foliage"]
    pk = R["pink"]
    rd = R["red"]
    ink = R["ink"]

    # Twin 3/4 Cream-Marble & Gold Pedestal Bases (x=5..12, x=35..42, y=52..60)
    for bx0 in (5, 35):
        c.rect(bx0, 52, bx0 + 7, 55, wh[5])
        c.hline(bx0, bx0 + 7, 52, wh[6])
        c.rect(bx0, 56, bx0 + 7, 60, cr[3])
        c.rect(bx0 + 2, 57, bx0 + 5, 58, tl[4])

    # Openwork 3/4 Gilded Wrought-Iron Trellis Arch (front & rear hoop bars + rungs)
    # Rear trellis posts & arch (darker bronze/gold, offset 3px inward/upward for 3/4 depth)
    c.vline(10, 21, 52, og[2])
    c.vline(37, 21, 52, og[2])
    for i in range(25):
        ang = math.pi * i / 24.0
        ax = int(round(23.5 - 13.5 * math.cos(ang)))
        ay = int(round(21.0 - 13.5 * math.sin(ang)))
        c.px(ax, ay, og[2])

    # Front gilded wrought-iron posts, rungs & horseshoe/pointed arch
    c.vline(7, 22, 52, yl[4])
    c.vline(40, 22, 52, yl[3])
    for ry in range(24, 52, 5):
        c.hline(7, 10, ry, yl[3])
        c.hline(37, 40, ry, yl[3])
    for i in range(33):
        ang = math.pi * i / 32.0
        ax = int(round(23.5 - 16.5 * math.cos(ang)))
        ay = int(round(22.0 - 15.5 * math.sin(ang)))
        c.rect(ax, ay, ax + 1, ay + 1, yl[4] if ax < 24 else yl[3])
    # Golden spire finial at arch apex
    c.vline(23, 2, 6, yl[4])
    c.vline(24, 3, 6, yl[3])

    # Multi-Clustered Climbing Rose Foliage winding up pillars & crowning the arch!
    vine_clusters = [
        (8, 45, 4, 0), (8, 36, 4, 0), (9, 26, 5, 1),
        (13, 16, 5, 1), (20, 9, 5, 1), (28, 9, 5, 0),
        (34, 16, 5, 0), (39, 26, 5, 0), (39, 36, 4, -1), (39, 45, 4, -1),
    ]
    for cx, cy, r, sh in vine_clusters:
        draw_leaf_lobe(c, cx, cy, r, shade_shift=sh)

    c.outline_silhouette(fl[0], 0, 0, 47, 51)
    c.outline_silhouette(st[1], 0, 51, 47, 62)

    # Lush Multi-Petal Pink & Crimson Damascus Roses & Buds (drawn AFTER outline!)
    big_roses = [
        (8, 42), (9, 31), (11, 21), (16, 12), (23, 8), (30, 11), (36, 19), (39, 30), (39, 41),
    ]
    for rx, ry in big_roses:
        c.rect(rx - 1, ry - 1, rx + 2, ry + 1, pk[2])
        c.rect(rx - 1, ry - 1, rx + 1, ry, pk[4])
        c.px(rx, ry, rd[3])          # deep damask rose swirl heart
        c.px(rx - 1, ry - 1, pk[5])  # sunlit outer rose petal
        c.px(rx + 1, ry - 1, pk[5])
    # Smaller crimson & blush rosebuds
    for bx, by in ((6, 36), (13, 27), (19, 14), (27, 7), (34, 24), (41, 35), (7, 48), (40, 47)):
        c.px(bx, by, rd[4])
        c.px(bx, by - 1, pk[5])

    c.px(23, 2, yl[5])
    c.shadow_under(6, 15, 60, 62, ink[0])
    c.shadow_under(36, 45, 60, 62, ink[0])
    return c


# ---------------------------------------------------------------------------
# 7. de-w02-gdn-bth (2x2 = 32x32, Class B)
# Pedestal scalloped turquoise-glazed birdbath reflecting desert blue sky.
# ---------------------------------------------------------------------------
def make_gdn_bth() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    cr = R["cream"]
    wh = R["white"]
    tl = R["teal"]
    gl = R["glass"]
    yl = R["yellow"]
    pk = R["pink"]
    ink = R["ink"]

    # Octagonal Sandstone & Turquoise Pedestal Foot (y=22..28)
    c.ellipse(15.5, 26.5, 7.2, 2.4, cr[3])
    c.ellipse(15.5, 25.5, 6.2, 2.0, tl[3])
    c.ellipse(15.5, 24.5, 4.5, 1.5, cr[5])

    # Turned Sandstone & Glazed Ceramic Column (y=15..24)
    c.rect(13, 15, 18, 24, cr[4])
    c.vline(13, 15, 24, wh[5])
    c.vline(18, 15, 24, cr[2])
    c.hline(12, 19, 19, yl[4])

    # Scalloped 8-Lobed Turquoise-Glazed Birdbath Basin (y=5..15)
    # Underside bowl belly
    c.ellipse(15.5, 12.2, 10.2, 4.2, tl[2])
    c.ellipse(15.5, 11.2, 11.2, 4.4, tl[3])
    # Scalloped ceramic rim lobes around perimeter
    for ang_i in range(8):
        ang = 2.0 * math.pi * ang_i / 8.0
        lx = 15.5 + 10.2 * math.cos(ang)
        ly = 9.8 + 3.6 * math.sin(ang)
        c.ellipse(lx, ly, 2.4, 1.4, tl[4] if ly <= 10.5 else tl[3])
    c.ellipse(15.5, 9.8, 10.8, 4.0, tl[4])
    c.hline(8, 22, 6, tl[5])

    # Clear Shimmering Desert-Sky Water Pool in 3/4 Elliptical Basin
    c.ellipse(15.5, 9.8, 8.8, 2.8, gl[3])
    c.ellipse(15.5, 10.0, 7.6, 2.2, gl[4])
    # Sparkling sky reflection & floating pink petal
    c.hline(10, 16, 9, gl[6])
    c.hline(17, 21, 10, gl[5])
    c.px(19, 9, pk[5])  # floating rose petal
    # Tiny golden brass bird finial perched on back-left rim!
    c.rect(8, 5, 9, 6, yl[4])
    c.px(7, 5, yl[4])

    c.outline_silhouette(st[1])
    c.px(12, 9, wh[6])
    c.px(8, 5, yl[5])
    c.shadow_ellipse(16.5, 28.0, 7.5, 2.0, ink[0])
    return c


# ---------------------------------------------------------------------------
# 8. de-w02-gdn-swg (3x3 = 48x48, Class A)
# Ornate cedar garden swing bench shaded by cream-and-gold fringed silk canopy.
# ---------------------------------------------------------------------------
def make_gdn_swg() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    cd = R["cedar"]
    cr = R["cream"]
    wh = R["white"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    pk = R["pink"]
    rd = R["red"]
    ink = R["ink"]

    # 3/4 A-Frame Cedar Trestle Posts (back legs inset/darker, front legs bright)
    # Left & right rear A-legs
    c.line(8, 14, 10, 40, dw[3])
    c.line(39, 14, 37, 40, dw[3])
    # Side ground sled runners connecting front & back legs
    c.line(5, 43, 10, 40, cd[2])
    c.line(42, 43, 37, 40, cd[2])

    # Suspended Carved Cedar & Silk-Cushioned Swing Bench (x=11..36, y=24..36)
    # Brass suspension chains hanging from canopy crossbeam
    c.vline(12, 16, 28, yl[3])
    c.vline(35, 16, 28, yl[3])
    c.vline(14, 16, 25, og[2])  # rear chains
    c.vline(33, 16, 25, og[2])
    # Carved cedar lattice backrest (y=24..30)
    c.rect(13, 24, 34, 30, cd[2])
    c.hline(13, 34, 24, cd[4])
    for lx in range(15, 33, 3):
        c.vline(lx, 26, 29, cd[4])
    # Plump 3/4 Turquoise Silk Seat Cushion + Rose Bolster Pillows (y=29..34, 6px deep!)
    c.rect(12, 29, 35, 34, tl[3])
    c.hline(13, 34, 29, tl[5])
    c.rect(13, 28, 17, 32, pk[4])  # left pillow
    c.rect(30, 28, 34, 32, pk[3])  # right pillow
    c.hline(12, 35, 34, yl[4])
    # Cedar seat front rail & scrolled armrests
    c.rect(11, 28, 12, 35, cd[4])
    c.rect(35, 28, 36, 35, cd[3])
    c.rect(12, 35, 35, 36, cd[2])

    # Front A-Frame Cedar Posts (drawn in front of canopy corners down to y=43)
    c.line(7, 14, 5, 43, cd[4])
    c.line(8, 14, 6, 43, cd[3])
    c.line(40, 14, 42, 43, cd[3])
    c.line(39, 14, 41, 43, cd[2])
    c.rect(4, 42, 7, 44, yl[3])
    c.rect(40, 42, 43, 44, yl[3])

    # Class A Cream-and-Gold Striped Silk Canopy Roof Top Plane (y=4..13, 10px deep!)
    c.chamfer_rect(4, 4, 43, 13, 2, cr[5])
    # Broad alternating cream & golden-saffron woven awning stripes across 3/4 roof
    for sx in range(6, 41, 6):
        c.rect(sx, 5, sx + 2, 13, cr[6])
        c.rect(sx + 3, 5, sx + 5, 13, yl[4])
    c.hline(6, 41, 4, wh[6])
    c.hline(4, 43, 13, yl[4])  # crisp front canopy edge
    # Scalloped crimson & gold fringed valance along front eave (y=14..17)
    c.hline(4, 43, 14, rd[2])
    for vx in range(5, 42, 4):
        c.hline(vx, vx + 2, 15, rd[3])
        c.px(vx + 1, 16, yl[4])
    # Twin golden spire finials atop canopy ridge
    c.rect(6, 2, 7, 4, yl[4])
    c.rect(40, 2, 41, 4, yl[3])

    c.outline_silhouette(dw[1])
    c.px(6, 2, yl[5])
    c.px(12, 22, yl[5])
    c.shadow_under(6, 44, 44, 45, ink[0])
    return c


# ---------------------------------------------------------------------------
# 9. de-w02-gdn-hed (4x2 = 64x32, Class B)
# Trimmed lush emerald palace garden hedge set inside a turquoise-tiled sandstone curb.
# ---------------------------------------------------------------------------
def make_gdn_hed() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    st = R["stone"]
    cr = R["cream"]
    wh = R["white"]
    tl = R["teal"]
    nv = R["navy"]
    yl = R["yellow"]
    fl = R["foliage"]
    gr = R["green"]
    ink = R["ink"]

    # Lower 3/4 Sandstone & Turquoise-Tiled Palace Curb Box (y=20..28)
    c.rect(3, 20, 60, 22, cr[5])
    c.hline(3, 60, 20, wh[6])
    c.rect(3, 23, 60, 28, cr[3])
    for tx in range(6, 58, 5):
        c.rect(tx, 24, tx + 2, 26, nv[2])
        c.rect(tx, 24, tx + 1, 25, tl[4])
        c.px(tx + 3, 25, yl[4])

    # Trimmed Boxwood/Myrtle Palace Hedge with 3/4 Top Plane + Clustered Leaf Tufts (y=6..20)
    # 3/4 Top Foliage Plane (y=7..13, 7px deep!)
    c.chamfer_rect(5, 7, 58, 13, 2, fl[4])
    # Shaded Vertical Front Foliage Face (y=14..20)
    c.rect(5, 14, 58, 20, fl[2])
    c.hline(5, 58, 19, fl[1])

    # Organic staggered leaf-tuft clusters across top & front face (no periodic checkerboard!)
    for idx_t, tx in enumerate((13, 18, 24, 29, 35, 41, 46)):
        ty_off = idx_t % 2
        c.rect(tx, 7 + ty_off, tx + 3, 9 + ty_off, fl[5])
        c.px(tx + 1, 6 + ty_off, fl[6])
        c.rect(tx + 2, 10 - ty_off, tx + 4, 12, gr[4])
        c.px(tx + 4, 9, fl[3])
        # Front edge leaf overhang & deep crevice pockets on vertical face
        c.hline(tx, tx + 2, 13, fl[5])
        c.rect(tx + 1, 15, tx + 3, 17, fl[3])
        c.px(tx + 4, 16 + ty_off, fl[0])
        c.px(tx, 18 - ty_off, fl[1])

    # Twin Sculpted Topiary Ball Finials at Left & Right Ends of Hedge (cx=9, cx=54)
    draw_leaf_lobe(c, 9, 6, 4, shade_shift=1)
    draw_leaf_lobe(c, 54, 6, 4, shade_shift=0)

    c.outline_silhouette(fl[0], 0, 0, 63, 20)
    c.outline_silhouette(st[1], 0, 20, 63, 29)
    c.shadow_under(5, 62, 29, 30, ink[0])
    return c


# ---------------------------------------------------------------------------
# 10. de-w02-gdn-lnt (1x3 = 16x48, Class A)
# Slender pierced-brass garden pathway lamp glowing softly warm amber.
# ---------------------------------------------------------------------------
def make_gdn_lnt() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    dw = R["darkwood"]
    st = R["stone"]
    cr = R["cream"]
    wh = R["white"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]
    ink = R["ink"]

    # Octagonal Sandstone & Turquoise Garden Plinth Base (y=38..45)
    c.chamfer_rect(3, 41, 12, 44, 1, cr[3])
    c.chamfer_rect(4, 39, 11, 41, 1, wh[5])
    c.px(6, 43, tl[4])
    c.px(9, 43, yl[4])

    # Slender Gilded Bronze Lamp Post with Moorish Collar Rings (y=18..39)
    c.rect(7, 18, 8, 39, yl[2])
    c.vline(7, 18, 39, yl[3])
    for ry in (22, 29, 35):
        c.hline(6, 9, ry, yl[4])
    # Scrolled bracket arms cradling lantern base
    c.hline(5, 10, 18, yl[3])
    c.px(4, 17, yl[4])
    c.px(11, 17, yl[3])

    # Hexagonal Pierced-Brass Moroccan Pathway Lantern Head (y=3..17)
    # Onion-dome pierced brass crown & spire finial (y=3..9)
    c.px(7, 3, yl[4])
    c.rect(7, 4, 8, 5, yl[4])
    c.poly([(4, 9), (7.5, 5), (11, 9)], yl[3])
    c.vline(7, 6, 9, yl[4])
    c.hline(3, 12, 9, yl[4])

    # Glowing warm-amber glass body behind brass filigree ribs (y=10..16)
    c.rect(4, 10, 11, 16, og[3])
    c.rect(5, 11, 10, 15, og[4])
    c.rect(6, 11, 9, 15, yl[4])
    # Vertical brass corner ribs
    c.vline(4, 10, 16, yl[3])
    c.vline(11, 10, 16, yl[2])
    c.hline(4, 11, 16, yl[4])

    c.outline_silhouette(dw[1], 0, 0, 15, 38)
    c.outline_silhouette(st[1], 0, 38, 15, 46)
    # Warm glowing core drawn AFTER outline
    c.rect(7, 12, 8, 14, yl[5])
    c.px(7, 12, wh[6])
    c.px(7, 3, yl[5])
    c.shadow_under(4, 13, 45, 46, ink[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w02-gdn-pom", 3, 4, "Class A", make_gdn_pom),
    ("de-w02-gdn-org", 2, 3, "Class A", make_gdn_org),
    ("de-w02-gdn-pea", 2, 3, "Class A", make_gdn_pea),
    ("de-w02-gdn-cyp", 2, 5, "Class A", make_gdn_cyp),
    ("de-w02-gdn-jas", 3, 2, "Class B", make_gdn_jas),
    ("de-w02-gdn-ros", 3, 4, "Class A", make_gdn_ros),
    ("de-w02-gdn-bth", 2, 2, "Class B", make_gdn_bth),
    ("de-w02-gdn-swg", 3, 3, "Class A", make_gdn_swg),
    ("de-w02-gdn-hed", 4, 2, "Class B", make_gdn_hed),
    ("de-w02-gdn-lnt", 1, 3, "Class A", make_gdn_lnt),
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
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet (sized for up to 2x5=320px tall)."""
    cols, rows = 5, 2
    cell_w, cell_h = 344, 412
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE02 Sultan Palace Courtyard - Batch de02_b09 Pomegranate, Citrus, Cypress & Rose Garden (4x QA | fable-city.json)",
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
        stage_zone_h = 328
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

    verify_against_catalog("de02_b09", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
