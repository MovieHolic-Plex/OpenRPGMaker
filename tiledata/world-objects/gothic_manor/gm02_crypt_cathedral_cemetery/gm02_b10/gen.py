#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM02 batch gm02_b10.

Slug: gm02_crypt_cathedral_cemetery / Batch: gm02_b10
Title: 묘지 바닥 갈라진 석판·붉은 장미 꽃잎·안개·혈흔·마법진 데칼 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
Perspective: Flat walkable 3/4 RPG floor decals (all 10 items decal=True, zero protruding drop shadows)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_NAME = "gm02_b10"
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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
# 1. gm-w02-dec-fog (4x2 = 64x32, Class B, decal=True)
# Flat wispy pale-blue-grey graveyard mist drifting softly across dark cobblestones.
# ---------------------------------------------------------------------------
def make_dec_fog() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    tl = R["tile"]
    gl = R["glass"]
    cw = R["coolwhite"]

    # Layered horizontal drifting graveyard mist ribbons (no dark outline -> soft slate-blue fringe!)
    wisps = [
        # (cx, cy, rx, ry)
        (22.0, 9.0, 14.0, 3.2),
        (43.0, 12.0, 15.0, 3.5),
        (30.0, 16.5, 22.0, 4.2),
        (16.0, 22.0, 12.0, 3.0),
        (42.0, 23.5, 16.0, 3.4),
    ]
    # Outer dusky slate-blue mist fringe
    for cx, cy, rx, ry in wisps:
        c.ellipse(cx, cy, rx, ry, tl[2])
    # wispy horizontal tail tendrils
    for x0, x1, y in ((4, 14, 9), (49, 60, 12), (5, 13, 17), (48, 59, 23), (22, 34, 26), (31, 41, 6)):
        c.hline(x0, x1, y, tl[2])

    # Mid pale blue-grey mist body
    for cx, cy, rx, ry in wisps:
        c.ellipse(cx, cy, rx * 0.76, ry * 0.72, tl[4])
    for x0, x1, y in ((10, 29, 9), (33, 53, 12), (14, 46, 16), (9, 24, 22), (31, 52, 23)):
        c.hline(x0, x1, y, tl[4])

    # Inner moonlit silver-blue mist core
    for cx, cy, rx, ry in wisps:
        c.ellipse(cx, cy, rx * 0.48, ry * 0.45, tl[5])
    c.hline(17, 26, 9, gl[5])
    c.hline(38, 47, 12, gl[5])
    c.hline(22, 38, 16, cw[4])
    c.hline(25, 34, 17, gl[6])
    c.hline(37, 46, 23, gl[5])

    # Carve airy transparent gaps between drifting ribbons so cobblestones breathe underneath
    c.hline(28, 36, 11, None)
    c.hline(19, 29, 20, None)
    c.hline(35, 42, 19, None)
    return c


# ---------------------------------------------------------------------------
# 2. gm-w02-dec-ptl (2x2 = 32x32, Class B, decal=True)
# Dramatic flat scatter of deep crimson gothic rose petals over pale stone.
# ---------------------------------------------------------------------------
def make_dec_ptl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    rd = R["red"]
    mp = R["maple"]
    ak = R["aka"]
    fl = R["foliage"]

    # Fallen thorny dark-emerald rose stem & half-shed gothic rosebud at top-left (x=5..15, y=6..12)
    c.line(5, 7, 13, 10, fl[2])
    c.px(8, 7, fl[1])   # tiny thorn
    c.px(11, 10, fl[3])
    # Half-shed crimson rosebud head at (13..16, 9..12)
    c.rect(13, 9, 16, 11, mp[2])
    c.hline(14, 16, 9, rd[3])
    c.px(15, 10, rd[4])
    c.px(13, 11, fl[2])  # calyx sepal

    # Wind-swept diagonal scatter of individual curled velvet-crimson petals on transparent floor
    petals_3x2 = [
        (7, 14, rd[3], mp[2]),
        (11, 16, rd[4], rd[2]),
        (17, 14, mp[3], mp[1]),
        (21, 11, rd[3], mp[2]),
        (14, 20, rd[4], mp[2]),
        (19, 18, ak[3], mp[1]),
        (24, 16, rd[3], rd[1]),
        (9, 23, mp[3], mp[1]),
        (17, 24, rd[3], mp[2]),
        (23, 22, rd[4], rd[2]),
        (26, 26, mp[3], mp[1]),
    ]
    for px, py, hi, lo in petals_3x2:
        c.hline(px, px + 1, py, hi)
        c.hline(px + 1, px + 2, py + 1, lo)
        c.px(px + 1, py + 2, mp[0])  # subtle petal curl shadow underneath

    # Smaller single-fold outlier petals
    outliers = [
        (5, 19, rd[2]), (25, 8, rd[3]), (27, 13, mp[2]),
        (13, 27, rd[3]), (21, 27, mp[3]), (6, 26, ak[3]),
    ]
    for ox, oy, col in outliers:
        c.px(ox, oy, col)
        c.px(ox + 1, oy, mp[1])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w02-dec-crk (3x2 = 48x32, Class B, decal=True)
# Fractured dark churchyard flagstone pavers edged with moss.
# ---------------------------------------------------------------------------
def make_dec_crk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    fg = R["flagstone"]
    pv = R["pavement"]
    tm = R["tarmac"]
    ms = R["moss"]
    fl = R["foliage"]

    # Irregular broken churchyard stone pavers (kept in calm walkable flagstone/tarmac range!)
    c.chamfer_rect(4, 4, 43, 27, 3, tm[3])
    # Distinct flagstone slabs with slight tonal variation
    c.rect(5, 5, 21, 14, fg[2])
    c.rect(23, 5, 42, 15, tm[4])
    c.rect(5, 16, 17, 26, tm[3])
    c.rect(19, 17, 34, 26, fg[2])
    c.rect(36, 17, 42, 26, tm[2])
    # Top-left chamfer corners cleanup
    c.px(5, 5, tm[2])
    c.px(42, 5, tm[2])

    # Mortar joints between pavers
    c.hline(4, 43, 15, pv[0])
    c.vline(22, 4, 15, pv[0])
    c.vline(18, 15, 27, pv[0])
    c.vline(35, 15, 27, pv[0])

    # Jagged branching fracture crack splitting diagonally across the slabs + bright broken bevels
    crack1 = [(10, 5), (13, 9), (17, 11), (22, 15), (25, 19), (29, 22), (32, 26)]
    for i in range(len(crack1) - 1):
        x0, y0 = crack1[i]
        x1, y1 = crack1[i + 1]
        c.line(x0, y0, x1, y1, pv[0])
        c.line(x0 + 1, y0, x1 + 1, y1, fg[3])  # 1px fracture edge catchlight
    # Secondary branching fracture lines
    c.line(17, 11, 12, 18, pv[0])
    c.line(25, 19, 34, 16, pv[0])

    # Missing chipped corner voids so outer silhouette feels weathered & organic
    c.rect(4, 4, 6, 5, None)
    c.rect(41, 25, 43, 27, None)
    c.rect(4, 25, 5, 27, None)

    # Damp churchyard moss & tiny weeds sprouting out of stone joints & cracks
    moss_tufts = [
        (21, 14), (22, 15), (17, 15), (18, 16), (34, 15),
        (13, 9), (26, 20), (7, 15), (39, 15), (19, 25),
    ]
    for mx, my in moss_tufts:
        c.hline(mx, mx + 2, my, ms[2])
        c.px(mx + 1, my, ms[3])
        c.px(mx, my - 1, fl[2])

    c.outline_silhouette(pv[0])
    return c


# ---------------------------------------------------------------------------
# 4. gm-w02-dec-bld (2x2 = 32x32, Class B, decal=True)
# Dark crimson wine or blood splatter pooled smoothly across stone.
# ---------------------------------------------------------------------------
def make_dec_bld() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    mp = R["maple"]
    rd = R["red"]
    pk = R["pink"]

    # Smooth organic coalesced dark-crimson pool lobes (no rectangular frame!)
    lobes = [
        (14.5, 15.5, 7.5, 5.2),
        (20.0, 18.5, 5.2, 3.8),
        (10.0, 18.0, 4.2, 2.8),
        (16.0, 11.5, 4.0, 2.6),
    ]
    # Dark coagulated wine-crimson outer rim
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx, ry, mp[0])
    # Rich mid blood-crimson pool body
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx - 1.0, ry - 0.8, mp[1])
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx - 2.2, ry - 1.5, rd[1])
    c.ellipse(14.5, 15.5, 3.5, 2.2, rd[2])

    # Narrow rivulet following a stone joint seam toward bottom-right & top-left splatter drops
    c.line(23, 20, 27, 22, mp[1])
    c.px(28, 22, mp[0])

    # Satellite droplets scattered naturally around main pool
    drops = [
        (6, 11, 2), (8, 8, 1), (24, 11, 2), (26, 14, 1),
        (7, 23, 2), (14, 25, 2), (22, 25, 1), (4, 16, 1),
    ]
    for dx, dy, sz in drops:
        if sz == 2:
            c.rect(dx, dy, dx + 1, dy + 1, mp[1])
            c.px(dx, dy, rd[2])
        else:
            c.px(dx, dy, mp[1])

    # Crisp wet moonlit liquid sheen highlights along top-left curved meniscus
    c.hline(12, 15, 12, rd[4])
    c.px(13, 12, pk[4])
    c.hline(9, 10, 16, rd[3])
    c.px(19, 16, rd[4])
    return c


# ---------------------------------------------------------------------------
# 5. gm-w02-dec-cnd (2x2 = 32x32, Class B, decal=True)
# Flat cluster of melted ivory wax puddles and tiny burning vigil stubs.
# ---------------------------------------------------------------------------
def make_dec_cnd() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cr = R["cream"]
    kn = R["kinari"]
    og = R["orange"]
    wh = R["white"]

    # Flat coalesced puddles of cooled ivory candle wax on the stone floor
    puddles = [
        (15.5, 18.5, 8.8, 5.2),
        (10.0, 16.0, 4.8, 3.2),
        (21.5, 16.5, 4.8, 3.2),
        (15.0, 22.5, 5.5, 2.8),
    ]
    for cx, cy, rx, ry in puddles:
        c.ellipse(cx, cy, rx, ry, cr[1])
    for cx, cy, rx, ry in puddles:
        c.ellipse(cx, cy, rx - 1.0, ry - 0.8, kn[3])
    for cx, cy, rx, ry in puddles:
        c.ellipse(cx, cy, rx - 2.2, ry - 1.5, cr[4])

    # Tiny isolated wax drip splatters around perimeter
    for wx, wy in ((5, 20), (26, 20), (8, 23), (23, 23), (14, 11)):
        c.rect(wx, wy, wx + 1, wy, kn[3])

    # Five low melted vigil candle stubs embedded in the wax puddle (short 3~5px flat-cluster stubs)
    stubs = [
        (9, 12, 16),
        (13, 14, 19),
        (16, 11, 17),
        (20, 13, 18),
        (15, 19, 22),
    ]
    for sx, y0, y1 in stubs:
        c.rect(sx, y0, sx + 1, y1, cr[5])
        c.vline(sx + 1, y0, y1, kn[3])
        c.hline(sx - 1, sx + 2, y1, cr[4])  # pooled wax collar

    # Soft dark-slate wax edge contour only around the puddle base
    c.outline_silhouette(cr[0])

    # Tiny warm vigil flames painted AFTER outline so they glow cleanly!
    for fx, fy in ((9, 11), (13, 13), (16, 10), (20, 12), (15, 18)):
        c.px(fx, fy, wh[6])
        c.px(fx, fy - 1, og[5])
        c.px(fx + 1, fy, og[4])
        c.px(fx, fy - 2, og[3])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w02-dec-fth (2x2 = 32x32, Class B, decal=True)
# Scattered glossy dark-navy raven feathers lying flat on gravel.
# ---------------------------------------------------------------------------
def draw_raven_feather(c: Canvas, x0: int, y0: int, dx: int, dy: int, length: int) -> None:
    nv = R["navy"]
    ku = R["kuro"]
    bl = R["blue"]
    stl = R["steel"]

    for i in range(length):
        t = i / max(length - 1, 1)
        cx = int(round(x0 + dx * t))
        cy = int(round(y0 + dy * t))
        if i < 2:
            # Bare pale-slate quill calamus base
            c.px(cx, cy, stl[4])
        else:
            # Glossy dark-navy vane barbs + iridescent blue catchlight
            c.rect(cx - 1, cy - 1, cx + 1, cy + 1, nv[0])
            c.px(cx, cy - 1, nv[2] if i % 2 == 0 else bl[2])
            c.px(cx - 1, cy, ku[2])
            c.px(cx, cy, stl[3])  # central rachis shaft


def make_dec_fth() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    nv = R["navy"]
    bl = R["blue"]

    # Five scattered glossy raven primaries lying flat at varied angles across transparent floor
    draw_raven_feather(c, 5, 10, 9, -3, 9)
    draw_raven_feather(c, 17, 7, 8, 5, 9)
    draw_raven_feather(c, 9, 19, 11, 2, 10)
    draw_raven_feather(c, 7, 26, 7, -4, 7)
    draw_raven_feather(c, 25, 20, -6, 6, 8)

    # Delicate stray raven down-feather wisps
    for wx, wy in ((15, 13), (24, 15), (6, 15), (17, 27)):
        c.px(wx, wy, nv[2])
        c.px(wx + 1, wy, bl[2])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w02-dec-lvs (3x2 = 48x32, Class B, decal=True)
# Damp autumn-brown and rust-red dead leaves scattered over stones.
# ---------------------------------------------------------------------------
def make_dec_lvs() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ch = R["cha"]
    bk = R["brick"]
    ak = R["aka"]
    dw = R["darkwood"]
    wd = R["wood"]

    # Two thin fallen dry forked twigs lying flat
    c.line(8, 12, 21, 16, dw[2])
    c.line(16, 14, 19, 11, wd[3])
    c.line(29, 21, 40, 17, dw[2])
    c.line(35, 19, 38, 22, wd[3])

    # Crisp 3~4px pointed dead autumn/rust leaves scattered in a wind-blown S-drift
    leaves = [
        (6, 9, ch[5], ch[3]),
        (11, 7, bk[3], bk[1]),
        (15, 11, ch[6], ch[4]),
        (10, 15, ak[3], ak[1]),
        (18, 15, bk[4], bk[2]),
        (23, 12, ch[5], ch[2]),
        (27, 9, ak[4], ak[2]),
        (22, 18, ch[6], ch[3]),
        (26, 16, bk[3], bk[1]),
        (31, 14, ch[5], ch[3]),
        (36, 11, bk[4], bk[2]),
        (41, 13, ch[4], ch[2]),
        (14, 21, ch[5], ch[3]),
        (19, 24, bk[3], bk[1]),
        (25, 22, ak[3], ak[1]),
        (31, 24, ch[6], ch[4]),
        (37, 22, bk[3], bk[1]),
        (42, 20, ch[5], ch[2]),
        (8, 23, ch[4], ch[2]),
        (28, 27, bk[2], bk[0]),
    ]
    for lx, ly, hi, lo in leaves:
        c.hline(lx, lx + 2, ly, hi)
        c.hline(lx + 1, lx + 3, ly + 1, lo)
        c.px(lx, ly + 1, dw[1])  # curled leaf edge shadow
    return c


# ---------------------------------------------------------------------------
# 8. gm-w02-dec-grv (3x2 = 48x32, Class B, decal=True)
# Flat engraved medieval church floor ledger tomb slab with worn brass inlay.
# ---------------------------------------------------------------------------
def make_dec_grv() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    fg = R["flagstone"]
    pv = R["pavement"]
    tm = R["tarmac"]
    ch = R["cha"]
    ms = R["moss"]

    # Completely flush stone floor ledger tomb slab (x=3..44, y=4..27 -> zero raised front wall!)
    c.chamfer_rect(3, 4, 44, 27, 1, tm[3])
    c.rect(4, 5, 43, 26, pv[2])
    c.hline(4, 43, 4, fg[3])   # subtle flush stone bevel
    c.vline(3, 5, 26, fg[2])
    c.hline(4, 43, 27, pv[0])

    # Worn monumental brass border inscription fillet inlaid flat around perimeter (x=6..41, y=7..24)
    c.frame(6, 7, 41, 24, ch[5])
    # Corner brass quatrefoil medallions
    for cx, cy in ((7, 8), (40, 8), (7, 23), (40, 23)):
        c.rect(cx - 1, cy - 1, cx + 1, cy + 1, ch[6])
        c.px(cx, cy, ch[4])
    # Worn gaps along brass border so it looks centuries-trodden
    for wx, wy in ((15, 7), (28, 7), (21, 24), (34, 24)):
        c.px(wx, wy, pv[2])

    # Central horizontal brass flory-cross & tiny memento-mori skull inlay (lying horizontally along slab)
    # Cross shaft (x=12..34, y=15..16) + cross arms (x=27..28, y=11..20) + stepped calvary base (x=11..13)
    c.rect(13, 15, 34, 16, ch[6])
    c.hline(13, 34, 16, ch[4])
    c.rect(27, 11, 28, 20, ch[6])
    c.vline(28, 11, 20, ch[4])
    # Flory tips
    c.vline(35, 14, 17, ch[5])
    c.hline(26, 29, 10, ch[5])
    c.hline(26, 29, 21, ch[4])
    # Stepped brass Calvary base at left end of slab (x=10..13, y=13..18)
    c.rect(11, 14, 12, 17, ch[5])
    c.vline(10, 13, 18, ch[5])

    # Diagonal age crack across lower-right corner & tiny moss specks in seam
    c.line(30, 18, 38, 26, pv[0])
    c.line(31, 18, 39, 26, fg[3])
    c.hline(5, 8, 26, ms[2])
    c.hline(38, 41, 5, ms[2])

    c.outline_silhouette(pv[0])
    return c


# ---------------------------------------------------------------------------
# 9. gm-w02-dec-web (2x2 = 32x32, Class B, decal=True)
# Delicate pale-grey concentric cobweb stretching across dark floor corner.
# ---------------------------------------------------------------------------
def make_dec_web() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    cw = R["coolwhite"]
    pv = R["pavement"]
    wh = R["white"]

    # Corner anchor at top-left (2, 2), fanning radial silk spokes out across 32x32
    ox, oy = 2, 2
    spokes = [
        (29, 3),
        (28, 10),
        (26, 18),
        (21, 25),
        (12, 28),
        (3, 29),
    ]
    for sx, sy in spokes:
        c.line(ox, oy, sx, sy, pv[4])

    # Concentric scalloped silk spiral rings connecting adjacent spokes
    radii = (5.0, 9.5, 14.5, 19.5, 24.5)
    angles = [math.atan2(sy - oy, sx - ox) for sx, sy in spokes]
    for r_idx, rad in enumerate(radii):
        col = cw[4] if r_idx % 2 == 0 else st[4]
        for i in range(len(angles) - 1):
            # Skip one outer segment so cobweb looks ancient & slightly torn
            if r_idx == 4 and i in (2, 4):
                continue
            a0, a1 = angles[i], angles[i + 1]
            x0 = int(round(ox + rad * math.cos(a0)))
            y0 = int(round(oy + rad * math.sin(a0)))
            x1 = int(round(ox + rad * math.cos(a1)))
            y1 = int(round(oy + rad * math.sin(a1)))
            # Slight inward sag midpoint
            am = 0.5 * (a0 + a1)
            xm = int(round(ox + (rad * 0.90) * math.cos(am)))
            ym = int(round(oy + (rad * 0.90) * math.sin(am)))
            c.line(x0, y0, xm, ym, col)
            c.line(xm, ym, x1, y1, col)

    # Dense silk hub in top-left corner + tiny glistening dewdrop pearls
    c.poly([(2, 2), (6, 2), (2, 6)], cw[3])
    c.px(2, 2, cw[5])
    for dx, dy in ((11, 7), (16, 13), (8, 17), (21, 9)):
        c.px(dx, dy, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w02-dec-pdl (3x2 = 48x32, Class B, decal=True)
# Reflective nocturnal rainwater puddle mirroring pale blue moonlight.
# ---------------------------------------------------------------------------
def make_dec_pdl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pv = R["pavement"]
    kw = R["kawara"]
    nv = R["navy"]
    tl = R["tile"]
    gl = R["glass"]
    bl = R["blue"]
    cw = R["coolwhite"]

    # Organic rainwater puddle lobes + damp dark-stone perimeter halo
    lobes = [
        (22.0, 16.0, 13.5, 6.8),
        (33.0, 17.5, 8.5, 4.8),
        (12.0, 18.0, 6.5, 3.8),
    ]
    # 1px damp darkened stone ring
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx + 1.0, ry + 0.8, pv[0])
    # Deep nocturnal rainwater base
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx, ry, nv[0])
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx - 1.5, ry - 1.0, kw[1])
    c.ellipse(23.0, 16.0, 10.5, 4.8, tl[1])

    # Two small satellite splash puddles on stones
    c.ellipse(6.5, 11.5, 2.5, 1.4, pv[0])
    c.ellipse(6.5, 11.5, 1.8, 1.0, tl[2])
    c.px(6, 11, gl[4])
    c.ellipse(42.5, 22.5, 2.8, 1.5, pv[0])
    c.ellipse(42.5, 22.5, 2.0, 1.0, tl[1])
    c.px(42, 22, gl[4])

    # Mirrored pale silver-blue full moon & horizontal water-ripple glints inside puddle
    c.ellipse(20.5, 15.0, 4.0, 2.2, bl[3])
    c.ellipse(20.5, 15.0, 2.6, 1.4, gl[5])
    c.hline(19, 21, 15, cw[5])
    # Faint dark reflected gothic spire tip cutting across moon reflection + silver ripples
    c.hline(27, 34, 17, tl[3])
    c.hline(29, 32, 17, gl[5])
    c.hline(11, 16, 18, tl[3])
    c.hline(21, 27, 19, bl[2])
    # Subtle inner meniscus highlight along top shoreline
    c.hline(16, 26, 10, tl[3])
    c.hline(30, 36, 13, tl[2])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w02-dec-fog", 4, 2, "B (decal)", make_dec_fog),
    ("gm-w02-dec-ptl", 2, 2, "B (decal)", make_dec_ptl),
    ("gm-w02-dec-crk", 3, 2, "B (decal)", make_dec_crk),
    ("gm-w02-dec-bld", 2, 2, "B (decal)", make_dec_bld),
    ("gm-w02-dec-cnd", 2, 2, "B (decal)", make_dec_cnd),
    ("gm-w02-dec-fth", 2, 2, "B (decal)", make_dec_fth),
    ("gm-w02-dec-lvs", 3, 2, "B (decal)", make_dec_lvs),
    ("gm-w02-dec-grv", 3, 2, "B (decal)", make_dec_grv),
    ("gm-w02-dec-web", 2, 2, "B (decal)", make_dec_web),
    ("gm-w02-dec-pdl", 3, 2, "B (decal)", make_dec_pdl),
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
    cell_w, cell_h = 360, 440
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        f"GM02 Gothic Manor Crypt & Cemetery - Batch {BATCH_NAME} Moonlit Graveyard Floor Decals (4x QA | gothic-manor.json)",
        fill=(224, 232, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 32, 46, 255),
            outline=(64, 76, 98, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 10
        stage_zone_h = 330
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 48, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 59, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 82, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 82, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(98, 112, 136, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 42, 58, 255), outline=(104, 118, 142, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(230, 238, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 176, 198, 255))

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
