#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE01 batch de01_b08.

Slug: de01_grand_bazaar_caravanserai / Batch: de01_b08
Title: 사막 도시 목욕탕(하맘)·청록 모자이크 수조·향유 선반 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
Note: de-w01-ham-mat respects "decal": true (flat walkable floor mat).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_NAME = "de01_b08"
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
# 1. de-w01-ham-pol (4x3 = 64x48, Class B)
# Octagonal turquoise-and-gold mosaic bathhouse plunge pool steaming gently with pale mist.
# ---------------------------------------------------------------------------
def make_ham_pol() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    gl = R["glass"]
    yl = R["yellow"]
    nv = R["navy"]

    # Ground shadow under octagonal pool
    c.chamfer_rect(4, 35, 59, 44, 7, cw[0])

    # Octagonal outer front wall elevation (y=26..42)
    c.chamfer_rect(4, 15, 59, 42, 8, cw[2])
    # Front mosaic wall faces: left angled (x=4..12), center flat (x=12..51), right angled (x=51..59)
    for y in range(28, 42):
        dy_bot = 42 - y
        inset = max(0, 8 - dy_bot)
        x_l = 4 + inset
        x_r = 59 - inset
        for x in range(x_l, x_r + 1):
            if y == 41:
                c.px(x, y, cw[1])
            elif y >= 34:
                # Mosaic tile frieze on front wall
                if (x + y) % 4 == 0:
                    c.px(x, y, yl[4])
                elif (x // 2 + y // 2) % 2 == 0:
                    c.px(x, y, tl[3] if x < 48 else tl[2])
                else:
                    c.px(x, y, tl[4] if x < 32 else nv[3])

    # Octagonal marble top coping plane (x=4..59, y=6..33, cut=8)
    c.chamfer_rect(4, 6, 59, 33, 8, wh[5])
    c.chamfer_rect(5, 7, 58, 32, 8, wh[4])
    c.hline(12, 51, 6, wh[6])
    # Gold & turquoise mosaic inlay ring on marble coping
    for x in range(13, 51, 2):
        c.px(x, 8, tl[3] if x % 4 == 1 else yl[4])
        c.px(x, 31, tl[3] if x % 4 == 1 else yl[4])

    # Inner octagonal basin cutout (x=10..53, y=10..29, cut=6)
    c.chamfer_rect(10, 10, 53, 29, 6, tl[1])
    # Visible inner north mosaic back wall above water (y=10..13)
    c.chamfer_rect(10, 10, 53, 15, 6, tl[2])
    for x in range(16, 48, 3):
        c.px(x, 11, yl[4])
        c.px(x + 1, 12, wh[5])

    # Shimmering warm turquoise plunge pool water (y=13..29)
    c.chamfer_rect(10, 13, 53, 29, 5, tl[3])
    c.chamfer_rect(12, 15, 51, 28, 4, tl[4])
    # Submerged gold & aqua mosaic star medallion at pool bottom
    c.chamfer_rect(26, 19, 37, 24, 2, tl[3])
    c.hline(29, 34, 21, yl[4])
    c.vline(31, 19, 23, yl[4])
    c.vline(32, 19, 23, yl[3])

    # Small brass spout on inner back rim pouring into pool
    c.rect(30, 8, 33, 11, yl[4])
    c.px(31, 8, yl[5])
    c.vline(31, 11, 15, gl[6])
    c.vline(32, 11, 15, wh[6])

    c.outline_silhouette(ink)

    # Post-outline water sparkles & gentle rising pale mist wisps
    for rx, ry in ((18, 17), (24, 25), (39, 18), (44, 24), (29, 16), (34, 16)):
        c.hline(rx, rx + 2, ry, gl[6])
    c.px(31, 15, wh[6])
    c.px(32, 16, wh[6])
    # Pale steam mist pixels hovering softly
    for mx, my in ((21, 14), (22, 12), (41, 15), (42, 13), (31, 4), (20, 4)):
        c.px(mx, my, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. de-w01-ham-bsn (2x2 = 32x32, Class B)
# Scalloped white-marble hammam basin fitted with ornate brass spout and copper bowl.
# ---------------------------------------------------------------------------
def make_ham_bsn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    gl = R["glass"]
    yl = R["yellow"]
    ak = R["aka"]
    orng = R["orange"]

    c.shadow_ellipse(16, 28, 10, 2.2, cw[0])

    # Arched white-marble wall backsplash tablet (x=7..24, y=3..18)
    c.chamfer_rect(7, 4, 24, 18, 3, cw[3])
    c.chamfer_rect(8, 5, 23, 17, 2, wh[5])
    c.hline(10, 21, 4, wh[6])
    # Inlaid turquoise & gold mosaic medallion on backsplash
    c.rect(11, 6, 20, 11, tl[3])
    c.frame(11, 6, 20, 11, yl[4])
    c.px(15, 8, wh[6])
    c.px(16, 8, yl[5])

    # Fluted marble pedestal foot (x=10..21, y=22..28)
    c.rect(11, 22, 20, 27, cw[3])
    c.rect(10, 26, 21, 28, cw[2])
    for fx in (12, 15, 18):
        c.vline(fx, 22, 26, wh[5])

    # Scalloped white-marble basin bowl (cx=15.5, cy=18.5, rx=10.5, ry=4.8)
    c.ellipse(15.5, 19.5, 10.5, 4.8, cw[3])
    c.ellipse(15.5, 18.0, 10.5, 4.5, wh[5])
    # Scallop flutes along front lip
    for sx in range(8, 24, 3):
        c.px(sx, 21, wh[6])
        c.px(sx + 1, 22, cw[2])
    # Clear turquoise bathwater inside basin
    c.ellipse(15.5, 17.8, 8.2, 3.0, tl[3])
    c.ellipse(15.0, 17.6, 6.5, 2.2, tl[4])

    # Ornate brass spout & taps projecting from backsplash (x=13..18, y=10..15)
    c.px(13, 11, yl[4])
    c.px(18, 11, yl[4])
    c.rect(15, 10, 16, 13, yl[4])
    c.px(15, 10, yl[5])
    c.vline(15, 13, 17, gl[6])
    c.px(16, 17, wh[6])

    # Small hammered copper pouring bowl (hamam tasi) resting on right rim
    c.ellipse(23, 17.5, 2.6, 1.6, ak[3])
    c.ellipse(23, 17.0, 2.2, 1.2, orng[4])
    c.px(22, 16, yl[5])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 3. de-w01-ham-slb (4x3 = 64x48, Class B)
# Heated octagonal pale-marble hammam belly-stone dais draped with folded cotton towels.
# ---------------------------------------------------------------------------
def make_ham_slb() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    tl = R["teal"]
    pk = R["pink"]
    yl = R["yellow"]
    orng = R["orange"]
    cd = R["cedar"]

    c.chamfer_rect(4, 35, 59, 44, 7, cw[0])

    # Heated octagonal marble dais: front elevation (y=28..42)
    c.chamfer_rect(4, 16, 59, 42, 8, cw[2])
    for y in range(29, 42):
        dy_bot = 42 - y
        inset = max(0, 8 - dy_bot)
        c.hline(4 + inset, 59 - inset, y, cw[3] if y < 39 else cw[1])
    # Recessed turquoise tile trim panels & subtle warm heating slots on front elevation
    for px_p in (16, 28, 40):
        c.rect(px_p, 33, px_p + 7, 37, tl[3])
        c.frame(px_p, 33, px_p + 7, 37, yl[3])
        c.hline(px_p + 2, px_p + 5, 40, orng[3])

    # Broad octagonal pale-marble top slab (x=4..59, y=7..31, cut=8)
    c.chamfer_rect(4, 7, 59, 31, 8, wh[5])
    c.chamfer_rect(6, 8, 57, 30, 7, wh[6])
    # Subtle warm cream marble veining & inlaid octagonal center star
    c.line(14, 12, 22, 16, cr[4])
    c.line(40, 22, 49, 26, cr[4])
    c.chamfer_rect(26, 15, 37, 22, 3, cr[4])
    c.chamfer_rect(28, 16, 35, 21, 2, tl[4])
    c.px(31, 18, yl[4])
    c.px(32, 18, yl[5])

    # Left side: Stacked folded cream-and-teal & rose-striped cotton towels (x=11..23, y=12..23)
    c.chamfer_rect(11, 16, 22, 23, 1, cr[4])
    c.rect(12, 16, 21, 20, wh[6])
    c.hline(12, 21, 18, tl[4])
    c.hline(12, 21, 21, tl[3])
    # Upper stacked rose-striped towel
    c.chamfer_rect(13, 12, 21, 17, 1, cr[5])
    c.rect(14, 12, 20, 15, wh[6])
    c.hline(14, 20, 14, pk[4])

    # Right side: Carved cedar headrest, brass massage-oil bowl & natural sponge (x=40..51, y=15..25)
    c.rect(41, 15, 48, 18, cd[4])
    c.hline(41, 48, 15, cd[6])
    c.ellipse(43, 23, 2.8, 1.8, yl[3])
    c.ellipse(43, 22.5, 2.0, 1.2, yl[5])
    c.ellipse(49, 22, 2.2, 1.8, cr[3])
    c.px(48, 21, cr[5])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 4. de-w01-ham-shf (3x3 = 48x48, Class A)
# Arched cream-plaster bathhouse cabinet stacked with olive soaps, linen towels, and oil flasks.
# ---------------------------------------------------------------------------
def make_ham_shf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    cr = R["cream"]
    kn = R["kinari"]
    tl = R["teal"]
    yl = R["yellow"]
    pk = R["pink"]
    ms = R["moss"]
    wh = R["white"]
    cd = R["cedar"]

    c.shadow_under(6, 42, 43, 44, kn[0])

    # Arched cream-plaster cabinet body with visible 3/4 top cornice (x=6..41, y=4..43)
    c.poly([(6, 9), (41, 9), (38, 5), (9, 5)], cr[5])
    c.hline(9, 38, 5, cr[6])
    c.rect(6, 9, 41, 43, cr[3])
    c.rect(7, 9, 40, 42, cr[4])
    c.vline(7, 9, 42, cr[6])
    # Turquoise & gold mosaic spandrel trim along upper frieze (y=10..13)
    c.rect(9, 10, 38, 12, tl[3])
    for tx in range(10, 38, 4):
        c.px(tx, 11, yl[4])
        c.px(tx + 2, 11, wh[6])

    # Twin arched recessed niches across 3 shelf levels (y=14..22, 24..32, 34..41)
    for sy0, sy1 in ((14, 22), (24, 32), (34, 41)):
        c.rect(10, sy0, 37, sy1, kn[1])
        c.hline(10, 37, sy1, cd[4])

    # Top shelf: Scented rose, amber, and cyan hammam oil flasks (y=15..21)
    for fx, fcol, fhi in ((13, pk[3], pk[5]), (19, yl[3], yl[5]), (25, tl[3], tl[5]), (32, pk[2], pk[4])):
        c.ellipse(fx, 19.5, 2.2, 2.0, fcol)
        c.px(fx - 1, 19, fhi)
        c.vline(fx, 16, 18, yl[4])
        c.px(fx, 15, yl[5])

    # Middle shelf: Stacks of plush folded linen bath towels (y=25..31)
    for sx, stripe_c in ((11, tl[4]), (20, pk[4]), (29, yl[4])):
        c.rect(sx, 29, sx + 6, 31, cr[4])
        c.hline(sx, sx + 6, 30, stripe_c)
        c.rect(sx, 26, sx + 6, 28, wh[6])
        c.hline(sx, sx + 6, 27, stripe_c)

    # Bottom shelf: Pyramids of stamped green Aleppo olive-oil soap blocks + woven basket (y=35..40)
    for bx, by in ((12, 39), (16, 39), (20, 39), (14, 36), (18, 36)):
        c.rect(bx, by, bx + 2, by + 1, ms[3])
        c.px(bx, by, ms[5])
    # Woven palm bath basket on bottom-right
    c.rect(27, 36, 35, 40, cd[4])
    c.hline(27, 35, 36, cr[5])
    for wx in range(28, 35, 2):
        c.px(wx, 38, cd[2])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 5. de-w01-ham-bnc (3x2 = 48x32, Class B)
# Cool white-marble bath bench edged with geometric turquoise mosaic tile trim.
# ---------------------------------------------------------------------------
def make_ham_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    yl = R["yellow"]
    pk = R["pink"]
    cd = R["cedar"]

    c.shadow_under(5, 43, 27, 28, cw[0])

    # Three sculpted white-marble slab supports (y=20..27)
    for lx in (6, 22, 38):
        c.rect(lx, 20, lx + 3, 27, cw[2])
        c.vline(lx, 20, 27, wh[5])
        c.hline(lx - 1, lx + 4, 27, cw[3])

    # Small wooden bath clogs tucked beneath bench center-left
    c.rect(13, 25, 15, 26, cd[4])
    c.rect(17, 25, 19, 26, cd[4])
    c.px(14, 25, pk[4])
    c.px(18, 25, pk[4])

    # Marble bench top plane (x=4..43, y=9..18) + mosaic front edge apron (y=19..21)
    c.chamfer_rect(4, 9, 43, 21, 1, cw[3])
    c.rect(5, 9, 42, 17, wh[5])
    c.rect(7, 11, 40, 15, wh[6])
    c.hline(5, 42, 9, wh[6])
    # Geometric turquoise-and-gold mosaic tile trim around top perimeter & front apron
    for tx in range(6, 42, 2):
        col_m = tl[3] if (tx // 2) % 2 == 0 else tl[5]
        c.px(tx, 10, col_m)
        c.px(tx, 16, col_m)
        c.rect(tx, 19, tx + 1, 20, tl[3] if (tx // 2) % 2 == 0 else yl[4])

    # Draped folded rose-bordered bath towel over right end of bench (x=30..38, y=9..21)
    c.rect(30, 10, 37, 17, wh[6])
    c.hline(30, 37, 12, pk[4])
    c.hline(30, 37, 15, pk[4])
    c.rect(30, 18, 37, 21, wh[4])
    c.hline(30, 37, 20, pk[3])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 6. de-w01-ham-brz (2x2 = 32x32, Class B)
# Hammered brass hammam incense steamer releasing soft aromatic white vapor.
# ---------------------------------------------------------------------------
def make_ham_brz() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    yl = R["yellow"]
    orng = R["orange"]
    rd = R["red"]

    c.shadow_ellipse(16, 27.5, 10, 2.5, cw[0])

    # Octagonal turquoise-inlaid marble trivet base (x=6..25, y=22..27)
    c.chamfer_rect(6, 22, 25, 27, 3, cw[3])
    c.chamfer_rect(7, 22, 24, 25, 2, wh[5])
    for tx in range(9, 23, 3):
        c.px(tx, 24, tl[3])

    # Short brass claw feet & glowing ember slit (y=20..23)
    for fx in (10, 15, 21):
        c.rect(fx, 20, fx + 1, 23, yl[3])
    c.hline(14, 17, 21, rd[3])
    c.px(15, 21, orng[4])

    # Plump hammered brass & copper water-steamer urn belly (cx=15.5, cy=16.5)
    c.ellipse(15.5, 16.5, 6.8, 4.5, orng[3])
    c.ellipse(14.8, 16.0, 5.2, 3.6, yl[4])
    c.ellipse(13.8, 15.2, 2.6, 2.0, yl[5])
    # Turquoise enamel waist band
    c.hline(10, 21, 16, tl[3])
    c.px(12, 16, tl[5])
    c.px(15, 16, yl[5])
    # Twin curved brass side handles
    c.ellipse_ring(8, 16, 1.8, 2.0, yl[4])
    c.ellipse_ring(23, 16, 1.8, 2.0, yl[3])

    # Pierced onion-dome brass lid (cx=15.5, y=8..13)
    c.ellipse(15.5, 11.5, 4.5, 2.6, yl[3])
    c.ellipse(15.0, 11.0, 3.4, 2.0, yl[4])
    c.vline(15, 8, 9, yl[5])
    # Dark star-perforation holes on dome
    for hx, hy in ((13, 11), (16, 10), (18, 11), (15, 12)):
        c.px(hx, hy, orng[1])

    c.outline_silhouette(ink)

    # Soft aromatic white vapor plumes rising AFTER outline
    for vx, vy, vcol in ((14, 6, wh[5]), (15, 5, wh[6]), (17, 4, wh[5]), (15, 3, wh[6]), (13, 2, wh[4]), (18, 6, wh[4])):
        c.px(vx, vy, vcol)
    return c


# ---------------------------------------------------------------------------
# 7. de-w01-ham-scr (3x3 = 48x48, Class A)
# Pierced mashrabiya cedar lattice privacy screen inlaid with pale ivory stars.
# ---------------------------------------------------------------------------
def make_ham_scr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    wh = R["white"]
    tl = R["teal"]
    yl = R["yellow"]

    c.shadow_under(5, 43, 42, 44, wd[0])

    # Three hinged folding panels arranged in zig-zag 3/4 depth:
    # Panel 1 (left, forward: x=5..16, y=7..42)
    # Panel 2 (middle, recessed up: x=17..30, y=5..40)
    # Panel 3 (right, forward: x=31..42, y=7..42)
    panels = (
        (5, 16, 8, 41, cd[4], cd[5]),
        (17, 30, 6, 39, cd[3], cd[4]),
        (31, 42, 8, 41, cd[4], cd[5]),
    )
    for x0, x1, y0, y1, main_c, hi_c in panels:
        cx = (x0 + x1) // 2
        # Cusped Moorish arch crest + visible 2px 3/4 top edge
        c.ellipse(cx, y0 + 1, (x1 - x0) / 2.0, 3.2, hi_c)
        c.rect(x0, y0, x1, y1, wd[2])
        c.rect(x0 + 1, y0, x1 - 1, y1 - 1, main_c)
        c.hline(x0 + 1, x1 - 1, y0 - 1, cd[6])
        # Peg legs at bottom
        c.rect(x0, y1, x0 + 1, y1 + 2, wd[2])
        c.rect(x1 - 1, y1, x1, y1 + 2, wd[2])

        # Pierced mashrabiya lattice window (y0+4 .. y1-6)
        ly0, ly1 = y0 + 4, y1 - 6
        c.rect(x0 + 2, ly0, x1 - 2, ly1, wd[0])
        for ly in range(ly0, ly1 + 1):
            for lx in range(x0 + 2, x1 - 1):
                if (lx + ly) % 2 == 0:
                    c.px(lx, ly, main_c)
        # Inlaid pale ivory 8-pointed star medallions in upper & lower lattice
        for sy in (ly0 + 4, ly1 - 5):
            c.hline(cx - 1, cx + 1, sy, wh[6])
            c.vline(cx, sy - 1, sy + 1, cr[5])
            c.px(cx, sy, yl[4])

        # Lower carved solid dado panel
        c.frame(x0 + 2, y1 - 4, x1 - 2, y1 - 2, hi_c)

    # Brass hinge pins between panels
    for hy in (14, 33):
        c.px(16, hy, yl[4])
        c.px(30, hy, yl[4])

    # Turquoise silk bath towel/robe draped casually over right panel top-right (x=34..41, y=10..24)
    c.poly([(34, 9), (40, 9), (41, 23), (35, 24)], tl[3])
    c.vline(35, 10, 22, tl[5])
    c.hline(35, 41, 22, yl[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 8. de-w01-ham-urn (2x2 = 32x32, Class B)
# Twin polished copper bathhouse water ewers resting beside wooden bath clogs.
# ---------------------------------------------------------------------------
def make_ham_urn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    cw = R["coolwhite"]
    wh = R["white"]
    tl = R["teal"]
    ak = R["aka"]
    orng = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    cd = R["cedar"]

    c.shadow_under(3, 28, 27, 28, cw[0])

    # Pale marble wet-floor mat plinth (x=3..28, y=20..27)
    c.chamfer_rect(3, 20, 28, 27, 1, cw[2])
    c.rect(4, 20, 27, 25, cw[4])
    c.hline(4, 27, 20, wh[5])
    c.px(5, 22, tl[3])
    c.px(26, 22, tl[3])

    # Left taller hot-water copper ewer (cx=9, y=5..24)
    c.ellipse(9, 23.5, 3.5, 1.4, ak[2])
    c.ellipse(9, 18.0, 4.4, 5.0, ak[3])
    c.ellipse(8.2, 17.2, 3.0, 3.8, orng[4])
    c.px(7, 16, yl[5])
    # Red hot-water enamel band
    c.hline(6, 12, 18, rd[3])
    # Slender fluted neck, dome lid, curved handle & gooseneck spout
    c.rect(8, 9, 10, 14, ak[4])
    c.vline(8, 9, 13, orng[5])
    c.ellipse(9, 8, 2.0, 1.5, yl[4])
    c.px(9, 6, yl[5])
    c.line(5, 11, 5, 17, yl[3])
    c.px(6, 11, yl[4])
    c.line(12, 16, 14, 11, yl[4])

    # Center-right cool-water copper & turquoise ewer (cx=17, y=8..25)
    c.ellipse(17, 24.0, 3.0, 1.2, ak[2])
    c.ellipse(17, 19.5, 3.8, 4.2, ak[3])
    c.ellipse(16.3, 19.0, 2.5, 3.0, orng[4])
    c.hline(14, 20, 19, tl[3])
    c.px(15, 19, tl[5])
    c.rect(16, 12, 18, 16, yl[4])
    c.px(17, 10, yl[5])
    c.px(17, 11, yl[4])
    c.line(19, 17, 21, 13, yl[4])

    # Front-right pair of carved cedar & pearl-inlaid hammam bath clogs (x=21..27, y=20..25)
    for cx_s, cy_s in ((22, 22), (25, 23)):
        c.rect(cx_s, cy_s, cx_s + 2, cy_s + 2, cd[4])
        c.hline(cx_s, cx_s + 2, cy_s + 1, rd[3])
        c.px(cx_s + 1, cy_s, wh[6])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 9. de-w01-ham-lnt (1x3 = 16x48, Class A)
# Tall pierced-brass Moorish lantern stand glowing softly through star perforations.
# ---------------------------------------------------------------------------
def make_ham_lnt() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    ink = R["ink"][0]
    cw = R["coolwhite"]
    wh = R["white"]
    yl = R["yellow"]
    orng = R["orange"]
    tl = R["teal"]

    c.shadow_ellipse(8, 44.5, 5.5, 1.8, cw[0])

    # Octagonal white-marble & brass pedestal foot (x=3..12, y=37..44)
    c.chamfer_rect(3, 37, 12, 44, 2, cw[3])
    c.chamfer_rect(4, 37, 11, 41, 1, wh[5])
    c.hline(4, 11, 42, yl[3])

    # Slender turned brass column with turquoise enamel collars (x=6..9, y=21..37)
    c.rect(7, 21, 8, 37, yl[3])
    c.vline(7, 21, 37, yl[4])
    for ry in (24, 30, 35):
        c.hline(6, 9, ry, tl[3])
        c.px(6, ry, tl[5])

    # Tall hexagonal pierced-brass Moorish star-lantern housing (x=3..12, y=4..21)
    c.hline(5, 10, 20, yl[3])
    c.rect(4, 10, 11, 19, orng[3])
    c.frame(4, 10, 11, 19, yl[4])
    c.vline(7, 10, 19, yl[3])
    c.vline(8, 10, 19, orng[2])
    # Onion-dome brass cupola & finial (y=3..9)
    c.poly([(3, 10), (12, 10), (10, 6), (5, 6)], yl[3])
    c.poly([(4, 9), (8, 9), (7, 6), (5, 6)], yl[5])
    c.vline(7, 3, 5, yl[4])
    c.px(8, 4, yl[5])

    c.outline_silhouette(ink)

    # Warm golden & turquoise starlight glowing through perforations AFTER outline
    for lx, ly, lcol in ((5, 12, yl[5]), (6, 13, wh[6]), (9, 12, tl[5]), (10, 14, yl[5]), (5, 16, tl[5]), (6, 17, yl[5]), (9, 17, wh[6])):
        c.px(lx, ly, lcol)
    return c


# ---------------------------------------------------------------------------
# 10. de-w01-ham-mat (2x2 = 32x32, Class B, DECAL = True)
# Flat woven cream-and-teal fringed hammam floor mat.
# ---------------------------------------------------------------------------
def make_ham_mat() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][1]
    cr = R["cream"]
    kn = R["kinari"]
    tl = R["teal"]
    yl = R["yellow"]
    wh = R["white"]

    # Flat walkable woven cotton floor mat (x=5..26, y=6..25) - zero vertical elevation wall!
    c.rect(5, 6, 26, 25, cr[4])
    c.rect(6, 7, 25, 24, cr[5])
    # Subtle woven cotton warp/weft texture
    for y in range(7, 25):
        for x in range(6, 26):
            if (x + y) % 2 == 0:
                c.px(x, y, cr[6] if y < 18 else kn[4])

    # Woven turquoise & gold peshtemal end stripes (left & right bands)
    for sx in (7, 8, 23, 24):
        c.vline(sx, 7, 24, tl[3])
    c.vline(10, 7, 24, tl[4])
    c.vline(21, 7, 24, tl[4])
    c.vline(9, 7, 24, yl[4])
    c.vline(22, 7, 24, yl[4])

    # Top & bottom selvedge trim lines
    c.hline(6, 25, 7, cr[6])
    c.hline(6, 25, 24, cr[3])
    c.hline(11, 20, 9, tl[4])
    c.hline(11, 20, 22, tl[4])

    # Central woven geometric diamond motif (cx=15.5, cy=15.5)
    c.poly([(15.5, 11.5), (19.5, 15.5), (15.5, 19.5), (11.5, 15.5)], tl[3])
    c.poly([(15.5, 13.0), (18.0, 15.5), (15.5, 18.0), (13.0, 15.5)], yl[4])
    c.rect(15, 15, 16, 16, wh[6])

    c.outline_silhouette(ink)

    # Delicate knotted cotton fringe tufts on left & right ends AFTER outline (flat decal edge)
    for fy in range(7, 25, 2):
        c.hline(2, 4, fy, wh[5])
        c.px(2, fy, cr[4])
        c.hline(27, 29, fy, wh[5])
        c.px(29, fy, cr[4])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w01-ham-pol", 4, 3, "Class B", make_ham_pol),
    ("de-w01-ham-bsn", 2, 2, "Class B", make_ham_bsn),
    ("de-w01-ham-slb", 4, 3, "Class B", make_ham_slb),
    ("de-w01-ham-shf", 3, 3, "Class A", make_ham_shf),
    ("de-w01-ham-bnc", 3, 2, "Class B", make_ham_bnc),
    ("de-w01-ham-brz", 2, 2, "Class B", make_ham_brz),
    ("de-w01-ham-scr", 3, 3, "Class A", make_ham_scr),
    ("de-w01-ham-urn", 2, 2, "Class B", make_ham_urn),
    ("de-w01-ham-lnt", 1, 3, "Class A", make_ham_lnt),
    ("de-w01-ham-mat", 2, 2, "Class B (decal)", make_ham_mat),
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
        f"DE01 Grand Bazaar & Caravanserai - Batch {BATCH_NAME} Desert Hammam Bathhouse (4x QA | fable-city.json)",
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
