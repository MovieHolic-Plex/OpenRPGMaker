#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN02 batch sn02_b03.

Slug: sn02_frost_taiga_fjord_wild / Batch: sn02_b03
Title: 눈 쌓인 화강암 바위·고드름 절벽·서리 그루터기 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down with chiseled faceted frost granite,
glistening cyan icicles, frozen cedar heartwood rings, Nordic trail cairn, and reindeer moss.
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
BATCH_KEY = "sn02_b03"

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
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to snow-north.json RGBA tuples."""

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

    def get_a(self, x: int, y: int) -> int:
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

    def polygon(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def outline_silhouette(self, outline_dark: RGBA, outline_top_left: RGBA | None = None) -> None:
        """Crisp 4-neighbor outer silhouette outline applied BEFORE highlights/icicles."""
        orig = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if orig[y, x] == 0:
                    continue
                edge = (
                    x == 0
                    or x == self.w - 1
                    or y == 0
                    or y == self.h - 1
                    or orig[y - 1, x] == 0
                    or orig[y + 1, x] == 0
                    or orig[y, x - 1] == 0
                    or orig[y, x + 1] == 0
                )
                if edge:
                    top_left = (y == 0 or orig[y - 1, x] == 0) and (x < self.w * 0.65)
                    if outline_top_left is not None and top_left:
                        self.px(x, y, outline_top_left)
                    else:
                        self.px(x, y, outline_dark)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Nordic Granite, Snow Drift & Icicle Helpers
# ---------------------------------------------------------------------------
def draw_snow_ground_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
    ink = R["ink"]
    wht = R["white"]
    cw = R["coolwhite"]
    x_min = max(0, int(cx - rx - 3))
    x_max = min(c.w - 1, int(cx + rx + 3))
    y_min = max(0, int(cy - ry - 2))
    y_max = min(c.h - 1, int(cy + ry + 2))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if c.get_a(x, y) != 0:
                continue
            ang = math.atan2((y - cy) / max(0.5, ry), (x - cx) / max(0.5, rx))
            jag = 0.08 * math.sin(ang * 11.0 + seed) + 0.05 * math.cos(ang * 17.0 + seed * 2)
            dist = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if dist <= 0.74 + jag:
                c.px(x, y, ink[1])
            elif dist <= 0.96 + jag:
                c.px(x, y, cw[0] if (x + y) % 2 == 0 else wht[0])


def draw_snow_pillow(
    c: Canvas,
    x0: int,
    x1: int,
    y_top_fn: Callable[[int], int],
    y_bot_fn: Callable[[int], int],
    cast_shadow_below: bool = True,
) -> None:
    """Sculpted 3/4 sunlit snow pillow cap with slate-blue overhang lip & crisp highlights."""
    wht = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]
    for x in range(x0, x1 + 1):
        yt = y_top_fn(x)
        yb = y_bot_fn(x)
        if yb < yt:
            continue
        u = (x - x0) / max(1, x1 - x0)
        for y in range(yt, yb + 1):
            if y == yt:
                c.px(x, y, cw[1] if u < 0.72 else ink[2])
            elif x == x0:
                c.px(x, y, wht[1])
            elif x == x1:
                c.px(x, y, ink[2])
            elif y == yb:
                c.px(x, y, cw[1] if u > 0.55 else cw[2])
            elif y == yb - 1 and yb - yt >= 3:
                c.px(x, y, cw[3] if u < 0.65 else cw[2])
            elif y <= yt + 2 and u < 0.78:
                c.px(x, y, wht[6])
            else:
                c.px(x, y, wht[5] if u < 0.70 else cw[3])
        if cast_shadow_below and c.get_a(x, yb + 1) != 0:
            c.px(x, yb + 1, ink[0])


def texture_granite_region(c: Canvas, x0: int, y0: int, x1: int, y1: int, seed: int = 1) -> None:
    """Subtle mineral speckle texture across already-filled granite facets."""
    stn = R["stone"]
    stn_map = {stn[i][:3]: i for i in range(len(stn))}
    for y in range(max(1, y0), min(c.h - 1, y1 + 1)):
        for x in range(max(1, x0), min(c.w - 1, x1 + 1)):
            if c.get_a(x, y) == 0:
                continue
            rgb = tuple(int(v) for v in c.buf[y, x, :3])
            if rgb in stn_map:
                idx = stn_map[rgb]
                h = (x * 31 + y * 17 + seed * 13) % 23
                if h == 0 and idx + 1 < len(stn):
                    c.px(x, y, stn[idx + 1])
                elif h == 1 and idx - 1 >= 1:
                    c.px(x, y, stn[idx - 1])


def draw_icicle(c: Canvas, x: int, y_top: int, length: int, thick: bool = False) -> None:
    """Translucent cyan icicle drawn AFTER rock outlines."""
    gl = R["glass"]
    wht = R["white"]
    for i in range(length):
        t = i / max(1, length - 1)
        if i == 0:
            col = wht[6]
        elif t < 0.35:
            col = gl[6]
        elif t < 0.72:
            col = gl[5]
        else:
            col = gl[4]
        c.px(x, y_top + i, col)
        if thick and i < max(2, (length * 2) // 3):
            c.px(x + 1, y_top + i, gl[2] if i > 1 else gl[4])


def draw_small_snow_mound(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
    wht = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]
    mask: set[tuple[int, int]] = set()
    for y in range(max(0, int(cy - ry - 2)), min(c.h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 2)), min(c.w, int(cx + rx + 3))):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            bump = 0.12 * math.sin(x * 0.7 + seed)
            if math.hypot(dx, dy) <= 1.0 + bump:
                mask.add((x, y))
    for x, y in mask:
        edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        if edge:
            c.px(x, y, ink[1] if dy > 0.2 else (cw[0] if dx > 0.3 else wht[1]))
        elif -dx * 0.4 - dy * 0.7 > 0.22:
            c.px(x, y, wht[6])
        elif -dx * 0.4 - dy * 0.7 > -0.10:
            c.px(x, y, wht[5])
        else:
            c.px(x, y, cw[2])


# ---------------------------------------------------------------------------
# 10 Generators for sn02_b03
# ---------------------------------------------------------------------------
def make_rck_gnt() -> Canvas:
    """1. sn-w02-rck-gnt (4x3 = 64x48): Massive faceted grey-blue granite boulder with snow drift & icicles."""
    c = Canvas(4, 3)
    stn = R["stone"]
    til = R["tile"]
    ink = R["ink"]

    draw_snow_ground_shadow(c, 33.0, 41.5, 26.5, 4.8, seed=11)

    # Chiseled multi-planar granite boulder facets (true 3/4 top terrace + angled front/side cliff planes)
    # 1) Full outer boulder silhouette base fill
    c.polygon([(7, 34), (11, 18), (21, 9), (41, 8), (53, 15), (57, 29), (53, 39), (35, 42), (14, 40)], stn[2])
    # 2) Bright sunlit top-left granite plane
    c.polygon([(11, 18), (21, 9), (36, 9), (31, 21), (17, 25)], stn[4])
    # 3) Mid-left steep chiseled facet
    c.polygon([(7, 34), (11, 18), (18, 24), (22, 39), (14, 40)], stn[3])
    # 4) Center main granite face
    c.polygon([(18, 24), (31, 21), (42, 23), (38, 41), (22, 39)], stn[2])
    # 5) Deep fjord-blue shadow right cliff facet
    c.polygon([(41, 8), (53, 15), (57, 29), (53, 39), (38, 41), (42, 23), (35, 13)], til[1])
    c.polygon([(46, 22), (57, 29), (53, 39), (41, 40)], stn[1])

    texture_granite_region(c, 6, 8, 58, 42, seed=14)
    c.outline_silhouette(ink[0], stn[2])

    # Crisp angular facet ridge highlights & dark vertical fissure cracks (drawn AFTER outline)
    c.line(18, 24, 31, 21, stn[5])
    c.line(31, 21, 41, 23, stn[4])
    c.line(18, 25, 22, 38, stn[4])
    c.line(28, 23, 26, 36, ink[0])
    c.line(29, 24, 27, 35, stn[4])
    c.line(42, 23, 39, 39, ink[0])

    # Thick sculpted sunlit snow drift crowning the upper 3/4 boulder terrace
    def y_top(x: int) -> int:
        u = (x - 31.0) / 21.0
        return int(round(6.2 + 4.8 * (u * u) - 0.8 * math.sin(x * 0.25)))

    def y_bot(x: int) -> int:
        u = (x - 31.0) / 21.0
        drip = 1.6 * math.sin(x * 0.42) + 0.9 * math.cos(x * 0.88)
        return int(round(17.5 + 2.2 * (u * u) + drip))

    draw_snow_pillow(c, 12, 50, y_top, y_bot, cast_shadow_below=True)

    # Snow drifts tucked around boulder base + glistening cyan icicle fringe under snow overhang
    draw_small_snow_mound(c, 15.0, 40.5, 8.5, 2.5, seed=15)
    draw_small_snow_mound(c, 46.0, 40.5, 8.0, 2.4, seed=16)
    for ix, iy, il, thk in ((16, 19, 5, False), (23, 20, 6, True), (32, 19, 4, False), (40, 20, 7, True), (46, 19, 5, False)):
        draw_icicle(c, ix, iy, il, thick=thk)
    return c


def make_rck_clt() -> Canvas:
    """2. sn-w02-rck-clt (3x2 = 48x32): Cluster of three jagged frosted granite rocks."""
    c = Canvas(3, 2)
    stn = R["stone"]
    til = R["tile"]
    ink = R["ink"]

    draw_snow_ground_shadow(c, 24.5, 26.5, 20.0, 3.8, seed=21)

    # Rock 1: Taller angular back-left boulder (x=5..26, y=5..25)
    c.polygon([(5, 21), (8, 10), (16, 5), (24, 9), (26, 22), (18, 25), (8, 25)], stn[2])
    c.polygon([(8, 10), (16, 5), (20, 12), (12, 16)], stn[5])
    c.polygon([(19, 11), (24, 9), (26, 22), (18, 25)], til[1])

    # Rock 2: Jagged mid-right boulder (x=24..43, y=8..26)
    c.polygon([(24, 22), (28, 11), (36, 8), (42, 14), (43, 23), (35, 26), (26, 25)], stn[2])
    c.polygon([(28, 11), (36, 8), (37, 15), (29, 17)], stn[4])
    c.polygon([(36, 14), (42, 14), (43, 23), (35, 26)], til[1])

    texture_granite_region(c, 4, 4, 44, 26, seed=22)
    c.outline_silhouette(ink[0], stn[2])

    # Dark separation seam + Rock 3: Sharp front-center wedge stone overlapping in front (x=15..31, y=14..28)
    c.line(24, 12, 25, 24, ink[0])
    c.polygon([(15, 25), (18, 16), (24, 14), (30, 18), (31, 26), (23, 28)], ink[0])
    c.polygon([(16, 24), (19, 17), (24, 15), (25, 20), (18, 22)], stn[5])
    c.polygon([(17, 24), (18, 21), (25, 20), (24, 27)], stn[3])
    c.polygon([(25, 16), (29, 18), (30, 25), (24, 27)], til[1])

    # Crisp windblown snow caps on each of the 3 rocks
    draw_snow_pillow(
        c, 9, 22,
        lambda x: 5 + abs(x - 15) // 3,
        lambda x: 10 + (x % 3 == 0),
        cast_shadow_below=True,
    )
    draw_snow_pillow(
        c, 28, 40,
        lambda x: 8 + abs(x - 34) // 3,
        lambda x: 13 + (x % 2),
        cast_shadow_below=True,
    )
    draw_snow_pillow(
        c, 18, 28,
        lambda x: 14 + abs(x - 23) // 3,
        lambda x: 18 + (x % 3 == 1),
        cast_shadow_below=True,
    )
    draw_small_snow_mound(c, 12.0, 26.0, 6.0, 1.8, seed=25)
    draw_small_snow_mound(c, 36.0, 26.5, 6.0, 1.8, seed=26)
    return c


def make_rck_crg() -> Canvas:
    """3. sn-w02-rck-crg (3x3 = 48x48): Overhanging dark fjord cliff spur lined with cyan icicles."""
    c = Canvas(3, 3)
    asp = R["asphalt"]
    til = R["tile"]
    stn = R["stone"]
    ink = R["ink"]

    draw_snow_ground_shadow(c, 23.0, 42.0, 18.0, 4.2, seed=31)

    # Dark rooted cliff pedestal (narrower under the overhang on the left -> strong dramatic cantilever!)
    c.polygon([(15, 41), (16, 24), (39, 20), (42, 36), (36, 42), (22, 43)], asp[1])
    c.polygon([(16, 25), (27, 23), (25, 42), (16, 41)], asp[2])
    c.polygon([(27, 23), (39, 20), (42, 36), (35, 42), (25, 42)], asp[0])

    # Broad cantilevered overhanging upper fjord crag shelf jutting out to x=5..43, y=6..25
    c.polygon([(5, 19), (8, 10), (20, 6), (38, 7), (43, 15), (41, 24), (26, 26), (11, 25)], til[2])
    c.polygon([(8, 10), (20, 6), (35, 8), (30, 17), (12, 18)], stn[3])
    c.polygon([(5, 19), (12, 18), (28, 18), (26, 25), (11, 24)], til[1])
    c.polygon([(30, 17), (43, 15), (41, 24), (26, 26)], asp[1])

    c.outline_silhouette(ink[0], stn[2])

    # Deep undercut shadow pocket beneath the jutting rock spur + chiseled ridges
    c.polygon([(11, 25), (27, 25), (26, 29), (16, 28)], ink[0])
    c.line(12, 18, 30, 17, stn[5])
    c.line(22, 26, 20, 40, ink[0])
    c.line(32, 24, 34, 39, til[2])

    # Heavy sunlit snow drift crowning the overhanging crag top
    draw_snow_pillow(
        c, 7, 40,
        lambda x: int(round(5.5 + 3.8 * (((x - 23.0) / 17.0) ** 2))),
        lambda x: int(round(14.5 + 1.4 * math.sin(x * 0.45) + 0.8 * math.cos(x * 0.9))),
        cast_shadow_below=True,
    )
    draw_small_snow_mound(c, 26.0, 42.0, 11.5, 2.4, seed=34)

    # Row of glistening translucent cyan icicles hanging from the cantilevered crag lip!
    icicles = [
        (7, 22, 7, False),
        (11, 24, 10, True),
        (16, 25, 8, False),
        (20, 25, 11, True),
        (25, 25, 7, False),
        (30, 24, 6, False),
        (36, 23, 5, False),
    ]
    for ix, iy, il, thk in icicles:
        draw_icicle(c, ix, iy, il, thick=thk)
    return c


def make_rck_stp() -> Canvas:
    """4. sn-w02-rck-stp (3x2 = 48x32): Wide frozen cedar stump ringed by frosted roots and snow cushion."""
    c = Canvas(3, 2)
    cha = R["cha"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    ink = R["ink"]

    draw_snow_ground_shadow(c, 24.5, 27.0, 19.5, 3.8, seed=41)
    draw_small_snow_mound(c, 24.0, 26.5, 17.0, 3.0, seed=42)

    # Flared fluted cedar stump cylinder + sprawling root claws (x=6..42, y=10..27)
    for y in range(11, 27):
        t = (y - 11) / 15.0
        hw = 11.5 + 6.5 * (t * t)
        x0 = int(round(24.0 - hw))
        x1 = int(round(24.0 + hw))
        for x in range(x0, x1 + 1):
            # Root claw notches at base
            if y >= 24 and ((13 <= x <= 15) or (21 <= x <= 23) or (31 <= x <= 33)):
                continue
            if x == x0 or x == x1 or y == 26:
                c.px(x, y, dw[0])
                continue
            u = (x - x0) / max(1, x1 - x0)
            flute = ((x + y // 3) % 3) == 0
            if u < 0.28:
                col = cha[5] if not flute else cha[3]
            elif u < 0.62:
                col = cha[3] if not flute else cha[1]
            else:
                col = cha[1] if not flute else dw[1]
            c.px(x, y, col)

    # True 3/4 elliptical cut heartwood top plane (cx=24, cy=11, rx=11.5, ry=4.6)
    for y in range(6, 17):
        for x in range(12, 37):
            dx = (x - 24.0) / 11.8
            dy = (y - 11.0) / 4.6
            r = math.hypot(dx, dy)
            if r <= 1.0:
                if r > 0.88:
                    c.px(x, y, cha[1])  # bark rim
                elif r > 0.72:
                    c.px(x, y, fw[5])   # pale sapwood ring
                elif int(r * 9) % 2 == 0:
                    c.px(x, y, cha[6])  # lit honey heartwood ring
                else:
                    c.px(x, y, cha[4])  # darker annual growth ring
    # Center radial heartwood check crack
    c.px(24, 11, dw[1])
    c.line(24, 11, 29, 12, cha[2])

    # Plump crescent snow pillow covering the back-left half of the cut stump top
    draw_snow_pillow(
        c, 12, 28,
        lambda x: int(round(5.5 + 1.8 * (((x - 20.0) / 9.0) ** 2))),
        lambda x: int(round(10.5 + (1 if x < 21 else 0) + (x % 3 == 0))),
        cast_shadow_below=False,
    )
    # Frosty snow tucked between front root claws + 2 tiny icicles
    draw_small_snow_mound(c, 14.0, 26.5, 4.0, 1.5, seed=44)
    draw_small_snow_mound(c, 32.0, 26.5, 4.2, 1.5, seed=45)
    draw_icicle(c, 16, 13, 4)
    draw_icicle(c, 22, 12, 3)
    return c


def make_rck_log() -> Canvas:
    """5. sn-w02-rck-log (4x2 = 64x32): Fallen mossy spruce log half-buried beneath powder snow."""
    c = Canvas(4, 2)
    dw = R["darkwood"]
    wd = R["wood"]
    cha = R["cha"]
    ms = R["moss"]
    mid = R["midori"]

    draw_snow_ground_shadow(c, 32.5, 26.5, 27.5, 3.6, seed=51)
    # Underlying snowbed
    draw_small_snow_mound(c, 33.0, 24.5, 25.5, 3.8, seed=52)

    # Fallen cylindrical spruce trunk angling gently from front-left (x=8, cy=19) to back-right (x=56, cy=15)
    for x in range(9, 57):
        t = (x - 9) / 47.0
        cy = 18.8 - 3.6 * t
        ry = 6.2 - 0.8 * t
        y0 = int(round(cy - ry))
        y1 = int(round(cy + ry))
        for y in range(y0, y1 + 1):
            if y == y0 or y == y1 or x == 56:
                c.px(x, y, dw[0])
                continue
            v = (y - y0) / max(1, y1 - y0)
            ridge = ((x // 3 + y) % 3) == 0
            # Hardy patches of boreal green moss clinging to mid-log bark
            is_moss = (20 <= x <= 32 and 0.25 <= v <= 0.68 and ((x + y) % 5 != 0)) or (
                42 <= x <= 50 and 0.30 <= v <= 0.65
            )
            if is_moss:
                col = mid[4] if v < 0.45 else ms[2]
            elif v < 0.30:
                col = wd[4] if not ridge else wd[2]
            elif v < 0.68:
                col = dw[3] if not ridge else dw[2]
            else:
                col = dw[1]
            c.px(x, y, col)

    # Broken branch stub sticking up near x=36..40, y=6..12
    c.polygon([(35, 13), (37, 7), (40, 7), (41, 13)], dw[0])
    c.vline(38, 8, 12, wd[4])
    c.vline(39, 8, 12, dw[2])
    c.hline(37, 39, 7, R["white"][6])

    # Visible 3/4 elliptical hollow heartwood cross-section on left-front end (cx=10, cy=19)
    for y in range(12, 26):
        for x in range(6, 15):
            dx = (x - 10.0) / 4.2
            dy = (y - 18.8) / 6.2
            r = math.hypot(dx, dy)
            if r <= 1.0:
                if r > 0.82:
                    c.px(x, y, dw[0])
                elif r < 0.34:
                    c.px(x, y, R["ink"][0])  # dark hollow log interior!
                elif int(r * 7) % 2 == 0:
                    c.px(x, y, cha[6])
                else:
                    c.px(x, y, cha[3])

    # Wind-sculpted powder snow pillows draped across the top of the log & burying its lower base
    draw_snow_pillow(
        c, 11, 34,
        lambda x: int(round(10.5 - 1.8 * ((x - 11) / 23.0))),
        lambda x: int(round(15.2 - 1.6 * ((x - 11) / 23.0) + 1.1 * math.sin(x * 0.5))),
        cast_shadow_below=True,
    )
    draw_snow_pillow(
        c, 41, 56,
        lambda x: int(round(8.2 - 1.0 * ((x - 41) / 15.0))),
        lambda x: int(round(13.0 - 0.8 * ((x - 41) / 15.0) + 1.0 * math.cos(x * 0.6))),
        cast_shadow_below=True,
    )
    # Foreground snowdrifts half-burying the lower log belly
    draw_small_snow_mound(c, 23.0, 25.0, 11.5, 3.0, seed=55)
    draw_small_snow_mound(c, 47.0, 23.5, 10.5, 3.0, seed=56)
    return c


def make_rck_pil() -> Canvas:
    """6. sn-w02-rck-pil (2x3 = 32x48): Tall stacked Nordic stone trail cairn with snow & red cloth strip."""
    c = Canvas(2, 3)
    stn = R["stone"]
    ink = R["ink"]
    red = R["red"]
    mpl = R["maple"]
    wht = R["white"]

    draw_snow_ground_shadow(c, 16.5, 42.5, 12.0, 3.4, seed=61)
    draw_small_snow_mound(c, 16.0, 41.5, 11.0, 2.8, seed=62)

    # 6 stacked faceted flat granite cairn stones from wide base up to balanced capstone
    stones = [
        # (cx, y_top, y_bot, rx_top, rx_bot)
        (16.0, 34, 41, 9.5, 10.5),
        (16.0, 28, 34, 8.0, 9.0),
        (15.5, 22, 28, 6.8, 7.6),
        (16.0, 17, 22, 5.4, 6.2),
        (16.0, 12, 17, 4.4, 5.0),
        (15.8, 7, 12, 3.2, 4.0),
    ]
    for idx, (cx, yt, yb, rxt, rxb) in enumerate(stones):
        for y in range(yt, yb + 1):
            t = (y - yt) / max(1, yb - yt)
            hw = rxt + (rxb - rxt) * t
            x0 = int(round(cx - hw))
            x1 = int(round(cx + hw))
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1 or y == yb:
                    c.px(x, y, ink[0])
                elif y == yt:
                    c.px(x, y, stn[2])
                elif y == yt + 1:
                    # 3/4 top bevel plane of each stacked slab
                    c.px(x, y, stn[5] if x < cx + hw * 0.4 else stn[3])
                else:
                    u = (x - x0) / max(1, x1 - x0)
                    if u < 0.30:
                        c.px(x, y, stn[4] if idx % 2 == 0 else stn[5])
                    elif u < 0.68:
                        c.px(x, y, stn[2] if idx % 2 == 0 else stn[3])
                    else:
                        c.px(x, y, stn[1])

    # Crisp snow cap crowning the top stone + small snow ledges on wider lower slabs
    draw_snow_pillow(
        c, 12, 19,
        lambda x: 5 + (1 if x in (12, 19) else 0),
        lambda x: 8 + (x % 2 == 0),
        cast_shadow_below=True,
    )
    c.hline(7, 10, 34, wht[6])
    c.hline(8, 10, 35, R["coolwhite"][2])
    c.hline(21, 23, 28, wht[5])

    # Vivid fluttering red trail-marker cloth ribbon tied around stone #4 neck (y=16..18) & streaming right!
    c.hline(11, 21, 17, mpl[1])
    c.hline(11, 20, 16, red[3])
    c.hline(12, 17, 16, red[4])
    # Knot at x=20, y=17 + fluttering twin ribbon tails waving to x=28
    c.rect(20, 16, 21, 18, red[2])
    c.line(22, 16, 27, 14, red[4])
    c.line(22, 17, 28, 15, red[3])
    c.line(22, 18, 26, 20, mpl[2])
    c.px(25, 14, red[5])
    return c


def make_rck_slb() -> Canvas:
    """7. sn-w02-rck-slb (3x2 = 48x32): Broad frost-dusted flat granite ledge edged with tundra lichen."""
    c = Canvas(3, 2)
    stn = R["stone"]
    flg = R["flagstone"]
    mid = R["midori"]
    ms = R["moss"]
    ink = R["ink"]

    draw_snow_ground_shadow(c, 24.5, 26.5, 20.5, 3.8, seed=71)

    # Broad flat 3/4 granite slab: wide visible flat top table (y=7..19) + chiseled vertical front ledge (y=19..26)
    c.polygon([(4, 18), (9, 9), (24, 7), (40, 9), (44, 16), (43, 23), (34, 26), (11, 26), (4, 23)], stn[2])
    # Expansive 3/4 flat top plane
    c.polygon([(5, 17), (9, 9), (24, 7), (40, 9), (43, 16), (34, 19), (11, 19)], flg[4])
    # Vertical front-left & front-right stepped cliff thickness
    c.polygon([(4, 18), (11, 19), (24, 19), (23, 26), (11, 26), (4, 23)], stn[2])
    c.polygon([(24, 19), (34, 19), (44, 16), (43, 23), (34, 26), (23, 26)], stn[1])

    texture_granite_region(c, 4, 7, 44, 26, seed=72)
    c.outline_silhouette(ink[0], stn[2])

    # Crisp table rim highlight & vertical joint cracks
    c.line(5, 18, 34, 19, stn[5])
    c.line(23, 19, 22, 25, ink[0])
    c.line(15, 14, 29, 15, flg[2])

    # Hardy green & chartreuse tundra crustose lichen patches on the exposed right half of the granite table
    lichen_patches = [(27, 13, 4, 2), (34, 12, 5, 2), (31, 16, 5, 2), (24, 17, 4, 1), (37, 15, 4, 2)]
    for lx, ly, rx, ry in lichen_patches:
        c.ellipse(lx, ly, rx, ry, ms[2])
        c.ellipse(lx - 0.6, ly - 0.4, max(1.2, rx - 1.2), max(0.9, ry - 0.6), mid[5])
        c.px(lx - 1, ly, mid[6])

    # Sculpted snow blanket covering the left half of the flat granite slab
    draw_snow_pillow(
        c, 6, 26,
        lambda x: int(round(7.0 + 2.2 * (((x - 16.0) / 11.0) ** 2))),
        lambda x: int(round(16.5 + 1.4 * math.sin(x * 0.45))),
        cast_shadow_below=True,
    )
    draw_small_snow_mound(c, 15.0, 26.5, 8.0, 1.8, seed=75)
    return c


def make_rck_spi() -> Canvas:
    """8. sn-w02-rck-spi (2x4 = 32x64): Sharp dark fjord rock spire streaked with vertical ice sheets."""
    c = Canvas(2, 4)
    asp = R["asphalt"]
    til = R["tile"]
    stn = R["stone"]
    gl = R["glass"]
    wht = R["white"]
    ink = R["ink"]

    draw_snow_ground_shadow(c, 16.5, 57.5, 12.5, 3.8, seed=81)

    # Tall razor-faceted fjord basalt/granite pinnacle (y=3..58) with secondary lower shoulder tooth
    # Main silhouette
    c.polygon([(4, 54), (7, 38), (9, 26), (13, 12), (15, 3), (18, 11), (21, 25), (25, 22), (27, 36), (28, 53), (22, 58), (9, 58)], asp[1])
    # Sunlit left sharp blade facets
    c.polygon([(4, 54), (7, 38), (9, 26), (13, 12), (15, 3), (16, 16), (14, 34), (13, 57), (9, 58)], stn[3])
    c.polygon([(9, 26), (13, 12), (15, 3), (15, 22), (12, 31)], stn[5])
    # Mid shadow central facet
    c.polygon([(15, 14), (18, 11), (21, 25), (19, 57), (13, 57), (14, 34)], til[1])
    # Secondary right shoulder tooth (apex x=25, y=22) + deep shadow right face
    c.polygon([(21, 28), (25, 22), (25, 35), (21, 40)], stn[3])
    c.polygon([(25, 22), (27, 36), (28, 53), (22, 58), (19, 57), (21, 28)], asp[0])

    c.outline_silhouette(ink[0], stn[3])

    # Razor central ridge line & vertical translucent cyan glacier-ice streaks!
    c.line(15, 4, 13, 55, stn[6])
    # Gleaming vertical ice sheets frozen down the spire grooves
    for ix, y0, y1 in ((11, 18, 39), (16, 15, 46), (17, 22, 49), (23, 27, 45)):
        for y in range(y0, y1 + 1):
            t = (y - y0) / max(1, y1 - y0)
            col = wht[6] if t < 0.18 else (gl[6] if t < 0.48 else (gl[5] if t < 0.78 else gl[3]))
            c.px(ix, y, col)

    # Windward rime-snow crust clinging to stepped spire ledges + base snowdrifts
    c.line(12, 12, 15, 4, wht[6])
    c.line(7, 38, 10, 25, wht[5])
    draw_small_snow_mound(c, 11.0, 57.0, 6.5, 2.4, seed=84)
    draw_small_snow_mound(c, 22.0, 57.5, 6.0, 2.2, seed=85)
    draw_icicle(c, 8, 39, 5)
    draw_icicle(c, 25, 36, 5)
    return c


def make_rck_scr() -> Canvas:
    """9. sn-w02-rck-scr (3x2 = 48x32): Frosted alpine scree heap of angular grey stones in white drifts."""
    c = Canvas(3, 2)
    stn = R["stone"]
    til = R["tile"]
    ink = R["ink"]
    wht = R["white"]

    draw_snow_ground_shadow(c, 24.5, 26.5, 20.5, 3.8, seed=91)
    # Multi-lobed drifted snow heap forming the scree slope bed
    draw_small_snow_mound(c, 16.0, 23.0, 12.0, 4.2, seed=92)
    draw_small_snow_mound(c, 31.0, 23.5, 12.5, 4.0, seed=93)
    draw_small_snow_mound(c, 24.0, 18.5, 11.5, 4.8, seed=94)

    def draw_shard(cx: int, cy: int, rx: int, ry: int, seed: int) -> None:
        pts = [
            (cx - rx, cy + 1),
            (cx - rx // 2 - 1, cy - ry),
            (cx + rx // 3 + 1, cy - ry),
            (cx + rx, cy),
            (cx + rx // 2, cy + ry),
            (cx - rx // 2, cy + ry),
        ]
        c.polygon(pts, ink[0])
        # Lit top-left facet
        c.polygon(
            [(cx - rx + 1, cy), (cx - rx // 2, cy - ry + 1), (cx + rx // 3, cy - ry + 1), (cx, cy)],
            stn[5] if seed % 2 == 0 else stn[4],
        )
        # Front-left mid facet
        c.polygon(
            [(cx - rx + 1, cy + 1), (cx, cy), (cx, cy + ry - 1), (cx - rx // 2, cy + ry - 1)],
            stn[3] if seed % 2 == 0 else stn[2],
        )
        # Right shadow facet
        c.polygon(
            [(cx + rx // 3, cy - ry + 1), (cx + rx - 1, cy), (cx + rx // 2, cy + ry - 1), (cx, cy + ry - 1), (cx, cy)],
            til[1] if seed % 2 == 0 else stn[1],
        )
        # Tiny frost dab on upper-left crest
        c.hline(cx - rx // 2, cx, cy - ry + 1, wht[6])

    # 10 staggered angular scree boulders & cobbles emerging out of the snowdrifts (back to front)
    shards = [
        (19, 13, 5, 3, 1),
        (29, 14, 5, 3, 2),
        (12, 18, 5, 3, 3),
        (36, 18, 5, 3, 4),
        (24, 17, 6, 4, 5),
        (8, 23, 4, 2, 6),
        (17, 22, 5, 3, 7),
        (31, 22, 5, 3, 8),
        (40, 23, 4, 2, 9),
        (24, 24, 4, 2, 10),
    ]
    for cx, cy, rx, ry, sd in shards:
        draw_shard(cx, cy, rx, ry, sd)
    return c


def make_rck_mos() -> Canvas:
    """10. sn-w02-rck-mos (2x2 = 32x32): Rounded northern rock blanketed in silvery-green reindeer moss."""
    c = Canvas(2, 2)
    stn = R["stone"]
    til = R["tile"]
    ms = R["moss"]
    mid = R["midori"]
    ink = R["ink"]

    draw_snow_ground_shadow(c, 16.5, 26.5, 12.5, 3.4, seed=101)

    # Rounded sub-angular tundra boulder (x=4..27, y=7..26)
    c.polygon([(4, 21), (6, 12), (12, 7), (21, 7), (26, 12), (27, 20), (24, 26), (9, 26)], stn[2])
    c.polygon([(6, 12), (12, 7), (20, 8), (17, 17), (7, 19)], stn[4])
    c.polygon([(20, 8), (26, 12), (27, 20), (24, 26), (17, 26), (18, 17)], til[1])
    texture_granite_region(c, 4, 7, 27, 26, seed=102)
    c.outline_silhouette(ink[0], stn[2])

    # Spongy multi-lobed cushion of pale silvery-green reindeer moss (Cladonia) blanketing upper dome!
    moss_lobes = [
        (11.5, 13.5, 5.2, 3.8, 1),
        (18.5, 13.0, 5.4, 3.8, 2),
        (15.0, 10.5, 6.0, 3.8, 3),
        (14.5, 16.5, 5.5, 3.4, 4),
    ]
    for lx, ly, rx, ry, sd in moss_lobes:
        for y in range(int(ly - ry - 1), int(ly + ry + 2)):
            for x in range(int(lx - rx - 1), int(lx + rx + 2)):
                dx = (x - lx) / rx
                dy = (y - ly) / ry
                bump = 0.14 * math.sin(x * 1.1 + sd) + 0.10 * math.cos(y * 1.3 + sd)
                if math.hypot(dx, dy) <= 1.0 + bump:
                    tuft = ((x * 17 + y * 23 + sd * 7) % 11) / 11.0
                    illum = -dx * 0.45 - dy * 0.65 + tuft * 0.35
                    if dy > 0.72:
                        c.px(x, y, ms[0])
                    elif illum > 0.42:
                        c.px(x, y, mid[7])
                    elif illum > 0.14:
                        c.px(x, y, ms[5])
                    elif illum > -0.14:
                        c.px(x, y, ms[4])
                    else:
                        c.px(x, y, ms[2])

    # Crisp snow patches tucked on upper-left crest and around base
    draw_snow_pillow(
        c, 7, 15,
        lambda x: 7 + abs(x - 11) // 3,
        lambda x: 10 + (x % 2),
        cast_shadow_below=False,
    )
    draw_small_snow_mound(c, 10.5, 26.0, 5.2, 1.8, seed=105)
    draw_small_snow_mound(c, 22.5, 26.0, 4.8, 1.7, seed=106)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w02-rck-gnt", 4, 3, "Class A", make_rck_gnt),
    ("sn-w02-rck-clt", 3, 2, "Class B", make_rck_clt),
    ("sn-w02-rck-crg", 3, 3, "Class A", make_rck_crg),
    ("sn-w02-rck-stp", 3, 2, "Class B", make_rck_stp),
    ("sn-w02-rck-log", 4, 2, "Class B", make_rck_log),
    ("sn-w02-rck-pil", 2, 3, "Class A", make_rck_pil),
    ("sn-w02-rck-slb", 3, 2, "Class B", make_rck_slb),
    ("sn-w02-rck-spi", 2, 4, "Class A", make_rck_spi),
    ("sn-w02-rck-scr", 3, 2, "Class B", make_rck_scr),
    ("sn-w02-rck-mos", 2, 2, "Class B", make_rck_mos),
]


def verify_buffer_strict(
    name: str,
    buf: np.ndarray,
    expected_w: int,
    expected_h: int,
    allowed_rgbs: set[tuple[int, int, int]],
) -> None:
    if buf.shape != (expected_h, expected_w, 4):
        raise ValueError(f"{name}: wrong buffer shape {buf.shape}, expected {(expected_h, expected_w, 4)}")
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha values {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite (0 opaque pixels)")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel found")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch_spec = cat["batches"][BATCH_KEY]["items"]
    if len(generated) != len(batch_spec):
        raise ValueError(f"Item count mismatch: generated {len(generated)} vs catalog {len(batch_spec)}")
    spec_map = {it["id"]: it for it in batch_spec}
    for item_id, wt, ht, _fcls, png_path in generated:
        if item_id not in spec_map:
            raise ValueError(f"{item_id} missing from catalog {BATCH_KEY}")
        it = spec_map[item_id]
        if wt != it["w"] or ht != it["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {it['w']}x{it['h']}")
        with Image.open(png_path) as im:
            if im.size != (wt * 16, ht * 16):
                raise ValueError(f"{item_id}: PNG size {im.size} != {(wt * 16, ht * 16)}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cols, rows = 5, 2
    max_sp4_w = max(wt * 64 for _, wt, _, _, _ in generated)
    max_sp4_h = max(ht * 64 for _, _, ht, _, _ in generated)
    max_sp_h = max(ht * 16 for _, _, ht, _, _ in generated)

    stage_top_pad = 14
    stage_h = max(200, max_sp4_h + 16)
    footer_h = max(62, max_sp_h + 18)
    cell_w = max(300, max_sp4_w + 36)
    cell_h = stage_top_pad + stage_h + footer_h
    hdr_h = 34

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 22, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN02 Frost Taiga & Fjord Wild - Batch sn02_b03 Faceted Frost Granite, Icicle Crags, Cedar Stump, Cairn & Reindeer Moss (4x QA)",
        fill=(235, 240, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(30, 33, 41, 255),
            outline=(62, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + stage_top_pad + (stage_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(53, 58, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 74, 90, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 74, 90, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(90, 98, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2 - 2
        if iy <= stage_y + sp4.height + 2:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(42, 46, 56, 255),
            outline=(92, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w02-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 12
        draw.text((x0 + 12, ty_txt), f"{idx + 1}. {short_id}", fill=(238, 242, 246, 255))
        draw.text((x0 + 12, ty_txt + 16), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(158, 168, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        verify_buffer_strict(item_id, canvas.buf, wt * 16, ht * 16, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        disk_buf = np.array(Image.open(out_path).convert("RGBA"), dtype=np.uint8)
        verify_buffer_strict(item_id, disk_buf, wt * 16, ht * 16, allowed_rgbs)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}px, pv=0, av=0, blk=0)")

    verify_against_catalog(generated)
    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH} (10/10 PASS)")


if __name__ == "__main__":
    main()
