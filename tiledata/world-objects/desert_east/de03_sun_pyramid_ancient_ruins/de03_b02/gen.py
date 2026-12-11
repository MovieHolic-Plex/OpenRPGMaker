#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE03 batch de03_b02.

Slug: de03_sun_pyramid_ancient_ruins / Batch: de03_b02
Title: 피라미드 신전 기둥·파피루스 주두·태양 관문·제단 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm top-left light)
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


def draw_sandstone_plinth(c: Canvas, x0: int, y0: int, x1: int, y1: int, top_h: int = 5) -> None:
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    c.rect(x0, y0, x1, y0 + top_h - 1, cr[4])
    c.hline(x0, x1 - 1, y0, cr[5])
    c.vline(x0, y0, y0 + top_h - 1, cr[5])
    c.hline(x0, x1, y0 + top_h - 1, cr[6])
    fy0 = y0 + top_h
    if fy0 <= y1:
        c.hline(x0, x1, fy0, cd[2])
    if fy0 + 1 <= y1:
        for y in range(fy0 + 1, y1 + 1):
            for x in range(x0, x1 + 1):
                if x <= x0 + 1:
                    col = cr[4]
                elif x >= x1 - 1:
                    col = cd[2]
                else:
                    col = cr[3] if y < y1 - 1 else cd[3]
                c.px(x, y, col)
        c.hline(x0, x1, y1, ch[2])


# ---------------------------------------------------------------------------
# 1. de-w03-tmp-col (2x5 = 32x80, Class A)
# Thick carved sandstone temple column painted with faded teal, red, and gold lotus capital.
# ---------------------------------------------------------------------------
def make_tmp_col() -> Canvas:
    c = Canvas(2, 5)  # 32x80
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    tl = R["teal"]
    rd = R["red"]
    bl = R["blue"]
    ink = R["ink"]

    # Square sandstone base plinth (x=4..27, y=67..76, 4px top plane)
    draw_sandstone_plinth(c, 4, 67, 27, 76, top_h=4)
    # Rounded 3/4 torus stone cushion base (cx=15.5, cy=66.5)
    c.ellipse(15.5, 67.5, 9.8, 3.6, cd[3])
    c.ellipse(15.5, 66.2, 9.5, 3.4, cr[4])
    c.ellipse(14.8, 65.5, 7.2, 2.2, cr[5])

    #Thick cylindrical sandstone shaft (x=7..24, y=22..66)
    for y in range(22, 67):
        # Slight entasis / papyrus bulb swell near base (y=58..66)
        bulge = 1 if 59 <= y <= 63 else 0
        lx = 8 - bulge
        rx = 23 + bulge
        for x in range(lx, rx + 1):
            nx = (x - 15.5) / ((rx - lx) / 2.0)
            if nx < -0.55:
                col = cr[4]
            elif nx < -0.10:
                col = cr[5]
            elif nx < 0.35:
                col = cr[3]
            elif nx < 0.72:
                col = cd[4]
            else:
                col = cd[2]
            c.px(x, y, col)

    # Basal pointed papyrus/lotus sheath leaves around lower drum (y=56..65)
    for px_leaf, peak_y, leaf_col in ((10, 56, tl[3]), (14, 55, rd[3]), (18, 56, tl[2]), (22, 57, rd[2])):
        c.poly([(px_leaf - 2, 65), (px_leaf, peak_y), (px_leaf + 2, 65)], leaf_col)
        c.vline(px_leaf, peak_y + 1, 64, yl[3])

    # Masonry drum seams & polychrome collar bands along shaft
    for sy in (34, 45, 54):
        c.hline(8, 23, sy, cd[3])
    # Necking rings below lotus capital (y=22..26)
    c.hline(8, 23, 22, yl[4])
    c.hline(8, 23, 23, tl[4])
    c.hline(8, 23, 24, rd[3])
    c.hline(8, 23, 25, yl[3])

    # Flared Open Lotus / Papyrus Bell Capital (y=8..21, flaring from x=8..23 to x=3..28)
    for y in range(9, 22):
        t = (21 - y) / 12.0  # 0 at bottom (y=21), 1 at wide top (y=9)
        hw = int(round(7.5 + (t ** 1.3) * 5.0))
        lx = int(round(15.5 - hw))
        rx = int(round(15.5 + hw))
        for x in range(lx, rx + 1):
            nx = (x - 15.5) / max(hw, 1)
            # Alternating painted lotus petals across bell capital
            petal = int((nx + 1.0) * 3.5)
            if y <= 11:
                col = yl[4] if nx < 0.2 else yl[3]
            elif petal % 3 == 0:
                col = tl[4] if nx < 0.1 else tl[2]
            elif petal % 3 == 1:
                col = rd[4] if nx < 0.0 else rd[2]
            else:
                col = cr[5] if nx < 0.0 else cd[4]
            if abs((nx + 1.0) * 3.5 - round((nx + 1.0) * 3.5)) < 0.14:
                col = yl[4] if nx < 0.2 else yl[2]
            c.px(x, y, col)

    # 3/4 elliptical upper lotus bell rim (cx=15.5, cy=8.8, rx=12.2, ry=3.2)
    c.ellipse(15.5, 9.0, 12.2, 3.2, yl[3])
    c.ellipse(15.5, 8.5, 11.4, 2.7, cr[4])
    c.ellipse(15.2, 8.2, 9.5, 2.0, tl[3])

    # Square stone abacus impost block resting atop lotus capital (x=8..23, y=3..9, 4px 3/4 top!)
    draw_sandstone_plinth(c, 8, 3, 23, 9, top_h=4)

    c.outline_silhouette(ch[1], 1, 1, 30, 77)
    c.shadow_under(5, 28, 77, 78, ink[0])

    # Crisp painted shaft hieroglyphs & gold highlights AFTER outlining
    # Upper cartouche band (y=28..32)
    c.frame(12, 27, 19, 33, yl[3])
    c.rect(15, 28, 16, 29, yl[5])
    c.hline(14, 17, 31, tl[5])
    # Mid shaft glyphs (y=37..43)
    c.vline(15, 37, 42, yl[4])
    c.hline(13, 18, 39, yl[5])
    c.px(13, 37, tl[4])
    c.px(18, 37, rd[4])
    c.px(15, 48, bl[4])
    c.px(16, 48, yl[5])
    c.hline(14, 17, 50, tl[4])
    return c


# ---------------------------------------------------------------------------
# 2. de-w03-tmp-alt (3x2 = 48x32, Class B)
# Stepped sandstone temple sanctuary altar inlaid with lapis blue and glowing gold sun emblem.
# ---------------------------------------------------------------------------
def make_tmp_alt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    rd = R["red"]
    ink = R["ink"]

    # Lower wider stepped dais platform (x=4..43, y=21..28, 3px top step)
    draw_sandstone_plinth(c, 4, 21, 43, 28, top_h=3)

    # Sanctuary altar block (x=7..40, y=6..24) with 7px 3/4 top table plane (y=6..12)
    draw_sandstone_plinth(c, 7, 6, 40, 24, top_h=7)
    # Four carved corner golden altar horns on top slab corners
    for hx0, hx1 in ((7, 10), (37, 40)):
        c.rect(hx0, 4, hx1, 7, yl[4])
        c.hline(hx0, hx1 - 1, 4, yl[5])
        c.rect(hx0, 10, hx1, 12, yl[4])
        c.hline(hx0, hx1, 10, yl[5])

    # Inlaid Lapis-blue libation basin & golden offering chalice/incense on 3/4 top deck (y=7..11)
    c.frame(12, 7, 35, 11, yl[3])
    c.rect(13, 8, 34, 10, bl[2])
    # Central golden solar offering dish + twin turquoise lotus cups on altar top
    c.ellipse(23.5, 8.8, 3.6, 1.8, yl[5])
    c.ellipse(23.5, 8.8, 2.0, 1.0, rd[4])
    c.rect(15, 8, 17, 9, tl[5])
    c.rect(30, 8, 32, 9, tl[4])

    # Deep Lapis Lazuli recessed sanctuary panel on front elevation (x=10..37, y=15..22)
    c.frame(10, 15, 37, 22, yl[4])
    c.rect(11, 16, 36, 21, bl[2])
    c.hline(11, 36, 16, bl[1])

    c.outline_silhouette(ch[1], 2, 2, 45, 29)
    c.shadow_under(5, 44, 29, 30, ink[0])

    # Glowing Golden Sun Emblem & Turquoise Wings inlaid on lapis front panel AFTER outlining
    c.ellipse(23.5, 18.5, 3.0, 2.4, og[4])
    c.ellipse(23.3, 18.3, 2.0, 1.6, yl[5])
    c.px(23, 18, cr[6])
    # Outstretched golden & turquoise wings across lapis frieze
    for d in range(4, 12):
        c.px(23 - d, 18, yl[5] if d < 8 else yl[4])
        c.px(24 + d, 18, yl[4] if d < 8 else og[4])
        if d < 10:
            c.px(23 - d, 19, tl[5] if (d % 2 == 0) else tl[4])
            c.px(24 + d, 19, tl[4] if (d % 2 == 0) else tl[3])
        if d < 7:
            c.px(23 - d, 20, yl[3])
            c.px(24 + d, 20, yl[3])
    return c


# ---------------------------------------------------------------------------
# 3. de-w03-tmp-pyl (4x4 = 64x64, Class A)
# Sloping trapezoid ancient sandstone pylon gateway carved with sun wings and torches.
# ---------------------------------------------------------------------------
def make_tmp_pyl() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    rd = R["red"]
    kr = R["kuro"]
    ink = R["ink"]

    # Central Portal Bridge linking twin pylon towers (x=21..42, y=17..30; open doorway below y=31..60!)
    # 5px 3/4 flat sandstone terrace top on central portal bridge (y=17..21)
    c.rect(21, 17, 42, 21, cr[4])
    c.hline(21, 42, 17, cr[5])
    c.hline(21, 42, 21, cr[6])
    c.hline(21, 42, 22, cd[2])  # cornice shadow
    c.hline(21, 42, 23, yl[4])  # golden torus molding
    c.rect(21, 24, 42, 30, cr[3])
    c.hline(21, 42, 30, ch[1])  # portal lintel underside

    # Twin Egyptian Battered Pylon Towers (left tower center 13.5, right tower center 49.5, y=6..60)
    # Note: Egyptian temple pylons have iconic battered outer slopes while maintaining crisp 6px 3/4 flat roof decks!
    for side_idx, (top_l, top_r, bot_l, bot_r) in enumerate(((6, 21, 3, 23), (42, 57, 40, 60))):
        # Projecting Cavetto Cornice Crown with 6px 3/4 Flat Roof Slab Top Plane (y=6..11)
        c.rect(top_l - 1, 6, top_r + 1, 11, cr[5] if side_idx == 0 else cr[4])
        c.hline(top_l - 1, top_r, 6, cr[6] if side_idx == 0 else cr[5])
        c.vline(top_l - 1, 6, 11, cr[5])
        # Roof parapet joint ticks
        c.rect(top_l + 1, 7, top_r - 1, 9, cd[5])
        c.hline(top_l - 1, top_r + 1, 11, cr[6])
        c.hline(top_l - 1, top_r + 1, 12, cd[2])
        c.hline(top_l, top_r, 13, yl[4] if side_idx == 0 else yl[3])

        # Sloping trapezoid battered sandstone tower elevation (y=14..55)
        for y in range(14, 56):
            t = (y - 14) / 41.0
            lx = int(round(top_l + (bot_l - top_l) * t))
            rx = int(round(top_r + (bot_r - top_r) * t))
            for x in range(lx, rx + 1):
                if x <= lx + 1:
                    col = cr[5] if x == lx else cr[4]
                elif x >= rx - 1:
                    col = cd[2] if x == rx else cd[3]
                else:
                    col = cr[3] if ((y // 7 + side_idx) % 2 == 0) else cd[5]
                c.px(x, y, col)
            if y in (22, 31, 40, 48):
                c.hline(lx + 1, rx - 1, y, cd[3])
                c.hline(lx + 1, rx - 2, y + 1, cr[4])

        # Stepped pylon base plinth (y=54..60, 3px step top)
        draw_sandstone_plinth(c, bot_l, 54, bot_r, 60, top_h=3)

        # Recessed vertical bronze torch groove & sunken guardian relief panel on each pylon tower
        tx = 13 if side_idx == 0 else 50
        c.rect(tx - 3, 24, tx + 3, 51, cd[4])
        c.frame(tx - 3, 24, tx + 3, 51, cd[2])
        # Bronze wall torch bracket & pole (y=32..48)
        c.vline(tx, 33, 48, ch[2])
        c.vline(tx - 1, 34, 48, yl[3])
        c.hline(tx - 2, tx + 2, 33, yl[4])
        c.hline(tx - 1, tx + 1, 43, yl[3])
        # Blazing solar orange & gold torch flame (y=25..32)
        c.poly([(tx - 2, 32), (tx, 25), (tx + 2, 32)], og[4])
        c.vline(tx, 27, 32, yl[5])
        c.px(tx - 1, 30, yl[4])
        c.px(tx + 1, 30, rd[4])

    c.outline_silhouette(ch[1], 1, 4, 62, 61)
    # Ground shadows under left & right pylon towers only (open doorway clean!)
    c.shadow_under(4, 24, 61, 62, ink[0])
    c.shadow_under(41, 61, 61, 62, ink[0])

    # Carved Winged Sun on central lintel + glowing torch cores & glyphs AFTER outlining
    # Central lintel winged solar disk (x=24..39, y=25..28)
    c.rect(31, 25, 32, 27, yl[5])
    c.px(31, 26, cr[6])
    c.hline(24, 30, 26, yl[5])
    c.hline(33, 39, 26, yl[4])
    c.hline(25, 30, 27, tl[5])
    c.hline(33, 38, 27, tl[4])
    c.px(30, 27, rd[4])
    c.px(33, 27, rd[4])
    # Torch hot cores & pylon cartouche glyphs
    for tx in (13, 50):
        c.px(tx, 29, cr[6])
        c.px(tx, 18, yl[5])
        c.hline(tx - 2, tx + 2, 19, tl[4])
        c.px(tx - 4, 38, tl[4])
        c.px(tx + 4, 38, yl[4])
        c.px(tx - 4, 42, rd[4])
        c.px(tx + 4, 42, tl[4])
    return c


# ---------------------------------------------------------------------------
# 4. de-w03-tmp-brz (2x3 = 32x48, Class A)
# Lotus-pedestal ancient bronze temple brazier blazing with bright solar orange flames.
# ---------------------------------------------------------------------------
def make_tmp_brz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    tl = R["teal"]
    ink = R["ink"]

    # Carved sandstone & bronze lotus pedestal base (x=6..25, y=37..44, 4px 3/4 top)
    draw_sandstone_plinth(c, 6, 37, 25, 44, top_h=4)
    # Bronze clawed tripod feet gripping plinth top
    c.ellipse(15.5, 37.5, 6.5, 2.2, ch[3])
    c.hline(10, 21, 37, yl[4])

    # Fluted antique bronze lotus-stem pedestal column (x=12..19, y=24..37)
    for y in range(24, 38):
        hw = 3 if 28 <= y <= 34 else 4
        for x in range(15 - hw, 16 + hw + 1):
            if x <= 14:
                col = yl[4] if x == 14 else yl[3]
            elif x <= 16:
                col = og[3]
            else:
                col = ch[3] if x < 16 + hw else ch[2]
            c.px(x, y, col)
    # Turquoise & gold lotus collar ring at mid-stem (y=29..31)
    c.hline(11, 20, 29, yl[5])
    c.hline(11, 20, 30, tl[4])
    c.hline(11, 20, 31, yl[3])

    # Wide gilded-bronze Lotus Fire Bowl (x=6..25, y=16..24)
    for y in range(17, 25):
        t = (24 - y) / 7.0
        hw = int(round(5.0 + t * 4.5))
        for x in range(int(15.5 - hw), int(15.5 + hw) + 1):
            nx = (x - 15.5) / max(hw, 1)
            if nx < -0.35:
                col = yl[4]
            elif nx < 0.2:
                col = og[4] if (y % 2 == 0) else yl[3]
            else:
                col = ch[4] if nx < 0.65 else ch[2]
            c.px(x, y, col)
    # Turquoise lotus petal inlays around bronze bowl belly
    for px_l in (10, 14, 18, 21):
        c.vline(px_l, 19, 21, tl[4] if px_l < 17 else tl[3])

    # Twin rearing Golden Uraeus Cobra handles flanking bowl rim (left x=3..6, right x=25..28)
    c.poly([(6, 21), (3, 18), (3, 14), (5, 13), (6, 16)], yl[4])
    c.px(4, 14, yl[5])
    c.poly([(25, 21), (28, 18), (28, 14), (26, 13), (25, 16)], og[4])
    c.px(27, 14, yl[4])

    # 3/4 elliptical bronze bowl rim & glowing bed of coals (cx=15.5, cy=16.8, rx=9.5, ry=3.0)
    c.ellipse(15.5, 16.8, 9.8, 3.2, yl[4])
    c.ellipse(15.5, 16.8, 8.2, 2.3, rd[2])
    c.ellipse(15.5, 16.8, 6.8, 1.8, rd[4])

    # Blazing Multi-Tongued Solar Flame erupting from brazier (y=2..17)
    # Outer crimson-orange tongues
    c.poly([(8, 16), (7, 11), (10, 13), (12, 6), (15, 2), (18, 5), (20, 12), (23, 10), (22, 16)], rd[4])
    c.poly([(9, 16), (9, 12), (12, 8), (15, 3), (18, 7), (21, 12), (21, 16)], og[4])
    # Mid golden flame body
    c.poly([(11, 16), (11, 11), (14, 6), (15, 4), (17, 8), (19, 12), (19, 16)], yl[4])
    # White-hot inner solar flame core
    c.poly([(13, 16), (14, 9), (15, 6), (17, 11), (17, 16)], yl[5])

    c.outline_silhouette(ch[1], 1, 1, 30, 45)
    c.shadow_under(7, 26, 45, 46, ink[0])

    # Brilliant white-gold flame core, floating ember sparks & cobra eyes AFTER outlining
    c.vline(15, 10, 15, cr[6])
    c.px(14, 13, cr[6])
    # Floating bright solar sparks
    c.px(10, 5, yl[5])
    c.px(20, 4, og[5])
    c.px(4, 14, rd[4])
    c.px(27, 14, rd[4])
    return c


# ---------------------------------------------------------------------------
# 5. de-w03-tmp-scl (3x3 = 48x48, Class A)
# Ceremonial gilded stone balance scale weighing a crimson heart against a white feather.
# ---------------------------------------------------------------------------
def make_tmp_scl() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    rd = R["red"]
    wh = R["white"]
    kr = R["kuro"]
    ink = R["ink"]

    # Stepped sandstone & dark-basalt judgment plinth (x=11..36, y=36..44, 5px 3/4 top)
    draw_sandstone_plinth(c, 11, 36, 36, 44, top_h=5)
    c.rect(14, 41, 33, 43, kr[2])

    # Central gilded sandstone judgment pillar (x=21..26, y=13..38)
    for y in range(13, 39):
        c.px(21, y, yl[4])
        c.px(22, y, cr[5])
        c.px(23, y, cr[4])
        c.px(24, y, cd[4])
        c.px(25, y, yl[3])
        c.px(26, y, ch[3])
    # Turquoise collar bands on pillar
    for cy_ring in (18, 27, 34):
        c.hline(21, 26, cy_ring, yl[5])
        c.hline(21, 26, cy_ring + 1, tl[4])

    # Dark-basalt Anubis Jackal Bust & Golden Solar Pivot Crown at top (x=20..27, y=3..13)
    c.poly([(21, 8), (21, 3), (23, 7)], kr[4])  # left jackal ear
    c.poly([(24, 7), (26, 3), (26, 8)], kr[2])  # right jackal ear
    c.rect(21, 7, 26, 12, kr[3])
    c.hline(22, 25, 7, kr[5])
    c.hline(20, 27, 12, yl[5])

    # Wide Ceremonial Golden Balance Beam (x=6..41, y=12..14) with lotus finials
    c.rect(7, 12, 40, 14, yl[3])
    c.hline(7, 40, 12, yl[5])
    c.hline(8, 39, 13, yl[4])
    # Lotus tips at beam ends (cx=7 and cx=40)
    c.rect(5, 11, 8, 14, yl[4])
    c.px(6, 11, tl[4])
    c.rect(39, 11, 42, 14, yl[4])
    c.px(41, 11, tl[4])

    # Suspension chains/cords + 3/4 elliptical golden weighing pans (left cx=10.5, right cx=36.5)
    for pan_cx in (10, 37):
        c.line(pan_cx, 14, pan_cx - 4, 28, yl[3])
        c.line(pan_cx, 14, pan_cx + 4, 28, og[3])
        c.vline(pan_cx, 14, 28, yl[4])
        # 3/4 golden pan dish (cy=29.5, rx=5.5, ry=2.3)
        c.ellipse(pan_cx, 30.2, 5.6, 2.3, og[3])
        c.ellipse(pan_cx, 29.4, 5.4, 2.1, yl[4])
        c.ellipse(pan_cx, 29.2, 4.0, 1.4, yl[3])

    # LEFT PAN: Sacred Crimson Heart / Ib Vessel (cx=10, y=23..29)
    c.ellipse(10.0, 27.0, 2.8, 2.6, rd[2])
    c.ellipse(9.7, 26.7, 2.2, 2.1, rd[3])
    c.rect(9, 24, 11, 25, rd[4])
    c.hline(8, 12, 25, yl[4])  # tiny heart-vessel auricle handles

    # RIGHT PAN: Luminous White Feather of Ma'at (x=34..41, y=20..29)
    c.thick_line(35, 29, 39, 21, 1, wh[5])
    c.line(35, 29, 40, 20, wh[6])
    c.line(36, 28, 40, 22, wh[4])
    c.px(34, 29, yl[5])  # golden quill stem

    c.outline_silhouette(ch[1], 3, 1, 44, 45)
    c.shadow_under(12, 37, 45, 46, ink[0])

    # Specular highlights on crimson heart, Ma'at feather, Anubis eyes & plinth AFTER outlining
    c.px(9, 26, rd[5])
    c.px(38, 22, wh[6])
    c.px(39, 21, wh[6])
    c.px(22, 9, yl[5])
    c.px(25, 9, yl[5])
    c.rect(23, 12, 24, 14, tl[5])  # turquoise pivot jewel
    for gx in (16, 20, 24, 28, 31):
        c.px(gx, 42, yl[4] if (gx % 3 == 0) else tl[4])
    return c


# ---------------------------------------------------------------------------
# 6. de-w03-tmp-bwl (2x2 = 32x32, Class B)
# Carved sandstone temple basin inlaid with turquoise bands holding luminous blue water.
# ---------------------------------------------------------------------------
def make_tmp_bwl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    tl = R["teal"]
    bl = R["blue"]
    gl = R["glass"]
    ink = R["ink"]

    # Square stepped sandstone plinth foot (x=6..25, y=22..28, 3px step)
    draw_sandstone_plinth(c, 6, 22, 25, 28, top_h=3)

    # Sculpted sandstone chalice/basin belly tapering down to foot (y=11..24)
    for y in range(11, 25):
        t = (24 - y) / 13.0
        hw = int(round(6.5 + (t ** 0.7) * 5.5))
        lx = int(round(15.5 - hw))
        rx = int(round(15.5 + hw))
        for x in range(lx, rx + 1):
            nx = (x - 15.5) / max(hw, 1)
            if 16 <= y <= 19:
                # Inlaid turquoise & lapis faience mosaic band around belly!
                if y in (16, 19):
                    col = yl[4] if nx < 0.2 else yl[3]
                else:
                    tile_idx = (x // 2) % 2
                    if tile_idx == 0:
                        col = tl[5] if nx < -0.1 else (tl[4] if nx < 0.4 else tl[2])
                    else:
                        col = bl[4] if nx < 0.1 else bl[2]
            else:
                if nx < -0.45:
                    col = cr[4]
                elif nx < 0.05:
                    col = cr[5]
                elif nx < 0.45:
                    col = cr[3]
                else:
                    col = cd[4] if nx < 0.75 else cd[2]
            c.px(x, y, col)

    # Broad 3/4 Elliptical Sandstone & Gold Basin Rim (cx=15.5, cy=10.5, rx=12.2, ry=5.2)
    c.ellipse(15.5, 11.2, 12.2, 5.2, cd[3])
    c.ellipse(15.5, 10.5, 12.0, 5.0, cr[5])
    c.ellipse_ring(15.5, 10.5, 10.6, 4.3, yl[4])

    # Luminous Sacred Blue/Cyan Purification Water filling interior (rx=9.6, ry=3.7)
    c.ellipse(15.5, 10.7, 9.6, 3.7, bl[2])
    c.ellipse(15.5, 10.9, 8.8, 3.2, gl[4])
    c.ellipse(15.0, 10.8, 6.8, 2.3, gl[5])
    c.ellipse(14.5, 10.5, 4.2, 1.3, tl[5])

    c.outline_silhouette(ch[1], 1, 3, 30, 29)
    c.shadow_under(7, 26, 29, 30, ink[0])

    # Crisp water shimmer ripples & floating golden lotus blossom AFTER outlining
    c.hline(11, 15, 9, gl[6])
    c.hline(16, 20, 12, gl[6])
    # Tiny golden sacred lotus floating on right side of water
    c.px(19, 10, yl[5])
    c.px(20, 10, R["pink"][4])
    return c


# ---------------------------------------------------------------------------
# 7. de-w03-tmp-thr (3x3 = 48x48, Class A)
# Regal ancient gilded wooden throne with carved lion paws and turquoise lotus back.
# ---------------------------------------------------------------------------
def make_tmp_thr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    kr = R["kuro"]
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    rd = R["red"]
    ink = R["ink"]

    # Stepped sandstone & lapis dais platform (x=6..41, y=37..44, 4px 3/4 top deck)
    draw_sandstone_plinth(c, 6, 37, 41, 44, top_h=4)
    c.hline(9, 38, 42, bl[3])
    c.hline(11, 36, 43, yl[4])

    # Tall Gilded & Ebony Pharaoh Throne Backrest (x=13..34, y=4..27)
    # 3px 3/4 gilded top crest rail (y=4..6)
    c.rect(12, 4, 35, 6, yl[5])
    c.hline(12, 35, 6, og[4])
    # Ebony & gold frame of backrest
    c.rect(13, 7, 34, 26, dw[1])
    c.frame(13, 7, 34, 26, yl[4])
    c.frame(15, 9, 32, 24, yl[3])

    # Turquoise & Lapis Lotus + Winged Sun Inlay Mural inside backrest (x=16..31, y=10..23)
    c.rect(16, 10, 31, 23, bl[2])
    # Golden solar disk & turquoise wings at upper backrest
    c.rect(23, 11, 24, 13, yl[5])
    c.hline(17, 22, 12, tl[5])
    c.hline(25, 30, 12, tl[4])
    c.hline(18, 22, 13, yl[4])
    c.hline(25, 29, 13, yl[3])
    # Stylized blooming turquoise & crimson Lotus motif rising from lower backrest (y=15..22)
    c.vline(23, 17, 22, yl[4])
    c.vline(24, 17, 22, tl[3])
    c.poly([(23, 21), (18, 16), (22, 16)], tl[5])
    c.poly([(24, 21), (29, 16), (25, 16)], tl[4])
    c.poly([(22, 20), (24, 14), (25, 20)], rd[4])

    # Deep 6px 3/4 Throne Seat Cushion Plane (x=12..35, y=24..29)
    c.rect(12, 24, 35, 29, rd[3])
    c.hline(13, 34, 24, rd[4])
    # Gold & turquoise brocade pattern on seat cushion + front gold apron rail (y=30..31)
    c.frame(14, 25, 33, 28, yl[4])
    c.hline(16, 31, 27, tl[4])
    c.rect(12, 30, 35, 31, yl[4])
    c.hline(12, 35, 31, og[3])

    # Sculpted Gilded Armrests with Lion Heads & 3/4 Top Rails (left x=10..14, right x=33..37, y=19..30)
    for ax0, ax1, lit in ((10, 14, True), (33, 37, False)):
        c.rect(ax0, 19, ax1, 21, yl[5] if lit else yl[4])  # 3px 3/4 top armrest rail
        c.rect(ax0, 22, ax1, 29, dw[2])  # ebony side openwork panel
        c.vline(ax0, 21, 29, yl[4])
        c.vline(ax1, 21, 29, og[3])
        # Sculpted golden lion head finial at front of armrest (y=20..24)
        c.rect(ax0, 20, ax1, 23, yl[5] if lit else yl[4])
        c.px(ax0 + 1, 21, kr[1])
        c.px(ax1 - 1, 21, kr[1])

    # Ebony & gold lattice under-seat stretcher + Four Sculpted Golden Lion Legs & Paws (y=31..39)
    c.hline(14, 33, 35, dw[2])
    c.hline(14, 33, 34, yl[3])
    # Rear legs peeking slightly higher/darker outside
    c.rect(9, 28, 11, 37, og[3])
    c.rect(36, 28, 38, 37, og[2])
    # Front sculpted golden lion legs & clawed paws resting on dais 3/4 top (y=30..39)
    for lx0, lx1, lit in ((11, 15, True), (32, 36, False)):
        c.rect(lx0, 30, lx1, 37, yl[4] if lit else og[4])
        c.vline(lx0 + 1, 30, 37, yl[5] if lit else yl[4])
        # Carved 3-toed golden lion paw on dais top (y=37..39)
        c.rect(lx0 - 1, 37, lx1 + 1, 39, yl[5] if lit else yl[4])
        c.px(lx0, 39, og[3])
        c.px(lx0 + 2, 39, og[3])
        c.px(lx1, 39, og[3])

    c.outline_silhouette(dw[0], 4, 2, 43, 45)
    c.shadow_under(7, 42, 45, 46, ink[0])

    # Specular gems & gold accents AFTER outlining
    c.px(23, 12, cr[6])
    c.px(12, 4, cr[6])
    return c


# ---------------------------------------------------------------------------
# 8. de-w03-tmp-wll (3x3 = 48x48, Class A, hang: true)
# Carved ochre limestone temple wall relief painted in teal, red, and gold hieroglyphs.
# ---------------------------------------------------------------------------
def make_tmp_wll() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    rd = R["red"]
    kr = R["kuro"]

    # Wall-mounted relief tablet (`hang: true` -> no floor ground shadow; 3px 3/4 top wall ledge!)
    # 3px 3/4 top slab thickness (x=4..43, y=4..6)
    c.rect(4, 4, 43, 6, cr[5])
    c.hline(4, 43, 6, cr[6])
    # Cavetto cornice & Egyptian polychrome chequer block border (y=7..10 and frame around x=4..43, y=7..42)
    c.rect(4, 7, 43, 42, cr[3])
    c.hline(4, 43, 7, cd[2])
    # Polychrome Egyptian border bands (top y=8..9, bottom y=40..41, sides x=5..6 & x=41..42)
    palette_blocks = (tl[4], yl[4], rd[3], bl[3])
    for bx in range(5, 43, 3):
        bcol = palette_blocks[(bx // 3) % 4]
        c.rect(bx, 8, min(42, bx + 2), 9, bcol)
        c.rect(bx, 40, min(42, bx + 2), 41, bcol)
    for by in range(10, 40, 3):
        bcol = palette_blocks[(by // 3) % 4]
        c.rect(5, by, 6, min(39, by + 2), bcol)
        c.rect(41, by, 42, min(39, by + 2), bcol)

    # Inner ochre limestone relief field (x=8..39, y=11..38)
    c.frame(7, 10, 40, 39, cd[3])
    for y in range(11, 39):
        for x in range(8, 40):
            col = cr[4] if ((x // 10 + y // 8) % 2 == 0) else cr[3]
            c.px(x, y, col)
    # Subtle stone block seams & weathered plaster crack
    c.vline(24, 11, 38, cd[4])
    c.hline(8, 39, 25, cd[4])
    c.line(33, 11, 36, 17, cd[2])

    # Sunk-relief painted Egyptian Temple Scene:
    # Left (x=11..21, y=14..37): Falcon-headed Solar Deity in profile facing right offering Golden Ankh
    # Solar disk crown on deity's head (cx=15, cy=15)
    c.ellipse(15.0, 15.0, 2.2, 2.0, rd[4])
    c.px(15, 15, yl[5])
    # Turquoise wig & falcon profile head facing right
    c.rect(13, 17, 17, 21, tl[3])
    c.rect(15, 18, 18, 20, cr[5])
    c.hline(18, 19, 19, kr[2])  # falcon beak facing right
    # Terracotta-ochre shoulders, gold collar & white pleated kilt (y=21..36)
    c.rect(12, 22, 18, 28, og[3])
    c.hline(12, 18, 22, yl[4])
    c.hline(13, 17, 23, tl[4])
    c.rect(13, 28, 18, 33, cr[6])  # white linen kilt
    c.vline(13, 33, 37, og[3])
    c.vline(17, 33, 37, og[3])
    # Outstretched right arm holding radiant Golden Ankh (x=18..24, y=23..27)
    c.hline(18, 22, 24, og[3])

    # Center-Right (x=25..32, y=19..37): Offering lotus stand & solar sun rays above
    c.vline(28, 28, 37, yl[3])
    c.hline(26, 30, 37, yl[4])
    c.hline(25, 31, 28, yl[5])
    # Blooming turquoise & crimson lotus atop offering stand (y=23..27)
    c.poly([(28, 27), (25, 23), (31, 23)], tl[4])
    c.vline(28, 22, 26, rd[4])

    # Right (x=34..38, y=13..37): Vertical Royal Cartouche column
    c.frame(34, 13, 38, 34, cd[2])
    c.rect(35, 14, 37, 33, cr[5])

    # Wall-mount subtle bottom/right edge outline (no floor puddle shadow!)
    c.outline_silhouette(ch[1], 3, 3, 44, 43)

    # Crisp glowing gold & turquoise relief glyphs drawn AFTER outlining
    # Ankh held by Horus
    c.rect(22, 21, 23, 22, yl[5])
    c.hline(21, 24, 23, yl[5])
    c.vline(22, 23, 26, yl[4])
    # Winged solar emblem at top-center of relief (x=23..31, y=13..15)
    c.rect(27, 13, 28, 14, yl[5])
    c.hline(23, 26, 14, tl[4])
    c.hline(29, 32, 14, tl[4])
    # Cartouche hieroglyphs on right column
    c.px(36, 16, rd[4])
    c.hline(35, 37, 19, tl[4])
    c.vline(36, 21, 23, yl[4])
    c.hline(35, 37, 26, bl[3])
    c.px(36, 29, tl[4])
    c.hline(35, 37, 32, rd[3])
    return c


# ---------------------------------------------------------------------------
# 9. de-w03-tmp-str (4x2 = 64x32, Class B, decal: true)
# Wide weathered sandstone temple staircase dusted with windblown sand drifts.
# ---------------------------------------------------------------------------
def make_tmp_str() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cr = R["cream"]
    cd = R["cedar"]
    sw = R["straw"]
    tl = R["teal"]
    yl = R["yellow"]

    # Walkable low-contrast 3/4 temple stone steps (`decal: true` -> flush with ground, soft sandstone rim)
    # Outer bevelled sandstone contour (x=2..61, y=2..29)
    c.chamfer_rect(2, 2, 61, 29, 1, cd[2])

    # Left & Right low stone stringer side curbs (x=3..8 and x=55..60, y=3..28)
    for sx0, sx1 in ((3, 8), (55, 60)):
        c.rect(sx0, 3, sx1, 28, cr[3])
        c.vline(sx0, 3, 28, cr[4])
        c.vline(sx1, 3, 28, cd[4])
        for sy in (9, 16, 23):
            c.hline(sx0, sx1, sy, cd[3])
            c.hline(sx0, sx1 - 1, sy + 1, cr[4])
        # Faded turquoise & ochre carved band down stringer curb center
        c.vline(sx0 + 2, 5, 26, tl[3])
        c.vline(sx0 + 3, 5, 26, sw[3])

    # Four broad weathered sandstone staircase treads descending y=3..28 (x=9..54)
    steps = [
        (3, 7, 8),    # Step 1 (uppermost tread y=3..6, nose lip y=7, riser shadow y=8)
        (9, 13, 14),  # Step 2
        (15, 19, 20), # Step 3
        (21, 26, 28), # Step 4 (lowest tread y=21..25, nose lip y=26, front riser y=27..28)
    ]
    for idx, (ty0, lip_y, ris_y1) in enumerate(steps):
        # Horizontal sunlit tread surface
        for y in range(ty0, lip_y):
            for x in range(9, 55):
                col = cr[4] if ((x // 9 + idx) % 2 == 0) else sw[4]
                c.px(x, y, col)
        # Dressed sandstone block joints across tread
        for jx in range(16 + (idx % 2) * 5, 52, 11):
            c.vline(jx, ty0, lip_y, cd[4])
        # Crisp sunlit step nosing lip + short 3/4 riser face below
        c.hline(9, 54, lip_y, cr[5])
        for ry in range(lip_y + 1, ris_y1 + 1):
            c.hline(9, 54, ry, cd[3] if ry == lip_y + 1 else cd[4])

    # Weathered cracks on stone treads
    c.line(23, 10, 25, 13, cd[3])
    c.line(41, 22, 43, 26, cd[3])

    # Soft windblown desert sand drifts pooled naturally along left & right step corners
    c.poly([(9, 8), (18, 6), (22, 9), (14, 14), (9, 14)], cd[5])
    c.hline(10, 17, 8, cd[6])
    c.poly([(43, 20), (54, 17), (54, 27), (38, 27)], cd[5])
    c.poly([(46, 21), (54, 19), (54, 25), (43, 25)], cd[6])
    # Faded gold center runner ticks on top & bottom steps
    c.hline(29, 34, 5, yl[3])
    c.hline(29, 34, 23, yl[3])
    return c


# ---------------------------------------------------------------------------
# 10. de-w03-tmp-bnr (2x4 = 32x64, Class A)
# Tall gilded temple flagpole fluttering a deep cobalt-and-gold solar emblem banner.
# ---------------------------------------------------------------------------
def make_tmp_bnr() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    nv = R["navy"]
    rd = R["red"]
    ink = R["ink"]

    # Carved sandstone lotus-socket flagpole base (x=7..24, y=51..60, 4px 3/4 top)
    draw_sandstone_plinth(c, 7, 51, 24, 60, top_h=4)
    c.rect(12, 49, 19, 52, yl[3])
    c.hline(12, 18, 49, yl[4])

    # Tall gilded-bronze vertical flagpole shaft (x=15..16, y=8..50)
    c.vline(15, 8, 50, yl[5])
    c.vline(16, 8, 50, og[3])

    # Winged Golden Solar Disk & Falcon Finial at apex (x=9..22, y=2..9)
    c.hline(9, 22, 6, yl[4])
    c.hline(10, 21, 7, tl[4])
    c.ellipse(15.5, 4.5, 2.5, 2.3, og[4])
    c.ellipse(15.3, 4.3, 1.7, 1.6, yl[5])

    # Horizontal lotus-tipped golden crossbar (x=4..27, y=11..13)
    c.rect(5, 11, 26, 12, yl[4])
    c.hline(5, 26, 11, yl[5])
    # Lotus buds at left & right crossbar ends
    c.rect(3, 10, 5, 13, yl[5])
    c.px(4, 11, tl[4])
    c.rect(26, 10, 28, 13, yl[4])
    c.px(27, 11, tl[4])

    # Deep Cobalt-and-Lapis Temple Banner hanging in gentle folds (x=7..24, y=13..46)
    for y in range(13, 44):
        # Swallowtail twin-pennant notch at bottom (y=39..43)
        for x in range(7, 25):
            if y >= 39 and (15 - (y - 38)) <= x <= (16 + (y - 38)):
                continue
            # Gentle vertical cloth wave shading
            fold = math.sin((x - 7) * 0.65 + y * 0.08)
            if x in (7, 24) or y in (13, 14):
                col = yl[4] if x < 20 else yl[3]  # gold brocade border
            elif x in (8, 23):
                col = tl[4] if x == 8 else tl[3]  # inner turquoise stripe
            else:
                if fold > 0.35:
                    col = bl[3]
                elif fold > -0.25:
                    col = bl[2]
                else:
                    col = nv[2]
            c.px(x, y, col)

    # Gold-fringed tassels along bottom swallowtail tails (y=43..46)
    for tx in (7, 9, 11, 20, 22, 24):
        c.vline(tx, 43, 45, yl[4] if tx < 16 else og[4])
        c.px(tx, 46, yl[5] if tx < 16 else yl[3])

    c.outline_silhouette(ch[1], 1, 1, 30, 61)
    c.shadow_under(8, 25, 61, 62, ink[0])

    # Radiant Woven Golden Solar Disk & Ankh Emblem on cobalt banner AFTER outlining
    c.px(15, 4, cr[6])
    # Upper solar disk & rays inside banner (y=17..22)
    c.ellipse(15.5, 19.5, 2.4, 2.2, yl[5])
    c.px(15, 19, cr[6])
    c.px(15, 19, rd[4])
    c.hline(10, 12, 19, yl[4])
    c.hline(19, 21, 19, yl[4])
    c.hline(11, 12, 20, tl[5])
    c.hline(19, 20, 20, tl[4])
    # Large gleaming Golden Ankh woven below solar disk (y=24..36)
    c.ellipse_ring(15.5, 26.5, 2.2, 2.5, yl[5])
    c.hline(12, 19, 29, yl[5])
    c.hline(12, 19, 30, og[4])
    c.vline(15, 29, 36, yl[5])
    c.vline(16, 29, 36, yl[4])
    return c


# ---------------------------------------------------------------------------
# Batch registry, strict validation, and 4x QA preview sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w03-tmp-col", 2, 5, "Class A", make_tmp_col),
    ("de-w03-tmp-alt", 3, 2, "Class B", make_tmp_alt),
    ("de-w03-tmp-pyl", 4, 4, "Class A", make_tmp_pyl),
    ("de-w03-tmp-brz", 2, 3, "Class A", make_tmp_brz),
    ("de-w03-tmp-scl", 3, 3, "Class A", make_tmp_scl),
    ("de-w03-tmp-bwl", 2, 2, "Class B", make_tmp_bwl),
    ("de-w03-tmp-thr", 3, 3, "Class A", make_tmp_thr),
    ("de-w03-tmp-wll", 3, 3, "Class A (hang)", make_tmp_wll),
    ("de-w03-tmp-str", 4, 2, "Class B (decal)", make_tmp_str),
    ("de-w03-tmp-bnr", 2, 4, "Class A", make_tmp_bnr),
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
    cols, rows = 5, 2
    cell_w, cell_h = 360, 436
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 20, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE03 Sun Pyramid & Ancient Ruins - Batch de03_b02 Temple Columns, Gates & Altars (4x QA | fable-city.json)",
        fill=(246, 236, 212, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 30, 38, 255),
            outline=(86, 72, 76, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 324
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (54, 46, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(64, 55, 64, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(84, 74, 86, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(84, 74, 86, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(120, 104, 108, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 41, 50, 255), outline=(128, 110, 114, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(246, 238, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(188, 172, 164, 255))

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

    verify_against_catalog("de03_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
