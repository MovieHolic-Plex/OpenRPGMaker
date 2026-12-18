#!/usr/bin/env python3
"""Strict 1-Pass pixel-art generator for WF02 batch wf02_b04.

World: wild_frontier (Phase 3K)
Pack: wf02_ancient_shrine_flora_highland / Batch: wf02_b04
Title: 숲 정령·수수께끼 돌고리·바람개비·비밀 성소 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha 0/255, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top-left sunlight, clustered foliage, post-outline luminescence)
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
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OBJGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "fable-city.json"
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples and binary alpha."""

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


def stamp_serrated_foliage_cluster(c: Canvas, cx: int, cy: int, variant: int, bright: bool = False) -> None:
    """Stamp an irregular multi-lobed serrated leaf cluster (for shrubs/vines/boughs, never oval)."""
    fol = R["foliage"]
    gn = R["green"]
    hi = fol[6] if bright else fol[5]
    md = gn[3] if bright else fol[4]
    dk = fol[2]
    cr = fol[0]
    pts = (
        [(-2, -1, hi), (-1, -2, hi), (0, -1, hi), (1, -2, md), (-3, 0, hi), (-2, 0, md), (-1, 0, md),
         (0, 0, md), (1, 0, dk), (2, 0, dk), (-2, 1, md), (0, 1, dk), (2, 1, dk), (-1, 2, dk), (1, 1, cr)]
        if variant % 2 == 0
        else [(0, -2, hi), (-2, -1, hi), (-1, -1, hi), (1, -1, md), (-2, 0, md), (-1, 0, md), (0, 0, md),
              (1, 0, dk), (2, 0, dk), (-1, 1, dk), (0, 1, cr), (1, 1, dk), (0, 2, dk), (2, 2, dk)]
    )
    for dx, dy, col in pts:
        c.px(cx + dx, cy + dy, col)


# ---------------------------------------------------------------------------
# 1. wf-w02-fey-pin (1x2 = 16x32, formClass A)
# Playful colorful woven-leaf frontier forest spirit pinwheel perched atop a mossy tree stump
# ---------------------------------------------------------------------------
def make_fey_pin() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    mos = R["moss"]
    fol = R["foliage"]
    gn = R["green"]
    yl = R["yellow"]
    rd = R["red"]
    tl = R["teal"]
    soi = R["soil"]

    c.shadow_ellipse(8, 29, 6.2, 2.0, soi[0])

    # Mossy oak stump base (x=3..12, y=19..28) with flared roots
    for y in range(19, 29):
        flare = 1 if y >= 26 else 0
        for x in range(3 - flare, 13 + flare):
            if x <= 4:
                col = cd[4]
            elif x <= 8:
                col = wd[3] if (x + y) % 2 == 0 else wd[4]
            elif x <= 11:
                col = wd[2]
            else:
                col = dw[1]
            c.px(x, y, col)
    # Stump cut heartwood top plane (cx=7.5, cy=19)
    c.ellipse(7.5, 19, 4.6, 1.8, cr[4])
    c.ellipse(7.5, 19, 2.6, 1.0, cd[4])
    # Moss patch on left rim & root
    for mx, my, mc in ((4, 20, mos[4]), (5, 21, mos[3]), (4, 21, fol[4]), (11, 27, mos[3]), (12, 28, mos[2])):
        c.px(mx, my, mc)

    # Slender wooden pinwheel stick (x=8, y=10..19)
    c.vline(8, 10, 19, cd[4])
    c.vline(7, 13, 19, wd[3])

    # 4-blade woven-leaf Korok pinwheel spinning around hub (cx=8, cy=9)
    # Top-left emerald leaf blade
    c.poly([(8, 9), (3, 4), (7, 3)], gn[4])
    c.line(4, 4, 7, 4, gn[5])
    c.line(4, 5, 7, 8, gn[2])
    # Top-right golden leaf blade
    c.poly([(8, 9), (13, 4), (13, 8)], yl[4])
    c.line(9, 6, 12, 4, yl[5])
    c.line(9, 8, 13, 8, yl[2])
    # Bottom-right crimson leaf blade
    c.poly([(8, 9), (13, 14), (9, 15)], rd[3])
    c.line(9, 10, 12, 13, rd[4])
    c.line(9, 11, 9, 14, rd[2])
    # Bottom-left turquoise leaf blade
    c.poly([(8, 9), (3, 14), (3, 10)], tl[3])
    c.line(4, 10, 7, 10, tl[5])
    c.line(4, 13, 7, 10, tl[2])

    # Acorn wooden hub cap at center (8, 9)
    c.rect(7, 8, 9, 10, cd[5])
    c.px(8, 9, yl[5])

    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 2. wf-w02-fey-rng (3x3 = 48x48, formClass B, decal: true)
# Flat circular ring of mossy meadow stones with a single empty gap waiting for a puzzle boulder
# ---------------------------------------------------------------------------
def make_fey_rng() -> Canvas:
    c = Canvas(3, 3)  # 48x48 (flat walkable ground puzzle decal)
    st = R["stone"]
    fl = R["flagstone"]
    mos = R["moss"]
    lw = R["lawn"]
    fol = R["foliage"]
    er = R["earth"]
    soi = R["soil"]
    yl = R["yellow"]

    cx_ring, cy_ring = 24.0, 24.0
    rx_ring, ry_ring = 15.5, 13.0

    # Subtle meadow grass & tiny wildflower hints inside & around ring
    for gx, gy in ((24, 24), (19, 21), (28, 26), (17, 27), (29, 19)):
        c.px(gx, gy, lw[3])
        c.px(gx - 1, gy, lw[2])
    c.px(20, 20, yl[4])
    c.px(28, 25, R["white"][5])

    # 8 stone positions around ring; index 1 (bottom-right ~45 deg) is the empty puzzle socket!
    for i in range(8):
        ang = 2.0 * math.pi * i / 8.0
        sx = int(round(cx_ring + rx_ring * math.cos(ang)))
        sy = int(round(cy_ring + ry_ring * math.sin(ang)))

        if i == 1:
            # Unmistakable empty dirt depression socket waiting for the missing boulder!
            c.ellipse(sx, sy + 1, 4.2, 3.0, soi[1])
            c.ellipse(sx, sy + 1, 3.2, 2.2, er[1])
            c.hline(sx - 2, sx + 2, sy + 2, er[3])
            # Broken grass rim pebbles around empty socket
            for px_x, px_y, pc in (
                (sx - 4, sy, lw[3]), (sx + 4, sy + 1, lw[2]),
                (sx - 2, sy - 2, lw[4]), (sx + 2, sy + 3, fl[2]), (sx - 3, sy + 2, lw[2]),
            ):
                c.px(px_x, px_y, pc)
            continue

        # Irregular natural mossy meadow boulder (low-profile flat puzzle stone)
        # Contact ground crease
        c.ellipse(sx + 0.5, sy + 1.5, 4.4, 3.1, st[0])
        # Stone body + polygonal facet bevels
        c.ellipse(sx, sy + 0.5, 4.0, 2.8, st[2])
        c.ellipse(sx - 0.5, sy, 3.2, 2.1, st[4])
        c.ellipse(sx - 1.0, sy - 0.6, 2.0, 1.3, st[5])
        # Moss cap & grass tufts hugging stone base
        c.px(sx + 1, sy - 1, mos[4])
        c.px(sx + 2, sy, mos[3])
        c.px(sx + 1, sy, mos[2])
        if i % 2 == 0:
            c.px(sx - 3, sy + 2, lw[3])
            c.px(sx - 2, sy + 2, fol[4])
        else:
            c.px(sx + 3, sy + 2, lw[2])
    return c


# ---------------------------------------------------------------------------
# 3. wf-w02-fey-shr (3x2 = 48x32, formClass B)
# Row of three tiny mossy carved stone trailside guardian shrines with red apples in offering bowls
# ---------------------------------------------------------------------------
def make_fey_shr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["stone"]
    co = R["concrete"]
    mos = R["moss"]
    fol = R["foliage"]
    rd = R["red"]
    pk = R["pink"]
    st_straw = R["straw"]
    dw = R["darkwood"]
    soi = R["soil"]

    c.shadow_ellipse(24, 28, 20.5, 3.2, soi[0])

    # Shared mossy carved stone trailside plinth slab (x=4..43, y=20..27)
    c.poly([(6, 20), (41, 20), (43, 23), (4, 23)], st[4])
    c.hline(6, 41, 20, st[5])
    c.rect(4, 24, 43, 27, st[2])
    c.hline(4, 43, 24, st[3])
    c.hline(4, 43, 27, st[1])
    # Stone block seams & creeping moss on plinth
    for sx in (17, 30):
        c.vline(sx, 24, 27, st[1])
    for mx, my in ((5, 24), (6, 25), (18, 24), (31, 25), (41, 24), (42, 25)):
        c.px(mx, my, mos[3])

    # Three tiny carved guardian statues (Jizo / Korok-guardian stone figures at x=11, 24, 37)
    for idx, cx in enumerate((11, 24, 37)):
        # Rounded stone body & praying arms (y=11..21)
        c.ellipse(cx, 17, 4.2, 4.5, co[2])
        c.ellipse(cx - 0.5, 16.5, 3.4, 3.8, co[4])
        # Red cloth guardian bib draped around neck
        c.poly([(cx - 3, 14), (cx + 3, 14), (cx, 18)], rd[3])
        c.hline(cx - 2, cx + 2, 14, rd[4])
        # Round carved stone head (cy=11) with serene closed eyes
        c.ellipse(cx, 11, 3.2, 3.0, co[4])
        c.ellipse(cx - 0.5, 10.5, 2.2, 2.0, co[5])
        c.px(cx - 1, 11, st[1])
        c.px(cx + 1, 11, st[1])
        # Pointed stone/straw guardian cap + velvety moss cushion on top
        c.poly([(cx - 4, 9), (cx + 4, 9), (cx, 5)], st_straw[3] if idx == 1 else st[3])
        c.hline(cx - 3, cx + 3, 9, st_straw[4] if idx == 1 else st[4])
        c.px(cx - 1, 6, mos[4])
        c.px(cx, 7, mos[3])
        c.px(cx + 1, 8, fol[4])

        # Carved stone offering dish at statue feet (y=22..25) holding glossy red apple(s)
        c.ellipse(cx, 24, 3.6, 1.6, st[1])
        c.ellipse(cx, 23.5, 3.2, 1.2, st[3])
        # Plump crimson offering apple sitting in bowl
        c.rect(cx - 1, 21, cx + 1, 23, rd[3])
        c.px(cx - 1, 21, pk[4])
        c.px(cx, 21, rd[4])
        c.px(cx + 1, 23, rd[1])
        c.px(cx, 20, fol[4])  # tiny green apple leaf

    # Serrated wild fern tufts flanking left & right ends of shrine row
    stamp_serrated_foliage_cluster(c, 5, 19, 0, bright=True)
    stamp_serrated_foliage_cluster(c, 42, 20, 1, bright=False)

    c.outline_silhouette(st[0])
    return c


# ---------------------------------------------------------------------------
# 4. wf-w02-fey-fnt (4x4 = 64x64, formClass C)
# Enchanted spring pool cradling a giant glowing pink-and-gold lotus bud ringed by mossy stones
# ---------------------------------------------------------------------------
def make_fey_fnt() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    st = R["stone"]
    mos = R["moss"]
    fol = R["foliage"]
    gn = R["green"]
    tl = R["teal"]
    gl = R["glass"]
    pk = R["pink"]
    mp = R["maple"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]
    soi = R["soil"]

    c.shadow_ellipse(32, 57, 27.0, 5.5, soi[0])

    # Outer ring of mossy spring boulders & clustered woodland shrubs around basin (cx=32, cy=39)
    boulders = [
        (14, 30, 5.5, 4.0), (23, 26, 6.0, 3.8), (33, 25, 6.5, 3.8), (43, 27, 5.8, 3.8), (50, 31, 5.5, 4.0),
        (9, 37, 5.2, 4.2), (55, 38, 5.2, 4.2),
        (10, 46, 5.8, 4.2), (53, 46, 5.8, 4.2),
        (17, 52, 6.2, 4.0), (27, 55, 6.5, 3.8), (38, 55, 6.5, 3.8), (47, 52, 6.0, 4.0),
    ]
    for bx, by, brx, bry in boulders:
        c.ellipse(bx, by + 1, brx, bry, st[1])
        c.ellipse(bx, by, brx * 0.92, bry * 0.88, st[3])
        c.ellipse(bx - 0.8, by - 0.6, brx * 0.65, bry * 0.62, st[4])
        # Moss blanket on upper boulder faces
        c.ellipse(bx - 0.5, by - 0.8, brx * 0.55, bry * 0.45, mos[3])
        c.px(int(bx - 1), int(by - 1), mos[4])

    # Serrated wild shrubs hugging rear & side boulders
    for sx, sy, sv in ((11, 27, 0), (52, 28, 1), (8, 42, 0), (56, 43, 1)):
        stamp_serrated_foliage_cluster(c, sx, sy, sv, bright=(sx < 32))

    # Shimmering enchanted turquoise spring basin water (cx=32, cy=40, rx=20.5, ry=12.5)
    c.ellipse(32, 40, 20.5, 12.2, gl[2])
    c.ellipse(32, 40, 19.0, 11.2, tl[2])
    c.ellipse(32, 40, 16.5, 9.6, tl[3])
    c.ellipse(32, 40, 13.0, 7.5, tl[4])
    # Concentric water ripple rings & floating emerald lily pads
    c.ellipse_ring(32, 40, 17.2, 10.0, gl[5], 72)
    c.ellipse_ring(32, 40, 12.5, 7.2, tl[5], 56)
    for lx, ly in ((16, 41), (47, 39), (21, 47), (44, 46)):
        c.ellipse(lx, ly, 3.0, 1.8, gn[3])
        c.ellipse(lx - 0.5, ly - 0.3, 2.0, 1.1, gn[4])
        c.px(lx + 1, ly, tl[3])  # lily-pad notch

    # Curling giant emerald sepal leaves cradling the Great Fairy lotus bud (cx=32, cy=36)
    sepal_polys = [
        ([(32, 39), (16, 35), (13, 29), (23, 32)], gn[2], gn[4]),
        ([(32, 39), (48, 35), (51, 29), (41, 32)], fol[2], gn[3]),
        ([(32, 41), (19, 43), (15, 38), (25, 37)], gn[3], gn[5]),
        ([(32, 41), (45, 43), (49, 38), (39, 37)], fol[3], gn[4]),
        ([(32, 42), (27, 47), (32, 45), (37, 47)], gn[2], gn[4]),
    ]
    for pts, base_col, rib_col in sepal_polys:
        c.poly(pts, base_col)
        c.line(int(pts[1][0]), int(pts[1][1]), int(pts[2][0]), int(pts[2][1]), rib_col)

    # Giant Glowing Pink-and-Gold Great Fairy Lotus Bud (cx=32, y=7..39)
    # Outer rear petals
    c.poly([(32, 7), (22, 16), (20, 29), (32, 37)], pk[3])
    c.poly([(32, 7), (42, 16), (44, 29), (32, 37)], pk[2])
    # Layered side lotus petals with golden tips
    c.poly([(22, 13), (16, 23), (20, 35), (29, 38), (27, 24)], pk[3])
    c.line(22, 14, 18, 24, pk[4])
    c.poly([(42, 13), (48, 23), (44, 35), (35, 38), (37, 24)], mp[3])
    c.line(42, 14, 46, 24, pk[3])
    # Central plump foreground lotus petal
    c.poly([(32, 9), (24, 21), (26, 36), (32, 39), (38, 36), (40, 21)], pk[4])
    c.poly([(32, 10), (26, 21), (28, 34), (32, 37), (34, 23)], pk[5])
    # Golden nectar crown & petal seams
    c.poly([(32, 7), (29, 13), (32, 16), (35, 13)], yl[4])
    c.line(22, 13, 24, 17, yl[4])
    c.line(42, 13, 40, 17, yl[3])
    c.line(32, 17, 32, 37, pk[3])

    c.outline_silhouette(st[0])

    # AFTER outline_silhouette: luminous fairy pollen motes, golden bud apex & sparkling cyan water glints
    glow_pts = [
        (32, 8, wh[6]), (31, 10, yl[5]), (32, 10, wh[6]), (33, 10, yl[5]),
        (32, 12, yl[5]), (22, 13, yl[5]), (42, 13, yl[4]),
        (29, 19, wh[6]), (30, 22, pk[5]), (28, 27, pk[5]),
        # Floating fairy sparkles & glowing spring ripples
        (18, 15, yl[5]), (15, 20, wh[6]), (46, 14, yl[5]), (49, 21, tl[5]),
        (24, 8, tl[5]), (40, 9, yl[5]), (25, 42, wh[6]), (39, 43, gl[6]),
        (21, 36, gl[6]), (43, 35, tl[5]), (32, 48, wh[6]), (29, 49, gl[6]),
    ]
    for gx, gy, gc in glow_pts:
        c.px(gx, gy, gc)
    return c


# ---------------------------------------------------------------------------
# 5. wf-w02-fey-lnt (1x3 = 16x48, formClass A)
# Gnarled forest branch post hanging a glowing glass jar filled with luminous golden fireflies
# ---------------------------------------------------------------------------
def make_fey_lnt() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    mos = R["moss"]
    fol = R["foliage"]
    gn = R["green"]
    gl = R["glass"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]
    st_straw = R["straw"]
    soi = R["soil"]

    c.shadow_ellipse(6, 44, 5.5, 2.0, soi[0])

    # Gnarled crooked wooden post on left (x=2..6, y=8..44) with root flare
    for y in range(9, 45):
        sway = 1 if 18 <= y <= 31 else 0
        flare = 1 if y >= 41 else 0
        x0 = 2 + sway - flare
        x1 = 5 + sway + flare
        for x in range(x0, x1 + 1):
            if x == x0:
                col = cd[4]
            elif x == x1:
                col = dw[1]
            else:
                col = wd[3] if (x + y) % 3 != 0 else wd[4]
            c.px(x, y, col)

    # Moss patches on post + tiny base fern
    for mx, my, mc in ((3, 15, mos[4]), (4, 16, mos[3]), (3, 34, mos[3]), (2, 43, mos[4]), (6, 43, fol[3])):
        c.px(mx, my, mc)

    # Arching gnarled upper branch arm extending right (x=4..13, y=6..10) + serrated leaf sprig
    c.poly([(3, 10), (7, 6), (13, 8), (12, 10), (7, 8), (4, 12)], wd[3])
    c.line(4, 9, 12, 8, cd[4])
    # Leaf sprig at branch tip & fork
    for lx, ly, lc in ((6, 4, fol[5]), (7, 5, gn[4]), (8, 5, fol[3]), (13, 6, gn[4]), (14, 7, fol[5]), (13, 7, fol[3])):
        c.px(lx, ly, lc)

    # Hemp twine hanging cord (x=11, y=10..15)
    c.vline(11, 10, 15, st_straw[4])

    # Cork-stoppered glass firefly jar (x=8..14, y=16..28)
    c.rect(9, 16, 13, 17, cd[4])  # Cork lid & brass wire collar
    c.hline(9, 13, 18, yl[3])
    # Glass jar body filled with warm glowing dusk-teal & amber firefly aura
    c.rect(8, 19, 14, 27, gl[2])
    c.rect(9, 19, 13, 27, gl[3])
    c.hline(9, 13, 28, gl[4])
    # Warm inner firefly glow aura before outline
    c.rect(9, 21, 13, 26, og[3])
    c.rect(10, 22, 12, 25, yl[4])

    c.outline_silhouette(dw[0])

    # AFTER outline_silhouette: bright golden-white fireflies inside jar + glass specular + ambient motes
    for gx, gy, gc in (
        (9, 20, gl[6]), (9, 21, gl[5]),  # crisp glass reflection
        (10, 22, wh[6]), (11, 22, yl[5]),  # firefly 1
        (12, 24, wh[6]), (11, 25, yl[5]),  # firefly 2
        (10, 26, gn[5]),                   # chartreuse firefly 3
        (13, 15, yl[5]), (14, 30, yl[4]), (9, 32, gn[5]),  # escaped glowing fireflies outside
    ):
        c.px(gx, gy, gc)
    return c


# ---------------------------------------------------------------------------
# 6. wf-w02-fey-cair (2x3 = 32x48, formClass B)
# Tall balanced highland trail-marker stone cairn stacked with flat mossy slate slabs and blue ribbon
# ---------------------------------------------------------------------------
def make_fey_cair() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    ib = R["ibushi"]
    kw = R["kawara"]
    mos = R["moss"]
    fol = R["foliage"]
    bl = R["blue"]
    tl = R["teal"]
    soi = R["soil"]

    c.shadow_ellipse(16, 44, 12.5, 3.2, soi[0])

    # 7 balanced flat highland slate slabs stacked bottom-to-top (cx ~ 16, y=43 down to y=6)
    # (cx, y_top, y_bot, rx, ramp)
    slabs = [
        (16, 36, 43, 11, ib),
        (15, 30, 36, 9, st),
        (16, 24, 30, 8, kw),
        (16, 19, 24, 6, ib),
        (15, 14, 19, 5, st),
        (16, 10, 14, 4, kw),
        (16, 6, 10, 2, ib),
    ]
    for idx, (scx, yt, yb, srx, sramp) in enumerate(slabs):
        # Chiseled front thickness face
        c.rect(scx - srx + 1, yt + 2, scx + srx - 1, yb, sramp[2])
        c.ellipse(scx, yb, srx - 0.5, 1.8, sramp[2])
        # Under-ledge contact shadow from upper slab
        c.hline(scx - srx + 2, scx + srx - 2, yb, sramp[1])
        # Sunlit left bevel & shaded right bevel
        c.vline(scx - srx + 1, yt + 2, yb - 1, sramp[4])
        c.vline(scx + srx - 1, yt + 2, yb - 1, sramp[1])
        # 3/4 flat top plane of slate slab
        c.ellipse(scx, yt + 2, srx, 2.0, sramp[4])
        c.ellipse(scx - 0.8, yt + 1.6, max(1.2, srx * 0.7), 1.3, sramp[5])
        # Velvety highland moss patches tucked onto alternating ledges
        if idx in (0, 2, 4):
            mx = scx - srx + 3 if idx % 4 == 0 else scx + srx - 4
            c.px(mx, yt + 2, mos[4])
            c.px(mx + 1, yt + 2, mos[3])
            c.px(mx, yt + 3, fol[3])

    # Sky-blue highland pilgrim ribbon tied around upper neck (y=14..15) & fluttering right
    c.hline(11, 20, 14, bl[4])
    c.hline(11, 20, 15, bl[3])
    c.px(13, 14, bl[5])
    # Trailing twin blue ribbon tails blowing to the right (x=20..28, y=14..21)
    c.poly([(20, 14), (27, 16), (28, 18), (21, 16)], bl[4])
    c.line(21, 15, 27, 17, bl[5])
    c.poly([(20, 15), (25, 19), (26, 21), (20, 17)], tl[3])
    c.px(25, 20, bl[4])

    # Small pebble & grass sprigs at cairn base
    c.ellipse(6, 43, 2.0, 1.4, st[3])
    c.px(25, 43, mos[3])
    c.px(26, 42, fol[4])

    c.outline_silhouette(ib[0])
    return c


# ---------------------------------------------------------------------------
# 7. wf-w02-fey-hve (2x2 = 32x32, formClass B)
# Suspended ribbed golden-amber wild woodland beehive dripping honey from a mossy oak bough
# ---------------------------------------------------------------------------
def make_fey_hve() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fol = R["foliage"]
    mos = R["moss"]
    yl = R["yellow"]
    og = R["orange"]
    fw = R["floorwood"]
    wh = R["white"]
    soi = R["soil"]

    # Ground shadow + tiny golden honey puddle drop on ground
    c.shadow_ellipse(16, 29, 8.5, 2.2, soi[0])
    c.ellipse(16, 29, 3.2, 1.2, og[3])
    c.px(15, 29, yl[4])

    # Gnarled mossy oak branch spanning across top (x=2..29, y=4..9)
    c.poly([(2, 6), (13, 4), (29, 7), (29, 10), (14, 8), (2, 9)], wd[3])
    c.line(3, 5, 27, 7, cd[4])
    c.line(3, 8, 28, 9, dw[1])
    for mx, my in ((11, 5), (12, 5), (19, 6), (20, 6)):
        c.px(mx, my, mos[4])

    # Clustered serrated oak leaf tufts on left & right ends of branch
    stamp_serrated_foliage_cluster(c, 6, 6, 0, bright=True)
    stamp_serrated_foliage_cluster(c, 25, 8, 1, bright=False)

    # Ribbed Golden-Amber Wild Beehive suspended below branch (cx=16, y=8..24)
    # 5 plump horizontal honeycomb tiers (y, rx)
    tiers = [(9, 4), (12, 6), (15, 7), (18, 6), (21, 5), (23, 3)]
    for idx, (ty, trx) in enumerate(tiers):
        c.ellipse(16, ty + 1, trx, 2.0, fw[2])
        c.ellipse(16, ty, trx, 1.9, og[3])
        c.ellipse(15.2, ty - 0.3, max(1.5, trx * 0.72), 1.3, yl[3])
        c.hline(16 - trx + 2, 16, ty - 1, yl[4])
        if idx > 0:
            # Crisp dark rib groove between hive tiers
            c.hline(16 - trx + 1, 16 + trx - 1, ty - 2, og[1])

    # Dark arched bee-entrance hole in lower-front of hive (x=15..17, y=17..19)
    c.rect(15, 17, 17, 19, dw[0])
    c.px(16, 16, dw[0])

    # Viscous golden honey streams dripping over ribs & falling toward puddle
    for hx, hy0, hy1 in ((12, 15, 20), (19, 14, 19), (16, 22, 26)):
        c.vline(hx, hy0, hy1, yl[4])
        c.px(hx, hy1, yl[5])
    c.px(16, 27, yl[5])  # mid-air honey droplet

    c.outline_silhouette(dw[0])

    # AFTER outline_silhouette: glistening honey highlights + two tiny hovering striped bees
    c.px_if_opaque(13, 11, yl[5])
    c.px_if_opaque(12, 14, yl[5])
    c.px_if_opaque(16, 25, yl[5])
    # Hovering woodland bees (left x=5,y=16 and right x=26,y=15)
    for bx, by in ((5, 16), (26, 15)):
        c.px(bx, by, yl[5])
        c.px(bx + 1, by, dw[0])
        c.px(bx, by - 1, wh[6])
        c.px(bx + 1, by - 1, gl_col := R["glass"][6])
    return c


# ---------------------------------------------------------------------------
# 8. wf-w02-fey-trp (2x2 = 32x32, formClass B)
# Flat carved oak tree stump topped with a bright green glowing leaf-emblem trial switch
# ---------------------------------------------------------------------------
def make_fey_trp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["stone"]
    mos = R["moss"]
    fol = R["foliage"]
    gn = R["green"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    soi = R["soil"]

    c.shadow_ellipse(16, 28, 13.5, 3.4, soi[0])

    # Wide low-cut carved oak trial stump body (x=4..27, y=13..27) + 4 flaring root claws
    for y in range(13, 28):
        t = (y - 13) / 14.0
        flare = int(round((max(0.0, t - 0.5) / 0.5) ** 1.6 * 3))
        x0, x1 = 5 - flare, 26 + flare
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            rel = x - x0
            g = (x * 5 + y) % 6
            if rel == 0 or rel == span:
                col = dw[1]
            elif rel < span * 0.3:
                col = cd[4] if g < 3 else wd[4]
            elif rel < span * 0.68:
                col = wd[3] if g % 2 == 0 else dw[2]
            else:
                col = wd[2] if g == 1 else dw[1]
            c.px(x, y, col)

    # Moss cushions & tiny clover around stump base
    for mx, my, mc in (
        (6, 26, mos[4]), (7, 27, mos[3]), (8, 27, fol[4]),
        (23, 27, mos[3]), (24, 26, mos[2]), (25, 27, fol[3]),
    ):
        c.px(mx, my, mc)

    # 3/4 Top wooden rim & recessed dark-stone trial switch plate (cx=15.5, cy=13, rx=11, ry=5.2)
    c.ellipse(15.5, 13, 11.0, 5.2, cd[4])
    c.ellipse(15.5, 13, 9.6, 4.3, dw[1])
    c.ellipse(15.5, 13, 8.6, 3.8, st[1])
    c.ellipse_ring(15.5, 13, 8.4, 3.7, gn[2], 48)

    # Carved Korok leaf trial emblem inside switch plate (cx=15, cy=13)
    c.poly([(11, 13), (15, 10), (20, 12), (17, 15), (13, 15)], gn[3])

    c.outline_silhouette(dw[0])

    # AFTER outline_silhouette: bright glowing emerald & cyan leaf-emblem veins + 8 timer ring dots
    leaf_glow = [
        (12, 13, gn[5]), (13, 12, gn[5]), (14, 11, fol[6]), (15, 11, wh[6]), (16, 11, gn[5]),
        (17, 12, gn[5]), (18, 12, tl[5]), (14, 13, wh[6]), (15, 13, gn[5]), (16, 13, tl[5]),
        (13, 14, gn[4]), (15, 14, gn[5]), (17, 14, gn[4]),
        (10, 14, tl[5]),  # leaf stem tip
    ]
    for gx, gy, gc in leaf_glow:
        c.px(gx, gy, gc)

    # Luminous cyan-green trial ring dots around switch bezel
    for ang_deg in range(0, 360, 45):
        rad = math.radians(ang_deg)
        dx = int(round(15.5 + 7.6 * math.cos(rad)))
        dy = int(round(13.0 + 3.3 * math.sin(rad)))
        c.px(dx, dy, gl[6] if ang_deg in (135, 180, 225) else gn[5])
    return c


# ---------------------------------------------------------------------------
# 9. wf-w02-fey-drg (4x3 = 64x48, formClass C)
# Weathered twin-horned mossy dragon-jaw stone forest sanctuary entrance draped with glowing vines
# ---------------------------------------------------------------------------
def make_fey_drg() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    st = R["stone"]
    fl = R["flagstone"]
    co = R["concrete"]
    mos = R["moss"]
    fol = R["foliage"]
    gn = R["green"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    soi = R["soil"]

    # Ground contact shadows under left & right sanctuary jaw pillars (center portal remains walk-through!)
    c.shadow_ellipse(14, 44, 11.0, 2.8, soi[0])
    c.shadow_ellipse(50, 44, 11.0, 2.8, soi[0])

    # Stepped mossy stone plinth bases (left x=5..22, right x=41..58, y=38..44)
    for px0, px1 in ((5, 22), (41, 58)):
        c.poly([(px0 + 1, 38), (px1 - 1, 38), (px1, 40), (px0, 40)], st[4])
        c.rect(px0, 41, px1, 44, st[2])
        c.hline(px0, px1, 41, st[3])
        c.hline(px0, px1, 44, st[1])

    # Left & Right carved stone Dragon-Jaw sanctuary pillars (y=17..38) with fang reliefs
    # Left pillar (x=7..21)
    c.rect(7, 18, 20, 38, fl[2])
    c.rect(8, 18, 15, 38, st[4])
    c.vline(7, 18, 38, st[5])
    c.vline(20, 18, 38, st[1])
    # Right pillar (x=43..56)
    c.rect(43, 18, 56, 38, fl[2])
    c.rect(44, 18, 49, 38, st[3])
    c.vline(43, 18, 38, st[4])
    c.vline(56, 18, 38, st[1])
    # Carved horizontal block courses & inward-jutting lower stone dragon fangs (y=28..33)
    for py in (24, 31):
        c.hline(7, 20, py, st[1])
        c.hline(43, 56, py, st[1])
    c.poly([(20, 27), (23, 30), (20, 33)], co[4])
    c.poly([(43, 27), (40, 30), (43, 33)], co[3])

    # Monumental Dragon-Brow Stone Arch Lintel (x=6..57, y=10..21) + upper fangs framing portal
    c.poly([(8, 10), (55, 10), (58, 14), (5, 14)], st[5])  # 3/4 top stone lintel slab
    c.rect(6, 14, 57, 20, st[3])
    c.hline(6, 57, 14, co[5])
    c.hline(6, 57, 20, st[1])
    # Central dragon snout crest & upper stone fangs hanging over portal (x=21..42, y=13..24)
    c.poly([(26, 12), (37, 12), (35, 22), (28, 22)], co[4])
    c.poly([(27, 13), (32, 13), (30, 21)], co[5])
    # Upper dragon fangs
    c.poly([(21, 20), (25, 20), (23, 25)], co[5])
    c.poly([(38, 20), (42, 20), (40, 25)], co[4])
    # Recessed dragon eye sockets on lintel (left x=16..19, right x=44..47, y=16..18)
    c.rect(15, 16, 19, 18, st[0])
    c.rect(44, 16, 48, 18, st[0])

    # Sweeping Twin Carved Stone Dragon Horns crowning the arch (y=2..13)
    # Left sweeping horn
    c.poly([(13, 12), (7, 8), (5, 3), (9, 2), (13, 6), (18, 11)], co[4])
    c.line(6, 3, 13, 10, co[6])
    # Right sweeping horn
    c.poly([(50, 12), (56, 8), (58, 3), (54, 2), (50, 6), (45, 11)], co[3])
    c.line(54, 3, 47, 10, co[5])

    # Thick moss cushions & clustered multi-lobed serrated jungle vines draping down arch
    for mcx, mcy, mrx in ((15, 12, 4.5), (32, 11, 5.0), (48, 12, 4.5), (10, 39, 3.5), (53, 39, 3.5)):
        c.ellipse(mcx, mcy, mrx, 1.8, mos[3])
        c.hline(int(mcx - mrx + 1), int(mcx + 1), mcy - 1, mos[4])
    stamp_serrated_foliage_cluster(c, 11, 14, 0, bright=True)
    stamp_serrated_foliage_cluster(c, 52, 15, 1, bright=False)
    stamp_serrated_foliage_cluster(c, 8, 28, 1, bright=True)
    stamp_serrated_foliage_cluster(c, 55, 30, 0, bright=False)

    # Trailing vine tendrils hanging from lintel
    for vx, vlen in ((12, 14), (25, 8), (38, 9), (51, 15)):
        for dy in range(vlen):
            ox = (dy // 3) % 2
            c.px(vx + ox, 20 + dy, fol[4 if dy < 5 else 2])
            if dy % 3 == 1:
                c.px(vx + ox - 1, 20 + dy, gn[4])

    c.outline_silhouette(st[0])

    # AFTER outline_silhouette: glowing turquoise dragon eyes, forehead rune & luminous vine blossoms
    glow_pts = [
        # Left & right dragon eyes blazing turquoise
        (16, 17, tl[5]), (17, 17, wh[6]), (18, 17, gl[6]),
        (45, 17, gl[6]), (46, 17, wh[6]), (47, 17, tl[5]),
        # Forehead sanctuary rune on dragon snout
        (31, 15, tl[5]), (32, 15, wh[6]), (31, 16, gl[6]), (32, 17, tl[4]),
        # Luminous spirit blossoms on hanging vines
        (12, 26, wh[6]), (13, 26, tl[5]),
        (25, 25, gn[5]), (38, 26, tl[5]),
        (51, 28, wh[6]), (52, 28, gl[6]),
    ]
    for gx, gy, gc in glow_pts:
        c.px(gx, gy, gc)
    return c


# ---------------------------------------------------------------------------
# 10. wf-w02-fey-glw (3x3 = 48x48, formClass B, decal: true)
# Flat fairy ring of tiny glowing turquoise mushrooms and soft emerald moss on forest floor
# ---------------------------------------------------------------------------
def make_fey_glw() -> Canvas:
    c = Canvas(3, 3)  # 48x48 (flat walkable bioluminescent fairy ring decal)
    mos = R["moss"]
    fol = R["foliage"]
    lw = R["lawn"]
    gn = R["green"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    cr = R["cream"]

    cx_r, cy_r = 24.0, 24.0
    rx_r, ry_r = 16.5, 13.5

    # Soft broken organic ring of velvety emerald moss tufts (2-4px low-contrast clusters, zero solid oval border)
    for i in range(28):
        ang = 2.0 * math.pi * i / 28.0
        jitter = ((i * 7) % 3) - 1
        mx = int(round(cx_r + (rx_r + jitter * 0.8) * math.cos(ang)))
        my = int(round(cy_r + (ry_r + jitter * 0.6) * math.sin(ang)))
        c.ellipse(mx, my, 2.4, 1.6, fol[2] if i % 3 == 0 else mos[2])
        c.px(mx - 1, my, lw[3])
        c.px(mx, my - 1, mos[3] if i % 2 == 0 else lw[4])

    # Tiny clover leaves & soft moss flecks inside the ring center
    for ix, iy in ((21, 22), (26, 25), (23, 27), (27, 20), (19, 25)):
        c.px(ix, iy, lw[3])
        c.px(ix + 1, iy, mos[3])

    # 12 tiny glowing turquoise fairy mushrooms sprouting around the mossy circle
    for k in range(12):
        ang = 2.0 * math.pi * (k + 0.25) / 12.0
        sx = int(round(cx_r + rx_r * math.cos(ang)))
        sy = int(round(cy_r + ry_r * math.sin(ang)))
        # Tiny pale stalk & dark moss seat
        c.px(sx, sy + 1, fol[1])
        c.px(sx, sy, cr[5])
        # Glowing turquoise cap (3px wide dome)
        c.hline(sx - 1, sx + 1, sy - 1, tl[4])
        c.px(sx, sy - 2, wh[6] if k % 2 == 0 else gl[6])
        c.px(sx - 1, sy - 1, tl[5])
        # Companion micro-sprout beside every third mushroom
        if k % 3 == 0:
            ox = 2 if sx < 24 else -2
            c.px(sx + ox, sy + 1, cr[4])
            c.px(sx + ox, sy, tl[5])
            c.px(sx + ox + 1, sy, gn[5])

    # Subtle glowing cyan spore motes hovering within the fairy ring
    for gx, gy, gc in ((17, 19, tl[5]), (30, 18, gl[6]), (16, 28, gn[5]), (31, 28, tl[5]), (24, 15, gl[6])):
        c.px(gx, gy, gc)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wf-w02-fey-pin", 1, 2, "Class A", make_fey_pin),
    ("wf-w02-fey-rng", 3, 3, "Class B (decal)", make_fey_rng),
    ("wf-w02-fey-shr", 3, 2, "Class B", make_fey_shr),
    ("wf-w02-fey-fnt", 4, 4, "Class C", make_fey_fnt),
    ("wf-w02-fey-lnt", 1, 3, "Class A", make_fey_lnt),
    ("wf-w02-fey-cair", 2, 3, "Class B", make_fey_cair),
    ("wf-w02-fey-hve", 2, 2, "Class B", make_fey_hve),
    ("wf-w02-fey-trp", 2, 2, "Class B", make_fey_trp),
    ("wf-w02-fey-drg", 4, 3, "Class C", make_fey_drg),
    ("wf-w02-fey-glw", 3, 3, "Class B (decal)", make_fey_glw),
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
    """Render 5x2 4x nearest-neighbor + strictly non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 340, 400
    hdr_h = 38
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 20, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "WF02 Ancient Shrine, Flora & Highland - Batch wf02_b04 Forest Spirits & Sanctuaries (4x QA | fable-city.json)",
        fill=(244, 236, 220, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 31, 42, 255),
            outline=(86, 74, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 284
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 46, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(62, 55, 68, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 72, 90, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 72, 90, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(116, 102, 122, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 42, 54, 255), outline=(122, 106, 126, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wf-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 48), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 28), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 172, 178, 255))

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
            raise ValueError(f"{item_id}: objectgen_v2 verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("wf02_b04", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
