#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM02 batch gm02_b07.

Slug: gm02_crypt_cathedral_cemetery / Batch: gm02_b07
Title: 고딕 첨탑 종탑·석조 아치·버팀벽·가고일 배수구·첨탑 (10)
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

BATCH_NAME = "gm02_b07"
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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


def draw_torch_flame(c: Canvas, fx: int, fy: int) -> None:
    """Bright flickering amber torch flame drawn AFTER outline_silhouette."""
    og = R["orange"]
    wh = R["white"]
    c.rect(fx - 1, fy - 2, fx + 1, fy, og[4])
    c.px(fx, fy, wh[6])
    c.px(fx, fy - 1, og[5])
    c.px(fx - 1, fy - 3, og[3])
    c.px(fx, fy - 3, og[4])
    c.px(fx, fy - 4, og[3])
    c.px(fx + 1, fy - 2, og[3])


# ---------------------------------------------------------------------------
# 1. gm-w02-arc-fly (4x4 = 64x64, Class A)
# Dramatic curved grey-stone gothic flying buttress arch with carved pinnacle spire.
# ---------------------------------------------------------------------------
def make_arc_fly() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    st = R["stone"]
    fg = R["flagstone"]
    ku = R["kuro"]
    ib = R["ibushi"]
    ms = R["moss"]
    ink = R["ink"]

    # Left heavy outer buttress pier (x=4..19, y=20..58)
    # 3/4 Top stone cornice shelf on outer pier (y=20..25, 6px deep)
    c.rect(4, 20, 19, 25, st[4])
    c.hline(5, 18, 20, st[6])
    c.hline(4, 19, 25, st[5])
    c.rect(5, 26, 18, 53, st[2])
    c.rect(6, 26, 11, 53, st[4])
    c.vline(6, 26, 53, st[5])
    c.vline(17, 26, 53, st[1])
    # Recessed gothic blind lancet panel on outer pier
    c.rect(9, 30, 14, 48, fg[1])
    c.vline(9, 31, 48, st[1])
    c.vline(14, 31, 48, st[3])
    for my in (29, 37, 45):
        c.hline(5, 18, my, st[1])
    # Stepped plinth base of outer pier (y=53..59)
    c.rect(3, 53, 20, 55, st[4])
    c.rect(3, 56, 20, 59, st[2])

    # Carved pinnacle spire rising from outer pier top (x=7..16, y=3..22)
    c.vline(11, 2, 5, ku[2])
    c.hline(10, 12, 3, ib[6])
    c.poly([(11.5, 5), (7, 19), (16, 19)], st[3])
    c.poly([(11.5, 5), (7, 19), (11.5, 19)], st[5])
    # Crocket stone spurs along pinnacle slopes
    for cy, dx in ((9, 2), (13, 4), (17, 5)):
        c.px(11 - dx, cy, st[6])
        c.px(12 + dx, cy, st[3])
    c.rect(7, 19, 16, 21, st[4])
    c.hline(7, 16, 21, st[2])

    # Right cathedral nave wall pier stub (x=47..59, y=8..59)
    # 3/4 Top stone slab on nave wall pier (y=8..14, 7px deep parallel horizontal plane!)
    c.rect(47, 8, 59, 14, st[4])
    c.hline(48, 58, 8, st[6])
    c.hline(47, 59, 14, st[5])
    c.rect(48, 15, 59, 53, st[2])
    c.rect(49, 15, 53, 53, st[4])
    c.vline(58, 15, 53, st[1])
    for my in (22, 30, 38, 46):
        c.hline(48, 59, my, st[1])
        c.hline(49, 57, my + 1, st[3])
    c.rect(46, 53, 60, 55, st[4])
    c.rect(46, 56, 60, 59, st[2])

    # Sweeping curved stone flying-buttress arch linking left pier (x=18, y=28..42) to right wall (x=48, y=15..29)
    for x in range(18, 49):
        t = (x - 18) / 30.0
        # Inclined top coping plane (5px 3/4 upper surface!)
        y_top = int(round(27 - 13 * t))
        # Curved arch soffit underside
        arc_lift = math.sin(t * math.pi) * 6.5
        y_bot = int(round(43 - 13 * t - arc_lift))
        c.vline(x, y_top, y_top + 4, st[5])
        c.px(x, y_top, st[6])
        c.px(x, y_top + 4, st[4])
        if y_top + 5 <= y_bot:
            c.vline(x, y_top + 5, y_bot, st[2])
            c.px(x, y_bot, st[1])
        if x % 5 == 0 and y_top + 5 <= y_bot:
            c.vline(x, y_top + 1, y_bot - 1, st[1])  # radial voussoir joint

    # Pierced gothic spandrel roundel inside flyer masonry (cx=31, cy=27)
    c.ellipse(31.0, 27.5, 3.2, 3.2, st[1])
    c.ellipse(31.0, 27.5, 2.0, 2.0, None)

    # Moss accents on coping & base
    c.hline(19, 23, 25, ms[2])
    c.hline(50, 54, 13, ms[3])
    c.hline(6, 10, 55, ms[2])

    c.outline_silhouette(st[0])
    c.ellipse(31.0, 27.5, 1.5, 1.5, None)
    c.shadow_under(5, 22, 61, 62, ink[0])
    c.shadow_under(48, 61, 61, 62, ink[0])
    return c


# ---------------------------------------------------------------------------
# 2. gm-w02-arc-spi (2x5 = 32x80, Class A)
# Slender carved limestone gothic pinnacle spire studded with crocket ornaments.
# ---------------------------------------------------------------------------
def make_arc_spi() -> Canvas:
    c = Canvas(2, 5)  # 32x80
    st = R["stone"]
    fg = R["flagstone"]
    ku = R["kuro"]
    ib = R["ibushi"]
    ms = R["moss"]
    ink = R["ink"]

    # Wrought-iron trefoil cross finial at apex (y=2..9)
    c.vline(15, 2, 9, ku[3])
    c.vline(16, 2, 9, ib[6])
    c.hline(13, 18, 5, ib[5])
    c.px(15, 2, ib[7])

    # Tapered octagonal limestone spire (y=10..39)
    for y in range(10, 40):
        hw = 1 + int((y - 10) * 6.5 / 29.0)
        c.hline(15 - hw, 15, y, st[5])
        c.hline(16, 16 + hw, y, st[2])
        c.px(15 - hw + 1, y, st[6])
        c.px(15, y, st[4])
        if y in (15, 21, 27, 33, 38):
            # Carved crocket spurs jutting out left & right
            c.hline(15 - hw - 2, 15 - hw, y, st[6])
            c.px(15 - hw - 1, y - 1, st[5])
            c.hline(16 + hw, 16 + hw + 2, y, st[3])
            c.px(16 + hw + 1, y - 1, st[4])

    # 3/4 Square cornice shoulder & mini gablet collar (x=6..25, y=40..47)
    c.chamfer_rect(6, 40, 25, 44, 1, st[4])
    c.hline(7, 24, 40, st[6])
    c.hline(6, 25, 44, st[5])
    c.rect(7, 45, 24, 47, st[2])
    # Pointed mini gablet relief at front center
    c.line(11, 47, 15, 43, st[6])
    c.line(20, 47, 16, 43, st[3])

    # Carved gothic tabernacle shaft with twin blind lancets (x=7..24, y=48..67)
    c.rect(7, 48, 24, 67, st[3])
    c.rect(8, 48, 11, 67, st[4])
    c.vline(8, 48, 67, st[5])
    c.vline(23, 48, 67, st[1])
    # Twin recessed gothic lancet niches
    for nx0, nx1 in ((10, 14), (17, 21)):
        c.rect(nx0, 51, nx1, 64, ink[0])
        c.hline(nx0 + 1, nx1 - 1, 50, ink[0])
        c.vline(nx0, 51, 64, fg[1])
        c.vline(nx1, 51, 64, st[4])
    # Moss patches
    c.hline(8, 11, 65, ms[2])
    c.px(9, 66, ms[3])

    # Stepped 3/4 square plinth base (x=4..27, y=68..76)
    c.chamfer_rect(5, 68, 26, 70, 1, st[5])
    c.rect(5, 71, 26, 72, st[2])
    c.chamfer_rect(4, 73, 27, 74, 1, st[4])
    c.rect(4, 75, 27, 76, st[2])
    c.vline(5, 75, 76, st[3])
    c.vline(26, 75, 76, st[1])

    c.outline_silhouette(st[0])
    c.shadow_under(6, 29, 78, 79, ink[0])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w02-arc-bel (3x5 = 48x80, Class A)
# Pointed gothic stone belfry arch suspending a dark verdigris-patinated bronze bell.
# ---------------------------------------------------------------------------
def make_arc_bel() -> Canvas:
    c = Canvas(3, 5)  # 48x80
    st = R["stone"]
    kw = R["kawara"]
    dw = R["darkwood"]
    ch = R["cha"]
    tl = R["teal"]
    ms = R["moss"]
    ku = R["kuro"]
    ib = R["ibushi"]
    ink = R["ink"]

    # Iron cross finial atop belfry gable (y=2..7)
    c.vline(23, 2, 7, ku[2])
    c.vline(24, 2, 7, ib[5])
    c.hline(21, 26, 4, ib[6])

    # 3/4 Slate-and-stone pitched belfry gable roof (x=5..42, y=7..23)
    # Visible sloped slate roof backs + thick stone coping front verge
    c.poly([(23.5, 7), (4, 22), (43, 22)], kw[2])
    c.poly([(23.5, 7), (4, 22), (23.5, 22)], kw[4])
    # Stone gable coping verge front face
    c.poly([(23.5, 9), (6, 23), (41, 23)], st[3])
    c.line(23, 8, 5, 22, st[6])
    c.line(23, 9, 6, 22, st[5])
    c.line(24, 8, 42, 22, st[4])
    c.line(24, 9, 41, 22, st[2])
    # Carved circular trefoil oculus in stone tympanum (cx=23.5, cy=16.5)
    c.ellipse(23.5, 16.5, 3.2, 3.2, st[1])
    c.ellipse(23.5, 16.5, 1.8, 1.8, ink[0])

    # Left & right stone belfry piers (x=6..13 and x=34..41, y=23..65)
    for px0, px1 in ((6, 13), (34, 41)):
        c.rect(px0, 23, px1, 65, st[2])
        c.rect(px0 + 1, 23, px0 + 3, 65, st[4])
        c.vline(px0 + 1, 23, 65, st[5])
        c.vline(px1 - 1, 23, 65, st[1])
        for my in (30, 38, 46, 54, 61):
            c.hline(px0, px1, my, st[1])
            c.hline(px0 + 1, px1 - 1, my + 1, st[3])

    # Pointed inner arch soffit shoulders (y=23..30)
    for dy in range(7):
        span = 6 - dy
        if span > 0:
            c.hline(14, 14 + span, 23 + dy, st[2])
            c.hline(33 - span, 33, 23 + dy, st[1])

    # Heavy dark-oak bell headstock yoke beam (x=14..33, y=27..30)
    c.rect(14, 27, 33, 30, dw[2])
    c.hline(14, 33, 27, dw[4])
    for ix in (17, 23, 24, 30):
        c.vline(ix, 27, 30, ku[3])
    # Bell wheel pulley on right side (x=30..33, y=26..33)
    c.ellipse_ring(31.5, 29.5, 2.2, 3.5, dw[4])

    # Large bronze bell with verdigris turquoise patina (x=16..31, y=31..48)
    # Crown & shoulder (y=31..35)
    c.rect(20, 31, 27, 33, ch[4])
    c.hline(21, 25, 31, tl[3])
    # Waist & flared sound-bow (y=34..46)
    for y in range(34, 47):
        t = (y - 34) / 12.0
        flare = int(round(3.5 + (t ** 1.7) * 4.5))
        x_l = 23 - flare
        x_r = 24 + flare
        c.hline(x_l, x_r, y, ch[3])
        c.hline(x_l + 1, x_l + 3, y, ch[5])  # warm bronze highlight left
        c.px(x_l + 2, y, ch[6])
        c.hline(x_r - 2, x_r, y, ch[1])      # deep bronze shadow right
    # Verdigris oxidation streaks & horizontal inscription band
    c.hline(19, 28, 36, tl[3])
    c.hline(20, 24, 37, tl[4])
    c.vline(21, 36, 43, tl[3])
    c.vline(22, 38, 44, ms[4])
    c.vline(26, 37, 42, tl[2])
    c.hline(17, 30, 44, tl[3])
    # 3/4 Elliptical underside bell mouth & iron clapper ball (y=46..50)
    c.ellipse(23.5, 46.5, 7.5, 2.2, ch[1])
    c.ellipse(23.5, 46.8, 6.0, 1.5, ink[0])
    c.ellipse(23.5, 48.5, 2.0, 2.0, ib[5])
    c.px(23, 48, ib[7])

    # Braided bell-pull rope dangling on right inside arch (x=31, y=33..62)
    for ry in range(33, 62):
        c.px(31, ry, ch[6] if ry % 2 == 0 else ch[4])
    c.rect(30, 60, 32, 62, ch[5])  # knotted rope grip

    # Wide 3/4 stone belfry deck & stepped base linking both piers (x=4..43, y=64..75)
    c.chamfer_rect(4, 64, 43, 69, 1, st[4])  # 6px deep 3/4 stone floor slab!
    c.hline(5, 42, 64, st[5])
    c.hline(4, 43, 69, st[5])
    c.rect(4, 70, 43, 75, st[2])
    c.hline(4, 43, 72, st[1])
    c.hline(5, 42, 73, st[3])
    for jx in (14, 24, 34):
        c.vline(jx, 70, 75, st[1])
    # Moss patches on base
    c.hline(7, 12, 68, ms[2])
    c.hline(35, 40, 74, ms[2])

    c.outline_silhouette(st[0])
    c.shadow_under(6, 45, 77, 78, ink[0])
    return c


# ---------------------------------------------------------------------------
# 4. gm-w02-arc-gtw (4x4 = 64x64, Class A)
# Tall pointed gothic stone archway with weathered voussoirs and iron wall torches.
# ---------------------------------------------------------------------------
def make_arc_gtw() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    st = R["stone"]
    fg = R["flagstone"]
    fl = R["foliage"]
    ms = R["moss"]
    ku = R["kuro"]
    stl = R["steel"]
    ink = R["ink"]

    # 3/4 Top stone coping entablature (x=4..59, y=4..11 -> 8px deep parallel horizontal top!)
    c.chamfer_rect(4, 4, 59, 11, 1, st[4])
    c.hline(5, 58, 4, st[6])
    c.hline(5, 58, 5, st[5])
    c.hline(4, 59, 11, st[5])
    for jx in (14, 26, 38, 50):
        c.vline(jx, 4, 11, st[2])

    # Solid upper masonry spandrel + left & right piers (x=5..58, y=12..58)
    c.rect(5, 12, 58, 53, st[2])
    c.hline(5, 58, 12, st[1])  # coping shadow

    # Carve out pointed gothic archway opening in center (x=19..44, y=18..58)
    for y in range(18, 59):
        if y < 32:
            t = (y - 18) / 14.0
            hw = int(round(1.0 + math.sqrt(t) * 12.0))
        else:
            hw = 13
        x_l = 31 - hw
        x_r = 32 + hw
        c.hline(x_l, x_r, y, None)
        # Carved radiating stone voussoir surround around opening
        col_l = st[5] if (y // 3) % 2 == 0 else st[4]
        col_r = st[4] if (y // 3) % 2 == 0 else st[3]
        c.hline(x_l - 3, x_l - 1, y, col_l)
        c.hline(x_r + 1, x_r + 3, y, col_r)
        # 3/4 Inner reveal wall thickness visible on left inside arch!
        c.hline(x_l, x_l + 2, y, fg[1])
        if y % 4 == 0:
            c.hline(x_l, x_l + 2, y, fg[0])

    # Ashlar masonry joints & highlights on left & right piers
    for px0, px1 in ((5, 16), (47, 58)):
        c.vline(px0 + 1, 13, 52, st[4])
        c.vline(px1 - 1, 13, 52, st[1])
        for my in (19, 27, 35, 43, 50):
            c.hline(px0, px1, my, st[1])
            c.hline(px0 + 1, px1 - 1, my + 1, st[3])

    # Stepped 3/4 plinth bases for left & right piers (y=53..59)
    for bx0, bx1 in ((4, 21), (45, 59)):
        c.chamfer_rect(bx0, 53, bx1, 55, 1, st[4])
        c.hline(bx0 + 1, bx1 - 1, 53, st[5])
        c.rect(bx0, 56, bx1, 59, st[2])
        c.hline(bx0, bx1, 59, st[1])

    # Creeping dark gothic ivy & moss up left pier and across arch shoulder
    ivy_clusters = [
        (7, 48), (8, 44), (10, 40), (9, 36), (11, 24), (13, 20),
        (16, 16), (20, 14), (24, 13), (28, 14), (49, 51), (51, 47),
    ]
    for ix, iy in ivy_clusters:
        c.rect(ix, iy, ix + 2, iy + 2, fl[2])
        c.px(ix, iy, ms[4])
        c.px(ix + 2, iy + 2, fl[0])

    # Twin wrought-iron wall torch sconces on left (x=11) & right (x=52) piers (y=30..39)
    for tx in (11, 52):
        c.rect(tx - 1, 35, tx + 1, 39, ku[2])
        c.vline(tx, 31, 38, stl[3])
        c.hline(tx - 1, tx + 1, 31, ku[3])
        c.px(tx - 1, 31, stl[5])

    c.outline_silhouette(st[0])
    c.shadow_under(6, 22, 61, 62, ink[0])
    c.shadow_under(47, 61, 61, 62, ink[0])

    # Warm flickering amber torch flames painted AFTER outline_silhouette
    draw_torch_flame(c, 11, 30)
    draw_torch_flame(c, 52, 30)
    return c


# ---------------------------------------------------------------------------
# 5. gm-w02-arc-bal (4x2 = 64x32, Class B)
# Carved grey-stone gothic balcony parapet pierced with clover trefoil tracery.
# ---------------------------------------------------------------------------
def make_arc_bal() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    st = R["stone"]
    fg = R["flagstone"]
    ms = R["moss"]
    ink = R["ink"]

    # Continuous 3/4 stone balustrade top handrail (x=3..60, y=6..11 -> 6px deep top plane)
    c.rect(3, 6, 60, 11, st[4])
    c.hline(4, 59, 6, st[6])
    c.hline(4, 59, 7, st[5])
    c.hline(3, 60, 11, st[5])

    # Front carved stone parapet body (x=3..60, y=12..24)
    c.rect(3, 12, 60, 24, st[2])
    c.hline(3, 60, 12, st[1])

    # Left, center, and right projecting square die posts (x=2..9, x=29..34, x=54..61)
    for dx0, dx1 in ((2, 9), (29, 34), (54, 61)):
        # 6px deep 3/4 cap plane slightly proud at y=5..10
        c.rect(dx0, 5, dx1, 10, st[5])
        c.hline(dx0, dx1, 5, st[6])
        c.hline(dx0, dx1, 10, st[6])
        c.rect(dx0, 11, dx1, 24, st[3])
        c.vline(dx0 + 1, 11, 24, st[4])
        c.vline(dx1 - 1, 11, 24, st[1])

    # Four pierced gothic clover-trefoil lancet openings (genuine alpha=0 cutouts!)
    for ox in (11, 20, 36, 45):
        # Outer recessed frame (7px wide: ox..ox+6, y=13..23)
        c.frame(ox, 13, ox + 6, 23, st[1])
        c.vline(ox + 6, 14, 22, st[4])
        # Cut out pointed trefoil interior
        c.rect(ox + 2, 16, ox + 4, 21, None)
        c.px(ox + 3, 14, None)
        c.px(ox + 3, 15, None)
        c.px(ox + 1, 17, None)
        c.px(ox + 5, 17, None)
        # 1px inner 3/4 stone depth sill at bottom of opening
        c.hline(ox + 2, ox + 4, 22, fg[3])

    # Bottom 3/4 moulded stone plinth sill (x=2..61, y=24..27)
    c.rect(2, 24, 61, 25, st[4])
    c.rect(2, 26, 61, 27, st[2])
    c.hline(14, 19, 25, ms[2])
    c.hline(42, 47, 10, ms[2])

    c.outline_silhouette(st[0])
    # Re-open inner pierced trefoil centers so light passes cleanly through
    for ox in (11, 20, 36, 45):
        c.rect(ox + 2, 17, ox + 4, 20, None)
        c.px(ox + 3, 15, None)
        c.px(ox + 3, 16, None)
    c.shadow_under(4, 62, 29, 30, ink[0])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w02-arc-grg (3x2 = 48x32, Class B)
# Elongated winged gothic stone gargoyle waterspout jutting sharply from wall cornice.
# ---------------------------------------------------------------------------
def make_arc_grg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["stone"]
    fg = R["flagstone"]
    ms = R["moss"]
    gl = R["glass"]
    ink = R["ink"]

    # Heavy 3/4 stone wall cornice & moulded corbel anchor block on left (x=4..19, y=5..26)
    # 7px deep parallel horizontal 3/4 top stone table (y=5..11)
    c.chamfer_rect(4, 5, 19, 11, 1, st[4])
    c.hline(5, 18, 5, st[6])
    c.hline(4, 19, 11, st[5])
    # Stepped carved corbel bracket beneath (y=12..26)
    c.rect(4, 12, 18, 17, st[2])
    c.vline(5, 12, 25, st[4])
    c.rect(4, 18, 15, 22, st[2])
    c.rect(4, 23, 12, 26, st[1])
    c.hline(6, 11, 10, ms[2])
    c.hline(5, 9, 18, ms[3])

    # Swept-back carved stone bat wings rising from gargoyle shoulders (x=15..32, y=5..15)
    c.poly([(16, 14), (19, 5), (32, 9), (28, 16)], fg[2])
    c.line(16, 13, 19, 5, st[6])
    c.line(19, 5, 32, 9, st[5])
    # Wing finger ribs
    c.line(20, 14, 24, 7, st[4])
    c.line(24, 15, 29, 9, st[4])

    # Elongated crouching stone gargoyle torso, haunches & clawed forelimbs (x=15..36, y=13..23)
    c.poly([(15, 14), (35, 13), (36, 20), (16, 22)], st[3])
    c.hline(17, 33, 13, st[5])  # sunlit dorsal spine ridge (3/4 top plane of beast)
    c.hline(17, 34, 14, st[4])
    # Ribcage & haunch stone shading
    for rx in (20, 23, 26):
        c.vline(rx, 16, 19, st[1])
        c.vline(rx + 1, 16, 19, st[4])
    # Clawed foreleg gripping corbel & extended forearm
    c.rect(16, 20, 20, 24, st[2])
    c.hline(17, 21, 24, st[4])
    c.line(28, 19, 32, 23, st[3])
    c.hline(31, 34, 23, st[5])

    # Horned demonic gargoyle head & open waterspout jaws jutting right (x=33..43, y=11..21)
    # Swept-back stone horns
    c.line(33, 12, 30, 9, st[6])
    c.line(34, 13, 31, 10, st[4])
    # Skull & snout top plane
    c.rect(34, 12, 41, 16, st[4])
    c.hline(35, 40, 12, st[6])
    c.px(36, 14, ink[0])  # sunken stone eye socket
    c.px(37, 14, st[5])
    # Open snarling waterspout mouth channel + lower jaw (y=16..20)
    c.hline(37, 42, 16, st[5])  # upper snout lip
    c.px(41, 17, st[6])         # stone fang
    c.hline(37, 42, 17, ink[0]) # dark spout throat
    c.hline(38, 42, 18, ink[0])
    c.hline(36, 41, 19, st[2])  # lower stone jaw
    c.px(40, 18, st[5])         # lower fang

    c.outline_silhouette(st[0])
    c.shadow_under(5, 36, 28, 29, ink[0])

    # Glinting rainwater droplets dripping from gargoyle spout (painted after outline)
    c.px(42, 21, gl[5])
    c.px(42, 22, gl[6])
    c.px(42, 25, gl[4])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w02-arc-str (4x2 = 64x32, Class B, decal=True)
# Weathered dark-granite manor exterior steps edged with moss.
# ---------------------------------------------------------------------------
def make_arc_str() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    fg = R["flagstone"]
    pv = R["pavement"]
    ms = R["moss"]

    # Three wide 3/4 dark-granite steps with left & right low stone cheek curbs
    # Kept in calm flagstone/pavement mid-dark range for walkable decal readability!
    # Step 1 (top tread y=2..9, riser y=10..11)
    c.rect(8, 2, 55, 9, pv[3])
    c.hline(8, 55, 2, fg[4])
    c.hline(8, 55, 9, fg[4])    # step 1 nosing highlight
    c.rect(8, 10, 55, 11, pv[1])

    # Step 2 (middle tread y=12..18, riser y=19..20)
    c.rect(8, 12, 55, 18, pv[3])
    c.hline(8, 55, 12, pv[2])   # subtle riser base shadow
    c.hline(8, 55, 18, fg[4])   # step 2 nosing highlight
    c.rect(8, 19, 55, 20, pv[1])

    # Step 3 (bottom tread y=21..27, riser y=28..29)
    c.rect(8, 21, 55, 27, pv[3])
    c.hline(8, 55, 21, pv[2])
    c.hline(8, 55, 27, fg[4])   # step 3 nosing highlight
    c.rect(8, 28, 55, 29, pv[1])

    # Staggered granite block joints & weathered cracks across the 3 treads
    for jx in (18, 31, 45):
        c.vline(jx, 2, 11, pv[1])
        c.vline(jx + 1, 3, 9, fg[3])
    for jx in (14, 26, 39, 49):
        c.vline(jx, 12, 20, pv[1])
        c.vline(jx + 1, 13, 18, fg[3])
    for jx in (20, 34, 46):
        c.vline(jx, 21, 29, pv[1])
        c.vline(jx + 1, 22, 27, fg[3])

    # Weathered fissure crack on middle-right tread
    c.line(38, 14, 41, 17, pv[1])
    c.line(22, 23, 25, 25, pv[1])

    # Left & right low stepped granite cheek-curb blocks (x=2..7 and x=56..61)
    for cx0, cx1 in ((2, 7), (56, 61)):
        c.rect(cx0, 2, cx1, 13, fg[3])
        c.hline(cx0, cx1, 2, fg[4])
        c.rect(cx0, 14, cx1, 22, fg[2])
        c.hline(cx0, cx1, 14, fg[4])
        c.rect(cx0, 23, cx1, 29, fg[2])
        c.vline(cx0, 2, 29, fg[3])
        c.vline(cx1, 2, 29, pv[1])

    # Emerald-slate moss creeping along cheek-curb corners & step risers
    moss_patches = [
        (8, 8, 13), (9, 9, 11), (50, 55, 10), (8, 12, 19),
        (48, 54, 20), (9, 15, 27), (51, 55, 28), (3, 6, 22),
    ]
    for mx0, mx1, my in moss_patches:
        c.hline(mx0, mx1, my, ms[2])
        c.px((mx0 + mx1) // 2, my, ms[3])

    # decal=True -> flush dark stone edge seam, NO protruding floor shadow!
    c.outline_silhouette(pv[0])
    return c


# ---------------------------------------------------------------------------
# 8. gm-w02-arc-col (2x4 = 32x64, Class A)
# Cracked grey limestone pillar topped with broken pointed vault rib springers.
# ---------------------------------------------------------------------------
def make_arc_col() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    st = R["stone"]
    fg = R["flagstone"]
    ms = R["moss"]
    fl = R["foliage"]
    ink = R["ink"]

    # Broken vault-rib springers fanning upward & snapped off (x=4..27, y=5..21)
    # Left fractured rib springer
    c.poly([(4, 9), (11, 7), (14, 21), (8, 21)], st[4])
    # Jagged 3/4 broken top fracture facet on left rib
    c.poly([(4, 9), (11, 7), (12, 11), (5, 12)], st[6])
    c.px(7, 9, fg[3])
    c.px(9, 10, fg[2])

    # Central broken vault core
    c.poly([(11, 11), (20, 10), (21, 21), (11, 21)], st[3])
    c.poly([(11, 11), (20, 10), (19, 14), (12, 14)], st[5])
    c.hline(14, 17, 12, fg[3])

    # Right fractured rib springer (snapped lower for asymmetric ruin silhouette)
    c.poly([(20, 13), (27, 11), (24, 21), (18, 21)], st[2])
    c.poly([(20, 13), (27, 11), (26, 15), (20, 16)], st[4])
    c.px(23, 13, st[5])

    # Carved gothic foliate capital collar (x=6..25, y=21..25)
    c.rect(6, 21, 25, 25, st[3])
    c.hline(6, 25, 21, st[5])
    c.hline(6, 25, 25, st[1])
    for lx in (8, 12, 16, 20, 23):
        c.px(lx, 23, st[5])

    # Clustered 4-shaft gothic limestone pillar body (x=8..23, y=26..50)
    c.rect(8, 26, 23, 50, st[2])
    c.rect(9, 26, 13, 50, st[4])
    c.vline(10, 26, 50, st[5])
    c.vline(15, 26, 50, st[1])
    c.vline(16, 26, 50, st[3])
    c.vline(21, 26, 50, fg[1])
    # Chipped missing stone chunk on right edge (y=34..37)
    c.rect(22, 34, 23, 37, None)
    c.vline(21, 34, 37, st[4])
    # Deep diagonal fissure crack across shaft
    c.line(12, 29, 17, 38, st[0])
    c.line(17, 38, 15, 44, st[0])
    c.line(13, 29, 18, 38, st[5])

    # Creeping ivy & moss up base & crack
    for ix, iy in ((9, 47), (10, 44), (12, 42), (18, 48)):
        c.rect(ix, iy, ix + 2, iy + 1, fl[2])
        c.px(ix, iy, ms[3])

    # Stepped 3/4 octagonal plinth base (x=4..26, y=51..59) + fallen rubble stone
    c.chamfer_rect(6, 51, 24, 53, 1, st[4])
    c.hline(7, 23, 51, st[5])
    c.chamfer_rect(4, 54, 26, 56, 1, st[4])
    c.rect(4, 57, 26, 59, st[2])
    c.vline(5, 57, 59, st[3])
    # Small fallen stone chunk beside right base
    c.rect(25, 57, 28, 60, st[3])
    c.hline(25, 28, 57, st[5])

    c.outline_silhouette(st[0])
    c.shadow_under(6, 29, 61, 62, ink[0])
    return c


# ---------------------------------------------------------------------------
# 9. gm-w02-arc-win (3x4 = 48x64, Class A)
# Carved grey-stone gothic lancet window tracery standing open to misty air.
# ---------------------------------------------------------------------------
def make_arc_win() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    st = R["stone"]
    fg = R["flagstone"]
    rd = R["red"]
    bl = R["blue"]
    gl = R["glass"]
    ms = R["moss"]
    ink = R["ink"]

    # Pointed gothic window surround arch & jambs (x=6..41, y=4..58)
    for y in range(4, 49):
        if y < 22:
            t = (y - 4) / 18.0
            hw = int(round(2.0 + math.sqrt(t) * 16.0))
        else:
            hw = 18
        x_l = 23 - hw
        x_r = 24 + hw
        c.hline(x_l, x_r, y, st[3])
        c.hline(x_l, min(x_r, x_l + 4), y, st[5] if y < 12 else st[4])
        c.px(x_r, y, st[1])

    # Carve out inner pointed window opening (x=12..35, y=11..47) -> transparent misty air!
    for y in range(11, 48):
        if y < 24:
            t = (y - 11) / 13.0
            hw = int(round(1.0 + math.sqrt(t) * 11.0))
        else:
            hw = 12
        x_l = 23 - hw
        x_r = 24 + hw
        c.hline(x_l, x_r, y, None)
        # 3/4 Inner reveal jamb depth on left inside opening
        c.hline(x_l, x_l + 1, y, fg[1])

    # Carved stone Y-tracery central mullion & upper oculus circle inside opening
    # Central vertical mullion (x=23..24, y=24..47)
    c.rect(23, 24, 24, 47, st[4])
    c.vline(24, 24, 47, st[2])
    # Twin pointed sub-lancet arches branching from mullion (y=21..27)
    c.line(23, 25, 18, 21, st[4])
    c.line(18, 21, 13, 25, st[3])
    c.line(24, 25, 29, 21, st[4])
    c.line(29, 21, 34, 25, st[2])
    # Upper circular quatrefoil stone ring in tracery head (cx=23.5, cy=17.0)
    c.ellipse_ring(23.5, 17.0, 3.8, 3.8, st[4])
    c.ellipse_ring(23.5, 17.0, 3.0, 3.0, st[2])
    c.ellipse(23.5, 17.0, 2.2, 2.2, None)

    # Surviving jagged shards of ruby, sapphire & pale stained glass clinging to tracery corners
    c.poly([(14, 25), (18, 22), (16, 28)], bl[4])
    c.px(15, 25, gl[5])
    c.poly([(31, 23), (35, 26), (34, 31)], rd[3])
    c.px(33, 26, rd[4])
    c.rect(14, 44, 16, 47, gl[4])
    c.rect(25, 45, 27, 47, bl[3])

    # Deep 3/4 sloped stone window sill & masonry apron base (x=4..43, y=48..59)
    # 6px deep horizontal/bevelled 3/4 stone sill top plane (y=48..53)!
    c.chamfer_rect(4, 48, 43, 53, 1, st[4])
    c.hline(5, 42, 48, st[6])
    c.hline(4, 43, 53, st[5])
    c.rect(5, 54, 42, 59, st[2])
    for jx in (14, 24, 34):
        c.vline(jx, 48, 59, st[1])
    # Moss along weathered sill
    c.hline(7, 13, 52, ms[2])
    c.hline(34, 39, 51, ms[3])

    c.outline_silhouette(st[0])
    # Ensure tracery openings stay cleanly open after outline
    c.ellipse(23.5, 17.0, 1.6, 1.6, None)
    c.rect(16, 29, 21, 43, None)
    c.rect(26, 29, 32, 43, None)
    c.shadow_under(6, 44, 61, 62, ink[0])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w02-arc-lan (2x3 = 32x48, Class A)
# Ornate gothic iron bracket lamp hung on stone pier glowing warm amber.
# ---------------------------------------------------------------------------
def make_arc_lan() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    ku = R["kuro"]
    stl = R["steel"]
    ib = R["ibushi"]
    og = R["orange"]
    ch = R["cha"]
    wh = R["white"]
    ms = R["moss"]
    ink = R["ink"]

    # Sturdy 3/4 square stone wall pier on left (x=3..14, y=4..43)
    # 6px deep 3/4 bevelled stone cap (y=4..9)
    c.chamfer_rect(3, 4, 14, 9, 1, st[4])
    c.hline(4, 13, 4, st[6])
    c.hline(3, 14, 9, st[5])
    # Ashlar pier shaft (y=10..38)
    c.rect(4, 10, 13, 38, st[2])
    c.rect(5, 10, 8, 38, st[4])
    c.vline(5, 10, 38, st[5])
    c.vline(12, 10, 38, st[1])
    for my in (16, 23, 30, 36):
        c.hline(4, 13, my, st[1])
        c.hline(5, 12, my + 1, st[3])
    c.hline(5, 8, 35, ms[2])
    # Stepped pier plinth (y=39..43)
    c.chamfer_rect(2, 39, 15, 40, 1, st[4])
    c.rect(2, 41, 15, 43, st[2])

    # Scrolled gothic wrought-iron wall bracket jutting right (x=14..25, y=10..21)
    c.rect(13, 11, 14, 22, ku[2])  # iron wall plate
    c.px(13, 12, ib[6])
    c.px(13, 21, ib[6])
    # Top horizontal iron arm + spike finial
    c.hline(14, 25, 13, stl[4])
    c.hline(14, 25, 14, ku[2])
    c.vline(23, 10, 12, stl[4])  # top gothic finial spike
    # Diagonal iron brace + S-scroll volute underneath
    c.line(14, 21, 22, 14, ku[3])
    c.line(14, 20, 21, 14, stl[3])
    c.px(17, 19, ku[2])
    c.px(18, 20, stl[3])
    c.px(19, 19, ku[2])

    # Hanging hexagonal gothic iron lantern (x=19..27, y=16..34)
    c.vline(23, 15, 17, ib[5])  # suspension ring
    # 3/4 Tiered spire lantern roof (y=17..22)
    c.poly([(23, 17), (18, 22), (28, 22)], ku[2])
    c.poly([(23, 17), (18, 22), (23, 22)], stl[3])
    c.hline(18, 28, 22, stl[4])
    # Lantern glass body (x=19..27, y=23..30)
    c.rect(19, 23, 27, 30, og[3])
    c.rect(20, 23, 26, 29, og[4])
    # Iron corner mullions
    c.vline(19, 23, 30, ku[2])
    c.vline(23, 23, 30, ku[2])
    c.vline(27, 23, 30, ku[1])
    # Bottom lantern cup & drop finial (y=31..35)
    c.hline(20, 26, 31, ku[2])
    c.hline(21, 25, 32, stl[3])
    c.vline(23, 33, 35, ku[2])

    c.outline_silhouette(ku[0])
    c.shadow_under(4, 17, 45, 46, ink[0])

    # Re-brighten glowing warm amber glass core AFTER outline_silhouette
    c.rect(21, 24, 22, 29, og[5])
    c.rect(24, 24, 25, 29, og[4])
    c.px(21, 26, wh[6])
    c.px(22, 26, og[5])
    c.px(24, 26, ch[7])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w02-arc-fly", 4, 4, "A", make_arc_fly),
    ("gm-w02-arc-spi", 2, 5, "A", make_arc_spi),
    ("gm-w02-arc-bel", 3, 5, "A", make_arc_bel),
    ("gm-w02-arc-gtw", 4, 4, "A", make_arc_gtw),
    ("gm-w02-arc-bal", 4, 2, "B", make_arc_bal),
    ("gm-w02-arc-grg", 3, 2, "B", make_arc_grg),
    ("gm-w02-arc-str", 4, 2, "B (decal)", make_arc_str),
    ("gm-w02-arc-col", 2, 4, "A", make_arc_col),
    ("gm-w02-arc-win", 3, 4, "A", make_arc_win),
    ("gm-w02-arc-lan", 2, 3, "A", make_arc_lan),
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
    cell_w, cell_h = 360, 440
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        f"GM02 Gothic Manor Crypt & Cemetery - Batch {BATCH_NAME} Spires, Belfry & Arches (4x QA | gothic-manor.json)",
        fill=(224, 232, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 32, 46, 255),
            outline=(64, 76, 98, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 10
        stage_zone_h = 330
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 48, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 59, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 82, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 82, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(98, 112, 136, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 42, 58, 255), outline=(104, 118, 142, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(230, 238, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 176, 198, 255))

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

    verify_against_catalog(BATCH_NAME, generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
