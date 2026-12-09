#!/usr/bin/env python3
"""Steampunk Industrial Boiler Complex, Viaduct Station, Gatehouse, Perimeter & Pipe Manifold — Wave C (`ogv2-bgen-wave-c`).

Authors 17 bespoke 3/4 top-down Victorian Steampunk industrial buildings, seamless 96px
factory perimeter wall modules, boiler-pit stone staircases, and riveted steam-pipe manifold
modules locked 100% to `harness/building-gen/palettes/fable-city.json` (`pv=0, av=0, pb=0`),
matching the exact cool dark gunmetal, oxidized verdigris-copper, weathered soot-kiln brick,
heavy basalt ashlar quoins, daytime reflective `glass`, and zero-yellow discipline (`0.00%`)
of `w02_sp_industrial_bgen.py` and `w01_sp_bgen_hero_props.py`.

QA review deliverables only (no bake into `public/assets/...`):
  - Pieces:   `tiledata/steampunk-city/ogv2-bgen-wave-c/pieces/*.png` (17 PNGs)
  - Manifest: `tiledata/steampunk-city/ogv2-bgen-wave-c/manifest.json`
  - QA Sheet: `tiledata/steampunk-city/ogv2-bgen-wave-c/qa/qa-sheet-wave-c.png` (2x scale + assembled previews)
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
OUT_ROOT = REPO_ROOT / "tiledata" / "steampunk-city" / "ogv2-bgen-wave-c"
PIECES_DIR = OUT_ROOT / "pieces"
QA_DIR = OUT_ROOT / "qa"
QA_SHEET_PATH = QA_DIR / "qa-sheet-wave-c.png"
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


# ---------------------------------------------------------------------------
# Unified `sp-bgen` Industrial Surface Shaders (0.00% Yellow/Orange/Straw!)
# ---------------------------------------------------------------------------


def gunmetal_iron_roof_px(
    cv: Canvas,
    x: int,
    y: int,
    *,
    y_top: int = 11,
    y_bot: int = 43,
    tone: int = 0,
    tile_period: int = 32,
    seed: int = 17,
) -> RGB:
    """Riveted dark gunmetal & standing-seam ribbed barrel-vault factory iron roof (`w02_sp_industrial_bgen.py`)."""
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]
    asph = cv.r["asphalt"]

    tx = x % tile_period if tile_period > 0 else x
    rib_x = tx % 4
    ry = max(0, y - y_top)
    plate_row = ry // 6
    py = ry % 6
    h = _h2(tx // 4, plate_row, seed)

    span = max(1, y_bot - y_top)
    frac = ry / span
    soot = 1 if frac >= 0.74 else 0

    if tone > 0:  # Sunlit West slope
        if py == 5:
            return st[2]
        if rib_x == 0:
            return st[5] if frac < 0.62 else st[4]
        if rib_x == 3:
            return st[2]
        if py == 1 and rib_x == 1 and h % 3 == 0:
            return st[6]
        return ib[4 - soot] if (h % 2 == 0) else st[4 - soot]

    if tone < 0:  # Shaded East slope
        if py == 5 or rib_x == 3:
            return asph[1]
        if rib_x == 0:
            return st[3] if frac < 0.62 else st[2]
        if py == 1 and rib_x == 1 and h % 5 == 0:
            return ch[3]
        return kr[2] if (h % 2 == 0 or soot) else st[1]

    # Front curved barrel-vault slope (standing ribs every 4px + horizontal lap rivets)
    if rib_x == 0:
        return st[4] if frac < 0.45 else (st[3] if frac < 0.78 else st[2])
    if rib_x == 3:
        return asph[1] if frac >= 0.58 else kr[2]
    if py == 5:
        return kr[2] if rib_x == 2 else st[2]
    if py == 0:
        if rib_x == 1:
            return ch[4] if (h % 7 == 0) else st[5 - soot]
        return ib[3 - soot]
    if soot:
        return st[2] if (h % 3 != 0) else asph[2]
    if frac < 0.30:
        return ib[4] if (rib_x == 1 and h % 3 != 0) else st[3]
    return st[3] if (rib_x == 1 and h % 2 == 0) else ib[2]


def verdigris_roof_px(cv: Canvas, x: int, y: int, tone: int = 0, seed: int = 29) -> RGB:
    """Oxidized verdigris-copper & gunmetal standing-seam plating (ZERO straw!)."""
    tl = cv.r["teal"]
    md = cv.r["midori"]
    kw = cv.r["kawara"]
    st = cv.r["steel"]
    ch = cv.r["cha"]

    row = y // 5
    cy = y % 5
    rx = x % 6
    h = _h2(x // 6, row, seed)

    if tone > 0:
        if rx == 0:
            return tl[4] if y % 4 != 0 else ch[5]
        if cy == 4 or rx == 5:
            return md[2]
        return tl[4] if (cy <= 1 and h % 2 == 0) else (md[4] if h % 3 != 0 else tl[3])
    if tone < 0:
        if rx == 0:
            return md[3]
        if cy == 4 or rx == 5:
            return st[1]
        return md[2] if h % 2 == 0 else tl[1]

    if rx == 0:
        return tl[4] if cy < 3 else md[3]
    if rx == 5 or cy == 4:
        return md[1] if h % 2 == 0 else kw[1]
    if cy == 0 and rx == 2 and h % 5 == 0:
        return ch[4]
    return tl[3] if (h + rx) % 3 != 0 else md[3]


def kiln_brick_px(
    cv: Canvas,
    x: int,
    y: int,
    *,
    y_eave: int | None = None,
    tile_period: int = 16,
    seed: int = 37,
) -> RGB:
    """Soot-kiln dark clinker & oxblood Victorian foundry brick (0% `cha` so bronze stays <=6%!)."""
    br = cv.r["brick"]
    sl = cv.r["soil"]
    wd = cv.r["wood"]
    cd = cv.r["cedar"]
    pv = cv.r["pavement"]
    ak = cv.r["aka"]

    row = y // 4
    cy = y % 4
    off = (row % 2) * 8
    tx = (x + off) % tile_period if tile_period > 0 else (x + off)
    bx = (x + off) % 16
    b_idx = ((x % tile_period) + off) // 16 if tile_period > 0 else (x + off) // 16
    h = _h2(b_idx * 3 + (0 if bx < 10 else 1) + (tx // 8), row, seed)

    # Soot-darkened lime/ash mortar bed
    if cy == 3:
        return pv[2] if (bx + row) % 4 == 0 else sl[1]
    if bx in (9, 15):
        return sl[1] if cy > 0 else pv[2]

    is_header = bx >= 10
    if is_header:
        base = sl[2] if h % 2 == 0 else br[2]
        hi = cd[2] if h % 2 == 0 else br[3]
    else:
        pick = h % 6
        base = (br[2], wd[2], sl[2], br[3], cd[1], ak[2])[pick]
        hi = (br[4], wd[3], sl[3], br[4], cd[2], ak[4])[pick]

    if y_eave is not None and y <= y_eave + 2:
        return br[1] if cy > 0 else sl[1]
    if cy == 0:
        return hi
    if cy == 2 and h % 3 == 0:
        return br[1]
    return base


def basalt_stone_px(cv: Canvas, x: int, y: int, tone: int = 0, seed: int = 43) -> RGB:
    """Weathered Victorian basalt & Portland ashlar stone block shader."""
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    row = y // 4
    cy = y % 4
    bx = (x + (row % 2) * 4) % 8
    h = _h2((x + (row % 2) * 4) // 8, row, seed)
    if cy == 3 or bx == 7:
        return pv[1] if tone <= 0 else stone[2]
    if tone > 0:
        return cn[5] if (cy == 0 or h % 3 == 0) else stone[5]
    if tone == 0:
        if cy == 0:
            return stone[4] if h % 2 == 0 else pv[4]
        return pv[3] if h % 3 != 0 else stone[3]
    return pv[2] if h % 2 == 0 else pv[1]


# ---------------------------------------------------------------------------
# Shared Architectural Motifs (Quoins, Plinths, Skylights, Daytime Windows, Chimneys)
# ---------------------------------------------------------------------------


def paint_basalt_quoins(cv: Canvas, x_edge: int, side: str, y0: int, y1: int, y_phase: int = 0) -> None:
    """Heavy dressed basalt corner quoins with bolted iron corner straps (`side` = 'l' or 'r')."""
    pv = cv.r["pavement"]
    st = cv.r["steel"]
    ch = cv.r["cha"]
    kr = cv.r["kuro"]

    for y in range(y0, y1 + 1):
        yg = y - y0 + y_phase
        blk = yg // 6
        by = yg % 6
        long_q = (blk % 2 == 0)
        w_q = 5 if long_q else 3
        if side == "l":
            for dx in range(w_q):
                x = x_edge + dx
                if dx == 0:
                    col = kr[1]
                elif by == 0:
                    col = pv[4]
                elif by == 5 or dx == w_q - 1:
                    col = pv[1]
                else:
                    col = pv[3] if dx <= 2 else pv[2]
                cv.px(x, y, col)
            if by == 2 and long_q:
                cv.px(x_edge + 3, y, ch[4])
        else:
            for dx in range(w_q):
                x = x_edge - dx
                if dx == 0:
                    col = kr[1]
                elif by == 0:
                    col = pv[3]
                elif by == 5 or dx == w_q - 1:
                    col = pv[0]
                else:
                    col = pv[2] if dx >= 2 else pv[1]
                cv.px(x, y, col)
            if by == 2 and long_q:
                cv.px(x_edge - 3, y, st[4])


def paint_foundry_plinth(
    cv: Canvas,
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    *,
    closed_edges: bool = True,
) -> None:
    """Heavy riveted cast-iron & dark basalt industrial plinth (typically 7..8px tall)."""
    pv = cv.r["pavement"]
    st = cv.r["steel"]
    ch = cv.r["cha"]
    asph = cv.r["asphalt"]
    kr = cv.r["kuro"]

    cv.hline(x0, x1, y0, st[4])
    cv.hline(x0, x1, y0 + 1, st[2])
    for y in range(y0 + 2, y1):
        row = (y - (y0 + 2)) // 3
        for x in range(x0, x1 + 1):
            joint = ((x + row * 4) % 8 == 0) or (y == y0 + 4 and (y1 - y0 >= 7))
            if joint:
                col = pv[0]
            elif y == y0 + 2:
                col = pv[3] if (x % 8 != 1) else st[3]
            else:
                col = asph[2] if (x + y) % 3 == 0 else pv[2]
            if y == y0 + 2 and (x % 16 == 4):
                col = ch[4]
            cv.px(x, y, col)
    cv.hline(x0, x1, y1, kr[1])
    if closed_edges:
        cv.vline(x0, y0, y1, kr[1])
        cv.vline(x1, y0, y1, kr[1])


def paint_daytime_glass(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    mullion_xs: tuple[int, ...] = (),
    transom_ys: tuple[int, ...] = (),
    arched: bool = False,
) -> None:
    """Strictly daytime cool reflective blue-slate glass (`glass[1..6]`) — ZERO warm/yellow pixels!"""
    gl = cv.r["glass"]
    st = cv.r["steel"]
    kr = cv.r["kuro"]

    cx = 0.5 * (x0 + x1)
    rx = max(1.5, 0.5 * (x1 - x0) + 0.6)
    h = max(1, y1 - y0 + 1)
    arch_h = max(3.0, min(7.0, 0.36 * h))

    for y in range(y0, y1 + 1):
        ry_frac = (y - y0) / max(1, h - 1)
        for x in range(x0, x1 + 1):
            if arched and y < y0 + arch_h:
                dx = (x - cx) / rx
                dy = (y - (y0 + arch_h)) / arch_h
                if dx * dx + dy * dy > 1.02:
                    continue
            diag = (x - x0) + (y - y0)
            if (x - x0) in (1, 2) and (y - y0) in (1, 2) and (not arched or y >= y0 + 2):
                col = gl[6]
            elif diag in (3, 4, 5) and ry_frac < 0.55:
                col = gl[5]
            elif ry_frac < 0.30:
                col = gl[4] if (x + y) % 3 != 0 else gl[3]
            elif ry_frac < 0.65:
                col = gl[3] if (diag % 5 in (0, 1)) else gl[2]
            else:
                col = gl[1] if (x + y) % 2 == 0 else kr[1]
            cv.px(x, y, col)

    for mx in mullion_xs:
        if x0 < mx < x1:
            for y in range(y0, y1 + 1):
                if cv.is_opaque(mx, y):
                    cv.px(mx, y, st[2] if y < y0 + h // 2 else kr[1])
    for ty in transom_ys:
        if y0 < ty < y1:
            for x in range(x0, x1 + 1):
                if cv.is_opaque(x, ty):
                    cv.px(x, ty, st[2])


def paint_arched_factory_window(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    iron_hood: bool = True,
) -> None:
    """Victorian arched factory window with basalt/iron surround, mullions & cool daytime reflective glass."""
    st = cv.r["steel"]
    pv = cv.r["pavement"]
    stone = cv.r["stone"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]

    x1 = x0 + w - 1
    y1 = y0 + h - 1
    cx = 0.5 * (x0 + x1)
    arch_ry = max(4.0, w * 0.42)
    spring_y = y0 + int(round(arch_ry))

    # Outer stone/iron arch & jamb surround
    for y in range(y0 - 2, y1 + 1):
        for x in range(x0 - 2, x1 + 3):
            if y < spring_y:
                dx = (x - cx) / (0.5 * w + 1.8)
                dy = (y - spring_y) / (arch_ry + 1.8)
                r2 = dx * dx + dy * dy
                if r2 > 1.0:
                    continue
                inner_dx = (x - cx) / max(1.0, 0.5 * w - 0.6)
                inner_dy = (y - spring_y) / max(1.0, arch_ry - 0.6)
                if inner_dx * inner_dx + inner_dy * inner_dy >= 1.0:
                    if abs(x - cx) <= 1.2 and y <= y0:
                        col = ch[4] if iron_hood else stone[5]
                    elif iron_hood:
                        col = st[4] if x < cx else st[2]
                    else:
                        col = stone[4] if ((x + y) % 3 != 0 and x < cx) else pv[3]
                    cv.px(x, y, col)
            else:
                if x in (x0 - 2, x0 - 1):
                    cv.px(x, y, pv[3] if x == x0 - 1 else kr[1])
                elif x in (x1 + 1, x1 + 2):
                    cv.px(x, y, pv[2] if x == x1 + 1 else kr[1])

    # Dark iron window frame interior
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if y < spring_y:
                dx = (x - cx) / max(1.0, 0.5 * w - 0.3)
                dy = (y - spring_y) / max(1.0, arch_ry - 0.3)
                if dx * dx + dy * dy > 1.0:
                    continue
            cv.px(x, y, kr[1])

    # Daytime reflective glass panes inside frame
    gx0, gy0, gx1, gy1 = x0 + 1, y0 + 1, x1 - 1, y1 - 1
    gw = gx1 - gx0 + 1
    mullions = (gx0 + gw // 2,) if gw < 13 else (gx0 + gw // 3, gx0 + (2 * gw) // 3)
    transoms = (spring_y, gy0 + (2 * (gy1 - gy0)) // 3)
    paint_daytime_glass(cv, gx0, gy0, gx1, gy1, mullion_xs=mullions, transom_ys=transoms, arched=True)

    # Heavy basalt/steel sill
    cv.hline(x0 - 2, x1 + 2, y1 + 1, stone[5] if not iron_hood else st[4])
    cv.hline(x0 - 2, x1 + 2, y1 + 2, pv[2] if not iron_hood else st[2])
    cv.hline(x0 - 1, x1 + 1, y1 + 3, kr[1])


def paint_ridge_skylight(cv: Canvas, x0: int, y0: int, x1: int, y1: int, pane_step: int = 5) -> None:
    """Inset 3/4 wired-glass factory skylight (`glass[1..5]` + gunmetal muntins, zero warm pixels)."""
    st = cv.r["steel"]
    kr = cv.r["kuro"]
    gl = cv.r["glass"]
    ch = cv.r["cha"]

    cv.rect(x0, y0, x1, y1, kr[1])
    cv.hline(x0, x1, y0, st[4])
    cv.hline(x0, x1, y1, st[2])
    cv.px(x0 + 1, y0, ch[4])
    cv.px(x1 - 1, y0, ch[4])

    for y in range(y0 + 1, y1):
        frac = (y - (y0 + 1)) / max(1, (y1 - y0 - 2))
        for x in range(x0 + 1, x1):
            if (x - (x0 + 1)) % pane_step == pane_step - 1:
                col = st[2]
            elif y == y0 + 1:
                col = gl[5] if (x + y) % 2 == 0 else gl[4]
            elif frac < 0.55:
                col = gl[4] if (x - y) % 3 == 0 else gl[3]
            else:
                col = gl[2] if (x + y) % 2 == 0 else gl[1]
            cv.px(x, y, col)


def paint_soot_chimney(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    iron_upper: bool = False,
) -> None:
    """3/4 Top-down soot-kiln brick & riveted iron-banded industrial smokestack (`w02_sp_industrial_bgen.py` P9)."""
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    stone = cv.r["stone"]
    pv = cv.r["pavement"]
    ch = cv.r["cha"]

    x1 = x0 + w - 1
    y1 = y0 + h - 1
    mid_x = x0 + w // 2

    # 3/4 Top-down heavy cast-iron & stone steam-crown rim + deep soot flue bore
    crown_h = min(6, max(4, w // 2))
    cv.rect(x0 - 1, y0, x1 + 1, y0 + crown_h, kr[1])
    cv.rect(x0, y0, x1, y0 + crown_h - 1, stone[5] if not iron_upper else st[5])
    cv.rect(x0 + 1, y0 + 1, x1 - 1, y0 + crown_h - 2, st[3])
    cv.rect(x0 + 2, y0 + 1, x1 - 2, y0 + max(2, crown_h - 3), kr[0])
    if w >= 10:
        cv.hline(x0 + 3, x1 - 3, y0 + 2, st[0])

    # Neck collar
    ny = y0 + crown_h
    cv.hline(x0 - 1, x1 + 1, ny, st[4])
    cv.hline(x0, x1, ny + 1, ch[4])

    # Shaft with riveted iron tension bands
    for y in range(ny + 2, y1):
        is_band = ((y - (ny + 2)) % 6 == 3)
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                col = kr[1]
            elif is_band:
                if x in (x0 + 2, x1 - 2):
                    col = ch[5]
                else:
                    col = st[4] if x < mid_x else st[2]
            elif iron_upper:
                col = (st[4] if (x + y) % 3 != 0 else ib[4]) if x < mid_x else (st[2] if x < x1 - 2 else kr[2])
            else:
                if x < mid_x + 1:
                    col = kiln_brick_px(cv, x, y, tile_period=16, seed=109)
                else:
                    col = cv.r["brick"][1] if y % 3 else cv.r["soil"][1]
            cv.px(x, y, col)
        if is_band:
            cv.px(x0 - 1, y, st[3])
            cv.px(x1 + 1, y, kr[1])

    # Roof flashing collar at base
    cv.hline(x0 - 1, x1 + 1, y1 - 1, st[4])
    cv.hline(x0 - 1, x1 + 1, y1, kr[1])


def paint_daytime_wall_lantern(cv: Canvas, cx: int, cy: int) -> None:
    """Unlit daytime iron & glass wall-mounted cage lantern (ZERO yellow/orange!)."""
    st = cv.r["steel"]
    kr = cv.r["kuro"]
    gl = cv.r["glass"]
    ch = cv.r["cha"]

    cv.hline(cx - 2, cx + 2, cy - 2, kr[1])
    cv.px(cx, cy - 3, ch[4])
    cv.rect(cx - 1, cy - 1, cx + 1, cy + 3, kr[1])
    cv.rect(cx - 1, cy, cx + 1, cy + 2, gl[3])
    cv.px(cx - 1, cy, gl[5])
    cv.px(cx + 1, cy + 2, gl[1])
    cv.hline(cx - 1, cx + 1, cy + 4, st[2])


def paint_steam_wisps(cv: Canvas, puffs: list[tuple[int, int, float]]) -> None:
    """Crisp binary-alpha cool pale steam wisps (`coolwhite`/`ibushi`) drifting from boiler stacks."""
    cw = cv.r["coolwhite"]
    ib = cv.r["ibushi"]
    for cx, cy, r in puffs:
        ir = int(math.ceil(r + 1))
        for y in range(cy - ir, cy + ir + 1):
            for x in range(cx - ir, cx + ir + 1):
                d = math.hypot(x - cx, (y - cy) * 1.15)
                if d <= r:
                    if d <= 0.45 * r and y <= cy:
                        col = cw[5]
                    elif y <= cy:
                        col = cw[3]
                    else:
                        col = ib[4] if d < 0.8 * r else ib[3]
                    cv.px(x, y, col)


# ---------------------------------------------------------------------------
# Unified Riveted Gunmetal & Oxidized Verdigris Steam Pipe Engine (`10..21` centerline!)
# ---------------------------------------------------------------------------


def h_pipe_seam_palette(pal: BgenLoadedPalette) -> list[RGB]:
    """Exact 12px (`y = y0..y0+11`, default `10..21`) horizontal steam conduit profile."""
    kr = pal.ramps["kuro"]
    st = pal.ramps["steel"]
    ib = pal.ramps["ibushi"]
    tl = pal.ramps["teal"]
    md = pal.ramps["midori"]
    return [
        kr[1],   # +0 (y=10): top dark iron outline
        st[3],   # +1 (y=11): upper gunmetal rim
        tl[4],   # +2 (y=12): sunlit oxidized verdigris highlight
        md[5],   # +3 (y=13): bright verdigris-copper crown sheen
        tl[3],   # +4 (y=14): upper-mid oxidized teal plate
        st[4],   # +5 (y=15): riveted gunmetal core seam
        tl[2],   # +6 (y=16): mid-lower verdigris barrel
        md[2],   # +7 (y=17): shaded verdigris underside
        st[2],   # +8 (y=18): dark gunmetal lower curve
        ib[2],   # +9 (y=19): subtle reflected steel bounce
        kr[2],   # +10 (y=20): deep underside shadow
        kr[1],   # +11 (y=21): bottom dark iron outline
    ]


def v_pipe_seam_palette(pal: BgenLoadedPalette) -> list[RGB]:
    """Exact 12px (`x = x0..x0+11`, default `10..21`) vertical steam conduit profile."""
    kr = pal.ramps["kuro"]
    st = pal.ramps["steel"]
    ib = pal.ramps["ibushi"]
    tl = pal.ramps["teal"]
    md = pal.ramps["midori"]
    return [
        kr[1],   # +0 (x=10): left dark iron outline
        st[3],   # +1 (x=11): left gunmetal rim
        tl[4],   # +2 (x=12): sunlit west verdigris highlight
        md[5],   # +3 (x=13): bright verdigris sheen
        tl[3],   # +4 (x=14): mid-west oxidized teal
        st[4],   # +5 (x=15): riveted gunmetal longitudinal seam
        tl[2],   # +6 (x=16): mid-east verdigris barrel
        md[2],   # +7 (x=17): shaded east verdigris
        st[2],   # +8 (x=18): dark gunmetal east curve
        ib[2],   # +9 (x=19): subtle east bounce
        kr[2],   # +10 (x=20): deep east shadow
        kr[1],   # +11 (x=21): right dark iron outline
    ]


def draw_h_pipe_span(
    cv: Canvas,
    x0: int,
    x1: int,
    y0: int = 10,
    *,
    pure_ends: tuple[int, ...] = (),
) -> None:
    """Paint 12px riveted gunmetal & oxidized-verdigris horizontal pipe (`y0..y0+11`)."""
    prof = h_pipe_seam_palette(cv.pal)
    st = cv.r["steel"]
    md = cv.r["midori"]
    tl = cv.r["teal"]

    for x in range(x0, x1 + 1):
        is_pure = x in pure_ends
        for dy in range(12):
            col = prof[dy]
            if not is_pure:
                if dy == 5 and (x % 4 == 2):
                    col = st[5]  # longitudinal lap rivet stud
                elif dy in (3, 4) and ((x + dy) % 7 == 0):
                    col = tl[4] if dy == 3 else md[3]
                elif dy in (6, 7) and (x % 8 == 0):
                    col = st[2]  # subtle gunmetal plate joint
            cv.px(x, y0 + dy, col)


def draw_v_pipe_span(
    cv: Canvas,
    x0: int,
    y0: int,
    y1: int,
    *,
    pure_ends: tuple[int, ...] = (),
) -> None:
    """Paint 12px riveted gunmetal & oxidized-verdigris vertical pipe (`x0..x0+11`)."""
    prof = v_pipe_seam_palette(cv.pal)
    st = cv.r["steel"]
    md = cv.r["midori"]
    tl = cv.r["teal"]

    for y in range(y0, y1 + 1):
        is_pure = y in pure_ends
        for dx in range(12):
            col = prof[dx]
            if not is_pure:
                if dx == 5 and (y % 4 == 2):
                    col = st[5]
                elif dx in (3, 4) and ((x0 + dx + y) % 7 == 0):
                    col = tl[4] if dx == 3 else md[3]
                elif dx in (6, 7) and (y % 8 == 0):
                    col = st[2]
            cv.px(x0 + dx, y, col)


def draw_h_bronze_flange(cv: Canvas, x0: int, y0: int = 10, w: int = 3) -> None:
    """Bolted gunmetal & muted aged-bronze coupling flange (`14px` outer height `y0-1 .. y0+12`)."""
    kr = cv.r["kuro"]
    st = cv.r["steel"]
    ch = cv.r["cha"]

    for dx in range(w):
        x = x0 + dx
        for dy in range(-1, 13):
            y = y0 + dy
            if dy in (-1, 12) or (dx in (0, w - 1) and dy in (0, 11)):
                col = kr[1]
            elif dx == 0:
                col = st[4] if dy < 5 else st[2]
            elif dx == w - 1:
                col = kr[2] if dy > 6 else st[2]
            else:
                if dy in (2, 6, 9):
                    col = st[5]  # steel flange bolts
                elif dy <= 4:
                    col = ch[5]
                elif dy <= 8:
                    col = ch[4]
                else:
                    col = ch[2]
            cv.px(x, y, col)


def draw_v_bronze_flange(cv: Canvas, x0: int, y0: int, h: int = 3) -> None:
    """Bolted gunmetal & muted aged-bronze coupling flange (`14px` outer width `x0-1 .. x0+12`)."""
    kr = cv.r["kuro"]
    st = cv.r["steel"]
    ch = cv.r["cha"]

    for dy in range(h):
        y = y0 + dy
        for dx in range(-1, 13):
            x = x0 + dx
            if dx in (-1, 12) or (dy in (0, h - 1) and dx in (0, 11)):
                col = kr[1]
            elif dy == 0:
                col = st[4] if dx < 6 else st[3]
            elif dy == h - 1:
                col = kr[2] if dx > 6 else st[2]
            else:
                if dx in (2, 6, 9):
                    col = st[5]
                elif dx <= 4:
                    col = ch[5]
                elif dx <= 8:
                    col = ch[4]
                else:
                    col = ch[2]
            cv.px(x, y, col)


def paint_valve_handwheel(cv: Canvas, cx: int, cy: int, r: int = 6) -> None:
    """Cast-iron spoked industrial valve wheel with dark gunmetal rim, steel spokes & bronze hub."""
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]

    for y in range(cy - r - 1, cy + r + 2):
        for x in range(cx - r - 1, cx + r + 2):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if dist > r + 0.38:
                continue
            if dist >= r - 0.75:
                cv.px(x, y, kr[1])
            elif dist >= r - 1.85:
                if dy < -0.2 * r and dx <= 0.35 * r:
                    col = st[5]
                elif dy > 0.35 * r:
                    col = st[2]
                else:
                    col = st[4] if dx < 0 else ib[3]
                cv.px(x, y, col)
            elif dist <= 1.55:
                cv.px(x, y, ch[5] if (dx <= 0 and dy <= 0) else ch[3])
            else:
                on_spoke = (dx == 0) or (dy == 0) or (abs(abs(dx) - abs(dy)) == 0)
                if on_spoke:
                    cv.px(x, y, st[4] if dy <= 0 else st[2])


# ===========================================================================
# A. 4 INDUSTRIAL & STATION BUILDINGS
# ===========================================================================


def build_viaduct_station(pal: BgenLoadedPalette) -> Image.Image:
    """1. `sp-ogv2-bgen-viaduct-station.png` (160x96, 10x6) — 고가 승강장 빅토리아 적벽돌 기차역사."""
    cv = Canvas(10, 6, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    stone = cv.r["stone"]
    pv = cv.r["pavement"]
    cw = cv.r["coolwhite"]
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    ch = cv.r["cha"]
    mp = cv.r["maple"]

    # 1) Raised 3/4 Riveted Gunmetal & Oxidized-Verdigris Clerestory Monitor Roof (x=18..141, y=7..19)
    for y in range(7, 14):
        inset = max(0, 10 - y)
        for x in range(18 + inset, 142 - inset):
            if x in (18 + inset, 141 - inset) or y == 7:
                col = kr[1]
            elif y <= 9:
                col = tl[4] if (x % 4 != 0) else md[4]
            else:
                col = gunmetal_iron_roof_px(cv, x, y, y_top=9, y_bot=14, seed=21)
            cv.px(x, y, col)
    # Continuous daytime reflective clerestory skylight band (x=20..139, y=13..18)
    cv.rect(20, 13, 139, 18, kr[1])
    for sx in range(22, 136, 6):
        paint_daytime_glass(cv, sx, 14, sx + 3, 17)
    cv.hline(19, 140, 18, st[3])

    # 2) Main 3/4 Riveted Gunmetal & Verdigris Station Roof (x=3..156, y=18..43)
    for y in range(18, 42):
        dy = y - 18
        inset = max(0, (8 - dy) // 2)
        xl, xr = 3 + inset, 156 - inset
        hip_l = 18 + (dy * 2) // 3
        hip_r = 141 - (dy * 2) // 3
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 18:
                col = kr[1]
            elif y in (19, 20):
                col = tl[4] if (x % 3 != 0) else st[5]
            elif x < hip_l:
                col = gunmetal_iron_roof_px(cv, x, y, y_top=20, y_bot=41, tone=1, seed=23)
            elif x == hip_l:
                col = st[5] if y % 3 != 0 else tl[4]
            elif x > hip_r:
                col = gunmetal_iron_roof_px(cv, x, y, y_top=20, y_bot=41, tone=-1, seed=23)
            elif x == hip_r:
                col = st[2]
            else:
                # Subtle oxidized verdigris copper eave apron at y=38..40
                if y >= 39:
                    col = tl[3] if (x % 4 != 3) else md[2]
                else:
                    col = gunmetal_iron_roof_px(cv, x, y, y_top=20, y_bot=41, tone=0, seed=23)
            cv.px(x, y, col)

    # Twin Tall Soot-Kiln Brick & Iron-Banded Station Chimneys (x=24..34 and x=125..135, y=0..23)
    paint_soot_chimney(cv, 24, 0, 11, 23, iron_upper=False)
    paint_soot_chimney(cv, 125, 0, 11, 23, iron_upper=False)

    # Overhanging Riveted Iron & Verdigris Box Gutter + Basalt Cornice (x=3..156, y=42..47)
    cv.hline(3, 156, 42, tl[4])
    for x in range(3, 157):
        cv.px(x, 43, ch[4] if x % 8 == 4 else st[3])
    cv.hline(3, 156, 44, kr[1])
    cv.hline(5, 154, 45, stone[5])
    cv.hline(5, 154, 46, pv[3])
    cv.hline(5, 154, 47, kr[1])

    # 3) Weathered Victorian Kiln-Brick Facade (x=6..153, y=48..87) + Basalt Quoins
    for y in range(48, 88):
        for x in range(6, 154):
            cv.px(x, y, kiln_brick_px(cv, x, y, y_eave=48, tile_period=16, seed=31))
    paint_basalt_quoins(cv, 6, "l", 48, 87)
    paint_basalt_quoins(cv, 153, "r", 48, 87)

    # 4) Projecting Central Pediment Gable (x=54..105, y=13..47) with Circular Station Clock / Oculus
    for y in range(13, 46):
        dy = y - 13
        hw = min(26, int(round(dy * 0.82)))
        xl, xr = 80 - hw, 79 + hw
        for x in range(xl, xr + 1):
            edge = min(x - xl, xr - x)
            if edge == 0:
                col = kr[1]
            elif edge == 1:
                col = tl[4] if x < 80 else md[3]
            elif edge in (2, 3):
                col = st[5] if x < 80 else st[3]
            else:
                col = kiln_brick_px(cv, x, y, tile_period=16, seed=39)
            cv.px(x, y, col)
    cv.rect(53, 44, 106, 47, st[2])
    cv.hline(53, 106, 44, tl[4])
    cv.hline(53, 106, 45, stone[5])
    cv.hline(53, 106, 47, kr[1])
    # Apex finial
    cv.vline(79, 10, 13, st[5])
    cv.vline(80, 11, 13, st[3])

    # Circular Victorian Railway Clock / Oculus at (cx=79.5, cy=32.5, r=6.8) — cool ivory face, ZERO yellow!
    cv.disc(79.5, 32.5, 6.8, 6.8, kr[1])
    cv.disc(79.5, 32.5, 5.8, 5.8, ch[4])
    cv.disc(79.5, 32.5, 4.5, 4.5, cw[4])
    cv.disc(79.0, 32.0, 3.6, 3.6, cw[5])
    # Cardinal dial ticks & dark steel clock hands (10:10)
    for tx, ty in ((79, 28), (83, 32), (79, 36), (75, 32)):
        cv.px(tx, ty, st[2])
    cv.line(79, 32, 77, 30, kr[1])
    cv.line(79, 32, 82, 30, kr[1])
    cv.px(79, 32, mp[3])

    # 5) Four Arched Daytime Reflective Glass Station Windows (x=18..33, 42..57, 102..117, 126..141, y=52..74)
    for wx in (18, 42, 102, 126):
        paint_arched_factory_window(cv, wx, 53, 15, 20, iron_hood=False)

    # 6) Central Double Dark-Oak Station Doors (`x=64..95`, `y=49..87`) with Arched Daytime Glass Fanlight
    cv.rect(62, 58, 97, 87, pv[3])
    cv.disc(79.5, 59.0, 17.5, 10.0, stone[4])
    cv.disc(79.5, 59.5, 15.2, 8.2, kr[1])
    cv.rect(64, 59, 95, 87, kr[1])
    # Arched daytime reflective glass fanlight transom (y=52..60)
    paint_daytime_glass(cv, 66, 52, 93, 60, mullion_xs=(73, 79, 80, 86), arched=True)
    cv.hline(65, 94, 61, stone[4])
    cv.hline(65, 94, 62, kr[1])

    # Double Dark-Oak Station Doors (x=66..93, y=63..87)
    for y in range(63, 88):
        for x in range(66, 94):
            if x in (66, 79, 80, 93) or y in (63, 87):
                col = dw[0]
            elif x in (67, 92) or y == 64:
                col = dw[3]
            else:
                col = dw[2] if (x + y) % 4 == 0 else wd[2]
            cv.px(x, y, col)
    # Upper daytime glazed panes & lower recessed oak panels in each door leaf
    for lx0 in (69, 82):
        cv.rect(lx0 - 1, 65, lx0 + 9, 75, dw[1])
        paint_daytime_glass(cv, lx0, 66, lx0 + 8, 74, mullion_xs=(lx0 + 4,), transom_ys=(70,))
        cv.rect(lx0, 77, lx0 + 8, 85, dw[1])
        cv.rect(lx0 + 1, 78, lx0 + 7, 84, wd[3])
        cv.hline(lx0 + 1, lx0 + 7, 78, wd[4])
    # Muted bronze door handles
    cv.vline(77, 76, 79, ch[5])
    cv.vline(82, 76, 79, ch[5])

    # 7) Twin Dark-Oak & Cast-Iron Platform Waiting Benches (x=17..35 and x=124..142, y=78..87)
    for bx in (17, 124):
        cv.rect(bx, 78, bx + 18, 81, dw[1])
        cv.hline(bx + 1, bx + 17, 79, wd[3])
        cv.hline(bx + 1, bx + 17, 80, dw[3])
        cv.rect(bx - 1, 82, bx + 19, 84, wd[4])
        cv.hline(bx - 1, bx + 19, 84, dw[1])
        for leg_x in (bx + 1, bx + 9, bx + 17):
            cv.vline(leg_x, 78, 87, kr[1])
            cv.px(leg_x, 82, st[4])

    # 8) Cast-Iron Platform Verandah Columns & Gusset Brackets (x=13, 39, 61, 98, 120, 146)
    for col_x in (13, 39, 61, 98, 120, 146):
        cv.rect(col_x - 3, 48, col_x + 3, 49, st[3])
        cv.px(col_x - 2, 50, st[4])
        cv.px(col_x + 2, 50, st[2])
        for y in range(48, 85):
            cv.px(col_x - 1, y, st[4] if y % 8 != 0 else ch[4])
            cv.px(col_x, y, ib[3])
            cv.px(col_x + 1, y, kr[1])
        cv.rect(col_x - 2, 85, col_x + 2, 87, pv[3])
        cv.hline(col_x - 2, col_x + 2, 87, kr[1])

    # 9) Raised Dressed-Basalt & Granite Station Platform Plinth (x=2..157, y=88..95 — cool stone safety curb!)
    cv.hline(2, 157, 88, stone[5])
    for x in range(2, 158):
        cv.px(x, 89, cw[4] if (x % 8 not in (0, 1)) else pv[3])  # crisp cool-stone safety edge (0% yellow!)
        cv.px(x, 90, stone[4])
        for y in range(91, 95):
            joint = (x % 12 == 0) or (y == 93 and x % 6 == 3)
            cv.px(x, y, pv[1] if joint else (pv[3] if y <= 92 else pv[2]))
        cv.px(x, 95, kr[1])
    cv.vline(2, 88, 95, kr[1])
    cv.vline(157, 88, 95, kr[1])

    return cv.to_image()


# ---------------------------------------------------------------------------
# Shared 96px North Factory Perimeter Band Helper (`y=4..95`, 100% tileable!)
# ---------------------------------------------------------------------------


def _paint_north_perim_base(
    cv: Canvas,
    *,
    left_closed: bool = False,
    right_closed: bool = False,
) -> None:
    """Paint seamless 96px North Perimeter Wall datum (`y=4..46` gunmetal roof, `y=47..50` cornice,
    `y=51..87` kiln-brick with 2px boundary half-pilasters, `y=88..95` basalt-iron plinth).
    """
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    stone = cv.r["stone"]
    pv = cv.r["pavement"]
    ch = cv.r["cha"]
    w = cv.w

    # 1) Ridge crest & verdigris cap (y=4..10)
    for x in range(w):
        tx = x % 16
        cv.px(x, 4, kr[1])
        cv.px(x, 5, tl[4] if tx % 4 != 0 else st[5])
        cv.px(x, 6, md[4] if tx % 2 == 0 else tl[3])
        cv.px(x, 7, st[4] if tx % 8 != 0 else ch[4])
        cv.px(x, 8, ib[3] if tx % 8 != 0 else kr[2])
        cv.px(x, 9, st[3])
        cv.px(x, 10, st[5] if tx % 4 != 2 else ch[4])

    # 2) Pitched riveted gunmetal mansard/barrel slope (y=11..43)
    for y in range(11, 44):
        for x in range(w):
            cv.px(x, y, gunmetal_iron_roof_px(cv, x, y, y_top=11, y_bot=43, tile_period=32, seed=17))

    # 3) Overhanging riveted iron & verdigris gutter eave (y=44..46)
    for x in range(w):
        tx = x % 16
        cv.px(x, 44, tl[3] if tx % 4 != 0 else st[4])
        cv.px(x, 45, ch[4] if tx % 8 == 3 else kr[2])
        cv.px(x, 46, kr[1])

    # 4) Dressed basalt & riveted iron cornice (y=47..50)
    for x in range(w):
        tx = x % 16
        cv.px(x, 47, stone[5] if tx != 0 else stone[3])
        cv.px(x, 48, st[5] if tx % 8 == 4 else pv[3])
        cv.px(x, 49, pv[1])
        cv.px(x, 50, kr[1])

    # 5) Weathered Victorian kiln-brick wall (y=51..87)
    for y in range(51, 88):
        for x in range(w):
            cv.px(x, y, kiln_brick_px(cv, x, y, y_eave=51, tile_period=16, seed=61))

    # Left & right 2px half-pilasters (`[W-2, W-1 | 0, 1]` forms an exact 4px basalt-iron pilaster!)
    for y in range(51, 88):
        blk = (y - 51) // 6
        joint = (y - 51) % 6 == 5
        # Left half (x=0..1 = right half of joint pilaster)
        cv.px(0, y, pv[1] if joint else (pv[3] if blk % 2 == 0 else st[3]))
        cv.px(1, y, kr[1])
        # Right half (x=w-2..w-1 = left half of joint pilaster)
        cv.px(w - 2, y, st[4] if not joint else pv[1])
        cv.px(w - 1, y, pv[1] if joint else (pv[4] if blk % 2 == 0 else st[3]))

    if left_closed:
        paint_basalt_quoins(cv, 0, "l", 51, 87)
        cv.vline(0, 4, 50, kr[1])
    if right_closed:
        paint_basalt_quoins(cv, w - 1, "r", 51, 87)
        cv.vline(w - 1, 4, 50, kr[1])

    # 6) Heavy basalt-and-iron plinth (y=88..95, seamless open ends unless closed)
    paint_foundry_plinth(cv, 0, w - 1, 88, 95, closed_edges=False)
    if left_closed:
        cv.vline(0, 88, 95, kr[1])
    if right_closed:
        cv.vline(w - 1, 88, 95, kr[1])


def _paint_perim_full_pilaster(cv: Canvas, x0: int, y0: int = 51, y1: int = 87) -> None:
    """4px dressed basalt & riveted iron vertical bay-divider pilaster matching `[w-2, w-1 | 0, 1]`."""
    pv = cv.r["pavement"]
    st = cv.r["steel"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]
    for y in range(y0, y1 + 1):
        blk = (y - y0) // 6
        joint = (y - y0) % 6 == 5
        cv.px(x0, y, st[4] if not joint else pv[1])
        cv.px(x0 + 1, y, pv[1] if joint else (pv[4] if blk % 2 == 0 else st[3]))
        cv.px(x0 + 2, y, pv[1] if joint else (pv[3] if blk % 2 == 0 else st[3]))
        cv.px(x0 + 3, y, kr[1])
        if (y - y0) % 12 == 3:
            cv.px(x0 + 1, y, ch[4])


def build_ind_gatehouse(pal: BgenLoadedPalette) -> Image.Image:
    """2. `sp-ogv2-bgen-ind-gatehouse.png` (160x96, 10x6) — 공장 단지 북서측 적벽돌·건메탈 박공 정문동."""
    cv = Canvas(10, 6, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    stone = cv.r["stone"]
    pv = cv.r["pavement"]
    ch = cv.r["cha"]
    gl = cv.r["glass"]

    # Base 96px datum: dressed basalt quoins on outer West edge (x=0), seamless half-pilaster on East (x=158..159)
    # so it stands crisp standalone AND joins `perim-factory-arch` at `(11, 0)` pixel-for-pixel!
    _paint_north_perim_base(cv, left_closed=True, right_closed=False)

    # Inset daytime wired-glass ridge skylights on West & East wings
    paint_ridge_skylight(cv, 10, 17, 42, 27, pane_step=5)
    paint_ridge_skylight(cv, 117, 17, 149, 27, pane_step=5)

    # Twin Soot-Kiln Brick & Iron-Banded Smokestacks (x=21..31 and x=128..138, y=0..20)
    paint_soot_chimney(cv, 21, 0, 11, 20, iron_upper=False)
    paint_soot_chimney(cv, 128, 0, 11, 20, iron_upper=False)

    # Flanking Wing Arched Daytime Factory Windows + Forged Iron Star Tie-Plates
    paint_arched_factory_window(cv, 16, 56, 18, 23, iron_hood=True)
    paint_arched_factory_window(cv, 126, 56, 18, 23, iron_hood=True)
    for tx in (40, 118):
        cv.rect(tx - 1, 65, tx + 2, 69, st[2])
        cv.px(tx, 66, ch[4])
        cv.px(tx + 1, 67, st[5])

    # Central Projecting Steel-Truss & Verdigris Gable Pavilion (`x=48..111, y=9..95`)
    # Inspired directly by `spi2_gable_front_3w` in `w02_sp_industrial_bgen.py`!
    for y in range(9, 47):
        dy = y - 9
        hw = min(33, 2 + int(round(dy * 0.86)))
        xl, xr = 80 - hw, 79 + hw
        for x in range(xl, xr + 1):
            edge = min(x - xl, xr - x)
            if edge == 0:
                col = kr[1]
            elif edge == 1:
                col = tl[4] if x < 80 else md[3]
            elif edge in (2, 3):
                col = st[5] if (x < 80 and (x + y) % 3 != 0) else st[2]
            elif edge == 4:
                col = ch[4] if (y % 4 == 0) else kr[2]
            else:
                # Dark riveted gunmetal structural gable tympanum field
                col = st[3] if (x + y) % 5 == 0 else kr[2]
            cv.px(x, y, col)

    # Arched Daytime Reflective Clerestory Window with Exposed Diagonal Steel X-Bracing (`x=61..98, y=22..43`)
    for y in range(22, 44):
        for x in range(61, 99):
            dx = (x - 79.5) / 18.0
            dy = (y - 42.0) / 19.5
            if y >= 37 or (dx * dx + dy * dy <= 1.0):
                is_border = (abs(dx * dx + dy * dy - 1.0) < 0.14 and y < 38) or x in (61, 98)
                is_mullion = x in (70, 79, 80, 89) or y == 36
                is_xbrace = abs(abs(x - 79.5) - (43 - y) * 0.92) < 0.90
                if is_border:
                    col = ch[4] if y < 29 else st[3]
                elif is_xbrace:
                    col = st[5] if x < 80 else st[3]
                elif is_mullion:
                    col = kr[1]
                else:
                    if y <= 27 and (x + y) % 4 == 0:
                        col = gl[5]
                    elif y <= 31:
                        col = gl[4] if (x - y) % 3 == 0 else gl[3]
                    elif y <= 37:
                        col = gl[3] if (x + y) % 3 == 0 else gl[2]
                    else:
                        col = gl[2] if (x + y) % 4 == 0 else gl[1]
                cv.px(x, y, col)

    # Heavy Riveted Steel Box-Girder Tie Beam across Gable Base (`x=48..111, y=44..49`) + Apex Hoist Beam
    cv.rect(48, 44, 111, 49, st[2])
    cv.hline(48, 111, 44, st[5])
    cv.hline(48, 111, 45, tl[3])
    cv.hline(48, 111, 49, kr[1])
    cv.vline(48, 44, 49, kr[1])
    cv.vline(111, 44, 49, kr[1])
    for rx in range(52, 109, 6):
        cv.px(rx, 47, ch[5] if rx % 12 == 4 else st[5])
    cv.rect(78, 6, 81, 13, st[2])
    cv.vline(79, 6, 13, st[5])
    cv.px(79, 14, ch[5])

    # Projecting Kiln-Brick Gatehouse Pavilion (`x=49..110, y=50..95`) + Basalt Quoins
    for y in range(50, 88):
        for x in range(49, 111):
            cv.px(x, y, kiln_brick_px(cv, x, y, y_eave=50, tile_period=16, seed=73))
    paint_basalt_quoins(cv, 49, "l", 50, 87)
    paint_basalt_quoins(cv, 110, "r", 50, 87)
    paint_foundry_plinth(cv, 49, 63, 88, 95, closed_edges=True)
    paint_foundry_plinth(cv, 96, 110, 88, 95, closed_edges=True)

    # Heavy Riveted Gunmetal Double Portal at `x=64..95` (`y=53..95`)
    cv.rect(62, 61, 97, 90, kr[1])
    cv.disc(79.5, 62.0, 17.8, 9.8, st[3])
    cv.disc(79.5, 62.5, 15.5, 7.8, kr[1])
    for rx in range(64, 96, 4):
        ry = max(53, int(62.0 - 8.5 * math.sqrt(max(0.0, 1.0 - ((rx - 79.5) / 16.8) ** 2))))
        cv.px(rx, ry, ch[5])
    # Arched daytime reflective wire-glass fanlight (`x=66..93, y=55..63`)
    paint_daytime_glass(cv, 66, 55, 93, 63, mullion_xs=(73, 79, 80, 86), arched=True)
    cv.rect(64, 63, 95, 65, st[3])
    cv.hline(64, 95, 63, ch[4])
    cv.hline(64, 95, 65, kr[1])

    # Riveted Corrugated Gunmetal Double Gate Leaves (`x=65..94, y=66..90`)
    for lx0, lx1 in ((65, 79), (80, 94)):
        for y in range(66, 91):
            for x in range(lx0, lx1 + 1):
                if x in (lx0, lx1) or y in (66, 90):
                    col = kr[1]
                elif y in (67, 78):
                    col = st[4]
                elif x in (lx0 + 1, lx1 - 1):
                    col = st[4] if x == lx0 + 1 else st[2]
                else:
                    col = st[3] if (x % 2 == 0) else ib[2]
                cv.px(x, y, col)
        # Daytime armored wire-glass inspection slit in each gate leaf
        cv.rect(lx0 + 3, 69, lx0 + 11, 75, kr[1])
        paint_daytime_glass(cv, lx0 + 4, 70, lx0 + 10, 74, mullion_xs=(lx0 + 7,))
        # Diagonal iron cross-strap on lower leaf
        cv.line(lx0 + 2, 80, lx1 - 2, 88, st[4])
        cv.line(lx1 - 2, 80, lx0 + 2, 88, st[2])
    cv.px(77, 79, ch[5])
    cv.px(82, 79, ch[5])

    # Flanking unlit daytime cage lanterns + heavy stone/steel threshold (`x=64..95, y=91..95`)
    paint_daytime_wall_lantern(cv, 57, 65)
    paint_daytime_wall_lantern(cv, 102, 65)
    cv.rect(64, 91, 95, 92, st[4])
    cv.rect(64, 93, 95, 94, pv[2])
    cv.hline(64, 95, 95, kr[1])

    return cv.to_image()


def build_grand_boiler(pal: BgenLoadedPalette) -> Image.Image:
    """3. `sp-ogv2-bgen-grand-boiler.png` (160x128, 10x8) — 중앙 대형 리벳 강철·산화동 증기 보일러 & 쌍굴뚝.

    Right-side main steam outlet centered at `y = 64 + [10..21] = 74..85` (inside `y=64..95`, `boilerY+4` row!)
    so `x=159, y=74..85` couples pixel-for-pixel with `sp-ogv2-bgen-pipe-h-2w` (`y=10..21`)!
    """
    cv = Canvas(10, 8, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    stone = cv.r["stone"]
    pv = cv.r["pavement"]
    cw = cv.r["coolwhite"]
    ch = cv.r["cha"]
    rd = cv.r["red"]
    mp = cv.r["maple"]

    # 1) Subtle Cool Pale Steam Plumes Drifting Up-Right (y=0..15)
    paint_steam_wisps(cv, [(53, 12, 3.2), (59, 9, 4.0), (67, 6, 4.4), (75, 4, 3.3)])
    paint_steam_wisps(cv, [(102, 7, 3.8), (110, 5, 4.6), (119, 3, 4.0), (127, 2, 2.8)])

    # 2) Twin Heavy Riveted Gunmetal & Soot-Kiln Brick Exhaust Stacks (`x=42..57, y=13..46` & `x=92..109, y=4..46`)
    paint_soot_chimney(cv, 43, 13, 14, 26, iron_upper=True)
    for y in range(37, 48):
        pad = (y - 37) // 3
        for x in range(42 - pad, 58 + pad):
            if x in (42 - pad, 57 + pad):
                col = kr[1]
            elif y in (37, 38):
                col = ch[4] if x < 50 else ch[2]
            else:
                col = st[4] if x < 47 else (st[3] if x < 53 else st[1])
            cv.px(x, y, col)

    paint_soot_chimney(cv, 93, 4, 16, 34, iron_upper=True)
    for y in range(36, 48):
        pad = (y - 36) // 3
        for x in range(92 - pad, 110 + pad):
            if x in (92 - pad, 109 + pad):
                col = kr[1]
            elif y in (36, 37):
                col = ch[4] if x < 101 else ch[2]
            else:
                col = st[4] if x < 98 else (st[3] if x < 104 else st[1])
            cv.px(x, y, col)

    # 3) Central Oxidized Verdigris-Copper Steam Dome (`x=70..87, y=24..46`) & Overhead Pressure Jumper Pipes
    for y in range(24, 47):
        dy = y - 24
        hw = 8 if dy >= 6 else int(round(math.sqrt(max(2.0, 64.0 - (6 - dy) ** 2 * 1.6))))
        xl, xr = 79 - hw, 78 + hw
        for x in range(xl, xr + 1):
            rel = (x - xl) / max(1, xr - xl)
            if x in (xl, xr) or y == 24:
                col = kr[1]
            elif dy in (6, 15):
                col = ch[5] if rel < 0.45 else ch[3]
            elif rel < 0.28:
                col = md[5] if dy < 10 else tl[4]
            elif rel < 0.62:
                col = tl[3] if (x + y) % 3 != 0 else md[3]
            else:
                col = tl[1] if dy >= 10 else md[2]
            cv.px(x, y, col)
    # Top safety relief spindle on dome
    cv.rect(77, 20, 80, 24, st[3])
    cv.vline(78, 19, 23, ch[5])

    # Overhead auxiliary gunmetal/verdigris pressure pipes feeding furnace & stacks
    for px0, py0, px1, py1 in (
        (62, 22, 73, 25),
        (62, 22, 65, 46),
        (14, 34, 37, 37),
        (14, 34, 17, 92),
        (110, 32, 143, 35),
        (140, 32, 143, 75),
    ):
        cv.rect(px0, py0, px1, py1, kr[1])
        if (px1 - px0) >= (py1 - py0):
            cv.hline(px0 + 1, px1 - 1, py0 + 1, tl[4])
            cv.hline(px0 + 1, px1 - 1, py0 + 2, st[2])
        else:
            cv.vline(px0 + 1, py0 + 1, py1 - 1, tl[4])
            cv.vline(px0 + 2, py0 + 1, py1 - 1, st[2])

    # 4) Heavy Kiln-Brick & Riveted Cast-Iron Furnace Base (`x=0..159, y=68..127` with flush pit-stair wing buttresses!)
    #    Left pit-stair retaining wing (`x=0..16, y=68..127`) & Right wing (`x=143..157` on `y=68..95`, `x=143..159` on `y=96..127`)
    #    Keep `x=158..159, y=64..95` clear for exact `pipe-h-2w` seam verification!
    for y in range(68, 118):
        # Left retaining cheek buttress docking flush with `pit-stairs-l` (`x=0..16`)
        for x in range(0, 17):
            if y == 68 or x == 0:
                col = kr[1]
            elif y in (69, 70):
                col = stone[5] if y == 69 else pv[3]
            elif y == 90:
                col = st[4]
            else:
                col = basalt_stone_px(cv, x, y, tone=0, seed=79)
            cv.px(x, y, col)
        # Right retaining cheek buttress docking flush with `pit-stairs-r` (`x=143..157` above y=96, `143..159` at y>=96)
        rx_max = 157 if y < 96 else 159
        for x in range(143, rx_max + 1):
            if y == 68 or x == rx_max:
                col = kr[1]
            elif y in (69, 70):
                col = stone[4] if y == 69 else pv[2]
            elif y == 90:
                col = st[3]
            else:
                col = basalt_stone_px(cv, x, y, tone=-1, seed=79)
            cv.px(x, y, col)

    cv.rect(16, 90, 143, 118, kr[1])
    for y in range(91, 118):
        for x in range(17, 143):
            if y in (91, 92):
                col = st[4] if y == 91 else st[2]
            elif x in (28, 60, 99, 131):
                col = kr[1]
            elif x in (29, 30, 61, 62, 100, 101, 132, 133):
                col = st[4] if (x % 2 == 1) else st[2]
            else:
                col = kiln_brick_px(cv, x, y, y_eave=92, tile_period=16, seed=83)
            cv.px(x, y, col)
    paint_basalt_quoins(cv, 16, "l", 91, 117)
    paint_basalt_quoins(cv, 143, "r", 91, 117)

    # 3 Arched Daytime Reflective Clerestory / Inspection Windows in Furnace Base (`y=95..113`) — ZERO yellow!
    for wx in (34, 71, 108):
        paint_arched_factory_window(cv, wx, 95, 18, 17, iron_hood=True)

    # Stepped Basalt-and-Iron Plinth spanning full `x=0..159` (`y=118..127`) so Pit Stairs dock with ZERO gap!
    paint_foundry_plinth(cv, 0, 159, 118, 127, closed_edges=True)
    for rx0, rx1 in ((22, 62), (97, 137)):
        cv.hline(rx0, rx1, 114, st[5])
        cv.hline(rx0, rx1, 115, kr[1])
        cv.hline(rx0, rx1, 124, kr[1])
        for x in range(rx0, rx1 + 1, 4):
            cv.vline(x, 115, 125, kr[1])
            cv.vline(x + 1, 115, 124, st[3])

    # Central walkable grate/stone threshold at `dx=4..5` (`x=64..95, y=115..127`)
    cv.rect(64, 115, 95, 127, kr[1])
    for y in range(116, 127):
        for x in range(66, 94):
            if (x - 66) % 6 == 0 or y in (119, 123):
                col = pv[1]
            else:
                col = stone[4] if y < 120 else pv[3]
            cv.px(x, y, col)
    for bx0 in (63, 94):
        cv.rect(bx0, 112, bx0 + 2, 126, kr[1])
        cv.vline(bx0 + 1, 113, 125, st[4])
        cv.px(bx0 + 1, 112, ch[5])

    # Twin unlit daytime pillar cage lamps on front boiler corners (`x=19, x=140`)
    for lx in (19, 140):
        cv.vline(lx, 102, 118, kr[1])
        cv.vline(lx + 1, 102, 118, st[3])
        paint_daytime_wall_lantern(cv, lx, 99)

    # Heavy cast-iron boiler drum cradles (`x=30..38, 75..83, 120..128, y=88..94`)
    for sx0 in (30, 75, 120):
        cv.rect(sx0, 88, sx0 + 8, 93, kr[1])
        cv.rect(sx0 + 1, 89, sx0 + 7, 92, st[2])
        cv.hline(sx0 + 1, sx0 + 7, 89, st[4])

    # 5) Monumental Horizontal Cylindrical Riveted Gunmetal & Oxidized-Verdigris Boiler Drum (`x=18..140, y=45..90`)
    drum_y0, drum_y1 = 45, 90
    drum_h = drum_y1 - drum_y0 + 1  # 46px
    for dy in range(drum_h):
        y = drum_y0 + dy
        ny = (dy - (drum_h - 1) / 2.0) / ((drum_h - 1) / 2.0)
        end_curve = int(round((1.0 - math.sqrt(max(0.0, 1.0 - ny * ny))) * 11))
        xl = 18 + end_curve
        xr = 140 - end_curve

        for x in range(xl, xr + 1):
            if x in (xl, xr) or dy in (0, drum_h - 1):
                cv.px(x, y, kr[1])
                continue

            # Oxidized verdigris-copper thermal jackets on left/right drum quarters (`35..53` and `105..123`)
            is_verdigris = (35 <= x <= 53) or (105 <= x <= 123)
            end_shade = 1 if (x < xl + 7 or x > xr - 7) else 0
            h = _h2(x // 3, dy // 3, 97)

            if is_verdigris:
                if dy <= 4:
                    col = md[4] if dy == 1 else md[5]
                elif dy <= 11:
                    col = tl[4] if (h % 3 != 0 and not end_shade) else md[4]
                elif dy <= 21:
                    col = tl[3] if (h % 2 == 0) else md[3]
                elif dy <= 31:
                    col = md[2] if (h % 3 != 0) else tl[2]
                elif dy <= 39:
                    col = tl[1] if not end_shade else md[1]
                else:
                    col = md[2] if dy in (40, 41) else kr[2]
            else:
                if dy <= 4:
                    col = st[5] if (x % 5 != 0 and not end_shade) else ib[5]
                    if dy == 2 and x % 6 == 0:
                        col = st[6]
                elif dy <= 12:
                    col = st[4] if (h % 2 == 0 and not end_shade) else ib[4]
                elif dy <= 23:
                    col = st[3] if (h % 3 != 0) else ib[3]
                elif dy <= 33:
                    col = st[2] if (h % 2 == 0) else ib[2]
                elif dy <= 40:
                    col = st[2] if dy in (38, 39) else kr[2]
                else:
                    col = st[1]
            cv.px(x, y, col)

    # Horizontal riveted boiler lap seams (`y=61..62` and `y=77..78`)
    for sy in (61, 77):
        for x in range(22, 137):
            if cv.is_opaque(x, sy) and cv.is_opaque(x, sy + 2):
                cv.px(x, sy, kr[2])
                cv.px(x, sy + 1, st[4] if sy == 61 else st[3])
                if x % 5 == 2:
                    cv.px(x, sy - 1, st[5])

    # Restrained Aged-Bronze Riveted Tension Hoop Bands (`x=34, 54, 69, 89, 104, 124`, 2px wide -> cha ~ 3.8%!)
    for bx in (34, 54, 69, 89, 104, 124):
        for dy in range(1, drum_h - 1):
            y = drum_y0 + dy
            if not (cv.is_opaque(bx, y) and cv.is_opaque(bx + 2, y)):
                continue
            if dy <= 7:
                c_hi, c_lo = ch[6], ch[4]
            elif dy <= 20:
                c_hi, c_lo = ch[5], ch[3]
            elif dy <= 34:
                c_hi, c_lo = ch[4], ch[2]
            else:
                c_hi, c_lo = ch[2], ch[1]
            cv.px(bx, y, c_hi)
            cv.px(bx + 1, y, c_lo)
            if dy % 5 == 2:
                cv.px(bx, y, st[5])

    # 6) Giant Central Master Pressure Manometer Dial (`cx=79.5, cy=67.0, r=8.2`)
    cv.disc(79.5, 67.0, 8.4, 8.4, kr[1])
    cv.disc(79.5, 67.0, 7.2, 7.2, ch[4])
    cv.disc(79.0, 66.5, 6.2, 6.2, ch[5])
    cv.disc(79.5, 67.0, 5.3, 5.3, cw[4])
    cv.disc(79.0, 66.5, 4.3, 4.3, cw[5])
    for tx, ty in ((79, 62), (84, 67), (79, 72), (75, 67)):
        cv.px(tx, ty, st[2])
    # Red high-pressure danger arc + steel needle
    for rx, ry in ((82, 63), (83, 64), (83, 65)):
        cv.px(rx, ry, rd[3])
    cv.line(79, 67, 82, 64, kr[1])
    cv.px(79, 67, mp[3])

    # 7) RIGHT-SIDE MAIN STEAM OUTLET FLANGE AT `y = 64 + [10..21] = 74..85` (`boilerY + 4` row!)
    #    Guarantees `x=159, y=74..85` matches `pipe-h-2w` (`x=0, y=10..21`) PIXEL-FOR-PIXEL!
    draw_h_pipe_span(cv, 133, 159, y0=74, pure_ends=(158, 159))
    draw_h_bronze_flange(cv, 135, y0=74, w=4)
    draw_h_bronze_flange(cv, 150, y0=74, w=3)

    # Lower condensate return elbow staying strictly inside `x=130..146` (away from `x=159` seam!)
    cv.rect(130, 87, 145, 92, kr[1])
    cv.hline(131, 144, 88, tl[3])
    cv.hline(131, 144, 89, st[3])
    cv.hline(131, 144, 90, st[2])
    cv.rect(141, 88, 145, 96, kr[1])
    cv.vline(142, 89, 95, tl[3])
    cv.vline(143, 89, 95, st[2])

    return cv.to_image()


def build_sub_boiler_shed(pal: BgenLoadedPalette) -> Image.Image:
    """4. `sp-ogv2-bgen-sub-boiler-shed.png` (112x80, 7x5) — 배관 연결형 리벳 강철 부속 보일러 공방동.

    Left-side pipe intake flange centered at `y = 32 + [10..21] = 42..53` (inside `y=32..63`!)
    so `x=0, y=42..53` couples pixel-for-pixel with `pipe-cross-valve`, `pipe-tee-valve`, and `pipe-elbow-ne`!
    """
    cv = Canvas(7, 5, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    stone = cv.r["stone"]
    pv = cv.r["pavement"]
    ch = cv.r["cha"]
    gl = cv.r["glass"]

    # 1) Riveted Dark Gunmetal Sloped Shed Roof (`x=4..107, y=5..33`) + Verdigris Ridge & Gutter
    for y in range(5, 32):
        dy = y - 5
        inset = max(0, (5 - dy) // 2)
        xl, xr = 4 + inset, 107 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 5:
                col = kr[1]
            elif y in (6, 7):
                col = tl[4] if (x % 4 != 0) else md[4]
            elif y == 8:
                col = st[5] if (x % 6 != 0) else ch[4]
            else:
                col = gunmetal_iron_roof_px(cv, x, y, y_top=9, y_bot=31, tile_period=32, seed=41)
            cv.px(x, y, col)
    cv.hline(4, 107, 31, tl[3])
    for x in range(4, 108):
        cv.px(x, 32, ch[4] if x % 8 == 3 else st[3])
    cv.hline(4, 107, 33, kr[1])

    # Inset Daytime Wired-Glass Ridge Skylight (`x=13..57, y=12..21`) + Soot-Brick & Iron Stack (`x=74..84, y=0..21`)
    paint_ridge_skylight(cv, 13, 12, 57, 21, pane_step=6)
    paint_soot_chimney(cv, 74, 0, 11, 21, iron_upper=True)

    # 2) Basalt-Iron Cornice (`y=34..37`), Kiln-Brick Facade (`x=5..106, y=38..72`), Quoins & Plinth (`y=73..79`)
    cv.hline(5, 106, 34, stone[5])
    cv.hline(5, 106, 35, pv[3])
    cv.hline(5, 106, 36, st[2])
    cv.hline(5, 106, 37, kr[1])
    for y in range(38, 73):
        for x in range(5, 107):
            cv.px(x, y, kiln_brick_px(cv, x, y, y_eave=38, tile_period=16, seed=47))
    paint_basalt_quoins(cv, 5, "l", 38, 72)
    paint_basalt_quoins(cv, 106, "r", 38, 72)
    paint_foundry_plinth(cv, 5, 106, 73, 79, closed_edges=True)

    # 3) LEFT-SIDE PIPE INTAKE FLANGE AT `y = 32 + [10..21] = 42..53` (`x=0..9`)
    #    Riveted gunmetal wall housing (`x=5..9, y=39..56`) + bronze flange (`x=2..4`) + pure seam at `x=0..1`!
    cv.rect(5, 39, 9, 56, kr[1])
    cv.rect(6, 40, 8, 55, st[3])
    cv.px(7, 40, st[5])
    cv.px(7, 55, st[5])
    draw_h_pipe_span(cv, 0, 6, y0=42, pure_ends=(0, 1))
    draw_h_bronze_flange(cv, 2, y0=42, w=3)

    # 4) Left Facade: Wide Multi-Pane Daytime Reflective Factory Window (`x=15..51, y=42..66`) — ZERO yellow!
    wx0, wy0, wx1, wy1 = 15, 42, 51, 66
    cv.rect(wx0 - 1, wy0 - 3, wx1 + 1, wy0 - 1, stone[4])
    cv.hline(wx0 - 1, wx1 + 1, wy0 - 3, stone[5])
    cv.hline(wx0 - 1, wx1 + 1, wy0 - 1, kr[1])
    cv.rect(wx0, wy0, wx1, wy1, kr[1])
    paint_daytime_glass(
        cv,
        wx0 + 1,
        wy0 + 1,
        wx1 - 1,
        wy1 - 1,
        mullion_xs=(wx0 + 9, wx0 + 18, wx0 + 27),
        transom_ys=(wy0 + 8, wy0 + 16),
        arched=False,
    )
    # Subtle dark gunmetal interior flywheel & pressure-drum silhouette behind lower daytime glass panes
    for py in range(wy0 + 17, wy1):
        for px in range(wx0 + 2, wx1 - 1):
            if px in (wx0 + 9, wx0 + 18, wx0 + 27):
                continue
            in_wheel = math.hypot(px - (wx0 + 13), py - (wy0 + 21)) <= 3.6
            in_drum = (wx0 + 21 <= px <= wx0 + 31) and (py >= wy0 + 19)
            if in_wheel or in_drum:
                cv.px(px, py, st[2] if py == wy0 + 19 else kr[1])
    cv.hline(wx0 - 1, wx1 + 1, wy1 + 1, st[4])
    cv.hline(wx0 - 1, wx1 + 1, wy1 + 2, pv[2])
    cv.hline(wx0 - 1, wx1 + 1, wy1 + 3, kr[1])

    # 5) Right Facade (`dx=4..5`, `x=64..95, y=41..79`): Heavy Riveted Steel Double Doors + Daytime Portholes
    dx0, dx1, dy0, dy1 = 66, 93, 43, 76
    dcx = 79.5
    arch_cy = 51.0
    # Stone & riveted iron arch surround
    for y in range(40, 77):
        for x in range(63, 97):
            if y < arch_cy:
                d = math.hypot((x - dcx) / 16.5, (y - arch_cy) / 10.5)
                if 0.84 <= d <= 1.04:
                    cv.px(x, y, stone[4] if (x + y) % 3 != 0 else pv[2])
            elif x in (63, 64, 95, 96):
                cv.px(x, y, pv[3] if x < dcx else pv[2])

    for y in range(dy0, dy1 + 1):
        for x in range(dx0, dx1 + 1):
            if y < arch_cy:
                d = math.hypot((x - dcx) / 14.0, (y - arch_cy) / 8.5)
                if d > 1.0:
                    continue
                is_rim = d >= 0.88
            else:
                is_rim = x in (dx0, dx1) or y == dy1
            if is_rim or x in (79, 80):
                col = kr[1]
            else:
                in_rec = ((69 <= x <= 76) or (83 <= x <= 90)) and (60 <= y <= 73)
                if in_rec:
                    col = st[2] if y > 61 else kr[2]
                else:
                    col = st[3] if (y < 57 or (x + y) % 5 == 0) else ib[2]
                if y in (58, 74) and (x - dx0) % 4 == 2:
                    col = st[5]
            cv.px(x, y, col)

    # Twin Daytime Reflective Glass Porthole Viewports (`cx=73, 86, cy=52`)
    for pcx in (73, 86):
        cv.disc(pcx, 52.0, 3.4, 3.4, kr[1])
        cv.disc(pcx, 52.0, 2.6, 2.6, ch[4])
        for py in range(50, 55):
            for px in range(pcx - 2, pcx + 3):
                if math.hypot(px - pcx, py - 52.0) <= 1.8:
                    cv.px(px, py, gl[5] if (px <= pcx and py <= 52) else (gl[3] if py <= 52 else gl[1]))

    cv.vline(77, 63, 66, ch[5])
    cv.vline(82, 63, 66, ch[5])
    paint_daytime_wall_lantern(cv, 58, 50)
    paint_daytime_wall_lantern(cv, 100, 50)
    cv.rect(64, 76, 95, 77, st[4])
    cv.rect(64, 78, 95, 78, pv[2])
    cv.hline(64, 95, 79, kr[1])

    return cv.to_image()


# ===========================================================================
# B. 5 FACTORY PERIMETER WALL MODULES (96px North Datum + 5w East L-Wing!)
# ===========================================================================


def build_perim_factory_seg(pal: BgenLoadedPalette) -> Image.Image:
    """5. `sp-ogv2-bgen-perim-factory-seg.png` (96x96, 6x6) — 공장 북측 외벽 6칸 모듈."""
    cv = Canvas(6, 6, pal)
    _paint_north_perim_base(cv, left_closed=False, right_closed=False)

    # Two daytime wired-glass ridge skylights + central soot-kiln factory chimney
    paint_ridge_skylight(cv, 10, 17, 36, 27, pane_step=5)
    paint_ridge_skylight(cv, 59, 17, 85, 27, pane_step=5)
    paint_soot_chimney(cv, 43, 0, 10, 21, iron_upper=False)

    # Internal 4px basalt-and-iron bay pilasters at x=30..33 and x=62..65
    _paint_perim_full_pilaster(cv, 30, 51, 87)
    _paint_perim_full_pilaster(cv, 62, 51, 87)

    # 3 evenly spaced arched daytime reflective glass factory windows (`x=8..23, 40..55, 72..87`)
    for wx in (8, 40, 72):
        paint_arched_factory_window(cv, wx, 57, 16, 22, iron_hood=False)

    return cv.to_image()


def build_perim_factory_arch(pal: BgenLoadedPalette) -> Image.Image:
    """6. `sp-ogv2-bgen-perim-factory-arch.png` (64x96, 4x6) — 공장 북측 외벽 4칸 아치 통로.

    Matches 96px North Perimeter Wall datum on left (`x=0..15`) & right (`x=48..63`) piers,
    with **100% transparent 2-tile-wide `x=16..47, y=40..95` walkable arch tunnel** and
    curved basalt-and-iron vaulted arch ring arching cleanly above `y=40` (`y=19..39`)!
    """
    cv = Canvas(4, 6, pal)
    st = cv.r["steel"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    stone = cv.r["stone"]
    pv = cv.r["pavement"]
    br = cv.r["brick"]
    ch = cv.r["cha"]

    _paint_north_perim_base(cv, left_closed=False, right_closed=False)

    # Projecting Riveted Iron & Basalt Tunnel Portal Pediment Cap integrated into roof (`x=9..54, y=17..39`)
    cv.rect(9, 18, 54, 21, st[3])
    cv.hline(9, 54, 17, kr[1])
    cv.hline(10, 53, 18, tl[4])
    cv.hline(10, 53, 19, stone[5])
    cv.hline(9, 54, 21, kr[1])
    cv.vline(9, 18, 39, kr[1])
    cv.vline(54, 18, 39, kr[1])
    for y in range(22, 40):
        for x in range(10, 54):
            cv.px(x, y, kiln_brick_px(cv, x, y, tile_period=16, seed=67))

    # Heavy Dressed Basalt & Iron Jamb Piers Framing the Tunnel (`x=10..15` and `x=48..53, y=22..95`)
    for px0, is_left in ((10, True), (48, False)):
        for y in range(22, 95):
            blk = (y - 22) // 5
            joint = (y - 22) % 5 == 4
            for dx in range(6):
                x = px0 + dx
                if dx in (0, 5):
                    col = kr[1]
                elif joint:
                    col = pv[1]
                else:
                    hi = stone[5] if (blk + dx) % 2 == 0 else pv[4]
                    lo = pv[3] if (blk + dx) % 2 == 0 else pv[2]
                    col = hi if (dx <= 2 if is_left else dx <= 1) else lo
                cv.px(x, y, col)
            if (y - 22) % 10 == 2:
                cv.px(px0 + (2 if is_left else 3), y, ch[4])
        cv.hline(px0, px0 + 5, 95, kr[1])

    # Curved Segmental Stone-Voussoir & Riveted-Iron Tunnel Arch Ring ABOVE `y=40` (`y=22..39`)
    # Springline at `y=40.0`, `acx=31.5`, `rx=16.6`, `ry=10.5` -> entire `x=16..47` is already inside opening at `y=40`!
    acx, acy = 31.5, 40.0
    for y in range(22, 40):
        for x in range(12, 52):
            dx = (x - acx) / 16.6
            dy = (y - acy) / 10.5
            r = math.hypot(dx, dy)
            if r < 0.945 and 16 <= x <= 47:
                # Curved open arch crown rising smoothly from (16, 39) & (47, 39) up to (31..32, 30)!
                cv.px(x, y, None)
            elif r < 1.06:
                # Dark riveted gunmetal tunnel vault soffit liner
                cv.px(x, y, kr[1] if r < 1.00 else st[2])
            elif r <= 1.38:
                # Central carved basalt keystone (`x=29..34`) + alternating basalt & oxblood voussoirs
                if 29 <= x <= 34 and y <= 31:
                    cv.px(x, y, stone[6] if y <= 25 else (stone[4] if x < 32 else pv[3]))
                else:
                    ang_slot = int((math.atan2(acy - y, x - acx) * 13.0 / math.pi))
                    if r >= 1.31:
                        cv.px(x, y, kr[1])
                    elif ang_slot % 2 == 0:
                        cv.px(x, y, stone[5] if y < 31 else pv[3])
                    else:
                        cv.px(x, y, br[3] if y < 31 else br[2])

    # Enforce 100.0% transparency across the full `x=16..47, y=40..95` walkable 2-tile arch tunnel!
    cv.rect(16, 40, 47, 95, None)

    # Unlit daytime iron cage lanterns on flanking brick piers (`x=5` and `x=58`)
    paint_daytime_wall_lantern(cv, 5, 63)
    paint_daytime_wall_lantern(cv, 58, 63)

    return cv.to_image()


def build_perim_pilaster_4w(pal: BgenLoadedPalette) -> Image.Image:
    """7. `sp-ogv2-bgen-perim-pilaster-4w.png` (64x96, 4x6) — 공장 북측 외벽 4칸 필라스터 인필."""
    cv = Canvas(4, 6, pal)
    _paint_north_perim_base(cv, left_closed=False, right_closed=False)

    # Central daytime wired-glass ridge skylight
    paint_ridge_skylight(cv, 17, 17, 46, 27, pane_step=5)

    # Central 4px dressed basalt & bolted steel pilaster (`x=30..33`) + twin arched daytime windows
    _paint_perim_full_pilaster(cv, 30, 51, 87)
    paint_arched_factory_window(cv, 8, 57, 16, 22, iron_hood=False)
    paint_arched_factory_window(cv, 40, 57, 16, 22, iron_hood=False)

    return cv.to_image()


def _paint_east_wing_story_band(cv: Canvas, y0: int) -> None:
    """Riveted steel I-girder & basalt stringcourse band across East Wing (`x=2..77`, 3px tall)."""
    st = cv.r["steel"]
    stone = cv.r["stone"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]
    cv.hline(2, 77, y0, stone[5])
    for x in range(2, 78):
        cv.px(x, y0 + 1, ch[4] if (x % 8 == 5) else st[3])
    cv.hline(2, 77, y0 + 2, kr[1])


def build_perim_east_wing_top(pal: BgenLoadedPalette) -> Image.Image:
    """8. `sp-ogv2-bgen-perim-east-wing-top.png` (80x144, 5x9) — 공장 동측 L자 윙 상부 5x9."""
    cv = Canvas(5, 9, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    stone = cv.r["stone"]
    pv = cv.r["pavement"]
    ch = cv.r["cha"]
    gl = cv.r["glass"]

    # 1) Left L-Turn Seam Strip (`x=0..39, y=4..95`): exact 96px datum matching `perim-factory-seg` / `pilaster-4w`!
    for x in range(0, 40):
        tx = x % 16
        cv.px(x, 4, kr[1])
        cv.px(x, 5, tl[4] if tx % 4 != 0 else st[5])
        cv.px(x, 6, md[4] if tx % 2 == 0 else tl[3])
        cv.px(x, 7, st[4] if tx % 8 != 0 else ch[4])
        cv.px(x, 8, ib[3] if tx % 8 != 0 else kr[2])
        cv.px(x, 9, st[3])
        cv.px(x, 10, st[5] if tx % 4 != 2 else ch[4])
        for y in range(11, 44):
            cv.px(x, y, gunmetal_iron_roof_px(cv, x, y, y_top=11, y_bot=43, tile_period=32, seed=17))
        cv.px(x, 44, tl[3] if tx % 4 != 0 else st[4])
        cv.px(x, 45, ch[4] if tx % 8 == 3 else kr[2])
        cv.px(x, 46, kr[1])

    # Left 2px connector (`x=0..1, y=47..95`) so `x=0` completes the 4px boundary pilaster with the North Wall!
    for x in range(0, 3):
        cv.px(x, 47, stone[5])
        cv.px(x, 48, pv[3])
        cv.px(x, 49, pv[1])
        cv.px(x, 50, kr[1])
    for y in range(51, 88):
        blk = (y - 51) // 6
        joint = (y - 51) % 6 == 5
        cv.px(0, y, pv[1] if joint else (pv[3] if blk % 2 == 0 else st[3]))
        cv.px(1, y, kr[1])
    paint_foundry_plinth(cv, 0, 2, 88, 95, closed_edges=False)

    # 2) North-South Pitched Riveted Gunmetal & Verdigris Wing Roof (`x=0..77, y=4..46`) — eave aligned to `y=46`!
    for y in range(4, 47):
        dy = y - 4
        inset = max(0, (8 - dy) // 2) if dy < 8 else 0
        xr = 77 - inset
        # Diagonal L-valley where E-W roof meets N-S wing roof: (39, 7) -> (2, 46)
        valley_x = int(round(39.0 - (y - 7) * (37.0 / 39.0))) if 7 <= y <= 46 else 40
        for x in range(max(0, valley_x), xr + 1):
            if x == xr or y == 4:
                col = kr[1]
            elif x in (39, 40) and 6 <= y <= 26:
                col = tl[4] if x == 39 else md[3]
            elif x == valley_x and 7 <= y <= 46:
                col = st[5] if y % 3 != 0 else ch[4]
            elif x == valley_x + 1 and 7 <= y <= 46:
                col = kr[2]
            elif x < 39:
                col = gunmetal_iron_roof_px(cv, x, y, y_top=4, y_bot=46, tone=1, tile_period=32, seed=89)
            else:
                col = gunmetal_iron_roof_px(cv, x, y, y_top=4, y_bot=46, tone=-1, tile_period=32, seed=89)
            cv.px(x, y, col)

    # Soot-kiln brick & iron smokestack on upper N-S wing roof (`x=18..28, y=0..20`)
    paint_soot_chimney(cv, 18, 0, 11, 20, iron_upper=False)

    # South-facing Steel-Truss & Kiln-Brick Gable Pediment (`y=25..46`, widening smoothly to `x=2..77` at `y=46`!)
    for y in range(25, 47):
        dy = y - 25
        hw = min(38, 2 + int(round(dy * 1.72)))
        xl, xr = max(2, 40 - hw), min(77, 39 + hw)
        for x in range(xl, xr + 1):
            edge = min(x - xl, xr - x)
            if edge == 0:
                col = kr[1]
            elif edge == 1:
                col = tl[4] if x < 40 else md[3]
            elif edge in (2, 3):
                col = st[5] if x < 40 else st[3]
            else:
                col = kiln_brick_px(cv, x, y, tile_period=16, seed=91)
            cv.px(x, y, col)

    # Continuous `y=47..50` Basalt-and-Iron Entablature Cornice across `x=2..77` (100% aligned with North Wall!)
    cv.hline(2, 77, 47, stone[5])
    for x in range(2, 78):
        cv.px(x, 48, st[5] if x % 8 == 4 else pv[3])
    cv.hline(2, 77, 49, pv[1])
    cv.hline(2, 77, 50, kr[1])
    cv.vline(2, 47, 50, kr[1])
    cv.vline(77, 47, 50, kr[1])

    # Daytime reflective circular oculus inside pediment (`cx=39.5, cy=38.5, r=4.4`)
    cv.disc(39.5, 38.5, 4.4, 4.4, kr[1])
    cv.disc(39.5, 38.5, 3.5, 3.5, st[4])
    for py in range(36, 42):
        for px in range(37, 43):
            if math.hypot(px - 39.5, py - 38.5) <= 2.5:
                cv.px(px, py, gl[5] if (px <= 39 and py <= 38) else (gl[3] if py <= 39 else gl[1]))
    cv.hline(37, 42, 38, kr[1])
    cv.vline(39, 36, 41, kr[1])

    # 3) 2 Upper Kiln-Brick Stories (`x=2..77, y=51..143`, 93px tall -> `y_phase=93` passed to `east-wing-base`!)
    for y in range(51, 144):
        for x in range(2, 78):
            cv.px(x, y, kiln_brick_px(cv, x, y, y_eave=51, tile_period=16, seed=97))
    paint_basalt_quoins(cv, 2, "l", 51, 143, y_phase=0)
    paint_basalt_quoins(cv, 77, "r", 51, 143, y_phase=0)
    _paint_perim_full_pilaster(cv, 38, 51, 143)
    for y in range(51, 144):
        cv.px(70, y, tl[4] if y % 14 != 0 else ch[4])
        cv.px(71, y, md[2] if y % 14 != 0 else st[4])
        cv.px(72, y, kr[1])

    _paint_east_wing_story_band(cv, 97)
    for wy in (59, 105):
        paint_arched_factory_window(cv, 13, wy, 17, 25, iron_hood=True)
        paint_arched_factory_window(cv, 48, wy, 17, 25, iron_hood=True)

    return cv.to_image()


def build_perim_east_wing_base(pal: BgenLoadedPalette) -> Image.Image:
    """9. `sp-ogv2-bgen-perim-east-wing-base.png` (80x224, 5x14) — 공장 동측 L자 윙 하부 5x14."""
    cv = Canvas(5, 14, pal)
    tl = cv.r["teal"]
    md = cv.r["midori"]
    st = cv.r["steel"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]

    # Seamless 4-story kiln-brick continuation (`x=2..77, y=0..215`, `y_global = 144 + y`) + basalt plinth (`y=216..223`)
    for y in range(0, 216):
        yg = 144 + y
        for x in range(2, 78):
            cv.px(x, y, kiln_brick_px(cv, x, yg, tile_period=16, seed=97))

    # `144 - 51 = 93` -> exact `y_phase=93` continues west/east quoins & central pilaster without a 1px jump!
    paint_basalt_quoins(cv, 2, "l", 0, 215, y_phase=93)
    paint_basalt_quoins(cv, 77, "r", 0, 215, y_phase=93)
    for y in range(0, 216):
        yg = 93 + y
        blk = yg // 6
        joint = yg % 6 == 5
        cv.px(38, y, st[4] if not joint else cv.r["pavement"][1])
        cv.px(39, y, cv.r["pavement"][1] if joint else (cv.r["pavement"][4] if blk % 2 == 0 else st[3]))
        cv.px(40, y, cv.r["pavement"][1] if joint else (cv.r["pavement"][3] if blk % 2 == 0 else st[3]))
        cv.px(41, y, kr[1])
        if yg % 12 == 3:
            cv.px(39, y, ch[4])

    for y in range(0, 216):
        yg = 144 + y
        cv.px(70, y, tl[4] if yg % 14 != 0 else ch[4])
        cv.px(71, y, md[2] if yg % 14 != 0 else st[4])
        cv.px(72, y, kr[1])

    for sy in (0, 54, 108, 162):
        _paint_east_wing_story_band(cv, sy)
    for wy in (11, 65, 119, 173):
        paint_arched_factory_window(cv, 13, wy, 17, 26, iron_hood=True)
        paint_arched_factory_window(cv, 48, wy, 17, 26, iron_hood=True)

    paint_foundry_plinth(cv, 2, 77, 216, 223, closed_edges=True)
    return cv.to_image()


# ===========================================================================
# C. 2 PIT STAIRS & 6 RIVETED PIPE MANIFOLD MODULES
# ===========================================================================


def _build_pit_stairs(pal: BgenLoadedPalette, *, east_balustrade: bool) -> Image.Image:
    """10 & 11. `sp-ogv2-bgen-pit-stairs-l / r` (32x64, 2x4) — 보일러 피트 좌·우측 석계단."""
    cv = Canvas(2, 4, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    stone = cv.r["stone"]
    pv = cv.r["pavement"]
    asph = cv.r["asphalt"]
    ch = cv.r["cha"]

    rail_x0, rail_x1 = (23, 30) if east_balustrade else (1, 8)
    step_x0, step_x1 = (0, 22) if east_balustrade else (9, 31)

    # 10 carved basalt & ashlar stone treads descending north-to-south (`y=4..63`, 6px each)
    for s in range(10):
        ty = 4 + s * 6
        grade = 1 if s < 3 else (0 if s < 7 else -1)
        for dy in range(6):
            y = ty + dy
            if y >= 64:
                break
            for x in range(step_x0, step_x1 + 1):
                joint = ((x + (s % 2) * 5) % 10 == 0)
                if dy == 0:
                    col = stone[min(5, 5 + grade)] if not joint else pv[3]
                elif dy in (1, 2, 3):
                    t_idx = max(1, min(4, 3 + grade - (1 if dy == 3 else 0)))
                    col = pv[t_idx] if not joint else pv[1]
                elif dy == 4:
                    col = asph[1]
                else:
                    col = kr[1]
                cv.px(x, y, col)
        edge_x = step_x0 if east_balustrade else step_x1
        for dy in range(6):
            if ty + dy < 64:
                cv.px(edge_x, ty + dy, pv[2] if dy < 4 else kr[1])

    # Riveted Dark Cast-Iron Balustrade & Square Newel Posts (`rail_x0..rail_x1, y=1..63`)
    cv.rect(rail_x0, 2, rail_x1, 62, kr[1])
    cv.rect(rail_x0 + 1, 3, rail_x1 - 1, 61, st[2])
    for y in range(4, 59):
        cv.px(rail_x0 + 1, y, st[5])
        cv.px(rail_x0 + 2, y, ib[3])
        if y % 5 == 0:
            cv.hline(rail_x0 + 1, rail_x1 - 1, y, kr[1])

    for py0, py1 in ((2, 14), (47, 63)):
        cv.rect(rail_x0, py0, rail_x1, py1, kr[1])
        cv.rect(rail_x0 + 1, py0 + 1, rail_x1 - 1, py1 - 1, st[3])
        cv.hline(rail_x0 + 1, rail_x1 - 1, py0 + 1, st[5])
        cv.vline(rail_x0 + 1, py0 + 1, py1 - 1, st[4])
        cap_y = max(0, py0 - 2)
        cv.rect(rail_x0 + 2, cap_y, rail_x1 - 2, cap_y + 1, ch[4])
        cv.px(rail_x0 + 3, cap_y, ch[5])

    return cv.to_image()


def build_pit_stairs_l(pal: BgenLoadedPalette) -> Image.Image:
    return _build_pit_stairs(pal, east_balustrade=False)


def build_pit_stairs_r(pal: BgenLoadedPalette) -> Image.Image:
    return _build_pit_stairs(pal, east_balustrade=True)


def build_pipe_h_2w(pal: BgenLoadedPalette) -> Image.Image:
    """12. `sp-ogv2-bgen-pipe-h-2w.png` (32x32, 2x2) — 수평 리벳 증기 배관 (`y=10..21`!)."""
    cv = Canvas(2, 2, pal)
    st = cv.r["steel"]
    kr = cv.r["kuro"]

    draw_h_pipe_span(cv, 0, 31, y0=10, pure_ends=(0, 1, 30, 31))
    draw_h_bronze_flange(cv, 3, y0=10, w=3)
    draw_h_bronze_flange(cv, 17, y0=10, w=3)

    # Overhead cast-iron hanger clamp rings at x=10..12 and x=24..26
    for cx in (10, 24):
        cv.hline(cx, cx + 2, 9, kr[1])
        cv.px(cx + 1, 8, st[4])
        cv.hline(cx, cx + 2, 22, kr[1])
        cv.px(cx + 1, 23, kr[2])

    return cv.to_image()


def build_pipe_v_2h(pal: BgenLoadedPalette) -> Image.Image:
    """13. `sp-ogv2-bgen-pipe-v-2h.png` (32x32, 2x2) — 수직 리벳 증기 배관 (`x=10..21`!)."""
    cv = Canvas(2, 2, pal)
    st = cv.r["steel"]
    kr = cv.r["kuro"]

    # Grounded dark cast-iron pipe saddle bracket (`x=7..24, y=22..26`)
    cv.rect(7, 22, 24, 26, kr[1])
    cv.rect(8, 23, 23, 25, st[2])
    cv.px(8, 24, st[5])
    cv.px(23, 24, st[5])

    draw_v_pipe_span(cv, 10, 0, 31, pure_ends=(0, 1, 30, 31))
    draw_v_bronze_flange(cv, 10, 13, h=3)
    return cv.to_image()


def build_pipe_cross_valve(pal: BgenLoadedPalette) -> Image.Image:
    """14. `sp-ogv2-bgen-pipe-cross-valve.png` (48x32, 3x2) — 십자(┬) 밸브 분기 배관 3x2.

    Connects left/right horizontal `y=10..21` (`x=0..47`) + down vertical `x=10..21` (`y=16..31`)
    with cast-iron spoked valve wheel!
    """
    cv = Canvas(3, 2, pal)
    st = cv.r["steel"]
    kr = cv.r["kuro"]
    h_prof = h_pipe_seam_palette(pal)
    v_prof = v_pipe_seam_palette(pal)

    # Cast-iron support saddle behind junction
    cv.rect(7, 21, 24, 25, kr[1])
    cv.rect(8, 22, 23, 24, st[2])

    draw_v_pipe_span(cv, 10, 15, 31, pure_ends=(30, 31))
    draw_h_pipe_span(cv, 0, 47, y0=10, pure_ends=(0, 1, 46, 47))

    # Smooth `┬` 3-way cast-gunmetal/verdigris junction blend (`x=11..20, y=11..21`)
    for y in range(11, 22):
        for x in range(11, 21):
            # Prefer brighter lit tone at miter diagonal so cylinder volume turns smoothly
            use_h = (y - 10) <= (x - 10) if y <= 16 else (21 - y) < min(x - 10, 21 - x)
            cv.px(x, y, h_prof[y - 10] if use_h else v_prof[x - 10])
    cv.hline(0, 47, 10, kr[1])
    cv.hline(0, 10, 21, kr[1])
    cv.hline(21, 47, 21, kr[1])
    cv.vline(10, 21, 31, kr[1])
    cv.vline(21, 21, 31, kr[1])

    draw_h_bronze_flange(cv, 3, y0=10, w=3)
    draw_v_bronze_flange(cv, 10, 24, h=3)
    draw_h_bronze_flange(cv, 22, y0=10, w=3)
    draw_h_bronze_flange(cv, 41, y0=10, w=3)

    paint_valve_handwheel(cv, 32, 15, r=6)
    return cv.to_image()


def build_pipe_tee_valve(pal: BgenLoadedPalette) -> Image.Image:
    """15. `sp-ogv2-bgen-pipe-tee-valve.png` (48x32, 3x2) — 티(T)형 밸브 분기 배관 3x2.

    Vertical run `x=10..21` (`y=0..31`) branching right `y=10..21` (`x=16..47`) with spoked valve wheel!
    """
    cv = Canvas(3, 2, pal)
    st = cv.r["steel"]
    kr = cv.r["kuro"]
    h_prof = h_pipe_seam_palette(pal)
    v_prof = v_pipe_seam_palette(pal)

    cv.rect(7, 25, 24, 28, kr[1])
    cv.rect(8, 26, 23, 27, st[2])

    draw_v_pipe_span(cv, 10, 0, 31, pure_ends=(0, 1, 30, 31))
    draw_h_pipe_span(cv, 16, 47, y0=10, pure_ends=(46, 47))

    # Smooth `├` T-intersection blend (`x=11..21, y=11..20`)
    for y in range(11, 21):
        for x in range(11, 22):
            dist_h = min(y - 10, 21 - y)
            dist_v = x - 10
            cv.px(x, y, h_prof[y - 10] if (x >= 16 and dist_h <= dist_v) else v_prof[x - 10])
    cv.vline(10, 0, 31, kr[1])
    cv.vline(21, 0, 10, kr[1])
    cv.vline(21, 21, 31, kr[1])
    cv.hline(21, 47, 10, kr[1])
    cv.hline(21, 47, 21, kr[1])

    draw_v_bronze_flange(cv, 10, 3, h=3)
    draw_v_bronze_flange(cv, 10, 25, h=3)
    draw_h_bronze_flange(cv, 22, y0=10, w=3)
    draw_h_bronze_flange(cv, 41, y0=10, w=3)

    paint_valve_handwheel(cv, 32, 15, r=6)
    return cv.to_image()


def build_pipe_elbow_ne(pal: BgenLoadedPalette) -> Image.Image:
    """16. `sp-ogv2-bgen-pipe-elbow-ne.png` (48x32, 3x2) — 북→동(L) 엘보 배관 3x2.

    Turns vertical pipe `x=10..21` (`y=0..15`) smoothly right `y=10..21` (`x=16..47`)!
    """
    cv = Canvas(3, 2, pal)
    st = cv.r["steel"]
    kr = cv.r["kuro"]
    h_prof = h_pipe_seam_palette(pal)

    # Sturdy cast-iron pedestal foot anchored beneath the L-elbow (`x=11..20, y=19..30`)
    cv.rect(12, 19, 19, 28, kr[1])
    cv.rect(13, 20, 18, 27, st[2])
    cv.vline(13, 20, 27, st[4])
    cv.rect(9, 27, 22, 30, kr[1])
    cv.rect(10, 28, 21, 29, st[3])
    cv.hline(10, 21, 28, st[5])

    draw_v_pipe_span(cv, 10, 0, 10, pure_ends=(0, 1))
    draw_h_pipe_span(cv, 21, 47, y0=10, pure_ends=(46, 47))

    # Rounded 90-degree quarter-torus elbow centered at inner pivot `(21.0, 10.0)` (`r = 0..11`)
    piv_x, piv_y = 21.0, 10.0
    for y in range(10, 23):
        for x in range(10, 22):
            dx = piv_x - x
            dy = y - piv_y
            r = math.hypot(dx, dy)
            if r > 11.45:
                continue
            if r >= 10.45 or r <= 0.65:
                cv.px(x, y, kr[1])
            else:
                idx = min(10, max(1, int(round(r))))
                cv.px(x, y, h_prof[idx])

    draw_v_bronze_flange(cv, 10, 3, h=3)
    draw_h_bronze_flange(cv, 23, y0=10, w=3)
    draw_h_bronze_flange(cv, 41, y0=10, w=3)
    paint_valve_handwheel(cv, 32, 15, r=6)
    return cv.to_image()


def build_pipe_elbow_se(pal: BgenLoadedPalette) -> Image.Image:
    """17. `sp-ogv2-bgen-pipe-elbow-se.png` (32x32, 2x2) — 서→남(ㄱ) 엘보 배관 2x2.

    Turns horizontal pipe `y=10..21` (`x=0..15`) smoothly down `x=10..21` (`y=15..31`)!
    """
    cv = Canvas(2, 2, pal)
    st = cv.r["steel"]
    kr = cv.r["kuro"]
    h_prof = h_pipe_seam_palette(pal)

    # Iron corner gusset bracket
    cv.rect(20, 19, 25, 24, kr[1])
    cv.rect(21, 20, 24, 23, st[2])

    draw_h_pipe_span(cv, 0, 10, y0=10, pure_ends=(0, 1))
    draw_v_pipe_span(cv, 10, 21, 31, pure_ends=(30, 31))

    # Rounded 90-degree quarter-torus elbow centered at inner pivot `(10.0, 21.0)` (`r = 0..11`)
    piv_x, piv_y = 10.0, 21.0
    for y in range(10, 22):
        for x in range(10, 23):
            dx = x - piv_x
            dy = piv_y - y
            r = math.hypot(dx, dy)
            if r > 11.45:
                continue
            if r >= 10.45 or r <= 0.65:
                cv.px(x, y, kr[1])
            else:
                # Outer radius r=11 -> top-left sunlit (idx=1), inner radius r=0 -> shaded corner (idx=10)
                idx = min(10, max(1, int(round(11.0 - r))))
                cv.px(x, y, h_prof[idx])

    draw_h_bronze_flange(cv, 3, y0=10, w=3)
    draw_v_bronze_flange(cv, 10, 24, h=3)
    return cv.to_image()


# ===========================================================================
# WAVE-C REGISTRY, SEAM VERIFICATION & 2X COMPOSITE + CARD QA SHEET
# ===========================================================================


WAVE_C_SPECS: list[tuple[dict[str, Any], Callable[[BgenLoadedPalette], Image.Image]]] = [
    (
        {
            "id": "sp-ogv2-bgen-viaduct-station",
            "name": "고가 승강장 빅토리아 적벽돌 기차역사",
            "w": 10,
            "h": 6,
            "type": "building",
            "maxChaPct": 8.0,
            "tags": ["steampunk", "station", "viaduct", "kiln-brick", "daytime-glass"],
        },
        build_viaduct_station,
    ),
    (
        {
            "id": "sp-ogv2-bgen-ind-gatehouse",
            "name": "공장 단지 북서측 적벽돌·건메탈 박공 정문동",
            "w": 10,
            "h": 6,
            "type": "building",
            "maxChaPct": 8.0,
            "tags": ["steampunk", "industrial", "gatehouse", "gable", "daytime-glass"],
        },
        build_ind_gatehouse,
    ),
    (
        {
            "id": "sp-ogv2-bgen-grand-boiler",
            "name": "중앙 대형 리벳 강철·산화동 증기 보일러 & 쌍굴뚝",
            "w": 10,
            "h": 8,
            "type": "building",
            "maxChaPct": 10.0,
            "tags": ["steampunk", "industrial", "boiler", "gunmetal", "verdigris"],
        },
        build_grand_boiler,
    ),
    (
        {
            "id": "sp-ogv2-bgen-sub-boiler-shed",
            "name": "배관 연결형 리벳 강철 부속 보일러 공방동",
            "w": 7,
            "h": 5,
            "type": "building",
            "maxChaPct": 8.0,
            "tags": ["steampunk", "industrial", "boiler-shed", "workshop", "daytime-glass"],
        },
        build_sub_boiler_shed,
    ),
    (
        {
            "id": "sp-ogv2-bgen-perim-factory-seg",
            "name": "공장 북측 외벽 6칸 모듈",
            "w": 6,
            "h": 6,
            "type": "perimeter",
            "maxChaPct": 8.0,
            "tags": ["steampunk", "perimeter", "factory-wall", "mansard", "daytime-glass"],
        },
        build_perim_factory_seg,
    ),
    (
        {
            "id": "sp-ogv2-bgen-perim-factory-arch",
            "name": "공장 북측 외벽 4칸 아치 통로",
            "w": 4,
            "h": 6,
            "type": "perimeter",
            "maxChaPct": 8.0,
            "tags": ["steampunk", "perimeter", "arch-tunnel", "walkable"],
        },
        build_perim_factory_arch,
    ),
    (
        {
            "id": "sp-ogv2-bgen-perim-pilaster-4w",
            "name": "공장 북측 외벽 4칸 필라스터 인필",
            "w": 4,
            "h": 6,
            "type": "perimeter",
            "maxChaPct": 8.0,
            "tags": ["steampunk", "perimeter", "pilaster", "infill", "daytime-glass"],
        },
        build_perim_pilaster_4w,
    ),
    (
        {
            "id": "sp-ogv2-bgen-perim-east-wing-top",
            "name": "공장 동측 L자 윙 상부 5×9",
            "w": 5,
            "h": 9,
            "type": "perimeter",
            "maxChaPct": 8.0,
            "tags": ["steampunk", "perimeter", "east-wing", "l-turn", "daytime-glass"],
        },
        build_perim_east_wing_top,
    ),
    (
        {
            "id": "sp-ogv2-bgen-perim-east-wing-base",
            "name": "공장 동측 L자 윙 하부 5×14",
            "w": 5,
            "h": 14,
            "type": "perimeter",
            "maxChaPct": 8.0,
            "tags": ["steampunk", "perimeter", "east-wing", "multi-storey", "daytime-glass"],
        },
        build_perim_east_wing_base,
    ),
    (
        {
            "id": "sp-ogv2-bgen-pit-stairs-l",
            "name": "보일러 피트 좌측 석계단 2×4",
            "w": 2,
            "h": 4,
            "type": "stairs",
            "maxChaPct": 8.0,
            "tags": ["steampunk", "boiler-pit", "stairs", "balustrade"],
        },
        build_pit_stairs_l,
    ),
    (
        {
            "id": "sp-ogv2-bgen-pit-stairs-r",
            "name": "보일러 피트 우측 석계단 2×4",
            "w": 2,
            "h": 4,
            "type": "stairs",
            "maxChaPct": 8.0,
            "tags": ["steampunk", "boiler-pit", "stairs", "balustrade"],
        },
        build_pit_stairs_r,
    ),
    (
        {
            "id": "sp-ogv2-bgen-pipe-h-2w",
            "name": "수평 리벳 증기 배관 2×2",
            "w": 2,
            "h": 2,
            "type": "pipe",
            "maxChaPct": 10.0,
            "tags": ["steampunk", "pipe", "manifold", "horizontal", "verdigris"],
        },
        build_pipe_h_2w,
    ),
    (
        {
            "id": "sp-ogv2-bgen-pipe-v-2h",
            "name": "수직 리벳 증기 배관 2×2",
            "w": 2,
            "h": 2,
            "type": "pipe",
            "maxChaPct": 10.0,
            "tags": ["steampunk", "pipe", "manifold", "vertical", "verdigris"],
        },
        build_pipe_v_2h,
    ),
    (
        {
            "id": "sp-ogv2-bgen-pipe-cross-valve",
            "name": "십자 밸브 분기 배관 3×2",
            "w": 3,
            "h": 2,
            "type": "pipe",
            "maxChaPct": 10.0,
            "tags": ["steampunk", "pipe", "manifold", "cross-valve", "handwheel"],
        },
        build_pipe_cross_valve,
    ),
    (
        {
            "id": "sp-ogv2-bgen-pipe-tee-valve",
            "name": "티(T)형 밸브 분기 배관 3×2",
            "w": 3,
            "h": 2,
            "type": "pipe",
            "maxChaPct": 10.0,
            "tags": ["steampunk", "pipe", "manifold", "tee-valve", "handwheel"],
        },
        build_pipe_tee_valve,
    ),
    (
        {
            "id": "sp-ogv2-bgen-pipe-elbow-ne",
            "name": "북→동(L) 엘보 배관 3×2",
            "w": 3,
            "h": 2,
            "type": "pipe",
            "maxChaPct": 10.0,
            "tags": ["steampunk", "pipe", "manifold", "elbow-ne", "handwheel"],
        },
        build_pipe_elbow_ne,
    ),
    (
        {
            "id": "sp-ogv2-bgen-pipe-elbow-se",
            "name": "서→남(ㄱ) 엘보 배관 2×2",
            "w": 2,
            "h": 2,
            "type": "pipe",
            "maxChaPct": 10.0,
            "tags": ["steampunk", "pipe", "manifold", "elbow-se"],
        },
        build_pipe_elbow_se,
    ),
]


def verify_wave_c_connections(built: dict[str, Image.Image]) -> None:
    """Assert pixel-exact pipe seam alignment, north perimeter continuity & arch tunnel transparency."""
    boiler = built["sp-ogv2-bgen-grand-boiler"]
    shed = built["sp-ogv2-bgen-sub-boiler-shed"]
    pipe_h = built["sp-ogv2-bgen-pipe-h-2w"]
    pipe_v = built["sp-ogv2-bgen-pipe-v-2h"]
    cross = built["sp-ogv2-bgen-pipe-cross-valve"]
    tee = built["sp-ogv2-bgen-pipe-tee-valve"]
    elb_ne = built["sp-ogv2-bgen-pipe-elbow-ne"]
    elb_se = built["sp-ogv2-bgen-pipe-elbow-se"]

    seg = built["sp-ogv2-bgen-perim-factory-seg"]
    arch = built["sp-ogv2-bgen-perim-factory-arch"]
    pil4 = built["sp-ogv2-bgen-perim-pilaster-4w"]
    gate = built["sp-ogv2-bgen-ind-gatehouse"]
    ew_top = built["sp-ogv2-bgen-perim-east-wing-top"]
    ew_base = built["sp-ogv2-bgen-perim-east-wing-base"]

    # 1) Horizontal pipe 12px (`y=10..21`) exact RGB match + outer alpha=0 cleanliness
    hp_ref = [pipe_h.getpixel((0, y)) for y in range(32)]
    assert all(hp_ref[y][3] == 0 for y in list(range(0, 10)) + list(range(22, 32))), "pipe-h outer seam not transparent"
    assert all(hp_ref[y][3] == 255 for y in range(10, 22)), "pipe-h 10..21 not opaque"

    assert [pipe_h.getpixel((31, y)) for y in range(32)] == hp_ref, "pipe-h right exit mismatch"
    assert [cross.getpixel((0, y)) for y in range(32)] == hp_ref, "cross-valve left entry mismatch"
    assert [cross.getpixel((47, y)) for y in range(32)] == hp_ref, "cross-valve right exit mismatch"
    assert [tee.getpixel((47, y)) for y in range(32)] == hp_ref, "tee-valve right exit mismatch"
    assert [elb_ne.getpixel((47, y)) for y in range(32)] == hp_ref, "elbow-ne right exit mismatch"
    assert [elb_se.getpixel((0, y)) for y in range(32)] == hp_ref, "elbow-se left entry mismatch"
    assert [boiler.getpixel((159, 64 + y)) for y in range(32)] == hp_ref, "grand-boiler right outlet mismatch"
    assert [shed.getpixel((0, 32 + y)) for y in range(32)] == hp_ref, "sub-boiler-shed left intake mismatch"

    # 2) Vertical pipe 12px (`x=10..21`) exact RGB match + outer alpha=0 cleanliness
    vp_ref = [pipe_v.getpixel((x, 0)) for x in range(32)]
    assert all(vp_ref[x][3] == 0 for x in list(range(0, 10)) + list(range(22, 32))), "pipe-v outer seam not transparent"
    assert all(vp_ref[x][3] == 255 for x in range(10, 22)), "pipe-v 10..21 not opaque"

    assert [pipe_v.getpixel((x, 31)) for x in range(32)] == vp_ref, "pipe-v bottom exit mismatch"
    assert [cross.getpixel((x, 31)) for x in range(32)] == vp_ref, "cross-valve bottom exit mismatch"
    assert [tee.getpixel((x, 0)) for x in range(32)] == vp_ref, "tee-valve top entry mismatch"
    assert [tee.getpixel((x, 31)) for x in range(32)] == vp_ref, "tee-valve bottom exit mismatch"
    assert [elb_se.getpixel((x, 31)) for x in range(32)] == vp_ref, "elbow-se bottom exit mismatch"
    assert [elb_ne.getpixel((x, 0)) for x in range(32)] == vp_ref, "elbow-ne top entry mismatch"

    # 3) Walkable 2-tile arch tunnel invariant: `x=16..47, y=40..95` 100% alpha=0!
    for y in range(40, 96):
        for x in range(16, 48):
            assert arch.getpixel((x, y))[3] == 0, f"perim-factory-arch ({x},{y}) is not transparent!"

    # 4) North Perimeter 96px vertical datum continuity (`y=4..95` opaque, `y=0..3` transparent at seam edges!)
    perim_alpha_ref = [seg.getpixel((0, y))[3] for y in range(96)]
    assert perim_alpha_ref[:4] == [0, 0, 0, 0] and all(a == 255 for a in perim_alpha_ref[4:])
    for label, im, edge_x in (
        ("seg-right", seg, 95),
        ("arch-left", arch, 0),
        ("arch-right", arch, 63),
        ("pil4-left", pil4, 0),
        ("pil4-right", pil4, 63),
        ("gatehouse-right", gate, 159),
        ("east-wing-top-left", ew_top, 0),
    ):
        got = [im.getpixel((edge_x, y))[3] for y in range(96)]
        assert got == perim_alpha_ref, f"North perimeter 96px vertical datum mismatch on {label}"

    # 5) East Wing Top -> Base vertical shaft join (`x=2..77` opaque, `x=0..1` and `x=78..79` transparent!)
    top_bot_alpha = [ew_top.getpixel((x, 143))[3] for x in range(80)]
    base_top_alpha = [ew_base.getpixel((x, 0))[3] for x in range(80)]
    assert top_bot_alpha == base_top_alpha, "East wing top(y=143) -> base(y=0) alpha span mismatch!"
    assert all(a == 255 for a in top_bot_alpha[2:78]) and top_bot_alpha[:2] == [0, 0] and top_bot_alpha[78:] == [0, 0]

    print("  [PASS] All pipe seams, 96px perimeter wall joints, east-wing L-turn & arch tunnel invariants verified!")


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


def _draw_checker(draw: ImageDraw.ImageDraw, x0: int, y0: int, w: int, h: int, step: int = 32) -> None:
    chk_a = (26, 33, 42, 255)
    chk_b = (32, 40, 50, 255)
    for gy in range(0, h, step):
        for gx in range(0, w, step):
            col = chk_a if ((gx // step) + (gy // step)) % 2 == 0 else chk_b
            draw.rectangle(
                [x0 + gx, y0 + gy, min(x0 + w - 1, x0 + gx + step - 1), min(y0 + h - 1, y0 + gy + step - 1)],
                fill=col,
            )
    draw.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], outline=(45, 55, 72, 255), width=1)


def _build_boiler_manifold_composite(built: dict[str, Image.Image]) -> Image.Image:
    """Assemble 1x Boiler + Pit Stairs + Full 3-Valve/Elbow Pipe Manifold + 2 Sub-Boiler Sheds (exact composer offsets!)."""
    # Exact tile-aligned layout:
    # pit-stairs-l (32x64) at (0, 64)
    # grand-boiler (160x128) at (32, 0)
    # pit-stairs-r (32x64) at (192, 64)
    # pipe-h-2w (32x32) at (192, 64) [over pit-stairs-r!] and (224, 64)
    # pipe-cross-valve (48x32) at (256, 64) -> feeds Shed 1 (112x80) at (304, 32)
    # pipe-v-2h (32x32) at (256, 96)
    # pipe-tee-valve (48x32) at (256, 128) [capped or feeding] -> wait: let's show 2 Sheds + elbow-se inset!
    # Even better:
    # Main assembly (416 x 240):
    #   cross-valve at (256, 64) -> Shed 1 at (304, 32)
    #   pipe-v-2h at (256, 96), pipe-v-2h at (256, 128)
    #   pipe-elbow-ne at (256, 160) -> Shed 2 at (304, 128)
    # AND second mini branch test on left/bottom (0..224, 144..240):
    #   pipe-h-2w (16, 160) -> pipe-elbow-se (48, 160) -> pipe-tee-valve (48, 192) -> pipe-h-2w (96, 192)
    comp = Image.new("RGBA", (424, 232), (0, 0, 0, 0))
    comp.alpha_composite(built["sp-ogv2-bgen-pit-stairs-l"], (0, 64))
    comp.alpha_composite(built["sp-ogv2-bgen-grand-boiler"], (32, 0))
    comp.alpha_composite(built["sp-ogv2-bgen-pit-stairs-r"], (192, 64))

    comp.alpha_composite(built["sp-ogv2-bgen-pipe-h-2w"], (192, 64))
    comp.alpha_composite(built["sp-ogv2-bgen-pipe-h-2w"], (224, 64))
    comp.alpha_composite(built["sp-ogv2-bgen-pipe-cross-valve"], (256, 64))
    comp.alpha_composite(built["sp-ogv2-bgen-sub-boiler-shed"], (304, 32))

    comp.alpha_composite(built["sp-ogv2-bgen-pipe-v-2h"], (256, 96))
    comp.alpha_composite(built["sp-ogv2-bgen-pipe-v-2h"], (256, 128))
    comp.alpha_composite(built["sp-ogv2-bgen-pipe-elbow-ne"], (256, 160))
    comp.alpha_composite(built["sp-ogv2-bgen-sub-boiler-shed"], (304, 128))

    # Auxiliary `pipe-h -> elbow-se -> tee-valve -> pipe-h` seam proof at bottom-left (`y=152..216`)
    comp.alpha_composite(built["sp-ogv2-bgen-pipe-h-2w"], (32, 152))
    comp.alpha_composite(built["sp-ogv2-bgen-pipe-elbow-se"], (64, 152))
    comp.alpha_composite(built["sp-ogv2-bgen-pipe-tee-valve"], (64, 184))
    comp.alpha_composite(built["sp-ogv2-bgen-pipe-h-2w"], (112, 184))
    return comp


def _build_north_perimeter_composite(built: dict[str, Image.Image]) -> Image.Image:
    """Assemble 1x North Perimeter Wall (`seg + arch + pilaster-4w + seg + east-wing-top` + `east-wing-base` top join)."""
    # Exact sequence: seg (96) + arch (64) + pilaster-4w (64) + seg (96) + east-wing-top (80) = 400px wide!
    # Plus top 48px of east-wing-base joined directly under east-wing-top at (320, 144) to prove vertical shaft seam!
    comp = Image.new("RGBA", (400, 192), (0, 0, 0, 0))
    comp.alpha_composite(built["sp-ogv2-bgen-perim-factory-seg"], (0, 0))
    comp.alpha_composite(built["sp-ogv2-bgen-perim-factory-arch"], (96, 0))
    comp.alpha_composite(built["sp-ogv2-bgen-perim-pilaster-4w"], (160, 0))
    comp.alpha_composite(built["sp-ogv2-bgen-perim-factory-seg"], (224, 0))
    comp.alpha_composite(built["sp-ogv2-bgen-perim-east-wing-top"], (320, 0))
    ew_base_crop = built["sp-ogv2-bgen-perim-east-wing-base"].crop((0, 0, 80, 48))
    comp.alpha_composite(ew_base_crop, (320, 144))
    return comp


def render_qa_sheet_2x(
    entries: list[dict[str, Any]],
    built: dict[str, Image.Image],
    out_path: Path,
) -> None:
    """Render crisp 2x QA contact sheet including BOTH live 2x assembled composites + all 17 module cards."""
    scale = 2
    cols = 2
    cell_w = 504
    pad = 16
    gap = 12
    header_h = 56
    sheet_w = pad * 2 + cols * cell_w + (cols - 1) * gap  # 1052px

    comp_boiler = _build_boiler_manifold_composite(built)
    comp_perim = _build_north_perimeter_composite(built)
    comp_boiler_2x = comp_boiler.resize((comp_boiler.width * scale, comp_boiler.height * scale), Image.NEAREST)
    comp_perim_2x = comp_perim.resize((comp_perim.width * scale, comp_perim.height * scale), Image.NEAREST)

    panel_a_h = comp_boiler_2x.height + 68
    panel_b_h = comp_perim_2x.height + 68

    # Dynamic row heights so tall pieces (e.g. 80x224 -> 160x448 at 2x) never clip!
    num_rows = (len(entries) + cols - 1) // cols
    row_heights: list[int] = []
    for r in range(num_rows):
        row_items = entries[r * cols : (r + 1) * cols]
        max_h2x = max(int(it["heightPx"]) * scale for it in row_items)
        row_heights.append(max(168, max_h2x + 76))

    sheet_h = (
        header_h
        + panel_a_h
        + gap
        + panel_b_h
        + gap
        + sum(row_heights)
        + max(0, num_rows - 1) * gap
        + pad
    )

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (15, 19, 26, 255))
    draw = ImageDraw.Draw(sheet)
    font_title = _load_font(15, bold=True)
    font_label = _load_font(12, bold=True)
    font_meta = _load_font(10, bold=False)

    draw.text(
        (pad, 11),
        "Steampunk Industrial Boiler Complex, Perimeter & Pipe Manifold — Wave C (ogv2-bgen-wave-c) | 2x Scale",
        fill=(226, 232, 240, 255),
        font=font_title,
    )
    draw.text(
        (pad, 32),
        "100% Locked fable-city.json | Zero Yellow-Slop (Y/O/S = 0.00%) | Daytime Reflective Glass | Pixel-Exact Composer Seams",
        fill=(148, 163, 184, 255),
        font=font_meta,
    )

    full_w = sheet_w - pad * 2
    cy = header_h

    # --- Composite Panel A: Assembled 2x Boiler + Pit Stairs + Pipe Manifold + 2 Sub-Boiler Sheds ---
    draw.rounded_rectangle(
        [pad, cy, pad + full_w - 1, cy + panel_a_h - 1],
        radius=6,
        fill=(20, 25, 34, 255),
        outline=(56, 189, 248, 180),
        width=1,
    )
    draw.text(
        (pad + 12, cy + 8),
        "ASSEMBLED PREVIEW A (2×) — Grand Boiler + Pit Stairs + Connected Pipe Manifold (Cross/Tee/Elbows) + 2 Sub-Boiler Sheds",
        fill=(241, 245, 249, 255),
        font=font_label,
    )
    draw.text(
        (pad + 12, cy + 26),
        "Exact steampunkCityComposer.ts tile coordinates | Pipe centerline y=10..21 & x=10..21 | Boiler outlet y=74..85 | Shed intake y=42..53",
        fill=(125, 211, 192, 255),
        font=font_meta,
    )
    _draw_checker(draw, pad + 10, cy + 46, full_w - 20, panel_a_h - 56)
    sheet.alpha_composite(
        comp_boiler_2x,
        (pad + 10 + (full_w - 20 - comp_boiler_2x.width) // 2, cy + 46 + (panel_a_h - 56 - comp_boiler_2x.height) // 2),
    )
    cy += panel_a_h + gap

    # --- Composite Panel B: Assembled 2x North Perimeter Wall (seg + arch + pilaster-4w + seg + east-wing-top/base) ---
    draw.rounded_rectangle(
        [pad, cy, pad + full_w - 1, cy + panel_b_h - 1],
        radius=6,
        fill=(20, 25, 34, 255),
        outline=(56, 189, 248, 180),
        width=1,
    )
    draw.text(
        (pad + 12, cy + 8),
        "ASSEMBLED PREVIEW B (2×) — Seamless 96px North Factory Perimeter Wall (seg + arch + pilaster-4w + seg + east-wing-top & base join)",
        fill=(241, 245, 249, 255),
        font=font_label,
    )
    draw.text(
        (pad + 12, cy + 26),
        "Zero horizontal roof/cornice/brick/plinth seams | Walkable 2-tile arch tunnel x=16..47, y=40..95 = 100% transparent | Seamless L-turn & vertical wing shaft",
        fill=(125, 211, 192, 255),
        font=font_meta,
    )
    _draw_checker(draw, pad + 10, cy + 46, full_w - 20, panel_b_h - 56)
    sheet.alpha_composite(
        comp_perim_2x,
        (pad + 10 + (full_w - 20 - comp_perim_2x.width) // 2, cy + 46 + (panel_b_h - 56 - comp_perim_2x.height) // 2),
    )
    cy += panel_b_h + gap

    # --- Individual 17 Wave-C Cards (2x Crisp Scale) ---
    for r in range(num_rows):
        cell_h = row_heights[r]
        for c in range(cols):
            idx = r * cols + c
            if idx >= len(entries):
                break
            item = entries[idx]
            x0 = pad + c * (cell_w + gap)
            y0 = cy

            draw.rounded_rectangle(
                [x0, y0, x0 + cell_w - 1, y0 + cell_h - 1],
                radius=6,
                fill=(20, 25, 34, 255),
                outline=(51, 65, 85, 255),
                width=1,
            )
            sx0, sy0 = x0 + 10, y0 + 46
            sw, sh = cell_w - 20, cell_h - 56
            _draw_checker(draw, sx0, sy0, sw, sh)

            im = built[item["id"]]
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
        cy += cell_h + gap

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
    built_images: dict[str, Image.Image] = {}
    print(f"Authoring {len(WAVE_C_SPECS)} Steampunk Wave-C Boiler/Perimeter/Pipe Modules -> {PIECES_DIR}")

    for meta, builder in WAVE_C_SPECS:
        pid = meta["id"]
        exp_w = int(meta["w"]) * TILE_SIZE
        exp_h = int(meta["h"]) * TILE_SIZE
        img = builder(bgen_pal)
        if img.size != (exp_w, exp_h):
            raise AssertionError(f"{pid}: expected {exp_w}x{exp_h}, got {img.width}x{img.height}")

        out_png = PIECES_DIR / f"{pid}.png"
        img.save(out_png)
        built_images[pid] = img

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

        max_cha = float(meta["maxChaPct"])
        assert yos_pct <= 0.5, f"{pid}: yellow+orange+straw={yos_pct:.2f}% exceeds 0.5% limit!"
        assert cha_pct <= max_cha, f"{pid}: aged-bronze cha={cha_pct:.2f}% exceeds {max_cha:.1f}% limit!"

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
            f"  [PASS] {pid:34s} {exp_w:3d}x{exp_h:<3d} ({meta['w']:2d}x{meta['h']:<2d}) | "
            f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} | "
            f"Y/O/S={yos_pct:4.2f}% cha={cha_pct:4.2f}% | pv=0 av=0 pb=0"
        )

    verify_wave_c_connections(built_images)
    render_qa_sheet_2x(manifest_items, built_images, QA_SHEET_PATH)

    manifest_doc = {
        "schema": "oprn-ogv2-pilot-manifest/1",
        "packId": "sp-ogv2-bgen-wave-c",
        "title": "Steampunk Wave C — Industrial Boiler Complex, Viaduct Station, Gatehouse, Perimeter & Pipe Manifold (17 Modules)",
        "version": "1.0.0",
        "theme": "steampunk-city",
        "pilotOnly": True,
        "palette": PALETTE_REL,
        "piecesDir": "pieces",
        "qaSheet": "qa/qa-sheet-wave-c.png",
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
