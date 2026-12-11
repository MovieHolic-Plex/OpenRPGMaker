#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI04 batch si04_b01.

Slug: si04_sky_citadel_alchemy / Batch: si04_b01
Title: 에테르 연금 공방·부유석 정제기·증류 플라스크·수정로 (10)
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
# 1. si-w04-alc-ref (3x4 = 48x64, Class A)
# Tall gleaming brass-and-glass alchemical column distilling luminous cyan liquid aether.
# ---------------------------------------------------------------------------
def make_alc_ref() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    gl = R["glass"]
    tl = R["teal"]
    ak = R["aka"]
    st = R["stone"]

    # Octagonal white-marble & gilded-brass pedestal base (y=46..60)
    c.chamfer_rect(6, 54, 41, 60, 3, st[2])
    c.chamfer_rect(7, 47, 40, 58, 3, wh[3])
    c.chamfer_rect(8, 46, 39, 52, 3, wh[5])
    c.hline(10, 34, 47, wh[6])
    c.hline(9, 38, 53, cw[2])
    c.hline(8, 39, 58, ch[3])
    # Brass corner claws / feet
    for fx in (7, 37):
        c.rect(fx, 56, fx + 3, 60, ch[4])
        c.px(fx + 1, 56, ch[7])
        c.px(fx + 1, 57, og[4])

    # Brass manifold collar sitting on marble top (x=11..30, y=42..48)
    c.ellipse(20.5, 46.0, 9.5, 3.0, ch[4])
    c.ellipse(20.5, 44.5, 8.5, 2.5, ch[6])
    c.hline(14, 26, 44, ch[7])

    # Front pressure dial & brass valve wheel on base (x=13..27, y=50..57)
    c.rect(13, 50, 19, 56, ch[3])
    c.rect(14, 51, 18, 55, wh[5])
    c.px(16, 53, ink[1])
    c.px(17, 52, ak[4])
    # Valve wheel
    c.ellipse(24.0, 53.0, 2.5, 2.5, ak[4])
    c.px(24, 53, ch[7])

    # Main vertical cylindrical glass distillation column (x=13..28, y=13..44)
    for y in range(13, 45):
        for x in range(13, 29):
            dx = (x - 20.5) / 7.5
            # Deep glass edges, bright cyan core
            if abs(dx) > 0.8:
                col = gl[2]
            elif dx < -0.3:
                col = tl[4] if y > 18 else gl[5]
            elif dx < 0.35:
                col = tl[3] if y > 18 else gl[4]
            else:
                col = gl[3] if y > 18 else gl[2]
            c.px(x, y, col)

    # Top meniscus of liquid aether inside column (y=18)
    c.ellipse(20.5, 18.0, 6.5, 1.8, tl[5])
    c.hline(16, 24, 18, wh[6])

    # Internal perforated brass fractionation plates (3/4 ellipses)
    for py in (23, 29, 35, 41):
        c.ellipse(20.5, float(py), 6.8, 1.6, ch[5])
        c.hline(15, 25, py, ch[7])
        c.hline(16, 25, py + 1, ch[3])

    # Exterior vertical brass tie-rods flanking glass column
    for rx in (11, 30):
        c.vline(rx, 12, 46, ch[5])
        c.vline(rx + (1 if rx == 11 else -1), 12, 46, ch[3])

    # Domed gleaming brass reflux head & finial (y=3..14)
    c.ellipse(20.5, 11.5, 8.5, 4.5, ch[5])
    c.ellipse(20.5, 9.5, 6.5, 3.5, ch[6])
    c.ellipse(20.5, 8.5, 4.0, 2.0, yl[4])
    c.hline(12, 29, 13, ch[3])
    c.hline(13, 27, 12, ch[7])
    # Top finial spire
    c.vline(20, 3, 6, ch[6])
    c.vline(21, 4, 6, ch[4])
    c.px(20, 2, yl[5])

    # Swan-neck copper condenser pipe arching right into spiral cooling coil (x=28..39, y=7..43)
    c.hline(27, 35, 8, ak[5])
    c.hline(27, 36, 9, ak[3])
    c.vline(36, 9, 15, ak[5])
    c.vline(37, 10, 15, ak[3])
    # Glass condenser jacket with spiral copper coil inside (x=33..40, y=15..38)
    c.rect(33, 15, 40, 37, gl[3])
    c.vline(34, 15, 37, gl[5])
    c.hline(33, 40, 15, ch[6])
    c.hline(33, 40, 37, ch[5])
    for sy in range(18, 36, 4):
        c.line(34, sy, 39, sy + 2, ak[6])
        c.line(34, sy + 1, 39, sy + 3, ak[4])
    # Drip tube into collection flask
    c.vline(36, 38, 43, ch[5])

    # Glowing round collection flask on right side of pedestal (x=31..42, y=42..54)
    c.ellipse(36.5, 48.5, 5.2, 4.8, gl[3])
    c.ellipse(36.5, 49.5, 4.2, 3.5, tl[4])
    c.ellipse(36.5, 47.5, 4.0, 1.3, tl[5])
    c.rect(35, 42, 38, 44, ch[6])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(23.5, 60.5, 18.0, 2.5, st[1])

    # Post-outline luminous glass speculars & rising cyan bubbles
    c.vline(15, 14, 42, wh[6])
    c.vline(16, 15, 41, gl[6])
    for bx, by in ((18, 39), (23, 37), (19, 32), (22, 26), (18, 21), (35, 50), (38, 49)):
        c.px(bx, by, wh[6])
        c.px(bx, by + 1, tl[5])
    c.px(34, 47, wh[6])
    c.px(34, 48, wh[6])
    c.px(16, 8, yl[5])
    c.px(17, 7, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. si-w04-alc-tbl (4x2 = 64x32, Class B)
# White-marble alchemy bench crowded with coiled glass retorts, glowing cyan vials, and scales.
# ---------------------------------------------------------------------------
def make_alc_tbl() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    gl = R["glass"]
    tl = R["teal"]
    pk = R["pink"]
    bl = R["blue"]
    cd = R["cedar"]
    ak = R["aka"]
    st = R["stone"]

    # Marble & cedar base cabinet + 4 legs (y=19..29)
    c.rect(5, 19, 58, 26, cw[2])
    c.rect(6, 20, 57, 25, wh[3])
    # Three recessed drawer panels with gilded pulls
    for dx in (9, 25, 41):
        c.rect(dx, 21, dx + 12, 24, cw[1])
        c.rect(dx + 1, 21, dx + 11, 23, wh[4])
        c.hline(dx + 5, dx + 7, 22, ch[6])
    # 4 carved white-marble & brass legs
    for lx in (5, 21, 39, 55):
        c.rect(lx, 20, lx + 3, 29, wh[2])
        c.vline(lx + 1, 20, 27, wh[5])
        c.rect(lx, 28, lx + 3, 29, ch[5])
        c.px(lx + 1, 28, ch[7])

    # Broad 3/4 white-marble tabletop slab (x=3..60, y=9..19)
    c.chamfer_rect(3, 9, 60, 19, 1, wh[5])
    c.hline(4, 59, 9, wh[6])
    c.hline(4, 59, 10, wh[6])
    # Subtle cool marble veining
    c.line(12, 11, 18, 15, cw[3])
    c.line(35, 10, 41, 16, cw[3])
    # Front slab thickness & gilded brass trim moulding (y=17..19)
    c.hline(3, 60, 17, wh[3])
    c.hline(3, 60, 18, ch[6])
    c.hline(4, 59, 19, ch[3])

    # LEFT STATION (x=7..23): Brass burner + glowing retort + coiled glass condenser + beaker
    # Brass spirit burner
    c.rect(8, 12, 13, 15, ch[5])
    c.hline(9, 12, 12, ch[7])
    c.px(10, 10, tl[5])
    c.px(11, 11, og[5])
    # Round retort bulb above burner (y=4..10)
    c.ellipse(10.5, 7.0, 3.5, 3.2, gl[3])
    c.ellipse(10.5, 8.0, 2.5, 2.0, tl[4])
    # Swan neck & coiled condenser leading right (x=13..21)
    c.line(13, 5, 19, 8, gl[5])
    c.line(14, 6, 19, 9, tl[4])
    for cx_coil in (16, 18):
        c.vline(cx_coil, 7, 11, gl[6])
    # Receiving beaker (x=19..23, y=10..15)
    c.rect(19, 10, 23, 15, gl[3])
    c.rect(20, 12, 22, 14, tl[4])
    c.hline(19, 23, 10, gl[6])

    # CENTER STATION (x=25..41): Open alchemy codex + cedar rack of glowing multi-color vials
    # Vial rack at rear of table (x=26..39, y=4..12)
    c.rect(26, 7, 39, 12, cd[2])
    c.hline(26, 39, 7, cd[5])
    c.hline(26, 39, 11, cd[4])
    vial_specs = [
        (28, tl[4], tl[5]),
        (31, og[4], yl[5]),
        (34, pk[3], pk[5]),
        (37, bl[4], bl[5]),
    ]
    for vx, c_mid, c_hi in vial_specs:
        c.vline(vx, 3, 10, c_mid)
        c.vline(vx + 1, 4, 10, c_hi)
        c.px(vx, 2, ch[5])  # cork

    # Open parchment codex at front-center (x=26..37, y=13..16)
    c.rect(26, 13, 37, 16, cr[5])
    c.hline(27, 36, 13, wh[6])
    c.vline(31, 13, 16, cd[3])
    c.px(28, 14, bl[3])
    c.px(29, 15, tl[3])
    c.px(34, 14, ak[4])

    # RIGHT STATION (x=43..57): Delicate golden balance scale + stoppered azure reagent jar
    # Balance base & pillar
    c.rect(47, 14, 51, 15, ch[5])
    c.vline(49, 4, 14, ch[6])
    c.px(49, 3, yl[5])
    c.hline(44, 54, 5, ch[7])
    # Suspended left & right pans
    for px_pan in (44, 54):
        c.vline(px_pan, 6, 10, ch[4])
        c.hline(px_pan - 2, px_pan + 2, 11, ch[6])
        c.hline(px_pan - 1, px_pan + 1, 12, ch[4])
    # Glowing cyan crystal shards on left pan, gold weight on right pan
    c.px(44, 10, tl[5])
    c.px(45, 10, wh[6])
    c.px(54, 10, yl[5])

    # Reagent jar on far right (x=55..58, y=9..14)
    c.rect(56, 10, 58, 14, bl[3])
    c.vline(56, 10, 13, bl[5])
    c.px(57, 9, ch[6])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(31.5, 29.5, 27.0, 2.0, st[1])

    # Post-outline highlights on glassware & crystals
    c.px(9, 6, wh[6])
    c.px(10, 8, tl[5])
    c.px(20, 12, wh[6])
    c.px(28, 5, wh[6])
    c.px(31, 5, wh[6])
    c.px(34, 5, wh[6])
    c.px(37, 5, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. si-w04-alc-frn (3x3 = 48x48, Class A)
# Domed white-ceramic and brass furnace glowing vibrant cyan-gold through crystal sight glass.
# ---------------------------------------------------------------------------
def make_alc_frn() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    st = R["stone"]
    ak = R["aka"]

    # Heavy octagonal stone & brass hearth base (y=34..44)
    c.chamfer_rect(5, 35, 42, 44, 3, st[2])
    c.chamfer_rect(6, 34, 41, 41, 3, cw[3])
    c.hline(9, 38, 34, wh[5])
    # Brass corner feet & ash grate
    for fx in (7, 37):
        c.rect(fx, 41, fx + 3, 44, ch[4])
        c.px(fx + 1, 41, ch[7])
    c.rect(18, 39, 29, 43, ch[3])
    for gx in range(20, 28, 2):
        c.vline(gx, 40, 42, og[4])

    # Cylindrical white-ceramic kiln body (x=9..38, y=15..36)
    for y in range(15, 37):
        for x in range(9, 39):
            dx = (x - 23.5) / 15.0
            if dx < -0.55:
                col = wh[4]
            elif dx < -0.1:
                col = wh[6]
            elif dx < 0.35:
                col = wh[5]
            elif dx < 0.7:
                col = cw[3]
            else:
                col = cw[1]
            c.px(x, y, col)
    # Ceramic block seam lines
    for sy in (22, 29):
        c.hline(10, 37, sy, cw[2])

    # Domed white-ceramic crown (x=10..37, y=7..16)
    c.ellipse(23.5, 15.0, 14.5, 7.5, wh[5])
    c.ellipse(21.5, 13.0, 10.5, 5.0, wh[6])
    # Right-side dome shading
    for y in range(9, 16):
        for x in range(29, 38):
            if c.get_alpha(x, y) == 255:
                c.px(x, y, cw[3] if x < 34 else cw[1])

    # Top brass chimney collar with glowing cyan-gold flue interior (x=18..29, y=2..8)
    c.rect(19, 4, 28, 8, ch[4])
    c.vline(20, 4, 8, ch[6])
    c.ellipse(23.5, 4.0, 4.8, 2.0, ch[6])
    c.ellipse(23.5, 4.0, 3.2, 1.2, tl[4])
    c.px(23, 4, yl[5])

    # Side copper/brass pressure pipes (x=6..9 and x=38..41, y=19..33)
    c.rect(6, 20, 8, 33, ak[4])
    c.vline(6, 20, 32, ak[6])
    c.hline(7, 10, 20, ch[6])
    c.rect(39, 20, 41, 33, ak[3])
    c.vline(39, 20, 32, ak[5])
    c.hline(37, 40, 20, ch[5])

    # Twin riveted brass tension bands around ceramic body (y=17..18, y=33..34)
    for by in (17, 33):
        c.hline(9, 38, by, ch[6])
        c.hline(9, 38, by + 1, ch[4])
        for rx in range(11, 38, 5):
            c.px(rx, by, yl[5])

    # Arched brass-framed crystal sight-glass door (x=16..31, y=20..32)
    c.chamfer_rect(15, 20, 32, 32, 2, ch[3])
    c.chamfer_rect(16, 21, 31, 31, 2, ch[6])
    # Glowing solar-cyan furnace chamber inside sight glass
    c.chamfer_rect(18, 22, 29, 30, 1, tl[3])
    c.ellipse(23.5, 26.5, 4.8, 3.2, tl[5])
    c.ellipse(23.5, 27.0, 3.2, 2.2, og[4])
    c.ellipse(23.5, 27.0, 2.0, 1.4, yl[5])
    # Vertical sight-glass Mullion & hinge bolts
    c.vline(23, 22, 30, ch[4])
    c.px(16, 24, ch[7])
    c.px(16, 29, ch[7])
    c.rect(31, 25, 32, 27, ch[7])  # latch

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(23.5, 44.5, 19.0, 2.2, st[1])

    # Post-outline intense glow core & specular highlights
    c.px(22, 26, wh[6])
    c.px(25, 26, wh[6])
    c.px(19, 23, gl[6])
    c.px(14, 12, wh[6])
    c.px(15, 11, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. si-w04-alc-shf (3x3 = 48x48, Class A)
# Tall cream-and-gold apothecary cabinet lined with luminous sky-blue, gold, and rose flasks.
# ---------------------------------------------------------------------------
def make_alc_shf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    wh = R["white"]
    cr = R["cream"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    pk = R["pink"]
    bl = R["blue"]
    nv = R["navy"]
    st = R["stone"]

    # 3/4 Top cornice plane & gilded crest pediment (x=6..41, y=3..10)
    c.chamfer_rect(6, 5, 41, 10, 1, cr[5])
    c.hline(7, 40, 5, wh[6])
    c.hline(6, 41, 9, ch[6])
    c.hline(6, 41, 10, ch[4])
    # Ornate gilded crest at top center
    c.chamfer_rect(17, 3, 30, 6, 2, ch[5])
    c.hline(19, 28, 3, yl[5])
    c.rect(22, 4, 25, 5, tl[5])

    # Main cream-and-gold cabinet body (x=7..40, y=11..43)
    c.rect(7, 11, 40, 43, cr[4])
    c.vline(7, 11, 43, cr[6])
    c.vline(8, 11, 43, cr[5])
    c.vline(40, 11, 43, cr[2])
    # Golden vertical pilaster strips
    for px_pil in (9, 23, 24, 38):
        c.vline(px_pil, 11, 33, ch[5])

    # Left & Right dark navy interior display alcoves (x=10..22 and x=25..37, y=12..32)
    for ax0, ax1 in ((10, 22), (25, 37)):
        c.rect(ax0, 12, ax1, 32, nv[0])
        for sy in (18, 25, 32):
            c.hline(ax0, ax1, sy, ch[5])

    # Luminous potion flasks & minerals on the 3 shelves (left & right doors)
    # Shelf 1 (y=13..17)
    # Left: cyan round, gold tall, rose vial
    c.rect(11, 14, 13, 17, tl[4]); c.px(12, 13, ch[6])
    c.rect(15, 13, 17, 17, og[4]); c.vline(15, 13, 16, yl[5])
    c.rect(19, 14, 21, 17, pk[4]); c.px(20, 13, wh[6])
    # Right: azure flask, cyan crystal cluster, rose round
    c.rect(26, 13, 28, 17, bl[4]); c.px(27, 12, ch[6])
    c.line(30, 17, 32, 13, tl[5]); c.line(32, 17, 33, 14, gl[6])
    c.rect(35, 14, 36, 17, pk[3]); c.px(35, 14, pk[5])

    # Shelf 2 (y=20..24)
    c.rect(11, 20, 14, 24, bl[4]); c.px(12, 19, ch[6])
    c.rect(16, 21, 18, 24, pk[4]); c.px(17, 20, ch[6])
    c.rect(20, 20, 21, 24, tl[4])
    c.rect(26, 21, 29, 24, tl[4]); c.px(27, 20, ch[6])
    c.rect(31, 20, 33, 24, og[4]); c.px(32, 19, yl[5])
    c.rect(35, 21, 36, 24, bl[5])

    # Shelf 3 (y=27..31)
    c.rect(11, 28, 13, 31, og[4]); c.px(12, 27, yl[5])
    c.rect(15, 27, 18, 31, tl[4]); c.px(16, 26, ch[6])
    c.rect(20, 28, 21, 31, pk[4])
    c.rect(26, 28, 28, 31, pk[4]); c.px(27, 27, ch[6])
    c.rect(30, 27, 33, 31, bl[4]); c.px(31, 26, ch[6])
    c.rect(35, 28, 36, 31, tl[5])

    # Subtle diagonal glass pane reflection streaks
    c.line(11, 15, 14, 12, gl[6])
    c.line(26, 15, 29, 12, gl[6])

    # Lower apothecary drawer chest (y=34..43)
    c.hline(7, 40, 33, ch[6])
    c.hline(7, 40, 34, cr[6])
    for dy in (35, 39):
        for dx0, dx1 in ((10, 22), (25, 37)):
            c.rect(dx0, dy, dx1, dy + 2, cr[3])
            c.hline(dx0, dx1, dy, cr[5])
            c.hline((dx0 + dx1) // 2 - 1, (dx0 + dx1) // 2 + 1, dy + 1, ch[6])

    # Carved bracket feet (y=43..45)
    c.hline(7, 40, 43, ch[4])
    for fx in (7, 37):
        c.rect(fx, 43, fx + 3, 45, ch[5])
        c.px(fx + 1, 44, ch[7])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(23.5, 45.5, 18.0, 1.8, st[1])

    # Post-outline potion bottle gleam dots
    for gx, gy in ((11, 15), (15, 14), (19, 15), (26, 14), (12, 21), (27, 22), (16, 28), (31, 28), (23, 4)):
        c.px(gx, gy, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. si-w04-alc-vat (2x3 = 32x48, Class A)
# Cylindrical brass-capped glass vat bubbling with swirling translucent sky-blue essence.
# ---------------------------------------------------------------------------
def make_alc_vat() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    gl = R["glass"]
    tl = R["teal"]
    bl = R["blue"]
    st = R["stone"]

    # Marble & brass ring pedestal base (x=5..26, y=35..44)
    c.ellipse(15.5, 41.5, 10.5, 3.2, cw[2])
    c.rect(6, 36, 25, 41, cw[3])
    c.vline(7, 36, 41, wh[5])
    c.vline(8, 36, 41, wh[6])
    c.ellipse(15.5, 36.0, 10.0, 2.8, ch[5])
    c.hline(8, 22, 35, ch[7])
    # Brass feet & front spigot tap
    for fx in (6, 23):
        c.rect(fx, 42, fx + 2, 44, ch[5])
        c.px(fx, 42, ch[7])
    # Front brass tap & glowing cyan droplet
    c.rect(14, 38, 17, 40, ch[6])
    c.hline(13, 18, 37, ch[7])
    c.px(15, 41, ch[4])
    c.px(15, 43, tl[5])

    # Cylindrical glass tank body (x=7..24, y=11..35)
    for y in range(11, 36):
        for x in range(7, 25):
            dx = (x - 15.5) / 9.0
            if y < 16:
                # Upper vapor head-space
                col = gl[4] if dx < -0.2 else (gl[3] if dx < 0.5 else gl[2])
            else:
                # Swirling translucent sky-blue & cyan essence
                swirl = math.sin((y - 16) * 0.45 + dx * 2.4)
                if abs(dx) > 0.82:
                    col = gl[2]
                elif swirl > 0.35:
                    col = tl[4] if dx < 0.2 else gl[5]
                elif dx < -0.2:
                    col = gl[5]
                elif dx < 0.35:
                    col = bl[4]
                else:
                    col = bl[3]
            c.px(x, y, col)

    # 3/4 Elliptical liquid surface meniscus at y=16
    c.ellipse(15.5, 16.0, 8.0, 2.0, gl[6])
    c.ellipse(15.5, 16.0, 5.5, 1.2, tl[5])

    # Exterior vertical brass tie-rods (x=5..6 and x=25..26)
    c.vline(5, 10, 36, ch[6])
    c.vline(6, 10, 36, ch[4])
    c.vline(25, 10, 36, ch[5])
    c.vline(26, 10, 36, ch[3])

    # Domed gleaming brass top cap & stirrer handwheel (x=5..26, y=3..11)
    c.ellipse(15.5, 9.5, 10.2, 3.5, ch[5])
    c.ellipse(14.5, 8.0, 7.5, 2.5, ch[6])
    c.hline(6, 25, 11, ch[3])
    c.hline(7, 23, 10, ch[7])
    # Top stirrer shaft & horizontal brass handwheel
    c.rect(14, 4, 17, 7, ch[5])
    c.ellipse(15.5, 3.5, 5.0, 1.6, ch[6])
    c.hline(12, 19, 3, yl[5])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(15.5, 44.8, 11.5, 2.0, st[1])

    # Post-outline glass highlights & rising effervescent bubbles
    c.vline(9, 12, 33, wh[6])
    c.vline(10, 13, 32, gl[6])
    for bx, by in ((13, 31), (18, 29), (15, 25), (19, 22), (13, 19), (17, 16)):
        c.px(bx, by, wh[6])
        c.px(bx, by + 1, tl[5])
    return c


# ---------------------------------------------------------------------------
# 6. si-w04-alc-mrt (2x2 = 32x32, Class B)
# Polished white-marble mortar crushing cyan crystal dust beside a delicate brass balance.
# ---------------------------------------------------------------------------
def make_alc_mrt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    nv = R["navy"]
    cd = R["cedar"]
    st = R["stone"]

    # Low inlaid cedar & navy-velvet alchemist work tray (x=3..28, y=16..28)
    c.chamfer_rect(3, 17, 28, 28, 2, cd[2])
    c.chamfer_rect(4, 16, 27, 26, 2, cd[4])
    c.chamfer_rect(5, 17, 26, 25, 1, nv[1])
    c.hline(5, 26, 16, cd[6])
    # Brass corner studs on tray
    for sx, sy in ((4, 17), (27, 17), (4, 26), (27, 26)):
        c.px(sx, sy, ch[6])

    # LEFT-FRONT: Polished white-marble mortar & pestle crushing cyan crystals (x=4..16, y=9..25)
    # Mortar pedestal foot & thick carved bowl
    c.ellipse(10.0, 23.5, 4.5, 1.8, cw[2])
    c.ellipse(10.0, 19.5, 5.8, 4.2, wh[4])
    c.ellipse(9.0, 19.0, 4.5, 3.4, wh[6])
    # Right side bowl shadow
    c.vline(14, 18, 22, cw[2])
    c.vline(15, 18, 21, cw[1])
    # 3/4 Elliptical bowl rim & glowing crushed cyan crystal interior
    c.ellipse(10.0, 16.5, 5.8, 2.4, wh[6])
    c.ellipse(10.0, 16.5, 4.3, 1.6, tl[4])
    c.hline(8, 12, 16, tl[5])
    # Angled marble-and-gold pestle resting in mortar (x=10..16, y=9..16)
    c.line(11, 16, 15, 10, wh[5])
    c.line(10, 16, 14, 10, wh[6])
    c.px(15, 9, ch[6])
    c.px(16, 9, yl[5])

    # RIGHT-BACK: Delicate gleaming brass balance scale (x=16..28, y=4..23)
    c.ellipse(22.0, 22.0, 3.5, 1.5, ch[5])
    c.hline(20, 24, 21, ch[7])
    # Central vertical brass column
    c.vline(22, 5, 21, ch[6])
    c.px(22, 4, yl[5])
    # Ornate balance beam
    c.hline(17, 27, 6, ch[7])
    c.px(17, 7, ch[5])
    c.px(27, 7, ch[5])
    # Left & right suspended brass pans
    for px_pan in (17, 27):
        c.vline(px_pan - 1, 8, 13, ch[4])
        c.vline(px_pan + 1, 8, 13, ch[4])
        c.hline(px_pan - 2, px_pan + 2, 14, ch[6])
        c.hline(px_pan - 1, px_pan + 1, 15, ch[4])
    # Glowing cyan shard on left pan, tiny gold weight on right pan
    c.px(17, 13, tl[5])
    c.px(27, 13, yl[5])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(15.5, 28.8, 13.0, 1.8, st[1])

    # Post-outline glowing crystal dust highlights
    c.px(9, 16, wh[6])
    c.px(11, 17, gl[6])
    c.px(17, 12, wh[6])
    return c


# ---------------------------------------------------------------------------
# 7. si-w04-alc-gen (2x3 = 32x48, Class A)
# Spinning copper-ring levitation coil suspending a shimmering sky-blue crystal core.
# ---------------------------------------------------------------------------
def make_alc_gen() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    ak = R["aka"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    sl = R["steel"]
    st = R["stone"]

    # Octagonal white-marble & steel generator base (x=4..27, y=33..44)
    c.chamfer_rect(4, 35, 27, 44, 3, sl[2])
    c.chamfer_rect(5, 33, 26, 41, 3, wh[4])
    c.chamfer_rect(6, 33, 25, 37, 2, wh[6])
    # Copper induction coil core recessed in top of base
    c.ellipse(15.5, 35.0, 6.5, 2.2, ak[4])
    c.ellipse(15.5, 35.0, 4.2, 1.3, tl[4])
    # Glowing cyan vent slits on front face of base
    for vx in (9, 13, 18, 22):
        c.vline(vx, 39, 41, tl[4])
        c.px(vx, 39, tl[5])
    # Brass anchor feet
    for fx in (5, 24):
        c.rect(fx, 42, fx + 2, 44, ch[5])
        c.px(fx, 42, ch[7])

    # Twin curved brass gimbal stanchions rising on left & right (y=13..35)
    for sx, side in ((5, -1), (25, 1)):
        c.vline(sx, 15, 34, ch[6] if side < 0 else ch[4])
        c.vline(sx + 1, 16, 34, ch[4] if side < 0 else ch[3])
        c.rect(sx - 1, 18, sx + 2, 20, ch[6])

    # Outer tilted 3/4 copper levitation ring (cx=15.5, cy=19.5, rx=10.5, ry=9.5)
    c.ellipse_ring(15.5, 19.5, 10.0, 9.5, ak[4], steps=120)
    c.ellipse_ring(15.5, 19.5, 9.2, 8.7, ak[6], steps=120)
    # Inner orthogonal tilted brass-copper ring (rx=7.5, ry=4.2)
    c.ellipse_ring(15.5, 19.5, 7.6, 4.2, ch[6], steps=96)
    c.ellipse_ring(15.5, 20.3, 7.6, 4.2, ak[5], steps=96)

    # Top magnetic crown finial (y=7..10)
    c.rect(14, 8, 17, 10, ch[6])
    c.px(15, 6, tl[5])
    c.px(16, 7, yl[5])

    # Floating faceted sky-blue crystal core suspended in center (x=12..19, y=13..25)
    # Octahedral diamond silhouette
    for dy in range(-6, 7):
        half_w = max(0, 4 - (abs(dy) * 4) // 6)
        y = 19 + dy
        for dx in range(-half_w, half_w + 1):
            x = 15 + dx
            if dy < 0 and dx <= 0:
                col = gl[6]
            elif dy < 0:
                col = tl[5]
            elif dx <= 0:
                col = tl[4]
            else:
                col = gl[4]
            c.px(x, y, col)
    c.px(16, 13, tl[5])
    c.px(16, 25, gl[4])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(15.5, 44.8, 12.0, 2.0, st[1])

    # Post-outline bright crystal facets & levitation energy sparks
    c.vline(14, 15, 19, wh[6])
    c.px(15, 14, wh[6])
    c.px(15, 35, wh[6])
    for sx, sy in ((10, 16), (21, 22), (11, 23), (20, 15)):
        c.px(sx, sy, tl[5])
    c.px(9, 13, og[5])
    c.px(22, 13, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. si-w04-alc-crt (2x2 = 32x32, Class B)
# Padded wooden crate packed neatly with corked glowing azure crystal vials.
# ---------------------------------------------------------------------------
def make_alc_crt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    wh = R["white"]
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    sw = R["straw"]
    ch = R["cha"]
    bl = R["blue"]
    tl = R["teal"]
    gl = R["glass"]
    st = R["stone"]

    # 3/4 Wooden shipping crate outer box (x=4..27, y=7..28)
    # Top open rim (y=7..16)
    c.rect(4, 7, 27, 17, cd[4])
    c.hline(4, 27, 7, cd[6])
    c.vline(4, 7, 17, cd[5])
    # Padded straw interior bed (x=6..25, y=9..15)
    c.rect(6, 9, 25, 15, sw[4])
    # 3x2 wooden divider grid inside crate
    c.hline(6, 25, 12, wd[3])
    c.vline(12, 9, 15, wd[3])
    c.vline(19, 9, 15, wd[3])

    # 6 corked glowing azure & cyan crystal vials nestled in the 6 padded slots
    slots = [
        (8, 7, bl[4], bl[5]),
        (15, 7, tl[4], tl[5]),
        (22, 7, bl[4], gl[6]),
        (8, 11, tl[4], gl[6]),
        (15, 11, bl[4], bl[5]),
        (22, 11, tl[4], tl[5]),
    ]
    for vx, vy, c_body, c_hi in slots:
        c.rect(vx, vy, vx + 2, vy + 3, c_body)
        c.vline(vx, vy, vy + 2, c_hi)
        c.px(vx + 1, vy - 1, ch[5])  # cork stopper

    # Front elevation of cedar crate (x=4..27, y=17..28)
    c.rect(4, 17, 27, 28, fw[3])
    c.hline(4, 27, 17, cd[5])
    # Horizontal plank seams
    c.hline(5, 26, 21, wd[2])
    c.hline(5, 26, 25, wd[2])
    # Vertical corner battens & diagonal brace
    c.rect(4, 17, 6, 28, cd[3])
    c.vline(4, 17, 28, cd[5])
    c.rect(25, 17, 27, 28, cd[2])
    # Azure sky-citadel winged potion stencil on front panel
    c.hline(12, 19, 22, bl[4])
    c.hline(13, 18, 23, tl[4])
    c.rect(15, 20, 16, 24, tl[5])

    # Brass corner reinforcement brackets
    for bx, by in ((4, 17), (26, 17), (4, 27), (26, 27)):
        c.rect(bx, by, bx + 1, by + 1, ch[6])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(15.5, 29.0, 12.5, 1.8, st[1])

    # Post-outline vial glass shine pixels
    for vx, vy, _, _ in slots:
        c.px(vx, vy + 1, wh[6])
    return c


# ---------------------------------------------------------------------------
# 9. si-w04-alc-chr (1x2 = 16x32, Class B)
# Compact brass-framed drafting stool with azure leather seat.
# ---------------------------------------------------------------------------
def make_alc_chr() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    ink = R["ink"]
    wh = R["white"]
    ch = R["cha"]
    yl = R["yellow"]
    bl = R["blue"]
    nv = R["navy"]
    st = R["stone"]

    # Splayed 4-legged brass frame & footrest ring (y=18..28)
    c.line(6, 18, 3, 28, ch[5])
    c.line(7, 18, 4, 28, ch[6])
    c.line(9, 18, 12, 28, ch[4])
    c.line(8, 18, 11, 28, ch[3])
    # Central threaded height screw
    c.vline(7, 18, 24, ch[6])
    c.vline(8, 18, 24, ch[4])
    # Elliptical brass footrest hoop
    c.ellipse_ring(7.5, 23.5, 4.0, 1.4, ch[6], steps=48)

    # Plump round tufted azure leather cushion (x=3..12, y=12..18)
    c.ellipse(7.5, 16.0, 4.8, 2.2, ch[5])  # brass seat pan rim
    c.ellipse(7.5, 14.8, 4.8, 2.4, bl[3])
    c.ellipse(7.0, 14.2, 3.8, 1.8, bl[4])
    c.hline(5, 9, 13, bl[5])
    c.px(7, 14, nv[2])  # central tuft button
    # Brass upholstery tacks along cushion rim
    for tx in (4, 7, 10):
        c.px(tx, 16, yl[5])

    # Curved low brass backrest posts & padded azure lumbar rail (y=6..13)
    c.vline(4, 8, 13, ch[6])
    c.vline(11, 8, 13, ch[4])
    c.rect(4, 6, 11, 9, bl[3])
    c.hline(5, 10, 6, bl[5])
    c.hline(4, 11, 9, ch[6])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(7.5, 29.0, 5.5, 1.5, st[1])

    c.px(5, 13, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. si-w04-alc-brd (2x3 = 32x48, Class A)
# Dark-navy slate blackboard on cedar easel chalked with celestial alchemy circles.
# ---------------------------------------------------------------------------
def make_alc_brd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    wh = R["white"]
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    nv = R["navy"]
    ap = R["asphalt"]
    tl = R["teal"]
    gl = R["glass"]
    yl = R["yellow"]
    pk = R["pink"]
    ch = R["cha"]
    st = R["stone"]

    # Rear third support leg & front A-frame cedar easel legs (y=2..44)
    c.vline(15, 32, 42, wd[2])
    c.vline(16, 32, 42, wd[3])
    # Left front leg
    c.line(10, 31, 6, 44, cd[5])
    c.line(11, 31, 7, 44, cd[3])
    # Right front leg
    c.line(20, 31, 24, 44, cd[4])
    c.line(21, 31, 25, 44, cd[2])
    # Lower horizontal cross-brace
    c.hline(9, 22, 37, cd[4])
    c.hline(9, 22, 38, wd[2])

    # Top mast clamp above board (x=14..17, y=2..6)
    c.rect(14, 2, 17, 6, cd[4])
    c.vline(14, 2, 6, cd[6])
    c.px(15, 4, ch[6])

    # Cedar-framed dark-navy slate blackboard (x=3..28, y=6..31)
    c.rect(3, 6, 28, 31, cd[3])
    c.hline(3, 28, 6, cd[6])
    c.vline(3, 6, 31, cd[5])
    c.frame(4, 7, 27, 30, fw[2])
    # Dark-navy slate surface (x=5..26, y=8..29)
    c.rect(5, 8, 26, 29, nv[0])
    c.rect(6, 9, 24, 27, ap[0])

    # Celestial alchemy chalk transmutation circle & formulas
    c.ellipse_ring(14.0, 18.5, 6.2, 6.2, gl[5], steps=64)
    c.ellipse_ring(14.0, 18.5, 3.8, 3.8, nv[4], steps=48)
    # Inscribed alchemical triangle & core star
    c.line(14, 13, 9, 22, wh[5])
    c.line(14, 13, 19, 22, wh[5])
    c.hline(9, 19, 22, wh[5])
    # Right-side chalked sun/moon runes & equation lines
    c.px(23, 11, yl[5])
    c.px(24, 11, yl[4])
    c.px(23, 12, yl[4])
    c.hline(22, 25, 15, gl[6])
    c.hline(22, 24, 17, wh[4])
    c.hline(22, 25, 20, tl[4])
    c.hline(22, 24, 24, pk[4])

    # Protruding 3/4 cedar chalk ledge & supplies (x=2..29, y=30..33)
    c.rect(2, 30, 29, 32, cd[5])
    c.hline(2, 29, 30, cd[6])
    c.hline(2, 29, 32, wd[2])
    # Tiny chalk sticks & felt eraser sitting on ledge
    c.hline(8, 10, 29, wh[6])
    c.hline(12, 13, 29, tl[5])
    c.rect(20, 29, 23, 30, pk[3])

    c.outline_silhouette(ink[0])
    c.shadow_ellipse(15.5, 44.8, 11.5, 1.8, st[1])

    # Post-outline crisp glowing chalk focal points
    c.px(14, 18, wh[6])
    c.px(14, 13, tl[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w04-alc-ref", 3, 4, "A", make_alc_ref),
    ("si-w04-alc-tbl", 4, 2, "B", make_alc_tbl),
    ("si-w04-alc-frn", 3, 3, "A", make_alc_frn),
    ("si-w04-alc-shf", 3, 3, "A", make_alc_shf),
    ("si-w04-alc-vat", 2, 3, "A", make_alc_vat),
    ("si-w04-alc-mrt", 2, 2, "B", make_alc_mrt),
    ("si-w04-alc-gen", 2, 3, "A", make_alc_gen),
    ("si-w04-alc-crt", 2, 2, "B", make_alc_crt),
    ("si-w04-alc-chr", 1, 2, "B", make_alc_chr),
    ("si-w04-alc-brd", 2, 3, "A", make_alc_brd),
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
    cell_w, cell_h = 336, 368
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI04 Sky Citadel Alchemy - Batch si04_b01 Aether Alchemy Workshop (4x QA | sky-island.json)",
        fill=(232, 242, 254, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 34, 50, 255),
            outline=(68, 90, 118, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 50, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 62, 82, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 84, 108, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 84, 108, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(102, 130, 164, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 62, 255), outline=(108, 136, 170, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 244, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(160, 184, 212, 255))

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

    verify_against_catalog("si04_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
