#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN03 batch sn03_b04.

Slug: sn03_glacier_aurora_runes / Batch: sn03_b04
Title: 오로라 천문 제단·북극성 관측기·빙정 나침반·봉인 고리 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 120) -> None:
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
# 1. sn-w03-ast-alt (4x3 = 64x48, Class B)
# Wide circular stone astronomical altar inlaid with glowing cyan starlines and gold rings.
# ---------------------------------------------------------------------------
def make_ast_alt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    st = R["stone"]
    cn = R["concrete"]
    kr = R["kuro"]
    wh = R["white"]
    og = R["orange"]
    ch = R["cha"]
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]

    # Lower circular stone foundation step & front vertical masonry riser (cx=31.5, cy=28)
    for dy in range(6, 0, -1):
        c.ellipse(31.5, 27 + dy, 27.5, 14.0, st[1] if dy > 3 else st[2])
    c.ellipse(31.5, 27, 27.5, 14.0, st[4])

    # Upper circular altar drum & front carved elevation (cx=31.5, cy=20)
    for dy in range(7, 0, -1):
        col = st[2] if dy > 2 else st[3]
        c.ellipse(31.5, 20 + dy, 23.0, 11.5, col)
    # Vertical stone block joints & dark rune niches around front drum apron
    for jx in (14, 22, 31, 40, 48):
        c.vline(jx, 29, 35, kr[2])
    c.rect(28, 30, 35, 35, kr[2])

    # Flat 3/4 elliptical upper altar table & dark basalt star-map plate
    c.ellipse(31.5, 20, 23.0, 11.5, cn[4])
    c.ellipse(31.5, 20, 19.5, 9.5, kr[1])

    # Four small frost-capped cardinal bollard posts on rim
    for bx, by in ((9, 19), (53, 19), (31, 8), (31, 30)):
        c.rect(bx - 1, by - 2, bx + 2, by + 1, cn[5])
        c.hline(bx - 1, bx + 1, by - 2, wh[6])

    # Snowdrifts along base step
    c.ellipse(13, 39, 7, 2.2, wh[5])
    c.ellipse(50, 39, 6.5, 2.0, wh[4])
    c.hline(9, 17, 39, wh[6])

    c.outline_silhouette(R["ink"][0])

    # Inlaid warm gold/brass zodiac rings & glowing cyan constellation lines AFTER outlining
    c.ellipse_ring(31.5, 20, 17.5, 8.2, og[4], steps=96)
    c.ellipse_ring(31.5, 20, 11.0, 5.2, ch[6], steps=64)
    # Glowing cyan starlines (Northern Cross / Ursa Minor constellation pattern)
    stars = [(20, 18), (25, 16), (31, 20), (38, 17), (43, 21), (34, 24), (26, 23)]
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (5, 6), (6, 1)]
    for i, j in edges:
        c.line(stars[i][0], stars[i][1], stars[j][0], stars[j][1], tl[4])
    for idx, (sx, sy) in enumerate(stars):
        c.px(sx, sy, wh[6] if idx in (2, 3) else fl[6])
    # Center Polaris gold-cyan bezel
    c.frame(30, 19, 33, 21, og[5])
    c.px(31, 20, wh[6])
    c.px(32, 20, fl[6])
    # Front drum rune glow
    c.vline(31, 31, 34, fl[6])
    c.px(32, 32, tl[5])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w03-ast-arm (3x3 = 48x48, Class A)
# Intricate ringed brass-and-crystal Nordic armillary sphere mounted on a frosted stone base.
# ---------------------------------------------------------------------------
def make_ast_arm() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    cn = R["concrete"]
    wh = R["white"]
    og = R["orange"]
    ch = R["cha"]
    gl = R["glass"]
    fl = R["foliage"]

    # Carved frosted granite pedestal base (x=10..37, y=34..45)
    c.chamfer_rect(10, 39, 37, 45, 2, st[1])
    c.chamfer_rect(11, 36, 36, 42, 2, cn[3])
    c.hline(13, 34, 36, wh[5])
    c.rect(19, 31, 28, 37, cn[2])
    c.rect(20, 31, 23, 37, cn[4])
    # Brass pedestal collar
    c.rect(18, 30, 29, 32, og[3])
    c.hline(19, 27, 30, og[5])

    # Outer brass meridian cradle semicircle supporting sphere (cx=23.5, cy=18, r=13.5)
    for ang_deg in range(-25, 205, 2):
        rad = math.radians(ang_deg)
        for dr in (13.0, 14.0):
            bx = int(round(23.5 + dr * math.cos(rad)))
            by = int(round(18.0 + dr * math.sin(rad)))
            c.px(bx, by, og[4] if bx < 24 else ch[4])

    # Three intersecting 3D brass armillary rings (cx=23.5, cy=18)
    # Ring 1: Horizontal equatorial brass ring (rx=11.5, ry=4.5)
    c.ellipse_ring(23.5, 18, 11.5, 4.5, og[4], steps=80)
    c.ellipse_ring(23.5, 19, 11.5, 4.5, ch[4], steps=80)
    # Ring 2: Vertical colure brass ring (rx=5.0, ry=11.5)
    c.ellipse_ring(23.5, 18, 5.0, 11.5, og[5], steps=80)
    # Ring 3: Tilted ecliptic brass band
    for i in range(80):
        ang = 2.0 * math.pi * i / 80.0
        u = 11.0 * math.cos(ang)
        v = 3.8 * math.sin(ang)
        rx = int(round(23.5 + u * 0.82 - v * 0.57))
        ry = int(round(18.0 + u * 0.57 + v * 0.82))
        c.px(rx, ry, og[5] if ry < 19 else og[3])

    # Polar axis brass arrow spindle pointing toward Polaris (top-right)
    c.line(13, 28, 34, 7, ch[6])
    c.poly([(35, 6), (31, 7), (34, 10)], og[5])

    # Radiant pale-cyan ice-crystal Polaris core suspended at center (cx=23.5, cy=18, r=4.2)
    c.ellipse(23.5, 18, 4.2, 4.2, gl[4])
    c.ellipse(23.0, 17.5, 2.8, 2.8, gl[6])

    # Snowdrift accents on base
    c.ellipse(14, 43.5, 4.5, 1.5, wh[5])
    c.ellipse(33, 43.5, 4.5, 1.5, wh[4])

    c.outline_silhouette(R["ink"][0])

    # Specular highlights on crystal core & brass rings AFTER outlining
    c.rect(22, 16, 23, 17, wh[6])
    c.px(24, 18, fl[6])
    c.px(23, 19, fl[5])
    c.px(13, 17, og[5])
    c.px(23, 7, og[5])
    c.px(34, 7, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w03-ast-rng (4x4 = 64x64, Class A)
# Standing circular granite portal ring etched with luminous teal aurora glyphs.
# ---------------------------------------------------------------------------
def make_ast_rng() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    st = R["stone"]
    cn = R["concrete"]
    kr = R["kuro"]
    wh = R["white"]
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]

    # Monumental stepped granite cradle pedestal (x=8..55, y=47..60)
    c.chamfer_rect(8, 52, 55, 60, 3, st[1])
    c.chamfer_rect(9, 49, 54, 57, 3, st[3])
    c.hline(12, 51, 49, st[5])
    # Stone buttress jaws clasping lower arc of ring (x=11..21 and x=42..52, y=41..52)
    c.chamfer_rect(11, 41, 21, 52, 2, cn[3])
    c.chamfer_rect(42, 41, 52, 52, 2, st[2])
    c.hline(12, 20, 41, wh[5])
    c.hline(43, 51, 41, cn[4])

    # Standing circular granite portal ring (cx=31.5, cy=27.5, r_out=22.5, r_in=13.2)
    # 3/4 stone depth offset shifted +2px right/+1px down
    for y in range(4, 52):
        for x in range(8, 57):
            d_back = math.hypot(x - 33.5, y - 28.5)
            if 13.0 <= d_back <= 22.5:
                c.px(x, y, st[1])

    # Front carved granite ring face & dark recessed rune channel
    for y in range(4, 52):
        for x in range(7, 56):
            dist = math.hypot(x - 31.5, y - 27.5)
            if 13.2 <= dist <= 22.5:
                if 16.2 <= dist <= 19.6:
                    c.px(x, y, kr[2])
                else:
                    # Top-left lighting across granite ring
                    lit = (x - 31.5) + (y - 27.5)
                    if lit < -12:
                        c.px(x, y, cn[5])
                    elif lit < 8:
                        c.px(x, y, st[3])
                    else:
                        c.px(x, y, st[2])
            elif dist < 13.2 and y < 48:
                # Keep portal aperture cleanly hollow/transparent!
                c.px(x, y, None)

    # Keystone crest at top of ring (x=28..35, y=3..11)
    c.chamfer_rect(28, 3, 35, 11, 1, cn[4])
    c.rect(29, 5, 34, 10, kr[2])
    c.hline(29, 34, 3, wh[6])

    # Snowdrifts perched on upper-left arc & pedestal feet + icicles inside upper soffit
    for ang_deg in range(205, 265, 3):
        rad = math.radians(ang_deg)
        sx = int(round(31.5 + 22.2 * math.cos(rad)))
        sy = int(round(27.5 + 22.2 * math.sin(rad)))
        c.px(sx, sy, wh[6])
        c.px(sx, sy + 1, wh[4])
    for ix, iy, ilen in ((27, 15, 3), (31, 14, 4), (35, 15, 3)):
        c.vline(ix, iy, iy + ilen, gl[5])
        c.px(ix, iy, wh[6])
    c.ellipse(15, 57.5, 6, 2, wh[5])
    c.ellipse(48, 57.5, 6, 2, wh[4])

    c.outline_silhouette(R["ink"][0])

    # 12 luminous teal-emerald aurora glyphs around ring track AFTER outlining
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0 - math.pi / 2.0
        gx = int(round(31.5 + 17.9 * math.cos(ang)))
        gy = int(round(27.5 + 17.9 * math.sin(ang)))
        if i == 0:
            # Top keystone glyph
            c.vline(31, 6, 9, fl[6])
            c.hline(30, 32, 7, fl[5])
            c.px(31, 7, wh[6])
        else:
            c.rect(gx - 1, gy - 1, gx + 1, gy + 1, tl[3])
            c.px(gx, gy, fl[6] if i % 2 == 0 else tl[5])
            c.px(gx - 1, gy, fl[5])
            if i in (3, 6, 9):
                c.px(gx, gy, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w03-ast-cmp (3x3 = 48x48, Class B, decal=True)
# Large carved stone compass rose inlaid with glowing frost-cyan cardinal pointers.
# ---------------------------------------------------------------------------
def make_ast_cmp() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    cn = R["concrete"]
    kr = R["kuro"]
    wh = R["white"]
    og = R["orange"]
    ch = R["cha"]
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    fl = R["foliage"]

    # Ground-flush pavement medallion (decal=True: low 3/4 foreshortened ellipse, no tall plinth)
    cx, cy = 23.5, 24.0
    rx, ry = 20.5, 17.5
    # Outer recessed stone curb bevel (1px subtle floor lip)
    c.ellipse(cx, cy + 1, rx, ry, st[1])
    c.ellipse(cx, cy, rx, ry, st[3])
    c.ellipse(cx, cy, rx - 2.2, ry - 2.0, kr[1])
    c.ellipse_ring(cx, cy, rx - 2.2, ry - 2.0, st[4], steps=100)

    # Brass degree ring inlaid in floor slate
    c.ellipse_ring(cx, cy, 14.5, 12.2, ch[5], steps=96)
    for i in range(16):
        ang = 2.0 * math.pi * i / 16.0
        tx = int(round(cx + 16.2 * math.cos(ang)))
        ty = int(round(cy + 13.8 * math.sin(ang)))
        c.px(tx, ty, og[4] if i % 2 == 0 else st[4])

    # Four diagonal secondary granite pointers (NE, NW, SE, SW)
    for dx_s, dy_s in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        px_tip = cx + dx_s * 12.0
        py_tip = cy + dy_s * 10.0
        c.poly([(cx, cy), (cx + dx_s * 3, cy), (px_tip, py_tip), (cx, cy + dy_s * 3)], cn[4] if dx_s < 0 else st[3])

    # Four bold faceted frost-cyan cardinal compass star points (N, S, E, W)
    # North pointer
    c.poly([(cx, cy), (cx - 3.5, cy), (cx, cy - 15.5)], gl[6])
    c.poly([(cx, cy), (cx + 3.5, cy), (cx, cy - 15.5)], gl[4])
    # South pointer
    c.poly([(cx, cy), (cx - 3.5, cy), (cx, cy + 15.5)], gl[5])
    c.poly([(cx, cy), (cx + 3.5, cy), (cx, cy + 15.5)], bl[3])
    # West pointer
    c.poly([(cx, cy), (cx, cy - 3.0), (cx - 18.0, cy)], gl[6])
    c.poly([(cx, cy), (cx, cy + 3.0), (cx - 18.0, cy)], gl[4])
    # East pointer
    c.poly([(cx, cy), (cx, cy - 3.0), (cx + 18.0, cy)], gl[5])
    c.poly([(cx, cy), (cx, cy + 3.0), (cx + 18.0, cy)], bl[3])

    # Thin frost dust wisps on outer stone seam
    c.hline(12, 17, 9, wh[5])
    c.hline(31, 35, 38, wh[4])

    c.outline_silhouette(R["ink"][0])

    # Glowing cyan-emerald cardinal veins & brass-crystal Polaris center AFTER outlining
    c.vline(23, 10, 38, fl[6])
    c.hline(7, 40, 24, fl[6])
    c.px(23, 10, wh[6])
    c.px(23, 38, tl[5])
    c.px(7, 24, wh[6])
    c.px(40, 24, tl[5])
    # Central brass bezel & white-hot Polaris gem
    c.ellipse(cx, cy, 3.4, 3.0, og[4])
    c.ellipse(cx, cy, 2.0, 1.8, fl[6])
    c.rect(23, 23, 24, 24, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w03-ast-sun (2x2 = 32x32, Class B)
# Snow-dusted circular stone sundial with forged iron gnomon and rune hour marks.
# ---------------------------------------------------------------------------
def make_ast_sun() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    cn = R["concrete"]
    kr = R["kuro"]
    sl = R["steel"]
    wh = R["white"]
    og = R["orange"]
    fl = R["foliage"]

    # Fluted granite sundial pedestal base (x=7..24, y=18..28)
    c.chamfer_rect(7, 23, 24, 28, 2, st[1])
    c.chamfer_rect(8, 21, 23, 26, 2, st[3])
    c.rect(11, 16, 20, 23, st[2])
    c.rect(11, 16, 14, 23, st[4])
    c.ellipse(11, 27, 4, 1.3, wh[5])

    # Circular 3/4 stone sundial plate (cx=15.5, cy=13.5, rx=11.5, ry=6.2)
    c.ellipse(15.5, 15.0, 11.5, 6.2, st[2])
    c.ellipse(15.5, 13.5, 11.5, 6.2, cn[4])
    c.ellipse(15.5, 13.5, 9.5, 4.8, kr[2])
    # Cast shadow wedge on dial face from gnomon toward right
    c.poly([(15, 13), (23, 11), (24, 14)], kr[0])

    # Triangular forged dark-steel & brass gnomon fin rising above dial (x=13..20, y=5..14)
    c.poly([(13, 14), (17, 5), (19, 13)], sl[3])
    c.line(13, 14, 17, 5, og[5])

    # Snow crust on upper-left rim of dial
    c.hline(7, 13, 9, wh[6])
    c.hline(6, 11, 10, wh[4])

    c.outline_silhouette(R["ink"][0])

    # Glowing rune hour ticks & brass gnomon edge AFTER outlining
    for hx, hy in ((8, 13), (9, 15), (12, 17), (16, 17), (20, 16), (23, 14), (21, 10)):
        c.px(hx, hy, fl[6] if hx % 2 == 0 else og[4])
    c.px(17, 6, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w03-ast-bwl (2x2 = 32x32, Class B)
# Fluted frosted stone basin brimming with shimmering starlit liquid cyan water.
# ---------------------------------------------------------------------------
def make_ast_bwl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    cn = R["concrete"]
    wh = R["white"]
    gl = R["glass"]
    bl = R["blue"]
    fl = R["foliage"]

    # Carved fluted stone pedestal foot (x=8..23, y=19..28)
    c.chamfer_rect(7, 23, 24, 28, 2, st[1])
    c.chamfer_rect(8, 21, 23, 26, 2, cn[3])
    c.rect(11, 18, 20, 22, st[2])
    c.vline(13, 18, 22, cn[4])
    c.vline(17, 18, 22, st[1])

    # Wide fluted scrying bowl underside & 3/4 stone rim (cx=15.5, cy=12)
    c.poly([(4, 12), (27, 12), (22, 19), (9, 19)], cn[2])
    c.poly([(4, 12), (14, 12), (13, 19), (9, 19)], cn[4])
    for fx in (8, 12, 16, 20, 23):
        c.vline(fx, 14, 18, st[2] if fx > 15 else cn[5])
    c.ellipse(15.5, 11.5, 12.0, 5.8, cn[5])
    # Brimming starlit liquid cyan-sapphire water surface
    c.ellipse(15.5, 11.5, 9.8, 4.4, bl[2])
    c.ellipse(15.5, 11.5, 7.2, 3.0, gl[4])

    # Small hanging icicle & snow on rim
    c.hline(6, 12, 7, wh[6])
    c.vline(7, 15, 18, gl[5])
    c.hline(10, 21, 27, wh[5])

    c.outline_silhouette(R["ink"][0])

    # Shimmering starlit reflections & cyan ripples on water surface AFTER outlining
    c.ellipse_ring(15.5, 11.5, 5.5, 2.2, gl[5], steps=32)
    c.px(13, 10, wh[6])
    c.px(18, 11, wh[6])
    c.px(15, 12, fl[6])
    c.px(16, 11, fl[6])
    c.px(11, 12, gl[6])
    c.px(20, 12, fl[5])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w03-ast-obe (2x4 = 32x64, Class A)
# Sharp tapering granite obelisk capped with a glowing golden-cyan polar star pyramid.
# ---------------------------------------------------------------------------
def make_ast_obe() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    st = R["stone"]
    cn = R["concrete"]
    kr = R["kuro"]
    wh = R["white"]
    og = R["orange"]
    ch = R["cha"]
    gl = R["glass"]
    fl = R["foliage"]

    # Stepped granite & brass-trimmed plinth (x=5..26, y=49..60)
    c.chamfer_rect(5, 53, 26, 60, 2, st[1])
    c.chamfer_rect(6, 50, 25, 57, 2, st[3])
    c.hline(8, 23, 50, wh[5])
    # Brass collar ring at base of obelisk shaft
    c.rect(8, 47, 23, 49, og[3])
    c.hline(9, 17, 47, og[5])

    # Tall tapering 4-sided granite obelisk shaft (y=15..47)
    # 3/4 perspective: left-front lit face (x=9..16) and right-front shaded face (x=17..22)
    c.poly([(11, 15), (16, 16), (16, 47), (9, 47)], cn[4])
    c.poly([(16, 16), (20, 15), (22, 47), (16, 47)], st[2])
    c.vline(10, 20, 46, cn[5])
    # Recessed celestial meridian channel on left-front face
    c.vline(13, 18, 44, kr[2])
    c.vline(14, 18, 44, kr[2])
    # Brass collar below pyramidion (y=14..16)
    c.hline(11, 20, 15, og[4])
    c.hline(11, 16, 14, og[5])

    # Golden-brass & cyan-crystal pyramidion apex (y=3..14)
    c.poly([(15.5, 3), (16, 14), (11, 14)], og[5])
    c.poly([(15.5, 3), (20, 14), (16, 14)], og[3])
    # Inlaid cyan crystal triangle inside pyramidion
    c.poly([(15.5, 6), (17, 12), (13, 12)], gl[5])

    # Snowdrifts at plinth corners
    c.ellipse(9, 58.5, 4, 1.5, wh[5])
    c.ellipse(22, 58.5, 4, 1.5, wh[4])

    c.outline_silhouette(R["ink"][0])

    # Radiant Polar Star apex gleam & glowing meridian star nodes AFTER outlining
    c.vline(15, 5, 11, wh[6])
    c.px(14, 10, fl[6])
    c.px(16, 10, fl[6])
    c.px(15, 4, og[5])
    for sy in (21, 27, 33, 39):
        c.px(13, sy, fl[6])
        c.px(14, sy, wh[6] if sy == 21 else gl[6])
        c.px(13, sy + 2, ch[6])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w03-ast-chk (2x2 = 32x32, Class B)
# Carved stone podium displaying an open frost-inlaid star chart tablet.
# ---------------------------------------------------------------------------
def make_ast_chk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    cn = R["concrete"]
    kr = R["kuro"]
    wh = R["white"]
    og = R["orange"]
    gl = R["glass"]
    fl = R["foliage"]

    # Carved granite podium column & base (x=7..24, y=16..28)
    c.chamfer_rect(7, 23, 24, 28, 2, st[1])
    c.chamfer_rect(8, 21, 23, 26, 2, st[3])
    c.rect(10, 16, 21, 22, st[2])
    c.rect(10, 16, 13, 22, cn[4])
    c.hline(9, 22, 27, wh[5])

    # Tilted open star-chart stone tablet in 3/4 view (x=4..27, y=4..17)
    c.poly([(6, 4), (25, 4), (27, 15), (27, 17), (4, 17), (4, 15)], cn[3])
    c.poly([(6, 4), (25, 4), (27, 15), (4, 15)], cn[5])
    # Twin recessed dark slate star-chart leaves
    c.poly([(7, 6), (15, 6), (15, 14), (6, 14)], kr[1])
    c.poly([(16, 6), (24, 6), (25, 14), (16, 14)], kr[1])
    # Brass corner clasps on tablet
    for bx, by in ((6, 5), (24, 5), (5, 14), (26, 14)):
        c.px(bx, by, og[5])

    # Touch of snow on top-left corner
    c.hline(7, 11, 4, wh[6])
    c.hline(7, 9, 5, wh[5])

    c.outline_silhouette(R["ink"][0])

    # Frost-inlaid star chart diagram & brass orbital arcs AFTER outlining
    # Left leaf: Little Dipper / Polaris line
    c.line(8, 12, 11, 10, gl[5])
    c.line(11, 10, 13, 8, gl[5])
    c.px(8, 12, fl[6])
    c.px(11, 10, fl[6])
    c.px(13, 8, wh[6])
    # Right leaf: Brass orbit arc & cyan nodes
    c.ellipse_ring(20, 10, 3.2, 2.5, og[4], steps=20)
    c.px(20, 10, wh[6])
    c.px(22, 9, fl[6])
    # Podium front rune dot
    c.px(15, 19, fl[6])
    c.px(16, 19, gl[6])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w03-ast-cnd (3x3 = 48x48, Class A)
# Three-pronged stone cradle elevating a brilliant triangular glacial crystal prism.
# ---------------------------------------------------------------------------
def make_ast_cnd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    cn = R["concrete"]
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    fl = R["foliage"]

    # Circular stepped granite & brass-ringed base (cx=23.5, cy=38)
    for dy in range(5, 0, -1):
        c.ellipse(23.5, 37 + dy, 16.5, 5.5, st[1] if dy > 2 else st[3])
    c.ellipse(23.5, 37, 16.5, 5.5, cn[4])
    c.ellipse_ring(23.5, 37, 12.5, 3.8, og[4], steps=64)

    # Back-center stone prong (x=21..26, y=22..35)
    c.rect(21, 24, 26, 36, st[2])

    # Brilliant 3D triangular glacial crystal prism suspended in center (x=14..33, y=5..30)
    # 3/4 triangular top plane (y=5..11): front apex at (23.5, 11), back-left (15, 6), back-right (32, 6)
    c.poly([(15, 6), (32, 6), (23.5, 11)], cw[5])
    # Left front vertical prism face (bright cyan-ice)
    c.poly([(15, 6), (23.5, 11), (23.5, 30), (15, 25)], gl[5])
    # Right front vertical prism face (deep sapphire-aurora dispersion)
    c.poly([(23.5, 11), (32, 6), (32, 25), (23.5, 30)], bl[3])
    # Brass prism corner caps at bottom & top tips
    c.poly([(21, 28), (26, 28), (23.5, 31)], og[4])

    # Front-left & Front-right curved carved stone cradle prongs clasping prism
    c.poly([(10, 37), (7, 26), (11, 17), (15, 19), (13, 27), (15, 37)], cn[4])
    c.poly([(37, 37), (40, 26), (36, 17), (32, 19), (34, 27), (32, 37)], st[2])
    # Brass claw tips gripping crystal waist
    c.rect(13, 18, 15, 20, og[5])
    c.rect(32, 18, 34, 20, og[4])

    # Snowdrifts on base rim
    c.ellipse(12, 42, 5, 1.6, wh[5])
    c.ellipse(35, 42, 5, 1.6, wh[4])

    c.outline_silhouette(R["ink"][0])

    # Razor white prism edges & aurora light dispersion bands AFTER outlining
    c.line(16, 6, 31, 6, wh[6])
    c.line(15, 7, 23, 11, wh[6])
    c.line(31, 7, 24, 11, cw[5])
    c.vline(23, 11, 28, wh[6])
    # Diagonal aurora emerald-teal dispersion beam inside prism
    c.line(17, 16, 23, 19, gl[6])
    c.line(24, 19, 30, 15, fl[6])
    c.line(24, 21, 30, 17, tl[5])
    c.line(24, 23, 30, 19, fl[4])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w03-ast-fnt (3x3 = 48x48, Class B)
# Carved octagonal temple fountain pouring luminous teal-emerald enchanted spring water.
# ---------------------------------------------------------------------------
def make_ast_fnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    cn = R["concrete"]
    kr = R["kuro"]
    wh = R["white"]
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]

    # Wide carved octagonal granite outer fountain basin (x=4..43, y=22..44)
    # Vertical front stone walls (y=30..44)
    c.chamfer_rect(4, 28, 43, 44, 5, st[1])
    c.chamfer_rect(5, 26, 42, 42, 5, st[3])
    # Stone panel carvings on front octagonal facets
    c.rect(17, 36, 30, 41, kr[2])
    c.vline(15, 34, 42, st[4])
    c.vline(32, 34, 42, st[1])

    # 3/4 Octagonal upper stone rim & luminous enchanted teal-emerald water pool (y=21..35)
    c.chamfer_rect(4, 21, 43, 35, 5, cn[4])
    c.hline(9, 38, 21, cn[6])
    c.chamfer_rect(7, 23, 40, 33, 4, tl[2])
    c.chamfer_rect(9, 24, 38, 32, 3, tl[4])

    # Central two-tier carved frost-stone spout column rising from pool (x=17..30, y=6..28)
    c.rect(20, 17, 27, 28, cn[3])
    c.rect(20, 17, 23, 28, cn[5])
    # Upper basin dish (cx=23.5, cy=15)
    c.ellipse(23.5, 16, 7.5, 3.0, st[2])
    c.ellipse(23.5, 14.5, 7.5, 3.0, cn[5])
    c.ellipse(23.5, 14.5, 5.5, 2.0, fl[5])
    # Crystal lotus finial spout at very top (x=21..26, y=5..14)
    c.poly([(23.5, 5), (26, 11), (23.5, 14), (21, 11)], gl[6])

    # Snow caps on basin corners & foot drifts
    c.hline(9, 15, 21, wh[6])
    c.ellipse(10, 43, 5, 1.5, wh[5])
    c.ellipse(37, 43, 5, 1.5, wh[4])

    c.outline_silhouette(R["ink"][0])

    # Luminous pouring teal-emerald spring cascades, foam splashes & rune glow AFTER outlining
    c.vline(23, 7, 13, wh[6])
    # Four enchanted water streams pouring from upper dish into lower pool
    for sx in (18, 21, 26, 29):
        c.vline(sx, 16, 27, fl[6] if sx < 24 else fl[5])
        c.px(sx, 16, wh[6])
        c.px(sx, 27, wh[6])
        c.px(sx - 1, 28, gl[6])
        c.px(sx + 1, 28, fl[6])
    # Pool surface shimmer ripples
    c.hline(12, 16, 27, fl[6])
    c.hline(31, 35, 29, fl[5])
    c.hline(19, 28, 31, wh[6])
    # Front basin rune mark
    c.hline(21, 26, 38, fl[5])
    c.px(23, 38, wh[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w03-ast-alt", 4, 3, "Class B", make_ast_alt),
    ("sn-w03-ast-arm", 3, 3, "Class A", make_ast_arm),
    ("sn-w03-ast-rng", 4, 4, "Class A", make_ast_rng),
    ("sn-w03-ast-cmp", 3, 3, "Class B (decal)", make_ast_cmp),
    ("sn-w03-ast-sun", 2, 2, "Class B", make_ast_sun),
    ("sn-w03-ast-bwl", 2, 2, "Class B", make_ast_bwl),
    ("sn-w03-ast-obe", 2, 4, "Class A", make_ast_obe),
    ("sn-w03-ast-chk", 2, 2, "Class B", make_ast_chk),
    ("sn-w03-ast-cnd", 3, 3, "Class A", make_ast_cnd),
    ("sn-w03-ast-fnt", 3, 3, "Class B", make_ast_fnt),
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
    cell_w, cell_h = 336, 420
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (14, 22, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN03 Glacier Aurora Runes - Batch sn03_b04 Aurora Astronomical Altars & Astrolabes (4x QA | snow-north.json)",
        fill=(228, 240, 252, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(22, 32, 48, 255),
            outline=(58, 78, 104, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 312
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (34, 46, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(44, 58, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 84, 110, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 84, 110, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(92, 118, 148, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(30, 42, 60, 255), outline=(96, 124, 156, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(230, 242, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 28), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(156, 180, 206, 255))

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

    verify_against_catalog("sn03_b04", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
