#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI01 batch si01_b09.

Slug: si01_airship_dock_skyport / Batch: si01_b09
Title: 천공 경비대 대공포·에테르 탄약·방풍 방벽·신호탑 (10)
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
# 1. si-w01-def-can (3x3 = 48x48, Class A)
# Swivel-mounted brass sky-defense cannon inlaid with glowing cyan focus rings on marble ring.
# ---------------------------------------------------------------------------
def make_def_can() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    nv = R["navy"]

    # Circular white-marble swivel ring platform (3/4 ellipse y=29..44, cx=23.5, cy=36.5)
    c.ellipse(23.5, 37.5, 17.5, 6.5, wh[3])
    c.ellipse(23.5, 36.2, 16.8, 5.8, wh[5])
    c.ellipse(23.0, 35.5, 14.5, 4.6, wh[6])
    # Brass traverse gear track & degree markings
    c.ellipse_ring(23.5, 36.0, 12.8, 4.2, ch[5], 44)
    c.ellipse(23.5, 36.0, 11.2, 3.5, cw[3])

    # Swivel brass & navy turret carriage cheeks (x=14..33, y=22..36)
    c.chamfer_rect(14, 24, 33, 36, 2, ch[4])
    c.rect(16, 25, 31, 34, nv[2])
    c.frame(15, 24, 32, 35, ch[5])
    # Brass elevation handwheel on left cheek
    c.ellipse(13.5, 30.5, 3.0, 3.0, yl[5])
    c.px(13, 30, ch[3])

    # Angled heavy brass sky-defense aether cannon barrel aimed up-right (breech x=11,y=28 -> muzzle x=39,y=7)
    # Breech chamber sphere & glow core (x=10..20, y=21..31)
    c.ellipse(16.0, 25.5, 5.5, 4.8, ch[4])
    c.ellipse(15.5, 24.5, 4.2, 3.5, ch[6])
    c.rect(15, 24, 17, 26, tl[4])

    # Tapered barrel body polygon from (14,22)-(19,28) up to (36,6)-(41,11)
    c.poly([(14, 22), (36, 5), (41, 11), (19, 28)], ch[5])
    c.poly([(14, 22), (36, 5), (38, 8), (16, 25)], yl[4])
    c.line(15, 22, 36, 6, yl[5])  # top sunlit brass specular

    # Three inlaid glowing cyan aether focus rings encircling barrel
    for rx0, ry0 in ((21, 17), (27, 12), (33, 8)):
        c.line(rx0, ry0, rx0 + 4, ry0 + 5, tl[4])
        c.line(rx0 + 1, ry0, rx0 + 5, ry0 + 5, gl[6])

    # Flared brass muzzle crown & glowing cyan bore aperture (x=35..42, y=4..12)
    c.poly([(35, 4), (38, 4), (42, 9), (41, 12), (35, 6)], og[5])
    c.rect(38, 6, 40, 9, tl[4])

    c.outline_silhouette(ink[0], 3, 2, 44, 45)
    # Radiant cyan focus rings & muzzle glow AFTER outline
    for gx, gy in ((16, 25), (23, 19), (29, 14), (35, 10), (39, 7)):
        c.px(gx, gy, tl[5])
    c.px(39, 8, wh[6])
    c.shadow_ellipse(23.5, 44.5, 16.5, 2.2, ink[2])
    return c


# ---------------------------------------------------------------------------
# 2. si-w01-def-bal (3x2 = 48x32, Class B)
# Polished cedar-and-brass repeating sky-ballista loaded with cyan-tipped bolts.
# ---------------------------------------------------------------------------
def make_def_bal() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    wh = R["white"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]

    # Marble & brass tripod pintle mount at bottom (y=21..28, x=14..33)
    c.chamfer_rect(14, 23, 33, 28, 2, wh[4])
    c.hline(16, 31, 23, wh[6])
    c.rect(21, 18, 26, 24, ch[4])
    c.vline(22, 18, 24, yl[4])

    # Swept bow arms & torsion brass canisters spreading wide in 3/4 view (y=5..22)
    # Upper-left & lower-right recurve bow prod limbs (ballista aimed right-upward)
    # Stock beam running from rear-left (x=6, y=20) to front-right (x=41, y=10)
    c.poly([(6, 18), (40, 9), (41, 13), (7, 22)], fw[3])
    c.line(6, 18, 40, 9, cd[5])
    # Brass winch crank at rear-left (x=5..11, y=16..22)
    c.rect(5, 17, 9, 22, ch[5])
    c.px(6, 18, yl[5])

    # Twin brass torsion cylinders near front of stock (x=28..33, y=5..19)
    c.rect(28, 5, 31, 9, ch[5])
    c.hline(28, 31, 5, yl[5])
    c.rect(31, 14, 34, 19, ch[5])
    c.hline(31, 34, 14, yl[5])

    # Recurve cedar-and-brass bow arms + taut cream bowstrings
    c.poly([(28, 6), (17, 3), (19, 6), (28, 8)], fw[4])
    c.poly([(33, 17), (24, 24), (22, 22), (31, 15)], fw[3])
    c.line(18, 5, 14, 17, wh[5])  # upper bowstring
    c.line(23, 23, 14, 18, wh[5])  # lower bowstring

    # Hopper magazine & loaded cyan-crystal-tipped sky-bolt projecting past muzzle (x=16..44)
    c.rect(18, 11, 26, 15, fw[4])
    c.hline(18, 26, 11, yl[5])
    # Main bolt shaft + white feather fletching + glowing cyan crystal broadhead at (x=41..45, y=8..11)
    c.line(15, 16, 42, 9, yl[5])
    c.rect(14, 15, 17, 17, wh[6])  # white feather fletching
    c.poly([(40, 8), (45, 8), (42, 12)], tl[4])

    c.outline_silhouette(ink[0], 2, 1, 46, 29)
    c.px(43, 9, tl[5])
    c.px(42, 9, wh[6])
    c.shadow_under(13, 34, 29, 30, ink[2])
    return c


# ---------------------------------------------------------------------------
# 3. si-w01-def-bar (4x2 = 64x32, Class B)
# Carved white-marble sky-citadel crenellated parapet wall accented with gold relief.
# ---------------------------------------------------------------------------
def make_def_bar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]

    # Moulded white-marble plinth base running full width (y=24..28, x=2..61)
    c.rect(2, 24, 61, 28, wh[3])
    c.hline(2, 61, 24, wh[6])
    c.hline(2, 61, 27, cw[2])

    # Main parapet wall body (y=12..24, x=3..60)
    c.rect(3, 12, 60, 24, wh[4])
    # Three recessed azure-and-gold winged relief panels on front elevation
    for px0 in (7, 25, 43):
        c.rect(px0, 15, px0 + 13, 22, cw[3])
        c.rect(px0 + 1, 16, px0 + 12, 21, bl[3])
        c.frame(px0, 15, px0 + 13, 22, ch[5])
        # Gold winged relief bar inside each panel
        c.hline(px0 + 3, px0 + 10, 18, yl[5])
        c.hline(px0 + 4, px0 + 9, 19, og[4])
        c.px(px0 + 6, 18, tl[4])
        c.px(px0 + 7, 18, tl[4])

    # Four raised crenellated merlons with 3/4 sunlit marble top caps & embrasures between them (y=4..13)
    merlons = [(3, 14), (19, 30), (33, 44), (49, 60)]
    # Lower embrasure sill top planes (y=10..13)
    c.rect(3, 10, 60, 13, wh[5])
    c.hline(3, 60, 10, wh[6])
    c.hline(3, 60, 13, yl[4])  # continuous gold cordon line

    for mx0, mx1 in merlons:
        # Merlon front face (y=8..13) & 3/4 top cap slab (y=4..8)
        c.rect(mx0, 5, mx1, 13, wh[4])
        c.rect(mx0, 4, mx1, 8, wh[6])
        c.hline(mx0, mx1, 8, cw[3])
        # Gilded corner trim on merlon cap
        c.hline(mx0 + 1, mx1 - 1, 9, yl[5])

    c.outline_silhouette(ink[0], 1, 2, 62, 29)
    for px0 in (7, 25, 43):
        c.px(px0 + 6, 18, tl[5])
    c.shadow_under(2, 61, 29, 30, ink[2])
    return c


# ---------------------------------------------------------------------------
# 4. si-w01-def-amm (2x2 = 32x32, Class B)
# Open navy-and-brass munition chest packed with glowing spherical cyan aether shells.
# ---------------------------------------------------------------------------
def make_def_amm() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    nv = R["navy"]
    bl = R["blue"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]

    # Raised open lid behind chest (3/4 angled interior visible y=4..14, x=5..26)
    c.chamfer_rect(5, 4, 26, 14, 1, ch[5])
    c.rect(6, 5, 25, 13, nv[1])
    c.hline(6, 25, 4, yl[5])
    # Padded blue lid lining & brass stays
    c.rect(7, 6, 24, 11, nv[2])
    c.vline(7, 10, 15, yl[4])
    c.vline(24, 10, 15, yl[4])

    # Chest base box front elevation (y=17..28, x=4..27) & open interior tray (y=12..18)
    c.rect(4, 13, 27, 28, nv[2])
    c.frame(4, 17, 27, 28, ch[5])
    # Brass corner brackets & front clasp lock
    for cx0 in (4, 25):
        c.rect(cx0, 17, cx0 + 2, 20, yl[5])
        c.rect(cx0, 26, cx0 + 2, 28, ch[6])
    c.rect(14, 18, 17, 22, yl[5])
    c.px(15, 20, og[4])

    # Dark padded divider tray inside open top plane (x=6..25, y=12..17)
    c.rect(6, 12, 25, 17, ink[1])
    c.frame(5, 12, 26, 17, yl[4])

    # Six glowing spherical cyan aether cannon shells nestled in 3x2 grid
    for sy in (12, 15):
        for sx in (8, 15, 21):
            c.rect(sx, sy, sx + 3, sy + 2, tl[3])
            c.rect(sx + 1, sy, sx + 2, sy + 1, tl[4])
            c.hline(sx, sx + 3, sy + 2, ch[5])  # brass driving band

    c.outline_silhouette(ink[0], 2, 2, 29, 29)
    # Bright glowing cyan orb cores AFTER outline
    for sy in (12, 15):
        for sx in (8, 15, 21):
            c.px(sx + 1, sy, wh[6])
            c.px(sx + 2, sy + 1, tl[5])
    c.shadow_under(5, 26, 29, 30, ink[2])
    return c


# ---------------------------------------------------------------------------
# 5. si-w01-def-shd (2x3 = 32x48, Class A)
# Carved marble pylon projecting a crisp shimmering translucent cyan ward plane.
# ---------------------------------------------------------------------------
def make_def_shd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    bl = R["blue"]

    # Hexagonal white-marble & gold ward projector plinth (y=33..44, x=8..23)
    c.chamfer_rect(8, 35, 23, 44, 2, wh[3])
    c.chamfer_rect(9, 35, 22, 40, 2, wh[5])
    c.hline(10, 21, 35, wh[6])
    # Carved marble pylon shaft with brass rune bands (x=12..19, y=22..36)
    c.rect(12, 22, 19, 36, wh[4])
    c.vline(13, 22, 36, wh[6])
    c.hline(11, 20, 26, ch[5])
    c.hline(11, 20, 33, ch[5])
    c.rect(14, 28, 17, 31, tl[4])  # pylon conduit core

    # Projected hexagonal shimmering cyan ward barrier plane hovering above pylon (x=4..27, y=4..24)
    c.chamfer_rect(4, 4, 27, 23, 5, bl[4])
    c.chamfer_rect(5, 5, 26, 22, 4, gl[5])
    # Translucent hex-grid energy lattice inside ward shield
    for wy in range(6, 22):
        for wx in range(6, 26):
            if c.get_alpha(wx, wy) == 255:
                if (wx + wy) % 4 == 0:
                    c.px(wx, wy, gl[6])
                elif (wx - wy) % 5 == 0:
                    c.px(wx, wy, tl[4])
    # Central floating projector crystal emitter inside ward heart (x=14..17, y=11..17)
    c.chamfer_rect(13, 11, 18, 17, 1, yl[5])
    c.rect(14, 12, 17, 16, tl[4])

    c.outline_silhouette(ink[0], 2, 2, 29, 45)
    # Radiant cyan ward rim & core sparkles AFTER outline
    c.hline(10, 21, 5, tl[5])
    c.hline(10, 21, 22, tl[5])
    c.rect(15, 13, 16, 15, wh[6])
    c.px(15, 29, tl[5])
    c.shadow_under(8, 23, 45, 46, ink[2])
    return c


# ---------------------------------------------------------------------------
# 6. si-w01-def-bnr (2x4 = 32x64, Class A)
# Tall gilded spear pole flying an azure-and-gold winged sky-guard standard.
# ---------------------------------------------------------------------------
def make_def_bnr() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    nv = R["navy"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]

    # Heavy carved white-marble standard base (y=52..60, x=6..18)
    c.chamfer_rect(5, 53, 19, 60, 2, wh[3])
    c.chamfer_rect(6, 53, 18, 57, 1, wh[5])
    c.hline(7, 17, 53, wh[6])
    c.hline(6, 18, 52, ch[5])

    # Tall gilded brass spear pole on left-center (x=11..12, y=7..53)
    c.rect(11, 7, 12, 53, ch[5])
    c.vline(11, 7, 53, yl[5])
    # Winged golden spearhead finial at top (x=9..14, y=2..8)
    c.poly([(11, 2), (14, 7), (9, 7)], yl[5])
    c.vline(11, 2, 7, wh[6])
    c.hline(8, 15, 8, og[5])

    # Horizontal brass banner crossbar & cord (x=10..26, y=11..12)
    c.hline(9, 26, 11, yl[5])
    c.hline(9, 26, 12, ch[5])
    c.px(27, 11, og[5])

    # Long swallowtail azure-and-gold sky-guard banner hanging from crossbar (x=13..26, y=13..47)
    for y in range(13, 47):
        wave = 1 if (19 <= y <= 28 or 39 <= y <= 44) else 0
        for x in range(13 + wave, 26 + wave):
            # Swallowtail V-notch cut at bottom (y >= 41)
            mid_dist = abs(x - (19 + wave))
            if y >= 41 and (y - 40) > mid_dist:
                continue
            is_border = (x == 13 + wave) or (x == 25 + wave) or (y == 13)
            if is_border:
                col = yl[5] if x < 20 else og[4]
            else:
                col = bl[4] if x < 21 else (bl[3] if y < 34 else nv[3])
            c.px(x, y, col)

    # Golden winged crest & cyan star embroidered in upper field of banner (y=18..29)
    c.line(16, 22, 19, 25, wh[6])
    c.line(24, 22, 21, 25, wh[6])
    c.line(16, 24, 19, 26, yl[5])
    c.line(24, 24, 21, 26, yl[5])
    c.rect(19, 20, 21, 27, yl[5])
    c.px(20, 22, tl[4])

    c.outline_silhouette(ink[0], 3, 1, 29, 61)
    c.px(20, 22, tl[5])
    c.shadow_under(5, 19, 61, 62, ink[2])
    return c


# ---------------------------------------------------------------------------
# 7. si-w01-def-box (2x3 = 32x48, Class A)
# Domed white-marble and blue-tile sky-guard sentry pavilion with golden finial.
# ---------------------------------------------------------------------------
def make_def_box() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    nv = R["navy"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]

    # Stepped white-marble octagonal sentry plinth (y=39..44, x=4..27)
    c.chamfer_rect(4, 39, 27, 44, 2, wh[3])
    c.rect(5, 39, 26, 41, wh[5])
    c.hline(6, 25, 39, wh[6])

    # White-marble sentry booth body with open arched watch doorway (x=6..25, y=18..39)
    c.rect(6, 18, 25, 39, wh[4])
    # Corner fluted marble columns
    for cx0 in (6, 23):
        c.rect(cx0, 18, cx0 + 2, 39, wh[5])
        c.vline(cx0, 18, 39, wh[6])
        c.hline(cx0, cx0 + 2, 19, yl[4])
        c.hline(cx0, cx0 + 2, 38, cw[3])

    # Arched dark navy sentry interior & waist-high marble guard half-wall with gold wing emblem
    c.chamfer_rect(10, 21, 21, 38, 3, nv[1])
    c.rect(10, 31, 21, 38, bl[3])
    c.hline(10, 21, 31, yl[5])
    c.hline(13, 18, 34, yl[5])
    c.px(15, 35, og[4])
    c.px(16, 35, og[4])
    # Hanging cyan sentry lantern inside arch top
    c.vline(15, 21, 23, ch[5])
    c.rect(15, 24, 16, 25, tl[4])

    # Moulded marble & gold cornice frieze (y=16..18, x=4..27)
    c.rect(4, 16, 27, 18, wh[6])
    c.hline(5, 26, 18, ch[5])

    # Azure-tiled classical dome roof & golden spire finial (y=4..16, x=5..26)
    c.ellipse(15.5, 14.5, 10.5, 8.5, bl[3])
    c.ellipse(15.0, 13.8, 9.2, 7.2, bl[4])
    c.ellipse(13.5, 11.8, 6.0, 4.5, bl[5])
    # Tile ribs & brass cornice band
    c.hline(4, 27, 15, yl[4])
    c.vline(15, 7, 14, bl[2])
    # Golden spire finial at apex (y=2..6)
    c.rect(14, 5, 17, 7, ch[5])
    c.rect(15, 2, 16, 5, yl[5])
    c.px(15, 2, wh[6])

    c.outline_silhouette(ink[0], 2, 1, 29, 45)
    c.px(15, 24, tl[5])
    c.px(16, 24, wh[6])
    c.shadow_under(5, 26, 45, 46, ink[2])
    return c


# ---------------------------------------------------------------------------
# 8. si-w01-def-brz (2x3 = 32x48, Class A)
# Tall white-marble pedestal brazier blazing with luminous cyan-gold signal flame.
# ---------------------------------------------------------------------------
def make_def_brz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]

    # Stepped white-marble square pedestal base (y=38..44, x=7..24)
    c.chamfer_rect(7, 39, 24, 44, 1, wh[3])
    c.rect(8, 39, 23, 41, wh[5])
    c.hline(9, 22, 39, wh[6])

    # Fluted marble column shaft (x=11..20, y=23..39)
    c.rect(11, 23, 20, 39, wh[4])
    c.vline(12, 24, 38, wh[6])
    c.vline(15, 24, 38, cw[2])
    c.vline(18, 24, 38, wh[5])
    c.hline(10, 21, 24, yl[4])
    c.hline(10, 21, 38, cw[3])

    # Gilded brass clawed fire-bowl basin atop column (3/4 open bowl y=15..23, x=6..25)
    c.chamfer_rect(6, 16, 25, 22, 3, ch[4])
    c.chamfer_rect(7, 16, 24, 19, 2, ch[6])
    c.hline(8, 23, 16, yl[5])
    # Glowing coal bed inside rim
    c.hline(9, 22, 17, og[4])

    # Blazing luminous cyan-and-gold signal flame rising high above bowl (y=3..17, x=9..22)
    # Outer cyan-teal mystical signal aura
    c.poly([(9, 16), (11, 8), (15, 3), (19, 7), (22, 16)], tl[3])
    c.poly([(10, 16), (12, 9), (15, 4), (18, 8), (21, 16)], tl[4])
    c.poly([(11, 16), (13, 10), (15, 6), (18, 10), (20, 16)], tl[5])
    # Inner golden-white core flame
    c.poly([(13, 16), (14, 11), (16, 8), (18, 16)], yl[5])

    c.outline_silhouette(ink[0], 4, 1, 27, 45)
    # Crisp glowing flame heart & floating sparks AFTER outline
    c.vline(15, 10, 15, wh[6])
    c.px(15, 6, tl[5])
    c.px(12, 5, tl[5])
    c.px(19, 6, yl[5])
    c.shadow_under(7, 24, 45, 46, ink[2])
    return c


# ---------------------------------------------------------------------------
# 9. si-w01-def-rck (3x2 = 48x32, Class B)
# Marble-and-brass weapon rack holding gilded winged halberds and azure kite shields.
# ---------------------------------------------------------------------------
def make_def_rck() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    nv = R["navy"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["steel"]
    fw = R["floorwood"]

    # Carved white-marble & cedar base stand (3/4 platform y=23..28, x=5..42)
    c.chamfer_rect(5, 23, 42, 28, 1, wh[3])
    c.rect(6, 23, 41, 25, wh[5])
    c.hline(7, 40, 23, wh[6])

    # Vertical marble end-posts & brass weapon rails (x=7..9 and x=38..40, y=9..24)
    for px0 in (7, 38):
        c.rect(px0, 9, px0 + 2, 24, wh[4])
        c.vline(px0, 9, 24, wh[6])
        c.rect(px0, 7, px0 + 2, 8, yl[5])
    c.hline(9, 38, 12, ch[5])
    c.hline(9, 38, 20, ch[5])

    # Four upright gilded winged sky-halberds standing in rack (x=12, 19, 28, 35; y=3..24)
    for hx in (12, 19, 28, 35):
        c.vline(hx, 6, 24, fw[3])
        # Gleaming steel & gold winged halberd head (y=3..9)
        c.vline(hx, 3, 7, st[6])
        c.poly([(hx, 5), (hx + 3, 4), (hx + 2, 8), (hx, 7)], yl[5])
        c.px(hx - 1, 6, st[5])

    # Twin azure-and-gold winged kite shields leaning in front of rack (x=14..21 and x=26..33, y=13..24)
    for sx0 in (14, 26):
        c.poly(
            [(sx0, 13), (sx0 + 7, 13), (sx0 + 7, 19), (sx0 + 3, 24), (sx0, 19)],
            yl[5],
        )
        c.poly(
            [(sx0 + 1, 14), (sx0 + 6, 14), (sx0 + 6, 19), (sx0 + 3, 23), (sx0 + 1, 19)],
            bl[3],
        )
        # Winged gold boss inside shield
        c.hline(sx0 + 2, sx0 + 5, 17, wh[6])
        c.rect(sx0 + 3, 16, sx0 + 4, 19, og[5])

    c.outline_silhouette(ink[0], 3, 1, 44, 29)
    c.shadow_under(6, 41, 29, 30, ink[2])
    return c


# ---------------------------------------------------------------------------
# 10. si-w01-def-hrn (2x3 = 32x48, Class A)
# Twin flared brass klaxon alarm horns mounted on a cranked marble turret post.
# ---------------------------------------------------------------------------
def make_def_hrn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]

    # Octagonal white-marble turret post base (y=38..44, x=8..23)
    c.chamfer_rect(8, 39, 23, 44, 2, wh[3])
    c.rect(9, 39, 22, 41, wh[5])
    c.hline(10, 21, 39, wh[6])

    # Fluted marble pillar with side hand-crank gearbox (x=12..19, y=18..39)
    c.rect(12, 18, 19, 39, wh[4])
    c.vline(13, 18, 39, wh[6])
    c.vline(18, 18, 39, cw[2])
    # Brass acoustic siren compressor box & red/gold hand crank at mid-height (y=25..31)
    c.rect(11, 25, 20, 31, ch[4])
    c.hline(11, 20, 25, yl[5])
    c.rect(14, 27, 17, 29, tl[4])  # cyan pressure indicator
    # Hand crank lever on right (x=21..25, y=27..32)
    c.hline(21, 24, 28, ch[5])
    c.vline(24, 28, 32, yl[5])
    c.px(25, 32, og[4])

    # Brass manifold Y-mount atop post (x=12..19, y=13..18)
    c.rect(13, 13, 18, 18, ch[5])
    c.hline(13, 18, 13, yl[5])

    # Twin flared brass klaxon alarm horns (upper horn flaring right x=14..27, y=4..11; lower horn flaring left x=4..17, y=10..17)
    # Upper horn pointing right
    c.poly([(14, 8), (26, 4), (26, 12), (14, 10)], ch[5])
    c.line(14, 8, 25, 4, yl[5])
    c.ellipse(26.0, 8.0, 1.8, 4.0, og[5])
    c.vline(26, 6, 10, ch[2])  # dark horn throat

    # Lower horn pointing left
    c.poly([(17, 13), (5, 9), (5, 17), (17, 15)], ch[5])
    c.line(17, 13, 6, 9, yl[5])
    c.ellipse(5.0, 13.0, 1.8, 4.0, og[5])
    c.vline(5, 11, 15, ch[2])

    c.outline_silhouette(ink[0], 2, 2, 29, 45)
    c.px(15, 28, tl[5])
    c.shadow_under(8, 23, 45, 46, ink[2])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w01-def-can", 3, 3, "A", make_def_can),
    ("si-w01-def-bal", 3, 2, "B", make_def_bal),
    ("si-w01-def-bar", 4, 2, "B", make_def_bar),
    ("si-w01-def-amm", 2, 2, "B", make_def_amm),
    ("si-w01-def-shd", 2, 3, "A", make_def_shd),
    ("si-w01-def-bnr", 2, 4, "A", make_def_bnr),
    ("si-w01-def-box", 2, 3, "A", make_def_box),
    ("si-w01-def-brz", 2, 3, "A", make_def_brz),
    ("si-w01-def-rck", 3, 2, "B", make_def_rck),
    ("si-w01-def-hrn", 2, 3, "A", make_def_hrn),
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
    cell_w, cell_h = 340, 410
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 26, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI01 Airship Dock Skyport - Batch si01_b09 Sky-Guard Cannons & Citadel Defenses (4x QA | sky-island.json)",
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
        stage_zone_h = 296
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
        iy = y0 + cell_h - sh - 12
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

    verify_against_catalog("si01_b09", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
