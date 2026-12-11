#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN02 batch sn02_b07.

Slug: sn02_frost_taiga_fjord_wild / Batch: sn02_b07
Title: 빙하 호수 유빙·얼음 다리·얼어붙은 폭포·고드름 아치 (10)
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
# 1. sn-w02-glc-flo (4x3 = 64x48, Class B, decal=True)
# Faceted pale-cyan and snow-white drifting ice floe floating cleanly on dark water.
# ---------------------------------------------------------------------------
def make_glc_flo() -> Canvas:
    c = Canvas(4, 3)  # 64x48, decal
    gl = R["glass"]
    tl = R["teal"]
    bl = R["blue"]
    wh = R["white"]
    cw = R["coolwhite"]

    top_poly = [
        (12, 7),
        (28, 5),
        (46, 7),
        (58, 14),
        (56, 25),
        (47, 33),
        (30, 35),
        (15, 32),
        (5, 24),
        (6, 13),
    ]
    # Submerged dark-water collar & vertical 6px cyan ice cliff wall (y_shift=+6)
    wall_poly = [(x, y + 6) for (x, y) in top_poly]
    water_poly = [(x, y + 7) for (x, y) in top_poly]
    c.poly(water_poly, gl[1])
    c.poly(wall_poly, gl[3])

    # Faceted vertical cyan-turquoise ice cliff bands along front face
    c.poly([(5, 24), (15, 32), (15, 38), (5, 30)], gl[4])
    c.poly([(15, 32), (30, 35), (30, 41), (15, 38)], tl[3])
    c.poly([(30, 35), (47, 33), (47, 39), (30, 41)], gl[3])
    c.poly([(47, 33), (56, 25), (56, 31), (47, 39)], bl[2])
    # Vertical facet ridges on ice shelf
    for fx, fy0, fy1, col in ((15, 32, 38, gl[6]), (23, 34, 40, gl[5]), (30, 35, 41, gl[2]), (40, 34, 40, gl[4]), (47, 33, 39, gl[1])):
        c.vline(fx, fy0, fy1, col)

    # Broad 3/4 snowy-ice top surface
    c.poly(top_poly, cw[4])
    inner_snow = [
        (14, 9),
        (28, 7),
        (44, 9),
        (54, 15),
        (52, 23),
        (44, 30),
        (30, 32),
        (16, 29),
        (8, 22),
        (9, 14),
    ]
    c.poly(inner_snow, wh[5])
    # Sunlit top-left snow drift pillow
    c.poly([(14, 10), (29, 8), (40, 12), (34, 21), (17, 22), (10, 16)], wh[6])

    # Crisp pale-cyan surface ice fractures & smaller calved mini-chunk at bottom-left
    c.line(26, 13, 34, 24, cw[3])
    c.line(34, 24, 45, 22, gl[5])
    c.line(34, 24, 31, 31, gl[5])
    c.line(18, 21, 26, 26, cw[3])

    # Small companion drifting ice chunk at front-right (x=51..60, y=35..43)
    c.poly([(52, 37), (58, 36), (60, 39), (56, 42), (51, 41)], gl[1])
    c.poly([(52, 36), (58, 35), (60, 38), (56, 41), (51, 40)], gl[4])
    c.poly([(52, 35), (58, 34), (59, 37), (56, 39), (52, 38)], wh[5])
    c.px(54, 36, wh[6])

    # Crisp front top rim highlight & lapping water foam dashes (decal-clean!)
    c.line(6, 24, 15, 32, wh[6])
    c.line(15, 32, 30, 35, gl[6])
    c.line(30, 35, 47, 33, cw[5])
    c.hline(19, 25, 41, gl[5])
    c.hline(34, 39, 41, gl[4])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w02-glc-brg (5x3 = 80x48, Class A)
# Sculpted translucent blue-white natural glacier arch bridging a frozen chasm.
# ---------------------------------------------------------------------------
def make_glc_brg() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    gl = R["glass"]
    tl = R["teal"]
    bl = R["blue"]
    st = R["stone"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Left & right chasm-edge granite/ice abutments (x=3..22 and x=57..76, y=12..43)
    c.poly([(4, 15), (22, 13), (24, 38), (16, 43), (5, 41), (3, 26)], gl[2])
    c.poly([(57, 13), (75, 15), (76, 27), (74, 41), (63, 43), (55, 38)], bl[2])
    # Granite cliff anchor rock peeking at outer bases
    c.poly([(4, 29), (13, 31), (15, 42), (5, 41)], st[2])
    c.poly([(66, 31), (75, 29), (74, 41), (64, 42)], st[1])
    c.hline(6, 12, 33, st[4])

    # Sculpted glacier arch span body across x=14..65
    for x in range(4, 76):
        norm = (x - 39.5) / 36.0
        # Top deck profile (slight natural rise in center)
        y_back = 8 + int(4.0 * (norm * norm))
        y_front_lip = y_back + 10  # 10px wide walkable 3/4 top deck!
        # Arch underside soffit (open chasm gap between x=21..58)
        if 20 <= x <= 59:
            span_n = (x - 39.5) / 20.0
            y_bot = 24 + int(15.0 * (span_n * span_n))
        else:
            y_bot = 42 - int(3.0 * abs(norm))

        # 3/4 Walkable packed-snow & blue-ice top deck (y_back .. y_front_lip)
        for y in range(y_back, y_front_lip + 1):
            if y == y_back:
                col = wh[6] if x < 52 else cw[5]
            elif y <= y_back + 2:
                col = wh[5]
            elif y <= y_front_lip - 2:
                # Packed snowy trail center
                col = wh[6] if (y + x // 5) % 3 == 0 else cw[4]
            elif y == y_front_lip - 1:
                col = gl[6]
            else:
                col = gl[5]
            c.px(x, y, col)

        # Front vertical translucent glacial ice arch face (y_front_lip+1 .. y_bot)
        for y in range(y_front_lip + 1, y_bot + 1):
            depth_t = (y - y_front_lip) / max(1, y_bot - y_front_lip)
            facet = ((x + y // 3) // 6) % 3
            if y >= y_bot - 1 and 21 <= x <= 58:
                col = gl[1]  # dark arch soffit rim
            elif x > 54:
                col = bl[2] if depth_t > 0.5 else gl[3]
            elif facet == 0:
                col = gl[4] if depth_t < 0.55 else tl[3]
            elif facet == 1:
                col = tl[4] if depth_t < 0.4 else gl[3]
            else:
                col = gl[5] if depth_t < 0.3 else gl[2]
            c.px(x, y, col)

    # Recessed dark vault thickness under arch soffit (3/4 inner arch wall!)
    for x in range(22, 58):
        span_n = (x - 39.5) / 19.0
        y_soffit = 24 + int(14.0 * (span_n * span_n))
        c.vline(x, y_soffit + 1, min(41, y_soffit + 3), gl[1] if x < 42 else bl[0])

    # Crisp diagonal ice crystal cleavage lines on arch spandrels
    c.line(16, 20, 12, 36, gl[5])
    c.line(25, 19, 22, 29, gl[6])
    c.line(54, 19, 58, 30, gl[4])
    c.line(63, 20, 67, 36, bl[3])

    c.outline_silhouette(gl[0], 1, 5, 78, 45)
    c.shadow_ellipse(13, 44, 10.5, 2.0, ik[0])
    c.shadow_ellipse(66, 44, 10.5, 2.0, ik[0])

    # Hanging translucent icicles beneath arch crown AFTER outline
    for ix, ilen in ((27, 4), (32, 5), (37, 3), (41, 6), (46, 4), (51, 5)):
        span_n = (ix - 39.5) / 19.0
        y0 = 25 + int(14.0 * (span_n * span_n))
        c.vline(ix, y0, y0 + ilen, gl[5])
        c.px(ix, y0, wh[6])
        c.px(ix, y0 + ilen, gl[6])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w02-glc-fll (4x5 = 64x80, Class A)
# Towering frozen waterfall cascade locked into layered shimmering cyan icicle curtains.
# ---------------------------------------------------------------------------
def make_glc_fll() -> Canvas:
    c = Canvas(4, 5)  # 64x80
    st = R["stone"]
    gl = R["glass"]
    tl = R["teal"]
    bl = R["blue"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Flanking dark fjord granite cliff shoulders (x=5..60, y=5..72)
    c.poly([(8, 9), (55, 9), (59, 34), (57, 67), (7, 67), (5, 34)], st[1])
    # Left lit granite outcrops
    c.poly([(6, 12), (16, 10), (15, 65), (6, 63)], st[2])
    c.poly([(7, 14), (13, 13), (12, 38), (7, 36)], st[3])
    c.poly([(7, 42), (14, 43), (13, 62), (7, 60)], st[3])
    # Right shadowed granite outcrops
    c.poly([(48, 10), (57, 13), (58, 63), (49, 65)], st[1])
    c.poly([(50, 15), (56, 17), (56, 45), (51, 44)], st[2])

    # Snow pillows perched on upper cliff shoulders & mid ledges
    c.ellipse(11, 10, 5.5, 3.0, cw[4])
    c.ellipse(10, 9, 4.5, 2.2, wh[6])
    c.ellipse(52, 11, 5.5, 3.0, cw[3])
    c.ellipse(51, 10, 4.2, 2.0, wh[5])
    c.ellipse(9, 39, 4.0, 2.0, wh[5])
    c.ellipse(54, 41, 4.0, 2.0, cw[4])

    # Upper 3/4 frozen river headwater shelf & brink (x=15..48, y=5..16)
    c.poly([(17, 6), (46, 6), (49, 15), (14, 15)], gl[3])
    c.poly([(19, 7), (44, 7), (47, 14), (16, 14)], tl[4])
    # Frozen stream flow streaks curving toward waterfall brink
    for sx in (21, 27, 33, 39):
        c.line(sx, 7, sx - 1, 14, gl[6])
    c.hline(16, 47, 14, wh[5])
    c.hline(18, 45, 15, wh[6])

    # Tier 1 & Tier 2 vertical organ-pipe frozen cascade curtains (x=14..49, y=15..66)
    cols_spec = [
        (14, 4, 38, gl[4], gl[5]),
        (18, 5, 42, tl[3], tl[5]),
        (23, 5, 45, gl[5], wh[5]),
        (28, 6, 46, tl[4], gl[6]),
        (34, 5, 44, gl[4], tl[4]),
        (39, 5, 41, gl[3], gl[5]),
        (44, 5, 37, bl[3], gl[4]),
    ]
    # Upper curtain (y=15..43)
    for cx0, cw_px, y_end, body_c, hi_c in cols_spec:
        c.rect(cx0, 15, cx0 + cw_px - 1, y_end - 3, body_c)
        c.vline(cx0 + 1, 15, y_end - 4, hi_c)
        c.vline(cx0 + cw_px - 1, 16, y_end - 4, gl[2])
        # Tapered icicle spear tip overhanging mid-ledge
        mid_x = cx0 + cw_px // 2
        c.poly([(cx0, y_end - 3), (cx0 + cw_px - 1, y_end - 3), (mid_x, y_end + 2)], hi_c)

    # Mid-cliff ice shelf bulge (3/4 intermediate frozen splash terrace y=38..45)
    c.ellipse(31.5, 42.0, 17.5, 3.5, cw[4])
    c.ellipse(31.0, 41.2, 15.5, 2.4, wh[5])
    c.hline(20, 41, 40, wh[6])

    # Lower curtain plunging into frozen basin (y=43..68)
    for idx, cx0 in enumerate(range(13, 49, 4)):
        y_end = 67 + (idx % 3) * 2
        tone = tl[4] if idx % 2 == 0 else gl[4]
        hi = wh[5] if idx in (3, 4, 5) else gl[6]
        if cx0 > 40:
            tone = bl[3]
            hi = gl[4]
        c.rect(cx0, 43, cx0 + 3, y_end - 3, tone)
        c.vline(cx0 + 1, 43, y_end - 3, hi)
        c.vline(cx0 + 3, 44, y_end - 3, gl[2])
        c.vline(cx0 + 1, y_end - 2, y_end, hi)

    # Frozen plunge-pool ice apron & shattered ice boulders at foot (y=64..75)
    c.ellipse(31.5, 70.0, 23.5, 5.5, gl[2])
    c.ellipse(31.5, 69.5, 21.0, 4.5, tl[3])
    c.ellipse(31.5, 68.5, 16.5, 3.2, gl[5])
    c.ellipse(31.0, 68.0, 11.5, 2.2, wh[5])
    # Calved ice chunks flanking plunge apron
    for bx, by in ((11, 69), (19, 72), (44, 72), (51, 68)):
        c.chamfer_rect(bx - 3, by - 2, bx + 3, by + 2, 1, gl[4])
        c.hline(bx - 2, bx + 2, by - 2, wh[6])

    c.outline_silhouette(st[0], 2, 3, 61, 77)
    c.shadow_ellipse(32, 75, 25.0, 3.0, ik[0])

    # Post-outline sparkling crystal glints along frozen cascade
    for gx, gy in ((24, 21), (30, 27), (29, 17), (35, 33), (26, 51), (32, 57), (30, 68)):
        c.px(gx, gy, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w02-glc-arc (4x4 = 64x64, Class A)
# Natural frosty ice-and-granite archway hung with sharp translucent icicle teeth.
# ---------------------------------------------------------------------------
def make_glc_arc() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    st = R["stone"]
    gl = R["glass"]
    tl = R["teal"]
    bl = R["blue"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Recessed cavern floor threshold & deep shadowed interior throat (x=18..45, y=20..57)
    c.rect(18, 20, 45, 56, ik[0])
    c.ellipse(31.5, 55.0, 15.0, 3.5, st[1])
    c.hline(21, 41, 55, gl[2])
    c.hline(24, 38, 56, gl[4])
    # Receding inner cave ribs
    c.poly([(19, 24), (24, 26), (23, 54), (19, 55)], ik[1])
    c.poly([(40, 26), (44, 24), (44, 55), (41, 54)], gl[0])

    # Massive left granite-and-glacier pillar (x=4..21, y=14..58)
    c.poly([(5, 16), (21, 16), (21, 56), (16, 59), (6, 58), (4, 36)], st[2])
    c.poly([(6, 17), (15, 17), (14, 57), (6, 56)], st[3])
    c.poly([(7, 18), (12, 18), (11, 42), (7, 40)], st[4])
    # Translucent cyan ice glaze coating inner & upper left pillar
    c.poly([(13, 17), (21, 17), (20, 48), (15, 43)], gl[4])
    c.vline(15, 18, 42, gl[6])

    # Massive right granite-and-glacier pillar (x=42..59, y=14..58)
    c.poly([(42, 16), (58, 16), (59, 36), (57, 58), (47, 59), (42, 56)], st[1])
    c.poly([(44, 17), (53, 17), (54, 55), (45, 56)], st[2])
    # Glacial blue ice face on right pillar
    c.poly([(42, 17), (50, 17), (48, 47), (42, 43)], bl[3])
    c.vline(44, 18, 42, gl[4])

    # Arch lintel bridge face above cave opening (x=16..47, y=14..28)
    for x in range(16, 48):
        norm = (x - 31.5) / 15.5
        y_arch = 23 + int(7.0 * (norm * norm))
        for y in range(15, y_arch + 1):
            col = gl[4] if x < 34 else bl[3]
            if y >= y_arch - 1:
                col = gl[2]
            elif (x + y) % 7 == 0:
                col = tl[4]
            c.px(x, y, col)

    # Broad Class A 3/4 snow-blanketed crown plateau (x=6..57, y=5..17, 12px deep top plane!)
    c.poly([(11, 5), (52, 5), (57, 13), (53, 18), (10, 18), (6, 13)], cw[3])
    c.poly([(12, 5), (51, 5), (55, 12), (51, 16), (12, 16), (8, 12)], wh[5])
    c.poly([(13, 6), (45, 6), (47, 12), (14, 13), (10, 10)], wh[6])
    # Snow puffs at pillar feet
    c.ellipse(11, 57, 6.0, 2.2, cw[4])
    c.hline(7, 15, 56, wh[5])
    c.ellipse(52, 57, 5.8, 2.2, cw[3])
    c.hline(49, 56, 56, wh[4])

    c.outline_silhouette(st[0], 2, 3, 61, 61)
    c.shadow_ellipse(12, 60, 9.0, 2.0, ik[0])
    c.shadow_ellipse(52, 60, 9.0, 2.0, ik[0])

    # Sharp translucent icicle teeth lining the arch mouth & snow cornice AFTER outline
    arch_teeth = [(21, 27, 6), (24, 25, 8), (27, 24, 5), (30, 23, 9), (33, 23, 6), (36, 24, 8), (39, 25, 5), (42, 27, 6)]
    for tx, ty0, tlen in arch_teeth:
        c.vline(tx, ty0, ty0 + tlen, gl[5])
        if tlen >= 6:
            c.vline(tx + 1, ty0, ty0 + tlen // 2, gl[3])
        c.px(tx, ty0, wh[6])
        c.px(tx, ty0 + tlen, gl[6])

    # Upper cornice icicles on outer pillars
    for cx_ic, cy0, clen in ((10, 17, 5), (15, 18, 4), (49, 18, 5), (54, 17, 4)):
        c.vline(cx_ic, cy0, cy0 + clen, gl[5])
        c.px(cx_ic, cy0, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w02-glc-brg2 (3x4 = 48x64, Class A)
# Jagged crystalline blue-white mini iceberg spire rising sharply with deep shadows.
# ---------------------------------------------------------------------------
def make_glc_brg2() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    gl = R["glass"]
    tl = R["teal"]
    bl = R["blue"]
    nv = R["navy"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Snow-rimmed glacial pedestal shelf at base (x=5..42, y=46..59)
    c.poly([(9, 47), (38, 47), (43, 53), (38, 59), (10, 59), (5, 53)], gl[2])
    c.poly([(10, 46), (37, 46), (41, 51), (36, 55), (11, 55), (7, 51)], cw[4])

    # Back-right secondary spire peak (apex at (34, 14))
    c.poly([(24, 48), (34, 14), (34, 52)], tl[4])
    c.poly([(34, 14), (42, 49), (34, 52)], bl[2])
    c.line(34, 14, 34, 51, gl[6])

    # Tall central crystal pinnacle (apex at (22, 4), ridge down to (23, 55))
    # Sunlit left crystal facet
    c.poly([(11, 50), (16, 22), (22, 4), (23, 54)], gl[5])
    c.poly([(14, 38), (17, 21), (22, 4), (22, 39)], cw[5])
    # Translucent center-right turquoise facet
    c.poly([(22, 4), (29, 24), (30, 53), (23, 54)], tl[3])
    # Deep sapphire shadow outer-right facet
    c.poly([(29, 24), (35, 50), (30, 53)], bl[1])

    # Front-left secondary jagged crystal spur (apex at (12, 21))
    c.poly([(6, 52), (12, 21), (16, 54)], wh[5])
    c.poly([(12, 21), (20, 52), (16, 54)], gl[4])
    c.line(12, 21, 16, 53, wh[6])

    # Front-right low crystal prism tooth (apex at (35, 33))
    c.poly([(28, 55), (35, 33), (35, 57)], gl[4])
    c.poly([(35, 33), (41, 53), (35, 57)], nv[2])

    # Crisp central vertical ridge highlight & internal refraction bands
    c.line(22, 4, 23, 53, wh[6])
    c.line(17, 24, 22, 31, wh[6])
    c.line(23, 28, 29, 35, gl[5])
    c.line(23, 40, 30, 45, gl[4])

    # Fresh snow drifts nestled around spire foot
    c.ellipse(14, 55, 6.5, 2.5, wh[5])
    c.hline(9, 18, 54, wh[6])
    c.ellipse(29, 56, 6.0, 2.2, cw[4])

    c.outline_silhouette(gl[0], 3, 2, 45, 61)
    c.shadow_ellipse(25, 60, 18.5, 2.5, ik[0])

    # Pure white apex & facet sparkles AFTER outline
    for sx, sy in ((22, 4), (22, 5), (34, 14), (12, 21), (19, 15)):
        c.px(sx, sy, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w02-glc-crv (4x2 = 64x32, Class B, decal=True)
# Deep jagged navy-cyan glacier crevasse split across white snowfield.
# ---------------------------------------------------------------------------
def make_glc_crv() -> Canvas:
    c = Canvas(4, 2)  # 64x32, decal
    gl = R["glass"]
    tl = R["teal"]
    bl = R["blue"]
    nv = R["navy"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Jagged lightning spine across x=4..59
    north_rim: list[tuple[int, int]] = []
    south_rim: list[tuple[int, int]] = []
    for x in range(4, 60):
        t = (x - 4) / 55.0
        taper = math.sin(math.pi * t)
        jag = int(2.2 * math.sin(x * 0.42) + 1.4 * math.cos(x * 0.95))
        cy = 15 + jag
        half_open = max(1, int(6.5 * taper))
        north_rim.append((x, cy - half_open))
        south_rim.append((x, cy + half_open))

    # Snow-crust bevel aura around the crevasse lips (blends cleanly onto snow tiles)
    for (x, yn), (_, ys) in zip(north_rim, south_rim):
        c.vline(x, max(2, yn - 2), yn, cw[4])
        c.px(x, max(2, yn - 2), wh[5])
        c.vline(x, ys, min(29, ys + 2), wh[5])
        c.px(x, ys, wh[6])  # Crisp sunlit south top lip facing top-left light!

        # Inside chasm: 3/4 visible north vertical ice cliff wall plunging into dark abyss
        wall_h = max(1, ys - yn)
        for dy in range(0, wall_h):
            y = yn + dy
            if dy == 0:
                col = cw[3]
            elif dy <= 2:
                col = gl[5] if (x // 4) % 2 == 0 else tl[4]
            elif dy <= 4:
                col = gl[3]
            elif dy <= 6:
                col = bl[1]
            else:
                col = ik[0] if (x + y) % 2 == 0 else nv[0]
            c.px(x, y, col)

    # Branching hairline secondary frost fractures radiating from main chasm
    branches = [
        ((16, 11), (12, 5)),
        ((29, 9), (33, 4)),
        ((43, 11), (48, 6)),
        ((23, 21), (19, 27)),
        ((38, 22), (43, 28)),
    ]
    for (x0, y0), (x1, y1) in branches:
        c.line(x0, y0, x1, y1, gl[3])
        c.line(x0 + 1, y0, x1 + 1, y1, wh[6])

    # Tiny natural snow/ice sliver bridge spanning center of crevasse (x=31..34)
    c.poly([(30, 10), (33, 10), (35, 21), (32, 21)], gl[4])
    c.line(31, 10, 33, 21, wh[5])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w02-glc-wal (4x3 = 64x48, Class A)
# Faceted vertical wall of dense turquoise-blue glacial ice topped with packed snow.
# ---------------------------------------------------------------------------
def make_glc_wal() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    gl = R["glass"]
    tl = R["teal"]
    bl = R["blue"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Sheer faceted vertical glacial blue-ice wall (x=4..59, y=14..42)
    facets = [
        (4, 12, gl[4], gl[5]),
        (12, 21, tl[3], tl[4]),
        (21, 31, gl[5], wh[5]),
        (31, 40, tl[3], gl[4]),
        (40, 49, gl[3], gl[4]),
        (49, 59, bl[2], gl[3]),
    ]
    for fx0, fx1, body_c, hi_c in facets:
        y_bot = 42 if (fx0 // 9) % 2 == 0 else 41
        c.rect(fx0, 15, fx1, y_bot, body_c)
        c.vline(fx0, 15, y_bot, hi_c)
        c.vline(fx1, 16, y_bot, gl[2])
        # Lower compressed deep-ice gradient
        c.rect(fx0 + 1, y_bot - 6, fx1 - 1, y_bot, gl[2] if fx0 < 40 else bl[1])

    # Internal diagonal glacial pressure seams
    c.line(8, 22, 19, 36, gl[6])
    c.line(23, 19, 36, 35, gl[6])
    c.line(38, 24, 48, 38, gl[4])

    # Class A 11px deep 3/4 packed-snow cornice plateau (x=3..60, y=5..16)
    c.poly([(7, 5), (56, 5), (60, 12), (58, 16), (5, 16), (3, 12)], cw[4])
    c.poly([(8, 5), (55, 5), (58, 11), (56, 14), (7, 14), (5, 11)], wh[5])
    # Wind-sculpted sunlit snow pillows across top plateau
    c.ellipse(19, 9.5, 11.0, 3.2, wh[6])
    c.ellipse(42, 10.0, 10.5, 3.0, wh[6])
    # Overhanging scalloped snow cornice lip along y=15..17
    for sx in range(5, 59):
        sag = int(1.5 * math.sin(sx * 0.35))
        c.px(sx, 15 + max(0, sag), cw[3])
        c.px(sx, 14 + max(0, sag), wh[5])

    # Crushed snow & ice talus drifts heaped at wall base (y=39..44)
    for tx, rx in ((12, 6.5), (28, 7.5), (46, 6.5)):
        c.ellipse(tx, 42.0, rx, 2.3, cw[4])
        c.ellipse(tx - 0.8, 41.4, rx * 0.75, 1.5, wh[5])

    c.outline_silhouette(gl[0], 1, 3, 62, 46)
    c.shadow_ellipse(32, 45, 28.0, 2.2, ik[0])

    # Icicle fringe hanging from snow cornice AFTER outline
    for ix, ilen in ((10, 4), (17, 6), (25, 4), (33, 7), (42, 5), (52, 4)):
        c.vline(ix, 16, 16 + ilen, gl[5])
        c.px(ix, 16, wh[6])
        c.px(ix, 16 + ilen, gl[6])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w02-glc-stp (3x2 = 48x32, Class B, decal=True)
# Row of four small flat snowy ice floes forming a treacherous water crossing.
# ---------------------------------------------------------------------------
def make_glc_stp() -> Canvas:
    c = Canvas(3, 2)  # 48x32, decal
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]
    cw = R["coolwhite"]

    floes = [
        (7.5, 16.5, 5.2, 4.0),
        (18.5, 12.5, 4.8, 3.8),
        (29.5, 17.5, 5.2, 4.2),
        (40.5, 13.5, 4.8, 3.8),
    ]
    for idx, (cx, cy, rx, ry) in enumerate(floes):
        # Dark-water ripple collar around submerged base
        c.ellipse(cx, cy + 4.0, rx + 0.8, ry, gl[1])
        # 3px vertical cyan ice slab thickness
        for dy in (3, 2, 1):
            c.ellipse(cx, cy + dy, rx, ry * 0.92, gl[3] if idx % 2 == 0 else tl[3])
        # Faceted highlight on front-left ice rim
        c.hline(int(cx - rx + 2), int(cx), int(cy + ry * 0.85) + 1, gl[5])
        # Flat snowy 3/4 top stepping pad
        c.ellipse(cx, cy, rx, ry * 0.88, cw[4])
        c.ellipse(cx, cy - 0.4, rx * 0.84, ry * 0.72, wh[5])
        c.ellipse(cx - 0.8, cy - 0.8, rx * 0.55, ry * 0.48, wh[6])
        # Tiny ice crack mark on top
        c.line(int(cx - 1), int(cy), int(cx + 2), int(cy + 1), cw[3])

    return c


# ---------------------------------------------------------------------------
# 9. sn-w02-glc-spg (3x2 = 48x32, Class B)
# Crystalline glacial meltwater pool rimmed by jagged cyan ice shelves.
# ---------------------------------------------------------------------------
def make_glc_spg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["stone"]
    gl = R["glass"]
    tl = R["teal"]
    bl = R["blue"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Outer raised frosted-granite & blue-ice basin body (x=4..43, y=5..27)
    c.ellipse(23.5, 17.5, 19.5, 9.8, st[2])
    c.ellipse(23.5, 15.5, 19.5, 9.5, gl[3])
    c.ellipse(23.5, 14.5, 18.5, 8.5, cw[4])
    c.ellipse(23.0, 13.8, 17.0, 7.6, wh[5])

    # Front 3/4 faceted ice-and-stone basin elevation (y=21..27)
    for x in range(7, 41):
        norm = (x - 23.5) / 17.5
        yb = 26 - int(3.0 * (norm * norm))
        c.vline(x, yb - 3, yb, gl[3] if x < 28 else bl[2])
        if x % 5 == 0:
            c.vline(x, yb - 3, yb, gl[5])

    # Crystalline meltwater basin cavity (cx=23.5, cy=15.5, rx=13.5, ry=5.5)
    c.ellipse(23.5, 15.5, 13.8, 5.6, gl[1])
    # North inner ice shelf drop visible inside pool (3/4 basin depth!)
    c.ellipse(23.5, 16.5, 13.0, 4.8, gl[2])
    c.hline(13, 34, 11, gl[4])
    c.hline(15, 32, 12, tl[3])
    # Glowing emerald-cyan upwelling glacial spring core
    c.ellipse(23.5, 16.8, 10.2, 3.6, tl[3])
    c.ellipse(23.5, 16.8, 6.8, 2.4, tl[4])
    c.ellipse(23.5, 16.8, 3.6, 1.3, gl[6])

    # Jagged overhanging cyan ice shelf teeth jutting over water rim
    for jx, jy in ((11, 15), (17, 11), (29, 11), (36, 15), (16, 20), (31, 20)):
        c.poly([(jx - 2, jy - 1), (jx + 2, jy - 1), (jx, jy + 1)], wh[5])
        c.px(jx, jy + 1, gl[5])

    # Snow pillows on north-left rim
    c.ellipse(13, 9.5, 5.5, 2.2, wh[6])
    c.ellipse(33, 9.8, 5.0, 2.0, wh[5])

    c.outline_silhouette(st[0], 2, 3, 45, 29)
    c.shadow_ellipse(24, 28, 19.0, 2.2, ik[0])

    # Bubbling spring center & concentric ripple glints AFTER outline
    c.px(23, 16, wh[6])
    c.px(24, 17, wh[6])
    c.hline(19, 21, 15, gl[6])
    c.hline(26, 28, 18, gl[6])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w02-glc-pdl (3x2 = 48x32, Class B, decal=True)
# Smooth reflective sheet of clear blue frozen ice dusted at edges with frost.
# ---------------------------------------------------------------------------
def make_glc_pdl() -> Canvas:
    c = Canvas(3, 2)  # 48x32, decal
    gl = R["glass"]
    bl = R["blue"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Organic lobed frost-rimmed border (blends seamlessly onto snow/stone ground)
    c.ellipse(22.0, 16.0, 17.5, 8.8, cw[4])
    c.ellipse(31.0, 14.5, 11.5, 7.2, cw[4])
    c.ellipse(15.0, 17.5, 11.0, 6.8, wh[5])

    # Inner frosted rime collar
    c.ellipse(22.0, 16.0, 15.8, 7.5, wh[5])
    c.ellipse(30.5, 14.5, 9.8, 5.8, wh[5])
    c.ellipse(15.5, 17.2, 9.5, 5.4, cw[5])

    # Mirror-smooth clear blue frozen ice sheet
    c.ellipse(22.0, 16.2, 14.2, 6.4, gl[4])
    c.ellipse(30.0, 14.8, 8.4, 4.8, gl[4])
    c.ellipse(16.0, 17.2, 8.0, 4.4, bl[4])
    # Subtle north recessed 1px shadow lip under frost rim for 3/4 planar clarity
    for x in range(9, 39):
        for y in range(9, 16):
            if c.buf[y, x, 3] == 255 and tuple(c.buf[y, x]) in (gl[4], bl[4]):
                if tuple(c.buf[y - 1, x]) in (wh[5], cw[4], cw[5]):
                    c.px(x, y, gl[3])

    # Crisp diagonal mirror-sheen reflection bands across ice sheet
    for y in range(10, 23):
        for x in range(8, 40):
            if tuple(c.buf[y, x]) in (gl[4], bl[4]):
                band = x + y * 2
                if 43 <= band <= 46:
                    c.px(x, y, gl[6])
                elif band == 47:
                    c.px(x, y, wh[6])
                elif 54 <= band <= 55:
                    c.px(x, y, cw[5])

    # Delicate frost crystal stars at puddle edge
    for fx, fy in ((12, 14), (34, 12), (27, 21)):
        c.px(fx, fy, wh[6])
        c.px(fx - 1, fy, cw[5])
        c.px(fx + 1, fy, cw[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w02-glc-flo", 4, 3, "Class B (decal)", make_glc_flo),
    ("sn-w02-glc-brg", 5, 3, "Class A", make_glc_brg),
    ("sn-w02-glc-fll", 4, 5, "Class A", make_glc_fll),
    ("sn-w02-glc-arc", 4, 4, "Class A", make_glc_arc),
    ("sn-w02-glc-brg2", 3, 4, "Class A", make_glc_brg2),
    ("sn-w02-glc-crv", 4, 2, "Class B (decal)", make_glc_crv),
    ("sn-w02-glc-wal", 4, 3, "Class A", make_glc_wal),
    ("sn-w02-glc-stp", 3, 2, "Class B (decal)", make_glc_stp),
    ("sn-w02-glc-spg", 3, 2, "Class B", make_glc_spg),
    ("sn-w02-glc-pdl", 3, 2, "Class B (decal)", make_glc_pdl),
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
        "SN02 Frost Taiga & Fjord Wild - Batch sn02_b07 Glacier Floes, Arches & Frozen Waterfall (4x QA | snow-north.json)",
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

    verify_against_catalog("sn02_b07", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
