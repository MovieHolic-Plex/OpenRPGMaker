#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE02 batch de02_b04.

Slug: de02_sultan_palace_courtyard / Batch: de02_b04
Title: 바그다드 지혜의 집 천문대·아스트롤라베·서재·두루마리 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left warm sunlight)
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: int, col: RGBA) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            self.ellipse(cx, cy, r, r, col)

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
        self,
        col: RGBA,
        x0: int = 0,
        y0: int = 0,
        x1: int | None = None,
        y1: int | None = None,
    ) -> None:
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


# ---------------------------------------------------------------------------
# 1. de-w02-wis-ast (3x4 = 48x64, Class A)
# Monumental engraved brass Islamic Golden Age armillary sphere atop mosaic marble pedestal.
# ---------------------------------------------------------------------------
def make_wis_ast() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    wh = R["white"]
    tl = R["teal"]
    bl = R["blue"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["stone"]
    ik = R["ink"]

    # Octagonal white-marble & turquoise-mosaic observatory pedestal (x=9..38, y=44..59)
    c.chamfer_rect(9, 46, 38, 59, 4, wh[2])
    c.chamfer_rect(10, 44, 37, 51, 4, wh[5])
    c.hline(14, 33, 44, wh[6])
    c.rect(12, 52, 35, 57, tl[2])
    c.frame(12, 52, 35, 57, yl[3])
    for mx in range(15, 33, 4):
        c.px(mx, 54, tl[4])
        c.px(mx + 2, 54, yl[4])
        c.px(mx + 1, 55, bl[4])

    # Curved gilded brass support brackets & central cradle column (y=35..46)
    c.rect(21, 37, 26, 46, yl[2])
    c.vline(22, 37, 46, yl[4])
    c.thick_line(11, 27, 18, 44, 1, yl[3])
    c.thick_line(36, 27, 29, 44, 1, yl[2])

    # Intersecting open brass armillary rings (cx=23.5, cy=23.0 — transparent sky inside!)
    for deg in range(0, 360, 2):
        rad = math.radians(deg)
        for dr in (-0.8, 0.0, 0.8):
            rx = (14.2 + dr) * math.cos(rad)
            ry = (15.2 + dr) * math.sin(rad)
            col = yl[4] if rx + ry < 0 else yl[2]
            if abs(dr) < 0.2:
                col = yl[4] if rx < 4 else yl[3]
            c.px(int(round(23.5 + rx)), int(round(23.0 + ry)), col)

    # Inner colure ring
    c.ellipse_ring(23.5, 23.0, 9.5, 12.5, og[3], 84)
    c.ellipse_ring(23.5, 23.0, 8.8, 11.8, yl[3], 84)

    # Tilted diagonal ecliptic zodiac band & polar axis rod
    c.line(14, 35, 33, 11, yl[3])
    c.line(15, 35, 34, 11, yl[4])
    c.thick_line(11, 29, 36, 17, 1, yl[3])
    c.line(11, 28, 36, 16, yl[4])

    # Central turquoise & gold Earth sphere suspended at center
    c.ellipse(23.5, 23.0, 3.4, 3.4, tl[2])
    c.ellipse(22.8, 22.4, 2.3, 2.3, tl[4])
    c.hline(20, 27, 23, yl[4])

    # Wide 3/4 horizontal graduated horizon ring wrapping foreground
    c.ellipse_ring(23.5, 26.5, 17.5, 5.5, yl[2], 120)
    c.ellipse_ring(23.5, 25.8, 17.5, 5.5, yl[4], 120)
    for tx in range(9, 39, 4):
        c.px(tx, 31 if 16 <= tx <= 31 else 29, og[3])

    # Apex crescent finial (y=3..8)
    c.vline(23, 3, 7, yl[4])
    c.hline(22, 25, 5, yl[4])

    c.outline_silhouette(yl[0], 3, 1, 44, 43)
    c.outline_silhouette(st[0], 8, 43, 39, 60)
    c.shadow_under(11, 39, 60, 61, ik[1])

    c.px(22, 21, tl[5])
    c.px(23, 3, yl[5])
    c.px(13, 12, yl[5])
    c.px(10, 26, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. de-w02-wis-shf (3x4 = 48x64, Class A)
# Tall horseshoe-arched cedar library bookcase packed with leather codices and scroll tubes.
# ---------------------------------------------------------------------------
def make_wis_shf() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    yl = R["yellow"]
    tl = R["teal"]
    bl = R["blue"]
    rd = R["red"]
    gr = R["green"]
    cr = R["cream"]
    ik = R["ink"]

    # 3/4 Top cornice slab & turquoise mosaic frieze (x=5..42, y=4..15)
    c.poly([(6, 9), (10, 4), (37, 4), (41, 9)], cd[5])
    c.hline(10, 37, 4, cd[6])
    c.rect(5, 9, 42, 14, wd[3])
    c.hline(5, 42, 9, yl[4])
    c.hline(7, 40, 11, tl[3])
    for mx in range(9, 39, 4):
        c.px(mx, 11, yl[4])
        c.px(mx + 2, 11, tl[4])

    # Main carved cedar bookcase body with twin horseshoe-arch bays (x=6..41, y=14..59)
    c.rect(6, 14, 41, 57, wd[3])
    c.vline(7, 14, 57, cd[4])
    c.rect(23, 14, 24, 52, cd[4])
    c.vline(23, 15, 51, yl[3])

    for bx0, bx1 in ((9, 22), (25, 38)):
        mid = (bx0 + bx1) // 2
        c.rect(bx0, 18, bx1, 51, dw[1])
        c.ellipse(mid, 18.5, 6.2, 3.5, dw[1])
        c.hline(bx0, bx0 + 2, 15, yl[3])
        c.hline(bx1 - 2, bx1, 15, yl[3])

    for sy in (25, 34, 43, 51):
        c.hline(9, 22, sy, cd[4])
        c.hline(25, 38, sy, cd[4])
        c.hline(9, 22, sy + 1, wd[2])
        c.hline(25, 38, sy + 1, wd[2])

    # Row 1 (y=18..24): Rolled parchment scroll pigeonholes
    for sx in (10, 14, 18, 26, 30, 34):
        for sy in (19, 22):
            c.rect(sx, sy, sx + 2, sy + 1, cr[5])
            c.px(sx + 1, sy, rd[4] if (sx + sy) % 2 == 0 else tl[4])

    # Row 2 & Row 3: Leather-bound Golden-Age codices with gold spines
    spine_sets = [
        (10, 2, rd[3], yl[4]), (12, 2, bl[3], yl[4]), (14, 3, gr[3], yl[4]),
        (17, 2, cd[4], yl[5]), (19, 2, rd[4], tl[4]),
        (26, 3, bl[2], yl[4]), (29, 2, rd[3], yl[4]), (31, 2, tl[3], yl[4]),
        (33, 2, cd[3], cr[5]), (35, 3, gr[2], yl[4]),
    ]
    for bx, bw, bcol, trim in spine_sets:
        c.rect(bx, 27, bx + bw - 1, 33, bcol)
        c.hline(bx, bx + bw - 1, 29, trim)
        c.hline(bx, bx + bw - 1, 32, trim)

    for bx, bw, bcol, trim in (
        (10, 3, tl[3], yl[4]), (13, 2, rd[3], yl[4]), (15, 2, cd[4], cr[5]),
        (26, 2, gr[3], yl[4]), (28, 3, rd[2], yl[4]), (31, 2, bl[3], yl[4]),
    ):
        c.rect(bx, 36, bx + bw - 1, 42, bcol)
        c.hline(bx, bx + bw - 1, 38, trim)
    c.line(18, 42, 21, 37, cr[5])
    c.line(19, 42, 22, 37, yl[4])
    c.rect(34, 39, 37, 42, yl[3])

    # Row 4 (y=45..50): Large stacked horizontal folios & scroll tubes
    c.rect(10, 47, 17, 50, rd[3])
    c.hline(11, 16, 48, cr[5])
    c.rect(18, 45, 21, 50, bl[3])
    c.rect(26, 46, 33, 50, cd[4])
    c.hline(27, 32, 48, cr[6])
    c.rect(34, 45, 37, 50, tl[3])

    # Lower drawer apron & carved bracket feet (y=52..59)
    c.rect(8, 53, 22, 56, cd[3])
    c.rect(25, 53, 39, 56, cd[3])
    c.px(15, 54, yl[4])
    c.px(32, 54, yl[4])
    for fx in (6, 22, 38):
        c.rect(fx, 57, fx + 3, 60, wd[2])
        c.px(fx + 1, 58, yl[4])

    c.outline_silhouette(dw[0], 4, 3, 43, 61)
    c.shadow_under(8, 43, 61, 62, ik[1])
    return c


# ---------------------------------------------------------------------------
# 3. de-w02-wis-dsk (4x2 = 64x32, Class B)
# Inlaid mahogany scholar desk crowded with brass astrolabe, geometric scrolls, and oil lamp.
# ---------------------------------------------------------------------------
def make_wis_dsk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    nv = R["navy"]
    cr = R["cream"]
    wh = R["white"]
    ik = R["ink"]

    # Twin side drawer pedestals & central kneehole Moorish arch (x=5..58, y=18..28)
    for px0, px1 in ((6, 19), (44, 57)):
        c.rect(px0, 18, px1, 27, wd[2])
        c.frame(px0 + 1, 19, px1 - 1, 22, cd[4])
        c.frame(px0 + 1, 23, px1 - 1, 26, cd[3])
        mx = (px0 + px1) // 2
        c.px(mx, 20, yl[4])
        c.px(mx, 24, yl[4])
        c.rect(px0, 27, px0 + 2, 28, yl[3])
        c.rect(px1 - 2, 27, px1, 28, yl[2])
    # Center kneehole arch valance
    c.rect(20, 18, 43, 21, wd[2])
    c.hline(22, 41, 20, yl[3])

    # Wide 3/4 inlaid mahogany desktop plane (x=4..59, y=8..18)
    c.poly([(4, 17), (9, 8), (54, 8), (59, 17)], wd[4])
    c.poly([(6, 16), (10, 9), (53, 9), (57, 16)], wd[5])
    c.hline(9, 54, 8, cd[5])
    c.rect(4, 17, 59, 18, wd[3])
    c.hline(5, 58, 17, yl[4])

    # Center: Unrolled parchment geometric astronomy scroll held by brass weights
    c.rect(21, 10, 41, 16, cr[5])
    c.vline(21, 10, 16, cr[6])
    c.vline(41, 10, 16, cr[4])
    c.ellipse_ring(31.0, 13.0, 4.0, 2.2, bl[3], 24)
    c.line(28, 14, 34, 12, yl[3])
    c.px(23, 11, yl[4])
    c.px(39, 15, yl[4])

    # Left: Upright circular brass astrolabe on miniature stand + dividers
    c.rect(12, 13, 15, 15, yl[3])
    c.ellipse(13.5, 9.0, 3.6, 3.8, yl[4])
    c.ellipse(13.5, 9.0, 2.3, 2.5, nv[2])
    c.line(12, 8, 15, 10, yl[4])
    c.px(13, 5, yl[5])
    # Brass dividers beside scroll
    c.line(18, 12, 17, 15, yl[4])
    c.line(18, 12, 19, 15, yl[3])

    # Right: Turquoise inkwell with white quill + glowing brass genie-style oil lamp
    c.rect(44, 12, 46, 15, tl[3])
    c.px(45, 12, tl[5])
    c.line(45, 11, 47, 6, wh[6])  # Feather quill
    c.line(46, 10, 48, 7, cr[5])
    # Brass oil lamp
    c.ellipse(52.0, 13.5, 2.8, 1.6, yl[4])
    c.line(49, 13, 48, 12, yl[4])
    c.px(55, 13, yl[3])

    c.outline_silhouette(dw[0], 3, 4, 60, 29)
    c.shadow_under(6, 20, 29, 30, ik[1])
    c.shadow_under(44, 58, 29, 30, ik[1])

    # Post-outline oil lamp flame & astrolabe glints
    c.px(48, 11, yl[5])
    c.px(48, 10, og[4])
    c.px(13, 6, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. de-w02-wis-tel (3x3 = 48x48, Class A)
# Large graduated brass mural quadrant astronomical sighting instrument on marble frame.
# ---------------------------------------------------------------------------
def make_wis_tel() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wh = R["white"]
    cr = R["cream"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["stone"]
    ik = R["ink"]

    # Heavy 3/4 white-marble & turquoise observatory plinth (x=6..41, y=36..44)
    c.chamfer_rect(6, 37, 41, 44, 2, wh[3])
    c.chamfer_rect(7, 36, 40, 40, 2, wh[5])
    c.hline(9, 38, 36, wh[6])
    c.hline(9, 38, 42, tl[3])
    for mx in range(11, 37, 4):
        c.px(mx, 42, yl[4])

    # Vertical marble meridian pier on left (x=9..14, y=7..38)
    c.rect(9, 7, 14, 38, wh[4])
    c.rect(10, 7, 12, 38, wh[6])
    c.rect(8, 6, 15, 8, yl[4])

    # Graduated 90-degree brass mural quadrant arc centered at top-left pivot (cx=13, cy=10, R=25)
    # Sweeps from angle 0 deg (right: x=38, y=10) to 90 deg (down: x=13, y=35)
    c.hline(13, 39, 9, yl[4])
    c.hline(13, 39, 10, yl[3])
    for deg in range(0, 92, 2):
        rad = math.radians(deg)
        for r in (23.0, 24.0, 25.0, 26.0):
            qx = int(round(13.0 + r * math.cos(rad)))
            qy = int(round(10.0 + r * math.sin(rad)))
            col = yl[4] if r < 24.5 else yl[2]
            if deg % 10 == 0 and r >= 25.0:
                col = og[3]  # Graduated degree ticks!
            c.px(qx, qy, col)
        # Inner decorative brass brace arc at r=14
        bx = int(round(13.0 + 14.0 * math.cos(rad)))
        by = int(round(10.0 + 14.0 * math.sin(rad)))
        c.px(bx, by, yl[3])

    # Radial brass filigree spokes inside quadrant
    for deg in (25, 45, 65):
        rad = math.radians(deg)
        x1 = int(round(13.0 + 24.0 * math.cos(rad)))
        y1 = int(round(10.0 + 24.0 * math.sin(rad)))
        c.line(13, 10, x1, y1, yl[3])

    # Long pivoting brass sighting alidade tube/rule aimed skyward-right!
    # Pivots through quadrant from lower-left (11, 33) up-right to (40, 6)
    c.thick_line(11, 33, 40, 6, 1, yl[3])
    c.line(11, 32, 40, 5, yl[4])
    # Sighting vanes & brass pivot rosette
    c.rect(38, 4, 40, 7, yl[4])
    c.rect(14, 29, 16, 32, yl[4])
    c.ellipse(13.5, 10.5, 2.2, 2.2, tl[4])

    c.outline_silhouette(yl[0], 7, 2, 42, 36)
    c.outline_silhouette(st[0], 5, 35, 42, 45)
    c.shadow_under(8, 42, 45, 46, ik[1])

    c.px(40, 4, yl[5])
    c.px(13, 10, yl[5])
    return c


# ---------------------------------------------------------------------------
# 5. de-w02-wis-clk (3x4 = 48x64, Class A)
# Ingenious ornate gilded medieval Arabian water-clock automaton with brass dials and water bowl.
# ---------------------------------------------------------------------------
def make_wis_clk() -> Canvas:
    c = Canvas(3, 4)  # 48x64 (Al-Jazari Elephant Water-Clock Automaton!)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    tl = R["teal"]
    gl = R["glass"]
    rd = R["red"]
    mp = R["maple"]
    yl = R["yellow"]
    og = R["orange"]
    ik = R["ink"]

    # Carpeted marble rolling plinth base (x=7..40, y=52..59)
    c.chamfer_rect(7, 53, 40, 59, 2, wh[3])
    c.chamfer_rect(8, 52, 39, 55, 2, rd[3])
    c.hline(9, 38, 52, yl[4])
    for wx in (11, 35):
        c.ellipse(wx, 58.0, 2.2, 2.0, yl[3])
        c.px(wx, 58, yl[5])

    # Sculpted Royal Automaton Elephant (facing left in 3/4 profile, x=8..37, y=33..53)
    # Four sturdy elephant legs
    for lx in (14, 19, 28, 33):
        c.rect(lx, 44, lx + 3, 52, st[3] if lx > 25 else st[4])
        c.hline(lx, lx + 3, 52, yl[4])  # Golden anklets
    # Barrel body & crimson-gold royal saddle blanket
    c.ellipse(24.5, 41.0, 10.5, 6.8, st[4])
    c.ellipse(23.5, 40.2, 9.0, 5.6, st[5])
    c.rect(18, 35, 31, 45, mp[2])
    c.rect(19, 35, 30, 44, rd[3])
    c.frame(19, 36, 30, 44, yl[4])
    c.rect(23, 39, 26, 41, tl[4])
    # Elephant head, large ear, curled trunk & white ivory tusks on left (x=8..18)
    c.ellipse(14.0, 39.5, 4.8, 4.8, st[5])
    c.ellipse(16.5, 39.5, 2.5, 3.6, st[3])  # Ear
    c.thick_line(10, 40, 9, 47, 1, st[4])   # Trunk curving down
    c.px(10, 48, st[5])
    c.line(12, 43, 8, 43, wh[6])            # Ivory tusk!
    c.px(12, 38, yl[5])                     # Jeweled headpiece eye

    # Gilded Howdah Water-Tank & 4-Column Clock Pavilion on Elephant's Back (y=12..35)
    # Sunken brass water float-reservoir bowl (x=14..33, y=30..35)
    c.chamfer_rect(14, 30, 33, 35, 2, yl[3])
    c.hline(15, 32, 30, yl[4])
    c.hline(16, 31, 31, gl[5])  # Visible cyan water float chamber!

    # Pavilion columns & recessed clock tower housing (x=15..32, y=13..30)
    c.rect(16, 14, 31, 29, tl[1])
    for cx0 in (15, 31):
        c.rect(cx0, 13, cx0 + 1, 30, yl[4] if cx0 == 15 else yl[3])
    # Twin golden falcon automaton spouts perched on side balconies (x=12, x=34)
    c.rect(12, 21, 14, 24, yl[4])
    c.rect(33, 21, 35, 24, yl[3])

    # Circular white-and-gold astronomical hour dial (cx=23.5, cy=21.0, r=5.2)
    c.ellipse(23.5, 21.0, 5.4, 5.4, yl[4])
    c.ellipse(23.5, 21.0, 4.0, 4.0, wh[6])
    # Hour apertures around dial + golden clock hands
    for hx, hy in ((23, 17), (27, 21), (23, 25), (20, 21)):
        c.px(hx, hy, tl[3])
    c.line(23, 21, 23, 18, og[3])
    c.line(23, 21, 26, 21, rd[3])

    # Turquoise & gold onion dome + rotating golden phoenix finial at apex (y=3..14)
    c.hline(14, 33, 13, yl[4])
    c.ellipse(23.5, 10.5, 7.2, 3.6, tl[3])
    c.ellipse(22.5, 10.0, 5.0, 2.6, tl[4])
    c.poly([(19, 8), (23.5, 5), (28, 8)], yl[4])
    # Golden phoenix bird at very top
    c.hline(21, 26, 4, yl[4])
    c.px(23, 3, yl[5])

    c.outline_silhouette(st[0], 6, 2, 41, 60)
    c.shadow_under(9, 41, 60, 61, ik[1])

    c.px(23, 3, yl[5])
    c.px(8, 43, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. de-w02-wis-glb (2x3 = 32x48, Class A)
# Polished engraved brass celestial star-globe supported by four curved Moorish legs.
# ---------------------------------------------------------------------------
def make_wis_glb() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cd = R["cedar"]
    wd = R["wood"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    nv = R["navy"]
    wh = R["white"]
    gl = R["glass"]
    ik = R["ink"]

    # Four curved Moorish cedar-and-gold legs + lower compass stretcher (y=26..44)
    for lx_top, lx_bot in ((8, 6), (23, 25)):
        c.thick_line(lx_top, 26, lx_bot, 43, 1, wd[3] if lx_top < 16 else wd[2])
        c.line(lx_top, 26, lx_bot, 43, yl[3])
    c.rect(14, 29, 17, 42, wd[2])
    c.hline(8, 23, 38, yl[3])
    c.ellipse(15.5, 38.0, 3.5, 1.5, tl[3])

    # Engraved polished brass celestial star-globe (cx=15.5, cy=21.0, r=8.8)
    c.ellipse(15.5, 21.0, 8.8, 8.8, og[2])
    c.ellipse(15.0, 20.5, 7.8, 7.8, yl[3])
    c.ellipse(13.8, 19.0, 5.2, 5.2, yl[4])
    # Engraved lapis/turquoise constellation patches & diagonal ecliptic line
    c.ellipse(17.5, 19.0, 2.5, 1.8, tl[2])
    c.ellipse(13.0, 23.0, 2.2, 1.6, nv[2])
    c.line(8, 24, 23, 17, og[3])
    c.line(8, 23, 23, 16, yl[4])

    # Vertical brass meridian ring & wide 3/4 horizontal horizon ring
    c.ellipse_ring(15.5, 21.0, 9.8, 10.2, yl[4], 64)
    c.ellipse_ring(15.5, 24.0, 12.2, 3.8, yl[3], 80)
    c.ellipse_ring(15.5, 23.4, 12.2, 3.8, yl[4], 80)
    c.vline(15, 8, 11, yl[4])

    c.outline_silhouette(wd[0], 2, 7, 29, 45)
    c.shadow_ellipse(16.5, 44.2, 9.5, 2.4, ik[1])

    # Post-outline inlaid silver/cyan constellation stars & brass specular
    for sx, sy in ((12, 17), (15, 15), (18, 19), (13, 23), (19, 22)):
        c.px(sx, sy, wh[6] if (sx + sy) % 2 == 0 else gl[6])
    c.px(12, 16, yl[5])
    c.px(15, 8, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. de-w02-wis-lct (2x2 = 32x32, Class B)
# Folding pearl-inlaid cedar rahle bookstand displaying a vivid gold-illuminated manuscript.
# ---------------------------------------------------------------------------
def make_wis_lct() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    wh = R["white"]
    cr = R["cream"]
    yl = R["yellow"]
    bl = R["blue"]
    rd = R["red"]
    ik = R["ink"]

    # Folding X-frame cedarwood rahle legs with mother-of-pearl inlay dots (y=13..28)
    c.thick_line(7, 13, 24, 27, 1, wd[3])
    c.thick_line(24, 13, 7, 27, 1, cd[4])
    # Mother-of-pearl inlay stars along X-frame
    for px0, py0 in ((9, 25), (12, 22), (15, 20), (19, 22), (22, 25)):
        c.px(px0, py0, wh[6])
    # Scalloped bottom feet notches
    c.hline(6, 10, 27, cd[3])
    c.hline(21, 25, 27, wd[2])

    # Open V-angled gold-illuminated Quran/astronomy codex resting on rahle (x=4..27, y=5..18)
    # Crimson & gold outer leather book boards
    c.poly([(4, 9), (15, 12), (15, 18), (4, 15)], rd[3])
    c.poly([(16, 12), (27, 9), (27, 15), (16, 18)], rd[2])
    # Creamy illuminated left & right parchment pages
    c.poly([(5, 8), (15, 11), (15, 17), (5, 14)], cr[6])
    c.poly([(16, 11), (26, 8), (26, 14), (16, 17)], cr[5])
    c.vline(15, 11, 17, cd[3])  # Center spine crease

    # Cobalt-and-gold Shamsa geometric medallions & calligraphy lines on pages
    c.rect(8, 10, 11, 12, bl[3])
    c.px(9, 11, yl[5])
    c.px(10, 11, yl[4])
    c.hline(7, 13, 14, wd[2])
    c.rect(20, 10, 23, 12, bl[3])
    c.px(21, 11, yl[4])
    c.hline(18, 24, 14, wd[2])

    # Trailing crimson & gold silk bookmark ribbon hanging down front
    c.vline(16, 17, 23, rd[4])
    c.px(16, 23, yl[4])

    c.outline_silhouette(dw[0], 3, 4, 28, 29)
    c.shadow_under(8, 25, 28, 29, ik[1])
    return c


# ---------------------------------------------------------------------------
# 8. de-w02-wis-alc (3x2 = 48x32, Class B)
# Golden-Age alchemist workbench lined with glass alembics, mortar, and emerald elixirs.
# ---------------------------------------------------------------------------
def make_wis_alc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    cr = R["cream"]
    wh = R["white"]
    yl = R["yellow"]
    og = R["orange"]
    gl = R["glass"]
    gr = R["green"]
    rd = R["red"]
    tl = R["teal"]
    ik = R["ink"]

    # Sturdy cedar legs & lower reagent shelf (x=5..42, y=17..28)
    for lx in (6, 40):
        c.rect(lx, 17, lx + 2, 28, wd[2])
        c.vline(lx, 17, 27, cd[4])
    c.rect(7, 23, 40, 25, wd[3])
    # Reagent jars on lower shelf
    c.rect(12, 20, 15, 23, tl[3])
    c.rect(18, 20, 21, 23, og[3])
    c.rect(32, 20, 35, 23, gl[4])

    # 3/4 Heat-resistant stone-inlaid cedar workbench top (x=4..43, y=11..18)
    c.poly([(4, 16), (8, 11), (39, 11), (43, 16)], cd[4])
    c.poly([(7, 15), (10, 12), (37, 12), (40, 15)], cr[4])
    c.rect(4, 16, 43, 18, wd[3])
    c.hline(5, 42, 16, yl[3])

    # Left: Brass spirit burner heating a cyan-glass cucurbit alembic with swan-neck tube!
    c.rect(9, 12, 13, 14, yl[3])
    c.px(11, 12, og[4])  # Burner flame under flask
    c.ellipse(11.0, 9.0, 3.0, 3.0, gl[5])
    c.ellipse(11.0, 9.8, 2.2, 1.5, gr[4])  # Boiling green liquid inside
    # Alembic dome cap & diagonal glass condensation tube leading to emerald receiver flask
    c.ellipse(11.0, 6.0, 2.0, 1.5, gl[6])
    c.line(12, 5, 21, 10, gl[6])
    c.ellipse(22.0, 12.0, 2.6, 2.6, gl[4])
    c.ellipse(22.0, 12.6, 2.0, 1.8, gr[4])
    c.px(21, 12, gr[5])

    # Center-right: Ruby elixir bottle & brass mortar with pestle (x=29..39)
    c.ellipse(31.0, 12.0, 2.2, 2.4, rd[3])
    c.px(30, 11, rd[5])
    c.rect(30, 8, 32, 10, gl[5])
    c.px(31, 7, yl[4])  # Golden stopper
    # Brass mortar & diagonal pestle
    c.poly([(35, 11), (40, 11), (39, 14), (36, 14)], yl[3])
    c.hline(35, 40, 11, yl[4])
    c.line(38, 11, 40, 8, yl[5])

    c.outline_silhouette(dw[0], 3, 3, 44, 29)
    c.shadow_under(6, 42, 29, 30, ik[1])

    # Post-outline glass & elixir highlights
    c.px(10, 8, wh[6])
    c.px(21, 11, wh[6])
    c.px(11, 12, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. de-w02-wis-scr (2x2 = 32x32, Class B)
# Glazed turquoise ceramic floor jar brimming with sealed parchment astronomy scrolls.
# ---------------------------------------------------------------------------
def make_wis_scr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    tl = R["teal"]
    bl = R["blue"]
    yl = R["yellow"]
    cr = R["cream"]
    cd = R["cedar"]
    rd = R["red"]
    wh = R["white"]
    ik = R["ink"]

    # Glazed turquoise-and-gold ceramic floor jar (cx=15.5, y=12..28)
    c.ellipse(15.5, 26.8, 6.0, 1.8, yl[2])
    c.ellipse(15.5, 20.5, 7.8, 7.0, tl[2])
    c.ellipse(14.6, 20.0, 6.2, 5.8, tl[3])
    c.ellipse(13.2, 18.8, 3.5, 3.8, tl[4])
    # Golden & cobalt geometric belly band (y=19..22)
    for y in range(19, 23):
        for x in range(8, 24):
            if c.get_alpha(x, y) == 255:
                if y in (19, 22):
                    c.px(x, y, yl[4] if x < 18 else yl[3])
                else:
                    c.px(x, y, bl[3] if (x % 3 == 0) else tl[3])
    # Flared 3/4 golden jar mouth rim (y=12..15)
    c.ellipse(15.5, 13.5, 6.5, 2.2, yl[4])
    c.ellipse(15.5, 13.5, 5.0, 1.4, cd[1])

    # Cluster of 5 rolled parchment astronomy scrolls sticking out at lively angles (y=3..14)
    scrolls = [
        (10, 13, 8, 6, cr[5]),
        (13, 14, 12, 4, cr[6]),
        (16, 14, 16, 3, cr[5]),
        (18, 14, 20, 5, cr[4]),
        (20, 13, 23, 7, tl[4]),  # Silk scroll case!
    ]
    for x0, y0, x1, y1, scol in scrolls:
        c.thick_line(x0, y0, x1, y1, 1, scol)
        c.px(x1, y1, cd[2])  # Spiral scroll core end
        mx = (x0 + x1) // 2
        my = (y0 + y1) // 2
        c.px(mx, my, rd[4])  # Crimson cord & wax seal
        c.px(mx + 1, my, yl[4])

    c.outline_silhouette(tl[0], 6, 1, 25, 29)
    c.shadow_ellipse(16.5, 27.8, 7.2, 2.0, ik[1])

    c.px(12, 17, wh[6])
    c.px(11, 19, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. de-w02-wis-map (3x3 = 48x48, Class A, hang=True)
# Gilded framed parchment medieval map of the desert seas and trade kingdoms.
# ---------------------------------------------------------------------------
def make_wis_map() -> Canvas:
    c = Canvas(3, 3)  # 48x48 (wall-hanging: NO ground contact shadow!)
    cd = R["cedar"]
    wd = R["wood"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    cr = R["cream"]
    rd = R["red"]
    ik = R["ink"]

    # Golden wall hanging ring & braided suspension cord at top (y=2..7)
    c.rect(22, 1, 25, 3, yl[4])
    c.line(22, 3, 12, 7, yl[3])
    c.line(25, 3, 35, 7, yl[3])

    # Ornate gilded & turquoise-inlaid cedar map frame (x=4..43, y=7..42)
    c.rect(4, 7, 43, 42, wd[2])
    c.frame(5, 8, 42, 41, yl[4])
    c.frame(6, 9, 41, 40, cd[4])
    c.frame(7, 10, 40, 39, yl[3])
    # Corner turquoise gem bosses
    for cx0, cy0 in ((5, 8), (41, 8), (5, 40), (41, 40)):
        c.rect(cx0, cy0, cx0 + 1, cy0 + 1, tl[4])

    # Illuminated Al-Idrisi parchment map canvas (x=8..39, y=11..38)
    c.rect(8, 11, 39, 38, cr[5])
    c.rect(9, 12, 30, 30, cr[6])

    # Azure & turquoise Mediterranean / Red Sea / Persian Gulf coastlines
    c.poly([(8, 22), (18, 20), (22, 26), (17, 38), (8, 38)], bl[3])
    c.poly([(8, 24), (16, 22), (19, 27), (14, 38), (8, 38)], tl[3])
    c.ellipse(32.0, 33.0, 6.0, 4.0, bl[3])
    c.ellipse(32.0, 33.0, 4.2, 2.6, tl[4])

    # Desert mountain ranges, Nile river & golden domed Silk-Road oasis cities
    c.line(18, 21, 24, 13, tl[3])  # River
    for mx, my in ((22, 21), (25, 20), (28, 22)):
        c.poly([(mx - 2, my + 2), (mx, my), (mx + 2, my + 2)], og[3])
    # Domed palace icons & crimson trade route dots
    for cx0, cy0 in ((14, 15), (26, 27)):
        c.rect(cx0, cy0, cx0 + 2, cy0 + 1, yl[4])
        c.px(cx0 + 1, cy0 - 1, rd[4])
    c.line(16, 16, 26, 27, rd[3])

    # Dazzling 8-point golden & cobalt compass rose at top-right (cx=33, cy=17)
    c.ellipse(33.0, 17.0, 3.2, 3.2, bl[2])
    c.hline(29, 37, 17, yl[4])
    c.vline(33, 13, 21, yl[4])
    c.px(33, 17, rd[4])

    c.outline_silhouette(wd[0], 3, 0, 44, 43)
    # 1px wall relief edge along right & bottom-right (wall-mounted depth, not floor shadow)
    c.vline(44, 8, 43, ik[1])
    c.hline(6, 44, 43, ik[1])

    c.px(23, 1, yl[5])
    c.px(33, 13, yl[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w02-wis-ast", 3, 4, "Class A", make_wis_ast),
    ("de-w02-wis-shf", 3, 4, "Class A", make_wis_shf),
    ("de-w02-wis-dsk", 4, 2, "Class B", make_wis_dsk),
    ("de-w02-wis-tel", 3, 3, "Class A", make_wis_tel),
    ("de-w02-wis-clk", 3, 4, "Class A", make_wis_clk),
    ("de-w02-wis-glb", 2, 3, "Class A", make_wis_glb),
    ("de-w02-wis-lct", 2, 2, "Class B", make_wis_lct),
    ("de-w02-wis-alc", 3, 2, "Class B", make_wis_alc),
    ("de-w02-wis-scr", 2, 2, "Class B", make_wis_scr),
    ("de-w02-wis-map", 3, 3, "Class A (hang)", make_wis_map),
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
    cell_w, cell_h = 368, 436
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE02 Sultan Palace Courtyard - Batch de02_b04 Baghdad House of Wisdom & Observatory (4x QA | fable-city.json)",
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
            outline=(84, 72, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (50, 44, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(60, 53, 72, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(118, 104, 126, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(46, 40, 56, 255), outline=(124, 110, 134, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(244, 236, 224, 255))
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

    verify_against_catalog("de02_b04", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
