#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC02 batch mc02_b01.

Slug: mc02_dorm_cafeteria_gym_club / Batch: mc02_b01
Title: 학생 기숙사 2층 침대·공부책상·옷장·미니냉장고 (10)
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
# 1. mc-w02-drm-bnk (3x3 = 48x48, Class B)
# Sturdy birch-wood dorm bunk bed with side climbing ladder, navy plaid quilt on top, and mustard bedding below.
# ---------------------------------------------------------------------------
def make_drm_bnk() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cd = R["cedar"]
    wd = R["wood"]
    wh = R["white"]
    nv = R["navy"]
    bl = R["blue"]
    rd = R["red"]
    yl = R["yellow"]
    ch = R["cha"]
    st = R["steel"]
    sh = R["asphalt"][0]

    # Back-left and back-right posts + upper headboard slats (y=3..41)
    c.rect(5, 3, 7, 41, cd[2])
    c.vline(5, 3, 41, cd[4])
    c.rect(40, 3, 42, 41, cd[2])
    c.vline(40, 3, 41, cd[3])
    c.rect(7, 4, 40, 6, cd[3])
    c.hline(7, 40, 4, cd[5])

    # Lower Bunk recessed interior (y=24..38)
    # Dark interior wall shadow under upper bunk deck
    c.rect(6, 20, 41, 26, wd[1])
    # Lower bunk headboard slat on left
    c.rect(5, 23, 7, 36, cd[3])
    # Lower bunk mattress 3/4 top plane (x=6..41, y=25..34)
    c.rect(6, 25, 41, 34, wh[4])
    c.hline(6, 41, 25, wh[2])
    # Lower pillow on left (x=7..14, y=26..32)
    c.rect(7, 26, 13, 32, wh[5])
    c.rect(8, 27, 12, 30, wh[6])
    c.hline(7, 13, 32, wh[3])
    # Mustard comforter on lower bunk (x=15..41, y=25..34 + front overhang y=35..36)
    c.rect(15, 25, 41, 35, yl[3])
    c.rect(16, 26, 40, 33, yl[4])
    c.hline(15, 41, 25, yl[2])
    c.vline(15, 26, 34, yl[5])  # folded sheet cuff highlight
    c.vline(14, 26, 34, wh[6])
    # Quilted stitching lines on mustard bedding
    for qx in (21, 27, 33, 38):
        c.vline(qx, 26, 33, yl[2])
        c.vline(qx + 1, 26, 33, yl[5])
    c.hline(16, 40, 30, ch[5])
    c.hline(15, 41, 35, yl[1])

    # Lower bunk birch bed rail & two under-bed storage drawers (y=36..43)
    c.rect(6, 36, 41, 38, cd[4])
    c.hline(6, 41, 36, cd[5])
    c.hline(6, 41, 38, cd[2])
    c.rect(7, 39, 40, 43, cd[2])
    for dx0, dx1 in ((8, 22), (24, 38)):
        c.rect(dx0, 39, dx1, 42, cd[3])
        c.hline(dx0, dx1, 39, cd[5])
        mx = (dx0 + dx1) // 2
        c.hline(mx - 2, mx + 2, 41, st[4])

    # Upper Bunk 3/4 Mattress Top Plane (x=6..41, y=6..16)
    c.rect(6, 6, 41, 16, wh[5])
    c.hline(6, 41, 6, wh[6])
    # Plump white pillow on upper left (x=7..14, y=7..13)
    c.rect(7, 7, 13, 13, wh[6])
    c.hline(7, 13, 13, wh[3])
    c.vline(13, 7, 13, wh[4])
    # Folded white sheet cuff at x=14..15
    c.rect(14, 7, 15, 16, wh[6])
    # Navy tartan plaid quilt across upper bunk (x=16..41, y=6..16)
    c.rect(16, 6, 41, 17, nv[2])
    c.rect(17, 7, 40, 15, nv[3])
    # Tartan plaid grid lines (blue, crimson, cream accents)
    for px_l in (20, 26, 32, 38):
        c.vline(px_l, 6, 16, bl[4])
        c.vline(px_l + 2, 6, 16, rd[2])
    for py_l in (9, 13):
        c.hline(16, 41, py_l, bl[4])
        c.hline(16, 41, py_l + 1, nv[1])
    for px_l in (20, 26, 32, 38):
        c.px(px_l, 9, wh[5])
        c.px(px_l, 13, wh[5])

    # Upper Bunk birch side frame + safety guardrail (y=13..19)
    c.rect(6, 17, 41, 19, cd[4])
    c.hline(6, 41, 17, cd[5])
    c.hline(6, 41, 19, cd[1])
    # Safety guardrail along front-left (x=7..32, y=13..16) leaving opening on right for ladder
    c.hline(7, 32, 13, cd[5])
    c.hline(7, 32, 14, cd[3])
    for sx in (10, 16, 22, 28, 32):
        c.vline(sx, 14, 17, cd[4])

    # Sturdy front-left & front-right birch corner posts (y=6..44)
    for fx in (3, 41):
        c.rect(fx, 6, fx + 2, 44, cd[3])
        c.vline(fx, 6, 44, cd[5])
        c.vline(fx + 2, 6, 44, cd[2])
        c.hline(fx, fx + 2, 5, cd[6])  # post cap

    # Front-right attached birch climbing ladder (x=33..39, y=14..44)
    c.rect(33, 14, 34, 44, cd[4])
    c.vline(33, 14, 44, cd[6])
    c.rect(38, 14, 39, 44, cd[3])
    c.vline(38, 14, 44, cd[5])
    for ry in (18, 24, 30, 36, 41):
        c.hline(34, 38, ry, cd[5])
        c.hline(34, 38, ry + 1, cd[2])

    c.outline_silhouette(wd[0], 1, 1, 46, 46)
    c.shadow_under(5, 44, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 2. mc-w02-drm-dsk (3x2 = 48x32, Class B)
# Compact dorm study desk with upper hutch shelf, glowing warm lamp, open laptop, and coffee mug.
# ---------------------------------------------------------------------------
def make_drm_dsk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    st = R["steel"]
    wh = R["white"]
    gl = R["glass"]
    ku = R["kuro"]
    bl = R["blue"]
    rd = R["red"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]
    sh = R["asphalt"][0]

    # Upper Hutch Shelf (x=5..42, y=2..12)
    # 3/4 Top plane of hutch (y=2..4)
    c.rect(5, 2, 42, 4, cd[5])
    c.hline(5, 42, 2, cd[6])
    c.hline(5, 42, 5, cd[3])
    # Hutch back panel & side uprights (y=6..12)
    c.rect(5, 6, 42, 12, cd[2])
    c.vline(5, 5, 12, cd[4])
    c.vline(42, 5, 12, cd[3])
    c.vline(24, 6, 11, cd[4])
    # Cork memo strip on right bay (x=26..35, y=7..10) with sticky notes
    c.rect(26, 7, 35, 10, wd[4])
    c.rect(27, 8, 28, 9, yl[4])
    c.rect(30, 7, 31, 9, tl[4])
    c.rect(33, 8, 34, 9, rd[4])
    # Row of colorful textbooks in left hutch cubby (x=7..22, y=6..11)
    books = [
        (7, 8, bl[3], bl[5]),
        (9, 10, rd[2], rd[4]),
        (11, 12, tl[2], tl[4]),
        (13, 14, yl[3], yl[5]),
        (15, 17, wh[4], wh[6]),
        (18, 19, bl[2], bl[4]),
    ]
    for bx0, bx1, bcol, bhi in books:
        c.rect(bx0, 6, bx1, 11, bcol)
        c.hline(bx0, bx1, 6, bhi)
        c.hline(bx0, bx1, 9, wh[5])

    # Main 3/4 Desktop Plane (x=3..44, y=12..18 -> 7px deep top surface)
    c.rect(3, 12, 44, 18, cd[4])
    c.rect(4, 13, 43, 17, cd[5])
    c.hline(3, 44, 12, cd[6])
    c.vline(3, 12, 18, cd[5])
    # Front beveled lip of desktop (y=19)
    c.hline(3, 44, 19, cd[3])
    c.hline(3, 44, 20, wd[2])

    # Lower Desk Frame: Left kneehole + steel leg (x=4..28, y=21..29), Right 3-drawer cabinet (x=29..43, y=21..29)
    # Recessed dark modesty panel under kneehole
    c.rect(7, 21, 28, 26, wd[1])
    # Left steel A-leg frame
    c.rect(4, 21, 6, 29, st[3])
    c.vline(4, 21, 29, st[5])
    # Small under-desk chair footrest bar
    c.hline(6, 28, 27, st[2])
    # Right birch 3-drawer pedestal
    c.rect(29, 21, 43, 29, cd[3])
    c.vline(29, 21, 29, cd[4])
    for dy in (21, 24, 27):
        c.rect(30, dy, 42, dy + 1, cd[4])
        c.hline(30, 42, dy + 2, cd[2])
        c.hline(35, 37, dy + 1, st[5])

    # Props on Desktop:
    # 1) Open spiral notebook & pen on left (x=7..14, y=14..17)
    c.rect(7, 14, 13, 17, wh[6])
    c.vline(10, 14, 17, st[3])
    c.hline(8, 9, 15, st[4])
    c.hline(11, 12, 16, st[4])
    c.line(14, 15, 15, 17, bl[3])

    # 2) Open Laptop in center (x=17..28, y=9..17)
    # Tilted dark-bezel screen (y=9..14)
    c.rect(18, 9, 27, 14, ku[1])
    c.rect(19, 10, 26, 13, gl[4])
    # Keyboard base on 3/4 desk plane (y=15..17)
    c.rect(17, 15, 28, 17, st[5])
    c.rect(18, 15, 27, 16, ku[3])
    c.rect(21, 17, 24, 17, st[4])  # trackpad

    # 3) Orange ceramic coffee mug (x=31..34, y=14..17)
    c.rect(31, 14, 33, 17, og[3])
    c.vline(31, 14, 17, og[4])
    c.hline(31, 33, 14, wh[5])
    c.px(32, 14, wd[2])  # coffee inside
    c.px(34, 15, og[4])  # mug handle
    c.px(34, 16, og[3])

    # 4) Articulated study lamp on right (x=37..42, y=6..16)
    c.ellipse(40, 16, 2.2, 1.2, ku[3])
    c.line(41, 15, 42, 10, ku[4])
    c.line(42, 10, 38, 7, ku[5])
    c.poly([(36, 8), (39, 6), (40, 9), (37, 10)], tl[3])

    c.outline_silhouette(wd[0], 1, 1, 46, 30)
    c.shadow_under(5, 44, 29, 30, sh)

    # Glowing laptop screen pixels & warm desk lamp pool drawn AFTER outline
    c.hline(20, 24, 11, gl[6])
    c.hline(20, 25, 12, wh[6])
    c.px(37, 9, wh[6])
    c.px(38, 9, yl[5])
    c.hline(35, 38, 13, yl[5])
    c.hline(36, 39, 14, yl[4])
    return c


# ---------------------------------------------------------------------------
# 3. mc-w02-drm-wdr (2x3 = 32x48, Class B)
# Light-oak double-door student dormitory wardrobe with full-length mirror panel and bottom drawers.
# ---------------------------------------------------------------------------
def make_drm_wdr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cd = R["cedar"]
    wd = R["wood"]
    fw = R["floorwood"]
    gl = R["glass"]
    st = R["steel"]
    wh = R["white"]
    bl = R["blue"]
    yl = R["yellow"]
    sh = R["asphalt"][0]

    # 3/4 Light-oak Top Surface (x=4..27, y=5..10 -> 6px horizontal top slab)
    c.rect(4, 5, 27, 10, cd[4])
    c.rect(5, 6, 26, 9, cd[5])
    c.hline(4, 27, 5, cd[6])
    c.vline(4, 5, 10, cd[5])
    # Front cornice overhang (y=11) + shadow line (y=12)
    c.hline(3, 28, 11, cd[5])
    c.hline(4, 27, 12, wd[2])

    # Dorm plastic storage tote & folded blanket resting on top of wardrobe (x=7..19, y=2..8)
    c.rect(7, 4, 17, 8, bl[3])
    c.rect(7, 3, 17, 5, bl[4])
    c.hline(6, 18, 3, wh[5])  # snap-on white lid
    c.hline(6, 18, 2, wh[6])

    # Main Wardrobe Body (x=4..27, y=13..44)
    c.rect(4, 13, 27, 44, cd[3])
    c.vline(4, 13, 44, cd[5])
    c.vline(27, 13, 44, cd[2])

    # Left Door (x=6..15, y=13..34) - light-oak grain + student ID lanyard/memo
    c.rect(6, 13, 15, 34, cd[4])
    c.frame(6, 13, 15, 34, cd[2])
    c.vline(7, 14, 33, cd[5])
    for gy in (18, 24, 30):
        c.vline(10, gy, gy + 2, fw[4])
        c.vline(12, gy - 2, gy, cd[3])
    # Small yellow sticky note on left door
    c.rect(9, 17, 11, 19, yl[4])
    c.hline(9, 11, 17, yl[5])

    # Right Door (x=16..25, y=13..34) - Full-Length Beveled Mirror Panel
    c.rect(16, 13, 25, 34, cd[4])
    c.frame(16, 13, 25, 34, cd[2])
    # Full-length glass mirror inset (x=18..23, y=15..32)
    c.rect(18, 15, 23, 32, gl[3])
    c.vline(18, 15, 32, gl[2])
    c.hline(18, 23, 15, gl[2])
    # Diagonal crisp mirror sheen bands
    c.line(18, 21, 23, 16, gl[5])
    c.line(18, 22, 23, 17, gl[6])
    c.line(18, 29, 23, 24, gl[5])
    c.px(20, 19, wh[6])
    c.px(21, 18, wh[6])

    # Vertical silver door handles (x=14, x=17, y=23..26)
    c.vline(14, 23, 26, st[5])
    c.px(14, 23, wh[6])
    c.vline(17, 23, 26, st[5])
    c.px(17, 23, wh[6])

    # Two Bottom Drawers (y=35..42)
    c.hline(5, 26, 35, wd[2])
    for dy0, dy1 in ((36, 38), (40, 42)):
        c.rect(6, dy0, 25, dy1, cd[4])
        c.hline(6, 25, dy0, cd[5])
        c.hline(13, 18, dy0 + 1, st[5])
    c.hline(5, 26, 39, wd[2])

    # Plinth base & corner feet (y=43..45)
    c.rect(4, 43, 27, 44, cd[2])
    c.rect(4, 45, 7, 45, cd[3])
    c.rect(24, 45, 27, 45, cd[2])

    c.outline_silhouette(wd[0], 2, 1, 29, 46)
    c.shadow_under(5, 29, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 4. mc-w02-drm-frg (1x2 = 16x32, Class A)
# Compact white dorm mini-fridge decorated with colorful club stickers and topped with a kettle.
# ---------------------------------------------------------------------------
def make_drm_frg() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    ku = R["kuro"]
    tl = R["teal"]
    pk = R["pink"]
    yl = R["yellow"]
    bl = R["blue"]
    gl = R["glass"]
    sh = R["asphalt"][0]

    # 3/4 Top Plane of Mini-Fridge (x=2..13, y=10..15 -> 6px top slab)
    c.rect(2, 10, 13, 15, cw[4])
    c.rect(3, 11, 12, 14, wh[6])
    c.hline(2, 13, 10, wh[6])
    c.vline(2, 10, 15, wh[6])

    # Front Door Elevation (x=2..13, y=16..28)
    c.rect(2, 16, 13, 28, cw[3])
    c.rect(3, 17, 11, 27, wh[5])
    c.vline(2, 16, 28, wh[6])  # sunlit left bevel
    c.vline(13, 16, 28, cw[1])  # shaded right bevel
    # Recessed top handle pocket on door lip (y=16)
    c.hline(2, 13, 16, cw[2])
    c.hline(5, 10, 16, cw[0])
    c.hline(3, 12, 17, wh[6])

    # Colorful dorm club stickers & magnets on front door
    # Pink music/club sticker
    c.rect(4, 19, 6, 20, pk[4])
    c.px(4, 19, pk[5])
    # Yellow star magnet
    c.rect(9, 18, 10, 19, yl[4])
    c.px(9, 18, yl[5])
    # Blue campus pennant magnet
    c.poly([(8, 22), (11, 23), (8, 24)], bl[4])
    # Teal sticker bottom-left
    c.rect(4, 24, 6, 25, tl[4])

    # Dark rubber leveling feet (y=29)
    c.rect(3, 29, 4, 29, ku[2])
    c.rect(11, 29, 12, 29, ku[2])

    # Cordless Electric Kettle sitting on 3/4 top surface (x=5..11, y=3..13)
    # Dark power base disc
    c.ellipse(8.0, 12.5, 3.0, 1.2, ku[2])
    # Mint/teal & white pitcher body
    c.rect(6, 6, 10, 12, tl[4])
    c.vline(6, 6, 11, tl[5])
    c.vline(7, 6, 11, wh[6])
    # Water gauge window
    c.vline(8, 8, 11, gl[5])
    # Spout on left (x=5, y=6..7) & arched handle on right (x=11, y=7..10)
    c.px(5, 6, tl[5])
    c.px(5, 7, tl[4])
    c.vline(11, 7, 10, ku[3])
    c.px(10, 7, ku[3])
    c.px(10, 10, ku[2])
    # Hinged lid & knob (y=4..5)
    c.hline(6, 10, 5, wh[5])
    c.hline(7, 9, 4, ku[3])

    c.outline_silhouette(cw[0], 1, 2, 14, 30)
    c.shadow_under(3, 14, 29, 30, sh)
    # Tiny glowing red boil indicator LED on kettle base drawn AFTER outline
    c.px(9, 11, R["red"][4])
    return c


# ---------------------------------------------------------------------------
# 5. mc-w02-drm-lau (1x2 = 16x32, Class A)
# Woven dorm laundry hamper overflowing with folded sweatshirts and towels.
# ---------------------------------------------------------------------------
def make_drm_lau() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    sw = R["straw"]
    cd = R["cedar"]
    cr = R["cream"]
    nv = R["navy"]
    bl = R["blue"]
    rd = R["red"]
    wh = R["white"]
    tl = R["teal"]
    sh = R["asphalt"][0]

    # Tapered cylindrical/oval woven hamper body (x=2..13, y=11..29)
    c.poly([(2, 11), (13, 11), (12, 28), (3, 28)], sw[3])
    c.ellipse(7.5, 28.0, 4.6, 1.8, sw[2])
    # Checkerboard rattan/mesh weave with 3/4 cylindrical lighting (bright left, shaded right)
    for y in range(12, 28):
        x_left = 2 if y < 22 else 3
        x_right = 13 if y < 22 else 12
        for x in range(x_left, x_right + 1):
            base_idx = 4 if x <= 5 else (3 if x <= 9 else 2)
            if (x + y) % 2 == 0:
                col = sw[min(5, base_idx + 1)]
            else:
                col = sw[max(1, base_idx - 1)]
            c.px(x, y, col)

    # Woven rim collar & side loop handles (y=10..15)
    c.ellipse(7.5, 11.0, 5.8, 2.2, cd[4])
    c.hline(3, 12, 12, cd[3])
    c.vline(1, 14, 16, cd[4])
    c.vline(14, 14, 16, cd[2])

    # Overflowing pile of colorful sweatshirts & towels (y=4..14)
    # Sky-blue towel base layer
    c.ellipse(8.0, 9.5, 4.8, 2.5, bl[4])
    c.hline(5, 11, 9, bl[5])
    # Crisp folded white bath towel on right
    c.rect(7, 6, 12, 9, wh[5])
    c.hline(7, 11, 6, wh[6])
    # Coral-red sweatshirt heaped on top-center
    c.ellipse(7.0, 6.2, 3.6, 2.2, rd[3])
    c.hline(5, 8, 5, rd[4])
    c.px(6, 4, rd[5])
    # Navy hoodie sleeve draping casually over front-left rim (x=3..6, y=8..15)
    c.poly([(3, 9), (6, 8), (6, 14), (4, 15), (3, 13)], nv[3])
    c.vline(3, 10, 13, nv[4])
    c.hline(3, 4, 14, cr[5])  # ribbed cuff stripe
    # Mint sock peeking on right
    c.rect(10, 9, 12, 11, tl[4])
    c.px(11, 9, tl[5])

    c.outline_silhouette(sw[0], 0, 2, 15, 30)
    c.shadow_ellipse(8.0, 29.2, 5.2, 1.6, sh)
    return c


# ---------------------------------------------------------------------------
# 6. mc-w02-drm-sof (3x2 = 48x32, Class B)
# Cozy mustard-and-navy two-seater fabric dorm lounge sofa with two throw pillows.
# ---------------------------------------------------------------------------
def make_drm_sof() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    nv = R["navy"]
    bl = R["blue"]
    yl = R["yellow"]
    ch = R["cha"]
    cd = R["cedar"]
    cr = R["cream"]
    rd = R["red"]
    tl = R["teal"]
    sh = R["asphalt"][0]

    # Tapered birch wood legs (4 front/back visible)
    for lx in (6, 40):
        c.rect(lx, 25, lx + 2, 29, cd[3])
        c.vline(lx, 25, 29, cd[5])
    c.rect(10, 24, 11, 27, cd[1])
    c.rect(36, 24, 37, 27, cd[1])

    # Navy Fabric Backrest Frame + Twin Plump Back Cushions (x=5..42, y=4..16)
    c.rect(5, 5, 42, 16, nv[1])
    for bx0, bx1 in ((6, 23), (24, 41)):
        # 3/4 Top thickness plane of backrest cushion (y=4..6)
        c.rect(bx0, 4, bx1, 6, nv[4])
        c.hline(bx0 + 1, bx1 - 1, 4, nv[5])
        # Front cushion face (y=7..15)
        c.rect(bx0, 7, bx1, 15, nv[2])
        c.rect(bx0 + 1, 7, bx1 - 1, 13, nv[3])
        # Subtle button tuft in center of each cushion
        mx = (bx0 + bx1) // 2
        c.px(mx, 10, nv[1])
        c.px(mx, 9, nv[4])

    # Mustard Two-Cushion 3/4 Seat Plane (x=8..39, y=15..21) + Front Thickness (y=22..24)
    for sx0, sx1 in ((8, 23), (24, 39)):
        c.rect(sx0, 15, sx1, 21, yl[3])
        c.rect(sx0 + 1, 16, sx1 - 1, 20, yl[4])
        c.hline(sx0, sx1, 15, yl[2])  # crease shadow at backrest
        c.hline(sx0 + 1, sx1 - 1, 21, yl[5])  # front cushion piping highlight
        # Front seat cushion thickness (y=22..24)
        c.rect(sx0, 22, sx1, 24, yl[2])
        c.hline(sx0, sx1, 24, ch[4])
    # Navy lower base rail under mustard cushions (y=25..26)
    c.rect(5, 25, 42, 26, nv[1])
    c.hline(5, 42, 25, nv[2])

    # Boxy Navy Padded Armrests on Left (x=3..8) and Right (x=39..44) with clear 3/4 top planes
    for ax0, ax1, is_left in ((3, 8, True), (39, 44, False)):
        # 3/4 Armrest top plane (y=11..15)
        c.rect(ax0, 11, ax1, 15, nv[4] if is_left else nv[3])
        c.hline(ax0 + 1, ax1 - 1, 11, nv[5] if is_left else nv[4])
        # Front elevation of armrest (y=16..25)
        c.rect(ax0, 16, ax1, 25, nv[2])
        c.vline(ax0, 12, 25, nv[4] if is_left else nv[2])
        c.vline(ax1, 12, 25, nv[1])
        c.hline(ax0 + 1, ax1 - 1, 16, bl[4])

    # Two Cozy Throw Pillows nestled in corners
    # Left pillow: cream & crimson stripes (x=9..15, y=11..17)
    c.poly([(10, 11), (15, 12), (14, 17), (8, 16)], cr[5])
    c.line(10, 12, 14, 13, rd[3])
    c.line(9, 14, 14, 15, rd[3])
    c.px(11, 11, cr[6])

    # Right pillow: teal & sky-blue geometric cushion (x=32..38, y=11..17)
    c.poly([(32, 12), (37, 11), (39, 16), (33, 17)], tl[3])
    c.poly([(33, 12), (37, 12), (37, 15), (34, 15)], tl[4])
    c.px(35, 13, cr[6])
    c.px(36, 14, tl[5])

    c.outline_silhouette(nv[0], 1, 2, 46, 30)
    c.shadow_under(5, 44, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 7. mc-w02-drm-bks (2x3 = 32x48, Class B)
# Three-tier birch student bookcase crammed with textbooks, manga volumes, and small collectibles.
# ---------------------------------------------------------------------------
def make_drm_bks() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cd = R["cedar"]
    wd = R["wood"]
    fl = R["foliage"]
    br = R["brick"]
    bl = R["blue"]
    nv = R["navy"]
    rd = R["red"]
    yl = R["yellow"]
    tl = R["teal"]
    pk = R["pink"]
    wh = R["white"]
    gr = R["green"]
    sh = R["asphalt"][0]

    # 3/4 Top Shelf Plane of Bookcase (x=4..27, y=6..10 -> 5px deep top plane)
    c.rect(4, 6, 27, 10, cd[5])
    c.hline(4, 27, 6, cd[6])
    c.vline(4, 6, 10, cd[6])
    c.hline(4, 27, 11, cd[3])

    # Collectibles on Top Plane (y=1..9):
    # Left: Terracotta mini pot + lush green succulent (x=6..10, y=2..8)
    c.rect(7, 6, 9, 8, br[4])
    c.hline(6, 10, 6, br[5])
    c.px(8, 3, fl[5])
    c.hline(7, 9, 4, fl[4])
    c.hline(6, 10, 5, fl[3])
    c.px(7, 4, fl[6])
    # Center: Small golden club trophy (x=14..16, y=4..8)
    c.hline(14, 16, 8, wd[3])
    c.px(15, 7, yl[4])
    c.rect(14, 5, 16, 6, yl[4])
    c.px(14, 5, yl[5])
    # Right: Articulated blue-and-white mecha collectible figure (x=20..24, y=2..8)
    c.vline(21, 6, 8, wh[5])
    c.vline(23, 6, 8, wh[4])
    c.rect(21, 4, 23, 5, bl[4])
    c.px(22, 4, yl[5])  # chest crest
    c.px(22, 3, wh[6])  # mecha head
    c.px(20, 5, bl[3])
    c.px(24, 5, rd[3])

    # Bookcase Outer Frame & 3 Recessed Shelves (x=4..27, y=12..45)
    c.rect(4, 12, 27, 45, cd[3])
    c.vline(4, 12, 45, cd[5])
    c.vline(5, 12, 44, cd[4])
    c.vline(26, 12, 44, cd[3])
    c.vline(27, 12, 45, cd[2])

    # Three deep dark-backed shelf cavities:
    for sy0, sy1 in ((12, 20), (22, 30), (32, 41)):
        c.rect(6, sy0, 25, sy1, wd[1])
        c.hline(6, 25, sy0, wd[0])  # under-shelf eave shadow
        # Shelf board below cavity
        c.hline(6, 25, sy1 + 1, cd[5])
        if sy1 < 41:
            c.hline(6, 25, sy1 + 2, cd[3])

    # Tier 1 (y=13..20): Matching pastel manga sets + tiny figure
    manga_cols = [pk[3], pk[4], pk[3], yl[4], yl[3], tl[4], tl[3], wh[5], wh[4]]
    mx = 7
    for col in manga_cols:
        c.vline(mx, 14, 20, col)
        c.px(mx, 14, wh[6])
        c.px(mx, 18, rd[3])  # volume number dot
        mx += 1
    # Mini plush/slime mascot sitting on right of tier 1 (x=19..23, y=17..20)
    c.ellipse(21.0, 18.5, 2.2, 1.6, bl[4])
    c.px(20, 18, wh[6])
    c.px(22, 18, wh[6])

    # Tier 2 (y=23..30): Heavy textbooks + horizontal stack
    tbooks = [
        (7, 8, 23, nv[3], yl[4]),
        (9, 10, 24, rd[2], wh[5]),
        (11, 12, 23, gr[2], gr[4]),
        (13, 14, 24, bl[3], wh[6]),
        (15, 16, 23, wd[4], yl[4]),
    ]
    for bx0, bx1, ty, bcol, band in tbooks:
        c.rect(bx0, ty, bx1, 30, bcol)
        c.hline(bx0, bx1, ty + 2, band)
    # Horizontal stacked books on right (x=18..24, y=26..30)
    c.rect(18, 29, 24, 30, nv[3])
    c.hline(19, 24, 29, wh[5])
    c.rect(19, 27, 24, 28, rd[3])
    c.hline(20, 24, 27, wh[6])

    # Tier 3 (y=33..41): Magazine file boxes & heavy encyclopedias
    for fx0, fcol in ((7, bl[3]), (10, tl[3]), (13, yl[3])):
        c.rect(fx0, 34, fx0 + 2, 41, fcol)
        c.px(fx0 + 1, 36, wh[6])  # finger pull label
    for rx0, rcol in ((17, nv[2]), (19, rd[2]), (21, gr[2]), (23, wd[3])):
        c.rect(rx0, 33, rx0 + 1, 41, rcol)
        c.hline(rx0, rx0 + 1, 35, yl[4])

    # Bottom plinth kick-board (y=43..45)
    c.rect(4, 43, 27, 45, cd[3])
    c.hline(5, 26, 43, cd[4])

    c.outline_silhouette(wd[0], 2, 0, 29, 46)
    c.shadow_under(5, 29, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 8. mc-w02-drm-fan (1x2 = 16x32, Class A)
# Classic white pedestal electric room fan with wire cage and speed buttons.
# ---------------------------------------------------------------------------
def make_drm_fan() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    cd = R["cedar"]
    bl = R["blue"]
    rd = R["red"]
    sh = R["asphalt"][0]

    # Wooden & white 3/4 elliptical pedestal base (cx=7.5, cy=27.5, rx=5.2, ry=2.2)
    c.ellipse(7.5, 27.8, 5.2, 2.2, cd[3])
    c.ellipse(7.5, 27.2, 4.8, 1.9, cd[5])
    c.ellipse(7.5, 26.8, 3.2, 1.2, wh[5])
    # Speed push-buttons on front of pedestal base
    c.px(6, 28, wh[6])
    c.px(7, 28, bl[4])
    c.px(8, 28, bl[3])
    c.px(9, 28, rd[4])

    # Telescopic chrome & white stand pole (x=7..8, y=15..26)
    c.vline(7, 15, 26, wh[6])
    c.vline(8, 15, 26, cw[3])
    c.hline(7, 8, 21, st[4])  # height adjustment collar

    # Rear motor housing peeking slightly behind right/top
    c.rect(6, 7, 10, 12, cw[2])

    # Circular Wire-Cage Fan Head (cx=7.5, cy=9.5, rx=6.0, ry=5.8)
    # Back grille interior fill
    c.ellipse(7.5, 9.5, 5.6, 5.4, cw[2])
    c.ellipse(7.5, 9.5, 4.8, 4.6, cw[4])

    # Three translucent sky-blue fan blades inside cage
    c.poly([(7, 9), (4, 5), (7, 4), (8, 8)], bl[4])
    c.poly([(8, 9), (12, 8), (12, 11), (8, 10)], bl[3])
    c.poly([(7, 10), (4, 12), (6, 14), (8, 10)], bl[4])
    c.px(5, 6, bl[5])
    c.px(11, 9, bl[5])
    c.px(5, 12, bl[5])

    # Radial wire-cage spokes & concentric guard ring
    c.line(3, 9, 12, 9, wh[5])
    c.line(7, 4, 7, 15, wh[5])
    c.line(4, 6, 11, 13, cw[3])
    c.line(11, 6, 4, 13, cw[3])
    c.ellipse_ring(7.5, 9.5, 5.8, 5.6, wh[6], steps=48)
    c.ellipse_ring(7.5, 9.5, 3.4, 3.3, cw[4], steps=28)

    # Center chrome hub badge
    c.rect(7, 9, 8, 10, bl[2])
    c.px(7, 9, wh[6])

    c.outline_silhouette(cw[0], 0, 2, 15, 30)
    c.shadow_ellipse(8.2, 29.2, 5.4, 1.6, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w02-drm-box (2x2 = 32x32, Class B)
# Stack of taped brown cardboard moving boxes and a wheeled blue suitcase.
# ---------------------------------------------------------------------------
def make_drm_box() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    sl = R["soil"]
    cd = R["cedar"]
    cr = R["cream"]
    wh = R["white"]
    rd = R["red"]
    bl = R["blue"]
    nv = R["navy"]
    st = R["steel"]
    ku = R["kuro"]
    yl = R["yellow"]
    sh = R["asphalt"][0]

    # Bottom Large Cardboard Moving Box (x=3..18, y=15..28)
    # 3/4 Top plane visible around upper box (y=15..18)
    c.rect(3, 15, 18, 18, cd[4])
    c.hline(3, 18, 15, cd[5])
    # Front corrugated face (y=19..28)
    c.rect(3, 19, 18, 28, sl[3])
    c.rect(4, 19, 14, 27, sl[4])
    c.vline(3, 16, 28, cd[4])
    # Kraft packing tape strip down front + shipping barcode label
    c.rect(10, 18, 11, 23, cr[4])
    c.rect(5, 22, 9, 25, wh[5])
    c.hline(6, 8, 23, ku[2])
    c.px(6, 24, rd[3])
    # Fragile red up-arrows on right
    c.vline(15, 23, 25, rd[3])
    c.px(15, 22, rd[4])
    c.vline(17, 23, 25, rd[3])

    # Top Stacked Smaller Cardboard Box (x=4..16, y=6..17)
    # 3/4 Top plane with center flap seam & packing tape (y=6..10)
    c.rect(4, 6, 16, 10, cd[5])
    c.hline(4, 16, 6, cd[6])
    c.hline(5, 15, 8, cr[5])  # center tape across flaps
    # Front face of upper box (y=11..17)
    c.rect(4, 11, 16, 17, sl[4])
    c.vline(4, 7, 17, cd[5])
    c.vline(16, 7, 17, sl[2])
    c.rect(9, 10, 10, 13, cr[4])  # tape overlap
    c.hline(8, 11, 15, sl[1])     # hand-hold cutout slot

    # Upright Hard-Shell Blue Wheeled Carry-On Suitcase on Right (x=18..28, y=4..29)
    # Telescopic chrome pull-handle (x=21..25, y=4..10)
    c.vline(21, 5, 10, st[5])
    c.vline(25, 5, 10, st[4])
    c.hline(20, 26, 4, ku[2])
    c.hline(21, 25, 4, ku[4])
    # 3/4 Rounded Top Lid Bevel of Suitcase (x=18..28, y=10..13)
    c.rect(18, 10, 28, 13, bl[4])
    c.hline(19, 27, 10, bl[5])
    c.hline(22, 24, 9, ku[2])  # top carry grip
    # Ribbed Polycarbonate Front Shell (x=18..28, y=14..27)
    c.rect(18, 14, 28, 27, bl[3])
    c.vline(18, 11, 27, bl[4])
    c.vline(28, 11, 27, nv[2])
    # Molded vertical shell ribs
    for rx in (20, 23, 26):
        c.vline(rx, 15, 25, bl[4])
        c.vline(rx + 1, 15, 25, bl[2])
    # Dark corner bumpers & zipper seam
    c.rect(18, 13, 19, 14, ku[2])
    c.rect(27, 13, 28, 14, ku[2])
    # Yellow campus luggage tag dangling from top handle
    c.rect(25, 12, 26, 14, yl[4])
    c.px(25, 12, yl[5])
    # Four spinner caster wheels (y=28..29)
    for wx in (19, 22, 25, 27):
        c.rect(wx, 28, wx, 29, ku[2])

    c.outline_silhouette(sl[0], 1, 2, 30, 30)
    c.shadow_under(4, 29, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 10. mc-w02-drm-rug (3x2 = 48x32, Class B, decal=True)
# Flat soft-striped cream and sky-blue woven bedroom floor rug for student dorm.
# ---------------------------------------------------------------------------
def make_drm_rug() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    kn = R["kinari"]
    tl = R["tile"]
    bl = R["blue"]

    # Flat oval/capsule pastel woven floor rug (decal=True -> ZERO cast shadow, gentle contrast)
    cx, cy = 23.5, 15.5
    rx_o, ry_o = 20.5, 11.8

    # Soft short woven fringe tufts at left & right oval ends
    for fy in range(11, 21, 2):
        c.hline(2, 3, fy, cr[4])
        c.hline(44, 45, fy, cr[3])

    # Outer braided cream border
    c.ellipse(cx, cy, rx_o, ry_o, cr[2])
    c.ellipse(cx, cy, rx_o - 1.0, ry_o - 1.0, cr[5])
    c.ellipse(cx, cy, rx_o - 2.2, ry_o - 2.0, tl[5])

    # Interior horizontal pastel woven stripes clipped inside inner oval
    rx_i, ry_i = rx_o - 3.2, ry_o - 2.8
    for y in range(4, 28):
        # Soft pastel stripe schedule: cream, sky-blue, kinari oatmeal
        band = (y - 5) // 3
        if band % 3 == 0:
            c_main, c_tex = cr[5], cr[4]
        elif band % 3 == 1:
            c_main, c_tex = tl[5], bl[5]
        else:
            c_main, c_tex = kn[4], kn[3]
        for x in range(4, 44):
            dx = (x - cx) / rx_i
            dy = (y - cy) / ry_i
            if dx * dx + dy * dy <= 1.0:
                col = c_tex if ((x + y) % 3 == 0) else c_main
                c.px(x, y, col)

    # Subtle stitched inner oval ring
    c.ellipse_ring(cx, cy, rx_i, ry_i, cr[3], steps=72)
    c.ellipse_ring(cx, cy, rx_o, ry_o, cr[1], steps=84)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w02-drm-bnk", 3, 3, "Class B", make_drm_bnk),
    ("mc-w02-drm-dsk", 3, 2, "Class B", make_drm_dsk),
    ("mc-w02-drm-wdr", 2, 3, "Class B", make_drm_wdr),
    ("mc-w02-drm-frg", 1, 2, "Class A", make_drm_frg),
    ("mc-w02-drm-lau", 1, 2, "Class A", make_drm_lau),
    ("mc-w02-drm-sof", 3, 2, "Class B", make_drm_sof),
    ("mc-w02-drm-bks", 2, 3, "Class B", make_drm_bks),
    ("mc-w02-drm-fan", 1, 2, "Class A", make_drm_fan),
    ("mc-w02-drm-box", 2, 2, "Class B", make_drm_box),
    ("mc-w02-drm-rug", 3, 2, "Class B (decal)", make_drm_rug),
]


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
    cell_w, cell_h = 368, 404
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC02 Modern Campus - Batch mc02_b01 Student Dormitory Room (4x QA | fable-city.json)",
        fill=(235, 232, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 30, 42, 255),
            outline=(70, 74, 94, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 276
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 47, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 79, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 79, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 110, 134, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 41, 56, 255), outline=(112, 118, 144, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 236, 246, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 174, 196, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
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

    verify_against_catalog("mc02_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
