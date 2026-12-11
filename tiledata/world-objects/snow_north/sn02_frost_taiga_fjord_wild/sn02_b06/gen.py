#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN02 batch sn02_b06.

Slug: sn02_frost_taiga_fjord_wild / Batch: sn02_b06
Title: 피오르 바이킹 부두·롱쉽 계류 말뚝·닻·어망 건조대 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: float, col: RGBA) -> None:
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

    def shadow_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if self.buf[y, x, 3] == 0:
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


def draw_snow_cap(c: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    wh = R["white"]
    cw = R["coolwhite"]
    c.ellipse(cx, cy + 0.8, rx, ry, cw[3])
    c.ellipse(cx, cy, rx, ry * 0.88, wh[4])
    c.ellipse(cx - rx * 0.18, cy - ry * 0.15, rx * 0.72, ry * 0.65, wh[5])
    c.ellipse(cx - rx * 0.28, cy - ry * 0.28, max(1.0, rx * 0.42), max(0.8, ry * 0.38), wh[6])


# ---------------------------------------------------------------------------
# 1. sn-w02-dck-bol (2x2 = 32x32, Class B)
# Heavy frost-crusted timber dock pilings wrapped in thick frozen hemp mooring hawser.
# ---------------------------------------------------------------------------
def make_dck_bol() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    st = R["steel"]
    ch = R["cha"]
    sw = R["straw"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ik = R["ink"]

    # Pier footing plank slab (3/4 top + front lip)
    c.chamfer_rect(3, 21, 28, 28, 2, wd[2])
    c.chamfer_rect(4, 21, 27, 25, 2, wd[4])
    c.hline(5, 26, 21, wd[5])
    c.hline(4, 27, 23, wd[3])
    c.hline(4, 27, 27, dw[2])

    # Two stout cylindrical oak pilings (left x=5..13, right x=18..26)
    for px0, y_top, y_bot in ((5, 7, 25), (18, 6, 25)):
        # Cylinder body with top-left light shading
        c.rect(px0, y_top, px0 + 8, y_bot, wd[2])
        c.vline(px0, y_top + 1, y_bot, dw[2])
        c.vline(px0 + 1, y_top + 1, y_bot, wd[4])
        c.vline(px0 + 2, y_top + 1, y_bot, wd[5])
        c.vline(px0 + 3, y_top + 1, y_bot, wd[4])
        c.vline(px0 + 6, y_top + 1, y_bot, wd[1])
        c.vline(px0 + 7, y_top + 1, y_bot, dw[2])
        c.vline(px0 + 8, y_top + 1, y_bot, dw[1])
        # Vertical bark/grain cracks
        c.vline(px0 + 4, y_top + 6, y_bot - 2, dw[3])
        # Iron collar strap under cap
        c.rect(px0, y_top + 4, px0 + 8, y_top + 5, st[2])
        c.hline(px0 + 1, px0 + 4, y_top + 4, st[4])
        c.px(px0 + 2, y_top + 5, st[5])
        # 3/4 oval timber top plane + snow cushion
        c.ellipse(px0 + 4, y_top, 4.4, 2.5, wd[5])
        draw_snow_cap(c, px0 + 4, y_top - 0.5, 4.3, 2.4)

    # Thick frozen figure-eight hemp mooring hawser wrapping both pilings
    # Back crossing strand
    c.thick_line(12, 13, 19, 17, 1.3, ch[3])
    c.line(12, 12, 19, 16, sw[4])
    # Wraps around left bollard
    for ry, col_top, col_mid in ((13, sw[5], ch[5]), (16, sw[4], ch[4]), (19, sw[4], ch[3])):
        c.hline(4, 14, ry, col_mid)
        c.hline(5, 11, ry - 1, col_top)
        c.px(4, ry, ch[2])
        c.px(14, ry, ch[2])
    # Front diagonal hawser crossing right-to-left
    c.thick_line(12, 18, 19, 13, 1.4, ch[4])
    c.line(12, 17, 19, 12, sw[5])
    # Wraps around right bollard
    for ry, col_top, col_mid in ((12, sw[5], ch[5]), (15, sw[4], ch[4]), (18, sw[4], ch[3])):
        c.hline(17, 27, ry, col_mid)
        c.hline(18, 24, ry - 1, col_top)
        c.px(17, ry, ch[2])
        c.px(27, ry, ch[2])

    # Coiled rope tail resting on snow-dusted pier front-right
    c.ellipse(23, 25, 4.2, 2.2, ch[3])
    c.ellipse_ring(23, 24.5, 3.3, 1.6, sw[4])
    c.hline(21, 24, 23, sw[5])

    # Snow drift tufts at piling bases
    c.ellipse(7, 24, 3.2, 1.4, cw[4])
    c.hline(5, 9, 23, wh[5])
    c.ellipse(15, 24, 2.5, 1.2, wh[4])

    c.outline_silhouette(dw[0], 2, 3, 29, 29)
    c.shadow_ellipse(17, 28, 12.5, 2.4, ik[0])

    # Crisp frost & icicle glints AFTER outline
    c.vline(11, 10, 12, gl[5])
    c.px(11, 10, wh[6])
    c.vline(25, 9, 12, gl[5])
    c.px(25, 9, wh[6])
    c.px(15, 14, wh[6])
    c.px(21, 11, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w02-dck-anc (2x2 = 32x32, Class B)
# Forged iron-and-oak Nordic ship anchor resting on snow-dusted pier planks.
# ---------------------------------------------------------------------------
def make_dck_anc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    st = R["steel"]
    kr = R["kuro"]
    br = R["brick"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ik = R["ink"]

    # Snow-dusted 3/4 pier plank base (top plane y=15..24, front apron y=25..28)
    c.chamfer_rect(3, 15, 28, 28, 2, wd[2])
    c.chamfer_rect(4, 15, 27, 24, 2, wd[4])
    for py in (17, 20, 23):
        c.hline(4, 27, py, wd[2])
        c.hline(5, 25, py + 1, wd[5])
    c.hline(4, 27, 25, dw[2])
    c.hline(4, 27, 27, dw[1])

    # Snow drifts tucked on pier corners
    draw_snow_cap(c, 7, 17, 3.8, 1.8)
    draw_snow_cap(c, 24, 22, 3.6, 1.8)

    # Forged iron anchor ring at top-left (x=6..12, y=4..10)
    c.ellipse(9, 7, 3.4, 2.8, st[2])
    c.ellipse(9, 7, 1.6, 1.2, wd[3])
    c.px(9, 7, None)
    c.hline(7, 10, 5, st[5])

    # Heavy oak anchor cross-stock (3/4 timber beam angled across upper shank)
    c.poly([(5, 13), (18, 6), (21, 8), (8, 15)], fw[3])
    c.poly([(5, 13), (18, 6), (20, 7), (7, 14)], fw[5])
    c.line(6, 15, 20, 8, fw[1])
    # Iron binding straps on oak stock
    for sx, sy in ((8, 12), (16, 8)):
        c.rect(sx, sy, sx + 1, sy + 2, st[2])
        c.px(sx, sy, st[5])

    # Stout forged iron shank running diagonally from (11,9) to crown (21,23)
    c.thick_line(11, 9, 21, 23, 1.7, st[2])
    c.line(11, 8, 21, 22, st[4])
    c.line(12, 9, 20, 20, st[5])
    # Weathered rust patches on iron shank
    c.px(14, 13, br[3])
    c.px(15, 14, br[4])
    c.px(18, 18, br[3])

    # Curved Viking twin anchor arms & barbed spade flukes at bottom-right
    # Left/lower fluke arm (curves from crown (21,23) to (11,25))
    c.thick_line(21, 23, 13, 25, 1.5, st[2])
    c.line(20, 22, 13, 24, st[4])
    c.poly([(10, 25), (14, 22), (15, 26)], st[3])
    c.line(10, 25, 14, 22, st[5])
    c.px(13, 24, br[3])

    # Right/upper fluke arm (curves from crown (21,23) up-right to (26,15))
    c.thick_line(21, 23, 26, 16, 1.5, st[2])
    c.line(20, 22, 25, 15, st[4])
    c.poly([(27, 13), (23, 16), (28, 18)], st[3])
    c.line(27, 13, 23, 16, st[5])
    c.px(22, 22, br[4])

    # Frost & snow dust on oak stock and crown
    c.hline(14, 18, 6, wh[5])
    c.hline(15, 17, 5, wh[6])
    c.hline(19, 22, 21, cw[4])

    c.outline_silhouette(kr[0], 2, 3, 30, 29)
    c.shadow_ellipse(16, 29, 12.5, 2.0, ik[0])

    # Post-outline ice glints
    c.px(8, 5, wh[6])
    c.px(27, 14, gl[6])
    c.px(11, 24, gl[6])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w02-dck-oar (3x2 = 48x32, Class B)
# Long weathered timber rack holding six carved ash Viking ship oars.
# ---------------------------------------------------------------------------
def make_dck_oar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    st = R["steel"]
    ch = R["cha"]
    rd = R["red"]
    nv = R["navy"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ik = R["ink"]

    # Back rack posts (darker, slightly higher for 3/4 depth)
    for bx in (9, 36):
        c.rect(bx, 6, bx + 2, 24, dw[3])
        c.vline(bx, 6, 24, wd[3])
        # Foot block
        c.rect(bx - 1, 23, bx + 3, 25, dw[2])

    # Six carved ash Viking ship oars stacked in 3/4 depth (back-to-front y=9..23)
    oar_specs = [
        (9, rd[2], rd[4]),
        (11, nv[2], nv[4]),
        (14, rd[2], rd[4]),
        (16, nv[2], nv[4]),
        (19, rd[2], rd[4]),
        (21, nv[2], nv[4]),
    ]
    for idx, (oy, stripe_dk, stripe_lt) in enumerate(oar_specs):
        x_off = (idx % 2) * 1
        # Carved T-grip / handle on left
        c.rect(4 + x_off, oy, 7 + x_off, oy + 1, fw[3])
        c.px(4 + x_off, oy, cd[5])
        # Long ash shaft
        c.hline(7 + x_off, 32 + x_off, oy, cd[5] if idx >= 3 else cd[4])
        c.hline(7 + x_off, 32 + x_off, oy + 1, fw[2] if idx < 3 else fw[3])
        # Leather oarlock sleeve wrap
        c.rect(14 + x_off, oy, 17 + x_off, oy + 1, ch[3])
        c.hline(14 + x_off, 16 + x_off, oy, ch[5])
        # Broad tapered Viking oar blade on right (x=32..44)
        c.rect(32 + x_off, oy - 1, 43 + x_off, oy + 1, cd[4])
        c.hline(33 + x_off, 42 + x_off, oy - 1, cd[6])
        c.hline(33 + x_off, 42 + x_off, oy + 1, fw[2])
        c.px(44 + x_off, oy, cd[5])
        # Painted Nordic clan band on blade
        c.rect(37 + x_off, oy - 1, 39 + x_off, oy + 1, stripe_dk)
        c.hline(37 + x_off, 39 + x_off, oy - 1, stripe_lt)

    # Front rack posts (brighter, lower footing y=9..28) + diagonal trestle braces
    for fx in (6, 33):
        c.line(fx + 1, 11, fx + 4, 8, wd[4])
        c.rect(fx, 9, fx + 3, 27, wd[3])
        c.vline(fx, 9, 27, wd[5])
        c.vline(fx + 3, 9, 27, dw[2])
        # Iron bolt
        c.px(fx + 1, 13, st[5])
        c.px(fx + 1, 21, st[4])
        # Timber shoe foot
        c.rect(fx - 1, 26, fx + 5, 28, wd[2])
        c.hline(fx - 1, fx + 4, 26, wd[4])
        # Snow cap on post top
        draw_snow_cap(c, fx + 1.5, 8.5, 2.5, 1.5)

    # Snow puffs resting on top oar shaft & blades
    c.hline(19, 27, 8, wh[5])
    c.hline(21, 25, 7, wh[6])
    c.hline(35, 41, 8, cw[4])
    c.hline(36, 40, 7, wh[5])

    c.outline_silhouette(dw[0], 2, 4, 46, 29)
    c.shadow_rect(5, 28, 43, 29, ik[0])

    # Frost & icicle glints AFTER outline
    c.vline(23, 9, 11, gl[5])
    c.px(23, 8, wh[6])
    c.px(38, 7, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w02-dck-skf (4x2 = 64x32, Class B)
# Clinker-built wooden Nordic rowboat pulled ashore with snow piled along gunwales.
# ---------------------------------------------------------------------------
def make_dck_skf() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    st = R["steel"]
    ch = R["cha"]
    sw = R["straw"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ik = R["ink"]

    # Wooden beaching skids/rollers underneath hull
    for rx in (18, 44):
        c.rect(rx, 25, rx + 4, 28, dw[3])
        c.hline(rx, rx + 3, 25, wd[4])

    # Open 3/4 interior hull cavity (top plane y=8..18)
    for y in range(8, 19):
        t = (y - 8) / 10.0
        half_w = int(19 + 7 * math.sin(math.pi * min(1.0, (t + 0.15) * 0.85)))
        x0 = 32 - half_w
        x1 = 31 + half_w
        c.hline(x0, x1, y, dw[2] if y < 13 else dw[1])

    # Interior hull ribs
    for rx in range(14, 51, 6):
        c.vline(rx, 9, 17, wd[2])

    # Three rowing thwarts (benches) spanning 3/4 across open hull
    for bx in (19, 31, 43):
        c.poly([(bx - 2, 9), (bx + 2, 9), (bx + 4, 17), (bx, 17)], fw[3])
        c.hline(bx - 1, bx + 2, 10, fw[5])
        c.line(bx, 17, bx + 4, 17, dw[1])

    # Stowed spare oar & coiled painter rope inside boat
    c.hline(16, 47, 14, cd[5])
    c.rect(42, 13, 48, 15, cd[4])
    c.ellipse(14, 13, 2.5, 1.5, sw[4])
    c.px(14, 12, sw[5])

    # Far gunwale rim (y=7..9) + snow drift piled along back gunwale
    for x in range(10, 54):
        arch = int(2.2 * ((x - 31.5) / 22.0) ** 2)
        gy = 8 - (2 - arch)
        c.px(x, gy, cd[5])
        c.px(x, gy + 1, wd[3])
    # Snow drift along far gunwale
    c.hline(14, 30, 6, wh[5])
    c.hline(16, 27, 5, wh[6])
    c.hline(15, 29, 7, cw[4])
    c.hline(37, 49, 6, wh[5])
    c.hline(39, 46, 5, wh[6])

    # Front elevation: 4 overlapping clinker-built oak strakes (y=16..26)
    for x in range(8, 56):
        norm = (x - 31.5) / 24.0
        sheer = int(3.2 * (norm * norm))
        top_y = 17 - sheer
        bot_y = 26 - int(2.4 * (norm * norm))
        # Near gunwale rail
        c.px(x, top_y, cd[6] if x < 38 else cd[4])
        c.px(x, top_y + 1, fw[4])
        # Strake 1..3 overlapping shadow lines + iron clinker rivets
        for s_idx, sy in enumerate(range(top_y + 2, bot_y + 1)):
            plank = s_idx // 3
            shade = fw[3] if plank == 0 else (wd[3] if plank == 1 else wd[2])
            if x > 42:
                shade = wd[2] if plank == 0 else dw[2]
            if s_idx % 3 == 0:
                shade = dw[2]
            c.px(x, sy, shade)
            if s_idx % 3 == 1 and x % 5 == 0 and top_y + 2 < sy < bot_y:
                c.px(x, sy, st[4])
        # Keel line
        c.px(x, bot_y + 1, dw[1])

    # High curved Viking stem post (left x=4..10, y=3..22) & stern post (right x=53..59, y=4..22)
    # Left bow stem with spiral scroll head
    c.poly([(5, 6), (8, 6), (10, 21), (7, 22)], fw[4])
    c.vline(5, 6, 16, cd[6])
    c.ellipse(6, 5, 2.2, 2.0, fw[4])
    c.px(5, 4, cd[6])
    c.px(6, 5, dw[2])
    # Mooring rope hanging from bow
    c.line(6, 13, 3, 23, ch[5])
    c.line(7, 14, 4, 24, sw[4])

    # Right stern post with carved tail finial
    c.poly([(55, 7), (58, 7), (56, 22), (53, 21)], wd[3])
    c.vline(58, 7, 17, dw[2])
    c.ellipse(57, 6, 2.0, 1.8, wd[4])
    c.px(56, 5, cd[5])

    # Fresh snow pillows on near gunwale & bow
    c.hline(20, 34, 16, cw[4])
    c.hline(21, 32, 15, wh[5])
    c.hline(23, 29, 14, wh[6])
    c.hline(9, 15, 14, wh[5])

    c.outline_silhouette(dw[0], 1, 2, 62, 30)
    c.shadow_ellipse(33, 28, 26.0, 2.5, ik[0])

    # Frost rime & icicle glints AFTER outline
    for ix in (22, 27, 46):
        c.vline(ix, 17, 19, gl[5])
        c.px(ix, 17, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w02-dck-crn (3x4 = 48x64, Class A)
# Swiveling snow-capped timber dock crane suspending a rope cargo net over the pier.
# ---------------------------------------------------------------------------
def make_dck_crn() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    st = R["stone"]
    mt = R["steel"]
    ch = R["cha"]
    sw = R["straw"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ik = R["ink"]

    # Class A Heavy masonry & timber crane plinth (x=5..23, y=44..60)
    # 6px 3/4 flat top deck (y=44..49)
    c.chamfer_rect(5, 44, 23, 59, 2, st[2])
    c.chamfer_rect(6, 44, 22, 49, 2, st[4])
    c.hline(7, 21, 44, st[5])
    c.hline(6, 22, 50, st[1])
    # Masonry block joints on front elevation (y=51..59)
    for my in (53, 56):
        c.hline(6, 22, my, st[1])
    c.vline(11, 51, 53, st[1])
    c.vline(17, 51, 53, st[1])
    c.vline(14, 54, 56, st[1])
    c.vline(9, 57, 59, st[1])
    c.vline(19, 57, 59, st[1])
    # Snow drift on plinth corner
    draw_snow_cap(c, 8.5, 46.5, 3.2, 1.8)

    # Forged iron swivel bearing ring on pedestal top
    c.ellipse(14, 46, 4.5, 2.0, mt[2])
    c.hline(11, 16, 45, mt[5])

    # Timber knee braces at mast foot
    c.thick_line(8, 46, 12, 36, 1.2, wd[3])
    c.thick_line(20, 46, 16, 36, 1.2, wd[2])

    # Stout vertical kingpost mast (x=12..17, y=8..46)
    c.rect(12, 8, 17, 46, wd[3])
    c.vline(12, 8, 46, wd[5])
    c.vline(13, 8, 46, fw[4])
    c.vline(16, 8, 46, wd[2])
    c.vline(17, 8, 46, dw[2])
    # Iron binding bands along mast
    for by in (15, 26, 38):
        c.rect(12, by, 17, by + 1, mt[2])
        c.hline(12, 14, by, mt[5])

    # Side hand-winch drum & spoked ratchet wheel (x=5..12, y=30..39)
    c.rect(7, 32, 12, 37, ch[4])
    c.hline(7, 12, 33, sw[5])
    c.hline(7, 12, 35, ch[3])
    c.ellipse(6, 34, 2.5, 4.0, wd[4])
    c.ellipse_ring(6, 34, 2.5, 4.0, mt[3])
    c.px(6, 34, mt[5])
    c.line(4, 31, 6, 34, wd[5])  # crank handle

    # Diagonal support strut from mast (17, 29) up to boom (33, 13)
    c.thick_line(17, 29, 33, 13, 1.5, wd[3])
    c.line(17, 28, 32, 13, fw[4])
    c.line(18, 30, 34, 14, dw[2])

    # Upper horizontal/slightly-raised jib boom (x=9..42, y=8..14)
    c.poly([(9, 11), (42, 8), (42, 13), (9, 15)], wd[3])
    c.poly([(9, 10), (42, 7), (42, 9), (9, 12)], fw[5])
    c.line(9, 15, 42, 13, dw[2])
    # Iron bracket plates at mast-boom joint & boom tip
    c.rect(12, 9, 18, 15, mt[2])
    c.hline(12, 16, 10, mt[5])
    c.rect(38, 8, 42, 13, mt[2])
    c.px(39, 9, mt[5])

    # Pulley sheave wheel under boom tip (x=39, y=14)
    c.ellipse(39, 15, 2.2, 2.2, mt[3])
    c.px(39, 15, mt[5])

    # Snow blanket along mast cap & entire top of jib boom
    draw_snow_cap(c, 14.5, 7.5, 4.2, 2.0)
    for sx in range(18, 42):
        by_top = 9 - int((sx - 9) * 2 / 33)
        c.px(sx, by_top - 2, wh[6] if sx % 4 != 0 else wh[5])
        c.px(sx, by_top - 1, wh[5])
        c.px(sx, by_top, cw[3])

    # Taut hemp hoist cable from mast top -> boom -> down to cargo hook
    c.line(11, 32, 12, 12, sw[4])
    c.vline(39, 17, 35, ch[5])
    c.vline(40, 17, 35, ch[3])
    # Forged iron cargo hook & spreader ring (x=38..40, y=35..38)
    c.rect(38, 35, 40, 36, mt[4])
    c.px(39, 37, mt[5])
    c.px(38, 38, mt[3])

    # Suspended bulging rope cargo net holding barrels & frost-dusted crate (x=31..45, y=39..54)
    # Sling lines from hook
    c.line(39, 38, 33, 43, sw[4])
    c.line(39, 38, 44, 43, sw[4])
    c.line(39, 38, 39, 42, sw[5])
    # Cargo bundle inside net (oak barrel + corded bale)
    c.chamfer_rect(32, 42, 44, 53, 2, fw[3])
    c.chamfer_rect(33, 42, 43, 46, 2, fw[5])
    c.rect(38, 44, 44, 52, cd[4])
    c.hline(38, 43, 44, cd[6])
    # Knotted diamond rope net mesh over bundle
    for ny in range(42, 54):
        for nx in range(32, 45):
            if (nx + ny) % 3 == 0 and c.get_alpha(nx, ny) == 255:
                c.px(nx, ny, sw[4] if nx < 40 else ch[3])
    # Snow puff on suspended cargo top
    c.hline(34, 40, 41, wh[5])
    c.hline(35, 38, 40, wh[6])

    c.outline_silhouette(dw[0], 2, 4, 46, 61)
    c.shadow_ellipse(14, 60, 10.5, 2.2, ik[0])
    c.shadow_ellipse(39, 59, 6.5, 2.0, ik[0])

    # Icicles hanging from boom & plinth AFTER outline
    for ix, iy0, iy1 in ((23, 13, 16), (29, 12, 16), (36, 12, 15)):
        c.vline(ix, iy0, iy1, gl[5])
        c.px(ix, iy0, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w02-dck-net (3x3 = 48x48, Class A)
# Pier-side drying posts draped with knotted fishing nets and pale-teal glass floats.
# ---------------------------------------------------------------------------
def make_dck_net() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["stone"]
    mt = R["steel"]
    ch = R["cha"]
    sw = R["straw"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Stone-and-plank pier post footings (3/4 pads)
    for fx in (5, 22, 39):
        c.chamfer_rect(fx - 2, 39, fx + 5, 43, 1, st[2])
        c.hline(fx - 1, fx + 4, 39, st[4])

    # Upper horizontal drying rail beam (x=5..43, y=10..13)
    c.rect(5, 10, 43, 12, wd[3])
    c.hline(5, 43, 10, cd[5])
    c.hline(5, 43, 12, dw[2])

    # Three stout vertical drying posts (left x=5..8, mid x=22..25, right x=39..42)
    for px0 in (5, 22, 39):
        c.rect(px0, 7, px0 + 3, 41, wd[3])
        c.vline(px0, 7, 41, cd[5])
        c.vline(px0 + 1, 7, 41, wd[4])
        c.vline(px0 + 3, 7, 41, dw[2])
        draw_snow_cap(c, px0 + 1.5, 6.8, 3.0, 1.7)

    # Snow ridges along top crossbar
    for sx in range(9, 39):
        if sx not in (22, 23, 24, 25):
            c.px(sx, 9, wh[5] if sx % 3 else cw[4])
            if sx % 5 != 0:
                c.px(sx, 8, wh[6])

    # Two wide catenary drapes of knotted fishing net (bay 1: x=9..21, bay 2: x=26..38)
    for x_start, x_end, sag_bot in ((9, 21, 36), (26, 38, 35)):
        span = x_end - x_start
        for x in range(x_start, x_end + 1):
            t = (x - x_start) / max(1, span)
            arc = math.sin(math.pi * t)
            y_top = 12 + int(2.5 * arc)
            y_low = 25 + int((sag_bot - 25) * arc)
            # Cork headline rope
            c.px(x, y_top, ch[5])
            c.px(x, y_top + 1, ch[3])
            # Openwork diamond mesh net (true transparent holes inside lattice!)
            for y in range(y_top + 2, y_low):
                diag1 = (x + y) % 3 == 0
                diag2 = (x - y) % 3 == 0
                if diag1 or diag2:
                    knot = diag1 and diag2
                    col = sw[4] if knot else (sw[2] if y > (y_top + y_low) // 2 else sw[3])
                    c.px(x, y, col)
            # Weighted lead-sinker bottom hem
            c.px(x, y_low, ch[3])
            if x % 3 == 0:
                c.rect(x, y_low, x, y_low + 1, mt[3])

    # Coiled net heap gathered around middle & right post bases
    c.ellipse(24, 39, 4.5, 2.2, sw[2])
    c.ellipse(24, 38, 3.6, 1.5, sw[4])

    c.outline_silhouette(dw[0], 2, 4, 46, 45)
    for fx in (6, 24, 41):
        c.shadow_ellipse(fx + 1, 44, 5.0, 1.6, ik[0])

    # Luminous blown-glass sea floats (drawn AFTER outline so glass stays crisp & jewel-like!)
    floats = [(11, 15), (16, 21), (20, 15), (28, 16), (33, 22), (37, 15), (24, 18)]
    for gx, gy in floats:
        c.ellipse(gx, gy, 2.2, 2.2, tl[1])
        c.ellipse(gx, gy, 1.5, 1.5, tl[3])
        c.px(gx - 1, gy, tl[4])
        c.px(gx, gy - 1, gl[5])
        c.px(gx - 1, gy - 1, wh[6])  # specular glass highlight
        # Rope net cradle line
        c.px(gx + 1, gy + 1, ch[3])

    # Sparkling icicles beneath drying rail
    for ix in (14, 31):
        c.vline(ix, 12, 15, gl[5])
        c.px(ix, 12, wh[6])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w02-dck-lgt (2x4 = 32x64, Class A)
# Stout stone-and-timber harbor beacon pillar blazing bright orange above icy waters.
# ---------------------------------------------------------------------------
def make_dck_lgt() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    dw = R["darkwood"]
    wd = R["wood"]
    st = R["stone"]
    mt = R["steel"]
    kr = R["kuro"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    ak = R["aka"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ik = R["ink"]

    # Class A wide granite pier plinth (x=4..27, y=46..60)
    # 6px 3/4 top ledge (y=46..51) + front masonry (y=52..60)
    c.chamfer_rect(4, 46, 27, 60, 2, st[2])
    c.chamfer_rect(5, 46, 26, 51, 2, st[4])
    c.hline(6, 25, 46, st[5])
    c.hline(5, 26, 52, st[1])
    for my in (55, 58):
        c.hline(5, 26, my, st[1])
    for mx, my0, my1 in ((10, 52, 55), (20, 52, 55), (15, 55, 58), (9, 58, 60), (21, 58, 60)):
        c.vline(mx, my0, my1, st[1])
    # Icy fjord water rime at plinth foot
    c.hline(6, 25, 60, gl[3])
    c.hline(8, 15, 59, gl[5])

    # Snow cushions on plinth shoulders
    draw_snow_cap(c, 7.5, 48.5, 3.2, 1.8)
    draw_snow_cap(c, 24.0, 49.0, 3.0, 1.6)

    # Stout stone-and-timber beacon pillar shaft (x=8..23, y=23..48)
    c.rect(8, 23, 23, 48, st[3])
    # Left lit stone bevel & right shadow stone bevel
    c.rect(10, 23, 14, 48, st[4])
    c.rect(18, 23, 21, 48, st[2])
    # Stone courses
    for sy in range(27, 48, 4):
        c.hline(10, 21, sy, st[1])
        c.vline(14 if (sy // 4) % 2 == 0 else 17, sy - 3, sy, st[2])
    # Warm firelight wash on upper stones (y=23..29)
    c.rect(11, 24, 16, 26, ak[5])
    c.hline(11, 20, 23, og[3])

    # Corner timber reinforcement posts + iron straps
    c.rect(8, 23, 10, 48, wd[3])
    c.vline(8, 23, 48, wd[5])
    c.rect(21, 23, 23, 48, wd[2])
    c.vline(23, 23, 48, dw[1])
    for iy in (28, 37, 45):
        c.rect(8, iy, 23, iy + 1, mt[2])
        c.hline(9, 15, iy, mt[4])
        c.px(10, iy, mt[5])

    # Corbelled stone capital (x=6..25, y=20..23)
    c.chamfer_rect(6, 20, 25, 23, 1, st[3])
    c.hline(7, 24, 20, ak[5])

    # Forged iron cresset fire-basket (x=5..26, y=12..20)
    # Basket cage bars & lower bowl
    c.poly([(7, 20), (24, 20), (26, 13), (5, 13)], kr[2])
    # Glowing coal bed visible between iron ribs
    c.ellipse(15.5, 15.0, 8.5, 3.0, rd[3])
    c.ellipse(15.5, 14.5, 6.8, 2.2, og[3])
    # Vertical iron cage ribs in front
    for rx in (7, 11, 15, 20, 24):
        c.vline(rx, 13, 20, kr[1] if rx > 15 else mt[2])
        c.px(rx, 13, mt[4])
    c.hline(5, 26, 13, mt[2])
    c.hline(7, 24, 19, kr[1])

    # Outline solid structure first before painting blazing beacon fire!
    c.outline_silhouette(ik[0], 2, 11, 29, 62)
    c.shadow_ellipse(16, 61, 12.5, 2.0, ik[0])

    # Blazing harbor beacon flame (y=2..15) painted AFTER outline for radiant glow
    # Outer crimson/deep-orange flame silhouette
    c.poly([(8, 13), (10, 6), (13, 9), (15, 2), (18, 8), (21, 5), (23, 13)], rd[2])
    c.poly([(9, 13), (11, 7), (13, 10), (15, 3), (18, 9), (20, 6), (22, 13)], og[2])
    # Mid bright orange tongues
    c.poly([(10, 13), (12, 8), (15, 4), (17, 9), (20, 8), (21, 13)], og[4])
    # Inner golden-amber core
    c.poly([(12, 13), (14, 7), (15, 6), (17, 10), (19, 13)], og[5])
    c.poly([(13, 13), (15, 8), (17, 13)], yl[5])
    c.px(15, 11, wh[6])
    c.px(14, 12, wh[6])
    # Rising ember sparks
    c.px(11, 3, og[4])
    c.px(19, 2, og[5])
    c.px(16, 1, rd[4])

    # Icicle glints on lower stone ledge
    c.vline(7, 51, 54, gl[5])
    c.px(7, 51, wh[6])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w02-dck-whl (2x2 = 32x32, Class B)
# Iron-banded wharf tub bristling with barbed iron harpoons and coiled whale rope.
# ---------------------------------------------------------------------------
def make_dck_whl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    mt = R["steel"]
    kr = R["kuro"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Stout cylindrical oak wharf tub (x=6..25, y=13..28)
    for y in range(16, 29):
        curve = int(1.5 * math.sin(math.pi * (y - 16) / 13.0))
        x0, x1 = 7 - (curve // 2), 24 + (curve // 2)
        for x in range(x0, x1 + 1):
            if x < 10:
                col = fw[3]
            elif x < 15:
                col = fw[4]
            elif x < 20:
                col = fw[2]
            else:
                col = fw[1]
            # Vertical stave seams
            if x in (10, 14, 18, 22):
                col = dw[2]
            c.px(x, y, col)

    # Twin forged iron barrel hoops
    for hy in (19, 25):
        c.hline(7, 24, hy, mt[2])
        c.hline(8, 15, hy, mt[4])
        c.px(11, hy, mt[5])

    # 3/4 elliptical tub top rim (cx=15.5, cy=15.5, rx=9.5, ry=3.6)
    c.ellipse(15.5, 15.5, 9.5, 3.6, wd[4])
    c.ellipse(15.5, 15.7, 8.0, 2.7, dw[2])
    # Concentric coils of golden-hemp whale line packed inside tub
    c.ellipse(15.5, 16.0, 7.2, 2.3, ch[4])
    c.ellipse_ring(15.5, 15.8, 5.8, 1.8, sw[5])
    c.ellipse_ring(15.5, 16.0, 3.8, 1.1, yl[4])
    c.hline(13, 17, 15, sw[5])

    # Trailing whale-rope bight hanging over front-left of tub
    c.line(9, 17, 7, 23, ch[5])
    c.line(10, 17, 8, 24, sw[4])
    c.ellipse(7, 26, 2.5, 1.4, ch[4])
    c.hline(6, 8, 25, sw[5])

    # Four barbed iron whaling harpoons projecting upward out of tub
    # Harpoon 1 (angled left: base (12,15) -> tip (7,3))
    c.line(12, 15, 10, 10, cd[4])
    c.line(13, 15, 11, 10, fw[2])
    c.line(10, 10, 7, 3, mt[4])
    c.px(7, 3, mt[6])
    c.line(7, 4, 5, 6, mt[5])  # barb
    c.line(8, 5, 10, 6, mt[3])

    # Harpoon 2 (tall center-left: base (15,15) -> tip (14,2))
    c.vline(15, 9, 15, cd[5])
    c.vline(16, 9, 15, fw[3])
    c.vline(15, 2, 9, mt[5])
    c.px(15, 2, mt[6])
    c.line(15, 3, 13, 5, mt[5])
    c.line(15, 4, 17, 6, mt[3])

    # Harpoon 3 (center-right: base (18,16) -> tip (20,3))
    c.line(18, 16, 19, 10, cd[4])
    c.line(19, 16, 20, 10, fw[2])
    c.line(19, 10, 21, 3, mt[4])
    c.px(21, 3, mt[6])
    c.line(21, 4, 19, 5, mt[5])
    c.line(21, 4, 23, 6, mt[3])

    # Harpoon 4 (angled right: base (21,15) -> tip (26,5))
    c.line(21, 15, 23, 11, cd[3])
    c.line(23, 11, 26, 5, mt[4])
    c.px(26, 5, mt[6])
    c.line(26, 6, 24, 6, mt[5])
    c.line(25, 7, 27, 8, mt[3])

    # Snow dust on tub rim & base
    c.hline(19, 24, 14, cw[4])
    c.hline(20, 23, 13, wh[5])
    c.ellipse(22, 27, 3.0, 1.3, wh[4])

    c.outline_silhouette(kr[0], 3, 1, 29, 30)
    c.shadow_ellipse(16, 29, 11.0, 2.0, ik[0])

    # Crisp steel tip glints AFTER outline
    for gx, gy in ((7, 3), (15, 2), (21, 3), (26, 5)):
        c.px(gx, gy, wh[6])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w02-dck-crt (3x2 = 48x32, Class B)
# Snow-flecked stack of salted fish barrels, corded fur bales, and wax-sealed chests.
# ---------------------------------------------------------------------------
def make_dck_crt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    mt = R["steel"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    rd = R["red"]
    tl = R["teal"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # 1) Back-center corded fur & pelt bale (x=17..36, y=5..22)
    c.chamfer_rect(17, 5, 36, 21, 3, ch[3])
    c.chamfer_rect(18, 5, 35, 12, 2, cd[4])
    # Shaggy layered grey-brown wolf/reindeer fur texture
    for fx in range(19, 35, 2):
        c.px(fx, 8, cd[6])
        c.px(fx + 1, 10, sw[4])
        c.px(fx, 13, ch[4])
    # Tightly lashed hemp binding cords around fur bale
    for cx_cord in (22, 27, 32):
        c.vline(cx_cord, 5, 20, yl[4])
        c.vline(cx_cord + 1, 5, 20, ch[2])
    c.hline(17, 36, 11, yl[4])
    draw_snow_cap(c, 25, 5.8, 5.5, 1.8)

    # 2) Left upright salted-fish barrel (x=5..19, y=8..27)
    for y in range(10, 28):
        bulge = 1 if 14 <= y <= 23 else 0
        for x in range(6 - bulge, 19 + bulge):
            col = fw[4] if x < 11 else (fw[3] if x < 15 else fw[1])
            if x in (9, 13, 16):
                col = dw[2]
            c.px(x, y, col)
    # Iron barrel hoops
    for hy in (13, 23):
        c.hline(5, 19, hy, mt[2])
        c.hline(6, 12, hy, mt[4])
    # 3/4 oval barrel head with salted silver fish tail peeking / packed salt & snow
    c.ellipse(12, 10, 6.5, 2.8, fw[4])
    c.ellipse(12, 10, 5.0, 1.9, cw[4])
    # Two salted silver herring tails/bodies packed in salt on top
    c.line(9, 10, 13, 9, mt[5])
    c.line(11, 11, 15, 10, tl[4])
    draw_snow_cap(c, 9.5, 9.0, 3.2, 1.4)
    # Branded Nordic rune on barrel front
    c.vline(11, 16, 20, dw[1])
    c.line(11, 17, 13, 19, dw[1])

    # 3) Front-right iron-bound merchant chest with crimson wax seal (x=21..43, y=14..28)
    # 5px 3/4 flat chest lid top plane (y=14..18) + front face (y=19..28)
    c.rect(21, 14, 43, 28, wd[2])
    c.rect(22, 14, 42, 18, fw[4])
    c.hline(22, 42, 14, fw[5])
    c.hline(21, 43, 19, dw[1])
    c.rect(22, 20, 42, 27, fw[3])
    c.rect(35, 20, 42, 27, fw[2])
    # Iron corner bands & center strap
    for sx in (21, 22, 31, 32, 42, 43):
        c.vline(sx, 14, 28, mt[2] if sx > 32 else mt[3])
    for sx in (22, 31, 42):
        c.vline(sx, 14, 18, mt[5])
    # Iron lock escutcheon + dangling crimson wax ribbon seal!
    c.rect(30, 18, 33, 22, mt[4])
    c.px(31, 20, dw[0])
    # Wax ribbon & round red seal
    c.vline(34, 19, 23, rd[3])
    c.ellipse(34.5, 24.0, 1.8, 1.8, rd[2])
    c.px(34, 24, rd[4])
    c.px(34, 23, rd[5])

    # Snow patch on chest lid right corner
    draw_snow_cap(c, 38.5, 15.2, 3.8, 1.6)

    c.outline_silhouette(dw[0], 3, 3, 45, 30)
    c.shadow_ellipse(24, 29, 19.5, 2.2, ik[0])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w02-dck-plk (4x2 = 64x32, Class B)
# Weathered frost-rimmed wooden jetty deck segment framed by iced pilings.
# ---------------------------------------------------------------------------
def make_dck_plk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    mt = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ik = R["ink"]

    # Under-deck cross-bracing & shadow apron (y=20..27)
    c.rect(7, 20, 56, 25, dw[1])
    c.thick_line(9, 20, 26, 26, 1.0, dw[3])
    c.thick_line(26, 26, 43, 20, 1.0, dw[3])
    c.thick_line(37, 20, 54, 26, 1.0, dw[3])

    # Back corner pilings (left x=4..9, right x=54..59, y=4..16)
    for px0 in (4, 54):
        c.rect(px0, 5, px0 + 5, 16, wd[3])
        c.vline(px0, 5, 16, cd[5])
        c.vline(px0 + 5, 5, 16, dw[2])
        draw_snow_cap(c, px0 + 2.5, 4.8, 3.2, 1.6)

    # Broad 3/4 horizontal planked jetty deck top plane (x=6..57, y=7..20)
    c.rect(6, 7, 57, 20, wd[3])
    # Transverse weathered oak deck planks (each 3px wide with dark 1px gap & nail dots)
    for idx, px0 in enumerate(range(7, 56, 4)):
        px1 = min(56, px0 + 2)
        tone = cd[4] if idx % 3 == 0 else (wd[4] if idx % 2 == 0 else fw[3])
        c.rect(px0, 8, px1, 19, tone)
        c.vline(px0, 8, 19, cd[5] if idx % 2 == 0 else wd[5])
        if px1 + 1 <= 56:
            c.vline(px1 + 1, 7, 20, dw[2])
        # Iron deck spikes
        c.px(px0 + 1, 9, mt[3])
        c.px(px0 + 1, 18, mt[2])

    # Side stringer curb rails (back y=7..8, front fascia beam y=20..23)
    c.hline(6, 57, 7, cd[5])
    c.rect(6, 20, 57, 22, wd[2])
    c.hline(6, 57, 20, wd[4])
    c.hline(6, 57, 22, dw[1])

    # Frost & windblown snow drifts on jetty deck edges
    draw_snow_cap(c, 16, 9.0, 5.5, 1.8)
    draw_snow_cap(c, 45, 18.0, 6.0, 1.8)
    c.hline(28, 36, 8, cw[4])
    c.hline(30, 34, 7, wh[5])

    # Front corner pilings (left x=4..9, right x=54..59, y=12..28) with icy waterline rime
    for px0 in (4, 54):
        c.rect(px0, 13, px0 + 5, 28, wd[3])
        c.vline(px0, 13, 28, cd[5])
        c.vline(px0 + 1, 13, 28, wd[4])
        c.vline(px0 + 4, 13, 28, wd[1])
        c.vline(px0 + 5, 13, 28, dw[2])
        # Iron rope ring bolt
        c.rect(px0 + 1, 17, px0 + 4, 18, mt[2])
        c.px(px0 + 2, 17, mt[5])
        # Icy turquoise waterline rime collar at bottom (y=25..28)
        c.rect(px0, 26, px0 + 5, 28, gl[4])
        c.hline(px0, px0 + 4, 25, gl[5])
        c.hline(px0 + 1, px0 + 3, 26, wh[5])
        draw_snow_cap(c, px0 + 2.5, 12.5, 3.2, 1.6)

    c.outline_silhouette(dw[0], 2, 2, 61, 30)
    c.shadow_rect(8, 28, 55, 29, ik[0])

    # Glistening cyan icicles hanging under jetty fascia beam AFTER outline
    for ix, ilen in ((14, 3), (21, 2), (32, 4), (41, 2), (49, 3)):
        c.vline(ix, 23, 22 + ilen, gl[5])
        c.px(ix, 23, wh[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w02-dck-bol", 2, 2, "Class B", make_dck_bol),
    ("sn-w02-dck-anc", 2, 2, "Class B", make_dck_anc),
    ("sn-w02-dck-oar", 3, 2, "Class B", make_dck_oar),
    ("sn-w02-dck-skf", 4, 2, "Class B", make_dck_skf),
    ("sn-w02-dck-crn", 3, 4, "Class A", make_dck_crn),
    ("sn-w02-dck-net", 3, 3, "Class A", make_dck_net),
    ("sn-w02-dck-lgt", 2, 4, "Class A", make_dck_lgt),
    ("sn-w02-dck-whl", 2, 2, "Class B", make_dck_whl),
    ("sn-w02-dck-crt", 3, 2, "Class B", make_dck_crt),
    ("sn-w02-dck-plk", 4, 2, "Class B", make_dck_plk),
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
    cell_w, cell_h = 368, 456
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 24, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN02 Frost Taiga & Fjord Wild - Batch sn02_b06 Viking Fjord Dock Props (4x QA | snow-north.json)",
        fill=(231, 243, 255, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 35, 50, 255),
            outline=(66, 86, 110, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 14
        stage_zone_h = 336
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 52, 70, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 64, 84, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 90, 116, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 90, 116, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(108, 136, 166, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 60, 255), outline=(112, 142, 174, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(231, 243, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(163, 184, 206, 255))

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

    verify_against_catalog("sn02_b06", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
