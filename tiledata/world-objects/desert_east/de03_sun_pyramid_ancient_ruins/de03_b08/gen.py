#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE03 batch de03_b08.

Slug: de03_sun_pyramid_ancient_ruins / Batch: de03_b08
Title: 사막 수정·청금석·황금 광맥·고대 채석장·석재 썰매 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm sunlit top-left light)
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
# 1. de-w03-ore-lap (3x2 = 48x32, Class B)
# Sun-baked desert rock outcrop veined with brilliant deep-blue lapis lazuli and gold pyrite.
# ---------------------------------------------------------------------------
def make_ore_lap() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    ch = R["cha"]
    cr = R["cream"]
    st = R["stone"]
    bl = R["blue"]
    nv = R["navy"]
    yl = R["yellow"]
    so = R["soil"]

    # Desert sand & gravel bed
    c.ellipse(24, 25, 19, 4, so[2])
    c.ellipse(22, 26, 15, 3, ch[5])

    # Main sun-baked ochre sandstone boulder mass (3/4 top + faceted front crags)
    c.poly([(6, 24), (9, 12), (17, 6), (29, 7), (39, 12), (42, 24), (33, 27), (12, 27)], ch[3])
    # Sunlit upper-left rock table planes
    c.poly([(10, 12), (17, 6), (28, 8), (24, 15), (12, 16)], ch[6])
    c.poly([(13, 11), (18, 7), (25, 8), (21, 12)], cr[4])
    # Shaded right & lower cliff facets
    c.poly([(28, 8), (39, 12), (41, 23), (32, 26), (25, 18)], ch[2])
    c.poly([(11, 17), (24, 16), (26, 26), (12, 26)], ch[4])

    # Rich Royal Deep-Blue Lapis Lazuli veins & exposed crystal pockets!
    # Main diagonal lapis seam splitting center-left boulder
    c.poly([(14, 10), (19, 9), (25, 17), (22, 24), (17, 23), (19, 16)], nv[2])
    c.poly([(15, 11), (18, 10), (23, 17), (20, 22), (18, 16)], bl[3])
    c.line(16, 11, 21, 18, bl[4])
    # Secondary lapis crystal cluster erupting on right face (x=29..37, y=12..21)
    c.poly([(29, 14), (34, 11), (37, 15), (34, 21), (29, 19)], nv[1])
    c.poly([(30, 14), (33, 12), (35, 15), (32, 19)], bl[2])
    c.line(31, 14, 33, 13, bl[4])
    # Small loose lapis chunks on sand in front
    c.rect(9, 24, 11, 26, bl[3])
    c.rect(36, 24, 38, 26, bl[2])

    c.outline_silhouette(ink)
    # Sparkling golden pyrite flecks & bright blue lapis glints AFTER outline
    for gx, gy in ((17, 12), (21, 19), (32, 14), (33, 17)):
        c.px(gx, gy, yl[5])
    c.px(16, 11, bl[5])
    c.px(31, 13, bl[5])
    return c


# ---------------------------------------------------------------------------
# 2. de-w03-ore-trq (3x2 = 48x32, Class B)
# Cracked terracotta desert boulder studded with vivid turquoise crystal pockets.
# ---------------------------------------------------------------------------
def make_ore_trq() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    bk = R["brick"]
    ak = R["aka"]
    ch = R["cha"]
    tl = R["teal"]
    gl = R["glass"]
    so = R["soil"]

    c.ellipse(24, 25, 19, 4, so[2])
    c.ellipse(25, 26, 14, 2.5, ch[5])

    # Cracked red-terracotta desert boulder cluster (left main dome + right fractured slab)
    c.poly([(5, 23), (8, 11), (16, 6), (27, 8), (30, 14), (40, 11), (43, 22), (35, 26), (11, 26)], bk[2])
    # Sunlit top-left terracotta planes
    c.poly([(9, 11), (16, 6), (26, 8), (23, 14), (11, 15)], ak[5])
    c.hline(14, 22, 8, ak[6])
    c.poly([(30, 14), (39, 11), (41, 16), (32, 18)], ak[4])
    # Dark rock fractures
    c.line(17, 8, 21, 24, bk[0])
    c.line(28, 13, 31, 25, bk[0])

    # Vivid Turquoise cabochon & crystal pockets embedded in the red rock!
    for cx, cy, rx, ry in ((14, 15, 3.2, 2.5), (23, 13, 2.8, 2.2), (20, 21, 3.0, 2.0), (35, 18, 3.5, 2.5)):
        c.ellipse(cx, cy, rx, ry, tl[2])
        c.ellipse(cx - 0.5, cy - 0.5, rx - 1.0, ry - 0.8, tl[4])
    # Small turquoise nodules on ground
    c.rect(11, 24, 13, 25, tl[4])
    c.rect(39, 23, 40, 24, tl[3])

    c.outline_silhouette(ink)
    for gx, gy in ((13, 14), (22, 12), (19, 20), (34, 17)):
        c.px(gx, gy, gl[6])
        c.px(gx + 1, gy, tl[5])
    return c


# ---------------------------------------------------------------------------
# 3. de-w03-ore-gld (3x2 = 48x32, Class B)
# Weathered sandstone seam sparkling brightly with rich raw golden ore veins.
# ---------------------------------------------------------------------------
def make_ore_gld() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    cr = R["cream"]
    ch = R["cha"]
    wd = R["wood"]
    yl = R["yellow"]
    or_ = R["orange"]
    so = R["soil"]

    c.ellipse(24, 25, 19, 4, so[2])

    # Layered weathered sandstone & pale quartz host rock
    c.poly([(6, 24), (8, 13), (15, 6), (26, 6), (35, 9), (42, 17), (40, 25), (12, 27)], ch[3])
    c.poly([(9, 13), (15, 6), (26, 6), (29, 12), (18, 15)], cr[4])
    c.hline(15, 25, 7, cr[5])
    c.poly([(27, 13), (35, 9), (40, 16), (32, 20)], ch[5])
    c.hline(10, 38, 19, wd[3])  # sedimentary rock stratum line

    # Thick gleaming raw Gold Ore veins & protruding nuggets!
    c.poly([(13, 11), (18, 9), (24, 15), (29, 14), (34, 18), (31, 22), (24, 19), (17, 15)], yl[2])
    c.line(14, 11, 23, 17, yl[4])
    c.line(15, 11, 24, 17, yl[3])
    c.line(24, 16, 32, 19, yl[4])
    # Rich gold nugget pockets
    c.ellipse(18, 13, 2.5, 2.0, or_[4])
    c.ellipse(18, 13, 1.5, 1.2, yl[4])
    c.ellipse(28, 17, 3.0, 2.0, yl[3])
    c.ellipse(28, 16, 1.8, 1.2, yl[4])
    c.rect(13, 21, 16, 24, yl[3])
    c.px(14, 22, yl[4])
    # Loose gold nugget on sand
    c.rect(35, 24, 37, 25, yl[4])

    c.outline_silhouette(ink)
    for gx, gy in ((18, 12), (23, 16), (28, 16), (14, 21), (36, 24)):
        c.px(gx, gy, yl[5])
    c.px(17, 12, cr[6])
    return c


# ---------------------------------------------------------------------------
# 4. de-w03-ore-sld (4x2 = 64x32, Class B)
# Heavy Egyptian wooden stone-hauling sledge strapped with a massive quarried sandstone block.
# ---------------------------------------------------------------------------
def make_ore_sld() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    cr = R["cream"]
    ch = R["cha"]
    st = R["straw"]
    rd = R["red"]
    so = R["soil"]

    # Ground drag tracks & shadow beneath wooden rollers
    c.ellipse(33, 27, 26, 3, so[2])
    c.hline(12, 58, 28, ch[4])

    # Round timber rollers placed beneath sledge runners (x=18, 32, 46)
    for rx in (19, 33, 47):
        c.ellipse(rx, 26, 2.5, 2.0, wd[3])
        c.px(rx - 1, 25, cd[5])

    # Heavy Egyptian cedar sledge runners with curved upturned front prows on LEFT (x=6..55, y=18..25)
    # Back runner peek
    c.hline(11, 54, 20, wd[3])
    c.line(11, 20, 7, 16, wd[4])
    # Front main runner + upturned prow horn
    c.rect(12, 23, 55, 25, fw[3])
    c.hline(12, 55, 23, cd[5])
    c.thick_line(12, 24, 7, 18, 1, fw[4])
    c.px(6, 17, cd[6])
    # Crossbars Decking
    for cx_b in range(15, 53, 6):
        c.rect(cx_b, 21, cx_b + 2, 23, wd[2])

    # Coiled haul rope attached to front prow eye (x=4..12, y=21..26)
    c.line(8, 20, 4, 24, st[4])
    c.ellipse(6, 25, 3, 1.8, st[3])
    c.px(6, 24, st[5])

    # Massive quarried golden-sandstone ashlar block resting atop sledge (x=15..51, y=5..22)
    # 3/4 Sunlit top plane (y=5..10)
    c.poly([(18, 5), (51, 5), (48, 10), (15, 10)], cr[5])
    c.hline(18, 51, 5, cr[6])
    # Dressed chiseled front face (x=15..47, y=11..22)
    c.rect(15, 11, 47, 22, cr[4])
    c.hline(15, 47, 11, cr[5])
    c.hline(15, 47, 22, ch[4])
    # Shaded right end face (x=48..51, y=6..20)
    c.poly([(48, 10), (51, 5), (51, 18), (48, 22)], ch[4])
    # Chisel-tooth texture & red ochre royal quarry cartouche mark on front of block!
    for tx in range(18, 45, 5):
        c.px(tx, 14, ch[5])
        c.px(tx + 2, 18, ch[5])
    c.frame(28, 13, 34, 18, rd[3])
    c.px(31, 15, rd[3])

    # Thick hemp lashing ropes & wooden chock wedges securing the block to the sledge
    for lx in (22, 41):
        c.vline(lx, 10, 23, st[4])
        c.vline(lx + 1, 10, 23, st[2])
        c.line(lx, 10, lx + 3, 5, st[4])
        c.line(lx + 1, 10, lx + 4, 5, st[3])
    # Wooden chock wedges at front & back corners of block
    c.poly([(13, 22), (15, 19), (15, 22)], wd[4])
    c.poly([(48, 22), (48, 19), (50, 22)], wd[2])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 5. de-w03-ore-blk (3x2 = 48x32, Class B)
# Staggered stack of freshly dressed golden sandstone blocks with bronze chisels nearby.
# ---------------------------------------------------------------------------
def make_ore_blk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    cr = R["cream"]
    ch = R["cha"]
    wd = R["wood"]
    yl = R["yellow"]
    or_ = R["orange"]
    rd = R["red"]
    so = R["soil"]

    c.ellipse(24, 27, 20, 3, so[1])

    def draw_block(x0: int, y0: int, w: int, h: int, d: int) -> None:
        # Top plane
        c.poly([(x0 + d, y0 - d), (x0 + w + d, y0 - d), (x0 + w, y0), (x0, y0)], cr[5])
        c.hline(x0 + d, x0 + w + d, y0 - d, cr[6])
        # Front face
        c.rect(x0, y0 + 1, x0 + w, y0 + h, cr[4])
        c.hline(x0, x0 + w, y0 + 1, cr[5])
        c.hline(x0, x0 + w, y0 + h, ch[4])
        # Right shaded 3/4 side
        c.poly([(x0 + w + 1, y0), (x0 + w + d, y0 - d), (x0 + w + d, y0 + h - d), (x0 + w + 1, y0 + h)], ch[4])
        c.vline(x0 + w, y0 + 1, y0 + h, ch[3])

    # Bottom-left dressed sandstone block
    draw_block(5, 16, 17, 10, 3)
    # Bottom-right dressed sandstone block
    draw_block(25, 17, 15, 9, 3)
    # Timber spacer slats on top of base blocks
    c.hline(9, 11, 15, wd[3])
    c.hline(26, 28, 15, wd[3])

    # Upper staggered block spanning across top-left/center (x=9..29, y=6..15)
    draw_block(9, 9, 18, 7, 3)
    # Red quarry tally marks on upper block face
    c.vline(13, 11, 14, rd[3])
    c.vline(15, 11, 14, rd[3])
    c.hline(12, 16, 12, rd[3])

    # Mason's wooden mallet & gleaming bronze chisels resting on lower-right block top!
    c.line(31, 15, 36, 15, or_[4])  # bronze chisel 1
    c.px(31, 15, yl[5])
    c.line(32, 16, 37, 16, yl[3])   # bronze chisel 2
    # Wooden mallet on sand in front-right (x=31..39, y=24..27)
    c.rect(34, 24, 38, 27, wd[4])
    c.hline(34, 38, 24, R["cedar"][5])
    c.hline(30, 33, 26, R["cedar"][4])

    c.outline_silhouette(ink)
    c.px(31, 15, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. de-w03-ore-crn (3x4 = 48x64, Class A)
# Braced cedar quarry hoist with wooden spoked drum lifting a slung stone block.
# ---------------------------------------------------------------------------
def make_ore_crn() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    st = R["straw"]
    cr = R["cream"]
    ch = R["cha"]
    sl = R["steel"]
    yl = R["yellow"]
    so = R["soil"]

    c.ellipse(24, 57, 19, 4, so[2])

    # Heavy timber ground sills & ballast counterweight stones at rear-left (y=50..58)
    c.rect(6, 54, 41, 57, wd[3])
    c.hline(6, 41, 54, cd[5])
    c.rect(8, 50, 14, 54, ch[4])
    c.hline(8, 14, 50, cr[4])

    # Vertical/angled A-frame rear mast & diagonal boom jib rising right-front (y=6..54)
    # Left main mast post (x=13..16, y=10..54)
    c.rect(13, 10, 16, 54, fw[3])
    c.vline(13, 10, 54, cd[5])
    # Diagonal crane jib extending from base (x=16, y=50) up to overhang head (x=34, y=7)
    c.thick_line(15, 48, 34, 7, 1, cd[4])
    c.line(14, 48, 33, 7, cd[6])
    # Horizontal top tie-beam & diagonal knee brace
    c.rect(12, 9, 35, 11, wd[4])
    c.hline(12, 35, 9, cd[5])
    c.line(16, 22, 25, 11, wd[3])

    # Wooden spoked windlass winch drum mounted on lower mast (x=9..21, y=39..47)
    c.rect(11, 41, 20, 45, st[3])  # coiled rope on drum
    c.hline(11, 20, 42, st[4])
    c.ellipse(10, 43, 3, 4, wd[4])  # spoked wooden wheel
    c.px(10, 43, yl[4])
    c.line(7, 40, 13, 46, cd[5])    # winch spokes
    c.line(7, 46, 13, 40, cd[5])

    # Top pulley sheave at jib head (x=32..36, y=6..12) & taut hoist ropes
    c.ellipse(34, 9, 2.5, 2.5, sl[3])
    c.px(34, 9, yl[4])
    c.line(17, 41, 33, 8, st[3])   # windlass haul cable up to jib head
    c.vline(34, 12, 24, st[4])     # vertical lift rope

    # Slung dressed golden sandstone block suspended mid-air (x=26..41, y=25..38)
    c.poly([(28, 25), (41, 25), (39, 28), (26, 28)], cr[5])
    c.rect(26, 29, 38, 38, cr[4])
    c.poly([(39, 28), (41, 25), (41, 35), (39, 38)], ch[4])
    c.hline(28, 41, 25, cr[6])
    # Rope slings wrapping block & meeting at iron hook (y=22..25)
    c.px(34, 23, sl[4])
    c.line(34, 23, 29, 28, st[4])
    c.line(34, 23, 37, 28, st[3])
    c.vline(29, 28, 38, st[4])
    c.vline(36, 28, 38, st[3])

    c.outline_silhouette(ink)
    c.px(34, 9, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. de-w03-ore-cry (2x3 = 32x48, Class A)
# Sharp cluster of glowing sunlit amber-gold desert crystals erupting from red rock.
# ---------------------------------------------------------------------------
def make_ore_cry() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    bk = R["brick"]
    ak = R["aka"]
    or_ = R["orange"]
    yl = R["yellow"]
    cr = R["cream"]

    # Red desert rock matrix base (y=34..44)
    c.ellipse(16, 42, 11, 3, bk[1])
    c.poly([(5, 42), (7, 36), (16, 34), (25, 36), (27, 42), (21, 44), (10, 44)], bk[3])
    c.poly([(7, 36), (16, 34), (19, 38), (9, 39)], ak[5])

    # Helper for faceted 3/4 hexagonal amber crystal prism
    def crystal(pts_left: list[tuple[float, float]], pts_right: list[tuple[float, float]], pts_tip: list[tuple[float, float]]) -> None:
        c.poly(pts_left, yl[4])
        c.poly(pts_right, or_[3])
        c.poly(pts_tip, yl[5])

    # Left angled amber spire (x=5..13, y=17..38)
    crystal(
        [(8, 38), (5, 22), (8, 21), (11, 37)],
        [(11, 37), (8, 21), (11, 22), (13, 37)],
        [(5, 22), (7, 16), (11, 22), (8, 21)],
    )
    # Right angled amber spire (x=19..27, y=15..38)
    crystal(
        [(19, 37), (21, 20), (24, 21), (22, 38)],
        [(22, 38), (24, 21), (27, 22), (24, 38)],
        [(21, 20), (25, 15), (27, 22), (24, 21)],
    )
    # Central towering master amber crystal prism (x=11..21, y=5..39)
    c.poly([(12, 39), (12, 12), (16, 13), (16, 39)], yl[4])   # bright sunlit left facet
    c.poly([(16, 39), (16, 13), (20, 12), (20, 39)], or_[3])  # deep warm amber right facet
    c.poly([(12, 12), (16, 5), (16, 13)], yl[5])              # top-left pyramid facet
    c.poly([(16, 5), (20, 12), (16, 13)], or_[4])             # top-right pyramid facet
    c.vline(16, 6, 38, yl[5])                                 # central refractive ridge!

    # Two smaller front crystal shards at base
    c.poly([(9, 41), (10, 31), (13, 33), (13, 41)], or_[4])
    c.vline(10, 32, 40, yl[5])
    c.poly([(18, 41), (20, 30), (23, 33), (22, 41)], or_[2])
    c.vline(20, 31, 40, yl[4])

    c.outline_silhouette(ink)
    # Dazzling sunlit specular glints AFTER outline
    c.px(16, 6, cr[6])
    c.px(13, 13, cr[6])
    c.px(7, 17, cr[6])
    c.px(24, 16, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. de-w03-ore-pck (2x2 = 32x32, Class B)
# Timber quarry rack holding bronze pickaxes, wooden mallets, and coiled hemp ropes.
# ---------------------------------------------------------------------------
def make_ore_pck() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["straw"]
    yl = R["yellow"]
    or_ = R["orange"]
    so = R["soil"]

    c.ellipse(16, 27, 12, 3, so[1])

    # Timber A-frame quarry tool rack (x=5..25, y=8..26)
    c.rect(6, 10, 8, 26, wd[3])
    c.vline(6, 10, 26, cd[5])
    c.rect(22, 10, 24, 26, wd[2])
    c.vline(22, 10, 26, cd[4])
    c.rect(5, 11, 25, 13, cd[4])  # top crossbar
    c.hline(5, 25, 11, cd[6])
    c.hline(7, 23, 22, wd[2])     # lower rail

    # Two bronze-headed quarry pickaxes resting upright against rack (x=8..19, y=6..26)
    # Pickaxe 1
    c.vline(11, 8, 26, cd[5])
    c.hline(8, 14, 8, or_[3])
    c.px(7, 9, yl[4])
    c.px(15, 9, or_[4])
    c.px(11, 8, yl[5])
    # Pickaxe 2
    c.vline(17, 9, 26, cd[4])
    c.hline(14, 20, 9, or_[3])
    c.px(13, 10, yl[4])
    c.px(21, 10, or_[4])
    c.px(17, 9, yl[5])

    # Heavy wooden mason's mallet leaning front-left (x=5..11, y=19..27)
    c.rect(5, 23, 9, 27, wd[4])
    c.hline(5, 9, 23, cd[5])
    c.line(7, 23, 9, 17, cd[6])

    # Coiled golden-straw hemp quarry rope on front-right (x=19..27, y=20..27)
    c.ellipse(23, 24, 4, 3, st[3])
    c.ellipse(23, 23, 3, 2, st[4])
    c.px(23, 23, st[1])  # hollow center of rope coil
    c.hline(21, 25, 22, st[5])

    c.outline_silhouette(ink)
    c.px(11, 8, yl[5])
    c.px(17, 9, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. de-w03-ore-slt (2x3 = 32x48, Class A)
# Crystalline pale-white salt-flat crust spire sparkling in bright sunlight.
# ---------------------------------------------------------------------------
def make_ore_slt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][1]  # slightly cooler violet-slate outline for dazzling white halite!
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    cr = R["cream"]
    ch = R["cha"]

    # encrusted white-gold desert salt pan base (y=36..44)
    c.ellipse(16, 41, 12, 3.5, ch[5])
    c.ellipse(16, 40, 10, 2.8, cr[5])
    c.ellipse(15, 40, 8, 2.0, wh[5])

    # Stepped cubic/columnar Halite Rock-Salt Crystal Spires (distinct from pointed quartz!)
    # Left stepped cubic salt column (x=6..13, y=20..40)
    c.rect(7, 22, 10, 40, wh[5])
    c.rect(11, 22, 13, 40, cw[3])
    c.poly([(8, 19), (14, 19), (13, 22), (7, 22)], wh[6])

    # Right stepped salt column (x=19..26, y=24..40)
    c.rect(19, 26, 22, 40, wh[4])
    c.rect(23, 26, 25, 40, cw[2])
    c.poly([(20, 23), (26, 23), (25, 26), (19, 26)], wh[5])

    # Central tall stepped halite salt monolith (x=11..21, y=6..41)
    c.rect(12, 9, 16, 41, wh[5])    # bright sunlit front-left face
    c.rect(17, 9, 20, 41, cw[3])    # cool shaded right face
    c.poly([(13, 6), (21, 6), (20, 9), (12, 9)], wh[6])  # crisp 3/4 cubic top crystal table!
    # Stepped hopper-crystal terraces & pale ice-blue salt refraction bands
    c.vline(16, 9, 40, wh[6])
    for sy in (14, 21, 29, 35):
        c.hline(12, 16, sy, wh[6])
        c.hline(17, 20, sy, gl[5])
    # Front-center low cubic salt crust block (x=13..19, y=32..42)
    c.rect(13, 33, 16, 42, wh[6])
    c.rect(17, 33, 19, 42, cw[4])
    c.hline(13, 19, 32, wh[6])

    c.outline_silhouette(ink)
    for gx, gy in ((14, 7), (12, 14), (8, 20), (21, 24), (14, 33)):
        c.px(gx, gy, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. de-w03-ore-crt (3x2 = 48x32, Class B)
# Sturdy wooden desert mine cart loaded high with blue lapis and glinting gold ore.
# ---------------------------------------------------------------------------
def make_ore_crt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    sl = R["steel"]
    bl = R["blue"]
    nv = R["navy"]
    yl = R["yellow"]
    so = R["soil"]

    # Short quarry track sleepers & rails on desert floor (y=25..28)
    c.ellipse(24, 27, 20, 2.5, so[1])
    for sx in range(7, 42, 6):
        c.rect(sx, 26, sx + 2, 28, wd[2])
    c.hline(5, 43, 26, sl[3])

    # Heaped Lapis Lazuli & Gold Ore mound brimming over top of cart (x=11..36, y=5..13)
    c.ellipse(23.5, 11, 12, 4.5, nv[2])
    # Chunky lapis boulders & gold ore nuggets in load
    for lx, ly, col in (
        (14, 9, bl[3]), (18, 7, bl[4]), (23, 6, yl[4]), (27, 7, bl[3]),
        (31, 9, yl[3]), (20, 10, yl[4]), (26, 10, bl[4]), (16, 11, bl[2]),
    ):
        c.ellipse(lx, ly, 2.5, 2.0, col)

    # 3/4 Trapezoidal timber & iron-strapped quarry cart body (x=8..39, y=11..23)
    c.hline(8, 37, 11, cd[6])  # front wooden lip
    c.poly([(8, 12), (37, 12), (34, 22), (11, 22)], fw[3])
    c.poly([(37, 12), (40, 9), (37, 19), (34, 22)], wd[2])  # right 3/4 end panel
    c.line(37, 11, 40, 8, cd[5])
    # Horizontal plank line & vertical iron reinforcement straps
    c.hline(10, 35, 17, wd[2])
    for ix in (14, 23, 31):
        c.vline(ix, 11, 22, sl[2])
        c.px(ix, 13, sl[4])
        c.px(ix, 20, sl[4])
    # Chassis beam
    c.rect(10, 22, 36, 23, wd[1])

    # Two heavy iron-rimmed quarry wheels (front left x=15, front right x=31, y=21..27)
    for wx in (15, 31):
        c.ellipse(wx, 24, 3.5, 3.5, sl[2])
        c.ellipse(wx, 24, 2.2, 2.2, fw[4])
        c.px(wx, 24, sl[4])

    c.outline_silhouette(ink)
    # Post-outline lapis & gold ore sparkles
    c.px(23, 6, yl[5])
    c.px(20, 9, yl[5])
    c.px(31, 8, yl[5])
    c.px(18, 7, bl[5])
    c.px(27, 9, bl[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w03-ore-lap", 3, 2, "Class B", make_ore_lap),
    ("de-w03-ore-trq", 3, 2, "Class B", make_ore_trq),
    ("de-w03-ore-gld", 3, 2, "Class B", make_ore_gld),
    ("de-w03-ore-sld", 4, 2, "Class B", make_ore_sld),
    ("de-w03-ore-blk", 3, 2, "Class B", make_ore_blk),
    ("de-w03-ore-crn", 3, 4, "Class A", make_ore_crn),
    ("de-w03-ore-cry", 2, 3, "Class A", make_ore_cry),
    ("de-w03-ore-pck", 2, 2, "Class B", make_ore_pck),
    ("de-w03-ore-slt", 2, 3, "Class A", make_ore_slt),
    ("de-w03-ore-crt", 3, 2, "Class B", make_ore_crt),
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
    cell_w, cell_h = 360, 372
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 20, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE03 Sun Pyramid & Ancient Ruins - Batch de03_b08 Desert Gems, Ore Veins & Quarry (4x QA | fable-city.json)",
        fill=(244, 234, 214, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(38, 31, 38, 255),
            outline=(86, 72, 78, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 268
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (54, 46, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(66, 56, 66, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(86, 74, 86, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(86, 74, 86, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(118, 102, 106, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 40, 48, 255), outline=(124, 108, 112, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 170, 162, 255))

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

    verify_against_catalog("de03_b08", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
