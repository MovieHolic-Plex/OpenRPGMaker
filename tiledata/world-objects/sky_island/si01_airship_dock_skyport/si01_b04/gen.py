#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI01 batch si01_b04.

Slug: si01_airship_dock_skyport / Batch: si01_b04
Title: 하늘길 항법실·해도 탁자·기압계·통신 깃발·등대 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left sunlit light)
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

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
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
# 1. si-w01-nav-tbl (4x2 = 64x32, Class B)
# Broad mahogany navigation table spread with sky-island archipelago maps, compass, and brass dividers.
# ---------------------------------------------------------------------------
def make_nav_tbl() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    br = R["brick"]
    ak = R["aka"]
    wd = R["wood"]
    yl = R["yellow"]
    wh = R["white"]
    bl = R["blue"]
    tl = R["teal"]
    fl = R["foliage"]
    og = R["orange"]
    ch = R["cha"]
    rd = R["red"]
    kr = R["kuro"]

    # Lower map-scroll stretcher shelf & four carved mahogany legs (x=5..58, y=17..28)
    c.rect(9, 23, 54, 25, wd[2])
    # Rolled parchment sky-charts stored on under-shelf
    for sx in (13, 24, 38):
        c.hline(sx, sx + 8, 24, yl[4])
        c.px(sx, 24, wh[5])
    for lx in (5, 55):
        c.rect(lx, 17, lx + 3, 28, br[1])
        c.rect(lx + 1, 17, lx + 2, 27, br[3])
        c.hline(lx, lx + 3, 26, og[3])  # brass leg ferrule

    # Front chart-drawer apron (x=5..58, y=17..22)
    c.rect(5, 17, 58, 22, br[2])
    c.hline(5, 58, 17, wd[0])  # tabletop eave shadow
    for dx in (9, 26, 43):
        c.rect(dx, 18, dx + 12, 21, br[3])
        c.hline(dx + 4, dx + 7, 19, og[4])

    # Broad 11px deep 3/4 polished mahogany tabletop (x=3..60, y=6..16)
    c.chamfer_rect(3, 6, 60, 16, 1, br[4])
    c.rect(5, 7, 58, 15, br[3])
    c.hline(4, 59, 6, ak[6])
    c.hline(4, 59, 16, og[4])  # gleaming brass front edge molding
    # Brass corner inlays on tabletop
    for cx_b in (4, 58):
        c.rect(cx_b, 7, cx_b + 1, 8, og[4])
        c.rect(cx_b, 14, cx_b + 1, 15, og[4])

    # Large unrolled parchment sky-island archipelago chart (x=10..43, y=7..15)
    c.rect(10, 7, 43, 15, yl[4])
    c.rect(11, 8, 42, 14, yl[5])
    c.vline(10, 7, 15, wh[6])  # rolled scroll left lip
    c.vline(43, 7, 15, yl[3])
    # Painted azure cloud-sea currents & floating emerald sky-islands on chart
    c.rect(14, 9, 39, 13, bl[5])
    c.rect(16, 10, 20, 12, fl[4])   # west sky-island
    c.px(17, 10, yl[5])
    c.rect(27, 9, 32, 11, fl[4])    # central archipelago island
    c.rect(34, 11, 37, 13, fl[3])   # east sky-island
    # Dotted red airship flight course & miniature gold airship token
    for rx in range(21, 27, 2):
        c.px(rx, 11, rd[3])
    c.hline(24, 26, 10, og[4])      # miniature brass airship figurine

    # Right tabletop navigation tools: brass compass rose & divider calipers (x=46..56)
    c.ellipse(49.0, 12.5, 3.0, 2.2, og[3])
    c.ellipse(49.0, 12.5, 2.0, 1.4, wh[5])
    c.px(49, 12, tl[5])  # glowing cyan north needle
    # Angled brass divider calipers
    c.line(53, 8, 51, 11, og[4])
    c.line(53, 8, 55, 11, og[4])
    # Weighted brass chart-weights at map corners
    c.px(12, 8, og[4])
    c.px(41, 14, og[4])

    c.outline_silhouette(kr[0], 1, 4, 62, 29)
    c.shadow_under(6, 59, 28, 30, R["asphalt"][1])

    # Post-outline gleams on compass, calipers & brass corners
    c.px(53, 8, yl[5])
    c.px(49, 11, yl[5])
    c.px(25, 10, yl[5])
    c.px(4, 7, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. si-w01-nav-lht (3x5 = 48x80, Class A)
# Sleek white-marble and azure sky-lighthouse crowned with a radiant rotating cyan crystal lens.
# ---------------------------------------------------------------------------
def make_nav_lht() -> Canvas:
    c = Canvas(3, 5)  # 48x80
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    gl = R["glass"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    kr = R["kuro"]

    # Octagonal white-marble skyport lighthouse podium (x=7..40, y=57..75)
    # 7px 3/4 top terrace deck (y=57..63) + 11px front marble masonry (y=64..74)
    c.chamfer_rect(7, 57, 40, 63, 3, wh[4])
    c.chamfer_rect(9, 58, 38, 62, 2, wh[5])
    c.hline(10, 37, 63, wh[6])
    c.rect(7, 64, 40, 74, st[3])
    c.hline(7, 40, 64, st[1])
    c.rect(8, 65, 19, 73, wh[3])
    c.rect(28, 65, 39, 73, wh[2])
    # Arched brass-and-azure keeper doorway centered in marble base (x=20..27, y=64..74)
    c.rect(20, 66, 27, 74, og[3])
    c.ellipse(23.5, 66.5, 3.8, 2.4, og[3])
    c.rect(21, 67, 26, 74, bl[2])
    c.px(25, 70, yl[5])  # brass doorknob

    # Sleek tapered white-marble & azure tower shaft (y=21..60)
    for y in range(21, 61):
        t = (y - 21) / 39.0
        half_w = int(round(6.5 + 3.5 * t))
        x_l = int(round(23.5 - half_w))
        x_r = int(round(23.5 + half_w))
        for x in range(x_l, x_r + 1):
            rel = (x - x_l) / max(1, (x_r - x_l))
            col = wh[6] if rel < 0.22 else (wh[5] if rel < 0.52 else (cw[3] if rel < 0.8 else wh[1]))
            c.px(x, y, col)

    # Azure mosaic & gold trim cornice bands wrapping the marble tower
    for by in (29, 42, 54):
        half_w = int(round(6.5 + 3.5 * ((by - 21) / 39.0)))
        xl, xr = int(round(23.5 - half_w)), int(round(23.5 + half_w))
        c.hline(xl, xr, by, og[4])
        c.hline(xl, xr, by + 1, bl[4])
        c.hline(xl + 2, xr, by + 2, bl[2])

    # Narrow arched staircase lancet windows glowing softly
    for wy in (34, 47):
        c.rect(22, wy, 25, wy + 3, nv[1])
        c.rect(23, wy + 1, 24, wy + 2, tl[4])

    # Upper 3/4 corbelled marble-and-brass watch gallery balcony (x=12..35, y=16..22)
    c.ellipse(23.5, 20.5, 11.2, 3.4, st[2])
    c.ellipse(23.5, 19.5, 11.5, 3.2, wh[5])
    c.ellipse_ring(23.5, 15.5, 11.5, 3.0, og[4], 64)
    for gx in (13, 18, 23, 29, 34):
        c.vline(gx, 16, 19, og[3])

    # Crystal lantern drum housing radiant rotating cyan lens (x=16..31, y=8..18)
    c.rect(16, 8, 31, 18, gl[2])
    c.rect(17, 9, 30, 17, tl[3])
    c.rect(19, 9, 28, 17, tl[4])
    # Brass diagonal lattice mullions across lantern glass
    c.vline(16, 8, 18, og[3])
    c.vline(23, 8, 18, og[3])
    c.vline(31, 8, 18, ch[2])

    # Sleek 3/4 domed azure-and-gold cupola roof & lightning spire (x=14..33, y=1..9)
    c.ellipse(23.5, 8.2, 9.2, 2.8, og[3])
    c.ellipse(23.5, 6.8, 7.8, 3.2, bl[3])
    c.ellipse(23.0, 6.0, 5.5, 2.2, bl[4])
    c.vline(23, 1, 4, og[4])
    c.vline(24, 2, 4, ch[3])

    c.outline_silhouette(kr[0], 5, 0, 42, 76)
    c.shadow_under(8, 42, 75, 77, R["asphalt"][1])

    # Post-outline radiant cyan crystal lens heart & gold roof gleams
    c.rect(20, 10, 26, 16, tl[5])
    c.rect(21, 11, 25, 15, gl[6])
    c.rect(21, 11, 23, 13, wh[6])
    c.px(23, 1, yl[5])
    c.hline(19, 25, 5, bl[5])
    c.hline(17, 29, 8, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. si-w01-nav-sem (2x4 = 32x64, Class A)
# Tall wooden semaphore signal mast with hinged painted blue-and-gold signaling arms.
# ---------------------------------------------------------------------------
def make_nav_sem() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    wh = R["white"]
    st = R["stone"]
    cd = R["cedar"]
    wd = R["wood"]
    bl = R["blue"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    tl = R["teal"]
    sl = R["steel"]
    kr = R["kuro"]

    # Marble-and-iron mast plinth (x=7..23, y=49..60)
    # 5px 3/4 stone cap (y=49..53) + front stone block (y=54..60)
    c.chamfer_rect(7, 49, 23, 53, 1, wh[4])
    c.hline(8, 22, 49, wh[5])
    c.hline(8, 22, 53, wh[6])
    c.rect(7, 54, 23, 60, st[2])
    c.hline(7, 23, 54, st[1])
    c.rect(8, 55, 15, 59, wh[2])

    # Tall cedar semaphore mast (x=13..17, y=7..51)
    c.rect(13, 7, 17, 51, wd[2])
    c.rect(14, 7, 16, 50, cd[4])
    c.vline(14, 7, 50, cd[5])
    # Twin brass signal-lever quadrant mounted at lower right of mast (x=17..23, y=40..48)
    c.ellipse(18.5, 45.0, 3.0, 3.0, ch[3])
    c.ellipse_ring(18.5, 45.0, 3.0, 3.0, og[4], 24)
    c.line(18, 45, 22, 39, sl[5])  # lever 1
    c.line(19, 45, 23, 42, og[4])  # lever 2
    # Tension signal cable ascending right side of mast
    c.vline(18, 16, 42, sl[4])

    # Mid-mast glowing cyan night-signal lamp (x=12..18, y=29..33)
    c.rect(12, 29, 18, 33, og[3])
    c.rect(13, 30, 17, 32, tl[4])

    # Top gilded masthead finial (y=3..7)
    c.ellipse(15.0, 6.5, 3.0, 1.4, og[4])
    c.vline(15, 3, 6, og[4])

    # Hinged painted sky-blue & gold semaphore paddle arms pivoting at (15, 15):
    # Left paddle angled up-left ((14, 15) -> (3, 8))
    c.poly([(14, 14), (4, 7), (3, 10), (14, 17)], bl[4])
    c.poly([(9, 10), (4, 7), (3, 10), (8, 13)], og[4])  # gold tip stripe!
    c.line(13, 14, 5, 8, bl[5])

    # Right paddle angled down-right ((16, 15) -> (28, 23))
    c.poly([(16, 14), (28, 21), (27, 24), (16, 17)], bl[3])
    c.poly([(22, 18), (28, 21), (27, 24), (21, 21)], og[4])  # gold tip stripe!
    c.line(17, 15, 27, 21, bl[5])

    # Central brass pivot gear hub at (15, 15)
    c.ellipse(15.0, 15.5, 2.8, 2.8, og[3])
    c.ellipse(15.0, 15.5, 1.6, 1.6, og[4])

    c.outline_silhouette(kr[0], 1, 1, 30, 61)
    c.shadow_under(8, 25, 61, 62, R["asphalt"][1])

    # Post-outline highlights on gold paddle tips, pivot & cyan lamp
    c.px(15, 3, yl[5])
    c.px(15, 15, yl[5])
    c.px(5, 8, yl[5])
    c.px(26, 21, yl[5])
    c.px(14, 31, wh[6])
    c.px(15, 31, tl[5])
    return c


# ---------------------------------------------------------------------------
# 4. si-w01-nav-bar (3x2 = 48x32, Class B)
# Polished brass-and-cedar meteorological cabinet fitted with twin barometer dials and mercury tube.
# ---------------------------------------------------------------------------
def make_nav_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    br = R["brick"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    wh = R["white"]
    bl = R["blue"]
    tl = R["teal"]
    gl = R["glass"]
    rd = R["red"]
    kr = R["kuro"]

    # Polished 3/4 mahogany-and-cedar meteorological console body (x=5..42, y=7..27)
    # 6px 3/4 top deck (y=7..12) + 15px instrument front panel (y=13..27)
    c.chamfer_rect(5, 7, 42, 12, 1, br[4])
    c.rect(6, 8, 41, 11, fw[4])
    c.hline(6, 41, 12, og[4])  # brass top cornice molding

    c.rect(5, 13, 42, 27, wd[2])
    c.hline(5, 42, 13, wd[1])
    c.rect(7, 14, 20, 25, br[2])
    c.rect(27, 14, 40, 25, br[2])
    # Brass corner pilasters
    for px_x in (5, 41):
        c.vline(px_x, 13, 27, og[3])

    # Twin large circular brass-rimmed white barometer & wind-speed dials (cx=13.5, 33.5, cy=19.5)
    for cx, needle_dx in ((13.5, -2), (33.5, 2)):
        c.ellipse(cx, 19.5, 4.8, 4.8, og[3])
        c.ellipse(cx, 19.5, 3.6, 3.6, wh[5])
        # Blue storm arc & gold fair-sky arc inside dial
        c.px(int(cx) - 2, 18, bl[4])
        c.px(int(cx) + 2, 18, og[4])
        c.line(int(cx), 20, int(cx) + needle_dx, 18, rd[3])

    # Central recessed vertical mercury-and-aether barometer glass column (x=21..26, y=14..26)
    c.rect(21, 14, 26, 26, og[2])
    c.rect(22, 15, 25, 25, gl[1])
    c.rect(23, 16, 24, 24, gl[4])
    c.rect(23, 19, 24, 24, tl[4])  # glowing cyan barometer column!
    c.ellipse(23.5, 24.0, 1.5, 1.2, tl[5])  # lower reservoir bulb

    # Top sensors mounted on 3/4 cabinet top:
    # Left mini brass wind-cup rotor (x=9..15, y=3..8) & right glowing cyan hygrometer dome (x=33..37, y=4..9)
    c.vline(12, 3, 9, og[4])
    c.hline(9, 15, 4, og[3])
    c.px(9, 4, yl[5])
    c.px(15, 4, og[4])
    c.rect(33, 8, 37, 9, og[3])
    c.rect(34, 5, 36, 8, tl[4])

    c.outline_silhouette(kr[0], 3, 1, 44, 28)
    c.shadow_under(6, 43, 28, 29, R["asphalt"][1])

    # Post-outline crystal & dial gleams
    c.px(35, 5, wh[6])
    c.px(23, 20, wh[6])
    c.px(13, 17, wh[6])
    c.px(33, 17, wh[6])
    c.px(12, 3, yl[5])
    return c


# ---------------------------------------------------------------------------
# 5. si-w01-nav-hlm (2x2 = 32x32, Class B)
# Ornate brass-spoked skyship helm wheel mounted in front of a glowing compass binnacle.
# ---------------------------------------------------------------------------
def make_nav_hlm() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    br = R["brick"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    kr = R["kuro"]

    # Sturdy 3/4 deck mounting platform (x=4..27, y=21..27)
    # 4px 3/4 top deck (y=21..24) + 3px front sill (y=25..27)
    c.chamfer_rect(4, 21, 27, 24, 1, fw[4])
    c.hline(5, 26, 24, cd[6])
    c.rect(4, 25, 27, 27, wd[2])

    # Rear-left domed brass compass binnacle stand (x=6..15, y=5..22)
    c.rect(8, 12, 13, 22, br[2])
    c.rect(9, 12, 11, 22, br[4])
    c.hline(8, 13, 16, og[3])
    # Domed brass binnacle helmet (cx=10.5, y=5..12) + side compensating spheres
    c.ellipse(10.5, 9.0, 4.0, 3.5, og[3])
    c.ellipse(10.2, 8.0, 3.0, 2.5, og[4])
    c.ellipse(6.0, 10.0, 1.5, 1.5, rd_or := R["red"][3])
    c.ellipse(15.0, 10.0, 1.5, 1.5, tl[3])
    # Glowing cyan compass viewport window inside binnacle hood
    c.rect(9, 9, 12, 11, tl[4])

    # Foreground-right 8-spoked mahogany-and-brass skyship helm wheel (cx=19.0, cy=15.5)
    # Steering pedestal post behind wheel
    c.rect(17, 15, 21, 23, wd[2])
    # 8 radiating brass spokes + outer turned handle pegs
    for ang_deg in range(0, 360, 45):
        rad = math.radians(ang_deg)
        sx = int(round(19.0 + 7.5 * math.cos(rad)))
        sy = int(round(15.5 + 7.5 * math.sin(rad)))
        c.line(19, 15, sx, sy, og[4])
        c.px(sx, sy, br[5])
    # Rich mahogany wheel rim (r=5.5) & gleaming brass axle cap
    c.ellipse_ring(19.0, 15.5, 5.6, 5.6, br[3], 48)
    c.ellipse_ring(19.0, 15.5, 4.8, 4.8, br[5], 48)
    c.ellipse(19.0, 15.5, 2.0, 2.0, og[4])

    c.outline_silhouette(kr[0], 2, 3, 29, 28)
    c.shadow_under(5, 28, 28, 29, R["asphalt"][1])

    # Post-outline highlights on binnacle compass, dome & wheel hub
    c.px(10, 9, wh[6])
    c.px(11, 10, tl[5])
    c.px(10, 6, yl[5])
    c.px(19, 15, yl[5])
    c.px(19, 8, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. si-w01-nav-glb (2x3 = 32x48, Class A)
# Carved wooden floor stand cradling a rotating blue-and-gold floating-island globe.
# ---------------------------------------------------------------------------
def make_nav_glb() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    br = R["brick"]
    fw = R["floorwood"]
    wd = R["wood"]
    bl = R["blue"]
    cw = R["coolwhite"]
    wh = R["white"]
    fl = R["foliage"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    kr = R["kuro"]

    # Carved mahogany floor stand legs & 3/4 lower circular stretcher shelf (y=25..44)
    c.ellipse(15.5, 39.0, 7.5, 2.8, wd[2])
    c.ellipse(15.5, 38.5, 6.5, 2.2, fw[3])
    # Tiny brass compass inset in center of lower shelf
    c.rect(14, 38, 17, 39, og[4])
    # Four carved mahogany legs descending to brass claw feet
    for lx in (8, 13, 18, 23):
        c.vline(lx, 26, 43, br[2] if lx > 15 else br[4])
        c.vline(lx + (1 if lx < 16 else -1), 26, 42, wd[2])
        c.px(lx, 43, og[4])

    # Wide 3/4 elliptical mahogany-and-brass horizon ring (cx=15.5, cy=24.5, rx=10.5, ry=3.5)
    c.ellipse_ring(15.5, 25.2, 10.5, 3.5, br[2], 64)
    c.ellipse_ring(15.5, 24.5, 10.5, 3.5, fw[4], 64)

    # Rotating azure cloud-sea & floating-island globe sphere (cx=15.5, cy=19.0, r=8.6)
    c.ellipse(15.5, 19.0, 8.6, 8.6, bl[2])
    c.ellipse(14.8, 18.2, 7.4, 7.4, bl[3])
    c.ellipse(13.8, 16.8, 5.2, 5.2, bl[4])
    # Swirling white cloud currents & emerald floating sky-island continents
    c.hline(11, 18, 15, cw[5])
    c.hline(14, 21, 21, cw[4])
    c.rect(12, 16, 16, 18, fl[4])
    c.px(14, 16, yl[4])
    c.rect(17, 19, 20, 20, fl[3])
    # Tilted gold equatorial coordinate ring across sphere
    c.line(8, 20, 23, 17, og[4])

    # Redraw front half of 3/4 horizon ring & curved brass meridian C-arc over globe!
    for deg in range(15, 166):
        rad = math.radians(deg)
        hx = int(round(15.5 + 10.5 * math.cos(rad)))
        hy = int(round(24.5 + 3.5 * math.sin(rad)))
        c.px(hx, hy, og[4] if deg % 30 < 10 else fw[5])
        c.px(hx, hy + 1, br[2])

    # Full brass meridian ring arching around right side & top pole (y=8..29)
    for deg in range(-95, 96, 4):
        rad = math.radians(deg)
        mx = int(round(15.5 + 9.6 * math.cos(rad)))
        my = int(round(19.0 + 9.6 * math.sin(rad)))
        c.px(mx, my, og[4])
    # Brass north-pole finial spire (x=15..16, y=6..10)
    c.vline(15, 6, 10, og[4])
    c.px(15, 30, og[3])

    c.outline_silhouette(kr[0], 3, 4, 28, 45)
    c.shadow_under(8, 25, 44, 46, R["asphalt"][1])

    # Post-outline sunlit specular on upper-left globe ocean & gold pole finial
    c.px(12, 13, wh[6])
    c.px(13, 13, bl[5])
    c.px(12, 14, bl[5])
    c.px(15, 6, yl[5])
    c.px(23, 13, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. si-w01-nav-rad (3x2 = 48x32, Class B)
# Brass-coil aether telegraph desk with glowing cyan resonator crystal and Morse key.
# ---------------------------------------------------------------------------
def make_nav_rad() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    sl = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    ak = R["aka"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    gr = R["green"]
    kr = R["kuro"]

    # Telegraph desk legs & front frequency-tuner rack panel (x=5..42, y=17..27)
    c.rect(5, 17, 42, 24, wd[2])
    c.hline(5, 42, 17, wd[1])
    for lx in (5, 39):
        c.rect(lx, 17, lx + 3, 27, wd[2])
        c.vline(lx + 1, 18, 26, fw[3])
    # Dark slate radio receiver faceplate inset in front apron (x=10..37, y=18..23)
    c.rect(10, 18, 37, 23, sl[1])
    c.frame(10, 18, 37, 23, og[3])
    # Brass tuning knobs, frequency scale & glowing green/cyan tube pips
    c.ellipse(14.0, 20.5, 1.6, 1.6, og[4])
    c.rect(18, 19, 27, 21, sl[3])
    c.hline(19, 25, 20, yl[5])
    c.px(30, 20, gr[4])
    c.px(33, 20, tl[5])

    # 8px deep 3/4 cedar telegraph desktop (x=4..43, y=9..16)
    c.chamfer_rect(4, 9, 43, 16, 1, fw[4])
    c.hline(5, 42, 9, cd[5])
    c.hline(5, 42, 16, cd[6])

    # Desktop Apparatus 1 (left): Twin wound copper induction coils (x=7..16, y=5..13)
    for cx in (9, 14):
        c.rect(cx - 1, 6, cx + 1, 13, ak[4])
        for cy in (7, 9, 11):
            c.hline(cx - 1, cx + 1, cy, og[4])
        c.px(cx, 5, sl[5])
    c.hline(9, 14, 5, gl[6])  # tiny cyan spark bridge between coil tips!

    # Desktop Apparatus 2 (center): Glowing cyan aether resonator crystal in brass fork (x=19..27, y=3..14)
    c.rect(20, 12, 26, 14, og[3])
    c.vline(19, 7, 12, og[4])
    c.vline(27, 7, 12, og[3])
    c.poly([(23, 3), (26, 7), (25, 12), (21, 12), (20, 7)], tl[4])
    c.poly([(23, 4), (24, 7), (24, 11), (21, 11)], tl[5])

    # Desktop Apparatus 3 (right): Gleaming brass Morse tapper key & operator headphones (x=29..41)
    c.rect(29, 12, 34, 14, og[3])
    c.hline(30, 34, 11, og[4])
    c.px(34, 11, kr[2])  # Morse tapper knob
    # Curved steel-and-leather headphones resting on right desk corner
    c.ellipse_ring(38.0, 11.5, 2.6, 2.0, sl[4], 20)
    c.rect(35, 12, 36, 14, kr[2])
    c.rect(40, 12, 41, 14, kr[2])

    c.outline_silhouette(kr[0], 2, 1, 45, 28)
    c.shadow_under(6, 43, 28, 29, R["asphalt"][1])

    # Post-outline dazzling cyan resonator heart & spark highlights
    c.vline(22, 5, 10, gl[6])
    c.px(23, 4, wh[6])
    c.px(22, 6, wh[6])
    c.px(11, 5, wh[6])
    c.px(31, 11, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. si-w01-nav-clk (2x4 = 32x64, Class A)
# Tall white-marble and brass skyport plaza clock pillar displaying a crisp sky-blue dial.
# ---------------------------------------------------------------------------
def make_nav_clk() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    bl = R["blue"]
    nv = R["navy"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    kr = R["kuro"]

    # Stepped white-marble plaza plinth (x=6..25, y=47..60)
    # 5px 3/4 marble top cap (y=47..51) + 9px carved front masonry (y=52..60)
    c.chamfer_rect(6, 47, 25, 51, 2, wh[4])
    c.hline(8, 23, 47, wh[5])
    c.hline(7, 24, 51, wh[6])
    c.rect(6, 52, 25, 60, st[3])
    c.hline(6, 25, 52, st[1])
    c.rect(8, 53, 23, 59, wh[3])
    c.frame(10, 54, 21, 58, og[3])  # gilded bronze plaque on plinth

    # Fluted white-marble pillar shaft (x=11..20, y=25..48)
    c.rect(11, 25, 20, 48, st[3])
    c.rect(12, 25, 18, 48, wh[4])
    c.vline(13, 25, 48, wh[6])
    c.vline(16, 25, 48, cw[3])
    # Brass collar bands along shaft
    for by in (27, 37, 46):
        c.hline(11, 20, by, og[4])
        c.hline(11, 20, by + 1, ch[3])

    # Ornate 3/4 brass-and-marble clock head housing (x=6..25, y=5..25)
    # 5px 3/4 domed azure-and-gold roof cap (y=5..9) + clock case (y=10..24)
    c.chamfer_rect(6, 6, 25, 10, 2, bl[3])
    c.chamfer_rect(8, 6, 23, 9, 1, bl[4])
    c.hline(9, 22, 6, bl[5])
    c.hline(6, 25, 10, og[4])
    # Golden winged finial atop clock roof (y=2..5)
    c.hline(12, 19, 4, og[4])
    c.vline(15, 2, 5, og[4])
    c.vline(16, 3, 5, ch[3])

    # Square white-marble & brass clock case (x=7..24, y=11..24)
    c.rect(7, 11, 24, 24, wh[3])
    c.frame(7, 11, 24, 24, og[3])
    # Crisp circular sky-blue & white clock dial (cx=15.5, cy=17.5, r=5.6)
    c.ellipse(15.5, 17.5, 5.8, 5.8, og[3])
    c.ellipse(15.5, 17.5, 4.8, 4.8, bl[3])  # azure outer chapter ring
    c.ellipse(15.5, 17.5, 3.2, 3.2, wh[6])  # crisp white inner dial
    # Gold 12/3/6/9 cardinal hour markers
    c.px(15, 13, yl[5])
    c.px(15, 22, yl[5])
    c.px(11, 17, yl[5])
    c.px(20, 17, yl[5])
    # Navy clock hands set to 10:10
    c.line(15, 17, 13, 15, nv[0])
    c.line(15, 17, 18, 15, nv[0])

    c.outline_silhouette(kr[0], 4, 0, 27, 61)
    c.shadow_under(7, 27, 61, 62, R["asphalt"][1])

    # Post-outline gold gleams
    c.px(15, 2, yl[5])
    c.px(13, 4, yl[5])
    c.px(18, 4, yl[5])
    c.px(15, 17, og[4])
    return c


# ---------------------------------------------------------------------------
# 9. si-w01-nav-bin (2x2 = 32x32, Class B)
# Pedestal-mounted twin brass lookout binoculars aimed out over the cloud sea.
# ---------------------------------------------------------------------------
def make_nav_bin() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wh = R["white"]
    st = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    gl = R["glass"]
    tl = R["teal"]
    sl = R["steel"]
    kr = R["kuro"]

    # Octagonal 3/4 white-marble deck base (x=8..23, y=21..27)
    # 4px 3/4 top flange (y=21..24) + 3px front base (y=25..27)
    c.chamfer_rect(8, 21, 23, 24, 2, wh[4])
    c.hline(10, 21, 24, wh[6])
    c.rect(8, 25, 23, 27, st[2])
    c.hline(8, 23, 25, st[1])

    # Fluted brass pedestal post & coin-operated azimuth gear box (x=12..19, y=12..23)
    c.rect(14, 12, 17, 23, ch[3])
    c.vline(15, 12, 23, og[4])
    c.rect(12, 16, 19, 19, og[3])
    c.px(16, 17, kr[1])  # coin slot
    # Brass yoke cradle holding binoculars (y=11..14)
    c.line(15, 13, 12, 10, og[3])
    c.line(16, 13, 18, 12, ch[2])

    # Twin flared brass lookout binocular barrels aimed up-right toward cloud horizon
    # Back/upper barrel ((7, 10) -> (23, 5))
    c.thick_line(8, 10, 23, 6, 1, ch[3])
    c.line(8, 9, 23, 5, og[4])
    # Front/lower barrel ((9, 13) -> (25, 9))
    c.thick_line(10, 13, 25, 9, 2, ch[2])
    c.thick_line(10, 12, 25, 8, 1, og[3])
    c.line(10, 11, 24, 7, og[4])

    # Dark rubberized eyepieces at bottom-left (x=6..10, y=9..14)
    c.ellipse(7.0, 10.0, 1.5, 1.5, sl[2])
    c.ellipse(9.0, 13.0, 1.6, 1.6, sl[1])
    # Gleaming sky-cyan objective lenses at upper-right muzzles (x=23..26, y=5..11)
    c.ellipse(23.5, 6.0, 1.6, 2.0, gl[4])
    c.ellipse(25.5, 9.0, 1.8, 2.4, tl[4])

    c.outline_silhouette(kr[0], 4, 3, 28, 28)
    c.shadow_under(9, 25, 28, 29, R["asphalt"][1])

    # Post-outline bright cyan lens glints & sunlit gold barrel highlights
    c.px(25, 8, wh[6])
    c.px(26, 9, gl[6])
    c.px(23, 5, wh[6])
    c.line(13, 10, 21, 8, yl[5])
    c.px(15, 17, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. si-w01-nav-flg (2x2 = 32x32, Class B)
# Slotted wooden signal-flag locker filled with colorful rolled maritime sky pennants.
# ---------------------------------------------------------------------------
def make_nav_flg() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    bl = R["blue"]
    nv = R["navy"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    tl = R["teal"]
    wh = R["white"]
    kr = R["kuro"]

    # 3/4 cedar signal-flag cubby cabinet (x=4..26, y=6..27)
    # 6px 3/4 top deck (y=6..11) + 16px slotted pigeonhole front (y=12..27)
    c.chamfer_rect(4, 6, 26, 11, 1, cd[4])
    c.hline(5, 25, 6, cd[5])
    c.hline(5, 25, 11, cd[6])
    # Brass corner caps on top
    c.rect(4, 10, 6, 11, og[4])
    c.rect(24, 10, 26, 11, og[4])

    # Front cedar frame & 3x3 recessed cubby pigeonholes (x=4..26, y=12..27)
    c.rect(4, 12, 26, 27, wd[2])
    c.rect(6, 13, 24, 25, wd[0])  # dark cubby recesses
    # Horizontal shelf dividers & vertical cubby partitions
    for hy in (17, 21):
        c.hline(5, 25, hy, fw[3])
    for vx in (12, 18):
        c.vline(vx, 13, 25, fw[3])

    # Colorful rolled maritime sky-pennant scrolls tucked into the 9 cubbies!
    cubby_flags = [
        (7, 14, bl[4], wh[6]),   (13, 14, og[4], yl[5]),  (19, 14, rd[4], rd[5]),
        (7, 18, wh[5], bl[4]),   (13, 18, tl[4], tl[5]),  (19, 18, yl[4], wh[6]),
        (7, 22, nv[4], yl[5]),   (13, 22, rd[3], wh[5]),  (19, 22, bl[5], yl[5]),
    ]
    for fx, fy, c_main, c_hi in cubby_flags:
        c.rect(fx, fy, fx + 3, fy + 2, c_main)
        c.px(fx + 1, fy, c_hi)
        c.px(fx + 2, fy + 1, c_hi)

    # Sample blue-and-gold swallowtail sky pennant draped down right side (x=25..28, y=10..21)
    c.poly([(25, 10), (28, 12), (28, 20), (26, 18), (25, 21)], bl[4])
    c.hline(25, 28, 14, og[4])

    c.outline_silhouette(kr[0], 2, 4, 30, 28)
    c.shadow_under(5, 28, 28, 29, R["asphalt"][1])

    # Post-outline crisp highlights
    c.px(5, 10, yl[5])
    c.px(25, 10, yl[5])
    c.px(27, 14, yl[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w01-nav-tbl", 4, 2, "Class B", make_nav_tbl),
    ("si-w01-nav-lht", 3, 5, "Class A", make_nav_lht),
    ("si-w01-nav-sem", 2, 4, "Class A", make_nav_sem),
    ("si-w01-nav-bar", 3, 2, "Class B", make_nav_bar),
    ("si-w01-nav-hlm", 2, 2, "Class B", make_nav_hlm),
    ("si-w01-nav-glb", 2, 3, "Class A", make_nav_glb),
    ("si-w01-nav-rad", 3, 2, "Class B", make_nav_rad),
    ("si-w01-nav-clk", 2, 4, "Class A", make_nav_clk),
    ("si-w01-nav-bin", 2, 2, "Class B", make_nav_bin),
    ("si-w01-nav-flg", 2, 2, "Class B", make_nav_flg),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 26, 40, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI01 Sky Island Airship Dock - Batch si01_b04 Navigation Charts, Lighthouse & Signals (4x QA | sky-island.json)",
        fill=(235, 244, 255, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 36, 54, 255),
            outline=(66, 88, 118, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 54, 74, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(52, 66, 88, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 94, 122, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 94, 122, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 130, 164, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 48, 68, 255), outline=(112, 140, 176, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(238, 245, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(166, 188, 216, 255))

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

    verify_against_catalog("si01_b04", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
