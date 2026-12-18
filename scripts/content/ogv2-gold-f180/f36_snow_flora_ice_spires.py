#!/usr/bin/env python3
"""
Subagent F36 — Snow-North Frost Pines, Glacial Ice Spires & Runestones (6 Gold Standard Sprites)
Target pack: tiledata/snow-north/ogv2-f180/
Locked palette: harness/object-gen-v2/palettes/snow-north.json (pv=0, av=0, #000000=0, zero yellow cast, zero text)

Sprites authored at 1x (16px grid):
  1. sn-f18-tree-giant-frost-spruce.png     (4x6 = 64x96px, prop) Towering Snow-Laden Nordic Spruce Conifer
  2. sn-f18-tree-winter-silver-birch.png    (4x5 = 64x80px, prop) Frost-Rimed Silver Birch Tree & Snow Boulder
  3. sn-f18-prop-glacial-ice-crystal-spire.png (4x5 = 64x80px, prop) Jagged Translucent Glacial Ice & Aurora-Cyan Spire
  4. sn-f18-prop-viking-knotwork-stele.png  (3x4 = 48x64px, prop) Snow-Capped Fjord Granite Knotwork Stele & Bowl
  5. sn-f18-prop-onsen-rock-pool.png        (4x4 = 64x64px, prop) Outdoor Snow-Ringed Boulder Hot-Spring Bath
  6. sn-f18-prop-frozen-waterfall-cliff.png (4x4 = 64x64px, prop) Craggy Granite Outcrop with Frozen Waterfall Curtain
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import tempfile
from pathlib import Path
from typing import Iterable, Sequence

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
PIECES_DIR = REPO_ROOT / "tiledata" / "snow-north" / "ogv2-f180" / "pieces"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


# ==============================================================================
# Palette Bank & Strict Binary-Alpha Pixel Canvas
# ==============================================================================


class PaletteBank:
    """Strict lookup helper over `snow-north.json` material ramps."""

    def __init__(self, palette_path: Path = PALETTE_PATH) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        self.allowed_rgb: set[tuple[int, int, int]] = set()
        for ramp_name, hex_list in raw["ramps"].items():
            parsed: list[RGBA] = []
            for hx in hex_list:
                s = hx.strip().lstrip("#")
                if len(s) != 6:
                    raise ValueError(f"Invalid hex {hx} in {ramp_name}")
                r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Pure black #000000 forbidden in {ramp_name}")
                parsed.append((r, g, b, 255))
                self.allowed_rgb.add((r, g, b))
            self.ramps[ramp_name] = parsed

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def ramp(self, name: str) -> list[RGBA]:
        return self.ramps[name]


class PixelCanvas:
    """Deterministic integer-grid RGBA canvas enforcing locked palette & binary alpha."""

    def __init__(self, width: int, height: int, pal: PaletteBank) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.buf: list[list[RGBA]] = [
            [TRANSPARENT for _ in range(width)] for _ in range(height)
        ]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def is_opaque(self, x: int, y: int) -> bool:
        return self.in_bounds(x, y) and self.buf[y][x][3] == 255

    def get(self, x: int, y: int) -> RGBA:
        return self.buf[y][x] if self.in_bounds(x, y) else TRANSPARENT

    def put(self, x: int, y: int, color: RGBA, *, only_if_empty: bool = False) -> None:
        if not self.in_bounds(x, y):
            return
        if color[3] == 0:
            if not only_if_empty:
                self.buf[y][x] = TRANSPARENT
            return
        if only_if_empty and self.buf[y][x][3] != 0:
            return
        r, g, b, _ = color
        if (r, g, b) == (0, 0, 0) or (r, g, b) not in self.pal.allowed_rgb:
            raise ValueError(f"Illegal pixel RGB {(r, g, b)} at ({x}, {y})")
        self.buf[y][x] = (r, g, b, 255)

    def erase(self, x: int, y: int) -> None:
        if self.in_bounds(x, y):
            self.buf[y][x] = TRANSPARENT

    def plot_many(self, pts: Iterable[tuple[int, int, RGBA]]) -> None:
        for x, y, col in pts:
            self.put(x, y, col)

    def row_span(self, x0: int, y: int, colors: Sequence[RGBA | None]) -> None:
        for dx, col in enumerate(colors):
            if col is not None:
                self.put(x0 + dx, y, col)

    def hline(self, x0: int, x1: int, y: int, color: RGBA, *, only_if_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, color, only_if_empty=only_if_empty)

    def vline(self, x: int, y0: int, y1: int, color: RGBA, *, only_if_empty: bool = False) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, color, only_if_empty=only_if_empty)

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_if_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, color, only_if_empty=only_if_empty)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_polygon(self, verts: Sequence[tuple[float, float]], color: RGBA) -> set[tuple[int, int]]:
        """Deterministic integer scanline polygon fill for crisp ice facets & crags."""
        ys = [v[1] for v in verts]
        xs = [v[0] for v in verts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        x_min = max(0, int(math.floor(min(xs))))
        x_max = min(self.w - 1, int(math.ceil(max(xs))))
        filled: set[tuple[int, int]] = set()
        n = len(verts)
        for py in range(y_min, y_max + 1):
            sy = py + 0.5
            nodes: list[float] = []
            j = n - 1
            for i in range(n):
                xi, yi = verts[i]
                xj, yj = verts[j]
                if (yi < sy <= yj) or (yj < sy <= yi):
                    nodes.append(xi + (sy - yi) / (yj - yi) * (xj - xi))
                j = i
            nodes.sort()
            for k in range(0, len(nodes) - 1, 2):
                xa = max(x_min, int(math.ceil(nodes[k] - 0.5)))
                xb = min(x_max, int(math.floor(nodes[k + 1] - 0.5)))
                for px in range(xa, xb + 1):
                    self.put(px, py, color)
                    filled.add((px, py))
        return filled

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        flat: list[RGBA] = []
        for row in self.buf:
            flat.extend(row)
        img.putdata(flat)
        return img


def det_hash(x: int, y: int, salt: int = 0) -> int:
    """Deterministic integer hash for clustered pixel-art texture placement."""
    v = (x * 374761393 + y * 668265263 + salt * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


def paint_snow_mound_base(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    salt: int = 11,
) -> set[tuple[int, int]]:
    """Sculpt a multi-lobed 3/4 pure-white snowdrift mound with crisp cool-blue shadows."""
    wh = pal.ramp("white")
    cw = pal.ramp("coolwhite")
    pv = pal.ramp("pavement")

    pts: set[tuple[int, int]] = set()
    y0 = max(0, int(math.floor(cy - ry - 3)))
    y1 = min(cv.h - 1, int(math.ceil(cy + ry + 3)))
    x0 = max(0, int(math.floor(cx - rx - 3)))
    x1 = min(cv.w - 1, int(math.ceil(cx + rx + 3)))

    # Soft bottom-right ground contact shadow
    for y in range(y0 + 2, y1 + 1):
        for x in range(x0 + 1, x1 + 1):
            dx = (x - (cx + 1.5)) / (rx + 1.0)
            dy = (y - (cy + 2.0)) / (ry + 0.5)
            lobe = 0.08 * math.sin(dx * 5.0 + 0.7)
            if dx * dx + dy * dy <= 1.0 + lobe and y >= cy:
                cv.put(x, y, pv[1] if dx + dy > 0.55 else pv[2], only_if_empty=True)

    # Multi-lobed sculpted snowdrift body
    lobes = [
        (cx, cy - 0.6, rx * 0.94, ry * 0.88),
        (cx - rx * 0.44, cy + 0.5, rx * 0.52, ry * 0.72),
        (cx + rx * 0.42, cy + 0.7, rx * 0.50, ry * 0.70),
        (cx - rx * 0.16, cy + 1.1, rx * 0.58, ry * 0.76),
    ]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            inside = False
            min_d = 9.9
            for lx, ly, lrx, lry in lobes:
                d = ((x - lx) / lrx) ** 2 + ((y - ly) / lry) ** 2
                if d <= 1.0:
                    inside = True
                if d < min_d:
                    min_d = d
            if inside:
                pts.add((x, y))

    for x, y in pts:
        nx = (x - cx) / max(1.0, rx)
        ny = (y - cy) / max(1.0, ry)
        edge_n = (x, y - 1) not in pts
        edge_s = (x, y + 1) not in pts
        edge_w = (x - 1, y) not in pts
        edge_e = (x + 1, y) not in pts
        if edge_s or (edge_e and ny > 0.15):
            cv.put(x, y, cw[0] if nx > 0.1 else cw[1])
        elif edge_w or edge_n:
            cv.put(x, y, cw[2] if nx < 0.25 else cw[1])
        elif edge_e:
            cv.put(x, y, cw[1])
        else:
            light = -0.45 * nx - 0.72 * ny
            h = (det_hash(x // 2, y // 2, salt) % 5) * 0.04
            v = light + h
            if v > 0.26:
                cv.put(x, y, wh[6])
            elif v > 0.06:
                cv.put(x, y, wh[5])
            elif v > -0.14:
                cv.put(x, y, cw[4] if (x + y) % 3 == 0 else wh[4])
            elif v > -0.34:
                cv.put(x, y, wh[3])
            else:
                cv.put(x, y, cw[2])

    return pts


def draw_icicle(
    cv: PixelCanvas,
    pal: PaletteBank,
    x: int,
    y_top: int,
    length: int,
    *,
    thick_top: bool = False,
) -> None:
    """Paint a crisp glinting cyan-white icicle hanging from a snow lip or cliff ledge."""
    wh = pal.ramp("white")
    cw = pal.ramp("coolwhite")
    gl = pal.ramp("glass")

    if thick_top and length >= 3:
        cv.put(x - 1, y_top, cw[4])
        cv.put(x, y_top, wh[6])
        cv.put(x + 1, y_top, gl[4])
        cv.put(x - 1, y_top + 1, gl[5])
    for dy in range(length):
        py = y_top + dy
        t = dy / max(1, length - 1)
        if dy == 0:
            cv.put(x, py, wh[6])
        elif t < 0.45:
            cv.put(x, py, cw[5] if dy % 2 == 1 else gl[6])
            if thick_top and dy <= 2:
                cv.put(x + 1, py, gl[3])
        elif t < 0.82:
            cv.put(x, py, gl[5])
        else:
            cv.put(x, py, gl[4] if dy == length - 1 else cw[5])


# ==============================================================================
# Sprite 1: sn-f18-tree-giant-frost-spruce.png (4x6 tiles = 64x96px, prop)
# Towering Snow-Laden Nordic Spruce Conifer
# ==============================================================================


def _paint_spruce_bough_tier(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: float,
    y_top: int,
    y_bot: int,
    half_w_top: float,
    half_w_bot: float,
    lobes: Sequence[tuple[float, float, float, float]],
    *,
    icicle_xs: Sequence[tuple[int, int, int]] = (),
    salt: int = 31,
) -> None:
    """
    Sculpt one overlapping conical Nordic spruce bough tier:
      1) Deep cold blue-spruce needle tufts drooping in layered fan clusters underneath
      2) Plump 3/4 pure-white heaped snow cushions blanketing the top surface of each bough
      3) Glinting glacial-cyan icicles dripping from outer snow lips
    """
    fol = pal.ramp("foliage")
    mid = pal.ramp("midori")
    mos = pal.ramp("moss")
    grn = pal.ramp("green")
    wh = pal.ramp("white")
    cw = pal.ramp("coolwhite")

    # 1) Dark blue-pine needle sprays & scalloped drooping tips
    pine_pts: set[tuple[int, int]] = set()
    for lx_off, ly_off, lrx, lry in lobes:
        lcx = cx + lx_off
        lcy = y_top + ly_off
        y0 = max(0, int(math.floor(lcy - lry - 1)))
        y1 = min(cv.h - 1, int(math.ceil(lcy + lry + 4)))
        x0 = max(0, int(math.floor(lcx - lrx - 2)))
        x1 = min(cv.w - 1, int(math.ceil(lcx + lrx + 2)))
        for py in range(y0, y1 + 1):
            for px in range(x0, x1 + 1):
                dx = (px - lcx) / lrx
                dy = (py - lcy) / lry
                # Serrated downward pine-needle fringe along bottom of each bough lobe
                fringe = 0.22 * abs(math.sin((px * 0.95) + salt * 0.3)) if dy > 0.2 else 0.0
                if dx * dx + (dy - 0.18) ** 2 <= 1.0 + fringe:
                    pine_pts.add((px, py))

    # Conical core bridge so boughs connect solidly to trunk without holes
    for py in range(y_top + 2, y_bot + 1):
        t = (py - y_top) / max(1, y_bot - y_top)
        hw = half_w_top + (half_w_bot - half_w_top) * t
        x_l = int(round(cx - hw * 0.82))
        x_r = int(round(cx + hw * 0.82))
        for px in range(x_l, x_r + 1):
            if py < y_bot - 1 or ((px + salt) % 3 != 0):
                pine_pts.add((px, py))

    for px, py in pine_pts:
        edge = any((px + ox, py + oy) not in pine_pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        nx = (px - cx) / max(1.0, half_w_bot)
        ny = (py - y_top) / max(1.0, y_bot - y_top)
        tuft = det_hash(px // 2, py // 2, salt) % 7
        needle = (px + py * 2 + salt) % 4

        if edge and ny > 0.55:
            cv.put(px, py, fol[0] if nx > -0.1 else mid[0])
        elif ny < 0.32:
            # Deep cast shadow directly under upper tier overhang
            cv.put(px, py, fol[0] if needle != 0 else mid[1])
        else:
            if nx < -0.25:
                if tuft <= 1:
                    cv.put(px, py, mos[3] if needle == 0 else mid[3])
                elif tuft <= 4:
                    cv.put(px, py, fol[2] if needle % 2 == 0 else grn[1])
                else:
                    cv.put(px, py, mid[1])
            elif nx < 0.22:
                if tuft == 0:
                    cv.put(px, py, mos[2])
                elif tuft <= 3:
                    cv.put(px, py, fol[2] if needle == 0 else mid[2])
                else:
                    cv.put(px, py, fol[1] if needle % 2 == 0 else mid[0])
            else:
                if tuft == 0:
                    cv.put(px, py, mid[2])
                elif tuft <= 3:
                    cv.put(px, py, fol[1])
                else:
                    cv.put(px, py, fol[0])

    # 2) Thick sculpted 3/4 pure-white snow cushions heaped atop each bough lobe
    snow_pts: set[tuple[int, int]] = set()
    for lx_off, ly_off, lrx, lry in lobes:
        lcx = cx + lx_off
        lcy = y_top + ly_off - lry * 0.24
        srx = max(2.2, lrx * 0.92)
        sry = max(2.0, lry * 0.72)
        y0 = max(0, int(math.floor(lcy - sry - 1)))
        y1 = min(cv.h - 1, int(math.ceil(lcy + sry + 1)))
        x0 = max(0, int(math.floor(lcx - srx - 1)))
        x1 = min(cv.w - 1, int(math.ceil(lcx + srx + 1)))
        for py in range(y0, y1 + 1):
            for px in range(x0, x1 + 1):
                dx = (px - lcx) / srx
                dy = (py - lcy) / sry
                scallop = 0.14 * math.cos(dx * 3.1) if dy > 0.1 else 0.0
                if dx * dx + dy * dy <= 0.96 + scallop:
                    snow_pts.add((px, py))

    for px, py in snow_pts:
        nx = (px - cx) / max(1.0, half_w_bot)
        ny = (py - y_top) / max(1.0, y_bot - y_top)
        edge_n = (px, py - 1) not in snow_pts
        edge_s = (px, py + 1) not in snow_pts
        edge_w = (px - 1, py) not in snow_pts
        edge_e = (px + 1, py) not in snow_pts

        if edge_s:
            # Crisp blue-slate snow lip overhang casting cool shadow onto pine needles below
            cv.put(px, py, cw[1] if nx > 0.05 else cw[2])
            if (px, py + 1) in pine_pts:
                cv.put(px, py + 1, fol[0])
        elif edge_n or edge_w:
            cv.put(px, py, cw[2] if nx < 0.2 else cw[1])
        elif edge_e:
            cv.put(px, py, cw[1])
        else:
            # Check local vertical position inside this snow pillow
            pillow_depth = 0
            for d in range(1, 5):
                if (px, py - d) in snow_pts:
                    pillow_depth = d
            if pillow_depth <= 1 and nx < 0.28:
                cv.put(px, py, wh[6])
            elif pillow_depth <= 2 and nx < 0.42:
                cv.put(px, py, wh[5] if (px + py) % 4 != 0 else wh[6])
            elif nx < 0.05 and ny < 0.58:
                cv.put(px, py, cw[4] if (px + salt) % 3 == 0 else wh[4])
            elif nx < 0.35:
                cv.put(px, py, wh[3])
            else:
                cv.put(px, py, cw[2])

    # Frost-dusted pine needle sparkles peeking beneath snow cushions
    for px, py in pine_pts - snow_pts:
        if (px, py - 1) in snow_pts and (px + py + salt) % 5 == 0:
            cv.put(px, py + 1, mos[4] if px < cx else mos[3])

    # 3) Glinting translucent icicles hanging from bough tips
    for ix, iy, ilen in icicle_xs:
        draw_icicle(cv, pal, ix, iy, ilen, thick_top=(ilen >= 4))


def build_giant_frost_spruce(pal: PaletteBank) -> PixelCanvas:
    """4x6 tiles (64x96px): Towering Snow-Laden Nordic Spruce Conifer."""
    cv = PixelCanvas(64, 96, pal)
    dw = pal.ramp("darkwood")
    wd = pal.ramp("wood")
    st = pal.ramp("stone")
    kr = pal.ramp("kuro")
    wh = pal.ramp("white")
    cw = pal.ramp("coolwhite")
    cha = pal.ramp("cha")

    # ------------------------------------------------------------------
    # 1) Sculpted 3/4 Snowy Root Mound, Flared Buttress Roots & Props (y=74..94)
    # ------------------------------------------------------------------
    paint_snow_mound_base(cv, pal, cx=31.5, cy=84.5, rx=25.5, ry=8.5, salt=17)

    # Small frost-capped granite forest stone tucked into right snowbank (x=44..52, y=81..88)
    rock = cv.fill_polygon([(45, 86), (44, 83), (47, 81), (51, 82), (52, 85), (49, 88)], st[2])
    for rx, ry in rock:
        if ry <= 82:
            cv.put(rx, ry, wh[6] if rx <= 49 else cw[3])  # Snow cap on boulder
        elif ry == 83:
            cv.put(rx, ry, cw[2] if rx <= 48 else st[3])
        elif rx >= 50 or ry >= 87:
            cv.put(rx, ry, kr[1])
        else:
            cv.put(rx, ry, st[2] if rx <= 48 else st[1])

    # Sturdy furrowed spruce trunk & flared buttress roots gripping the snow mound (x=22..41, y=66..89)
    trunk_poly = cv.fill_polygon(
        [
            (28, 65), (35, 65), (36, 75), (40, 82), (42, 86),
            (38, 87), (35, 84), (33, 88), (30, 88), (28, 84),
            (24, 87), (21, 85), (25, 80), (27, 75),
        ],
        wd[2],
    )
    for tx, ty in trunk_poly:
        edge_w = (tx - 1, ty) not in trunk_poly
        edge_e = (tx + 1, ty) not in trunk_poly
        edge_s = (tx, ty + 1) not in trunk_poly
        furrow = (tx + (ty // 2)) % 3 == 0
        if edge_e or edge_s:
            cv.put(tx, ty, dw[0])
        elif edge_w:
            cv.put(tx, ty, dw[1])
        elif tx <= 29:
            cv.put(tx, ty, wd[4] if furrow else wd[3])
        elif tx <= 33:
            cv.put(tx, ty, wd[2] if furrow else dw[2])
        else:
            cv.put(tx, ty, dw[1] if furrow else dw[0])

    # Snow pockets nestled between the flared spruce roots & a fallen pine cone on the left
    cv.row_span(24, 85, [cw[3], wh[5], wh[6], cw[3]])
    cv.row_span(30, 86, [cw[2], wh[4], cw[3]])
    cv.row_span(36, 85, [cw[2], wh[4], cw[1]])
    # Fallen frost-dusted spruce cone at (x=15..18, y=84..87)
    cv.row_span(15, 84, [wh[5], cha[4], cha[2]])
    cv.row_span(15, 85, [cha[4], cha[2], dw[1], cha[1]])
    cv.row_span(16, 86, [dw[1], cha[1]])

    # ------------------------------------------------------------------
    # 2) Five Cascading Snow-Heaped Conical Bough Tiers (Bottom -> Top for true 3/4 overlap!)
    # ------------------------------------------------------------------
    # Tier 5 (Lowest grand sweeping skirt: y=57..77, x=4..59)
    _paint_spruce_bough_tier(
        cv,
        pal,
        cx=31.5,
        y_top=57,
        y_bot=76,
        half_w_top=20.0,
        half_w_bot=27.0,
        lobes=[
            (-20.0, 9.5, 7.5, 5.5),
            (-12.5, 11.0, 8.0, 6.0),
            (-4.0, 12.0, 8.5, 6.2),
            (4.5, 12.0, 8.5, 6.2),
            (13.0, 11.0, 8.0, 6.0),
            (20.0, 9.5, 7.5, 5.5),
            (-16.0, 6.5, 7.0, 4.8),
            (16.0, 6.5, 7.0, 4.8),
        ],
        icicle_xs=[(7, 72, 5), (16, 74, 4), (26, 75, 4), (38, 75, 5), (48, 74, 4), (56, 72, 5)],
        salt=51,
    )

    # Tier 4 (Lower-mid broad boughs: y=42..62, x=8..55)
    _paint_spruce_bough_tier(
        cv,
        pal,
        cx=31.5,
        y_top=42,
        y_bot=61,
        half_w_top=15.0,
        half_w_bot=22.5,
        lobes=[
            (-16.5, 9.0, 6.8, 5.2),
            (-9.5, 10.5, 7.5, 5.8),
            (-1.5, 11.5, 8.0, 6.0),
            (6.5, 11.2, 7.8, 5.8),
            (15.5, 9.2, 7.0, 5.2),
            (-12.0, 5.8, 6.5, 4.5),
            (11.5, 6.0, 6.5, 4.5),
        ],
        icicle_xs=[(11, 56, 4), (21, 59, 4), (34, 59, 3), (44, 58, 4), (52, 56, 4)],
        salt=43,
    )

    # Tier 3 (Middle full boughs: y=28..46, x=13..50)
    _paint_spruce_bough_tier(
        cv,
        pal,
        cx=31.5,
        y_top=28,
        y_bot=45,
        half_w_top=11.0,
        half_w_bot=18.0,
        lobes=[
            (-12.5, 8.2, 6.2, 4.8),
            (-5.5, 9.6, 6.8, 5.4),
            (2.5, 9.8, 6.8, 5.4),
            (11.5, 8.4, 6.2, 4.8),
            (-7.5, 5.0, 5.8, 4.2),
            (7.5, 5.2, 5.8, 4.2),
        ],
        icicle_xs=[(16, 41, 4), (26, 43, 3), (38, 43, 4), (47, 41, 4)],
        salt=37,
    )

    # Tier 2 (Upper-mid conical boughs: y=15..31, x=19..44)
    _paint_spruce_bough_tier(
        cv,
        pal,
        cx=31.5,
        y_top=15,
        y_bot=30,
        half_w_top=6.5,
        half_w_bot=12.5,
        lobes=[
            (-8.5, 7.2, 5.2, 4.4),
            (-2.2, 8.4, 5.8, 4.8),
            (4.0, 8.2, 5.6, 4.6),
            (8.8, 7.0, 5.0, 4.2),
            (0.0, 4.5, 5.2, 3.8),
        ],
        icicle_xs=[(21, 27, 3), (31, 28, 3), (42, 27, 4)],
        salt=29,
    )

    # Tier 1 (Pointed Snow-Hooded Nordic Crown Spire: y=2..17, x=25..38)
    _paint_spruce_bough_tier(
        cv,
        pal,
        cx=31.5,
        y_top=5,
        y_bot=17,
        half_w_top=2.0,
        half_w_bot=7.0,
        lobes=[
            (-4.0, 6.2, 3.8, 3.5),
            (0.0, 7.0, 4.4, 3.8),
            (4.0, 6.2, 3.8, 3.5),
            (0.0, 3.2, 3.0, 3.0),
        ],
        icicle_xs=[(27, 15, 3), (36, 15, 3)],
        salt=19,
    )

    # Crisp snow-hooded spruce leader tip (y=2..6, x=30..33)
    cv.row_span(31, 2, [wh[6], cw[2]])
    cv.row_span(31, 3, [wh[6], cw[4]])
    cv.row_span(30, 4, [cw[2], wh[6], wh[5], cw[1]])
    cv.row_span(30, 5, [cw[2], wh[6], wh[6], cw[4], cw[1]])

    return cv


# ==============================================================================
# Sprite 2: sn-f18-tree-winter-silver-birch.png (4x5 tiles = 64x80px, prop)
# Frost-Rimed Silver Birch Tree with Peeling Bark, Hoarfrost Twigs & Snow Boulder
# ==============================================================================


def _paint_birch_limb(
    cv: PixelCanvas,
    pal: PaletteBank,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    r0: float,
    r1: float,
    *,
    salt: int = 7,
) -> set[tuple[int, int]]:
    """Draw a tapered silver-birch trunk/limb segment with chalk-white bark & charcoal lenticels."""
    wh = pal.ramp("white")
    cw = pal.ramp("coolwhite")
    kn = pal.ramp("kinari")
    kr = pal.ramp("kuro")
    dw = pal.ramp("darkwood")

    steps = max(8, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
    pts: dict[tuple[int, int], tuple[float, float]] = {}
    for s in range(steps + 1):
        t = s / steps
        cx = x0 + (x1 - x0) * t
        cy = y0 + (y1 - y0) * t
        rad = r0 + (r1 - r0) * t
        ix0 = int(math.floor(cx - rad - 1))
        ix1 = int(math.ceil(cx + rad + 1))
        iy0 = int(math.floor(cy - rad * 0.6 - 1))
        iy1 = int(math.ceil(cy + rad * 0.6 + 1))
        for py in range(iy0, iy1 + 1):
            for px in range(ix0, ix1 + 1):
                if abs(px - cx) <= rad and abs(py - cy) <= max(1.0, rad * 0.65):
                    pts[(px, py)] = (cx, max(0.8, rad))

    all_xy = set(pts.keys())
    for (px, py), (cx, rad) in pts.items():
        nx = (px - cx) / rad
        edge_w = (px - 1, py) not in all_xy
        edge_e = (px + 1, py) not in all_xy

        # Dark rugged basal bark fissure collar at bottom of main trunk
        if py >= 62 and ((px + py + salt) % 3 != 0 or nx > 0.15):
            cv.put(px, py, dw[0] if edge_e else (kr[1] if nx > -0.1 else kr[2]))
            continue

        # Horizontal charcoal lenticel eyes & diamond branch scars characteristic of Betula pendula
        lenticel = (py % 5 == (salt % 5)) and (-0.45 <= nx <= 0.45)
        scar = (py in (49, 56)) and (-0.25 <= nx <= 0.55)

        if edge_e:
            cv.put(px, py, kr[1] if py % 4 != 0 else dw[1])
        elif edge_w:
            cv.put(px, py, kn[1] if py % 6 != 0 else kr[2])
        elif scar:
            cv.put(px, py, dw[0] if nx > 0.1 else kr[2])
        elif lenticel:
            cv.put(px, py, kr[1] if nx > 0.0 else kn[1])
        else:
            if nx < -0.22:
                cv.put(px, py, wh[6] if py % 3 != 0 else wh[5])
            elif nx < 0.25:
                cv.put(px, py, wh[5] if (px + py) % 2 == 0 else kn[4])
            else:
                cv.put(px, py, cw[2] if py % 2 == 0 else kn[2])

    return all_xy


def build_winter_silver_birch(pal: PaletteBank) -> PixelCanvas:
    """4x5 tiles (64x80px): Frost-Rimed Silver Birch Tree & Snow-Dusted Boulder."""
    cv = PixelCanvas(64, 80, pal)
    wh = pal.ramp("white")
    cw = pal.ramp("coolwhite")
    gl = pal.ramp("glass")
    st = pal.ramp("stone")
    kr = pal.ramp("kuro")
    wd = pal.ramp("wood")
    dw = pal.ramp("darkwood")

    # ------------------------------------------------------------------
    # 1) Snowy Mound Base & Prominent Snow-Dusted Fjord Granite Boulder (y=57..78)
    # ------------------------------------------------------------------
    paint_snow_mound_base(cv, pal, cx=31.0, cy=69.5, rx=25.0, ry=7.8, salt=23)

    # Angular Fjord Granite Boulder nestled on front-right (x=36..55, y=56..73)
    boulder = cv.fill_polygon(
        [(36, 69), (37, 62), (41, 57), (49, 57), (54, 61), (55, 68), (51, 73), (40, 73)],
        st[2],
    )
    for bx, by in boulder:
        edge_s = (bx, by + 1) not in boulder
        edge_e = (bx + 1, by) not in boulder
        edge_w = (bx - 1, by) not in boulder
        # Plump 3/4 pure-white snow cap blanketing top plane of boulder (y=57..63)
        snow_line = 63 + int(round(1.2 * math.sin((bx - 38) * 0.45)))
        if by <= snow_line:
            edge_n = (bx, by - 1) not in boulder
            if by == snow_line:
                cv.put(bx, by, cw[1] if bx > 46 else cw[2])
            elif edge_n or edge_w or edge_e:
                cv.put(bx, by, cw[2] if bx <= 49 else cw[1])
            else:
                cv.put(bx, by, wh[6] if by <= 60 and bx <= 48 else (wh[5] if bx <= 50 else cw[3]))
        elif edge_s or edge_e:
            cv.put(bx, by, kr[0] if by >= 71 else kr[1])
        elif edge_w:
            cv.put(bx, by, st[1])
        else:
            # Faceted granite split plane at bx == 46
            if bx < 46:
                cv.put(bx, by, st[3] if (bx + by) % 4 != 0 else st[4])
            elif bx == 46:
                cv.put(bx, by, kr[2])
            else:
                cv.put(bx, by, st[1] if (bx + by) % 3 != 0 else kr[2])

    # Frost-rimmed winter sedge twigs on left snowbank (x=11..17, y=62..70)
    cv.line(14, 70, 11, 63, wd[2])
    cv.line(15, 70, 16, 62, wd[1])
    cv.plot_many([(11, 62, wh[6]), (12, 63, cw[4]), (16, 61, wh[6]), (17, 62, cw[4])])

    # ------------------------------------------------------------------
    # 2) Multi-Lobed Crystalline Hoarfrost Crown Back Layer (Keyaki-anchored lobes!)
    # ------------------------------------------------------------------
    # 8 overlapping scalloped crown lobes (NEVER smooth circles!)
    crown_lobes = [
        (30.5, 11.5, 9.5, 7.5, 1),   # Top apex lobe
        (17.5, 18.5, 10.5, 8.0, 2),  # Upper-left sunlit lobe
        (43.5, 19.0, 10.5, 8.0, 3),  # Upper-right lobe
        (11.5, 30.0, 9.5, 7.8, 4),   # Mid-left outer lobe
        (26.5, 25.5, 11.0, 8.5, 5),  # Center-left main crown lobe
        (38.5, 27.5, 10.5, 8.2, 6),  # Center-right crown lobe
        (50.5, 31.0, 8.8, 7.2, 7),   # Mid-right outer lobe
        (19.0, 37.5, 9.5, 6.8, 8),   # Lower-left drooping frost bough
        (42.5, 38.0, 9.5, 6.8, 9),   # Lower-right drooping frost bough
    ]

    lobe_sets: list[tuple[set[tuple[int, int]], float, float, float, float, int]] = []
    union_crown: set[tuple[int, int]] = set()
    for lcx, lcy, lrx, lry, lid in crown_lobes:
        pts: set[tuple[int, int]] = set()
        for py in range(max(2, int(lcy - lry - 2)), min(52, int(lcy + lry + 3))):
            for px in range(max(2, int(lcx - lrx - 2)), min(61, int(lcx + lrx + 3))):
                dx = (px - lcx) / lrx
                dy = (py - lcy) / lry
                ang = math.atan2(dy, dx)
                # Multi-tuft crystalline irregularity + lacy filigree cutouts near bottom
                scallop = 0.14 * math.sin(ang * 5.0 + lid) + 0.08 * math.cos(ang * 9.0 - lid)
                d2 = dx * dx + dy * dy
                if d2 <= 0.94 + scallop:
                    # Leave tiny natural sky-lace gaps between outer twig tufts
                    if d2 > 0.78 and det_hash(px, py, lid * 13) % 7 == 0:
                        continue
                    pts.add((px, py))
                    union_crown.add((px, py))
        lobe_sets.append((pts, lcx, lcy, lrx, lry, lid))

    # Paint each hoarfrost lobe back-to-front so overlapping cluster shadows read crisply
    for pts, lcx, lcy, lrx, lry, lid in lobe_sets:
        for px, py in pts:
            nx = (px - lcx) / lrx
            ny = (py - lcy) / lry
            gx = (px - 30.5) / 26.0
            edge_n = (px, py - 1) not in pts
            edge_s = (px, py + 1) not in pts
            edge_w = (px - 1, py) not in pts
            edge_e = (px + 1, py) not in pts
            outer_edge = any((px + ox, py + oy) not in union_crown for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            tuft = det_hash(px // 2, py // 2, lid * 19) % 8

            if outer_edge:
                if ny < -0.15 and gx < 0.35:
                    cv.put(px, py, cw[1] if (px + py) % 2 == 0 else cw[2])
                elif ny > 0.35 or gx > 0.45:
                    cv.put(px, py, cw[0] if (px + py) % 3 != 0 else gl[2])
                else:
                    cv.put(px, py, cw[1])
            elif edge_s and ny > 0.25:
                # Internal cool shadow recess separating overlapping frost lobes!
                cv.put(px, py, cw[1] if gx < 0.1 else cw[0])
            elif edge_n or edge_w:
                cv.put(px, py, wh[6] if gx < 0.25 else wh[5])
            elif edge_e:
                cv.put(px, py, cw[2])
            else:
                light = -0.42 * nx - 0.62 * ny - 0.22 * gx + (tuft - 3.5) * 0.05
                if light > 0.26:
                    cv.put(px, py, wh[6])
                elif light > 0.06:
                    cv.put(px, py, wh[5] if (px + py) % 3 != 0 else cw[5])
                elif light > -0.14:
                    cv.put(px, py, cw[4] if tuft % 2 == 0 else gl[6])
                elif light > -0.32:
                    cv.put(px, py, cw[3] if tuft % 3 != 0 else gl[5])
                else:
                    cv.put(px, py, cw[2] if gx < 0.2 else cw[1])

    # ------------------------------------------------------------------
    # 3) Forked Silver Birch Trunk, Peeling Bark Curls & Delicate Winter Twigs
    # ------------------------------------------------------------------
    # Main trunk rising from root flare (27, 68) to fork (26, 46)
    _paint_birch_limb(cv, pal, 27.5, 68.5, 26.0, 46.0, 3.8, 3.0, salt=5)
    # Flared birch roots at snow collar
    _paint_birch_limb(cv, pal, 25.5, 66.0, 21.0, 70.0, 2.0, 1.1, salt=9)
    _paint_birch_limb(cv, pal, 29.5, 66.0, 34.0, 70.5, 2.0, 1.1, salt=11)

    # Left scaffold bough & upper fork reaching into frost canopy
    _paint_birch_limb(cv, pal, 25.5, 47.0, 22.0, 34.0, 2.4, 1.4, salt=13)
    _paint_birch_limb(cv, pal, 22.0, 35.0, 15.5, 26.5, 1.3, 0.9, salt=15)
    # Right graceful leaning birch stem & fork
    _paint_birch_limb(cv, pal, 27.5, 48.0, 34.5, 36.0, 2.1, 1.3, salt=17)
    _paint_birch_limb(cv, pal, 34.0, 36.5, 41.5, 28.5, 1.2, 0.9, salt=21)

    # Attached peeling papery bark curls hugging the trunk contour (zero floating pixels!)
    cv.plot_many([
        (24, 55, wh[6]), (23, 54, cw[2]),
        (30, 58, wh[5]), (31, 57, dw[1]),
        (23, 42, wh[6]), (33, 41, cw[3]),
    ])

    # Delicate dark winter birch twigs & hanging silver-cyan frost catkins inside lower crown
    twig_segs = [
        (22, 34, 18, 29), (22, 34, 25, 27), (16, 27, 11, 29),
        (34, 36, 31, 29), (35, 35, 41, 33), (41, 29, 46, 31),
        (25, 27, 29, 20), (31, 29, 34, 21),
    ]
    for x0, y0, x1, y1 in twig_segs:
        cv.line(x0, y0, x1, y1, wd[1])

    # Front-overlapping hoarfrost twig clusters partially veiling upper branch tips + hanging catkins
    front_tufts = [
        (21, 26), (22, 25), (26, 25), (27, 26), (32, 27), (33, 26),
        (15, 25), (16, 24), (41, 27), (42, 26), (29, 19), (34, 20),
    ]
    for fx, fy in front_tufts:
        cv.put(fx, fy, wh[6])
        cv.put(fx + 1, fy, cw[4])
        cv.put(fx, fy + 1, gl[6])

    # Pendulous frozen silver catkins drooping from outer bough tips
    for cx_k, cy_k in [(8, 35), (14, 42), (23, 43), (38, 44), (47, 43), (54, 36)]:
        cv.vline(cx_k, cy_k, cy_k + 2, cw[3])
        cv.put(cx_k, cy_k + 3, wh[6])
        cv.put(cx_k, cy_k, gl[4])

    return cv


# ==============================================================================
# Sprite 3: sn-f18-prop-glacial-ice-crystal-spire.png (4x5 tiles = 64x80px, prop)
# Jagged Translucent Glacial Ice & Aurora-Cyan Crystal Spire
# ==============================================================================


def _draw_glacial_prism(
    cv: PixelCanvas,
    pal: PaletteBank,
    tip: tuple[float, float],
    sh_l: tuple[float, float],
    sh_m: tuple[float, float],
    sh_r: tuple[float, float],
    base_l: tuple[float, float],
    base_m: tuple[float, float],
    base_r: tuple[float, float],
    *,
    aurora_boost: bool = True,
    salt: int = 41,
) -> set[tuple[int, int]]:
    """
    Render a sharp 3/4 hexagonal translucent glacial-ice & aurora-cyan crystal prism:
      - Upper-left bevel crown (`tip -> sh_l -> sh_m`)
      - Upper-right shadow bevel (`tip -> sh_m -> sh_r`)
      - Sunlit left-front prism face (`sh_l -> sh_m -> base_m -> base_l`)
      - Deep translucent right-front prism face (`sh_m -> sh_r -> base_r -> base_m`)
    """
    wh = pal.ramp("white")
    cw = pal.ramp("coolwhite")
    gl = pal.ramp("glass")
    fol = pal.ramp("foliage")
    bl = pal.ramp("blue")

    f_ul = cv.fill_polygon([tip, sh_l, sh_m], wh[6])
    f_ur = cv.fill_polygon([tip, sh_m, sh_r], gl[5])
    f_bl = cv.fill_polygon([sh_l, sh_m, base_m, base_l], gl[5])
    f_br = cv.fill_polygon([sh_m, sh_r, base_r, base_m], gl[3])
    all_pts = f_ul | f_ur | f_bl | f_br

    y_min = min(p[1] for p in all_pts) if all_pts else 0
    y_max = max(p[1] for p in all_pts) if all_pts else 1

    # Shade left sunlit face with sleek aurora-turquoise core glow & diagonal internal refraction
    for px, py in f_bl:
        t = (py - y_min) / max(1, y_max - y_min)
        band = (px + py + salt) % 10
        if band in (0, 1) and t < 0.74:
            cv.put(px, py, wh[6] if band == 0 else cw[5])
        elif aurora_boost and 0.22 <= t <= 0.76 and ((px + py // 3 + salt) % 4 in (0, 1)):
            cv.put(px, py, fol[6] if t < 0.50 else fol[5])
        elif t < 0.35:
            cv.put(px, py, gl[6])
        elif t < 0.70:
            cv.put(px, py, gl[5])
        else:
            cv.put(px, py, gl[4])

    # Shade right receding prism face with sleek diagonal crystal planes (zero checkerboard dither!)
    for px, py in f_br:
        t = (py - y_min) / max(1, y_max - y_min)
        band = (px - py + salt) % 9
        if band == 0 and t < 0.68:
            cv.put(px, py, gl[5] if aurora_boost else bl[4])
        elif aurora_boost and 0.20 <= t <= 0.70 and band in (2, 3, 4):
            cv.put(px, py, fol[5] if t < 0.44 else fol[4])
        elif t < 0.36:
            cv.put(px, py, gl[4])
        elif t < 0.72:
            cv.put(px, py, gl[3] if band < 6 else bl[3])
        else:
            cv.put(px, py, gl[2])

    # Upper crown bevels
    for px, py in f_ul:
        cv.put(px, py, wh[6] if (px + py) % 3 != 0 else cw[5])
    for px, py in f_ur:
        cv.put(px, py, gl[6] if py < sh_m[1] else (fol[6] if aurora_boost else gl[4]))

    # Crisp specular central ridge & material-colored glacial contour (never #000000!)
    cv.line(int(round(tip[0])), int(round(tip[1])), int(round(sh_m[0])), int(round(sh_m[1])), wh[6])
    cv.line(int(round(sh_m[0])), int(round(sh_m[1])), int(round(base_m[0])), int(round(base_m[1])), cw[5])

    for px, py in all_pts:
        edge_w = (px - 1, py) not in all_pts
        edge_e = (px + 1, py) not in all_pts
        edge_n = (px, py - 1) not in all_pts
        edge_s = (px, py + 1) not in all_pts
        if edge_e and not edge_n:
            cv.put(px, py, gl[1] if py < (y_min + y_max) // 2 else gl[0])
        elif edge_s:
            cv.put(px, py, gl[1])
        elif edge_w or edge_n:
            cv.put(px, py, gl[3] if py > (y_min + y_max) // 2 else gl[4])

    # Re-sparkle very tip
    cv.put(int(round(tip[0])), int(round(tip[1])), wh[6])
    return all_pts


def build_glacial_ice_crystal_spire(pal: PaletteBank) -> PixelCanvas:
    """4x5 tiles (64x80px): Jagged Translucent Glacial Ice & Aurora-Cyan Crystal Spire."""
    cv = PixelCanvas(64, 80, pal)
    wh = pal.ramp("white")
    cw = pal.ramp("coolwhite")
    gl = pal.ramp("glass")
    fol = pal.ramp("foliage")
    st = pal.ramp("stone")
    kr = pal.ramp("kuro")

    # ------------------------------------------------------------------
    # 1) Drifted Snow Crater, Shattered Fjord Granite Teeth & Glowing Ice Fissures
    # ------------------------------------------------------------------
    paint_snow_mound_base(cv, pal, cx=31.5, cy=67.5, rx=26.5, ry=9.2, salt=61)

    # Jagged dark granite outcrop teeth fractured upward by the erupting glacier spire
    left_crag = cv.fill_polygon([(8, 69), (10, 60), (16, 57), (20, 65), (15, 71)], st[2])
    right_crag = cv.fill_polygon([(44, 65), (48, 57), (54, 60), (56, 69), (49, 71)], st[1])
    for rx, ry in left_crag | right_crag:
        is_left = rx < 32
        if ry <= 59:
            cv.put(rx, ry, wh[6] if is_left else cw[4])
        elif rx in (8, 55, 56) or ry >= 70:
            cv.put(rx, ry, kr[0])
        else:
            cv.put(rx, ry, st[3] if (is_left and rx <= 14) else (st[1] if is_left else kr[2]))

    # Glowing aurora-cyan energy fissures radiating across the snow base
    cv.line(22, 68, 13, 73, gl[4])
    cv.line(23, 68, 15, 72, fol[6])
    cv.line(40, 68, 50, 73, gl[3])
    cv.line(39, 68, 47, 72, fol[5])
    cv.line(31, 70, 30, 75, fol[6])
    cv.put(31, 71, wh[6])

    # ------------------------------------------------------------------
    # 2) Back-Row Outward-Splaying Glacial Crystal Blades
    # ------------------------------------------------------------------
    # Mid-left low blade (tip at 5, 40)
    _draw_glacial_prism(
        cv, pal,
        tip=(5, 40),
        sh_l=(7, 48), sh_m=(11, 45), sh_r=(15, 43),
        base_l=(14, 66), base_m=(18, 65), base_r=(22, 63),
        aurora_boost=False, salt=12,
    )
    # Mid-right low blade (tip at 58, 37)
    _draw_glacial_prism(
        cv, pal,
        tip=(58, 37),
        sh_l=(48, 41), sh_m=(52, 43), sh_r=(56, 47),
        base_l=(41, 63), base_m=(45, 65), base_r=(50, 66),
        aurora_boost=False, salt=18,
    )

    # Tall Left Secondary Aurora Spire (tip at 13, 16)
    _draw_glacial_prism(
        cv, pal,
        tip=(13, 16),
        sh_l=(11, 26), sh_m=(17, 24), sh_r=(22, 23),
        base_l=(16, 64), base_m=(21, 65), base_r=(26, 63),
        aurora_boost=True, salt=27,
    )
    # Tall Right Secondary Aurora Spire (tip at 49, 13)
    _draw_glacial_prism(
        cv, pal,
        tip=(49, 13),
        sh_l=(41, 21), sh_m=(46, 22), sh_r=(52, 25),
        base_l=(37, 63), base_m=(42, 65), base_r=(47, 64),
        aurora_boost=True, salt=33,
    )

    # ------------------------------------------------------------------
    # 3) Towering Central Glacial & Aurora-Cyan Sovereign Spire (tip at 30, 2)
    # ------------------------------------------------------------------
    _draw_glacial_prism(
        cv, pal,
        tip=(30, 2),
        sh_l=(23, 15), sh_m=(31, 13), sh_r=(39, 16),
        base_l=(24, 66), base_m=(32, 68), base_r=(40, 66),
        aurora_boost=True, salt=49,
    )

    # Internal luminous aurora-heart veins inside the grand central spire
    cv.line(30, 16, 28, 34, wh[6])
    cv.line(31, 18, 33, 40, fol[6])
    cv.line(29, 35, 31, 52, wh[6])
    cv.line(34, 28, 36, 46, fol[5])

    # ------------------------------------------------------------------
    # 4) Foreground Overlapping Crystal Prisms, Drifted Snow Collars & Sparkles
    # ------------------------------------------------------------------
    # Foreground front-left crystal shard (x=18..28, y=43..70)
    _draw_glacial_prism(
        cv, pal,
        tip=(21, 43),
        sh_l=(18, 50), sh_m=(23, 49), sh_r=(27, 51),
        base_l=(19, 69), base_m=(24, 71), base_r=(28, 69),
        aurora_boost=True, salt=55,
    )
    # Foreground front-right crystal shard (x=34..45, y=45..71)
    _draw_glacial_prism(
        cv, pal,
        tip=(41, 45),
        sh_l=(35, 51), sh_m=(40, 50), sh_r=(45, 52),
        base_l=(34, 69), base_m=(39, 71), base_r=(44, 69),
        aurora_boost=True, salt=63,
    )

    # Fresh pure-white drifted snow pillows tucked around the base of the foreground shards
    for sx0, sy0, cols in [
        (16, 67, [cw[2], wh[5], wh[6], wh[6], cw[4], cw[2]]),
        (17, 68, [cw[1], cw[3], wh[5], wh[4], cw[2]]),
        (26, 68, [cw[2], wh[6], wh[6], wh[5], cw[4], wh[5], cw[2]]),
        (27, 69, [cw[1], cw[3], wh[5], wh[5], cw[3], cw[1]]),
        (37, 69, [cw[2], wh[5], wh[6], wh[5], cw[3], cw[1]]),
        (24, 36, [wh[6], cw[4]]),  # Tiny snow lodge on spire notch
        (40, 33, [wh[5], cw[3]]),
    ]:
        cv.row_span(sx0, sy0, cols)

    # Floating diamond aurora-ice sparkles around upper crystal tips
    for spx, spy, scol in [(21, 7, fol[6]), (40, 6, fol[6]), (8, 28, gl[6]), (55, 25, gl[6])]:
        cv.put(spx, spy, wh[6])
        cv.put(spx - 1, spy, scol)
        cv.put(spx + 1, spy, scol)
        cv.put(spx, spy - 1, scol)
        cv.put(spx, spy + 1, scol)

    return cv


# ==============================================================================
# Sprite 4: sn-f18-prop-viking-knotwork-stele.png (3x4 tiles = 48x64px, prop)
# Snow-Capped Fjord Granite Standing Stone with Intertwined Serpent-Knotwork & Bowl
# ZERO ALPHABET/RUNIC LETTERS — Pure Geometric Interlaced Figure-8 & Spiral Relief!
# ==============================================================================


def build_viking_knotwork_stele(pal: PaletteBank) -> PixelCanvas:
    """3x4 tiles (48x64px): Snow-Capped Fjord Granite Knotwork Stele & Offering Bowl."""
    cv = PixelCanvas(48, 64, pal)
    wh = pal.ramp("white")
    cw = pal.ramp("coolwhite")
    gl = pal.ramp("glass")
    fol = pal.ramp("foliage")
    st = pal.ramp("stone")
    kr = pal.ramp("kuro")
    pv = pal.ramp("pavement")
    rd = pal.ramp("red")
    mp = pal.ramp("maple")
    cha = pal.ramp("cha")

    # ------------------------------------------------------------------
    # 1) Snowy Mound & Stepped Fjord Granite Altar Plinth (y=46..62, x=3..44)
    # ------------------------------------------------------------------
    paint_snow_mound_base(cv, pal, cx=23.5, cy=54.5, rx=19.5, ry=6.8, salt=71)

    # Stepped rough-hewn granite pedestal slab (x=7..40, y=46..56)
    plinth = cv.fill_polygon([(8, 54), (7, 49), (12, 46), (35, 46), (40, 49), (39, 55), (32, 57), (15, 57)], st[2])
    for px, py in plinth:
        if py <= 48:
            # 3/4 top bevel of granite plinth dusted with snow on left/right corners
            if px <= 13 or px >= 34:
                cv.put(px, py, wh[6] if py == 46 else cw[4])
            else:
                cv.put(px, py, st[4] if px < 26 else st[3])
        elif py == 49:
            cv.put(px, py, st[5] if px < 25 else st[2])
        elif py >= 55 or px >= 37:
            cv.put(px, py, kr[0] if py >= 56 else kr[1])
        else:
            joint = px in (16, 25, 33)
            cv.put(px, py, kr[1] if joint else (st[2] if px < 25 else st[1]))

    # ------------------------------------------------------------------
    # 2) Tall 3/4 Fjord Granite Standing Monolith Slab (x=10..37, y=4..50)
    # ------------------------------------------------------------------
    # Front broad face (x=10..32, y=7..50) + 5px receding right side thickness (x=33..37, y=8..49)
    front_face = cv.fill_polygon(
        [(10, 50), (10, 14), (13, 7), (21, 4), (30, 7), (32, 13), (32, 50)],
        st[2],
    )
    side_face = cv.fill_polygon(
        [(32, 13), (30, 7), (34, 8), (37, 14), (37, 48), (32, 50)],
        kr[2],
    )

    for fx, fy in front_face:
        edge_w = (fx - 1, fy) not in front_face
        edge_s = (fy == 50)
        tex = det_hash(fx // 2, fy // 2, 83) % 6
        if edge_w:
            # Chiseled weathered granite left contour with ancient frost chips at fy=22, 36
            cv.put(fx, fy, st[4] if fy in (22, 36) else st[1])
        elif edge_s:
            cv.put(fx, fy, kr[1])
        else:
            if fx <= 16 and fy <= 24:
                cv.put(fx, fy, st[3] if tex <= 3 else pv[4])
            elif tex == 0:
                cv.put(fx, fy, st[3])
            elif tex <= 3:
                cv.put(fx, fy, pv[2] if fx > 24 else st[2])
            else:
                cv.put(fx, fy, pv[1] if fx > 22 else st[1])

    for sx, sy in side_face:
        edge_e = (sx + 1, sy) not in side_face
        if edge_e or sy >= 48:
            cv.put(sx, sy, kr[0])
        elif sx == 33:
            cv.put(sx, sy, st[3] if sy < 26 else st[2])  # Crisp 3/4 bevel arris between front & side!
        else:
            cv.put(sx, sy, kr[1] if (sx + sy) % 3 == 0 else kr[2])

    # ------------------------------------------------------------------
    # 3) Carved Intertwined Serpent-Knotwork & Spiral Relief (x=12..30, y=13..46)
    #    STRICTLY ZERO ALPHABET LETTERS — Continuous Figure-8 Braid & Spirals!
    # ------------------------------------------------------------------
    # Chiseled recessed granite panel channel (x=13..29, y=14..45)
    for ry in range(14, 46):
        for rx in range(13, 30):
            if (ry == 14 or ry == 45) and (rx in (13, 29)):
                continue
            cv.put(rx, ry, kr[1] if (rx + ry) % 2 == 0 else pv[0])
    # Inner raised granite boss background (x=14..28, y=15..44)
    for ry in range(15, 45):
        for rx in range(14, 29):
            cv.put(rx, ry, kr[2] if rx >= 23 else pv[1])

    # Symmetrical Intertwined Figure-8 Knotwork Loops (Parametric pixel braid, cx=21)
    # Loop A (Glowing Glacial-Cyan Ribbon) & Loop B (Carved Crimson-Ochre Serpent Ribbon)
    cyan_pts: list[tuple[int, int]] = []
    crimson_pts: list[tuple[int, int]] = []
    for step in range(96):
        ang = (step / 96.0) * (2.0 * math.pi)
        # Lemniscate / figure-8 vertical knotwork curve centered at (21, 29.5)
        kx_a = int(round(21.0 + 5.6 * math.sin(ang)))
        ky_a = int(round(29.5 + 12.2 * math.sin(ang) * math.cos(ang) * 1.85))
        kx_b = int(round(21.0 - 5.6 * math.sin(ang)))
        ky_b = int(round(29.5 + 11.8 * math.cos(ang)))
        cyan_pts.append((kx_a, ky_a))
        crimson_pts.append((kx_b, ky_b))

    # Paint dark carved groove shadow 1px below each ribbon first
    for kx, ky in crimson_pts + cyan_pts:
        if 14 <= kx <= 28 and 15 <= ky <= 44:
            cv.put(kx, min(44, ky + 1), kr[0])

    # Paint Crimson-Ochre Interlaced Ribbon
    for i, (kx, ky) in enumerate(crimson_pts):
        if 14 <= kx <= 28 and 15 <= ky <= 44:
            bright = (i % 8) < 4
            cv.put(kx, ky, rd[4] if (bright and kx <= 22) else (rd[3] if bright else mp[3]))
            if 15 <= kx - 1 <= 27 and i % 3 == 0:
                cv.put(kx - 1, ky, rd[2])

    # Paint Glowing Aurora-Cyan Interlaced Ribbon (with authentic over/under weave!)
    for i, (kx, ky) in enumerate(cyan_pts):
        if 14 <= kx <= 28 and 15 <= ky <= 44:
            # Under-crossing near upper-right and lower-left intersections so it weaves!
            if (kx in (24, 25) and ky in (21, 22)) or (kx in (17, 18) and ky in (37, 38)):
                continue
            cv.put(kx, ky, fol[6] if (i % 6 < 3) else gl[6])
            if 15 <= kx + 1 <= 28 and i % 4 == 0:
                cv.put(kx + 1, ky, fol[4])

    # Three Carved Spiral Medallion Bosses (Top=21,19 · Center=21,29 · Bottom=21,39) — pure spirals!
    for by_c, is_cyan in [(19, True), (29, False), (39, True)]:
        c_hi = wh[6] if is_cyan else rd[5]
        c_mid = fol[6] if is_cyan else rd[4]
        c_dk = gl[4] if is_cyan else mp[2]
        cv.fill_rect(19, by_c - 2, 23, by_c + 2, kr[0])
        cv.row_span(20, by_c - 2, [c_mid, c_hi, c_mid])
        cv.row_span(19, by_c - 1, [c_mid, kr[0], kr[0], c_hi, c_dk])
        cv.row_span(19, by_c, [c_hi, kr[0], c_hi, kr[0], c_mid])
        cv.row_span(19, by_c + 1, [c_mid, c_hi, c_mid, kr[0], c_dk])
        cv.row_span(20, by_c + 2, [c_dk, c_mid, c_dk])

    # ------------------------------------------------------------------
    # 4) Thick 3/4 Pure-White Snow Cap on Pointed Arch Top & Hanging Icicles
    # ------------------------------------------------------------------
    snow_cap = cv.fill_polygon(
        [(8, 14), (9, 9), (14, 5), (21, 3), (30, 5), (36, 8), (38, 13), (32, 13), (24, 11), (15, 12)],
        wh[5],
    )
    for sx, sy in snow_cap:
        edge_n = (sx, sy - 1) not in snow_cap
        edge_w = (sx - 1, sy) not in snow_cap
        edge_s = (sx, sy + 1) not in snow_cap
        edge_e = (sx + 1, sy) not in snow_cap
        if edge_s:
            cv.put(sx, sy, cw[1] if sx > 24 else cw[2])
        elif edge_e:
            cv.put(sx, sy, cw[1])
        elif edge_n or edge_w:
            cv.put(sx, sy, cw[2] if sx <= 26 else cw[1])
        elif sy <= 7 and sx <= 28:
            cv.put(sx, sy, wh[6])
        elif sx <= 25:
            cv.put(sx, sy, wh[6] if sy <= 9 else wh[5])
        else:
            cv.put(sx, sy, cw[4] if sy <= 9 else cw[3])

    draw_icicle(cv, pal, 10, 14, 4, thick_top=True)
    draw_icicle(cv, pal, 26, 12, 3, thick_top=False)
    draw_icicle(cv, pal, 37, 13, 5, thick_top=True)

    # ------------------------------------------------------------------
    # 5) Foreground Nordic Bronze/Stone Offering Bowl with Frost-Fire Embers (x=16..31, y=49..60)
    # ------------------------------------------------------------------
    # Bowl shadow on snow/plinth
    cv.hline(17, 30, 60, pv[0])
    # Hammered dark iron-bronze ritual cauldron/bowl body
    bowl = cv.fill_polygon([(16, 53), (18, 51), (29, 51), (31, 53), (29, 58), (26, 59), (21, 59), (18, 58)], kr[2])
    for bx, by in bowl:
        if by <= 52:
            cv.put(bx, by, cha[5] if bx < 24 else cha[3])  # Bronze rim ring
        elif by == 53:
            cv.put(bx, by, cha[6] if bx <= 21 else (cha[4] if bx <= 26 else cha[2]))
        elif by >= 58 or bx >= 29:
            cv.put(bx, by, kr[0])
        else:
            boss = (by == 55) and (bx in (20, 23, 26))
            cv.put(bx, by, cha[5] if boss else (kr[3] if bx <= 21 else kr[2]))

    # Brimming crimson & cyan ritual frost-fire offerings inside the 3/4 bowl mouth
    cv.row_span(19, 51, [rd[3], rd[4], wh[6], fol[6], gl[6], rd[4], rd[2]])
    cv.row_span(19, 52, [rd[4], rd[5], fol[6], wh[6], fol[5], rd[3], mp[2]])
    # Rising ritual spark & cyan wisp above offering bowl
    cv.plot_many([(22, 49, wh[6]), (23, 48, fol[6]), (25, 49, rd[4]), (21, 47, gl[5])])

    return cv


# ==============================================================================
# Sprite 5: sn-f18-prop-onsen-rock-pool.png (4x4 tiles = 64x64px, prop)
# Outdoor Snow-Ringed Natural Boulder Hot-Spring Bath with Celeste Water, Bucket & Towel
# ==============================================================================


def _paint_onsen_boulder(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    snow_cap: bool = True,
    wet_bottom: bool = True,
    salt: int = 91,
) -> set[tuple[int, int]]:
    """Sculpt an angular-organic fjord boulder with a snow pillow top and wet base."""
    wh = pal.ramp("white")
    cw = pal.ramp("coolwhite")
    st = pal.ramp("stone")
    kr = pal.ramp("kuro")
    ib = pal.ramp("ibushi")

    pts: set[tuple[int, int]] = set()
    for py in range(max(0, int(cy - ry - 2)), min(cv.h - 1, int(cy + ry + 2)) + 1):
        for px in range(max(0, int(cx - rx - 2)), min(cv.w - 1, int(cx + rx + 2)) + 1):
            dx = (px - cx) / rx
            dy = (py - cy) / ry
            ang = math.atan2(dy, dx)
            crag = 0.11 * math.sin(ang * 3.0 + salt) + 0.06 * math.cos(ang * 5.0 - salt)
            if dx * dx + dy * dy <= 0.96 + crag:
                pts.add((px, py))

    for px, py in pts:
        nx = (px - cx) / rx
        ny = (py - cy) / ry
        edge_n = (px, py - 1) not in pts
        edge_s = (px, py + 1) not in pts
        edge_w = (px - 1, py) not in pts
        edge_e = (px + 1, py) not in pts

        if snow_cap and ny < -0.18 + 0.12 * math.sin((px - cx) * 0.6):
            if (px, py + 1) in pts and ((py + 1 - cy) / ry) >= -0.18 + 0.12 * math.sin((px - cx) * 0.6):
                cv.put(px, py, cw[2] if nx < 0.15 else cw[1])
            elif edge_n or edge_w:
                cv.put(px, py, cw[2] if nx < 0.25 else cw[1])
            elif edge_e:
                cv.put(px, py, cw[1])
            else:
                cv.put(px, py, wh[6] if nx < 0.18 else wh[5])
        elif edge_s or edge_e:
            cv.put(px, py, kr[0] if ny > 0.2 else kr[1])
        elif wet_bottom and ny > 0.36:
            # Wet geothermal mineral-darkened granite near waterline
            cv.put(px, py, kr[1] if nx > 0.0 else kr[2])
        elif edge_w or edge_n:
            cv.put(px, py, st[2])
        else:
            facet = det_hash(px // 2, py // 2, salt) % 4
            if nx < -0.15:
                cv.put(px, py, ib[5] if facet == 0 else st[3])
            elif nx < 0.22:
                cv.put(px, py, st[2] if facet != 0 else ib[3])
            else:
                cv.put(px, py, st[1] if facet != 0 else kr[2])

    return pts


def build_onsen_rock_pool(pal: PaletteBank) -> PixelCanvas:
    """4x4 tiles (64x64px): Outdoor Snow-Ringed Boulder Hot-Spring Bath."""
    cv = PixelCanvas(64, 64, pal)
    wh = pal.ramp("white")
    cw = pal.ramp("coolwhite")
    gl = pal.ramp("glass")
    fol = pal.ramp("foliage")
    tl = pal.ramp("teal")
    kr = pal.ramp("kuro")
    cha = pal.ramp("cha")
    ced = pal.ramp("cedar")
    rd = pal.ramp("red")

    # ------------------------------------------------------------------
    # 1) Outer Drifted Snow Ring Apron & Solid Basin Rock Backing (zero pinhole gaps!)
    # ------------------------------------------------------------------
    paint_snow_mound_base(cv, pal, cx=31.5, cy=39.5, rx=28.0, ry=20.0, salt=101)
    for py in range(14, 52):
        for px in range(9, 55):
            if ((px - 31.5) / 23.0) ** 2 + ((py - 33.5) / 18.0) ** 2 <= 1.0:
                cv.put(px, py, kr[1])

    # ------------------------------------------------------------------
    # 2) Back/North Sheltering Fjord Boulders & Cedar Water Spout (y=5..28)
    # ------------------------------------------------------------------
    _paint_onsen_boulder(cv, pal, 18.0, 16.5, 9.5, 7.8, snow_cap=True, wet_bottom=True, salt=11)
    _paint_onsen_boulder(cv, pal, 33.5, 13.5, 11.0, 8.2, snow_cap=True, wet_bottom=True, salt=22)
    _paint_onsen_boulder(cv, pal, 47.0, 18.0, 9.0, 7.4, snow_cap=True, wet_bottom=True, salt=33)
    _paint_onsen_boulder(cv, pal, 9.5, 25.5, 7.4, 6.4, snow_cap=True, wet_bottom=True, salt=44)
    _paint_onsen_boulder(cv, pal, 54.0, 27.0, 7.4, 6.4, snow_cap=True, wet_bottom=True, salt=55)

    # ------------------------------------------------------------------
    # 3) Steaming Milky-Celeste Geothermal Mineral Water Basin (x=11..52, y=20..50)
    # ------------------------------------------------------------------
    water_pts: set[tuple[int, int]] = set()
    for py in range(20, 51):
        for px in range(11, 53):
            dx = (px - 31.5) / 20.5
            dy = (py - 35.0) / 14.2
            wobble = 0.09 * math.sin(dx * 4.2) + 0.07 * math.cos(dy * 4.5)
            if dx * dx + dy * dy <= 0.98 + wobble:
                water_pts.add((px, py))

    for px, py in water_pts:
        nx = (px - 31.5) / 20.5
        ny = (py - 35.0) / 14.2
        # North submerged rock shelf depth (3/4 inner rim visible under water!)
        if ny < -0.66:
            cv.put(px, py, kr[1] if ny < -0.80 else gl[2])
        elif ny < -0.48:
            cv.put(px, py, gl[3] if ((px // 2 + py) % 2 == 0) else tl[2])
        else:
            # Smooth radial geothermal celeste-cyan mineral gradient (zero rectangular seams!)
            dist_spout = math.hypot((px - 25.0) * 0.82, (py - 27.5) * 1.18)
            dist_center = math.hypot(nx * 0.95, (ny - 0.05) * 1.05)
            ripple = int(round(dist_spout)) in (4, 8, 13) and ((px + py) % 3 != 0)
            if ripple and ny < 0.45:
                cv.put(px, py, wh[6] if dist_spout < 6.0 else gl[6])
            elif dist_spout < 4.8:
                cv.put(px, py, wh[6] if dist_spout < 2.3 else fol[6])
            elif dist_center < 0.46:
                cv.put(px, py, tl[5] if ((px // 3 + py // 2) % 3 == 0) else gl[6])
            elif dist_center < 0.78:
                cv.put(px, py, fol[6] if ((px // 3 + py) % 4 == 0) else gl[5])
            else:
                cv.put(px, py, tl[4] if ((px // 2 + py // 2) % 3 == 0) else gl[4])

    # Submerged stepping stone glowing faintly under shallow celeste water at (37..43, 37..41)
    for sy in range(37, 42):
        for sx in range(37, 44):
            if ((sx - 40.0) / 3.5) ** 2 + ((sy - 39.0) / 2.2) ** 2 <= 1.0:
                cv.put(sx, sy, gl[4] if sy <= 38 else tl[3])

    # Hollowed Cedar Hot-Spring Water Spout jutting between back boulders (x=21..26, y=15..26)
    cv.line(21, 15, 25, 19, ced[2])
    cv.line(20, 16, 24, 20, ced[4])
    cv.line(20, 17, 24, 21, ced[1])
    cv.put(25, 20, gl[6])
    # Pouring hot celeste water stream & white foam splash into pool (x=24..26, y=20..27)
    cv.vline(25, 20, 26, wh[6])
    cv.vline(24, 21, 26, gl[6])
    cv.vline(26, 21, 26, fol[6])
    cv.row_span(22, 26, [gl[6], wh[6], wh[6], wh[6], fol[6], gl[6]])
    cv.row_span(23, 27, [wh[5], wh[6], fol[6], wh[5]])

    # ------------------------------------------------------------------
    # 4) Foreground & Side Retaining Boulders Framing the 3/4 Basin Lip
    # ------------------------------------------------------------------
    _paint_onsen_boulder(cv, pal, 8.5, 37.5, 6.8, 5.8, snow_cap=True, wet_bottom=False, salt=66)
    _paint_onsen_boulder(cv, pal, 55.0, 38.0, 6.8, 5.8, snow_cap=True, wet_bottom=False, salt=77)
    # Flat-topped left foreground boulder (holds folded towel!)
    _paint_onsen_boulder(cv, pal, 14.5, 48.5, 8.2, 6.2, snow_cap=False, wet_bottom=False, salt=88)
    # Center-front low retaining boulders with snow cushions
    _paint_onsen_boulder(cv, pal, 27.5, 52.5, 8.0, 5.5, snow_cap=True, wet_bottom=False, salt=99)
    _paint_onsen_boulder(cv, pal, 39.5, 52.0, 7.8, 5.5, snow_cap=True, wet_bottom=False, salt=110)
    # Flat-topped right foreground boulder (holds wooden hinoki bucket!)
    _paint_onsen_boulder(cv, pal, 51.0, 48.0, 8.2, 6.2, snow_cap=False, wet_bottom=False, salt=121)

    # ------------------------------------------------------------------
    # 5) Hinoki Wooden Bath Bucket (Right, x=47..55, y=42..51) & Folded Towel (Left, x=10..19, y=45..51)
    # ------------------------------------------------------------------
    # Neatly folded Nordic linen bath towel stack on left boulder (horizontal crimson woven stripe!)
    cv.hline(10, 19, 51, kr[0])  # Contact shadow
    cv.row_span(10, 45, [cw[2], cw[2], cw[2], cw[2], cw[2], cw[2], cw[2], cw[1]])
    cv.row_span(10, 46, [cw[2], wh[6], wh[6], wh[6], wh[6], wh[6], wh[5], cw[3], cw[1]])
    cv.row_span(10, 47, [cw[2], wh[6], wh[5], wh[5], wh[5], wh[5], cw[4], cw[3], cw[1]])
    cv.row_span(10, 48, [cw[1], rd[4], rd[4], rd[4], rd[3], rd[3], rd[2], cw[2], cw[0]])
    cv.row_span(10, 49, [cw[1], wh[5], wh[4], wh[4], cw[3], cw[3], cw[2], cw[1], cw[0]])
    cv.row_span(10, 50, [kr[1], cw[1], cw[2], cw[2], cw[1], cw[1], cw[0], kr[1]])

    # Classic round wooden hinoki bath bucket (oke) filled with hot celeste water on right boulder
    cv.hline(48, 55, 52, kr[0])  # Contact shadow
    for by in range(44, 52):
        for bx in range(47, 56):
            if by in (44, 51) and bx in (47, 55):
                continue
            if by <= 45:
                # 3/4 elliptical bucket rim + hot celeste water inside
                if bx in (47, 55) or by == 44:
                    cv.put(bx, by, cha[6] if bx <= 51 else cha[4])
                else:
                    cv.put(bx, by, wh[6] if bx <= 50 else gl[6])
            elif by in (47, 50):
                # Dark copper/iron barrel hoops!
                cv.put(bx, by, kr[2] if bx <= 50 else kr[1])
            else:
                stave = (bx == 50 or bx == 53)
                if bx == 47:
                    cv.put(bx, by, cha[3])
                elif bx >= 54:
                    cv.put(bx, by, cha[2])
                elif stave:
                    cv.put(bx, by, cha[4])
                else:
                    cv.put(bx, by, cha[6] if bx <= 51 else cha[5])

    # ------------------------------------------------------------------
    # 6) Graceful Curling Pure-White Steam Wisps Rising Above Hot Mineral Water
    # ------------------------------------------------------------------
    steam_wisps = [
        # Left wisp
        [(18, 36, wh[5]), (17, 35, wh[6]), (17, 34, cw[4]), (18, 33, wh[6]), (19, 32, wh[5]), (19, 30, cw[4]), (18, 29, wh[6])],
        # Center tall wisp
        [(31, 34, wh[5]), (32, 33, wh[6]), (32, 32, wh[6]), (31, 31, cw[4]), (30, 30, wh[6]), (30, 29, wh[5]), (31, 27, wh[6]), (32, 26, cw[4])],
        # Right wisp
        [(43, 35, cw[4]), (44, 34, wh[6]), (44, 33, wh[5]), (43, 32, wh[6]), (42, 31, cw[4]), (43, 29, wh[6])],
    ]
    for wisp in steam_wisps:
        cv.plot_many(wisp)

    return cv


# ==============================================================================
# Sprite 6: sn-f18-prop-frozen-waterfall-cliff.png (4x4 tiles = 64x64px, prop)
# Craggy Granite Outcrop Draped with Sculpted Blue-White Frozen Icicle Curtains
# ==============================================================================


def build_frozen_waterfall_cliff(pal: PaletteBank) -> PixelCanvas:
    """4x4 tiles (64x64px): Craggy Granite Outcrop with Frozen Waterfall Curtain & Snow Ledges."""
    cv = PixelCanvas(64, 64, pal)
    wh = pal.ramp("white")
    cw = pal.ramp("coolwhite")
    gl = pal.ramp("glass")
    fol = pal.ramp("foliage")
    bl = pal.ramp("blue")
    st = pal.ramp("stone")
    kr = pal.ramp("kuro")
    pv = pal.ramp("pavement")

    # ------------------------------------------------------------------
    # 1) Snowbank Foot & Frozen Plunge Basin at Cliff Base (y=48..62, x=3..60)
    # ------------------------------------------------------------------
    paint_snow_mound_base(cv, pal, cx=31.5, cy=55.0, rx=27.0, ry=6.8, salt=131)

    # ------------------------------------------------------------------
    # 2) Craggy Asymmetric Fjord Granite Outcrop Mass (3/4 Top Plateau + Stepped Cliff Face)
    # ------------------------------------------------------------------
    cliff_mass = cv.fill_polygon(
        [
            (6, 53), (4, 39), (6, 20), (10, 8), (16, 3), (23, 6),
            (39, 6), (47, 3), (54, 8), (58, 19), (59, 39), (57, 53),
            (47, 56), (16, 56),
        ],
        st[2],
    )

    for cx, cy in cliff_mass:
        edge_w = (cx - 1, cy) not in cliff_mass
        edge_e = (cx + 1, cy) not in cliff_mass
        edge_n = (cx, cy - 1) not in cliff_mass
        edge_s = (cx, cy + 1) not in cliff_mass

        if edge_e or edge_s:
            cv.put(cx, cy, kr[0] if cy > 26 else kr[1])
        elif edge_w or edge_n:
            cv.put(cx, cy, st[1] if cx < 32 else kr[2])
        else:
            # Stepped vertical granite joint fissures & block courses (zero 1px checkerboard!)
            v_crack = (cx in (12, 18, 46, 52)) and (cy % 7 != 0)
            h_ledge = cy in (23, 37, 48) and (cx % 6 != 0)
            block_tone = det_hash(cx // 3, cy // 3, 149) % 4
            if v_crack or h_ledge:
                cv.put(cx, cy, kr[1] if cx > 30 else kr[2])
            elif cx < 22:
                cv.put(cx, cy, st[4] if block_tone == 0 else (st[3] if block_tone <= 2 else pv[3]))
            elif cx < 42:
                cv.put(cx, cy, st[2] if block_tone <= 1 else pv[2])
            else:
                cv.put(cx, cy, st[1] if block_tone <= 1 else kr[2])

    # ------------------------------------------------------------------
    # 3) 3/4 Top Plateau Snow Shoulders, Mid-Cliff Snow Ledges & Glazed Stream Source
    # ------------------------------------------------------------------
    # Left & Right 3/4 Top Snow Shoulders (y=4..21) — clear 30% top plane depth + crisp contour!
    top_left_snow = cv.fill_polygon([(7, 20), (9, 11), (15, 5), (24, 6), (24, 17), (14, 21)], wh[5])
    top_right_snow = cv.fill_polygon([(39, 6), (48, 5), (55, 10), (57, 19), (49, 21), (39, 17)], wh[5])
    mid_left_ledge = cv.fill_polygon([(5, 36), (8, 32), (18, 33), (19, 37), (9, 38)], wh[5])
    mid_right_ledge = cv.fill_polygon([(45, 33), (55, 31), (58, 35), (54, 38), (44, 37)], wh[5])

    all_cliff_snow = top_left_snow | top_right_snow | mid_left_ledge | mid_right_ledge
    for sx, sy in all_cliff_snow:
        edge_n = (sx, sy - 1) not in all_cliff_snow
        edge_w = (sx - 1, sy) not in all_cliff_snow
        edge_e = (sx + 1, sy) not in all_cliff_snow
        edge_s = (sx, sy + 1) not in all_cliff_snow
        if edge_s:
            cv.put(sx, sy, cw[1] if sx > 32 else cw[2])
        elif edge_e:
            cv.put(sx, sy, cw[1])
        elif edge_n or edge_w:
            cv.put(sx, sy, cw[2] if sx < 32 else cw[1])
        elif sy <= 11 or (32 <= sy <= 34 and sx < 52):
            cv.put(sx, sy, wh[6])
        elif sx < 32:
            cv.put(sx, sy, wh[6] if (sx // 2 + sy // 2) % 3 != 0 else wh[5])
        else:
            cv.put(sx, sy, wh[5] if sy <= 14 else cw[4])

    # Side ledge icicles hanging off granite crags
    for ix, iy, ilen in [(8, 21, 4), (13, 22, 5), (51, 21, 5), (55, 20, 4), (9, 38, 5), (15, 38, 4), (48, 38, 4), (54, 38, 5)]:
        draw_icicle(cv, pal, ix, iy, ilen, thick_top=True)

    # Glazed Frozen Stream Channel across the 3/4 Top Plateau (x=22..40, y=5..19)
    stream_top = cv.fill_polygon([(24, 5), (39, 5), (41, 18), (21, 18)], gl[5])
    for sx, sy in stream_top:
        if sx in (21, 22, 40, 41):
            cv.put(sx, sy, cw[3])
        elif (sx + sy) % 5 in (0, 1):
            cv.put(sx, sy, wh[6])
        elif sx < 32:
            cv.put(sx, sy, gl[6] if sy % 2 == 0 else cw[5])
        else:
            cv.put(sx, sy, gl[4] if sy % 3 == 0 else gl[5])

    # ------------------------------------------------------------------
    # 4) Two-Tier Sculpted Blue-White Frozen Waterfall & Organ-Pipe Icicle Curtain
    # ------------------------------------------------------------------
    # Upper Tier Bulging Icefall Columns (x=20..42, y=17..36)
    upper_cols = [
        (21, 23, 18, 34, False),
        (24, 27, 17, 36, True),
        (28, 31, 17, 37, True),
        (32, 35, 17, 36, True),
        (36, 39, 17, 35, False),
        (40, 42, 18, 33, False),
    ]
    for x0, x1, y0, y1, bright in upper_cols:
        for px in range(x0, x1 + 1):
            rel = px - x0
            w = max(1, x1 - x0)
            tip_drop = (1 if rel == w // 2 else 0)
            for py in range(y0, y1 + tip_drop + 1):
                if py <= y0 + 2:
                    # Rounded bulging frozen waterfall spill lip!
                    cv.put(px, py, wh[6] if rel < w else cw[4])
                elif rel == 0:
                    cv.put(px, py, wh[6] if bright else cw[5])
                elif rel == w:
                    cv.put(px, py, gl[3] if bright else gl[2])
                else:
                    cv.put(px, py, cw[5] if py < y0 + 9 else (gl[6] if bright else gl[5]))

    # Mid-cliff Frozen Splash Cushion Shelf (x=18..45, y=33..39)
    mid_shelf = cv.fill_polygon([(18, 36), (22, 33), (41, 33), (45, 36), (43, 39), (20, 39)], wh[5])
    for sx, sy in mid_shelf:
        if sy <= 35:
            cv.put(sx, sy, wh[6] if sx < 36 else cw[5])
        elif sy == 39:
            cv.put(sx, sy, gl[4])
        else:
            cv.put(sx, sy, cw[4] if (sx + sy) % 2 == 0 else gl[6])

    # Lower Tier Grand Icicle Curtain (11 interlocking sculpted stalactite columns, x=17..46, y=37..56)
    # Dark recessed ice-cave shadow behind the hanging icicle tips!
    cv.fill_rect(19, 46, 44, 54, gl[0])
    cv.fill_rect(21, 48, 42, 53, gl[1])

    icicle_organ = [
        (17, 19, 37, 50),
        (20, 22, 37, 54),
        (23, 25, 37, 56),
        (26, 29, 37, 57),
        (30, 33, 37, 58),
        (34, 36, 37, 56),
        (37, 39, 37, 55),
        (40, 42, 37, 53),
        (43, 45, 37, 49),
    ]
    for idx, (x0, x1, y0, y1) in enumerate(icicle_organ):
        mid_x = (x0 + x1) / 2.0
        for py in range(y0, y1 + 1):
            t = (py - y0) / max(1, y1 - y0)
            # Taper into sharp dagger icicle points in lower 35%
            half_span = ((x1 - x0) / 2.0) * (1.0 if t < 0.62 else max(0.0, (1.0 - t) / 0.38))
            xa = int(round(mid_x - half_span))
            xb = int(round(mid_x + half_span))
            for px in range(xa, xb + 1):
                if py <= y0 + 2:
                    cv.put(px, py, wh[6] if px <= mid_x else cw[5])
                elif xa == xb:
                    cv.put(px, py, wh[6] if py < y1 else gl[5])
                elif px == xa:
                    cv.put(px, py, wh[6] if t < 0.55 else cw[5])
                elif px == xb:
                    cv.put(px, py, gl[3] if idx < 5 else gl[2])
                else:
                    aurora = (idx in (3, 4, 5)) and (0.28 <= t <= 0.68)
                    cv.put(px, py, fol[6] if aurora else (gl[6] if t < 0.5 else bl[5]))

    # ------------------------------------------------------------------
    # 5) Glazed Plunge Ice Sheet & Frozen Foam Domes at Waterfall Base (x=15..48, y=52..60)
    # ------------------------------------------------------------------
    plunge_pool = cv.fill_polygon([(15, 56), (19, 53), (44, 53), (48, 56), (44, 60), (19, 60)], gl[5])
    for px, py in plunge_pool:
        if py == 60:
            cv.put(px, py, cw[2] if px < 34 else cw[1])
        elif ((px - 31) // 3 + py) % 3 == 0:
            cv.put(px, py, wh[6] if py <= 56 else gl[6])
        else:
            cv.put(px, py, fol[6] if (26 <= px <= 37 and py <= 57) else gl[4])

    # Sculpted frozen splash-foam domes hugging the icicle curtain impact zone
    for dcx, dcy, drx, dry in [(22.0, 54.5, 4.2, 2.4), (31.5, 55.5, 5.2, 2.6), (40.5, 54.5, 4.0, 2.3)]:
        for py in range(int(dcy - dry - 1), int(dcy + dry + 1) + 1):
            for px in range(int(dcx - drx - 1), int(dcx + drx + 1) + 1):
                if ((px - dcx) / drx) ** 2 + ((py - dcy) / dry) ** 2 <= 1.0:
                    cv.put(px, py, wh[6] if py <= dcy else (wh[5] if px <= dcx else cw[3]))

    return cv


# ==============================================================================
# Verification, Staging in TemporaryDirectory & Final Export
# ==============================================================================


SPRITE_BUILDERS = [
    ("sn-f18-tree-giant-frost-spruce.png", (64, 96), build_giant_frost_spruce),
    ("sn-f18-tree-winter-silver-birch.png", (64, 80), build_winter_silver_birch),
    ("sn-f18-prop-glacial-ice-crystal-spire.png", (64, 80), build_glacial_ice_crystal_spire),
    ("sn-f18-prop-viking-knotwork-stele.png", (48, 64), build_viking_knotwork_stele),
    ("sn-f18-prop-onsen-rock-pool.png", (64, 64), build_onsen_rock_pool),
    ("sn-f18-prop-frozen-waterfall-cliff.png", (64, 64), build_frozen_waterfall_cliff),
]


def verify_png_strict(png_path: Path, pal: PaletteBank, expected_size: tuple[int, int]) -> dict[str, int]:
    """Verify exact pixel dimensions, pv=0, av=0, and #000000=0 against snow-north.json."""
    with Image.open(png_path) as im:
        rgba = im.convert("RGBA")
        if rgba.size != expected_size:
            raise AssertionError(f"{png_path.name}: size {rgba.size} != {expected_size}")
        pv = 0
        av = 0
        black = 0
        opaque = 0
        raw_bytes = rgba.tobytes()
        for i in range(0, len(raw_bytes), 4):
            r, g, b, a = raw_bytes[i], raw_bytes[i + 1], raw_bytes[i + 2], raw_bytes[i + 3]
            if a not in (0, 255):
                av += 1
            if a == 255:
                opaque += 1
                if (r, g, b) == (0, 0, 0):
                    black += 1
                if (r, g, b) not in pal.allowed_rgb:
                    pv += 1
        if pv != 0 or av != 0 or black != 0:
            raise AssertionError(
                f"{png_path.name} FAILED gate: pv={pv}, av={av}, pure_black={black}"
            )
        return {"opaque": opaque, "pv": pv, "av": av, "black": black}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate F36 snow-north frost flora, ice spires & runestones.")
    parser.add_argument("--out-dir", type=Path, default=PIECES_DIR, help="Destination 1x pieces directory")
    parser.add_argument("--x4-dir", type=Path, default=None, help="Optional 4x NEAREST preview directory")
    args = parser.parse_args()

    pal = PaletteBank(PALETTE_PATH)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.x4_dir is not None:
        args.x4_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f36_snow_") as tmp:
        stage_dir = Path(tmp)
        print(f"Staging 6 F36 Snow-North sprites in {stage_dir} ...")
        for fname, exp_dims, builder_fn in SPRITE_BUILDERS:
            canvas = builder_fn(pal)
            staged_png = stage_dir / fname
            img = canvas.to_image()
            img.save(staged_png, format="PNG")

            stats = verify_png_strict(staged_png, pal, exp_dims)
            dest_png = args.out_dir / fname
            shutil.copy2(staged_png, dest_png)

            if args.x4_dir is not None:
                im4 = img.resize((exp_dims[0] * 4, exp_dims[1] * 4), resample=Image.Resampling.NEAREST)
                im4.save(args.x4_dir / fname, format="PNG")

            print(
                f"  [PASS] {fname:44s} {exp_dims[0]:2d}x{exp_dims[1]:<2d} "
                f"opaque={stats['opaque']:4d} pv={stats['pv']} av={stats['av']} #000000={stats['black']}"
            )


if __name__ == "__main__":
    main()
