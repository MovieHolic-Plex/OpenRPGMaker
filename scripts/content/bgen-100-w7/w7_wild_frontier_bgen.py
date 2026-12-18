#!/usr/bin/env python3
"""Wave-7 Wild Frontier Modular Building Kit (`wild-frontier-bgen-v1`).

Authors 46 crisp 16px-grid 3/4 architectural parts strictly locked to
`harness/building-gen/palettes/fable-city.json` (`pv=0, av=0, pb=0`) inspired by
Hateno / Hyrule / Akkala frontier architecture, and assembles 8 multi-topology
M / L / XL landmarks in `tiledata/wild-frontier/bgen-v1/`:
  1. `wf-bgen-hateno-windmill-farmhouse` (`asymmetric_tower_l`, L 11x9)
  2. `wf-bgen-frontier-horse-stable-inn` (`canopy_annex`, L 12x9)
  3. `wf-bgen-sheikah-research-observatory` (`asymmetric_tower_l`, L 11x9)
  4. `wf-bgen-akkala-citadel-watchkeep` (`terrace_acropolis`, XL 15x10)
  5. `wf-bgen-woodland-hunter-guildhall` (`courtyard_u`, L 12x9)
  6. `wf-bgen-village-dye-armory-shop` (`arcade_hall`, M 9x7)
  7. `wf-bgen-goddess-spring-cloister` (`cloister_quad`, L 11x9)
  8. `wf-bgen-canyon-trading-post` (`cruciform_portico`, M 9x7)
"""
from __future__ import annotations

import json
import math
import shutil
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
BGEN_ROOT = REPO_ROOT / "harness" / "building-gen"
if str(BGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(BGEN_ROOT))

from building_gen.assemble import load_and_assemble_kit
from building_gen.palette import TILE_SIZE, LoadedPalette, load_palette, verify_part_image

PALETTE_REL = "../../../harness/building-gen/palettes/fable-city.json"
PALETTE_PATH = BGEN_ROOT / "palettes" / "fable-city.json"
OUT_ROOT = REPO_ROOT / "tiledata" / "wild-frontier" / "bgen-v1"
PARTS_DIR = OUT_ROOT / "parts"

RGB = tuple[int, int, int]


def _hash2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class Canvas:
    """Deterministic RGBA pixel buffer locked 100% to `fable-city.json` ramps."""

    def __init__(self, w_tiles: int, h_tiles: int, pal: LoadedPalette) -> None:
        self.tw = w_tiles
        self.th = h_tiles
        self.w = w_tiles * TILE_SIZE
        self.h = h_tiles * TILE_SIZE
        self.pal = pal
        self.ramps = pal.ramps
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def c(self, ramp: str, idx: int) -> RGB:
        cols = self.ramps[ramp]
        return cols[max(0, min(len(cols) - 1, idx))]

    def px(self, x: int, y: int, rgb: RGB | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if rgb is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = (rgb[0], rgb[1], rgb[2], 255)

    def rect(self, x0: int, y0: int, x1: int, y1: int, rgb: RGB | None) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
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

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


# ---------------------------------------------------------------------------
# Frontier Material Shaders (Mossy Thatch, Blue Slate, Half-Timber, Akkala Stone)
# ---------------------------------------------------------------------------


def paint_mossy_thatch_field(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 13,
    shade_bias: int = 0,
) -> None:
    """Paint layered Hateno golden reed-thatch bundles with organic mossy patches."""
    sw = cv.ramps["straw"]
    yl = cv.ramps["yellow"]
    ch = cv.ramps["cha"]
    ms = cv.ramps["moss"]
    fl = cv.ramps["foliage"]
    span_h = max(1, y1 - y0)

    for y in range(y0, y1 + 1):
        ry = y - y0
        tier = ry // 5
        ty = ry % 5
        stag = (tier % 2) * 2
        v_frac = ry / span_h
        for x in range(x0, x1 + 1):
            gx = x + stag
            bx = gx // 4
            lx = gx % 4
            h = _hash2(bx, tier, seed)
            moss_cluster = ((_hash2(x // 5, y // 4, seed + 7) % 11) in (0, 1)) and (ry < 11 or (h % 5 == 0))

            if moss_cluster:
                if shade_bias < 0:
                    col = ms[1] if ty == 4 else (ms[2] if lx == 0 else ms[3])
                elif shade_bias > 0:
                    col = ms[3] if ty == 4 else (fl[4] if ty == 0 else ms[4])
                else:
                    col = ms[2] if (ty == 4 or lx == 0) else (ms[4] if ty in (0, 1) else ms[3])
                cv.px(x, y, col)
                continue

            if shade_bias < 0:
                hi, mid, lo, cut = sw[3], sw[2], sw[1], ch[2]
            elif shade_bias > 0:
                hi, mid, lo, cut = yl[5], sw[5], sw[4], sw[2]
            else:
                if v_frac < 0.34:
                    hi, mid, lo, cut = sw[5], sw[4], sw[3], sw[2]
                elif v_frac < 0.72:
                    hi, mid, lo, cut = sw[4], sw[3], sw[2], sw[1]
                else:
                    hi, mid, lo, cut = sw[3], sw[2], ch[4], sw[1]

            if ty == 4:
                col = cut if lx in (0, 3) else lo
            elif lx == 0:
                col = lo if (y % 2 == 0) else mid
            elif ty == 0:
                col = hi if (h % 3 != 0) else mid
            elif ty in (1, 2):
                col = hi if (lx == 1 and h % 4 == 0) else mid
            else:
                col = mid if lx in (1, 2) else lo
            cv.px(x, y, col)


def paint_thatch_ridge_and_eaves(cv: Canvas, x0: int, x1: int, ridge_y: int = 5, eave_y: int = 43) -> None:
    """Paint lashed cedar ridge logs + thick overhanging reed-bundle eaves & oak rafters."""
    cd = cv.ramps["cedar"]
    wd = cv.ramps["wood"]
    sw = cv.ramps["straw"]
    ms = cv.ramps["moss"]

    for x in range(x0, x1 + 1):
        lash = (x % 6) in (1, 2)
        cv.px(x, ridge_y, sw[5] if lash else cd[5])
        cv.px(x, ridge_y + 1, sw[4] if lash else cd[4])
        cv.px(x, ridge_y + 2, ms[3] if (x % 7 == 0) else wd[3])

    for x in range(x0, x1 + 1):
        rafter = (x % 4) in (1, 2)
        cv.px(x, eave_y, sw[4] if (x % 2 == 0) else sw[3])
        cv.px(x, eave_y + 1, sw[2] if (x % 3 == 0) else sw[3])
        cv.px(x, eave_y + 2, cd[5] if rafter else wd[3])
        cv.px(x, eave_y + 3, cd[3] if rafter else wd[2])
        if eave_y + 4 < cv.h:
            cv.px(x, eave_y + 4, wd[2] if rafter else wd[1])


def paint_frontier_slate_field(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 23,
    shade_bias: int = 0,
) -> None:
    """Paint weathered Hyrule/Hateno blue-slate shingles with subtle mossy patina."""
    tl = cv.ramps["tile"]
    kw = cv.ramps["kawara"]
    bl = cv.ramps["blue"]
    ms = cv.ramps["moss"]
    span_h = max(1, y1 - y0)

    for y in range(y0, y1 + 1):
        ry = y - y0
        course = ry // 4
        cy = ry % 4
        stag = (course % 2) * 2
        v_frac = ry / span_h
        for x in range(x0, x1 + 1):
            gx = x + stag
            tx = gx % 4
            h = _hash2(gx // 4, course, seed)
            moss_dot = (h % 19 == 0) and cy in (1, 2)

            if moss_dot:
                cv.px(x, y, ms[2 if shade_bias < 0 else 3])
                continue

            if shade_bias < 0:
                hi, body, seam = tl[3], kw[2], tl[1]
            elif shade_bias > 0:
                hi, body, seam = tl[6], tl[4], tl[2]
            else:
                if v_frac < 0.32:
                    hi = tl[5] if (h % 3 != 0) else bl[4]
                    body = tl[4] if (h % 2 == 0) else kw[4]
                elif v_frac < 0.72:
                    hi = tl[4] if (h % 3 != 0) else bl[3]
                    body = tl[3] if (h % 2 == 0) else kw[3]
                else:
                    hi = tl[3]
                    body = tl[2] if (h % 2 == 0) else kw[2]
                seam = tl[1] if (h % 2 == 0) else kw[1]

            if cy == 3 or tx == 0:
                col = seam
            elif cy == 0:
                col = hi
            else:
                col = body
            cv.px(x, y, col)


def paint_slate_ridge_and_eaves(cv: Canvas, x0: int, x1: int, ridge_y: int = 5, eave_y: int = 43) -> None:
    """Paint terracotta-and-stone ridge crest + heavy cedar fascia eaves."""
    rt = cv.ramps["rooftile"]
    cd = cv.ramps["cedar"]
    wd = cv.ramps["wood"]
    st = cv.ramps["stone"]

    for x in range(x0, x1 + 1):
        jnt = (x % 4) == 0
        cv.px(x, ridge_y, st[5] if jnt else rt[5])
        cv.px(x, ridge_y + 1, st[4] if jnt else rt[4])
        cv.px(x, ridge_y + 2, rt[2])

    for x in range(x0, x1 + 1):
        rafter = (x % 4) in (1, 2)
        cv.px(x, eave_y, st[5] if (x % 4 != 0) else st[3])
        cv.px(x, eave_y + 1, cd[5] if rafter else cd[3])
        cv.px(x, eave_y + 2, cd[4] if rafter else wd[3])
        cv.px(x, eave_y + 3, wd[3] if rafter else wd[2])
        if eave_y + 4 < cv.h:
            cv.px(x, eave_y + 4, wd[2] if rafter else wd[1])


def _diag_thatch_px(cv: Canvas, x: int, y: int) -> RGB:
    """Seamless 4w (`64px`) `╱╲` diagonal mossy golden-thatch shader (P4 `L_left > L_right + 25`)."""
    sw = cv.ramps["straw"]
    yl = cv.ramps["yellow"]
    cd = cv.ramps["cedar"]
    wd = cv.ramps["wood"]
    ms = cv.ramps["moss"]

    if x in (0, 1):
        return cd[5] if x == 1 else cd[3]
    if x in (62, 63):
        return wd[2] if x == 62 else wd[1]
    if 30 <= x <= 33:
        lash = (y % 4) == 0
        if x in (30, 31):
            return sw[5] if lash else cd[5]
        return cd[3] if x == 32 else wd[2]

    dx = int(round(abs(x - 31.5)))
    d = y - int(round(dx * 0.72))
    c_mod = d % 4
    sx = (x + ((d // 4) % 2) * 2) % 4
    is_moss = ((x + y * 3) % 23 == 0) and (8 < x < 55)

    if x < 30:
        if is_moss:
            return ms[4]
        if c_mod == 0:
            return sw[3] if sx == 0 else sw[4]
        if c_mod == 3:
            return yl[5] if sx in (1, 2) else sw[5]
        return sw[5] if sx != 0 else sw[4]
    else:
        if is_moss:
            return ms[2]
        if c_mod == 0:
            return sw[0] if sx == 0 else sw[1]
        if c_mod == 3:
            return sw[2] if sx in (1, 2) else sw[1]
        return sw[2] if sx != 0 else sw[1]


def _diag_slate_px(cv: Canvas, x: int, y: int) -> RGB:
    """Seamless 4w (`64px`) `╱╲` diagonal blue-slate shader (P4 `L_left > L_right + 30`)."""
    tl = cv.ramps["tile"]
    bl = cv.ramps["blue"]
    kw = cv.ramps["kawara"]
    rt = cv.ramps["rooftile"]
    st = cv.ramps["stone"]

    if x in (0, 1):
        return st[5] if x == 1 else st[3]
    if x in (62, 63):
        return st[2] if x == 62 else tl[1]
    if 30 <= x <= 33:
        jnt = (y % 4) == 0
        if x in (30, 31):
            return st[5] if jnt else rt[5]
        return rt[3] if x == 32 else tl[1]

    dx = int(round(abs(x - 31.5)))
    d = y - int(round(dx * 0.72))
    c_mod = d % 4
    sx = (x + ((d // 4) % 2) * 2) % 4

    if x < 30:
        if c_mod == 0 or sx == 0:
            return tl[3]
        if c_mod == 3:
            return tl[6] if sx == 1 else tl[5]
        return tl[5] if c_mod == 1 else bl[4]
    else:
        if c_mod == 0 or sx == 0:
            return tl[0]
        if c_mod == 3:
            return tl[2] if sx in (1, 2) else kw[2]
        return kw[2] if c_mod == 1 else tl[1]


def paint_timber_plaster_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 31,
    left_post: bool = False,
    right_post: bool = False,
    diag_brace: bool = False,
) -> None:
    """Paint Hateno warm cream plaster + heavy oak timber beams + grounded fieldstone sill (`botLum <= 62`)."""
    cr = cv.ramps["cream"]
    kn = cv.ramps["kinari"]
    cd = cv.ramps["cedar"]
    wd = cv.ramps["wood"]
    st = cv.ramps["stone"]
    pv = cv.ramps["pavement"]
    ms = cv.ramps["moss"]

    plinth_y0 = y1 - 4
    for y in range(y0, plinth_y0):
        for x in range(x0, x1 + 1):
            h = _hash2(x // 2, y // 2, seed)
            if y == y0:
                col = wd[2]
            elif y in (y0 + 1, y0 + 2):
                col = cd[4] if y == y0 + 1 else wd[3]
            elif y in (y0 + 14, y0 + 15):
                col = cd[5] if y == y0 + 14 else wd[3]
            else:
                col = cr[5] if (h % 5 != 0) else (kn[4] if h % 2 == 0 else cr[4])
            cv.px(x, y, col)

    if diag_brace:
        for y in range(y0 + 3, plinth_y0):
            bx = x0 + 2 + ((y - (y0 + 3)) * max(1, (x1 - x0 - 4))) // max(1, (plinth_y0 - y0 - 4))
            cv.px(bx, y, cd[4])
            cv.px(min(x1, bx + 1), y, wd[3])

    if left_post:
        for y in range(y0, plinth_y0):
            cv.px(x0, y, wd[2])
            cv.px(x0 + 1, y, cd[5])
            cv.px(x0 + 2, y, cd[4])
            cv.px(x0 + 3, y, wd[3])
    if right_post:
        for y in range(y0, plinth_y0):
            cv.px(x1 - 3, y, cd[4])
            cv.px(x1 - 2, y, cd[3])
            cv.px(x1 - 1, y, wd[2])
            cv.px(x1, y, wd[1])

    # Grounded mossy fieldstone sill (`y = plinth_y0 .. y1`, bottom 2px L ~ 46 <= 95)
    for x in range(x0, x1 + 1):
        jnt = ((x + seed) % 6) == 0
        mossy = ((x + seed) % 7) == 2
        cv.px(x, plinth_y0, cd[4] if not jnt else wd[3])
        cv.px(x, plinth_y0 + 1, st[4] if not jnt else st[2])
        cv.px(x, plinth_y0 + 2, ms[2] if mossy else (st[2] if not jnt else st[1]))
        cv.px(x, plinth_y0 + 3, pv[1] if not jnt else st[0])
        cv.px(x, plinth_y0 + 4, st[0] if (x % 2 == 0) else pv[0])


def paint_akkala_cobble_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 47,
    quoin_left: bool = False,
    quoin_right: bool = False,
) -> None:
    """Paint Akkala citadel dressed cobble & autumn-warmed ashlar masonry + dark basalt plinth."""
    st = cv.ramps["stone"]
    fg = cv.ramps["flagstone"]
    pv = cv.ramps["pavement"]
    br = cv.ramps["brick"]
    ms = cv.ramps["moss"]

    plinth_y0 = y1 - 4
    for y in range(y0, plinth_y0):
        ry = y - y0
        course = ry // 5
        cy = ry % 5
        stag = (course % 2) * 4
        for x in range(x0, x1 + 1):
            gx = x + stag
            bx = gx // 8
            lx = gx % 8
            h = _hash2(bx, course, seed)
            warm = (h % 6) == 0
            mossy = (h % 11) == 0 and ry > 12

            if y == y0:
                col = pv[1]
            elif cy == 4 or lx == 0:
                col = pv[2] if not mossy else ms[2]
            elif cy == 0:
                col = br[5] if warm else (st[5] if h % 2 == 0 else fg[4])
            else:
                col = br[4] if warm else (ms[3] if mossy else (st[3] if (h + x) % 3 != 0 else fg[3]))
            cv.px(x, y, col)

    if quoin_left:
        for y in range(y0 + 1, plinth_y0):
            wide = ((y - y0) // 5) % 2 == 0
            qw = 4 if wide else 3
            for dx in range(qw):
                cv.px(x0 + dx, y, pv[1] if dx == 0 else (st[5] if dx == 1 else st[4]))
    if quoin_right:
        for y in range(y0 + 1, plinth_y0):
            wide = ((y - y0) // 5) % 2 == 0
            qw = 4 if wide else 3
            for dx in range(qw):
                cv.px(x1 - dx, y, pv[1] if dx == 0 else (st[2] if dx == 1 else st[3]))

    for x in range(x0, x1 + 1):
        jnt = ((x + 3) % 8) == 0
        cv.px(x, plinth_y0, br[4] if (x % 4 != 0) else br[2])
        cv.px(x, plinth_y0 + 1, st[3] if not jnt else st[1])
        cv.px(x, plinth_y0 + 2, pv[2] if not jnt else pv[1])
        cv.px(x, plinth_y0 + 3, pv[1] if not jnt else st[0])
        cv.px(x, plinth_y0 + 4, st[0] if (x % 2 == 0) else pv[0])


def paint_c6_portal_threshold(cv: Canvas, door_x0: int, door_x1: int) -> None:
    """Guarantee P8 grounded dark outer jambs (`botLum <= 72`) AND bright C6 threshold (`L >= 95` across doorway)."""
    st = cv.ramps["stone"]
    pv = cv.ramps["pavement"]
    fg = cv.ramps["flagstone"]
    y1 = cv.h - 1
    for x in range(0, cv.w):
        if door_x0 <= x <= door_x1:
            cv.px(x, y1 - 3, st[5])
            cv.px(x, y1 - 2, fg[4])
            cv.px(x, y1 - 1, st[3])
            cv.px(x, y1, st[2])
        else:
            cv.px(x, y1 - 1, pv[0])
            cv.px(x, y1, st[0])


# ---------------------------------------------------------------------------
# 38 Modular Frontier Architectural Parts (`wf_*`)
# ---------------------------------------------------------------------------


def build_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    wh = pal.ramps["white"]
    cr = pal.ramps["cream"]
    st = pal.ramps["stone"]
    fg = pal.ramps["flagstone"]
    pv = pal.ramps["pavement"]
    cd = pal.ramps["cedar"]
    wd = pal.ramps["wood"]
    fw = pal.ramps["floorwood"]
    sw = pal.ramps["straw"]
    ms = pal.ramps["moss"]
    fl = pal.ramps["foliage"]
    tl = pal.ramps["tile"]
    bl = pal.ramps["blue"]
    te = pal.ramps["teal"]
    gl = pal.ramps["glass"]
    rd = pal.ramps["red"]
    mp = pal.ramps["maple"]
    br = pal.ramps["brick"]
    og = pal.ramps["orange"]
    yl = pal.ramps["yellow"]
    sl = pal.ramps["steel"]
    kr = pal.ramps["kuro"]
    rt = pal.ramps["rooftile"]

    # 1-4. Mossy Golden-Thatch 3/4 Hip Roof (`wf_roof_thatch_l/mA/mB/r`)
    cv = Canvas(2, 3, pal)
    paint_mossy_thatch_field(cv, 0, 8, 31, 42, seed=11)
    paint_thatch_ridge_and_eaves(cv, 0, 31, ridge_y=5, eave_y=43)
    for y in range(5, 43):
        xa = max(0, int(round(22 - (y - 5) * (22.0 / 14.0)))) if y < 19 else 0
        hip_x = int(round(22 - (y - 5) * (20.0 / 38.0)))
        for x in range(xa, min(32, hip_x + 2)):
            if x < hip_x:
                if x == xa:
                    cv.px(x, y, cd[4])
                elif x == xa + 1:
                    cv.px(x, y, sw[5] if (y % 3 != 0) else cd[5])
                else:
                    cv.px(x, y, yl[5] if ((x + y) % 5 == 0) else sw[4])
            elif abs(x - hip_x) <= 1 and y >= 7:
                cv.px(x, y, cd[5] if x == hip_x else wd[3])
        for x in range(0, xa):
            cv.px(x, y, None)
    out.append((
        {"id": "wf_roof_thatch_l", "name": "하테노 이끼 황금초가 3/4 우진각지붕 좌측", "role": "roof_left", "w": 2, "h": 3, "projection": "hip_34", "minSideEavePx": 22},
        cv.to_image(),
    ))

    cv = Canvas(1, 3, pal)
    paint_mossy_thatch_field(cv, 0, 8, 15, 42, seed=17)
    paint_thatch_ridge_and_eaves(cv, 0, 15, ridge_y=5, eave_y=43)
    out.append(({"id": "wf_roof_thatch_mA", "name": "하테노 이끼 황금초가 지붕 중앙 A", "role": "roof_mid", "w": 1, "h": 3}, cv.to_image()))

    cv = Canvas(1, 3, pal)
    paint_mossy_thatch_field(cv, 0, 8, 15, 42, seed=29)
    paint_thatch_ridge_and_eaves(cv, 0, 15, ridge_y=5, eave_y=43)
    # Wooden attic breather dormer + dried frontier herb bundle
    for x in range(3, 13):
        ry = 20 + abs(x - 7) // 2
        cv.px(x, ry, cd[5])
        cv.px(x, ry + 1, wd[3])
    cv.rect(4, 24, 11, 32, cd[4])
    for ly in (26, 28, 30):
        cv.hline(5, 10, ly, wd[1])
    cv.hline(3, 12, 32, cd[5])
    out.append(({"id": "wf_roof_thatch_mB", "name": "하테노 다락 환기창 초가지붕 중앙 B", "role": "roof_mid", "w": 1, "h": 3}, cv.to_image()))

    cv = Canvas(2, 3, pal)
    paint_mossy_thatch_field(cv, 0, 8, 31, 42, seed=19)
    paint_thatch_ridge_and_eaves(cv, 0, 31, ridge_y=5, eave_y=43)
    for y in range(5, 43):
        xb = min(31, int(round(9 + (y - 5) * (22.0 / 14.0)))) if y < 19 else 31
        hip_x = int(round(9 + (y - 5) * (20.0 / 38.0)))
        for x in range(max(0, hip_x - 1), xb + 1):
            if x > hip_x:
                if x == xb:
                    cv.px(x, y, wd[1])
                elif x == xb - 1:
                    cv.px(x, y, wd[3])
                else:
                    cv.px(x, y, sw[2] if ((x + y) % 4 != 0) else sw[1])
            elif abs(x - hip_x) <= 1 and y >= 7:
                cv.px(x, y, cd[4] if x == hip_x else wd[2])
        for x in range(xb + 1, 32):
            cv.px(x, y, None)
    out.append((
        {"id": "wf_roof_thatch_r", "name": "하테노 이끼 황금초가 3/4 우진각지붕 우측", "role": "roof_right", "w": 2, "h": 3, "projection": "hip_34", "minSideEavePx": 22},
        cv.to_image(),
    ))

    # 5-8. Frontier Blue-Slate 3/4 Hip Roof (`wf_roof_slate_l/mA/mB/r`)
    cv = Canvas(2, 3, pal)
    paint_frontier_slate_field(cv, 0, 8, 31, 42, seed=31)
    paint_slate_ridge_and_eaves(cv, 0, 31, ridge_y=5, eave_y=43)
    for y in range(5, 43):
        xa = max(0, int(round(22 - (y - 5) * (22.0 / 14.0)))) if y < 19 else 0
        hip_x = int(round(22 - (y - 5) * (20.0 / 38.0)))
        for x in range(xa, min(32, hip_x + 2)):
            if x < hip_x:
                if x in (xa, xa + 1):
                    cv.px(x, y, st[5] if x == xa + 1 else st[3])
                else:
                    cv.px(x, y, tl[5] if ((x + y) % 4 != 0) else tl[4])
            elif abs(x - hip_x) <= 1 and y >= 7:
                cv.px(x, y, st[5] if x == hip_x else st[3])
        for x in range(0, xa):
            cv.px(x, y, None)
    out.append((
        {"id": "wf_roof_slate_l", "name": "변경 청슬레이트 3/4 우진각지붕 좌측", "role": "roof_left", "w": 2, "h": 3, "projection": "hip_34", "minSideEavePx": 22},
        cv.to_image(),
    ))

    cv = Canvas(1, 3, pal)
    paint_frontier_slate_field(cv, 0, 8, 15, 42, seed=37)
    paint_slate_ridge_and_eaves(cv, 0, 15, ridge_y=5, eave_y=43)
    out.append(({"id": "wf_roof_slate_mA", "name": "변경 청슬레이트 지붕 중앙 A", "role": "roof_mid", "w": 1, "h": 3}, cv.to_image()))

    cv = Canvas(1, 3, pal)
    paint_frontier_slate_field(cv, 0, 8, 15, 42, seed=41)
    paint_slate_ridge_and_eaves(cv, 0, 15, ridge_y=5, eave_y=43)
    # Sheikah bronze-framed cyan skylight dormer
    cv.rect(3, 19, 12, 31, cd[4])
    cv.rect(4, 20, 11, 30, gl[2])
    cv.rect(5, 21, 10, 29, te[4])
    cv.vline(6, 21, 28, gl[6])
    cv.hline(4, 11, 25, cd[5])
    out.append(({"id": "wf_roof_slate_mB", "name": "시카 청록 채광창 청슬레이트 지붕 중앙 B", "role": "roof_mid", "w": 1, "h": 3}, cv.to_image()))

    cv = Canvas(2, 3, pal)
    paint_frontier_slate_field(cv, 0, 8, 31, 42, seed=43)
    paint_slate_ridge_and_eaves(cv, 0, 31, ridge_y=5, eave_y=43)
    for y in range(5, 43):
        xb = min(31, int(round(9 + (y - 5) * (22.0 / 14.0)))) if y < 19 else 31
        hip_x = int(round(9 + (y - 5) * (20.0 / 38.0)))
        for x in range(max(0, hip_x - 1), xb + 1):
            if x > hip_x:
                if x in (xb - 1, xb):
                    cv.px(x, y, st[2] if x == xb - 1 else tl[1])
                else:
                    cv.px(x, y, tl[2] if ((x + y) % 4 != 0) else tl[1])
            elif abs(x - hip_x) <= 1 and y >= 7:
                cv.px(x, y, st[4] if x == hip_x else st[2])
        for x in range(xb + 1, 32):
            cv.px(x, y, None)
    out.append((
        {"id": "wf_roof_slate_r", "name": "변경 청슬레이트 3/4 우진각지붕 우측", "role": "roof_right", "w": 2, "h": 3, "projection": "hip_34", "minSideEavePx": 22},
        cv.to_image(),
    ))

    # 9-12. Cross-Gables (`wf_gable_valley_4w`, `wf_gable_valley_1h_4w`, `wf_gable_slope_4w`, `wf_gable_front_4w`)
    cv = Canvas(4, 2, pal)
    for y in range(32):
        half_span = int(round(4 + (y / 31.0) * 30.0))
        xl, xr = max(0, 31 - half_span), min(63, 32 + half_span)
        for x in range(xl, xr + 1):
            if x in (xl, xl + 1) and y < 28:
                cv.px(x, y, cd[5] if x == xl + 1 else wd[3])
            elif x in (xr - 1, xr) and y < 28:
                cv.px(x, y, wd[2] if x == xr - 1 else wd[1])
            else:
                cv.px(x, y, _diag_thatch_px(cv, x, y))
    out.append(({"id": "wf_gable_valley_4w", "name": "하테노 4칸 초가 박공 골지붕 연결", "role": "gable_valley", "w": 4, "h": 2}, cv.to_image()))

    cv = Canvas(4, 1, pal)
    for y in range(16):
        half_span = int(round(4 + (y / 15.0) * 29.0))
        xl, xr = max(0, 31 - half_span), min(63, 32 + half_span)
        for x in range(xl, xr + 1):
            if x in (xl, xl + 1) and y < 14:
                cv.px(x, y, cd[5] if x == xl + 1 else wd[3])
            elif x in (xr - 1, xr) and y < 14:
                cv.px(x, y, wd[2] if x == xr - 1 else wd[1])
            else:
                cv.px(x, y, _diag_thatch_px(cv, x, y))
    out.append(({"id": "wf_gable_valley_1h_4w", "name": "하테노 4칸 단층 박공 골지붕 연결", "role": "gable_valley", "w": 4, "h": 1}, cv.to_image()))

    cv = Canvas(4, 1, pal)
    for y in range(16):
        for x in range(64):
            cv.px(x, y, _diag_thatch_px(cv, x, y))
    out.append(({"id": "wf_gable_slope_4w", "name": "하테노 4칸 초가 박공 사면", "role": "gable_slope", "w": 4, "h": 1}, cv.to_image()))

    cv = Canvas(4, 2, pal)
    for y in range(26):
        for x in range(64):
            cv.px(x, y, _diag_thatch_px(cv, x, y))
    for y in range(3, 26):
        hw = int(round(((y - 3) / 22.0) * 29.0))
        xl, xr = 31 - hw, 32 + hw
        for x in range(xl, xr + 1):
            de = min(x - xl, xr - x)
            if de in (0, 1):
                col = cd[5] if (de == 0 and x < 32) else (cd[4] if x < 32 else wd[3])
            elif de == 2:
                col = wd[2]
            elif x in (20, 21, 42, 43) or y in (14, 15):
                col = cd[4]
            else:
                col = cr[5] if ((x + y) % 5 != 0) else cr[4]
            cv.px(x, y, col)
    # Attic hayloft/wind crest window in pediment center
    cv.rect(27, 10, 36, 22, wd[3])
    cv.rect(28, 11, 35, 21, yl[4])
    cv.vline(31, 11, 21, cd[5])
    cv.hline(28, 35, 16, cd[5])
    # Full-width 100% opaque oak architrave tie-beam (y=26..31, guarantees C5 porch_column connection)
    for x in range(64):
        peg = (x % 6) in (2, 3)
        cv.px(x, 26, cd[6])
        cv.px(x, 27, yl[4] if peg else cd[5])
        cv.px(x, 28, cd[4])
        cv.px(x, 29, wd[3])
        cv.px(x, 30, cd[4])
        cv.px(x, 31, wd[2])
    out.append(({"id": "wf_gable_front_4w", "name": "하테노 반목조 박공 정면 페디먼트", "role": "gable_front", "w": 4, "h": 2}, cv.to_image()))

    # 13-15. Blue-Slate Cross-Gables (`wf_gable_valley_slate_4w`, `wf_gable_valley_slate_1h_4w`, `wf_gable_front_slate_4w`)
    cv = Canvas(4, 2, pal)
    for y in range(32):
        half_span = int(round(4 + (y / 31.0) * 30.0))
        xl, xr = max(0, 31 - half_span), min(63, 32 + half_span)
        for x in range(xl, xr + 1):
            if x in (xl, xl + 1) and y < 28:
                cv.px(x, y, st[5] if x == xl + 1 else st[3])
            elif x in (xr - 1, xr) and y < 28:
                cv.px(x, y, st[2] if x == xr - 1 else tl[1])
            else:
                cv.px(x, y, _diag_slate_px(cv, x, y))
    out.append(({"id": "wf_gable_valley_slate_4w", "name": "아칼라 4칸 청슬레이트 박공 골지붕", "role": "gable_valley", "w": 4, "h": 2}, cv.to_image()))

    cv = Canvas(4, 1, pal)
    for y in range(16):
        half_span = int(round(4 + (y / 15.0) * 29.0))
        xl, xr = max(0, 31 - half_span), min(63, 32 + half_span)
        for x in range(xl, xr + 1):
            if x in (xl, xl + 1) and y < 14:
                cv.px(x, y, st[5] if x == xl + 1 else st[3])
            elif x in (xr - 1, xr) and y < 14:
                cv.px(x, y, st[2] if x == xr - 1 else tl[1])
            else:
                cv.px(x, y, _diag_slate_px(cv, x, y))
    out.append(({"id": "wf_gable_valley_slate_1h_4w", "name": "아칼라 4칸 단층 청슬레이트 박공 골지붕", "role": "gable_valley", "w": 4, "h": 1}, cv.to_image()))

    cv = Canvas(4, 2, pal)
    for y in range(26):
        for x in range(64):
            cv.px(x, y, _diag_slate_px(cv, x, y))
    for y in range(3, 26):
        hw = int(round(((y - 3) / 22.0) * 29.0))
        xl, xr = 31 - hw, 32 + hw
        for x in range(xl, xr + 1):
            de = min(x - xl, xr - x)
            if de in (0, 1):
                col = st[5] if x < 32 else st[3]
            elif de == 2:
                col = br[4]
            else:
                col = st[4] if ((x + y) % 5 != 0) else fg[3]
            cv.px(x, y, col)
    # Glowing Sheikah cyan eye/oculus medallion in stone pediment
    for y in range(10, 22):
        for x in range(26, 38):
            r = math.hypot(x - 31.5, y - 16.0)
            if r <= 5.5:
                cv.px(x, y, yl[4] if r >= 4.2 else (wh[6] if r <= 1.6 else te[5]))
    for x in range(64):
        dent = (x % 4) in (1, 2)
        cv.px(x, 26, st[6])
        cv.px(x, 27, br[4] if dent else st[4])
        cv.px(x, 28, st[5])
        cv.px(x, 29, st[3])
        cv.px(x, 30, cd[4])
        cv.px(x, 31, st[2])
    out.append(({"id": "wf_gable_front_slate_4w", "name": "시카·아칼라 석조 청슬레이트 박공 정면", "role": "gable_front", "w": 4, "h": 2}, cv.to_image()))

    # 16-19. Cream Plaster + Timber-Beam Walls (`wf_wall_timber_l/mA/mB/r`, 1x2, grounded=True)
    cv = Canvas(1, 2, pal)
    paint_timber_plaster_wall(cv, 0, 0, 15, 31, seed=51, left_post=True)
    out.append(({"id": "wf_wall_timber_l", "name": "하테노 회벽·참나무 목골 외벽 좌측", "role": "wall_left", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_timber_plaster_wall(cv, 0, 0, 15, 31, seed=53)
    cv.vline(0, 2, 26, cd[4])
    cv.vline(15, 2, 26, wd[3])
    out.append(({"id": "wf_wall_timber_mA", "name": "하테노 회벽·참나무 목골 외벽 중앙 A", "role": "wall_mid", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_timber_plaster_wall(cv, 0, 0, 15, 31, seed=59, diag_brace=True)
    # Warm iron frontier lantern sconce
    cv.rect(6, 9, 9, 15, sl[2])
    cv.rect(7, 10, 8, 14, yl[5])
    out.append(({"id": "wf_wall_timber_mB", "name": "하테노 사선 버팀목·등불 외벽 중앙 B", "role": "wall_mid", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_timber_plaster_wall(cv, 0, 0, 15, 31, seed=61, right_post=True)
    out.append(({"id": "wf_wall_timber_r", "name": "하테노 회벽·참나무 목골 외벽 우측", "role": "wall_right", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    # 20-23. Akkala Cobble & Fortress Walls (`wf_wall_stone_l/mA/mB/r`, 1x2, grounded=True)
    cv = Canvas(1, 2, pal)
    paint_akkala_cobble_wall(cv, 0, 0, 15, 31, seed=67, quoin_left=True)
    out.append(({"id": "wf_wall_stone_l", "name": "아칼라 다듬돌 성채 석벽 좌측", "role": "wall_left", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_akkala_cobble_wall(cv, 0, 0, 15, 31, seed=71)
    out.append(({"id": "wf_wall_stone_mA", "name": "아칼라 다듬돌 성채 석벽 중앙 A", "role": "wall_mid", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_akkala_cobble_wall(cv, 0, 0, 15, 31, seed=73)
    # Crimson Akkala banner crest + iron brazier torch
    cv.rect(5, 5, 10, 18, mp[4])
    cv.vline(7, 7, 15, yl[5])
    cv.vline(8, 7, 15, og[4])
    out.append(({"id": "wf_wall_stone_mB", "name": "아칼라 붉은 단풍 문장 석벽 중앙 B", "role": "wall_mid", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_akkala_cobble_wall(cv, 0, 0, 15, 31, seed=79, quoin_right=True)
    out.append(({"id": "wf_wall_stone_r", "name": "아칼라 다듬돌 성채 석벽 우측", "role": "wall_right", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    # 24-25. Frontier Windows (`wf_win_sheikah_lattice` & `wf_win_wood_shutter`, 1x2)
    cv = Canvas(1, 2, pal)
    for y in range(4, 25):
        for x in range(3, 13):
            if y < 9:
                if math.hypot(x - 7.5, 9 - y) > 4.8:
                    continue
                cv.px(x, y, st[5] if math.hypot(x - 7.5, 9 - y) >= 3.4 else te[5])
            elif x in (3, 12):
                cv.px(x, y, st[5] if x == 3 else st[2])
            elif (x + y) % 4 == 0 or (x - y) % 4 == 0:
                cv.px(x, y, cd[4])
            else:
                cv.px(x, y, te[5] if x < 8 else gl[4])
    cv.rect(2, 25, 13, 27, st[5])
    cv.hline(2, 13, 27, pv[1])
    out.append(({"id": "wf_win_sheikah_lattice", "name": "시카 고대 청록 격자 아치창", "role": "window", "w": 1, "h": 2}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    # Left & right open cedar shutters + warm glowing panes + flowerbox
    cv.rect(1, 6, 3, 22, cd[4])
    cv.rect(12, 6, 14, 22, cd[3])
    for sy in range(8, 21, 3):
        cv.hline(1, 3, sy, wd[2])
        cv.hline(12, 14, sy, wd[1])
    cv.rect(4, 5, 11, 22, cd[5])
    cv.rect(5, 6, 10, 21, gl[3])
    cv.rect(5, 15, 10, 21, yl[4])
    cv.px(6, 8, gl[6])
    cv.vline(7, 6, 21, cd[5])
    cv.hline(5, 10, 13, cd[5])
    # Flowerbox
    cv.rect(3, 22, 12, 25, wd[3])
    for fx in range(3, 13):
        cv.px(fx, 21, fl[4 if fx % 2 == 0 else 5])
        if fx % 3 == 0:
            cv.px(fx, 20, rd[4])
        elif fx % 3 == 1:
            cv.px(fx, 20, yl[5])
    out.append(({"id": "wf_win_wood_shutter", "name": "하테노 원목 덧창·화분 창문", "role": "window", "w": 1, "h": 2}, cv.to_image()))

    # 26. wf_portal_oak_grand_4w (4x3 = 64x48, grand_portal, grounded=True)
    cv = Canvas(4, 3, pal)
    paint_timber_plaster_wall(cv, 0, 0, 63, 47, seed=83, left_post=True, right_post=True)
    # Textless carved oak signboard plaque (x=16..47, y=3..10)
    cv.rect(16, 3, 47, 10, wd[2])
    cv.rect(17, 4, 46, 9, cd[5])
    cv.rect(18, 5, 45, 8, fw[1])
    cv.hline(26, 37, 6, yl[5])
    # Monumental arched oak & stone surround (center 31.5, arch spring y=26, radius=16)
    for y in range(12, 44):
        for x in range(14, 50):
            if y < 26:
                r = math.hypot(x - 31.5, 26 - y)
                if r > 17.0:
                    continue
                if r >= 14.0:
                    cv.px(x, y, st[5] if x < 32 else st[3])
                elif r >= 12.2:
                    cv.px(x, y, cd[5] if x < 32 else wd[3])
                else:
                    cv.px(x, y, yl[5] if (abs(x - 31.5) < 1.2 or y == 24) else yl[3])
            else:
                if x in (14, 15, 48, 49):
                    cv.px(x, y, st[4] if x < 32 else st[2])
                elif x in (31, 32):
                    cv.px(x, y, wd[1])
                elif y in (30, 38):
                    cv.px(x, y, sl[4] if (x % 4 == 0) else sl[2])
                else:
                    cv.px(x, y, cd[4] if (x % 4 != 0) else wd[3])
    for lx in (7, 53):
        cv.rect(lx, 24, lx + 3, 30, sl[2])
        cv.rect(lx + 1, 25, lx + 2, 29, yl[5])
    paint_c6_portal_threshold(cv, 15, 48)
    out.append(({"id": "wf_portal_oak_grand_4w", "name": "하테노 참나무 아치 대문", "role": "grand_portal", "w": 4, "h": 3, "grounded": True}, cv.to_image()))

    # 27. wf_portal_citadel_4w (4x3 = 64x48, grand_portal, grounded=True)
    cv = Canvas(4, 3, pal)
    paint_akkala_cobble_wall(cv, 0, 0, 63, 47, seed=89, quoin_left=True, quoin_right=True)
    # Stone & bronze signboard plaque (x=16..47, y=3..10)
    cv.rect(16, 3, 47, 10, og[3])
    cv.rect(17, 4, 46, 9, pv[0])
    cv.hline(25, 38, 6, te[5])
    # Flanking crimson Akkala banners (x=6..11, x=52..57)
    for bx0 in (6, 52):
        cv.rect(bx0, 14, bx0 + 5, 34, mp[4])
        cv.hline(bx0, bx0 + 5, 14, yl[5])
        cv.vline(bx0 + 2, 17, 31, yl[4])
    # Monumental Citadel & Sheikah Archway (x=14..49, y=12..44)
    for y in range(12, 44):
        for x in range(14, 50):
            if y < 25:
                r = math.hypot(x - 31.5, 25 - y)
                if r > 17.0:
                    continue
                if r >= 13.8:
                    cv.px(x, y, br[5] if (x < 32 and int(r) % 2 == 0) else st[4])
                else:
                    cv.px(x, y, te[5] if r <= 4.0 else (gl[4] if (x + y) % 3 == 0 else pv[1]))
            else:
                if x in (14, 15, 48, 49):
                    cv.px(x, y, st[5] if x < 32 else st[2])
                elif x in (31, 32):
                    cv.px(x, y, sl[1])
                elif y in (29, 36, 41):
                    cv.px(x, y, yl[4] if (x % 5 == 0) else sl[3])
                else:
                    cv.px(x, y, wd[3] if x < 31 else wd[2])
    paint_c6_portal_threshold(cv, 15, 48)
    out.append(({"id": "wf_portal_citadel_4w", "name": "아칼라·시카 성채 아치 대문", "role": "grand_portal", "w": 4, "h": 3, "grounded": True}, cv.to_image()))

    # 28. wf_canopy_stable_4w (4x3 = 64x48, canopy_portal, grounded=True)
    cv = Canvas(4, 3, pal)
    paint_timber_plaster_wall(cv, 0, 0, 63, 47, seed=97, left_post=True, right_post=True)
    # Signboard plaque with horseshoe/crest motif (x=16..47, y=2..9)
    cv.rect(16, 2, 47, 9, wd[2])
    cv.rect(17, 3, 46, 8, cd[5])
    cv.rect(18, 4, 45, 7, fw[1])
    cv.hline(27, 36, 5, yl[5])
    # Projecting 3/4 woven frontier canvas & timber awning canopy (x=2..61, y=11..22)
    for y in range(11, 23):
        inset = max(0, (16 - y) // 2) if y < 16 else 0
        for x in range(2 + inset, 62 - inset):
            stripe = ((x - 2) // 5) % 2 == 0
            if y == 11:
                col = cd[5]
            elif y >= 20:
                col = yl[5] if (x % 4 in (1, 2)) else rd[3]
            else:
                col = og[4] if (stripe and y < 16) else (rd[4] if stripe else cr[5])
            cv.px(x, y, col)
    # Double Dutch stable-inn doors & flanking supply windows + lanterns
    for wx0 in (6, 50):
        cv.rect(wx0, 25, wx0 + 7, 36, cd[4])
        cv.rect(wx0 + 1, 26, wx0 + 6, 35, yl[4])
        cv.hline(wx0, wx0 + 7, 36, cd[5])
    cv.rect(17, 23, 46, 44, cd[5])
    cv.rect(19, 25, 44, 44, cd[3])
    cv.vline(31, 25, 44, wd[1])
    cv.vline(32, 25, 44, cd[5])
    cv.rect(21, 27, 29, 33, yl[4])
    cv.rect(34, 27, 42, 33, yl[4])
    paint_c6_portal_threshold(cv, 15, 48)
    out.append(({"id": "wf_canopy_stable_4w", "name": "야생 초원 마구간·여관 차양 대문", "role": "canopy_portal", "w": 4, "h": 3, "grounded": True}, cv.to_image()))

    # 29. wf_portal_canyon_3w (3x2 = 48x32, portal, grounded=True)
    cv = Canvas(3, 2, pal)
    paint_timber_plaster_wall(cv, 0, 0, 47, 31, seed=101, left_post=True, right_post=True)
    cv.rect(9, 1, 38, 7, wd[2])
    cv.rect(10, 2, 37, 6, fw[1])
    cv.hline(17, 30, 4, yl[5])
    cv.rect(10, 9, 37, 28, cd[5])
    cv.rect(12, 11, 35, 28, cd[3])
    cv.vline(23, 11, 28, wd[1])
    cv.vline(24, 11, 28, cd[5])
    cv.rect(14, 13, 21, 18, yl[4])
    cv.rect(26, 13, 33, 18, yl[4])
    paint_c6_portal_threshold(cv, 10, 37)
    out.append(({"id": "wf_portal_canyon_3w", "name": "개척지 3칸 목조 상점·교역소 정문", "role": "portal", "w": 3, "h": 2, "grounded": True}, cv.to_image()))

    # 30. wf_arcade_dyeshop_3w (3x2 = 48x32, arcade_bay, grounded=True: Hateno Dye Vats & Hanging Dyed Banners)
    cv = Canvas(3, 2, pal)
    paint_timber_plaster_wall(cv, 0, 0, 47, 7, seed=103)
    cv.hline(0, 47, 6, cd[5])
    cv.hline(0, 47, 7, wd[2])
    cv.rect(5, 8, 42, 27, wd[1])
    # Hanging colorful Hateno dyed cloth swatches (crimson, cobalt, saffron, sheikah-teal)
    for idx_b, (bx0, col_hi, col_lo) in enumerate((
        (8, rd[4], rd[3]),
        (17, bl[4], bl[3]),
        (26, yl[5], og[4]),
        (35, te[5], te[3]),
    )):
        cv.rect(bx0, 9, bx0 + 5, 19 + (idx_b % 2), col_hi)
        cv.hline(bx0, bx0 + 5, 19 + (idx_b % 2), col_lo)
    # Stone dye vats & wooden counter in foreground
    cv.rect(8, 22, 39, 27, cd[4])
    cv.hline(8, 39, 22, cd[6])
    cv.rect(11, 19, 17, 22, st[3])
    cv.hline(12, 16, 19, bl[4])
    cv.rect(30, 19, 36, 22, st[3])
    cv.hline(31, 35, 19, rd[4])
    # Flanking oak arcade posts + grounded cobble plinth
    for px0 in (0, 43):
        cv.rect(px0, 8, px0 + 4, 27, cd[5] if px0 == 0 else cd[4])
        cv.vline(px0 + 4 if px0 == 0 else px0, 8, 27, wd[2])
    cv.rect(0, 28, 47, 29, st[2])
    cv.rect(0, 30, 47, 30, pv[1])
    cv.rect(0, 31, 47, 31, st[0])
    out.append(({"id": "wf_arcade_dyeshop_3w", "name": "하테노 염색천·물감통 개방 아케이드", "role": "arcade_bay", "w": 3, "h": 2, "grounded": True}, cv.to_image()))

    # 31. wf_arcade_armory_3w (3x2 = 48x32, arcade_bay, grounded=True: Frontier Armory & Horse-Tack Arcade)
    cv = Canvas(3, 2, pal)
    paint_timber_plaster_wall(cv, 0, 0, 47, 7, seed=107)
    cv.hline(0, 47, 6, cd[5])
    cv.hline(0, 47, 7, wd[2])
    cv.rect(5, 8, 42, 27, wd[1])
    # Glowing forge hearth + displayed Hylian shield & steel blades + hay/tack counter
    cv.rect(10, 11, 22, 21, st[3])
    cv.rect(12, 13, 20, 20, og[4])
    cv.rect(14, 15, 18, 20, yl[5])
    # Shield & weapon rack on right back wall
    cv.rect(28, 11, 35, 19, bl[3])
    cv.rect(29, 12, 34, 18, sl[5])
    cv.rect(30, 13, 33, 17, rd[4])
    cv.vline(38, 10, 20, sl[6])
    # Timber counter & anvil
    cv.rect(7, 22, 40, 27, cd[4])
    cv.hline(7, 40, 22, sw[4])
    cv.rect(22, 19, 28, 21, sl[4])
    for px0 in (0, 43):
        cv.rect(px0, 8, px0 + 4, 27, cd[5] if px0 == 0 else cd[4])
    cv.rect(0, 28, 47, 29, st[2])
    cv.rect(0, 30, 47, 30, pv[1])
    cv.rect(0, 31, 47, 31, st[0])
    out.append(({"id": "wf_arcade_armory_3w", "name": "개척지 무구·마구간 공방 개방 아케이드", "role": "arcade_bay", "w": 3, "h": 2, "grounded": True}, cv.to_image()))

    # 32. wf_piloti_cloister_3w (3x2 = 48x32, piloti_bay, grounded=True: Sacred Stone Dual-Arch Colonnade)
    cv = Canvas(3, 2, pal)
    paint_akkala_cobble_wall(cv, 0, 0, 47, 10, seed=109)
    cv.hline(0, 47, 9, st[5])
    cv.hline(0, 47, 10, pv[1])
    # 3 mossy carved stone piers (x=0..5, 21..26, 42..47); 2 open ground arches (x=6..20 & 27..41 -> 30px >= 16px transparent at y=31!)
    for y in range(11, 32):
        for x in range(48):
            in_a1 = 6 <= x <= 20
            in_a2 = 27 <= x <= 41
            if in_a1 or in_a2:
                cx_a = 13.0 if in_a1 else 34.0
                arch_y = 18.0 - 6.5 * math.sqrt(max(0.0, 1.0 - ((x - cx_a) / 7.5) ** 2))
                if y <= arch_y:
                    cv.px(x, y, st[5] if y >= arch_y - 1.3 else st[3])
                continue
            if y >= 28:
                cv.px(x, y, ms[3] if y == 28 else (st[2] if y == 29 else (pv[1] if y == 30 else st[0])))
            else:
                cv.px(x, y, st[5] if (x % 6 == 1) else (st[4] if (x % 3 != 0) else fg[3]))
    out.append(({"id": "wf_piloti_cloister_3w", "name": "여신의 샘 석조 쌍아치 열주 회랑", "role": "piloti_bay", "w": 3, "h": 2, "grounded": True}, cv.to_image()))

    # 33. wf_tower_windmill_top_4w (4x4 = 64x64, tower_top, pavilion_34, minSideEavePx=12)
    cv = Canvas(4, 4, pal)
    # A. Lower cylindrical timber-belted stone shaft (`x=8..55` -> matches `wf_tower_shaft_4w` 100%, w_shaft=48 at y=49..63)
    for y in range(29, 64):
        for x in range(8, 56):
            dx = x - 31.5
            u = (dx / 23.5 + 1.0) * 0.5
            sag = int(round(8.0 * math.sqrt(max(0.0, 1.0 - min(1.0, abs(dx) / 23.5) ** 2))))
            yc = y - sag
            if y in (29, 30):
                col = wd[1]
            elif y in (42, 43, 55, 56):
                col = cd[5] if u < 0.55 else wd[3]
            elif yc % 6 == 0:
                col = pv[2]
            elif u < 0.30:
                col = st[5]
            elif u < 0.68:
                col = st[4]
            else:
                col = st[2]
            cv.px(x, y, col)
    for wx0 in (18, 41):
        cv.rect(wx0, 46, wx0 + 4, 53, cd[4])
        cv.rect(wx0 + 1, 47, wx0 + 3, 52, yl[4])
    # B. Overhanging 3/4 Octagonal Thatch & Cedar Pavilion Roof (`x=2..61` -> w_roof=60, side eaves y=12..28 = 17px >= 12px!)
    for y in range(6, 29):
        inset = max(0, (12 - y) * 2) if y < 12 else 0
        xl, xr = 2 + inset, 61 - inset
        for x in range(xl, xr + 1):
            if y <= 8:
                col = cd[5] if x < 32 else cd[3]
            elif y >= 27:
                col = cd[5] if y == 27 else wd[2]
            elif x in (xl, xl + 1):
                col = cd[5]
            elif x in (xr - 1, xr):
                col = wd[2]
            else:
                mossy = ((x + y * 2) % 17 == 0) and y < 22
                if mossy:
                    col = ms[4 if x < 32 else 2]
                elif x < 20:
                    col = yl[5] if (y % 4 == 0) else sw[5]
                elif x > 44:
                    col = sw[2] if (y % 4 != 0) else sw[1]
                else:
                    col = sw[4] if ((x + y) % 3 != 0) else sw[3]
            cv.px(x, y, col)
    # C. Bold Hateno 4-Blade Timber & Cream-Canvas Windmill Sails (strictly within x=3..60, y=1..47 so shaft_y=49 width stays 48px!)
    for arm_dx, arm_dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        for step in range(2, 22):
            bx = int(round(31.5 + arm_dx * step * 1.18))
            by = int(round(24.0 + arm_dy * step * 1.05))
            if 3 <= bx <= 59 and 1 <= by <= 46:
                cv.rect(bx, by, bx + 1, by + 1, wd[2])
                cv.px(bx, by, cd[5])
            if step >= 5:
                for w_off in range(2, 7):
                    sx = bx + (-arm_dy) * w_off
                    sy = by + arm_dx * w_off
                    if 3 <= sx <= 60 and 1 <= sy <= 47:
                        is_rib = (step % 4 == 0) or (w_off == 6)
                        cv.px(sx, sy, cd[4] if is_rib else (wh[6] if w_off % 2 == 0 else cr[5]))
    # Windmill iron-bound oak hub
    cv.rect(27, 20, 36, 28, wd[1])
    cv.rect(28, 21, 35, 27, og[4])
    cv.rect(30, 22, 33, 26, yl[5])
    out.append((
        {"id": "wf_tower_windmill_top_4w", "name": "하테노 4익 목제 풍차 망루 상부", "role": "tower_top", "w": 4, "h": 4, "projection": "pavilion_34", "minSideEavePx": 12},
        cv.to_image(),
    ))

    # 33b. wf_tower_watchkeep_top_4w (4x4 = 64x64, tower_top, pavilion_34, minSideEavePx=12: Akkala Citadel Watchtower Crown)
    cv = Canvas(4, 4, pal)
    # Lower stone watchtower drum (`x=8..55` -> w_shaft=48 at y=49..63)
    for y in range(29, 64):
        for x in range(8, 56):
            dx = x - 31.5
            u = (dx / 23.5 + 1.0) * 0.5
            sag = int(round(8.0 * math.sqrt(max(0.0, 1.0 - min(1.0, abs(dx) / 23.5) ** 2))))
            yc = y - sag
            if y in (29, 30):
                col = pv[1]
            elif y in (41, 42):
                col = br[4] if u < 0.6 else br[2]
            elif yc % 6 == 0:
                col = pv[2]
            elif u < 0.30:
                col = st[5]
            elif u < 0.68:
                col = st[4]
            else:
                col = st[2]
            cv.px(x, y, col)
    # Crimson Akkala banner & arrow slits on upper drum
    cv.rect(28, 44, 35, 58, mp[4])
    cv.vline(31, 46, 56, yl[5])
    cv.vline(32, 46, 56, og[4])
    for wx0 in (17, 43):
        cv.rect(wx0, 46, wx0 + 3, 54, pv[0])
        cv.vline(wx0 + 1, 47, 53, yl[5])
    # Overhanging 3/4 Blue-Slate & Crenellated Stone Fortress Pavilion Roof (`x=2..61`, side eaves y=12..28 = 17px >= 12px!)
    for y in range(6, 29):
        inset = max(0, (12 - y) * 2) if y < 12 else 0
        xl, xr = 2 + inset, 61 - inset
        for x in range(xl, xr + 1):
            if y <= 8:
                col = rt[5] if x < 32 else rt[3]
            elif y >= 26:
                merlon = ((x - 2) // 4) % 2 == 0
                col = st[5] if (y == 26 and merlon) else (br[4] if y == 27 else pv[1])
            elif x in (xl, xl + 1):
                col = st[5]
            elif x in (xr - 1, xr):
                col = st[2]
            else:
                col = tl[5] if (x < 22 and (x + y) % 3 != 0) else (tl[2] if x > 42 else tl[4])
            cv.px(x, y, col)
    # Iron beacon spire & crimson Akkala battle pennant at apex (y=0..6)
    cv.vline(31, 0, 6, sl[5])
    cv.rect(32, 1, 43, 4, mp[4])
    cv.hline(32, 41, 2, yl[5])
    out.append((
        {"id": "wf_tower_watchkeep_top_4w", "name": "아칼라 성채 청슬레이트 감시 보루 상부", "role": "tower_top", "w": 4, "h": 4, "projection": "pavilion_34", "minSideEavePx": 12},
        cv.to_image(),
    ))

    # 34. wf_tower_sheikah_top_4w (4x4 = 64x64, tower_top, radial_34: Sheikah Blue-Slate Observatory Dome & Telescope)
    cv = Canvas(4, 4, pal)
    cx = 31.5
    R_shaft = 23.5  # x=8..55 -> w_shaft=48px at y=62
    for y in range(32, 64):
        for x in range(8, 56):
            dx = x - cx
            u = (dx / R_shaft + 1.0) * 0.5
            sag = int(round(11.0 * math.sqrt(max(0.0, 1.0 - min(1.0, abs(dx) / R_shaft) ** 2))))
            yc = y - sag
            if yc % 6 == 0:
                col = pv[2]
            elif u < 0.30:
                col = st[5]
            elif u < 0.68:
                col = st[4]
            else:
                col = st[2]
            cv.px(x, y, col)
    # Glowing cyan rune windows on drum
    for wcx in (19.0, 31.5, 44.0):
        for x in range(int(wcx - 2), int(wcx + 3)):
            sag = int(round(11.0 * math.sqrt(max(0.0, 1.0 - min(1.0, abs(x - cx) / R_shaft) ** 2))))
            for y in range(43 + sag, min(61, 50 + sag)):
                cv.px(x, y, te[5] if abs(x - wcx) < 1.5 else cd[4])
    # Overhanging 3/4 Blue-Slate & Cyan Constellation Dome (`R_dome=29.5` -> `x=2..61` = 60px, eave_sag=15px >= 12px!)
    R_dome = 29.5
    for y in range(3, 41):
        for x in range(2, 62):
            dx = x - cx
            if y <= 23:
                r_row = R_dome * math.sqrt(max(0.0, 1.0 - ((23.0 - y) / 20.0) ** 2))
                if abs(dx) > r_row:
                    continue
            else:
                if abs(dx) > R_dome:
                    continue
                y_lip = 23.0 + 15.0 * math.sqrt(max(0.0, 1.0 - (dx / R_dome) ** 2))
                if y > y_lip:
                    continue
                r_row = R_dome
            u = (dx / max(1.0, r_row) + 1.0) * 0.5
            in_slit = (-3.5 <= dx <= 3.5) and (8 <= y <= 32)
            if in_slit:
                col = cd[5] if abs(dx) >= 2.5 else (te[5] if y % 3 == 0 else gl[2])
            else:
                lon = math.asin(max(-1.0, min(1.0, dx / max(1.0, r_row))))
                rib = abs((lon * 3.6) % math.pi) < 0.20
                if rib:
                    col = bl[4] if u < 0.55 else bl[2]
                elif u < 0.32:
                    col = bl[5] if (y % 4 != 0) else gl[5]
                elif u < 0.65:
                    col = bl[4] if (y % 4 != 0) else bl[3]
                else:
                    col = bl[2] if u < 0.85 else bl[1]
            cv.px(x, y, col)
    # Blue-flame Sheikah spire finial
    cv.vline(31, 0, 4, te[5])
    cv.vline(32, 0, 4, gl[6])
    cv.hline(29, 34, 2, te[4])
    out.append((
        {"id": "wf_tower_sheikah_top_4w", "name": "시카 고대 청록 천체관측 돔 상부", "role": "tower_top", "w": 4, "h": 4, "projection": "radial_34"},
        cv.to_image(),
    ))

    # 35-36. Tower Shaft & Grounded Battered Tower Base (`wf_tower_shaft_4w`, `wf_tower_base_4w`)
    cv = Canvas(4, 2, pal)
    for y in range(32):
        for x in range(8, 56):
            dx = x - 31.5
            u = (dx / 23.5 + 1.0) * 0.5
            sag = int(round(8.0 * math.sqrt(max(0.0, 1.0 - min(1.0, abs(dx) / 23.5) ** 2))))
            yc = y - sag
            if y in (0, 1):
                col = cd[5] if u < 0.6 else wd[3]
            elif yc % 6 == 0:
                col = pv[2]
            elif u < 0.30:
                col = st[5]
            elif u < 0.68:
                col = st[4]
            else:
                col = st[2]
            cv.px(x, y, col)
    for wcx in (20.0, 43.0):
        for x in range(int(wcx - 2), int(wcx + 3)):
            sag = int(round(8.0 * math.sqrt(max(0.0, 1.0 - min(1.0, abs(x - 31.5) / 23.5) ** 2))))
            for y in range(7 + sag, min(29, 16 + sag)):
                cv.px(x, y, cd[4] if abs(x - wcx) >= 1.5 else yl[4])
    out.append(({"id": "wf_tower_shaft_4w", "name": "변경 원통형 석조·목골 탑신", "role": "tower_shaft", "w": 4, "h": 2}, cv.to_image()))

    cv = Canvas(4, 2, pal)
    for x in range(6, 58):
        dx = x - 31.5
        nx = dx / 25.5
        if abs(nx) > 1.0:
            continue
        u = (nx + 1.0) * 0.5
        y_bot = int(round(21.0 + 10.0 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        for y in range(0, min(32, y_bot + 1)):
            if abs(dx) > 23.5 and y < 10:
                continue
            if y >= y_bot - 2:
                col = st[0] if y == y_bot else pv[1]
            elif y >= y_bot - 5:
                col = ms[2] if ((x + y) % 5 == 0) else (st[2] if u < 0.6 else pv[2])
            elif y == y_bot - 6:
                col = cd[4] if u < 0.6 else wd[3]
            else:
                col = st[4] if u < 0.55 else (st[3] if u < 0.8 else st[2])
            cv.px(x, y, col)
    out.append((
        {
            "id": "wf_tower_base_4w",
            "name": "변경 원통형 이끼 성석 탑 기단",
            "role": "tower_base",
            "w": 4,
            "h": 2,
            "projection": "radial_34",
            "minEllipseSagPx": 8,
            "minEllipseRatio": 0.28,
            "grounded": True,
        },
        cv.to_image(),
    ))

    # 37-39. Terrace Stairs & Akkala Retaining Bastion Wall (`wf_terrace_stair_4w`, `wf_terrace_stair_6w`, `wf_terrace_wall_2w`)
    cv = Canvas(4, 1, pal)
    for bx0, bx1 in ((0, 15), (48, 63)):
        cv.rect(bx0, 0, bx1, 2, st[5])
        cv.hline(bx0, bx1, 3, cd[4])
        for y in range(4, 16):
            for x in range(bx0, bx1 + 1):
                if y >= 13:
                    col = st[0] if y == 15 else (pv[1] if y == 14 else st[2])
                else:
                    col = ms[3] if ((x + y) % 7 == 0) else st[3]
                cv.px(x, y, col)
        cv.rect(bx0 + 5, 0, bx0 + 10, 3, cd[5])
    for y in range(16):
        sy = y % 4
        for x in range(16, 48):
            if x in (16, 47):
                col = st[5] if x == 16 else st[3]
            elif y >= 14:
                col = st[2] if y == 14 else pv[1]
            else:
                col = st[6] if sy == 0 else (st[5] if sy in (1, 2) else fg[3])
            cv.px(x, y, col)
    out.append(({"id": "wf_terrace_stair_4w", "name": "변경 다듬돌 4칸 전면 계단", "role": "terrace_stair", "w": 4, "h": 1, "grounded": True}, cv.to_image()))

    cv = Canvas(6, 2, pal)
    for bx0, bx1 in ((0, 15), (80, 95)):
        cv.rect(bx0, 0, bx1, 2, st[5])
        cv.hline(bx0, bx1, 3, br[4])
        for y in range(4, 32):
            for x in range(bx0, bx1 + 1):
                if y >= 28:
                    col = pv[0] if y == 31 else (st[0] if y == 30 else pv[1])
                else:
                    h = _hash2(x // 5, y // 5, 113)
                    col = mp[4] if (h % 9 == 0) else (st[3] if y % 5 != 0 else pv[2])
                cv.px(x, y, col)
        cv.rect(bx0 + 5, 0, bx0 + 10, 4, yl[4])
    for y in range(32):
        sy = y % 4
        for x in range(16, 80):
            in_runner = 42 <= x <= 53
            if x in (16, 17, 78, 79):
                col = st[5] if x < 48 else st[3]
            elif y >= 30:
                col = st[1] if y == 30 else pv[1]
            elif in_runner:
                col = yl[5] if x in (42, 53) else (mp[4] if sy < 2 else mp[3])
            else:
                col = st[6] if sy == 0 else (st[5] if sy in (1, 2) else fg[3])
            cv.px(x, y, col)
    out.append(({"id": "wf_terrace_stair_6w", "name": "아칼라 성채 붉은단풍 석축 중앙 대계단", "role": "terrace_stair", "w": 6, "h": 2, "grounded": True}, cv.to_image()))

    cv = Canvas(2, 2, pal)
    # 100% vertically contiguous parapet + battered Akkala stone retaining wall (`y=0..31` opaque -> 0px C8 gap!)
    cv.rect(0, 0, 31, 2, st[5])
    cv.hline(0, 31, 3, br[4])
    cv.rect(0, 4, 31, 7, st[4])
    for bx in range(3, 29, 6):
        cv.rect(bx, 4, bx + 2, 6, pv[2])
    for y in range(8, 32):
        for x in range(32):
            if y == 8:
                col = br[5] if (x % 4 != 0) else br[3]
            elif y >= 28:
                col = st[0] if y == 31 else (pv[1] if y == 30 else pv[2])
            else:
                c_row = (y - 9) // 5
                cy_r = (y - 9) % 5
                stag = (c_row % 2) * 8
                v_j = ((x + stag) % 16) == 0
                if cy_r == 4 or v_j:
                    col = pv[1]
                elif (c_row + x // 8) % 5 == 0:
                    col = mp[4] if cy_r == 0 else br[4]
                else:
                    col = st[4] if cy_r == 0 else (st[3] if (x + y) % 4 != 0 else ms[3])
            cv.px(x, y, col)
    out.append(({"id": "wf_terrace_wall_2w", "name": "아칼라 단풍 성벽 축대 옹벽", "role": "wall_fence", "w": 2, "h": 2, "grounded": True}, cv.to_image()))

    # 40-44. Timber Skybridge, Unbroken Oak Porch Column, Topdown Chimney, Frontier Crown & Goddess Spring Addon
    cv = Canvas(4, 3, pal)
    paint_mossy_thatch_field(cv, 0, 3, 63, 10, seed=127)
    paint_thatch_ridge_and_eaves(cv, 0, 63, ridge_y=2, eave_y=10)
    cv.rect(0, 14, 63, 25, cd[4])
    for gx in range(4, 60, 10):
        cv.rect(gx, 15, gx + 5, 22, wd[1])
        cv.hline(gx, gx + 5, 19, cd[5])
    cv.hline(0, 63, 26, cd[6])
    cv.hline(0, 63, 27, wd[3])
    # Timber truss arch underside leaving clear `x=10..53` (`44px >= 24px`) transparent ground breezeway at y=47 (P6)
    for y in range(28, 48):
        for x in range(64):
            dx = abs(x - 31.5)
            arch_h = 47.0 - 15.0 * math.sqrt(max(0.0, 1.0 - min(1.0, dx / 23.0) ** 2))
            if dx >= 23.0 or y <= arch_h:
                cv.px(x, y, cd[5] if abs(y - arch_h) <= 1.4 else wd[2])
    out.append(({"id": "wf_skybridge_timber_4w", "name": "개척지 목조 트러스 구름다리", "role": "skybridge", "w": 4, "h": 3}, cv.to_image()))

    cv = Canvas(1, 3, pal)
    # Continuous unbroken carved oak column spanning y=0..47 along x=5..10 (minShaftPx=48, P10 + C5)
    cv.rect(3, 0, 12, 2, cd[6])
    cv.hline(3, 12, 3, wd[3])
    cv.rect(4, 4, 11, 5, cd[5])
    for y in range(6, 42):
        band = y in (18, 30)
        cv.px(5, y, sl[4] if band else wd[2])
        cv.px(6, y, sl[5] if band else cd[6])
        cv.px(7, y, sl[5] if band else cd[5])
        cv.px(8, y, sl[4] if band else cd[4])
        cv.px(9, y, sl[3] if band else wd[3])
        cv.px(10, y, sl[2] if band else wd[2])
    cv.rect(4, 42, 11, 44, st[5])
    cv.rect(3, 45, 12, 47, st[3])
    out.append(({"id": "wf_porch_col_oak_3h", "name": "하테노 전고 참나무 통기둥", "role": "porch_column", "w": 1, "h": 3, "minShaftPx": 48}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    # Top-down stone chimney (`maxL >= 210 >= 95` rim + `minL <= 22 <= 50` dark flue well -> P9)
    for y in range(1, 8):
        for x in range(2, 14):
            if 5 <= x <= 10 and 3 <= y <= 5:
                cv.px(x, y, kr[0])
            elif y in (1, 2) or x == 2:
                cv.px(x, y, wh[6])
            else:
                cv.px(x, y, st[4] if x < 9 else st[2])
    cv.hline(3, 12, 8, pv[1])
    for y in range(9, 30):
        for x in range(3, 13):
            ry = (y - 9) % 4
            stag = (((y - 9) // 4) % 2) * 3
            joint = (ry == 3) or ((x + stag) % 5 == 0)
            if x == 3:
                cv.px(x, y, st[5])
            elif x == 12:
                cv.px(x, y, pv[1])
            else:
                cv.px(x, y, pv[2] if joint else (st[4] if x < 8 else st[3]))
    cv.hline(2, 13, 30, pv[1])
    out.append(({"id": "wf_chimney_stone", "name": "하테노 다듬돌 굴뚝", "role": "chimney_topdown", "w": 1, "h": 2}, cv.to_image()))

    cv = Canvas(3, 2, pal)
    # Timber roof bell-cupola & crimson frontier pennant banner crown
    cv.rect(14, 24, 33, 31, cd[4])
    cv.hline(13, 34, 23, cd[6])
    cv.hline(14, 33, 31, wd[2])
    cv.vline(17, 13, 23, cd[5])
    cv.vline(30, 13, 23, wd[3])
    # Bronze frontier bell inside cupola
    cv.rect(22, 16, 25, 21, yl[5])
    cv.hline(21, 26, 21, og[4])
    for y in range(7, 14):
        hw = 4 + (y - 7) * 2
        cv.hline(23 - hw, 24 + hw, y, cd[5] if y < 10 else sw[4])
    # Mast & waving crimson-gold frontier pennant
    cv.vline(23, 0, 7, sl[5])
    cv.rect(24, 1, 35, 5, mp[4])
    cv.hline(24, 33, 2, yl[5])
    out.append(({"id": "wf_crown_frontier_banner_3w", "name": "개척지 종루·진홍 깃발 지붕 크라운", "role": "crown", "w": 3, "h": 2}, cv.to_image()))

    cv = Canvas(3, 2, pal)
    # Sacred 3x2 Paved Cloister Courtyard + Centered Goddess Statue & Luminous Cyan Spring Basin (grounded=True)
    for y in range(32):
        for x in range(48):
            if y >= 29:
                col = st[0] if y == 31 else (pv[1] if y == 30 else ms[2])
            elif (x % 8 == 0) or (y % 6 == 0):
                col = ms[3] if ((x + y) % 3 == 0) else pv[2]
            else:
                col = fg[4] if ((x // 8 + y // 6) % 2 == 0) else st[3]
            cv.px(x, y, col)
    for y in range(15, 29):
        for x in range(7, 41):
            r = math.hypot((x - 23.5) / 16.5, (y - 22.0) / 6.8)
            if r <= 1.0:
                cv.px(x, y, st[5] if r >= 0.80 else (wh[6] if r < 0.20 else (te[5] if (x + y) % 2 == 0 else gl[5])))
    # Carved stone Goddess statue with wings & offering flowers centered at x=21..26
    cv.rect(21, 3, 26, 18, st[5])
    cv.rect(22, 1, 25, 4, wh[6])
    cv.rect(17, 7, 20, 13, st[4])
    cv.rect(27, 7, 30, 13, st[3])
    cv.px(19, 17, yl[5])
    cv.px(28, 17, te[5])
    out.append(({"id": "wf_addon_goddess_spring_3w", "name": "여신의 샘 3칸 석상·청록 성수 중정 제단", "role": "prop_addon", "w": 3, "h": 2, "grounded": True}, cv.to_image()))

    cv = Canvas(4, 2, pal)
    # Half-timber cream pediment with blue-slate outer slopes (for blue-slate frontier roofs!)
    for y in range(26):
        for x in range(64):
            cv.px(x, y, _diag_slate_px(cv, x, y))
    for y in range(3, 26):
        hw = int(round(((y - 3) / 22.0) * 29.0))
        xl, xr = 31 - hw, 32 + hw
        for x in range(xl, xr + 1):
            de = min(x - xl, xr - x)
            if de in (0, 1):
                col = cd[5] if (de == 0 and x < 32) else (cd[4] if x < 32 else wd[3])
            elif de == 2:
                col = wd[2]
            elif x in (20, 21, 42, 43) or y in (14, 15):
                col = cd[4]
            else:
                col = cr[5] if ((x + y) % 5 != 0) else cr[4]
            cv.px(x, y, col)
    cv.rect(27, 10, 36, 22, wd[3])
    cv.rect(28, 11, 35, 21, yl[4])
    cv.vline(31, 11, 21, cd[5])
    cv.hline(28, 35, 16, cd[5])
    for x in range(64):
        peg = (x % 6) in (2, 3)
        cv.px(x, 26, cd[6])
        cv.px(x, 27, yl[4] if peg else cd[5])
        cv.px(x, 28, cd[4])
        cv.px(x, 29, wd[3])
        cv.px(x, 30, cd[4])
        cv.px(x, 31, wd[2])
    out.append(({"id": "wf_gable_front_timber_slate_4w", "name": "변경 청슬레이트·반목조 박공 정면", "role": "gable_front", "w": 4, "h": 2}, cv.to_image()))

    return out


# ---------------------------------------------------------------------------
# 8 Multi-Topology Wild Frontier Modular Compounds (M / L / XL)
# ---------------------------------------------------------------------------


def build_compounds() -> list[dict[str, Any]]:
    return [
        # 1. wf-bgen-hateno-windmill-farmhouse (asymmetric_tower_l, L 11x9 = 99 cells)
        {
            "id": "wf-bgen-hateno-windmill-farmhouse",
            "name": "하테노 풍차 목조 농가 본채",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 11,
            "h": 9,
            "door": {"dx": 3, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "labels": {
                "ko": "하테노 풍차농가",
                "en": "HATENO WINDMILL FARM",
                "ja": "ハテノ風車農家",
                "zh": "哈特诺风车农舍",
            },
            "passableCells": [
                [0, 8], [1, 8], [6, 8],
                [3, 8], [4, 8],
            ],
            "tags": ["wild-frontier", "hateno", "windmill", "farmhouse", "timber"],
            "description": "이끼 낀 황금 초가지붕과 크림색 목골 회벽 본채 우측으로 4익 목제 풍차 망루가 비대칭 ㄱ자로 솟아오른 하테노 풍차 농가 본채",
            "stamps": [
                {"part": "wf_chimney_stone", "x": 1, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "wf_roof_thatch_l", "mids": ["wf_roof_thatch_mA", "wf_roof_thatch_mB"], "right": "wf_roof_thatch_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 8, "left": "wf_wall_timber_l", "mids": ["wf_wall_timber_mA", "wf_wall_timber_mB"], "right": "wf_wall_timber_r"},
                {"part": "wf_win_wood_shutter", "x": 1, "y": 4},
                {"part": "wf_win_wood_shutter", "x": 6, "y": 4},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 8, "left": "wf_wall_timber_l", "mids": ["wf_wall_timber_mB", "wf_wall_timber_mA"], "right": "wf_wall_timber_r"},
                {"part": "wf_win_wood_shutter", "x": 1, "y": 6},
                {"macro": "gable_wing", "x": 2, "y": 1, "valley": "wf_gable_valley_4w", "slope": "wf_gable_slope_4w", "slopeRows": 0, "front": "wf_gable_front_4w"},
                {"part": "wf_portal_oak_grand_4w", "x": 2, "y": 5},
                {"part": "wf_terrace_stair_4w", "x": 2, "y": 8},
                {"part": "wf_porch_col_oak_3h", "x": 2, "y": 5},
                {"part": "wf_porch_col_oak_3h", "x": 5, "y": 5},
                # Forward-projecting Hateno Wooden Windmill Tower (x=7..10, y=0..8)
                {"part": "wf_tower_base_4w", "x": 7, "y": 7},
                {"part": "wf_tower_shaft_4w", "x": 7, "y": 5},
                {"part": "wf_tower_shaft_4w", "x": 7, "y": 3},
                {"part": "wf_tower_windmill_top_4w", "x": 7, "y": 0},
            ],
        },
        # 2. wf-bgen-frontier-horse-stable-inn (canopy_annex, L 12x9 = 108 cells)
        {
            "id": "wf-bgen-frontier-horse-stable-inn",
            "name": "야생 초원 마구간·여행자 여관",
            "topology": "canopy_annex",
            "tier": "large",
            "w": 12,
            "h": 9,
            "door": {"dx": 3, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "labels": {
                "ko": "초원 마구간여관",
                "en": "FRONTIER STABLE INN",
                "ja": "草原馬宿",
                "zh": "旷野驿站马宿",
            },
            "passableCells": [
                [0, 8], [1, 8], [6, 8],
                [3, 8], [4, 8],
                [9, 8],
            ],
            "tags": ["wild-frontier", "stable", "inn", "horses", "canopy"],
            "description": "줄무늬 천막 캐노피 현관을 갖춘 2층 목조 여행자 여관 본관 옆으로 개방형 마구간·장구류 별채가 이어진 야생 초원 마구간 여관",
            "stamps": [
                {"part": "wf_chimney_stone", "x": 1, "y": 0},
                {"part": "wf_crown_frontier_banner_3w", "x": 3, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "wf_roof_thatch_l", "mids": ["wf_roof_thatch_mA", "wf_roof_thatch_mB"], "right": "wf_roof_thatch_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 8, "left": "wf_wall_timber_l", "mids": ["wf_wall_timber_mA", "wf_wall_timber_mB"], "right": "wf_wall_timber_r"},
                {"part": "wf_win_wood_shutter", "x": 1, "y": 4},
                {"part": "wf_win_wood_shutter", "x": 6, "y": 4},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 8, "left": "wf_wall_timber_l", "mids": ["wf_wall_timber_mB", "wf_wall_timber_mA"], "right": "wf_wall_timber_r"},
                {"part": "wf_win_wood_shutter", "x": 1, "y": 6},
                # Stepped-down Right Horse-Stall & Tack Annex (x=7..11, y=2..8)
                {"macro": "ridge_span", "x": 7, "y": 2, "w": 5, "left": "wf_roof_thatch_l", "mids": ["wf_roof_thatch_mA"], "right": "wf_roof_thatch_r"},
                {"macro": "wall_span", "x": 7, "y": 5, "w": 5, "left": "wf_wall_timber_l", "mids": ["wf_wall_timber_mB", "wf_wall_timber_mA"], "right": "wf_wall_timber_r"},
                {"part": "wf_wall_timber_l", "x": 7, "y": 7},
                {"part": "wf_arcade_armory_3w", "x": 8, "y": 7},
                {"part": "wf_wall_timber_r", "x": 11, "y": 7},
                # Projecting Stable-Inn Canopy Portal & Steps
                {"part": "wf_canopy_stable_4w", "x": 2, "y": 5},
                {"part": "wf_terrace_stair_4w", "x": 2, "y": 8},
            ],
        },
        # 3. wf-bgen-sheikah-research-observatory (asymmetric_tower_l, L 11x9 = 99 cells)
        {
            "id": "wf-bgen-sheikah-research-observatory",
            "name": "고대 청록 천체 연구소 탑",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 11,
            "h": 9,
            "door": {"dx": 6, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 6, "dy": 5, "w": 2, "h": 1},
            "labels": {
                "ko": "고대 천체연구소",
                "en": "ANCIENT TECH LAB",
                "ja": "古代天体研究所",
                "zh": "古代天体研究所",
            },
            "passableCells": [
                [4, 8], [9, 8], [10, 8],
                [6, 8], [7, 8],
            ],
            "tags": ["wild-frontier", "sheikah", "observatory", "laboratory", "tower"],
            "description": "푸른 불꽃이 타오르는 청슬레이트 원통형 천체 관측 돔 탑과 청록 격자창 석조 연구 본관이 결합된 고대 기술 천체 연구소",
            "stamps": [
                {"part": "wf_chimney_stone", "x": 9, "y": 0},
                {"macro": "ridge_span", "x": 3, "y": 1, "w": 8, "left": "wf_roof_slate_l", "mids": ["wf_roof_slate_mB", "wf_roof_slate_mA"], "right": "wf_roof_slate_r"},
                {"macro": "wall_span", "x": 3, "y": 4, "w": 8, "left": "wf_wall_stone_l", "mids": ["wf_wall_stone_mA", "wf_wall_stone_mB"], "right": "wf_wall_stone_r"},
                {"part": "wf_win_sheikah_lattice", "x": 4, "y": 4},
                {"part": "wf_win_sheikah_lattice", "x": 9, "y": 4},
                {"macro": "wall_span", "x": 3, "y": 6, "w": 8, "left": "wf_wall_stone_l", "mids": ["wf_wall_stone_mB", "wf_wall_stone_mA"], "right": "wf_wall_stone_r"},
                {"part": "wf_win_sheikah_lattice", "x": 9, "y": 6},
                {"macro": "gable_wing", "x": 5, "y": 1, "valley": "wf_gable_valley_slate_4w", "slopeRows": 0, "front": "wf_gable_front_slate_4w"},
                {"part": "wf_portal_citadel_4w", "x": 5, "y": 5},
                {"part": "wf_terrace_stair_4w", "x": 5, "y": 8},
                # Left Forward-Projecting Sheikah Observatory Dome Tower (x=0..3, y=0..8)
                {"part": "wf_tower_base_4w", "x": 0, "y": 7},
                {"part": "wf_tower_shaft_4w", "x": 0, "y": 5},
                {"part": "wf_tower_shaft_4w", "x": 0, "y": 3},
                {"part": "wf_tower_sheikah_top_4w", "x": 0, "y": 0},
            ],
        },
        # 4. wf-bgen-akkala-citadel-watchkeep (terrace_acropolis, XL 15x10 = 150 cells)
        {
            "id": "wf-bgen-akkala-citadel-watchkeep",
            "name": "붉은 단풍 석축 변경 성채 보루",
            "topology": "terrace_acropolis",
            "tier": "xlarge",
            "w": 15,
            "h": 10,
            "door": {"dx": 5, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 5, "w": 2, "h": 1},
            "labels": {
                "ko": "아칼라 변경성채",
                "en": "AKKALA WATCHKEEP",
                "ja": "アッカレ辺境城塞",
                "zh": "阿卡莱边塞堡垒",
            },
            "passableCells": [
                [4, 8], [5, 8], [6, 8], [7, 8],
                [4, 9], [5, 9], [6, 9], [7, 9],
            ],
            "tags": ["wild-frontier", "akkala", "citadel", "fortress", "terrace"],
            "description": "붉은 단풍빛 성석 옹벽 테라스와 중앙 대계단 위에 아치 성문 본채와 동측 감시 원통 보루가 우뚝 선 아칼라 변경 성채",
            "stamps": [
                {"part": "wf_chimney_stone", "x": 2, "y": 0},
                {"part": "wf_crown_frontier_banner_3w", "x": 5, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 12, "left": "wf_roof_slate_l", "mids": ["wf_roof_slate_mA", "wf_roof_slate_mB"], "right": "wf_roof_slate_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 12, "left": "wf_wall_stone_l", "mids": ["wf_wall_stone_mA", "wf_wall_stone_mB"], "right": "wf_wall_stone_r"},
                {"part": "wf_win_sheikah_lattice", "x": 1, "y": 4},
                {"part": "wf_win_sheikah_lattice", "x": 3, "y": 4},
                {"part": "wf_win_sheikah_lattice", "x": 9, "y": 4},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 12, "left": "wf_wall_stone_l", "mids": ["wf_wall_stone_mB", "wf_wall_stone_mA"], "right": "wf_wall_stone_r"},
                {"part": "wf_win_sheikah_lattice", "x": 1, "y": 6},
                {"part": "wf_win_sheikah_lattice", "x": 9, "y": 6},
                {"macro": "gable_wing", "x": 4, "y": 1, "valley": "wf_gable_valley_slate_4w", "slopeRows": 0, "front": "wf_gable_front_slate_4w"},
                {"part": "wf_portal_citadel_4w", "x": 4, "y": 5},
                # Lower Acropolis Bastion Retaining Walls & 6w Grand Staircase (y=8..9)
                {"part": "wf_terrace_wall_2w", "x": 0, "y": 8},
                {"part": "wf_terrace_wall_2w", "x": 2, "y": 8},
                {"part": "wf_terrace_stair_6w", "x": 3, "y": 8},
                {"part": "wf_terrace_wall_2w", "x": 9, "y": 8},
                # East Citadel Watchkeep Bastion Tower (x=11..14, y=0..9)
                {"part": "wf_tower_base_4w", "x": 11, "y": 8},
                {"part": "wf_tower_shaft_4w", "x": 11, "y": 6},
                {"part": "wf_tower_shaft_4w", "x": 11, "y": 4},
                {"part": "wf_tower_watchkeep_top_4w", "x": 11, "y": 0},
            ],
        },
        # 5. wf-bgen-woodland-hunter-guildhall (courtyard_u, L 12x9 = 108 cells)
        {
            "id": "wf-bgen-woodland-hunter-guildhall",
            "name": "대삼림 개척자 길드 회관",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 12,
            "h": 9,
            "door": {"dx": 5, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 4, "w": 2, "h": 1},
            "labels": {
                "ko": "개척자 길드회관",
                "en": "HUNTER GUILDHALL",
                "ja": "大森林開拓ギルド",
                "zh": "大森林开拓者公会",
            },
            "passableCells": [
                [4, 8], [5, 8], [6, 8], [7, 8],
                [5, 7], [6, 7],
            ],
            "tags": ["wild-frontier", "woodland", "guildhall", "hunter", "courtyard"],
            "description": "진홍 깃발 종루를 인 대삼림 목조 본관과 좌우로 돌출된 ㄷ자 사냥꾼 숙소 익랑이 앞마당 집결 중정을 감싸는 개척자 길드 회관",
            "stamps": [
                {"part": "wf_chimney_stone", "x": 2, "y": 0},
                {"part": "wf_chimney_stone", "x": 9, "y": 0},
                {"part": "wf_crown_frontier_banner_3w", "x": 4, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 12, "left": "wf_roof_thatch_l", "mids": ["wf_roof_thatch_mA", "wf_roof_thatch_mB"], "right": "wf_roof_thatch_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 12, "left": "wf_wall_timber_l", "mids": ["wf_wall_timber_mA", "wf_wall_timber_mB"], "right": "wf_wall_timber_r"},
                {"macro": "wall_span", "x": 0, "y": 5, "w": 12, "left": "wf_wall_timber_l", "mids": ["wf_wall_timber_mB", "wf_wall_timber_mA"], "right": "wf_wall_timber_r"},
                {"part": "wf_portal_oak_grand_4w", "x": 4, "y": 4},
                {"part": "wf_terrace_stair_4w", "x": 4, "y": 7},
                # West & East Projecting U-Courtyard Timber Wings (x=0..3 and x=8..11, y=2..8)
                {"macro": "gable_wing", "x": 0, "y": 2, "valley": "wf_gable_valley_4w", "slope": "wf_gable_slope_4w", "slopeRows": 1, "front": "wf_gable_front_4w"},
                {"macro": "wall_span", "x": 0, "y": 7, "w": 4, "left": "wf_wall_timber_l", "mids": ["wf_wall_timber_mA", "wf_wall_timber_mB"], "right": "wf_wall_timber_r"},
                {"part": "wf_win_wood_shutter", "x": 1, "y": 7},
                {"part": "wf_win_wood_shutter", "x": 2, "y": 7},
                {"macro": "gable_wing", "x": 8, "y": 2, "valley": "wf_gable_valley_4w", "slope": "wf_gable_slope_4w", "slopeRows": 1, "front": "wf_gable_front_4w"},
                {"macro": "wall_span", "x": 8, "y": 7, "w": 4, "left": "wf_wall_timber_l", "mids": ["wf_wall_timber_mB", "wf_wall_timber_mA"], "right": "wf_wall_timber_r"},
                {"part": "wf_win_wood_shutter", "x": 9, "y": 7},
                {"part": "wf_win_wood_shutter", "x": 10, "y": 7},
            ],
        },
        # 6. wf-bgen-village-dye-armory-shop (arcade_hall, M 9x7 = 63 cells)
        {
            "id": "wf-bgen-village-dye-armory-shop",
            "name": "염색·무구 장인 개방 상점",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "labels": {
                "ko": "염색·무구상점",
                "en": "DYE & ARMORY SHOP",
                "ja": "染物・武具商店",
                "zh": "染坊武具商店",
            },
            "passableCells": [
                [1, 6], [7, 6],
            ],
            "tags": ["wild-frontier", "hateno", "dye-shop", "armory", "arcade"],
            "description": "오색 염색천과 물감통이 걸린 좌측 염색 공방 아케이드와 방패·화덕이 보이는 우측 무구 아케이드가 열린 장인 상점",
            "stamps": [
                {"part": "wf_chimney_stone", "x": 1, "y": 0},
                {"part": "wf_crown_frontier_banner_3w", "x": 3, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 9, "left": "wf_roof_thatch_l", "mids": ["wf_roof_thatch_mB", "wf_roof_thatch_mA", "wf_roof_thatch_mB"], "right": "wf_roof_thatch_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 9, "left": "wf_wall_timber_l", "mids": ["wf_wall_timber_mA", "wf_wall_timber_mB"], "right": "wf_wall_timber_r"},
                {"part": "wf_win_wood_shutter", "x": 1, "y": 4},
                {"part": "wf_win_wood_shutter", "x": 7, "y": 4},
                {"part": "wf_arcade_dyeshop_3w", "x": 0, "y": 5},
                {"part": "wf_portal_canyon_3w", "x": 3, "y": 5},
                {"part": "wf_arcade_armory_3w", "x": 6, "y": 5},
            ],
        },
        # 7. wf-bgen-goddess-spring-cloister (cloister_quad, L 11x9 = 99 cells)
        {
            "id": "wf-bgen-goddess-spring-cloister",
            "name": "여신의 샘 석조 회랑 성소",
            "topology": "cloister_quad",
            "tier": "large",
            "w": 11,
            "h": 9,
            "door": {"dx": 4, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 6, "w": 2, "h": 1},
            "labels": {
                "ko": "여신의 샘 성소",
                "en": "GODDESS CLOISTER",
                "ja": "女神の泉回廊聖所",
                "zh": "女神之泉回廊圣所",
            },
            "passableCells": [
                [0, 8], [1, 8], [2, 8], [8, 8], [9, 8], [10, 8],
            ],
            "tags": ["wild-frontier", "goddess", "spring", "cloister", "sanctuary"],
            "description": "이끼 낀 석조 쌍아치 열주 회랑과 청슬레이트 지붕이 여신 석상과 청록 성수가 솟는 중정을 ㅁ자로 감싸는 성소",
            "stamps": [
                # Stepped North Sanctuary Nave (x=1..9, y=0..4)
                {"macro": "ridge_span", "x": 1, "y": 0, "w": 9, "left": "wf_roof_slate_l", "mids": ["wf_roof_slate_mA", "wf_roof_slate_mB", "wf_roof_slate_mA"], "right": "wf_roof_slate_r"},
                {"macro": "wall_span", "x": 1, "y": 3, "w": 9, "left": "wf_wall_stone_l", "mids": ["wf_wall_stone_mA", "wf_wall_stone_mB"], "right": "wf_wall_stone_r"},
                {"part": "wf_win_sheikah_lattice", "x": 4, "y": 3},
                {"part": "wf_win_sheikah_lattice", "x": 6, "y": 3},
                # West & East Cloister Wings (x=0..3 and x=7..10, y=2..6)
                {"macro": "ridge_span", "x": 0, "y": 2, "w": 4, "left": "wf_roof_slate_l", "mids": [], "right": "wf_roof_slate_r"},
                {"macro": "wall_span", "x": 0, "y": 5, "w": 4, "left": "wf_wall_stone_l", "mids": ["wf_wall_stone_mA", "wf_wall_stone_mB"], "right": "wf_wall_stone_mA"},
                {"macro": "ridge_span", "x": 7, "y": 2, "w": 4, "left": "wf_roof_slate_l", "mids": [], "right": "wf_roof_slate_r"},
                {"macro": "wall_span", "x": 7, "y": 5, "w": 4, "left": "wf_wall_stone_mA", "mids": ["wf_wall_stone_mB", "wf_wall_stone_mA"], "right": "wf_wall_stone_r"},
                # Sacred Paved Courtyard with Centered Goddess Statue & Spring Basin (x=4..6, y=4..5)
                {"part": "wf_addon_goddess_spring_3w", "x": 4, "y": 4},
                # South Colonnade Arches & Cloister Sanctuary Portal
                {"part": "wf_piloti_cloister_3w", "x": 0, "y": 7},
                {"part": "wf_wall_stone_mB", "x": 7, "y": 7},
                {"part": "wf_piloti_cloister_3w", "x": 8, "y": 7},
                {"part": "wf_portal_citadel_4w", "x": 3, "y": 6},
            ],
        },
        # 8. wf-bgen-canyon-trading-post (cruciform_portico, M 9x7 = 63 cells)
        {
            "id": "wf-bgen-canyon-trading-post",
            "name": "협곡 개척민 물자 교역소",
            "topology": "cruciform_portico",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 3, "w": 2, "h": 1},
            "labels": {
                "ko": "협곡 물자교역소",
                "en": "CANYON TRADING POST",
                "ja": "峡谷開拓交易場",
                "zh": "峡谷开拓贸易站",
            },
            "passableCells": [
                [0, 6], [1, 6], [6, 6], [7, 6], [8, 6],
                [3, 6], [4, 6],
            ],
            "tags": ["wild-frontier", "canyon", "trading-post", "merchant", "portico"],
            "description": "청슬레이트 지붕과 튼튼한 다듬돌·목조 본채 정면으로 참나무 기둥 박공 포티코와 천막 차양 대문이 십자형으로 돌출된 협곡 교역소",
            "stamps": [
                {"macro": "ridge_span", "x": 0, "y": 0, "w": 9, "left": "wf_roof_slate_l", "mids": ["wf_roof_slate_mA", "wf_roof_slate_mB", "wf_roof_slate_mA"], "right": "wf_roof_slate_r"},
                {"macro": "wall_span", "x": 0, "y": 3, "w": 9, "left": "wf_wall_stone_l", "mids": ["wf_wall_stone_mA", "wf_wall_stone_mB"], "right": "wf_wall_stone_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 9, "left": "wf_wall_timber_l", "mids": ["wf_wall_timber_mA", "wf_wall_timber_mB"], "right": "wf_wall_timber_r"},
                {"part": "wf_win_wood_shutter", "x": 1, "y": 4},
                {"part": "wf_win_wood_shutter", "x": 7, "y": 4},
                {"macro": "gable_wing", "x": 2, "y": 0, "valley": "wf_gable_valley_slate_1h_4w", "valleyH": 1, "slopeRows": 0, "front": "wf_gable_front_timber_slate_4w"},
                {"part": "wf_canopy_stable_4w", "x": 2, "y": 3},
                {"part": "wf_terrace_stair_4w", "x": 2, "y": 6},
                {"part": "wf_porch_col_oak_3h", "x": 2, "y": 3},
                {"part": "wf_porch_col_oak_3h", "x": 5, "y": 3},
            ],
        },
    ]


def main() -> None:
    if PARTS_DIR.exists():
        shutil.rmtree(PARTS_DIR)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    pal = load_palette(PALETTE_PATH)
    built = build_parts(pal)
    parts_manifest: list[dict[str, Any]] = []
    for pdef, im in built:
        pid = str(pdef["id"])
        png_path = PARTS_DIR / f"{pid}.png"
        im.save(png_path, format="PNG", optimize=True)
        rep = verify_part_image(png_path, pal)
        if not rep.ok:
            raise RuntimeError(f"Part {pid} failed palette/contour verification: {rep.errors}")
        entry = dict(pdef)
        entry["file"] = f"{pid}.png"
        parts_manifest.append(entry)

    kit_doc = {
        "kitId": "wild-frontier-bgen-v1",
        "title": "야생 대륙(wild_frontier) 조립형 중·대형(M·L·XL) 건축 키트 v1",
        "summary": "하테노 이끼 초가·청슬레이트·목골 회벽·아칼라 성석·시카 천체돔 모듈 46종 + 8대 야생 변경 복합 건축물",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": PALETTE_REL,
        "partsDir": "parts",
        "assembledDir": "assembled",
        "tags": ["wild-frontier", "hateno", "akkala", "sheikah", "buildings", "modular", "3/4", "building-gen"],
        "parts": parts_manifest,
        "compounds": build_compounds(),
    }
    kit_path = OUT_ROOT / "kit.json"
    kit_path.write_text(json.dumps(kit_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Assemble compound PNGs into `tiledata/wild-frontier/bgen-v1/assembled/`
    _spec, _part_imgs, compounds, errors, warnings = load_and_assemble_kit(kit_path, write_assembled=True)
    for w in warnings:
        print(f"  [WARN] {w}")
    if errors:
        for e in errors:
            print(f"  [FAIL] {e}", file=sys.stderr)
        raise SystemExit(1)

    print(
        f"[w7_wild_frontier_bgen] generated {len(parts_manifest)} parts & "
        f"{len(compounds)} assembled compounds -> {kit_path}"
    )


if __name__ == "__main__":
    main()
