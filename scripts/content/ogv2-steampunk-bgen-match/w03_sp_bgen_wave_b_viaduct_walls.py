#!/usr/bin/env python3
"""Steampunk Viaduct, Platform, Retaining Wall & Gear Gate Modules — Wave B (`ogv2-bgen-wave-b`).

Authors 15 bespoke 3/4 top-down Victorian Steampunk structural modules locked 100%
to `harness/building-gen/palettes/fable-city.json` (`pv=0, av=0, pb=0`), matching the
exact kiln-brick, weathered basalt ashlar, riveted dark gunmetal, oxidized verdigris,
deep muted sage ivy, and daytime reflective `glass` visual bible of:
  - `scripts/content/bgen-steampunk-v2/w02_sp_industrial_bgen.py`
  - `scripts/content/ogv2-steampunk-bgen-match/w01_sp_bgen_hero_props.py`
  - `scripts/content/ogv2-steampunk-bgen-match/w02_sp_bgen_wave_a_props.py`

Strict Wave-B seam & palette invariants:
  - `yellow + orange + straw == 0.00%` (<= 0.5% hard gate; unlit daytime `glass` lanterns)
  - `aged bronze (cha) <= 6.0%` across every piece
  - Exact horizontal datum lock across all 5 Viaduct modules (`y=0..11` basalt cornice,
    `y=12..91` Victorian kiln-brick spandrel, `y=92..127` heavy basalt ashlar plinth)
  - Exact horizontal datum lock across Station Platform (`4x2` curb + `3x2` stairs)
  - Exact horizontal datum lock across all Retaining/Factory Walls (`4x3`, `1x3`) and
    bottom-aligned `4x4` Iron Gear Gate
  - 100% transparent walkable openings on `viaduct-arch-passage` (`x=32..95, y=36..127`)
    and `iron-gear-gate` (`x=16..47, y=24..63`)

QA review deliverables only (no bake into `public/assets/...`):
  - Pieces:   `tiledata/steampunk-city/ogv2-bgen-wave-b/pieces/*.png` (15 PNGs)
  - Manifest: `tiledata/steampunk-city/ogv2-bgen-wave-b/manifest.json`
  - QA Sheet: `tiledata/steampunk-city/ogv2-bgen-wave-b/qa/qa-sheet-wave-b.png` (2x scale)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any, Callable

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[3]
BGEN_ROOT = REPO_ROOT / "harness" / "building-gen"
OGV2_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for _p in (BGEN_ROOT, OGV2_ROOT):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from building_gen.palette import LoadedPalette as BgenLoadedPalette
from building_gen.palette import load_palette as load_bgen_palette
from objectgen_v2.palette import TILE_SIZE, load_palette, verify_sprite

PALETTE_PATH = BGEN_ROOT / "palettes" / "fable-city.json"
PALETTE_REL = "../../../harness/building-gen/palettes/fable-city.json"
OUT_ROOT = REPO_ROOT / "tiledata" / "steampunk-city" / "ogv2-bgen-wave-b"
PIECES_DIR = OUT_ROOT / "pieces"
QA_DIR = OUT_ROOT / "qa"
QA_SHEET_PATH = QA_DIR / "qa-sheet-wave-b.png"
MANIFEST_PATH = OUT_ROOT / "manifest.json"

RGB = tuple[int, int, int]


def _h2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class Canvas:
    """Deterministic RGBA pixel buffer strictly locked to `fable-city.json`."""

    def __init__(self, tw: int, th: int, pal: BgenLoadedPalette) -> None:
        self.tw = tw
        self.th = th
        self.w = tw * TILE_SIZE
        self.h = th * TILE_SIZE
        self.pal = pal
        self.r = pal.ramps
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def c(self, ramp: str, idx: int) -> RGB:
        arr = self.r[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            px = self.buf[y, x]
            return (int(px[0]), int(px[1]), int(px[2]), int(px[3]))
        return (0, 0, 0, 0)

    def is_opaque(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h and int(self.buf[y, x, 3]) == 255

    def px(self, x: int, y: int, rgb: RGB | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if rgb is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = (rgb[0], rgb[1], rgb[2], 255)

    def px_under(self, x: int, y: int, rgb: RGB) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and int(self.buf[y, x, 3]) == 0:
            self.buf[y, x] = (rgb[0], rgb[1], rgb[2], 255)

    def rect(self, x0: int, y0: int, x1: int, y1: int, rgb: RGB | None) -> None:
        xa, xb = max(0, x0), min(self.w - 1, x1)
        ya, yb = max(0, y0), min(self.h - 1, y1)
        if xa > xb or ya > yb:
            return
        if rgb is None:
            self.buf[ya : yb + 1, xa : xb + 1] = (0, 0, 0, 0)
        else:
            self.buf[ya : yb + 1, xa : xb + 1] = (rgb[0], rgb[1], rgb[2], 255)

    def stroke_rect(self, x0: int, y0: int, x1: int, y1: int, rgb: RGB) -> None:
        self.hline(x0, x1, y0, rgb)
        self.hline(x0, x1, y1, rgb)
        self.vline(x0, y0, y1, rgb)
        self.vline(x1, y0, y1, rgb)

    def hline(self, x0: int, x1: int, y: int, rgb: RGB | None) -> None:
        self.rect(x0, y, x1, y, rgb)

    def vline(self, x: int, y0: int, y1: int, rgb: RGB | None) -> None:
        self.rect(x, y0, x, y1, rgb)

    def line(self, x0: int, y0: int, x1: int, y1: int, rgb: RGB, thickness: int = 1) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            x = int(round(x0 + (x1 - x0) * t))
            y = int(round(y0 + (y1 - y0) * t))
            if thickness <= 1:
                self.px(x, y, rgb)
            else:
                r = thickness // 2
                self.rect(x - r, y - r, x + (thickness - 1 - r), y + (thickness - 1 - r), rgb)

    def disc(self, cx: float, cy: float, rx: float, ry: float, rgb: RGB) -> None:
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, rgb)

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


# ===========================================================================
# Unified `sp-bgen` Material Shaders (Kiln-Brick, Basalt, Gunmetal, Sage Ivy)
# ===========================================================================


def kiln_brick_px(
    cv: Canvas,
    x: int,
    y: int,
    *,
    y_origin: int = 12,
    seamless_w: int | None = None,
    soot_top_rows: int = 2,
    damp_bot_y: int | None = None,
    seed: int = 37,
) -> RGB:
    """Deep weathered Victorian soot-kiln clinker & oxblood brick (`cha`-free so `cha` stays < 4%).

    Matches `foundry_kiln_brick_px` in `w02_sp_industrial_bgen.py` using `brick[0..4]`,
    `aka[1..4]`, `soil[1..3]`, `cedar[1..2]`, and `pavement[1..2]` mortar.
    100% seamless across ANY 16px-multiple module boundary when `seamless_w` is given.
    """
    br = cv.r["brick"]
    ak = cv.r["aka"]
    sl = cv.r["soil"]
    cd = cv.r["cedar"]
    pv = cv.r["pavement"]
    kr = cv.r["kuro"]

    ry = y - y_origin
    course = ry // 4
    cy = ry % 4
    off = (course % 2) * 8
    bx = (x + off) % 16

    # Horizontal soot-lime mortar bed
    if cy == 3:
        if ry < soot_top_rows or (damp_bot_y is not None and y >= damp_bot_y):
            return kr[1] if (x % 3 != 0) else sl[0]
        return pv[1] if ((x % 16) + course) % 3 == 0 else sl[1]

    # Vertical Flemish-bond mortar joints (10px stretcher 0..9 | joint 10 | 4px header 11..14 | joint 15)
    if bx in (10, 15):
        if ry < soot_top_rows or (damp_bot_y is not None and y >= damp_bot_y):
            return sl[0]
        return sl[1] if cy > 0 else pv[1]

    is_header = bx >= 11
    # Cross-module boundary lock: when course % 2 == 1 (off=8), stretcher bx=0..9 straddles x=w-1 | x=0!
    if seamless_w is not None and (course % 2 == 1) and not is_header and (x < 4 or x >= seamless_w - 8):
        b_id = 9999
    elif seamless_w is not None and (x == 0 or x == seamless_w - 1):
        b_id = 8888 + (1 if is_header else 0)
    else:
        b_id = ((x + off) // 16) * 2 + (1 if is_header else 0)

    h = _h2(b_id, course, seed)

    if is_header:
        pick_h = h % 4
        base = (sl[2], br[1], cd[1], ak[2])[pick_h]
        hi = (sl[3], br[2], cd[2], ak[3])[pick_h]
        sh = (sl[1], br[0], sl[1], ak[1])[pick_h]
    else:
        pick = h % 7
        base = (br[2], sl[2], ak[2], br[3], cd[1], br[1], ak[3])[pick]
        hi = (br[3], sl[3], ak[3], br[4], cd[2], br[2], ak[4])[pick]
        sh = (br[1], sl[1], ak[1], br[2], sl[1], br[0], ak[2])[pick]

    if ry < soot_top_rows:
        return br[0] if cy == 2 else (sl[1] if h % 2 == 0 else br[1])
    if damp_bot_y is not None and y >= damp_bot_y:
        return sh if cy > 0 else base
    if cy == 0:
        return hi
    if cy == 2 and (h % 3 == 0 or bx in (9, 14)):
        return sh
    return base


def basalt_ashlar_px(
    cv: Canvas,
    x: int,
    y: int,
    *,
    y_origin: int = 0,
    course_h: int = 5,
    tone: int = 0,
    seamless_w: int | None = None,
    seed: int = 43,
) -> RGB:
    """Heavy dressed Victorian basalt & Portland ashlar masonry shader (16px-periodic seamless)."""
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    asph = cv.r["asphalt"]
    kr = cv.r["kuro"]

    ry = y - y_origin
    course = ry // course_h
    cy = ry % course_h
    off = (course % 2) * 8
    bx = (x + off) % 16

    # Horizontal & vertical ashlar joints
    if cy == course_h - 1 or bx == 15:
        return kr[1] if tone < 0 else (pv[1] if tone == 0 else pv[2])

    if seamless_w is not None and (course % 2 == 1) and (x < 8 or x >= seamless_w - 8):
        blk_id = 7777
    else:
        blk_id = (x + off) // 16
    h = _h2(blk_id, course, seed)

    if tone > 0:
        if cy == 0:
            return cn[5] if h % 2 == 0 else stone[5]
        return stone[4] if (h + bx) % 3 != 0 else cn[4]

    if tone == 0:
        if cy == 0:
            return stone[4] if h % 2 == 0 else pv[4]
        if cy == course_h - 2 and h % 3 == 0:
            return pv[2]
        return (pv[3], stone[3], cn[3], asph[4])[h % 4]

    # Shaded / lower basalt plinth tone < 0
    if cy == 0:
        return pv[3] if h % 2 == 0 else stone[3]
    return (pv[2], asph[2], pv[1], asph[3])[h % 4]


def gunmetal_plate_px(cv: Canvas, x: int, y: int, tone: int = 0, seed: int = 17) -> RGB:
    """Riveted dark gunmetal ironwork shader matching `w01_sp_bgen_hero_props.py`."""
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    h = _h2(x // 3, y // 3, seed)
    seam = (x % 8 == 0) or (y % 6 == 5)
    if tone >= 2:
        return st[5] if (x + h) % 3 != 0 else ib[5]
    if tone == 1:
        if seam:
            return st[2]
        return st[4] if (h + x) % 2 == 0 else ib[4]
    if tone == 0:
        if seam:
            return kr[2]
        return st[3] if (h + y) % 3 != 0 else ib[3]
    if seam:
        return kr[1]
    return st[1] if (h + x) % 2 == 0 else kr[2]


def anthracite_coal_px(cv: Canvas, x: int, y: int, lit: float, seed: int = 61) -> RGB:
    """Organic faceted anthracite coal shader matching `w02_sp_bgen_wave_a_props.py`."""
    kr = cv.r["kuro"]
    asph = cv.r["asphalt"]
    st = cv.r["steel"]
    ib = cv.r["ibushi"]

    gx0 = x // 5
    gy0 = y // 4
    best_d1 = 999.0
    best_d2 = 999.0
    best_h = 0
    best_dx = 0.0
    best_dy = 0.0
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            cx_i = gx0 + ox
            cy_i = gy0 + oy
            ch_hash = _h2(cx_i, cy_i, seed)
            px_c = cx_i * 5 + (ch_hash % 5)
            py_c = cy_i * 4 + ((ch_hash >> 3) % 4)
            dx = x - px_c
            dy = (y - py_c) * 1.15
            d2 = dx * dx + dy * dy
            if d2 < best_d1:
                best_d2 = best_d1
                best_d1 = d2
                best_h = ch_hash
                best_dx = dx
                best_dy = dy
            elif d2 < best_d2:
                best_d2 = d2

    edge_gap = math.sqrt(max(0.0, best_d2)) - math.sqrt(max(0.0, best_d1))
    if edge_gap < 0.75:
        return kr[0] if lit < 0.35 else kr[1]

    facet_tilt = -0.35 * best_dx - 0.45 * best_dy + (((best_h >> 6) % 5) - 2) * 0.08
    f_lit = lit + facet_tilt

    if f_lit > 0.68 and (best_h % 4 != 0):
        return st[4] if (best_h % 3 == 0) else ib[3]
    if f_lit > 0.36:
        return st[3] if (best_h % 2 == 0) else asph[3]
    if f_lit > 0.05:
        return st[2] if (best_h % 3 == 0) else kr[2]
    if f_lit > -0.25:
        return asph[1] if (best_h % 2 == 0) else kr[1]
    return kr[0]


def paint_daytime_glass(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Strictly daytime cool sky-reflective glass (`glass[1..6]`) — ZERO yellow/orange glare."""
    gl = cv.r["glass"]
    kr = cv.r["kuro"]
    h = max(1, y1 - y0 + 1)
    for y in range(y0, y1 + 1):
        ry_frac = (y - y0) / max(1, h - 1)
        for x in range(x0, x1 + 1):
            diag = (x - x0) + (y - y0)
            if (x - x0) == 0 and (y - y0) <= 1:
                col = gl[6]
            elif diag in (1, 2) and ry_frac < 0.65:
                col = gl[5]
            elif ry_frac < 0.38:
                col = gl[4] if (x + y) % 2 == 0 else gl[3]
            elif ry_frac < 0.72:
                col = gl[3] if diag == 3 else gl[2]
            else:
                col = gl[1] if (x + y) % 2 == 0 else kr[1]
            cv.px(x, y, col)


def paint_daytime_lantern(
    cv: Canvas,
    cx: int,
    cy: int,
    *,
    pedestal: bool = False,
    compact: bool = False,
) -> None:
    """Unlit daytime Victorian cast-iron hexagonal lantern with cool reflective `glass`."""
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    ch = cv.r["cha"]

    if compact:
        # Compact sconce / small pier lantern (7px wide x 11px tall)
        cv.px(cx, cy - 5, ch[4])
        cv.hline(cx - 1, cx + 1, cy - 4, tl[2])
        cv.hline(cx - 3, cx + 3, cy - 3, kr[1])
        cv.hline(cx - 2, cx + 2, cy - 2, st[4])
        paint_daytime_glass(cv, cx - 2, cy - 1, cx + 2, cy + 2)
        cv.vline(cx - 3, cy - 1, cy + 2, kr[1])
        cv.vline(cx + 3, cy - 1, cy + 2, kr[1])
        cv.vline(cx, cy - 1, cy + 2, st[2])
        cv.hline(cx - 2, cx + 2, cy + 3, kr[1])
        cv.hline(cx - 1, cx + 1, cy + 4, st[3])
        if pedestal:
            cv.rect(cx - 2, cy + 5, cx + 2, cy + 6, kr[1])
            cv.hline(cx - 1, cx + 1, cy + 5, st[4])
        else:
            cv.px(cx, cy + 5, kr[1])
        return

    # Full Victorian hexagonal wall/pier lantern (9px wide x 14px tall)
    cv.px(cx, cy - 7, ch[5])
    cv.hline(cx - 1, cx + 1, cy - 6, tl[3])
    cv.hline(cx - 2, cx + 2, cy - 5, tl[2])
    cv.hline(cx - 4, cx + 4, cy - 4, kr[1])
    cv.hline(cx - 3, cx + 3, cy - 3, st[4])
    paint_daytime_glass(cv, cx - 2, cy - 2, cx + 2, cy + 2)
    for ly in range(cy - 2, cy + 3):
        cv.px(cx - 3, ly, kr[1])
        cv.px(cx + 3, ly, kr[1])
    cv.vline(cx, cy - 2, cy + 2, st[2])  # iron cage mullion
    cv.hline(cx - 3, cx + 3, cy + 3, kr[1])
    cv.hline(cx - 2, cx + 2, cy + 4, ib[3])
    if pedestal:
        cv.rect(cx - 2, cy + 5, cx + 2, cy + 6, kr[1])
        cv.hline(cx - 1, cx + 1, cy + 5, st[4])
        cv.rect(cx - 3, cy + 6, cx + 3, cy + 7, kr[1])
        cv.hline(cx - 2, cx + 2, cy + 6, st[3])
    else:
        # Wrought-iron wall scroll bracket
        cv.vline(cx, cy + 5, cy + 6, kr[1])
        cv.px(cx, cy + 5, st[3])
        cv.hline(cx - 1, cx + 1, cy + 7, kr[1])


def paint_sage_ivy_vine(
    cv: Canvas,
    cx: int,
    y_start: int,
    y_end: int,
    *,
    max_half_w: int = 6,
    x_min: int = 2,
    x_max: int | None = None,
    seed: int = 19,
) -> None:
    """Cascading or creeping deep muted forest/sage ivy (`midori`, `teal`, dark `foliage[0..1]`).

    Strictly avoids bright lime (`foliage[4..6]` / `green[4..5]`) and keeps `[x_min, x_max]` bounds
    so outer tile-seam columns remain 100% untouched.
    """
    fl = cv.r["foliage"]
    md = cv.r["midori"]
    tl = cv.r["teal"]
    wd = cv.r["wood"]
    kr = cv.r["kuro"]

    xb_hi = (cv.w - 3) if x_max is None else x_max
    y_lo, y_hi = min(y_start, y_end), max(y_start, y_end)
    span = max(1, y_hi - y_lo)
    hanging = y_start < y_end

    # Woody dark vine stem trace first
    for y in range(y_lo, y_hi + 1):
        t = (y - y_lo) / span
        sway = math.sin(y * 0.19 + seed * 1.3) * 2.2
        sx = max(x_min, min(xb_hi, int(round(cx + sway))))
        cv.px(sx, y, wd[1] if y % 2 == 0 else fl[0])

    clusters: list[tuple[int, int, int]] = []
    for y in range(y_lo, y_hi + 1, 2):
        t = (y - y_lo) / span
        taper = (1.0 - 0.68 * t) if hanging else (0.32 + 0.68 * t)
        sway = math.sin(y * 0.19 + seed * 1.3) * 2.0
        hw = max(1, int(round(max_half_w * taper)))
        for dx in range(-hw, hw + 1, 2):
            n = _h2(cx + dx, y, seed) % 10
            if abs(dx) == hw and n < 4:
                continue
            lx = int(round(cx + sway + dx))
            if x_min <= lx <= xb_hi - 1:
                clusters.append((lx, y, n))

    # 1) Deep under-leaf contact shadow on brick/stone
    for lx, ly, _ in clusters:
        for oy in range(2):
            for ox in range(2):
                tx, ty = lx + ox + 1, ly + oy + 1
                if x_min <= tx <= xb_hi and 0 <= ty < cv.h:
                    cv.px(tx, ty, kr[0] if (ox == 1 and oy == 1) else fl[0])

    # 2) Muted dark-forest & sage leaf clusters (`md[1..4]`, `tl[1..3]`)
    for lx, ly, n in clusters:
        for oy in range(2):
            for ox in range(2):
                tx, ty = lx + ox, ly + oy
                if not (x_min <= tx <= xb_hi and 0 <= ty < cv.h):
                    continue
                if ox == 0 and oy == 0:
                    col = md[4] if (n >= 6) else (tl[3] if n >= 4 else md[3])
                elif ox + oy == 1:
                    col = md[3] if (n % 2 == 0) else tl[2]
                else:
                    col = md[1] if (n % 2 == 0) else fl[1]
                cv.px(tx, ty, col)

    # 3) Sparse top-left sage-verdigris specular leaf tips (`md[5]`, `tl[4]`)
    for lx, ly, n in clusters:
        if n >= 7 and x_min <= lx <= xb_hi:
            cv.px(lx, ly, md[5] if (n == 7 or n == 8) else tl[4])


def paint_basalt_diamond_medallion(cv: Canvas, cx: int, cy: int, r: int = 5) -> None:
    """Carved dressed-basalt & gunmetal spandrel diamond medallion."""
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    st = cv.r["steel"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]

    for dy in range(-r - 1, r + 2):
        for dx in range(-r - 1, r + 2):
            md_dist = abs(dx) + abs(dy)
            x, y = cx + dx, cy + dy
            if md_dist == r + 1:
                if dx >= 0 or dy >= 0:
                    cv.px(x, y, kr[1])
            elif md_dist == r:
                cv.px(x, y, cn[5] if (dx + dy < 0) else pv[1])
            elif md_dist == r - 1:
                cv.px(x, y, stone[4] if (dx + dy <= 0) else pv[2])
            elif md_dist == r - 2:
                cv.px(x, y, st[2] if (dx + dy < 0) else kr[2])
            elif md_dist <= 1:
                if dx == 0 and dy == 0:
                    cv.px(x, y, ch[4])
                else:
                    cv.px(x, y, st[4] if (dx + dy <= 0) else st[2])
            else:
                cv.px(x, y, pv[3])


def paint_flanged_pipe_v(
    cv: Canvas,
    x_left: int,
    y0: int,
    y1: int,
    *,
    thick: int = 5,
    verdigris: bool = False,
    flange_every: int = 14,
) -> None:
    """Vertical cylindrical riveted gunmetal or oxidized-verdigris pipe with bolted flanges."""
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    ch = cv.r["cha"]

    ya, yb = min(y0, y1), max(y0, y1)
    if verdigris:
        prof = [kr[1], md[4], tl[4], md[3], tl[1], kr[1]][:thick]
        prof[-1] = kr[1]
    else:
        prof = [kr[1], st[5], ib[4], st[3], st[1], kr[1]][:thick]
        prof[-1] = kr[1]

    for dx, col in enumerate(prof):
        cv.vline(x_left + dx, ya, yb, col)

    for fy in range(ya + 5, yb - 3, flange_every):
        cv.hline(x_left - 1, x_left + thick, fy, st[4] if not verdigris else md[4])
        cv.hline(x_left - 1, x_left + thick, fy + 1, kr[1])
        cv.px(x_left + 1, fy, ch[4])


def paint_flanged_pipe_h(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    *,
    thick: int = 5,
    verdigris: bool = False,
    flange_every: int = 12,
) -> None:
    """Horizontal cylindrical riveted gunmetal or oxidized-verdigris pipe."""
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    ch = cv.r["cha"]

    xa, xb = min(x0, x1), max(x0, x1)
    if verdigris:
        prof = [kr[1], md[4], tl[4], md[2], kr[1]][:thick]
        prof[-1] = kr[1]
    else:
        prof = [kr[1], st[5], ib[4], st[2], kr[1]][:thick]
        prof[-1] = kr[1]

    for dy, col in enumerate(prof):
        cv.hline(xa, xb, y_top + dy, col)

    for fx in range(xa + 5, xb - 2, flange_every):
        cv.vline(fx, y_top - 1, y_top + thick, st[4] if not verdigris else md[4])
        cv.vline(fx + 1, y_top - 1, y_top + thick, kr[1])
        cv.px(fx, y_top + 1, ch[4])


def paint_3d_crate(
    cv: Canvas,
    x0: int,
    y0: int,
    fw: int,
    fh: int,
    depth: int = 3,
    *,
    dark_oak: bool = False,
    seed: int = 77,
) -> None:
    """3/4 top-down timber-framed dark oak / cedar cargo crate with riveted iron corner straps."""
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    cd = cv.r["cedar"]
    st = cv.r["steel"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]

    # 1) 3/4 Top plane (projects up-right by `depth` rows)
    for step in range(depth, 0, -1):
        ty = y0 - step
        sx = step // 2
        tx0 = x0 + sx
        tx1 = x0 + fw - 1 + sx
        for x in range(tx0, tx1 + 1):
            if step == depth or x in (tx0, tx1):
                col = dw[0]
            elif x - tx0 in (1, fw - 2):
                col = st[3]
            else:
                col = (wd[4] if dark_oak else cd[3]) if ((x + step + seed) % 3 != 0) else wd[3]
            cv.px(x, ty, col)

    # 2) Right side depth cheek
    for y in range(y0, y0 + fh):
        for s in range(1, depth // 2 + 2):
            rx = x0 + fw - 1 + s
            ry = y - s + 1
            if ry < y0 - depth:
                continue
            if s == depth // 2 + 1 or y == y0 + fh - 1:
                cv.px(rx, ry, dw[0])
            else:
                cv.px(rx, ry, dw[2] if dark_oak else wd[2])

    # 3) Front planked face with iron corner brackets & diagonal brace
    cv.rect(x0, y0, x0 + fw - 1, y0 + fh - 1, dw[0])
    body_hi = wd[4] if dark_oak else cd[3]
    body_mid = wd[3] if dark_oak else cd[2]
    body_sh = dw[2] if dark_oak else wd[2]
    for y in range(y0 + 1, y0 + fh - 1):
        for x in range(x0 + 1, x0 + fw - 1):
            if x in (x0 + 1, x0 + fw - 2) or y in (y0 + 1, y0 + fh - 2):
                col = body_hi if (x == x0 + 1 or y == y0 + 1) else body_sh
            elif (y - y0) % 3 == 0:
                col = dw[1]
            else:
                col = body_mid if ((x + y + seed) % 4 != 0) else body_sh
            cv.px(x, y, col)
    cv.line(x0 + 2, y0 + fh - 3, x0 + fw - 3, y0 + 2, body_hi)

    # Riveted gunmetal corner L-straps
    for cx_c in (x0, x0 + fw - 2):
        for cy_c in (y0, y0 + fh - 2):
            cv.rect(cx_c, cy_c, cx_c + 1, cy_c + 1, st[2])
    cv.px(x0 + 1, y0 + 1, ch[4])


# ===========================================================================
# FAMILY 1: 8-Tile-Tall Seamless Railway Viaduct Datum (`h = 128px`)
#   - y = 0..11  : Top Basalt Cornice Coping & Riveted Iron Tie-Course
#   - y = 12..91 : Deep Weathered Victorian Kiln-Brick Spandrel
#   - y = 92..127: Heavy Basalt Ashlar Plinth & Riveted Cast-Iron Base
# ===========================================================================


def paint_viaduct_datum_wall(cv: Canvas, seed: int = 37) -> None:
    """Draws the mandatory 100% horizontally seamless 128px viaduct wall across `x=0..w-1`."""
    w = cv.w
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    asph = cv.r["asphalt"]
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]

    # 1) TOP BASALT CORNICE COPING (`y = 0..11`) — strictly 16px-periodic in `x`
    for x in range(w):
        xm = x % 16
        h_top = _h2(xm // 4, 1, 71)
        # y=0..2: 3/4 Top Parapet Basalt Coping Slab
        cv.px(x, 0, kr[1])
        cv.px(x, 1, pv[2] if xm == 7 else (cn[5] if xm in (1, 2, 9, 10) else stone[5]))
        cv.px(x, 2, pv[1] if xm == 7 else (stone[4] if h_top % 2 == 0 else pv[4]))
        # y=3..7: Dressed Weathered Basalt Parapet Course + Gunmetal Tie-Plate Boss at xm==3
        cv.px(x, 3, kr[1])
        for y in range(4, 8):
            if xm == 15:
                col = pv[1]
            elif y == 4:
                col = pv[4] if xm != 0 else stone[4]
            elif y == 7:
                col = asph[1]
            else:
                col = pv[3] if ((xm + y) % 3 != 0) else asph[3]
            cv.px(x, y, col)
        if xm in (3, 4):
            cv.rect(x, 5, x, 6, st[2])
        if xm == 3:
            cv.px(x, 5, st[5])

        # y=8..11: Projecting Oversailing Basalt & Gunmetal Stringcourse Cornice
        cv.px(x, 8, cn[5] if xm not in (7, 15) else stone[4])
        cv.px(x, 9, stone[4] if xm % 8 != 7 else pv[2])
        # Corbel dentils every 8px (xm in (2, 3, 10, 11))
        is_dentil = xm in (2, 3, 10, 11)
        cv.px(x, 10, pv[3] if is_dentil else asph[2])
        cv.px(x, 11, pv[1] if is_dentil else kr[1])

    # 2) WEATHERED VICTORIAN KILN-BRICK SPANDREL (`y = 12..91`) — 100% seamless across `x=w-1 | x=0`
    for y in range(12, 92):
        for x in range(w):
            cv.px(
                x,
                y,
                kiln_brick_px(
                    cv,
                    x,
                    y,
                    y_origin=12,
                    seamless_w=w,
                    soot_top_rows=3,
                    damp_bot_y=89,
                    seed=seed,
                ),
            )

    # 3) HEAVY BASALT ASHLAR PLINTH / BASE (`y = 92..127`) — strictly 16px-periodic in `x`
    for x in range(w):
        xm = x % 16
        # y=92..94: Projecting Upper Basalt Belt Molding
        cv.px(x, 92, cn[5] if xm != 11 else stone[3])
        cv.px(x, 93, stone[4] if xm != 11 else pv[2])
        cv.px(x, 94, kr[1])

        # y=95..119: 5 Heavy Courses of Dressed Basalt Ashlar Masonry (5px per course)
        for y in range(95, 120):
            tone = 0 if y < 110 else -1
            cv.px(
                x,
                y,
                basalt_ashlar_px(
                    cv,
                    x,
                    y,
                    y_origin=95,
                    course_h=5,
                    tone=tone,
                    seamless_w=w,
                    seed=109,
                ),
            )

        # y=120..127: Monumental Chamfered Basalt & Riveted Gunmetal Foot Plinth
        cv.px(x, 120, st[4] if xm % 4 != 0 else ib[3])
        cv.px(x, 121, st[2])
        joint_b = ((xm + 4) % 16 == 0)
        for y in range(122, 126):
            if joint_b:
                col = kr[1]
            elif y == 122:
                col = pv[3] if xm % 2 == 0 else asph[3]
            elif y <= 124:
                col = pv[2] if (xm + y) % 3 != 0 else asph[2]
            else:
                col = asph[1]
            cv.px(x, y, col)
        if xm == 8:
            cv.px(x, 123, ch[4])  # restrained aged-bronze plinth anchor bolt
        cv.px(x, 126, asph[1] if xm % 2 == 0 else kr[1])
        cv.px(x, 127, kr[0])


def restore_viaduct_seam_columns(cv: Canvas, cols: tuple[int, ...] = (0, -1), seed: int = 37) -> None:
    """Restores exact datum pixels on outer seam columns (`x=0`, `x=w-1`) after local details."""
    ref = Canvas(cv.tw, cv.th, cv.pal)
    paint_viaduct_datum_wall(ref, seed=seed)
    for c_idx in cols:
        rx = (cv.w + c_idx) if c_idx < 0 else c_idx
        if 0 <= rx < cv.w:
            cv.buf[:, rx, :] = ref.buf[:, rx, :]


def paint_segmental_voussoir_arch(
    cv: Canvas,
    cx: float,
    x_inner_l: int,
    x_inner_r: int,
    y_crown_inner: float,
    y_spring: int,
    ring_thick: float = 9.0,
    jamb_w: int = 9,
    jamb_bot_y: int = 119,
    keystone_top_y: int = 12,
) -> Callable[[int, int], bool]:
    """Draws a true elliptical Victorian basalt voussoir + riveted gunmetal rib arch & jamb piers.

    Inner ellipse `(rx_in = half_span, ry_in = y_spring - y_crown_inner)` and outer ellipse
    `(rx_out = half_span + jamb_w, ry_out = ry_in + ring_thick)` share center `(cx, y_spring)`,
    landing with vertical tangents 100% flush onto the jamb piers (`lx0..lx1` and `rx0..rx1`)
    with ZERO protruding corner ears.
    """
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    asph = cv.r["asphalt"]
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]

    rx_in = 0.5 * (x_inner_r - x_inner_l) + 0.5
    ry_in = max(4.0, float(y_spring) - y_crown_inner)
    rx_out = rx_in + float(jamb_w)
    ry_out = ry_in + float(ring_thick)

    def is_inside(px: int, py: int) -> bool:
        if px < x_inner_l or px > x_inner_r:
            return False
        if py >= y_spring:
            return True
        nx = (float(px) - cx) / rx_in
        ny = (float(py) - float(y_spring)) / ry_in
        return (nx * nx + ny * ny) < 0.985

    # 1) Vertical Dressed-Basalt Jamb Piers (`x_inner_l - jamb_w .. x_inner_l - 1` and `x_inner_r + 1 .. x_inner_r + jamb_w`)
    lx0, lx1 = x_inner_l - jamb_w, x_inner_l - 1
    rx0, rx1 = x_inner_r + 1, x_inner_r + jamb_w
    for jx0, jx1, is_left_jamb in ((lx0, lx1, True), (rx0, rx1, False)):
        # Projecting basalt impost capital at y_spring .. y_spring + 3
        cv.rect(jx0 - 1, y_spring - 1, jx1 + 1, y_spring - 1, kr[1])
        cv.rect(jx0 - 1, y_spring, jx1 + 1, y_spring + 1, cn[5] if is_left_jamb else stone[5])
        cv.rect(jx0 - 1, y_spring + 2, jx1 + 1, y_spring + 2, pv[3])
        cv.rect(jx0 - 1, y_spring + 3, jx1 + 1, y_spring + 3, kr[1])

        # Coursed heavy basalt quoined jamb blocks down to jamb_bot_y
        for y in range(y_spring + 4, jamb_bot_y + 1):
            blk = (y - (y_spring + 4)) // 6
            by = (y - (y_spring + 4)) % 6
            outer_dent = 0 if (blk % 2 == 0) else 2
            xa = (jx0 + outer_dent) if is_left_jamb else jx0
            xb = jx1 if is_left_jamb else (jx1 - outer_dent)
            for x in range(xa, xb + 1):
                if x in (xa, xb):
                    col = kr[1] if (x == xb) else (stone[4] if is_left_jamb else st[3])
                elif by == 5:
                    col = pv[1]
                elif by == 0:
                    col = stone[5] if is_left_jamb else pv[4]
                else:
                    col = pv[3] if ((x + blk) % 3 != 0) else stone[3]
                cv.px(x, y, col)
            inner_x = jx1 if is_left_jamb else jx0
            cv.px(inner_x, y, kr[1])
            adj_x = inner_x - 1 if is_left_jamb else inner_x + 1
            cv.px(adj_x, y, st[3] if (y % 4 != 0) else ch[4])

    # 2) True Elliptical Basalt Voussoir Arch Ring + Inner Riveted Gunmetal Girder (`y <= y_spring - 1`)
    num_wedges = 15
    x_scan_l = max(1, lx0 - 1)
    x_scan_r = min(cv.w - 2, rx1 + 1)
    y_scan_top = max(12, int(math.floor(float(y_spring) - ry_out - 2)))

    for y in range(y_scan_top, y_spring):
        dy = float(y) - float(y_spring)
        for x in range(x_scan_l, x_scan_r + 1):
            dx = float(x) - cx
            r_in_norm = math.hypot(dx / rx_in, dy / ry_in)
            r_out_norm = math.hypot(dx / rx_out, dy / ry_out)
            if r_in_norm < 0.985 or r_out_norm > 1.035:
                continue

            # Normalized radial position `u` across the arch ring (`0.0` = intrados, `1.0` = extrados)
            denom = max(0.02, (r_in_norm - r_out_norm) + (1.0 - r_out_norm) * 0.0)
            # Linear blend using local ellipse radius at elliptical angle
            theta = math.atan2(-dy / ry_out, dx / rx_out)  # 0 .. pi
            cos_t, sin_t = math.cos(theta), math.sin(theta)
            rad_px = math.hypot(dx, dy)
            r_inner_theta = math.hypot(rx_in * cos_t, ry_in * sin_t)
            r_outer_theta = math.hypot(rx_out * cos_t, ry_out * sin_t)
            perp_px = rad_px - r_inner_theta
            span_px = max(1.0, r_outer_theta - r_inner_theta)

            if perp_px > span_px + 0.35:
                cv.px(x, y, kr[1])
            elif perp_px <= 0.85:
                cv.px(x, y, kr[1])
            elif perp_px <= 2.45:
                ang_i = int(round((theta / math.pi) * 28))
                if 1.15 <= perp_px <= 2.0 and ang_i % 3 == 0:
                    cv.px(x, y, st[5] if dx < 0 else ib[4])
                else:
                    cv.px(x, y, st[3] if dx < 8 else st[2])
            else:
                wf = (theta / math.pi) * num_wedges
                w_idx = min(num_wedges - 1, max(0, int(wf)))
                frac = wf - w_idx
                is_joint = (frac < 0.085 or frac > 0.915)
                if perp_px >= span_px - 0.9:
                    cv.px(x, y, cn[5] if dx <= 6 else stone[4])
                elif is_joint:
                    cv.px(x, y, pv[1])
                else:
                    even_w = (w_idx % 2 == 0)
                    if dx < -6:
                        col = stone[5] if (even_w and frac > 0.55) else (pv[4] if even_w else stone[4])
                    elif dx < 14:
                        col = pv[4] if even_w else stone[3]
                    else:
                        col = pv[3] if even_w else asph[3]
                    cv.px(x, y, col)

    # 3) Monumental Tapered Basalt Keystone at Arch Crown (`keystone_top_y .. int(y_crown_inner)`)
    ks_bot = int(round(y_crown_inner))
    for y in range(keystone_top_y, ks_bot + 1):
        t = (y - keystone_top_y) / max(1, ks_bot - keystone_top_y)
        hw = int(round(5.4 - 1.8 * t))
        kx0, kx1 = int(round(cx - hw)), int(round(cx + hw))
        for x in range(kx0, kx1 + 1):
            if x in (kx0, kx1) or y in (keystone_top_y, ks_bot):
                col = kr[1] if (x == kx1 or y == ks_bot) else cn[5]
            elif x == kx0 + 1 or y == keystone_top_y + 1:
                col = stone[5]
            elif x == kx1 - 1:
                col = pv[2]
            else:
                col = pv[4] if y < (keystone_top_y + ks_bot) // 2 else stone[3]
            cv.px(x, y, col)
    cv.px(int(round(cx)), (keystone_top_y + ks_bot) // 2, ch[4])

    return is_inside


# ---------------------------------------------------------------------------
# 1. sp-ogv2-bgen-viaduct-grand-stairs (80x128, 5x8)
# ---------------------------------------------------------------------------


def build_viaduct_grand_stairs(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(5, 8, pal)
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    asph = cv.r["asphalt"]
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]

    # Lay exact 128px viaduct datum across entire 80x128 footprint so outer flank margins match 100%
    paint_viaduct_datum_wall(cv, seed=37)

    # 1) Center 48px (`x=16..63, y=0..127`) Walkable Basalt Steps with Riveted Dark Gunmetal Nosings
    for y in range(128):
        if 56 <= y <= 71:
            # Mid-flight flagged basalt landing (`y=56..71`) with recessed cast-iron storm grate (`y=63..65`)
            ly = y - 56
            for x in range(16, 64):
                ao = 2 if (x <= 18 or x >= 61) else (1 if (x <= 20 or x >= 59) else 0)
                if ly == 0:
                    col = st[5 - ao] if (x % 4 != 1) else ch[4]
                elif ly == 1:
                    col = st[3 - min(1, ao)]
                elif ly == 15:
                    col = kr[0]
                elif 7 <= ly <= 9 and 22 <= x <= 57:
                    # Cast-iron landing drainage grate
                    if ly in (7, 9) or x in (22, 57):
                        col = kr[1]
                    else:
                        col = st[3] if (x % 2 == 0) else kr[0]
                else:
                    joint = ((x + (6 if ly >= 8 else 0)) % 12 == 0) or (ly == 7)
                    if joint:
                        col = pv[1] if ao == 0 else asph[1]
                    else:
                        base_idx = 4 if (25 <= x <= 54 and _h2(x // 6, ly // 4, 83) % 2 == 0) else 3
                        col = pv[max(1, base_idx - ao)] if (x + ly) % 3 != 0 else stone[max(1, base_idx - ao)]
                cv.px(x, y, col)
        else:
            # Crisp 5px stone treads + riveted dark gunmetal anti-slip nosings
            sy = y if y < 56 else (y - 72)
            dy = sy % 5
            step_idx = sy // 5
            for x in range(16, 64):
                ao = 2 if (x <= 18 or x >= 61) else (1 if (x <= 20 or x >= 59) else 0)
                joint = ((x + (step_idx % 2) * 6) % 12 == 0)
                if y == 127:
                    col = kr[0]
                elif dy == 0:
                    # Dark riveted gunmetal iron nosing bar (`steel` + subtle rivet rhythm, ZERO yellow!)
                    if x in (16, 63):
                        col = kr[1]
                    elif (x + step_idx * 2) % 6 == 3 and ao == 0:
                        col = st[6] if step_idx % 2 == 0 else ch[4]
                    else:
                        col = st[5 - ao] if (22 <= x <= 57) else st[4 - min(2, ao)]
                elif dy in (1, 2):
                    if joint:
                        col = pv[max(1, 2 - ao)]
                    else:
                        v = 4 if (dy == 1 and 24 <= x <= 55) else 3
                        col = stone[max(1, v - ao)] if ((x + step_idx) % 3 == 0) else pv[max(1, v - ao)]
                elif dy == 3:
                    col = asph[2] if ao == 0 else asph[1]
                else:
                    col = kr[0] if ao > 0 else kr[1]
                cv.px(x, y, col)

    # 2) Left (`x=2..15`) & Right (`x=64..77`) Stepped Kiln-Brick & Basalt Cheek Walls
    #    Keep `x=0..1` and `x=78..79` locked to exact viaduct datum so horizontal tiling has 0px seam!
    tiers = [
        (0, 22),     # Top railway parapet newel (aligns flush with y=0..11 cornice!)
        (18, 42),    # Upper stepped cheek tier 1
        (36, 58),    # Upper stepped cheek tier 2
        (54, 78),    # Mid-landing lantern pedestal
        (72, 96),    # Lower stepped cheek tier 1
        (92, 127),   # Heavy bottom basalt newel pier (aligns flush with y=92..127 plinth!)
    ]
    for bx0, bx1, is_left in ((2, 15, True), (64, 77, False)):
        inner_edge = bx1 if is_left else bx0
        outer_edge = bx0 if is_left else bx1

        # Fill cheek wall body: kiln-brick shaft (`y=12..91`) + basalt ashlar base (`y=92..127`)
        for y in range(12, 92):
            for x in range(bx0, bx1 + 1):
                if x == inner_edge:
                    cv.px(x, y, kr[1])
                elif abs(x - inner_edge) <= 2:
                    # Dressed basalt inner edge molding along staircase
                    cv.px(x, y, pv[4] if (is_left and y % 5 != 4) else pv[2])
                else:
                    cv.px(x, y, kiln_brick_px(cv, x, y, y_origin=12, soot_top_rows=2, seed=41))

        # Carve stepped basalt coping caps & recessed gunmetal-bolted panels on pedestals
        for t_idx, (ty0, ty1) in enumerate(tiers):
            cap_y0 = 8 if t_idx == 0 else ty0
            cv.hline(bx0, bx1, cap_y0, kr[1] if t_idx > 0 else cn[5])
            cv.hline(bx0, bx1, cap_y0 + 1, cn[5] if is_left else stone[5])
            cv.hline(bx0, bx1, cap_y0 + 2, stone[4] if is_left else pv[3])
            cv.hline(bx0, bx1, cap_y0 + 3, kr[1])
            cv.vline(outer_edge, cap_y0, min(119, ty1), pv[1])
            cv.vline(inner_edge, cap_y0, ty1, kr[1])

            if t_idx in (1, 3, 5):
                py0 = max(14, cap_y0 + 6)
                py1 = min(118, ty1 - 4)
                if py1 >= py0 + 5:
                    cv.stroke_rect(bx0 + 3, py0, bx1 - 3, py1, kr[1])
                    cv.rect(bx0 + 4, py0 + 1, bx1 - 4, py1 - 1, asph[2])
                    cv.hline(bx0 + 4, bx1 - 4, py1 - 1, pv[4])
                    cv.px((bx0 + bx1) // 2, (py0 + py1) // 2, st[4])

        # Sloped dark riveted gunmetal handrail mounted atop inner cheek coping
        rail_x = (bx1 - 2) if is_left else (bx0 + 2)
        for ry in range(12, 112):
            if 54 <= ry <= 70:
                continue
            if ry % 14 in (0, 1):
                cv.hline(rail_x - 1, rail_x + 1, ry, st[2])
            cv.px(rail_x, ry, st[5] if is_left else st[4])
            cv.px(rail_x + (1 if is_left else -1), ry, kr[1])

    # 3) Four Unlit Daytime Cast-Iron Balustrade Lanterns (`glass[1..6]`, ZERO yellow!)
    for lx in (8, 71):
        for ly in (26, 98):
            paint_daytime_lantern(cv, lx, ly, pedestal=True, compact=False)

    restore_viaduct_seam_columns(cv, (0, -1), seed=37)
    return cv.to_image()


# ---------------------------------------------------------------------------
# 2. sp-ogv2-bgen-viaduct-arch-passage (128x128, 8x8)
# ---------------------------------------------------------------------------


def build_viaduct_arch_passage(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(8, 8, pal)
    paint_viaduct_datum_wall(cv, seed=37)

    # Segmental basalt & gunmetal arch spanning center 4 tiles (`x=32..95`)
    # Intrados crown y=21.0, springer y=34 at x=32 & x=95 -> ALL of `x=32..95, y=36..127` is 100% transparent!
    is_inside = paint_segmental_voussoir_arch(
        cv,
        cx=63.5,
        x_inner_l=32,
        x_inner_r=95,
        y_crown_inner=21.0,
        y_spring=34,
        ring_thick=9.5,
        jamb_w=9,
        jamb_bot_y=119,
        keystone_top_y=12,
    )

    # Strictly clear transparent walkable archway tunnel (`x=32..95` below arch intrados + all `y=36..127`)
    for y in range(20, 128):
        for x in range(32, 96):
            if y >= 36 or is_inside(x, y):
                cv.px(x, y, None)

    # Carved basalt diamond spandrel medallions on upper left & right piers
    paint_basalt_diamond_medallion(cv, 12, 24, r=5)
    paint_basalt_diamond_medallion(cv, 115, 24, r=5)

    # Muted dark-sage ivy cascading from cornice & creeping from plinth on outer piers
    paint_sage_ivy_vine(cv, 6, 12, 52, max_half_w=4, x_min=2, x_max=20, seed=71)
    paint_sage_ivy_vine(cv, 121, 12, 48, max_half_w=4, x_min=107, x_max=125, seed=83)
    paint_sage_ivy_vine(cv, 8, 120, 98, max_half_w=4, x_min=2, x_max=20, seed=97)

    # Unlit daytime cast-iron wall lanterns flanking the passage piers
    paint_daytime_lantern(cv, 13, 56, pedestal=False, compact=False)
    paint_daytime_lantern(cv, 114, 56, pedestal=False, compact=False)

    # Re-verify seam columns (`x=0`, `x=127`) and strict `x=32..95, y=36..127` transparency
    restore_viaduct_seam_columns(cv, (0, -1), seed=37)
    cv.rect(32, 36, 95, 127, None)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 3. sp-ogv2-bgen-viaduct-arch-workshop (144x128, 9x8)
# ---------------------------------------------------------------------------


def build_viaduct_arch_workshop(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(9, 8, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    asph = cv.r["asphalt"]
    pv = cv.r["pavement"]
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    cd = cv.r["cedar"]
    gl = cv.r["glass"]
    mp = cv.r["maple"]
    ch = cv.r["cha"]

    paint_viaduct_datum_wall(cv, seed=37)

    # Blind 9-tile undercroft arch geometry (`x_inner = 27..116`, `y_crown = 21`, `y_spring = 46`)
    is_inside = paint_segmental_voussoir_arch(
        cv,
        cx=71.5,
        x_inner_l=27,
        x_inner_r=116,
        y_crown_inner=21.0,
        y_spring=46,
        ring_thick=9.5,
        jamb_w=9,
        jamb_bot_y=119,
        keystone_top_y=12,
    )

    # 1) Cool Daytime Shaded Soot-Brick Undercroft Recess (`x=27..116, y=21..117`)
    for y in range(21, 118):
        for x in range(27, 117):
            if not is_inside(x, y):
                continue
            course = y // 4
            cy_m = y % 4
            joint = (cy_m == 3) or (((x + (course % 2) * 6) % 12) == 0)
            # Deeper vault soffit shadow near arch top & sides
            near_edge = (x < 32 or x > 111 or y < 34)
            if joint or near_edge:
                col = kr[0] if (near_edge and (x + y) % 2 == 0) else kr[1]
            else:
                h = _h2(x // 6, course, 307)
                col = asph[1] if (h % 3 == 0 and y > 48) else (kr[2] if (h % 4 == 1 and y > 62) else kr[1])
            cv.px(x, y, col)

    # 2) Recessed Riveted Iron Grating & Basalt Workshop Threshold (`x=27..116, y=116..127`)
    for y in range(116, 128):
        for x in range(27, 117):
            if y == 116:
                col = st[4] if x % 6 != 0 else ib[4]
            elif y == 117:
                col = kr[1]
            elif 118 <= y <= 124:
                gx = (x - 27) % 8
                if gx == 0 or y == 124:
                    col = kr[0]
                elif gx in (2, 5) and y in (119, 122):
                    col = st[4]
                else:
                    col = st[2] if y <= 120 else asph[1]
            elif y == 125:
                col = pv[2]
            elif y == 126:
                col = asph[1]
            else:
                col = kr[0]
            cv.px(x, y, col)

    # 3) Overhead Flanged Steam Conduits inside Vault (`x=34..84`)
    paint_flanged_pipe_v(cv, 35, 25, 58, thick=5, verdigris=True, flange_every=12)
    paint_flanged_pipe_v(cv, 43, 23, 58, thick=5, verdigris=False, flange_every=12)
    paint_flanged_pipe_h(cv, 46, 86, 33, thick=4, verdigris=False, flange_every=14)

    # 4) Left (`x=29..54, y=52..116`): Heavy Riveted Dark Gunmetal Vertical Steam Boiler
    #    (Cool daytime unlit firebox with bolted cast-iron hatch — ZERO orange/yellow furnace glare!)
    # Verdigris-patinated dome cap (`y=51..58`)
    cv.disc(41.5, 56.5, 11.5, 5.0, kr[1])
    cv.disc(41.5, 56.5, 10.5, 4.0, tl[2])
    cv.disc(39.5, 55.5, 6.5, 2.5, md[3])
    cv.hline(31, 52, 57, ch[4])

    # Cylindrical riveted gunmetal boiler shell (`x=30..53, y=58..116`)
    for y in range(58, 116):
        for x in range(30, 54):
            if x in (30, 53):
                col = kr[0]
            elif x <= 34:
                col = st[3] if x == 31 else st[4]
            elif x <= 39:
                col = ib[4] if (x + y) % 4 != 0 else st[5]
            elif x <= 45:
                col = gunmetal_plate_px(cv, x, y, tone=0, seed=313)
            elif x <= 49:
                col = st[2]
            else:
                col = kr[1]
            cv.px(x, y, col)

    # Riveted tension hoops across boiler cylinder
    for by in (60, 74, 88, 111):
        cv.hline(30, 53, by, kr[1])
        cv.hline(31, 52, by + 1, st[4])
        for rx in range(32, 52, 4):
            cv.px(rx, by + 1, ch[4] if rx == 40 else st[5])

    # Crisp daytime pressure manometer dial (`cx=41.5, cy=67.5`)
    cv.disc(41.5, 67.5, 3.6, 3.6, kr[0])
    cv.disc(41.5, 67.5, 2.8, 2.8, ch[4])
    cv.disc(41.5, 67.5, 1.9, 1.9, cn[6])
    cv.px(41, 67, kr[1])
    cv.px(42, 66, mp[3])

    # Heavy bolted cast-iron firebox hatch & cool dampened ash-grate (`x=34..49, y=92..108`)
    cv.rect(34, 92, 49, 108, kr[0])
    cv.stroke_rect(35, 93, 48, 107, st[3])
    cv.rect(36, 94, 47, 106, st[1])
    for gx in range(38, 46, 2):
        cv.vline(gx, 96, 104, kr[0])
        cv.vline(gx + 1, 96, 104, st[3])
    cv.rect(45, 99, 47, 101, ch[4])  # bronze door latch

    # 5) Center (`x=57..87`): Machinist's Dark-Oak Workbench & Riveted Iron Tool Shelves
    # Unlit enamel & cool-glass pendant workshop hood (`cx=71, y=24..46`)
    cv.vline(71, 24, 40, st[2])
    for dy in range(5):
        hw = 2 + dy
        cv.hline(71 - hw, 71 + hw, 40 + dy, st[4] if dy < 3 else ib[4])
        cv.px(71 - hw, 40 + dy, kr[1])
        cv.px(71 + hw, 40 + dy, kr[1])
    cv.hline(68, 74, 45, gl[5])
    cv.hline(69, 73, 46, gl[3])

    # Riveted gunmetal wall-mounted tool shelves & rack (`x=58..86, y=58..95`)
    cv.rect(58, 58, 86, 95, kr[0])
    cv.stroke_rect(58, 58, 86, 95, st[2])
    cv.rect(59, 59, 85, 94, dw[1])
    for sy_shelf in (68, 79):
        cv.hline(59, 85, sy_shelf, st[4])
        cv.hline(59, 85, sy_shelf + 1, kr[0])
    # Neat pixel silhouettes on shelves: oil cans, steel gears, pressure jars & wrenches
    cv.disc(64.0, 64.0, 2.5, 2.5, st[4])
    cv.px(64, 64, kr[0])
    cv.rect(70, 62, 74, 67, tl[3])
    cv.hline(70, 74, 62, tl[4])
    cv.rect(78, 63, 82, 67, gl[3])
    cv.px(79, 64, gl[5])
    # Lower shelf tools & hanging spanners
    cv.rect(61, 73, 66, 78, cd[2])
    cv.hline(61, 66, 73, cd[4])
    cv.disc(72.0, 75.5, 2.2, 2.2, ib[4])
    cv.rect(77, 74, 83, 78, st[3])
    for wx_t in (63, 68, 74, 80):
        cv.vline(wx_t, 83, 90, st[4])
        cv.hline(wx_t - 1, wx_t + 1, 83, st[5])

    # Heavy dark-oak & iron workbench (`x=56..87, y=97..116`)
    cv.rect(56, 97, 87, 100, dw[0])
    cv.hline(57, 86, 98, cd[3])
    cv.hline(57, 86, 99, wd[3])
    # Cast-iron bench vice on left (`x=59..64, y=93..97`) + machined valve assembly (`x=73..80`)
    cv.rect(59, 93, 64, 97, kr[1])
    cv.rect(60, 94, 63, 96, st[4])
    cv.px(58, 95, st[5])
    cv.rect(73, 94, 80, 97, st[3])
    cv.hline(74, 79, 94, ib[5])
    cv.px(76, 95, ch[4])
    # Workbench legs & lower stretcher shelf
    for lx in (58, 71, 83):
        cv.rect(lx, 101, lx + 2, 116, dw[0])
        cv.vline(lx + 1, 101, 115, wd[3])
    cv.hline(59, 84, 110, st[2])
    cv.hline(59, 84, 111, kr[0])

    # 6) Right (`x=89..115`): Riveted Gunmetal Hoist Jib, Chain Block, Anvil & Crate
    # Vertical steel I-beam mast (`x=90..93, y=56..116`)
    cv.rect(90, 56, 93, 116, kr[1])
    cv.vline(91, 57, 115, st[4])
    cv.vline(92, 57, 115, st[2])
    # Angled gunmetal jib boom from `(92, 73)` to `(111, 59)` + upper tie rod
    cv.line(92, 73, 111, 59, kr[1], thickness=3)
    cv.line(92, 72, 111, 58, st[4], thickness=1)
    cv.line(93, 60, 109, 58, st[3], thickness=1)
    # Pulley sheave (`cx=111, cy=61`) + steel hoist chain & forged hook
    cv.disc(111.0, 61.0, 2.6, 2.6, kr[1])
    cv.disc(111.0, 61.0, 1.7, 1.7, ch[4])
    for cy_c in range(64, 86):
        cv.px(111, cy_c, st[5] if cy_c % 2 == 0 else kr[1])
    cv.hline(110, 112, 86, st[4])
    cv.vline(112, 87, 90, st[4])
    cv.hline(109, 111, 90, st[5])

    # Forged gunmetal anvil on dark timber stump (`x=95..105, y=102..116`)
    cv.rect(97, 108, 103, 116, dw[0])
    cv.rect(98, 109, 102, 115, wd[2])
    cv.rect(94, 102, 106, 105, kr[1])
    cv.hline(95, 105, 103, st[5])
    cv.hline(96, 104, 104, st[3])
    cv.rect(98, 105, 102, 108, st[2])

    # Iron-strapped dark-oak parts crate (`x=107..115, y=104..115`)
    paint_3d_crate(cv, 106, 105, 9, 11, depth=2, dark_oak=True, seed=91)

    # Re-stamp clean arch ring on top so interior edges tuck crisply behind voussoirs & jambs
    paint_segmental_voussoir_arch(
        cv,
        cx=71.5,
        x_inner_l=27,
        x_inner_r=116,
        y_crown_inner=21.0,
        y_spring=46,
        ring_thick=9.5,
        jamb_w=9,
        jamb_bot_y=119,
        keystone_top_y=12,
    )

    # Exterior left pier flanged gunmetal downpipe & spandrel medallions
    paint_flanged_pipe_v(cv, 8, 48, 118, thick=5, verdigris=False, flange_every=16)
    paint_basalt_diamond_medallion(cv, 14, 24, r=5)
    paint_basalt_diamond_medallion(cv, 129, 24, r=5)

    restore_viaduct_seam_columns(cv, (0, -1), seed=37)
    return cv.to_image()


# ---------------------------------------------------------------------------
# 4. sp-ogv2-bgen-viaduct-arch-depot (144x128, 9x8)
# ---------------------------------------------------------------------------


def _paint_coal_minecart(cv: Canvas, x0: int, y_rail: int, w: int = 24, seed: int = 409) -> None:
    """Riveted dark gunmetal rail minecart heaped with faceted anthracite coal."""
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]

    cx = x0 + 0.5 * (w - 1)
    # 1) Heaped faceted anthracite coal mound (`y_rail - 21 .. y_rail - 13`)
    for dy in range(-21, -12):
        y = y_rail + dy
        t = (dy + 12) / 9.2
        hw = int(round((w * 0.44) * math.sqrt(max(0.0, 1.0 - t * t))))
        for x in range(int(round(cx - hw)), int(round(cx + hw)) + 1):
            lit = 0.45 - 0.35 * ((x - cx) / max(1.0, w * 0.5)) - 0.25 * ((y - (y_rail - 21)) / 9.0)
            cv.px(x, y, anthracite_coal_px(cv, x, y, lit=lit, seed=seed))

    # 2) Tapered riveted dark gunmetal ore tub (`y_rail - 14 .. y_rail - 4`)
    cv.rect(x0, y_rail - 14, x0 + w - 1, y_rail - 13, kr[1])
    cv.hline(x0 + 1, x0 + w - 2, y_rail - 14, st[5])
    for ry in range(9):
        inset = ry // 4
        xa, xb = x0 + inset, x0 + w - 1 - inset
        y = y_rail - 12 + ry
        for x in range(xa, xb + 1):
            if x in (xa, xb) or ry == 8:
                col = kr[0]
            elif x in (xa + 6, xb - 6):
                # Vertical riveted stiffening rib
                col = st[4] if ry % 2 == 0 else ib[3]
            else:
                col = gunmetal_plate_px(cv, x, y, tone=0 if x < cx else -1, seed=seed + 17)
            cv.px(x, y, col)

    # Chassis beam (`y_rail - 4 .. y_rail - 3`) + twin flanged steel rail wheels
    cv.rect(x0 + 2, y_rail - 4, x0 + w - 3, y_rail - 3, kr[0])
    for wx in (x0 + 5, x0 + w - 6):
        cv.disc(float(wx), float(y_rail - 2), 2.7, 2.7, kr[0])
        cv.disc(float(wx), float(y_rail - 2), 1.8, 1.8, st[4])
        cv.px(wx, y_rail - 2, ch[4])


def build_viaduct_arch_depot(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(9, 8, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    asph = cv.r["asphalt"]
    pv = cv.r["pavement"]
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    cd = cv.r["cedar"]
    gl = cv.r["glass"]
    ch = cv.r["cha"]

    paint_viaduct_datum_wall(cv, seed=37)

    is_inside = paint_segmental_voussoir_arch(
        cv,
        cx=71.5,
        x_inner_l=27,
        x_inner_r=116,
        y_crown_inner=21.0,
        y_spring=46,
        ring_thick=9.5,
        jamb_w=9,
        jamb_bot_y=119,
        keystone_top_y=12,
    )

    # 1) Cool Daytime Shaded Soot-Brick Undercroft Depot Vault (`x=27..116, y=21..117`)
    for y in range(21, 118):
        for x in range(27, 117):
            if not is_inside(x, y):
                continue
            course = y // 4
            cy_m = y % 4
            joint = (cy_m == 3) or (((x + (course % 2) * 6) % 12) == 0)
            near_edge = (x < 32 or x > 111 or y < 34)
            if joint or near_edge:
                col = kr[0] if (near_edge and (x + y) % 2 == 0) else kr[1]
            else:
                h = _h2(x // 6, course, 509)
                col = asph[1] if (h % 3 == 0 and y > 48) else (kr[2] if (h % 4 == 1 and y > 64) else kr[1])
            cv.px(x, y, col)

    # 2) Overhead Dark-Oak & Iron Hoist Gantry Beam + Left/Right Timber Posts + Hanging Pulley (`y=37..75`)
    cv.rect(28, 38, 115, 42, dw[0])
    cv.hline(29, 114, 39, cd[3])
    cv.hline(29, 114, 40, wd[3])
    cv.hline(29, 114, 41, dw[2])
    # Iron hanger straps bolting beam to arch soffit + BOTH left & right timber support posts & knee braces
    for hx in (44, 72, 100):
        cv.rect(hx - 1, 34, hx + 1, 42, kr[1])
        cv.vline(hx, 35, 41, st[4])
    cv.rect(32, 42, 35, 86, dw[0])
    cv.vline(33, 43, 85, wd[3])
    cv.line(35, 49, 42, 42, wd[3], thickness=2)
    cv.rect(104, 42, 107, 116, dw[0])
    cv.vline(105, 43, 115, wd[3])
    cv.line(97, 42, 104, 49, wd[3], thickness=2)

    # Two unlit cool-glass industrial pendant shades (`x=53`, `x=76`)
    for lx in (53, 76):
        cv.vline(lx, 25, 45, st[2])
        for dy in range(4):
            hw = 2 + dy
            cv.hline(lx - hw, lx + hw, 45 + dy, st[4] if dy < 2 else ib[3])
            cv.px(lx - hw, 45 + dy, kr[1])
            cv.px(lx + hw, 45 + dy, kr[1])
        cv.hline(lx - 2, lx + 2, 49, gl[5])

    # Hanging Cast-Iron Pulley Block & Chain Sling Suspending Cargo Crate (`cx=91, y=41..75`)
    cv.rect(89, 41, 93, 47, kr[0])
    cv.disc(91.0, 44.5, 2.4, 2.4, st[3])
    cv.px(91, 44, ch[4])
    for cy_p in range(48, 61):
        cv.px(91, cy_p, st[5] if cy_p % 2 == 0 else kr[1])
    cv.line(91, 60, 87, 64, st[4])
    cv.line(91, 60, 95, 64, st[4])
    paint_3d_crate(cv, 85, 64, 12, 11, depth=3, dark_oak=False, seed=521)

    # 3) Narrow-Gauge Steel Minecart Track & Dark Timber Sleepers (`y=117..127`)
    for y in range(117, 128):
        for x in range(27, 117):
            if y == 117:
                col = st[5] if x % 8 != 0 else ib[4]
            elif y == 118:
                col = kr[0]
            elif 119 <= y <= 122:
                if (x % 6) in (1, 2, 3):
                    col = wd[3] if y == 119 else dw[2]
                else:
                    col = asph[1] if (x + y) % 2 == 0 else kr[1]
            elif y <= 125:
                col = pv[2] if y == 123 else asph[1]
            elif y == 126:
                col = kr[1]
            else:
                col = kr[0]
            cv.px(x, y, col)

    # 4) Stacked 3/4 Timber-Framed Dark Oak & Cedar Cargo Crates (`x=28..56, y=75..116`)
    paint_3d_crate(cv, 60, 82, 14, 13, depth=3, dark_oak=True, seed=601)
    paint_3d_crate(cv, 28, 101, 14, 16, depth=3, dark_oak=True, seed=607)
    paint_3d_crate(cv, 42, 102, 14, 15, depth=3, dark_oak=False, seed=613)
    paint_3d_crate(cv, 29, 87, 13, 14, depth=3, dark_oak=False, seed=619)
    paint_3d_crate(cv, 43, 89, 12, 13, depth=3, dark_oak=True, seed=631)
    paint_3d_crate(cv, 30, 75, 11, 12, depth=3, dark_oak=True, seed=641)
    # Right back crate stack (`x=107..115`)
    paint_3d_crate(cv, 107, 103, 9, 14, depth=2, dark_oak=True, seed=647)
    paint_3d_crate(cv, 107, 90, 9, 13, depth=2, dark_oak=False, seed=653)

    # 5) Twin Riveted Dark Gunmetal Coal Minecarts (`x=57..80` and `x=83..106`)
    _paint_coal_minecart(cv, 57, 117, w=23, seed=701)
    _paint_coal_minecart(cv, 83, 117, w=23, seed=733)

    # Re-stamp clean arch ring & jambs
    paint_segmental_voussoir_arch(
        cv,
        cx=71.5,
        x_inner_l=27,
        x_inner_r=116,
        y_crown_inner=21.0,
        y_spring=46,
        ring_thick=9.5,
        jamb_w=9,
        jamb_bot_y=119,
        keystone_top_y=12,
    )

    # Exterior right pier oxidized-verdigris water supply pipe & spandrel medallions
    paint_flanged_pipe_h(cv, 124, 136, 100, thick=5, verdigris=True, flange_every=10)
    paint_flanged_pipe_v(cv, 132, 101, 122, thick=5, verdigris=True, flange_every=10)
    paint_basalt_diamond_medallion(cv, 14, 24, r=5)
    paint_basalt_diamond_medallion(cv, 129, 24, r=5)

    restore_viaduct_seam_columns(cv, (0, -1), seed=37)
    return cv.to_image()


# ---------------------------------------------------------------------------
# 5. sp-ogv2-bgen-viaduct-wall-ivy (48x128, 3x8)
# ---------------------------------------------------------------------------


def build_viaduct_wall_ivy(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(3, 8, pal)
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    kr = cv.r["kuro"]

    paint_viaduct_datum_wall(cv, seed=37)

    # Central Raised Kiln-Brick & Basalt Pilaster Buttress (`x=15..32`)
    # Corbelled basalt cornice projection at `y=8..14, x=14..33`
    cv.rect(14, 8, 33, 8, cn[5])
    cv.rect(14, 9, 33, 10, stone[4])
    cv.rect(15, 11, 32, 12, pv[3])
    cv.rect(15, 13, 32, 13, kr[1])

    # Pilaster kiln-brick shaft (`x=16..31, y=14..91`) + basalt quoined edges + 1px cast shadow at x=32
    for y in range(14, 92):
        for x in range(16, 32):
            if x == 16:
                col = pv[4] if (y % 6 != 5) else pv[1]
            elif x == 31:
                col = pv[2] if (y % 6 != 5) else kr[1]
            else:
                col = kiln_brick_px(cv, x + 3, y, y_origin=12, soot_top_rows=2, damp_bot_y=89, seed=59)
            cv.px(x, y, col)
        cv.px(32, y, kr[1])

    # Pilaster projecting basalt plinth projection (`x=15..32, y=92..119`)
    cv.hline(15, 32, 92, cn[5])
    cv.hline(15, 32, 93, stone[4])
    cv.hline(15, 32, 94, kr[1])
    for y in range(95, 120):
        for x in range(15, 33):
            if x == 15:
                cv.px(x, y, pv[4] if y % 5 != 4 else pv[1])
            elif x == 32:
                cv.px(x, y, kr[1])
            else:
                cv.px(x, y, basalt_ashlar_px(cv, x, y, y_origin=95, course_h=5, tone=0 if y < 110 else -1, seed=127))

    # Carved basalt diamond medallion (`cx=24, cy=28`) + unlit daytime cast-iron wall sconce (`cx=24, cy=54`)
    paint_basalt_diamond_medallion(cv, 24, 28, r=5)
    paint_daytime_lantern(cv, 24, 54, pedestal=False, compact=False)

    # Cascading & creeping muted dark-sage ivy vines (strictly inside `x=2..45` so `x=0,1,46,47` stay 100% seam-pure!)
    paint_sage_ivy_vine(cv, 9, 12, 74, max_half_w=6, x_min=2, x_max=45, seed=14)
    paint_sage_ivy_vine(cv, 38, 12, 62, max_half_w=5, x_min=2, x_max=45, seed=29)
    paint_sage_ivy_vine(cv, 10, 120, 96, max_half_w=5, x_min=2, x_max=45, seed=41)
    paint_sage_ivy_vine(cv, 37, 120, 102, max_half_w=4, x_min=2, x_max=45, seed=53)

    restore_viaduct_seam_columns(cv, (0, 1, -2, -1), seed=37)
    return cv.to_image()


# ===========================================================================
# FAMILY 2: 2-Tile-Tall Steam Station Platform Modules (`h = 32px`)
#   - y = 2..12 : Riveted Dark Gunmetal Iron Balustrade Railing
#   - y = 13..31: Heavy Weathered Basalt Platform Curb & Grounded Shadow
# ===========================================================================


def _paint_platform_curb_section(cv: Canvas, x0: int, x1: int) -> None:
    """Shared 32px-tall station platform iron balustrade (`y=2..12`) + basalt curb (`y=13..31`)."""
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    asph = cv.r["asphalt"]
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]

    # 1) Top Row (`y=2..12`): Open Cast-Iron Balustrade Railing (transparent gaps between balusters!)
    cv.hline(x0, x1, 2, kr[1])
    cv.hline(x0, x1, 3, st[5])
    cv.hline(x0, x1, 4, ib[3])
    cv.hline(x0, x1, 5, kr[1])
    cv.hline(x0, x1, 11, st[3])
    cv.hline(x0, x1, 12, kr[1])

    for x in range(x0, x1 + 1):
        xm = x % 4
        if xm == 2:
            cv.vline(x, 6, 10, st[4] if (x % 8 == 2) else st[3])
            cv.px(x, 8, ch[4] if (x % 16 == 2) else st[5])
        elif xm == 3:
            cv.vline(x, 6, 10, kr[1])

    # 2) Bottom Row (`y=13..31`): Projecting Basalt Coping + Heavy Ashlar Curb + Shadow
    #    (ZERO yellow line — crisp chiselled light-stone & steel riveted safety curb edge!)
    for x in range(x0, x1 + 1):
        xm = x % 16
        cv.px(x, 13, kr[1])
        cv.px(x, 14, pv[2] if xm == 11 else cn[5])
        cv.px(x, 15, st[5] if (xm % 4 in (1, 2)) else stone[4])
        cv.px(x, 16, kr[1])
        for y in range(17, 30):
            tone = 0 if y < 24 else -1
            cv.px(x, y, basalt_ashlar_px(cv, x, y, y_origin=17, course_h=5, tone=tone, seamless_w=cv.w, seed=211))
        cv.px(x, 30, asph[1] if xm % 2 == 0 else pv[1])
        cv.px(x, 31, kr[0])


# ---------------------------------------------------------------------------
# 6. sp-ogv2-bgen-platform-curb-4w (64x32, 4x2)
# ---------------------------------------------------------------------------


def build_platform_curb_4w(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(4, 2, pal)
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    st = cv.r["steel"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]

    _paint_platform_curb_section(cv, 0, 63)

    # Sturdy riveted gunmetal & basalt stanchion posts at x=0..3, x=30..33, x=60..63
    for px0 in (0, 30, 60):
        cv.rect(px0, 1, px0 + 3, 12, kr[1])
        cv.hline(px0 + 1, px0 + 2, 1, cn[5])
        cv.hline(px0 + 1, px0 + 2, 2, stone[4])
        for y in range(3, 12):
            cv.px(px0 + 1, y, st[4] if y != 7 else ch[4])
            cv.px(px0 + 2, y, pv[3] if y >= 9 else st[2])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 7. sp-ogv2-bgen-platform-stairs (48x32, 3x2)
# ---------------------------------------------------------------------------


def build_platform_stairs(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(3, 2, pal)
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    asph = cv.r["asphalt"]
    st = cv.r["steel"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]

    # Outer tie-in wings (`x=0..3` and `x=44..47`) match `platform-curb-4w` datum pixel-for-pixel!
    _paint_platform_curb_section(cv, 0, 10)
    _paint_platform_curb_section(cv, 37, 47)

    # Flanking Stepped Dressed-Basalt Cheek Piers (`x=2..10` and `x=37..45`, `y=1..31`)
    for bx0, bx1, is_left in ((2, 10, True), (37, 45, False)):
        # Upper cheek pier (`y=1..15`) + stepped lower cheek newel (`y=13..31`)
        cv.rect(bx0, 1, bx1, 30, kr[1])
        for y in range(2, 30):
            for x in range(bx0 + 1, bx1):
                if y == 2:
                    col = cn[5] if is_left else stone[5]
                elif y == 3:
                    col = stone[4]
                elif y == 13:
                    col = kr[1]
                elif y == 14:
                    col = cn[5]
                elif y % 5 == 0:
                    col = pv[1]
                else:
                    col = pv[4] if (x <= (bx0 + bx1) // 2) else pv[2]
                cv.px(x, y, col)
        # Unlit dark gunmetal bollard finial on upper & lower newel caps
        mx = (bx0 + bx1) // 2
        cv.rect(mx - 1, 0, mx + 1, 2, kr[1])
        cv.px(mx, 1, st[5])
        cv.px(mx, 15, ch[4])
        cv.hline(bx0, bx1, 30, asph[1])
        cv.hline(bx0, bx1, 31, kr[0])

    # Center Walkable Stone Steps (`x=11..36, y=10..31`; `y=0..9` transparent so platform walk meets top step!)
    steps = [
        (10, 14),
        (15, 19),
        (20, 24),
        (25, 30),
    ]
    for s_idx, (y0, y1) in enumerate(steps):
        for y in range(y0, y1 + 1):
            dy = y - y0
            for x in range(11, 37):
                ao = 1 if (x in (11, 12, 35, 36)) else 0
                joint = ((x + s_idx * 5) % 10 == 0)
                if dy == 0:
                    # Riveted dark gunmetal step nosing
                    if (x + s_idx) % 6 == 0 and ao == 0:
                        col = st[6]
                    else:
                        col = st[5 - ao]
                elif dy in (1, 2):
                    if joint:
                        col = pv[2 - ao]
                    else:
                        col = stone[4 - ao] if dy == 1 else pv[3 - ao]
                elif dy == 3:
                    col = asph[2] if ao == 0 else asph[1]
                else:
                    col = kr[1] if ao == 0 else kr[0]
                cv.px(x, y, col)
    cv.hline(11, 36, 31, kr[0])

    return cv.to_image()


# ===========================================================================
# FAMILY 3: 3-Tile-Tall Retaining & Factory Walls (`48px` tall) +
#           4-Tile-Tall Iron Gear Gate (`64px` tall, bottom-aligned `+16px`)
#
# Shared Wall Vertical Datum (`h = 48px`):
#   - y = 5..14 : Basalt-Capped Kiln-Brick Pier Cap & Iron Finial
#   - y = 10..19: Riveted Dark Cast-Iron Spear / Picket Fence
#   - y = 20..24: Projecting Dressed-Basalt Coping Ledge (== Gear Gate `y=36..40`)
#   - y = 25..39: Kiln-Brick (`compound-wall`) or Heavy Ashlar Basalt (`ind-wall`) Body
#   - y = 40..47: Heavy Chamfered Basalt Base Plinth (== Gear Gate `y=56..63`)
# ===========================================================================


def _paint_wall_pier_3h(cv: Canvas, x0: int, x1: int) -> None:
    """Shared basalt-capped Victorian kiln-brick pier (`y=5..47`) matching all 48px walls."""
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    asph = cv.r["asphalt"]
    st = cv.r["steel"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]

    mx = (x0 + x1) // 2
    # Cast-iron pyramidal finial (`y=5..8`)
    cv.px(mx, 5, st[5])
    cv.hline(mx - 1, mx + 1, 6, kr[1])
    cv.px(mx, 6, ch[4])
    cv.rect(mx - 2, 7, mx + 2, 8, kr[1])
    cv.hline(mx - 1, mx + 1, 7, st[4])

    # Stepped 3/4 dressed-basalt pier cap (`y=9..14`)
    cv.rect(x0 + 2, 9, x1 - 2, 10, kr[1])
    cv.hline(x0 + 3, x1 - 3, 9, cn[5])
    cv.rect(x0, 11, x1, 14, kr[1])
    cv.hline(x0 + 1, x1 - 1, 11, cn[5])
    cv.hline(x0 + 1, x1 - 1, 12, stone[4])
    cv.hline(x0 + 1, x1 - 1, 13, pv[3])

    # Kiln-brick pier shaft (`y=15..39`) with dressed-basalt corner quoins
    for y in range(15, 40):
        blk = (y - 15) // 5
        long_q = (blk % 2 == 0)
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                col = kr[1]
            elif x <= x0 + (2 if long_q else 1):
                col = pv[4] if (y - 15) % 5 != 4 else pv[1]
            elif x >= x1 - (2 if long_q else 1):
                col = pv[2] if (y - 15) % 5 != 4 else kr[1]
            else:
                col = kiln_brick_px(cv, x, y, y_origin=15, soot_top_rows=1, seed=89)
            cv.px(x, y, col)

    # Flush dressed-basalt mid-belt (`y=20..24`, continuous with wall coping!)
    cv.hline(x0, x1, 20, kr[1])
    cv.hline(x0 + 1, x1 - 1, 21, cn[5])
    cv.hline(x0 + 1, x1 - 1, 22, stone[4])
    cv.hline(x0 + 1, x1 - 1, 23, pv[2])
    cv.hline(x0, x1, 24, kr[1])

    # Heavy chamfered basalt base plinth (`y=40..47`)
    cv.hline(x0, x1, 40, stone[5])
    cv.hline(x0, x1, 41, pv[3])
    for y in range(42, 46):
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                col = kr[1]
            else:
                col = pv[3] if (x <= mx and y < 44) else (pv[2] if x <= mx else asph[2])
            cv.px(x, y, col)
    cv.px(mx, 43, st[4])
    cv.hline(x0, x1, 46, asph[1])
    cv.hline(x0, x1, 47, kr[0])


def _paint_wall_span_3h(
    cv: Canvas,
    x0: int,
    x1: int,
    *,
    kiln_brick_body: bool,
    tall_spear_fence: bool,
    seed: int = 131,
) -> None:
    """Shared 48px-tall retaining/factory wall span across `[x0, x1]` with exact datum lock."""
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    asph = cv.r["asphalt"]
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]

    # 1) Top Riveted Dark Cast-Iron Spear / Picket Fence (`y=10..19` or `y=12..19`)
    if tall_spear_fence:
        # Victorian town wrought-iron spear fence (`y=10..19`)
        cv.hline(x0, x1, 13, kr[1])
        cv.hline(x0, x1, 14, st[4])
        cv.hline(x0, x1, 18, st[3])
        cv.hline(x0, x1, 19, kr[1])
        for px_s in range(x0 + 2, x1 + 1, 4):
            cv.px(px_s, 10, st[5])
            cv.hline(px_s - 1, px_s + 1, 11, st[4])
            cv.px(px_s, 12, ch[4] if (px_s % 12 == 0) else ib[3])
            cv.vline(px_s, 12, 19, st[4])
            if px_s + 1 <= x1:
                cv.vline(px_s + 1, 12, 19, kr[1])
    else:
        # Heavy industrial factory riveted iron picket fence (`y=12..19`)
        cv.hline(x0, x1, 14, kr[1])
        cv.hline(x0, x1, 15, st[4])
        cv.hline(x0, x1, 18, st[2])
        cv.hline(x0, x1, 19, kr[1])
        for px_s in range(x0 + 2, x1 + 1, 4):
            cv.px(px_s, 12, st[5])
            cv.px(px_s, 13, st[4])
            cv.vline(px_s, 14, 19, st[3])
            if px_s + 1 <= x1:
                cv.vline(px_s + 1, 13, 19, kr[1])
            if px_s % 16 == 2:
                cv.px(px_s, 15, ch[4])

    # 2) Projecting Dressed-Basalt Coping Ledge (`y=20..24`)
    for x in range(x0, x1 + 1):
        xm = x % 16
        cv.px(x, 20, kr[1])
        cv.px(x, 21, pv[2] if xm == 9 else cn[5])
        cv.px(x, 22, pv[2] if xm == 9 else stone[4])
        cv.px(x, 23, pv[3] if xm % 2 == 0 else asph[3])
        cv.px(x, 24, kr[1])

    # 3) Retaining Wall Body (`y=25..39`)
    for y in range(25, 40):
        for x in range(x0, x1 + 1):
            if kiln_brick_body:
                col = kiln_brick_px(
                    cv,
                    x,
                    y,
                    y_origin=25,
                    seamless_w=cv.w,
                    soot_top_rows=1,
                    damp_bot_y=38,
                    seed=seed,
                )
            else:
                col = basalt_ashlar_px(
                    cv,
                    x,
                    y,
                    y_origin=25,
                    course_h=5,
                    tone=0 if y < 35 else -1,
                    seamless_w=cv.w,
                    seed=seed,
                )
            cv.px(x, y, col)

    # 4) Heavy Chamfered Basalt Base Plinth (`y=40..47`)
    for x in range(x0, x1 + 1):
        xm = x % 16
        cv.px(x, 40, stone[4] if xm != 7 else pv[2])
        cv.px(x, 41, pv[3] if xm != 7 else kr[1])
        for y in range(42, 46):
            if xm == 7:
                col = kr[1]
            elif y <= 43:
                col = pv[2] if (xm + y) % 3 != 0 else asph[3]
            else:
                col = asph[2] if (xm + y) % 2 == 0 else pv[1]
            cv.px(x, y, col)
        cv.px(x, 46, asph[1])
        cv.px(x, 47, kr[0])


# ---------------------------------------------------------------------------
# 8. sp-ogv2-bgen-compound-wall-4w (64x48, 4x3)
# ---------------------------------------------------------------------------


def build_compound_wall_4w(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(4, 3, pal)
    kr = cv.r["kuro"]

    _paint_wall_span_3h(cv, 14, 63, kiln_brick_body=True, tall_spear_fence=True, seed=131)
    _paint_wall_pier_3h(cv, 0, 13)
    # 1px pier cast shadow onto wall span
    cv.vline(14, 25, 45, kr[1])

    # Muted dark-sage ivy draping over basalt coping & kiln-brick (`x=22..58`, keeping `x=62..63` seam-clean)
    paint_sage_ivy_vine(cv, 34, 21, 42, max_half_w=6, x_min=16, x_max=60, seed=112)
    paint_sage_ivy_vine(cv, 50, 21, 35, max_half_w=4, x_min=16, x_max=60, seed=149)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 9. sp-ogv2-bgen-compound-wall-plain-4w (64x48, 4x3)
# ---------------------------------------------------------------------------


def build_compound_wall_plain_4w(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(4, 3, pal)
    kr = cv.r["kuro"]

    _paint_wall_span_3h(cv, 14, 63, kiln_brick_body=True, tall_spear_fence=True, seed=137)
    _paint_wall_pier_3h(cv, 0, 13)
    cv.vline(14, 25, 45, kr[1])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 10. sp-ogv2-bgen-wall-end-pier-1w (16x48, 1x3)
# ---------------------------------------------------------------------------


def build_wall_end_pier_1w(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(1, 3, pal)
    # Spans x=0..14 (`x=0` flush with preceding `compound-wall` `x=63` -> ZERO 1px seam gap!)
    _paint_wall_pier_3h(cv, 0, 14)
    return cv.to_image()


# ---------------------------------------------------------------------------
# 11 & 12. sp-ogv2-bgen-ind-wall-4w / sp-ogv2-bgen-ind-wall-ivy-4w (64x48, 4x3)
# ---------------------------------------------------------------------------


def _build_ind_wall_left(pal: BgenLoadedPalette, *, with_ivy: bool) -> Image.Image:
    cv = Canvas(4, 3, pal)
    kr = cv.r["kuro"]

    _paint_wall_span_3h(
        cv,
        14,
        63,
        kiln_brick_body=False,
        tall_spear_fence=False,
        seed=223 if with_ivy else 197,
    )
    _paint_wall_pier_3h(cv, 0, 13)
    cv.vline(14, 25, 45, kr[1])

    if with_ivy:
        paint_sage_ivy_vine(cv, 33, 21, 42, max_half_w=5, x_min=16, x_max=60, seed=227)
        paint_sage_ivy_vine(cv, 49, 21, 36, max_half_w=4, x_min=16, x_max=60, seed=251)

    return cv.to_image()


def build_ind_wall_4w(pal: BgenLoadedPalette) -> Image.Image:
    return _build_ind_wall_left(pal, with_ivy=False)


def build_ind_wall_ivy_4w(pal: BgenLoadedPalette) -> Image.Image:
    return _build_ind_wall_left(pal, with_ivy=True)


# ---------------------------------------------------------------------------
# 13 & 14. sp-ogv2-bgen-ind-wall-r-4w / sp-ogv2-bgen-ind-wall-r-ivy-4w (64x48, 4x3)
# ---------------------------------------------------------------------------


def _build_ind_wall_right(pal: BgenLoadedPalette, *, with_ivy: bool) -> Image.Image:
    cv = Canvas(4, 3, pal)

    # Left span `x=0..49` joins `iron-gear-gate` right pier (`x=63`) seamlessly with ZERO double-pier!
    _paint_wall_span_3h(
        cv,
        0,
        49,
        kiln_brick_body=False,
        tall_spear_fence=False,
        seed=311 if with_ivy else 283,
    )
    _paint_wall_pier_3h(cv, 50, 63)

    if with_ivy:
        paint_sage_ivy_vine(cv, 16, 21, 42, max_half_w=5, x_min=3, x_max=47, seed=317)
        paint_sage_ivy_vine(cv, 33, 21, 36, max_half_w=4, x_min=3, x_max=47, seed=337)

    return cv.to_image()


def build_ind_wall_r_4w(pal: BgenLoadedPalette) -> Image.Image:
    return _build_ind_wall_right(pal, with_ivy=False)


def build_ind_wall_r_ivy_4w(pal: BgenLoadedPalette) -> Image.Image:
    return _build_ind_wall_right(pal, with_ivy=True)


# ---------------------------------------------------------------------------
# 15. sp-ogv2-bgen-iron-gear-gate (64x64, 4x4)
# ---------------------------------------------------------------------------


def _paint_oxidized_cogwheel(cv: Canvas, cx: float, cy: float, r: float = 6.2, teeth: int = 8) -> None:
    """Crisp 8-tooth oxidized aged-bronze (`cha[2..6]`) & gunmetal cogwheel emblem."""
    st = cv.r["steel"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    ch = cv.r["cha"]

    ri = int(math.ceil(r + 2))
    for dy in range(-ri, ri + 1):
        for dx in range(-ri, ri + 1):
            px, py = int(round(cx + dx)), int(round(cy + dy))
            d = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            tooth_wave = math.cos(ang * teeth)

            if r - 0.35 <= d <= r + 1.3:
                if tooth_wave > 0.22:
                    cv.px(px, py, ch[5] if (dx + dy < 0) else ch[2])
            elif r - 2.1 <= d < r - 0.35:
                # Outer bronze gear rim with touch of verdigris patina
                if (dx + dy) < -r * 0.35:
                    col = ch[6]
                elif (px + py) % 5 == 0:
                    col = tl[3]
                elif (dx + dy) < r * 0.35:
                    col = ch[4]
                else:
                    col = ch[2]
                cv.px(px, py, col)
            elif d <= 2.0:
                cv.px(px, py, st[5] if (dx <= 0 and dy <= 0) else st[2])
            elif d < r - 2.1:
                spoke_w = abs(math.sin(ang * (teeth / 2.0))) * d
                if spoke_w < 0.92:
                    cv.px(px, py, ch[4] if (dx + dy <= 0) else ch[2])
                else:
                    cv.px(px, py, kr[1])
    cv.px(int(round(cx)), int(round(cy)), kr[0])


def build_iron_gear_gate(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(4, 4, pal)
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    asph = cv.r["asphalt"]
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]

    # 1) Twin Monumental Basalt & Kiln-Brick Gate Piers (`x=0..15` and `x=48..63`, `y=15..63`)
    #    Bottom-aligned (+16px) with `ind-wall`:
    #      - Wall fence rail `y=14..18`  <-> Gate outer iron tie-collar `y=30..34`
    #      - Wall basalt coping `y=20..24` <-> Gate basalt belt band `y=36..40`
    #      - Wall basalt plinth `y=40..47` <-> Gate basalt base plinth `y=56..63`
    for px0, px1, lcx, is_left_p in ((0, 15, 7, True), (48, 63, 56, False)):
        # Upper stepped 3/4 dressed-basalt pier capital (`y=15..19`)
        cv.rect(px0, 15, px1, 19, kr[1])
        cv.hline(px0 + 1, px1 - 1, 16, cn[5])
        cv.hline(px0 + 1, px1 - 1, 17, stone[4])
        cv.hline(px0 + 1, px1 - 1, 18, pv[3])

        # Kiln-brick pier shaft (`y=20..55`) with dressed-basalt corner quoins
        for y in range(20, 56):
            blk = (y - 20) // 5
            long_q = (blk % 2 == 0)
            for x in range(px0, px1 + 1):
                if x in (px0, px1):
                    col = kr[1]
                elif x <= px0 + (3 if long_q else 1):
                    col = pv[4] if (y - 20) % 5 != 4 else pv[1]
                elif x >= px1 - (3 if long_q else 1):
                    col = pv[2] if (y - 20) % 5 != 4 else kr[1]
                else:
                    col = kiln_brick_px(cv, x, y, y_origin=20, soot_top_rows=2, damp_bot_y=53, seed=173)
                cv.px(x, y, col)

        # Riveted gunmetal fence tie-lug on outer flank (`y=30..34`) where `ind-wall` iron rail meets pier
        tie_x0, tie_x1 = (px0, px0 + 2) if is_left_p else (px1 - 2, px1)
        cv.rect(tie_x0, 30, tie_x1, 34, kr[1])
        cv.hline(tie_x0, tie_x1, 31, st[4])
        cv.px((tie_x0 + tie_x1) // 2, 32, ch[4])

        # Flush Dressed-Basalt Mid-Belt (`y=36..40` == `ind-wall` coping `y=20..24` + 16!)
        cv.hline(px0, px1, 36, kr[1])
        cv.hline(px0 + 1, px1 - 1, 37, cn[5])
        cv.hline(px0 + 1, px1 - 1, 38, stone[4])
        cv.hline(px0 + 1, px1 - 1, 39, pv[3])
        cv.hline(px0, px1, 40, kr[1])

        # Heavy Chamfered Basalt Base Plinth (`y=56..63` == `ind-wall` plinth `y=40..47` + 16!)
        cv.hline(px0, px1, 56, stone[4])
        cv.hline(px0, px1, 57, pv[3])
        for y in range(58, 62):
            for x in range(px0, px1 + 1):
                if x in (px0, px1):
                    col = kr[1]
                else:
                    col = pv[2] if (x < (px0 + px1) // 2 or y == 58) else asph[2]
                cv.px(x, y, col)
        cv.px(lcx, 59, st[4])
        cv.hline(px0, px1, 62, asph[1])
        cv.hline(px0, px1, 63, kr[0])

        # Unlit Daytime Cast-Iron Pier Lantern atop Capital (`cx=lcx, y=2..14`)
        paint_daytime_lantern(cv, lcx, 9, pedestal=True, compact=False)

    # 2) Center (`x=16..47, y=3..23`): Riveted Dark Gunmetal Overhead Arch & Oxidized Bronze Cogwheel
    #    Strictly above `y=24` so ALL of `x=16..47, y=24..63` is 100% transparent!
    for x in range(16, 48):
        nx = (x - 31.5) / 16.5
        ya = int(round(5.0 + 7.0 * (nx * nx)))
        # Curved riveted gunmetal arch top chord
        cv.px(x, ya, kr[1])
        cv.px(x, ya + 1, st[5])
        cv.px(x, ya + 2, ib[3])
        cv.px(x, ya + 3, kr[1])
        # Cast-iron crest finials every 4px along arch crown
        if x % 4 == 2 and 18 <= x <= 45:
            cv.px(x, max(1, ya - 2), st[5])
            cv.px(x, max(1, ya - 1), kr[1])
        # Vertical wrought-iron grille bars down to lintel girder (`y=20`)
        if x % 3 == 1:
            cv.vline(x, ya + 4, 20, st[3])
            if x + 1 <= 47:
                cv.vline(x + 1, ya + 4, 20, kr[1])

    # Horizontal riveted gunmetal box-girder lintel chord (`y=20..23`)
    cv.hline(16, 47, 20, kr[1])
    cv.hline(16, 47, 21, st[4])
    for rx in range(18, 47, 4):
        cv.px(rx, 21, st[6] if rx % 8 == 2 else ch[4])
    cv.hline(16, 47, 22, st[2])
    cv.hline(16, 47, 23, kr[1])

    # Corner curved iron gusset knees ABOVE y=24? No — keep `x=16..47, y=24..63` 100% transparent!
    # Central Oxidized Bronze Cogwheel Emblem (`cx=31.5, cy=13.5, r=6.0`)
    cv.disc(31.5, 13.5, 6.8, 6.8, kr[1])
    _paint_oxidized_cogwheel(cv, 31.5, 13.5, r=5.9, teeth=8)

    # Strictly enforce 100% transparent walkable gate opening (`x=16..47, y=24..63`)
    cv.rect(16, 24, 47, 63, None)

    return cv.to_image()


# ===========================================================================
# Wave-B Module Specification Table (15 Structural Modules)
# ===========================================================================


WAVE_B_SPECS: list[tuple[dict[str, Any], Callable[[BgenLoadedPalette], Image.Image]]] = [
    (
        {
            "id": "sp-ogv2-bgen-viaduct-grand-stairs",
            "name": "고가철교 5칸 현무암·주철 대형 계단",
            "w": 5,
            "h": 8,
            "type": "structure",
            "tags": ["steampunk", "viaduct", "stairs", "basalt", "cast-iron"],
        },
        build_viaduct_grand_stairs,
    ),
    (
        {
            "id": "sp-ogv2-bgen-viaduct-arch-passage",
            "name": "고가철교 8칸 대형 관통 아치 통로",
            "w": 8,
            "h": 8,
            "type": "structure",
            "tags": ["steampunk", "viaduct", "arch", "passage", "tunnel"],
        },
        build_viaduct_arch_passage,
    ),
    (
        {
            "id": "sp-ogv2-bgen-viaduct-arch-workshop",
            "name": "고가철교 9칸 아치 하부 증기 공방",
            "w": 9,
            "h": 8,
            "type": "structure",
            "tags": ["steampunk", "viaduct", "arch", "workshop", "boiler"],
        },
        build_viaduct_arch_workshop,
    ),
    (
        {
            "id": "sp-ogv2-bgen-viaduct-arch-depot",
            "name": "고가철교 9칸 아치 하부 석탄·화물 창고",
            "w": 9,
            "h": 8,
            "type": "structure",
            "tags": ["steampunk", "viaduct", "arch", "depot", "minecart"],
        },
        build_viaduct_arch_depot,
    ),
    (
        {
            "id": "sp-ogv2-bgen-viaduct-wall-ivy",
            "name": "고가철교 3칸 가마벽돌·세이지 담쟁이 벽면",
            "w": 3,
            "h": 8,
            "type": "structure",
            "tags": ["steampunk", "viaduct", "wall", "kiln-brick", "sage-ivy"],
        },
        build_viaduct_wall_ivy,
    ),
    (
        {
            "id": "sp-ogv2-bgen-platform-curb-4w",
            "name": "증기역 승강장 현무암 연석·주철 난간 4칸",
            "w": 4,
            "h": 2,
            "type": "structure",
            "tags": ["steampunk", "station", "platform", "curb", "balustrade"],
        },
        build_platform_curb_4w,
    ),
    (
        {
            "id": "sp-ogv2-bgen-platform-stairs",
            "name": "증기역 승강장 3칸 석계단",
            "w": 3,
            "h": 2,
            "type": "structure",
            "tags": ["steampunk", "station", "platform", "stairs", "basalt"],
        },
        build_platform_stairs,
    ),
    (
        {
            "id": "sp-ogv2-bgen-compound-wall-4w",
            "name": "빅토리아 가마벽돌·주철 창살 남측 담장 (담쟁이) 4칸",
            "w": 4,
            "h": 3,
            "type": "structure",
            "tags": ["steampunk", "wall", "retaining-wall", "spear-fence", "sage-ivy"],
        },
        build_compound_wall_4w,
    ),
    (
        {
            "id": "sp-ogv2-bgen-compound-wall-plain-4w",
            "name": "빅토리아 가마벽돌·주철 창살 남측 담장 (기본) 4칸",
            "w": 4,
            "h": 3,
            "type": "structure",
            "tags": ["steampunk", "wall", "retaining-wall", "spear-fence", "kiln-brick"],
        },
        build_compound_wall_plain_4w,
    ),
    (
        {
            "id": "sp-ogv2-bgen-wall-end-pier-1w",
            "name": "남측 담장 마감 석조·벽돌 기둥 1칸",
            "w": 1,
            "h": 3,
            "type": "structure",
            "tags": ["steampunk", "wall", "end-pier", "basalt", "kiln-brick"],
        },
        build_wall_end_pier_1w,
    ),
    (
        {
            "id": "sp-ogv2-bgen-ind-wall-4w",
            "name": "공장 단지 현무암·철책 외벽 (좌기둥 기본) 4칸",
            "w": 4,
            "h": 3,
            "type": "structure",
            "tags": ["steampunk", "industrial", "wall", "basalt", "left-pier"],
        },
        build_ind_wall_4w,
    ),
    (
        {
            "id": "sp-ogv2-bgen-ind-wall-ivy-4w",
            "name": "공장 단지 현무암·철책 외벽 (좌기둥 담쟁이) 4칸",
            "w": 4,
            "h": 3,
            "type": "structure",
            "tags": ["steampunk", "industrial", "wall", "basalt", "sage-ivy"],
        },
        build_ind_wall_ivy_4w,
    ),
    (
        {
            "id": "sp-ogv2-bgen-ind-wall-r-4w",
            "name": "공장 단지 현무암·철책 외벽 (우기둥 기본) 4칸",
            "w": 4,
            "h": 3,
            "type": "structure",
            "tags": ["steampunk", "industrial", "wall", "basalt", "right-pier"],
        },
        build_ind_wall_r_4w,
    ),
    (
        {
            "id": "sp-ogv2-bgen-ind-wall-r-ivy-4w",
            "name": "공장 단지 현무암·철책 외벽 (우기둥 담쟁이) 4칸",
            "w": 4,
            "h": 3,
            "type": "structure",
            "tags": ["steampunk", "industrial", "wall", "right-pier", "sage-ivy"],
        },
        build_ind_wall_r_ivy_4w,
    ),
    (
        {
            "id": "sp-ogv2-bgen-iron-gear-gate",
            "name": "공장 단지 주철 톱니바퀴 아치 정문 4×4",
            "w": 4,
            "h": 4,
            "type": "structure",
            "tags": ["steampunk", "industrial", "gate", "gear", "arch"],
        },
        build_iron_gear_gate,
    ),
]


# ===========================================================================
# 2x QA Sheet Renderer (Including Seamless Assembled Viaduct & Wall Strips!)
# ===========================================================================


def _load_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            "/home/main/.local/share/fonts/NanumSquareNeo-cBd.ttf",
            "/home/main/.local/share/fonts/NanumBarunGothicBold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
        if bold
        else [
            "/home/main/.local/share/fonts/NanumSquareNeo-bRg.ttf",
            "/home/main/.local/share/fonts/NanumBarunGothic.ttf",
            "/home/main/.local/share/fonts/NanumSquareNeo-cBd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    )
    for fp in candidates:
        p = Path(fp)
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def _make_cobble_ground_1x(w: int, h: int, pal: BgenLoadedPalette) -> Image.Image:
    """Subtle weathered dark basalt cobblestone backdrop (1x) to prove transparent walkthrough arches."""
    pv = pal.ramps["pavement"]
    asph = pal.ramps["asphalt"]
    kr = pal.ramps["kuro"]
    buf = np.zeros((h, w, 4), dtype=np.uint8)
    for y in range(h):
        row = y // 3
        sy = y % 3
        off = (row % 2) * 3
        for x in range(w):
            bx = (x + off) % 6
            hsh = _h2((x + off) // 6, row, 991)
            if sy == 2 or bx == 5:
                rgb = kr[1]
            else:
                rgb = pv[2] if (hsh % 3 == 0 and sy == 0) else (asph[2] if hsh % 2 == 0 else asph[1])
            buf[y, x] = (rgb[0], rgb[1], rgb[2], 255)
    return Image.fromarray(buf, mode="RGBA")


def render_qa_sheet_2x(
    entries: list[dict[str, Any]],
    pal: BgenLoadedPalette,
    out_path: Path,
) -> None:
    """Render 2x QA sheet with Seamless Assembled Viaduct & Wall+Gate Strips + 15 Module Cards."""
    scale = 2
    cols = 3
    rows = (len(entries) + cols - 1) // cols  # 5 rows of 3 cards
    pad = 16
    gap = 12
    cell_w = 416
    cell_h = 330  # Fits 128px-tall (256px at 2x) viaduct arches cleanly with zero text clip
    sheet_w = pad * 2 + cols * cell_w + (cols - 1) * gap  # 1304px

    header_h = 56
    viaduct_panel_h = 314   # 256px 2x viaduct strip + title & border padding
    walls_panel_h = 204     # 128px 2x wall+gate strip + platform/compound strip side-by-side
    grid_y0 = header_h + viaduct_panel_h + gap + walls_panel_h + gap
    sheet_h = grid_y0 + rows * cell_h + (rows - 1) * gap + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (15, 19, 26, 255))
    draw = ImageDraw.Draw(sheet)
    font_title = _load_font(15, bold=True)
    font_sec = _load_font(12, bold=True)
    font_label = _load_font(11, bold=True)
    font_meta = _load_font(10, bold=False)

    draw.text(
        (pad, 11),
        "Steampunk Viaduct, Platform, Retaining Walls & Gear Gate — Wave B (ogv2-bgen-wave-b) | 2x Crisp Scale",
        fill=(226, 232, 240, 255),
        font=font_title,
    )
    draw.text(
        (pad, 32),
        "100% Locked fable-city.json (pv=0, av=0, pb=0) | Zero Yellow-Slop (Y/O/S = 0.00%) | Daytime Glass | Exact 0px Horizontal Seam Alignment",
        fill=(148, 163, 184, 255),
        font=font_meta,
    )

    loaded_imgs: dict[str, Image.Image] = {
        item["id"]: Image.open(PIECES_DIR / item["file"]).convert("RGBA")
        for item in entries
    }

    # -----------------------------------------------------------------------
    # PANEL A: Seamless Assembled 2x Viaduct Strip (544x128 -> 1088x256 at 2x)
    #   grand-stairs + wall-ivy + arch-workshop + arch-passage + arch-depot
    # -----------------------------------------------------------------------
    pa_y0 = header_h
    draw.rounded_rectangle(
        [pad, pa_y0, sheet_w - pad - 1, pa_y0 + viaduct_panel_h - 1],
        radius=6,
        fill=(20, 25, 34, 255),
        outline=(56, 189, 248, 140),
        width=1,
    )
    draw.text(
        (pad + 12, pa_y0 + 8),
        "SEAMLESS ASSEMBLED VIADUCT STRIP (2x, 0px Gap): grand-stairs (5x8) + wall-ivy (3x8) + arch-workshop (9x8) + arch-passage (8x8, Walkable Cobble Tunnel) + arch-depot (9x8)",
        fill=(241, 245, 249, 255),
        font=font_sec,
    )
    draw.text(
        (pad + 12, pa_y0 + 25),
        "Datum Lock Check: Top Basalt Cornice (y=0..11) | Victorian Kiln-Brick Spandrel (y=12..91) | Heavy Basalt Ashlar Plinth (y=92..127) | Tunnel Opening x=32..95, y=36..127 Alpha=0",
        fill=(125, 211, 192, 255),
        font=font_meta,
    )

    viaduct_order = [
        "sp-ogv2-bgen-viaduct-grand-stairs",
        "sp-ogv2-bgen-viaduct-wall-ivy",
        "sp-ogv2-bgen-viaduct-arch-workshop",
        "sp-ogv2-bgen-viaduct-arch-passage",
        "sp-ogv2-bgen-viaduct-arch-depot",
    ]
    total_vw = sum(loaded_imgs[k].width for k in viaduct_order)  # 544px
    strip_v_1x = _make_cobble_ground_1x(total_vw, 128, pal)
    vx_cur = 0
    for k in viaduct_order:
        im_piece = loaded_imgs[k]
        strip_v_1x.alpha_composite(im_piece, (vx_cur, 0))
        vx_cur += im_piece.width

    strip_v_2x = strip_v_1x.resize((total_vw * scale, 128 * scale), Image.NEAREST)
    vx_pos = pad + (sheet_w - pad * 2 - strip_v_2x.width) // 2
    vy_pos = pa_y0 + 46
    sheet.alpha_composite(strip_v_2x, (vx_pos, vy_pos))
    draw.rectangle(
        [vx_pos - 1, vy_pos - 1, vx_pos + strip_v_2x.width, vy_pos + strip_v_2x.height],
        outline=(51, 65, 85, 255),
        width=1,
    )

    # -----------------------------------------------------------------------
    # PANEL B: Seamless Assembled Retaining Wall + Gear Gate Strip (2x)
    #          + Assembled Platform & Compound Wall + End Pier Strips (2x)
    # -----------------------------------------------------------------------
    pb_y0 = pa_y0 + viaduct_panel_h + gap
    draw.rounded_rectangle(
        [pad, pb_y0, sheet_w - pad - 1, pb_y0 + walls_panel_h - 1],
        radius=6,
        fill=(20, 25, 34, 255),
        outline=(56, 189, 248, 140),
        width=1,
    )
    draw.text(
        (pad + 12, pb_y0 + 8),
        "SEAMLESS RETAINING WALL + GEAR GATE STRIP (2x): ind-wall + ind-wall-ivy + iron-gear-gate + ind-wall-r   |   PLATFORM & SOUTH COMPOUND WALL STRIPS (2x)",
        fill=(241, 245, 249, 255),
        font=font_sec,
    )
    draw.text(
        (pad + 12, pb_y0 + 25),
        "Zero Double-Pier Clash at Gate | Gate Opening x=16..47, y=24..63 Alpha=0 | Flush Basalt Coping (y=20..24 == Gate y=36..40) & Base Plinth (y=40..47 == Gate y=56..63)",
        fill=(125, 211, 192, 255),
        font=font_meta,
    )

    # Left sub-strip: ind-wall-4w + ind-wall-ivy-4w + iron-gear-gate + ind-wall-r-4w (256x64 -> 512x128 at 2x)
    gate_seq = [
        ("sp-ogv2-bgen-ind-wall-4w", 16),
        ("sp-ogv2-bgen-ind-wall-ivy-4w", 16),
        ("sp-ogv2-bgen-iron-gear-gate", 0),
        ("sp-ogv2-bgen-ind-wall-r-4w", 16),
    ]
    gw_1x = sum(loaded_imgs[k].width for k, _ in gate_seq)  # 256px
    strip_g_1x = _make_cobble_ground_1x(gw_1x, 64, pal)
    gx_cur = 0
    for k, y_off in gate_seq:
        im_p = loaded_imgs[k]
        strip_g_1x.alpha_composite(im_p, (gx_cur, y_off))
        gx_cur += im_p.width
    strip_g_2x = strip_g_1x.resize((gw_1x * scale, 64 * scale), Image.NEAREST)
    gx_pos = pad + 16
    gy_pos = pb_y0 + 54
    sheet.alpha_composite(strip_g_2x, (gx_pos, gy_pos))
    draw.rectangle(
        [gx_pos - 1, gy_pos - 1, gx_pos + strip_g_2x.width, gy_pos + strip_g_2x.height],
        outline=(51, 65, 85, 255),
        width=1,
    )

    # Middle sub-strip: compound-wall-4w + compound-wall-plain-4w + wall-end-pier-1w (144x48 -> 288x96 at 2x)
    comp_seq = [
        "sp-ogv2-bgen-compound-wall-4w",
        "sp-ogv2-bgen-compound-wall-plain-4w",
        "sp-ogv2-bgen-wall-end-pier-1w",
    ]
    cw_1x = sum(loaded_imgs[k].width for k in comp_seq)  # 144px
    strip_c_1x = _make_cobble_ground_1x(cw_1x, 48, pal)
    cx_cur = 0
    for k in comp_seq:
        im_p = loaded_imgs[k]
        strip_c_1x.alpha_composite(im_p, (cx_cur, 0))
        cx_cur += im_p.width
    strip_c_2x = strip_c_1x.resize((cw_1x * scale, 48 * scale), Image.NEAREST)
    cx_pos = gx_pos + strip_g_2x.width + 20
    cy_pos = gy_pos + 32
    sheet.alpha_composite(strip_c_2x, (cx_pos, cy_pos))
    draw.rectangle(
        [cx_pos - 1, cy_pos - 1, cx_pos + strip_c_2x.width, cy_pos + strip_c_2x.height],
        outline=(51, 65, 85, 255),
        width=1,
    )

    # Right sub-strip: symmetric 3-piece platform strip: platform-curb-4w + platform-stairs + platform-curb-4w (176x32 -> 352x64 at 2x)
    plat_seq = [
        "sp-ogv2-bgen-platform-curb-4w",
        "sp-ogv2-bgen-platform-stairs",
        "sp-ogv2-bgen-platform-curb-4w",
    ]
    pw_1x = sum(loaded_imgs[k].width for k in plat_seq)  # 176px -> 352px at 2x
    strip_p_1x = _make_cobble_ground_1x(pw_1x, 32, pal)
    px_cur = 0
    for k in plat_seq:
        im_p = loaded_imgs[k]
        strip_p_1x.alpha_composite(im_p, (px_cur, 0))
        px_cur += im_p.width
    strip_p_2x = strip_p_1x.resize((pw_1x * scale, 32 * scale), Image.NEAREST)
    px_pos = cx_pos + strip_c_2x.width + 20
    py_pos = gy_pos + 64
    sheet.alpha_composite(strip_p_2x, (px_pos, py_pos))
    draw.rectangle(
        [px_pos - 1, py_pos - 1, px_pos + strip_p_2x.width, py_pos + strip_p_2x.height],
        outline=(51, 65, 85, 255),
        width=1,
    )

    # -----------------------------------------------------------------------
    # PANEL C: 15 Individual Module Inspection Cards (2x Scale on Tile Grid)
    # -----------------------------------------------------------------------
    chk_a = (26, 33, 42, 255)
    chk_b = (32, 40, 50, 255)
    grid_tile = TILE_SIZE * scale  # 32px = 16px at 2x

    for idx, item in enumerate(entries):
        c = idx % cols
        r = idx // cols
        x0 = pad + c * (cell_w + gap)
        y0 = grid_y0 + r * (cell_h + gap)

        draw.rounded_rectangle(
            [x0, y0, x0 + cell_w - 1, y0 + cell_h - 1],
            radius=6,
            fill=(20, 25, 34, 255),
            outline=(51, 65, 85, 255),
            width=1,
        )

        sx0, sy0 = x0 + 10, y0 + 46
        sw, sh = cell_w - 20, cell_h - 56
        for gy in range(0, sh, grid_tile):
            for gx in range(0, sw, grid_tile):
                col = chk_a if ((gx // grid_tile) + (gy // grid_tile)) % 2 == 0 else chk_b
                draw.rectangle(
                    [
                        sx0 + gx,
                        sy0 + gy,
                        min(sx0 + sw - 1, sx0 + gx + grid_tile - 1),
                        min(sy0 + sh - 1, sy0 + gy + grid_tile - 1),
                    ],
                    fill=col,
                )
        draw.rectangle([sx0, sy0, sx0 + sw - 1, sy0 + sh - 1], outline=(45, 55, 72, 255), width=1)

        im = loaded_imgs[item["id"]]
        scaled = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        px = sx0 + (sw - scaled.width) // 2
        py = sy0 + (sh - scaled.height) // 2
        sheet.alpha_composite(scaled, (px, py))

        draw.text(
            (x0 + 10, y0 + 8),
            f"{idx + 1}. {item['name']}",
            fill=(241, 245, 249, 255),
            font=font_label,
        )
        stats_line = (
            f"{item['id']} | {item['widthPx']}x{item['heightPx']} ({item['w']}x{item['h']}) | "
            f"Y/O/S={item['yellowOrangeStrawPct']:.2f}% | cha={item['agedBronzeChaPct']:.2f}%"
        )
        draw.text(
            (x0 + 10, y0 + 26),
            stats_line,
            fill=(125, 211, 192, 255),
            font=font_meta,
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def main() -> None:
    bgen_pal = load_bgen_palette(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    yos_rgb: set[RGB] = set()
    for rname in ("yellow", "orange", "straw"):
        yos_rgb.update(bgen_pal.ramps[rname])
    cha_rgb: set[RGB] = set(bgen_pal.ramps["cha"])

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)

    manifest_items: list[dict[str, Any]] = []
    built_arrays: dict[str, np.ndarray] = {}
    print(f"Authoring {len(WAVE_B_SPECS)} Wave-B Steampunk Structural Modules -> {PIECES_DIR}")

    for meta, builder in WAVE_B_SPECS:
        pid = meta["id"]
        exp_w = int(meta["w"]) * TILE_SIZE
        exp_h = int(meta["h"]) * TILE_SIZE
        img = builder(bgen_pal)
        if img.size != (exp_w, exp_h):
            raise AssertionError(f"{pid}: expected {exp_w}x{exp_h}, got {img.width}x{img.height}")

        out_png = PIECES_DIR / f"{pid}.png"
        img.save(out_png)

        rep = verify_sprite(out_png, allowed_rgb, forbid_pure_black=True)
        if not rep.ok:
            raise AssertionError(f"{pid} failed verify_sprite: {rep.errors}")
        assert rep.palette_violations == 0, f"{pid}: pv={rep.palette_violations}"
        assert rep.alpha_violations == 0, f"{pid}: av={rep.alpha_violations}"
        assert rep.pure_black_pixels == 0, f"{pid}: pb={rep.pure_black_pixels}"

        arr = np.asarray(img)
        built_arrays[pid] = arr
        opaque_mask = arr[:, :, 3] == 255
        opaque_px = arr[opaque_mask][:, :3]
        total_opaque = int(opaque_px.shape[0])
        yos_count = sum(1 for r, g, b in opaque_px.tolist() if (r, g, b) in yos_rgb)
        cha_count = sum(1 for r, g, b in opaque_px.tolist() if (r, g, b) in cha_rgb)
        yos_pct = (100.0 * yos_count / total_opaque) if total_opaque else 0.0
        cha_pct = (100.0 * cha_count / total_opaque) if total_opaque else 0.0

        assert yos_pct <= 0.5, f"{pid}: yellow+orange+straw={yos_pct:.2f}% exceeds 0.5% strict limit!"
        assert cha_pct <= 6.0, f"{pid}: aged-bronze cha={cha_pct:.2f}% exceeds 6.0% restraint limit!"

        # Mandatory walkable transparent opening assertions
        if pid == "sp-ogv2-bgen-viaduct-arch-passage":
            tunnel_alpha = arr[36:128, 32:96, 3]
            assert int(np.count_nonzero(tunnel_alpha)) == 0, (
                f"{pid}: tunnel opening x=32..95, y=36..127 must be 100% transparent!"
            )
        elif pid == "sp-ogv2-bgen-iron-gear-gate":
            gate_alpha = arr[24:64, 16:48, 3]
            assert int(np.count_nonzero(gate_alpha)) == 0, (
                f"{pid}: gate opening x=16..47, y=24..63 must be 100% transparent!"
            )
        elif pid == "sp-ogv2-bgen-viaduct-grand-stairs":
            assert total_opaque == exp_w * exp_h, f"{pid}: grand stairs must be 100% opaque!"

        entry = {
            "id": pid,
            "file": f"{pid}.png",
            "name": meta["name"],
            "w": int(meta["w"]),
            "h": int(meta["h"]),
            "widthPx": exp_w,
            "heightPx": exp_h,
            "type": meta["type"],
            "tags": meta["tags"],
            "opaquePixels": rep.opaque_pixels,
            "uniqueColors": rep.unique_colors,
            "paletteViolations": rep.palette_violations,
            "alphaViolations": rep.alpha_violations,
            "pureBlackPixels": rep.pure_black_pixels,
            "yellowOrangeStrawPixels": yos_count,
            "yellowOrangeStrawPct": round(yos_pct, 2),
            "agedBronzeChaPixels": cha_count,
            "agedBronzeChaPct": round(cha_pct, 2),
            "oklabDlSpan": round(rep.oklab_dl_span, 2),
            "adjOklabDl": round(rep.adj_oklab_dl, 2),
            "pixelSha256": rep.pixel_sha256,
        }
        manifest_items.append(entry)
        print(
            f"  [PASS] {pid:36s} {exp_w:3d}x{exp_h:<3d} ({meta['w']:2d}x{meta['h']}) | "
            f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} | "
            f"Y/O/S={yos_pct:4.2f}% cha={cha_pct:4.2f}% | pv=0 av=0 pb=0"
        )

    # Mechanical Horizontal Seam Alignment Verification across all 5 Viaduct pieces!
    viaduct_ids = [
        "sp-ogv2-bgen-viaduct-grand-stairs",
        "sp-ogv2-bgen-viaduct-wall-ivy",
        "sp-ogv2-bgen-viaduct-arch-workshop",
        "sp-ogv2-bgen-viaduct-arch-passage",
        "sp-ogv2-bgen-viaduct-arch-depot",
    ]
    ref_left_col = built_arrays["sp-ogv2-bgen-viaduct-wall-ivy"][:, 0, :]
    ref_right_col = built_arrays["sp-ogv2-bgen-viaduct-wall-ivy"][:, -1, :]
    for vid in viaduct_ids:
        va = built_arrays[vid]
        assert np.array_equal(va[:, 0, :], ref_left_col), f"{vid}: left column x=0 diverges from viaduct datum!"
        assert np.array_equal(va[:, -1, :], ref_right_col), f"{vid}: right column x=w-1 diverges from viaduct datum!"
    print("  [SEAM-LOCK PASS] All 5 Viaduct modules share 100% identical x=0 and x=w-1 16px-periodic datum columns!")

    render_qa_sheet_2x(manifest_items, bgen_pal, QA_SHEET_PATH)

    manifest_doc = {
        "schema": "oprn-ogv2-pilot-manifest/1",
        "packId": "sp-ogv2-bgen-wave-b",
        "title": "Steampunk Viaduct, Platform, Retaining Wall & Gear Gate Structural Modules — Wave B",
        "version": "1.0.0",
        "theme": "steampunk-city",
        "pilotOnly": True,
        "palette": PALETTE_REL,
        "piecesDir": "pieces",
        "qaSheet": "qa/qa-sheet-wave-b.png",
        "summary": {
            "totalItems": len(manifest_items),
            "allVerified": True,
            "totalPaletteViolations": 0,
            "totalAlphaViolations": 0,
            "totalPureBlackPixels": 0,
            "maxYellowOrangeStrawPct": max(i["yellowOrangeStrawPct"] for i in manifest_items),
            "maxAgedBronzeChaPct": max(i["agedBronzeChaPct"] for i in manifest_items),
        },
        "items": manifest_items,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote manifest -> {MANIFEST_PATH}")
    print(f"Wrote 2x QA contact & seamless strip sheet -> {QA_SHEET_PATH}")


if __name__ == "__main__":
    main()
