#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI01 batch si01_b06.

Slug: si01_airship_dock_skyport / Batch: si01_b06
Title: 하늘항구 여관·선술집·비행사 라운지·구름 테라스 (10)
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
# 1. si-w01-inn-bar (4x2 = 64x32, Class B)
# Curved cream-marble and cedar sky-inn bar lined with brass taps and crystal goblets.
# ---------------------------------------------------------------------------
def make_inn_bar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    wh = R["white"]
    cr = R["cream"]
    fw = R["floorwood"]
    wd = R["wood"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    gl = R["glass"]
    tl = R["teal"]
    bl = R["blue"]

    # Curved front cedar apron (y=15..28, x=4..59)
    c.chamfer_rect(4, 15, 59, 27, 4, fw[2])
    c.chamfer_rect(5, 16, 58, 26, 3, fw[3])
    # Recessed arch panels along front elevation with powder-blue & gold trim
    for px0 in (9, 21, 33, 45):
        c.rect(px0, 18, px0 + 9, 25, wd[2])
        c.rect(px0 + 1, 19, px0 + 8, 24, bl[2])
        c.hline(px0 + 2, px0 + 7, 19, bl[4])
        c.frame(px0, 18, px0 + 9, 25, ch[5])
        # Winged gold medallion inside panel
        c.hline(px0 + 3, px0 + 6, 21, yl[4])
        c.px(px0 + 4, 22, og[4])
        c.px(px0 + 5, 22, og[4])

    # Brass footrail near base (y=28)
    c.hline(7, 56, 28, ch[5])
    c.hline(9, 50, 28, yl[4])
    for post_x in (10, 24, 39, 53):
        c.vline(post_x, 26, 29, ch[4])
        c.px(post_x, 28, og[5])

    # Curved cream-marble countertop (3/4 visible top plane y=7..16)
    c.chamfer_rect(3, 7, 60, 16, 4, wh[3])
    c.chamfer_rect(4, 7, 59, 15, 4, wh[5])
    c.hline(8, 55, 7, wh[6])
    c.hline(6, 57, 8, wh[6])
    # Subtle marble veins & inner service well
    c.rect(10, 9, 53, 12, cr[3])
    c.hline(10, 53, 9, cr[1])
    c.hline(7, 56, 15, wh[2])
    c.hline(8, 55, 16, ch[6])  # brass bullnose trim under marble lip

    # Triple brass draft tap tower at center-left (x=24..34, y=2..11)
    c.rect(25, 9, 33, 12, ch[4])
    c.hline(26, 32, 9, yl[4])
    c.rect(27, 4, 31, 9, ch[5])
    c.vline(28, 4, 9, og[5])
    c.hline(24, 34, 4, ch[6])
    for tx in (25, 29, 33):
        c.vline(tx, 2, 6, yl[5])
        c.px(tx, 2, tl[4])  # aether-chilled tap finial
        c.px(tx, 6, ch[3])

    # Crystal goblets & sky-berry carafe on right and left of countertop
    for gx, col_liq in ((13, tl[4]), (17, bl[4]), (42, og[4]), (46, tl[4])):
        c.px(gx, 9, gl[5])
        c.px(gx + 1, 9, gl[6])
        c.px(gx, 10, col_liq)
        c.px(gx + 1, 10, col_liq)
        c.px(gx, 11, gl[4])
        c.px(gx, 12, wh[5])
    # Tall crystal decanter (x=51..54, y=5..12)
    c.rect(51, 8, 54, 12, gl[4])
    c.rect(52, 9, 53, 11, tl[4])
    c.vline(52, 5, 8, gl[6])
    c.px(52, 5, yl[5])

    c.outline_silhouette(ink[0], 1, 1, 62, 30)
    # Crisp cyan crystal gleams drawn after outline
    for tx in (25, 29, 33):
        c.px(tx, 2, tl[5])
    c.px(52, 10, tl[5])
    c.shadow_under(6, 57, 30, 31, ink[2])
    return c


# ---------------------------------------------------------------------------
# 2. si-w01-inn-tbl (3x3 = 48x48, Class A)
# Round terrace cafe table shaded by a striped azure-and-cream sun umbrella with teacups.
# ---------------------------------------------------------------------------
def make_inn_tbl() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    fw = R["floorwood"]
    pk = R["pink"]
    tl = R["teal"]

    # Tripod wrought-brass & marble pedestal base (y=36..44)
    c.ellipse(23.5, 42.0, 9.5, 3.2, wh[2])
    c.ellipse(23.5, 41.2, 8.5, 2.5, wh[4])
    c.hline(17, 30, 40, ch[5])
    # Brass table stem (y=31..40)
    c.rect(22, 31, 25, 40, ch[4])
    c.vline(23, 31, 40, yl[4])

    # Round cream-marble cafe tabletop (3/4 ellipse at y=25..34)
    c.ellipse(23.5, 30.5, 14.5, 6.2, ch[5])  # brass rim
    c.ellipse(23.5, 29.5, 14.0, 5.8, wh[3])
    c.ellipse(23.5, 28.8, 13.0, 5.0, wh[5])
    c.ellipse(23.5, 28.2, 10.5, 3.8, wh[6])

    # Porcelain teacups, teapot & pastry plate on table
    # Teapot left
    c.rect(14, 26, 17, 29, wh[6])
    c.hline(14, 17, 26, bl[4])
    c.px(13, 27, wh[4])
    c.px(18, 27, yl[4])
    # Two teacups right & front
    for cx, cy in ((29, 27), (20, 31)):
        c.rect(cx, cy, cx + 2, cy + 1, wh[6])
        c.px(cx + 1, cy, tl[4])
        c.hline(cx - 1, cx + 3, cy + 2, cw[3])
    # Berry tart plate
    c.hline(25, 28, 31, yl[4])
    c.px(26, 30, pk[3])
    c.px(27, 30, og[4])

    # Central cedar & brass umbrella pole rising from table (x=22..25, y=18..29)
    c.rect(22, 17, 25, 28, fw[2])
    c.vline(23, 17, 28, fw[4])
    c.hline(22, 25, 23, ch[6])

    # Large striped azure-and-cream sun umbrella canopy (y=4..20, x=4..43)
    cx_u, cy_u = 23.5, 14.0
    rx_u, ry_u = 19.0, 9.0
    for y in range(4, 22):
        for x in range(4, 44):
            dx = (x - cx_u) / rx_u
            dy = (y - cy_u) / ry_u
            # Dome upper curve + scalloped lower valance
            if dy <= 0.42 and dx * dx + dy * dy <= 1.0:
                ang = math.atan2(y - (cy_u - 4.0), x - cx_u)
                sector = int(math.floor((ang + math.pi) / (math.pi / 4.0))) % 2
                dist = math.sqrt(dx * dx + dy * dy)
                top_lit = (dx + dy) < -0.15
                if sector == 0:
                    col = bl[5] if top_lit else (bl[4] if dist < 0.82 else bl[3])
                else:
                    col = wh[6] if top_lit else (wh[5] if dist < 0.82 else cw[3])
                c.px(x, y, col)

    # Scalloped front valance skirt (y=17..20, x=5..42)
    for x in range(6, 42):
        lobe = ((x - 6) // 6) % 2
        dip = 1 if ((x - 6) % 6 in (1, 2, 3, 4)) else 0
        for vy in range(17, 19 + dip):
            col = bl[3] if lobe == 0 else cw[3]
            c.px(x, vy, col)
        c.px(x, 19 + dip, yl[4])  # gold fringe pip

    # Gilded finial spire on umbrella crown
    c.rect(22, 3, 25, 5, ch[5])
    c.hline(23, 24, 2, yl[5])
    c.px(23, 3, og[5])

    c.outline_silhouette(ink[0], 2, 1, 45, 45)
    c.shadow_ellipse(23.5, 44.5, 13.0, 2.5, ink[2])
    return c


# ---------------------------------------------------------------------------
# 3. si-w01-inn-sof (3x2 = 48x32, Class B)
# Plush powder-blue cushioned cedar lounge sofa trimmed with gold tassels.
# ---------------------------------------------------------------------------
def make_inn_sof() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    bl = R["blue"]
    cw = R["coolwhite"]
    wh = R["white"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]

    # Cedar cabriole legs (y=25..29)
    for lx in (6, 18, 29, 40):
        c.rect(lx, 25, lx + 2, 28, fw[2])
        c.px(lx + 1, 28, ch[6])  # brass claw foot

    # Curved cedar backrest crown rail (y=4..14, x=5..42)
    c.chamfer_rect(5, 5, 42, 15, 4, fw[3])
    c.hline(9, 38, 4, fw[4])
    c.hline(12, 35, 4, cd[5])
    # Gold wing medallion at top crest
    c.rect(21, 4, 26, 6, ch[6])
    c.hline(22, 25, 4, yl[5])

    # Powder-blue tufted velvet backrest upholstery (y=6..17, x=7..40)
    c.chamfer_rect(7, 6, 40, 17, 3, bl[4])
    c.chamfer_rect(8, 6, 39, 13, 3, bl[5])
    c.hline(11, 36, 6, cw[5])
    # Diamond button-tufting
    for tx in (13, 20, 27, 34):
        c.px(tx, 10, bl[2])
        c.px(tx, 9, cw[5])
        c.px(tx - 3, 13, bl[2])

    # Rolled scroll armrests left & right (x=3..9 and x=38..44, y=12..24)
    for ax0, ax1, hi_x in ((3, 9, 4), (38, 44, 39)):
        c.chamfer_rect(ax0, 12, ax1, 24, 2, bl[3])
        c.chamfer_rect(ax0 + 1, 12, ax1 - 1, 18, 1, bl[5])
        c.hline(ax0 + 1, ax1 - 1, 12, cw[5])
        # Cedar scroll facing on front of arm
        c.ellipse((ax0 + ax1) / 2.0, 19.5, 2.2, 2.2, fw[3])
        c.px(hi_x + 1, 19, yl[4])

    # Three plush powder-blue seat cushions (3/4 top plane y=15..22)
    for sx0 in (10, 19, 28):
        c.chamfer_rect(sx0, 15, sx0 + 8, 22, 1, bl[4])
        c.rect(sx0 + 1, 15, sx0 + 7, 19, bl[5])
        c.hline(sx0 + 2, sx0 + 6, 15, cw[5])
        c.hline(sx0 + 1, sx0 + 7, 21, bl[3])

    # Cream cloud-bolster throw pillows at corners
    for px0 in (10, 32):
        c.chamfer_rect(px0, 12, px0 + 5, 17, 1, wh[5])
        c.hline(px0 + 1, px0 + 4, 12, wh[6])
        c.px(px0 + 2, 14, yl[4])

    # Cedar lower seat rail & gold tassel skirt (y=22..26)
    c.rect(6, 22, 41, 25, fw[2])
    c.hline(7, 40, 22, ch[6])
    for gx in range(8, 41, 4):
        c.px(gx, 23, yl[5])
        c.px(gx, 24, og[4])
        c.px(gx, 25, ch[5])

    c.outline_silhouette(ink[0], 1, 2, 46, 29)
    c.shadow_under(6, 41, 29, 30, ink[2])
    return c


# ---------------------------------------------------------------------------
# 4. si-w01-inn-bed (3x3 = 48x48, Class A)
# Airy four-poster white-and-wood inn bed draped with sheer sky-blue curtains.
# ---------------------------------------------------------------------------
def make_inn_bed() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    gl = R["glass"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]

    # Back headboard & upper frame (x=8..39, y=13..24)
    c.chamfer_rect(9, 13, 38, 25, 2, wh[4])
    c.hline(11, 36, 13, cd[5])
    c.rect(12, 15, 35, 21, cw[3])
    c.px(23, 17, yl[4])
    c.px(24, 17, yl[4])

    # Back sheer sky-blue curtains hanging behind mattress (y=8..26)
    c.rect(9, 8, 15, 25, gl[5])
    c.vline(11, 8, 25, gl[6])
    c.vline(13, 8, 25, bl[4])
    c.rect(32, 8, 38, 25, gl[5])
    c.vline(34, 8, 25, gl[6])
    c.vline(36, 8, 25, bl[4])

    # Mattress & crisp cloud-white + powder-blue duvet (3/4 top plane y=20..39)
    c.rect(8, 21, 39, 40, wh[4])
    # Fluffy twin pillows at head (y=19..24)
    for px0 in (11, 25):
        c.chamfer_rect(px0, 19, px0 + 11, 24, 2, wh[6])
        c.hline(px0 + 2, px0 + 9, 23, cw[3])
        c.hline(px0 + 3, px0 + 8, 20, wh[6])

    # Folded white sheet turn-down (y=24..27)
    c.rect(9, 24, 38, 27, wh[6])
    c.hline(9, 38, 27, cw[3])

    # Sky-blue quilted comforter over bed body (y=28..38)
    c.rect(9, 28, 38, 38, bl[4])
    c.rect(10, 28, 37, 35, bl[5])
    # Gold embroidered runner near foot of bed (y=33..36)
    c.rect(9, 33, 38, 35, yl[4])
    c.hline(9, 38, 33, yl[5])
    for sx in range(12, 37, 6):
        c.px(sx, 34, ch[5])

    # Front cedar-and-white footboard (y=37..43)
    c.rect(8, 38, 39, 42, wh[3])
    c.hline(8, 39, 38, cd[5])
    c.rect(11, 39, 36, 41, cw[2])
    c.hline(12, 35, 40, yl[4])

    # Four tall turned cedar-and-white canopy posts (back x=7..9, 38..40; front x=6..8, 39..41)
    # Back posts
    for bx in (7, 38):
        c.rect(bx, 6, bx + 2, 28, cd[4])
        c.vline(bx, 6, 28, cd[5])
        c.px(bx + 1, 5, yl[5])
    # Canopy top frame & airy white-and-sky valance (y=4..11, x=6..41)
    c.chamfer_rect(6, 4, 41, 10, 2, wh[5])
    c.hline(8, 39, 4, wh[6])
    c.rect(8, 5, 39, 8, gl[6])
    c.hline(6, 41, 9, bl[4])
    # Scalloped sheer valance with gold pips
    for vx in range(7, 41, 3):
        c.px(vx, 10, gl[5])
        c.px(vx + 1, 10, wh[6])
        c.px(vx + 1, 11, yl[4])

    # Front posts & tied-back sheer sky-blue drapes (x=6..11 and x=36..41, y=7..44)
    for fx, curtain_dir in ((6, 1), (39, -1)):
        c.rect(fx, 6, fx + 2, 44, fw[3])
        c.vline(fx, 6, 44, cd[5])
        c.rect(fx, 4, fx + 2, 5, yl[5])
        # Tied sheer drape beside front post (y=10..37)
        cx0 = fx + 2 if curtain_dir == 1 else fx - 3
        c.rect(cx0, 10, cx0 + 2, 25, gl[5])
        c.vline(cx0 + 1, 10, 25, gl[6])
        c.hline(cx0 - 1, cx0 + 2, 25, yl[5])  # gold tieback cord
        c.rect(cx0, 26, cx0 + 2, 36, bl[5])
        c.vline(cx0, 26, 36, gl[6])

    c.outline_silhouette(ink[0], 4, 2, 43, 45)
    c.shadow_under(7, 40, 45, 46, ink[2])
    return c


# ---------------------------------------------------------------------------
# 5. si-w01-inn-fpl (3x3 = 48x48, Class A)
# Elegant white-marble skyport lounge hearth glowing with warm amber embers.
# ---------------------------------------------------------------------------
def make_inn_fpl() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    tl = R["teal"]
    gl = R["glass"]

    # Raised white-marble hearth slab base (3/4 floor step y=38..44, x=4..43)
    c.chamfer_rect(4, 38, 43, 44, 2, wh[3])
    c.chamfer_rect(5, 38, 42, 42, 2, wh[5])
    c.hline(6, 41, 38, wh[6])
    c.hline(5, 42, 43, cw[1])

    # Chimney breast rising above mantel (x=11..36, y=3..17)
    c.rect(11, 4, 36, 17, wh[4])
    c.rect(12, 4, 35, 7, wh[5])  # top plane of chimney ledge
    c.hline(12, 35, 4, wh[6])
    # Winged brass sky-compass plaque centered on overmantel
    c.frame(16, 8, 31, 15, cw[2])
    c.ellipse(23.5, 11.5, 4.0, 2.5, ch[5])
    c.hline(18, 29, 11, yl[5])
    c.px(23, 11, tl[4])
    c.px(24, 11, tl[4])

    # Wide classical marble mantelpiece shelf (3/4 top plane y=16..21, x=5..42)
    c.chamfer_rect(5, 16, 42, 21, 1, wh[4])
    c.rect(6, 16, 41, 19, wh[6])
    c.hline(6, 41, 20, cw[2])
    c.hline(7, 40, 21, ch[6])  # gold frieze strip

    # Mantel ornaments: brass airship clock + twin cyan crystal candlesticks
    for lx in (9, 37):
        c.vline(lx, 12, 16, ch[5])
        c.px(lx, 11, tl[4])
    c.rect(21, 13, 26, 16, ch[5])
    c.rect(22, 14, 25, 15, wh[6])

    # Fluted marble pilasters left & right (x=7..13 and x=34..40, y=22..38)
    for px0 in (7, 34):
        c.rect(px0, 22, px0 + 6, 38, wh[4])
        c.vline(px0 + 1, 23, 37, wh[6])
        c.vline(px0 + 3, 23, 37, cw[2])
        c.vline(px0 + 5, 23, 37, wh[5])
        c.hline(px0, px0 + 6, 22, yl[4])
        c.hline(px0, px0 + 6, 37, cw[2])

    # Arched firebox surround & dark slate interior (x=14..33, y=22..38)
    c.rect(14, 22, 33, 38, wh[3])
    c.chamfer_rect(15, 24, 32, 38, 4, st[0])
    c.chamfer_rect(16, 25, 31, 38, 3, ink[1])
    # Keystone arch trim
    c.rect(22, 22, 25, 24, yl[4])

    # Charred logs, brass andirons & glowing warm amber embers (y=31..38)
    c.hline(17, 30, 36, ch[2])
    c.hline(18, 29, 35, rd[3])
    c.ellipse(23.5, 34.0, 5.5, 2.5, og[3])
    c.ellipse(23.5, 33.5, 4.0, 2.0, og[4])
    # Flickering flame tongues
    for fx, fh in ((20, 30), (23, 28), (26, 29), (28, 31)):
        c.vline(fx, fh, 34, og[4])
        c.vline(fx, fh + 1, 34, og[5])
    # Brass andirons in front
    for ax in (17, 30):
        c.vline(ax, 33, 38, ch[5])
        c.px(ax, 33, yl[5])

    c.outline_silhouette(ink[0], 2, 2, 45, 45)
    # Bright ember & crystal glow pixels AFTER outline
    c.px(23, 31, yl[5])
    c.px(24, 32, wh[6])
    c.px(9, 11, tl[5])
    c.px(37, 11, tl[5])
    c.px(23, 11, tl[5])
    c.shadow_under(5, 42, 45, 46, ink[2])
    return c


# ---------------------------------------------------------------------------
# 6. si-w01-inn-keg (2x2 = 32x32, Class B)
# Polished cedar cider cask with brass spigot and stacked ceramic mugs.
# ---------------------------------------------------------------------------
def make_inn_keg() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    fw = R["floorwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]
    bl = R["blue"]

    # Timber X-cradle stand under cask (y=19..28, x=4..22)
    c.rect(5, 21, 21, 27, wd[2])
    c.rect(5, 20, 8, 28, wd[3])
    c.rect(18, 20, 21, 28, wd[3])
    c.hline(6, 20, 23, wd[4])

    # Horizontal polished cedar cider barrel (3/4 rounded cylinder x=4..22, y=7..22)
    c.chamfer_rect(4, 7, 22, 22, 3, fw[2])
    c.chamfer_rect(5, 8, 21, 19, 2, fw[3])
    c.chamfer_rect(6, 8, 20, 14, 2, fw[4])
    c.hline(7, 19, 9, cd[5])  # sunlit top stave
    # Stave lines
    c.hline(5, 21, 13, fw[2])
    c.hline(5, 21, 17, wd[2])
    # Twin gleaming brass hoops
    for hx in (7, 18):
        c.vline(hx, 8, 21, ch[5])
        c.vline(hx + 1, 8, 21, ch[4])
        c.px(hx, 9, yl[5])
        c.px(hx, 10, og[5])

    # Front circular barrel head & brass spigot (center-front at x=12..14, y=15..21)
    c.ellipse(13.0, 16.0, 4.5, 4.5, fw[3])
    c.ellipse_ring(13.0, 16.0, 4.5, 4.5, ch[5], 32)
    # Brass tap spigot jutting forward
    c.rect(12, 17, 14, 20, ch[6])
    c.hline(11, 15, 16, yl[5])
    c.px(13, 21, og[5])

    # Stacked sky-ceramic mugs beside barrel on right (x=22..28, y=16..28)
    # Small wooden stool/crate for mugs
    c.rect(21, 22, 28, 28, wd[3])
    c.hline(21, 28, 22, cd[4])
    # Bottom two mugs
    for mx in (21, 25):
        c.rect(mx, 18, mx + 3, 22, wh[5])
        c.hline(mx, mx + 3, 20, bl[4])
        c.hline(mx, mx + 3, 18, wh[6])
        c.px(mx + 3, 19, wh[3])
    # Top mug with foamy cider head
    c.rect(23, 13, 26, 17, wh[5])
    c.hline(23, 26, 15, bl[4])
    c.hline(23, 26, 13, yl[5])
    c.px(24, 12, wh[6])

    c.outline_silhouette(ink[0], 2, 5, 30, 29)
    c.shadow_under(5, 28, 29, 30, ink[2])
    return c


# ---------------------------------------------------------------------------
# 7. si-w01-inn-sgn (2x3 = 32x48, Class A)
# Ornate wrought-brass street bracket sign displaying a golden winged chalice.
# ---------------------------------------------------------------------------
def make_inn_sgn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    nv = R["navy"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]

    # Fluted white-marble pedestal & street post on left (x=5..10, y=5..44)
    c.chamfer_rect(3, 39, 13, 44, 1, wh[3])
    c.rect(4, 39, 12, 41, wh[5])
    c.hline(5, 11, 39, wh[6])
    # Tall marble & brass post
    c.rect(6, 7, 9, 39, wh[4])
    c.vline(7, 7, 39, wh[6])
    c.vline(9, 7, 39, cw[2])
    # Brass collar bands & top finial
    for by in (10, 24, 37):
        c.hline(5, 10, by, ch[5])
        c.px(6, by, yl[5])
    c.rect(6, 4, 9, 6, ch[6])
    c.hline(7, 8, 3, yl[5])

    # Wrought-brass scroll bracket arm extending right (x=10..28, y=8..15)
    c.hline(10, 28, 10, ch[5])
    c.hline(10, 27, 9, yl[4])
    c.px(28, 9, yl[5])
    # Diagonal scroll brace & curl
    c.line(10, 16, 18, 10, ch[5])
    c.px(13, 12, yl[4])
    c.px(24, 8, ch[5])
    c.px(25, 7, yl[4])
    c.px(26, 8, ch[5])

    # Hanging chains at x=15 and x=25 (y=11..14)
    c.vline(15, 11, 14, ch[6])
    c.vline(25, 11, 14, ch[6])

    # Royal azure-and-navy shield plaque (x=12..28, y=14..32)
    c.chamfer_rect(12, 14, 28, 31, 2, ch[5])
    c.chamfer_rect(13, 15, 27, 30, 2, nv[2])
    c.chamfer_rect(14, 16, 26, 28, 1, bl[3])
    c.hline(14, 26, 15, yl[4])

    # Golden winged chalice emblem centered on plaque (center x=20, y=18..28)
    # Left & right feathered wings
    c.line(15, 19, 18, 22, wh[6])
    c.line(15, 21, 18, 23, cw[4])
    c.line(25, 19, 22, 22, wh[6])
    c.line(25, 21, 22, 23, cw[4])
    # Golden chalice bowl, stem & foot
    c.rect(18, 19, 22, 22, og[4])
    c.hline(18, 22, 19, yl[5])
    c.vline(20, 23, 26, og[4])
    c.hline(18, 22, 27, yl[5])
    c.px(20, 17, wh[6])  # sparkling star above cup

    c.outline_silhouette(ink[0], 1, 1, 30, 45)
    c.px(20, 17, wh[6])
    c.shadow_under(3, 14, 45, 46, ink[2])
    return c


# ---------------------------------------------------------------------------
# 8. si-w01-inn-chr (2x2 = 32x32, Class B)
# Curved woven-rattan deck armchair topped with a fluffy cream pillow.
# ---------------------------------------------------------------------------
def make_inn_chr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    cd = R["cedar"]
    yl = R["yellow"]
    ch = R["cha"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]

    # Four splayed rattan legs with brass ferrules (y=23..28)
    for lx in (7, 11, 20, 24):
        c.vline(lx, 23, 27, ch[4])
        c.px(lx, 27, yl[4])

    # Curved barrel-back rattan shell (3/4 view x=6..25, y=5..24)
    c.chamfer_rect(6, 5, 25, 23, 4, ch[5])
    c.chamfer_rect(7, 6, 24, 22, 3, yl[3])
    c.hline(10, 21, 5, yl[5])
    # Woven wicker checkerboard lattice texture on backrest & arms
    for wy in range(7, 22):
        for wx in range(7, 25):
            if c.get_alpha(wx, wy) == 255:
                if (wx + wy) % 2 == 0:
                    c.px(wx, wy, yl[4] if wy < 14 else ch[5])
                else:
                    c.px(wx, wy, ch[4] if wy < 14 else ch[3])

    # Rolled rattan rim around backrest and armrests
    c.hline(9, 22, 6, yl[5])
    c.vline(7, 9, 20, yl[4])
    c.vline(24, 9, 20, ch[5])

    # Powder-blue seat pad inside chair (3/4 top plane x=9..22, y=15..21)
    c.chamfer_rect(9, 15, 22, 21, 1, bl[4])
    c.rect(10, 15, 21, 19, bl[5])
    c.hline(10, 21, 21, bl[3])

    # Fluffy cream cloud pillow leaning against backrest (x=10..21, y=10..16)
    c.chamfer_rect(10, 10, 21, 16, 2, wh[5])
    c.chamfer_rect(11, 10, 20, 14, 1, wh[6])
    c.hline(11, 20, 16, cw[3])
    c.px(15, 13, yl[4])
    c.px(16, 13, yl[4])

    c.outline_silhouette(ink[0], 4, 3, 27, 29)
    c.shadow_ellipse(15.5, 28.5, 9.5, 2.0, ink[2])
    return c


# ---------------------------------------------------------------------------
# 9. si-w01-inn-tea (2x2 = 32x32, Class B)
# Two-tier brass tea trolley carrying a porcelain teapot, scones, and sky-berry tarts.
# ---------------------------------------------------------------------------
def make_inn_tea() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    pk = R["pink"]
    tl = R["teal"]

    # Spoked brass wheels at bottom (y=22..28)
    for wx in (9, 22):
        c.ellipse(wx, 25.5, 3.2, 3.2, ch[4])
        c.ellipse(wx, 25.5, 1.8, 1.8, yl[4])
        c.px(wx, 25, og[5])

    # Four vertical brass corner struts + curved push handle on left (x=4..7, y=9..15)
    for sx in (7, 24):
        c.vline(sx, 10, 24, ch[5])
        c.vline(sx + 1, 10, 24, yl[4])
    c.hline(4, 7, 10, yl[5])
    c.vline(4, 10, 14, ch[5])
    c.hline(4, 7, 14, ch[4])

    # Lower tier tray (y=19..23, x=7..25) with stacked plates & cream pitcher
    c.rect(7, 19, 25, 22, wh[4])
    c.hline(7, 25, 19, yl[5])
    c.hline(7, 25, 22, ch[5])
    # Stacked porcelain plates & blue napkin
    c.rect(10, 17, 15, 19, wh[6])
    c.hline(10, 15, 18, bl[4])
    c.rect(18, 16, 21, 19, bl[4])
    c.px(19, 16, wh[6])

    # Upper tier silver/white tray with brass gallery rail (3/4 top plane y=9..15, x=7..25)
    c.chamfer_rect(7, 9, 25, 15, 1, wh[5])
    c.rect(8, 10, 24, 13, cw[4])
    c.frame(7, 9, 25, 15, yl[5])
    c.hline(7, 25, 15, ch[5])

    # Porcelain sky-teapot on upper left (x=9..14, y=5..12)
    c.chamfer_rect(9, 6, 14, 11, 1, wh[6])
    c.hline(10, 13, 8, bl[4])
    c.hline(10, 13, 5, yl[5])  # gold lid knob
    c.px(8, 8, wh[5])  # handle
    c.px(15, 7, wh[6])  # spout

    # Golden scones & pink sky-berry tarts on tiered cake stand (x=17..23, y=6..12)
    c.rect(17, 10, 23, 12, wh[6])
    c.px(18, 9, og[4])
    c.px(19, 9, yl[5])
    c.px(21, 9, pk[3])
    c.px(22, 9, pk[4])
    c.px(20, 7, tl[4])  # small crystal sugar bowl

    c.outline_silhouette(ink[0], 2, 3, 28, 29)
    c.shadow_under(6, 25, 29, 30, ink[2])
    return c


# ---------------------------------------------------------------------------
# 10. si-w01-inn-rug (3x2 = 48x32, Class B, decal=True)
# Flat sky-blue and cream woven rug embroidered with gold compass stars.
# ---------------------------------------------------------------------------
def make_inn_rug() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    bl = R["blue"]
    nv = R["navy"]
    wh = R["white"]
    cw = R["coolwhite"]
    yl = R["yellow"]
    og = R["orange"]
    ch = R["cha"]

    # Flat woven rug body (x=5..42, y=4..27) — NO drop shadow (decal=True)
    c.rect(5, 4, 42, 27, ink[1])
    c.rect(6, 5, 41, 26, nv[2])
    # Cream & gold Greek-key / cloud border frame
    c.frame(7, 6, 40, 25, yl[4])
    c.frame(8, 7, 39, 24, wh[5])
    c.rect(9, 8, 38, 23, bl[3])
    c.rect(10, 9, 37, 22, bl[4])

    # Woven weft texture subtle checker inside field
    for ry in range(9, 23):
        for rx in range(10, 38):
            if (rx + ry) % 4 == 0:
                c.px(rx, ry, bl[5])

    # Corner cloud-scroll & star motifs
    for cx0, cy0 in ((11, 10), (33, 10), (11, 19), (33, 19)):
        c.rect(cx0, cy0, cx0 + 3, cy0 + 2, cw[5])
        c.px(cx0 + 1, cy0 + 1, yl[5])

    # Central embroidered gold compass star rose (center x=23.5, y=15.5)
    c.ellipse(23.5, 15.5, 7.0, 4.8, nv[2])
    c.ellipse_ring(23.5, 15.5, 7.0, 4.8, yl[4], 40)
    c.ellipse(23.5, 15.5, 5.2, 3.4, bl[5])
    # 8-point compass star
    c.hline(17, 30, 15, yl[5])
    c.hline(17, 30, 16, og[4])
    c.vline(23, 10, 21, yl[5])
    c.vline(24, 10, 21, og[4])
    c.rect(22, 14, 25, 17, wh[6])
    c.rect(23, 15, 24, 16, og[5])

    # Cream & gold woven fringe tassels along left and right ends (x=3..4 and x=43..44)
    for fy in range(5, 27, 2):
        c.hline(3, 4, fy, wh[5])
        c.px(3, fy, yl[5])
        c.hline(43, 44, fy, wh[5])
        c.px(44, fy, yl[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w01-inn-bar", 4, 2, "B", make_inn_bar),
    ("si-w01-inn-tbl", 3, 3, "A", make_inn_tbl),
    ("si-w01-inn-sof", 3, 2, "B", make_inn_sof),
    ("si-w01-inn-bed", 3, 3, "A", make_inn_bed),
    ("si-w01-inn-fpl", 3, 3, "A", make_inn_fpl),
    ("si-w01-inn-keg", 2, 2, "B", make_inn_keg),
    ("si-w01-inn-sgn", 2, 3, "A", make_inn_sgn),
    ("si-w01-inn-chr", 2, 2, "B", make_inn_chr),
    ("si-w01-inn-tea", 2, 2, "B", make_inn_tea),
    ("si-w01-inn-rug", 3, 2, "B", make_inn_rug),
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
    cell_w, cell_h = 336, 380
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 26, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI01 Airship Dock Skyport - Batch si01_b06 Sky Inn & Lounge Terrace (4x QA | sky-island.json)",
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
        stage_zone_h = 276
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

    verify_against_catalog("si01_b06", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
