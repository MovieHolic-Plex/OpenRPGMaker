#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI02 batch si02_b06.

Slug: si02_celeste_sanctuary_ruins / Batch: si02_b06
Title: 구름 샘 분수·성수 반·무지개 프리즘 수조·대리석 수로 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left sunlit)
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


def draw_marble_cylinder_front(c: Canvas, cx: float, y_top: int, y_bot: int, rx: float, wh: list[RGBA], cw: list[RGBA]) -> None:
    """Shade a 3/4 elliptical marble basin wall with sunlit left-center and cool shadow right."""
    x_min = int(math.ceil(cx - rx))
    x_max = int(math.floor(cx + rx))
    for x in range(x_min, x_max + 1):
        nx = (x - cx) / max(rx, 1.0)
        sag = int(round(math.sqrt(max(0.0, 1.0 - nx * nx)) * (rx * 0.36)))
        yt = y_top + sag
        yb = y_bot + sag
        if nx < -0.55:
            col = cw[2]
        elif nx < -0.15:
            col = wh[5]
        elif nx < 0.25:
            col = wh[4]
        elif nx < 0.62:
            col = cw[3]
        else:
            col = cw[1]
        c.vline(x, yt, yb, col)
        c.px(x, yb, cw[0])


# ---------------------------------------------------------------------------
# 1. si-w02-fnt-gnt (4x4 = 64x64, Class A)
# Grand three-tier white-marble plaza fountain cascading sparkling cyan water and sunlit foam.
# ---------------------------------------------------------------------------
def make_fnt_gnt() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    bl = R["blue"]
    gl = R["glass"]
    ink = R["ink"]

    cx = 31.5
    # Stepped octagonal-round plinth shadow & base (cy=48, rx=28, ry=11)
    c.ellipse(cx, 50.0, 28.5, 10.5, st[2])
    c.ellipse(cx, 49.0, 27.5, 10.0, wh[3])
    c.ellipse_ring(cx, 49.0, 27.5, 10.0, wh[5])

    # Tier 1 lower grand marble basin wall & top plane (cy=43, rx=25, ry=9.5)
    draw_marble_cylinder_front(c, cx, 42, 48, 25.0, wh, cw)
    # Fluted carving & gold rosettes along front apron
    for fx in range(11, 53, 5):
        nx = (fx - cx) / 25.0
        sag = int(round(math.sqrt(max(0.0, 1.0 - nx * nx)) * 9.0))
        c.vline(fx, 43 + sag, 47 + sag, cw[1])
    for rx_pos in (18, 31, 45):
        nx = (rx_pos - cx) / 25.0
        sag = int(round(math.sqrt(max(0.0, 1.0 - nx * nx)) * 9.0))
        c.px(rx_pos, 45 + sag, og[4])
        c.px(rx_pos + 1, 45 + sag, yl[4])

    # Lower basin top marble rim
    c.ellipse(cx, 42.0, 25.5, 9.5, wh[2])
    c.ellipse(cx, 41.5, 25.0, 9.0, wh[5])
    c.ellipse(cx, 41.5, 23.0, 7.8, og[4])
    c.ellipse(cx, 41.8, 22.0, 7.2, bl[3])
    c.ellipse(cx, 42.0, 20.5, 6.6, tl[3])
    c.ellipse(cx, 41.8, 17.5, 5.5, tl[4])
    # Sunlit concentric ripples in lower pool
    c.ellipse_ring(cx, 42.0, 19.0, 6.0, tl[5], 80)
    c.ellipse_ring(cx, 42.0, 14.5, 4.6, wh[6], 64)

    # Central lower marble pedestal column (x=26..37, y=28..42)
    c.rect(26, 29, 37, 42, cw[2])
    c.rect(27, 29, 35, 42, wh[4])
    c.rect(28, 29, 31, 42, wh[5])
    c.hline(26, 37, 39, og[3])

    # Tier 2 middle scalloped marble bowl (cy=26, rx=15.5, ry=5.8)
    draw_marble_cylinder_front(c, cx, 26, 30, 15.0, wh, cw)
    c.ellipse(cx, 26.0, 16.0, 5.8, wh[5])
    c.ellipse(cx, 25.8, 14.2, 4.8, og[4])
    c.ellipse(cx, 26.0, 13.2, 4.3, tl[3])
    c.ellipse(cx, 26.0, 11.0, 3.5, tl[4])

    # Waterfalls cascading from Tier 2 down into Tier 1 pool
    for wx in (18, 21, 25, 29, 34, 38, 42, 45):
        nx = (wx - cx) / 14.5
        sag = int(round(math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx))) * 5.0))
        y_start = 27 + sag
        y_end = 40 + int(sag * 0.7)
        col_w = tl[5] if wx % 2 == 0 else gl[6]
        c.vline(wx, y_start, y_end, col_w)
        if wx in (21, 29, 38, 42):
            c.vline(wx + 1, y_start + 1, y_end, tl[3])
        # Sunlit foam crown at splash line
        c.px(wx, y_end, wh[6])
        c.px(wx - 1, y_end + 1, wh[5])
        c.px(wx + 1, y_end + 1, tl[5])

    # Upper pedestal column (x=28..35, y=15..26)
    c.rect(28, 16, 35, 26, cw[2])
    c.rect(29, 16, 33, 26, wh[5])
    c.hline(28, 35, 23, og[4])

    # Tier 3 upper bowl (cy=14, rx=9.0, ry=3.4)
    draw_marble_cylinder_front(c, cx, 14, 17, 8.8, wh, cw)
    c.ellipse(cx, 14.0, 9.2, 3.5, wh[6])
    c.ellipse(cx, 14.0, 7.6, 2.6, tl[4])
    c.ellipse(cx, 14.0, 5.5, 1.9, tl[5])

    # Waterfalls from Tier 3 into Tier 2
    for wx in (24, 27, 31, 35, 39):
        c.vline(wx, 16, 25, tl[5] if wx % 2 == 1 else wh[6])
        c.px(wx, 25, wh[6])
        c.px(wx + 1, 25, tl[5])

    # Golden winged finial & top fountain plume (y=4..14)
    c.vline(31, 8, 14, og[3])
    c.vline(32, 8, 14, yl[4])
    c.px(30, 10, og[4])
    c.px(33, 10, og[5])
    c.px(31, 7, yl[5])
    c.px(32, 7, og[4])

    # Top arching water jet
    c.vline(31, 4, 7, wh[6])
    c.vline(32, 4, 7, tl[5])
    for dx, dy in ((-2, 5), (-3, 7), (-4, 10), (3, 5), (4, 7), (5, 10)):
        c.px(31 + dx, dy, tl[5] if abs(dx) > 2 else wh[6])
        c.px(31 + dx, dy + 1, gl[6])

    c.outline_silhouette(ink[1])

    # Sparkling mist droplets & sunlit water glints AFTER outlining
    for sx, sy, scol in (
        (14, 36, tl[5]), (49, 35, tl[5]), (23, 33, wh[6]), (40, 34, wh[6]),
        (26, 20, tl[5]), (37, 19, wh[6]), (27, 5, tl[5]), (36, 5, wh[6]),
        (16, 42, wh[6]), (46, 41, wh[6]), (31, 3, wh[6]),
    ):
        c.px(sx, sy, scol)
    return c


# ---------------------------------------------------------------------------
# 2. si-w02-fnt-wng (3x3 = 48x48, Class A)
# Carved marble wall fountain pouring bright turquoise water into a scalloped shell basin.
# ---------------------------------------------------------------------------
def make_fnt_wng() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    bl = R["blue"]
    ink = R["ink"]

    # Pedestal foot & plinth (y=36..44)
    c.chamfer_rect(14, 39, 33, 44, 2, cw[1])
    c.chamfer_rect(15, 38, 32, 43, 2, wh[4])
    c.hline(16, 31, 38, wh[5])
    c.rect(19, 34, 28, 39, cw[2])
    c.rect(20, 34, 26, 39, wh[4])
    c.vline(21, 34, 38, wh[5])

    # Arched white-marble wall backplate (x=10..37, y=4..32)
    c.rect(10, 14, 37, 32, cw[1])
    c.rect(11, 14, 36, 31, wh[4])
    c.ellipse(23.5, 14.0, 13.5, 10.0, cw[1])
    c.ellipse(23.5, 14.0, 12.5, 9.0, wh[4])
    c.ellipse(23.5, 14.0, 10.5, 7.2, wh[5])
    # Gold arch molding & side pilasters
    c.ellipse_ring(23.5, 14.0, 11.5, 8.0, og[4], 72)
    c.vline(11, 14, 30, wh[6])
    c.vline(12, 14, 30, og[4])
    c.vline(35, 14, 30, og[3])
    c.vline(36, 14, 30, cw[2])

    # Sculpted marble wings flanking central gilded lion spout
    for side in (-1, 1):
        bx = 23 + side * 4
        for tier, (wlen, wy) in enumerate(((7, 13), (6, 16), (5, 19), (3, 21))):
            x_end = bx + side * wlen
            c.hline(bx, x_end, wy, wh[6] if side < 0 else wh[5])
            c.hline(bx, x_end - side, wy + 1, cw[3] if tier % 2 == 0 else wh[3])

    # Gilded lion-head medallion spout (cx=23.5, cy=17)
    c.ellipse(23.5, 16.5, 4.2, 4.2, og[2])
    c.ellipse(23.5, 16.5, 3.2, 3.2, og[4])
    c.ellipse(23.5, 16.0, 2.2, 2.0, yl[4])
    c.px(22, 15, og[1])
    c.px(25, 15, og[1])
    c.hline(22, 25, 18, og[1])
    # Top golden sunburst crest on arch keystone
    c.ellipse(23.5, 6.0, 2.5, 2.2, og[4])
    c.px(23, 5, yl[5])
    c.px(24, 6, yl[4])

    # Projecting scalloped shell basin (cx=23.5, cy=30, rx=15.5, ry=6.0)
    draw_marble_cylinder_front(c, 23.5, 29, 34, 15.0, wh, cw)
    # Scallop ribs radiating across front of shell bowl
    for sx in (11, 15, 19, 23, 27, 31, 35):
        nx = (sx - 23.5) / 15.0
        sag = int(round(math.sqrt(max(0.0, 1.0 - nx * nx)) * 5.2))
        c.vline(sx, 30 + sag, 34 + sag, cr[3] if sx < 24 else cw[1])
        c.px(sx + 1, 31 + sag, wh[6] if sx < 24 else wh[4])

    c.ellipse(23.5, 29.0, 15.5, 5.5, wh[5])
    c.ellipse(23.5, 29.0, 13.5, 4.4, tl[2])
    c.ellipse(23.5, 29.2, 12.2, 3.8, tl[4])
    c.ellipse(23.5, 29.2, 8.5, 2.6, tl[5])

    # Pouring turquoise stream from lion mouth into shell basin
    c.rect(22, 19, 25, 29, tl[4])
    c.vline(23, 19, 29, tl[5])
    c.vline(24, 20, 29, wh[6])
    c.vline(25, 20, 28, bl[4])
    # Frothy white splash ring in basin
    c.ellipse_ring(23.5, 29.2, 5.0, 1.8, wh[6], 32)

    c.outline_silhouette(ink[1])

    # Sparkles & water mist AFTER outlining
    for sx, sy, col in ((19, 25, tl[5]), (28, 26, wh[6]), (16, 29, wh[6]), (31, 29, tl[5])):
        c.px(sx, sy, col)
    return c


# ---------------------------------------------------------------------------
# 3. si-w02-fnt-bth (3x2 = 48x32, Class B)
# Wide shallow circular marble reflection basin dotted with floating pale pink lotuses.
# ---------------------------------------------------------------------------
def make_fnt_bth() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    bl = R["blue"]
    gn = R["green"]
    pk = R["pink"]
    ink = R["ink"]

    cx = 23.5
    # Low carved plinth ring & shallow bowl front elevation (y=15..27)
    c.ellipse(cx, 20.5, 20.0, 7.8, cw[1])
    draw_marble_cylinder_front(c, cx, 15, 20, 20.0, wh, cw)
    # Gold inlay band around outer marble curb
    for x in range(5, 43):
        nx = (x - cx) / 20.0
        if abs(nx) <= 1.0:
            sag = int(round(math.sqrt(1.0 - nx * nx) * 7.2))
            c.px(x, 17 + sag, og[4] if nx < 0.2 else og[3])

    # Broad sunlit top marble rim (cy=14.5, rx=20.5, ry=8.2)
    c.ellipse(cx, 14.5, 20.5, 8.2, wh[5])
    c.ellipse_ring(cx, 14.5, 20.2, 8.0, wh[6], 96)
    c.ellipse(cx, 14.5, 18.0, 6.8, cw[2])
    # Calm mirror-like sky-azure reflection water
    c.ellipse(cx, 15.0, 17.4, 6.3, bl[3])
    c.ellipse(cx, 15.2, 15.8, 5.6, bl[4])
    c.ellipse(cx, 14.8, 12.5, 4.4, tl[4])
    # Subtle cloud/sky sheen across left water surface
    c.hline(11, 18, 13, bl[5])
    c.hline(13, 21, 12, tl[5])

    # Three emerald lotus pads + floating pale-pink lotus blossoms
    lotuses = [
        (15, 15, True),
        (26, 13, True),
        (32, 17, True),
        (21, 18, False),
    ]
    for lx, ly, has_flower in lotuses:
        c.ellipse(lx, ly + 1, 3.2, 1.6, gn[2])
        c.ellipse(lx, ly + 0.7, 2.6, 1.2, gn[4])
        c.px(lx - 1, ly, gn[5])
        if has_flower:
            # Outer pink petals
            for dx, dy in ((-2, 0), (2, 0), (-1, -1), (1, -1), (0, 1), (-1, 1), (1, 1)):
                c.px(lx + dx, ly + dy - 1, pk[4])
            # Inner bright petals & golden center
            c.px(lx - 1, ly - 1, pk[5])
            c.px(lx + 1, ly - 1, pk[5])
            c.px(lx, ly - 2, wh[6])
            c.px(lx, ly - 1, yl[5])

    c.outline_silhouette(ink[1])
    c.px(10, 15, wh[6])
    c.px(36, 14, tl[5])
    return c


# ---------------------------------------------------------------------------
# 4. si-w02-fnt-prs (3x3 = 48x48, Class B)
# Octagonal glass-and-marble pool cradling a glowing crystal prism shimmering in pastel hues.
# ---------------------------------------------------------------------------
def make_fnt_prs() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    bl = R["blue"]
    gl = R["glass"]
    pk = R["pink"]
    ink = R["ink"]

    # Octagonal 3/4 marble pool top & front glass-framed wall (x=5..42, y=20..43)
    # Front vertical wall (y=30..43)
    c.chamfer_rect(5, 22, 42, 43, 6, cw[1])
    c.chamfer_rect(6, 21, 41, 36, 6, wh[4])
    # Front faceted faces of octagon: left face (6..14), center face (15..32), right face (33..41)
    c.poly([(6, 30), (14, 35), (14, 42), (6, 37)], wh[4])
    c.poly([(15, 35), (32, 35), (32, 43), (15, 43)], cw[3])
    c.poly([(33, 35), (41, 30), (41, 37), (33, 42)], cw[1])

    # Translucent glass viewing windows set into front & side octagon walls!
    c.rect(17, 37, 30, 41, gl[3])
    c.rect(18, 37, 29, 40, tl[3])
    c.hline(18, 26, 38, tl[5])
    c.hline(17, 30, 36, og[4])
    c.hline(17, 30, 42, og[3])
    # Corner gilded pillars of the octagonal pool
    for px_x, py_y in ((5, 29), (14, 35), (32, 35), (41, 29)):
        c.rect(px_x, py_y, px_x + 1, py_y + 7, og[3])
        c.px(px_x, py_y, yl[5])

    # Top octagonal marble rim (y=19..35)
    outer_oct = [(14, 19), (33, 19), (42, 25), (42, 30), (33, 35), (14, 35), (5, 30), (5, 25)]
    inner_oct = [(16, 21), (31, 21), (39, 26), (39, 29), (31, 33), (16, 33), (8, 29), (8, 26)]
    c.poly(outer_oct, wh[5])
    c.line(14, 19, 33, 19, wh[6])
    c.line(5, 25, 14, 19, wh[6])
    c.poly(inner_oct, gl[4])

    # Pastel rainbow refraction bands shimmering across pool surface!
    c.poly([(16, 22), (22, 22), (18, 32), (10, 28)], tl[4])
    c.poly([(22, 22), (27, 22), (25, 32), (18, 32)], yl[4])
    c.poly([(27, 22), (32, 22), (35, 29), (25, 32)], pk[4])
    c.hline(13, 19, 26, tl[5])
    c.hline(20, 25, 27, yl[5])
    c.hline(26, 33, 27, pk[5])
    c.hline(16, 30, 30, bl[5])

    # Golden lotus cradle in pool center (cx=23.5, cy=26)
    c.ellipse(23.5, 26.5, 5.5, 2.3, og[3])
    c.ellipse(23.5, 26.0, 4.5, 1.8, yl[4])

    # Tall faceted glowing crystal prism hovering/cradled at center (x=19..28, y=5..25)
    # Left sunlit facet
    c.poly([(23, 5), (19, 12), (19, 21), (23, 25)], wh[6])
    c.poly([(23, 6), (20, 12), (20, 20), (23, 24)], tl[5])
    # Center front facet (pastel prism dispersion)
    c.poly([(23, 5), (25, 11), (25, 21), (23, 25)], gl[6])
    c.vline(24, 10, 15, yl[5])
    c.vline(24, 16, 21, pk[5])
    # Right shaded facet
    c.poly([(24, 5), (28, 12), (28, 21), (24, 25)], bl[4])
    c.vline(26, 11, 20, gl[5])
    # Crisp central crystal ridge
    c.vline(23, 5, 24, wh[6])

    c.outline_silhouette(ink[1])

    # Floating prism sparkles & rainbow glints AFTER outlining
    for sx, sy, col in (
        (16, 11, tl[5]), (31, 10, pk[5]), (15, 17, yl[5]), (32, 16, tl[5]),
        (23, 3, wh[6]), (19, 7, tl[5]), (28, 7, yl[5]),
    ):
        c.px(sx, sy, col)
    return c


# ---------------------------------------------------------------------------
# 5. si-w02-fnt-aqd (4x3 = 64x48, Class A)
# Graceful arched white-marble miniature aqueduct channel carrying bright blue spring water.
# ---------------------------------------------------------------------------
def make_fnt_aqd() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    bl = R["blue"]
    ink = R["ink"]

    # Three pier bases on ground plane (y=39..44)
    piers = [(3, 13), (26, 37), (50, 60)]
    for x0, x1 in piers:
        c.rect(x0 - 1, 40, x1 + 1, 44, st[2])
        c.rect(x0, 39, x1, 43, wh[4])
        c.hline(x0, x1, 39, wh[6])
        c.hline(x0, x1, 41, og[4])

    # Main aqueduct front elevation spandrel & piers (x=3..60, y=18..40)
    c.rect(3, 18, 60, 40, wh[4])
    # Carve out two semicircular arch openings (centers cx=19.5 and cx=43.5, cy=40, rx=7.5, ry=14)
    for acx in (19.5, 43.5):
        for y in range(24, 45):
            for x in range(int(acx - 9), int(acx + 10)):
                dx = (x - acx) / 7.2
                dy = (y - 40.0) / 14.5
                if y >= 33 and abs(x - acx) <= 6.8:
                    c.px(x, y, None)
                elif y < 33 and (dx * dx + ((y - 33.0) / 8.0) ** 2) <= 1.0:
                    c.px(x, y, None)

        # Back-wall arch intrados depth (3/4 thickness visible on left side of arch opening!)
        for y in range(26, 43):
            for x in range(int(acx - 7), int(acx - 3)):
                if c.get_alpha(x, y) == 0:
                    if y >= 33 or (((x - 2.5 - acx) / 7.2) ** 2 + ((y - 33.0) / 8.0) ** 2) > 0.55:
                        c.px(x, y, st[2] if y < 35 else st[1])

        # Marble voussoir arch ring & golden keystone
        for i in range(48):
            ang = math.pi * i / 47.0
            rx_a = int(round(acx - 7.8 * math.cos(ang)))
            ry_a = int(round(33.0 - 8.6 * math.sin(ang)))
            c.px(rx_a, ry_a, wh[5] if ry_a < 30 else cw[2])
        c.rect(int(acx - 1), 22, int(acx + 1), 25, og[4])
        c.px(int(acx), 23, yl[5])

    # Pier vertical fluting & shading
    for x0, x1 in piers:
        c.vline(x0, 19, 38, wh[5])
        c.vline(x0 + 2, 21, 38, cw[2])
        c.vline(x1 - 2, 21, 38, cw[2])
        c.vline(x1, 19, 38, cw[1])

    # Gilded cornice frieze beneath upper water channel (y=18..20)
    c.hline(2, 61, 18, wh[6])
    c.hline(2, 61, 19, og[4])
    c.hline(2, 61, 20, cw[2])
    for gx in range(5, 60, 4):
        c.px(gx, 19, yl[5])

    # Visible 3/4 top open marble water channel trough (y=7..17)
    # Back parapet curb (y=7..10)
    c.rect(2, 7, 61, 10, wh[5])
    c.hline(2, 61, 7, wh[6])
    c.hline(2, 61, 10, cw[1])
    # Flowing bright blue & cyan spring water inside channel (y=11..15)
    c.rect(2, 11, 61, 15, bl[3])
    c.hline(2, 61, 12, bl[4])
    c.hline(2, 61, 13, tl[4])
    c.hline(2, 61, 14, tl[3])
    # Sunlit flowing water ripples & foam streaks
    for wx in range(4, 58, 9):
        c.hline(wx, wx + 4, 12, tl[5])
        c.hline(wx + 2, wx + 5, 13, wh[6])
        c.px(wx + 6, 14, bl[5])
    # Front parapet top lip (y=16..17)
    c.rect(2, 16, 61, 17, wh[5])
    c.hline(2, 61, 16, wh[6])
    # Ashlar stone joints along parapets
    for jx in range(10, 58, 12):
        c.vline(jx, 7, 9, cw[3])
        c.vline(jx + 6, 16, 17, cw[3])

    c.outline_silhouette(ink[1])
    return c


# ---------------------------------------------------------------------------
# 6. si-w02-fnt-wel (3x3 = 48x48, Class A)
# Circular carved marble sanctuary well topped with gilded filigree dome and crystal bucket.
# ---------------------------------------------------------------------------
def make_fnt_wel() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    ink = R["ink"]

    cx = 23.5
    # Stepped circular sanctuary base (cy=39, rx=18, ry=6.5)
    c.ellipse(cx, 40.0, 18.5, 6.2, st[2])
    c.ellipse(cx, 39.0, 17.8, 5.8, wh[4])

    # Circular carved white-marble well curb (cy=31, rx=15, ry=5.5, wall down to y=39)
    draw_marble_cylinder_front(c, cx, 31, 38, 15.0, wh, cw)
    # Carved wing-and-arch reliefs around well masonry
    for wx in range(11, 37, 4):
        nx = (wx - cx) / 15.0
        sag = int(round(math.sqrt(max(0.0, 1.0 - nx * nx)) * 5.2))
        c.vline(wx, 32 + sag, 37 + sag, cw[1])
        c.px(wx + 2, 34 + sag, og[4])

    # Well rim top plane & glowing holy cyan spring inside
    c.ellipse(cx, 30.5, 15.5, 5.5, wh[5])
    c.ellipse_ring(cx, 30.5, 15.2, 5.3, wh[6], 80)
    c.ellipse(cx, 30.8, 12.2, 4.0, st[1])
    c.ellipse(cx, 31.3, 11.4, 3.5, tl[3])
    c.ellipse(cx, 31.5, 9.0, 2.6, tl[4])
    c.ellipse(cx, 31.5, 5.5, 1.6, tl[5])

    # Two slender marble-and-gold columns supporting dome (left x=9..12, right x=35..38)
    for lx, is_left in ((9, True), (35, False)):
        c.rect(lx, 15, lx + 3, 31, cw[2])
        c.vline(lx + 1, 15, 30, wh[6] if is_left else wh[5])
        c.vline(lx + 2, 15, 30, wh[4])
        # Gilded base & Corinthian capital
        c.hline(lx - 1, lx + 4, 30, og[4])
        c.rect(lx - 1, 14, lx + 4, 16, og[4])
        c.hline(lx, lx + 3, 14, yl[5])

    # Golden crossbeam & crystal bucket suspended on golden chain (y=16..28)
    c.hline(12, 35, 16, og[3])
    c.hline(12, 35, 15, yl[4])
    c.vline(23, 16, 22, og[4])
    c.vline(24, 16, 22, yl[5])
    # Faceted cyan crystal bucket (x=20..27, y=22..28)
    c.hline(21, 26, 21, og[4])
    c.rect(20, 22, 27, 27, gl[4])
    c.rect(21, 22, 25, 26, tl[5])
    c.vline(22, 22, 26, wh[6])
    c.hline(20, 27, 23, og[4])
    c.hline(21, 26, 28, og[3])

    # Airy gilded filigree canopy dome (y=3..15)
    # Dome ring cornice
    c.ellipse(cx, 14.0, 16.0, 3.2, og[3])
    c.ellipse(cx, 13.5, 15.5, 2.8, yl[4])
    # Openwork filigree ribs curving up to crown at (23.5, 5)
    rib_offsets = [-14.0, -9.5, -4.5, 0.0, 4.5, 9.5, 14.0]
    for ro in rib_offsets:
        for t_step in range(18):
            t = t_step / 17.0
            rx_p = int(round(cx + ro * math.cos(t * math.pi * 0.5)))
            ry_p = int(round(13.5 - 8.5 * math.sin(t * math.pi * 0.5)))
            col = yl[5] if ro <= 0 else og[4]
            c.px(rx_p, ry_p, col)
    # Horizontal filigree ring midway up dome
    c.hline(13, 34, 9, og[4])
    c.hline(15, 32, 8, yl[4])
    # Finial spire & glowing cyan star gem at apex
    c.rect(22, 4, 25, 6, og[4])
    c.px(23, 3, tl[5])
    c.px(24, 3, wh[6])
    c.px(23, 2, yl[5])

    c.outline_silhouette(ink[1])

    # Holy water sparkles AFTER outlining
    c.px(18, 31, wh[6])
    c.px(29, 32, tl[5])
    c.px(23, 29, wh[6])
    return c


# ---------------------------------------------------------------------------
# 7. si-w02-fnt-can (4x2 = 64x32, Class B, decal: true)
# Clean white-marble bordered garden water channel shimmering with ripples.
# ---------------------------------------------------------------------------
def make_fnt_can() -> Canvas:
    c = Canvas(4, 2)  # 64x32 (decal: flat horizontal marble canal segment)
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    bl = R["blue"]
    ink = R["ink"]

    # Outer dark stone edge line top & bottom so decal sits crisply on grass or flagstones
    c.hline(0, 63, 4, ink[2])
    c.hline(0, 63, 27, ink[2])

    # North white-marble curbstone top plane (y=5..9) + inner 3/4 vertical drop wall (y=10..12)
    c.rect(0, 5, 63, 9, wh[5])
    c.hline(0, 63, 5, wh[6])
    c.hline(0, 63, 7, og[4])
    c.hline(0, 63, 9, wh[3])
    # Inner sunken channel wall visible on north side (true 3/4 depth!)
    c.hline(0, 63, 10, cw[2])
    c.hline(0, 63, 11, cw[0])

    # Shimmering spring water channel (y=12..21)
    c.rect(0, 12, 63, 21, bl[3])
    c.hline(0, 63, 12, bl[2])  # crisp shadow right under north curb overhang
    c.rect(0, 13, 63, 19, bl[4])
    c.rect(0, 14, 63, 18, tl[3])
    c.hline(0, 63, 15, tl[4])
    c.hline(0, 63, 16, tl[4])

    # Flowing sunlit cyan & white water ripples
    ripples = [
        (3, 14, 7), (16, 17, 8), (29, 14, 9), (44, 17, 8), (56, 15, 6),
        (9, 19, 5), (24, 16, 6), (38, 19, 6), (51, 14, 5),
    ]
    for rx, ry, rw in ripples:
        c.hline(rx, min(63, rx + rw), ry, tl[5])
        c.hline(rx + 1, min(63, rx + rw - 2), ry, wh[6])

    # South white-marble curbstone top plane (y=22..25) + 1px front bevel (y=26)
    c.hline(0, 63, 22, wh[6])
    c.rect(0, 23, 63, 25, wh[5])
    c.hline(0, 63, 24, og[4])
    c.hline(0, 63, 26, cw[2])

    # Marble ashlar block joints & tiny golden studs every 16px (seamless tiling!)
    for jx in (0, 16, 32, 48):
        c.vline(jx, 5, 9, cw[3])
        c.vline(jx, 10, 11, ink[2])
        c.vline(jx, 22, 26, cw[3])
        c.px(jx + 8, 7, yl[5])
        c.px(jx + 8, 24, yl[5])

    return c


# ---------------------------------------------------------------------------
# 8. si-w02-fnt-urn (2x2 = 32x32, Class B)
# Decorative sculpted white-marble amphora pouring a steady sparkling cyan stream.
# ---------------------------------------------------------------------------
def make_fnt_urn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    bl = R["blue"]
    ink = R["ink"]

    # Sculpted marble garden plinth & catch-basin (x=4..28, y=19..28)
    c.chamfer_rect(4, 21, 28, 28, 2, cw[1])
    c.chamfer_rect(5, 20, 27, 26, 2, wh[4])
    c.hline(6, 26, 20, wh[5])
    # Sunken catch-pool on right half of plinth (x=14..26, y=21..25)
    c.ellipse(20.5, 23.0, 6.2, 2.4, cw[1])
    c.ellipse(20.5, 23.2, 5.5, 2.0, bl[3])
    c.ellipse(20.5, 23.2, 4.2, 1.5, tl[4])

    # Stone cradle rest supporting tilted marble amphora on left (x=6..14, y=17..22)
    c.rect(6, 17, 14, 22, st[3])
    c.hline(6, 14, 17, wh[4])

    # Tilted classical white-marble amphora (axis tilted ~35 deg toward bottom-right)
    # Body centered around (11.5, 13.5), neck extending to mouth at (19, 14)
    c.ellipse(11.0, 13.5, 5.8, 4.6, cw[2])
    c.ellipse(11.0, 13.0, 5.2, 4.0, wh[5])
    c.ellipse(10.2, 11.8, 3.6, 2.5, wh[6])
    # Foot knob of amphora at top-left (x=5..7, y=11..13)
    c.rect(5, 11, 6, 13, og[4])
    c.px(5, 11, yl[5])
    # Gilded Greek-key band around amphora belly
    c.line(10, 9, 13, 17, og[4])
    c.line(11, 9, 14, 17, yl[4])

    # Amphora neck & flared golden rim tilted right (x=15..20, y=11..16)
    c.rect(15, 12, 18, 15, wh[4])
    c.hline(15, 18, 12, wh[6])
    c.ellipse(19.0, 13.5, 1.6, 2.4, og[4])
    c.vline(19, 12, 15, ink[1])

    # Curved golden scroll handles above and below neck
    c.line(11, 9, 15, 8, og[4])
    c.line(15, 8, 17, 11, yl[5])
    c.line(12, 17, 16, 18, og[3])
    c.line(16, 18, 18, 16, og[4])

    # Arcing sparkling cyan stream pouring from mouth (19,14) into pool (21,23)
    stream_pts = [(19, 14), (20, 14), (21, 15), (22, 16), (22, 18), (22, 20), (21, 22), (21, 23)]
    for sx, sy in stream_pts:
        c.px(sx, sy, tl[5])
        c.px(sx - 1, sy, wh[6] if sy < 19 else tl[4])
        c.px(sx + 1, sy + 1, bl[4])
    # Sunlit foam splash in catch-basin
    c.hline(19, 23, 23, wh[6])
    c.px(18, 22, tl[5])
    c.px(24, 22, wh[6])

    c.outline_silhouette(ink[1])

    # Sparkling droplets AFTER outlining
    c.px(24, 17, tl[5])
    c.px(25, 20, wh[6])
    c.px(17, 21, tl[5])
    return c


# ---------------------------------------------------------------------------
# 9. si-w02-fnt-brg (4x2 = 64x32, Class B)
# Low curved ornamental white-marble garden footbridge with brass finials.
# ---------------------------------------------------------------------------
def make_fnt_brg() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    ink = R["ink"]

    def arch_dy(x: int) -> int:
        nx = (x - 31.5) / 29.5
        return int(round((1.0 - min(1.0, nx * nx)) * 5.0))

    # Back balustrade (north parapet, y_base=11 - dy, height 5px)
    for x in range(4, 60):
        dy = arch_dy(x)
        yt = 7 - dy
        yb = 12 - dy
        c.px(x, yt, wh[6])
        c.px(x, yt + 1, og[4] if x % 2 == 0 else yl[4])
        # Open balusters every 3px
        if (x - 4) % 3 != 1:
            c.vline(x, yt + 2, yb, wh[4])
        else:
            c.px(x, yb, cw[2])

    # Curved 3/4 white-marble walkway deck (depth 9px: y = 12-dy .. 20-dy)
    for x in range(3, 61):
        dy = arch_dy(x)
        yt = 12 - dy
        yb = 20 - dy
        c.vline(x, yt, yb, wh[5])
        c.px(x, yt, cw[3])
        # Stepped marble tread lines near left & right ramps
        if x in (7, 12, 17, 46, 51, 56):
            c.vline(x, yt + 1, yb - 1, cw[2])
            c.vline(x + 1, yt + 1, yb - 1, wh[6])
        # Subtle gold center runner inlay along deck
        c.px(x, yt + 4, og[4] if (x // 2) % 2 == 0 else yl[4])

    # Front arch structural spandrel & underside arch vault (y = 21-dy .. 27)
    for x in range(4, 60):
        dy = arch_dy(x)
        yt = 20 - dy
        # Arch cutout underneath middle span (x=13..50)
        nx_u = (x - 31.5) / 19.5
        vault_lift = int(round(max(0.0, 1.0 - nx_u * nx_u) * 5.0)) if abs(nx_u) < 1.0 else 0
        yb = 26 - vault_lift
        if yb >= yt:
            c.vline(x, yt, yb, cw[2] if x > 31 else wh[3])
            c.px(x, yb, cw[0])
        # Dark underside vault depth strip behind arch
        if vault_lift > 1 and yb + 1 <= 26:
            c.px(x, yb + 1, st[1])

    # Front balustrade rising above front edge of deck (y = 15-dy .. 20-dy)
    for x in range(5, 59):
        dy = arch_dy(x)
        yt = 15 - dy
        yb = 20 - dy
        c.px(x, yt, wh[6])
        c.px(x, yt + 1, og[4])
        if (x - 5) % 3 != 1:
            c.vline(x, yt + 2, yb, wh[5] if x < 34 else wh[4])
        c.px(x, yb, cw[2])

    # Four corner marble end-piers topped with gleaming brass/gold sphere finials!
    end_posts = [
        (3, 6, False),   # back-left
        (58, 6, False),  # back-right
        (3, 14, True),   # front-left
        (58, 14, True),  # front-right
    ]
    for px_x, py_y, is_front in end_posts:
        h_post = 12 if is_front else 7
        c.rect(px_x, py_y, px_x + 2, py_y + h_post, wh[4])
        c.vline(px_x, py_y, py_y + h_post, wh[6])
        c.vline(px_x + 2, py_y, py_y + h_post, cw[2])
        # Brass orb finial
        c.rect(px_x, py_y - 2, px_x + 2, py_y, og[4])
        c.px(px_x + 1, py_y - 2, yl[5])
        c.px(px_x, py_y - 1, yl[4])

    c.outline_silhouette(ink[1])
    return c


# ---------------------------------------------------------------------------
# 10. si-w02-fnt-bdr (2x2 = 32x32, Class B)
# Fluted pedestal marble birdbath brimming with clear azure water and fallen petals.
# ---------------------------------------------------------------------------
def make_fnt_bdr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    bl = R["blue"]
    pk = R["pink"]
    ink = R["ink"]

    cx = 15.5
    # Sculpted octagonal/circular marble foot (cy=26, rx=7.5, ry=2.8)
    c.ellipse(cx, 27.0, 7.8, 2.8, cw[1])
    c.ellipse(cx, 26.0, 7.2, 2.5, wh[4])
    c.ellipse(cx, 25.5, 5.5, 1.9, wh[5])

    # Fluted marble pedestal stem (x=13..18, y=14..25)
    c.rect(13, 14, 18, 25, cw[2])
    c.vline(13, 15, 24, wh[5])
    c.vline(14, 15, 25, wh[6])
    c.vline(16, 15, 25, wh[4])
    c.vline(18, 15, 24, cw[1])
    # Golden collar ring midway on stem
    c.hline(12, 19, 19, og[4])
    c.px(14, 19, yl[5])
    c.hline(13, 18, 20, og[2])

    # Scalloped shallow circular birdbath bowl (cy=10.5, rx=11.5, ry=4.8)
    draw_marble_cylinder_front(c, cx, 10, 14, 11.0, wh, cw)
    for sx in (7, 11, 15, 19, 23):
        c.px(sx, 13, cw[1])
    c.ellipse(cx, 10.5, 11.5, 4.6, wh[5])
    c.ellipse_ring(cx, 10.5, 11.2, 4.4, wh[6], 64)
    c.ellipse(cx, 10.5, 9.5, 3.5, og[4])
    # Clear azure-cyan water inside bowl
    c.ellipse(cx, 10.8, 8.8, 3.1, bl[4])
    c.ellipse(cx, 10.8, 6.8, 2.3, tl[4])
    c.hline(11, 16, 10, tl[5])
    c.px(13, 10, wh[6])

    # Floating pale-pink petals inside water
    c.px(18, 11, pk[5])
    c.px(19, 11, pk[4])
    c.px(12, 12, pk[5])

    c.outline_silhouette(ink[1])

    # Fallen pink blossom petals resting beside pedestal base AFTER outlining
    c.px(7, 27, pk[4])
    c.px(8, 27, pk[5])
    c.px(23, 28, pk[5])
    c.px(24, 28, yl[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w02-fnt-gnt", 4, 4, "Class A", make_fnt_gnt),
    ("si-w02-fnt-wng", 3, 3, "Class A", make_fnt_wng),
    ("si-w02-fnt-bth", 3, 2, "Class B", make_fnt_bth),
    ("si-w02-fnt-prs", 3, 3, "Class B", make_fnt_prs),
    ("si-w02-fnt-aqd", 4, 3, "Class A", make_fnt_aqd),
    ("si-w02-fnt-wel", 3, 3, "Class A", make_fnt_wel),
    ("si-w02-fnt-can", 4, 2, "Class B (decal)", make_fnt_can),
    ("si-w02-fnt-urn", 2, 2, "Class B", make_fnt_urn),
    ("si-w02-fnt-brg", 4, 2, "Class B", make_fnt_brg),
    ("si-w02-fnt-bdr", 2, 2, "Class B", make_fnt_bdr),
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
    cell_w, cell_h = 340, 396
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 24, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI02 Celeste Sanctuary & Ruins - Batch si02_b06 Cloud Fountains & Prism Pools (4x QA | sky-island.json)",
        fill=(232, 242, 254, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 35, 52, 255),
            outline=(64, 86, 114, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 284
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 52, 72, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 64, 86, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 88, 116, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 88, 116, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 124, 156, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 64, 255), outline=(102, 132, 166, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 244, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 188, 214, 255))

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

    verify_against_catalog("si02_b06", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
