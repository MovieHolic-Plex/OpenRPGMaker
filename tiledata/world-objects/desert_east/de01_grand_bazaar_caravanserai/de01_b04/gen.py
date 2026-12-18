#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE01 batch de01_b04.

Slug: de01_grand_bazaar_caravanserai / Batch: de01_b04
Title: 실크로드 대상숙소(카라반세라이) 낙타 마구·화물·천막 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm top-left sunlight)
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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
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

    def diamond(self, cx: int, cy: int, rx: int, ry: int, col: RGBA) -> None:
        for dy in range(-ry, ry + 1):
            w_row = int(round(rx * (1.0 - abs(dy) / max(1, ry))))
            self.hline(cx - w_row, cx + w_row, cy + dy, col)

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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 72) -> None:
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
# 1. de-w01-crv-sad (3x3 = 48x48, Class A)
# Heavy timber rack cradling an ornate fringed crimson camel saddle and shaded howdah seat.
# ---------------------------------------------------------------------------
def make_crv_sad() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    rd = R["red"]
    yl = R["yellow"]
    tl = R["teal"]
    nv = R["navy"]
    cr = R["cream"]

    # Heavy A-frame timber saddle rack legs & cross-stretcher (y=24..43)
    c.line(12, 23, 7, 43, wd[4])
    c.line(13, 23, 8, 43, cd[4])
    c.line(14, 23, 9, 43, wd[2])
    c.line(35, 23, 40, 43, wd[3])
    c.line(34, 23, 39, 43, cd[3])
    c.line(33, 23, 38, 43, wd[2])
    # Rear rack legs for 3/4 depth
    c.line(15, 23, 12, 39, wd[2])
    c.line(32, 23, 35, 39, wd[2])
    c.hline(9, 38, 38, wd[3])
    c.hline(9, 38, 37, cd[4])
    # Main horizontal saddle beam
    c.rect(7, 22, 40, 25, wd[4])
    c.hline(7, 40, 22, cd[5])

    # Leather saddlebag resting on lower cross-stretcher
    c.rect(18, 34, 29, 39, R["cha"][4])
    c.hline(18, 29, 36, yl[4])

    # Ornate Persian Saddle Blanket draped over timber beam (x=13..34, y=21..35)
    c.rect(13, 22, 34, 34, rd[3])
    c.frame(14, 23, 33, 33, yl[4])
    c.rect(16, 25, 31, 31, nv[2])
    c.diamond(23, 28, 4, 2, tl[4])
    c.px(23, 28, yl[5])
    # Golden fringe tassels & hanging brass stirrup
    for fx in range(14, 34, 2):
        c.px(fx, 35, yl[4])
    c.vline(23, 33, 38, dw[3])
    c.ellipse_ring(23, 40, 2, 2, yl[4], 24)

    # Curved wooden camel saddle horns (pommel left x=11..13, cantle right x=34..36) & plush seat
    c.rect(14, 18, 33, 22, rd[4])
    c.ellipse(20, 19, 4, 2, tl[4])
    c.ellipse(27, 19, 4, 2, yl[4])
    c.poly([(11, 14), (13, 14), (14, 22), (10, 22)], cd[5])
    c.px(12, 13, yl[4])
    c.poly([(34, 14), (36, 14), (37, 22), (33, 22)], cd[4])
    c.px(35, 13, yl[4])

    # Shaded Howdah Canopy Columns & Domed Silk Pavilion Roof (x=11..36, y=3..18)
    for px0 in (13, 20, 27, 34):
        c.vline(px0, 10, 18, yl[3])
    # Tied-back crimson sheer howdah curtains
    c.poly([(13, 10), (17, 10), (14, 16)], rd[3])
    c.poly([(34, 10), (30, 10), (33, 16)], rd[2])
    # Domed crimson-and-gold silk howdah roof + brass spire finial
    c.poly([(15, 5), (32, 5), (36, 10), (11, 10)], rd[3])
    for sx in range(15, 33, 4):
        c.vline(sx, 5, 10, yl[4])
        c.vline(sx + 1, 6, 10, cr[5])
    c.hline(11, 36, 10, yl[4])
    c.rect(22, 3, 25, 4, yl[4])
    c.px(23, 2, yl[5])

    c.shadow_under(7, 40, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)
    c.px_if_opaque(23, 3, R["white"][6])
    c.px_if_opaque(12, 13, yl[5])
    c.px_if_opaque(35, 13, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. de-w01-crv-bal (3x2 = 48x32, Class B)
# Lashed caravan freight bales wrapped in patterned rugs, cedar spice boxes, and hemp rope.
# ---------------------------------------------------------------------------
def make_crv_bal() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    st = R["straw"]
    rd = R["red"]
    tl = R["teal"]
    yl = R["yellow"]

    # 1) Left Large Rug-and-Canvas Freight Bale (x=4..24, y=11..27)
    c.chamfer_rect_like = None
    c.poly([(6, 11), (22, 11), (24, 16), (4, 16)], cr[5])
    c.rect(4, 16, 24, 27, cr[3])
    c.hline(4, 24, 16, cr[4])
    # Patterned crimson-and-teal Persian rug peeking through center wrap
    c.rect(8, 12, 20, 26, rd[3])
    c.vline(10, 12, 26, yl[4])
    c.vline(18, 12, 26, yl[4])
    c.rect(12, 17, 16, 23, tl[3])
    # Criss-cross hemp rope lashings around bale
    for rx_rope in (7, 14, 21):
        c.vline(rx_rope, 11, 27, st[4])
    c.hline(4, 24, 20, st[4])
    c.hline(4, 24, 21, st[2])

    # 2) Right Brass-Strapped Cedar Spice Freight Crate (x=25..43, y=12..28)
    c.poly([(27, 12), (41, 12), (43, 17), (25, 17)], cd[5])
    c.rect(25, 17, 43, 28, cd[3])
    c.hline(25, 43, 17, cd[4])
    c.frame(26, 18, 42, 27, wd[3])
    # Diagonal crate brace, brass corners & crimson wax seal
    c.line(27, 19, 41, 26, cd[4])
    for bx, by in ((26, 18), (42, 18), (26, 27), (42, 27)):
        c.px(bx, by, yl[4])
    c.rect(33, 21, 35, 23, rd[3])

    # 3) Top Rolled Turquoise Carpet & Leather Parcel lashed across both (x=13..34, y=5..13)
    c.rect(14, 6, 31, 11, tl[3])
    c.hline(14, 31, 6, tl[5])
    c.vline(18, 6, 11, yl[4])
    c.vline(26, 6, 11, rd[3])
    c.ellipse(31, 8.5, 2, 2.5, cr[5])
    c.px(31, 9, tl[2])
    # Hemp tie straps holding top roll down
    c.vline(20, 6, 12, st[4])
    c.vline(28, 6, 13, st[4])

    c.shadow_under(4, 43, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)
    c.px_if_opaque(26, 18, yl[5])
    c.px_if_opaque(42, 18, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. de-w01-crv-trh (4x2 = 64x32, Class B)
# Long carved sandstone caravanserai watering trough filled with cool clear water.
# ---------------------------------------------------------------------------
def make_crv_trh() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    cr = R["cream"]
    st = R["stone"]
    gl = R["glass"]
    tl = R["teal"]
    yl = R["yellow"]

    # 3/4 Long carved sandstone basin top rim (y=7..17) & front carved elevation (y=18..28)
    c.poly([(6, 7), (57, 7), (60, 17), (3, 17)], cr[5])
    c.hline(6, 57, 7, cr[6])

    # Inner recessed stone lip & cool clear oasis water surface (x=7..56, y=9..15)
    c.poly([(8, 9), (55, 9), (57, 15), (6, 15)], st[3])
    c.poly([(8, 10), (55, 10), (56, 15), (7, 15)], gl[3])
    c.hline(9, 54, 11, tl[3])
    c.hline(8, 55, 12, gl[4])
    c.hline(8, 55, 13, gl[5])
    # Sparkling water surface ripples
    for wx, wy in ((15, 11), (24, 13), (35, 12), (46, 13), (51, 11)):
        c.hline(wx, wx + 3, wy, gl[6])

    # Raised sandstone water-spout pillar at left end with brass lion spout trickling water (x=5..11, y=4..14)
    c.rect(5, 4, 11, 13, cr[4])
    c.hline(5, 11, 4, cr[6])
    c.rect(10, 7, 12, 9, yl[4])
    c.vline(12, 9, 13, gl[6])  # Falling water stream + splash
    c.hline(11, 13, 13, R["white"][6])

    # Front carved sandstone facade with Moorish relief panels & turquoise tile inlays
    c.rect(4, 18, 59, 26, cr[3])
    c.hline(3, 60, 17, cr[4])
    c.hline(4, 59, 26, st[2])
    # Stepped corner & center sandstone feet
    for fx in (4, 29, 54):
        c.rect(fx, 26, fx + 5, 28, cr[2])
    # Recessed decorative arches along front face
    for ax in (10, 22, 34, 46):
        c.rect(ax, 20, ax + 7, 24, cr[2])
        c.hline(ax + 1, ax + 6, 19, cr[2])
        c.rect(ax + 2, 21, ax + 5, 23, tl[3])
        c.px(ax + 3, 21, tl[5])

    c.shadow_under(4, 59, 28, 29, st[1])
    c.outline_silhouette(ink)
    c.px_if_opaque(11, 8, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. de-w01-crv-hit (3x2 = 48x32, Class B)
# Row of sandstone hitching piers fitted with iron tie-rings and braided colorful lead ropes.
# ---------------------------------------------------------------------------
def make_crv_hit() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    cr = R["cream"]
    st_stone = R["stone"]
    st_steel = R["steel"]
    wd = R["wood"]
    cd = R["cedar"]
    rd = R["red"]
    tl = R["teal"]
    yl = R["yellow"]

    # Heavy horizontal cedar hitching rails linking the 3 sandstone piers (y=11..14)
    c.rect(8, 11, 39, 13, wd[3])
    c.hline(8, 39, 11, cd[5])

    # Three carved sandstone hitching piers (left x=5..11, center x=20..26, right x=35..41)
    piers = [
        (5, rd),
        (20, tl),
        (35, yl),
    ]
    for px0, rope_r in piers:
        # Beveled sandstone plinth base (y=24..28)
        c.rect(px0 - 1, 24, px0 + 7, 28, cr[3])
        c.hline(px0 - 1, px0 + 7, 24, cr[5])
        # Pier shaft (y=8..23)
        c.rect(px0, 8, px0 + 6, 23, cr[4])
        c.vline(px0, 8, 23, cr[5])
        c.vline(px0 + 6, 8, 23, cr[2])
        # Stepped Moorish dome cap (y=4..7)
        c.rect(px0 + 1, 6, px0 + 5, 7, cr[5])
        c.rect(px0 + 2, 4, px0 + 4, 5, cr[6])
        c.hline(px0, px0 + 6, 9, tl[3])  # Glazed tile collar

        # Wrought-iron mount plate & circular tie-ring on front face (y=13..18)
        cx = px0 + 3
        c.rect(cx - 1, 13, cx + 1, 15, st_steel[2])
        c.ellipse_ring(cx, 16, 2, 2, st_steel[4], 20)

        # Braided colorful camel lead rope looped from ring & trailing down with gold tassel
        c.line(cx, 18, cx + 3, 25, rope_r[3])
        c.line(cx - 1, 18, cx - 2, 24, R["straw"][4])
        c.px(cx + 3, 26, yl[4])

    c.shadow_under(4, 43, 28, 29, st_stone[1])
    c.outline_silhouette(ink)
    for px0, _ in piers:
        c.px_if_opaque(px0 + 2, 15, st_steel[6])
    return c


# ---------------------------------------------------------------------------
# 5. de-w01-crv-wgn (4x3 = 64x48, Class A)
# Tall spoked desert caravan supply wagon topped with cream-and-ochre canvas hoop canopy.
# ---------------------------------------------------------------------------
def make_crv_wgn() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    rt = R["rooftile"]
    tl = R["teal"]
    rd = R["red"]
    yl = R["yellow"]
    st = R["steel"]

    # Partial far-side wheels peeking slightly higher behind axle for 3/4 depth
    c.ellipse_ring(20, 33, 5, 5, wd[2], 32)
    c.ellipse_ring(46, 33, 4.5, 4.5, wd[2], 32)

    # Arched Cream-and-Ochre Hoop Canvas Canopy Top (x=7..51, y=4..24)
    # 5 ribbed canvas hoop bays from left (rear) to right (front opening)
    for x in range(8, 49):
        bay = ((x - 8) // 8) % 2
        ramp = cr if bay == 0 else rt
        # Arch top profile curving slightly in 3/4
        arch_top = 4 + int(1.5 * math.sin((x - 8) / 40.0 * math.pi) * -1 + 1.5)
        for y in range(arch_top, 24):
            t = (y - arch_top) / max(1, 23 - arch_top)
            if t < 0.25:
                shade = min(len(ramp) - 1, 6 if ramp is cr else 5)
            elif t < 0.65:
                shade = 5 if ramp is cr else 4
            else:
                shade = 3
            c.px(x, y, ramp[shade])
        # Bentwood hoop rib seam lines
        if (x - 8) % 8 == 0:
            c.vline(x, arch_top, 23, cd[3])

    # Open front arched canvas mouth on right (x=45..52, y=7..23) revealing cargo chests & hanging brass lantern
    c.ellipse(48, 15, 3.5, 8, dw[1])
    c.rect(45, 16, 51, 23, dw[1])
    c.ellipse_ring(48, 15, 3.8, 8.2, cd[5], 40)
    # Cargo crates inside wagon mouth + hanging brass lantern
    c.rect(46, 18, 50, 22, cd[3])
    c.hline(46, 50, 19, rd[3])
    c.vline(48, 9, 11, yl[3])
    c.rect(47, 12, 49, 14, yl[4])

    # Sturdy 3/4 Carved Cedar Wagon Box Body (x=6..53, y=23..33)
    c.rect(6, 23, 53, 33, wd[3])
    c.hline(6, 53, 23, cd[5])
    c.hline(6, 53, 33, dw[2])
    # Painted Silk Road decorative teal & crimson trim band along wagon side
    c.rect(8, 26, 51, 29, tl[2])
    for sx in range(10, 50, 6):
        c.px(sx, 27, yl[4])
        c.px(sx + 3, 28, rd[4])
    # Vertical side stake ribs & strapped wooden water barrel on side (x=27..32, y=25..31)
    for rx_rib in (12, 20, 36, 44):
        c.vline(rx_rib, 24, 32, cd[4])
    c.ellipse(29.5, 28, 3, 3.5, cd[4])
    c.vline(28, 25, 31, st[3])
    c.vline(31, 25, 31, st[3])

    # Twin projecting wooden draft shafts extending right (x=53..61, y=29..33)
    c.line(53, 29, 60, 28, wd[3])
    c.line(53, 32, 61, 31, cd[4])
    c.line(53, 33, 61, 32, wd[2])

    # Foreground Spoked Caravan Wheels (rear left cx=16, cy=36, r=7; front right cx=42, cy=36, r=6.5)
    for wcx, wcy, wr in ((16, 36, 7.0), (42, 36, 6.5)):
        c.ellipse(wcx, wcy, wr, wr, st[2])
        c.ellipse(wcx, wcy, wr - 1.2, wr - 1.2, wd[4])
        c.ellipse(wcx, wcy, wr - 2.4, wr - 2.4, dw[1])
        ri = int(wr - 1)
        c.hline(wcx - ri, wcx + ri, wcy, cd[4])
        c.vline(wcx, wcy - ri, wcy + ri, cd[4])
        d_sp = int(ri * 0.7)
        c.line(wcx - d_sp, wcy - d_sp, wcx + d_sp, wcy + d_sp, cd[3])
        c.line(wcx - d_sp, wcy + d_sp, wcx + d_sp, wcy - d_sp, cd[3])
        c.rect(wcx - 1, wcy - 1, wcx + 1, wcy + 1, yl[3])

    c.shadow_under(8, 50, 43, 44, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline lantern glow & wheel hub glints
    c.px_if_opaque(48, 13, R["white"][6])
    c.px_if_opaque(16, 35, yl[5])
    c.px_if_opaque(42, 35, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. de-w01-crv-wat (2x2 = 32x32, Class B)
# Timber tripod frame hanging plump stitched goatskin waterskins beside clay cooling jugs.
# ---------------------------------------------------------------------------
def make_crv_wat() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    cr = R["cream"]
    br = R["brick"]
    tl = R["teal"]
    rd = R["red"]
    st = R["straw"]

    # Timber tripod poles meeting at lashed apex (cx=12, cy=4)
    c.line(12, 4, 15, 25, wd[2])  # Rear leg
    c.line(12, 3, 4, 28, cd[4])   # Left front leg
    c.line(13, 3, 5, 28, wd[3])
    c.line(12, 3, 20, 28, cd[3])  # Right front leg
    c.line(11, 3, 19, 28, wd[2])
    # Hemp rope lashing at tripod crown
    c.rect(11, 4, 13, 6, st[4])

    # Plump stitched goatskin waterskin suspended from tripod center (x=8..15, y=9..23)
    c.vline(12, 7, 10, rd[3])  # Crimson suspension cord
    c.rect(11, 10, 13, 12, cd[5])  # Wooden spout plug
    c.ellipse(11.5, 17.5, 3.8, 5.2, ch[3])
    c.ellipse(10.8, 16.5, 2.5, 3.8, ch[4])
    # Leather cross-stitching along right seam
    for sy in range(14, 22, 2):
        c.px(14, sy, st[4])

    # Pair of porous clay evaporative water cooling jugs on right (x=18..28, y=12..28)
    # Rear taller cream clay jug with turquoise glazed neck
    c.ellipse(24, 21, 3.8, 5.0, cr[4])
    c.ellipse(23, 20, 2.5, 3.5, cr[5])
    c.rect(23, 13, 25, 16, tl[3])
    c.hline(23, 25, 12, cd[4])  # Cork stopper
    # Foreground terracotta cooling jug
    c.ellipse(20, 24, 3.5, 4.0, br[4])
    c.ellipse(19, 23, 2.2, 2.6, br[5])
    c.rect(19, 18, 21, 20, tl[4])
    c.px(20, 17, cd[5])

    c.shadow_under(4, 28, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)
    c.px_if_opaque(10, 15, ch[5])
    c.px_if_opaque(23, 14, tl[5])
    return c


# ---------------------------------------------------------------------------
# 7. de-w01-crv-fed (3x2 = 48x32, Class B)
# Adobe-walled manger stuffed with golden barley straw and scattered dates.
# ---------------------------------------------------------------------------
def make_crv_fed() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    st = R["straw"]
    yl = R["yellow"]
    og = R["orange"]
    mp = R["maple"]

    # 3/4 Adobe-and-timber manger box (top trough plane y=8..17, front wall y=18..28)
    c.poly([(5, 8), (42, 8), (45, 17), (2, 17)], cr[4])
    c.rect(3, 18, 44, 28, cr[3])
    c.hline(3, 44, 18, cr[5])
    c.hline(3, 44, 27, R["stone"][2])

    # Cedar corner reinforcement posts & front wooden feeder grill bars
    for px0 in (3, 30, 42):
        c.rect(px0, 16, px0 + 2, 28, wd[3])
        c.vline(px0, 16, 28, cd[4])
    c.rect(7, 20, 28, 25, wd[1])
    for gx in range(9, 28, 4):
        c.vline(gx, 20, 25, cd[4])
        # Golden straw wisps poking out between front wooden slats!
        c.px(gx + 1, 23, yl[4])
        c.px(gx + 2, 24, st[4])

    # Heaped Golden Barley Straw filling left/main manger compartment (x=6..30, y=6..16)
    c.ellipse(18, 12, 12, 5, st[3])
    c.ellipse(17, 11, 10, 4, yl[3])
    for sy in range(7, 16):
        for sx in range(7, 29):
            if c.buf[sy, sx, 3] == 255 and (sx * 5 + sy * 9) % 4 == 0:
                c.px(sx, sy, yl[5] if (sx + sy) % 2 == 0 else st[4])
    # Crisp straw stalks jutting slightly at top
    for tx in (11, 15, 19, 23, 26):
        c.line(tx, 8, tx + 2, 6, yl[4])

    # Right feed compartment brimming with sweet amber-brown desert dates (x=32..42, y=10..16)
    c.rect(32, 10, 41, 16, wd[2])
    for dx0, dy0 in ((33, 11), (36, 11), (39, 11), (34, 13), (37, 13), (40, 13), (33, 15), (37, 15)):
        c.hline(dx0, dx0 + 1, dy0, og[3])
        c.px(dx0, dy0, og[4])
        c.px(dx0 + 1, dy0, mp[2])

    c.shadow_under(3, 44, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 8. de-w01-crv-map (3x2 = 48x32, Class B)
# Caravan master's low brass-inlaid table spread with rolled desert route maps and compass.
# ---------------------------------------------------------------------------
def make_crv_map() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    yl = R["yellow"]
    rd = R["red"]
    tl = R["teal"]
    bl = R["blue"]

    # 3/4 Brass-inlaid dark cedar Caravan Master Table (top y=7..19, Moorish arched front y=20..28)
    c.poly([(5, 7), (42, 7), (45, 19), (2, 19)], wd[3])
    c.hline(5, 42, 7, cd[5])
    # Brass corner inlays along tabletop perimeter
    for bx, by in ((5, 8), (42, 8), (3, 18), (44, 18)):
        c.rect(bx, by, bx + 1, by + 1, yl[4])

    c.rect(3, 20, 44, 24, dw[3])
    c.hline(3, 44, 20, yl[3])
    # Carved Moorish arches along lower apron & sturdy corner legs
    for ax in (11, 23, 35):
        c.ellipse(ax, 24, 3.5, 2.0, dw[1])
    c.rect(4, 23, 7, 28, wd[3])
    c.rect(40, 23, 43, 28, wd[2])

    # Unrolled Silk Road Oasis Route Parchment Map across center of table (x=11..35, y=8..18)
    c.poly([(13, 9), (33, 9), (35, 17), (11, 17)], cr[5])
    # Rolled scroll cylinders on left & right edges of parchment
    c.vline(12, 9, 17, cr[6])
    c.vline(11, 10, 17, cr[3])
    c.vline(34, 9, 17, cr[6])
    c.vline(35, 10, 17, cr[3])
    # Drawn desert mountain peaks, blue oasis pool, and dotted crimson caravan route!
    c.poly([(16, 12), (18, 10), (20, 12)], cd[4])
    c.poly([(20, 12), (22, 10), (24, 12)], cd[3])
    c.rect(26, 13, 28, 14, tl[4])  # Oasis symbol
    for rx_p, ry_p in ((14, 15), (17, 14), (20, 15), (23, 14), (26, 14), (30, 12), (32, 11)):
        c.px(rx_p, ry_p, rd[3])

    # Extra rolled scroll tubes tied with crimson ribbon at top-left (x=6..10, y=9..14)
    c.rect(6, 9, 10, 10, cr[5])
    c.px(8, 9, rd[3])
    c.rect(5, 12, 9, 13, cr[4])
    c.px(7, 12, tl[3])
    # Cobalt inkpot & reed pen at front-left (x=6..8, y=15..17)
    c.rect(6, 15, 8, 17, bl[3])
    c.line(8, 15, 10, 12, cd[6])

    # Gleaming Brass Navigator's Compass on right side of table (cx=39, cy=14, r=3)
    c.ellipse(39, 14, 3.0, 2.4, yl[3])
    c.ellipse(39, 14, 2.0, 1.4, cr[6])
    c.px(39, 14, rd[3])  # Compass needle

    c.shadow_under(4, 43, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline brass compass & table corner glints
    c.px_if_opaque(38, 13, yl[5])
    c.px_if_opaque(5, 8, yl[5])
    c.px_if_opaque(42, 8, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. de-w01-crv-chs (2x2 = 32x32, Class B)
# Sturdy dark cedar caravan strongbox studded with decorative brass dome nails and padlock.
# ---------------------------------------------------------------------------
def make_crv_chs() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["steel"]

    # 3/4 Dark Cedar Strongbox: domed/beveled top lid (y=7..14), front body (y=15..27)
    c.poly([(6, 7), (25, 7), (27, 14), (4, 14)], wd[3])
    c.hline(6, 25, 7, cd[4])
    c.rect(4, 15, 27, 27, dw[3])
    c.hline(4, 27, 15, dw[1])
    # Brass corner feet
    c.rect(4, 26, 7, 28, og[3])
    c.rect(24, 26, 27, 28, og[3])

    # Three heavy wrought-iron & brass binding straps running over lid and down front
    for sx_top, sx_bot in ((6, 5), (15, 15), (24, 25)):
        c.line(sx_top, 7, sx_bot, 14, st[3])
        c.line(sx_top + 1, 7, sx_bot + 1, 14, st[2])
        c.rect(sx_bot, 15, sx_bot + 1, 26, st[2])

    # Decorative rows & rosettes of brass dome nails across dark cedar panels
    stud_coords = [
        (9, 10), (12, 10), (19, 10), (22, 10),
        (9, 18), (11, 18), (10, 20), (9, 22), (11, 22),
        (20, 18), (22, 18), (21, 20), (20, 22), (22, 22),
    ]
    for nx, ny in stud_coords:
        c.px(nx, ny, yl[4])

    # Central Brass Shield Escutcheon & Heavy Hanging Padlock (x=14..17, y=14..22)
    c.rect(14, 14, 17, 18, yl[3])
    c.rect(14, 19, 17, 22, yl[4])
    c.px(15, 20, dw[1])  # Keyhole

    # Side iron carry rings
    c.vline(3, 18, 21, st[3])
    c.vline(28, 18, 21, st[2])

    c.shadow_under(4, 27, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline gleaming brass nailhead & padlock glints
    c.px_if_opaque(14, 19, R["white"][6])
    c.px_if_opaque(15, 19, yl[5])
    c.px_if_opaque(10, 20, yl[5])
    c.px_if_opaque(21, 20, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. de-w01-crv-lnt (2x3 = 32x48, Class A)
# Tall wrought-iron courtyard brazier lantern illuminating caravan unloadings at dusk.
# ---------------------------------------------------------------------------
def make_crv_lnt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    st = R["steel"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    tl = R["teal"]

    # Stepped octagonal sandstone courtyard pedestal base (x=8..23, y=36..44)
    c.rect(8, 41, 23, 44, cr[3])
    c.hline(8, 23, 41, cr[5])
    c.rect(10, 37, 21, 40, cr[4])
    c.rect(12, 38, 19, 39, tl[3])

    # Sturdy wrought-iron central shaft & twin decorative S-scroll side struts (y=18..36)
    c.rect(14, 18, 17, 36, st[2])
    c.vline(14, 18, 36, st[4])
    # Iron collar rings
    for cy_ring in (22, 29, 35):
        c.hline(13, 18, cy_ring, yl[3])
    # Twin scroll buttresses near base & under brazier bowl
    c.line(14, 29, 10, 36, st[3])
    c.line(17, 29, 21, 36, st[2])
    c.line(14, 21, 10, 16, st[3])
    c.line(17, 21, 21, 16, st[2])

    # Wrought-Iron Courtyard Brazier Lantern Cage (x=9..22, y=6..18)
    # Flared lower fire bowl
    c.poly([(9, 15), (22, 15), (19, 18), (12, 18)], st[3])
    # Blazing amber-orange fire & glowing lantern glass inside iron ribs (x=10..21, y=8..15)
    c.rect(10, 8, 21, 14, rd[3])
    c.rect(11, 9, 20, 14, og[4])
    c.ellipse(15.5, 12, 3.2, 2.5, yl[4])
    # Vertical wrought-iron cage bars
    for bx in (10, 14, 17, 21):
        c.vline(bx, 8, 15, st[2])

    # Pointed Moorish Iron-and-Brass Dome Cap + Crescent/Spire Finial (y=2..8)
    c.hline(8, 23, 8, st[4])
    c.poly([(11, 5), (20, 5), (22, 7), (9, 7)], st[3])
    c.hline(12, 19, 5, yl[3])
    c.rect(15, 2, 16, 4, yl[4])

    c.shadow_under(8, 23, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline blazing fire & brass finial glints
    c.px_if_opaque(15, 12, R["white"][6])
    c.px_if_opaque(16, 11, yl[5])
    c.px_if_opaque(15, 13, yl[5])
    c.px_if_opaque(15, 2, yl[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w01-crv-sad", 3, 3, "Class A", make_crv_sad),
    ("de-w01-crv-bal", 3, 2, "Class B", make_crv_bal),
    ("de-w01-crv-trh", 4, 2, "Class B", make_crv_trh),
    ("de-w01-crv-hit", 3, 2, "Class B", make_crv_hit),
    ("de-w01-crv-wgn", 4, 3, "Class A", make_crv_wgn),
    ("de-w01-crv-wat", 2, 2, "Class B", make_crv_wat),
    ("de-w01-crv-fed", 3, 2, "Class B", make_crv_fed),
    ("de-w01-crv-map", 3, 2, "Class B", make_crv_map),
    ("de-w01-crv-chs", 2, 2, "Class B", make_crv_chs),
    ("de-w01-crv-lnt", 2, 3, "Class A", make_crv_lnt),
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
    cell_w, cell_h = 320, 368
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 19, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE01 Grand Bazaar & Caravanserai - Batch de01_b04 Camel Tack, Cargo & Wagons (4x QA | fable-city.json)",
        fill=(244, 234, 216, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 29, 38, 255),
            outline=(86, 70, 78, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 260
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 44, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(62, 53, 64, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 70, 84, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 70, 84, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(116, 98, 106, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 40, 50, 255), outline=(122, 102, 110, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 168, 160, 255))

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

    verify_against_catalog("de01_b04", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
