#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE02 batch de02_b01.

Slug: de02_sultan_palace_courtyard / Batch: de02_b01
Title: 술탄 알현실 황금 옥좌·비단 휘장·공작새 장식·대형 향로 (10)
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
# 1. de-w02-thr-slt (4x4 = 64x64, Class A)
# Opulent gilded palace throne cushioned in crimson silk beneath a scalloped azure-and-gold canopy.
# ---------------------------------------------------------------------------
def make_thr_slt() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    wh = R["white"]
    cr = R["cream"]
    st = R["stone"]
    ik = R["ink"]

    # Stepped octagonal white-marble & gold dais plinth (y=49..61)
    c.chamfer_rect(6, 51, 57, 61, 3, wh[1])
    c.chamfer_rect(7, 50, 56, 57, 3, wh[4])
    c.chamfer_rect(8, 50, 55, 55, 3, wh[5])
    c.hline(10, 53, 50, wh[6])
    # Front marble riser & turquoise-gold mosaic band
    c.hline(8, 55, 58, wh[2])
    c.hline(8, 55, 59, tl[2])
    for mx in range(10, 54, 4):
        c.px(mx, 59, yl[4])
        c.px(mx + 1, 59, tl[4])
    c.hline(9, 54, 60, wh[1])

    # Upper inner marble step (y=46..53)
    c.chamfer_rect(12, 46, 51, 53, 2, wh[2])
    c.chamfer_rect(13, 46, 50, 51, 2, wh[5])
    c.hline(14, 49, 46, wh[6])

    # Crimson carpet runner cascading down front of throne dais (x=23..40, y=46..61)
    c.rect(23, 46, 40, 61, mp[2])
    c.rect(24, 46, 39, 60, rd[3])
    c.rect(25, 46, 38, 50, rd[4])
    c.rect(25, 52, 38, 55, rd[4])
    c.hline(24, 39, 51, mp[1])
    c.hline(24, 39, 57, mp[1])
    c.vline(24, 46, 60, yl[3])
    c.vline(39, 46, 60, yl[3])
    for tx in range(25, 39, 2):
        c.px(tx, 61, yl[4])

    # Rear azure silk backdrop & rear columns (y=20..46)
    c.rect(14, 20, 49, 45, nv[1])
    c.rect(16, 21, 47, 44, bl[1])
    for sx in range(18, 47, 5):
        c.vline(sx, 22, 43, bl[2])
        c.vline(sx + 1, 22, 43, nv[2])

    # High gilded arched Sultan throne backrest (x=18..45, y=22..44)
    c.chamfer_rect(18, 23, 45, 44, 4, yl[1])
    c.chamfer_rect(19, 24, 44, 43, 4, yl[3])
    c.ellipse(31.5, 24.5, 8.5, 4.5, yl[3])
    c.ellipse(31.5, 24.5, 6.5, 3.0, yl[4])
    # Tufted crimson silk backrest cushion
    c.chamfer_rect(21, 26, 42, 41, 3, mp[2])
    c.chamfer_rect(22, 27, 41, 40, 2, rd[3])
    c.rect(23, 28, 36, 36, rd[4])
    for ty in (30, 34, 38):
        for tx in (25, 29, 34, 38):
            c.px(tx, ty, mp[1])
            c.px(tx - 1, ty - 1, yl[4])

    # Broad 3/4 throne seat cushion & bolsters (y=39..49)
    c.rect(17, 39, 46, 48, yl[1])
    c.rect(18, 39, 45, 45, rd[3])
    c.hline(19, 44, 40, rd[4])
    c.hline(20, 38, 41, rd[5])
    # Front gilded seat apron with ruby & turquoise gems
    c.rect(18, 45, 45, 48, yl[2])
    c.hline(18, 45, 45, yl[4])
    for gx in range(21, 43, 4):
        c.px(gx, 46, tl[4] if (gx // 4) % 2 == 0 else rd[4])
    # Turquoise-and-gold silk side bolsters
    for bx in (19, 41):
        c.rect(bx, 37, bx + 3, 43, tl[2])
        c.rect(bx, 38, bx + 2, 42, tl[4])
        c.px(bx + 1, 38, tl[5])
        c.hline(bx, bx + 3, 40, yl[4])

    # Sculpted golden lion-head armrests (x=15..19, x=44..48, y=35..49)
    for ax in (15, 44):
        c.rect(ax, 36, ax + 4, 49, yl[1])
        c.rect(ax + 1, 36, ax + 3, 48, yl[3])
        c.rect(ax, 35, ax + 4, 39, yl[4])
        c.px(ax + 1, 35, yl[5])
        c.px(ax + 2, 37, og[3])

    # Twin front slender gilded canopy columns + crimson tie-back curtains (y=19..52)
    for col_x, drape_dir in ((9, 1), (51, -1)):
        # Column pedestal & shaft
        c.rect(col_x, 20, col_x + 3, 51, yl[1])
        c.vline(col_x + 1, 20, 50, yl[4])
        c.vline(col_x + 2, 20, 50, yl[3])
        for ry in (24, 33, 42, 49):
            c.hline(col_x - 1, col_x + 4, ry, yl[4])
            c.hline(col_x - 1, col_x + 4, ry + 1, yl[2])
        # Draped crimson silk curtain gathered to column
        dx0 = col_x + 3 if drape_dir == 1 else col_x - 4
        c.poly(
            [
                (col_x + 1, 20),
                (col_x + 1 + drape_dir * 7, 20),
                (col_x + 1 + drape_dir * 3, 33),
                (col_x + 1, 36),
            ],
            rd[2],
        )
        c.vline(dx0, 21, 31, rd[4])
        c.hline(col_x, col_x + 3, 33, yl[4])  # Golden tassel tie

    # 3/4 Azure-and-Gold Canopy Roof & Scalloped Valance (y=11..22)
    c.poly([(7, 18), (15, 11), (48, 11), (56, 18)], bl[2])
    c.poly([(9, 17), (16, 12), (47, 12), (54, 17)], bl[3])
    c.poly([(11, 16), (17, 12), (38, 12), (35, 16)], bl[4])
    # Golden ribs across canopy top plane
    for rx_top, rx_bot in ((17, 11), (24, 21), (31, 31), (39, 42), (46, 52)):
        c.line(rx_top, 12, rx_bot, 18, yl[3])
    c.hline(15, 48, 11, yl[4])
    c.hline(7, 56, 18, yl[4])
    # Scalloped azure & gold front valance fringe (y=19..23)
    for sx in range(8, 55, 6):
        c.rect(sx, 19, sx + 4, 21, bl[3])
        c.hline(sx + 1, sx + 3, 22, yl[4])
        c.px(sx + 2, 23, yl[3])
        c.px(sx + 2, 20, tl[4])

    # Ribbed Gilded Onion Dome Crown & Crescent Finial (cx=31.5, y=2..13)
    c.ellipse(31.5, 12.0, 11.0, 2.5, yl[2])
    c.ellipse(31.5, 9.5, 8.5, 4.5, yl[3])
    c.ellipse(29.5, 8.5, 5.5, 3.2, yl[4])
    c.poly([(27, 6), (31.5, 3), (36, 6)], yl[3])
    c.vline(31, 1, 5, yl[4])

    # Outline & cast ground shadow
    c.outline_silhouette(yl[0], 6, 1, 57, 49)
    c.outline_silhouette(st[0], 5, 49, 58, 62)
    c.shadow_under(9, 59, 62, 63, ik[1])
    c.shadow_under(57, 60, 54, 62, ik[1])

    # Post-outline golden gleams & crescent finial
    c.px(30, 1, yl[5])
    c.px(32, 1, yl[5])
    c.px(31, 2, yl[5])
    c.px(28, 7, yl[5])
    c.px(29, 8, wh[6])
    c.px(31, 24, yl[5])
    c.px(16, 35, yl[5])
    c.px(45, 35, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. de-w02-thr-inc (2x3 = 32x48, Class A)
# Tall pierced-gold palace pedestal censer wafting serene curls of frankincense smoke.
# ---------------------------------------------------------------------------
def make_thr_inc() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    rd = R["red"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Tripod lion-claw gilded marble base (y=37..45)
    c.ellipse(15.5, 42.0, 7.5, 2.8, yl[1])
    c.ellipse(15.5, 40.5, 6.8, 2.4, wh[4])
    c.ellipse(15.0, 40.0, 5.2, 1.6, wh[6])
    for fx in (8, 15, 22):
        c.rect(fx, 42, fx + 1, 45, yl[2])
        c.px(fx, 43, yl[4])

    # Fluted golden pedestal column with turquoise gem collar (y=26..39)
    c.rect(13, 26, 18, 39, yl[2])
    c.vline(14, 26, 39, yl[4])
    c.vline(15, 26, 39, yl[3])
    c.vline(17, 26, 39, yl[1])
    # Molded turquoise & gold rings
    c.rect(11, 32, 20, 34, tl[2])
    c.hline(12, 19, 32, tl[4])
    c.px(15, 33, yl[5])
    c.hline(12, 19, 38, yl[4])

    # Wide 3/4 brazier incense bowl (y=19..27)
    c.ellipse(15.5, 23.0, 8.5, 4.0, yl[2])
    c.ellipse(14.5, 22.5, 6.5, 3.0, yl[3])
    c.ellipse(15.5, 20.0, 8.5, 2.6, yl[4])
    # Glowing incense coal ring inside rim
    c.ellipse(15.5, 20.0, 6.5, 1.6, og[2])
    c.hline(11, 19, 20, og[4])
    # Side ring handles
    c.frame(5, 21, 7, 24, yl[3])
    c.frame(24, 21, 26, 24, yl[2])

    # Pierced-gold onion dome lid (y=10..19)
    c.ellipse(15.5, 16.0, 6.8, 4.2, yl[2])
    c.ellipse(14.5, 15.5, 5.2, 3.4, yl[4])
    c.poly([(11, 14), (15.5, 9), (20, 14)], yl[3])
    c.vline(15, 7, 10, yl[4])
    # Dark arabesque openwork slots with warm amber glow
    for sx, sy in ((12, 16), (15, 15), (18, 16), (14, 18), (17, 18)):
        c.px(sx, sy, yl[0])
        c.px(sx, sy + 1, og[4])
    # Turquoise cabochons on bowl belly
    for gx in (10, 15, 20):
        c.px(gx, 24, tl[4])
    c.px(15, 24, rd[4])

    c.outline_silhouette(yl[0], 3, 6, 28, 46)
    c.shadow_ellipse(17.0, 44.5, 8.5, 2.5, ik[1])

    # Post-outline gold speculars & serene curling frankincense smoke wisps (y=1..12)
    c.px(13, 13, yl[5])
    c.px(14, 14, wh[6])
    c.px(15, 7, yl[5])
    smoke_pts = [
        (13, 12, cw[4]), (12, 11, wh[5]), (12, 10, wh[6]), (13, 9, wh[5]),
        (18, 11, cw[4]), (19, 10, wh[5]), (19, 8, wh[6]), (18, 7, wh[5]),
        (16, 6, wh[5]), (14, 5, wh[6]), (13, 4, cw[4]), (14, 3, wh[5]),
        (16, 2, wh[6]), (17, 1, cw[4]),
    ]
    for sx, sy, scol in smoke_pts:
        c.px(sx, sy, scol)
    return c


# ---------------------------------------------------------------------------
# 3. de-w02-thr-fan (2x3 = 32x48, Class A)
# Gilded floor stand holding twin sweeping turquoise-and-emerald peacock feather royal fans.
# ---------------------------------------------------------------------------
def make_thr_fan() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    yl = R["yellow"]
    tl = R["teal"]
    gr = R["green"]
    bl = R["blue"]
    nv = R["navy"]
    wh = R["white"]
    rd = R["red"]
    ik = R["ink"]

    # Weighted marble-and-gold royal stand base (y=38..45)
    c.ellipse(15.5, 42.5, 7.5, 2.6, yl[2])
    c.ellipse(15.5, 41.2, 6.2, 2.2, wh[4])
    c.ellipse(15.0, 40.5, 4.5, 1.5, tl[3])
    c.rect(13, 34, 18, 40, yl[2])
    c.vline(14, 34, 40, yl[4])
    c.hline(12, 19, 36, yl[4])
    c.px(15, 36, rd[4])

    # Twin crossed gilded fan poles rising left and right (y=21..36)
    c.thick_line(15, 35, 10, 22, 1, yl[2])
    c.line(14, 35, 9, 22, yl[4])
    c.thick_line(16, 35, 21, 21, 1, yl[2])
    c.line(16, 35, 21, 21, yl[4])

    # Left peacock fan (tilted left, cx=10.0, cy=15.5)
    c.ellipse(10.0, 15.5, 7.5, 9.2, tl[1])
    c.ellipse(9.6, 15.2, 6.5, 8.0, gr[2])
    c.ellipse(9.4, 14.8, 5.2, 6.5, tl[3])
    c.ellipse(9.5, 16.5, 3.8, 4.6, gr[4])
    # Golden crescent fan clasp
    c.ellipse(10.5, 22.0, 3.2, 1.8, yl[3])
    c.hline(9, 12, 21, yl[4])

    # Right foreground peacock fan (sweeping right-up, cx=20.5, cy=14.0)
    c.ellipse(20.5, 14.0, 8.0, 9.8, tl[1])
    c.ellipse(20.2, 13.8, 7.0, 8.6, gr[2])
    c.ellipse(20.0, 13.5, 5.6, 7.0, tl[3])
    c.ellipse(19.8, 15.0, 4.0, 4.8, tl[4])
    # Radiating golden quills on right fan
    for qx, qy in ((16, 9), (20, 7), (24, 9), (25, 14)):
        c.line(20, 20, qx, qy, yl[3])
    c.ellipse(20.5, 20.8, 3.4, 1.8, yl[3])
    c.hline(19, 22, 20, yl[4])

    # Iconic peacock feather "eyes" across both fans
    eyes = [
        (7, 10), (5, 15), (10, 9), (9, 15),
        (17, 8), (21, 7), (25, 10), (17, 14), (22, 13), (25, 16),
    ]
    for ex, ey in eyes:
        c.rect(ex - 1, ey - 1, ex + 1, ey + 1, yl[3])
        c.px(ex, ey - 1, tl[5])
        c.px(ex - 1, ey, gr[4])
        c.px(ex + 1, ey, bl[4])
        c.px(ex, ey, nv[1])

    c.outline_silhouette(tl[0], 1, 2, 30, 26)
    c.outline_silhouette(yl[0], 7, 25, 24, 46)
    c.shadow_ellipse(17.0, 44.5, 8.5, 2.4, ik[1])

    # Post-outline iridescent feather tips & gold glints
    for gx, gy in ((7, 9), (17, 7), (21, 6), (25, 9), (10, 21), (20, 20)):
        c.px(gx, gy, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. de-w02-thr-bnr (2x4 = 32x64, Class A, hang=True)
# Long hanging turquoise-and-gold brocade throne-hall tapestry with crescent crest.
# ---------------------------------------------------------------------------
def make_thr_bnr() -> Canvas:
    c = Canvas(2, 4)  # 32x64 (wall-hanging: NO ground contact shadow!)
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    nv = R["navy"]
    rd = R["red"]
    ik = R["ink"]

    # Gilded wall-mounting bracket & lotus-finial crossbar rod (y=4..8)
    c.line(15, 2, 8, 6, yl[2])
    c.line(16, 2, 23, 6, yl[2])
    c.rect(14, 1, 17, 3, yl[4])
    c.rect(3, 6, 28, 8, yl[2])
    c.hline(4, 27, 6, yl[4])
    # Lotus-bud finials on rod ends
    c.ellipse(3.0, 7.0, 2.0, 2.0, yl[4])
    c.ellipse(28.0, 7.0, 2.0, 2.0, yl[3])

    # Hanging turquoise-and-azure brocade banner body (x=6..25, y=8..56)
    c.rect(6, 9, 25, 47, tl[2])
    # Swallowtail + central royal point hem (y=47..56)
    c.poly([(6, 47), (15.5, 57), (25, 47)], tl[2])
    c.poly([(7, 47), (15.5, 55), (24, 47)], tl[3])

    # Vertical silk drape fold shading (sunlit left-center, shaded creases)
    c.rect(8, 10, 23, 46, tl[3])
    c.rect(9, 10, 14, 45, tl[4])
    c.vline(11, 11, 44, tl[5])
    c.vline(17, 10, 46, tl[2])
    c.vline(21, 10, 45, tl[1])

    # Golden brocade outer border & corner stars
    c.frame(7, 10, 24, 46, yl[3])
    c.line(7, 46, 15, 55, yl[3])
    c.line(24, 46, 16, 55, yl[3])
    c.hline(7, 24, 14, yl[4])
    c.hline(7, 24, 42, yl[3])
    for rx in range(8, 24, 3):
        c.px(rx, 8, yl[4])  # Hanging rings
        c.px(rx, 12, rd[4])
        c.px(rx, 44, bl[4])

    # Central crimson & lapis royal medallion (cx=15.5, cy=28.0)
    c.chamfer_rect(9, 19, 22, 37, 4, yl[3])
    c.chamfer_rect(10, 20, 21, 36, 3, nv[1])
    c.chamfer_rect(11, 21, 20, 35, 3, bl[2])
    # Golden crescent moon & star crest
    c.ellipse(15.5, 28.0, 4.2, 4.5, yl[4])
    c.ellipse(17.0, 27.2, 3.2, 3.4, bl[2])  # Cutout forming crisp crescent!
    # Star inside crescent opening
    c.px(17, 27, yl[5])
    c.px(16, 27, yl[4])
    c.px(18, 27, yl[4])
    c.px(17, 26, yl[4])
    c.px(17, 28, yl[4])

    # Hanging golden silk fringe & central ruby tassel at bottom hem (y=48..61)
    for tx in (7, 9, 11, 13, 18, 20, 22, 24):
        base_y = 48 + (7 - abs(tx - 15))
        c.vline(tx, base_y, base_y + 3, yl[3])
        c.px(tx, base_y + 3, og[4])
    c.rect(15, 56, 16, 61, yl[4])
    c.px(15, 58, rd[4])

    c.outline_silhouette(tl[0], 5, 9, 26, 62)
    c.outline_silhouette(yl[0], 1, 0, 30, 9)
    # Subtle 1px wall relief edge on right (wall-mounted depth, not floor shadow)
    c.vline(27, 10, 47, ik[1])

    # Post-outline gleams
    c.px(3, 6, yl[5])
    c.px(15, 2, yl[5])
    c.px(12, 25, yl[5])
    c.px(13, 31, yl[5])
    return c


# ---------------------------------------------------------------------------
# 5. de-w02-thr-scr (3x3 = 48x48, Class A)
# Intricate pierced gold-and-cedar geometric mashrabiya royal room divider.
# ---------------------------------------------------------------------------
def make_thr_scr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cd = R["cedar"]
    wd = R["wood"]
    yl = R["yellow"]
    tl = R["teal"]
    rd = R["red"]
    ik = R["ink"]

    # 3 hinged panels arranged in accordion 3/4 zig-zag (y_off = 2, 0, 3)
    panels = [
        (4, 16, 2, True),    # Left panel angled forward-left (brightest)
        (17, 30, 0, False),  # Center panel angled back-right (shaded)
        (31, 43, 3, True),   # Right panel angled forward-left (bright)
    ]

    for x0, x1, y_off, is_lit in panels:
        top_y = 6 + y_off
        bot_y = 40 + y_off
        mid_x = (x0 + x1) // 2
        frame_main = cd[4] if is_lit else cd[2]
        frame_hi = yl[4] if is_lit else yl[3]
        latt_col = yl[3] if is_lit else yl[2]

        # Arched Moorish crest top (top_y .. top_y+6)
        c.chamfer_rect(x0, top_y + 2, x1, bot_y, 2, wd[2])
        c.ellipse(mid_x, top_y + 4, (x1 - x0) / 2.0 - 0.5, 4.0, frame_main)
        c.hline(x0 + 2, x1 - 2, top_y, frame_hi)
        # Turquoise & ruby crest jewel
        c.rect(mid_x - 1, top_y + 2, mid_x + 1, top_y + 4, tl[3])
        c.px(mid_x, top_y + 3, tl[5] if is_lit else tl[4])

        # Outer cedar & gold panel stiles and rails
        c.rect(x0, top_y + 6, x1, bot_y, frame_main)
        c.vline(x0 + 1, top_y + 6, bot_y - 1, frame_hi)
        c.hline(x0 + 1, x1 - 1, top_y + 6, yl[3])
        c.hline(x0 + 1, x1 - 1, bot_y - 6, yl[3])

        # Lower solid carved dado wainscot panel (bot_y-5 .. bot_y-1)
        c.rect(x0 + 2, bot_y - 5, x1 - 2, bot_y - 1, wd[3] if is_lit else wd[2])
        c.frame(x0 + 3, bot_y - 4, x1 - 3, bot_y - 2, yl[3])
        c.px(mid_x, bot_y - 3, rd[4])

        # Pierced geometric mashrabiya lattice window (truly transparent holes!)
        ly0 = top_y + 8
        ly1 = bot_y - 7
        c.rect(x0 + 2, ly0, x1 - 2, ly1, latt_col)
        for ly in range(ly0, ly1 + 1):
            for lx in range(x0 + 2, x1 - 1):
                dx = (lx - (x0 + 2)) % 4
                dy = (ly - ly0) % 4
                # Leave crisp diamond-star lattice bars; punch transparent apertures
                if (dx in (1, 2) and dy in (1, 2)) and not (dx == 1 and dy == 1 and (lx + ly) % 8 == 0):
                    c.px(lx, ly, None)

        # Carved gilded bracket feet
        c.rect(x0, bot_y + 1, x0 + 2, bot_y + 3, yl[3])
        c.rect(x1 - 2, bot_y + 1, x1, bot_y + 3, yl[2])

    # Brass hinges between panels
    for hx in (16, 30):
        for hy in (14, 26, 36):
            c.rect(hx, hy, hx + 1, hy + 1, yl[4])

    c.outline_silhouette(wd[0], 2, 4, 45, 46)
    c.shadow_under(5, 45, 44, 46, ik[1])

    # Post-outline golden finials at panel peaks
    for fx, fy in ((10, 7), (23, 5), (37, 8)):
        c.px(fx, fy - 1, yl[5])
        c.px(fx, fy, yl[4])
    return c


# ---------------------------------------------------------------------------
# 6. de-w02-thr-brz (2x3 = 32x48, Class A)
# Carved white-marble and gold palace column topped with glowing aromatic fire bowl.
# ---------------------------------------------------------------------------
def make_thr_brz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wh = R["white"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    tl = R["teal"]
    st = R["stone"]
    ik = R["ink"]

    # Square stepped marble plinth with golden lion-paw corner feet (y=38..45)
    c.chamfer_rect(7, 39, 24, 44, 1, wh[2])
    c.rect(8, 38, 23, 41, wh[5])
    c.hline(9, 22, 38, wh[6])
    # Sculpted golden lion paws gripping front corners
    for px0 in (6, 22):
        c.rect(px0, 41, px0 + 3, 45, yl[2])
        c.rect(px0, 41, px0 + 2, 43, yl[4])
        c.px(px0 + 1, 44, yl[3])

    # Fluted white-marble palace column shaft (x=10..21, y=21..38)
    c.rect(10, 21, 21, 38, wh[3])
    c.rect(11, 21, 17, 38, wh[5])
    for fx in (12, 15, 18):
        c.vline(fx, 23, 36, cr[3])
        c.vline(fx - 1, 23, 36, wh[6] if fx < 18 else wh[4])
    # Turquoise & gold middle collar ring
    c.rect(9, 29, 22, 31, yl[3])
    c.hline(10, 21, 30, tl[3])
    c.px(14, 30, tl[5])
    # Muqarnas gilded capital (y=17..21)
    c.poly([(8, 17), (23, 17), (21, 21), (10, 21)], yl[3])
    c.hline(9, 22, 18, yl[4])

    # Wide hammered-gold 3/4 fire brazier bowl (x=5..26, y=10..17)
    c.ellipse(15.5, 14.0, 10.0, 3.6, yl[2])
    c.ellipse(14.5, 13.8, 8.0, 2.8, yl[3])
    c.ellipse(15.5, 11.5, 10.2, 2.6, yl[4])
    # Visible top plane coal bed inside bowl
    c.ellipse(15.5, 11.5, 8.2, 1.8, rd[1])
    c.ellipse(15.5, 11.5, 6.5, 1.3, rd[3])
    for rx in range(8, 24, 4):
        c.px(rx, 15, tl[4])

    # Outline column & bowl BEFORE bright leaping flames so fire glows freely!
    c.outline_silhouette(st[0], 4, 9, 27, 46)
    c.shadow_under(8, 26, 45, 46, ik[1])

    # Aromatic leaping golden-crimson fire tongues (y=2..12)
    c.ellipse(15.5, 9.5, 5.5, 2.8, rd[3])
    c.poly([(11, 11), (13, 4), (16, 11)], rd[4])
    c.poly([(15, 11), (18, 3), (21, 11)], og[3])
    c.poly([(12, 11), (15.5, 2), (19, 11)], og[4])
    c.poly([(13, 11), (15.5, 4), (18, 11)], yl[4])
    c.poly([(14, 11), (15.5, 6), (17, 11)], yl[5])
    c.px(15, 9, wh[6])
    c.px(16, 8, wh[6])
    # Floating golden sparks
    c.px(11, 3, og[5])
    c.px(20, 4, yl[5])
    c.px(8, 12, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. de-w02-thr-dai (4x2 = 64x32, Class B, decal=True)
# Low white-marble royal dais steps draped in gold-trimmed crimson palace carpet.
# ---------------------------------------------------------------------------
def make_thr_dai() -> Canvas:
    c = Canvas(4, 2)  # 64x32 (ground decal: flush 3/4 steps, NO floating drop shadow)
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    yl = R["yellow"]
    rd = R["red"]
    mp = R["maple"]
    tl = R["teal"]
    st = R["stone"]

    # 3 stepped 3/4 white-marble treads + mosaic risers (y=2..29)
    # Tier 3 (top landing, y=2..12)
    c.rect(5, 2, 58, 9, wh[5])
    c.hline(5, 58, 2, wh[6])
    c.rect(5, 10, 58, 12, cw[2])
    # Tier 2 (middle step, y=13..20)
    c.rect(3, 13, 60, 17, wh[5])
    c.hline(3, 60, 13, wh[6])
    c.rect(3, 18, 60, 20, cw[2])
    # Tier 1 (bottom wide step, y=21..29)
    c.rect(2, 21, 61, 26, wh[5])
    c.hline(2, 61, 21, wh[6])
    c.rect(2, 27, 61, 29, cw[2])

    # Marble slab joints & turquoise-gold mosaic bands on risers
    for sx in (13, 50):
        c.vline(sx, 3, 9, cw[3])
        c.vline(sx - 2, 14, 17, cw[3])
        c.vline(sx - 3, 22, 26, cw[3])
    for ry, x0, x1 in ((11, 6, 57), (19, 4, 59), (28, 3, 60)):
        c.hline(x0, x1, ry, tl[2])
        for tx in range(x0 + 2, x1 - 1, 4):
            c.px(tx, ry, tl[4])
            c.px(tx + 2, ry, yl[4])

    # Carved marble-and-gold cheek blocks flanking the steps (left & right)
    for bx0, bx1 in ((3, 9), (54, 60)):
        c.rect(bx0, 4, bx1, 28, wh[3])
        c.rect(bx0 + 1, 4, bx1 - 1, 24, wh[5])
        c.frame(bx0 + 1, 6, bx1 - 1, 25, yl[3])
        # Golden orb finials at top & bottom of cheek rails
        mid = (bx0 + bx1) // 2
        c.ellipse(mid, 4.0, 2.0, 2.0, yl[4])
        c.px(mid - 1, 3, yl[5])
        c.ellipse(mid, 25.0, 2.2, 2.0, yl[4])
        c.px(mid - 1, 24, yl[5])

    # Broad crimson silk royal carpet draped across all 3 treads & risers (x=16..47)
    for ty0, ty1, ry0, ry1 in ((2, 9, 10, 12), (13, 17, 18, 20), (21, 26, 27, 29)):
        # Horizontal tread (sunlit crimson)
        c.rect(16, ty0, 47, ty1, rd[3])
        c.rect(19, ty0, 44, ty1, rd[4])
        c.hline(17, 46, ty0, rd[5])
        # Vertical riser (shaded velvet fold)
        c.rect(16, ry0, 47, ry1, mp[2])
        c.hline(17, 46, ry0, rd[2])

    # Woven gold arabesque borders along both edges of the royal carpet
    for gx in (16, 17, 46, 47):
        c.vline(gx, 2, 29, yl[3])
    for gy in range(3, 29, 2):
        c.px(17, gy, yl[4])
        c.px(46, gy, yl[4])
    # Central golden diamond runner motif on each tread
    for cy in (6, 15, 24):
        for cx in (24, 31, 39):
            c.px(cx, cy, yl[4])
            c.px(cx - 1, cy, tl[4])
            c.px(cx + 1, cy, tl[4])
    # Golden carpet fringe lying flat along bottom edge (y=30)
    for fx in range(16, 48, 2):
        c.px(fx, 30, yl[4])
        c.px(fx + 1, 30, yl[2])

    # Soft stone edge border (no floating drop shadow for decal)
    c.outline_silhouette(st[1], 1, 1, 62, 30)
    return c


# ---------------------------------------------------------------------------
# 8. de-w02-thr-urn (2x3 = 32x48, Class A)
# Towering gilded porcelain palace vase studded with turquoise bands and peacock plumes.
# ---------------------------------------------------------------------------
def make_thr_urn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wh = R["white"]
    cr = R["cream"]
    yl = R["yellow"]
    tl = R["teal"]
    bl = R["blue"]
    gr = R["green"]
    rd = R["red"]
    ik = R["ink"]

    # Gilded pedestal foot (y=39..45)
    c.ellipse(15.5, 43.0, 6.8, 2.2, yl[2])
    c.ellipse(15.5, 41.8, 5.8, 1.8, yl[4])
    c.rect(13, 38, 18, 42, yl[3])

    # Swelling cream-porcelain & gold amphora body (y=21..39)
    c.ellipse(15.5, 30.0, 9.0, 9.2, cr[3])
    c.ellipse(14.5, 29.5, 7.2, 8.0, cr[5])
    c.ellipse(13.0, 27.5, 4.2, 5.2, wh[6])

    # Wide turquoise & cobalt mosaic belly band studded with gems (y=27..33)
    for y in range(27, 34):
        for x in range(7, 25):
            if c.get_alpha(x, y) == 255:
                if y in (27, 33):
                    c.px(x, y, yl[3] if x < 19 else yl[2])
                else:
                    c.px(x, y, tl[3] if x < 18 else tl[2])
    for gx in (9, 13, 17, 21):
        c.rect(gx, 29, gx + 1, 31, yl[4])
        c.px(gx, 30, rd[4] if gx in (9, 17) else bl[4])

    # Narrow gilded vase neck & flared 3/4 mouth ellipse (y=15..22)
    c.rect(12, 17, 19, 22, yl[3])
    c.vline(13, 17, 22, yl[4])
    c.ellipse(15.5, 16.5, 5.6, 2.0, yl[4])
    c.ellipse(15.5, 16.5, 3.8, 1.1, yl[0])  # Dark interior opening

    # Twin S-curved golden swan handles (x=4..8, x=23..27, y=18..30)
    c.line(10, 20, 5, 19, yl[4])
    c.line(5, 19, 5, 25, yl[4])
    c.line(5, 25, 8, 29, yl[3])
    c.line(21, 20, 26, 19, yl[3])
    c.line(26, 19, 26, 25, yl[2])
    c.line(26, 25, 23, 29, yl[2])

    # Lush spray of peacock plumes & golden palm fronds arching out of mouth (y=2..16)
    plumes = [
        (15, 16, 7, 6, tl[3], (6, 5)),
        (15, 16, 12, 3, gr[4], (12, 3)),
        (16, 16, 19, 3, tl[4], (19, 3)),
        (16, 16, 24, 7, gr[3], (24, 6)),
        (15, 16, 9, 11, yl[4], None),
        (16, 16, 22, 11, yl[4], None),
    ]
    for x0, y0, x1, y1, col, eye in plumes:
        c.thick_line(x0, y0, x1, y1, 1, col)
        if eye is not None:
            ex, ey = eye
            c.ellipse(ex, ey, 2.2, 2.0, yl[4])
            c.px(ex, ey - 1, tl[5])
            c.px(ex, ey, bl[2])

    c.outline_silhouette(tl[0], 2, 1, 29, 16)
    c.outline_silhouette(yl[0], 3, 16, 28, 46)
    c.shadow_ellipse(17.0, 44.5, 7.8, 2.2, ik[1])

    # Specular porcelain & gold glints
    c.px(11, 25, wh[6])
    c.px(12, 28, yl[5])
    c.px(5, 19, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. de-w02-thr-lmp (2x4 = 32x64, Class A)
# Floor-standing gilded Moorish lamp tree hung with glowing crimson and cyan glass globes.
# ---------------------------------------------------------------------------
def make_thr_lmp() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]
    ik = R["ink"]

    # Domed gilded-marble weighted pedestal base (y=54..61)
    c.ellipse(15.5, 59.5, 8.0, 2.5, yl[2])
    c.ellipse(15.5, 58.0, 6.8, 2.2, wh[4])
    c.ellipse(15.0, 57.2, 4.8, 1.5, yl[4])
    c.rect(13, 52, 18, 57, yl[3])

    # Tall central gilded brass lamp pole with turned collars (x=14..17, y=10..54)
    c.rect(14, 10, 17, 54, yl[2])
    c.vline(15, 10, 54, yl[4])
    for cy in (18, 29, 41, 50):
        c.rect(12, cy, 19, cy + 1, yl[4])
        c.px(15, cy, tl[4])

    # Scrolling Moorish S-arms: upper pair (y=16) & lower wider pair (y=31)
    # Upper arms -> hanging lamps at x=7, y=22 and x=24, y=22
    c.line(14, 17, 9, 14, yl[4])
    c.line(9, 14, 7, 18, yl[3])
    c.line(17, 17, 22, 14, yl[3])
    c.line(22, 14, 24, 18, yl[2])
    # Lower arms -> hanging lamps at x=6, y=38 and x=25, y=38
    c.line(14, 32, 8, 29, yl[4])
    c.line(8, 29, 6, 33, yl[3])
    c.line(17, 32, 23, 29, yl[3])
    c.line(23, 29, 25, 33, yl[2])

    # Helper for glowing Moroccan jeweled glass globe lanterns
    globes = [
        (15.5, 7.0, "amber"),   # Apex crown lantern
        (7.0, 22.0, "cyan"),    # Upper-left cyan globe
        (24.0, 22.0, "crimson"),  # Upper-right crimson globe
        (6.0, 38.0, "crimson"),   # Lower-left crimson globe
        (25.0, 38.0, "cyan"),   # Lower-right cyan globe
        (15.5, 43.0, "amber"),  # Center-front pendant globe
    ]
    for gx, gy, kind in globes:
        ix = int(round(gx))
        iy = int(round(gy))
        c.vline(ix, iy - 4, iy - 2, yl[3])
        if kind == "cyan":
            cols = (gl[3], gl[5], gl[6])
        elif kind == "crimson":
            cols = (rd[2], rd[4], og[5])
        else:
            cols = (og[3], yl[4], yl[5])
        c.ellipse(gx, gy, 3.2, 3.6, cols[0])
        c.ellipse(gx - 0.3, gy - 0.3, 2.2, 2.4, cols[1])
        # Brass top cap & bottom drop finial
        c.hline(ix - 2, ix + 2, iy - 3, yl[4])
        c.hline(ix - 1, ix + 1, iy + 3, yl[3])
        c.px(ix, iy + 4, yl[4])

    c.outline_silhouette(yl[0], 1, 1, 30, 62)
    c.shadow_ellipse(17.0, 60.5, 8.8, 2.5, ik[1])

    # Post-outline luminous lantern cores!
    for gx, gy, kind in globes:
        ix = int(round(gx))
        iy = int(round(gy))
        if kind == "cyan":
            c.rect(ix - 1, iy - 1, ix, iy, gl[6])
            c.px(ix - 1, iy - 1, wh[6])
        elif kind == "crimson":
            c.rect(ix - 1, iy - 1, ix, iy, og[5])
            c.px(ix - 1, iy - 1, yl[5])
        else:
            c.rect(ix - 1, iy - 1, ix, iy, yl[5])
            c.px(ix, iy - 1, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. de-w02-thr-stt (3x3 = 48x48, Class A)
# Regal seated gilded-sandstone palace guardian lion statue draped with turquoise collar.
# ---------------------------------------------------------------------------
def make_thr_stt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wh = R["white"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    rd = R["red"]
    gl = R["glass"]
    st = R["stone"]
    ik = R["ink"]

    # Rectangular 3/4 white-marble & turquoise-tile palace plinth (x=7..40, y=34..44)
    c.chamfer_rect(7, 35, 40, 44, 2, wh[2])
    c.chamfer_rect(8, 34, 39, 39, 2, wh[5])
    c.hline(10, 37, 34, wh[6])
    # Front marble relief panel with turquoise star tiles
    c.rect(9, 39, 38, 43, wh[3])
    c.rect(11, 40, 36, 42, tl[2])
    for tx in range(13, 35, 4):
        c.px(tx, 41, tl[4])
        c.px(tx + 2, 41, yl[4])

    # Seated gilded-sandstone guardian lion body & haunches (y=19..36)
    # Rear right haunch & curled golden tail
    c.ellipse(30.0, 30.0, 6.5, 6.0, yl[2])
    c.ellipse(29.0, 29.5, 5.0, 4.8, yl[3])
    c.thick_line(35, 34, 39, 27, 1, yl[2])
    c.ellipse(39.0, 25.5, 2.0, 2.2, og[3])
    # Broad muscular gilded chest (cx=22.5, cy=25.0)
    c.ellipse(22.5, 26.0, 7.5, 7.5, yl[2])
    c.ellipse(21.5, 25.5, 6.0, 6.2, yl[4])
    c.ellipse(20.0, 24.5, 3.8, 4.2, cr[5])

    # Planted muscular front legs & clawed paws at front of plinth (y=25..37)
    for lx in (15, 25):
        c.rect(lx, 25, lx + 4, 36, yl[2])
        c.rect(lx + 1, 25, lx + 3, 35, yl[4])
        # Sculpted lion paw pads
        c.rect(lx - 1, 34, lx + 4, 37, yl[3])
        c.hline(lx, lx + 3, 35, yl[4])
        c.px(lx, 36, yl[1])
        c.px(lx + 2, 36, yl[1])

    # Royal turquoise-and-ruby jeweled pectoral collar draped across chest (y=20..25)
    c.ellipse(22.5, 21.5, 7.2, 3.2, tl[2])
    c.ellipse(22.0, 21.2, 6.0, 2.4, tl[4])
    c.rect(21, 22, 24, 25, yl[4])
    c.px(22, 23, rd[4])
    c.px(18, 22, yl[4])
    c.px(27, 22, yl[4])

    # Layered sculpted golden lion mane & regal head (cx=22.5, cy=13.5)
    c.ellipse(22.5, 14.0, 8.8, 8.2, og[2])
    c.ellipse(22.0, 13.5, 7.5, 7.0, yl[3])
    # Mane tuft ridges
    for mx, my in ((15, 11), (15, 16), (29, 11), (29, 16), (18, 7), (26, 7)):
        c.ellipse(mx, my, 2.2, 1.8, og[3] if mx > 22 else yl[4])
    # Lion face, ears, brow, and muzzle
    c.ellipse(17.0, 8.5, 2.0, 2.0, yl[3])
    c.ellipse(28.0, 8.5, 2.0, 2.0, yl[2])
    c.ellipse(22.5, 13.8, 5.2, 4.8, yl[4])
    c.ellipse(21.5, 12.8, 3.8, 3.2, cr[5])
    # Muzzle & nose
    c.ellipse(22.5, 16.0, 3.2, 2.2, cr[6])
    c.hline(21, 24, 15, og[2])
    c.hline(21, 24, 17, yl[1])
    # Small royal golden crown/diadem atop lion head (y=4..7)
    c.poly([(19, 7), (20, 4), (22.5, 6), (25, 4), (26, 7)], yl[4])
    c.hline(19, 26, 7, yl[3])

    c.outline_silhouette(yl[0], 11, 3, 42, 35)
    c.outline_silhouette(st[0], 5, 34, 42, 45)
    c.shadow_under(9, 42, 45, 46, ik[1])

    # Post-outline glowing cyan eyes, ruby crown gem & sunlit gold highlights
    c.px(20, 13, gl[5])
    c.px(25, 13, gl[5])
    c.px(22, 6, rd[4])
    c.px(20, 4, yl[5])
    c.px(25, 4, yl[5])
    c.px(19, 11, yl[5])
    c.px(16, 35, yl[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w02-thr-slt", 4, 4, "Class A", make_thr_slt),
    ("de-w02-thr-inc", 2, 3, "Class A", make_thr_inc),
    ("de-w02-thr-fan", 2, 3, "Class A", make_thr_fan),
    ("de-w02-thr-bnr", 2, 4, "Class A (hang)", make_thr_bnr),
    ("de-w02-thr-scr", 3, 3, "Class A", make_thr_scr),
    ("de-w02-thr-brz", 2, 3, "Class A", make_thr_brz),
    ("de-w02-thr-dai", 4, 2, "Class B (decal)", make_thr_dai),
    ("de-w02-thr-urn", 2, 3, "Class A", make_thr_urn),
    ("de-w02-thr-lmp", 2, 4, "Class A", make_thr_lmp),
    ("de-w02-thr-stt", 3, 3, "Class A", make_thr_stt),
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
        "DE02 Sultan Palace Courtyard - Batch de02_b01 Throne Hall & Censer (4x QA | fable-city.json)",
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

    verify_against_catalog("de02_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
