#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE02 batch de02_b02.

Slug: de02_sultan_palace_courtyard / Batch: de02_b02
Title: 청록·황금 타일 궁전 분수·수로·대리석 아치·정원 파고라 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left warm sunlight)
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
        self,
        col: RGBA,
        x0: int = 0,
        y0: int = 0,
        x1: int | None = None,
        y1: int | None = None,
    ) -> None:
        """1px outer contour on transparent neighbors within bounding box."""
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
# 1. de-w02-crt-fnt (4x4 = 64x64, Class A)
# Grand octagonal turquoise-tiled Arabian palace fountain cascading sparkling cyan water.
# ---------------------------------------------------------------------------
def make_crt_fnt() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    bl = R["blue"]
    gl = R["glass"]
    yl = R["yellow"]
    st = R["stone"]
    ik = R["ink"]

    # Tier 1: Wide 3/4 octagonal marble & turquoise-mosaic main basin (x=5..58, y=34..59)
    # Front vertical octagonal exterior walls (y=46..59)
    c.chamfer_rect(5, 38, 58, 59, 8, wh[2])
    c.chamfer_rect(6, 39, 57, 58, 8, tl[2])
    # Mosaic panels on front three octagon facets
    for fx0, fx1, fcol in ((9, 18, tl[3]), (21, 42, tl[3]), (45, 54, tl[1])):
        c.rect(fx0, 50, fx1, 56, fcol)
        c.frame(fx0, 50, fx1, 56, yl[3])
        for mx in range(fx0 + 2, fx1 - 1, 4):
            c.px(mx, 53, yl[4])
            c.px(mx + 1, 53, bl[4])
    # Top 3/4 octagonal marble coping rim (y=34..50)
    c.chamfer_rect(5, 34, 58, 50, 8, wh[5])
    c.chamfer_rect(6, 35, 57, 49, 8, wh[6])
    # Inner sunken north tile wall + main cyan pool water (y=37..47)
    c.chamfer_rect(9, 37, 54, 47, 6, tl[2])
    c.chamfer_rect(9, 40, 54, 47, 6, gl[4])
    c.chamfer_rect(12, 41, 50, 46, 5, gl[5])

    # Central pedestal rising from main pool to Tier 2 (x=27..36, y=31..43)
    c.rect(27, 32, 36, 43, wh[3])
    c.rect(28, 32, 33, 43, wh[5])
    c.hline(26, 37, 43, gl[6])  # Foam ring around pedestal base

    # Tier 2: Middle scalloped turquoise-and-marble basin (cx=31.5, cy=28.5)
    c.ellipse(31.5, 30.5, 14.5, 5.2, wh[3])
    c.ellipse(31.5, 29.5, 13.8, 4.6, tl[3])
    c.ellipse(31.5, 27.5, 14.5, 4.2, wh[6])
    c.ellipse(31.5, 27.5, 11.8, 3.0, gl[4])
    c.ellipse(31.0, 27.5, 9.5, 2.2, gl[5])
    for gx in range(20, 44, 4):
        c.px(gx, 32, yl[4])

    # Tier 2 -> Tier 1 cascading water curtains (6 sparkling streams)
    for wx in (19, 24, 29, 34, 39, 44):
        c.vline(wx, 31, 43, gl[5])
        c.vline(wx + 1, 32, 43, gl[6])
        c.px(wx, 44, wh[6])
        c.px(wx - 1, 43, gl[6])

    # Upper gilded column & Tier 3 lotus bowl (y=14..27)
    c.rect(29, 19, 34, 27, yl[2])
    c.vline(30, 19, 27, yl[4])
    c.ellipse(31.5, 18.5, 8.2, 3.2, yl[3])
    c.ellipse(31.5, 16.8, 8.2, 2.5, wh[6])
    c.ellipse(31.5, 16.8, 6.2, 1.6, gl[5])
    # Tier 3 -> Tier 2 falling cyan streams
    for wx in (25, 29, 34, 38):
        c.vline(wx, 19, 27, gl[6])
        c.px(wx, 28, wh[6])

    # Golden spire nozzle at fountain crown (x=30..33, y=9..16)
    c.poly([(29, 16), (31.5, 9), (34, 16)], yl[3])
    c.vline(31, 9, 16, yl[4])

    c.outline_silhouette(st[0], 4, 8, 59, 60)
    c.shadow_under(11, 56, 60, 61, ik[1])
    c.shadow_under(57, 60, 51, 59, ik[1])

    # Post-outline sparkling fountain plume & arching water droplets (y=2..15)
    c.vline(31, 3, 9, gl[6])
    c.vline(32, 4, 9, wh[6])
    for dx, dy in (
        (30, 3), (33, 3), (28, 5), (35, 5), (26, 8), (37, 8),
        (25, 12), (38, 12), (29, 6), (34, 6), (27, 10), (36, 10),
    ):
        c.px(dx, dy, wh[6] if dy < 7 else gl[6])
    # Sunlit water surface glints
    for sx, sy in ((15, 43), (22, 45), (32, 45), (41, 44), (48, 42)):
        c.hline(sx, sx + 2, sy, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. de-w02-crt-gzb (4x5 = 64x80, Class A)
# Graceful horseshoe-arched white-marble palace courtyard pavilion topped with gilded onion dome.
# ---------------------------------------------------------------------------
def make_crt_gzb() -> Canvas:
    c = Canvas(4, 5)  # 64x80
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    tl = R["teal"]
    bl = R["blue"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["stone"]
    ik = R["ink"]

    # Raised 3/4 octagonal marble pavilion floor dais (x=6..57, y=56..75)
    c.chamfer_rect(6, 58, 57, 75, 6, wh[2])
    c.chamfer_rect(7, 56, 56, 69, 6, wh[5])
    c.hline(13, 50, 56, wh[6])
    # Turquoise-and-gold star mosaic inlaid on the open pavilion floor
    c.chamfer_rect(14, 58, 49, 67, 4, cr[5])
    c.ellipse(31.5, 62.5, 9.5, 3.2, tl[3])
    c.ellipse(31.5, 62.5, 5.5, 1.8, yl[4])
    # Front dais riser & 2-step center stair projection (x=22..41, y=70..77)
    c.hline(10, 53, 71, tl[2])
    for tx in range(12, 52, 4):
        c.px(tx, 71, tl[4])
        c.px(tx + 2, 71, yl[4])
    c.rect(22, 70, 41, 77, wh[3])
    c.rect(23, 70, 40, 73, wh[6])
    c.rect(23, 74, 40, 75, wh[5])

    # Rear inner columns (shaded depth behind front arches, y=34..58)
    for rx in (16, 45):
        c.rect(rx, 34, rx + 2, 58, cw[2])
        c.vline(rx, 34, 58, cw[4])
        c.rect(rx - 1, 56, rx + 3, 58, yl[2])

    # Front left & right polished cream-marble columns (x=9..13, x=50..54, y=34..69)
    for cx0 in (9, 50):
        c.rect(cx0, 35, cx0 + 4, 68, cr[3])
        c.rect(cx0 + 1, 35, cx0 + 3, 68, wh[5])
        c.vline(cx0 + 1, 35, 67, wh[6])
        # Base plinth & golden muqarnas capital
        c.rect(cx0 - 1, 65, cx0 + 5, 69, wh[4])
        c.hline(cx0 - 1, cx0 + 5, 65, yl[3])
        c.rect(cx0 - 1, 34, cx0 + 5, 37, yl[3])
        c.hline(cx0 - 1, cx0 + 5, 35, yl[4])

    # Moorish Horseshoe Arch Arcade & Turquoise Mosaic Spandrels (x=8..55, y=24..39)
    c.rect(8, 25, 55, 38, tl[2])
    c.rect(9, 26, 54, 37, bl[2])
    # Carve out wide graceful horseshoe arch opening (truly transparent center!)
    c.ellipse(31.5, 36.5, 16.5, 8.5, wh[5])
    c.ellipse(31.5, 37.5, 14.5, 7.2, tl[0])
    for y in range(31, 40):
        for x in range(17, 47):
            dx = (x - 31.5) / 14.2
            dy = (y - 37.5) / 7.0
            if dx * dx + dy * dy <= 1.0:
                c.px(x, y, None)
    # Golden arabesque spandrel ornaments on top-left & top-right corners
    for sx in (12, 16, 47, 51):
        c.px(sx, 28, yl[4])
        c.px(sx + 1, 29, tl[4])

    # 3/4 Marble Roof Slab & Stepped Merlon Crown (x=6..57, y=19..25)
    c.poly([(6, 25), (12, 20), (51, 20), (57, 25)], wh[5])
    c.hline(12, 51, 20, wh[6])
    c.hline(6, 57, 25, yl[3])
    for mx in range(8, 55, 6):
        c.rect(mx, 22, mx + 3, 24, wh[6])
        c.px(mx + 1, 21, yl[4])

    # Magnificent Ribbed Gilded Onion Dome & Crescent Spire (cx=31.5, y=2..21)
    c.ellipse(31.5, 20.5, 14.0, 2.8, yl[2])
    c.ellipse(31.5, 15.0, 13.0, 6.8, yl[2])
    c.ellipse(30.0, 14.5, 10.5, 6.0, yl[3])
    c.ellipse(28.0, 13.8, 7.0, 4.8, yl[4])
    c.poly([(24, 10), (31.5, 5), (39, 10)], yl[3])
    c.poly([(25, 10), (30.5, 5), (33, 10)], yl[4])
    # Vertical dome ribs
    for rx_top, rx_mid in ((28, 22), (31, 31), (35, 40)):
        c.line(rx_top, 7, rx_mid, 19, og[3] if rx_mid > 31 else yl[4])
    c.vline(31, 1, 6, yl[4])

    c.outline_silhouette(yl[0], 14, 0, 49, 21)
    c.outline_silhouette(st[0], 5, 20, 58, 78)
    c.shadow_under(11, 56, 76, 78, ik[1])
    c.shadow_under(56, 59, 64, 75, ik[1])

    # Post-outline golden dome highlight & crescent finial
    c.px(30, 1, yl[5])
    c.px(32, 1, yl[5])
    c.px(31, 2, yl[5])
    c.rect(25, 12, 27, 14, yl[5])
    c.px(26, 12, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. de-w02-crt-can (4x2 = 64x32, Class B, decal=True)
# Sleek turquoise-mosaic palace garden water rill reflecting bright desert sun.
# ---------------------------------------------------------------------------
def make_crt_can() -> Canvas:
    c = Canvas(4, 2)  # 64x32 (ground decal: flush sunken rill, NO floating drop shadow)
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    gl = R["glass"]
    yl = R["yellow"]
    st = R["stone"]

    # Beveled 3/4 white-marble & mosaic outer coping (x=1..62, y=4..27)
    c.rect(1, 4, 62, 27, wh[3])
    # North marble curb top plane (y=4..8)
    c.rect(1, 4, 62, 8, wh[5])
    c.hline(1, 62, 4, wh[6])
    # South marble curb top plane (y=23..26) + 1px front bevel (y=27)
    c.rect(1, 23, 62, 26, wh[5])
    c.hline(1, 62, 23, wh[6])
    c.hline(1, 62, 27, cw[2])

    # Turquoise & gold geometric mosaic bands inlaid in both marble curbs
    for mx in range(3, 61, 4):
        c.px(mx, 6, tl[3])
        c.px(mx + 1, 6, tl[4])
        c.px(mx + 2, 6, yl[4])
        c.px(mx, 25, tl[3])
        c.px(mx + 1, 25, tl[4])
        c.px(mx + 2, 25, yl[4])
    for jx in range(15, 62, 16):
        c.vline(jx, 5, 8, cw[3])
        c.vline(jx, 23, 26, cw[3])

    # 3/4 sunken inner north turquoise-tile retaining wall (y=9..12)
    c.rect(2, 9, 61, 12, tl[1])
    for tx in range(3, 60, 3):
        c.rect(tx, 10, tx + 1, 11, tl[2])
        c.px(tx, 10, tl[3])

    # Sparkling sunlit cyan-turquoise water channel (y=13..22)
    c.rect(2, 13, 61, 22, gl[4])
    c.hline(2, 61, 13, tl[2])  # North wall waterline shadow
    c.rect(2, 15, 61, 20, gl[5])
    # Diagonal bright desert-sun reflections & brass micro-spouts
    for sx in (6, 18, 30, 42, 54):
        c.hline(sx, sx + 4, 16, gl[6])
        c.hline(sx + 2, sx + 5, 18, wh[6])
        c.hline(sx - 1, sx + 2, 20, gl[6])
    for nx in (16, 47):
        c.rect(nx, 7, nx + 1, 9, yl[4])
        c.vline(nx, 10, 14, wh[6])

    c.outline_silhouette(st[1], 0, 3, 63, 28)
    return c


# ---------------------------------------------------------------------------
# 4. de-w02-crt-arc (4x4 = 64x64, Class A)
# Striped ochre-and-cream Moorish horseshoe archway framed by delicate mosaic spandrels.
# ---------------------------------------------------------------------------
def make_crt_arc() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    wh = R["white"]
    cr = R["cream"]
    rt = R["rooftile"]
    rd = R["red"]
    tl = R["teal"]
    bl = R["blue"]
    yl = R["yellow"]
    st = R["stone"]
    ik = R["ink"]

    # 3/4 Top cornice roof plane (y=6..12) + stepped Moorish merlons (y=2..6)
    c.poly([(6, 11), (11, 6), (52, 6), (57, 11)], cr[5])
    c.hline(11, 52, 6, wh[6])
    c.rect(6, 11, 57, 13, yl[3])
    for mx in range(8, 55, 7):
        c.rect(mx, 3, mx + 4, 6, cr[5])
        c.rect(mx + 1, 2, mx + 3, 3, yl[4])

    # Main masonry piers & alfiz frame (x=7..56, y=13..58)
    c.rect(7, 13, 56, 58, cr[4])
    c.rect(8, 14, 15, 51, cr[5])
    c.rect(48, 14, 55, 51, cr[3])
    # Alfiz mosaic spandrel panel (x=15..48, y=14..36)
    c.rect(15, 14, 48, 36, tl[2])
    c.frame(15, 14, 48, 36, yl[3])
    for sy in range(16, 24, 3):
        for sx in range(17, 47, 4):
            c.px(sx, sy, tl[4])
            c.px(sx + 2, sy, bl[4])
    c.px(18, 17, yl[4])
    c.px(45, 17, yl[4])

    # Iconic Cordoba striped ochre-and-cream horseshoe arch voussoirs (cx=31.5, cy=31.0)
    for y in range(18, 42):
        for x in range(15, 49):
            dx = (x - 31.5) / 15.5
            dy = (y - 31.0) / 12.5
            r2 = dx * dx + dy * dy
            if 0.42 <= r2 <= 1.0:
                ang = math.atan2(y - 31.0, x - 31.5)
                sector = int((ang + math.pi) / (math.pi / 9.0))
                if sector % 2 == 0:
                    c.px(x, y, rd[3] if x < 34 else rt[3])
                else:
                    c.px(x, y, wh[6] if x < 34 else cr[5])

    # Punch out clean open walk-through horseshoe arch doorway (alpha=0)
    for y in range(23, 59):
        for x in range(21, 43):
            if y <= 34:
                dx = (x - 31.5) / 10.2
                dy = (y - 31.0) / 8.0
                if dx * dx + dy * dy <= 1.0:
                    c.px(x, y, None)
            else:
                if 22 <= x <= 41:
                    c.px(x, y, None)
    # 3/4 Inner arch soffit thickness on left jamb (x=21..23, y=28..57)
    c.rect(21, 35, 23, 57, cr[2])
    for sy in range(26, 35):
        if c.get_alpha(20, sy) == 255 and c.get_alpha(22, sy) == 0:
            c.px(21, sy, rt[2] if sy % 2 == 0 else cr[3])
            c.px(22, sy, rt[1] if sy % 2 == 0 else cr[2])

    # Slender marble jamb columns & carved plinth blocks (y=35..59)
    for jx, is_left in ((17, True), (42, False)):
        c.rect(jx, 35, jx + 3, 52, wh[5] if is_left else wh[3])
        c.vline(jx + 1, 35, 52, wh[6] if is_left else wh[4])
        c.rect(jx - 1, 34, jx + 4, 36, yl[4] if is_left else yl[3])
    for px0, px1 in ((6, 21), (42, 57)):
        c.rect(px0, 52, px1, 59, wh[3])
        c.rect(px0 + 1, 52, px1 - 1, 55, wh[5])
        c.hline(px0 + 1, px1 - 1, 57, tl[3])

    c.outline_silhouette(st[0], 5, 1, 58, 60)
    c.shadow_under(7, 23, 60, 61, ik[1])
    c.shadow_under(43, 59, 60, 61, ik[1])

    # Post-outline golden merlon tips
    for mx in range(8, 55, 7):
        c.px(mx + 2, 2, yl[5])
    return c


# ---------------------------------------------------------------------------
# 5. de-w02-crt-pol (4x3 = 64x48, Class B)
# Geometric white-marble courtyard reflecting pool dotted with pale pink lotuses and water jets.
# ---------------------------------------------------------------------------
def make_crt_pol() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    gl = R["glass"]
    gr = R["green"]
    pk = R["pink"]
    yl = R["yellow"]
    st = R["stone"]
    ik = R["ink"]

    # Geometric chamfered white-marble reflecting pool curb (x=4..59, y=6..42)
    c.chamfer_rect(4, 8, 59, 42, 5, wh[2])
    c.chamfer_rect(4, 6, 59, 37, 5, wh[5])
    c.chamfer_rect(5, 7, 58, 36, 5, wh[6])
    # Front marble elevation with turquoise mosaic band (y=38..42)
    c.hline(9, 54, 40, tl[2])
    for mx in range(11, 53, 4):
        c.px(mx, 40, tl[4])
        c.px(mx + 2, 40, yl[4])

    # Sunken 3/4 north inner tile wall (y=10..14) + reflecting cyan water (y=15..33)
    c.chamfer_rect(8, 10, 55, 33, 3, tl[2])
    for tx in range(10, 54, 3):
        c.px(tx, 12, tl[4])
        c.px(tx + 1, 12, yl[3])
    c.chamfer_rect(8, 15, 55, 33, 3, gl[3])
    c.chamfer_rect(10, 17, 53, 32, 2, gl[4])
    c.rect(14, 19, 48, 30, gl[5])

    # Emerald lily pads & pale pink blooming lotus flowers floating on pool
    pads = [(18, 22), (27, 27), (36, 20), (44, 26), (22, 29)]
    for lx, ly in pads:
        c.ellipse(lx, ly, 3.2, 1.8, gr[2])
        c.ellipse(lx - 0.3, ly - 0.2, 2.3, 1.2, gr[4])
    lotuses = [(19, 21), (28, 26), (44, 25)]
    for fx, fy in lotuses:
        c.ellipse(fx, fy, 2.2, 1.5, pk[3])
        c.hline(fx - 1, fx + 1, fy - 1, pk[5])
        c.px(fx, fy, yl[4])

    # Twin corner gilded brass fountain nozzles & water arcs
    for nx, dir_x in ((10, 1), (53, -1)):
        c.rect(nx, 11, nx + 1, 13, yl[4])
        c.line(nx, 11, nx + dir_x * 6, 18, gl[6])
        c.px(nx + dir_x * 3, 13, wh[6])
        c.hline(nx + dir_x * 5, nx + dir_x * 7, 19, wh[6])

    c.outline_silhouette(st[0], 3, 5, 60, 43)
    c.shadow_under(9, 57, 43, 44, ik[1])

    # Water shimmer highlights
    c.hline(30, 34, 23, wh[6])
    c.hline(15, 17, 27, gl[6])
    c.hline(47, 50, 22, gl[6])
    return c


# ---------------------------------------------------------------------------
# 6. de-w02-crt-brg (4x2 = 64x32, Class B)
# Low arched white-marble courtyard footbridge inlaid with golden geometric tiles.
# ---------------------------------------------------------------------------
def make_crt_brg() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    tl = R["teal"]
    yl = R["yellow"]
    st = R["stone"]
    ik = R["ink"]

    # Helper arch curve y_arch(x): peaks at center x=31.5 by 4px
    def arch_dy(x: int) -> int:
        t = (x - 31.5) / 28.0
        return int(round(4.0 * (1.0 - t * t)))

    # Rear balustrade parapet (y shifts up over arch)
    for x in range(5, 59):
        dy = arch_dy(x)
        top_r = 7 - dy
        c.vline(x, top_r, top_r + 4, wh[4])
        c.px(x, top_r, wh[6])
        if x % 3 == 0:
            c.px(x, top_r + 2, tl[3])

    # 3/4 Arched white-marble footbridge walkway deck inlaid with golden tiles
    for x in range(4, 60):
        dy = arch_dy(x)
        y_top = 11 - dy
        y_bot = 19 - dy
        c.vline(x, y_top, y_bot, cr[5] if 7 <= x <= 56 else wh[5])
        c.px(x, y_top, wh[6])
        # Golden & turquoise diamond tile runner along walkway center
        if (x % 6) in (2, 3):
            c.px(x, y_top + 4, yl[4])
            c.px(x, y_top + 3, tl[4])
        elif (x % 6) == 4:
            c.px(x, y_top + 4, tl[3])

    # Front balustrade & arched stone side elevation (x=4..59)
    for x in range(4, 60):
        dy = arch_dy(x)
        rail_top = 16 - dy
        deck_bot = 24 - dy
        c.vline(x, rail_top, deck_bot, wh[3])
        c.px(x, rail_top, wh[6])
        # Turquoise tile lattice slots along front balustrade
        if 8 <= x <= 55 and (x % 4) in (1, 2):
            c.px(x, rail_top + 2, tl[3])
            c.px(x, rail_top + 3, tl[4])
        c.px(x, rail_top + 5, yl[3])
        # Bridge abutment piers at left and right ends extending down to y=27
        if x <= 16 or x >= 47:
            c.vline(x, deck_bot, 27, wh[2] if x >= 47 else wh[3])

    # 4 Marble newel posts topped with golden spheres (rear & front pairs)
    for px0 in (5, 22, 40, 56):
        dy = arch_dy(px0)
        for py in (6 - dy, 15 - dy):
            c.rect(px0, py, px0 + 2, py + 5, wh[5])
            c.rect(px0, py - 1, px0 + 2, py, yl[4])

    c.outline_silhouette(st[0], 2, 1, 61, 29)
    c.shadow_under(4, 18, 29, 30, ik[1])
    c.shadow_under(46, 60, 29, 30, ik[1])

    # Post-outline golden newel glints
    for px0 in (5, 22, 40, 56):
        dy = arch_dy(px0)
        c.px(px0, 14 - dy, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. de-w02-crt-bnc (3x2 = 48x32, Class B)
# Ornate tiled courtyard bench topped with crimson silk seat cushion and bolsters.
# ---------------------------------------------------------------------------
def make_crt_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    tl = R["teal"]
    bl = R["blue"]
    yl = R["yellow"]
    rd = R["red"]
    mp = R["maple"]
    st = R["stone"]
    ik = R["ink"]

    # Scalloped marble & turquoise-mosaic arched backrest (x=7..40, y=4..16)
    c.chamfer_rect(7, 6, 40, 16, 3, wh[4])
    c.ellipse(23.5, 6.5, 9.5, 3.0, wh[5])
    c.hline(11, 36, 5, wh[6])
    c.rect(9, 8, 38, 14, tl[2])
    c.frame(9, 8, 38, 14, yl[3])
    for mx in range(11, 37, 4):
        c.px(mx, 10, tl[4])
        c.px(mx + 2, 10, bl[4])
        c.px(mx + 1, 12, yl[4])

    # Plush 3/4 crimson silk seat cushion & turquoise bolsters (x=8..39, y=15..21)
    c.rect(8, 15, 39, 20, mp[2])
    c.rect(9, 15, 38, 19, rd[3])
    c.rect(11, 15, 35, 17, rd[4])
    c.hline(12, 33, 15, rd[5])
    for tx in range(14, 35, 5):
        c.px(tx, 17, yl[4])
    # Rolled turquoise-and-gold silk bolsters at left & right ends
    for bx in (9, 35):
        c.rect(bx, 13, bx + 3, 18, tl[3])
        c.vline(bx + 1, 13, 18, tl[4])
        c.hline(bx, bx + 3, 15, yl[4])

    # Scrolled white-marble armrests & front mosaic apron + legs (y=12..28)
    for ax in (5, 39):
        c.rect(ax, 12, ax + 3, 27, wh[3])
        c.rect(ax, 12, ax + 2, 25, wh[5])
        c.px(ax + 1, 12, yl[4])
    c.rect(8, 21, 39, 24, wh[4])
    c.hline(9, 38, 22, tl[3])
    for mx in range(11, 38, 4):
        c.px(mx, 22, yl[4])
    # Carved marble scroll feet
    for lx in (7, 22, 37):
        c.rect(lx, 24, lx + 3, 28, wh[3])
        c.vline(lx + 1, 24, 27, wh[5])

    c.outline_silhouette(st[0], 4, 2, 43, 29)
    c.shadow_under(7, 42, 29, 30, ik[1])

    c.px(23, 4, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. de-w02-crt-urn (3x3 = 48x48, Class A)
# Carved marble palace wall fountain framed in azure star tiles pouring into a pool.
# ---------------------------------------------------------------------------
def make_crt_urn() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wh = R["white"]
    cr = R["cream"]
    tl = R["teal"]
    bl = R["blue"]
    gl = R["glass"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["stone"]
    ik = R["ink"]

    # Monumental 3/4 carved marble wall-fountain stele (x=9..38, y=5..36)
    c.poly([(9, 9), (13, 5), (34, 5), (38, 9)], cr[5])
    c.hline(13, 34, 5, wh[6])
    c.rect(9, 9, 38, 35, wh[4])
    c.rect(10, 10, 12, 34, wh[5])
    c.rect(35, 10, 37, 34, cr[3])
    # Golden finial crest
    c.ellipse(23.5, 4.5, 2.5, 2.0, yl[4])

    # Recessed horseshoe-arch azure & turquoise star-mosaic niche (x=13..34, y=11..32)
    c.rect(13, 11, 34, 32, bl[1])
    c.frame(13, 11, 34, 32, yl[3])
    c.ellipse(23.5, 18.0, 8.5, 6.0, bl[2])
    c.rect(15, 18, 32, 31, bl[2])
    for sy in range(14, 30, 4):
        for sx in range(16, 32, 4):
            c.px(sx, sy, tl[4])
            c.px(sx + 2, sy + 2, yl[4])

    # Sculpted golden lion head spout at center of niche (cx=23.5, cy=20.0)
    c.ellipse(23.5, 19.5, 4.2, 3.8, og[3])
    c.ellipse(23.0, 19.2, 3.2, 2.8, yl[4])
    c.px(22, 18, yl[5])
    c.px(25, 18, yl[5])

    # Semicircular 3/4 white-marble floor catch basin (cx=23.5, cy=36.5)
    c.ellipse(23.5, 39.0, 15.0, 5.2, wh[2])
    c.ellipse(23.5, 37.8, 14.5, 4.8, tl[3])
    c.ellipse(23.5, 35.8, 15.0, 4.5, wh[6])
    c.ellipse(23.5, 35.8, 12.2, 3.2, gl[4])
    c.ellipse(23.5, 36.0, 9.5, 2.3, gl[5])

    # Pouring cyan water jet from lion mouth into catch pool (x=22..25, y=21..36)
    c.rect(22, 21, 25, 35, gl[5])
    c.vline(23, 21, 35, gl[6])
    c.vline(24, 22, 35, wh[6])

    c.outline_silhouette(st[0], 7, 2, 40, 45)
    c.shadow_under(10, 39, 44, 46, ik[1])

    # Post-outline splash foam & golden crown glint
    c.hline(20, 27, 36, wh[6])
    c.px(19, 35, gl[6])
    c.px(28, 35, gl[6])
    c.px(23, 3, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. de-w02-crt-col (2x4 = 32x64, Class A)
# Slender polished cream-marble Moorish courtyard column with geometric muqarnas capital.
# ---------------------------------------------------------------------------
def make_crt_col() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    wh = R["white"]
    cr = R["cream"]
    tl = R["teal"]
    yl = R["yellow"]
    st = R["stone"]
    ik = R["ink"]

    # Stepped 3/4 marble pedestal plinth (x=7..24, y=50..60)
    c.rect(7, 53, 24, 60, wh[3])
    c.rect(7, 51, 24, 54, wh[5])
    c.hline(8, 23, 51, wh[6])
    c.hline(8, 23, 58, tl[3])
    for mx in range(9, 23, 3):
        c.px(mx, 58, yl[4])
    # Molded torus ring collar at shaft base (y=48..51)
    c.ellipse(15.5, 50.0, 6.5, 2.0, cr[4])
    c.hline(10, 21, 49, yl[4])

    # Slender polished cream-marble cylindrical shaft (x=11..20, y=20..49)
    c.rect(11, 20, 20, 49, cr[4])
    c.rect(12, 20, 16, 49, cr[5])
    c.vline(13, 20, 49, wh[6])
    c.vline(19, 20, 49, cr[2])
    c.vline(20, 20, 49, cr[1])
    # Golden astragal collar bands
    for ry in (21, 34, 47):
        c.hline(10, 21, ry, yl[4])
        c.hline(11, 20, ry + 1, yl[2])

    # Flaring honeycomb muqarnas gilded capital (x=7..24, y=11..20)
    c.poly([(7, 11), (24, 11), (20, 20), (11, 20)], yl[2])
    c.poly([(8, 11), (19, 11), (17, 20), (11, 20)], yl[4])
    # Geometric muqarnas cells with turquoise enamel
    for cx0 in (9, 13, 17, 21):
        c.px(cx0, 13, tl[4])
        c.px(cx0 + 1, 16, tl[3])
        c.px(cx0, 15, yl[1])

    # Visible 3/4 square abacus arch-springer top block (x=6..25, y=4..11)
    c.poly([(6, 8), (10, 4), (25, 4), (25, 8)], wh[5])
    c.hline(10, 24, 4, wh[6])
    c.rect(6, 8, 25, 10, cr[4])
    c.hline(6, 25, 8, wh[6])
    c.hline(7, 24, 10, yl[3])

    c.outline_silhouette(st[0], 5, 3, 26, 61)
    c.shadow_under(9, 26, 61, 62, ik[1])
    c.shadow_under(25, 27, 54, 61, ik[1])

    c.px(12, 12, yl[5])
    c.px(14, 14, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. de-w02-crt-sun (2x2 = 32x32, Class B)
# Star-shaped turquoise-and-marble palace courtyard sundial with gilded gnomon.
# ---------------------------------------------------------------------------
def make_crt_sun() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wh = R["white"]
    tl = R["teal"]
    nv = R["navy"]
    yl = R["yellow"]
    og = R["orange"]
    st = R["stone"]
    ik = R["ink"]

    # Octagonal marble pedestal base & short column (y=19..28)
    c.chamfer_rect(8, 24, 23, 28, 2, wh[3])
    c.chamfer_rect(9, 23, 22, 26, 2, wh[5])
    c.rect(12, 18, 19, 24, wh[4])
    c.vline(13, 18, 24, wh[6])
    c.hline(11, 20, 23, yl[3])

    # 3/4 Eight-pointed star dial table (cx=15.5, cy=14.0)
    # Two overlapping 3/4 squares/diamonds forming crisp 8-point Islamic star
    c.rect(7, 9, 24, 19, wh[3])
    c.rect(7, 8, 24, 17, wh[5])
    c.poly([(15.5, 5), (27, 13), (15.5, 21), (4, 13)], wh[3])
    c.poly([(15.5, 5), (27, 12.5), (15.5, 19.5), (4, 12.5)], wh[6])

    # Inner turquoise star-inlay ring & golden hour-mark rays
    c.ellipse(15.5, 12.8, 7.2, 4.2, tl[3])
    c.ellipse(15.5, 12.8, 5.2, 3.0, wh[5])
    for hx, hy in ((9, 12), (11, 10), (15, 9), (20, 10), (22, 12), (20, 15), (15, 16), (11, 15)):
        c.px(hx, hy, yl[3])

    # Cast dark blue sundial shadow wedge on lower-right dial quadrant
    c.poly([(15, 13), (22, 14), (19, 16)], tl[1])
    c.line(16, 13, 21, 14, nv[1])

    # Gleaming triangular pierced-gold gnomon fin rising from center (x=13..18, y=4..13)
    c.poly([(13, 13), (16, 4), (18, 13)], yl[3])
    c.line(13, 13, 16, 4, yl[4])
    c.px(16, 10, tl[3])  # Pierced star aperture in gnomon

    c.outline_silhouette(st[0], 3, 3, 28, 29)
    c.shadow_under(10, 25, 29, 30, ik[1])

    c.px(16, 4, yl[5])
    c.px(15, 6, yl[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w02-crt-fnt", 4, 4, "Class A", make_crt_fnt),
    ("de-w02-crt-gzb", 4, 5, "Class A", make_crt_gzb),
    ("de-w02-crt-can", 4, 2, "Class B (decal)", make_crt_can),
    ("de-w02-crt-arc", 4, 4, "Class A", make_crt_arc),
    ("de-w02-crt-pol", 4, 3, "Class B", make_crt_pol),
    ("de-w02-crt-brg", 4, 2, "Class B", make_crt_brg),
    ("de-w02-crt-bnc", 3, 2, "Class B", make_crt_bnc),
    ("de-w02-crt-urn", 3, 3, "Class A", make_crt_urn),
    ("de-w02-crt-col", 2, 4, "Class A", make_crt_col),
    ("de-w02-crt-sun", 2, 2, "Class B", make_crt_sun),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE02 Sultan Palace Courtyard - Batch de02_b02 Turquoise Fountains & Marble Arches (4x QA | fable-city.json)",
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
            outline=(84, 72, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 332
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (50, 44, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(60, 53, 72, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(118, 104, 126, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(46, 40, 56, 255), outline=(124, 110, 134, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(244, 236, 224, 255))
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

    verify_against_catalog("de02_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
