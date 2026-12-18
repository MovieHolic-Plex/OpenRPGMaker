#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM02 batch gm02_b02.

Slug: gm02_crypt_cathedral_cemetery / Batch: gm02_b02
Title: 대성당 장의자·설교단·성수반·대형 촛대·성유물함 (10)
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


def draw_candle_flame(c: Canvas, x: int, y_tip: int, small: bool = False) -> None:
    org = R["orange"]
    wh = R["white"]
    if small:
        c.px(x, y_tip, org[4])
        c.px(x, y_tip + 1, wh[6])
    else:
        c.px(x, y_tip, org[4])
        c.px(x, y_tip + 1, org[5])
        c.px(x, y_tip + 2, wh[6])
        c.px(x - 1, y_tip + 1, org[3])


# ---------------------------------------------------------------------------
# 1. gm-w02-pew-lng (4x2 = 64x32, Class B)
# Long carved dark-oak gothic church pew with trefoil bench ends and crimson kneeler.
# ---------------------------------------------------------------------------
def make_pew_lng() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]
    ink = R["kuro"][0]

    # Carved dark-oak backrest (3/4 top rail y=4..6 + gothic panelled back y=7..14)
    c.rect(7, 4, 56, 6, fw[3])
    c.hline(7, 56, 4, fw[4])
    c.rect(7, 7, 56, 14, dw[2])
    # Recessed gothic trefoil panels across backrest
    for px0 in range(9, 53, 8):
        c.rect(px0, 8, px0 + 5, 13, dw[1])
        c.hline(px0 + 1, px0 + 4, 8, wd[3])
        c.px(px0 + 2, 9, wd[4])
        c.px(px0 + 3, 9, wd[4])

    # 3/4 Plush crimson velvet seat cushion top plane (y=14..19) + oak front apron (y=20..22)
    c.rect(7, 14, 56, 19, rd[2])
    c.rect(8, 15, 55, 18, rd[3])
    c.hline(8, 55, 15, rd[4])
    # Button tufting dots on seat
    for tx in range(12, 53, 8):
        c.px(tx, 17, mp[1])
        c.px(tx - 1, 16, rd[5])
    # Front oak seat rail & central support leg
    c.rect(7, 20, 56, 22, dw[3])
    c.hline(7, 56, 20, wd[4])
    c.rect(30, 22, 33, 27, dw[1])

    # Padded crimson velvet kneeler bench running along front floor (y=24..28)
    c.rect(8, 24, 55, 26, mp[3])
    c.hline(8, 55, 24, rd[4])
    c.hline(8, 55, 27, dw[2])
    for kx in (10, 31, 53):
        c.rect(kx, 27, kx + 1, 28, dw[1])

    # Left & Right sculpted trefoil poppyhead bench ends (3/4 side thickness!)
    for ex0, hi in ((3, True), (56, False)):
        # Trefoil poppyhead finial crown (y=2..6)
        c.rect(ex0 + 1, 3, ex0 + 3, 6, fw[4] if hi else wd[3])
        c.hline(ex0, ex0 + 4, 4, fw[4] if hi else wd[4])
        c.px(ex0 + 2, 2, ch[6])
        # Bench cheek side slab (y=6..28)
        c.rect(ex0, 6, ex0 + 4, 28, wd[3] if hi else dw[2])
        c.vline(ex0, 6, 28, fw[4] if hi else wd[3])
        c.vline(ex0 + 4, 6, 28, dw[1])
        # Recessed gothic arch carving on bench end
        c.rect(ex0 + 1, 11, ex0 + 3, 24, dw[1])
        c.px(ex0 + 2, 10, wd[4])
        # Stepped wooden sleigh foot
        c.hline(ex0 - 1, ex0 + 5, 27, wd[3])
        c.hline(ex0 - 1, ex0 + 5, 28, dw[1])

    c.outline_silhouette(ink)
    c.shadow_under(3, 60, 29, 30, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 2. gm-w02-pew-plp (3x4 = 48x64, Class A)
# Elevated hexagonal carved gothic pulpit crowned with brass reading desk and candles.
# ---------------------------------------------------------------------------
def make_pew_plp() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    st = R["stone"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]
    wh = R["white"]
    kr = R["kuro"]
    ink = kr[0]

    # Carved limestone wineglass pedestal stem & octagonal plinth (cx=29, y=42..59)
    c.chamfer_rect(19, 54, 39, 59, 2, st[2])
    c.hline(21, 37, 54, st[5])
    c.rect(24, 44, 34, 54, st[3])
    c.vline(24, 44, 54, st[5])
    c.vline(28, 44, 54, st[4])
    c.vline(34, 44, 54, st[1])
    # Flared stone corbel ribs under hexagonal pulpit floor
    c.poly([(16, 40), (42, 40), (35, 45), (23, 45)], st[3])
    c.hline(16, 42, 40, st[5])

    # Ascending oak pulpit stairs & wrought-iron balustrade on left (x=4..18, y=24..58)
    for step_i in range(5):
        sx0 = 4 + step_i * 3
        sy0 = 54 - step_i * 4
        c.rect(sx0, sy0, sx0 + 5, sy0 + 2, fw[3])  # 3/4 step tread top
        c.hline(sx0, sx0 + 5, sy0, fw[4])
        c.rect(sx0, sy0 + 2, sx0 + 5, 58, dw[2])   # Step riser/carriage
    # Slanted wrought-iron handrail & balusters along stairs
    c.line(5, 42, 17, 24, sl_col := R["steel"][5])
    c.line(5, 43, 17, 25, kr[2])
    for bx, by in ((6, 42), (9, 38), (12, 33), (15, 29)):
        c.vline(bx, by, by + 11, kr[2])

    # Elevated Hexagonal Carved Oak Gothic Pulpit Drum (x=16..42, y=15..40)
    # 3/4 Hexagonal open top interior & rim (y=13..20)
    c.chamfer_rect(16, 13, 42, 20, 4, fw[4])
    c.chamfer_rect(18, 15, 40, 18, 3, dw[0])  # Deep interior well behind preacher
    # Three visible front facets of hexagonal drum: Left (16..22), Center (23..35), Right (36..42)
    c.rect(16, 18, 22, 39, wd[3])
    c.rect(23, 20, 35, 40, dw[3])
    c.rect(36, 18, 42, 39, dw[1])
    # Gothic pointed arch carvings on each facet
    for fx0, fx1 in ((17, 21), (25, 33), (37, 41)):
        c.rect(fx0, 23, fx1, 36, dw[0])
        c.hline(fx0 + 1, fx1 - 1, 22, wd[4])
        c.vline((fx0 + fx1) // 2, 23, 36, wd[3])

    # Crimson velvet pulpit fall hanging over front rail + gold cross
    c.rect(25, 19, 33, 29, mp[2])
    c.frame(25, 19, 33, 29, ch[6])
    c.vline(29, 21, 27, ch[7])
    c.hline(27, 31, 23, ch[7])

    # Slanted Brass Reading Desk & Open Bible crowning front rim (x=24..34, y=11..18)
    c.rect(24, 12, 34, 17, ch[5])
    c.hline(24, 34, 12, ch[7])
    c.rect(25, 13, 33, 16, wh[5])
    c.vline(29, 13, 16, st[2])
    c.px(27, 17, rd[4])  # Ribbon bookmark

    # Twin brass candle sconces flanking reading desk (x=19 and x=39)
    for cx_pos in (19, 39):
        c.vline(cx_pos, 13, 16, ch[6])
        c.hline(cx_pos - 1, cx_pos + 1, 13, ch[5])
        c.vline(cx_pos, 9, 12, wh[5])

    c.outline_silhouette(ink)
    c.shadow_under(4, 41, 60, 61, R["ink"][1])

    # Candle flames AFTER outlining
    for cx_pos in (19, 39):
        draw_candle_flame(c, cx_pos, 6, small=False)
    return c


# ---------------------------------------------------------------------------
# 3. gm-w02-pew-fnt (2x2 = 32x32, Class B)
# Pedestal carved limestone holy-water stoup flanked by tiny sculpted angel wings.
# ---------------------------------------------------------------------------
def make_pew_fnt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    cw = R["coolwhite"]
    gl = R["glass"]
    wh = R["white"]
    ink = R["kuro"][0]

    # Stepped square limestone base (y=24..28)
    c.rect(8, 25, 23, 28, st[2])
    c.hline(9, 22, 24, st[5])

    # Fluted pedestal pillar (y=16..24)
    c.rect(12, 16, 19, 24, st[3])
    c.vline(12, 16, 24, st[5])
    c.vline(15, 16, 24, st[4])
    c.vline(19, 16, 24, st[1])

    # Sculpted stone Angel Wings flanking the stoup bowl (left x=4..10, right x=21..27, y=5..17)
    # Left lit wing
    c.poly([(10, 11), (5, 5), (4, 10), (7, 16), (11, 16)], st[5])
    c.px(5, 5, wh[5])
    c.line(5, 8, 9, 12, st[3])
    c.line(6, 11, 10, 14, st[3])
    # Right shaded wing
    c.poly([(21, 11), (26, 5), (27, 10), (24, 16), (20, 16)], st[3])
    c.px(26, 5, st[5])
    c.line(26, 8, 22, 12, st[1])
    c.line(25, 11, 21, 14, st[1])

    # Scalloped stone basin front bowl (y=11..17) & 3/4 oval rim top plane (y=6..13)
    c.chamfer_rect(9, 10, 22, 17, 3, st[3])
    c.hline(11, 20, 17, st[1])
    c.ellipse(15.5, 9.5, 7.0, 4.0, st[5])
    c.hline(11, 20, 6, cw[5])

    # Shimmering silver-cyan holy water inside stoup
    c.ellipse(15.5, 9.5, 5.2, 2.5, gl[4])
    c.hline(12, 19, 9, gl[6])
    c.hline(14, 17, 10, wh[6])

    c.outline_silhouette(ink)
    c.shadow_under(8, 23, 29, 30, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 4. gm-w02-pew-vot (3x2 = 48x32, Class B)
# Tiered black wrought-iron votive candle rack aglow with dozens of warm flickering tapers.
# ---------------------------------------------------------------------------
def make_pew_vot() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kr = R["kuro"]
    sl = R["steel"]
    rd = R["red"]
    wh = R["white"]
    ch = R["cha"]
    ink = kr[0]

    # Wrought-iron scrolled floor legs & lower offering box (y=19..28)
    for lx in (6, 23, 41):
        c.vline(lx, 18, 28, kr[2])
        c.px(lx - 1, 28, sl[4])
        c.px(lx + 1, 28, kr[3])
    c.hline(6, 41, 24, kr[2])
    # Small iron coin offering box hanging under center of stand
    c.rect(20, 21, 27, 26, kr[3])
    c.frame(20, 21, 27, 26, sl[4])
    c.px(23, 23, ch[6])  # Brass padlock

    # Side scrolled iron uprights supporting 3 stepped 3/4 candle tiers
    c.line(5, 18, 9, 8, sl[4])
    c.line(42, 18, 38, 8, kr[2])

    # Three stepped horizontal iron trays receding upward (tier 1 back y=9, tier 2 mid y=14, tier 3 front y=19)
    tiers = [
        (9, 38, 10, range(11, 38, 4)),
        (7, 40, 14, range(9, 40, 4)),
        (5, 42, 18, range(7, 42, 4)),
    ]
    flame_coords: list[tuple[int, int]] = []
    for x0, x1, ty, xs in tiers:
        c.rect(x0, ty, x1, ty + 2, kr[2])
        c.hline(x0, x1, ty, sl[4])
        for vx in xs:
            # Ruby glass votive cup + tiny white wax taper
            c.rect(vx - 1, ty - 2, vx + 1, ty, rd[2])
            c.px(vx - 1, ty - 2, rd[4])
            c.px(vx, ty - 3, wh[5])
            flame_coords.append((vx, ty - 5))

    c.outline_silhouette(ink)
    c.shadow_under(6, 41, 29, 30, R["ink"][1])

    # Dozens of warm flickering golden flames drawn AFTER outlining!
    for idx, (fx, fy) in enumerate(flame_coords):
        draw_candle_flame(c, fx, fy + (idx % 2), small=True)
    return c


# ---------------------------------------------------------------------------
# 5. gm-w02-pew-lct (2x3 = 32x48, Class A)
# Polished brass eagle lectern cradling a heavy gilded leather cathedral Bible.
# ---------------------------------------------------------------------------
def make_pew_lct() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ch = R["cha"]
    org = R["orange"]
    rd = R["red"]
    mp = R["maple"]
    wh = R["white"]
    cw = R["cream"]
    ink = R["kuro"][0]

    # Stepped tri-claw gilded brass pedestal base (y=38..44)
    c.rect(8, 41, 23, 43, ch[4])
    c.hline(9, 22, 40, ch[6])
    for lx in (7, 15, 24):
        c.rect(lx, 42, lx + 1, 44, ch[6])
        c.px(lx, 42, ch[7])

    # Polished brass cylindrical column with central spherical knop (y=22..40)
    c.rect(14, 22, 17, 40, ch[5])
    c.vline(14, 22, 40, ch[7])
    c.vline(17, 22, 40, ch[3])
    # Spherical brass orb/knop mid-shaft
    c.ellipse(15.5, 30.5, 3.5, 2.5, ch[5])
    c.px(14, 29, wh[6])
    c.px(15, 29, ch[7])
    c.hline(12, 19, 23, ch[6])

    # Majestic Sculpted Brass Eagle with Outstretched Wings (x=4..27, y=12..23)
    # Eagle body & tail feathers
    c.rect(13, 15, 18, 22, ch[5])
    c.vline(14, 16, 21, ch[7])
    # Eagle head turned slightly left with proud hooked beak
    c.rect(13, 12, 16, 15, ch[6])
    c.px(14, 12, wh[6])
    c.px(12, 13, org[5])  # Hooked golden beak
    c.px(14, 13, ch[1])   # Eye
    # Outstretched Left Wing (lit top-left!) & Right Wing
    c.poly([(13, 16), (4, 11), (5, 16), (9, 20), (13, 20)], ch[6])
    c.line(12, 15, 4, 11, ch[7])
    c.line(6, 15, 12, 18, ch[4])
    c.poly([(18, 16), (27, 11), (26, 16), (22, 20), (18, 20)], ch[5])
    c.line(19, 15, 27, 11, ch[6])
    c.line(25, 15, 19, 18, ch[3])

    # Heavy Gilded Crimson-Leather Cathedral Bible tilted in 3/4 on book-rest (x=7..24, y=5..13)
    c.rect(7, 5, 24, 12, mp[2])
    c.hline(7, 24, 5, ch[7])
    # Open ivory parchment pages with illuminated rubrication
    c.rect(8, 6, 15, 11, cw[5])
    c.rect(16, 6, 23, 11, cw[4])
    c.vline(15, 6, 11, cw[2])
    c.rect(9, 7, 10, 8, rd[3])   # Illuminated initial
    for py in (7, 9, 10):
        c.hline(11, 14, py, cw[2])
        c.hline(17, 21, py, cw[2])
    # Dangling crimson silk bookmark ribbon with gold cross fringe
    c.vline(18, 11, 19, rd[3])
    c.px(18, 20, ch[7])

    c.outline_silhouette(ink)
    c.shadow_under(7, 24, 45, 46, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w02-pew-col (2x5 = 32x80, Class A)
# Tall clustered gothic grey-stone nave pillar with ribbed capital and iron sconce.
# ---------------------------------------------------------------------------
def make_pew_col() -> Canvas:
    c = Canvas(2, 5)  # 32x80
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    sl = R["steel"]
    wh = R["white"]
    ink = kr[0]

    # Octagonal moulded stone plinth base (3/4 stepped chamfers y=65..76)
    c.chamfer_rect(5, 70, 26, 76, 2, st[2])
    c.hline(7, 24, 70, st[4])
    c.chamfer_rect(7, 65, 24, 70, 2, st[3])
    c.hline(9, 22, 65, st[5])

    # Clustered Gothic Stone Shafts (4 visible vertical bundled colonnettes, y=13..65)
    c.rect(8, 13, 23, 65, st[2])
    # Leftmost shaft (brightest top-left light)
    c.vline(8, 13, 65, st[4])
    c.vline(9, 13, 65, st[5])
    c.vline(10, 13, 65, st[3])
    c.vline(11, 13, 65, fl[1])  # Deep crease between shafts
    # Prominent front-center shaft
    c.vline(12, 13, 65, st[4])
    c.vline(13, 13, 65, st[6])
    c.vline(14, 13, 65, st[5])
    c.vline(15, 13, 65, st[4])
    c.vline(16, 13, 65, st[3])
    c.vline(17, 13, 65, st[2])
    c.vline(18, 13, 65, fl[1])  # Deep crease
    # Right receding shaft
    c.vline(19, 13, 65, st[3])
    c.vline(20, 13, 65, st[2])
    c.vline(21, 13, 65, st[1])
    c.vline(22, 13, 65, st[0])
    c.vline(23, 13, 65, fl[0])

    # Horizontal stone shaft-ring band mid-height & subtle ashlar courses
    c.rect(7, 40, 24, 42, st[4])
    c.hline(7, 24, 40, st[6])
    c.hline(7, 24, 42, st[1])
    for ay in (22, 31, 51, 59):
        c.hline(9, 22, ay, st[1])

    # Ribbed foliate Gothic Capital & 3/4 Square Abacus Top Slab (y=3..13)
    c.poly([(5, 8), (26, 8), (23, 13), (8, 13)], st[3])
    for rx in (8, 12, 15, 19, 22):
        c.vline(rx, 8, 12, st[5] if rx < 17 else st[2])
    # 3/4 Top abacus slab (y=3..8)
    c.rect(4, 3, 27, 7, st[5])
    c.hline(4, 27, 3, st[6])
    c.hline(4, 27, 7, st[3])
    c.hline(4, 27, 8, st[1])

    # Black wrought-iron wall sconce & thick wax torch mounted on right-front (x=20..27, y=31..43)
    c.hline(19, 25, 39, kr[2])
    c.line(20, 43, 25, 39, kr[2])
    c.hline(23, 27, 36, sl[4])
    c.vline(25, 37, 41, kr[2])
    c.vline(25, 32, 35, wh[5])  # Thick candle/torch

    c.outline_silhouette(ink)
    c.shadow_under(6, 25, 77, 78, R["ink"][1])

    # Warm flickering sconce flame drawn AFTER outlining!
    draw_candle_flame(c, 25, 29, small=False)
    return c


# ---------------------------------------------------------------------------
# 7. gm-w02-pew-off (2x2 = 32x32, Class B)
# Slotted heavy oak-and-iron cathedral alms chest padlocked onto a stone plinth.
# ---------------------------------------------------------------------------
def make_pew_off() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    kr = R["kuro"]
    sl = R["steel"]
    ch = R["cha"]
    ink = kr[0]

    # Heavy carved grey-stone plinth bolted to floor (y=21..28)
    c.rect(5, 23, 26, 28, st[2])
    c.rect(6, 21, 25, 23, st[4])
    c.hline(6, 25, 21, st[5])
    # Iron anchor brackets bolting chest to stone
    for bx in (9, 22):
        c.rect(bx, 20, bx + 1, 24, kr[2])
        c.px(bx, 23, sl[5])

    # Heavy oak alms chest front elevation (x=7..24, y=11..21)
    c.rect(7, 11, 24, 21, dw[3])
    c.vline(7, 11, 21, wd[4])
    c.vline(24, 11, 21, dw[1])

    # 3/4 Sloped/flat heavy oak lid top plane (x=6..25, y=4..11)
    c.rect(6, 4, 25, 10, wd[4])
    c.hline(6, 25, 4, fw[4])
    c.hline(6, 25, 10, dw[2])
    c.hline(6, 25, 11, dw[0])

    # Wrought-iron straps binding lid & front face + silver rivets
    for sx in (8, 12, 19, 23):
        c.vline(sx, 4, 21, kr[2])
        c.px(sx, 5, sl[5])
        c.px(sx, 14, sl[5])
        c.px(sx, 19, sl[4])
    c.hline(7, 24, 12, kr[2])

    # Brass-rimmed coin offering slot in center of 3/4 top lid!
    c.rect(13, 6, 18, 8, ch[6])
    c.hline(14, 17, 7, ink)  # Dark coin slot opening

    # Heavy iron hasp & brass padlock on front center (x=14..17, y=11..19)
    c.rect(15, 10, 16, 15, sl[4])
    c.rect(14, 15, 17, 19, ch[5])
    c.hline(14, 17, 15, ch[7])
    c.px(15, 17, dw[0])  # Keyhole

    c.outline_silhouette(ink)
    c.shadow_under(6, 25, 29, 30, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 8. gm-w02-pew-bel (3x2 = 48x32, Class B)
# Linen-draped credence table holding silver chalice, paten, cruets, and handbell.
# ---------------------------------------------------------------------------
def make_pew_bel() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cw = R["coolwhite"]
    wh = R["white"]
    sl = R["steel"]
    ch = R["cha"]
    rd = R["red"]
    gl = R["glass"]
    ink = R["kuro"][0]

    # Carved dark-oak credence table legs & lower stretcher shelf (y=15..28)
    for lx in (7, 12, 35, 40):
        back = lx in (12, 35)
        c.rect(lx, 16, lx + 1, 26 if back else 28, dw[1] if back else dw[3])
        if not back:
            c.vline(lx, 17, 28, wd[4])
    # 3/4 lower oak stretcher shelf (y=22..25)
    c.rect(9, 22, 39, 24, wd[3])
    c.hline(9, 39, 22, fw[3])
    c.hline(7, 41, 16, dw[2])

    # 3/4 Tabletop draped in crisp white liturgical linen fair-cloth (x=5..42, y=8..19)
    c.rect(5, 8, 42, 14, cw[4])
    c.rect(6, 9, 41, 13, cw[5])
    c.hline(5, 42, 8, wh[6])
    # Front linen overhang cloth with gold-embroidered lace border & tiny crimson cross
    c.rect(5, 14, 42, 18, cw[3])
    c.hline(5, 42, 18, ch[6])
    for fx in range(6, 42, 3):
        c.px(fx, 19, cw[4])
    c.vline(23, 15, 17, rd[3])
    c.hline(22, 24, 16, rd[3])

    # Sacred Vessels arranged across tabletop:
    # 1) Silver Chalice & Gilded Paten (x=10..18)
    c.hline(11, 13, 12, sl[4])
    c.px(12, 10, sl[5])
    c.px(12, 11, sl[4])
    c.rect(11, 7, 13, 9, wh[6])
    c.vline(13, 7, 9, sl[4])
    # Round gold paten plate beside chalice
    c.rect(15, 11, 18, 12, ch[7])
    c.px(18, 12, ch[5])

    # 2) Twin Glass Cruets on silver tray (Ruby sacrificial wine + Clear water, x=22..29)
    c.hline(21, 30, 12, sl[5])
    # Wine cruet
    c.rect(23, 9, 24, 11, rd[3])
    c.px(23, 8, wh[6])
    # Water cruet
    c.rect(27, 9, 28, 11, gl[5])
    c.px(27, 8, wh[6])

    # 3) Gilded Brass Sanctus Handbell (x=34..37, y=7..12)
    c.vline(35, 6, 8, dw[2])  # Wooden handle
    c.px(35, 6, ch[7])
    c.poly([(33, 12), (35.5, 8), (38, 12)], ch[6])
    c.px(35, 9, ch[7])
    c.px(34, 11, wh[6])

    c.outline_silhouette(ink)
    c.shadow_under(6, 41, 29, 30, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 9. gm-w02-pew-cnd (2x3 = 32x48, Class A)
# Grand seven-branched gilded sanctuary candelabrum burning brightly.
# ---------------------------------------------------------------------------
def make_pew_cnd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ch = R["cha"]
    wh = R["white"]
    cw = R["coolwhite"]
    ink = R["kuro"][0]

    # Heavy tri-footed gilded brass base (y=38..44)
    c.poly([(9, 43), (15.5, 38), (22, 43)], ch[5])
    c.hline(8, 23, 43, ch[6])
    c.px(8, 44, ch[7])
    c.px(15, 44, ch[7])
    c.px(23, 44, ch[4])

    # Central knotted gilded stem (x=15..16, y=13..38)
    c.vline(15, 13, 38, ch[7])
    c.vline(16, 13, 38, ch[5])
    for ky in (22, 29, 35):
        c.hline(14, 17, ky, ch[6])
        c.px(14, 35 if ky == 35 else ky, wh[6])

    # Three concentric U-shaped gilded arms curving up to 7 candle cups
    # Outer pair: x=4 and x=27 (bottom of U at y=27)
    c.hline(5, 26, 27, ch[5])
    c.hline(6, 25, 26, ch[6])
    c.vline(4, 15, 26, ch[7])
    c.vline(27, 15, 26, ch[5])
    # Middle pair: x=8 and x=23 (bottom of U at y=23)
    c.hline(9, 22, 23, ch[5])
    c.vline(8, 14, 22, ch[7])
    c.vline(23, 14, 22, ch[5])
    # Inner pair: x=12 and x=19 (bottom of U at y=19)
    c.hline(12, 19, 19, ch[6])
    c.vline(12, 13, 18, ch[7])
    c.vline(19, 13, 18, ch[5])

    # Seven brass drip-pans & white wax tapers in gentle gothic crown arc
    branch_specs = [
        (4, 15),
        (8, 14),
        (12, 13),
        (15, 12),
        (19, 13),
        (23, 14),
        (27, 15),
    ]
    for bx, cup_y in branch_specs:
        c.hline(bx - 1, bx + 1, cup_y, ch[6])
        c.vline(bx, cup_y - 4, cup_y - 1, cw[5])
        c.px(bx, cup_y - 4, wh[6])

    c.outline_silhouette(ink)
    c.shadow_under(8, 23, 45, 46, R["ink"][1])

    # Seven bright golden flames drawn AFTER outlining!
    for bx, cup_y in branch_specs:
        draw_candle_flame(c, bx, cup_y - 7, small=False)
    return c


# ---------------------------------------------------------------------------
# 10. gm-w02-pew-rug (3x4 = 48x64, Class B, decal=True)
# Flat deep-crimson woven cathedral aisle runner edged with pale silver trim.
# ---------------------------------------------------------------------------
def make_pew_rug() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    mp = R["maple"]
    rd = R["red"]
    ak = R["aka"]
    sl = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]

    # Flat woven floor runner decal (x=6..41, y=2..61) — NO 3D extrusion, NO drop shadow!
    # Outer dark burgundy selvedge edge (no outline_silhouette bulge needed; crisp woven carpet border)
    c.rect(6, 4, 41, 59, mp[0])
    # Pale antique-silver outer border band
    c.rect(7, 5, 40, 58, sl[5])
    c.rect(8, 6, 39, 57, cw[4])
    # Inner dark crimson border guard
    c.rect(9, 7, 38, 56, mp[1])
    # Main deep-crimson woven wool field
    c.rect(11, 9, 36, 54, mp[2])

    # Subtle flat woven textile warp/weft dither along crimson field
    for y in range(9, 55):
        for x in range(11, 37):
            if (x + y * 2) % 7 == 0:
                c.px(x, y, rd[2])
            elif (x * 3 + y) % 11 == 0:
                c.px(x, y, mp[1])

    # Repeating silver fretwork border ticks along left & right runner margins
    for y in range(8, 56, 3):
        c.px(8, y, wh[5])
        c.px(10, y, sl[4])
        c.px(37, y, sl[4])
        c.px(39, y, cw[3])

    # Three woven silver-and-rose Gothic Quatrefoil Cross medallions down center aisle
    for cy_pos in (17, 31, 46):
        c.chamfer_rect(19, cy_pos - 4, 28, cy_pos + 4, 3, mp[1])
        c.hline(17, 30, cy_pos, cw[4])
        c.vline(23, cy_pos - 5, cy_pos + 5, cw[4])
        c.vline(24, cy_pos - 5, cy_pos + 5, sl[5])
        c.frame(21, cy_pos - 2, 26, cy_pos + 2, ak[5])
        c.rect(23, cy_pos, 24, cy_pos, wh[6])

    # Flat silver-white fringe tassels along top (y=1..3) and bottom (y=60..62) edges
    for fx in range(7, 41, 2):
        c.vline(fx, 1, 3, cw[4] if fx % 4 == 1 else sl[4])
        c.vline(fx, 60, 62, cw[4] if fx % 4 == 1 else sl[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w02-pew-lng", 4, 2, "B", make_pew_lng),
    ("gm-w02-pew-plp", 3, 4, "A", make_pew_plp),
    ("gm-w02-pew-fnt", 2, 2, "B", make_pew_fnt),
    ("gm-w02-pew-vot", 3, 2, "B", make_pew_vot),
    ("gm-w02-pew-lct", 2, 3, "A", make_pew_lct),
    ("gm-w02-pew-col", 2, 5, "A", make_pew_col),
    ("gm-w02-pew-off", 2, 2, "B", make_pew_off),
    ("gm-w02-pew-bel", 3, 2, "B", make_pew_bel),
    ("gm-w02-pew-cnd", 2, 3, "A", make_pew_cnd),
    ("gm-w02-pew-rug", 3, 4, "B (decal)", make_pew_rug),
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
    cell_w, cell_h = 368, 444
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 20, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM02 Gothic Manor - Batch gm02_b02 Cathedral Pews, Pulpit, Lectern & Candelabrum (4x QA | gothic-manor.json)",
        fill=(226, 232, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 32, 45, 255),
            outline=(68, 78, 98, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 74, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 116, 138, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 44, 58, 255), outline=(110, 122, 144, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(234, 240, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(168, 180, 200, 255))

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

    verify_against_catalog("gm02_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
