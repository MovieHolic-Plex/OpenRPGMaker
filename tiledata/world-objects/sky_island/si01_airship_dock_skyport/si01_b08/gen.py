#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI01 batch si01_b08.

Slug: si01_airship_dock_skyport / Batch: si01_b08
Title: 풍력 발전 풍차·바람 포집 돛·빗물 집수기·구름 응축기 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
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
# 1. si-w01-wnd-mil (4x5 = 64x80, Class A)
# Sleek white-stone and timber sky-windmill crowned with four broad cream canvas sails.
# ---------------------------------------------------------------------------
def make_wnd_mil() -> Canvas:
    c = Canvas(4, 5)  # 64x80
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]

    # Octagonal white-marble & stone plinth base (3/4 view y=66..76, x=14..49)
    c.chamfer_rect(13, 66, 50, 76, 3, wh[3])
    c.chamfer_rect(14, 66, 49, 73, 3, wh[5])
    c.hline(16, 47, 66, wh[6])

    # Tapered cylindrical white-marble windmill tower (y=26..68, x=17..46 -> 21..42)
    for y in range(26, 68):
        t = (y - 26) / 42.0
        half_w = int(round(10.5 + t * 4.5))
        x0, x1 = 31 - half_w, 32 + half_w
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, x1 - x0)
            if rel < 0.25:
                col = wh[6]
            elif rel < 0.65:
                col = wh[5]
            elif rel < 0.85:
                col = wh[4]
            else:
                col = cw[2]
            c.px(x, y, col)
        # Masonry course lines every 7px
        if (y - 26) % 7 == 0:
            c.hline(x0 + 1, x1 - 1, y, cw[3])

    # Timber & brass balcony gallery around mid-tower (y=46..50, x=14..49)
    c.hline(14, 49, 49, fw[3])
    c.hline(14, 49, 48, cd[5])
    c.hline(15, 48, 45, ch[5])
    for rx in range(16, 49, 4):
        c.vline(rx, 45, 48, ch[4])

    # Arched cedar entrance door at base & tall narrow lancet window
    c.chamfer_rect(28, 60, 35, 72, 2, fw[2])
    c.rect(29, 62, 34, 72, fw[3])
    c.hline(27, 36, 73, wh[6])  # doorstep
    c.px(33, 67, yl[5])
    c.rect(30, 38, 33, 43, bl[2])
    c.px(31, 39, tl[4])

    # Domed azure-tile cap roof atop tower (y=15..27, x=19..44)
    c.ellipse(31.5, 24.0, 12.0, 7.5, bl[3])
    c.ellipse(31.0, 23.0, 10.5, 6.5, bl[4])
    c.ellipse(29.5, 21.0, 7.0, 4.2, bl[5])
    c.hline(19, 44, 26, ch[5])  # brass cornice ring
    c.rect(30, 14, 33, 16, yl[5])  # roof finial

    # Diagonal X-oriented four broad cream-canvas & cedar windmill sails (hub at cx=31.5, cy=28.0)
    hx, hy = 31.5, 28.0
    arm_dirs = [(-1, -1), (1, -1), (-1, 1), (1, 1)]
    for dx_s, dy_s in arm_dirs:
        # Broad cream canvas sail rectangle offset slightly from wooden spar
        ex = hx + dx_s * 23.0
        ey = hy + dy_s * 22.0
        # Perpendicular offset vector for broad canvas vane
        px_v = -dy_s * 5.2
        py_v = dx_s * 5.2
        sx0 = hx + dx_s * 5.0
        sy0 = hy + dy_s * 5.0
        pts = [
            (sx0, sy0),
            (ex, ey),
            (ex + px_v, ey + py_v),
            (sx0 + px_v, sy0 + py_v),
        ]
        c.poly(pts, yl[5] if dy_s < 0 else yl[4])
        # Sky-blue accent stripe near sail tip
        tip_pts = [
            (hx + dx_s * 18.0, hy + dy_s * 17.2),
            (ex, ey),
            (ex + px_v, ey + py_v),
            (hx + dx_s * 18.0 + px_v, hy + dy_s * 17.2 + py_v),
        ]
        c.poly(tip_pts, bl[4])
        # Cedar main spar & cross-ribs
        c.line(int(hx), int(hy), int(ex), int(ey), fw[2])
        c.line(int(hx) + 1, int(hy), int(ex) + 1, int(ey), fw[4])
        for step_t in (0.35, 0.60, 0.85):
            rx0 = int(round(hx + dx_s * 23.0 * step_t))
            ry0 = int(round(hy + dy_s * 22.0 * step_t))
            c.line(rx0, ry0, int(round(rx0 + px_v)), int(round(ry0 + py_v)), cd[4])

    # Central brass rotor boss with glowing cyan wind-core
    c.ellipse(hx, hy, 4.2, 4.2, ch[4])
    c.ellipse(hx, hy, 2.8, 2.8, yl[5])
    c.rect(31, 27, 32, 29, tl[4])

    c.outline_silhouette(ink[0], 1, 1, 62, 77)
    c.px(31, 28, tl[5])
    c.px(32, 28, wh[6])
    c.shadow_under(14, 49, 77, 78, ink[2])
    return c


# ---------------------------------------------------------------------------
# 2. si-w01-wnd-cnd (3x4 = 48x64, Class A)
# Tall copper-mesh and brass cloud-catcher frame dripping pure cyan water into a stone cistern.
# ---------------------------------------------------------------------------
def make_wnd_cnd() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    bl = R["blue"]

    # White-marble stone cistern basin at base (3/4 open tank y=44..60, x=6..41)
    c.chamfer_rect(6, 44, 41, 60, 2, wh[3])
    c.chamfer_rect(7, 44, 40, 52, 2, wh[6])  # top rim plane
    # Brimming cyan sky-water surface inside cistern (y=46..51, x=9..38)
    c.rect(9, 46, 38, 50, tl[3])
    c.rect(10, 47, 37, 49, tl[4])
    c.hline(12, 26, 47, gl[6])
    # Front marble wall fluting & brass drain tap (y=52..59)
    c.rect(8, 53, 39, 58, wh[4])
    for fx in range(11, 38, 5):
        c.vline(fx, 53, 58, cw[2])
    c.rect(22, 54, 25, 57, ch[5])
    c.px(23, 55, yl[5])

    # Copper-and-brass collector funnel beneath condenser mesh (y=34..42, x=11..36)
    c.poly([(11, 34), (36, 34), (27, 41), (20, 41)], ch[4])
    c.hline(11, 36, 34, yl[4])
    c.rect(22, 41, 25, 45, ch[5])

    # Tall arched brass & copper-mesh cloud-catcher frame (y=5..34, x=9..38)
    c.rect(9, 8, 11, 45, ch[4])
    c.vline(9, 8, 45, yl[4])
    c.rect(36, 8, 38, 45, ch[4])
    c.vline(36, 8, 45, yl[4])
    # Arched top crown with wind-scoop fins (y=4..9, x=9..38)
    c.chamfer_rect(9, 4, 38, 9, 3, ch[5])
    c.hline(13, 34, 4, yl[5])
    c.rect(22, 2, 25, 4, yl[5])

    # Fine copper condensation mesh lattice inside frame (x=12..35, y=9..33)
    for my in range(9, 34):
        for mx in range(12, 36):
            if (mx + my) % 2 == 0:
                c.px(mx, my, og[3] if mx < 24 else ch[4])
            elif (mx % 4 == 0) or (my % 4 == 0):
                c.px(mx, my, gl[5])

    # Sparkling condensed cyan cloud-dew droplets on mesh & falling into basin
    for dx, dy in ((16, 14), (23, 12), (29, 17), (19, 23), (27, 26), (22, 30), (23, 46), (25, 48)):
        c.px(dx, dy, tl[5])
        c.px(dx, dy - 1, wh[6])

    c.outline_silhouette(ink[0], 4, 1, 43, 61)
    # Bright water ripples & droplet sparkles AFTER outline
    c.hline(20, 27, 48, tl[5])
    c.px(23, 48, wh[6])
    c.shadow_under(7, 40, 61, 62, ink[2])
    return c


# ---------------------------------------------------------------------------
# 3. si-w01-wnd-sal (2x4 = 32x64, Class A)
# Slender brass-and-wood vertical Savonius wind turbine spinning sky-blue sail scoops.
# ---------------------------------------------------------------------------
def make_wnd_sal() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    fw = R["floorwood"]
    tl = R["teal"]

    # Marble & brass octagonal bearing pedestal at bottom (y=50..60, x=6..25)
    c.chamfer_rect(6, 51, 25, 60, 2, wh[3])
    c.chamfer_rect(7, 51, 24, 56, 2, wh[5])
    c.hline(8, 23, 51, wh[6])
    c.rect(11, 48, 20, 52, ch[4])
    c.hline(12, 19, 48, yl[5])

    # Central vertical brass rotor axle (x=15..16, y=5..48)
    c.rect(15, 5, 16, 48, ch[5])
    c.vline(15, 5, 48, yl[5])
    c.rect(14, 3, 17, 5, og[5])  # top bearing finial

    # Outer slender brass support cage hoops (top y=9, mid y=28, low y=46)
    for hy in (9, 28, 46):
        c.hline(7, 24, hy, ch[5])
        c.hline(8, 23, hy - 1, yl[4])

    # Two helical tiers of curved sky-blue & cream Savonius wind-scoop sails
    # Upper tier (y=10..27): left scoop convex/lit, right scoop concave/shaded
    c.chamfer_rect(6, 10, 14, 27, 2, bl[4])
    c.rect(7, 11, 12, 26, bl[5])
    c.vline(8, 12, 25, wh[6])  # cream sail reinforcement stripe
    c.chamfer_rect(17, 10, 25, 27, 2, bl[2])
    c.rect(18, 11, 23, 26, bl[3])
    c.vline(22, 12, 25, cw[4])

    # Lower tier (y=29..45): reversed phase for dynamic helical twist!
    c.chamfer_rect(7, 29, 14, 45, 2, bl[3])
    c.rect(8, 30, 13, 44, bl[2])
    c.vline(9, 31, 43, cw[4])
    c.chamfer_rect(17, 29, 25, 45, 2, bl[4])
    c.rect(18, 30, 23, 44, bl[5])
    c.vline(21, 31, 43, wh[6])

    # Glowing cyan dynamo indicator ring on pedestal collar
    c.hline(13, 18, 50, tl[4])

    c.outline_silhouette(ink[0], 4, 1, 27, 61)
    c.hline(14, 17, 50, tl[5])
    c.shadow_under(7, 24, 61, 62, ink[2])
    return c


# ---------------------------------------------------------------------------
# 4. si-w01-wnd-trn (3x2 = 48x32, Class B)
# Stout stone-mounted brass bevel-gear housing transferring windmill shaft power.
# ---------------------------------------------------------------------------
def make_wnd_trn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    st_m = R["steel"]
    tl = R["teal"]

    # Heavy bolted white-stone & slate machine bedplate (3/4 top plane y=18..28, x=4..43)
    c.chamfer_rect(4, 18, 43, 28, 2, wh[3])
    c.chamfer_rect(5, 18, 42, 24, 2, wh[5])
    c.hline(7, 40, 18, wh[6])
    for bx in (8, 23, 39):
        c.px(bx, 20, st_m[3])
        c.px(bx, 26, st_m[2])

    # Horizontal steel & brass drive shaft running left-to-right (y=12..15, x=3..44)
    c.rect(3, 12, 44, 15, st_m[4])
    c.hline(3, 44, 12, st_m[6])
    c.hline(3, 44, 15, st_m[2])
    # Flanged shaft couplings at ends
    for fx in (5, 40):
        c.rect(fx, 10, fx + 2, 17, ch[5])
        c.vline(fx, 10, 17, yl[5])

    # Vertical input shaft entering from top (x=22..25, y=3..11)
    c.rect(22, 3, 25, 11, st_m[4])
    c.vline(22, 3, 11, st_m[6])
    c.hline(20, 27, 4, ch[5])

    # Central stout brass bevel-gear housing with open inspection window showing meshing golden gears (x=14..33, y=7..23)
    c.chamfer_rect(14, 7, 33, 23, 3, ch[4])
    c.chamfer_rect(15, 7, 32, 14, 2, ch[6])
    c.hline(17, 30, 7, yl[5])

    # Open gear window showing bevel teeth & cyan tachometer gauge (x=17..30, y=11..20)
    c.rect(17, 11, 30, 20, st[1])
    # Horizontal crown bevel gear teeth
    c.rect(18, 12, 29, 14, og[4])
    for gx in range(19, 29, 2):
        c.px(gx, 12, yl[5])
    # Meshing right-angle pinion gear below
    c.rect(20, 15, 27, 19, ch[6])
    for gx in range(21, 27, 2):
        c.px(gx, 16, yl[5])

    # Small cyan pressure/RPM sight glass on right housing cheek
    c.rect(31, 13, 32, 16, tl[4])

    c.outline_silhouette(ink[0], 1, 1, 46, 29)
    c.px(31, 14, tl[5])
    c.shadow_under(5, 42, 29, 30, ink[2])
    return c


# ---------------------------------------------------------------------------
# 5. si-w01-wnd-cst (3x2 = 48x32, Class B)
# Clean white-marble rainwater reservoir brimming with crystal-clear cyan sky-water.
# ---------------------------------------------------------------------------
def make_wnd_cst() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    gl = R["glass"]
    bl = R["blue"]
    ch = R["cha"]
    yl = R["yellow"]

    # Stepped white-marble reservoir basin (3/4 top rim y=6..18, front carved wall y=18..28, x=4..43)
    c.chamfer_rect(4, 6, 43, 28, 3, wh[3])
    c.chamfer_rect(5, 6, 42, 18, 3, wh[6])  # broad sunlit marble rim

    # Brimming crystal-clear cyan sky-water pool inside rim (x=8..39, y=8..16)
    c.chamfer_rect(8, 8, 39, 16, 2, bl[3])  # inner submerged marble shadow lip
    c.chamfer_rect(8, 9, 39, 16, 2, tl[3])
    c.chamfer_rect(9, 10, 38, 15, 1, tl[4])
    # Shimmering surface highlights & concentric water ripple
    c.ellipse_ring(23.5, 12.5, 6.5, 2.2, gl[6], 32)
    c.hline(12, 18, 11, gl[6])
    c.hline(29, 35, 14, tl[5])

    # Brass inlet spout at back-center pouring sky-water into reservoir (x=22..25, y=3..11)
    c.rect(21, 3, 26, 7, ch[5])
    c.hline(22, 25, 3, yl[5])
    c.rect(23, 7, 24, 12, gl[6])

    # Carved front elevation of marble reservoir with fluted panels & brass overflow valve (y=19..27)
    c.hline(6, 41, 18, cw[3])
    for px0 in (9, 19, 29):
        c.rect(px0, 20, px0 + 8, 25, wh[4])
        c.hline(px0, px0 + 8, 20, cw[2])
        c.hline(px0, px0 + 8, 25, wh[5])
    # Gold winged medallion & brass valve wheel at center front
    c.rect(22, 21, 25, 24, ch[5])
    c.px(23, 22, yl[5])

    c.outline_silhouette(ink[0], 2, 1, 45, 29)
    c.px(23, 12, wh[6])
    c.px(24, 10, tl[5])
    c.shadow_under(6, 41, 29, 30, ink[2])
    return c


# ---------------------------------------------------------------------------
# 6. si-w01-wnd-pmp (2x3 = 32x48, Class A)
# Ornate brass wind-driven water pump pouring sparkling water into a trough.
# ---------------------------------------------------------------------------
def make_wnd_pmp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    bl = R["blue"]

    # White-marble water trough on right-front (x=11..28, y=33..44)
    c.chamfer_rect(11, 33, 28, 44, 2, wh[3])
    c.chamfer_rect(12, 33, 27, 39, 1, wh[6])
    c.rect(14, 35, 25, 38, tl[4])
    c.hline(15, 23, 36, gl[6])
    c.rect(13, 40, 26, 43, wh[4])

    # Brass pump column standing on marble plinth on left (x=5..12, y=14..44)
    c.rect(4, 39, 12, 44, wh[4])
    c.hline(5, 11, 39, wh[6])
    c.rect(6, 15, 10, 39, ch[4])
    c.vline(7, 15, 39, yl[4])
    c.vline(8, 15, 39, og[5])
    # Flanged brass collars
    for cy in (19, 29, 37):
        c.hline(5, 11, cy, ch[6])

    # Curved gooseneck brass spout pouring sparkling cyan stream into trough (x=11..19, y=23..36)
    c.hline(11, 18, 24, yl[5])
    c.hline(11, 19, 25, ch[5])
    c.rect(17, 25, 19, 27, ch[5])
    # Falling water stream & splash
    c.vline(18, 28, 36, tl[5])
    c.vline(17, 29, 36, gl[6])
    c.px(16, 35, wh[6])
    c.px(20, 35, wh[6])

    # Mini multi-blade brass wind-rotor wheel driving pump crank at top (center x=8.5, y=9.5)
    c.ellipse_ring(8.5, 9.5, 5.5, 5.5, ch[5], 36)
    for ang_deg in range(0, 360, 45):
        rad = math.radians(ang_deg)
        x1 = int(round(8.5 + 5.0 * math.cos(rad)))
        y1 = int(round(9.5 + 5.0 * math.sin(rad)))
        c.line(8, 9, x1, y1, yl[5] if y1 <= 9 else bl[4])
    c.rect(7, 8, 10, 11, og[5])

    c.outline_silhouette(ink[0], 1, 2, 30, 45)
    c.px(18, 31, wh[6])
    c.px(18, 36, tl[5])
    c.shadow_under(4, 28, 45, 46, ink[2])
    return c


# ---------------------------------------------------------------------------
# 7. si-w01-wnd-sol (3x3 = 48x48, Class A)
# Tilted gilded-brass parabolic sun-mirror focusing golden light onto a central crystal.
# ---------------------------------------------------------------------------
def make_wnd_sol() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]

    # Carved white-marble turntable base & brass elevation yoke (y=34..44, x=11..36)
    c.ellipse(23.5, 41.0, 12.0, 3.8, wh[3])
    c.ellipse(23.5, 40.0, 10.5, 3.0, wh[5])
    c.hline(16, 31, 39, wh[6])
    # Brass fork arms supporting dish trunnions
    c.rect(21, 31, 26, 39, ch[4])
    c.line(11, 24, 21, 35, ch[5])
    c.line(36, 24, 26, 35, ch[5])

    # Tilted parabolic gilded-brass sun-mirror dish (3/4 elliptical bowl cx=23.5, cy=20.0, rx=16.5, ry=13.0)
    cx_m, cy_m = 23.5, 20.0
    rx_m, ry_m = 16.5, 13.0
    for y in range(6, 34):
        for x in range(6, 42):
            dx = (x - cx_m) / rx_m
            dy = (y - cy_m) / ry_m
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 > 0.84:
                    col = ch[5] if (dx + dy) > 0 else yl[5]  # outer rim bezel
                else:
                    # Concave parabolic shading: inner reflection brighter toward focal glow
                    spec = dx * 0.6 + dy * 0.6
                    if r2 < 0.18:
                        col = wh[6]
                    elif spec > 0.15:
                        col = yl[5]
                    elif spec > -0.25:
                        col = og[5]
                    else:
                        col = og[4]
                c.px(x, y, col)

    # Radial mirror facet ribs
    for ang_d in (30, 90, 150, 210, 270, 330):
        rad = math.radians(ang_d)
        c.line(
            int(round(cx_m + 4 * math.cos(rad))),
            int(round(cy_m + 3 * math.sin(rad))),
            int(round(cx_m + 14 * math.cos(rad))),
            int(round(cy_m + 11 * math.sin(rad))),
            ch[5],
        )

    # Tripod focal struts converging on suspended cyan-gold focus crystal (focal point x=23..24, y=13..16)
    c.line(11, 14, 22, 14, ch[4])
    c.line(36, 14, 25, 14, ch[4])
    c.line(23, 30, 23, 17, ch[4])
    # Suspended collector crystal
    c.rect(22, 12, 25, 17, tl[4])
    c.rect(23, 13, 24, 16, tl[5])

    c.outline_silhouette(ink[0], 4, 4, 43, 45)
    # Focused golden-white sunbeam & crystal core AFTER outline
    c.px(23, 14, wh[6])
    c.px(24, 14, yl[5])
    c.px(23, 11, yl[5])
    c.shadow_ellipse(23.5, 44.5, 13.0, 2.2, ink[2])
    return c


# ---------------------------------------------------------------------------
# 8. si-w01-wnd-bat (3x2 = 48x32, Class B)
# Rack of four upright glowing cyan crystal energy capacitors framed in copper.
# ---------------------------------------------------------------------------
def make_wnd_bat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    wh = R["white"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    st = R["steel"]

    # Heavy stone & copper busbar base rack (3/4 platform y=22..28, x=4..43)
    c.chamfer_rect(4, 22, 43, 28, 2, st[2])
    c.rect(5, 22, 42, 25, st[4])
    c.hline(6, 41, 22, wh[4])
    # Copper busbar rail across front
    c.hline(6, 41, 26, og[3])
    c.hline(6, 41, 25, ch[6])

    # Four upright glowing cyan crystal capacitor cylinders (x=7..13, 16..22, 25..31, 34..40; y=5..23)
    cap_xs = (7, 16, 25, 34)
    for cx0 in cap_xs:
        # Bottom copper socket
        c.rect(cx0, 19, cx0 + 6, 23, ch[4])
        c.hline(cx0, cx0 + 6, 19, og[4])
        # Glowing cyan crystal glass cylinder body (y=8..18)
        c.rect(cx0 + 1, 8, cx0 + 5, 18, tl[3])
        c.rect(cx0 + 2, 8, cx0 + 4, 18, tl[4])
        c.vline(cx0 + 2, 9, 17, tl[5])
        c.vline(cx0 + 1, 9, 17, gl[6])  # glass reflection
        # Mid copper clamp band
        c.hline(cx0 + 1, cx0 + 5, 13, ch[5])
        # Top copper cap & brass terminal post (y=4..8)
        c.rect(cx0, 6, cx0 + 6, 8, ch[5])
        c.hline(cx0 + 1, cx0 + 5, 6, yl[5])
        c.rect(cx0 + 2, 4, cx0 + 4, 6, yl[5])

    # Overhead copper jumper busbar linking all 4 terminals
    c.hline(9, 38, 5, og[4])
    c.hline(9, 38, 4, yl[5])

    c.outline_silhouette(ink[0], 2, 2, 45, 29)
    # Radiant capacitor charge cores AFTER outline
    for cx0 in cap_xs:
        c.px(cx0 + 3, 10, wh[6])
        c.px(cx0 + 3, 16, tl[5])
    c.shadow_under(5, 42, 29, 30, ink[2])
    return c


# ---------------------------------------------------------------------------
# 9. si-w01-wnd-pip (3x2 = 48x32, Class B)
# Arched overhead brass conduit pipe carrying glowing blue aether tubing between posts.
# ---------------------------------------------------------------------------
def make_wnd_pip() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    bl = R["blue"]

    # Twin white-marble anchor stanchion bases left & right (x=4..12 and x=35..43, y=20..28)
    for bx0 in (4, 35):
        c.chamfer_rect(bx0, 21, bx0 + 8, 28, 1, wh[3])
        c.rect(bx0 + 1, 21, bx0 + 7, 24, wh[5])
        c.hline(bx0 + 2, bx0 + 6, 21, wh[6])
        # Vertical brass riser column (x=bx0+2..bx0+6, y=9..22)
        c.rect(bx0 + 2, 9, bx0 + 6, 22, ch[4])
        c.vline(bx0 + 3, 9, 22, yl[4])
        c.hline(bx0 + 1, bx0 + 7, 15, ch[6])  # bolted flange

    # Arched overhead brass conduit bridge & glowing cyan-blue glass aether tube (x=8..39, y=4..12)
    # Upper brass structural arch pipe (y=4..7)
    c.chamfer_rect(7, 4, 40, 8, 2, ch[5])
    c.hline(10, 37, 4, yl[5])
    c.hline(9, 38, 5, og[5])

    # Suspended glass & glowing blue-cyan aether conduit beneath arch (y=9..12, x=10..37)
    c.rect(10, 9, 37, 12, bl[4])
    c.hline(10, 37, 10, tl[4])
    c.hline(10, 37, 11, tl[5])
    # Brass clamp rings along conduit + central pressure dial
    for rx in (14, 23, 33):
        c.rect(rx, 7, rx + 1, 13, ch[5])
        c.px(rx, 8, yl[5])
    # Central round brass pressure gauge (x=22..25, y=3..6)
    c.rect(22, 2, 25, 5, yl[5])
    c.rect(23, 3, 24, 4, wh[6])

    c.outline_silhouette(ink[0], 2, 0, 45, 29)
    # Bright flowing aether core pixels AFTER outline
    for gx in (12, 18, 28, 35):
        c.px(gx, 10, wh[6])
    c.shadow_under(4, 13, 29, 30, ink[2])
    c.shadow_under(34, 43, 29, 30, ink[2])
    return c


# ---------------------------------------------------------------------------
# 10. si-w01-wnd-van (2x3 = 32x48, Class A)
# Ornamental gilded wing-shaped weathervane perched atop a carved marble finial.
# ---------------------------------------------------------------------------
def make_wnd_van() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    bl = R["blue"]
    tl = R["teal"]

    # Carved fluted white-marble finial pedestal (y=28..44, x=9..22)
    c.chamfer_rect(8, 39, 23, 44, 1, wh[3])
    c.rect(9, 39, 22, 41, wh[5])
    c.hline(10, 21, 39, wh[6])
    # Urn-shaped marble shaft (y=27..39, x=11..20)
    c.chamfer_rect(11, 29, 20, 39, 2, wh[4])
    c.rect(12, 30, 15, 38, wh[6])
    c.vline(18, 30, 38, cw[2])
    c.hline(10, 21, 28, yl[4])  # gold collar

    # Slender brass mast & N/E/S/W cardinal cross-arms (y=6..28, center x=15..16)
    c.rect(15, 6, 16, 28, ch[5])
    c.vline(15, 6, 28, yl[5])
    # Cardinal direction crossbars (y=21..23)
    c.hline(8, 23, 22, ch[5])
    c.hline(11, 20, 20, yl[4])
    c.px(7, 22, yl[5])
    c.px(24, 22, yl[5])

    # Ornamental gilded airship-wing weathervane pointer (y=7..16, x=5..26)
    # Arrowhead pointing left (x=5..14, y=11..13)
    c.hline(5, 25, 12, og[5])
    c.hline(6, 24, 11, yl[5])
    c.poly([(5, 12), (9, 9), (9, 15)], yl[5])
    # Swept golden feathered wing tail on right (x=16..27, y=6..15)
    c.poly([(16, 12), (26, 6), (24, 13), (17, 14)], og[4])
    c.line(17, 11, 25, 6, yl[5])
    c.line(18, 12, 26, 8, wh[6])  # bright feather edge
    c.line(18, 13, 25, 11, yl[4])

    # Small cyan aether wind-gem in brass globe hub
    c.rect(14, 11, 17, 13, ch[6])
    c.px(15, 12, tl[4])
    c.px(15, 4, yl[5])

    c.outline_silhouette(ink[0], 3, 2, 28, 45)
    c.px(15, 12, tl[5])
    c.shadow_under(8, 23, 45, 46, ink[2])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w01-wnd-mil", 4, 5, "A", make_wnd_mil),
    ("si-w01-wnd-cnd", 3, 4, "A", make_wnd_cnd),
    ("si-w01-wnd-sal", 2, 4, "A", make_wnd_sal),
    ("si-w01-wnd-trn", 3, 2, "B", make_wnd_trn),
    ("si-w01-wnd-cst", 3, 2, "B", make_wnd_cst),
    ("si-w01-wnd-pmp", 2, 3, "A", make_wnd_pmp),
    ("si-w01-wnd-sol", 3, 3, "A", make_wnd_sol),
    ("si-w01-wnd-bat", 3, 2, "B", make_wnd_bat),
    ("si-w01-wnd-pip", 3, 2, "B", make_wnd_pip),
    ("si-w01-wnd-van", 2, 3, "A", make_wnd_van),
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
    cell_w, cell_h = 340, 444
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 26, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI01 Airship Dock Skyport - Batch si01_b08 Windmills & Cloud Condensers (4x QA | sky-island.json)",
        fill=(236, 244, 252, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 38, 54, 255),
            outline=(70, 90, 116, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 54, 72, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 68, 88, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(76, 94, 118, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(76, 94, 118, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(110, 134, 164, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 48, 66, 255), outline=(116, 140, 170, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 245, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(166, 188, 212, 255))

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

    verify_against_catalog("si01_b08", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
