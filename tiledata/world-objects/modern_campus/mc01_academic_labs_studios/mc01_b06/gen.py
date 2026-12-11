#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC01 batch mc01_b06.

Slug: mc01_academic_labs_studios / Batch: mc01_b06
Title: 중앙 도서관 서가·열람책상·대출데스크·검색키오스크 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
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


# ---------------------------------------------------------------------------
# 1. mc-w01-lib-shf (4x3 = 64x48, Class C)
# Tall double-sided oak university library bookshelf packed with color-coded hardcover volumes and shelf labels.
# ---------------------------------------------------------------------------
def make_lib_shf() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cr = R["cream"]
    wh = R["white"]
    nv = R["navy"]
    bl = R["blue"]
    rd = R["red"]
    mp = R["maple"]
    tl = R["teal"]
    gr = R["green"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["steel"]
    sh = R["asphalt"][0]

    # 3/4 Double-sided oak top canopy slab (x=3..60, y=3..9 -> 7px top plane!)
    c.rect(3, 3, 60, 9, cd[3])
    c.hline(3, 60, 3, cd[5])
    c.vline(3, 3, 9, cd[4])
    # Rear-side book tops peeking behind central spine divider (proves double-sided stack!)
    rear_cols = [nv[3], rd[2], tl[2], yl[3], bl[3], mp[3], gr[2], og[3], cd[2]]
    for idx, rx in enumerate(range(7, 56, 3)):
        if rx in (21, 22, 40, 41):
            continue
        bcol = rear_cols[idx % len(rear_cols)]
        c.rect(rx, 4, rx + 1, 5, bcol)
        c.px(rx, 4, cr[5])  # page block top edge
    # Central double-sided divider ridge along y=6
    c.hline(4, 59, 6, wd[3])
    c.hline(4, 59, 7, cd[4])
    # Front-side top cornice plank & molded lip (y=8..10)
    c.hline(4, 59, 8, cd[3])
    c.hline(3, 60, 9, cd[5])
    c.hline(3, 60, 10, wd[2])

    # Main bookcase frame (x=4..59, y=11..44)
    c.rect(4, 11, 59, 44, wd[1])
    # Left & right thick oak end-gables (x=4..6, x=57..59)
    c.rect(4, 11, 6, 44, cd[3])
    c.vline(4, 11, 44, cd[5])
    c.vline(6, 11, 44, wd[3])
    c.rect(57, 11, 59, 44, cd[2])
    c.vline(57, 11, 44, cd[4])

    # Brass & white call-number range sign plaque on left end-gable (x=4..6, y=14..19)
    c.rect(4, 14, 6, 19, yl[3])
    c.rect(5, 15, 5, 18, wh[5])

    # Two interior oak vertical bay mullions -> 3 bays: (7..20), (23..39), (42..56)
    for mx in (21, 40):
        c.rect(mx, 11, mx + 1, 43, cd[3])
        c.vline(mx, 11, 43, cd[4])

    # 5 horizontal oak shelf ledges + recessed dark wood backs
    shelf_ys = [17, 23, 29, 35, 41]
    bays = [(7, 20), (23, 39), (42, 56)]
    book_palettes = [
        (nv[2], nv[4], yl[4]),
        (rd[2], rd[3], yl[5]),
        (tl[2], tl[4], wh[5]),
        (wd[3], fw[4], yl[4]),
        (bl[2], bl[4], wh[6]),
        (mp[2], mp[4], cr[5]),
        (gr[1], gr[3], yl[4]),
        (og[2], og[4], wh[5]),
        (st[2], st[4], wh[5]),
    ]

    for s_idx, sy in enumerate(shelf_ys):
        top_y = sy - 5
        for b_idx, (bx0, bx1) in enumerate(bays):
            # Dark oak back wall inside cubby + eave shadow under upper shelf
            c.rect(bx0, top_y, bx1, sy - 1, dw[1])
            c.hline(bx0, bx1, top_y, dw[0])

            # Pack color-coded hardcover volumes across bay
            x = bx0
            v_num = 0
            while x <= bx1 - 1:
                # Occasional small gap or tilted leaning book for realism
                if s_idx == 2 and b_idx == 1 and x >= bx1 - 4:
                    # Leaning book + steel bookend
                    c.line(x, top_y + 1, x + 2, sy - 1, rd[3])
                    c.line(x + 1, top_y + 1, x + 3, sy - 1, rd[2])
                    c.vline(bx1, top_y + 2, sy - 1, st[5])
                    break
                if s_idx == 4 and b_idx == 2 and x >= bx1 - 5:
                    # Horizontal stacked oversized atlases
                    c.rect(x, sy - 2, bx1, sy - 1, nv[3])
                    c.rect(x, sy - 4, bx1 - 1, sy - 3, mp[3])
                    c.hline(x + 1, bx1 - 2, sy - 3, cr[5])
                    break

                bw = 2 if ((x + s_idx + b_idx) % 3 != 0) else 3
                if x + bw - 1 > bx1:
                    bw = bx1 - x + 1
                bh_drop = (v_num * 3 + s_idx * 2 + b_idx) % 2
                by0 = top_y + bh_drop
                dark_c, lit_c, band_c = book_palettes[(v_num + s_idx * 3 + b_idx * 2) % len(book_palettes)]

                c.rect(x, by0, x + bw - 1, sy - 1, dark_c)
                c.vline(x, by0, sy - 1, lit_c)
                # Spine title band & white Dewey call-number heel tag
                if sy - 1 - by0 >= 3:
                    c.hline(x, x + bw - 1, by0 + 1, band_c)
                    c.px(x, sy - 1, wh[5])
                x += bw
                v_num += 1

            # Shelf plank + white shelf-range label holder centered on each bay shelf
            c.hline(bx0, bx1, sy, cd[4])
            mid_x = (bx0 + bx1) // 2
            c.hline(mid_x - 2, mid_x + 2, sy, st[3])
            c.hline(mid_x - 1, mid_x + 1, sy, wh[6])

    # Heavy oak plinth base & toe-kick (y=42..45)
    c.rect(4, 42, 59, 44, wd[2])
    c.hline(4, 59, 42, cd[4])
    c.rect(4, 44, 8, 45, wd[3])
    c.rect(29, 44, 34, 45, wd[3])
    c.rect(55, 44, 59, 45, wd[2])

    c.outline_silhouette(dw[0], 2, 2, 61, 46)
    c.shadow_under(5, 61, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 2. mc-w01-lib-dsk (4x2 = 64x32, Class B)
# Long solid-oak library reading table with twin emerald-shade banker lamps and stacked textbooks.
# ---------------------------------------------------------------------------
def make_lib_dsk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    gr = R["green"]
    yl = R["yellow"]
    cr = R["cream"]
    wh = R["white"]
    nv = R["navy"]
    bl = R["blue"]
    rd = R["red"]
    sh = R["asphalt"][0]

    # Recessed rear oak table legs (3/4 depth offset)
    for lx in (9, 30, 52):
        c.rect(lx, 20, lx + 2, 26, dw[1])
        c.vline(lx + 1, 20, 25, wd[2])

    # Lower oak stretcher rail between legs
    c.hline(8, 55, 25, wd[2])
    c.hline(8, 55, 26, dw[1])

    # Front oak apron with recessed modesty panels (y=18..20)
    c.rect(5, 18, 58, 20, wd[2])
    c.hline(5, 58, 18, dw[0])

    # 3 Sturdy front oak legs (left, center, right: y=18..29)
    for lx in (5, 30, 56):
        c.rect(lx, 18, lx + 2, 29, wd[2])
        c.vline(lx, 19, 28, cd[4])
        c.hline(lx, lx + 2, 28, yl[3])  # brass leg ferrule

    # Wide 3/4 Solid-Oak Reading Table Top Plane (x=3..60, y=6..17 -> 12px deep!)
    c.rect(3, 6, 60, 17, cd[3])
    c.rect(5, 7, 58, 15, cd[4])
    c.hline(3, 60, 6, cd[5])
    c.vline(3, 6, 16, cd[5])
    # Subtle wood grain & central brass wiring strip along y=11
    for gx in (10, 26, 44):
        c.hline(gx, gx + 6, 9, cd[3])
        c.hline(gx + 3, gx + 9, 14, cd[3])
    c.hline(7, 56, 11, wd[3])
    # Warm reading light pools on tabletop below the two banker lamps
    c.ellipse(20.0, 12.0, 5.5, 2.2, cd[5])
    c.ellipse(43.0, 12.0, 5.5, 2.2, cd[5])
    # Front beveled oak lip (y=16..17)
    c.hline(3, 60, 16, fw[4])
    c.hline(3, 60, 17, wd[3])

    # Study textbooks, open notebooks & stationery on 4 reading spots:
    # Front-left open two-page textbook (x=8..15, y=12..15)
    c.rect(8, 12, 15, 15, nv[2])
    c.rect(9, 12, 11, 14, wh[5])
    c.rect(12, 12, 14, 14, wh[6])
    c.px(10, 13, bl[3])
    c.px(13, 13, nv[3])

    # Center stacked hardcover textbooks (x=28..34, y=8..13)
    c.rect(28, 10, 34, 13, bl[2])
    c.hline(28, 33, 12, wh[5])
    c.rect(29, 8, 34, 10, rd[2])
    c.hline(29, 34, 8, rd[3])
    c.hline(29, 33, 10, cr[5])

    # Front-right yellow legal pad & pen + rear-right book (x=49..56)
    c.rect(49, 12, 54, 15, yl[4])
    c.hline(49, 54, 12, rd[3])  # red legal pad binding
    c.vline(56, 12, 14, nv[3])  # pen
    c.rect(50, 7, 55, 9, gr[2])
    c.hline(50, 54, 9, wh[5])

    # Twin Brass & Emerald-Glass Banker's Lamps (x=17..23 and x=40..46, y=3..11)
    for bx in (20, 43):
        # Brass stepped base & vertical stem
        c.hline(bx - 2, bx + 2, 11, yl[3])
        c.hline(bx - 1, bx + 1, 10, yl[4])
        c.vline(bx, 7, 9, yl[4])
        # Hooded cylindrical emerald glass shade (x=bx-3..bx+3, y=4..6)
        c.rect(bx - 3, 4, bx + 3, 6, gr[2])
        c.hline(bx - 2, bx + 2, 4, gr[4])
        c.hline(bx - 3, bx + 2, 5, gr[3])
        c.px(bx - 3, 6, yl[4])  # brass side bracket
        c.px(bx + 3, 6, yl[3])

    c.outline_silhouette(dw[0], 2, 2, 61, 30)
    c.shadow_under(6, 60, 29, 30, sh)

    # Luminous emerald banker shade glints & warm under-bulb glow AFTER outline
    for bx in (20, 43):
        c.hline(bx - 2, bx + 1, 4, gr[5])
        c.px(bx - 1, 4, wh[6])
        c.hline(bx - 2, bx + 2, 7, yl[5])
        c.px(bx, 7, wh[6])

    return c


# ---------------------------------------------------------------------------
# 3. mc-w01-lib-crq (2x2 = 32x32, Class B)
# Private wooden library study carrel booth with high side dividers, desk lamp, and open laptop.
# ---------------------------------------------------------------------------
def make_lib_crq() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    st = R["steel"]
    kr = R["kuro"]
    gl = R["glass"]
    nv = R["navy"]
    bl = R["blue"]
    rd = R["red"]
    tl = R["teal"]
    yl = R["yellow"]
    wh = R["white"]
    cr = R["cream"]
    sh = R["asphalt"][0]

    # High back hutch top plane (x=4..27, y=2..5)
    c.rect(4, 2, 27, 5, cd[4])
    c.hline(4, 27, 2, cd[5])
    c.hline(5, 26, 5, wd[3])

    # Left & right tall privacy wing dividers stepping forward in 3/4 depth (x=3..5, x=26..28)
    c.rect(4, 3, 6, 11, cd[4])
    c.rect(3, 10, 5, 28, cd[3])
    c.vline(3, 10, 28, cd[5])
    c.vline(5, 11, 28, wd[3])
    c.hline(3, 5, 10, cd[6])  # forward wing top bevel

    c.rect(25, 3, 27, 11, cd[3])
    c.rect(26, 10, 28, 28, cd[2])
    c.vline(26, 10, 28, cd[4])
    c.hline(26, 28, 10, cd[5])

    # Recessed upper reference book cubby shelf (x=6..25, y=6..11)
    c.rect(6, 6, 25, 11, dw[1])
    # Row of colorful textbooks on hutch shelf
    books = [
        (7, 8, rd[2], rd[3]),
        (9, 10, nv[2], nv[4]),
        (11, 13, tl[2], tl[4]),
        (14, 15, yl[3], yl[4]),
        (16, 17, bl[2], bl[4]),
    ]
    for bx0, bx1, dc, lc in books:
        c.rect(bx0, 6, bx1, 10, dc)
        c.vline(bx0, 6, 10, lc)
        c.px(bx0, 9, wh[5])
    # Small blue index box on right of shelf
    c.rect(20, 8, 24, 10, bl[3])
    c.hline(21, 23, 9, wh[5])
    # Oak shelf plank (y=11) + under-cabinet LED reading lamp housing (x=15..23, y=12)
    c.hline(6, 25, 11, cd[4])

    # 3/4 Study Desk Work Surface (x=6..25, y=12..19 -> 8px deep!)
    c.rect(6, 12, 25, 19, cd[3])
    c.rect(7, 13, 24, 18, cd[4])
    # Front desk apron (y=20..21)
    c.hline(6, 25, 20, fw[3])
    c.hline(6, 25, 21, wd[2])

    # Open Laptop on left-center of desk (x=8..16, y=12..18)
    # Screen lid standing angled
    c.rect(8, 12, 16, 16, kr[1])
    c.rect(9, 13, 15, 15, gl[4])
    # Keyboard base flat on desk
    c.rect(8, 17, 16, 18, st[4])
    c.hline(9, 15, 17, kr[2])

    # Open spiral notepad & gooseneck desk lamp on right (x=18..24)
    c.rect(18, 15, 23, 18, wh[5])
    c.hline(19, 22, 16, bl[3])
    c.px(24, 17, rd[3])  # pen
    # Gooseneck desk lamp curving over notepad
    c.px(23, 14, st[3])
    c.vline(24, 12, 13, st[5])
    c.hline(21, 23, 12, st[5])

    # Dark kneehole recess under desk (x=6..25, y=22..27) + tucked navy upholstered study chair (x=10..21, y=19..29)
    c.rect(6, 22, 25, 26, dw[0])
    # Chair seat peeking under desk + cushioned navy backrest in foreground!
    c.rect(10, 20, 21, 26, wd[2])
    c.hline(10, 21, 20, cd[4])  # wooden top rail of chair back
    c.rect(11, 21, 20, 25, nv[2])
    c.hline(11, 19, 21, nv[4])  # top-left lit navy cushion
    # Chair legs (y=26..29)
    c.rect(10, 26, 11, 29, wd[2])
    c.vline(10, 26, 28, cd[4])
    c.rect(20, 26, 21, 29, wd[1])
    c.hline(11, 20, 28, wd[1])

    c.outline_silhouette(dw[0], 2, 1, 29, 30)
    c.shadow_under(4, 29, 29, 30, sh)

    # Glowing laptop display & warm desk-lamp beam AFTER outline
    c.hline(9, 14, 13, gl[6])
    c.hline(10, 13, 14, wh[6])
    c.hline(21, 22, 13, yl[5])
    c.px(21, 13, wh[6])

    return c


# ---------------------------------------------------------------------------
# 4. mc-w01-lib-chk (4x2 = 64x32, Class B)
# Curved oak library circulation counter with computer terminal, barcode scanner, and returned book stacks.
# ---------------------------------------------------------------------------
def make_lib_chk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    gl = R["glass"]
    nv = R["navy"]
    bl = R["blue"]
    rd = R["red"]
    gr = R["green"]
    yl = R["yellow"]
    wh = R["white"]
    cr = R["cream"]
    sh = R["asphalt"][0]

    # Curved/chamfered oak front fascia body (x=4..59, y=15..28)
    c.chamfer_rect(4, 14, 59, 28, 3, cd[3])
    # Architectural vertical oak slat fluting across curved front face (y=17..26)
    for sx in range(6, 58, 3):
        c.vline(sx, 17, 26, cd[4] if sx < 38 else cd[3])
        c.vline(sx + 1, 17, 26, wd[3] if sx < 38 else wd[2])
    # Under-counter overhang shadow (y=16)
    c.hline(5, 58, 16, dw[0])
    # Brushed stainless toe-kick base strip along curved bottom (y=27..28)
    c.hline(6, 57, 27, st[4])
    c.hline(7, 56, 28, st[2])

    # Recessed navy circulation sign plaque on front center (x=23..40, y=19..24)
    c.rect(23, 19, 40, 24, nv[1])
    c.frame(23, 19, 40, 24, st[5])
    # Crisp pixel lettering hint "LOAN / INFO"
    for tx in (26, 28, 31, 33, 36, 38):
        c.hline(tx, tx + 1, 21, wh[6])
        c.px(tx, 22, gl[5])

    # Deep 3/4 Brushed-Slate & Oak Trim Countertop Plane (x=3..60, y=7..15 -> 9px deep!)
    c.chamfer_rect(3, 7, 60, 15, 3, cd[5])
    c.chamfer_rect(5, 8, 58, 14, 2, ib[2])
    c.hline(6, 57, 8, ib[4])
    # Front oak bullnose counter edge (y=15)
    c.hline(5, 58, 15, cd[4])

    # Props on 3/4 Countertop:
    # 1) Left: RFID desensitizer pad + neatly stacked returned books (x=8..19, y=6..13)
    c.rect(8, 10, 19, 13, st[3])
    c.frame(8, 10, 19, 13, st[5])
    # Stack of 3 colorful returned books
    c.rect(10, 9, 16, 11, nv[3])
    c.hline(10, 15, 11, wh[5])
    c.rect(10, 7, 16, 9, rd[2])
    c.hline(10, 16, 7, rd[3])
    c.hline(10, 15, 9, cr[5])
    c.rect(11, 5, 16, 7, gr[2])
    c.hline(11, 16, 5, gr[4])

    # 2) Center: Librarian flat-panel monitor (seen from customer 3/4 rear/side) + keyboard (x=25..36, y=3..13)
    c.rect(29, 10, 32, 13, st[4])  # monitor stand neck & foot
    c.hline(28, 33, 13, st[5])
    c.rect(25, 3, 36, 10, kr[2])
    c.rect(26, 4, 35, 9, kr[3])
    c.hline(25, 36, 3, st[5])      # silver top bezel edge
    c.hline(29, 32, 6, st[5])      # campus logo bar on monitor back

    # 3) Gooseneck Barcode Scanner next to monitor (x=39..43, y=6..13)
    c.hline(39, 42, 13, kr[2])     # scanner base
    c.vline(41, 8, 12, kr[3])      # gooseneck stalk
    c.rect(38, 7, 41, 8, kr[1])    # angled scanner head aiming down-left

    # 4) Right: Acrylic brochure holder & date-due stamp tray (x=47..55, y=6..13)
    c.rect(47, 9, 51, 13, gl[4])
    c.rect(48, 6, 50, 11, bl[4])
    c.hline(48, 50, 7, wh[6])
    c.rect(53, 11, 56, 13, cd[4])
    c.px(54, 10, rd[3])            # stamp handle

    c.outline_silhouette(dw[0], 2, 2, 61, 30)
    c.shadow_under(6, 59, 29, 30, sh)

    # Glowing red laser barcode scan beam & green status LED AFTER outline
    c.line(38, 9, 36, 12, rd[4])
    c.px(36, 12, rd[5])
    c.px(35, 9, gr[5])

    return c


# ---------------------------------------------------------------------------
# 5. mc-w01-lib-ksk (1x3 = 16x48, Class A)
# Standing library OPAC catalog search kiosk with glowing angled screen and slim steel pedestal.
# ---------------------------------------------------------------------------
def make_lib_ksk() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    st = R["steel"]
    kr = R["kuro"]
    nv = R["navy"]
    bl = R["blue"]
    gl = R["glass"]
    gr = R["green"]
    yl = R["yellow"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Heavy 3/4 weighted steel floor base plate (x=2..13, y=39..45 -> 7px deep!)
    c.chamfer_rect(2, 39, 13, 45, 2, st[3])
    c.chamfer_rect(3, 39, 12, 43, 1, st[5])
    c.hline(4, 11, 39, st[6])
    c.hline(3, 12, 45, st[1])

    # Slim vertical steel & navy pedestal column (x=4..11, y=21..41)
    c.rect(4, 21, 11, 41, nv[2])
    c.vline(4, 21, 41, st[5])
    c.vline(5, 21, 41, nv[3])
    c.vline(11, 21, 41, st[2])
    # Campus OPAC badge & RFID student-card tap pad on front of column (y=26..33)
    c.rect(6, 26, 9, 29, kr[1])
    c.px(7, 27, gl[5])
    c.hline(6, 9, 32, bl[4])
    c.hline(6, 8, 34, wh[5])

    # Small angled keyboard/trackball shelf lip below screen (x=2..13, y=19..21)
    c.rect(2, 19, 13, 21, st[4])
    c.hline(2, 13, 19, st[6])
    c.hline(4, 9, 20, kr[2])
    c.px(11, 20, bl[4])

    # Angled 3/4 Touchscreen Display Head (x=2..13, y=6..18)
    # Top 3px bevel of angled kiosk housing
    c.rect(2, 6, 13, 8, st[5])
    c.hline(3, 12, 6, wh[5])
    # Dark screen bezel (x=2..13, y=8..18)
    c.rect(2, 8, 13, 18, kr[1])
    c.frame(2, 8, 13, 18, kr[2])
    # Screen background
    c.rect(3, 9, 12, 17, bl[1])

    c.outline_silhouette(kr[0], 1, 5, 14, 46)
    c.shadow_under(3, 14, 45, 46, sh)

    # Bright glowing OPAC search interface drawn AFTER outline
    c.hline(3, 12, 9, bl[4])       # top header bar
    c.hline(4, 11, 11, wh[6])      # bright white search input box
    c.px(11, 11, yl[4])            # search magnifier button
    # Catalog result cards
    c.hline(4, 7, 13, gl[6])
    c.hline(9, 11, 13, gr[4])      # "AVAILABLE" badge
    c.hline(4, 8, 15, gl[5])
    c.hline(10, 11, 15, gr[4])
    c.px(7, 27, gr[5])             # glowing green RFID tap LED

    return c


# ---------------------------------------------------------------------------
# 6. mc-w01-lib-crt (2x2 = 32x32, Class B)
# Slanted two-tier steel library book truck loaded with colorful hardcover books for reshelving.
# ---------------------------------------------------------------------------
def make_lib_crt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["steel"]
    nv = R["navy"]
    bl = R["blue"]
    kr = R["kuro"]
    rd = R["red"]
    mp = R["maple"]
    tl = R["teal"]
    gr = R["green"]
    yl = R["yellow"]
    og = R["orange"]
    cd = R["cedar"]
    wh = R["white"]
    cr = R["cream"]
    sh = R["asphalt"][0]

    # Rear swivel casters (3/4 depth offset)
    for wx in (8, 23):
        c.rect(wx, 25, wx + 1, 27, kr[1])
        c.px(wx, 25, st[4])

    # Tubular steel end-frames & curved push handles (left x=4..6, right x=25..27, y=5..26)
    # Left end-panel (3/4 visible depth loop!)
    c.rect(4, 7, 6, 25, nv[2])
    c.vline(4, 6, 25, st[5])
    c.hline(4, 6, 5, st[6])
    c.vline(6, 6, 25, nv[3])

    # Right end-panel
    c.rect(25, 7, 27, 25, nv[1])
    c.vline(25, 6, 25, nv[3])
    c.hline(25, 27, 5, st[5])
    c.vline(27, 6, 25, st[3])

    # Lower slanted steel trough shelf (x=7..24, y=18..25)
    c.rect(7, 18, 24, 24, nv[1])
    # Books on lower shelf (left half packed, right side angled leaning book)
    low_books = [
        (7, 9, nv[3], wh[5]),
        (10, 11, rd[2], yl[4]),
        (12, 14, tl[3], wh[5]),
        (15, 16, cd[4], cr[5]),
        (17, 18, bl[3], wh[6]),
    ]
    for bx0, bx1, col, tag in low_books:
        c.rect(bx0, 18, bx1, 23, col)
        c.hline(bx0, bx1, 18, cr[5])  # 3/4 visible white page top of book!
        c.px(bx0, 22, tag)
    c.line(19, 19, 21, 23, mp[3])
    c.line(20, 19, 22, 23, rd[3])
    # Lower steel shelf front lip (y=24..25)
    c.hline(6, 25, 24, st[5])
    c.hline(6, 25, 25, nv[2])

    # Upper V-Slanted Steel Trough Shelf (x=7..24, y=8..16 -> clear 3/4 top book edges + spines!)
    c.rect(7, 8, 24, 15, nv[1])
    c.hline(7, 24, 8, st[4])  # rear backrest lip of upper V-trough
    up_books = [
        (7, 8, rd[3], yl[5]),
        (9, 10, bl[4], wh[6]),
        (11, 12, yl[4], nv[2]),
        (13, 15, gr[3], wh[5]),
        (16, 17, mp[3], cr[5]),
        (18, 19, nv[4], yl[4]),
        (20, 21, og[3], wh[6]),
        (22, 24, tl[3], wh[5]),
    ]
    for idx, (bx0, bx1, col, tag) in enumerate(up_books):
        top_y = 9 + (idx % 2)
        # 3/4 book top edge (cream pages) + front spine
        c.hline(bx0, bx1, top_y, cr[6])
        c.rect(bx0, top_y + 1, bx1, 14, col)
        c.px(bx0, 13, tag)

    # Upper steel front lip (y=15..16) + white cart ID sticker
    c.hline(6, 25, 15, st[6])
    c.hline(6, 25, 16, nv[3])
    c.hline(14, 17, 16, wh[5])

    # Front rubber caster wheels (x=5..6 and x=25..26, y=26..29)
    for wx in (5, 25):
        c.hline(wx, wx + 1, 26, st[5])
        c.rect(wx, 27, wx + 1, 29, kr[2])
        c.px(wx, 28, st[4])

    c.outline_silhouette(kr[0], 3, 4, 28, 30)
    c.shadow_under(5, 28, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 7. mc-w01-lib-drp (2x2 = 32x32, Class B)
# Sturdy navy-steel self-service book return drop box with hooded slot and book icon sign.
# ---------------------------------------------------------------------------
def make_lib_drp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    nv = R["navy"]
    bl = R["blue"]
    st = R["steel"]
    kr = R["kuro"]
    rd = R["red"]
    wh = R["white"]
    cr = R["cream"]
    yl = R["yellow"]
    sh = R["asphalt"][0]

    # Sloped weather-hooded 3/4 top cap (x=5..26, y=3..9 -> 7px visible top plane!)
    c.chamfer_rect(5, 3, 26, 9, 1, nv[3])
    c.rect(6, 4, 25, 8, nv[4])
    c.hline(6, 25, 3, bl[4])
    c.vline(5, 4, 9, bl[3])
    # Overhanging front hood brow (x=4..27, y=9..10)
    c.hline(4, 27, 9, bl[5])
    c.hline(4, 27, 10, nv[2])

    # Main heavy steel drop-box body (x=5..26, y=11..28)
    c.rect(5, 11, 26, 28, nv[2])
    c.vline(5, 11, 27, nv[4])
    c.vline(6, 11, 27, nv[3])
    c.vline(26, 11, 27, nv[1])

    # Recessed Brushed-Stainless Book Return Chute Throat (x=8..23, y=11..15)
    c.rect(7, 11, 24, 15, st[4])
    c.hline(7, 24, 11, nv[0])  # hood shadow
    c.rect(9, 12, 22, 14, kr[0])  # dark chute slot opening
    c.hline(8, 23, 15, st[6])     # polished stainless chute sill
    # Red hardcover book half-inserted into return chute!
    c.poly([(13, 14), (19, 14), (18, 12), (12, 12)], rd[3])
    c.hline(13, 18, 14, cr[6])

    # Lower locking collection door (x=7..24, y=17..26)
    c.frame(7, 17, 24, 26, nv[1])
    c.hline(8, 23, 17, nv[3])
    # Chrome T-handle lock on right
    c.vline(22, 20, 22, st[6])
    c.px(21, 21, st[5])

    # Crisp White & Blue "BOOK RETURN" Graphic Sign Plaque (x=9..19, y=18..25)
    c.rect(9, 18, 19, 25, wh[5])
    c.hline(9, 19, 18, bl[3])
    # Open book pixel icon (x=11..17, y=20..23)
    c.rect(11, 20, 13, 23, bl[3])
    c.rect(15, 20, 17, 23, bl[4])
    c.vline(14, 20, 23, nv[1])
    c.hline(12, 13, 21, wh[6])
    c.hline(15, 16, 21, wh[6])
    # Small downward return arrow above/beside
    c.px(14, 24, yl[4])

    # Bolted steel floor feet (y=28..29)
    c.rect(5, 28, 9, 29, st[3])
    c.rect(22, 28, 26, 29, st[2])

    c.outline_silhouette(nv[0], 3, 2, 28, 30)
    c.shadow_under(6, 28, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 8. mc-w01-lib-mag (3x3 = 48x48, Class B)
# Sloped oak periodical display rack showing colorful magazine and academic journal covers.
# ---------------------------------------------------------------------------
def make_lib_mag() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    nv = R["navy"]
    bl = R["blue"]
    rd = R["red"]
    tl = R["teal"]
    gr = R["green"]
    yl = R["yellow"]
    og = R["orange"]
    pk = R["pink"]
    wh = R["white"]
    cr = R["cream"]
    sh = R["asphalt"][0]

    # 3/4 Top Oak Crown Slab (x=4..43, y=3..8 -> 6px deep top plane!)
    c.rect(4, 3, 43, 8, cd[3])
    c.rect(5, 4, 42, 7, cd[4])
    c.hline(4, 43, 3, cd[5])
    c.vline(4, 3, 8, cd[5])
    c.hline(4, 43, 9, fw[4])
    c.hline(5, 42, 10, dw[1])

    # Main Oak Display Cabinet Body (x=4..43, y=10..44)
    c.rect(4, 10, 43, 44, wd[2])
    # Thick oak side cheeks stepping slightly wider downward for sloped profile
    c.rect(4, 10, 6, 44, cd[3])
    c.vline(4, 10, 44, cd[5])
    c.rect(41, 10, 43, 44, cd[2])
    c.vline(41, 10, 44, cd[4])

    # 3 Sloped Periodical Display Tiers, each holding 4 colorful front-facing journal covers!
    tiers = [
        (11, [(bl[3], wh[6], yl[4]), (rd[3], wh[5], cr[5]), (tl[3], wh[6], yl[5]), (nv[3], cr[5], og[4])]),
        (21, [(gr[2], wh[6], yl[4]), (og[3], wh[6], nv[2]), (bl[4], wh[5], rd[3]), (pk[3], wh[6], nv[3])]),
        (31, [(nv[2], yl[4], wh[5]), (tl[2], wh[6], rd[3]), (yl[4], nv[2], wh[6]), (rd[2], wh[6], bl[3])]),
    ]
    cov_xs = [8, 16, 25, 33]

    for ty, covers in tiers:
        # Sloped oak backing board
        c.rect(7, ty, 40, ty + 7, wd[1])
        c.hline(7, 40, ty, dw[0])

        for cx0, (bg, mast, art) in zip(cov_xs, covers):
            # Magazine cover (7px wide x 7px tall)
            c.rect(cx0, ty + 1, cx0 + 6, ty + 7, bg)
            # Crisp top masthead banner
            c.hline(cx0 + 1, cx0 + 5, ty + 2, mast)
            # Center cover illustration block
            c.rect(cx0 + 1, ty + 4, cx0 + 3, ty + 6, art)
            c.vline(cx0 + 5, ty + 4, ty + 6, wh[5])

        # Protruding oak front lip rail catching bottom of magazines (ty+8..ty+9)
        c.hline(6, 41, ty + 8, cd[5])
        c.hline(6, 41, ty + 9, wd[3])

    # Lower back-issue storage drawer apron & plinth feet (y=41..45)
    c.rect(7, 41, 40, 43, cd[3])
    c.vline(23, 41, 43, wd[2])
    c.hline(13, 16, 42, yl[4])
    c.hline(31, 34, 42, yl[4])
    c.rect(4, 44, 8, 45, wd[3])
    c.rect(39, 44, 43, 45, wd[2])

    c.outline_silhouette(dw[0], 3, 2, 44, 46)
    c.shadow_under(5, 45, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w01-lib-gt (3x2 = 48x32, Class B)
# Pair of sleek acrylic-and-steel RFID library security sensor gates flanking an entry aisle.
# ---------------------------------------------------------------------------
def make_lib_gt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["steel"]
    ib = R["ibushi"]
    kr = R["kuro"]
    gl = R["glass"]
    gr = R["green"]
    nv = R["navy"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Flush stainless floor threshold cable ramp spanning aisle between pedestals (x=14..33, y=26..28)
    c.rect(14, 26, 33, 28, st[2])
    c.hline(14, 33, 26, st[4])

    # Twin 3/4 RFID Gate Pedestals flanking walk-through aisle (left: x=5..14, right: x=33..42)
    for gx0 in (5, 33):
        gx1 = gx0 + 9
        # Weighted 3/4 brushed-steel floor base plinth (y=24..29)
        c.chamfer_rect(gx0 - 1, 24, gx1 + 1, 29, 1, st[3])
        c.hline(gx0, gx1, 24, st[5])
        c.hline(gx0, gx1, 29, kr[2])

        # Vertical brushed-aluminum front & rear frame posts (y=5..24)
        c.rect(gx0, 5, gx0 + 1, 24, st[5])
        c.vline(gx0, 5, 24, wh[5])
        c.rect(gx1 - 1, 5, gx1, 24, st[3])
        c.vline(gx1 - 1, 5, 24, st[4])

        # Top 3/4 rounded sensor cap housing (y=3..6)
        c.rect(gx0, 3, gx1, 6, st[4])
        c.hline(gx0, gx1, 3, st[6])
        c.hline(gx0 + 2, gx1 - 2, 5, kr[1])  # LED window slot

        # Clear cyan-tinted acrylic panel with internal silver RFID loop coil! (x=gx0+2..gx1-2, y=7..23)
        c.rect(gx0 + 2, 7, gx1 - 2, 23, gl[4])
        # Diagonal acrylic glass sheen
        c.line(gx0 + 2, 11, gx0 + 5, 8, gl[6])
        c.line(gx0 + 2, 19, gx0 + 6, 15, gl[5])
        # Internal RFID oval antenna coil loop
        c.frame(gx0 + 3, 9, gx1 - 3, 21, ib[6])
        # Navy university crest bar across middle of acrylic fin
        c.rect(gx0 + 2, 14, gx1 - 2, 16, nv[3])
        c.hline(gx0 + 3, gx1 - 3, 15, wh[5])

        c.outline_silhouette(kr[0], gx0 - 2, 2, gx1 + 2, 30)
        c.shadow_under(gx0, gx1 + 2, 29, 30, sh)

    # Outline threshold ramp too
    c.hline(15, 32, 25, kr[1])
    c.hline(15, 32, 29, sh)

    # Glowing emerald-green "PASS / READY" LEDs on top of both sensor gates AFTER outline
    for gx0 in (5, 33):
        c.hline(gx0 + 3, gx0 + 6, 5, gr[4])
        c.hline(gx0 + 4, gx0 + 5, 5, gr[5])
        c.px(gx0 + 4, 4, wh[6])

    return c


# ---------------------------------------------------------------------------
# 10. mc-w01-lib-cph (4x2 = 64x32, Class B, decal=True)
# Flat muted navy-and-cream woven library reading room floor runner rug with geometric border.
# ---------------------------------------------------------------------------
def make_lib_cph() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    nv = R["navy"]
    kw = R["kawara"]
    cr = R["cream"]
    kn = R["kinari"]

    # Flat short woven fringe tassels on left & right ends (NO drop shadow, NO vertical thickness!)
    for y in range(4, 28, 2):
        c.hline(1, 2, y, kn[2])
        c.px(1, y, cr[3])
        c.hline(61, 62, y, kn[1])
        c.px(62, y, kn[2])

    # Outer flat woven binding edge (x=3..60, y=3..28)
    c.rect(3, 3, 60, 28, nv[1])
    c.rect(4, 4, 59, 27, nv[2])

    # Muted cream & slate-blue Greek-key geometric border band (x=5..58, y=5..26)
    c.frame(5, 5, 58, 26, kn[2])
    c.frame(8, 8, 55, 23, kw[3])
    for x in range(6, 58):
        if x % 4 in (0, 1):
            c.px(x, 6, kn[2])
            c.px(x, 25, kn[2])
        else:
            c.px(x, 7, kn[2])
            c.px(x, 24, kn[2])
    for y in range(8, 24):
        if y % 4 in (0, 1):
            c.px(6, y, kn[2])
            c.px(57, y, kn[2])
        else:
            c.px(7, y, kn[2])
            c.px(56, y, kn[2])

    # Low-contrast woven navy inner reading-room runner field (x=9..54, y=9..22)
    c.rect(9, 9, 54, 22, nv[2])
    for y in range(9, 23):
        for x in range(9, 55):
            if (x + y) % 4 == 0:
                c.px(x, y, nv[3])
            elif (x - y) % 6 == 0:
                c.px(x, y, kw[2])

    # Three understated woven academic lozenge medallions along runner centerline (cy=15.5)
    for mx in (18, 31, 45):
        pts = [(mx, 12), (mx + 5, 15.5), (mx, 19), (mx - 5, 15.5)]
        c.poly(pts, kw[3])
        inner = [(mx, 13.5), (mx + 3, 15.5), (mx, 17.5), (mx - 3, 15.5)]
        c.poly(inner, nv[2])
        c.hline(mx - 1, mx + 1, 15, kn[2])
        c.hline(mx - 1, mx + 1, 16, kw[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w01-lib-shf", 4, 3, "Class C", make_lib_shf),
    ("mc-w01-lib-dsk", 4, 2, "Class B", make_lib_dsk),
    ("mc-w01-lib-crq", 2, 2, "Class B", make_lib_crq),
    ("mc-w01-lib-chk", 4, 2, "Class B", make_lib_chk),
    ("mc-w01-lib-ksk", 1, 3, "Class A", make_lib_ksk),
    ("mc-w01-lib-crt", 2, 2, "Class B", make_lib_crt),
    ("mc-w01-lib-drp", 2, 2, "Class B", make_lib_drp),
    ("mc-w01-lib-mag", 3, 3, "Class B", make_lib_mag),
    ("mc-w01-lib-gt", 3, 2, "Class B", make_lib_gt),
    ("mc-w01-lib-cph", 4, 2, "Class B (decal)", make_lib_cph),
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
    cell_w, cell_h = 368, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 21, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC01 Modern Campus - Batch mc01_b06 Central Library (4x QA | fable-city.json)",
        fill=(235, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 32, 44, 255),
            outline=(70, 76, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 248
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 60, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 82, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 82, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 112, 138, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 43, 58, 255), outline=(112, 120, 146, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 178, 200, 255))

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
            raise ValueError(f"{item_id}: objectgen_v2 verify failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("mc01_b06", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
