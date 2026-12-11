#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE02 batch de02_b07.

Slug: de02_sultan_palace_courtyard / Batch: de02_b07
Title: 궁전 악사 무대·우드(류트)·다르부카 북·시타르·하프 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left warm light)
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


# ---------------------------------------------------------------------------
# 1. de-w02-mus-stg (4x3 = 64x48, Class B)
# Low carpeted palace musician dais lined with silk bolsters, brass lantern, and instruments.
# ---------------------------------------------------------------------------
def make_mus_stg() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    nv = R["navy"]
    tl = R["teal"]
    pk = R["pink"]
    wh = R["white"]
    ink = R["ink"]

    # Semi-elliptical 3/4 Low Marble-and-Cedar Musician Stage Platform
    # Back curved rim + broad top stage deck (y=9..35)
    c.ellipse(31.5, 25.0, 28.5, 15.5, cr[4])
    c.rect(4, 24, 59, 36, cr[4])
    c.ellipse(31.5, 24.5, 26.5, 14.0, rd[2])
    c.rect(6, 24, 57, 35, rd[2])

    # Persian Crimson & Navy Medallion Carpet covering stage top
    c.ellipse(31.5, 24.5, 24.5, 12.2, yl[3])
    c.ellipse(31.5, 24.5, 23.0, 11.0, rd[3])
    c.ellipse(31.5, 25.0, 14.5, 6.8, nv[2])
    c.ellipse(31.5, 25.0, 11.5, 5.2, yl[4])
    c.ellipse(31.5, 25.0, 8.5, 3.8, tl[3])
    c.ellipse(31.5, 25.0, 3.5, 1.6, rd[4])
    # Crisp front stage edge lip & gold carpet fringe overhanging riser
    c.hline(4, 59, 36, cr[6])
    c.hline(10, 53, 36, yl[4])

    # Front Stage Riser Elevation (y=37..43) with turquoise mosaic frieze & central step
    c.rect(4, 37, 59, 42, cd[2])
    c.hline(4, 59, 37, dw[2])
    for tx in range(7, 56, 4):
        c.rect(tx, 39, tx + 1, 40, tl[4])
        c.px(tx + 2, 39, yl[4])
    # Projected front carpet runner step (x=21..42, y=38..44)
    c.rect(21, 38, 42, 42, rd[3])
    c.frame(21, 38, 42, 42, yl[3])
    c.rect(20, 42, 43, 44, cr[3])
    c.hline(21, 42, 42, yl[4])

    # Silk Musician Cushions & Bolsters arranged in welcoming arc
    # Left teal cushion
    c.chamfer_rect(12, 16, 21, 22, 2, tl[3])
    c.hline(14, 19, 17, tl[5])
    c.px(16, 19, yl[4])
    # Center-back crimson & gold royal bolster
    c.chamfer_rect(25, 12, 38, 18, 2, pk[3])
    c.hline(27, 36, 13, pk[5])
    c.px(25, 15, yl[4])
    c.px(38, 15, yl[4])
    # Right saffron cushion
    c.chamfer_rect(42, 16, 51, 22, 2, og[3])
    c.hline(44, 49, 17, yl[4])
    c.px(46, 19, rd[3])

    # Props on Stage:
    # Front-left: Glowing Pierced-Brass Floor Lantern (x=7..13, y=22..34)
    c.rect(8, 32, 12, 34, yl[3])
    c.rect(8, 26, 12, 31, og[3])
    c.rect(9, 27, 11, 30, yl[4])
    c.poly([(7, 26), (10, 22), (13, 26)], yl[3])
    c.px(10, 21, yl[4])
    # Front-right: Resting small Oud Lute & Brass Darbuka on carpet
    c.ellipse(47.5, 30.0, 4.2, 2.6, cd[3])
    c.ellipse(47.5, 29.6, 3.2, 1.8, cr[5])
    c.px(47, 29, dw[2])
    c.line(44, 30, 39, 32, cd[4])  # oud neck
    # Small goblet drum beside oud
    c.rect(52, 27, 55, 32, tl[3])
    c.hline(52, 55, 26, cr[6])
    c.hline(52, 55, 29, yl[4])

    c.outline_silhouette(dw[1])
    c.px(10, 28, wh[6])
    c.px(10, 29, yl[5])
    c.px(31, 25, yl[5])
    c.shadow_under(6, 60, 43, 45, ink[0])
    c.shadow_under(21, 44, 45, 46, ink[0])
    return c


# ---------------------------------------------------------------------------
# 2. de-w02-mus-oud (2x2 = 32x32, Class B)
# Carved wooden stand cradling a pear-shaped inlaid mahogany Arabian oud lute.
# ---------------------------------------------------------------------------
def make_mus_oud() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    cd = R["cedar"]
    ak = R["aka"]
    cr = R["cream"]
    yl = R["yellow"]
    wh = R["white"]
    tl = R["teal"]
    ink = R["ink"]

    # Carved Cedar 3/4 Instrument Cradle Stand (y=18..29)
    # Rear cross-bar & back legs (3/4 depth)
    c.hline(8, 22, 22, dw[3])
    c.vline(9, 17, 25, dw[3])
    c.vline(21, 18, 25, dw[3])
    # Front carved cradle arms & base feet
    c.rect(6, 25, 23, 27, cd[2])
    c.hline(7, 22, 25, cd[4])
    c.vline(7, 19, 28, cd[3])
    c.vline(22, 20, 28, cd[2])
    c.px(7, 18, yl[4])
    c.px(22, 19, yl[4])

    # Pear-Shaped Arabian Oud resting diagonally up-right
    # Deep striped mahogany ribbed bowl shadow/back edge (3/4 thickness)
    c.ellipse(13.0, 19.5, 7.2, 6.2, ak[2])
    c.ellipse(13.2, 19.2, 6.5, 5.5, ak[3])
    # Cream spruce soundboard face tilted in 3/4
    c.ellipse(14.0, 18.5, 5.8, 4.8, cr[4])
    c.ellipse(14.2, 18.2, 5.0, 4.0, cr[5])
    # Tapered upper bout connecting into neck
    c.poly([(16, 13), (21, 10), (22, 13), (18, 17)], cr[4])
    c.line(15, 13, 20, 10, ak[3])

    # Characteristic Oud Shams (3 pierced rosettes inlaid with pearl & gold)
    c.rect(14, 17, 15, 18, dw[2])
    c.px(14, 16, yl[4])
    c.px(16, 15, dw[2])
    c.px(17, 17, dw[2])
    # Dark bridge & pearl pick-guard near lower left of soundboard
    c.line(10, 19, 13, 22, dw[1])
    c.line(11, 18, 14, 21, ak[4])

    # Fretless Ebony/Mahogany Neck angling up-right + signature bent-back pegbox!
    c.poly([(19, 11), (25, 4), (27, 6), (21, 13)], dw[2])
    c.line(19, 11, 25, 4, cd[4])
    # Bent-back Arabian oud pegbox angling right-down at tip (x=25..29, y=4..9)
    c.line(25, 4, 28, 8, ak[3])
    c.line(26, 4, 29, 8, cd[4])
    # Golden tuning pegs sticking out of pegbox
    for px_x, px_y in ((26, 3), (28, 5), (29, 7), (25, 7)):
        c.px(px_x, px_y, yl[4])

    # Fine shimmering strings from bridge up the neck
    c.line(12, 20, 25, 5, cr[6])
    c.line(13, 21, 26, 6, yl[4])

    # Mother-of-pearl edge binding dots
    c.px(10, 16, wh[6])
    c.px(13, 23, tl[4])

    c.outline_silhouette(dw[1])
    c.px(26, 3, yl[5])
    c.px(15, 17, yl[5])
    c.shadow_under(7, 25, 28, 30, ink[0])
    return c


# ---------------------------------------------------------------------------
# 3. de-w02-mus-drm (2x2 = 32x32, Class B)
# Cluster of three painted mosaic goblet drums (darbuka) and tambourine on silk cloth.
# ---------------------------------------------------------------------------
def make_mus_drm() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    cd = R["cedar"]
    cr = R["cream"]
    wh = R["white"]
    yl = R["yellow"]
    tl = R["teal"]
    rd = R["red"]
    nv = R["navy"]
    og = R["orange"]
    ink = R["ink"]

    # Folded Crimson & Gold Silk Floor Cloth underneath cluster (y=18..28)
    c.poly([(3, 23), (15, 18), (28, 21), (26, 28), (5, 28)], rd[2])
    c.poly([(5, 23), (15, 19), (26, 21), (25, 27), (6, 27)], rd[3])
    c.hline(6, 25, 27, yl[4])

    # Back-Center Tall Master Mosaic Darbuka (x=11..20, y=5..23)
    # Flared base foot -> narrow waist -> wide goblet bowl -> 3/4 elliptical drumhead
    c.rect(13, 18, 18, 22, tl[2])
    c.rect(14, 15, 17, 18, nv[2])  # waist
    c.ellipse(15.5, 11.5, 4.8, 4.5, tl[3])  # upper goblet bowl
    # Geometric mother-of-pearl & gold mosaic bands on bowl
    for mx in range(12, 20, 2):
        c.px(mx, 12, wh[6])
        c.px(mx + 1, 13, yl[4])
    # 3/4 Elliptical taut goat-skin drumhead top (4.5px tall!)
    c.ellipse(15.5, 7.8, 4.8, 2.5, yl[3])
    c.ellipse(15.5, 7.5, 3.8, 1.8, cr[5])
    c.hline(13, 18, 7, cr[6])

    # Front-Left Hammered Copper/Brass Darbuka (x=5..13, y=12..26)
    c.rect(7, 22, 11, 25, og[2])
    c.rect(8, 19, 10, 22, og[1])
    c.ellipse(9.0, 16.5, 3.8, 3.2, og[3])
    c.hline(6, 12, 16, yl[4])
    c.ellipse(9.0, 14.0, 3.8, 2.0, cd[3])
    c.ellipse(9.0, 13.8, 2.9, 1.4, cr[5])
    c.hline(7, 11, 13, wh[6])

    # Mid-Right Small Cobalt Ceramic Darbuka (x=19..26, y=12..24)
    c.rect(21, 20, 24, 23, nv[2])
    c.ellipse(22.5, 16.5, 3.4, 2.8, nv[3])
    c.px(21, 17, tl[4])
    c.px(23, 17, yl[4])
    c.ellipse(22.5, 14.2, 3.4, 1.8, yl[3])
    c.ellipse(22.5, 14.0, 2.5, 1.2, cr[5])

    # Front-Right Leaning Riq (Arabian Pearl-Inlaid Tambourine with Brass Jingles)
    c.ellipse(18.5, 23.5, 4.2, 3.2, cd[2])
    c.ellipse(18.2, 23.2, 3.2, 2.3, cr[5])
    c.px(17, 22, cr[6])
    # Gleaming brass zill jingles around rim
    for jx, jy in ((14, 23), (16, 20), (21, 20), (23, 23), (20, 26)):
        c.px(jx, jy, yl[4])

    c.outline_silhouette(dw[1])
    c.px(14, 12, wh[6])
    c.px(16, 20, yl[5])
    c.px(8, 16, yl[5])
    c.shadow_under(6, 28, 28, 29, ink[0])
    return c


# ---------------------------------------------------------------------------
# 4. de-w02-mus-hrp (2x3 = 32x48, Class A)
# Graceful crescent-arched gilded eastern palace harp strung with shimmering gold cords.
# ---------------------------------------------------------------------------
def make_mus_hrp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    cd = R["cedar"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    rd = R["red"]
    cr = R["cream"]
    wh = R["white"]
    ink = R["ink"]

    # Class A Carved Inlaid Cedar & Gold Soundbox Pedestal Base (y=32..44)
    # 5px 3/4 Top Plane of Soundbox Base
    c.chamfer_rect(5, 32, 26, 36, 2, cd[4])
    c.hline(7, 24, 32, cd[5])
    c.hline(6, 25, 36, yl[4])
    # Front Elevation of Pedestal with turquoise & ruby jewel panels
    c.rect(5, 37, 26, 42, cd[2])
    c.vline(5, 37, 42, cd[3])
    for px0 in (8, 14, 20):
        c.rect(px0, 38, px0 + 3, 41, dw[2])
        c.px(px0 + 1, 39, tl[4] if px0 != 14 else rd[4])
        c.px(px0 + 2, 39, yl[4])
    # Gilded lion-paw feet
    c.rect(5, 42, 8, 44, yl[3])
    c.rect(23, 42, 26, 44, yl[2])
    c.px(6, 43, yl[4])

    # Sweeping Crescent-Moon Gilded Harp Arch & angled Soundboard (y=4..34)
    # Left robust curved soundchest rising from base
    c.poly([(7, 33), (6, 20), (10, 9), (14, 11), (11, 21), (12, 33)], yl[3])
    c.poly([(7, 32), (7, 20), (10, 10), (12, 11), (9, 21), (10, 32)], yl[4])
    # Top sweeping gilded crescent neck curving over to right tip
    c.poly([(10, 9), (16, 5), (23, 7), (25, 13), (23, 14), (21, 9), (16, 8), (13, 11)], yl[3])
    c.line(11, 8, 17, 5, yl[4])
    c.line(17, 5, 22, 7, yl[4])
    # Slender gilded front harmonic brace on right
    c.line(24, 13, 22, 33, og[3])
    c.line(23, 13, 21, 33, yl[3])

    # Turquoise & crimson enamel studs along golden crescent arch
    for jx, jy in ((8, 26), (8, 19), (11, 12), (16, 7), (21, 8)):
        c.px(jx, jy, tl[4])
    c.px(9, 23, rd[4])

    # Crown Crescent-and-Star Finial atop harp (x=15..19, y=2..5)
    c.px(15, 3, yl[4])
    c.px(16, 4, yl[4])
    c.px(17, 4, yl[4])
    c.px(18, 3, yl[3])
    c.px(16, 2, wh[6])

    # Outline main frame BEFORE drawing delicate interior shimmering harp strings
    c.outline_silhouette(dw[1])

    # Shimmering Golden Harp Strings inside open arch (drawn cleanly between frame & base)
    for idx, sx in enumerate(range(12, 21, 2)):
        top_y = 11 if sx in (12, 20) else (9 if sx in (14, 18) else 8)
        col = yl[5] if idx % 2 == 0 else cr[5]
        c.vline(sx, top_y, 32, col)

    c.px(15, 3, yl[5])
    c.px(9, 15, yl[5])
    c.shadow_under(6, 28, 44, 46, ink[0])
    return c


# ---------------------------------------------------------------------------
# 5. de-w02-mus-qan (3x2 = 48x32, Class B)
# Low inlaid wooden musician stand displaying a trapezoidal multi-stringed qanun zither.
# ---------------------------------------------------------------------------
def make_mus_qan() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    cr = R["cream"]
    wh = R["white"]
    yl = R["yellow"]
    tl = R["teal"]
    ink = R["ink"]

    # Low Carved Cedar Musician Stand Table (y=12..28)
    # 7px 3/4 Table Top Plane
    c.rect(5, 12, 42, 19, cd[3])
    c.hline(5, 42, 12, cd[5])
    c.hline(5, 42, 19, yl[3])
    # Carved scalloped front apron & 4 legs (back pair shorter/darker)
    c.rect(6, 20, 41, 23, cd[2])
    for ax in range(10, 39, 6):
        c.px(ax, 21, wh[5])
        c.px(ax + 1, 21, tl[4])
    c.rect(10, 24, 12, 26, dw[2])
    c.rect(35, 24, 37, 26, dw[2])
    c.rect(6, 24, 8, 28, cd[3])
    c.rect(39, 24, 41, 28, cd[2])
    c.px(7, 28, yl[4])
    c.px(40, 28, yl[3])

    # Trapezoidal Arabian Qanun Zither resting atop table (y=6..18)
    # Left edge angled obliquely (characteristic right-trapezoid qanun silhouette!)
    # 2px front thickness of zither box at y=17..18
    c.poly([(14, 7), (39, 7), (39, 16), (8, 16)], fw[4])
    c.hline(8, 39, 17, fw[2])
    c.hline(8, 39, 16, yl[4])
    # Cream fish-skin bridge section on right side (x=33..38, y=8..15)
    c.rect(33, 8, 38, 15, cr[5])
    c.vline(35, 8, 15, dw[2])  # long wooden bridge bar
    # Pierced turquoise & pearl shams soundholes on middle cedar soundboard
    for rx, ry in ((22, 10), (28, 10), (25, 13), (19, 13)):
        c.px(rx, ry, tl[4])
        c.px(rx + 1, ry, wh[5])

    # Diagonal brass tuning-peg strip & mandal levers along oblique left edge
    c.line(14, 7, 8, 16, yl[3])
    c.line(15, 7, 9, 16, yl[4])

    # Horizontal shimmering multi-string courses spanning left pegs to right bridge
    for sy in range(9, 16, 2):
        left_x = 16 - (sy - 7) * 6 // 9
        c.hline(left_x + 1, 35, sy, cr[6] if sy % 4 == 1 else yl[4])

    c.outline_silhouette(dw[1])
    c.px(14, 8, yl[5])
    c.px(35, 9, yl[5])
    c.shadow_under(8, 43, 28, 30, ink[0])
    return c


# ---------------------------------------------------------------------------
# 6. de-w02-mus-sit (2x3 = 32x48, Class A)
# Ornate carved rack holding a long-necked inlaid eastern sitar and bowed rebab.
# ---------------------------------------------------------------------------
def make_mus_sit() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    cd = R["cedar"]
    og = R["orange"]
    ak = R["aka"]
    cr = R["cream"]
    wh = R["white"]
    yl = R["yellow"]
    tl = R["teal"]
    ink = R["ink"]

    # Class A Carved Cedar Instrument Rack (3/4 top collar shelf + 3/4 bottom tray)
    # Bottom 3/4 Tray Base (y=35..43, 6px top tray depth + front rail)
    c.rect(4, 35, 27, 40, cd[3])
    c.hline(4, 27, 35, cd[5])
    c.rect(5, 36, 26, 39, dw[3])  # padded velvet recess
    c.hline(4, 27, 40, yl[4])
    c.rect(4, 41, 27, 43, cd[2])
    c.px(5, 44, yl[3])
    c.px(26, 44, yl[3])

    # Side rack uprights & 3/4 upper notched crossbar (y=12..16)
    c.rect(5, 13, 6, 36, cd[3])
    c.rect(25, 13, 26, 36, cd[2])
    c.px(5, 11, yl[4])
    c.px(26, 11, yl[4])
    c.rect(5, 13, 26, 15, cd[4])
    c.hline(5, 26, 16, dw[2])

    # Left Instrument: Tall Gourd-Bodied Eastern Sitar (x=7..16, y=3..39)
    # Plump carved calabash gourd resonator at bottom
    c.ellipse(11.5, 33.5, 4.5, 5.0, og[2])
    c.ellipse(11.2, 33.2, 3.6, 4.0, og[4])
    c.ellipse(11.2, 33.5, 2.4, 2.5, cr[5])  # inlaid ivory bridge plate
    c.hline(9, 13, 30, wh[5])  # pearl neck-gourd floral collar
    # Long broad sitar neck rising vertically to y=3 with sympathetic side pegs
    c.rect(10, 4, 12, 30, cd[3])
    c.vline(10, 4, 30, cd[5])
    c.ellipse(11.0, 4.0, 2.0, 1.5, og[3])  # upper tumba/headpiece
    for py in range(6, 26, 3):
        c.px(8, py, wh[5])  # ivory tuning & chikari pegs on left
        if py < 12:
            c.px(13, py, yl[4])
    # Shimmering sitar strings & frets
    c.vline(11, 5, 34, yl[4])

    # Right Instrument: Spiked Bowed Rebab + Horsehair Bow (x=17..25, y=8..39)
    # Bottom brass spike resting in tray
    c.vline(20, 36, 39, yl[4])
    # Turquoise & pearl-inlaid coconut/wood resonator with parchment face
    c.ellipse(20.5, 32.0, 3.4, 3.6, tl[2])
    c.ellipse(20.2, 32.0, 2.4, 2.6, cr[5])
    c.px(20, 32, dw[2])  # tiny bridge
    # Slender turned rebab neck & pegbox
    c.vline(20, 10, 29, ak[3])
    c.vline(21, 10, 29, dw[3])
    c.rect(19, 8, 21, 10, yl[3])
    c.px(18, 9, yl[4])
    c.px(22, 9, yl[4])
    # Curved horsehair bow hanging from right rack post
    c.line(24, 16, 26, 26, cd[4])
    c.line(26, 26, 24, 34, cd[4])
    c.vline(24, 17, 33, cr[6])

    c.outline_silhouette(dw[1])
    c.px(11, 33, wh[6])
    c.px(5, 11, yl[5])
    c.shadow_under(5, 29, 44, 46, ink[0])
    return c


# ---------------------------------------------------------------------------
# 7. de-w02-mus-gng (3x3 = 48x48, Class A)
# Arch-carved cedar frame suspending a gleaming embossed golden ceremonial gong.
# ---------------------------------------------------------------------------
def make_mus_gng() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    cd = R["cedar"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    tl = R["teal"]
    ink = R["ink"]

    # 3/4 Trestle Sled Feet extending front & back (y=38..44)
    # Rear feet ends (y=38..40)
    c.rect(6, 38, 12, 40, cd[2])
    c.rect(35, 38, 41, 40, cd[1])
    # Front feet ends (y=41..44) + connecting cross stretcher
    c.rect(5, 41, 11, 44, cd[3])
    c.rect(36, 41, 42, 44, cd[2])
    c.hline(6, 10, 41, cd[5])
    c.hline(37, 41, 41, cd[4])
    c.rect(9, 40, 38, 42, cd[2])
    c.hline(10, 37, 40, yl[3])

    # Twin Carved Cedar Uprights with Turquoise Inlay (x=7..10, x=37..40, y=10..42)
    c.rect(7, 10, 10, 42, cd[3])
    c.vline(7, 10, 42, cd[5])
    c.rect(37, 10, 40, 42, cd[2])
    c.vline(37, 10, 42, cd[4])
    for iy in (18, 26, 34):
        c.px(8, iy, tl[4])
        c.px(38, iy, tl[3])
    # Moorish corner arch spandrel brackets under lintel
    c.poly([(11, 12), (16, 12), (11, 17)], cd[3])
    c.poly([(36, 12), (31, 12), (36, 17)], cd[2])

    # Class A 3/4 Carved Cedar & Gold Lintel Crossbeam (y=5..11, 5px top plane + front beam)
    c.chamfer_rect(3, 5, 44, 9, 1, cd[4])
    c.hline(4, 43, 5, cd[6])
    c.hline(3, 44, 9, yl[4])
    c.rect(4, 10, 43, 12, cd[2])
    for tx in range(12, 37, 6):
        c.px(tx, 11, yl[4])
        c.px(tx + 2, 11, tl[4])
    # Twin golden spire finials + central crescent crest
    c.rect(7, 2, 10, 5, yl[4])
    c.rect(37, 2, 40, 5, yl[3])
    c.chamfer_rect(20, 3, 27, 6, 1, yl[4])
    c.px(23, 2, yl[4])
    c.px(24, 2, yl[3])

    # Crimson Silk Suspension Cords holding Ceremonial Gong
    c.line(17, 12, 19, 17, rd[3])
    c.line(30, 12, 28, 17, rd[3])
    c.px(17, 12, yl[4])
    c.px(30, 12, yl[4])

    # Large Gleaming Embossed Golden Ceremonial Gong (cx=23.5, cy=25.5, r=10.5)
    c.ellipse(24.2, 26.0, 10.2, 10.2, og[2])  # 3/4 right/bottom rim thickness
    c.ellipse(23.5, 25.5, 10.0, 10.0, yl[3])
    c.ellipse(23.2, 25.2, 8.2, 8.2, yl[4])
    c.ellipse_ring(23.5, 25.5, 6.8, 6.8, og[3], steps=48)
    # Radiant embossed sun rays & raised central boss dome
    for dx, dy in ((-5, 0), (5, 0), (0, -5), (0, 5), (-4, -4), (4, 4), (-4, 4), (4, -4)):
        c.px(23 + dx, 25 + dy, og[4])
    c.ellipse(23.5, 25.5, 3.4, 3.4, og[3])
    c.ellipse(23.2, 25.2, 2.5, 2.5, yl[4])

    # Padded Crimson Velvet Gong Mallet hanging on right pillar
    c.vline(41, 20, 28, cd[4])
    c.ellipse(41.0, 29.0, 2.0, 2.0, rd[3])
    c.px(40, 28, rd[4])

    c.outline_silhouette(dw[1])
    # Post-outline brilliant gold speculars across hammered gong
    c.line(18, 20, 21, 17, yl[5])
    c.px(22, 24, yl[5])
    c.px(23, 24, yl[5])
    c.px(22, 25, yl[5])
    c.px(8, 2, yl[5])
    c.shadow_under(6, 44, 44, 46, ink[0])
    return c


# ---------------------------------------------------------------------------
# 8. de-w02-mus-flt (2x2 = 32x32, Class B)
# Open velvet-lined wooden case holding reed ney flutes and tiny brass finger cymbals.
# ---------------------------------------------------------------------------
def make_mus_flt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    cd = R["cedar"]
    st = R["straw"]
    yl = R["yellow"]
    rd = R["red"]
    tl = R["teal"]
    wh = R["white"]
    ink = R["ink"]

    # Open Hinged Cedar Lid tilted upright at back (y=4..13)
    c.rect(4, 4, 27, 13, cd[3])
    c.hline(4, 27, 4, cd[5])
    # Crimson velvet inner lid liner with gold ribbon diamond
    c.rect(6, 6, 25, 12, rd[2])
    c.line(8, 6, 15, 12, yl[3])
    c.line(16, 12, 23, 6, yl[3])
    # Brass corner brackets & hinges
    c.rect(4, 4, 5, 5, yl[4])
    c.rect(26, 4, 27, 5, yl[3])
    c.px(9, 13, yl[4])
    c.px(22, 13, yl[4])

    # Lower Case Body 3/4 Top Velvet Tray Plane (y=13..22, 10px deep!)
    c.rect(3, 13, 28, 22, cd[4])
    c.rect(5, 14, 26, 21, rd[1])
    c.rect(6, 15, 25, 20, rd[2])

    # Three Reed Ney Flutes resting diagonally/horizontally on crimson velvet
    # Top longest bash-ney flute with golden brass mouthpiece & node rings
    c.hline(6, 24, 15, st[4])
    c.hline(6, 7, 15, yl[4])
    for nx in (11, 15, 19, 22):
        c.px(nx, 15, dw[2])
    # Second medium ney flute
    c.hline(7, 22, 17, st[3])
    c.px(7, 17, yl[4])
    for nx in (12, 16, 19):
        c.px(nx, 17, dw[2])
    # Shorter piccolo reed flute on left
    c.hline(7, 16, 19, st[4])
    c.px(7, 19, tl[4])
    c.px(11, 19, dw[2])
    c.px(14, 19, dw[2])

    # Pair of gleaming Brass Zills (finger cymbals) nestled on right velvet compartment
    c.vline(18, 18, 20, cd[3])  # compartment divider
    c.ellipse(20.5, 19.2, 1.8, 1.3, yl[4])
    c.ellipse(23.8, 19.2, 1.8, 1.3, yl[4])
    c.px(20, 18, rd[4])  # tiny silk finger loop
    c.px(24, 18, rd[4])

    # Front Cedar Elevation of Case with Pearl Inlay & Golden Clasp (y=22..28)
    c.hline(3, 28, 22, cd[5])
    c.rect(3, 23, 28, 27, cd[2])
    c.rect(3, 23, 4, 27, yl[3])
    c.rect(27, 23, 28, 27, yl[2])
    c.rect(14, 22, 17, 25, yl[4])  # front clasp
    c.px(9, 25, wh[5])
    c.px(22, 25, wh[5])
    c.px(10, 25, tl[4])
    c.px(21, 25, tl[4])

    c.outline_silhouette(dw[1])
    c.px(20, 19, yl[5])
    c.px(23, 19, yl[5])
    c.px(15, 23, yl[5])
    c.shadow_under(5, 29, 28, 29, ink[0])
    return c


# ---------------------------------------------------------------------------
# 9. de-w02-mus-cnd (1x3 = 16x48, Class A)
# Tall lotus-bud gilded brass stage lamp burning warm flickering flame.
# ---------------------------------------------------------------------------
def make_mus_cnd() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    dw = R["darkwood"]
    cr = R["cream"]
    wh = R["white"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    pk = R["pink"]
    tl = R["teal"]
    ink = R["ink"]

    # Stepped Octagonal Marble & Brass Base (y=38..45)
    c.ellipse(7.5, 43.0, 5.2, 2.2, yl[2])
    c.ellipse(7.5, 42.0, 4.6, 1.8, yl[4])
    c.ellipse(7.5, 40.5, 3.4, 1.4, cr[5])

    # Slender Turned Gilded Column with Turquoise Enamel Collars (y=19..40)
    c.rect(6, 19, 9, 40, yl[3])
    c.vline(6, 19, 40, yl[4])
    c.vline(9, 19, 40, og[2])
    # Ornamental nodes along shaft
    for ny, col in ((24, tl[4]), (30, yl[4]), (35, tl[3])):
        c.hline(5, 10, ny, col)
        if col == yl[4]:
            c.hline(5, 10, ny + 1, yl[2])

    # Open Lotus-Petal Brass & Rose-Enamel Fire Bowl (y=12..19)
    # Lower calyx leaves
    c.hline(5, 10, 18, tl[3])
    c.poly([(3, 14), (12, 14), (10, 18), (5, 18)], pk[3])
    # Individual sculpted golden & rose lotus petals
    for px_x in (3, 6, 9, 12):
        c.vline(px_x, 13, 16, yl[4] if px_x < 9 else yl[3])
    c.px(4, 15, pk[4])
    c.px(7, 15, pk[5])
    c.px(10, 15, pk[3])
    # 3/4 Elliptical inner oil cup rim
    c.ellipse(7.5, 13.0, 4.2, 1.6, yl[4])
    c.hline(5, 10, 13, og[2])

    # Warm Flickering Stage Flame rising above lotus bowl (y=4..12)
    c.ellipse(7.5, 10.0, 2.6, 2.8, rd[3])
    c.poly([(5, 10), (7, 4), (10, 10)], og[4])
    c.poly([(6, 11), (7, 6), (9, 11)], yl[4])

    c.outline_silhouette(dw[1])
    # Radiant flame core & brass highlights AFTER outline
    c.vline(7, 7, 11, yl[5])
    c.px(7, 9, wh[6])
    c.px(8, 10, yl[5])
    c.px(6, 30, yl[5])
    c.shadow_ellipse(8.2, 44.5, 5.2, 1.8, ink[0])
    return c


# ---------------------------------------------------------------------------
# 10. de-w02-mus-chr (1x1 = 16x16, Class C)
# Compact octagonal gold-tasseled turquoise silk ottoman stool.
# ---------------------------------------------------------------------------
def make_mus_chr() -> Canvas:
    c = Canvas(1, 1)  # 16x16
    dw = R["darkwood"]
    cd = R["cedar"]
    tl = R["teal"]
    yl = R["yellow"]
    rd = R["red"]
    ink = R["ink"]

    # Octagonal Plump Turquoise Silk 3/4 Top Cushion (y=2..8, 7px deep!)
    c.chamfer_rect(2, 2, 13, 8, 2, tl[3])
    c.chamfer_rect(3, 3, 12, 7, 2, tl[4])
    c.hline(4, 11, 3, tl[5])
    # Central tufted gold button & diamond crease lines
    c.px(7, 5, yl[4])
    c.px(8, 5, yl[3])
    c.px(6, 4, tl[2])
    c.px(9, 6, tl[2])
    # Golden cord piping around front cushion rim
    c.hline(3, 12, 8, yl[4])
    c.px(2, 7, yl[3])
    c.px(13, 7, yl[3])

    # Pleated Silk Side Skirt with Hanging Gold Tassels & Cedar Feet (y=9..13)
    c.rect(2, 9, 13, 11, tl[2])
    c.hline(3, 12, 10, rd[3])
    for tx in (3, 6, 9, 12):
        c.px(tx, 10, yl[4])
        c.px(tx, 11, yl[3])
    # Carved cedar base ring & stubby feet
    c.hline(3, 12, 12, cd[2])
    c.px(3, 13, cd[3])
    c.px(4, 13, yl[3])
    c.px(11, 13, cd[2])
    c.px(12, 13, yl[2])

    c.outline_silhouette(dw[1])
    c.px(7, 5, yl[5])
    c.shadow_under(4, 14, 14, 14, ink[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w02-mus-stg", 4, 3, "Class B", make_mus_stg),
    ("de-w02-mus-oud", 2, 2, "Class B", make_mus_oud),
    ("de-w02-mus-drm", 2, 2, "Class B", make_mus_drm),
    ("de-w02-mus-hrp", 2, 3, "Class A", make_mus_hrp),
    ("de-w02-mus-qan", 3, 2, "Class B", make_mus_qan),
    ("de-w02-mus-sit", 2, 3, "Class A", make_mus_sit),
    ("de-w02-mus-gng", 3, 3, "Class A", make_mus_gng),
    ("de-w02-mus-flt", 2, 2, "Class B", make_mus_flt),
    ("de-w02-mus-cnd", 1, 3, "Class A", make_mus_cnd),
    ("de-w02-mus-chr", 1, 1, "Class C", make_mus_chr),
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
    cell_w, cell_h = 340, 368
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE02 Sultan Palace Courtyard - Batch de02_b07 Musician Dais & Oud/Darbuka/Harp (4x QA | fable-city.json)",
        fill=(244, 236, 220, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(34, 29, 42, 255),
            outline=(82, 70, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (50, 44, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(60, 53, 68, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 72, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(118, 102, 124, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(46, 40, 54, 255), outline=(124, 108, 130, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 172, 192, 255))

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

    verify_against_catalog("de02_b07", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
