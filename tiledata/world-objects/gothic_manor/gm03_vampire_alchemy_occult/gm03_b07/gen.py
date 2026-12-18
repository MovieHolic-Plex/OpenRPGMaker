#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM03 batch gm03_b07.

Slug: gm03_vampire_alchemy_occult / Batch: gm03_b07
Title: 은·성수 뱀파이어 헌터 작업대·말뚝·은탄 주조기·석궁 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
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
# 1. gm-w03-hnt-bnk (4x2 = 64x32, Class B)
# Sturdy oak hunter workbench with bullet molds, silver ingots, lantern, and monster bestiary.
# ---------------------------------------------------------------------------
def make_hnt_bnk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ku = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    cr = R["cream"]
    ch = R["cha"]
    rd = R["red"]
    og = R["orange"]

    # Sturdy oak legs + lower storage shelf plank
    for lx in (5, 55):
        c.rect(lx, 20, lx + 3, 28, wd[1])
        c.vline(lx, 20, 28, wd[3])
    c.rect(30, 22, 33, 28, wd[1])
    c.rect(9, 24, 54, 26, dw[2])
    c.hline(9, 54, 24, wd[2])
    # Small wooden ammo box & silver crate under bench
    c.rect(14, 21, 22, 24, ch[3])
    c.hline(14, 22, 21, ch[5])
    c.rect(38, 21, 46, 24, ku[2])
    c.hline(38, 46, 21, st[4])

    # Front apron with drawers (y=17..21)
    c.rect(4, 17, 59, 21, wd[2])
    c.hline(4, 59, 17, dw[1])
    for dx0 in (16, 33, 46):
        c.frame(dx0, 18, dx0 + 10, 20, dw[2])
        c.hline(dx0 + 4, dx0 + 6, 19, ch[6])

    # True 3/4 rectangular oak workbench top (x=3..60, y=5..16 -> 12px deep!)
    c.rect(3, 5, 60, 16, wd[3])
    c.hline(3, 60, 5, wd[4])
    c.hline(4, 59, 9, dw[3])
    c.hline(4, 59, 13, dw[3])
    c.hline(3, 60, 16, fw[4])  # crisp front edge

    # Heavy forged bench vise clamped at front-left (x=7..12, y=15..22)
    c.rect(7, 15, 12, 19, ku[3])
    c.hline(7, 12, 15, st[5])
    c.vline(9, 19, 22, st[4])
    c.hline(7, 11, 21, st[5])

    # 1) Stacked gleaming silver ingots on left (x=6..14, y=7..12)
    for ix, iy in ((6, 10), (10, 10), (8, 8)):
        c.rect(ix, iy, ix + 3, iy + 2, wh[3])
        c.hline(ix, ix + 3, iy, wh[6])
        c.px(ix, iy + 1, wh[5])

    # 2) Hinged cast-iron bullet mold block + gleaming silver bullets (x=16..25, y=8..14)
    c.rect(16, 9, 20, 13, ku[3])
    c.rect(21, 9, 25, 13, ku[2])
    for by in (10, 12):
        c.px(18, by, wh[6])
        c.px(19, by, wh[4])
        c.px(22, by, ku[0])
    # Mold handles extending down-left
    c.line(16, 13, 14, 15, st[4])
    c.line(21, 13, 20, 15, st[3])

    # 3) Open Monster Bestiary book in center (x=28..42, y=7..14)
    c.rect(28, 7, 42, 14, rd[1])  # dark crimson cover
    c.rect(29, 7, 34, 13, cr[4])  # left page
    c.rect(36, 7, 41, 13, cr[5])  # right page
    c.vline(35, 7, 13, cr[2])
    # Tiny crimson bat/vampire diagram on left page + ink text on right
    c.hline(30, 33, 9, rd[2])
    c.px(31, 10, rd[3])
    c.px(32, 10, rd[3])
    c.hline(37, 40, 9, ku[2])
    c.hline(37, 40, 11, ku[2])
    c.vline(38, 14, 16, rd[4])  # bookmark ribbon hanging over front lip

    # 4) Brass hunter lantern (x=45..50, y=2..12) + sharpened ash stakes (x=52..58)
    c.rect(45, 9, 50, 12, ch[4])
    c.rect(46, 5, 49, 10, og[3])
    c.hline(45, 50, 4, ch[5])
    c.rect(46, 3, 49, 4, ch[6])
    # Two sharpened ash wooden stakes & silver bullets on right
    c.hline(52, 57, 9, fw[4])
    c.px(58, 9, cr[5])
    c.hline(52, 57, 11, fw[3])
    c.px(58, 11, cr[5])
    for bx in (53, 55, 57):
        c.vline(bx, 13, 14, wh[6])

    c.outline_silhouette(dw[0], 1, 1, 62, 29)
    # Re-pop bright lantern flame core AFTER outline
    c.rect(47, 6, 48, 9, og[5])
    c.px(46, 7, og[4])

    c.shadow_under(5, 60, 29, 30, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 2. gm-w03-hnt-mlt (2x2 = 32x32, Class B)
# Compact iron hunter crucible furnace pouring bright molten silver into bullet casts.
# ---------------------------------------------------------------------------
def make_hnt_mlt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ku = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    rd = R["red"]
    sn = R["stone"]

    # Left: Compact riveted cylindrical cast-iron coal furnace (x=3..16, y=8..27)
    # Short iron legs
    c.rect(4, 25, 6, 28, ku[2])
    c.rect(13, 25, 15, 28, ku[1])
    # Furnace cylindrical drum front (y=12..25)
    c.rect(4, 12, 15, 25, ku[2])
    c.vline(4, 12, 25, ku[4])
    c.vline(5, 12, 25, ku[3])
    c.vline(15, 12, 25, ku[1])
    c.hline(4, 15, 24, ku[4])
    # Glowing coal grate window on front of furnace
    c.rect(7, 18, 12, 22, rd[1])
    c.rect(8, 19, 11, 21, og[3])
    c.vline(9, 18, 22, ku[2])
    c.vline(11, 18, 22, ku[2])

    # 3/4 Top rim of furnace (y=8..13) glowing with hot coals
    c.ellipse(9.5, 10.5, 6.0, 2.8, ku[4])
    c.ellipse(9.5, 10.5, 4.5, 1.8, og[2])

    # Tilted dark-graphite crucible pot held by iron tongs above furnace, pouring right!
    c.line(2, 5, 8, 8, st[4])  # tong handle on top-left
    c.poly([(7, 6), (15, 7), (16, 11), (8, 11)], ku[3])
    c.hline(8, 14, 6, st[4])
    # Pool of molten silver inside tilted crucible
    c.hline(10, 15, 8, cw[4])
    c.hline(11, 16, 9, wh[6])

    # Right: Low stone/iron casting block + 6-bullet iron mold (x=17..29, y=17..28)
    # 3/4 stone anvil plinth
    c.rect(17, 20, 29, 23, sn[3])
    c.hline(17, 29, 20, sn[4])
    c.rect(17, 24, 29, 27, sn[1])
    # Open cast-iron bullet mold block sitting on plinth (x=18..26, y=16..21)
    c.rect(18, 16, 26, 19, ku[4])
    c.hline(18, 26, 19, st[4])
    c.rect(18, 20, 26, 21, ku[2])
    # Mold bullet cavities filled with gleaming molten silver
    for mx in (20, 22, 24):
        c.px(mx, 17, wh[6])
        c.px(mx, 18, cw[4])
    # Two cooled gleaming silver bullets sitting at right corner
    c.vline(27, 19, 21, wh[6])
    c.vline(28, 20, 22, cw[5])

    # Bright molten silver stream pouring from crucible lip (x=16, y=9) into mold (x=20, y=17)
    c.line(16, 9, 20, 17, cw[5])
    c.line(16, 10, 19, 17, wh[6])

    c.outline_silhouette(ku[0], 1, 3, 30, 29)
    # Re-pop glowing silver stream & furnace embers AFTER outline!
    c.line(16, 9, 20, 17, wh[6])
    c.px(19, 16, cw[5])
    c.px(20, 17, wh[6])
    c.px(8, 20, og[5])
    c.px(10, 20, og[4])
    c.px(8, 11, og[4])

    c.shadow_under(4, 29, 28, 29, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w03-hnt-kit (2x2 = 32x32, Class B)
# Open dark-leather hunter valise neatly strapped with ash stakes, silver dagger, and holy vials.
# ---------------------------------------------------------------------------
def make_hnt_kit() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    ch = R["cha"]
    rd = R["red"]
    fw = R["floorwood"]
    wh = R["white"]
    gl = R["glass"]
    cr = R["cream"]

    # Hinged upright open upper lid of leather valise (x=5..26, y=3..15)
    # 2px top leather thickness
    c.rect(5, 3, 26, 4, ch[3])
    c.hline(6, 25, 3, ch[4])
    # Lid interior framed in dark walnut leather + crimson velvet lining
    c.rect(5, 5, 26, 15, ch[1])
    c.rect(7, 6, 24, 14, rd[1])
    c.hline(7, 24, 6, rd[0])
    # Brass corners on upper lid
    for bx in (5, 25):
        c.rect(bx, 3, bx + 1, 5, ch[6])

    # Strapped inside upper lid:
    # Three sharpened pale-ash wooden stakes (x=9, 12, 15, y=7..13)
    for sx in (9, 12, 15):
        c.vline(sx, 7, 12, fw[4])
        c.px(sx, 13, cr[5])  # sharp tip
    # Horizontal leather strap across stakes
    c.hline(8, 16, 10, ch[2])
    # Gleaming silver cross-hilted vampire dagger on right of lid (x=19..23, y=7..13)
    c.vline(21, 7, 8, ch[6])
    c.hline(19, 23, 8, ch[7])  # golden crossguard
    c.vline(21, 9, 13, wh[6])
    c.vline(20, 9, 12, wh[4])

    # Lower 3/4 Open Valise Tray (x=4..27, y=16..24 top cavity + y=25..28 front leather wall)
    c.rect(4, 16, 27, 24, ch[2])
    c.rect(6, 17, 25, 23, rd[0])
    # Items nestled inside lower tray:
    # Two glowing cyan holy-water vials on left (x=7..13, y=18..22)
    for vx in (8, 12):
        c.px(vx, 18, ch[6])  # gold cork stopper
        c.rect(vx - 1, 19, vx + 1, 22, gl[4])
        c.px(vx, 20, gl[6])
    # Silver crucifix & row of 3 silver bullets on right (x=16..24)
    c.vline(17, 18, 22, wh[6])
    c.hline(16, 18, 19, wh[6])
    for bx in (21, 23, 24):
        c.vline(bx, 19, 22, wh[5])
        c.px(bx, 19, wh[6])

    # Crisp front leather rim & front elevation with brass lock clasps (y=24..28)
    c.hline(4, 27, 24, ch[4])
    c.rect(4, 25, 27, 28, ch[1])
    c.vline(4, 25, 28, ch[5])   # brass corner guard left
    c.vline(27, 25, 28, ch[4])  # brass corner guard right
    # Center leather handle + twin brass buckles
    c.rect(10, 25, 11, 27, ch[6])
    c.rect(20, 25, 21, 27, ch[6])
    c.hline(13, 18, 26, dw[2])
    c.hline(14, 17, 27, ch[4])

    c.outline_silhouette(dw[0], 2, 1, 29, 29)
    # Re-pop holy-water cyan glint AFTER outline
    c.px(8, 20, gl[6])
    c.px(12, 20, gl[6])

    c.shadow_under(5, 28, 29, 30, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 4. gm-w03-hnt-map (3x3 = 48x48, Class A, hang=True)
# Framed gothic parish map pinned with crimson string linking crypts and castles.
# ---------------------------------------------------------------------------
def make_hnt_map() -> Canvas:
    c = Canvas(3, 3)  # 48x48, wall-mounted (hang=True, NO floor shadow)
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    cr = R["cream"]
    kn = R["kinari"]
    gl = R["glass"]
    ms = R["moss"]
    rd = R["red"]
    wh = R["white"]
    ku = R["kuro"]

    # Outer dark-walnut gothic wall frame (x=4..43, y=4..43)
    # Slim 2px 3/4 top edge of frame
    c.rect(4, 4, 43, 5, wd[4])
    c.hline(5, 42, 4, wd[5])
    # Moulded wood frame front
    c.rect(4, 6, 43, 43, dw[2])
    c.frame(5, 7, 42, 42, wd[2])
    c.frame(7, 9, 40, 40, dw[1])
    # Ornate antique brass corner mounts
    for cx0, cy0 in ((4, 6), (41, 6), (4, 41), (41, 41)):
        c.rect(cx0, cy0, cx0 + 2, cy0 + 2, ch[5])
        c.px(cx0, cy0, ch[7])

    # Aged parchment map canvas inside frame (x=8..39, y=10..39)
    c.rect(8, 10, 39, 39, cr[3])
    c.rect(9, 11, 38, 38, cr[4])
    # Aged parchment shading patches
    c.rect(9, 11, 16, 18, kn[3])
    c.rect(30, 31, 38, 38, kn[2])

    # Winding dark river across parish map
    river_pts = [(9, 28), (14, 26), (19, 27), (24, 23), (29, 22), (35, 19), (38, 18)]
    for i in range(len(river_pts) - 1):
        x1, y1 = river_pts[i]
        x2, y2 = river_pts[i + 1]
        c.line(x1, y1, x2, y2, gl[2])
        c.line(x1, y1 + 1, x2, y2 + 1, gl[3])

    # Dark pine forest clusters & mountain contours
    for fx, fy in ((12, 15), (15, 16), (13, 18), (22, 32), (25, 33), (24, 35)):
        c.px(fx, fy, ms[1])
        c.px(fx, fy - 1, ms[2])

    # Drawn Dracula Castle silhouette at top-right of map (x=31..36, y=12..17)
    c.rect(32, 14, 36, 17, ku[2])
    c.vline(32, 12, 14, ku[2])
    c.vline(34, 11, 14, ku[1])
    c.vline(36, 12, 14, ku[2])

    # Crypt / graveyard cross markers at bottom-left & center
    c.vline(13, 32, 35, ku[2])
    c.hline(12, 14, 33, ku[2])
    c.vline(23, 17, 20, ku[2])
    c.hline(22, 24, 18, ku[2])

    # Small pinned white hunter field-note scraps on border
    c.rect(9, 33, 13, 37, wh[5])
    c.hline(10, 12, 35, ku[3])
    c.rect(32, 32, 37, 37, cr[6])
    c.hline(33, 36, 34, rd[2])
    c.hline(33, 35, 36, ku[3])

    # Taut crimson investigation strings linking pins across crypts -> village -> castle!
    pins = [(13, 33), (23, 18), (34, 15), (15, 22), (34, 33)]
    c.line(13, 33, 15, 22, rd[3])
    c.line(15, 22, 23, 18, rd[3])
    c.line(23, 18, 34, 15, rd[4])
    c.line(23, 18, 34, 33, rd[3])
    c.line(13, 33, 23, 18, rd[2])
    # Red circle drawn around the vampire castle
    c.ellipse_ring(34.0, 15.0, 3.5, 3.2, rd[3], 24)

    # Gleaming silver/gold pushpin heads
    for px0, py0 in pins:
        c.px(px0, py0, wh[6])
        c.px(px0, py0 + 1, rd[4])

    c.outline_silhouette(dw[0], 2, 2, 45, 45)
    return c


# ---------------------------------------------------------------------------
# 5. gm-w03-hnt-rck (3x3 = 48x48, Class A)
# Dark-walnut Victorian gun rack displaying silver-inlaid rifles and long pistols.
# ---------------------------------------------------------------------------
def make_hnt_rck() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    st = R["steel"]
    wh = R["white"]
    mp = R["maple"]
    ku = R["kuro"]

    # 1) 3/4 Top Walnut Cornice Cap (x=5..42, y=4..9 -> 6px deep parallel rectangle!)
    c.rect(5, 4, 42, 9, wd[3])
    c.hline(5, 42, 4, wd[4])
    c.hline(5, 42, 9, wd[5])
    c.hline(5, 42, 10, dw[1])  # overhang shadow

    # 2) Back cabinet panel (deep burgundy velvet backing + walnut side pillars, y=11..34)
    c.rect(6, 11, 41, 34, dw[2])
    c.rect(9, 12, 30, 33, mp[0])  # rifle bay velvet backing
    c.vline(31, 12, 33, wd[3])    # divider post
    c.rect(32, 12, 38, 33, dw[1]) # pistol pegboard bay
    c.vline(6, 11, 34, wd[3])
    c.vline(41, 11, 34, dw[1])

    # Notched wooden barrel rest bar across upper rifle bay
    c.hline(9, 30, 17, wd[2])
    c.hline(9, 30, 18, dw[2])

    # 3) Three upright silver-inlaid Victorian hunting rifles + 1 silver barrel blunderbuss (x=12, 17, 22, 27)
    for idx, rx in enumerate((12, 17, 22, 27)):
        # Carved warm walnut buttstock at bottom (y=26..33)
        c.rect(rx - 1, 27, rx + 1, 33, ch[3])
        c.vline(rx - 1, 27, 33, ch[5])
        c.px(rx, 26, ch[4])
        # Silver filigree lockplate & trigger guard
        c.rect(rx - 1, 24, rx, 26, wh[5])
        c.px(rx + 1, 26, ch[6])
        # Long gleaming silver-steel barrel rising to y=13..24
        top_y = 13 if idx % 2 == 0 else 14
        c.vline(rx, top_y, 24, st[5])
        c.vline(rx - 1, top_y + 2, 24, ku[3])
        c.px(rx, top_y, wh[6])
        if idx == 1:
            # Brass telescopic hunter sight on 2nd rifle
            c.vline(rx + 1, 18, 23, ch[6])

    # Two horizontal silver-plated long pistols mounted in right bay (y=16..20, y=24..28)
    for py in (16, 24):
        c.hline(33, 37, py, wh[5])
        c.hline(33, 36, py + 1, st[4])
        c.rect(36, py + 1, 37, py + 3, ch[4])  # pistol grip
        c.px(33, py, wh[6])

    # 4) Lower Ammo Chest Base (3/4 shelf ledge y=34..36 + front drawers y=37..43 + feet y=44..45)
    c.rect(5, 34, 42, 36, wd[3])
    c.hline(5, 42, 36, wd[4])
    c.rect(5, 37, 42, 43, wd[1])
    c.hline(5, 42, 37, dw[1])
    # Twin drawers with silver hunter cross escutcheons
    c.frame(8, 38, 22, 42, dw[2])
    c.frame(25, 38, 39, 42, dw[2])
    for kx in (15, 32):
        c.vline(kx, 39, 41, wh[6])
        c.hline(kx - 1, kx + 1, 40, wh[5])
    # Bracket feet
    c.rect(6, 43, 10, 45, dw[2])
    c.rect(37, 43, 41, 45, dw[2])

    c.outline_silhouette(dw[0], 3, 2, 44, 46)
    c.shadow_under(6, 43, 46, 47, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w03-hnt-trp (2x2 = 32x32, Class B)
# Heavy silver-edged steel hunter jaw traps and coiled silver-plated binding chains.
# ---------------------------------------------------------------------------
def make_hnt_trp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ku = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]

    # Ground contact shadow underneath trap & chain coil
    c.ellipse(12.5, 19.5, 9.5, 5.5, R["asphalt"][0])
    c.ellipse(23.5, 21.0, 6.0, 4.5, R["asphalt"][0])

    # Forged V-spring lever arm extending top-left from jaw trap (x=3..9, y=10..15)
    c.line(3, 11, 8, 15, ku[3])
    c.line(4, 10, 9, 14, st[4])
    c.px(3, 10, st[6])

    # Open serrated steel monster jaw trap in 3/4 view (cx=12.5, cy=18.0, rx=8.2, ry=4.8)
    c.ellipse(12.5, 18.5, 8.0, 4.6, ku[2])
    c.ellipse(12.5, 18.0, 6.4, 3.4, ku[1])
    # Outer curved steel jaw rims
    c.ellipse_ring(12.5, 18.0, 7.8, 4.4, st[4], 48)
    # Crossbars & central brass trigger pressure pan
    c.hline(6, 19, 18, ku[3])
    c.ellipse(12.5, 18.0, 2.8, 1.8, ch[5])
    c.px(12, 18, ch[7])
    c.px(13, 18, ch[7])

    # Gleaming silver serrated fangs along upper & lower open jaws!
    for tx in (7, 9, 11, 14, 16, 18):
        c.px(tx, 14, wh[6])
        c.px(tx, 15, cw[4])
        c.px(tx, 22, wh[6])
        c.px(tx, 21, cw[4])

    # Right side: Coiled gleaming silver-plated binding chains + iron stake pin (x=19..29, y=12..25)
    c.ellipse_ring(23.5, 20.0, 4.8, 3.4, ku[3], 40)
    c.ellipse_ring(23.5, 19.5, 4.5, 3.0, st[5], 40)
    c.ellipse_ring(23.5, 19.5, 2.8, 1.8, cw[4], 32)
    for sx, sy in ((20, 18), (22, 17), (25, 17), (27, 19), (24, 22), (21, 21)):
        c.px(sx, sy, wh[6])
    # Chain connecting trap swivel to coil + upright iron anchor stake at top-right
    c.line(18, 20, 20, 21, st[5])
    c.vline(26, 9, 16, st[4])
    c.vline(27, 10, 16, ku[3])
    c.ellipse_ring(26.5, 9.0, 1.8, 1.5, wh[5], 16)

    c.outline_silhouette(ku[0], 1, 6, 30, 27)
    return c


# ---------------------------------------------------------------------------
# 7. gm-w03-hnt-ltn (2x3 = 32x48, Class A)
# Brass-and-iron stand suspending a focused cyan-lens monster-revealing lantern.
# ---------------------------------------------------------------------------
def make_hnt_ltn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ku = R["kuro"]
    st = R["steel"]
    ch = R["cha"]
    gl = R["glass"]
    cw = R["coolwhite"]

    # Heavy clawed wrought-iron tripod pedestal base (x=5..21, y=38..45)
    c.ellipse(11.5, 42.0, 6.5, 2.5, ku[2])
    c.ellipse(11.5, 41.2, 5.5, 1.8, ku[4])
    c.line(11, 38, 5, 44, ku[3])
    c.line(11, 37, 6, 44, st[4])
    c.line(12, 38, 18, 44, ku[2])
    c.line(12, 37, 17, 44, ku[4])
    c.rect(10, 35, 13, 41, ch[4])  # brass collar at base of pole
    c.vline(10, 35, 41, ch[6])

    # Tall vertical wrought-iron pole with brass rings (x=10..12, y=7..35)
    c.rect(10, 7, 12, 35, ku[3])
    c.vline(10, 7, 35, st[4])
    for ry in (15, 25):
        c.hline(9, 13, ry, ch[5])
        c.px(10, ry, ch[7])

    # Gothic arched scroll arm curving right at top (x=11..23, y=3..11)
    c.vline(11, 3, 6, ch[6])  # gothic spire finial on pole
    c.hline(12, 21, 5, ku[4])
    c.hline(12, 22, 6, st[4])
    c.line(12, 11, 18, 6, ku[3])  # diagonal scroll brace
    c.px(15, 9, ch[5])
    # Short brass suspension chain at x=21, y=7..11
    c.vline(21, 7, 11, ch[6])

    # Suspended Focused Cyan-Lens Hunter Lantern (x=16..26, y=12..29)
    # 3/4 Brass Pagoda / Domed Hood Cap (y=12..16 -> 5px top hood!)
    c.rect(19, 12, 23, 13, ch[5])
    c.poly([(16, 16), (26, 16), (24, 13), (18, 13)], ch[4])
    c.hline(18, 22, 14, ch[6])
    c.hline(16, 26, 16, ch[7])  # crisp front brass brim

    # Lantern body frame + glowing spectral-cyan bullseye revealing lens (y=17..25)
    c.rect(17, 17, 25, 25, ku[3])
    c.rect(18, 18, 24, 24, gl[3])
    c.ellipse(21.0, 21.0, 2.8, 2.8, gl[5])
    # Brass corner ribs & bottom cap + finial
    c.vline(17, 17, 25, ch[5])
    c.vline(25, 17, 25, ch[3])
    c.rect(16, 25, 26, 26, ch[5])
    c.poly([(18, 27), (24, 27), (21, 29)], ch[4])

    c.outline_silhouette(ku[0], 3, 1, 28, 46)
    # Re-pop brilliant spectral-cyan monster-revealing lens glow AFTER outline!
    c.rect(19, 19, 23, 23, gl[5])
    c.rect(20, 20, 22, 22, gl[6])
    c.px(20, 20, cw[5])
    c.px(21, 21, cw[5])

    c.shadow_ellipse(13.5, 44.5, 9.0, 2.0, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 8. gm-w03-hnt-dmy (2x3 = 32x48, Class A)
# Scarred timber target dummy pierced by silver-tipped crossbow bolts.
# ---------------------------------------------------------------------------
def make_hnt_dmy() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    ch = R["cha"]
    mp = R["maple"]
    rd = R["red"]
    cr = R["cream"]
    wh = R["white"]
    ku = R["kuro"]

    # Heavy crossed-oak X-base on floor (x=5..26, y=38..44)
    # 3/4 horizontal & front-to-back base skids
    c.rect(5, 39, 26, 41, wd[3])
    c.hline(5, 26, 39, fw[3])
    c.rect(5, 42, 26, 43, wd[1])
    c.rect(12, 37, 19, 44, wd[2])
    c.hline(12, 19, 37, wd[4])
    c.rect(13, 42, 18, 45, dw[2])
    # Diagonal iron/wood braces into center post
    c.line(9, 40, 14, 34, dw[3])
    c.line(22, 40, 17, 34, dw[2])

    # Center vertical oak post (x=14..17, y=10..41)
    c.rect(14, 10, 17, 41, wd[2])
    c.vline(14, 10, 41, wd[4])

    # Turned wooden dummy head block (x=12..19, y=4..11)
    # 3/4 cylindrical top cap (y=4..6)
    c.ellipse(15.5, 5.5, 3.8, 1.8, fw[4])
    c.rect(12, 6, 19, 11, fw[2])
    c.vline(12, 6, 11, fw[3])
    c.vline(19, 6, 11, wd[2])
    # Grim chalk-drawn vampire fangs / eyes on dummy head
    c.px(14, 8, ku[1])
    c.px(17, 8, ku[1])
    c.hline(14, 17, 10, ku[1])

    # Horizontal wooden shoulder crossbar arms (x=4..27, y=15..19)
    c.rect(4, 15, 27, 16, fw[3])  # 3/4 top plane of arm bar
    c.rect(4, 17, 27, 19, wd[2])

    # Scarred burlap & dark vampire-cloak torso dummy (x=10..21, y=13..32)
    c.rect(10, 13, 21, 15, fw[3])  # 3/4 top shoulder plane
    c.rect(10, 15, 21, 32, ch[4])
    c.vline(10, 15, 32, ch[5])
    c.vline(21, 15, 32, ch[2])
    # Tattered dark-burgundy cape draped over shoulders (mock vampire cloak)
    c.poly([(9, 14), (13, 14), (11, 29), (8, 27)], mp[1])
    c.poly([(19, 14), (22, 14), (23, 27), (20, 29)], mp[0])
    # Rope bindings at waist
    c.hline(10, 21, 29, ch[6])
    c.hline(10, 21, 30, ch[3])

    # Painted crimson heart bullseye target on left-center chest (cx=16, cy=21)
    c.ellipse(16.0, 21.5, 3.8, 3.8, cr[4])
    c.ellipse(16.0, 21.5, 2.4, 2.4, rd[2])
    c.px(16, 21, rd[4])

    # Piercing silver-tipped crossbow bolts embedded in heart bullseye & forehead!
    # Bolt 1: straight into heart from front-left
    c.line(5, 19, 15, 21, dw[4])
    c.px(15, 21, wh[6])  # gleaming silver tip in bullseye
    c.px(5, 18, wh[5])   # white feather fletching
    c.px(6, 18, wh[6])
    c.px(5, 20, wh[4])
    # Bolt 2: lower chest from left
    c.line(6, 24, 14, 23, dw[4])
    c.px(14, 23, wh[6])
    c.px(6, 23, wh[5])
    c.px(6, 25, wh[4])
    # Bolt 3: grazing right shoulder / head from top-right
    c.line(25, 6, 18, 9, dw[4])
    c.px(18, 9, wh[6])
    c.px(25, 5, wh[6])
    c.px(26, 6, wh[5])

    c.outline_silhouette(dw[0], 2, 2, 29, 46)
    c.shadow_under(6, 27, 45, 46, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 9. gm-w03-hnt-hrb (3x2 = 48x32, Class B)
# Wooden apothecary rack hung with garlic bulbs, wolfsbane sprigs, and silver charms.
# ---------------------------------------------------------------------------
def make_hnt_hrb() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cr = R["cream"]
    ch = R["cha"]
    gr = R["green"]
    fl = R["foliage"]
    bl = R["blue"]
    wh = R["white"]

    # Sturdy dark-oak side uprights & lower base shelf (x=4..43)
    for ux in (5, 40):
        c.rect(ux, 6, ux + 2, 28, wd[2])
        c.vline(ux, 6, 28, wd[4])
    # Lower 3/4 tray shelf (y=23..27)
    c.rect(6, 23, 41, 25, wd[3])
    c.hline(6, 41, 25, fw[3])
    c.rect(5, 26, 42, 27, wd[1])
    # Basket of extra garlic & wooden herb box on bottom shelf
    c.rect(10, 21, 17, 24, ch[4])
    c.px(12, 21, cr[6])
    c.px(14, 21, cr[5])
    c.rect(30, 21, 37, 24, dw[3])
    c.hline(30, 37, 21, wd[4])

    # True 3/4 Top Apothecary Shelf (x=4..43, y=5..10 -> 6px deep parallel top!)
    c.rect(4, 5, 43, 9, wd[3])
    c.hline(4, 43, 5, wd[4])
    c.hline(4, 43, 9, fw[4])
    c.rect(4, 10, 43, 11, dw[2])  # front hanging rail under top shelf

    # Jars & mortar sitting on top shelf (y=2..7)
    # Green tincture jar on left
    c.rect(9, 4, 12, 7, gr[3])
    c.px(10, 5, gr[5])
    c.hline(9, 12, 3, ch[5])
    # Small mortar & pestle in middle
    c.rect(21, 5, 25, 7, R["stone"][3])
    c.px(24, 4, cr[5])
    # Wooden apothecary spice box on right
    c.rect(32, 4, 38, 7, ch[3])
    c.hline(32, 38, 4, ch[5])

    # Hanging items under the crossbar (y=12..22):
    # 1) Two braided strings of plump white garlic bulbs (x=10..13, x=15..18)
    for gx in (11, 16):
        c.vline(gx, 11, 20, ch[5])  # braided straw cord
        for gy in (13, 16, 19):
            c.rect(gx - 1, gy, gx + 1, gy + 1, cr[5])
            c.px(gx - 1, gy, cr[6])
            c.px(gx + 1, gy + 1, cr[3])

    # 2) Two inverted drying bundles of emerald-and-violet wolfsbane sprigs (x=22..25, x=28..31)
    for wx in (23, 29):
        c.px(wx, 12, ch[6])  # twine knot
        c.vline(wx, 13, 19, fl[2])
        c.vline(wx - 1, 15, 20, fl[3])
        c.vline(wx + 1, 14, 19, gr[2])
        # Purple-indigo wolfsbane bell blossoms at tips
        for by in (17, 19, 21):
            c.px(wx - 1, by, bl[3])
            c.px(wx, by, bl[4])
            c.px(wx + 1, by - 1, R["navy"][4])

    # 3) Dangling gleaming silver cross & crescent hunter ward charms on right (x=34..38)
    c.vline(35, 12, 20, wh[6])
    c.hline(34, 36, 16, wh[6])
    c.vline(38, 12, 16, wh[4])
    c.px(37, 17, wh[6])
    c.px(38, 18, wh[6])
    c.px(39, 17, wh[5])

    c.outline_silhouette(dw[0], 2, 1, 45, 29)
    c.shadow_under(5, 43, 29, 30, R["asphalt"][0])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w03-hnt-chs (3x2 = 48x32, Class B)
# Reinforced dark-steel hunter guild field chest stamped with silver cross crest.
# ---------------------------------------------------------------------------
def make_hnt_chs() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ku = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    rd = R["red"]

    # True 3/4 Rectangular Trunk Lid Top Plane (x=5..42, y=5..15 -> 11px deep!)
    c.rect(5, 5, 42, 15, ku[2])
    c.rect(6, 6, 41, 14, ku[3])
    # Outer silver-steel perimeter binding frame on top lid
    c.frame(5, 5, 42, 15, st[4])
    c.hline(5, 42, 5, st[5])
    c.hline(5, 42, 15, cw[4])  # crisp front lid lip!
    # Vertical steel reinforcement ribs running front-to-back across top lid
    for sx in (11, 35):
        c.rect(sx, 5, sx + 2, 15, st[4])
        c.vline(sx, 5, 15, st[5])

    # Stamped Silver Hunter Guild Cross Crest on center of top lid (x=19..28, y=7..13)
    c.rect(19, 7, 28, 13, rd[1])  # dark crimson enamel shield inlay
    c.hline(20, 27, 10, wh[6])    # horizontal silver cross bar
    c.rect(23, 8, 24, 12, wh[6])  # vertical silver cross bar
    c.px(20, 10, cw[4])
    c.px(27, 10, cw[4])

    # Front Elevation of Reinforced Guild Trunk (y=16..27)
    c.rect(5, 16, 42, 27, ku[1])
    c.rect(6, 17, 41, 26, ku[2])
    c.hline(5, 42, 16, ku[0])  # lid seam shadow

    # Heavy vertical steel straps + corner armor bumpers on front face
    for sx in (5, 11, 35, 40):
        c.rect(sx, 16, sx + 2, 27, st[3])
        c.vline(sx, 16, 27, st[4])
        c.px(sx + 1, 18, wh[5])
        c.px(sx + 1, 25, wh[5])

    # Brass/steel latches at x=12, x=36 + Ornate central silver cross lock-escutcheon (x=21..26, y=16..23)
    c.rect(11, 16, 13, 19, ch[5])
    c.px(12, 17, ch[7])
    c.rect(35, 16, 37, 19, ch[5])
    c.px(36, 17, ch[7])

    c.rect(21, 16, 26, 22, st[4])
    c.vline(23, 17, 21, wh[6])
    c.vline(24, 17, 21, wh[5])
    c.hline(22, 25, 18, wh[6])
    c.px(23, 20, ku[0])  # keyhole

    # Side forged carrying handles protruding at x=3..4 and x=43..44
    c.rect(3, 19, 4, 23, st[4])
    c.rect(43, 19, 44, 23, st[3])

    c.outline_silhouette(ku[0], 1, 3, 46, 28)
    c.shadow_under(5, 44, 29, 30, R["asphalt"][0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w03-hnt-bnk", 4, 2, "Class B", make_hnt_bnk),
    ("gm-w03-hnt-mlt", 2, 2, "Class B", make_hnt_mlt),
    ("gm-w03-hnt-kit", 2, 2, "Class B", make_hnt_kit),
    ("gm-w03-hnt-map", 3, 3, "Class A (hang)", make_hnt_map),
    ("gm-w03-hnt-rck", 3, 3, "Class A", make_hnt_rck),
    ("gm-w03-hnt-trp", 2, 2, "Class B", make_hnt_trp),
    ("gm-w03-hnt-ltn", 2, 3, "Class A", make_hnt_ltn),
    ("gm-w03-hnt-dmy", 2, 3, "Class A", make_hnt_dmy),
    ("gm-w03-hnt-hrb", 3, 2, "Class B", make_hnt_hrb),
    ("gm-w03-hnt-chs", 3, 2, "Class B", make_hnt_chs),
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
    cell_w, cell_h = 328, 372
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 20, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM03 Gothic Manor - Batch gm03_b07 Silver & Holy Vampire Hunter Arsenal (4x QA | gothic-manor.json)",
        fill=(226, 232, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 30, 44, 255),
            outline=(62, 74, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 48, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 82, 104, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 82, 104, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 110, 134, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 42, 58, 255), outline=(102, 116, 142, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(230, 236, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(160, 174, 198, 255))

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

    verify_against_catalog("gm03_b07", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
