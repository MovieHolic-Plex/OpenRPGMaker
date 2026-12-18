#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE02 batch de02_b06.

Slug: de02_sultan_palace_courtyard / Batch: de02_b06
Title: 궁전 침실 비단 캐노피 침상·격자 병풍·화장대·자개함 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left warm light)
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
# 1. de-w02-bed-can (4x4 = 64x64, Class A)
# Sumptuous gilded cedar palace bed draped in flowing sheer rose, cream, and gold silk.
# ---------------------------------------------------------------------------
def make_bed_can() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    dw = R["darkwood"]
    cd = R["cedar"]
    yl = R["yellow"]
    pk = R["pink"]
    rd = R["red"]
    cr = R["cream"]
    tl = R["teal"]
    ink = R["ink"]

    # Back silk curtain drape & carved headboard (visible inside canopy)
    c.rect(9, 17, 54, 34, pk[1])
    for x in range(11, 53, 4):
        c.vline(x, 17, 33, pk[2])
        c.vline(x + 1, 17, 33, pk[0])
    # Carved cedar & gold Moorish headboard crest
    c.chamfer_rect(14, 22, 49, 34, 3, cd[2])
    c.chamfer_rect(16, 24, 47, 33, 2, cd[4])
    for x in range(19, 46, 6):
        c.px(x, 26, yl[4])
        c.px(x + 1, 27, tl[4])
        c.px(x, 28, yl[3])

    # Back posts (slightly inset in 3/4 depth)
    c.rect(7, 13, 9, 42, cd[2])
    c.rect(54, 13, 56, 42, cd[1])

    # Broad 3/4 Mattress Top Plane (y=31..49, 19px deep!)
    c.rect(9, 31, 54, 49, cr[5])
    c.hline(9, 54, 31, cr[6])
    # Cream & gold sheet fold near headboard
    c.rect(10, 32, 53, 37, cr[6])
    c.hline(10, 53, 37, yl[3])
    c.hline(10, 53, 38, yl[4])

    # Plump silk pillows & bolsters at head of bed (y=28..35)
    for px0 in (13, 27, 40):
        c.chamfer_rect(px0, 29, px0 + 10, 34, 2, pk[3])
        c.chamfer_rect(px0 + 1, 29, px0 + 9, 32, 1, pk[4])
        c.hline(px0 + 2, px0 + 8, 30, pk[5])
        c.px(px0, 31, yl[4])
        c.px(px0 + 10, 31, yl[3])
    # Turquoise accent bolster in center
    c.chamfer_rect(25, 32, 38, 36, 2, tl[3])
    c.hline(27, 36, 33, tl[5])
    c.px(25, 34, yl[4])
    c.px(38, 34, yl[4])

    # Rose & gold brocade bedspread top surface (y=39..49)
    c.rect(10, 39, 53, 49, pk[3])
    c.rect(11, 39, 52, 47, pk[4])
    # Woven diamond gold arabesque on quilt top
    for gx in range(15, 50, 8):
        for gy in (41, 45):
            c.px(gx, gy, yl[4])
            c.px(gx - 1, gy + 1, yl[3])
            c.px(gx + 1, gy + 1, yl[3])
            c.px(gx, gy + 2, cr[5])
    c.hline(10, 53, 49, yl[4])  # crisp 1px front mattress edge

    # Front elevation of mattress & overhanging silk valance skirt (y=50..57)
    c.rect(9, 50, 54, 53, pk[2])
    for sx in range(11, 52, 6):
        c.hline(sx, sx + 3, 53, pk[1])
        c.hline(sx + 1, sx + 2, 54, yl[3])
    # Carved cedar bedframe rail & footboard front face
    c.rect(7, 54, 56, 58, cd[2])
    c.hline(8, 55, 54, yl[3])
    c.hline(8, 55, 55, cd[4])
    for fx in range(13, 52, 8):
        c.rect(fx, 56, fx + 3, 57, cd[1])
        c.px(fx + 1, 56, tl[4])
    # Brass & cedar feet
    c.rect(7, 58, 11, 60, cd[1])
    c.rect(52, 58, 56, 60, cd[1])
    c.hline(8, 10, 60, yl[3])
    c.hline(53, 55, 60, yl[3])

    # Canopy Top Plane (Class A 3/4 rectangular silk roof deck, y=4..14, 11px deep!)
    c.chamfer_rect(6, 4, 57, 14, 2, pk[3])
    c.chamfer_rect(8, 5, 55, 13, 2, cr[5])
    c.chamfer_rect(11, 6, 52, 12, 2, pk[4])
    # Sunlit gold lattice ribs & central crown medallion on canopy roof
    c.frame(10, 6, 53, 12, yl[3])
    c.ellipse(31.5, 9.0, 6.0, 2.5, yl[4])
    c.ellipse(31.5, 9.0, 3.5, 1.4, tl[4])
    c.hline(7, 56, 14, yl[4])  # crisp front canopy cornice

    # Scalloped front silk canopy valance & gold tassels (y=15..20)
    c.rect(6, 15, 57, 17, rd[2])
    c.hline(6, 57, 15, pk[1])  # eave shadow under cornice
    for vx in range(7, 56, 6):
        c.hline(vx + 1, vx + 4, 18, rd[3])
        c.hline(vx + 2, vx + 3, 19, yl[4])
        c.px(vx + 2, 20, yl[3])

    # Four corner gilded cedar posts & tied-back flowing silk curtains (front left & right)
    c.rect(6, 14, 9, 58, cd[3])
    c.vline(6, 14, 58, cd[5])
    c.rect(54, 14, 57, 58, cd[2])
    c.vline(54, 14, 58, cd[4])

    # Flowing tied-back sheer rose/cream silk drapes on front posts
    # Left drape gathering toward post at y=36
    c.poly([(8, 18), (18, 18), (13, 35), (7, 36)], cr[5])
    c.poly([(8, 18), (14, 18), (11, 35), (8, 35)], pk[4])
    c.poly([(7, 37), (13, 37), (15, 52), (8, 53)], pk[3])
    c.hline(6, 13, 36, yl[4])  # gold tassel tie-back
    c.vline(13, 37, 40, yl[3])
    # Right drape gathering toward post at y=36
    c.poly([(45, 18), (55, 18), (56, 36), (50, 35)], cr[4])
    c.poly([(49, 18), (55, 18), (55, 35), (52, 35)], pk[3])
    c.poly([(50, 37), (56, 37), (55, 53), (48, 52)], pk[2])
    c.hline(50, 57, 36, yl[4])
    c.vline(50, 37, 40, yl[3])

    # Four golden spire finials on canopy corners
    for fx, fy in ((7, 2), (56, 2), (10, 1), (53, 1)):
        c.rect(fx - 1, fy + 1, fx + 1, fy + 2, yl[3])
        c.px(fx, fy, yl[4])

    c.outline_silhouette(dw[1])

    # Post-outline gleaming gold speculars & ground contact shadow
    for fx, fy in ((7, 2), (56, 2), (31, 9), (13, 36), (50, 36)):
        c.px(fx, fy, yl[5])
    c.hline(12, 34, 14, yl[5])
    c.shadow_under(9, 59, 60, 62, ink[0])
    c.shadow_under(57, 59, 54, 60, ink[0])
    return c


# ---------------------------------------------------------------------------
# 2. de-w02-bed-van (3x3 = 48x48, Class A)
# Pearl-inlaid cedar vanity crowned with pointed mirror, gold perfume vials, and jewel box.
# ---------------------------------------------------------------------------
def make_bed_van() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    cd = R["cedar"]
    yl = R["yellow"]
    gl = R["glass"]
    wh = R["white"]
    pk = R["pink"]
    tl = R["teal"]
    rd = R["red"]
    ink = R["ink"]

    # Pointed Moorish Horseshoe-Arch Mirror Frame at rear (y=3..24)
    c.ellipse(23.5, 13.0, 10.5, 9.5, yl[3])
    c.poly([(16, 8), (23.5, 2), (31, 8)], yl[4])
    c.rect(14, 14, 33, 24, cd[3])
    c.frame(14, 14, 33, 24, yl[3])
    # Inner gilded bezel & reflective glass
    c.ellipse(23.5, 13.5, 8.0, 7.2, gl[3])
    c.rect(16, 15, 31, 22, gl[3])
    # Crisp diagonal mirror sheen
    c.line(17, 19, 24, 9, gl[5])
    c.line(18, 20, 26, 9, gl[6])
    c.line(22, 21, 29, 13, gl[4])
    # Side scroll brackets holding mirror
    c.rect(11, 17, 13, 24, cd[2])
    c.rect(34, 17, 36, 24, cd[2])
    c.px(12, 16, yl[4])
    c.px(35, 16, yl[4])

    # Vanity Table 3/4 Top Plane (y=23..30, 8px deep!)
    c.chamfer_rect(5, 23, 42, 30, 1, cd[3])
    c.rect(6, 24, 41, 29, cd[4])
    c.hline(6, 41, 23, cd[5])
    # Mother-of-pearl geometric inlay along tabletop
    for ix in range(9, 40, 6):
        c.px(ix, 26, wh[5])
        c.px(ix + 1, 27, gl[6])
    c.hline(5, 42, 30, yl[4])  # 1px gilded front edge

    # Props atop vanity table:
    # Left: Open ruby & pearl jewel casket
    c.rect(8, 21, 14, 26, cd[1])
    c.rect(9, 22, 13, 25, rd[3])
    c.px(10, 23, wh[6])
    c.px(12, 24, yl[5])
    c.hline(8, 14, 20, cd[4])  # tilted open lid
    # Right: Tall golden attar perfume bottle + turquoise flacon
    c.rect(33, 21, 36, 26, yl[3])
    c.vline(34, 18, 21, yl[4])
    c.px(34, 17, pk[4])
    c.ellipse(39.0, 24.5, 2.2, 2.2, tl[4])
    c.px(39, 21, yl[4])

    # Front elevation: eave shadow + twin inlaid drawers + kneehole arch (y=31..44)
    c.hline(5, 42, 31, dw[1])
    c.rect(6, 32, 41, 38, cd[2])
    # Left & right drawer faces with pearl star pulls
    for dx0, dx1 in ((8, 18), (29, 39)):
        c.rect(dx0, 33, dx1, 37, cd[3])
        c.frame(dx0, 33, dx1, 37, cd[1])
        mx = (dx0 + dx1) // 2
        c.px(mx, 35, wh[6])
        c.px(mx - 1, 35, wh[4])
        c.px(mx + 1, 35, wh[4])
    # Center scalloped arch drawer
    c.rect(20, 33, 27, 36, cd[3])
    c.px(23, 34, yl[4])
    c.px(24, 34, tl[4])

    # Cabriole legs (back legs darker & shorter in 3/4, front legs down to y=44)
    c.rect(9, 39, 11, 42, dw[2])
    c.rect(36, 39, 38, 42, dw[2])
    c.rect(6, 39, 8, 44, cd[3])
    c.vline(6, 39, 43, cd[4])
    c.rect(39, 39, 41, 44, cd[2])
    c.px(7, 44, yl[4])
    c.px(40, 44, yl[3])

    c.outline_silhouette(dw[1])

    # Post-outline highlights & ground shadow
    c.px(23, 3, yl[5])
    c.px(34, 22, yl[5])
    c.px(19, 16, wh[6])
    c.shadow_under(8, 43, 44, 46, ink[0])
    return c


# ---------------------------------------------------------------------------
# 3. de-w02-bed-wdr (3x4 = 48x64, Class A)
# Tall geometric-carved cedar royal wardrobe accented with brass lockplate and turquoise inlay.
# ---------------------------------------------------------------------------
def make_bed_wdr() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dw = R["darkwood"]
    cd = R["cedar"]
    wd = R["wood"]
    yl = R["yellow"]
    tl = R["teal"]
    wh = R["white"]
    ink = R["ink"]

    # Class A 3/4 Rectangular Cornice Top Plane (y=4..12, 9px deep!)
    c.rect(6, 4, 41, 12, cd[4])
    c.hline(6, 41, 4, cd[6])
    c.rect(8, 6, 39, 10, cd[5])
    # Carved Moorish crest medallion along front cornice lip
    c.chamfer_rect(17, 2, 30, 5, 2, yl[3])
    c.hline(19, 28, 3, yl[4])
    c.px(23, 3, tl[4])
    c.px(24, 3, tl[4])
    # 1px crisp front cornice edge + 2px eave shadow
    c.hline(5, 42, 12, yl[4])
    c.hline(5, 42, 13, cd[2])
    c.hline(6, 41, 14, dw[1])
    c.hline(6, 41, 15, dw[2])

    # Main Wardrobe Front Elevation (y=16..56, strictly vertical sides!)
    c.rect(7, 16, 40, 56, cd[2])
    c.vline(7, 16, 56, cd[4])   # sunlit left edge
    c.vline(8, 16, 56, cd[3])
    c.vline(40, 16, 56, wd[2])  # shaded right edge
    # Center vertical door split
    c.vline(23, 16, 51, dw[1])
    c.vline(24, 16, 51, cd[4])

    # Twin horseshoe-arched & geometric star carved door panels
    for px0, px1 in ((10, 21), (26, 37)):
        # Upper arched arabesque panel
        c.rect(px0, 18, px1, 35, wd[3])
        c.frame(px0, 18, px1, 35, cd[1])
        c.hline(px0 + 1, px1 - 1, 35, cd[4])
        mx = (px0 + px1) // 2
        # 8-point inlaid cedar & turquoise star motif
        c.chamfer_rect(mx - 3, 23, mx + 3, 29, 2, cd[4])
        c.rect(mx - 1, 25, mx + 1, 27, tl[4])
        c.px(mx, 22, wh[5])
        c.px(mx, 30, wh[5])
        c.px(mx - 4, 26, yl[3])
        c.px(mx + 4, 26, yl[3])

        # Lower carved square panel
        c.rect(px0, 38, px1, 49, wd[3])
        c.frame(px0, 38, px1, 49, cd[1])
        c.chamfer_rect(mx - 2, 41, mx + 2, 46, 1, cd[4])
        c.px(mx, 43, tl[3])

    # Gleaming pierced brass central lockplate & handles (y=31..39)
    c.chamfer_rect(21, 31, 26, 39, 2, yl[3])
    c.rect(22, 32, 25, 38, yl[4])
    c.px(22, 35, dw[1])
    c.px(25, 35, dw[1])

    # Bottom wide drawer & carved bracket plinth (y=51..60)
    c.hline(7, 40, 51, yl[3])
    c.rect(9, 52, 38, 55, wd[3])
    c.px(16, 53, yl[4])
    c.px(31, 53, yl[4])
    c.rect(6, 56, 41, 58, cd[1])
    c.hline(6, 41, 56, cd[4])
    # Corner bracket feet
    c.rect(6, 58, 11, 60, cd[2])
    c.rect(36, 58, 41, 60, wd[2])
    c.hline(7, 10, 60, yl[3])
    c.hline(37, 40, 60, yl[3])

    c.outline_silhouette(dw[1])

    # Post-outline bright gold glints & shadow
    c.px(23, 33, yl[5])
    c.px(24, 34, yl[5])
    c.px(15, 26, tl[5])
    c.px(31, 26, tl[5])
    c.shadow_under(8, 43, 60, 62, ink[0])
    c.shadow_under(42, 43, 18, 60, ink[0])
    return c


# ---------------------------------------------------------------------------
# 4. de-w02-bed-chs (3x2 = 48x32, Class B)
# Intricately inlaid mother-of-pearl wedding dowry chest resting on carved brass feet.
# ---------------------------------------------------------------------------
def make_bed_chs() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    cd = R["cedar"]
    wd = R["wood"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    pk = R["pink"]
    ink = R["ink"]

    # 3/4 Chest Top Lid Plane (y=6..14, 9px deep!)
    c.rect(5, 6, 42, 14, dw[4])
    c.hline(5, 42, 6, cd[4])
    c.frame(6, 7, 41, 13, yl[3])
    c.rect(7, 8, 40, 12, dw[3])
    # Iridescent mother-of-pearl rosettes across lid top
    for rx in (12, 23, 35):
        c.px(rx, 10, tl[4])
        c.px(rx - 1, 10, wh[6])
        c.px(rx + 1, 10, cw[5])
        c.px(rx, 9, wh[5])
        c.px(rx, 11, pk[4])
        c.px(rx - 3, 10, wh[4])
        c.px(rx + 3, 10, wh[4])

    # Crisp 1px gilded lid rim + eave shadow
    c.hline(4, 43, 14, yl[4])
    c.hline(5, 42, 15, dw[1])

    # Front Elevation of Dowry Chest (y=16..25)
    c.rect(5, 16, 42, 25, dw[3])
    c.vline(5, 16, 25, cd[3])
    c.vline(42, 16, 25, dw[2])
    # Brass corner straps
    c.rect(5, 16, 7, 25, yl[3])
    c.rect(40, 16, 42, 25, yl[2])
    # Three mother-of-pearl arched mosaic panels on front
    for ax in (10, 20, 30):
        c.rect(ax, 17, ax + 7, 23, dw[2])
        c.hline(ax + 1, ax + 6, 17, wh[5])
        c.px(ax + 3, 19, wh[6])
        c.px(ax + 4, 20, cw[5])
        c.px(ax + 2, 21, tl[4])
        c.px(ax + 5, 21, pk[4])
        c.hline(ax + 1, ax + 6, 23, cw[4])

    # Central golden clasp lockplate over middle arch
    c.rect(22, 15, 25, 20, yl[4])
    c.px(23, 18, dw[1])

    # Base trim & carved brass lion-paw feet (y=25..28)
    c.hline(5, 42, 25, yl[3])
    c.rect(6, 26, 10, 28, yl[3])
    c.rect(37, 26, 41, 28, yl[2])
    c.hline(7, 9, 27, yl[4])

    c.outline_silhouette(dw[1])
    c.px(23, 16, yl[5])
    c.px(12, 9, wh[6])
    c.px(35, 9, wh[6])
    c.shadow_under(7, 44, 28, 30, ink[0])
    return c


# ---------------------------------------------------------------------------
# 5. de-w02-bed-bth (3x2 = 48x32, Class B)
# Sunken white-marble royal bath basin filled with warm turquoise water and floating rose petals.
# ---------------------------------------------------------------------------
def make_bed_bth() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    wh = R["white"]
    st = R["stone"]
    tl = R["teal"]
    gl = R["glass"]
    pk = R["pink"]
    rd = R["red"]
    yl = R["yellow"]
    ink = R["ink"]

    # Outer octagonal cream-marble bath curb 3/4 Top Plane (y=5..21)
    c.chamfer_rect(3, 5, 44, 22, 5, cr[5])
    c.chamfer_rect(4, 6, 43, 21, 5, wh[5])
    c.hline(8, 39, 5, wh[6])

    # Inner vertical north marble basin wall visible in 3/4 (y=8..12)
    c.chamfer_rect(7, 8, 40, 19, 3, cr[2])
    c.hline(10, 37, 8, cr[3])

    # Warm shimmering turquoise bathwater surface (y=11..19)
    c.chamfer_rect(7, 11, 40, 19, 3, tl[3])
    c.chamfer_rect(9, 12, 38, 18, 2, tl[4])
    # Luminous water ripples
    c.hline(13, 20, 13, gl[5])
    c.hline(27, 34, 15, tl[5])
    c.hline(16, 25, 17, gl[6])

    # Floating damask rose petals on water
    for px_x, px_y, col1, col2 in (
        (12, 15, pk[4], rd[3]),
        (19, 14, rd[4], pk[5]),
        (25, 16, pk[5], pk[3]),
        (31, 13, rd[3], pk[4]),
        (35, 17, pk[4], pk[5]),
    ):
        c.px(px_x, px_y, col1)
        c.px(px_x + 1, px_y, col2)

    # Golden lotus water spout on back marble rim pouring cyan stream
    c.rect(22, 3, 25, 7, yl[3])
    c.hline(23, 24, 3, yl[4])
    c.vline(23, 7, 12, gl[6])
    c.vline(24, 7, 12, tl[5])
    c.hline(21, 26, 12, wh[6])  # splash foam ring

    # Front Marble Curb Elevation with Turquoise Tile Frieze (y=22..28)
    c.chamfer_rect(3, 21, 44, 27, 3, cr[3])
    c.hline(7, 40, 21, wh[6])  # crisp front marble lip
    c.hline(6, 41, 22, cr[4])
    # Inlaid turquoise & gold geometric tile band on front face
    for tx in range(8, 39, 4):
        c.rect(tx, 24, tx + 1, 25, tl[3])
        c.px(tx + 2, 24, yl[4])
        c.px(tx + 2, 25, cr[2])
    c.hline(6, 41, 27, st[2])

    c.outline_silhouette(st[1])
    c.px(23, 4, yl[5])
    c.px(22, 12, wh[6])
    c.shadow_under(7, 44, 28, 30, ink[0])
    return c


# ---------------------------------------------------------------------------
# 6. de-w02-bed-cha (3x2 = 48x32, Class B)
# Low scrolled gold-and-cedar lounging daybed heaped with saffron and teal silk bolsters.
# ---------------------------------------------------------------------------
def make_bed_cha() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    cd = R["cedar"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    pk = R["pink"]
    cr = R["cream"]
    ink = R["ink"]

    # Low carved openwork cedar & gold backrest rail (y=6..14)
    c.chamfer_rect(10, 6, 37, 14, 3, cd[2])
    c.hline(13, 34, 6, yl[4])
    for lx in range(13, 35, 4):
        c.vline(lx, 8, 13, yl[3])
        c.px(lx + 1, 10, cd[4])

    # Out-scrolled gilded cedar armrests on left & right (3/4 top + spiral front)
    # Left high scroll arm (head-rest side)
    c.chamfer_rect(3, 9, 10, 21, 2, cd[3])
    c.rect(4, 10, 9, 14, cd[5])  # 3/4 top of arm
    c.ellipse(6.0, 16.0, 2.5, 2.5, yl[3])
    c.px(6, 16, yl[4])
    # Right lower scroll arm
    c.chamfer_rect(37, 12, 44, 21, 2, cd[2])
    c.rect(38, 12, 43, 15, cd[4])
    c.ellipse(41.0, 17.0, 2.2, 2.2, yl[3])

    # Plush 3/4 Upholstered Mattress Cushion Top Plane (y=13..21, 9px deep!)
    c.rect(9, 13, 38, 21, cr[5])
    c.hline(10, 37, 13, cr[6])
    # Woven rose-gold brocade diamond tufting
    for tx in range(12, 36, 5):
        c.px(tx, 17, pk[4])
        c.px(tx + 2, 19, yl[4])
    c.hline(9, 38, 21, yl[4])  # front piping edge

    # Heaped Saffron & Teal Silk Bolsters & Cushions
    # Plump diagonal saffron silk bolster on left
    c.chamfer_rect(8, 11, 16, 18, 2, og[3])
    c.chamfer_rect(9, 11, 15, 16, 2, yl[4])
    c.hline(10, 14, 12, yl[5])
    # Teal brocade cushion in middle-left
    c.chamfer_rect(15, 10, 23, 16, 2, tl[3])
    c.hline(17, 21, 11, tl[5])
    c.px(19, 13, yl[4])
    # Rose & saffron bolster on right
    c.chamfer_rect(29, 12, 37, 18, 2, pk[3])
    c.hline(31, 35, 13, pk[5])
    c.chamfer_rect(23, 12, 29, 16, 1, og[4])

    # Front elevation: mattress front band + carved gold-and-cedar apron + cabriole feet
    c.rect(9, 22, 38, 23, pk[2])
    c.rect(5, 24, 42, 26, cd[2])
    c.hline(6, 41, 24, yl[3])
    for ax in range(11, 38, 6):
        c.px(ax, 25, tl[4])
        c.px(ax + 1, 25, yl[4])
    # Four legs (back inner pair + front outer cabriole brass feet)
    c.rect(11, 27, 13, 28, dw[2])
    c.rect(34, 27, 36, 28, dw[2])
    c.rect(6, 27, 9, 29, cd[3])
    c.rect(38, 27, 41, 29, cd[2])
    c.hline(6, 8, 29, yl[4])
    c.hline(39, 41, 29, yl[3])

    c.outline_silhouette(dw[1])
    c.px(6, 15, yl[5])
    c.px(11, 12, yl[5])
    c.shadow_under(8, 43, 29, 30, ink[0])
    return c


# ---------------------------------------------------------------------------
# 7. de-w02-bed-mir (2x3 = 32x48, Class A)
# Tall floor-standing Moorish horseshoe-arch gilded mirror leaning gracefully.
# ---------------------------------------------------------------------------
def make_bed_mir() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    cd = R["cedar"]
    yl = R["yellow"]
    gl = R["glass"]
    wh = R["white"]
    tl = R["teal"]
    ink = R["ink"]

    # Trestle / Chevalier 3/4 Floor Base Feet extending backward & forward (y=36..44)
    # Rear legs (higher & darker for 3/4 depth)
    c.line(8, 39, 5, 41, cd[1])
    c.line(23, 39, 26, 41, cd[1])
    # Side support posts
    c.rect(6, 20, 7, 43, cd[3])
    c.rect(24, 20, 25, 43, cd[2])
    c.px(6, 19, yl[4])
    c.px(25, 19, yl[4])
    # Front scrolled feet & bottom cross-stretcher
    c.rect(5, 42, 9, 44, cd[3])
    c.rect(22, 42, 26, 44, cd[2])
    c.hline(8, 23, 40, cd[2])
    c.hline(8, 23, 39, yl[3])

    # Tall Moorish Horseshoe-Arch Gilded Mirror Body (y=3..38)
    # 3px top arch thickness visible above front bezel
    c.ellipse(15.5, 11.0, 8.0, 7.5, cd[4])
    c.poly([(11, 6), (15.5, 2), (20, 6)], yl[4])
    c.ellipse(15.5, 12.5, 8.0, 7.5, yl[3])
    c.rect(8, 13, 23, 37, yl[3])
    c.vline(8, 13, 37, yl[4])
    c.vline(23, 13, 37, yl[2])
    # Inner dark cedar fillet
    c.rect(10, 14, 21, 35, cd[1])

    # Reflective Mirror Glass with sky/palace diagonal sheen
    c.ellipse(15.5, 13.5, 5.5, 5.5, gl[3])
    c.rect(11, 14, 20, 34, gl[3])
    # Subtle reflected warm doorway / light inside mirror
    c.rect(11, 28, 20, 34, gl[2])
    c.line(11, 22, 18, 10, gl[5])
    c.line(12, 24, 19, 12, gl[6])
    c.line(13, 31, 20, 19, gl[5])
    c.line(16, 33, 20, 26, gl[4])

    # Turquoise jewel studs around gilded frame
    for jy in (16, 23, 30):
        c.px(9, jy, tl[4])
        c.px(22, jy, tl[3])
    c.px(15, 5, tl[4])
    c.px(16, 5, tl[4])

    c.outline_silhouette(dw[1])
    c.px(15, 2, yl[5])
    c.px(15, 15, wh[6])
    c.px(5, 43, yl[4])
    c.px(25, 43, yl[3])
    c.shadow_under(6, 27, 44, 46, ink[0])
    return c


# ---------------------------------------------------------------------------
# 8. de-w02-bed-lmp (1x2 = 16x32, Class B)
# Small inlaid octagonal nightstand topped with glowing rose-and-amber mosaic lamp.
# ---------------------------------------------------------------------------
def make_bed_lmp() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    dw = R["darkwood"]
    cd = R["cedar"]
    yl = R["yellow"]
    og = R["orange"]
    pk = R["pink"]
    tl = R["teal"]
    wh = R["white"]
    ink = R["ink"]

    # Octagonal Cedar & Pearl Nightstand (y=15..29)
    # 5px 3/4 Top Plane
    c.chamfer_rect(2, 15, 13, 19, 2, cd[4])
    c.hline(4, 11, 15, cd[5])
    c.px(4, 17, wh[5])
    c.px(11, 17, wh[5])
    c.hline(2, 13, 19, yl[4])  # front rim

    # Nightstand front elevation with Moorish arch cutout & legs
    c.rect(3, 20, 12, 28, cd[2])
    c.vline(3, 20, 28, cd[3])
    c.px(6, 21, wh[6])
    c.px(9, 21, tl[4])
    # Open lower arch between legs
    c.rect(6, 25, 9, 28, dw[0])
    c.px(6, 28, None)
    c.px(9, 28, None)
    c.rect(6, 26, 9, 28, None)
    c.px(3, 28, yl[3])
    c.px(12, 28, yl[3])

    # Glowing Moroccan Stained-Glass Mosaic Table Lamp on top (y=3..16)
    # Brass base resting on table
    c.hline(6, 9, 16, yl[3])
    c.hline(5, 10, 15, yl[4])
    # Bulbous mosaic glass globe
    c.ellipse(7.5, 10.5, 4.3, 4.2, pk[2])
    c.ellipse(7.5, 10.5, 3.4, 3.3, og[3])
    # Glowing rose, amber & cyan glass tesserae
    c.rect(6, 9, 9, 12, yl[4])
    c.px(5, 10, pk[4])
    c.px(10, 10, pk[4])
    c.px(6, 8, tl[4])
    c.px(9, 12, tl[4])
    c.px(8, 8, pk[5])
    # Pierced brass dome cap & finial
    c.hline(5, 10, 6, yl[3])
    c.hline(6, 9, 5, yl[4])
    c.px(7, 4, yl[4])
    c.px(8, 4, yl[3])

    c.outline_silhouette(dw[1])
    # Radiant center glow drawn AFTER outline
    c.px(7, 10, yl[5])
    c.px(8, 10, wh[6])
    c.px(7, 11, og[5])
    c.px(7, 3, yl[5])
    c.shadow_under(4, 14, 29, 30, ink[0])
    return c


# ---------------------------------------------------------------------------
# 9. de-w02-bed-cag (2x3 = 32x48, Class A)
# Ornate gilded filigree dome birdcage perched atop a slender marble pedestal.
# ---------------------------------------------------------------------------
def make_bed_cag() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cr = R["cream"]
    wh = R["white"]
    st = R["stone"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    pk = R["pink"]
    ink = R["ink"]

    # Stepped Cream-Marble Pedestal Base & Column (y=26..44)
    c.ellipse(15.5, 42.5, 8.5, 2.8, cr[3])
    c.ellipse(15.5, 41.5, 7.5, 2.3, wh[5])
    c.ellipse(15.5, 40.5, 5.0, 1.6, cr[4])
    # Slender fluted marble shaft
    c.rect(13, 27, 18, 40, cr[4])
    c.vline(13, 27, 40, wh[5])
    c.vline(14, 27, 40, wh[6])
    c.vline(18, 27, 40, cr[2])
    # Golden collar ring
    c.hline(12, 19, 33, yl[3])
    c.px(13, 33, yl[4])

    # 3/4 Elliptical Brass Cage Tray Base (y=23..28)
    c.ellipse(15.5, 26.0, 8.5, 3.0, yl[2])
    c.ellipse(15.5, 24.8, 8.5, 2.8, yl[4])
    c.ellipse(15.5, 24.5, 6.8, 2.0, tl[3])  # turquoise ceramic tray liner

    # Gilded Filigree Onion-Dome Birdcage (y=3..24)
    # Interior subtle dark depth behind bars so golden filigree pops crisply
    c.ellipse(15.5, 16.0, 7.2, 7.5, st[1])
    c.poly([(11, 10), (15.5, 5), (20, 10)], st[1])

    # Tiny songbird perched inside on swing bar!
    c.hline(11, 20, 17, yl[2])
    # Turquoise & gold bulbul/nightingale facing left
    c.ellipse(15.5, 15.0, 2.3, 1.7, tl[4])
    c.px(14, 14, tl[5])
    c.px(13, 14, yl[4])  # head
    c.px(12, 14, og[4])  # beak
    c.px(17, 16, pk[4])  # tail feather
    c.px(18, 17, tl[5])

    # Golden filigree vertical arched bars & horizontal bands
    for bx, top_y in ((8, 13), (11, 9), (14, 7), (17, 7), (20, 9), (23, 13)):
        col = yl[4] if bx <= 15 else yl[3]
        c.vline(bx, top_y, 24, col)
    # Onion dome crown & finial ring
    c.poly([(9, 12), (12, 8), (15.5, 5), (19, 8), (22, 12)], yl[3])
    c.vline(14, 6, 11, yl[4])
    c.vline(17, 6, 11, yl[3])
    c.hline(8, 23, 13, yl[4])
    c.hline(8, 23, 20, yl[3])
    c.rect(14, 3, 17, 5, yl[4])
    c.px(15, 2, yl[4])
    c.px(16, 2, yl[3])

    c.outline_silhouette(st[0])
    # Post-outline golden sparkles
    c.px(15, 2, yl[5])
    c.px(11, 13, yl[5])
    c.px(14, 24, yl[5])
    c.shadow_ellipse(16.5, 44.0, 8.5, 2.2, ink[0])
    return c


# ---------------------------------------------------------------------------
# 10. de-w02-bed-rug (3x2 = 48x32, Class B, decal=True)
# Flat soft rose-and-cream woven silk palace bedroom rug.
# ---------------------------------------------------------------------------
def make_bed_rug() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pk = R["pink"]
    rd = R["red"]
    cr = R["cream"]
    kn = R["kinari"]
    yl = R["yellow"]
    tl = R["teal"]

    # Strictly flat woven carpet decal (no vertical wall, no drop shadow)
    # Soft cream-gold silk fringes on left (x=2..3) and right (x=44..45)
    for y in range(4, 28):
        if y % 2 == 0:
            c.hline(2, 3, y, cr[5])
            c.hline(44, 45, y, cr[4])
        else:
            c.px(3, y, yl[3])
            c.px(44, y, yl[3])

    # Outer woven border & rose silk field (x=4..43, y=3..28)
    c.rect(4, 3, 43, 28, pk[1])
    c.rect(5, 4, 42, 27, pk[2])
    c.frame(6, 5, 41, 26, yl[3])
    c.rect(7, 6, 40, 25, cr[5])
    # Floral vine guard border on cream band
    for bx in range(8, 40, 3):
        c.px(bx, 6, pk[3])
        c.px(bx + 1, 25, pk[3])
        if bx % 6 == 2:
            c.px(bx + 1, 6, tl[3])
            c.px(bx, 25, tl[3])
    for by in range(7, 25, 3):
        c.px(7, by, pk[3])
        c.px(40, by, pk[3])

    # Inner blush-rose silk field
    c.frame(8, 7, 39, 24, pk[2])
    c.rect(9, 8, 38, 23, pk[4])
    # Corner spandrel arabesques in cream & gold
    for sx, sy in ((10, 9), (35, 9), (10, 20), (35, 20)):
        c.rect(sx, sy, sx + 2, sy + 2, cr[5])
        c.px(sx + 1, sy + 1, yl[4])

    # Central scalloped Persian lotus medallion
    c.ellipse(23.5, 15.5, 9.5, 5.2, yl[3])
    c.ellipse(23.5, 15.5, 8.0, 4.2, cr[6])
    c.ellipse(23.5, 15.5, 5.2, 2.8, pk[3])
    c.ellipse(23.5, 15.5, 2.5, 1.5, tl[4])
    c.px(23, 15, yl[4])
    c.px(24, 15, yl[4])
    # Horizontal silk finial pendants left & right of medallion
    c.hline(12, 14, 15, yl[4])
    c.hline(33, 35, 15, yl[4])
    c.hline(12, 14, 16, kn[4])
    c.hline(33, 35, 16, kn[4])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w02-bed-can", 4, 4, "Class A", make_bed_can),
    ("de-w02-bed-van", 3, 3, "Class A", make_bed_van),
    ("de-w02-bed-wdr", 3, 4, "Class A", make_bed_wdr),
    ("de-w02-bed-chs", 3, 2, "Class B", make_bed_chs),
    ("de-w02-bed-bth", 3, 2, "Class B", make_bed_bth),
    ("de-w02-bed-cha", 3, 2, "Class B", make_bed_cha),
    ("de-w02-bed-mir", 2, 3, "Class A", make_bed_mir),
    ("de-w02-bed-lmp", 1, 2, "Class B", make_bed_lmp),
    ("de-w02-bed-cag", 2, 3, "Class A", make_bed_cag),
    ("de-w02-bed-rug", 3, 2, "Class B (decal)", make_bed_rug),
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
    cell_w, cell_h = 340, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE02 Sultan Palace Courtyard - Batch de02_b06 Royal Bedroom & Canopy Bed (4x QA | fable-city.json)",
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
        stage_zone_h = 276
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

    verify_against_catalog("de02_b06", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
