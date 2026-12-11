#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE03 batch de03_b04.

Slug: de03_sun_pyramid_ancient_ruins / Batch: de03_b04
Title: 모래에 반묻힌 고대 사암 유적·무너진 기둥·석상 잔해 (10)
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


def draw_sand_drift(c: Canvas, pts: list[tuple[float, float]], crest_pts: list[tuple[float, float]]) -> None:
    """Warm golden desert sand drift mound with sunlit upper slope."""
    cd = R["cedar"]
    cr = R["cream"]
    c.poly(pts, cd[4])
    c.poly(crest_pts, cd[5])
    if len(crest_pts) >= 2:
        x0 = int(min(p[0] for p in crest_pts)) + 2
        x1 = int(max(p[0] for p in crest_pts)) - 2
        ym = int(min(p[1] for p in crest_pts)) + 1
        if x0 <= x1:
            c.hline(x0, x1, ym, cr[4])


# ---------------------------------------------------------------------------
# 1. de-w03-rui-col (2x3 = 32x48, Class A)
# Cracked weathered hieroglyph temple column snapped mid-shaft amid drifting dunes.
# ---------------------------------------------------------------------------
def make_rui_col() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    tl = R["teal"]
    rd = R["red"]
    ink = R["ink"]

    # Half-buried cracked sandstone plinth at base (x=5..26, y=35..43)
    c.rect(5, 35, 26, 38, cr[4])
    c.hline(5, 25, 35, cr[5])
    c.rect(5, 39, 26, 43, cd[4])

    # Thick cylindrical sandstone column shaft (x=8..23, y=10..38)
    for y in range(10, 39):
        for x in range(8, 24):
            nx = (x - 15.5) / 7.5
            if nx < -0.5:
                col = cr[4]
            elif nx < -0.05:
                col = cr[5]
            elif nx < 0.35:
                col = cr[3]
            elif nx < 0.72:
                col = cd[4]
            else:
                col = cd[2]
            c.px(x, y, col)

    # Basal faded lotus leaves & masonry drum joint (y=24, y=31..38)
    c.hline(8, 23, 24, cd[3])
    for lx, lcol in ((10, tl[3]), (14, rd[3]), (18, tl[2]), (21, sw[3])):
        c.poly([(lx - 2, 38), (lx, 31), (lx + 2, 38)], lcol)

    # Jagged Snapped 3/4 Cross-Section Top Plane (cx=15.5, cy=10.5, rx=7.8, ry=3.6)
    c.ellipse(15.5, 11.2, 7.8, 3.6, cd[3])
    c.ellipse(15.5, 10.5, 7.5, 3.3, cr[5])
    # Irregular jagged stone break spikes rising on rear-left & right rim (y=6..10)
    c.poly([(8, 10), (10, 6), (13, 9), (15, 7), (18, 10)], cr[4])
    c.vline(10, 7, 10, cr[5])
    c.poly([(19, 10), (21, 7), (23, 10)], cd[4])
    # Rough broken stone core texture & ancient square dowel socket hole in center
    c.ellipse(15.5, 10.8, 5.2, 2.0, sw[4])
    c.rect(14, 10, 17, 11, ch[2])
    c.px(15, 10, ch[1])

    # Deep vertical fracture crack down front of column shaft
    c.line(17, 14, 15, 22, ch[2])
    c.line(15, 22, 18, 30, ch[2])

    # Sweeping golden desert sand dunes drifting across plinth & lower column drum (y=33..44)
    draw_sand_drift(
        c,
        [(2, 44), (6, 36), (15, 35), (24, 38), (29, 43), (29, 44)],
        [(3, 43), (7, 37), (15, 36), (22, 39), (26, 43)],
    )
    c.poly([(18, 44), (24, 37), (29, 41), (29, 44)], cd[5])

    c.outline_silhouette(ch[1], 1, 4, 30, 45)
    c.shadow_under(5, 28, 45, 46, ink[0])

    # Faded painted turquoise & gold hieroglyphs on surviving upper drum AFTER outlining
    c.px(12, 17, yl[4])
    c.hline(11, 13, 18, tl[4])
    c.vline(12, 18, 21, yl[4])
    c.rect(19, 17, 20, 18, yl[3])
    c.hline(11, 14, 27, tl[4])
    c.px(13, 28, yl[4])
    return c


# ---------------------------------------------------------------------------
# 2. de-w03-rui-fln (4x2 = 64x32, Class B)
# Toppled drum segments of an ancient sandstone pillar half-submerged in ochre sand.
# ---------------------------------------------------------------------------
def make_rui_fln() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    tl = R["teal"]
    rd = R["red"]
    ink = R["ink"]

    # Segment 1 (Left x=4..22, y=7..23): Toppled polychrome Lotus Bell Capital lying on its side
    for x in range(5, 22):
        t = (21 - x) / 16.0  # flares wider toward left bell rim (x=5)
        ry = int(round(5.0 + t * 2.5))
        cy = 15
        for y in range(cy - ry, cy + ry + 1):
            ny = (y - cy) / max(ry, 1)
            if x <= 7:
                col = yl[4] if ny < 0.1 else yl[2]
            elif (y % 3) == 0:
                col = tl[4] if ny < 0.0 else tl[2]
            elif (y % 3) == 1:
                col = rd[3] if ny < 0.0 else rd[2]
            else:
                col = cr[5] if ny < -0.1 else cd[4]
            c.px(x, y, col)
    # 3/4 fractured stone cross-section on right end of fallen capital (cx=21.5, cy=15)
    c.ellipse(21.5, 15.0, 2.5, 5.2, cr[4])
    c.rect(21, 14, 22, 16, ch[2])

    # Segment 2 (Center x=25..43, y=9..24): Toppled cylindrical hieroglyph drum segment
    for x in range(26, 43):
        for y in range(10, 24):
            ny = (y - 16.5) / 6.8
            if ny < -0.45:
                col = cr[5]  # sunlit 3/4 upper cylinder back!
            elif ny < 0.05:
                col = cr[4]
            elif ny < 0.45:
                col = cr[3]
            else:
                col = cd[3]
            c.px(x, y, col)
    # Fractured 3/4 elliptical stone end-face on left of drum #2 (cx=26.5, cy=16.5, rx=2.6, ry=6.5)
    c.ellipse(26.5, 16.5, 2.8, 6.5, cd[4])
    c.ellipse(26.3, 16.5, 2.2, 5.6, cr[5])
    c.rect(26, 16, 27, 17, ch[2])  # dowel socket
    # Crack & drum band on drum #2
    c.vline(35, 10, 23, cd[3])
    c.line(31, 12, 34, 18, ch[2])

    # Segment 3 (Right x=45..58, y=12..25): Tilted sinking sandstone drum chunk
    for x in range(46, 58):
        y_off = (x - 46) // 4
        for y in range(12 + y_off, 24 + y_off):
            col = cr[5] if y <= 14 + y_off else (cr[3] if y <= 19 + y_off else cd[3])
            c.px(x, y, col)
    c.ellipse(46.0, 17.5, 2.4, 5.2, cr[4])

    # Continuous windblown ochre sand drifts half-submerging all 3 fallen drums (y=19..27)
    draw_sand_drift(
        c,
        [(3, 27), (9, 20), (20, 22), (31, 20), (43, 22), (53, 19), (60, 25), (60, 27)],
        [(4, 26), (10, 21), (20, 23), (31, 21), (43, 23), (53, 20), (58, 25)],
    )

    c.outline_silhouette(ch[1], 2, 5, 61, 28)
    c.shadow_under(4, 59, 28, 29, ink[0])

    # Faded turquoise & gold glyphs on center fallen drum AFTER outlining
    c.px(31, 15, yl[4])
    c.px(32, 15, tl[4])
    c.hline(37, 39, 14, tl[4])
    c.px(38, 16, yl[4])
    return c


# ---------------------------------------------------------------------------
# 3. de-w03-rui-hd1 (3x3 = 48x48, Class A)
# Colossal eroded sandstone pharaoh statue head emerging dramatically at an angle from sand.
# ---------------------------------------------------------------------------
def make_rui_hd1() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    bl = R["blue"]
    tl = R["teal"]
    ink = R["ink"]

    # Colossal Eroded Pharaoh Head tilted ~15 deg in golden sand (x=7..41, y=5..38)
    # Wide flared weathered Nemes Headdress (crown top-left lit y=5..13, right side dipping lower)
    nemes_pts = [
        (14, 5), (31, 7), (40, 16), (39, 34), (9, 34), (7, 17)
    ]
    c.poly(nemes_pts, cd[4])
    # Broad 3/4 sunlit Nemes top crown plane (y=5..12)
    c.poly([(14, 5), (30, 7), (36, 12), (10, 11)], cr[5])

    # Carved weathered Nemes horizontal/tilted stripes (faded blue & gold traces in grooves!)
    for y in range(8, 34):
        for x in range(7, 41):
            if c.get_alpha(x, y) == 255:
                tilted_row = y - (x - 20) // 6
                if tilted_row % 3 == 0:
                    col = bl[2] if (x > 29 or y > 24) else bl[3]
                    # Weathered patches where blue pigment flaked off to bare sandstone
                    if (x * 3 + y) % 5 != 0:
                        col = cd[3] if x > 26 else sw[3]
                else:
                    col = cr[5] if (x < 22 and y < 18) else (cr[4] if x < 29 else cd[4])
                c.px(x, y, col)

    # Eroded Broken Uraeus Cobra stub on tilted brow (x=21..24, y=9..14)
    c.rect(21, 9, 24, 14, yl[3])
    c.vline(22, 9, 13, yl[4])

    # Colossal Sculpted Sandstone Pharaoh Face emerging from sand (x=14..33, y=13..34)
    c.chamfer_rect(14, 13, 33, 33, 3, cr[4])
    for y in range(14, 33):
        for x in range(15, 33):
            if c.get_alpha(x, y) == 255:
                if x < 23 and y < 25:
                    col = cr[5]
                elif x < 28:
                    col = cr[3]
                else:
                    col = cd[4]
                c.px(x, y, col)
    # Faded gold forehead band
    c.line(14, 13, 33, 15, yl[3])

    # Large serene carved Egyptian kohl-lined eyes (tilted slightly: left y=18, right y=19)
    c.hline(16, 20, 18, ch[2])
    c.hline(17, 19, 17, cd[3])
    c.px(18, 18, cr[6])
    c.hline(26, 30, 19, ch[2])
    c.hline(27, 29, 18, cd[3])
    c.px(27, 19, cr[5])

    # Eroded colossal nose (chipped bridge exposing rough sandstone!) + serene weathered lips
    c.poly([(22, 18), (25, 19), (25, 25), (21, 24)], cd[3])
    c.rect(22, 21, 24, 24, sw[3])  # chipped nose fracture plane
    c.hline(19, 27, 27, cd[4])
    c.hline(20, 26, 28, ch[2])
    c.hline(20, 25, 26, cr[5])

    # Deep weathered diagonal fracture crack across right temple & cheek
    c.line(31, 8, 28, 15, ch[2])
    c.line(29, 22, 32, 28, ch[2])

    # Sweeping Golden Sand Dunes burying chin, jaw, and lower Nemes lappets (y=28..44)
    draw_sand_drift(
        c,
        [(2, 44), (7, 32), (18, 30), (29, 33), (39, 29), (45, 38), (45, 44)],
        [(4, 43), (9, 34), (18, 31), (28, 34), (39, 31), (43, 39)],
    )
    # Soft sand ripple lines across foreground dune
    c.hline(10, 20, 38, cr[5])
    c.hline(26, 37, 40, cr[4])

    c.outline_silhouette(ch[1], 1, 3, 46, 45)
    c.shadow_under(5, 44, 45, 46, ink[0])

    # Faded glints of ancient gold & turquoise on brow uraeus AFTER outlining
    c.px(22, 10, yl[5])
    c.px(23, 11, tl[4])
    return c


# ---------------------------------------------------------------------------
# 4. de-w03-rui-arc (4x4 = 64x64, Class A)
# Crumbling weathered sandstone temple lintel archway streaked with cracks and sand.
# ---------------------------------------------------------------------------
def make_rui_arc() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    tl = R["teal"]
    bl = R["blue"]
    rd = R["red"]
    ink = R["ink"]

    # Left standing pylon pier (x=6..20, y=22..59) + Right snapped half-pier (x=43..57, y=34..59)
    # Stepped bases
    c.rect(5, 52, 21, 55, cr[4])
    c.rect(5, 56, 21, 59, cd[4])
    c.rect(42, 52, 58, 55, cr[4])
    c.rect(42, 56, 58, 59, cd[4])

    # Left intact sandstone pier shaft (x=7..19, y=22..53)
    for y in range(22, 54):
        for x in range(7, 20):
            col = cr[5] if x == 7 else (cr[3] if x < 18 else cd[3])
            c.px(x, y, col)
    for jy in (30, 39, 47):
        c.hline(8, 18, jy, cd[3])
    c.line(14, 25, 17, 33, ch[2])  # structural crack

    # Right Broken/Collapsed Pier Stump (x=44..56, y=33..53) with jagged 5px 3/4 fractured top!
    for y in range(35, 54):
        for x in range(44, 57):
            col = cr[4] if x == 44 else (cr[3] if x < 55 else cd[3])
            c.px(x, y, col)
    c.hline(45, 55, 43, cd[3])
    # Jagged 3/4 broken masonry top plane on right pier stump (y=31..36)
    c.poly([(44, 35), (46, 31), (50, 33), (53, 30), (56, 34), (56, 36), (44, 36)], cr[5])
    c.hline(46, 54, 35, sw[4])
    c.line(48, 37, 51, 45, ch[2])

    # Surviving Cantilevered Left-to-Center Temple Lintel (x=4..41, y=6..23) snapped jaggedly on right!
    # 6px 3/4 flat sandstone roof slab top plane (x=4..39, y=6..11)
    c.poly([(4, 6), (39, 6), (41, 9), (38, 11), (4, 11)], cr[4])
    c.hline(4, 38, 6, cr[5])
    c.hline(4, 37, 11, cr[6])
    # Cornice & surviving partial Winged Solar Frieze (x=5..40, y=12..23)
    c.hline(4, 38, 12, cd[2])
    c.hline(5, 37, 13, yl[3])
    c.poly([(5, 14), (39, 14), (41, 18), (37, 23), (5, 23)], cr[3])
    c.hline(20, 37, 23, ch[1])
    # Fractured right edge of broken lintel + partial golden sun & left turquoise falcon wing!
    c.line(38, 7, 40, 18, sw[3])
    c.ellipse(31.5, 18.5, 3.2, 2.8, yl[4])
    c.ellipse(31.2, 18.2, 2.0, 1.8, yl[5])
    for wx in range(11, 28):
        c.px(wx, 17, yl[4])
        c.px(wx, 18, tl[4] if (wx % 2 == 0) else bl[3])
    c.line(23, 14, 26, 22, ch[2])

    # Fallen shattered lintel blocks & winged-sun fragment tumbled at base of right pier (x=38..60, y=47..60)
    c.poly([(38, 55), (45, 51), (51, 54), (49, 59), (38, 59)], cr[4])
    c.poly([(39, 55), (45, 51), (50, 54), (44, 56)], cr[5])  # 3/4 tilted top face of fallen block!
    c.hline(42, 47, 57, tl[3])  # broken wing relief on fallen block

    # Desert sand drifts banking around both pier bases
    draw_sand_drift(
        c,
        [(3, 60), (9, 54), (17, 57), (22, 60)],
        [(4, 59), (9, 55), (15, 58)],
    )
    draw_sand_drift(
        c,
        [(36, 60), (43, 56), (54, 54), (60, 58), (60, 60)],
        [(38, 59), (44, 57), (54, 55), (58, 59)],
    )

    c.outline_silhouette(ch[1], 2, 4, 61, 61)
    c.shadow_under(5, 22, 61, 62, ink[0])
    c.shadow_under(37, 60, 61, 62, ink[0])

    # Surviving glowing glyphs on left pier & broken solar disk AFTER outlining
    c.px(31, 18, cr[6])
    c.px(13, 28, yl[4])
    c.hline(12, 14, 29, tl[4])
    c.vline(13, 29, 32, yl[4])
    c.hline(12, 14, 36, rd[3])
    c.px(13, 43, tl[4])
    c.px(50, 40, tl[3])
    return c


# ---------------------------------------------------------------------------
# 5. de-w03-rui-wal (4x2 = 64x32, Class B)
# Jagged ruined sandstone temple wall bearing faded turquoise and red glyphs.
# ---------------------------------------------------------------------------
def make_rui_wal() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    tl = R["teal"]
    rd = R["red"]
    ink = R["ink"]

    # Stepped Jagged Ruined Ashlar Wall (3 stepped course heights, each with crisp 5px 3/4 top thickness!)
    tiers = [
        (4, 26, 4),    # Left highest wall section: x=4..26, top plane y=4..8, front face y=9..26
        (25, 42, 9),   # Mid stepped-down broken course: x=25..42, top plane y=9..13, front face y=14..26
        (41, 56, 15),  # Right low ruined stump: x=41..56, top plane y=15..19, front face y=20..26
    ]
    for tx0, tx1, ty0 in tiers:
        # 5px 3/4 stone wall top thickness plane
        c.rect(tx0, ty0, tx1, ty0 + 4, cr[4])
        c.hline(tx0, tx1 - 1, ty0, cr[5])
        c.hline(tx0, tx1, ty0 + 4, cr[6])
        for jx in range(tx0 + 7, tx1 - 2, 8):
            c.vline(jx, ty0, ty0 + 4, cd[4])
        # Front vertical sandstone masonry courses (ty0 + 5 .. 26)
        c.hline(tx0, tx1, ty0 + 5, cd[2])
        for y in range(ty0 + 6, 27):
            for x in range(tx0, tx1 + 1):
                if x == tx0:
                    col = cr[4]
                elif x == tx1:
                    col = cd[2]
                else:
                    col = cr[3] if ((y // 5 + x // 10) % 2 == 0) else sw[4]
                c.px(x, y, col)
        for cy_seam in range(ty0 + 9, 26, 5):
            c.hline(tx0 + 1, tx1 - 1, cy_seam, cd[3])

    # Tumbled loose sandstone block beside right breach (x=54..60, y=20..26)
    c.rect(54, 20, 60, 22, cr[5])
    c.rect(54, 23, 60, 26, cd[4])

    # Deep cracks across weathered wall face
    c.line(16, 9, 19, 17, ch[2])
    c.line(34, 14, 32, 22, ch[2])

    # Golden sand drifts banking along base of ruined wall (y=21..27)
    draw_sand_drift(
        c,
        [(2, 27), (8, 22), (19, 25), (30, 27)],
        [(3, 26), (9, 23), (17, 25)],
    )
    draw_sand_drift(
        c,
        [(37, 27), (46, 22), (58, 24), (61, 27)],
        [(39, 26), (46, 23), (56, 25)],
    )

    c.outline_silhouette(ch[1], 1, 2, 62, 28)
    c.shadow_under(4, 60, 28, 29, ink[0])

    # Faded Turquoise, Crimson & Gold Sunk-Relief Hieroglyphs on surviving wall AFTER outlining
    # Eye of Horus & solar disk on left tall section (x=8..22, y=11..20)
    c.hline(8, 13, 12, tl[4])
    c.px(10, 13, yl[4])
    c.px(11, 14, tl[3])
    c.ellipse(19.5, 13.5, 2.0, 1.8, rd[3])
    c.px(19, 13, yl[4])
    c.hline(9, 14, 18, rd[3])
    c.vline(21, 17, 21, tl[4])
    # Glyphs on middle section (x=28..39, y=16..22)
    c.px(29, 17, yl[4])
    c.hline(28, 30, 18, tl[4])
    c.vline(29, 18, 21, yl[3])
    c.rect(36, 17, 37, 19, rd[3])
    c.px(35, 18, tl[4])
    return c


# ---------------------------------------------------------------------------
# 6. de-w03-rui-obe (4x2 = 64x32, Class B)
# Fractured ancient granite obelisk lying split in two across desert gravel.
# ---------------------------------------------------------------------------
def make_rui_obe() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ib = R["ibushi"]
    kr = R["kuro"]
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    ink = R["ink"]

    # Piece 1 (Left x=4..31, y=9..23): Heavy fallen dark-granite obelisk lower shaft
    # 6px 3/4 sunlit top face of fallen square granite shaft (y=9..14)
    c.poly([(4, 9), (30, 10), (32, 14), (29, 15), (4, 14)], ib[5])
    c.hline(5, 29, 9, ib[6])
    c.hline(4, 29, 14, ib[6])
    # Front vertical side face of fallen shaft (y=15..23)
    c.poly([(4, 15), (29, 15), (31, 22), (4, 23)], kr[3])
    c.hline(4, 29, 15, kr[2])
    # Fractured jagged granite cross-section at split (x=29..32, y=11..22)
    c.poly([(29, 11), (32, 14), (31, 22), (28, 21)], ib[4])

    # Piece 2 (Right x=35..60, y=11..24): Split upper obelisk shaft + tarnished Gold Pyramidion tip!
    # Upper granite shaft section (x=35..50, y=11..24, slightly shifted down 2px from fracture)
    c.poly([(36, 11), (50, 11), (50, 16), (34, 16)], ib[5])  # 5px 3/4 top face
    c.hline(36, 49, 11, ib[6])
    c.poly([(34, 17), (50, 17), (50, 23), (35, 23)], kr[3])  # front side face
    # Rough broken left mating face on piece 2
    c.vline(35, 12, 22, ib[3])
    # Golden collar & Horizontal Fallen Gold Pyramidion Apex pointing right (x=50..60, y=11..23)
    c.vline(50, 11, 23, tl[3])
    c.vline(51, 11, 23, yl[4])
    # Upper sunlit golden facet of fallen pyramidion
    c.poly([(52, 11), (60, 17), (52, 17)], yl[5])
    # Lower shaded golden facet of fallen pyramidion
    c.poly([(52, 17), (60, 17), (52, 23)], og[3])
    c.hline(52, 59, 17, yl[4])

    # Scattered granite rubble chips in fracture gap + golden desert sand & gravel drifts
    c.rect(32, 23, 34, 25, ib[4])
    c.px(33, 20, ib[5])
    draw_sand_drift(
        c,
        [(3, 27), (10, 22), (22, 24), (28, 27)],
        [(5, 26), (11, 23), (20, 25)],
    )
    draw_sand_drift(
        c,
        [(38, 27), (47, 22), (57, 21), (61, 26), (61, 27)],
        [(40, 26), (48, 23), (57, 22)],
    )

    c.outline_silhouette(kr[0], 2, 7, 62, 28)
    c.shadow_under(4, 31, 28, 29, ink[0])
    c.shadow_under(35, 60, 28, 29, ink[0])

    # Crisp incised gold & turquoise hieroglyphs along both fallen shaft halves AFTER outlining
    for gx in (8, 13, 18, 23):
        c.px(gx, 12, yl[4])
        c.px(gx + 1, 18, tl[5])
        c.px(gx + 2, 19, yl[4])
    for gx in (39, 44):
        c.px(gx, 13, tl[4])
        c.px(gx + 1, 19, yl[5])
    c.px(55, 14, cr[6])
    return c


# ---------------------------------------------------------------------------
# 7. de-w03-rui-pyr (4x3 = 64x48, Class A)
# Half-buried miniature stepped sandstone pyramid capstone jutting out of golden dunes.
# ---------------------------------------------------------------------------
def make_rui_pyr() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    ink = R["ink"]

    # Four Stepped Sandstone Pyramid Courses jutting out of dunes (each with 3/4 top terrace + front/side elevation!)
    # Tier 4 (lowest visible base x=7..56, y=28..38)
    # Tier 3 (x=12..51, y=21..29)
    # Tier 2 (x=17..46, y=14..22)
    # Tier 1 (x=22..41, y=9..15)
    pyramid_tiers = [
        (7, 56, 28, 38, 3),
        (12, 51, 21, 29, 3),
        (17, 46, 14, 22, 3),
        (22, 41, 9, 15, 2),
    ]
    for lx, rx, ty0, ty1, top_h in pyramid_tiers:
        # 3/4 horizontal sunlit terrace ledge
        c.rect(lx, ty0, rx, ty0 + top_h - 1, cr[5])
        c.hline(lx, rx, ty0 + top_h - 1, cr[6])
        # Front vertical sandstone block face (left-center sunlit, right quarter shaded!)
        split_x = lx + int((rx - lx) * 0.68)
        for y in range(ty0 + top_h, ty1 + 1):
            for x in range(lx, rx + 1):
                if x < split_x:
                    col = cr[4] if x == lx else cr[3]
                elif x == split_x:
                    col = cr[5]  # crisp corner ridge highlight
                else:
                    col = cd[3] if x < rx else cd[2]
                c.px(x, y, col)
        # Vertical stone block joints
        for jx in range(lx + 6, rx - 3, 7):
            c.vline(jx, ty0 + top_h, ty1, cd[3] if jx < split_x else ch[2])

    # Weathered Gleaming Golden Pyramidion Capstone at Summit (x=25..38, y=3..10)
    for y in range(3, 11):
        t = (y - 3) / 7.0
        hw = int(round(0.6 + t * 6.0))
        for x in range(31 - hw, 32 + hw + 1):
            if x <= 32:
                col = yl[5] if (x <= 28 or y <= 5) else yl[4]
            else:
                col = og[3] if x < 32 + hw else yl[2]
            c.px(x, y, col)

    # Cracks & missing weathered corner block on tier 2/3
    c.line(23, 16, 25, 21, ch[2])
    c.rect(43, 15, 46, 18, sw[3])

    # Sweeping Golden Sand Dunes burying lower half of pyramid obliquely (y=26..44)
    draw_sand_drift(
        c,
        [(2, 44), (8, 33), (22, 30), (35, 35), (49, 28), (61, 37), (61, 44)],
        [(4, 43), (10, 34), (22, 31), (35, 36), (49, 30), (59, 38)],
    )
    c.hline(11, 23, 39, cr[5])
    c.hline(41, 53, 37, cr[4])

    c.outline_silhouette(ch[1], 1, 1, 62, 45)
    c.shadow_under(5, 59, 45, 46, ink[0])

    # Glowing Turquoise & Gold Solar Eye engraved on capstone + sunken doorway top AFTER outlining
    c.px(31, 3, cr[6])
    c.hline(29, 32, 7, tl[5])
    c.px(30, 8, yl[5])
    # Top of half-buried dark temple entrance lintel peeking above sand at center (x=28..34, y=26..32)
    c.rect(28, 25, 34, 26, yl[4])
    c.rect(29, 27, 33, 31, ink[0])
    c.px(31, 25, tl[5])
    return c


# ---------------------------------------------------------------------------
# 8. de-w03-rui-rub (3x2 = 48x32, Class B)
# Heap of tumbled ancient carved stone blocks, broken pottery shards, and dry scrub.
# ---------------------------------------------------------------------------
def make_rui_rub() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    sw = R["straw"]
    br = R["brick"]
    ms = R["moss"]
    tl = R["teal"]
    yl = R["yellow"]
    ink = R["ink"]

    # Base desert sand & gravel mound underneath rubble (x=4..43, y=18..27)
    draw_sand_drift(
        c,
        [(4, 27), (12, 19), (26, 18), (39, 20), (44, 26), (44, 27)],
        [(6, 26), (14, 20), (27, 19), (38, 21)],
    )

    # 1) Large Tumbled Carved Sandstone Block #1 (center-left x=11..27, y=6..22)
    # 5px 3/4 sunlit top face
    c.poly([(12, 6), (26, 7), (27, 11), (11, 11)], cr[5])
    c.hline(11, 26, 11, cr[6])
    # Front & right block faces
    c.rect(11, 12, 23, 21, cr[3])
    c.rect(24, 11, 27, 20, cd[3])
    c.line(17, 12, 19, 18, ch[2])

    # 2) Tumbled Cornice Stone Block #2 (right x=25..39, y=12..25)
    c.rect(25, 12, 39, 15, cr[4])
    c.hline(25, 38, 12, cr[5])
    c.rect(25, 16, 39, 24, cd[4])
    c.hline(26, 38, 17, sw[3])

    # 3) Shattered Terracotta Egyptian Amphora & Pottery Shards (front-left x=6..16, y=16..26)
    c.ellipse(10.5, 21.0, 4.5, 3.8, br[4])
    c.ellipse(11.2, 21.2, 2.8, 2.2, ch[1])  # dark hollow interior of broken jar!
    c.hline(7, 11, 18, br[5])
    c.hline(7, 12, 20, tl[4])  # painted turquoise pottery band
    # Scattered terracotta shard triangle at front-center (x=19..24, y=22..26)
    c.poly([(19, 25), (22, 22), (25, 26)], br[4])
    c.px(22, 23, br[5])

    # 4) Dry Sun-Parched Desert Scrub Tuft on right (x=36..44, y=15..25)
    for blade_x, blade_y in ((36, 17), (38, 15), (41, 16), (43, 18)):
        c.line(39, 23, blade_x, blade_y, ms[2])
        c.px(blade_x, blade_y, sw[4])
    c.px(39, 21, ms[3])
    c.px(40, 20, ms[4])

    c.outline_silhouette(ch[1], 2, 4, 46, 28)
    c.shadow_under(5, 44, 28, 29, ink[0])

    # Carved glyph remnants on tumbled stone block #1 AFTER outlining
    c.px(15, 15, tl[4])
    c.px(16, 15, yl[4])
    c.hline(14, 17, 17, tl[3])
    c.px(31, 20, yl[3])
    return c


# ---------------------------------------------------------------------------
# 9. de-w03-rui-pit (3x2 = 48x32, Class B, decal: true)
# Excavated square sandstone trap entrance descending into shadowed ancient tomb steps.
# ---------------------------------------------------------------------------
def make_rui_pit() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    sw = R["straw"]
    tl = R["teal"]
    yl = R["yellow"]
    ink = R["ink"]

    # Ground-flush excavated sandstone trap rim (`decal: true` -> flush stone coping + drifted sand skirt)
    # Outer sand & stone rim skirt (x=3..44, y=3..28)
    c.chamfer_rect(3, 3, 44, 28, 2, cd[4])
    # Flush dressed sandstone coping frame around sunken pit (x=5..42, y=4..27)
    c.rect(5, 4, 42, 27, cr[4])
    for jx in (14, 24, 33):
        c.vline(jx, 4, 7, cd[4])
        c.vline(jx, 24, 27, cd[4])
    for jy in (11, 19):
        c.hline(5, 8, jy, cd[4])
        c.hline(39, 42, jy, cd[4])
    c.frame(8, 7, 39, 24, cd[2])

    # Sunken Rectangular Tomb Stairwell Opening (x=9..38, y=8..23)
    # Deep black-violet shadowed tomb abyss filling bottom-right
    c.rect(9, 8, 38, 23, ink[0])

    # True 3/4 North/Back Inner Vertical Sandstone Wall visible inside pit (x=9..38, y=8..13)
    for y in range(8, 14):
        for x in range(9, 39):
            col = cd[3] if x < 28 else ch[2]
            if y == 13:
                col = ch[1]
            c.px(x, y, col)
    c.hline(9, 38, 10, ch[2])
    # West/Left inner vertical stairwell wall bevel (x=9..11, y=8..23)
    c.rect(9, 8, 10, 23, cd[2])

    # Four Descending Sandstone Steps leading down from left into the dark tomb abyss on right!
    steps = [
        (11, 15, 12, 23, cr[3], cd[3]),  # Top step 1
        (16, 20, 14, 23, cd[4], cd[2]),  # Step 2
        (21, 25, 16, 23, ch[3], ch[1]),  # Step 3
        (26, 29, 18, 23, ch[1], ink[0]), # Step 4 fading into darkness
    ]
    for sx0, sx1, sy0, sy1, tread_col, edge_col in steps:
        c.rect(sx0, sy0, sx1, sy1, tread_col)
        c.vline(sx1, sy0, sy1, edge_col)
        c.hline(sx0, sx1, sy0, edge_col)

    # Trickling golden desert sand drifts overlapping outer corners & spilling onto top step!
    c.poly([(3, 11), (8, 4), (16, 4), (12, 8), (6, 12)], cd[5])
    c.poly([(33, 27), (41, 21), (44, 25), (41, 28)], cd[5])
    c.hline(36, 41, 25, sw[4])
    # Trickle of sand on top step #1
    c.poly([(11, 13), (14, 14), (12, 17)], cd[5])

    # Faded turquoise & gold lintel glyphs on inner north pit wall
    c.px(21, 9, tl[3])
    c.px(24, 9, yl[3])
    c.px(27, 9, tl[3])
    return c


# ---------------------------------------------------------------------------
# 10. de-w03-rui-hnd (2x3 = 32x48, Class A)
# Eroded colossal carved sandstone statue hand reaching upward out of golden sand.
# ---------------------------------------------------------------------------
def make_rui_hnd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    tl = R["teal"]
    ink = R["ink"]

    # Colossal Sandstone Wrist & Palm rising out of desert sand (x=9..23, y=19..38)
    c.chamfer_rect(9, 19, 23, 37, 2, cr[3])
    c.rect(10, 20, 17, 35, cr[4])
    c.vline(22, 20, 35, cd[3])
    # Palm life-line crease & weathered stone crack across palm
    c.line(12, 24, 18, 28, cd[3])
    c.line(18, 21, 21, 26, ch[2])

    # Weathered Golden & Turquoise Pharaoh Wrist Cuff Bracelet half-buried in sand (x=9..23, y=30..35)
    c.rect(9, 30, 23, 34, yl[3])
    c.hline(9, 22, 30, yl[4])
    c.hline(10, 22, 32, tl[3])

    # Sculpted Thumb curling upward on left (x=5..10, y=15..26) with 3/4 lit fingertip top
    c.poly([(9, 26), (5, 21), (6, 15), (9, 15), (10, 22)], cr[4])
    c.rect(6, 15, 8, 17, cr[5])  # 3/4 fingertip top plane
    c.hline(6, 9, 19, cd[3])     # thumb knuckle joint

    # Four Monumental Carved Sandstone Fingers reaching skyward (index, middle, ring, chipped pinky)
    fingers = [
        (10, 13, 6, True),   # Index finger (x=10..13, top y=6)
        (14, 17, 4, True),   # Tall middle finger (x=14..17, top y=4)
        (18, 21, 6, False),  # Ring finger (x=18..21, top y=6)
        (22, 25, 11, False), # Chipped/fractured pinky finger (x=22..25, broken at y=11)
    ]
    for fx0, fx1, fy0, lit in fingers:
        for y in range(fy0, 21):
            for x in range(fx0, fx1 + 1):
                if x == fx0:
                    col = cr[5] if lit else cr[4]
                elif x < fx1:
                    col = cr[4] if lit else cr[3]
                else:
                    col = cd[3] if lit else cd[2]
                c.px(x, y, col)
        # 3/4 rounded/fractured fingertip top plane (3px deep)
        c.rect(fx0, fy0, fx1 - 1, fy0 + 2, cr[6] if lit else sw[4])
        # Knuckle joint lines
        c.hline(fx0, fx1 - 1, fy0 + 5, cd[3])
        c.hline(fx0, fx1 - 1, fy0 + 9, cd[3])
        # Separation shadow groove between adjacent fingers
        if fx0 > 10:
            c.vline(fx0, fy0 + 3, 21, cd[2])

    # Sweeping Golden Sand Dune Mound around emerging wrist (x=3..28, y=33..44)
    draw_sand_drift(
        c,
        [(3, 44), (7, 35), (15, 33), (24, 35), (28, 43), (28, 44)],
        [(4, 43), (8, 36), (15, 34), (22, 36), (26, 43)],
    )
    c.hline(9, 18, 40, cr[5])

    c.outline_silhouette(ch[1], 1, 2, 30, 45)
    c.shadow_under(5, 27, 45, 46, ink[0])

    # Golden & turquoise scarab ring on ring finger + bracelet glint AFTER outlining
    c.rect(19, 16, 20, 17, yl[5])
    c.px(19, 16, tl[5])
    c.px(13, 31, yl[5])
    c.px(15, 32, tl[4])
    return c


# ---------------------------------------------------------------------------
# Batch registry, strict validation, and 4x QA preview sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w03-rui-col", 2, 3, "Class A", make_rui_col),
    ("de-w03-rui-fln", 4, 2, "Class B", make_rui_fln),
    ("de-w03-rui-hd1", 3, 3, "Class A", make_rui_hd1),
    ("de-w03-rui-arc", 4, 4, "Class A", make_rui_arc),
    ("de-w03-rui-wal", 4, 2, "Class B", make_rui_wal),
    ("de-w03-rui-obe", 4, 2, "Class B", make_rui_obe),
    ("de-w03-rui-pyr", 4, 3, "Class A", make_rui_pyr),
    ("de-w03-rui-rub", 3, 2, "Class B", make_rui_rub),
    ("de-w03-rui-pit", 3, 2, "Class B (decal)", make_rui_pit),
    ("de-w03-rui-hnd", 2, 3, "Class A", make_rui_hnd),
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
        "DE03 Sun Pyramid & Ancient Ruins - Batch de03_b04 Half-Buried Sandstone Ruins (4x QA | fable-city.json)",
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

    verify_against_catalog("de03_b04", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
