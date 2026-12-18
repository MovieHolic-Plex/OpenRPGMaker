#!/usr/bin/env python3
"""
Subagent V06 — Farm-Valley Field & Paddy Crops B (6 Gold-Standard Sprites)
Target pack: tiledata/farm-valley/ogv2-f180/
Locked palette: harness/object-gen-v2/palettes/farm-valley.json (pv=0, av=0, #000000=0)

Sprites authored at 1x (16px grid, all 3x2 = 48x32px, type="organic", place="ground"):
  1. fm-f18-crop-cabbage-patch.png   — 통배추·양배추 밭
  2. fm-f18-crop-carrot-radish.png   — 당근·알타리무 이랑
  3. fm-f18-crop-potato-ridges.png   — 감자 두둑 이랑
  4. fm-f18-crop-melon-patch.png     — 수박·멜론 덩굴밭
  5. fm-f18-crop-rice-paddy-plot.png — 황금 벼 논배미
  6. fm-f18-crop-turnip-leek.png     — 순무·대파 텃밭
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Callable, Iterable, Sequence

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
OUT_BASE = REPO_ROOT / "tiledata" / "farm-valley" / "ogv2-f180"
PIECES_DIR = OUT_BASE / "pieces"
META_PATH = OUT_BASE / "meta_v06.json"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


# ==============================================================================
# Palette Bank & Strict Binary-Alpha Pixel Canvas
# ==============================================================================


class PaletteBank:
    """Strict lookup helper over `farm-valley.json` material ramps."""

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

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.buf for px in row])
        return im


# ==============================================================================
# Shared 3/4 Furrowed Soil, Mulch & Botanical Helpers
# ==============================================================================


def _hash2d(x: int, y: int, seed: int) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFF


def paint_two_furrowed_ridges(
    cv: PixelCanvas,
    pal: PaletteBank,
    *,
    back_y0: int = 6,
    back_y1: int = 14,
    trough_y: int = 15,
    front_y0: int = 17,
    front_y1: int = 28,
    seed: int = 41,
    sandy: bool = False,
) -> None:
    """
    Paint two rich 3/4 raised earthen crop ridges separated by a deep dark furrow trough,
    with scalloped mound ends and 2-4px soil clod clusters (matching `fm-crop-strawberry-rows`).
    """
    s0 = pal.c("soil", 0)
    s1 = pal.c("soil", 1)
    s2 = pal.c("soil", 2)
    s3 = pal.c("soil", 3)
    s4 = pal.c("soil", 4)
    e1 = pal.c("earth", 1)
    e2 = pal.c("earth", 2)
    e4 = pal.c("earth", 4)
    top_hi = e4 if sandy else s4
    top_mid = e2 if sandy else s3
    slope_mid = e1 if sandy else s2

    # --- Back Ridge (y = back_y0 .. back_y1) ---
    for y in range(back_y0, back_y1 + 1):
        ry = y - back_y0
        rh = back_y1 - back_y0
        inset = 5 if ry in (0, rh) else (3 if ry in (1, rh - 1) else 2)
        x_left = inset + ((y + seed) % 2)
        x_right = 47 - inset - ((y * 2 + seed) % 2)
        for x in range(x_left, x_right + 1):
            if x in (x_left, x_right) or ry == 0:
                cv.put(x, y, s0 if ry >= rh - 1 else s1)
            elif ry == 1:
                clod = ((x // 3 + seed) % 3 == 0)
                cv.put(x, y, top_hi if clod else top_mid)
            elif ry <= rh - 3:
                h = _hash2d(x // 2, y, seed)
                cv.put(x, y, top_mid if h < 115 else (slope_mid if h < 210 else top_hi))
            elif ry == rh - 2:
                cv.put(x, y, s1 if (x // 2 + y) % 3 == 0 else slope_mid)
            else:
                cv.put(x, y, s0 if (x + seed) % 4 != 0 else s1)

    # --- Deep Furrow Trough between ridges ---
    for dy, y in enumerate((trough_y, trough_y + 1)):
        for x in range(4, 44):
            if x in (4, 43):
                cv.put(x, y, s0)
            else:
                clod = ((x // 3 + dy + seed) % 4 == 0)
                cv.put(x, y, s1 if clod else s0)

    # --- Front Ridge (y = front_y0 .. front_y1) with 3-lobe scalloped base skirt ---
    for y in range(front_y0, front_y1 + 1):
        ry = y - front_y0
        rh = front_y1 - front_y0
        inset = 5 if ry == 0 else (3 if ry in (1, rh - 1, rh) else 2)
        x_left = inset + ((y + seed + 1) % 2)
        x_right = 47 - inset - ((y + seed) % 2)
        for x in range(x_left, x_right + 1):
            if ry >= rh - 1:
                in_notch = x in (16, 17, 30, 31) or x < 6 or x > 41
                if in_notch and ry == rh:
                    continue
                if in_notch and ry == rh - 1:
                    cv.put(x, y, s0)
                    continue
                cv.put(x, y, s0 if ry == rh else s1)
            elif x in (x_left, x_right) or ry == 0:
                cv.put(x, y, s1)
            elif ry in (1, 2):
                clod = ((x // 3 + ry + seed) % 3 == 0)
                cv.put(x, y, top_hi if (clod and ry == 1) else top_mid)
            elif ry <= rh - 4:
                h = _hash2d(x // 2, y, seed + 19)
                cv.put(x, y, top_mid if h < 95 else (slope_mid if h < 205 else s1))
            else:
                cv.put(x, y, s1 if (x // 2 + ry) % 2 == 0 else slope_mid)

    # Scatter crisp 2x1 sunlit loam clods on ridge shoulders
    for cx, cy in [(8, back_y0 + 2), (21, back_y0 + 3), (36, back_y0 + 2), (14, front_y0 + 3), (33, front_y0 + 2)]:
        cv.put(cx, cy, top_hi)
        cv.put(cx + 1, cy, top_mid)


def stamp_vine_tendril(cv: PixelCanvas, x0: int, y0: int, dx: int, dy: int, c_hi: RGBA, c_lo: RGBA) -> None:
    """Paint a delicate 3-5px curling botanical tendril at patch edges."""
    cv.put(x0, y0, c_lo)
    cv.put(x0 + dx, y0, c_hi)
    cv.put(x0 + dx * 2, y0 + dy, c_hi)
    cv.put(x0 + dx * 2, y0 + dy * 2, c_lo)
    cv.put(x0 + dx, y0 + dy * 2, c_hi)


# ==============================================================================
# 1. `fm-f18-crop-cabbage-patch` — 통배추·양배추 밭 (48x32)
# ==============================================================================


def stamp_drumhead_cabbage(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: int,
    cy: int,
    *,
    teal_bias: bool = False,
) -> None:
    """
    Paint a plump 12x10 3/4 rosette drumhead cabbage (`양배추`):
    Scalloped outer wrapper leaves (`teal`/`green`/`lawn`) organically cupping a glossy pale-jade heart
    with a soft overlapping S-seam across the top dome (no harsh dark ring).
    """
    out_dk = pal.c("foliage", 0)
    wrap_dk = pal.c("teal", 0) if teal_bias else pal.c("green", 0)
    wrap_sh = pal.c("teal", 1) if teal_bias else pal.c("green", 1)
    wrap_md = pal.c("teal", 2) if teal_bias else pal.c("green", 2)
    wrap_lt = pal.c("teal", 3) if teal_bias else pal.c("lawn", 4)
    wrap_hi = pal.c("teal", 4) if teal_bias else pal.c("green", 4)
    head_sh = pal.c("teal", 3) if teal_bias else pal.c("green", 3)
    head_md = pal.c("teal", 4) if teal_bias else pal.c("green", 4)
    head_lt = pal.c("teal", 5) if teal_bias else pal.c("green", 5)
    head_spec = pal.c("cream", 6)

    # Ground cast shadow under outer wrapper leaves
    for sx in range(cx - 5, cx + 6):
        cv.put(sx, cy + 5, pal.c("soil", 0))

    # 6 cupped rosette wrapper petals around perimeter
    petal_offsets = [
        (-4, 0, 3, 3, True),
        (4, 0, 3, 3, False),
        (-2, -3, 3, 2, True),
        (2, -3, 3, 2, False),
        (-3, 2, 3, 2, True),
        (3, 2, 3, 2, False),
    ]
    for ox, oy, rx, ry, is_lit in petal_offsets:
        px, py = cx + ox, cy + oy
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                d2 = (dx / max(1.0, rx)) ** 2 + (dy / max(1.0, ry)) ** 2
                if d2 <= 1.06:
                    x, y = px + dx, py + dy
                    if d2 >= 0.72:
                        cv.put(x, y, out_dk if dy >= 1 else wrap_dk)
                    elif is_lit and dx <= 0 and dy <= 0:
                        cv.put(x, y, wrap_hi)
                    elif is_lit or dy < 0:
                        cv.put(x, y, wrap_lt)
                    else:
                        cv.put(x, y, wrap_md if dy <= 0 else wrap_sh)

    # Soft tucked leaf-fold shadow (only 1px deep, using mid-dark green/teal instead of ink black)
    for dy in range(-3, 4):
        for dx in range(-4, 5):
            d2 = (dx / 4.2) ** 2 + (dy / 3.4) ** 2
            if 0.74 <= d2 <= 1.03:
                cv.put(cx + dx, cy + dy, wrap_sh if dy <= 0 else wrap_dk)

    # Plump spherical inner cabbage head (7x6 center)
    for dy in range(-3, 3):
        for dx in range(-3, 4):
            d2 = (dx / 3.5) ** 2 + (dy / 2.9) ** 2
            if d2 <= 1.0:
                if dx <= -1 and dy <= -1:
                    col = head_spec if (dx == -1 and dy == -2) else head_lt
                elif dx + dy <= 0:
                    col = head_lt
                elif dy >= 2 or dx >= 2:
                    col = head_sh
                else:
                    col = head_md
                cv.put(cx + dx, cy + dy, col)

    # Natural overlapping S-curve cabbage leaf fold + pale midrib across the spherical crown
    cv.plot_many([
        (cx - 2, cy - 2, head_lt),
        (cx - 1, cy - 2, head_spec),
        (cx, cy - 2, head_lt),
        (cx + 1, cy - 1, head_sh),
        (cx, cy, head_sh),
        (cx - 1, cy + 1, head_md),
        (cx - 2, cy, head_lt),
        (cx - 4, cy - 1, wrap_hi),
        (cx + 4, cy + 1, wrap_sh),
    ])


def stamp_napa_cabbage(cv: PixelCanvas, pal: PaletteBank, cx: int, cy: int) -> None:
    """
    Paint a plump barrel-rosette Korean Napa cabbage (`통배추`, 11x11px):
    Crinkled `lawn`/`green` ruffled outer leaves with ivory-cream midribs radiating from a golden-jade heart.
    """
    out_dk = pal.c("foliage", 0)
    sh = pal.c("lawn", 0)
    md = pal.c("lawn", 2)
    lt = pal.c("lawn", 4)
    hi = pal.c("green", 5)
    rib_hi = pal.c("cream", 6)
    rib_md = pal.c("midori", 7)
    rib_sh = pal.c("midori", 5)

    for sx in range(cx - 4, cx + 5):
        cv.put(sx, cy + 5, pal.c("soil", 0))

    for dy in range(-4, 5):
        for dx in range(-5, 6):
            ruffle = ((dx * 3 + dy * 2) % 3 == 0) * 0.10
            d2 = (dx / 5.2) ** 2 + (dy / 4.6) ** 2 - ruffle
            if d2 <= 1.02:
                if d2 >= 0.76:
                    cv.put(cx + dx, cy + dy, out_dk if dy >= 1 else sh)
                elif dy >= 2:
                    cv.put(cx + dx, cy + dy, md if abs(dx) <= 2 else sh)
                elif dx + dy <= -2:
                    cv.put(cx + dx, cy + dy, hi if (dx + dy) % 2 == 0 else lt)
                else:
                    cv.put(cx + dx, cy + dy, lt if dx <= 1 else md)

    for dy in range(-3, 3):
        for dx in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 3:
                continue
            if dy <= -2:
                cv.put(cx + dx, cy + dy, hi if dx <= 0 else lt)
            elif abs(dx) <= 1 and dy >= 0:
                cv.put(cx + dx, cy + dy, rib_hi if dx <= 0 else rib_md)
            else:
                cv.put(cx + dx, cy + dy, rib_md if dx < 0 else rib_sh)

    cv.plot_many([
        (cx, cy - 1, pal.c("yellow", 5)),
        (cx - 1, cy - 1, hi),
        (cx + 1, cy - 1, lt),
        (cx - 2, cy, rib_md),
        (cx + 2, cy, rib_sh),
        (cx, cy + 3, rib_md),
        (cx - 3, cy - 2, hi),
        (cx + 3, cy + 2, sh),
    ])


def build_cabbage_patch(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(48, 32, pal)
    paint_two_furrowed_ridges(
        cv, pal, back_y0=6, back_y1=14, trough_y=15, front_y0=17, front_y1=29, seed=17
    )

    # 6 plump rosette-leafed cabbages (`green`/`teal`/`lawn`) on furrowed soil ridges
    stamp_drumhead_cabbage(cv, pal, 10, 9, teal_bias=True)
    stamp_napa_cabbage(cv, pal, 24, 8)
    stamp_drumhead_cabbage(cv, pal, 38, 9, teal_bias=False)

    stamp_napa_cabbage(cv, pal, 11, 21)
    stamp_drumhead_cabbage(cv, pal, 25, 22, teal_bias=True)
    stamp_napa_cabbage(cv, pal, 38, 21)

    for lx, ly, c1, c2 in [
        (3, 10, pal.c("teal", 3), pal.c("foliage", 0)),
        (44, 11, pal.c("green", 3), pal.c("foliage", 0)),
        (3, 22, pal.c("lawn", 4), pal.c("foliage", 0)),
        (44, 23, pal.c("lawn", 3), pal.c("foliage", 0)),
    ]:
        cv.plot_many([(lx, ly, c1), (lx, ly + 1, c2), (lx + (1 if lx < 24 else -1), ly + 1, c1)])

    return cv


# ==============================================================================
# 2. `fm-f18-crop-carrot-radish` — 당근·알타리무 이랑 (48x32)
# ==============================================================================


def stamp_carrot_in_soil(cv: PixelCanvas, pal: PaletteBank, cx: int, cy: int, *, variant: int = 0) -> None:
    """
    Paint feathery green carrot fronds + bright orange carrot crown (`orange`/`aka`/`maple`)
    peeking 3-4px above loosened dark soil collar.
    """
    f_dk = pal.c("foliage", 0)
    g1 = pal.c("green", 1)
    g2 = pal.c("green", 2)
    g3 = pal.c("green", 3)
    g4 = pal.c("green", 4)
    g5 = pal.c("green", 5)
    o_dk = pal.c("maple", 1)
    o_sh = pal.c("maple", 4)
    o_md = pal.c("aka", 5)
    o_hi = pal.c("orange", 4)
    o_sp = pal.c("orange", 5)

    fronds = [
        (cx - 3, cy - 5, g4), (cx - 4, cy - 4, g3), (cx - 2, cy - 6, g5),
        (cx - 2, cy - 5, g3), (cx - 3, cy - 3, g2), (cx - 1, cy - 4, g4),
        (cx - 4, cy - 3, f_dk), (cx - 2, cy - 3, g1),
        (cx, cy - 6, g4), (cx, cy - 7 + (variant % 2), g5),
        (cx - 1, cy - 6, g4), (cx + 1, cy - 6, g3),
        (cx, cy - 5, g4), (cx, cy - 4, g2), (cx - 1, cy - 3, g3), (cx + 1, cy - 3, g1),
        (cx + 2, cy - 6, g4), (cx + 3, cy - 5, g3), (cx + 4, cy - 4, g2),
        (cx + 2, cy - 4, g3), (cx + 3, cy - 3, g1), (cx + 4, cy - 3, f_dk),
        (cx - 1, cy - 2, g2), (cx, cy - 2, g3), (cx + 1, cy - 2, f_dk),
    ]
    cv.plot_many(fronds)

    cv.row_span(cx - 3, cy - 1, [o_dk, o_sp, o_hi, o_md, o_sh, o_dk])
    cv.row_span(cx - 3, cy, [o_dk, o_hi, o_md, o_sh, o_sh, o_dk])
    cv.row_span(cx - 2, cy + 1, [pal.c("soil", 0), o_md, o_sh, pal.c("soil", 0)])
    cv.plot_many([
        (cx - 3, cy + 1, pal.c("soil", 3)),
        (cx + 2, cy + 1, pal.c("soil", 2)),
        (cx - 1, cy + 2, pal.c("soil", 0)),
        (cx, cy + 2, pal.c("soil", 0)),
    ])


def stamp_altari_radish_in_soil(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: int,
    cy: int,
    *,
    red_crown: bool = True,
) -> None:
    """
    Paint a chubby Korean altari/red-white radish (`알타리무`) peeking half-above soil:
    Broad notched green radish rosette + smooth crimson/pink upper shoulder blending into snowy white body!
    """
    f_dk = pal.c("foliage", 0)
    l1 = pal.c("lawn", 1)
    l3 = pal.c("lawn", 3)
    l5 = pal.c("lawn", 5)
    g5 = pal.c("green", 5)

    r_dk = pal.c("red", 0)
    r_sh = pal.c("red", 2)
    r_md = pal.c("red", 3)
    r_hi = pal.c("red", 4)
    r_sp = pal.c("pink", 5)
    p_bl = pal.c("pink", 4)

    w_dk = pal.c("stone", 1)
    w_sh = pal.c("white", 2)
    w_md = pal.c("white", 4)
    w_hi = pal.c("white", 6)

    leaves = [
        (cx - 4, cy - 4, l3), (cx - 3, cy - 5, g5), (cx - 2, cy - 5, l5),
        (cx - 3, cy - 4, l5), (cx - 2, cy - 4, l3), (cx - 4, cy - 3, f_dk),
        (cx - 3, cy - 3, l1), (cx - 1, cy - 3, l3),
        (cx, cy - 6, g5), (cx - 1, cy - 5, l5), (cx + 1, cy - 5, l3),
        (cx, cy - 4, l5), (cx, cy - 3, l1),
        (cx + 2, cy - 5, l5), (cx + 3, cy - 5, l3), (cx + 4, cy - 4, l1),
        (cx + 2, cy - 4, l3), (cx + 3, cy - 4, l1), (cx + 3, cy - 3, f_dk),
        (cx + 1, cy - 3, l1),
        (cx - 1, cy - 2, g5), (cx, cy - 2, pal.c("midori", 6)), (cx + 1, cy - 2, f_dk),
    ]
    cv.plot_many(leaves)

    if red_crown:
        cv.row_span(cx - 3, cy - 1, [r_dk, r_sp, r_hi, r_md, r_sh, r_dk])
        cv.row_span(cx - 3, cy, [r_dk, p_bl, r_hi, p_bl, r_sh, r_dk])
        cv.row_span(cx - 3, cy + 1, [w_dk, w_hi, w_hi, w_md, w_sh, w_dk])
        cv.row_span(cx - 2, cy + 2, [pal.c("soil", 0), w_hi, w_md, w_sh, pal.c("soil", 0)])
    else:
        n_hi = pal.c("midori", 6)
        n_md = pal.c("midori", 4)
        cv.row_span(cx - 3, cy - 1, [f_dk, n_hi, pal.c("midori", 7), n_md, w_sh, w_dk])
        cv.row_span(cx - 3, cy, [w_dk, w_hi, w_hi, w_md, w_sh, w_dk])
        cv.row_span(cx - 3, cy + 1, [w_dk, w_hi, w_md, w_md, w_sh, w_dk])
        cv.row_span(cx - 2, cy + 2, [pal.c("soil", 0), w_hi, w_md, w_sh, pal.c("soil", 0)])

    cv.hline(cx - 1, cx + 1, cy + 3, pal.c("soil", 0))


def build_carrot_radish(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(48, 32, pal)
    paint_two_furrowed_ridges(
        cv, pal, back_y0=7, back_y1=14, trough_y=15, front_y0=18, front_y1=29, seed=73, sandy=True
    )

    for idx, cx in enumerate((8, 16, 24, 32, 40)):
        stamp_carrot_in_soil(cv, pal, cx, 10 + (idx % 2), variant=idx)

    radish_specs = [(9, 22, True), (18, 23, False), (27, 22, True), (35, 23, True)]
    for cx, cy, is_red in radish_specs:
        stamp_altari_radish_in_soil(cv, pal, cx, cy, red_crown=is_red)

    # Freshly pulled tapered orange carrot resting on front-right soil shoulder
    o_dk = pal.c("maple", 1)
    o_md = pal.c("aka", 5)
    o_hi = pal.c("orange", 4)
    o_sp = pal.c("orange", 5)
    g4 = pal.c("green", 4)
    g2 = pal.c("green", 2)
    cv.plot_many([
        (38, 25, g4), (39, 24, g4), (39, 25, g2),
        (40, 25, o_sp), (41, 25, o_hi), (40, 26, o_hi), (41, 26, o_md),
        (42, 26, o_hi), (42, 27, o_md), (43, 27, o_md), (44, 28, o_md),
        (40, 27, o_dk), (41, 27, o_dk), (42, 28, o_dk), (43, 28, o_dk), (45, 28, o_dk),
    ])

    return cv


# ==============================================================================
# 3. `fm-f18-crop-potato-ridges` — 감자 두둑 이랑 (48x32)
# ==============================================================================


def stamp_potato_bush(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: int,
    cy: int,
    *,
    blossom_side: int = 0,
) -> None:
    """
    Paint a lush hilled potato plant (`감자 포기`) with multi-clustered emerald-teal compound leaflets
    and crisp white yellow-anther potato blossoms (`하얀 감자꽃`).
    """
    f0 = pal.c("foliage", 0)
    f2 = pal.c("foliage", 2)
    l2 = pal.c("lawn", 2)
    l4 = pal.c("lawn", 4)
    g2 = pal.c("green", 2)
    g4 = pal.c("green", 4)
    g5 = pal.c("green", 5)

    lobes = [
        (cx - 4, cy, 3, 2, True),
        (cx + 4, cy, 3, 2, False),
        (cx, cy - 2, 4, 3, True),
        (cx - 2, cy + 1, 3, 2, True),
        (cx + 2, cy + 1, 3, 2, False),
    ]
    for lx, ly, rx, ry, lit in lobes:
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                d2 = (dx / max(1.0, rx)) ** 2 + (dy / max(1.0, ry)) ** 2
                if d2 <= 1.05:
                    if d2 >= 0.72 or dy == ry:
                        col = f0 if dy >= 0 else f2
                    elif lit and dx <= 0 and dy <= 0:
                        col = g5 if (dx == -1 and dy == -1) else g4
                    elif dy <= 0:
                        col = l4 if dx <= 1 else l2
                    else:
                        col = g2 if dx < 0 else f2
                    cv.put(lx + dx, ly + dy, col)

    # Internal leaf-pocket crease dots so compound leaflets pop in 3D
    cv.plot_many([(cx - 1, cy, f2), (cx + 2, cy - 1, f2), (cx + 1, cy + 1, f0)])

    # Crisp 5-pixel cross white potato blossom (`하얀 감자꽃 + 노란 꽃술`)
    bx = cx + (-2 if blossom_side <= 0 else 2)
    by = cy - 2
    w_hi = pal.c("white", 6)
    w_sh = pal.c("coolwhite", 3)
    y_cen = pal.c("yellow", 5)
    cv.plot_many([
        (bx, by - 1, w_hi),
        (bx - 1, by, w_hi),
        (bx, by, y_cen),
        (bx + 1, by, w_sh),
        (bx, by + 1, w_sh),
    ])
    if blossom_side == 0:
        cv.plot_many([(cx + 3, cy - 1, w_hi), (cx + 4, cy - 1, w_sh)])


def stamp_russet_tuber(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: int,
    cy: int,
    *,
    wide: bool = True,
) -> None:
    """Paint a plump golden-russet harvested potato (`수확한 황토 감자`) with tiny tuber eye."""
    t_dk = pal.c("cha", 1)
    t_sh = pal.c("cha", 4)
    t_md = pal.c("cha", 5)
    t_hi = pal.c("cha", 6)
    t_sp = pal.c("cha", 7)
    o_gl = pal.c("orange", 4)

    if wide:
        cv.row_span(cx - 2, cy - 2, [t_dk, t_hi, t_sp, t_hi, t_dk])
        cv.row_span(cx - 3, cy - 1, [t_dk, t_sp, t_hi, o_gl, t_sh, t_dk])
        cv.row_span(cx - 3, cy, [t_dk, t_hi, t_md, t_sh, t_md, t_dk])
        cv.row_span(cx - 2, cy + 1, [t_dk, t_dk, t_dk, t_dk, t_dk])
        cv.put(cx + 1, cy - 1, t_sh)
    else:
        cv.row_span(cx - 1, cy - 2, [t_dk, t_sp, t_hi, t_dk])
        cv.row_span(cx - 2, cy - 1, [t_dk, t_hi, o_gl, t_sh, t_dk])
        cv.row_span(cx - 2, cy, [t_dk, t_md, t_sh, t_sh, t_dk])
        cv.row_span(cx - 1, cy + 1, [t_dk, t_dk, t_dk, t_dk])


def build_potato_ridges(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(48, 32, pal)

    paint_two_furrowed_ridges(
        cv, pal, back_y0=6, back_y1=14, trough_y=15, front_y0=17, front_y1=29, seed=105, sandy=False
    )

    # Extra high hilled loam mounds banked up under each potato bush (`감자 북주기 흙두둑`)
    for mx, my in [(10, 11), (24, 11), (38, 11), (11, 23), (24, 23)]:
        for dx in range(-5, 6):
            cv.put(mx + dx, my + 1, pal.c("earth", 3) if abs(dx) <= 3 else pal.c("soil", 2))
            cv.put(mx + dx, my + 2, pal.c("soil", 2) if abs(dx) <= 4 else pal.c("soil", 1))

    stamp_potato_bush(cv, pal, 10, 8, blossom_side=-1)
    stamp_potato_bush(cv, pal, 24, 7, blossom_side=0)
    stamp_potato_bush(cv, pal, 38, 8, blossom_side=1)

    stamp_potato_bush(cv, pal, 11, 20, blossom_side=0)
    stamp_potato_bush(cv, pal, 24, 20, blossom_side=-1)

    # Front-right corner: freshly unearthed dark loam hollow + golden straw mat under 6 russet tubers
    for y in range(19, 29):
        for x in range(31, 45):
            if (x - 38) ** 2 / 49.0 + (y - 24) ** 2 / 25.0 <= 1.0:
                cv.put(x, y, pal.c("soil", 0) if y >= 26 else pal.c("soil", 1))
    for sx, sy in [(32, 26), (33, 27), (43, 23), (42, 27)]:
        cv.put(sx, sy, pal.c("straw", 2))

    stamp_russet_tuber(cv, pal, 35, 21, wide=True)
    stamp_russet_tuber(cv, pal, 41, 21, wide=False)
    stamp_russet_tuber(cv, pal, 33, 24, wide=False)
    stamp_russet_tuber(cv, pal, 38, 24, wide=True)
    stamp_russet_tuber(cv, pal, 42, 25, wide=False)
    stamp_russet_tuber(cv, pal, 36, 27, wide=True)

    return cv


# ==============================================================================
# 4. `fm-f18-crop-melon-patch` — 수박·멜론 덩굴밭 (48x32)
# ==============================================================================


def paint_straw_mulch_bed(cv: PixelCanvas, pal: PaletteBank) -> None:
    """
    Paint an organic sprawling 3/4 bed of golden dry straw mulch (`짚단 멀칭`) over dark soil,
    with scalloped perimeter and directional 2-4px woven straw stalks.
    """
    s0 = pal.c("soil", 0)
    s1 = pal.c("soil", 1)
    st0 = pal.c("straw", 0)
    st1 = pal.c("straw", 1)
    st2 = pal.c("straw", 2)
    st3 = pal.c("straw", 3)
    st4 = pal.c("straw", 4)
    yw3 = pal.c("yellow", 3)

    for y in range(5, 30):
        for x in range(3, 45):
            nx = (x - 23.5) / 21.0
            ny = (y - 17.5) / 12.2
            wobble = math.sin(x * 0.45 + y * 0.3) * 0.08 + ((x + y) % 3 == 0) * 0.04
            d2 = nx * nx + ny * ny + wobble
            if d2 <= 1.02:
                if d2 >= 0.84 or y >= 28:
                    cv.put(x, y, s0 if y >= 27 else s1)
                elif d2 >= 0.70:
                    cv.put(x, y, st1 if (x + y) % 2 == 0 else st0)
                else:
                    h = _hash2d(x // 3, y, 311)
                    if h < 75:
                        cv.put(x, y, st3)
                    elif h < 150:
                        cv.put(x, y, yw3)
                    elif h < 215:
                        cv.put(x, y, st2)
                    else:
                        cv.put(x, y, st4 if y < 22 else st1)

    for wx, wy in [(5, 13), (4, 21), (43, 14), (42, 23), (17, 28), (31, 28)]:
        cv.put(wx, wy, yw3)
        cv.put(wx + (1 if wx < 24 else -1), wy, st2)


def stamp_melon_leaf(cv: PixelCanvas, pal: PaletteBank, cx: int, cy: int, *, lit_left: bool = True) -> None:
    """Paint a scalloped lobed cucurbit vine leaf (`수박·멜론 덩굴잎`, 7x5px, tapered rounded base)."""
    f0 = pal.c("foliage", 0)
    f2 = pal.c("foliage", 2)
    f4 = pal.c("foliage", 4)
    g3 = pal.c("green", 3)
    g4 = pal.c("green", 4)

    for dy in range(-2, 3):
        for dx in range(-3, 4):
            if (abs(dx) == 3 and abs(dy) >= 1) or (abs(dx) >= 2 and abs(dy) == 2):
                continue
            if abs(dx) == 3 or abs(dy) == 2 or (abs(dx) == 2 and abs(dy) == 1):
                cv.put(cx + dx, cy + dy, f0 if dy >= 1 else f2)
            elif (dx <= 0 if lit_left else dx >= 0) and dy <= 0:
                cv.put(cx + dx, cy + dy, g4 if dx == 0 else f4)
            else:
                cv.put(cx + dx, cy + dy, g3 if dy <= 0 else f2)


def stamp_watermelon(cv: PixelCanvas, pal: PaletteBank, cx: int, cy: int, *, rx: int = 5, ry: int = 4) -> None:
    """
    Paint a plump 3/4 striped watermelon (`줄무늬 수박`):
    Glossy jade-green body banded with jagged dark-forest stripes, top-left specular gleam, and curly stem.
    """
    out_dk = pal.c("foliage", 0)
    str_dk = pal.c("green", 0)
    str_md = pal.c("foliage", 2)
    rind_sh = pal.c("green", 2)
    rind_md = pal.c("green", 3)
    rind_lt = pal.c("green", 4)
    rind_hi = pal.c("green", 5)
    spec = pal.c("cream", 6)

    for sx in range(cx - rx + 1, cx + rx):
        cv.put(sx, cy + ry + 1, pal.c("soil", 0))

    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            d2 = (dx / (rx + 0.35)) ** 2 + (dy / (ry + 0.35)) ** 2
            if d2 > 1.0:
                continue
            if d2 >= 0.76:
                cv.put(cx + dx, cy + dy, out_dk)
                continue

            curve_x = dx + (1 if abs(dy) >= 2 and dx < 0 else (-1 if abs(dy) >= 2 and dx > 0 else 0))
            in_dark_stripe = (curve_x in (-3, 0, 3)) or (dy % 2 == 0 and curve_x in (-2, 2) and abs(dx) >= 2)

            if dx in (-2, -1) and dy in (-2, -1):
                col = spec if (dx == -2 and dy == -2) else rind_hi
            elif in_dark_stripe:
                col = str_dk if (dy >= 1 or dx >= 2) else str_md
            else:
                if dx + dy <= -1:
                    col = rind_hi if dy <= -1 else rind_lt
                elif dy >= 2 or dx >= 3:
                    col = rind_sh
                else:
                    col = rind_md
            cv.put(cx + dx, cy + dy, col)

    cv.plot_many([
        (cx, cy - ry, pal.c("lawn", 4)),
        (cx, cy - ry - 1, pal.c("green", 4)),
        (cx + 1, cy - ry - 1, pal.c("foliage", 1)),
    ])


def stamp_honeydew_melon(cv: PixelCanvas, pal: PaletteBank, cx: int, cy: int) -> None:
    """
    Paint a round 3/4 netted honeydew/muskmelon (`그물 멜론`, 9x8px):
    Warm sage-cream rind with diagonal net lattice and signature T-shaped melon vine stem.
    """
    out_dk = pal.c("midori", 0)
    sh = pal.c("midori", 3)
    md = pal.c("midori", 5)
    lt = pal.c("midori", 6)
    hi = pal.c("midori", 7)
    net_lt = pal.c("straw", 5)
    net_md = pal.c("yellow", 4)
    spec = pal.c("cream", 6)

    rx, ry = 4, 4
    for sx in range(cx - 3, cx + 4):
        cv.put(sx, cy + ry + 1, pal.c("soil", 0))

    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            d2 = (dx / 4.35) ** 2 + (dy / 4.1) ** 2
            if d2 > 1.0:
                continue
            if d2 >= 0.74:
                cv.put(cx + dx, cy + dy, out_dk if dy >= 1 else pal.c("midori", 1))
                continue

            is_net = ((dx + dy) % 2 == 0)
            if dx == -2 and dy == -2:
                col = spec
            elif dx + dy <= -1:
                col = net_lt if is_net else hi
            elif dy >= 2 or dx >= 2:
                col = net_md if (is_net and dy < 3) else sh
            else:
                col = net_lt if is_net else (lt if dx <= 0 else md)
            cv.put(cx + dx, cy + dy, col)

    cv.plot_many([
        (cx - 1, cy - ry - 1, pal.c("lawn", 4)),
        (cx, cy - ry - 1, pal.c("green", 5)),
        (cx + 1, cy - ry - 1, pal.c("lawn", 2)),
        (cx, cy - ry, pal.c("midori", 3)),
    ])


def build_melon_patch(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(48, 32, pal)

    paint_straw_mulch_bed(cv, pal)

    # Sinuous diagonal vine runners snaking naturally across golden straw mulch
    vine_c = pal.c("lawn", 3)
    vine_sh = pal.c("foliage", 1)
    for vx, vy in [
        (8, 15), (9, 14), (17, 14), (18, 15), (19, 16), (20, 15),
        (29, 15), (30, 16), (31, 15), (20, 22), (21, 23), (30, 22),
    ]:
        cv.put(vx, vy, vine_c)
        cv.put(vx, vy + 1, vine_sh)

    leaf_coords = [
        (6, 16, True), (18, 8, True), (20, 16, True), (33, 8, False),
        (42, 16, False), (6, 24, True), (20, 26, True), (32, 15, False), (42, 24, False),
    ]
    for lx, ly, lit_l in leaf_coords:
        stamp_melon_leaf(cv, pal, lx, ly, lit_left=lit_l)

    for fx, fy in [(18, 8), (32, 15), (6, 23)]:
        cv.plot_many([
            (fx, fy, pal.c("yellow", 5)),
            (fx + 1, fy, pal.c("orange", 4)),
            (fx, fy + 1, pal.c("yellow", 3)),
        ])

    stamp_watermelon(cv, pal, 11, 10, rx=5, ry=4)
    stamp_honeydew_melon(cv, pal, 26, 10)
    stamp_watermelon(cv, pal, 38, 11, rx=4, ry=4)

    stamp_watermelon(cv, pal, 13, 21, rx=5, ry=4)
    stamp_honeydew_melon(cv, pal, 26, 21)
    stamp_watermelon(cv, pal, 37, 21, rx=5, ry=4)

    t_hi = pal.c("green", 4)
    t_lo = pal.c("foliage", 2)
    stamp_vine_tendril(cv, 4, 9, -1, -1, t_hi, t_lo)
    stamp_vine_tendril(cv, 43, 10, 1, -1, t_hi, t_lo)
    stamp_vine_tendril(cv, 4, 25, -1, 1, t_hi, t_lo)
    stamp_vine_tendril(cv, 43, 25, 1, 1, t_hi, t_lo)

    return cv


# ==============================================================================
# 5. `fm-f18-crop-rice-paddy-plot` — 황금 벼 논배미 (48x32)
# ==============================================================================


def paint_paddy_bund_and_water(cv: PixelCanvas, pal: PaletteBank) -> None:
    """
    Paint a hand-packed 3/4 earthen bund dike (`논두렁`) enclosing shallow sky-reflecting paddy water
    (`논배미 물거울`) with overhanging grass tufts and a wooden irrigation sluice notch (`물꼬`).
    """
    s0 = pal.c("soil", 0)
    s1 = pal.c("soil", 1)
    s2 = pal.c("soil", 2)
    e1 = pal.c("earth", 1)
    e2 = pal.c("earth", 2)
    e3 = pal.c("earth", 3)
    e4 = pal.c("earth", 4)
    m1 = pal.c("moss", 1)
    m3 = pal.c("moss", 3)
    m4 = pal.c("moss", 4)

    for y in range(6, 31):
        for x in range(2, 46):
            if (y in (6, 30) and (x < 5 or x > 42)) or (y in (7, 29) and (x < 3 or x > 44)):
                continue
            if y == 30:
                if x not in (16, 31):
                    cv.put(x, y, s0)
            elif x in (2, 45):
                cv.put(x, y, s0 if y >= 18 else s1)
            elif y >= 27:
                h = _hash2d(x // 2, y, 503)
                cv.put(x, y, s1 if y == 29 else (e1 if h < 130 else s2))
            elif y in (25, 26):
                tuft = ((x * 5 + y) % 7 in (0, 1))
                if tuft:
                    cv.put(x, y, m4 if y == 25 else m3)
                else:
                    cv.put(x, y, e4 if (x // 3 + y) % 2 == 0 else e3)
            elif x in (3, 4, 43, 44) or y in (6, 7, 8):
                tuft = ((x + y * 3) % 6 == 0)
                if y == 6:
                    cv.put(x, y, m1 if tuft else s1)
                elif tuft:
                    cv.put(x, y, m3 if x < 35 else m1)
                else:
                    cv.put(x, y, e3 if (y == 7 or x == 3) else e2)

    w_deep = pal.c("glass", 1)
    w_sh = pal.c("glass", 2)
    w_mid = pal.c("glass", 3)
    w_lt = pal.c("glass", 4)
    w_sky = pal.c("glass", 5)
    w_glint = pal.c("glass", 6)

    for y in range(9, 25):
        for x in range(5, 43):
            if y == 9 or x in (5, 42):
                cv.put(x, y, w_deep)
            elif y == 24:
                cv.put(x, y, w_sh)
            else:
                band = (x + y * 3) % 9
                if band in (0, 1) and y in (12, 16, 20, 23):
                    cv.put(x, y, w_sky)
                elif band in (2, 3, 4):
                    cv.put(x, y, w_lt)
                else:
                    cv.put(x, y, w_mid)

    # Organic mud-and-moss shoreline nibbles along bund inner bank
    for bx, by, bc in [
        (5, 13, m3), (5, 19, e2), (42, 12, e2), (42, 20, m1),
        (14, 9, m3), (24, 9, e2), (34, 9, m3), (15, 24, m3), (26, 24, e3),
    ]:
        cv.put(bx, by, bc)

    for rx, ry in [(8, 15), (17, 16), (26, 15), (36, 16), (11, 23), (22, 23), (32, 23)]:
        cv.hline(rx, rx + 2, ry, w_glint)
        cv.put(rx + 3, ry, w_sky)

    # Wooden paddy irrigation sluice gate (`나무 물꼬`) on front-right bund
    wd0 = pal.c("wood", 1)
    wd2 = pal.c("wood", 3)
    wd4 = pal.c("wood", 5)
    cv.vline(36, 24, 28, wd0)
    cv.vline(40, 24, 28, wd0)
    cv.put(36, 24, wd4)
    cv.put(40, 24, wd4)
    for sy in range(25, 29):
        cv.row_span(37, sy, [w_lt, w_glint if sy % 2 == 1 else w_sky, wd2])


def stamp_rice_sheaf(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: int,
    base_y: int,
    *,
    lean_dir: int = 1,
) -> None:
    """
    Paint a lush clump of transplanted paddy rice (`황금 벼 포기`) standing in shallow water:
    Submerged emerald-olive culms + bright water ripple ring + nodding golden rice panicles (`벼 이삭`).
    """
    cv.put(cx - 2, base_y, pal.c("glass", 6))
    cv.put(cx - 1, base_y, pal.c("teal", 1))
    cv.put(cx, base_y, pal.c("foliage", 0))
    cv.put(cx + 1, base_y, pal.c("teal", 1))
    cv.put(cx + 2, base_y, pal.c("glass", 5))

    st_dk = pal.c("foliage", 0)
    st_sh = pal.c("midori", 2)
    st_md = pal.c("midori", 4)
    st_lt = pal.c("green", 3)
    st_hi = pal.c("midori", 5)

    culms = [
        (cx - 1, base_y - 1, st_md), (cx, base_y - 1, st_dk), (cx + 1, base_y - 1, st_sh),
        (cx - 2, base_y - 2, st_lt), (cx - 1, base_y - 2, st_hi), (cx, base_y - 2, st_md), (cx + 1, base_y - 2, st_sh),
        (cx - 2, base_y - 3, st_hi), (cx - 1, base_y - 3, st_md), (cx + 1, base_y - 3, st_lt), (cx + 2, base_y - 3, st_sh),
        (cx - 3, base_y - 4, st_lt), (cx - 1, base_y - 4, st_hi), (cx, base_y - 4, st_md), (cx + 2, base_y - 4, st_md),
        (cx - 2, base_y - 5, st_hi), (cx, base_y - 5, st_lt), (cx + 1, base_y - 5, st_md),
    ]
    cv.plot_many(culms)

    g_dk = pal.c("yellow", 1)
    g_amb = pal.c("orange", 4)
    g_md = pal.c("cha", 6)
    g_lt = pal.c("yellow", 4)
    g_hi = pal.c("yellow", 5)
    d = 1 if lean_dir >= 0 else -1

    panicles = [
        (cx - 2, base_y - 7, g_lt),
        (cx - 1, base_y - 8, g_hi),
        (cx, base_y - 8, g_hi),
        (cx + d, base_y - 8, g_lt),
        (cx + 2 * d, base_y - 7, g_hi),
        (cx + 3 * d, base_y - 6, g_amb),
        (cx + 3 * d, base_y - 5, g_md),
        (cx - 2 * d, base_y - 6, g_hi),
        (cx - d, base_y - 7, g_lt),
        (cx, base_y - 7, g_amb),
        (cx + d, base_y - 7, g_hi),
        (cx + 2 * d, base_y - 6, g_md),
        (cx, base_y - 6, g_dk),
        (cx + d, base_y - 6, g_dk),
    ]
    cv.plot_many(panicles)


def build_rice_paddy_plot(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(48, 32, pal)
    paint_paddy_bund_and_water(cv, pal)

    for idx, cx in enumerate((9, 19, 29, 38)):
        stamp_rice_sheaf(cv, pal, cx, 13, lean_dir=1 if idx % 2 == 0 else -1)

    for idx, cx in enumerate((10, 20, 30, 39)):
        stamp_rice_sheaf(cv, pal, cx, 22, lean_dir=1)

    return cv


# ==============================================================================
# 6. `fm-f18-crop-turnip-leek` — 순무·대파 텃밭 (48x32)
# ==============================================================================


def stamp_upright_leek_bunch(cv: PixelCanvas, pal: PaletteBank, cx: int, base_y: int, *, tall: int = 0) -> None:
    """
    Paint an upright Korean giant scallion / leek (`대파`) planted in hilled soil:
    Crisp snowy-white blanched lower stalk (`대파 흰 대`) + continuous V-fanning blue-green hollow blades!
    """
    out_dk = pal.c("foliage", 0)
    w_sh = pal.c("coolwhite", 2)
    w_md = pal.c("white", 5)
    w_hi = pal.c("white", 6)

    t1 = pal.c("teal", 1)
    t2 = pal.c("teal", 2)
    t3 = pal.c("teal", 3)
    t4 = pal.c("teal", 4)
    g4 = pal.c("green", 4)
    g5 = pal.c("green", 5)

    cv.row_span(cx - 2, base_y + 1, [pal.c("soil", 0), pal.c("soil", 3), pal.c("soil", 4), pal.c("soil", 2), pal.c("soil", 0)])
    cv.hline(cx - 1, cx + 1, base_y + 2, pal.c("soil", 0))

    for dy in range(0, 4):
        y = base_y - dy
        if dy == 3:
            cv.row_span(cx - 2, y, [out_dk, g5, w_hi, pal.c("midori", 6), out_dk])
        else:
            cv.row_span(cx - 2, y, [out_dk, w_hi, w_md, w_sh, out_dk])

    # Continuous upright center spear blade + V-fanning left/right tubular leaves (zero 1px gaps!)
    blades = [
        (cx, base_y - 4, t4), (cx - 1, base_y - 4, g4), (cx + 1, base_y - 4, t2),
        (cx, base_y - 5, t4), (cx - 1, base_y - 5, t3), (cx + 1, base_y - 5, t1),
        (cx, base_y - 6, g4), (cx, base_y - 7, t4), (cx, base_y - 8, g5),
        # Left arching tubular blade
        (cx - 2, base_y - 5, t4), (cx - 2, base_y - 6, g4),
        (cx - 3, base_y - 6, t3), (cx - 3, base_y - 7, g5), (cx - 4, base_y - 6, t2),
        # Right arching tubular blade
        (cx + 2, base_y - 5, t3), (cx + 2, base_y - 6, t4),
        (cx + 3, base_y - 6, t2), (cx + 3, base_y - 7, t3), (cx + 4, base_y - 6, t1),
    ]
    cv.plot_many(blades)
    if tall % 2 == 1:
        cv.put(cx, base_y - 8, t4)
        cv.put(cx, base_y - 9, g5)


def stamp_purple_white_turnip(cv: PixelCanvas, pal: PaletteBank, cx: int, cy: int) -> None:
    """
    Paint a plump globe turnip (`보라·흰 순무`, 7x6 bulb + crisp green rosette top):
    Smooth curved royal-violet upper crown (`pink[1..4]`/`rooftile[0..1]`) blending into a snowy white globe!
    """
    f0 = pal.c("foliage", 0)
    g2 = pal.c("green", 2)
    g4 = pal.c("green", 4)
    g5 = pal.c("green", 5)
    l3 = pal.c("lawn", 3)

    p_dk = pal.c("rooftile", 0)
    p_sh = pal.c("rooftile", 1)
    p_md = pal.c("pink", 1)
    p_lt = pal.c("pink", 2)
    p_hi = pal.c("pink", 3)
    p_sp = pal.c("pink", 4)
    p_bl = pal.c("pink", 5)

    w_dk = pal.c("stone", 1)
    w_sh = pal.c("white", 2)
    w_md = pal.c("white", 4)
    w_hi = pal.c("white", 6)

    cv.plot_many([
        (cx - 2, cy - 5, g4), (cx, cy - 6, g5), (cx + 2, cy - 5, l3),
        (cx - 3, cy - 4, l3), (cx - 1, cy - 5, g5), (cx, cy - 5, g4), (cx + 1, cy - 5, g2), (cx + 3, cy - 4, g2),
        (cx - 2, cy - 4, g4), (cx - 1, cy - 4, g2), (cx, cy - 4, g5), (cx + 1, cy - 4, f0),
    ])

    # Smooth spherical purple-top to white-belly gradient (curved downward along the 3/4 equator!)
    cv.row_span(cx - 2, cy - 3, [p_dk, p_sp, p_hi, p_lt, p_dk])
    cv.row_span(cx - 3, cy - 2, [p_dk, p_sp, p_hi, p_lt, p_md, p_sh, p_dk])
    cv.row_span(cx - 3, cy - 1, [p_dk, p_bl, p_sp, p_hi, p_lt, p_sh, p_dk])
    cv.row_span(cx - 3, cy, [w_dk, w_hi, w_hi, p_bl, w_md, w_sh, w_dk])
    cv.row_span(cx - 3, cy + 1, [pal.c("soil", 0), w_hi, w_hi, w_md, w_sh, w_dk, pal.c("soil", 0)])
    cv.row_span(cx - 2, cy + 2, [pal.c("soil", 0), pal.c("soil", 0), w_md, w_sh, pal.c("soil", 0)])


def build_turnip_leek(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(48, 32, pal)

    paint_two_furrowed_ridges(
        cv, pal, back_y0=7, back_y1=14, trough_y=15, front_y0=17, front_y1=29, seed=199, sandy=False
    )

    for idx, cx in enumerate((8, 16, 24, 32, 40)):
        stamp_upright_leek_bunch(cv, pal, cx, 12, tall=idx)

    for idx, cx in enumerate((9, 17, 25, 33, 40)):
        stamp_purple_white_turnip(cv, pal, cx, 23 + (idx % 2))

    return cv


# ==============================================================================
# Metadata, TemporaryDirectory Staging & `verify_sprite` Gate
# ==============================================================================


SPRITE_SPECS: list[tuple[dict, Callable[[PaletteBank], PixelCanvas]]] = [
    (
        {
            "id": "fm-f18-crop-cabbage-patch",
            "name": "통배추·양배추 밭",
            "type": "organic",
            "place": "ground",
            "w": 3,
            "h": 2,
            "tags": ["farm-valley", "farm", "crop", "cabbage", "napa", "vegetable"],
            "description": "촉촉하게 일군 두 줄 밭이랑 위로 청록 양배추와 흰 줄기 통배추 6포기가 로제트 잎을 겹겹이 펼친 통배추·양배추 밭.",
        },
        build_cabbage_patch,
    ),
    (
        {
            "id": "fm-f18-crop-carrot-radish",
            "name": "당근·알타리무 이랑",
            "type": "organic",
            "place": "ground",
            "w": 3,
            "h": 2,
            "tags": ["farm-valley", "farm", "crop", "carrot", "radish", "root-vegetable"],
            "description": "보슬보슬한 흙이랑 위로 깃털 같은 당근 잎과 주황 당근 어깨, 홍백 알타리무 밑동이 탐스럽게 고개를 내민 당근·알타리무 이랑.",
        },
        build_carrot_radish,
    ),
    (
        {
            "id": "fm-f18-crop-potato-ridges",
            "name": "감자 두둑 이랑",
            "type": "organic",
            "place": "ground",
            "w": 3,
            "h": 2,
            "tags": ["farm-valley", "farm", "crop", "potato", "tuber", "harvest"],
            "description": "높게 북주기를 한 황토 두둑 위로 하얀 감자꽃이 핀 짙은 감자 포기와 모퉁이에 갓 캐낸 황금빛 감자 더미가 놓인 감자 두둑 이랑.",
        },
        build_potato_ridges,
    ),
    (
        {
            "id": "fm-f18-crop-melon-patch",
            "name": "수박·멜론 덩굴밭",
            "type": "organic",
            "place": "ground",
            "w": 3,
            "h": 2,
            "tags": ["farm-valley", "farm", "crop", "watermelon", "melon", "vine"],
            "description": "황금 짚단 멀칭 위로 덩굴손이 뻗어나가며 선명한 줄무늬 수박과 그물 무늬 허니듀 멜론이 탐스럽게 익어가는 수박·멜론 덩굴밭.",
        },
        build_melon_patch,
    ),
    (
        {
            "id": "fm-f18-crop-rice-paddy-plot",
            "name": "황금 벼 논배미",
            "type": "organic",
            "place": "ground",
            "w": 3,
            "h": 2,
            "tags": ["farm-valley", "farm", "crop", "rice", "paddy", "grain"],
            "description": "풀 돋은 흙 논두렁과 나무 물꼬 안쪽으로 하늘빛이 비치는 얕은 논물 위로 황금빛 벼 이삭이 고개 숙인 황금 벼 논배미.",
        },
        build_rice_paddy_plot,
    ),
    (
        {
            "id": "fm-f18-crop-turnip-leek",
            "name": "순무·대파 텃밭",
            "type": "organic",
            "place": "ground",
            "w": 3,
            "h": 2,
            "tags": ["farm-valley", "farm", "crop", "turnip", "leek", "scallion"],
            "description": "단정하게 가꾼 텃밭 두둑에 빳빳하게 솟은 청록·순백 대파 줄기와 보랏빛 어깨의 둥근 흰 순무가 나란히 자라는 순무·대파 텃밭.",
        },
        build_turnip_leek,
    ),
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate V06 farm-valley field & paddy crops B.")
    parser.add_argument("--out-dir", type=Path, default=PIECES_DIR, help="Destination 1x pieces directory")
    parser.add_argument("--meta-path", type=Path, default=META_PATH, help="Destination metadata JSON path")
    args = parser.parse_args()

    pal = PaletteBank(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    args.meta_path.parent.mkdir(parents=True, exist_ok=True)

    meta_entries: list[dict] = []

    with tempfile.TemporaryDirectory(prefix="ogv2_v06_farm_crops_b_") as tmp:
        stage_dir = Path(tmp)
        print(f"Staging 6 V06 Farm-Valley crop sprites in {stage_dir} ...")

        for meta, builder_fn in SPRITE_SPECS:
            sid = meta["id"]
            fname = f"{sid}.png"
            exp_w, exp_h = int(meta["w"]) * 16, int(meta["h"]) * 16

            canvas = builder_fn(pal)
            if (canvas.w, canvas.h) != (exp_w, exp_h):
                raise AssertionError(f"{fname}: canvas {(canvas.w, canvas.h)} != {(exp_w, exp_h)}")

            staged_png = stage_dir / fname
            canvas.to_image().save(staged_png, format="PNG")

            report = verify_sprite(
                staged_png,
                allowed_rgb,
                forbid_pure_black=True,
                urban_class=meta.get("urbanClass"),
            )
            if (
                not report.ok
                or report.palette_violations != 0
                or report.alpha_violations != 0
                or report.pure_black_pixels != 0
                or (report.width, report.height) != (exp_w, exp_h)
            ):
                raise AssertionError(f"{fname} FAILED verify_sprite: {report}")

            dest_png = args.out_dir / fname
            shutil.copy2(staged_png, dest_png)
            meta_entries.append(dict(meta))

            print(
                f"  [PASS] {fname:36s} {report.width:2d}x{report.height:<2d} "
                f"opaque={report.opaque_pixels:4d} colors={report.unique_colors:2d} "
                f"pv={report.palette_violations} av={report.alpha_violations} "
                f"#000000={report.pure_black_pixels}"
            )

        staged_meta = stage_dir / "meta_v06.json"
        staged_meta.write_text(
            json.dumps(meta_entries, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        shutil.copy2(staged_meta, args.meta_path)
        print(f"Wrote metadata -> {args.meta_path} ({len(meta_entries)} items)")


if __name__ == "__main__":
    main()
