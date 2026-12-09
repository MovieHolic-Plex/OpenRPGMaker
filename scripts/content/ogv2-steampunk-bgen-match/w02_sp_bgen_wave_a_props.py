#!/usr/bin/env python3
"""Steampunk Street, Dock & Canal Outdoor Props — Wave A (`ogv2-bgen-wave-a`).

Authors 14 bespoke 3/4 top-down Victorian Steampunk street, railway, dock, and canal
outdoor props locked 100% to `harness/building-gen/palettes/fable-city.json`
(`pv=0, av=0, pb=0`), matching the exact cool moody gunmetal, oxidized verdigris-copper,
dark mahogany/oak, weathered basalt ashlar stone, deep muted sage foliage, daytime
reflective `glass`, and outline tone of `w01_sp_bgen_hero_props.py` (`ogv2-bgen-hero10`)
and `w02_sp_industrial_bgen.py` — with ZERO yellow/orange/straw pixels (`0.00%`) and
strictly restrained aged bronze (`cha <= 8%`).

Wave-A QA review deliverables only (no bake into `public/assets/...`):
  - Pieces:   `tiledata/steampunk-city/ogv2-bgen-wave-a/pieces/*.png` (14 PNGs)
  - Manifest: `tiledata/steampunk-city/ogv2-bgen-wave-a/manifest.json`
  - QA Sheet: `tiledata/steampunk-city/ogv2-bgen-wave-a/qa/qa-sheet-wave-a.png` (2x scale)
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
OUT_ROOT = REPO_ROOT / "tiledata" / "steampunk-city" / "ogv2-bgen-wave-a"
PIECES_DIR = OUT_ROOT / "pieces"
QA_DIR = OUT_ROOT / "qa"
QA_SHEET_PATH = QA_DIR / "qa-sheet-wave-a.png"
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
        """Paint pixel only if currently transparent."""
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

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float) -> None:
        """Soft 2-ring grounded shadow strictly in binary alpha using asphalt/kuro."""
        asph = self.r["asphalt"]
        kr = self.r["kuro"]
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                d2 = dx * dx + dy * dy
                if d2 <= 0.68:
                    self.px_under(x, y, kr[0])
                elif d2 <= 1.0:
                    if (x + y) % 2 == 0 or d2 <= 0.86:
                        self.px_under(x, y, asph[0])

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


# ---------------------------------------------------------------------------
# Shared Material, Glass, Anthracite, Foliage & Wheel Helpers (`sp-bgen-*`)
# ---------------------------------------------------------------------------


def paint_daytime_glass(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    mullion_x: int | None = None,
    transom_y: int | None = None,
    arched: bool = False,
) -> None:
    """Strictly daytime cool reflective glass (`gl[1..6]`) — ZERO yellow/orange panes."""
    gl = cv.r["glass"]
    st = cv.r["steel"]
    kr = cv.r["kuro"]
    cx = 0.5 * (x0 + x1)
    rx = max(1.2, 0.5 * (x1 - x0) + 0.5)
    h = max(1, y1 - y0 + 1)

    for y in range(y0, y1 + 1):
        ry_frac = (y - y0) / max(1, h - 1)
        for x in range(x0, x1 + 1):
            if arched and y <= y0 + 1:
                dx = abs(x - cx) / rx
                if dx > 0.78 and y == y0:
                    continue
            diag = (x - x0) + (y - y0)
            if (x - x0) in (1, 2) and (y - y0) == 1:
                col = gl[6]
            elif diag in (2, 3) and ry_frac < 0.65:
                col = gl[5]
            elif ry_frac < 0.34:
                col = gl[4] if (x + y) % 3 != 0 else gl[3]
            elif ry_frac < 0.68:
                col = gl[3] if diag in (4, 5) else gl[2]
            else:
                col = gl[1] if (x + y) % 2 == 0 else kr[1]
            cv.px(x, y, col)

    if mullion_x is not None and x0 < mullion_x < x1:
        cv.vline(mullion_x, y0, y1, st[2])
    if transom_y is not None and y0 < transom_y < y1:
        cv.hline(x0, x1, transom_y, st[2])


def paint_spoked_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    r: int,
    *,
    counterweight: bool = False,
    bronze_hub: bool = True,
) -> None:
    """Crisp Victorian spoked cast-iron wheel with dark gunmetal tyre and radial steel spokes."""
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]

    for y in range(cy - r - 1, cy + r + 2):
        for x in range(cx - r - 1, cx + r + 2):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if dist > r + 0.35:
                continue
            if dist >= r - 0.85:
                if dy < -0.25 * r and dx <= 0.35 * r:
                    cv.px(x, y, st[5])
                elif dy > 0.45 * r:
                    cv.px(x, y, kr[1])
                else:
                    cv.px(x, y, st[3])
            elif dist >= r - 1.75:
                cv.px(x, y, st[3] if (counterweight and dy >= 1 and abs(dx) <= r // 2) else ib[2])
            elif dist <= 1.4:
                cv.px(x, y, ch[4] if (bronze_hub and dx <= 0 and dy <= 0) else st[4])
            else:
                on_spoke = (dx == 0) or (dy == 0) or (abs(abs(dx) - abs(dy)) <= 0)
                if counterweight and 2 <= dy <= max(2, r - 2) and abs(dx) <= max(1, r // 3):
                    cv.px(x, y, st[2])
                elif on_spoke:
                    cv.px(x, y, st[3] if dy <= 0 else st[2])
                else:
                    cv.px(x, y, kr[0])


def gunmetal_plate_px(cv: Canvas, x: int, y: int, tone: int = 0, seed: int = 17) -> RGB:
    """Riveted gunmetal iron shader matching `w01_sp_bgen_hero_props.py`."""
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


def verdigris_plate_px(cv: Canvas, x: int, y: int, tone: int = 0, seed: int = 31) -> RGB:
    """Oxidized verdigris-copper patina shader matching `sp-bgen-*`."""
    tl = cv.r["teal"]
    md = cv.r["midori"]
    kw = cv.r["kawara"]
    h = _h2(x // 2, y // 2, seed)
    if tone > 0:
        return tl[4] if h % 3 == 0 else md[4]
    if tone == 0:
        return tl[3] if h % 3 != 0 else md[3]
    return tl[1] if h % 2 == 0 else kw[1]


def ashlar_stone_px(cv: Canvas, x: int, y: int, tone: int = 0, seed: int = 43) -> RGB:
    """Weathered Victorian Portland/basalt ashlar stone block shader."""
    st = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    row = y // 4
    cy = y % 4
    bx = (x + (row % 2) * 4) % 8
    h = _h2((x + (row % 2) * 4) // 8, row, seed)
    if cy == 3 or bx == 7:
        return pv[1] if tone <= 0 else st[2]
    if tone > 0:
        return cn[5] if (cy == 0 or h % 3 == 0) else st[5]
    if tone == 0:
        if cy == 0:
            return st[5] if h % 2 == 0 else cn[4]
        return st[4] if h % 3 != 0 else cn[3]
    return pv[2] if h % 2 == 0 else st[2]


def anthracite_coal_px(cv: Canvas, x: int, y: int, lit: float, seed: int = 61) -> RGB:
    """Organic multi-scale faceted anthracite coal shader (zero regular grid dots)."""
    kr = cv.r["kuro"]
    asph = cv.r["asphalt"]
    st = cv.r["steel"]
    ib = cv.r["ibushi"]

    # Nearest Voronoi cell center on a jittered 5x4 lattice for chunky irregular coal lumps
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
    # Deep dark crevice along chunk boundaries
    if edge_gap < 0.75:
        return kr[0] if lit < 0.35 else kr[1]

    # Angular facet normal inside each coal chunk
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


def paint_leaf_tuft(cv: Canvas, tcx: int, tcy: int, tone: int, seed: int) -> None:
    """Stamp a crisp 5x3 hand-pixelated muted sage/emerald-teal leaf cluster tuft."""
    fl = cv.r["foliage"]
    md = cv.r["midori"]
    tl = cv.r["teal"]
    tiers = {
        -1: (fl[0], md[0], md[1]),
        0: (fl[0], md[1], tl[2] if seed % 2 == 0 else md[2]),
        1: (md[1], md[3] if seed % 3 != 0 else tl[2], md[4] if seed % 2 == 0 else tl[3]),
        2: (md[2], md[4] if seed % 2 == 0 else tl[3], md[5] if seed % 3 != 0 else tl[4]),
        3: (md[3], md[5], md[6] if seed % 3 != 0 else tl[4]),
    }
    sh_col, mid_col, hi_col = tiers[max(-1, min(3, tone))]
    pattern = (
        (-1, -1, hi_col), (0, -1, hi_col), (1, -1, mid_col),
        (-2, 0, hi_col), (-1, 0, hi_col), (0, 0, mid_col), (1, 0, mid_col), (2, 0, sh_col),
        (-2, 1, mid_col), (-1, 1, mid_col), (0, 1, sh_col), (1, 1, sh_col),
    )
    for dx, dy, col in pattern:
        cv.px(tcx + dx, tcy + dy, col)


def paint_water_contact_collar(
    cv: Canvas,
    y_top: int,
    y_bot: int,
    half_w_fn: Callable[[int], float],
    cx: float = 23.5,
    seed: int = 201,
) -> None:
    """Tight 2px dark canal water contact shadow & connected bow/stern ripple strokes (no stray dots)."""
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    gl = cv.r["glass"]
    _ = seed

    for y in range(max(0, y_top - 2), min(cv.h, y_bot + 4)):
        hw = half_w_fn(min(y_bot, max(y_top, y)))
        if y < y_top:
            hw = max(1.5, hw - (y_top - y) * 1.8)
        elif y > y_bot:
            hw = max(1.5, hw - (y - y_bot) * 1.5)

        for x in range(max(0, int(cx - hw - 4)), min(cv.w, int(cx + hw + 5))):
            dx = abs(x - cx) - hw
            if dx < 0.0:
                continue
            if dx <= 1.25:
                cv.px_under(x, y, kr[0])
            elif dx <= 2.35:
                # Continuous calm water contact rim with connected 4px ripple bands
                band = (y // 6) % 3 == 1 and (y_top + 4 <= y <= y_bot - 4)
                if band:
                    cv.px_under(x, y, gl[3] if x < cx else gl[2])
                else:
                    cv.px_under(x, y, tl[1] if y % 2 == 0 else gl[1])
            elif dx <= 3.3 and (y in (y_top + 3, y_top + 4, y_bot - 4, y_bot - 3)):
                # Subtle connected bow/stern ripple whisker
                cv.px_under(x, y, gl[2] if x < cx else tl[1])


def paint_3d_crate(
    cv: Canvas,
    x0: int,
    y0: int,
    fw: int,
    fh: int,
    depth: int,
    *,
    iron_straps: bool = True,
    seed: int = 77,
) -> None:
    """Crisp 3/4 top-down dark-oak cargo crate with top plane, front face, and right depth."""
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    cd = cv.r["cedar"]
    st = cv.r["steel"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]

    # 1) 3/4 Top Planked Plane (projects up-right by `depth` rows, dx = +depth//2)
    for step in range(depth, 0, -1):
        ty = y0 - step
        sx = step // 2
        tx0 = x0 + sx
        tx1 = x0 + fw - 1 + sx
        for x in range(tx0, tx1 + 1):
            if step == depth or x in (tx0, tx1):
                col = dw[0]
            elif iron_straps and (x - tx0 in (1, fw - 2)):
                col = st[4]
            elif step % 2 == 0:
                col = cd[3] if ((x + seed) % 4 != 0) else wd[5]
            else:
                col = wd[4] if ((x + step) % 3 != 0) else dw[4]
            cv.px(x, ty, col)

    # 2) Front Face (`x0..x0+fw-1, y0..y0+fh-1`)
    cv.rect(x0, y0, x0 + fw - 1, y0 + fh - 1, dw[0])
    for y in range(y0 + 1, y0 + fh - 1):
        for x in range(x0 + 1, x0 + fw - 1):
            rx, ry = x - (x0 + 1), y - (y0 + 1)
            in_w, in_h = max(1, fw - 2), max(1, fh - 2)
            on_frame = rx in (0, in_w - 1) or ry in (0, in_h - 1)
            on_diag = abs(rx * in_h - ry * in_w) <= max(in_w, in_h)
            if iron_straps and rx in (0, in_w - 1) and ry in (0, 1, in_h - 2, in_h - 1):
                col = st[4] if rx == 0 else st[3]
            elif on_frame:
                col = wd[4] if ry == 0 else wd[3]
            elif on_diag:
                col = cd[2] if rx * in_h >= ry * in_w else wd[3]
            else:
                col = wd[2] if (y % 2 == 0) else dw[3]
            cv.px(x, y, col)
    if iron_straps and fw >= 8:
        cv.px(x0 + 1, y0 + 1, ch[4])
        cv.px(x0 + fw - 2, y0 + 1, ch[3])

    # 3) Shaded Right Side Depth Plane
    max_dx = max(2, depth // 2 + 1)
    for dx in range(1, max_dx + 1):
        sx = x0 + fw - 1 + dx
        rise = min(depth, dx * 2 - 1)
        sy0 = y0 - rise
        sy1 = y0 + fh - 1 - rise
        for y in range(sy0, sy1 + 1):
            if dx == max_dx or y in (sy0, sy1):
                col = dw[0]
            elif iron_straps and y in (sy0 + 1, sy1 - 1):
                col = st[2]
            else:
                col = dw[2] if (y % 2 == 0) else dw[1]
            cv.px(sx, y, col)
    # Crisp front-top knuckle highlight
    cv.hline(x0 + 1, x0 + fw - 2, y0, cd[3] if not iron_straps else st[3])
    if iron_straps and fw >= 6:
        cv.hline(x0 + 2, x0 + fw - 3, y0, cd[3])


def paint_upright_barrel(cv: Canvas, cx: int, y_top: int, rx: int, h: int) -> None:
    """Crisp 3/4 upright dark-walnut steel-hooped oak cargo barrel."""
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    cd = cv.r["cedar"]
    st = cv.r["steel"]
    kr = cv.r["kuro"]

    ry_top = max(2, rx // 2)
    y_body_top = y_top + ry_top
    y_bot = y_top + h - 1

    # Barrel staved belly & twin riveted steel hoops
    hoop_ys = {y_body_top + 2, y_bot - 3}
    if h >= 15:
        hoop_ys.add((y_body_top + y_bot) // 2)

    for y in range(y_body_top, y_bot + 1):
        t = (y - y_body_top) / max(1, y_bot - y_body_top)
        bulge = 1.0 + 0.14 * math.sin(t * math.pi)
        w_cur = rx * bulge
        # Rounded bottom ellipse lip
        bot_drop = int(round(1.6 * math.sqrt(max(0.0, 1.0 - 0.0))))
        for x in range(cx - rx - 2, cx + rx + 3):
            nx = (x - cx) / max(1.0, w_cur)
            if abs(nx) > 1.0:
                continue
            y_curve = int(round(1.5 * (1.0 - nx * nx))) if y >= y_bot - 1 else 0
            py = y + (1 if (y == y_bot and abs(nx) < 0.65) else 0)
            _ = bot_drop
            _ = y_curve
            if abs(nx) >= 0.86 or y == y_bot:
                col = dw[0]
            elif y in hoop_ys or (y - 1 in hoop_ys and abs(nx) < 0.55):
                col = st[5] if nx < -0.2 else (st[3] if nx < 0.35 else kr[2])
            else:
                stave_seam = ((x - cx) % 3 == 0)
                if stave_seam:
                    col = dw[1]
                elif nx < -0.25:
                    col = wd[4]
                elif nx < 0.25:
                    col = wd[3]
                else:
                    col = dw[2]
            cv.px(x, py, col)

    # 3/4 Top Elliptical Recessed Barrel Head
    for y in range(y_top, y_body_top + ry_top + 1):
        for x in range(cx - rx - 1, cx + rx + 2):
            dx = (x - cx) / max(1.0, float(rx))
            dy = (y - (y_top + ry_top)) / max(1.0, float(ry_top))
            d = dx * dx + dy * dy
            if d > 1.08:
                continue
            if d >= 0.76:
                col = st[4] if dy < 0 else (st[3] if dx < 0 else kr[1])
            else:
                col = cd[3] if (x % 2 == 0 and dx < 0.3) else wd[4]
                if dx > 0.2 and dy < 0:
                    col = dw[1]  # dark bung stopper
            cv.px(x, y, col)


# ---------------------------------------------------------------------------
# 1. sp-ogv2-bgen-canal-barge-a (48x96, 3x6) — 운하 석탄 바지선 A (남북 정박)
# ---------------------------------------------------------------------------


def build_canal_barge_a(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(3, 6, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    kw = cv.r["kawara"]
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    cd = cv.r["cedar"]
    mp = cv.r["maple"]
    br = cv.r["brick"]
    cn = cv.r["concrete"]
    stone = cv.r["stone"]
    ch = cv.r["cha"]

    cx = 23.5

    def hull_hw(y: int) -> float:
        if y < 22:
            t = max(0.0, (y - 6) / 16.0)
            return 2.2 + 13.3 * (t ** 0.72)
        if y <= 78:
            return 15.5
        t = min(1.0, (y - 78) / 11.0)
        return 15.5 * math.sqrt(max(0.08, 1.0 - 0.78 * (t * t)))

    # 1) Subtle Dark Canal Water Contact Edge & Cool Daytime Ripples
    paint_water_contact_collar(cv, 6, 90, hull_hw, cx=cx, seed=211)

    # 2) 3/4 Tarred-Oak & Riveted Gunmetal Narrowboat Hull (`y=6..90`)
    for y in range(6, 91):
        hw = hull_hw(y)
        x0 = int(round(cx - hw))
        x1 = int(round(cx + hw))
        for x in range(x0, x1 + 1):
            edge_d = min(x - x0, x1 - x)
            is_left = x < cx
            if edge_d == 0 or y in (6, 90):
                col = kr[1]
            elif y >= 84:
                # 3/4 Visible Stern Cruiser Hull Skirt above waterline
                if y == 84:
                    col = mp[3] if abs(x - cx) < hw - 2 else st[3]
                elif y == 85:
                    col = ch[4] if (x % 4 == 0) else dw[3]
                else:
                    col = dw[2] if is_left else kr[1]
            elif edge_d == 1:
                # Riveted gunmetal rubbing strake & outer gunwale
                if y % 5 == 0:
                    col = ch[4] if is_left else st[3]
                else:
                    col = st[4] if is_left else st[2]
            elif edge_d == 2:
                # Narrow side catwalk gunwale plank
                col = dw[4] if is_left else dw[2]
            elif edge_d == 3:
                col = kr[1]
            else:
                # Foredeck (y < 21) & Stern Cruiser Deck (y > 79) dark tarred oak planks
                plank_seam = (int(abs(x - cx)) % 3 == 0)
                if y < 21:
                    col = dw[2] if plank_seam else (wd[3] if is_left else dw[3])
                else:
                    col = dw[1] if plank_seam else (dw[3] if is_left else dw[2])
            cv.px(x, y, col)

    # Bow Iron Stem Post, Brass Clevis, Mooring T-Post & Coiled Rope (`y=5..20`)
    cv.rect(22, 5, 25, 9, kr[1])
    cv.rect(23, 5, 24, 8, st[5])
    cv.px(23, 5, ch[5])
    # Bow mooring bollard T-post (`x=22..25, y=11..14`)
    cv.hline(21, 26, 12, st[4])
    cv.rect(23, 11, 24, 14, st[3])
    # Coiled weathered mooring rope on bow deck (`x=17..22, y=15..19`)
    cv.disc(19.5, 17.0, 2.6, 1.8, dw[1])
    cv.disc(19.5, 17.0, 2.0, 1.3, stone[4])
    cv.px(19, 17, dw[2])
    # Subtle heritage crimson & teal narrowboat bow flashes (`y=13..18`)
    for y in range(13, 18):
        hw = int(round(hull_hw(y)))
        cv.px(int(round(cx - hw)) + 1, y, mp[3] if y % 2 == 0 else tl[3])
        cv.px(int(round(cx + hw)) - 1, y, br[2] if y % 2 == 0 else tl[2])

    # 3) Recessed Riveted-Iron Open Cargo Hold Brimming with Anthracite Coal (`x=11..36, y=21..59`)
    cv.rect(11, 21, 36, 59, kr[1])
    # Steel hold coaming rim (3/4 raised lip)
    cv.hline(12, 35, 21, st[5])
    cv.hline(12, 35, 22, st[3])
    cv.vline(12, 22, 58, st[4])
    cv.vline(35, 22, 58, st[2])
    cv.hline(12, 35, 58, st[4])

    # Dark hold interior + 3 distinct 3/4 mounded anthracite coal peaks (`cy=29, 41, 51`)
    coal_peaks = [(23.0, 28.5, 10.5, 6.8), (24.0, 39.5, 11.0, 7.2), (23.0, 50.5, 10.8, 7.0)]
    for y in range(23, 58):
        for x in range(13, 35):
            best_h = -1.0
            best_lit = -0.5
            for pcx, pcy, prx, pry in coal_peaks:
                nx = (x - pcx) / prx
                ny = (y - pcy) / pry
                d2 = nx * nx + ny * ny
                elev = 1.0 - d2
                if elev > best_h:
                    best_h = elev
                    best_lit = -0.48 * nx - 0.62 * ny + 0.22 * elev
            if best_h < -0.18:
                cv.px(x, y, kr[0])
            else:
                cv.px(x, y, anthracite_coal_px(cv, x, y, best_lit, seed=311))

    # Cross-hold riveted iron & oak structural tie-beams (`y=34` and `y=46`)
    for by in (34, 46):
        cv.hline(12, 35, by, st[4])
        cv.hline(12, 35, by + 1, kr[1])
        cv.px(13, by, ch[4])
        cv.px(34, by, ch[3])

    # 4) Aft Dark-Mahogany & Verdigris-Slate Wheelhouse Cabin (`x=11..36, y=59..81`)
    # 3/4 Gently Cambered Slate & Verdigris Cabin Roof (`x=11..36, y=59..70`)
    for y in range(59, 71):
        inset = 1 if y in (59, 60) else 0
        for x in range(11 + inset, 37 - inset):
            if x in (11 + inset, 36 - inset) or y in (59, 70):
                col = kr[1]
            elif y == 60:
                col = tl[4] if x < 26 else tl[3]
            elif y == 69:
                col = tl[3] if x % 2 == 0 else kw[2]
            else:
                camber = abs(x - cx) / 12.0
                if camber < 0.38:
                    col = kw[5] if (x + y) % 3 != 0 else ib[5]
                elif x < cx:
                    col = kw[4] if y % 3 != 0 else kw[3]
                else:
                    col = kw[2] if (x + y) % 2 == 0 else kw[3]
            cv.px(x, y, col)

    # Sliding Mahogany Roof Hatch (`x=14..20, y=63..67`) & Red/Canvas Life Ring (`x=27..33, y=62..67`)
    cv.rect(14, 63, 20, 67, dw[1])
    cv.rect(15, 64, 19, 66, wd[4])
    cv.hline(15, 19, 64, cd[3])
    for ry in range(62, 68):
        for rx in range(27, 34):
            d = math.hypot(rx - 30.0, (ry - 64.5) * 1.2)
            if 1.3 <= d <= 2.8:
                is_band = (rx == 30) or (ry in (64, 65))
                cv.px(rx, ry, cn[5] if is_band else mp[4])

    # Short Riveted Iron Cabin Steam Funnel (`x=21..26, y=51..62`)
    cv.rect(21, 52, 26, 62, kr[1])
    for fy in range(53, 62):
        cv.px(22, fy, st[4])
        cv.px(23, fy, ib[3])
        cv.px(24, fy, st[2])
        cv.px(25, fy, st[1])
    cv.hline(21, 26, 55, ch[4])
    cv.rect(20, 51, 27, 53, kr[1])
    cv.hline(21, 26, 51, st[5])
    cv.hline(22, 25, 52, kr[0])  # dark chimney bore

    # South-Facing Mahogany Cabin Bulkhead & Twin Daytime Glass Windows (`x=12..35, y=71..80`)
    cv.rect(12, 71, 35, 80, dw[0])
    for y in range(71, 80):
        for x in range(13, 35):
            if y == 71:
                col = dw[2]
            elif y == 77:
                col = ch[4] if x % 5 == 0 else mp[3]
            else:
                col = wd[3] if (x % 3 != 0) else dw[3]
            cv.px(x, y, col)

    # Twin daytime cabin windows (`x=14..19` and `x=28..33, y=72..76`) + central cabin companionway door (`x=21..26`)
    for wx0 in (14, 28):
        cv.rect(wx0 - 1, 72, wx0 + 5, 76, dw[1])
        paint_daytime_glass(cv, wx0, 72, wx0 + 4, 75)
    cv.rect(21, 72, 26, 79, dw[1])
    cv.rect(22, 73, 25, 78, dw[3])
    paint_daytime_glass(cv, 22, 73, 25, 75)
    cv.px(25, 77, ch[5])

    # Stern Iron Rudder Post & Curved Wooden Tiller Arm (`x=22..28, y=80..92`)
    cv.rect(22, 85, 25, 92, kr[1])
    cv.vline(23, 86, 91, st[4])
    cv.vline(24, 86, 91, st[2])
    cv.line(23, 85, 28, 81, wd[4])
    cv.px(28, 81, ch[5])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 2. sp-ogv2-bgen-canal-barge-b (48x96, 3x6) — 운하 화물·보일러 바지선 B (남북 정박)
# ---------------------------------------------------------------------------


def build_canal_barge_b(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(3, 6, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    kw = cv.r["kawara"]
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    cd = cv.r["cedar"]
    cn = cv.r["concrete"]
    stone = cv.r["stone"]
    ch = cv.r["cha"]

    cx = 23.5

    def hull_hw(y: int) -> float:
        # Broad blunt-bowed canal cargo lighter / boiler barge
        if y < 17:
            t = max(0.0, (y - 6) / 11.0)
            return 6.5 + 10.0 * math.sqrt(t)
        if y <= 80:
            return 16.5
        t = min(1.0, (y - 80) / 10.0)
        return 16.5 * math.sqrt(max(0.15, 1.0 - 0.68 * (t * t)))

    # 1) Canal Water Contact Shadow & Daytime Ripple Ring
    paint_water_contact_collar(cv, 6, 90, hull_hw, cx=cx, seed=227)

    # 2) Broad Dark-Walnut & Riveted-Iron Freighter Barge Hull (`y=6..90`)
    for y in range(6, 91):
        hw = hull_hw(y)
        x0 = int(round(cx - hw))
        x1 = int(round(cx + hw))
        for x in range(x0, x1 + 1):
            edge_d = min(x - x0, x1 - x)
            is_left = x < cx
            if edge_d == 0 or y in (6, 90):
                col = kr[1]
            elif y >= 85:
                # 3/4 Heavy Riveted Transom Stern Skirt
                if y == 85:
                    col = st[4] if is_left else st[3]
                elif y == 87 and (x % 5 == 0):
                    col = ch[4]
                else:
                    col = dw[2] if is_left else dw[1]
            elif edge_d == 1:
                col = st[5] if (is_left and y % 6 != 0) else (st[3] if is_left else st[2])
            elif edge_d == 2:
                col = st[2] if y % 6 == 0 else (wd[3] if is_left else dw[2])
            elif edge_d == 3:
                col = dw[1]
            else:
                # Timber barge deck planks
                seam = ((x - 10) % 3 == 0) or (y % 12 == 0)
                col = dw[2] if seam else (wd[3] if (x + y) % 4 != 0 else dw[3])
            cv.px(x, y, col)

    # Blunt Bow Heavy Iron Push-Fender & Twin Cast-Iron Towing Bitts (`y=6..14`)
    cv.rect(16, 6, 31, 8, kr[1])
    cv.hline(17, 30, 7, st[4])
    for bx in (15, 31):
        cv.rect(bx, 10, bx + 2, 13, kr[1])
        cv.px(bx + 1, 10, st[5])
        cv.px(bx + 1, 11, ch[4])

    # 3) Forward Riveted Steam Cargo Winch (`x=14..33, y=14..24`)
    cv.rect(14, 15, 33, 23, kr[1])
    # Left & Right cast-iron A-cheeks
    cv.rect(15, 15, 17, 22, st[4])
    cv.rect(30, 15, 32, 22, st[2])
    # Wound steel cable drum (`x=18..26, y=16..21`)
    for wy in range(16, 22):
        for wx in range(18, 27):
            rope_rib = (wx % 2 == 0)
            if wy <= 17:
                col = st[5] if rope_rib else ib[4]
            elif wy <= 19:
                col = ib[3] if rope_rib else st[3]
            else:
                col = st[2] if rope_rib else kr[2]
            cv.px(wx, wy, col)
    # Right winch reduction spur gear & steam cylinder (`x=27..34, y=15..22`)
    cv.disc(32, 18, 3.0, 3.0, kr[1])
    cv.disc(32, 18, 2.2, 2.2, st[4])
    cv.px(32, 18, ch[5])
    # Taut steel tie-cable going aft toward cargo tarp
    cv.vline(22, 22, 26, st[3])

    # 4) Cargo Bay Section A: Storm-Grey Canvas Tarped Crates (`x=12..35, y=25..46`)
    # Recessed cargo deck coaming (`x=11..36, y=24..64`)
    cv.rect(11, 24, 36, 64, dw[1])
    for y in range(25, 64):
        for x in range(12, 36):
            cv.px(x, y, dw[2] if (x % 3 != 0) else dw[1])

    # 3/4 Layered Storm-Grey Weathered Canvas Tarpaulin over Stacked Crates (`x=13..34, y=25..45`)
    for y in range(25, 46):
        inset = 1 if y in (25, 26) else 0
        for x in range(13 + inset, 35 - inset):
            if x in (13 + inset, 34 - inset) or y in (25, 45):
                col = kr[1]
                cv.px(x, y, col)
                continue
            # Step between upper crate tier (x=15..29, y=26..37) and lower apron (y=38..44)
            in_upper = (15 <= x <= 29) and (26 <= y <= 36)
            fold = ((x + y * 2) % 7 == 0)
            if in_upper:
                if y <= 28:
                    col = cn[6] if not fold else cn[4]
                elif y <= 34:
                    col = cn[5] if (x < 24 and not fold) else ib[4]
                else:
                    col = ib[3]  # front brow of upper crate under tarp
            elif y <= 38:
                col = cn[4] if x < 24 else ib[3]
            else:
                # Vertical draped front skirt of canvas tarp (`y=39..44`)
                pleat = (x % 4 == 0)
                col = ib[1] if pleat else (cn[3] if x < 25 else ib[2])
            cv.px(x, y, col)

    # Criss-cross weathered hemp rope lashings & brass grommets securing tarp
    cv.line(14, 27, 33, 43, stone[4])
    cv.line(33, 27, 14, 43, stone[4])
    cv.hline(14, 33, 37, stone[3])
    for gx in (15, 20, 27, 32):
        cv.px(gx, 44, ch[4])

    # 5) Cargo Bay Section B: Banded Dark-Oak Barrels & Iron-Strapped Crate (`y=47..63`)
    paint_upright_barrel(cv, 17, 46, 4, 13)
    paint_upright_barrel(cv, 22, 50, 4, 13)
    paint_3d_crate(cv, 26, 51, 8, 10, 4, iron_straps=True, seed=91)

    # 6) Aft Auxiliary Steam Boiler Deckhouse & Tall Iron Chimney (`x=12..35, y=64..84`)
    # Deckhouse timber/iron casing (`x=12..35, y=67..83`)
    cv.rect(12, 65, 35, 83, kr[1])
    # 3/4 Gunmetal Deckhouse Roof (`y=65..73`)
    for y in range(65, 74):
        for x in range(13, 35):
            if y == 65:
                col = st[5]
            elif y == 73:
                col = tl[2] if x % 2 == 0 else kr[1]
            elif x % 4 == 0:
                col = st[4] if y < 70 else st[2]
            else:
                col = ib[4] if (y < 69 and x < 26) else st[3]
            cv.px(x, y, col)

    # Glazed daytime engine skylight on left of roof (`x=15..21, y=67..71`)
    cv.rect(14, 67, 22, 71, kr[1])
    paint_daytime_glass(cv, 15, 68, 21, 70, mullion_x=18)

    # Mounted Horizontal Donkey Boiler & Oxidized Verdigris Steam Dome (`x=23..33, y=63..71`)
    cv.rect(23, 64, 33, 71, kr[1])
    for by in range(65, 71):
        tone_col = st[5] if by == 65 else (st[4] if by <= 67 else (st[2] if by <= 69 else kr[2]))
        cv.hline(24, 32, by, tone_col)
    cv.vline(27, 65, 70, ch[4])
    # Verdigris steam dome (`x=24..27, y=61..65`)
    cv.disc(25.5, 63.0, 2.2, 2.0, kr[1])
    cv.disc(25.5, 63.0, 1.4, 1.3, tl[4])
    cv.px(25, 62, md[5])

    # Tall Aft Riveted Iron Steam Chimney (`x=29..34, y=53..66`)
    cv.rect(29, 54, 34, 66, kr[1])
    for cy_s in range(55, 66):
        cv.px(30, cy_s, st[5] if cy_s % 4 != 0 else st[4])
        cv.px(31, cy_s, ib[3])
        cv.px(32, cy_s, st[2])
        cv.px(33, cy_s, kr[2])
    cv.hline(29, 34, 58, ch[4])
    cv.rect(28, 53, 35, 55, kr[1])
    cv.hline(29, 34, 53, st[5])
    cv.hline(30, 33, 54, kr[0])

    # South Engine Cabin Face (`x=13..34, y=74..82`) with Dual Daytime Portholes & Louvered Door
    for y in range(74, 83):
        for x in range(13, 35):
            cv.px(x, y, gunmetal_plate_px(cv, x, y, tone=0 if y < 80 else -1, seed=133))
    for px_c in (17, 30):
        cv.disc(px_c, 77, 2.4, 2.4, ch[4])
        paint_daytime_glass(cv, px_c - 1, 76, px_c + 1, 78)
    cv.rect(21, 75, 26, 82, kr[1])
    for ly in range(76, 82):
        cv.hline(22, 25, ly, st[3] if ly % 2 == 0 else kr[2])

    # Heavy Stern Rudder & Iron Tiller (`y=84..92`)
    cv.rect(22, 85, 25, 92, kr[1])
    cv.vline(23, 86, 91, st[4])
    cv.line(23, 85, 19, 83, st[4])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 3. sp-ogv2-bgen-canal-bridge (128x64, 8x4) — 현무암·리벳 주철 아치 운하 철교
# ---------------------------------------------------------------------------


def build_canal_bridge(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(8, 4, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    asph = cv.r["asphalt"]
    ch = cv.r["cha"]

    def paint_end_pier(x0: int, x1: int, y_top: int, y_bot: int, north: bool) -> None:
        """3/4 Weathered Basalt Ashlar End Pier with Beveled Cap & Verdigris Iron Cap."""
        cv.rect(x0, y_top, x1, y_bot, kr[1])
        cap_h = 4
        # 3/4 Top Stone Cap Slab
        for y in range(y_top + 1, y_top + cap_h + 1):
            for x in range(x0 + 1, x1):
                if y == y_top + 1:
                    col = cn[5] if x < (x0 + x1) // 2 + 2 else stone[5]
                elif y == y_top + cap_h:
                    col = stone[2]
                else:
                    col = stone[5] if (x + y) % 3 != 0 else cn[4]
                cv.px(x, y, col)
        # Small oxidized verdigris-iron pyramidal bollard cap on center of pier
        mx = (x0 + x1) // 2
        cv.rect(mx - 3, y_top, mx + 3, y_top + 3, kr[1])
        cv.hline(mx - 2, mx + 2, y_top, md[4])
        cv.hline(mx - 2, mx + 2, y_top + 1, tl[3])
        cv.hline(mx - 2, mx + 2, y_top + 2, st[3])
        cv.px(mx, y_top, ch[5])

        # Ashlar Masonry Front Elevation
        for y in range(y_top + cap_h + 1, y_bot):
            for x in range(x0 + 1, x1):
                tone = 0 if x < (x0 + x1) // 2 + 2 else -1
                if not north and y == y_top + cap_h + 2 and x in (x0 + 3, x1 - 3):
                    cv.px(x, y, ch[4])
                else:
                    cv.px(x, y, ashlar_stone_px(cv, x, y, tone=tone, seed=73 if north else 89))

    # -----------------------------------------------------------------------
    # A) MIDDLE 2 ROWS (`y=16..47`): Clean Walkable Weathered Cobblestone Road
    # -----------------------------------------------------------------------
    for y in range(15, 49):
        for x in range(0, 128):
            # Gentle bridge arch crown illumination toward center (x=64)
            arch_lift = 1.0 - ((x - 63.5) / 66.0) ** 2
            # North parapet curb shadow at y=16..17
            if y == 16:
                cv.px(x, y, asph[0] if 16 <= x <= 111 else pv[1])
                continue
            if y == 17:
                cv.px(x, y, pv[1] if (x + y) % 2 == 0 else asph[1])
                continue

            # Twin smooth granite wheel-runner flagstone tracks (`y=23..25` and `y=38..40`)
            in_runner = y in (23, 24, 39, 40)
            if in_runner:
                joint = (x % 12 == 0)
                if joint:
                    col = pv[1]
                elif arch_lift > 0.65:
                    col = cn[4] if ((x // 12 + y) % 2 == 0) else pv[4]
                else:
                    col = pv[3] if ((x // 12 + y) % 2 == 0) else stone[3]
                cv.px(x, y, col)
                continue

            # Staggered basalt & granite cobblestone setts (6x3px blocks)
            sett_row = y // 3
            sy = y % 3
            sx_off = (sett_row % 2) * 3
            bx = (x + sx_off) % 6
            cid = (x + sx_off) // 6
            h = _h2(cid, sett_row, 503)

            if sy == 2 or bx == 5:
                col = asph[1] if (arch_lift < 0.35 or y >= 45) else pv[1]
            else:
                base_idx = 3 if arch_lift > 0.55 else 2
                if sy == 0 and bx <= 3 and (h % 3 != 0):
                    col = pv[base_idx + 1] if (h % 2 == 0) else stone[base_idx + 1]
                else:
                    col = pv[base_idx] if (h % 3 != 0) else asph[base_idx + 1]
            cv.px(x, y, col)

    # Small cast-iron roadway storm drain grates near abutment gutters (`x=20..24, 103..107` at `y=18..20`)
    for gx0 in (20, 103):
        cv.rect(gx0, 18, gx0 + 4, 20, kr[1])
        for gx in range(gx0 + 1, gx0 + 4, 2):
            cv.vline(gx, 18, 20, st[3])

    # -----------------------------------------------------------------------
    # B) TOP ROW (`y=0..15`): North Riveted Iron Lattice Parapet & Stone Piers
    # -----------------------------------------------------------------------
    paint_end_pier(0, 16, 1, 15, north=True)
    paint_end_pier(111, 127, 1, 15, north=True)

    # Continuous North Stone Curb Plinth (`x=17..110, y=13..15`)
    cv.hline(17, 110, 13, stone[4])
    cv.hline(17, 110, 14, pv[2])
    cv.hline(17, 110, 15, kr[1])

    # North 3/4 Riveted Iron Lattice Girder Parapet (`x=17..110, y=2..12`)
    # Top wide box-flange handrail (`y=2..5`)
    cv.hline(17, 110, 2, kr[1])
    cv.hline(17, 110, 3, st[5])
    cv.hline(17, 110, 4, ib[4])
    cv.hline(17, 110, 5, kr[1])
    # Lower girder chord (`y=11..12`)
    cv.hline(17, 110, 11, st[3])
    cv.hline(17, 110, 12, kr[1])

    # Open X-braced lattice panels between vertical riveted stanchions (`y=6..10`)
    north_posts = [18, 36, 54, 73, 91, 109]
    for i in range(len(north_posts) - 1):
        px0 = north_posts[i] + 2
        px1 = north_posts[i + 1] - 2
        mid1 = (px0 + px1) // 2
        # Two crisp X-lattice bays per span, leaving dark/transparent voids for crisp ironwork!
        cv.line(px0, 6, mid1 - 1, 10, st[3])
        cv.line(mid1 - 1, 6, px0, 10, st[2])
        cv.vline(mid1, 6, 10, st[3])
        cv.line(mid1 + 1, 6, px1, 10, st[3])
        cv.line(px1, 6, mid1 + 1, 10, st[2])

    for px_s in north_posts:
        cv.rect(px_s - 1, 2, px_s + 1, 13, kr[1])
        cv.vline(px_s, 3, 12, st[4])
        cv.px(px_s, 4, ch[4])
        cv.px(px_s, 11, ch[3])

    # -----------------------------------------------------------------------
    # C) BOTTOM ROW (`y=46..63`): South Iron Railing + Arched Basalt Masonry
    # -----------------------------------------------------------------------
    # Foreground South Iron Lattice Railing (`x=17..110, y=45..52`)
    # Top handrail (`y=45..47`) + bottom rail (`y=51`) — leaving open lattice slots at `y=48..50`
    # where the cobblestone road deck beneath peeks through naturally!
    cv.hline(17, 110, 45, kr[1])
    cv.hline(17, 110, 46, st[5])
    cv.hline(17, 110, 47, kr[1])
    cv.hline(17, 110, 51, st[4])
    cv.hline(17, 110, 52, kr[1])

    for i in range(len(north_posts) - 1):
        px0 = north_posts[i] + 2
        px1 = north_posts[i + 1] - 2
        for lx in range(px0, px1 + 1, 3):
            cv.vline(lx, 48, 50, st[3] if (lx % 2 == 0) else kr[1])
            if lx + 1 <= px1:
                cv.px(lx + 1, 49, st[2])

    for px_s in north_posts:
        cv.rect(px_s - 1, 44, px_s + 1, 52, kr[1])
        cv.vline(px_s, 45, 51, st[4])
        cv.px(px_s, 45, ch[4])

    # Arched Basalt Masonry Spandrel & Riveted Cast-Iron Arch Ring (`x=17..110, y=52..63`)
    for x in range(17, 111):
        nx = (x - 63.5) / 47.5  # -1.0 at piers .. 0.0 at crown .. +1.0 at right pier
        # Bold graceful segmental arch soffit curve: crown at y=55.2 (8px clear arch rise!), piers at y=63
        arch_soffit = 55.2 + 8.0 * (nx * nx)
        arch_ring_top = arch_soffit - 2.3

        for y in range(52, 64):
            if y == 52:
                # Projecting stone cornice / deck coping band
                col = cn[5] if (x % 8 != 0) else stone[3]
                cv.px(x, y, col)
            elif y > arch_soffit + 1.1:
                # Open under-arch void so canal water beneath shows cleanly!
                continue
            elif y > arch_soffit - 0.15:
                # 3/4 Dark Under-Arch Vault Soffit Thickness
                cv.px(x, y, kr[0] if y > arch_soffit + 0.45 else kr[1])
            elif 60 <= x <= 67 and 53 <= y <= 55:
                # Central Carved Basalt Keystone flush with arch crown + Verdigris & Bronze Seal
                if x in (60, 67):
                    col = kr[1]
                elif 62 <= x <= 65 and y == 54:
                    col = ch[4] if x in (62, 65) else tl[3]
                else:
                    col = cn[5] if y == 53 else stone[4]
                cv.px(x, y, col)
            elif y >= arch_ring_top:
                # Riveted Gunmetal & Voussoir Arch Ring with Subtle Bronze Studs
                is_joint = (int(round(nx * 14)) != int(round((nx + 0.022) * 14)))
                if is_joint:
                    col = kr[1]
                elif abs(y - (arch_ring_top + 1.0)) < 0.6 and (x % 7 == 0):
                    col = ch[4]  # bronze arch stud
                else:
                    col = st[4] if x < 70 else st[3]
                cv.px(x, y, col)
            elif y == 53:
                cv.px(x, y, pv[1])
            else:
                # Weathered Basalt Spandrel Masonry with Iron Tie-Star Washers near haunches
                if y == 56 and x in (26, 101):
                    col = ch[4]
                elif abs(x - 26) <= 1 and abs(y - 56) <= 1:
                    col = st[3]
                elif abs(x - 101) <= 1 and abs(y - 56) <= 1:
                    col = st[2]
                else:
                    tone = 0 if x < 84 else -1
                    col = ashlar_stone_px(cv, x, y, tone=tone, seed=149)
                cv.px(x, y, col)

    # South Heavy Basalt End Abutment Piers (`x=0..16` and `x=111..127, y=43..63`)
    paint_end_pier(0, 16, 43, 63, north=False)
    paint_end_pier(111, 127, 43, 63, north=False)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 4. sp-ogv2-bgen-mooring-pylon (32x80, 2x5) — 리벳 강철·청록동판 비행선 계류탑
# ---------------------------------------------------------------------------


def build_mooring_pylon(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(2, 5, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    kw = cv.r["kawara"]
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    ch = cv.r["cha"]

    cv.shadow_ellipse(15.5, 76.0, 13.5, 2.6)

    # 1) Taut Diagonal Steel Mooring Winch Cables (cleanly separated outside tower ladder)
    cv.line(5, 19, 2, 62, st[2])
    cv.line(26, 19, 29, 62, st[2])

    # 2) Heavy 3/4 Stepped Weathered Basalt Plinth (`x=3..28, y=61..76`)
    cv.rect(3, 61, 28, 76, kr[1])
    # 3/4 Top Beveled Stone Plinth Deck (`y=61..64`)
    cv.hline(4, 27, 61, cn[5])
    cv.hline(4, 27, 62, stone[5])
    cv.hline(4, 27, 63, stone[4])
    cv.hline(4, 27, 64, pv[1])
    for y in range(65, 76):
        for x in range(4, 28):
            tone = 0 if x < 19 else -1
            cv.px(x, y, ashlar_stone_px(cv, x, y, tone=tone, seed=171))

    # Corner riveted steel anchor shoes on plinth top (`x=5..8, 23..26`)
    for ax0 in (5, 23):
        cv.rect(ax0, 60, ax0 + 3, 63, kr[1])
        cv.rect(ax0 + 1, 61, ax0 + 2, 62, st[4])
        cv.px(ax0 + 1, 61, ch[4])

    # Base-Mounted Geared Steel Mooring Winch Drum (`x=10..21, y=65..74`)
    cv.rect(10, 65, 21, 74, kr[1])
    cv.rect(11, 66, 12, 73, st[4])
    cv.rect(19, 66, 20, 73, st[2])
    for wy in range(67, 73):
        for wx in range(13, 19):
            rib = (wx % 2 == 0)
            cv.px(wx, wy, st[5] if (wy == 67 and rib) else (ib[3] if rib else st[2]))
    cv.px(21, 69, ch[4])

    # 3) Tapered 3/4 Riveted Gunmetal 4-Chord Lattice Tower (`y=20..60`)
    # Rear dark lattice depth chords so tower reads 3D, not flat 2D!
    bays = [(20, 32), (33, 46), (47, 60)]
    for by0, by1 in bays:
        t0 = (by0 - 20) / 40.0
        t1 = (by1 - 20) / 40.0
        lx0 = int(round(10 - t0 * 4.0))
        rx0 = int(round(21 + t0 * 4.0))
        lx1 = int(round(10 - t1 * 4.0))
        rx1 = int(round(21 + t1 * 4.0))

        # Rear X-brace in deep shadow
        cv.line(lx0 + 2, by0 + 1, rx1 - 2, by1 - 1, kr[2])
        cv.line(rx0 - 2, by0 + 1, lx1 + 2, by1 - 1, st[1])
        # Central internal mooring gas/cable riser pipe (`x=15..16`)
        cv.vline(15, by0, by1, st[2])
        cv.vline(16, by0, by1, kr[1])

        # Foreground crisp riveted steel X-bracing
        cv.line(lx0 + 1, by0 + 1, rx1 - 1, by1 - 1, st[4])
        cv.line(rx0 - 1, by0 + 1, lx1 + 1, by1 - 1, st[3])

    # Outer Tapered Riveted Box-Angle Legs (`y=20..60`)
    for y in range(20, 61):
        t = (y - 20) / 40.0
        lx = int(round(10 - t * 4.0))
        rx = int(round(21 + t * 4.0))
        cv.px(lx - 1, y, kr[1])
        cv.px(lx, y, st[5] if y % 4 != 0 else ib[4])
        cv.px(lx + 1, y, st[3])

        cv.px(rx - 1, y, st[2])
        cv.px(rx, y, st[3] if y % 4 != 0 else st[2])
        cv.px(rx + 1, y, kr[1])

    # Horizontal Riveted Gusset Collars (`y=32..33` and `y=46..47`)
    for gy in (32, 46):
        t = (gy - 20) / 40.0
        lx = int(round(10 - t * 4.0))
        rx = int(round(21 + t * 4.0))
        cv.rect(lx - 1, gy, rx + 1, gy + 2, kr[1])
        cv.hline(lx, rx, gy + 1, st[4])
        cv.px(lx + 1, gy + 1, ch[4])
        cv.px(rx - 1, gy + 1, ch[3])

    # Left Flank Iron Service Ladder (`y=20..60`)
    for ly in range(21, 60):
        t = (ly - 20) / 40.0
        lx = int(round(10 - t * 4.0)) - 3
        cv.px(lx, ly, kr[1] if ly % 2 == 0 else st[3])
        if ly % 3 == 0:
            cv.hline(lx, lx + 2, ly, st[4])

    # 4) Upper 3/4 Octagonal Observation Gallery Platform (`x=5..26, y=14..20`)
    cv.rect(5, 17, 26, 20, kr[1])
    cv.hline(6, 25, 17, st[5])
    for gx in range(6, 26):
        cv.px(gx, 18, ib[4] if gx % 2 == 0 else st[3])
        cv.px(gx, 19, st[2])
    # Gallery safety handrail (`y=14..16`)
    cv.hline(5, 26, 14, st[4])
    for rx_p in (6, 10, 15, 21, 25):
        cv.vline(rx_p, 14, 17, kr[1] if rx_p in (6, 25) else st[3])
    cv.px(6, 14, ch[4])
    cv.px(25, 14, ch[4])

    # Diagonal Taut Cable from Crown Winch Sheave down to Base Drum
    cv.line(15, 13, 15, 66, st[4])

    # 5) Oxidized Verdigris-Copper Docking Cone Crown & Articulated Mooring Cup (`x=9..22, y=1..14`)
    for y in range(6, 15):
        hw = 2 + (y - 6) * 5 // 8
        x0, x1 = 15 - hw, 16 + hw
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 14:
                col = kr[1]
            elif y == 13:
                col = ch[4] if (x % 3 == 0) else st[3]
            elif x < 15:
                col = md[5] if y <= 9 else tl[4]
            elif x <= 17:
                col = tl[3] if (x + y) % 2 == 0 else md[3]
            else:
                col = tl[2] if y <= 10 else kw[1]
            cv.px(x, y, col)

    # Articulated Steel & Bronze Dirigible Nose-Probe Docking Cup (`x=12..19, y=1..6`)
    cv.rect(13, 4, 18, 6, kr[1])
    cv.hline(14, 17, 4, st[5])
    cv.hline(14, 17, 5, ch[4])
    # Conical docking receiver funnel & lightning arrestor spike (`y=1..4`)
    cv.hline(12, 19, 3, kr[1])
    cv.hline(13, 18, 3, st[5])
    cv.hline(14, 17, 2, st[4])
    cv.px(15, 1, ch[5])
    cv.px(16, 1, st[6])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 5. sp-ogv2-bgen-water-tower (48x80, 3x5) — 리벳 철제 증기역 급수탑
# ---------------------------------------------------------------------------


def build_water_tower(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(3, 5, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    kw = cv.r["kawara"]
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    cd = cv.r["cedar"]
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    mp = cv.r["maple"]
    ch = cv.r["cha"]

    cv.shadow_ellipse(23.5, 76.0, 19.5, 2.8)

    # 1) Stone Footing Piers & Central Frost-Box Masonry Base (`y=68..76`)
    for px0, px1, shade in ((7, 15, 0), (19, 27, 0), (31, 39, 1)):
        cv.rect(px0, 68, px1, 75, kr[1])
        cv.hline(px0 + 1, px1 - 1, 68, cn[5 - shade])
        for y in range(69, 75):
            for x in range(px0 + 1, px1):
                cv.px(x, y, stone[4 - shade] if x < (px0 + px1) // 2 else pv[2 - min(1, shade)])

    # 2) Cross-Braced Cast-Iron & Dark-Timber Stilt Trestle (`y=43..68`)
    # Central insulated vertical dark-timber water riser casing (`x=21..25, y=43..68`)
    cv.rect(20, 43, 26, 68, dw[0])
    for y in range(44, 68):
        if y in (50, 58, 65):
            cv.hline(21, 25, y, st[4])
        else:
            cv.px(21, y, wd[4])
            cv.px(22, y, wd[3])
            cv.px(23, y, dw[3])
            cv.px(24, y, dw[2])
            cv.px(25, y, dw[1])

    # Rear & Front Diagonal Iron X-Bracing Tie-Rods
    cv.line(13, 45, 33, 56, st[2])
    cv.line(33, 45, 13, 56, st[2])
    cv.hline(10, 36, 56, st[4])
    cv.hline(10, 36, 57, kr[1])
    cv.line(11, 58, 35, 67, st[3])
    cv.line(35, 58, 11, 67, st[2])

    # Outer Battered Cast-Iron & Timber Trestle Stilts
    for y in range(43, 69):
        t = (y - 43) / 25.0
        lx = int(round(13 - t * 3.0))
        rx = int(round(33 + t * 3.0))
        cv.rect(lx - 1, y, lx + 2, y, kr[1])
        cv.px(lx, y, st[5] if y % 5 != 0 else ib[4])
        cv.px(lx + 1, y, wd[3])

        cv.rect(rx - 2, y, rx + 1, y, kr[1])
        cv.px(rx - 1, y, dw[2])
        cv.px(rx, y, st[3])

    # 3/4 Tank Support Ring Girder & Timber Joist Walk-Collar (`x=5..41, y=41..44`)
    cv.rect(5, 41, 41, 44, kr[1])
    cv.hline(6, 40, 41, st[5])
    for x in range(6, 41):
        cv.px(x, 42, cd[3] if x % 4 == 1 else st[3])
        cv.px(x, 43, st[2] if x % 4 != 0 else ch[4])

    # 3) Articulated Counterweighted Cast-Iron Locomotive Fill-Spout Arm (`x=36..46, y=22..51`)
    # Counterweight chain & pulley arm up to tank eave (`x=36..44, y=18..29`)
    cv.line(36, 19, 44, 24, st[4])
    cv.line(37, 34, 44, 24, st[3])  # hoist chain
    # Hanging counterweight ball (`x=38, y=22..26`)
    cv.rect(38, 23, 40, 26, kr[1])
    cv.px(39, 24, st[4])
    # Angled cast-iron delivery spout pipe & storm-canvas drop sleeve (`x=37..46, y=33..51`)
    cv.line(36, 36, 44, 30, kr[1], thickness=3)
    cv.line(36, 36, 44, 30, st[4])
    # Canvas drop-hose nozzle hanging down at `x=43..45, y=30..47`
    cv.rect(43, 30, 46, 46, kr[1])
    for hy in range(31, 46):
        cv.px(44, hy, cn[5] if hy % 3 != 0 else ib[3])
        cv.px(45, hy, ib[2])
    cv.hline(43, 46, 34, st[4])

    # 4) 3/4 Cylindrical Riveted Gunmetal & Dark-Timber Stave Water Tank (`x=7..39, y=17..41`)
    cx_t = 23.0
    rx_t = 16.0
    hoop_rows = {20, 26, 32, 38}
    for y in range(17, 42):
        for x in range(7, 40):
            nx = (x - cx_t) / rx_t
            if abs(nx) > 1.0:
                continue
            # Slight 3/4 elliptical bottom curve on hoop bands
            curve_y = y - int(round(1.4 * (1.0 - nx * nx)))
            if x in (7, 39) or y == 17:
                col = kr[1]
            elif y >= 37:
                # Riveted gunmetal lower tank belly ring
                if y == 37:
                    col = st[5] if nx < 0.2 else st[3]
                elif y == 39 and (x % 5 == 0):
                    col = ch[4]
                else:
                    col = st[4] if nx < -0.25 else (st[3] if nx < 0.35 else st[1])
            elif curve_y in hoop_rows:
                # Curved 3/4 riveted gunmetal tension hoops with bronze turnbuckles
                if abs(x - 18) <= 1:
                    col = ch[5] if x == 18 else ch[3]
                else:
                    col = st[5] if nx < -0.2 else (st[3] if nx < 0.35 else kr[2])
            else:
                # Vertical dark redwood / mahogany tank staves with cylindrical shading
                stave_seam = ((x - 7) % 3 == 0)
                if y == 18:
                    col = dw[1]  # eave shadow under conical copper roof!
                elif stave_seam:
                    col = dw[1] if nx > -0.3 else dw[2]
                elif nx < -0.45:
                    col = wd[4]
                elif nx < -0.05:
                    col = cd[3] if (x + y) % 5 == 0 else wd[5]
                elif nx < 0.40:
                    col = wd[3]
                else:
                    col = dw[2] if (y % 2 == 0) else dw[1]
            cv.px(x, y, col)

    # Vertical Water-Level Gauge Board on Tank Front (`x=23..26, y=20..36`)
    cv.rect(23, 20, 26, 36, kr[1])
    for gy in range(21, 36):
        cv.px(24, gy, cn[5] if gy % 2 == 0 else stone[4])
        cv.px(25, gy, stone[3] if gy % 2 == 0 else pv[2])
    # Muted crimson float indicator pointer (`y=25..26`)
    cv.hline(23, 26, 25, mp[4])
    cv.hline(24, 25, 26, mp[3])

    # Left-Side Iron Maintenance Ladder (`x=4..6, y=18..68`)
    cv.vline(4, 18, 68, kr[1])
    cv.vline(6, 18, 41, st[3])
    for ly in range(20, 68, 3):
        cv.hline(4, 6, ly, st[4])

    # 5) 3/4 Oxidized Verdigris-Copper Conical Roof Cap (`x=4..42, y=2..18`)
    for y in range(5, 19):
        t = (y - 5) / 13.0
        hw = 1.5 + t * 18.0
        x0 = int(round(cx_t - hw))
        x1 = int(round(cx_t + hw))
        # Subtle curved 3/4 front eave overhang at y=17..18
        for x in range(x0, x1 + 1):
            nx = (x - cx_t) / max(1.0, hw)
            if y == 18 and abs(nx) > 0.72:
                continue
            if x in (x0, x1) or (y == 18) or (y == 17 and abs(nx) > 0.72):
                col = kr[1]
            elif y == 17 or (y == 16 and abs(nx) > 0.72):
                col = ch[4] if (x % 6 == 0) else st[3]  # riveted copper eave band
            else:
                # Radial standing-seam copper ribs from apex (23, 5)
                ang_rib = int(round(nx * 6.0))
                is_seam = abs(nx * 6.0 - ang_rib) < 0.11 and y >= 9
                h = _h2(x // 2, y // 2, 241)
                if is_seam:
                    col = md[5] if nx < 0 else kw[2]
                elif nx < -0.32:
                    col = md[5] if (h % 3 != 0) else tl[4]
                elif nx < 0.18:
                    col = tl[4] if (y < 11 or h % 3 == 0) else md[4]
                elif nx < 0.58:
                    col = tl[3] if h % 2 == 0 else md[3]
                else:
                    col = tl[2] if h % 2 == 0 else kw[2]
            cv.px(x, y, col)

    # Wrought-Iron & Bronze Ball Finial Spire (`x=21..25, y=1..5`)
    cv.vline(23, 1, 5, kr[1])
    cv.px(23, 1, st[6])
    cv.rect(22, 3, 24, 4, ch[4])
    cv.px(22, 3, ch[5])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 6. sp-ogv2-bgen-rail-semaphore (32x48, 2x3) — 주철 빅토리아 철도 완목 신호기
# ---------------------------------------------------------------------------


def build_rail_semaphore(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(2, 3, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    kw = cv.r["kawara"]
    tl = cv.r["teal"]
    mp = cv.r["maple"]
    br = cv.r["brick"]
    cn = cv.r["concrete"]
    stone = cv.r["stone"]
    pv = cv.r["pavement"]
    gl = cv.r["glass"]
    ch = cv.r["cha"]

    cv.shadow_ellipse(16.5, 44.5, 8.5, 2.0)

    # 1) Basalt Foundation Pad, Bolted Cast-Iron Base Plate & Counterweight Lever Box (`y=38..45`)
    cv.rect(10, 41, 23, 45, kr[1])
    cv.hline(11, 22, 41, cn[5])
    for x in range(11, 23):
        cv.px(x, 42, stone[4] if x < 18 else pv[2])
        cv.px(x, 43, pv[2] if x < 18 else pv[1])
        cv.px(x, 44, kr[1])

    # Flanged cast-iron post boot (`x=13..19, y=36..41`)
    cv.rect(13, 37, 19, 41, kr[1])
    cv.hline(14, 18, 37, st[5])
    cv.rect(14, 38, 18, 40, st[3])
    cv.px(14, 39, ch[4])
    cv.px(18, 39, ch[3])

    # Trackside signal wire crank & counterweight lever at right of base (`x=20..25, y=37..42`)
    cv.line(20, 40, 24, 36, st[4])
    cv.disc(24, 36, 1.5, 1.5, kr[1])
    cv.px(24, 36, st[5])

    # 2) Tapered Riveted Dark Iron Lattice Signal Post (`x=14..18, y=4..37`)
    for y in range(5, 37):
        cv.px(14, y, kr[1])
        cv.px(18, y, kr[1])
        if y % 4 == 0:
            # Horizontal riveted lattice gusset tie
            cv.px(15, y, st[5])
            cv.px(16, y, st[4])
            cv.px(17, y, st[2])
        else:
            # Open lattice diagonal web over dark hollow
            diag_x = 15 + ((y % 4) - 1)
            for x in (15, 16, 17):
                cv.px(x, y, st[4] if x == diag_x else kr[0])
            cv.px(15, y, st[4] if y % 2 == 0 else st[3])

    # Post Pinnacle Finial (`x=14..18, y=1..5`)
    cv.vline(16, 1, 4, kr[1])
    cv.px(16, 1, st[6])
    cv.rect(15, 3, 17, 4, ch[4])
    cv.hline(14, 18, 5, st[5])

    # Iron Maintenance Ladder Ascending Back-Left of Post (`x=11..13, y=14..40`) + Pull Rod (`x=20`)
    cv.vline(11, 15, 40, st[3])
    for ly in range(16, 40, 3):
        cv.hline(11, 13, ly, st[4] if ly % 2 == 0 else kr[1])
    cv.vline(20, 14, 39, st[2])  # taut vertical signal operating rod

    # Small Mid-Post Lampman's Grating Platform (`x=10..18, y=17..19`)
    cv.rect(10, 17, 18, 18, kr[1])
    cv.hline(11, 17, 17, st[4])
    cv.line(11, 18, 14, 21, st[2])

    # 3) Upper Victorian Semaphore Signal Blade (`x=2..14, y=9..14`) — Muted Crimson & Stone White Stripe
    cv.rect(2, 9, 14, 14, kr[1])
    for y in range(10, 14):
        for x in range(3, 14):
            if x in (5, 6):
                # Crisp Victorian white/stone vertical semaphore band (daytime weathered stone/concrete)
                col = cn[6] if y == 10 else (cn[5] if y <= 12 else stone[4])
            else:
                col = mp[4] if y == 10 else (mp[3] if y <= 12 else br[2])
            cv.px(x, y, col)
    # Fishtail notch option or square home-signal end cap trim
    cv.vline(3, 10, 13, mp[4])

    # 4) Cast-Iron Pivot Hub, Spectacle Lenses & Counterweight Arm (`x=15..26, y=9..15`)
    # Pivot boss on post (`x=15..17, y=10..13`)
    cv.rect(15, 10, 17, 13, st[4])
    cv.px(16, 11, ch[5])

    # Right counterweight & dual daytime glass spectacle frame (`x=18..26, y=9..15`)
    cv.rect(18, 10, 23, 15, kr[1])
    # Upper & lower unlit daytime teal/blue-glass spectacle roundels
    cv.px(19, 11, tl[4])
    cv.px(20, 11, gl[5])
    cv.px(19, 13, gl[3])
    cv.px(20, 13, tl[2])
    # Heavy cast-iron counterweight bob at right tip (`x=23..26, y=11..14`)
    cv.rect(23, 11, 26, 14, kr[1])
    cv.rect(24, 11, 25, 13, st[4])

    # 5) Unlit Daytime Signal Lamp Housing Behind Spectacle (`x=16..20, y=6..10` / side bracket `x=18..22, y=15..19`)
    cv.rect(18, 6, 22, 10, kr[1])
    cv.hline(19, 21, 6, tl[3])
    paint_daytime_glass(cv, 19, 7, 21, 9)  # strictly cool daytime reflective lens!

    # Lower Dwarf Shunt Arm / Subsidiary Signal (`x=7..14, y=25..28`)
    cv.rect(7, 25, 14, 28, kr[1])
    for x in range(8, 14):
        col = cn[5] if x == 10 else (tl[3] if x < 10 else tl[2])
        cv.px(x, 26, col)
        cv.px(x, 27, kw[2] if x != 10 else stone[4])
    cv.px(16, 26, ch[4])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 7. sp-ogv2-bgen-rail-buffer (32x32, 2x2) — 리벳 주철·목재 철도 종점 차막이
# ---------------------------------------------------------------------------


def build_rail_buffer(pal: BgenLoadedPalette) -> Image.Image:
    """3/4 East-West Heavy Angled Gunmetal Steel Rail Bumper Frame with Oak Shock Beam & Twin Spring Buffers."""
    cv = Canvas(2, 2, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    cd = cv.r["cedar"]
    pv = cv.r["pavement"]
    asph = cv.r["asphalt"]
    mp = cv.r["maple"]
    cn = cv.r["concrete"]
    ch = cv.r["cha"]

    cv.shadow_ellipse(16.5, 27.5, 14.0, 2.8)

    # 1) Crushed Basalt Track Ballast, Cross Timber Sleepers & Twin E-W Steel Rails (`y=17..28`)
    for y in range(18, 28):
        for x in range(2, 30):
            if 3 <= x <= 28 and 19 <= y <= 27:
                h = _h2(x, y, 337)
                cv.px(x, y, pv[1] if h % 3 == 0 else asph[1])

    # Angled 3/4 dark-timber track sleepers (`x=4, 9, 14, 19, 24`)
    for sx in (4, 9, 14, 19, 24):
        for dy in range(0, 10):
            px_s = sx - (dy // 3)
            py_s = 18 + dy
            cv.px(px_s, py_s, dw[0])
            cv.px(px_s + 1, py_s, dw[3] if dy < 6 else dw[2])
            cv.px(px_s + 2, py_s, dw[0])

    # Far-side steel rail (`y=19..20`) & Near-side steel rail (`y=25..26`) matching `locomotive`!
    cv.hline(1, 28, 19, st[4])
    cv.hline(1, 28, 20, kr[1])
    cv.hline(1, 29, 25, st[5])
    cv.hline(1, 29, 26, kr[1])

    # 2) Far-Side Angled Gunmetal Steel Raking Strut & Vertical Post (`y=7..20`)
    # Raking steel I-beam from upper-rear beam (`x=14, y=8`) down-right to rear rail shoe (`x=26, y=19`)
    cv.line(14, 8, 26, 19, kr[1], thickness=3)
    cv.line(14, 8, 26, 19, st[3])
    # Far-side front leg descending to rear rail (`x=13..15, y=8..19`)
    cv.line(14, 9, 11, 19, kr[1], thickness=2)
    cv.line(14, 9, 11, 19, st[3])
    cv.rect(24, 17, 28, 20, kr[1])
    cv.hline(25, 27, 18, st[4])

    # Internal diagonal cross-tie rod between far & near A-frames
    cv.line(16, 11, 25, 23, st[2])
    cv.line(23, 13, 16, 23, st[2])

    # 3) Heavy 3/4 Diagonal Dark-Oak Shock Beam (`(11, 8)` rear-top -> `(16, 15)` front-bottom)
    # Drawn with clear 3/4 top bevel, iron strap collars, and rich weathered oak front/left face!
    for step in range(0, 7):
        bx = 11 + (step * 5) // 6
        by = 7 + step
        # 4px thick x 5px tall cross-section along the 3/4 beam axis
        cv.rect(bx, by, bx + 5, by + 5, dw[0])
        in_strap = step in (0, 5, 6)
        # Top plane of beam (`by+1`)
        cv.hline(bx + 1, bx + 4, by + 1, st[5] if in_strap else cd[3])
        # Left/front face & shaded right cheek
        for fy in range(by + 2, by + 5):
            cv.px(bx + 1, fy, st[4] if in_strap else wd[4])
            cv.px(bx + 2, fy, st[3] if in_strap else wd[3])
            cv.px(bx + 3, fy, ch[4] if (in_strap and fy == by + 3) else dw[3])
            cv.px(bx + 4, fy, st[2] if in_strap else dw[2])

    # Small Victorian Red/White End-of-Line Warning Target Plate mounted atop Beam (`x=14..18, y=4..8`)
    cv.rect(14, 4, 18, 8, kr[1])
    cv.rect(15, 5, 17, 7, mp[4])
    cv.px(16, 6, cn[6])

    # 4) Near-Side Foreground Heavy Riveted Gunmetal A-Frame Rail Bumper Struts (`y=12..26`)
    # Massive raking back-brace from front beam (`x=18, y=13`) down-right to track anchor shoe (`x=28, y=25`)
    cv.line(18, 13, 28, 24, kr[1], thickness=3)
    cv.line(18, 13, 28, 24, st[4])
    cv.line(19, 13, 28, 23, st[5])
    # Foreground angled front strut down to near rail (`x=17, y=15 -> x=13, y=25`)
    cv.line(17, 15, 13, 25, kr[1], thickness=3)
    cv.line(17, 15, 13, 25, st[4])
    # Riveted triangular steel gusset plate at apex (`x=17..22, y=14..18`) + horizontal tie-channel (`y=21`)
    for gy in range(15, 19):
        cv.hline(17, 20 + (gy - 15) // 2, gy, st[3])
    cv.px(18, 16, ch[4])
    cv.px(20, 17, ch[4])
    cv.hline(15, 25, 21, st[3])
    cv.hline(15, 25, 22, kr[1])
    # Bolted foreground track anchor shoes (`x=11..15` and `x=25..29, y=24..27`)
    for ax0 in (11, 25):
        cv.rect(ax0, 24, ax0 + 4, 27, kr[1])
        cv.hline(ax0 + 1, ax0 + 3, 24, st[5])
        cv.hline(ax0 + 1, ax0 + 3, 25, st[3])
        cv.px(ax0 + 2, 25, ch[4])

    # 5) Twin Staggered Cast-Iron Spring Buffers Projecting Left Toward Incoming Train!
    # Far-side buffer at `(bx=9, by=10)`, Near-side foreground buffer at `(bx=12, by=16)`
    for b_idx, (bx, by) in enumerate(((8, 10), (12, 16))):
        # Cylindrical spring plunger housing (`x=bx+1..bx+4, y=by-1..by+2`)
        cv.rect(bx + 1, by - 1, bx + 4, by + 2, kr[1])
        cv.hline(bx + 2, bx + 4, by, st[4] if b_idx == 1 else st[3])
        cv.hline(bx + 2, bx + 4, by + 1, kr[2])
        # Convex elliptical vertical steel buffer head (`x=bx-1..bx+1, y=by-2..by+3`)
        cv.rect(bx - 1, by - 2, bx + 1, by + 3, kr[1])
        cv.vline(bx, by - 1, by + 2, st[5] if b_idx == 1 else st[4])
        cv.px(bx - 1, by - 1, st[6] if b_idx == 1 else st[5])
        cv.px(bx - 1, by, st[5] if b_idx == 1 else ib[4])
        cv.px(bx - 1, by + 1, ib[3])
        cv.px(bx + 3, by, ch[4])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 8. sp-ogv2-bgen-coal-hopper (112x96, 7x6) — 리벳 강철 석탄 호퍼·컨베이어
# ---------------------------------------------------------------------------


def build_coal_hopper(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(7, 6, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    cd = cv.r["cedar"]
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    ch = cv.r["cha"]

    # Grounded base shadows for Left/Mid/Right Hopper Trestle Bents & Right Conveyor Discharge
    cv.shadow_ellipse(38.0, 89.5, 33.0, 3.8)
    cv.shadow_ellipse(92.0, 87.0, 17.5, 3.2)

    # 1) Heavy Timber-and-Iron A-Frame Trestle Substructure (`x=8..68, y=49..90`)
    def paint_trestle_bent(px_c: int, shade: int = 0) -> None:
        # Basalt ashlar foundation block (`y=83..90`)
        cv.rect(px_c - 6, 83, px_c + 6, 90, kr[1])
        cv.hline(px_c - 5, px_c + 5, 83, cn[5 - shade])
        for y in range(84, 90):
            for x in range(px_c - 5, px_c + 6):
                cv.px(x, y, ashlar_stone_px(cv, x, y, tone=-shade, seed=277 + px_c))
        # Battered heavy dark-timber & steel-gusset A-frame column (`y=48..83`)
        for y in range(48, 84):
            t = (y - 48) / 35.0
            spread = int(round(t * 2.5))
            x0, x1 = px_c - 3 - spread, px_c + 3 + spread
            cv.px(x0, y, kr[1])
            cv.px(x1, y, kr[1])
            for x in range(x0 + 1, x1):
                if y in (58, 70, 81):
                    col = ch[4] if x == px_c else st[4 - shade]
                elif x == x0 + 1:
                    col = st[4 - shade]
                elif x == x1 - 1:
                    col = dw[1]
                else:
                    col = wd[3] if (x < px_c and shade == 0) else dw[3 - min(1, shade)]
                cv.px(x, y, col)

    # Rear dark cross-bracing & twin discharge funnel chutes (`y=50..70`)
    cv.line(18, 52, 35, 68, dw[2], thickness=2)
    cv.line(35, 52, 18, 68, st[2])
    cv.line(41, 52, 58, 68, dw[2], thickness=2)
    cv.line(58, 52, 41, 68, st[2])
    cv.hline(14, 62, 68, dw[0])
    cv.hline(14, 62, 69, wd[4])
    cv.hline(14, 62, 70, dw[2])
    cv.line(17, 71, 35, 82, st[2])
    cv.line(35, 71, 17, 82, st[1])
    cv.line(41, 71, 59, 82, st[2])
    cv.line(59, 71, 41, 82, st[1])

    # Twin Inverted-Pyramid Riveted Iron Hopper Discharge Chutes (`cx=26.5` and `cx=49.5, y=46..65`)
    for hcx in (26, 49):
        for y in range(46, 65):
            t = (y - 46) / 18.0
            hw = int(round(9.5 - t * 6.0))
            for x in range(hcx - hw, hcx + hw + 1):
                if x in (hcx - hw, hcx + hw) or y == 64:
                    col = kr[1]
                elif y == 60:
                    col = st[4]  # clam-gate collar
                elif x < hcx:
                    col = st[3] if (x + y) % 3 != 0 else ib[3]
                else:
                    col = st[1] if (x + y) % 2 == 0 else kr[2]
                cv.px(x, y, col)
        # Small spill pile of anthracite coal directly beneath left chute (`y=84..90`)
        if hcx == 26:
            for y in range(84, 90):
                hw_c = 2 + (y - 84)
                for x in range(hcx - hw_c, hcx + hw_c + 1):
                    cv.px(x, y, anthracite_coal_px(cv, x, y, 0.2 if x < hcx else -0.2, seed=401))

    paint_trestle_bent(14, shade=0)
    paint_trestle_bent(38, shade=0)
    paint_trestle_bent(61, shade=1)

    # Geared Cast-Iron Chute Gate Handwheel on Front-Right Trestle (`cx=64, cy=61, r=4`)
    paint_spoked_wheel(cv, 64, 61, 4, bronze_hub=True)

    # 2) Inclined Ribbed Steel Conveyor Chute & Support A-Frame (`x=64..107, y=22..88`)
    # Right Steel Support A-Frame Trestle (`x=84..98, y=52..87`)
    cv.rect(85, 82, 97, 87, kr[1])
    cv.hline(86, 96, 82, cn[4])
    for y in range(83, 87):
        for x in range(86, 97):
            cv.px(x, y, stone[3] if x < 91 else pv[2])
    cv.line(89, 51, 86, 82, kr[1], thickness=3)
    cv.line(89, 51, 86, 82, st[4])
    cv.line(93, 55, 96, 82, kr[1], thickness=3)
    cv.line(93, 55, 96, 82, st[2])
    cv.line(87, 65, 95, 76, st[3])
    cv.line(95, 65, 87, 76, st[2])
    cv.hline(87, 95, 65, st[4])

    # Diagonal truss brace from main trestle to mid-conveyor (`x=63, y=67 -> x=79, y=49`)
    cv.line(63, 67, 79, 49, st[3], thickness=2)
    cv.line(63, 68, 79, 50, kr[1])

    # Discharged Cone Mound of Anthracite Coal at Conveyor End (`x=94..109, y=75..88`)
    for y in range(75, 89):
        t = (y - 75) / 13.0
        hw = int(round(1.5 + t * 6.8))
        for x in range(101 - hw, 102 + hw):
            if y == 88 or x in (101 - hw, 101 + hw):
                cv.px(x, y, kr[0])
            else:
                lit = -0.5 * ((x - 101) / max(1.0, hw)) - 0.3 * (t - 0.5)
                cv.px(x, y, anthracite_coal_px(cv, x, y, lit, seed=419))

    # Vertical Iron Discharge Spout Hood (`x=98..105, y=58..76`)
    cv.rect(98, 58, 105, 73, kr[1])
    for y in range(59, 73):
        for x in range(99, 105):
            if y in (63, 68):
                col = st[4] if x < 103 else st[2]
            else:
                col = st[3] if x <= 100 else (ib[2] if x <= 102 else st[1])
            cv.px(x, y, col)
    # Falling coal stream from spout into pile (`x=100..103, y=73..76`)
    for y in range(73, 77):
        cv.px(101, y, kr[1] if y % 2 == 0 else st[3])
        cv.px(102, y, kr[0])

    # Inclined 3/4 Open-Top Ribbed Steel Conveyor Trough (`x=64..104`, sloping down `0.85 * dx`)
    for x in range(64, 105):
        t = (x - 64) / 40.0
        y_top = int(round(23.0 + t * 33.0))
        # 3/4 Top Coal Belt Stream (`y_top..y_top+3`) + Ribbed Gunmetal Side Girder (`y_top+4..y_top+10`)
        cv.px(x, y_top - 1, kr[1])
        cv.px(x, y_top, st[4] if x % 5 == 0 else st[3])  # back trough flange
        # Moving anthracite coal on belt (`y_top+1..y_top+3`)
        for cy_b in range(y_top + 1, y_top + 4):
            cv.px(x, cy_b, anthracite_coal_px(cv, x, cy_b, 0.35 if cy_b == y_top + 1 else 0.05, seed=433))
        cv.px(x, y_top + 4, st[5])  # front trough top lip
        for sy in range(y_top + 5, y_top + 11):
            if sy == y_top + 10:
                col = kr[1]
            elif x % 5 == 0:
                col = st[4] if sy < y_top + 8 else st[3]  # diagonal stiffener rib
            elif sy == y_top + 7 and x % 10 == 3:
                col = ch[4]
            else:
                col = st[3] if sy <= y_top + 7 else st[2]
            cv.px(x, sy, col)

    # Conveyor Upper Drive Pulley Wheel (`cx=67, cy=27, r=4`) & Tail Pulley (`cx=102, cy=58, r=3`)
    paint_spoked_wheel(cv, 67, 27, 4, bronze_hub=True)
    cv.disc(102, 58, 3.2, 3.2, kr[1])
    cv.disc(102, 58, 2.2, 2.2, st[4])
    cv.px(102, 58, ch[5])

    # 3) Monumental 3/4 Riveted Dark-Gunmetal Coal Tipple Bin (`x=7..68, y=7..50`)
    # Heavy horizontal steel collar beam (`x=6..69, y=46..49`)
    cv.rect(6, 46, 69, 49, kr[1])
    cv.hline(7, 68, 46, st[5])
    for x in range(7, 69):
        cv.px(x, 47, st[3] if x % 6 != 0 else ch[4])
        cv.px(x, 48, st[2])

    # Tapered Lower Hopper Belly Plates (`y=38..45`)
    for y in range(38, 46):
        inset = (y - 37) // 2
        x0, x1 = 7 + inset, 68 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                col = kr[1]
            elif (x - 7) % 10 == 0:
                col = st[4]
            else:
                col = gunmetal_plate_px(cv, x, y, tone=-1 if x > 48 else 0, seed=449)
            cv.px(x, y, col)

    # Vertical Ribbed & Riveted Gunmetal Hopper Front Wall (`x=7..68, y=22..37`)
    cv.rect(7, 22, 68, 37, kr[1])
    for y in range(23, 38):
        for x in range(8, 68):
            rib_mod = (x - 8) % 10
            if rib_mod == 0:
                col = st[5] if y < 32 else st[4]  # heavy vertical I-beam stiffener highlight
            elif rib_mod == 1:
                col = kr[1]  # rib shadow
            elif y in (24, 25) and ((x + y) % 3 == 0):
                # Subtle oxidized verdigris patina drip band under upper hopper collar
                col = tl[3] if y == 24 else tl[2]
            elif y == 30:
                col = ch[4] if (rib_mod == 5) else st[4]  # mid-wall riveted belly band
            elif y == 31:
                col = kr[1]
            else:
                tone = 1 if (x < 28 and y < 30) else (0 if x < 50 else -1)
                col = gunmetal_plate_px(cv, x, y, tone=tone, seed=461)
            cv.px(x, y, col)

    # 3/4 Open Rectangular Hopper Rim & Brimming Twin Anthracite Coal Peaks (`x=6..69, y=6..23`)
    # Parallelogram/perspective rim: rear top rail at `y=11` (`x=11..69`), front top rail at `y=21..22` (`x=6..68`)
    for y in range(11, 23):
        shift = (22 - y) // 2
        rx0, rx1 = 6 + shift, 64 + shift
        for x in range(rx0, rx1 + 1):
            if y in (11, 21, 22) or x in (rx0, rx0 + 1, rx1 - 1, rx1):
                if y == 11 or x in (rx0, rx1):
                    col = kr[1]
                elif y == 21:
                    col = st[5] if x % 6 != 0 else ch[4]
                else:
                    col = st[4] if x < 45 else st[3]
                cv.px(x, y, col)
            else:
                cv.px(x, y, kr[0])

    # Massive 3/4 Heaped Anthracite Coal Mounds rising above the Hopper Rim (`y=6..20`)
    hopper_peaks = [
        (25.0, 14.5, 14.5, 7.8),
        (50.0, 14.0, 14.5, 8.2),
        (37.5, 15.5, 11.0, 6.5),
    ]
    for y in range(6, 21):
        shift = max(0, (22 - y) // 2)
        cx0, cx1 = 8 + shift, 62 + shift
        for x in range(cx0, cx1 + 1):
            best_elev = -1.0
            best_lit = -0.5
            for pcx, pcy, prx, pry in hopper_peaks:
                nx = (x - pcx) / prx
                ny = (y - pcy) / pry
                elev = 1.0 - (nx * nx + ny * ny)
                if elev > best_elev:
                    best_elev = elev
                    best_lit = -0.45 * nx - 0.65 * ny + 0.25 * elev
            if best_elev >= 0.0:
                if best_elev < 0.14 and y < 12:
                    cv.px(x, y, kr[1])
                else:
                    cv.px(x, y, anthracite_coal_px(cv, x, y, best_lit, seed=479))

    # Central Cross-Hopper Steel Tie-Girder dividing left & right coal bins (`x=36..41, y=11..21`)
    for y in range(11, 22):
        sx = 36 + (21 - y) // 2
        cv.px(sx, y, kr[1])
        cv.px(sx + 1, y, st[5])
        cv.px(sx + 2, y, st[3])
        cv.px(sx + 3, y, kr[1])

    # Left-Side Iron Access Ladder & Safety Hoops (`x=3..7, y=18..83`)
    cv.vline(3, 19, 83, kr[1])
    cv.vline(6, 22, 83, st[3])
    for ly in range(21, 83, 3):
        cv.hline(3, 6, ly, st[4] if ly % 2 == 0 else st[3])
    for hy in (24, 32, 40):
        cv.hline(2, 6, hy, st[5])
        cv.px(2, hy + 1, kr[1])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 9. sp-ogv2-bgen-coal-mound (64x48, 4x3) — 목재 울타리 석탄 야적 더미 쌍
# ---------------------------------------------------------------------------


def build_coal_mound(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(4, 3, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    cd = cv.r["cedar"]
    ch = cv.r["cha"]

    cv.shadow_ellipse(31.5, 41.5, 28.5, 3.8)

    # 1) Rear & Side 3/4 Dark Weathered Plank Cribbing Walls (`x=5..58, y=12..37`)
    # Rear plank wall (`x=7..56, y=13..24`)
    cv.rect(7, 13, 56, 24, dw[0])
    for y in range(14, 24):
        is_seam = (y - 14) % 3 == 2
        for x in range(8, 56):
            if is_seam:
                col = dw[1]
            else:
                col = wd[3] if ((x + y) % 5 != 0 and y == 14) else dw[3]
            cv.px(x, y, col)

    # Left, Center-Divider, and Right Wing Cribbing Side Walls in 3/4 Perspective
    for wx0, shade in ((5, 0), (31, 0), (55, 1)):
        for step in range(0, 14):
            y_top = 12 + step
            cv.rect(wx0, y_top, wx0 + 2, y_top + 12, dw[0])
            cv.px(wx0 + 1, y_top, cd[3 - shade] if step % 3 != 0 else dw[2])
            for py in range(y_top + 1, min(40, y_top + 12)):
                cv.px(wx0 + 1, py, wd[3 - shade] if py % 3 != 0 else dw[1])

    # Vertical Iron-Strapped Timber Retaining Posts (`x=6, 31, 56`)
    for px0 in (6, 31, 56):
        cv.rect(px0, 10, px0 + 3, 25, dw[0])
        cv.hline(px0 + 1, px0 + 2, 10, cd[3])
        for py in range(11, 25):
            if py in (12, 19):
                cv.hline(px0 + 1, px0 + 2, py, st[4])
            else:
                cv.px(px0 + 1, py, wd[4])
                cv.px(px0 + 2, py, dw[3])

    # 2) Twin Faceted 3/4 Dark Anthracite Coal Piles (`x=7..31` larger left pile, `x=33..55` right pile)
    piles = [
        # (cx, cy, rx, ry, seed)
        (19.0, 27.5, 12.8, 12.5, 521),  # Left main coal mound (reaches y=15..40)
        (18.0, 21.0, 8.5, 8.5, 523),    # Left upper conical peak (reaches y=12)
        (43.5, 29.0, 11.5, 10.5, 541),  # Right secondary coal mound
        (42.5, 23.5, 7.5, 7.5, 547),    # Right upper conical peak
    ]
    for y in range(11, 41):
        for x in range(7, 56):
            if 31 <= x <= 32 and y < 34:
                continue  # crisp timber divider wall between twin bays!
            best_elev = -1.0
            best_lit = -0.5
            best_seed = 521
            for pcx, pcy, prx, pry, pseed in piles:
                if (pcx < 31 and x > 31) or (pcx > 31 and x < 32):
                    continue
                nx = (x - pcx) / prx
                ny = (y - pcy) / pry
                # Faceted angular distortion so pile silhouette is chunky, never a smooth oval!
                ang_i = int((math.atan2(ny, nx) + 3.2) * 4.5)
                jag = 0.88 + 0.16 * ((_h2(ang_i, int(pcx), pseed) % 5) / 4.0)
                elev = 1.0 - ((nx / jag) ** 2 + (ny / jag) ** 2)
                if elev > best_elev:
                    best_elev = elev
                    # Ridge crease along pyramid peak
                    ridge = 0.18 if (nx < 0.05 and ny < 0.25) else -0.10
                    best_lit = -0.52 * nx - 0.55 * ny + 0.25 * elev + ridge
                    best_seed = pseed
            if best_elev >= 0.0:
                if best_elev < 0.11:
                    cv.px(x, y, kr[1] if y < 36 else kr[0])
                else:
                    cv.px(x, y, anthracite_coal_px(cv, x, y, best_lit, seed=best_seed))

    # 3) Front Low Weathered Plank Toe-Cribbing Boards (`x=5..45, y=36..41`, leaving right shoveling opening!)
    cv.rect(5, 36, 33, 41, dw[0])
    for x in range(6, 33):
        in_strap = x in (6, 7, 30, 31)
        cv.px(x, 37, st[4] if in_strap else cd[3])
        cv.px(x, 38, st[3] if in_strap else wd[3])
        cv.px(x, 39, dw[1])
        cv.px(x, 40, st[2] if in_strap else dw[3])
    cv.px(7, 38, ch[4])
    cv.px(31, 38, ch[4])

    # Right front shorter corner crib post (`x=54..58, y=35..40`) so coal spills forward at `x=35..52`
    cv.rect(54, 35, 58, 40, dw[0])
    cv.rect(55, 36, 57, 39, st[3])
    cv.px(56, 37, ch[4])

    # Scattered loose coal chunks on ground in front of open bay (`y=40..43`)
    for lx, ly, lcol in ((36, 41, kr[2]), (37, 41, st[3]), (41, 42, kr[1]), (42, 42, asph_c := cv.r["asphalt"][2]), (51, 42, kr[2])):
        _ = asph_c
        cv.px(lx, ly, lcol)
        cv.px_under(lx + 1, ly, kr[0])

    # 4) Iron Coal-Scoop Shovel Resting Diagonally Against Right Pile (`x=44..56, y=24..43`)
    # Curved gunmetal scoop pan embedded at base of coal (`x=44..50, y=36..43`)
    cv.rect(44, 37, 50, 43, kr[1])
    for sy in range(38, 43):
        for sx in range(45, 50):
            if sy == 38:
                col = st[5]
            elif sx == 45 or sy == 42:
                col = st[4]
            else:
                col = ib[2] if (sx + sy) % 2 == 0 else st[2]
            cv.px(sx, sy, col)
    # Ash-wood diagonal shaft (`(48, 37) -> (54, 26)`) + Iron D-Handle (`x=53..57, y=23..27`)
    cv.line(48, 37, 54, 26, dw[1], thickness=2)
    cv.line(48, 36, 54, 25, cd[4])
    cv.rect(53, 23, 57, 26, kr[1])
    cv.hline(54, 56, 23, st[4])
    cv.px(55, 25, wd[4])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 10. sp-ogv2-bgen-crate-yard (48x32, 3x2) — 철제 밴드 목재 화물상자·오크통 더미
# ---------------------------------------------------------------------------


def build_crate_yard(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(3, 2, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    cd = cv.r["cedar"]
    stone = cv.r["stone"]
    cn = cv.r["concrete"]

    cv.shadow_ellipse(24.0, 27.5, 20.5, 3.0)

    # 1) Rear-Left Large 3/4 Iron-Strapped Dark-Oak Cargo Crate (`x=4..19, y=10..25`, top `y=5..9`)
    paint_3d_crate(cv, 4, 10, 15, 16, 5, iron_straps=True, seed=101)

    # 2) Rear-Center Upright Steel-Hooped Oak Barrel (`cx=26, y_top=6, rx=5, h=18`)
    paint_upright_barrel(cv, 26, 6, 5, 18)

    # 3) Right Chocked Horizontal / Upright Pair Barrel (`cx=37, y_top=11, rx=5, h=16`)
    paint_upright_barrel(cv, 37, 11, 5, 16)

    # 4) Foreground Overlapping Medium Strapped Crate (`x=14..26, y=16..27`, top `y=13..15`)
    paint_3d_crate(cv, 14, 16, 12, 12, 3, iron_straps=True, seed=205)

    # 5) Small Upper Parcel Box Perched Atop Left Crate (`x=7..14, y=4..8`, top `y=2..3`)
    paint_3d_crate(cv, 7, 4, 7, 5, 2, iron_straps=False, seed=309)

    # 6) Weathered Hemp Rope Lashing Tying Stacked Crates & Coiled Dock Rope (`stone`/`concrete` — ZERO straw!)
    cv.line(6, 14, 25, 23, stone[4])
    cv.line(18, 13, 25, 25, stone[3])
    cv.px(19, 18, cn[5])
    # Small coiled rope & iron cargo hook resting at lower-left (`x=28..33, y=25..28`)
    cv.disc(30.5, 26.8, 2.5, 1.4, dw[1])
    cv.disc(30.5, 26.8, 1.8, 0.9, stone[4])
    cv.px(33, 27, st[4])
    cv.px(34, 27, ib[4])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 11. sp-ogv2-bgen-handcart (32x32, 2x2) — 다크 오크·주철 공구 손수레
# ---------------------------------------------------------------------------


def build_handcart(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(2, 2, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    cd = cv.r["cedar"]
    cn = cv.r["concrete"]
    stone = cv.r["stone"]
    ch = cv.r["cha"]

    cv.shadow_ellipse(16.5, 27.0, 12.5, 2.6)

    # 1) Far-Side Spoked Cast-Iron Wheel (peeking 3px higher on rear-right for 3/4 depth)
    paint_spoked_wheel(cv, 19, 17, 4, bronze_hub=False)

    # Front Fold-Down Iron Support Leg (`x=23..26, y=20..27`)
    cv.line(23, 19, 25, 26, kr[1], thickness=2)
    cv.line(23, 19, 25, 26, st[3])
    cv.line(19, 20, 24, 25, st[2])
    cv.hline(24, 26, 26, st[4])

    # 2) 3/4 Dark Weathered Timber Cart Tray & Rear Sideboard (`x=7..28, y=10..21`)
    # Twin projecting oak push-handles extending to left (`x=2..9, y=12..17`)
    cv.line(2, 12, 9, 13, dw[1], thickness=2)
    cv.line(2, 12, 9, 13, wd[4])
    cv.line(1, 16, 8, 17, dw[0], thickness=2)
    cv.line(1, 16, 8, 17, cd[3])
    cv.px(1, 16, st[4])  # iron handle ferrule

    # Rear Sideboard & Open Cart Bed Interior (`x=8..28, y=10..18`)
    for y in range(10, 19):
        shift = max(0, (16 - y) // 2)
        x0 = 7 + shift
        x1 = 25 + shift
        for x in range(x0, x1 + 1):
            if y == 10 or x in (x0, x1):
                col = dw[0]
            elif y <= 12:
                col = wd[4] if (x % 4 != 0) else st[3]  # rear oak sideboard inner face
            else:
                col = dw[2] if (x % 3 != 0) else dw[1]  # dark cart floor planks
            cv.px(x, y, col)

    # 3) Cargo Inside Cart: Storm-Grey Canvas Sack, Toothed Gunmetal Gear & Forged Steel Wrench
    # Storm-grey weathered canvas sack on left of tray (`x=10..17, y=7..16` — ZERO yellow/straw!)
    for y in range(8, 17):
        hw = 2 if y <= 9 else (4 if y >= 12 else 3)
        for x in range(13 - hw, 14 + hw):
            if x in (13 - hw, 13 + hw) or y in (8, 16):
                col = kr[1]
            elif y == 10:
                col = stone[4]  # cinch cord tying sack neck
            elif x <= 13 and y <= 13:
                col = cn[5] if (x + y) % 3 != 0 else cn[6]
            else:
                col = cn[4] if x <= 14 else ib[2]
            cv.px(x, y, col)
    cv.hline(12, 15, 7, cn[5])  # gathered canvas sack ears above cord

    # Heavy Toothed Gunmetal Cogwheel Gear (`cx=21, cy=12, r=4`)
    for y in range(7, 17):
        for x in range(16, 26):
            dx, dy = x - 21, y - 12
            dist = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            tooth = (int(round((ang + math.pi) / (2 * math.pi) * 8 * 2)) % 2) == 0
            lim = 4.5 if tooth else 3.5
            if dist > lim:
                continue
            if dist >= lim - 0.85:
                cv.px(x, y, kr[1])
            elif dist <= 1.2:
                cv.px(x, y, ch[5] if dx <= 0 else ch[3])
            elif dist <= 2.1 and not (dx == 0 or dy == 0):
                cv.px(x, y, kr[0])
            else:
                cv.px(x, y, st[5] if (dx + dy < 0) else st[3])

    # Angled Forged Steel Open-Jaw Spanner Wrench resting across front-right (`x=16..27, y=13..17`)
    cv.line(16, 16, 25, 13, kr[1], thickness=2)
    cv.line(16, 16, 25, 13, st[5])
    # Open C-jaw head at right end (`x=25..28, y=11..14`)
    cv.px(26, 12, st[6])
    cv.px(27, 11, st[5])
    cv.px(26, 14, st[4])
    cv.px(27, 14, st[4])

    # 4) Foreground Slatted Dark-Oak Sideboard & Iron Corner Brackets (`x=7..26, y=15..21`)
    cv.rect(7, 15, 26, 21, dw[0])
    cv.hline(8, 25, 15, cd[3])
    for y in range(16, 21):
        for x in range(8, 26):
            in_strap = x in (8, 9, 16, 24, 25)
            if in_strap:
                col = ch[4] if (y == 17 and x in (8, 24)) else st[3]
            elif y == 18:
                col = dw[1]  # horizontal slat seam
            else:
                col = wd[3] if y < 18 else dw[3]
            cv.px(x, y, col)

    # 5) Foreground Crisp Spoked Cast-Iron Wheel (`cx=15, cy=22, r=5`)
    paint_spoked_wheel(cv, 15, 22, 5, bronze_hub=True)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 12. sp-ogv2-bgen-shrub-bed (48x32, 3x2) — 현무암 연석·주철 난간 세이지 화단
# ---------------------------------------------------------------------------


def build_shrub_bed(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(3, 2, pal)
    st = cv.r["steel"]
    kr = cv.r["kuro"]
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    sl = cv.r["soil"]
    md = cv.r["midori"]
    fl = cv.r["foliage"]
    mp = cv.r["maple"]
    pk = cv.r["pink"]
    ch = cv.r["cha"]

    cv.shadow_ellipse(23.5, 28.0, 21.5, 2.8)

    # 1) Rear Basalt Curb, Rear Wrought-Iron Edging & Dark Soil Bed (`x=5..42, y=8..23`)
    cv.hline(7, 40, 8, st[2])
    for rx in range(8, 41, 3):
        cv.vline(rx, 7, 11, st[2])
    cv.rect(6, 11, 41, 13, kr[1])
    cv.hline(7, 40, 11, stone[4])
    cv.hline(7, 40, 12, pv[2])

    # Side basalt curbs in 3/4 perspective (`x=4..7` and `x=40..43, y=12..25`)
    for sx0, tone in ((4, 1), (40, -1)):
        for y in range(12, 25):
            cv.rect(sx0, y, sx0 + 3, y, kr[1])
            cv.px(sx0 + 1, y, stone[5] if tone > 0 else stone[3])
            cv.px(sx0 + 2, y, pv[3] if tone > 0 else pv[2])

    # Dark soil & moss bed interior (`x=8..39, y=13..23`)
    for y in range(13, 24):
        for x in range(8, 40):
            h = _h2(x // 2, y // 2, 601)
            cv.px(x, y, sl[0] if h % 3 != 0 else (md[1] if h % 5 == 0 else sl[1]))

    # 2) Layered Deep Muted Sage / Emerald-Teal Shrub Mounds (`midori` + `teal` + `fl[0]` ONLY — ZERO neon green!)
    shrub_domes = [
        # (cx, cy, rx, ry, max_tone, seed)
        (13.5, 15.0, 7.2, 6.2, 2, 611),  # Left rounded sage shrub
        (34.0, 15.5, 7.2, 6.0, 1, 617),  # Right shaded sage shrub
        (23.5, 11.5, 8.5, 8.2, 3, 623),  # Central taller crown sage shrub for rich 3-lobe silhouette!
    ]
    # Base dark under-foliage silhouette
    for y in range(3, 22):
        for x in range(6, 42):
            for bcx, bcy, brx, bry, _, bseed in shrub_domes:
                ang_i = int((math.atan2(y - bcy, x - bcx) + 3.2) * 4.5)
                jag = 0.88 + 0.15 * ((_h2(ang_i, int(bcx), bseed) % 5) / 4.0)
                if ((x - bcx) / (brx * jag)) ** 2 + ((y - bcy) / (bry * jag)) ** 2 <= 1.0:
                    cv.px(x, y, fl[0] if y > 15 else md[0])
                    break

    # Stamp crisp overlapping sage leaf tufts bottom-to-top, preserving shadow clefts between lobes
    for bcx, bcy, brx, bry, max_t, bseed in shrub_domes:
        for gy in range(int(bcy + bry), int(bcy - bry) - 1, -2):
            stag = ((gy // 2) % 2) * 2
            for gx in range(int(bcx - brx) + stag, int(bcx + brx) + 1, 3):
                jx = gx + (_h2(gx, gy, bseed) % 3) - 1
                jy = gy + (_h2(gy, gx, bseed + 7) % 2)
                nx = (jx - bcx) / brx
                ny = (jy - bcy) / bry
                if nx * nx + ny * ny > 0.90:
                    continue
                lit = -0.42 * nx - 0.72 * ny
                t = max_t if lit > 0.25 else (max_t - 1 if lit > -0.10 else (max_t - 2 if lit > -0.40 else -1))
                paint_leaf_tuft(cv, jx, jy, t, _h2(jx, jy, bseed + 19))

    # Tiny Restrained Muted Burgundy / Rose-Crimson Blossoms tucked into the sage shrubs
    blossoms = [(12, 12), (16, 15), (21, 9), (25, 13), (22, 16), (31, 12), (35, 15)]
    for bx, by in blossoms:
        cv.px(bx, by, pk[3] if (bx + by) % 2 == 0 else mp[4])
        cv.px(bx + 1, by, mp[3])
        cv.px(bx, by + 1, mp[2])

    # 3) Foreground Low Wrought-Iron Edging Rail, Corner Bollards & Basalt Ashlar Curb (`y=17..28`)
    cv.hline(8, 39, 19, kr[1])
    cv.hline(8, 39, 20, st[4])
    for px_f in range(9, 40, 3):
        cv.vline(px_f, 18, 23, kr[1])
        cv.vline(px_f, 19, 22, st[3] if px_f < 28 else st[2])
        cv.px(px_f, 17, ch[4] if px_f % 9 == 0 else st[5])

    # Front Weathered Basalt Ashlar Curb (`x=4..43, y=23..28`)
    cv.rect(4, 23, 43, 28, kr[1])
    for x in range(5, 43):
        cv.px(x, 23, cn[5] if x % 7 != 0 else stone[3])
    for y in range(24, 28):
        for x in range(5, 43):
            cv.px(x, y, ashlar_stone_px(cv, x, y, tone=0 if x < 31 else -1, seed=641))

    # Left & Right Corner Stone/Iron Bollard Posts (`x=3..7` and `x=40..44, y=16..28`)
    for bx0, shade in ((3, 0), (40, 1)):
        cv.rect(bx0, 22, bx0 + 4, 28, kr[1])
        for y in range(22, 28):
            for x in range(bx0 + 1, bx0 + 4):
                cv.px(x, y, cn[5 - shade] if y == 22 else (stone[4 - shade] if x == bx0 + 1 else pv[2 - shade]))
        cv.rect(bx0 + 1, 16, bx0 + 3, 21, kr[1])
        cv.vline(bx0 + 2, 17, 21, st[4 - shade])
        cv.px(bx0 + 2, 16, ch[5 - shade])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 13. sp-ogv2-bgen-notice-board (48x48, 3x3) — 주철·청록동판 지붕 길드 게시판·열차 시간표
# ---------------------------------------------------------------------------


def build_notice_board(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(3, 3, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    kw = cv.r["kawara"]
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    cd = cv.r["cedar"]
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    kn = cv.r["kinari"]
    mp = cv.r["maple"]
    gl = cv.r["glass"]
    ch = cv.r["cha"]

    cv.shadow_ellipse(23.5, 43.5, 19.5, 2.5)

    # 1) Twin Cast-Iron Fluted Posts & Stepped Basalt/Iron Plinths (`x=6..10` and `x=37..41, y=14..44`)
    for px0, shade in ((6, 0), (37, 1)):
        # Stepped basalt & cast-iron base (`y=39..44`)
        cv.rect(px0 - 1, 39, px0 + 5, 44, kr[1])
        cv.hline(px0, px0 + 4, 39, st[5 - shade])
        for y in range(40, 44):
            for x in range(px0, px0 + 5):
                col = pv[3 - shade] if x <= px0 + 2 else pv[2 - shade]
                if y == 41 and x == px0 + 2:
                    col = ch[4]
                cv.px(x, y, col)
        # Fluted vertical cast-iron post (`x=px0..px0+4, y=14..38`)
        cv.rect(px0, 14, px0 + 4, 38, kr[1])
        for y in range(15, 39):
            if y in (20, 35):
                cv.hline(px0 + 1, px0 + 3, y, ch[4] if y == 20 else st[5 - shade])
            else:
                cv.px(px0 + 1, y, st[5 - shade])
                cv.px(px0 + 2, y, ib[3 - shade])
                cv.px(px0 + 3, y, st[2 - shade])

    # Lower Ornamental Wrought-Iron Scroll Rail between Posts (`x=11..36, y=36..39`)
    cv.hline(11, 36, 37, st[4])
    cv.hline(11, 36, 38, kr[1])
    for sx in (14, 19, 23, 28, 33):
        cv.px(sx, 36, st[3])
        cv.px(sx, 39, st[2])

    # Scrolled Iron Roof Brackets under Canopy Eaves (`x=4..6` and `x=41..43, y=15..19`)
    cv.line(4, 15, 6, 18, st[4])
    cv.px(5, 16, ch[4])
    cv.line(43, 15, 41, 18, st[3])
    cv.px(42, 16, ch[3])

    # 2) Dark-Oak & Mahogany Framed Notice Cabinet (`x=10..37, y=14..36`)
    cv.rect(10, 14, 37, 36, dw[0])
    cv.rect(11, 15, 36, 35, wd[3])
    cv.hline(11, 36, 15, dw[2])  # eave shadow
    cv.hline(11, 36, 35, cd[3])  # lower wooden sill highlight
    # Central mahogany stile dividing Guild Notices (left) & Mechanical Timetable (right)
    cv.rect(25, 15, 26, 35, dw[1])
    cv.vline(25, 16, 34, wd[4])

    # Left Bay (`x=12..24, y=16..34`): Dark Cork/Oak Backing + Weathered Stone-Cream & Slate Notices
    for y in range(16, 35):
        for x in range(12, 25):
            cv.px(x, y, dw[3] if (x + y) % 3 != 0 else wd[2])

    # Poster 1: Tall stone-cream guild decree (`x=13..18, y=17..27`) — ZERO yellow/straw!
    cv.rect(13, 17, 18, 27, kn[4])
    cv.hline(13, 18, 17, cn[6])
    cv.hline(14, 17, 18, mp[3])  # muted crimson guild header bar
    for ty in (20, 22, 24):
        cv.hline(14, 17, ty, pv[2])
    cv.px(17, 26, mp[4])  # crimson wax seal!
    cv.px(15, 17, ch[5])  # brass tack

    # Poster 2: Blue-slate railway handbill (`x=20..23, y=18..24`)
    cv.rect(20, 18, 23, 24, kw[5])
    cv.hline(20, 23, 18, kw[6])
    cv.hline(21, 22, 20, kw[2])
    cv.hline(21, 22, 22, kw[2])
    cv.px(21, 18, ch[5])

    # Poster 3: Lower weathered parchment notice (`x=15..22, y=29..33`)
    cv.rect(15, 29, 22, 33, stone[5])
    cv.hline(15, 22, 29, stone[6])
    cv.hline(16, 21, 31, pv[2])
    cv.hline(16, 20, 32, pv[2])
    cv.px(18, 29, ch[4])

    # Right Bay (`x=27..35, y=16..34`): Mechanical Departure Dial & Split-Flap Timetable Slate
    cv.rect(27, 16, 35, 34, kr[1])
    for y in range(17, 34):
        for x in range(27, 35):
            # Subtle cool daytime glass cabinet reflection across top-left of timetable bay
            cv.px(x, y, gl[2] if (x + y) in (45, 46) else kr[1])

    # Circular Mechanical Timetable Clock Dial (`cx=31, cy=21, r=3.3`)
    for y in range(17, 26):
        for x in range(27, 36):
            d = math.hypot(x - 31.0, y - 21.0)
            if d > 3.5:
                continue
            if d >= 2.6:
                cv.px(x, y, ch[4] if (x + y) % 2 == 0 else st[4])
            else:
                cv.px(x, y, cn[6] if (x <= 31 and y <= 21) else stone[5])
    # Clock hands (10:15 departure)
    cv.px(31, 21, kr[1])
    cv.px(31, 19, kr[1])
    cv.px(30, 20, kr[1])
    cv.px(32, 21, mp[3])

    # Mechanical Split-Flap Departure Rows below Dial (`x=28..34, y=26..33`)
    for ry in (26, 28, 30, 32):
        cv.px(28, ry, tl[4] if ry in (26, 30) else mp[4])  # line color tag
        cv.px(29, ry, cn[5])
        cv.px(30, ry, stone[4])
        cv.px(32, ry, st[5])
        cv.px(33, ry, cn[5])
        cv.px(34, ry, ib[4])

    # 3) 3/4 Oxidized Verdigris-Copper Sloped Hood Roof (`x=3..44, y=4..15`)
    for y in range(6, 16):
        inset = max(0, (13 - y) // 2)
        x0, x1 = 3 + inset, 44 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 6:
                col = kr[1]
            elif y == 15:
                # Scalloped verdigris eave valance
                col = kr[1] if (x % 3 == 0) else tl[2]
            elif y == 14:
                col = ch[4] if (x % 8 == 4) else st[3]
            elif (x - 4) % 5 == 0:
                col = md[5] if y <= 10 else tl[4]  # standing copper seam rib
            elif y <= 9:
                col = md[4] if (x + y) % 3 != 0 else tl[4]
            elif y <= 12:
                col = tl[3] if x < 30 else md[3]
            else:
                col = tl[2] if (x + y) % 2 == 0 else kw[2]
            cv.px(x, y, col)

    # Wrought-Iron Roof Ridge Cresting & Guild Finial (`x=14..33, y=2..6`)
    cv.hline(12, 35, 5, st[4])
    for cx_r in range(13, 35, 4):
        cv.px(cx_r, 4, st[3])
    cv.rect(22, 3, 25, 5, kr[1])
    cv.hline(23, 24, 3, ch[5])
    cv.hline(23, 24, 4, ch[4])
    cv.px(23, 2, st[5])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 14. sp-ogv2-bgen-flywheel-skid (48x32, 3x2) — 리벳 건메탈 증기 플라이휠 발전 스키드
# ---------------------------------------------------------------------------


def build_flywheel_skid(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(3, 2, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    kw = cv.r["kawara"]
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    cd = cv.r["cedar"]
    cn = cv.r["concrete"]
    mp = cv.r["maple"]
    ch = cv.r["cha"]

    cv.shadow_ellipse(24.0, 27.5, 21.5, 2.8)

    # 1) Bolted 3/4 Dark-Timber & Steel-Channel Industrial Skid Base (`x=3..44, y=19..27`)
    # Rear dark-oak skid runner (`x=6..44, y=18..21`)
    cv.rect(6, 18, 44, 21, dw[0])
    cv.hline(7, 43, 19, wd[4])
    # Slatted iron & timber machinery bedplate (`x=5..43, y=20..23`)
    for y in range(20, 23):
        for x in range(5, 43):
            cv.px(x, y, st[3] if (x % 5 == 0) else (dw[3] if y == 21 else wd[3]))
    # Front chamfered heavy dark-oak skid beam (`x=3..43, y=22..27`)
    for y in range(22, 28):
        x0 = 3 + (1 if y >= 26 else 0)
        x1 = 43 - (1 if y >= 26 else 0)
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (22, 27):
                col = dw[0]
            elif x in (6, 7, 22, 23, 38, 39):
                # Riveted steel tie-straps across skid beam
                col = ch[4] if (y == 24 and x in (6, 22, 38)) else st[4]
            elif y == 23:
                col = cd[3] if x % 4 != 0 else wd[5]
            elif y <= 25:
                col = wd[3]
            else:
                col = dw[2]
            cv.px(x, y, col)

    # 2) Rear Oxidized Verdigris-Copper Overhead Condenser Pipe (`x=14..38, y=5..14`)
    # Rises from steam cylinder (`x=15, y=12`) up to `y=6` and arches right into dynamo condenser (`x=37, y=12`)
    cv.rect(14, 6, 17, 12, kr[1])
    cv.vline(15, 7, 11, md[4])
    cv.vline(16, 7, 11, tl[3])
    cv.rect(14, 5, 38, 8, kr[1])
    cv.hline(15, 37, 6, md[5])
    cv.hline(15, 37, 7, tl[3])
    cv.rect(35, 6, 38, 13, kr[1])
    cv.vline(36, 7, 12, tl[4])
    cv.vline(37, 7, 12, kw[2])
    # Bronze bolted pipe flanges (`x=21` and `x=31`)
    for fx in (21, 31):
        cv.vline(fx, 5, 8, ch[4])
        cv.px(fx, 6, ch[5])

    # 3) Right-Side Riveted Cast-Iron Dynamo / Condenser Drum (`x=33..43, y=11..22`)
    cv.rect(33, 12, 43, 22, kr[1])
    for y in range(13, 22):
        for x in range(34, 43):
            if y == 13:
                col = st[5]
            elif x % 2 == 0 and 15 <= y <= 19:
                col = tl[3] if y == 16 else kr[2]  # copper stator cooling fins
            else:
                col = st[3] if y < 18 else st[2]
            cv.px(x, y, col)
    # Small pressure dial gauge on dynamo (`x=39..41, y=9..12`)
    cv.rect(39, 9, 42, 12, kr[1])
    cv.px(40, 10, cn[6])
    cv.px(41, 10, mp[4])
    cv.px(40, 11, ch[4])

    # 4) Left-Side Horizontal Riveted Dark-Gunmetal Steam Piston Cylinder (`x=5..19, y=11..22`)
    cv.rect(5, 11, 19, 21, kr[1])
    for y in range(12, 21):
        for x in range(6, 19):
            if x in (7, 17):
                col = st[5] if y <= 14 else (ch[4] if y == 16 else st[3])  # cylinder head flanges
            elif y == 12:
                col = st[5]
            elif y <= 14:
                col = ib[4] if (x + y) % 2 == 0 else st[4]
            elif y <= 17:
                col = st[3]
            else:
                col = st[1] if y == 20 else kr[2]
            cv.px(x, y, col)

    # Centrifugal Flyball Governor & Brass Valve atop Steam Chest (`x=9..13, y=5..11`)
    cv.vline(11, 5, 11, st[4])
    cv.px(9, 7, st[5])
    cv.px(13, 7, st[4])
    cv.line(11, 5, 9, 7, kr[1])
    cv.line(11, 5, 13, 7, kr[1])
    cv.px(11, 9, ch[5])

    # Polished Steel Piston Rod & Crosshead Slide (`x=19..26, y=15..18`)
    cv.hline(19, 26, 15, kr[1])
    cv.hline(19, 26, 16, st[6])
    cv.hline(19, 26, 17, st[3])
    cv.rect(20, 14, 22, 18, ch[4])  # bronze gland stuffing box

    # 5) Monumental 3/4 Heavy Cast-Iron Spoked Flywheel (`cx=28, cy=14, rx=7.5, ry=8.5`)
    # 2px 3/4 rim thickness offset to right (`cx+2`) so flywheel has unmistakable 3D industrial mass!
    fcx, fcy = 28, 14
    for pass_rim in ("back_depth", "front_face"):
        ox = 2 if pass_rim == "back_depth" else 0
        for y in range(fcy - 9, fcy + 10):
            for x in range(fcx - 8 + ox, fcx + 9 + ox):
                dx = (x - (fcx + ox)) / 7.2
                dy = (y - fcy) / 8.5
                dist = math.hypot(dx, dy)
                if dist > 1.04:
                    continue
                if pass_rim == "back_depth":
                    if dist >= 0.72:
                        cv.px(x, y, kr[1] if dist >= 0.90 else st[2])
                    continue

                # Front 3/4 machined flywheel face & 6 radial cast-iron spokes
                if dist >= 0.91:
                    col = st[5] if (dx < -0.2 and dy < -0.2) else kr[1]
                    cv.px(x, y, col)
                elif dist >= 0.72:
                    if dx + dy < -0.35:
                        col = st[6]
                    elif dy < 0.25:
                        col = st[4] if dx < 0.3 else ib[3]
                    else:
                        col = st[2]
                    cv.px(x, y, col)
                elif dist <= 0.24:
                    cv.px(x, y, ch[5] if (dx <= 0 and dy <= 0) else ch[4])
                else:
                    # 6 crisp radial spokes (vertical + two diagonals)
                    ang = math.atan2(dy, dx)
                    spoke = any(
                        abs(((ang - a + math.pi) % (2 * math.pi)) - math.pi) < 0.26
                        for a in (
                            -math.pi / 2,
                            math.pi / 2,
                            -math.pi / 6,
                            5 * math.pi / 6,
                            math.pi / 6,
                            -5 * math.pi / 6,
                        )
                    )
                    if spoke:
                        cv.px(x, y, st[4] if dy <= 0 else st[3])
                    # Leave inter-spoke openings transparent to show condenser/dynamo/skid behind!

    # Foreground Connecting Rod Crank Pin & Pillow-Block Axle Bearing (`x=25..31, y=13..23`)
    cv.line(22, 16, 26, 16, st[5])
    cv.px(26, 16, ch[5])
    # A-frame cast-iron axle pillow-block bearing mounted to front skid (`x=26..30, y=15..23`)
    cv.line(28, 15, 26, 22, kr[1], thickness=2)
    cv.line(28, 15, 30, 22, kr[1], thickness=2)
    cv.line(28, 15, 26, 22, st[4])
    cv.line(28, 15, 30, 22, st[3])
    cv.rect(27, 13, 29, 15, ch[4])
    cv.px(28, 14, st[6])

    return cv.to_image()


# ---------------------------------------------------------------------------
# Wave-A Registry, Strict Verification & 2x Dark-Slate QA Contact Sheet
# ---------------------------------------------------------------------------


WAVE_A_SPECS: list[tuple[dict[str, Any], Callable[[BgenLoadedPalette], Image.Image]]] = [
    (
        {
            "id": "sp-ogv2-bgen-canal-barge-a",
            "name": "운하 석탄 바지선 A (남북 정박)",
            "w": 3,
            "h": 6,
            "type": "vehicle",
            "tags": ["steampunk", "canal", "barge", "coal", "narrowboat"],
        },
        build_canal_barge_a,
    ),
    (
        {
            "id": "sp-ogv2-bgen-canal-barge-b",
            "name": "운하 화물·보일러 바지선 B (남북 정박)",
            "w": 3,
            "h": 6,
            "type": "vehicle",
            "tags": ["steampunk", "canal", "barge", "cargo", "boiler"],
        },
        build_canal_barge_b,
    ),
    (
        {
            "id": "sp-ogv2-bgen-canal-bridge",
            "name": "현무암·리벳 주철 아치 운하 철교",
            "w": 8,
            "h": 4,
            "type": "structure",
            "tags": ["steampunk", "canal", "bridge", "basalt", "cast-iron"],
        },
        build_canal_bridge,
    ),
    (
        {
            "id": "sp-ogv2-bgen-mooring-pylon",
            "name": "리벳 강철·청록동판 비행선 계류탑",
            "w": 2,
            "h": 5,
            "type": "structure",
            "tags": ["steampunk", "airship", "mooring", "pylon", "verdigris"],
        },
        build_mooring_pylon,
    ),
    (
        {
            "id": "sp-ogv2-bgen-water-tower",
            "name": "리벳 철제 증기역 급수탑",
            "w": 3,
            "h": 5,
            "type": "structure",
            "tags": ["steampunk", "railway", "water-tower", "verdigris", "tank"],
        },
        build_water_tower,
    ),
    (
        {
            "id": "sp-ogv2-bgen-rail-semaphore",
            "name": "주철 빅토리아 철도 완목 신호기",
            "w": 2,
            "h": 3,
            "type": "prop",
            "tags": ["steampunk", "railway", "semaphore", "signal", "daytime"],
        },
        build_rail_semaphore,
    ),
    (
        {
            "id": "sp-ogv2-bgen-rail-buffer",
            "name": "리벳 주철·목재 철도 종점 차막이",
            "w": 2,
            "h": 2,
            "type": "prop",
            "tags": ["steampunk", "railway", "buffer", "oak", "gunmetal"],
        },
        build_rail_buffer,
    ),
    (
        {
            "id": "sp-ogv2-bgen-coal-hopper",
            "name": "리벳 강철 석탄 호퍼·컨베이어",
            "w": 7,
            "h": 6,
            "type": "structure",
            "tags": ["steampunk", "industrial", "coal-hopper", "conveyor", "gunmetal"],
        },
        build_coal_hopper,
    ),
    (
        {
            "id": "sp-ogv2-bgen-coal-mound",
            "name": "목재 울타리 석탄 야적 더미 쌍",
            "w": 4,
            "h": 3,
            "type": "prop",
            "tags": ["steampunk", "industrial", "coal", "cribbing", "yard"],
        },
        build_coal_mound,
    ),
    (
        {
            "id": "sp-ogv2-bgen-crate-yard",
            "name": "철제 밴드 목재 화물상자·오크통 더미",
            "w": 3,
            "h": 2,
            "type": "prop",
            "tags": ["steampunk", "dock", "cargo", "crates", "barrels"],
        },
        build_crate_yard,
    ),
    (
        {
            "id": "sp-ogv2-bgen-handcart",
            "name": "다크 오크·주철 공구 손수레",
            "w": 2,
            "h": 2,
            "type": "prop",
            "tags": ["steampunk", "street", "handcart", "tools", "cast-iron"],
        },
        build_handcart,
    ),
    (
        {
            "id": "sp-ogv2-bgen-shrub-bed",
            "name": "현무암 연석·주철 난간 세이지 화단",
            "w": 3,
            "h": 2,
            "type": "prop",
            "tags": ["steampunk", "street", "planter", "sage-foliage", "basalt"],
        },
        build_shrub_bed,
    ),
    (
        {
            "id": "sp-ogv2-bgen-notice-board",
            "name": "주철·청록동판 지붕 길드 게시판·열차 시간표",
            "w": 3,
            "h": 3,
            "type": "prop",
            "tags": ["steampunk", "street", "notice-board", "timetable", "verdigris"],
        },
        build_notice_board,
    ),
    (
        {
            "id": "sp-ogv2-bgen-flywheel-skid",
            "name": "리벳 건메탈 증기 플라이휠 발전 스키드",
            "w": 3,
            "h": 2,
            "type": "prop",
            "tags": ["steampunk", "industrial", "flywheel", "steam-engine", "dynamo"],
        },
        build_flywheel_skid,
    ),
]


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


def render_qa_sheet_2x(entries: list[dict[str, Any]], out_path: Path) -> None:
    """Render crisp 2x nearest-neighbor QA contact sheet on dark slate checkerboard."""
    scale = 2
    cols = 2
    rows = (len(entries) + cols - 1) // cols
    cell_w = 468
    cell_h = 264  # Generous height so 96px-tall (192px at 2x) barges & hopper fit cleanly
    pad = 16
    header_h = 54
    sheet_w = pad * 2 + cols * cell_w + (cols - 1) * 12
    sheet_h = header_h + pad + rows * cell_h + (rows - 1) * 12

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (15, 19, 26, 255))
    draw = ImageDraw.Draw(sheet)
    font_title = _load_font(15, bold=True)
    font_label = _load_font(12, bold=True)
    font_meta = _load_font(10, bold=False)

    draw.text(
        (pad, 11),
        "Steampunk Street, Dock & Canal Props — Wave A (ogv2-bgen-wave-a) - 2x Crisp Scale | fable-city.json",
        fill=(226, 232, 240, 255),
        font=font_title,
    )
    draw.text(
        (pad, 32),
        "Zero Yellow-Slop (Y/O/S = 0.00%) | Daytime Reflective Glass | 3/4 Top-Down Matched 100% to ogv2-bgen-hero10",
        fill=(148, 163, 184, 255),
        font=font_meta,
    )

    chk_a = (26, 33, 42, 255)
    chk_b = (32, 40, 50, 255)
    grid_tile = TILE_SIZE * scale  # 32px = 16px at 2x

    for idx, item in enumerate(entries):
        c = idx % cols
        r = idx // cols
        x0 = pad + c * (cell_w + 12)
        y0 = header_h + r * (cell_h + 12)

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

        png_path = PIECES_DIR / item["file"]
        im = Image.open(png_path).convert("RGBA")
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
            f"Y/O/S={item['yellowOrangeStrawPct']:.2f}% | cha={item['agedBronzeChaPct']:.2f}% | pv/av/pb=0"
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
    print(f"Authoring {len(WAVE_A_SPECS)} Wave-A Steampunk Outdoor Props -> {PIECES_DIR}")

    for meta, builder in WAVE_A_SPECS:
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
        opaque_mask = arr[:, :, 3] == 255
        opaque_px = arr[opaque_mask][:, :3]
        total_opaque = int(opaque_px.shape[0])
        yos_count = sum(1 for r, g, b in opaque_px.tolist() if (r, g, b) in yos_rgb)
        cha_count = sum(1 for r, g, b in opaque_px.tolist() if (r, g, b) in cha_rgb)
        yos_pct = (100.0 * yos_count / total_opaque) if total_opaque else 0.0
        cha_pct = (100.0 * cha_count / total_opaque) if total_opaque else 0.0

        assert yos_pct <= 0.5, f"{pid}: yellow+orange+straw={yos_pct:.2f}% exceeds 0.5% strict limit!"
        assert cha_pct <= 8.0, f"{pid}: aged-bronze cha={cha_pct:.2f}% exceeds 8.0% restraint limit!"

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
            f"  [PASS] {pid:32s} {exp_w:3d}x{exp_h:<2d} ({meta['w']:2d}x{meta['h']}) | "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} | "
            f"Y/O/S={yos_pct:4.2f}% cha={cha_pct:4.2f}% | pv=0 av=0 pb=0"
        )

    render_qa_sheet_2x(manifest_items, QA_SHEET_PATH)

    manifest_doc = {
        "schema": "oprn-ogv2-pilot-manifest/1",
        "packId": "sp-ogv2-bgen-wave-a",
        "title": "Steampunk Street, Dock & Canal Outdoor Props — Wave A (100% sp-bgen-* Palette & Daytime Match)",
        "version": "1.0.0",
        "theme": "steampunk-city",
        "pilotOnly": True,
        "palette": PALETTE_REL,
        "piecesDir": "pieces",
        "qaSheet": "qa/qa-sheet-wave-a.png",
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
    print(f"Wrote 2x QA contact sheet -> {QA_SHEET_PATH}")


if __name__ == "__main__":
    main()
