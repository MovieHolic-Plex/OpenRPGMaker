#!/usr/bin/env python3
"""Wave-6 Sky Island Modular Building Kit (`sky-island-bgen-v1`).

Authors 28 crisp 16px-grid 3/4 architectural parts strictly locked to
`harness/building-gen/palettes/sky-island.json` (`pv=0, av=0, pb=0`) and
assembles 5 multi-topology L/XL celestial landmarks in `tiledata/sky-island/bgen-v1/`:
  1. `si-bgen-aether-astrolabe-sanctuary` (`cruciform_portico`, XL 16x11)
  2. `si-bgen-cloudbridge-twin-spires` (`skybridge_twin`, L 14x10)
  3. `si-bgen-skyship-mooring-terrace` (`terrace_acropolis`, L 14x10)
  4. `si-bgen-windchime-cloister-abbey` (`cloister_quad`, L 12x10)
  5. `si-bgen-crystal-observatory-keep` (`asymmetric_tower_l`, L 12x10)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
BGEN_ROOT = REPO_ROOT / "harness" / "building-gen"
if str(BGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(BGEN_ROOT))

from building_gen.palette import TILE_SIZE, LoadedPalette, load_palette, verify_part_image

PALETTE_REL = "../../../harness/building-gen/palettes/sky-island.json"
PALETTE_PATH = BGEN_ROOT / "palettes" / "sky-island.json"
OUT_ROOT = REPO_ROOT / "tiledata" / "sky-island" / "bgen-v1"
PARTS_DIR = OUT_ROOT / "parts"

RGB = tuple[int, int, int]


def _hash2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class Canvas:
    """Deterministic RGBA pixel buffer locked to `sky-island.json` ramps."""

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

    def get_rgb(self, x: int, y: int) -> RGB | None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
            return (int(self.buf[y, x, 0]), int(self.buf[y, x, 1]), int(self.buf[y, x, 2]))
        return None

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

    def line(self, x0: int, y0: int, x1: int, y1: int, rgb: RGB) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            xx = int(round(x0 + (x1 - x0) * i / steps))
            yy = int(round(y0 + (y1 - y0) * i / steps))
            self.px(xx, yy, rgb)

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


# ---------------------------------------------------------------------------
# Shared Celestial Marble, Orichalcum Gold & Azure-Slate Surface Helpers
# ---------------------------------------------------------------------------


def paint_azure_slate_field(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 1,
    phase_x: int = 0,
    shade_bias: int = 0,
) -> None:
    """Paint scalloped celestial cobalt-azure slate roof tiles (16px horizontal seamless)."""
    bl = cv.ramps["blue"]
    tl = cv.ramps["tile"]
    gl = cv.ramps["glass"]
    span_h = max(1, y1 - y0)

    for y in range(y0, y1 + 1):
        ry = y - y0
        course = ry // 4
        cy = ry % 4
        stag = 2 if (course % 2 == 1) else 0
        v_frac = ry / span_h
        for x in range(x0, x1 + 1):
            gx = x + phase_x + stag
            tile_col = gx // 4
            tx = gx % 4
            h = _hash2(tile_col, course, seed)

            if shade_bias < 0:
                crown = bl[3] if (h % 3 != 0) else tl[4]
                body = bl[2] if (h % 2 == 0) else tl[2]
                overlap = tl[1] if (h % 3 == 0) else bl[1]
            elif shade_bias > 0:
                crown = bl[5] if (h % 3 != 0) else gl[5]
                body = bl[4] if (h % 2 == 0) else tl[5]
                overlap = bl[2]
            else:
                if v_frac < 0.30:
                    crown = bl[5] if (h % 3 != 0) else gl[5]
                    body = bl[4] if (h % 2 == 0) else bl[3]
                elif v_frac < 0.72:
                    crown = bl[4] if (h % 3 != 0) else bl[5]
                    body = bl[3] if (h % 2 == 0) else tl[4]
                else:
                    crown = bl[4] if (h % 4 == 0) else bl[3]
                    body = bl[2] if (h % 2 == 0) else tl[3]
                overlap = bl[1] if (h % 2 == 0) else tl[1]

            if cy == 0:
                col = overlap if tx == 0 else crown
            elif cy == 1:
                col = overlap if tx == 0 else (crown if tx in (1, 2) else body)
            elif cy == 2:
                col = overlap if tx == 0 else (body if tx in (1, 2) else bl[2])
            else:
                col = body if tx in (1, 2) else overlap
            cv.px(x, y, col)


def paint_gold_ridge_and_eaves(cv: Canvas, x0: int, x1: int, ridge_y: int = 5, eave_y: int = 43) -> None:
    """Paint sculpted 3D orichalcum-gold ridge crest & white-marble dentil eaves (mod 4/8 seamless)."""
    og = cv.ramps["orange"]
    yl = cv.ramps["yellow"]
    wh = cv.ramps["white"]
    cw = cv.ramps["coolwhite"]
    st = cv.ramps["stone"]

    for x in range(x0, x1 + 1):
        joint = (x % 4) == 0
        finial = (x % 8) == 2
        if finial and ridge_y >= 1:
            cv.px(x, ridge_y - 1, yl[4])
        cv.px(x, ridge_y, og[2] if joint else og[4])
        cv.px(x, ridge_y + 1, yl[5] if finial else (og[5] if not joint else og[3]))
        cv.px(x, ridge_y + 2, og[1] if joint else og[2])

    for x in range(x0, x1 + 1):
        dentil = (x % 4) in (1, 2)
        cv.px(x, eave_y, og[4] if dentil else og[2])
        cv.px(x, eave_y + 1, yl[4] if dentil else og[3])
        cv.px(x, eave_y + 2, wh[6] if dentil else cw[2])
        cv.px(x, eave_y + 3, wh[4] if dentil else st[3])
        if eave_y + 4 < cv.h:
            cv.px(x, eave_y + 4, st[2] if (x % 4 == 0) else st[3])


def paint_marble_ashlar(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    seed: int = 11,
    pilaster_left: bool = False,
    pilaster_right: bool = False,
    grounded_plinth: bool = True,
    gold_cornice_bottom: bool = False,
    top_shadow: bool = True,
    wrap_16: bool = False,
) -> None:
    """Paint gleaming white cloud-marble ashlar blocks + optional dark skystone grounded plinth."""
    wh = cv.ramps["white"]
    cw = cv.ramps["coolwhite"]
    cr = cv.ramps["cream"]
    st = cv.ramps["stone"]
    pv = cv.ramps["pavement"]
    og = cv.ramps["orange"]
    yl = cv.ramps["yellow"]

    bot_trim_h = 5 if grounded_plinth else (5 if gold_cornice_bottom else 0)
    body_y1 = y1 - bot_trim_h
    courses = [0, 6, 12, 18, 24, 30, 36, 42, 48]

    families = (
        (wh[6], wh[5], cw[3]),
        (wh[6], cr[5], cw[3]),
        (cr[6], wh[4], cw[2]),
        (wh[5], cw[4], cw[2]),
    )
    wrap_splits = ((0, 8), (4, 12), (2, 10), (6, 14), (3, 11))

    for ci in range(len(courses) - 1):
        cy0 = y0 + courses[ci]
        cy1 = min(body_y1, y0 + courses[ci + 1] - 1)
        if cy0 > cy1:
            continue
        is_bot_m = cy1 < body_y1

        if wrap_16 and (x1 - x0 + 1) == 16:
            j0, j1 = wrap_splits[(ci + seed) % len(wrap_splits)]
            for xx in range(x0, x1 + 1):
                lx = xx - x0
                b_id = 0 if (j0 <= lx < j1) else 1
                is_vj = lx in (j0, j1)
                h = _hash2(b_id + seed * 5, ci, seed)
                hi, mid, lo = families[h % len(families)]
                for yy in range(cy0, cy1 + 1):
                    if is_bot_m and yy == cy1:
                        col = cw[2] if ((lx + ci) % 4 != 0) else cw[3]
                    elif is_vj:
                        col = cw[2] if yy > cy0 else lo
                    elif yy == cy0:
                        col = hi
                    else:
                        col = mid if ((lx + yy + h) % 6 != 0) else lo
                    cv.px(xx, yy, col)
        else:
            bw_pat = (8, 10, 7, 9, 8)
            cur_x = x0 - ((ci * 3 + seed) % 5)
            bi = 0
            while cur_x <= x1:
                bw = bw_pat[bi % len(bw_pat)]
                bx0, bx1 = max(x0, cur_x), min(x1, cur_x + bw - 1)
                h = _hash2(bi, ci, seed)
                hi, mid, lo = families[h % len(families)]
                for yy in range(cy0, cy1 + 1):
                    for xx in range(bx0, bx1 + 1):
                        if is_bot_m and yy == cy1:
                            col = cw[2]
                        elif xx == bx1 and bx1 < x1:
                            col = cw[2]
                        elif yy == cy0:
                            col = hi
                        else:
                            col = mid if ((xx + yy + h) % 6 != 0) else lo
                        cv.px(xx, yy, col)
                cur_x += bw
                bi += 1

    # Fluted marble & gold corner pilasters on outer L/R edges
    if pilaster_left:
        for yy in range(y0, body_y1 + 1):
            cv.px(x0, yy, cw[2])
            cv.px(x0 + 1, yy, wh[6])
            cv.px(x0 + 2, yy, yl[4] if (yy % 6 in (1, 2)) else og[4])
            cv.px(x0 + 3, yy, wh[5])
            cv.px(x0 + 4, yy, cw[2])

    if pilaster_right:
        for yy in range(y0, body_y1 + 1):
            cv.px(x1 - 4, yy, cw[3])
            cv.px(x1 - 3, yy, wh[4])
            cv.px(x1 - 2, yy, og[3] if (yy % 6 in (1, 2)) else og[2])
            cv.px(x1 - 1, yy, cw[2])
            cv.px(x1, yy, st[2])

    if top_shadow and body_y1 - y0 >= 8:
        for xx in range(x0, x1 + 1):
            cv.px(xx, y0, st[3])
            cv.px(xx, y0 + 1, cw[2])

    # Dark celestial skystone/basalt grounded plinth (`botLum <= 62 <= 95`)
    if grounded_plinth:
        py0 = y1 - 4
        for xx in range(x0, x1 + 1):
            jnt = ((xx - x0 + 3) % 8 == 0) and (x0 < xx < x1)
            cv.px(xx, py0, og[4] if (xx % 4 != 0) else og[2])       # Gold water-table trim
            cv.px(xx, py0 + 1, st[4] if not jnt else st[2])         # Bevelled skystone ledge
            cv.px(xx, py0 + 2, st[2] if not jnt else st[1])         # Dressed basalt body
            cv.px(xx, py0 + 3, pv[1] if not jnt else st[0])         # Deep basalt foot (L~58)
            cv.px(xx, py0 + 4, st[0] if ((xx + seed) % 2 == 0) else pv[0])  # Contact shadow (L~40)
    elif gold_cornice_bottom:
        py0 = y1 - 4
        for xx in range(x0, x1 + 1):
            dent = (xx % 4) in (1, 2)
            cv.px(xx, py0, wh[6])
            cv.px(xx, py0 + 1, yl[5] if dent else og[4])
            cv.px(xx, py0 + 2, og[4] if dent else og[2])
            cv.px(xx, py0 + 3, wh[5] if dent else cw[2])
            cv.px(xx, py0 + 4, st[2])


def _gable_diag_azure_px(cv: Canvas, x: int, y: int) -> RGB:
    """Seamless 8px-Y-periodic `╱ ╲` diagonal azure-slate & gold-ridge courses for 4w (`64px`) cross-gable."""
    bl = cv.ramps["blue"]
    tl = cv.ramps["tile"]
    gl = cv.ramps["glass"]
    og = cv.ramps["orange"]
    yl = cv.ramps["yellow"]

    if x == 0:
        return og[3]
    if x == 1:
        return yl[4] if (y % 4 != 0) else og[4]
    if x == 62:
        return og[2] if (y % 4 != 0) else og[1]
    if x == 63:
        return tl[1]

    # Central 4px golden astrolabe ridge spine (x=30..33)
    rj = (y % 4) == 0
    if x == 30:
        return og[4] if rj else yl[5]
    if x == 31:
        return yl[4] if rj else og[5]
    if x == 32:
        return og[2] if rj else og[3]
    if x == 33:
        return tl[1] if rj else og[1]

    dx = int(round(abs(x - 31.5)))
    shift = int(round(dx * 0.72))
    d = y - shift
    course = (d // 4) % 2
    c_mod = d % 4
    sx = (x + course * 2) % 4

    if x < 30:
        # Sunlit West `╱` slope (high luminance cyan-azure)
        if c_mod == 0:
            return bl[3] if sx != 0 else bl[2]
        if c_mod == 3:
            return gl[6] if (sx == 1 and course == 0) else (bl[5] if sx in (1, 2) else gl[5])
        if sx == 0:
            return bl[3]
        return bl[5] if c_mod == 1 else gl[5]
    else:
        # Shaded East `╲` slope (deep cobalt-slate so L_left > L_right + 35)
        if c_mod == 0:
            return tl[0] if sx == 0 else bl[0]
        if c_mod == 3:
            return bl[2] if sx in (1, 2) else tl[2]
        if sx == 0:
            return bl[1]
        return tl[2] if c_mod == 1 else bl[1]


# ---------------------------------------------------------------------------
# 28 Modular Part Builders
# ---------------------------------------------------------------------------


def build_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    wh = pal.ramps["white"]
    cw = pal.ramps["coolwhite"]
    st = pal.ramps["stone"]
    pv = pal.ramps["pavement"]
    bl = pal.ramps["blue"]
    tl = pal.ramps["tile"]
    gl = pal.ramps["glass"]
    te = pal.ramps["teal"]
    og = pal.ramps["orange"]
    yl = pal.ramps["yellow"]
    ch = pal.ramps["cha"]

    # 1. si_roof_hip_l (2x3 = 32x48, hip_34, minSideEavePx=22)
    cv = Canvas(2, 3, pal)
    paint_azure_slate_field(cv, 0, 8, 31, 42, seed=11)
    paint_gold_ridge_and_eaves(cv, 0, 31, ridge_y=5, eave_y=43)
    # 3/4 Hip geometry: top ridge starts at (x=22, y=5), West side eave vertical along x=0 from y=19..47 (29px >= 22px!)
    for y in range(5, 43):
        xa = max(0, int(round(22 - (y - 5) * (22.0 / 14.0)))) if y < 19 else 0
        hip_x = int(round(22 - (y - 5) * (20.0 / 38.0)))
        cy = (y - 5) % 4
        for x in range(xa, min(32, hip_x + 2)):
            if x < hip_x:
                # Sunlit West 3/4 side roof facet (horizontal shingle courses + bright golden verge)
                stag = ((y - 5) // 4 % 2) * 2
                sx = (x - xa + stag) % 4
                if x == xa:
                    col = og[4] if y >= 19 else yl[4]
                elif x == xa + 1:
                    col = yl[5] if cy < 2 else og[4]
                elif cy == 3:
                    col = bl[3]
                elif sx == 0:
                    col = bl[4]
                else:
                    col = gl[5] if cy == 0 else bl[5]
                cv.px(x, y, col)
            elif abs(x - hip_x) <= 1 and y >= 7:
                cv.px(x, y, yl[5] if x == hip_x else og[4])
    for y in range(4, 19):
        xa = max(0, int(round(22 - (y - 5) * (22.0 / 14.0))))
        for x in range(0, xa):
            cv.px(x, y, None)
    out.append((
        {"id": "si_roof_hip_l", "name": "천공 청슬레이트 3/4 우진각지붕 좌측", "role": "roof_left", "w": 2, "h": 3, "projection": "hip_34", "minSideEavePx": 22},
        cv.to_image(),
    ))

    # 2. si_roof_hip_mA (1x3 = 16x48, roof_mid)
    cv = Canvas(1, 3, pal)
    paint_azure_slate_field(cv, 0, 8, 15, 42, seed=21)
    paint_gold_ridge_and_eaves(cv, 0, 15, ridge_y=5, eave_y=43)
    out.append(({"id": "si_roof_hip_mA", "name": "천공 청슬레이트 지붕 중앙 A", "role": "roof_mid", "w": 1, "h": 3}, cv.to_image()))

    # 3. si_roof_hip_mB (1x3 = 16x48, roof_mid with glowing aether crystal dormer skylight)
    cv = Canvas(1, 3, pal)
    paint_azure_slate_field(cv, 0, 8, 15, 42, seed=29)
    paint_gold_ridge_and_eaves(cv, 0, 15, ridge_y=5, eave_y=43)
    # Sculpted golden-framed cyan crystal skylight (x=3..12, y=18..31)
    cv.rect(3, 18, 12, 31, og[3])
    cv.hline(4, 11, 18, yl[5])
    cv.vline(3, 19, 30, yl[4])
    cv.rect(4, 19, 11, 30, gl[3])
    cv.rect(5, 20, 9, 28, te[4])
    cv.vline(6, 20, 27, gl[6])
    cv.hline(4, 11, 24, og[4])
    cv.vline(7, 19, 30, og[4])
    out.append(({"id": "si_roof_hip_mB", "name": "천공 에테르 수정 채광창 지붕 중앙 B", "role": "roof_mid", "w": 1, "h": 3}, cv.to_image()))

    # 4. si_roof_hip_r (2x3 = 32x48, hip_34, minSideEavePx=22)
    cv = Canvas(2, 3, pal)
    paint_azure_slate_field(cv, 0, 8, 31, 42, seed=17)
    paint_gold_ridge_and_eaves(cv, 0, 31, ridge_y=5, eave_y=43)
    for y in range(5, 43):
        xb = min(31, int(round(9 + (y - 5) * (22.0 / 14.0)))) if y < 19 else 31
        hip_x = int(round(9 + (y - 5) * (20.0 / 38.0)))
        cy = (y - 5) % 4
        for x in range(max(0, hip_x - 1), xb + 1):
            if x > hip_x:
                # Shaded East 3/4 side roof facet
                stag = ((y - 5) // 4 % 2) * 2
                sx = (xb - x + stag) % 4
                if x == xb:
                    col = og[2]
                elif x == xb - 1:
                    col = og[3] if cy < 2 else og[1]
                elif cy == 3 or sx == 0:
                    col = tl[1]
                else:
                    col = tl[3] if cy == 0 else bl[2]
                cv.px(x, y, col)
            elif abs(x - hip_x) <= 1 and y >= 7:
                cv.px(x, y, og[4] if x == hip_x else og[2])
    for y in range(4, 19):
        xb = min(31, int(round(9 + (y - 5) * (22.0 / 14.0))))
        for x in range(xb + 1, 32):
            cv.px(x, y, None)
    out.append((
        {"id": "si_roof_hip_r", "name": "천공 청슬레이트 3/4 우진각지붕 우측", "role": "roof_right", "w": 2, "h": 3, "projection": "hip_34", "minSideEavePx": 22},
        cv.to_image(),
    ))

    # 5. si_gable_valley_4w (4x2 = 64x32, gable_valley)
    cv = Canvas(4, 2, pal)
    for y in range(0, 32):
        half_span = int(round(4 + (y / 31.0) * 30.0))
        xl = max(0, 31 - half_span)
        xr = min(63, 32 + half_span)
        for x in range(xl, xr + 1):
            if x in (xl, xl + 1) and y < 28:
                cv.px(x, y, yl[4] if x == xl + 1 else og[3])
            elif x in (xr - 1, xr) and y < 28:
                cv.px(x, y, og[2] if x == xr - 1 else tl[1])
            else:
                cv.px(x, y, _gable_diag_azure_px(cv, x, y))
    out.append(({"id": "si_gable_valley_4w", "name": "천공 4칸 박공 골지붕 연결", "role": "gable_valley", "w": 4, "h": 2}, cv.to_image()))

    # 6. si_gable_slope_4w (4x1 = 64x16, gable_slope)
    cv = Canvas(4, 1, pal)
    for y in range(16):
        for x in range(64):
            cv.px(x, y, _gable_diag_azure_px(cv, x, y))
    out.append(({"id": "si_gable_slope_4w", "name": "천공 4칸 박공 사선 슬레이트 사면", "role": "gable_slope", "w": 4, "h": 1}, cv.to_image()))

    # 7. si_gable_front_4w (4x2 = 64x32, gable_front: pediment + glowing astrolabe oculus + full-width marble architrave)
    cv = Canvas(4, 2, pal)
    # Fill upper outer slope with seamless diagonal slate first, then carve classical marble-gold pediment triangle
    for y in range(0, 25):
        for x in range(64):
            cv.px(x, y, _gable_diag_azure_px(cv, x, y))
    for y in range(2, 26):
        hw = int(round(((y - 2) / 23.0) * 30.0))
        xl, xr = 31 - hw, 32 + hw
        for x in range(xl, xr + 1):
            dist_edge = min(x - xl, xr - x)
            if dist_edge == 0:
                col = yl[5] if x < 32 else og[3]
            elif dist_edge == 1:
                col = og[4] if x < 32 else og[2]
            elif dist_edge == 2:
                col = wh[6] if x < 32 else cw[3]
            else:
                col = wh[5] if ((x + y) % 5 != 0) else cw[4]
            cv.px(x, y, col)
    # Central glowing cyan Aether Astrolabe Rose Oculus (center 31.5, 16)
    for y in range(9, 24):
        for x in range(24, 40):
            r = math.hypot(x - 31.5, y - 16.0)
            if r <= 6.8:
                if r >= 5.4:
                    cv.px(x, y, yl[5] if x < 32 else og[3])
                elif abs(x - 31.5) < 0.8 or abs(y - 16.0) < 0.8:
                    cv.px(x, y, yl[4])
                elif r <= 2.4:
                    cv.px(x, y, wh[6])
                else:
                    cv.px(x, y, te[5] if (x + y) < 48 else gl[4])
    # Full-width horizontal classical marble & gold architrave beam (y=25..31, 100% opaque across x=0..63 so porch_column C5 connects!)
    for x in range(64):
        dent = (x % 4) in (1, 2)
        cv.px(x, 25, yl[5])
        cv.px(x, 26, og[4] if dent else og[2])
        cv.px(x, 27, wh[6])
        cv.px(x, 28, wh[5] if (x % 8 != 0) else cw[3])
        cv.px(x, 29, cw[4])
        cv.px(x, 30, og[4] if dent else og[3])
        cv.px(x, 31, st[3])
    out.append(({"id": "si_gable_front_4w", "name": "천공 황금 천구의 페디먼트 박공 정면", "role": "gable_front", "w": 4, "h": 2}, cv.to_image()))

    # 8-11. 1F Grounded Cloud-Marble Walls (1x2 = 16x32, grounded=True)
    cv = Canvas(1, 2, pal)
    paint_marble_ashlar(cv, 0, 0, 15, 31, seed=31, pilaster_left=True, grounded_plinth=True)
    out.append(({"id": "si_wall_marble1f_l", "name": "천공 1층 백대리석 외벽 좌측", "role": "wall_left", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_marble_ashlar(cv, 0, 0, 15, 31, seed=37, grounded_plinth=True, wrap_16=True)
    out.append(({"id": "si_wall_marble1f_mA", "name": "천공 1층 백대리석 외벽 중앙 A", "role": "wall_mid", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_marble_ashlar(cv, 0, 0, 15, 31, seed=43, grounded_plinth=True, wrap_16=True)
    # Golden aether wall sconce & carved relief band
    cv.hline(0, 15, 6, og[4])
    cv.hline(0, 15, 7, yl[4])
    cv.rect(6, 12, 9, 19, og[3])
    cv.rect(7, 13, 8, 17, te[5])
    cv.px(7, 14, wh[6])
    out.append(({"id": "si_wall_marble1f_mB", "name": "천공 1층 황금성화대 백대리석 중앙 B", "role": "wall_mid", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_marble_ashlar(cv, 0, 0, 15, 31, seed=47, pilaster_right=True, grounded_plinth=True)
    out.append(({"id": "si_wall_marble1f_r", "name": "천공 1층 백대리석 외벽 우측", "role": "wall_right", "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    # 12-15. 2F Upper Alabaster Walls with Integrated Orichalcum Cornice Band (1x2 = 16x32)
    cv = Canvas(1, 2, pal)
    paint_marble_ashlar(cv, 0, 0, 15, 31, seed=53, pilaster_left=True, grounded_plinth=False, gold_cornice_bottom=True)
    out.append(({"id": "si_wall_marble2f_l", "name": "천공 2층 설화석고 외벽 좌측", "role": "wall_left", "w": 1, "h": 2}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_marble_ashlar(cv, 0, 0, 15, 31, seed=59, grounded_plinth=False, gold_cornice_bottom=True, wrap_16=True)
    out.append(({"id": "si_wall_marble2f_mA", "name": "천공 2층 설화석고 외벽 중앙 A", "role": "wall_mid", "w": 1, "h": 2}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_marble_ashlar(cv, 0, 0, 15, 31, seed=61, grounded_plinth=False, gold_cornice_bottom=True, wrap_16=True)
    # Sunlit gold astrolabe relief medallion
    for yy in range(9, 17):
        for xx in range(4, 12):
            r = math.hypot(xx - 7.5, yy - 12.5)
            if r <= 3.6:
                cv.px(xx, yy, yl[5] if r < 1.6 else (og[4] if xx < 8 else og[3]))
    out.append(({"id": "si_wall_marble2f_mB", "name": "천공 2층 태양문양 외벽 중앙 B", "role": "wall_mid", "w": 1, "h": 2}, cv.to_image()))

    cv = Canvas(1, 2, pal)
    paint_marble_ashlar(cv, 0, 0, 15, 31, seed=67, pilaster_right=True, grounded_plinth=False, gold_cornice_bottom=True)
    out.append(({"id": "si_wall_marble2f_r", "name": "천공 2층 설화석고 외벽 우측", "role": "wall_right", "w": 1, "h": 2}, cv.to_image()))

    # 16. si_win_aether_lancet (1x2 = 16x32, window)
    cv = Canvas(1, 2, pal)
    for y in range(3, 25):
        for x in range(3, 13):
            if y < 9:
                r = math.hypot(x - 7.5, 9 - y)
                if r > 5.0:
                    continue
                if r >= 3.6:
                    cv.px(x, y, yl[5] if x < 8 else og[3])
                else:
                    cv.px(x, y, te[5] if x < 8 else gl[4])
            else:
                if x in (3, 12):
                    cv.px(x, y, wh[6] if x == 3 else cw[2])
                elif x in (4, 11):
                    cv.px(x, y, og[4] if x == 4 else og[2])
                elif x in (7, 8) or y == 16:
                    cv.px(x, y, yl[4])
                else:
                    cv.px(x, y, te[5] if (x + y) % 5 == 0 else (gl[5] if x < 8 else gl[3]))
    # Projecting marble sill & golden windchime tassels
    cv.rect(2, 25, 13, 26, wh[6])
    cv.hline(2, 13, 27, st[2])
    cv.vline(5, 27, 29, yl[4])
    cv.vline(10, 27, 29, og[4])
    out.append(({"id": "si_win_aether_lancet", "name": "천공 에테르 스테인드글라스 아치창", "role": "window", "w": 1, "h": 2}, cv.to_image()))

    # 17. si_portal_sanctuary_4w (4x3 = 64x48, grand_portal, grounded=True)
    cv = Canvas(4, 3, pal)
    paint_marble_ashlar(cv, 0, 0, 63, 47, seed=71, pilaster_left=True, pilaster_right=True, grounded_plinth=True)
    # Twin fluted Corinthian pilasters flanking archway (x=9..14 and x=49..54)
    for px0 in (9, 49):
        cv.rect(px0, 4, px0 + 5, 43, wh[5])
        cv.vline(px0 + 1, 5, 42, wh[6])
        cv.vline(px0 + 3, 5, 42, cw[3])
        cv.vline(px0 + 5, 5, 42, st[3])
        cv.rect(px0 - 1, 3, px0 + 6, 6, yl[5])
        cv.hline(px0 - 1, px0 + 6, 6, og[3])
        cv.rect(px0 - 1, 41, px0 + 6, 43, og[4])
    # Textless celestial signboard plaque above arch (x=18..45, y=3..11 -> signSlot)
    cv.rect(18, 3, 45, 11, og[3])
    cv.rect(19, 4, 44, 10, bl[1])
    cv.hline(19, 44, 4, yl[5])
    # Tiny star/wing emblem in center
    cv.hline(28, 35, 7, yl[5])
    cv.vline(31, 5, 9, yl[5])
    cv.vline(32, 5, 9, og[4])
    # Grand 2-storey golden-ringed sanctuary arch (center x=31.5, arch spring y=26, radius=16)
    for y in range(12, 44):
        for x in range(15, 49):
            if y < 26:
                r = math.hypot(x - 31.5, 26 - y)
                if r > 16.5:
                    continue
                if r >= 14.0:
                    cv.px(x, y, yl[5] if x < 32 else og[3])
                elif r >= 12.2:
                    cv.px(x, y, wh[6] if x < 32 else cw[3])
                else:
                    # Luminous cyan-gold sanctuary astrolabe tympanum
                    ang = int(round(math.atan2(26 - y, x - 31.5) * 6))
                    cv.px(x, y, yl[4] if (r < 4.0 or ang % 3 == 0) else (te[4] if x < 32 else gl[3]))
            else:
                if x in (15, 16, 47, 48):
                    cv.px(x, y, yl[4] if x < 32 else og[2])
                elif x in (31, 32):
                    cv.px(x, y, og[4] if x == 31 else og[2])
                else:
                    # Ornate tall bronze-and-crystal sanctuary doors
                    panel = (29 <= y <= 35) or (37 <= y <= 42)
                    in_p = (20 <= x <= 28) or (35 <= x <= 43)
                    if panel and in_p:
                        cv.px(x, y, gl[5] if y < 34 else gl[3])
                    else:
                        cv.px(x, y, bl[2] if x < 32 else tl[1])
    # IMPORTANT C6: Bright marble-gold threshold across central doorway (x=16..47, y=44..47) while keeping outer jambs dark skystone (`botLum <= 82 <= 95`)!
    for x in range(0, 17):
        cv.hline(x, x, 46, pv[0])
        cv.hline(x, x, 47, st[0])
    for x in range(47, 64):
        cv.hline(x, x, 46, pv[0])
        cv.hline(x, x, 47, st[0])
    for x in range(17, 47):
        cv.px(x, 44, yl[5])
        cv.px(x, 45, wh[6])
        cv.px(x, 46, cw[3])
        cv.px(x, 47, st[2])  # L=101 (never <24, and combined with outer st[0] L=38 -> overall botLum ~ 68 <= 95!)
    out.append(({"id": "si_portal_sanctuary_4w", "name": "천공 대신전 황금 천구의 대문", "role": "grand_portal", "w": 4, "h": 3, "grounded": True}, cv.to_image()))

    # 18. si_portal_mooring_4w (4x3 = 64x48, canopy_portal, grounded=True: Skyship Brass Mooring Airlock & Boarding Canopy)
    cv = Canvas(4, 3, pal)
    paint_marble_ashlar(cv, 0, 0, 63, 47, seed=79, pilaster_left=True, pilaster_right=True, grounded_plinth=True)
    # Projecting 3/4 Orichalcum-Brass & Azure-Glass Boarding Canopy (y=10..21)
    for y in range(10, 22):
        inset = max(0, (16 - y) // 2) if y < 16 else 0
        for x in range(2 + inset, 62 - inset):
            if y == 10:
                cv.px(x, y, yl[5])
            elif y < 18:
                rib = (x % 8) in (0, 1)
                cv.px(x, y, og[4] if rib else (te[5] if y < 14 else gl[4]))
            elif y in (18, 19):
                cv.px(x, y, yl[5] if (x % 4 != 0) else og[3])
            else:
                cv.px(x, y, ch[3])
    # Brass signboard plate above canopy (x=18..45, y=2..9)
    cv.rect(18, 2, 45, 9, ch[5])
    cv.rect(19, 3, 44, 8, tl[0])
    cv.hline(26, 37, 5, yl[5])
    # Heavy brass-riveted skyship docking airlock & twin beacon lanterns
    for lx in (8, 52):
        cv.rect(lx, 24, lx + 3, 31, ch[4])
        cv.rect(lx + 1, 25, lx + 2, 29, te[5])
    cv.rect(16, 22, 47, 44, ch[3])
    cv.rect(18, 24, 45, 44, tl[1])
    cv.vline(31, 24, 44, og[4])
    cv.vline(32, 24, 44, ch[2])
    for ry in (28, 36):
        cv.hline(18, 45, ry, ch[5])
    # Central glowing aether compass viewport on airlock doors
    for y in range(29, 36):
        for x in range(28, 36):
            if math.hypot(x - 31.5, y - 32.0) <= 3.5:
                cv.px(x, y, te[5])
    # Threshold for C6 + grounded outer piers
    for x in range(0, 18):
        cv.px(x, 46, pv[0])
        cv.px(x, 47, st[0])
    for x in range(46, 64):
        cv.px(x, 46, pv[0])
        cv.px(x, 47, st[0])
    for x in range(18, 46):
        cv.px(x, 44, og[5])
        cv.px(x, 45, yl[4])
        cv.px(x, 46, cw[3])
        cv.px(x, 47, st[2])
    out.append(({"id": "si_portal_mooring_4w", "name": "천공 비공정 황동 계류 캐노피 대문", "role": "canopy_portal", "w": 4, "h": 3, "grounded": True}, cv.to_image()))

    # 19. si_skybridge_cloud_4w (4x3 = 64x48, skybridge: 2F Arched White-Marble & Gold Cloudbridge)
    cv = Canvas(4, 3, pal)
    # Upper azure rooflet & gold balustrade walkway (y=2..14)
    paint_azure_slate_field(cv, 0, 3, 63, 10, seed=83)
    paint_gold_ridge_and_eaves(cv, 0, 63, ridge_y=2, eave_y=10)
    # Covered colonnade gallery (y=14..26)
    cv.rect(0, 14, 63, 26, wh[5])
    for gx in range(4, 60, 12):
        cv.rect(gx, 16, gx + 6, 23, gl[3])
        cv.rect(gx + 1, 17, gx + 4, 22, te[5])
        cv.hline(gx - 1, gx + 7, 23, og[4])
    # Gold balustrade & arched marble vault underside (y=27..47, open breezeway >= 40px wide at y=47!)
    cv.hline(0, 63, 27, yl[5])
    cv.hline(0, 63, 28, og[3])
    for y in range(29, 48):
        for x in range(64):
            # Vault arch equation: clear span x=10..53 (44px >= 24px transparent at y=47!)
            dx = abs(x - 31.5)
            arch_h = 47.0 - 15.0 * math.sqrt(max(0.0, 1.0 - min(1.0, dx / 23.0) ** 2))
            if dx >= 23.0 or y <= arch_h:
                if abs(y - arch_h) <= 1.4 and dx < 23.5:
                    cv.px(x, y, yl[4] if x < 32 else og[3])
                elif y >= 45 and dx >= 23.0:
                    cv.px(x, y, st[1])
                else:
                    cv.px(x, y, wh[4] if (x + y) % 5 != 0 else cw[2])
    out.append(({"id": "si_skybridge_cloud_4w", "name": "천공 백석 아치 구름다리", "role": "skybridge", "w": 4, "h": 3}, cv.to_image()))

    # 20. si_piloti_colonnade_3w (3x2 = 48x32, piloti_bay, grounded=True)
    cv = Canvas(3, 2, pal)
    # Upper marble entablature & two graceful arches opening to transparent ground (2 arches x 14px = 28px >= 16px!)
    paint_marble_ashlar(cv, 0, 0, 47, 11, seed=89, grounded_plinth=False, top_shadow=True)
    cv.hline(0, 47, 9, yl[5])
    cv.hline(0, 47, 10, og[3])
    # Three fluted piers at x=0..5, x=21..26, x=42..47; two arched openings at x=6..20 (15px) & x=27..41 (15px)
    for y in range(11, 32):
        for x in range(48):
            in_a1 = 6 <= x <= 20
            in_a2 = 27 <= x <= 41
            if in_a1 or in_a2:
                cx_a = 13.0 if in_a1 else 34.0
                arch_y = 18.0 - 6.5 * math.sqrt(max(0.0, 1.0 - ((x - cx_a) / 7.5) ** 2))
                if y <= arch_y:
                    cv.px(x, y, yl[4] if y >= arch_y - 1.3 else wh[5])
                continue
            # Solid marble pier + grounded skystone foot
            if y >= 28:
                cv.px(x, y, og[4] if y == 28 else (st[2] if y == 29 else (pv[1] if y == 30 else st[0])))
            else:
                cv.px(x, y, wh[6] if (x % 3 == 1) else (wh[4] if (x % 3 == 2) else cw[2]))
    out.append(({"id": "si_piloti_colonnade_3w", "name": "천공 백색 열주 아치 회랑", "role": "piloti_bay", "w": 3, "h": 2, "grounded": True}, cv.to_image()))

    # 21. si_porch_col_fluted_3h (1x3 = 16x48, porch_column, minShaftPx=48)
    cv = Canvas(1, 3, pal)
    # Continuous unbroken fluted Corinthian marble-gold column spanning y=0..47 along x=5..10!
    # Capital (y=0..5)
    cv.rect(3, 0, 12, 2, yl[5])
    cv.hline(3, 12, 2, og[3])
    cv.rect(4, 3, 11, 5, wh[6])
    cv.hline(4, 11, 5, og[4])
    # Fluted marble shaft (y=6..41)
    for y in range(6, 42):
        ring = y in (18, 30)
        cv.px(5, y, yl[5] if ring else cw[3])
        cv.px(6, y, og[4] if ring else wh[6])
        cv.px(7, y, yl[5] if ring else wh[5])
        cv.px(8, y, og[4] if ring else wh[6])
        cv.px(9, y, og[3] if ring else cw[3])
        cv.px(10, y, og[2] if ring else st[3])
    # Sculpted golden torus & marble pedestal base (y=42..47, touching gy_bot+1 cleanly!)
    cv.rect(4, 42, 11, 43, yl[5])
    cv.hline(4, 11, 43, og[3])
    cv.rect(3, 44, 12, 46, wh[5])
    cv.hline(3, 12, 47, st[2])
    out.append(({"id": "si_porch_col_fluted_3h", "name": "천공 전고 코린트 백대리석 통기둥", "role": "porch_column", "w": 1, "h": 3, "minShaftPx": 48}, cv.to_image()))

    # 22. si_terrace_stair_6w (6x2 = 96x32, terrace_stair, grounded=True)
    cv = Canvas(6, 2, pal)
    # Flanking skystone & marble balustrade cheek piers (x=0..15 and x=80..95)
    for bx0, bx1 in ((0, 15), (80, 95)):
        # Upper marble balustrade rail (y=0..8)
        cv.rect(bx0, 0, bx1, 2, wh[6])
        cv.hline(bx0, bx1, 3, og[4])
        cv.rect(bx0, 4, bx1, 8, cw[3])
        for px_b in range(bx0 + 2, bx1 - 1, 4):
            cv.rect(px_b, 4, px_b + 1, 7, wh[6])
        # Floating-island carved basalt cliff wall (y=9..31, dark grounded base!)
        for y in range(9, 32):
            for x in range(bx0, bx1 + 1):
                if y >= 28:
                    col = pv[0] if y == 31 else (st[0] if y == 30 else st[1])
                elif y == 9:
                    col = og[3]
                else:
                    h = _hash2(x // 6, y // 5, 97)
                    col = st[3] if (y % 5 == 0) else (st[2] if h % 2 == 0 else pv[2])
                cv.px(x, y, col)
        # Golden brass mooring ring / post finial on top of cheek pier
        cv.rect(bx0 + 5, 0, bx0 + 10, 4, yl[5])
        cv.rect(bx0 + 6, 1, bx0 + 9, 3, og[4])
    # Central 4-tile wide (`x=16..79`) luminous white-marble grand steps with golden central runner!
    # 8 steps x 4px tall -> ZERO dark shadow trenches (`L >= 95` everywhere on treads/risers, dark grounded bottom step `y=30..31`!)
    for y in range(32):
        step_i = y // 4
        sy = y % 4
        for x in range(16, 80):
            in_runner = 42 <= x <= 53
            if x in (16, 17, 78, 79):
                col = wh[6] if x < 48 else cw[3]
            elif y >= 30:
                col = st[1] if y == 30 else pv[1]
            elif in_runner:
                if x in (42, 53):
                    col = yl[5]
                else:
                    col = bl[4] if sy < 2 else (bl[3] if sy == 2 else bl[2])
            else:
                col = wh[6] if sy == 0 else (wh[5] if sy in (1, 2) else cw[2])
            cv.px(x, y, col)
    out.append(({"id": "si_terrace_stair_6w", "name": "천공 부유암 석축·백대리석 중앙 대계단", "role": "terrace_stair", "w": 6, "h": 2, "grounded": True}, cv.to_image()))

    # 23. si_terrace_wall_2w (2x2 = 32x32, wall_fence, grounded=True: Floating-Rock Basalt Retaining Wall + Marble Balustrade + Brass Bollard)
    cv = Canvas(2, 2, pal)
    cv.rect(0, 0, 31, 2, wh[6])
    cv.hline(0, 31, 3, og[4])
    cv.rect(0, 4, 31, 8, cw[2])
    for bx in range(2, 30, 4):
        cv.rect(bx, 4, bx + 1, 7, wh[5])
    # Brass skyship mooring bollard at x=13..18
    cv.rect(13, 0, 18, 6, og[4])
    cv.hline(14, 17, 0, yl[5])
    for y in range(9, 32):
        for x in range(32):
            if y == 9:
                col = yl[4] if (x % 4 != 0) else og[3]
            elif y == 10:
                col = st[4]
            elif y >= 28:
                col = st[0] if y == 31 else (pv[1] if y == 30 else st[1])
            else:
                c_row = (y - 11) // 5
                cy_r = (y - 11) % 5
                stag = (c_row % 2) * 8
                v_j = ((x + stag) % 16) == 0
                if cy_r == 4 or v_j:
                    col = st[1]
                elif cy_r == 0:
                    col = st[3]
                else:
                    col = st[2] if ((x + y) % 5 != 0) else pv[2]
            cv.px(x, y, col)
    # Glowing cyan levitation crystal vein embedded in the skystone cliff!
    cv.rect(7, 17, 10, 22, gl[3])
    cv.rect(8, 18, 9, 21, te[5])
    cv.rect(22, 15, 24, 19, te[4])
    out.append(({"id": "si_terrace_wall_2w", "name": "천공 부유암 석축 난간·황동 계류주", "role": "wall_fence", "w": 2, "h": 2, "grounded": True}, cv.to_image()))

    # 24. si_tower_obs_dome_4w (4x4 = 64x64, tower_top, projection="radial_34")
    #     62px Golden-Ribbed Cyan-Azure Crystal Observatory Dome + Astrolabe Slit overhanging 50px Marble Drum!
    cv = Canvas(4, 4, pal)
    cx = 31.5
    # A. Lower cylindrical marble drum (`R_shaft=24.5` -> `x=7..56` = 50px wide at y=62!)
    R_shaft = 24.5
    B_shaft = 12.0
    for y in range(32, 64):
        for x in range(7, 57):
            dx = x - cx
            if abs(dx) > R_shaft:
                continue
            u = (dx / R_shaft + 1.0) * 0.5  # 0 West sunlit .. 1 East shaded
            sag = int(round(B_shaft * math.sqrt(max(0.0, 1.0 - (dx / R_shaft) ** 2))))
            yc = y - sag
            if yc % 6 == 0:
                col = cw[2] if u < 0.65 else st[2]
            elif u < 0.25:
                col = wh[5]
            elif u < 0.55:
                col = wh[6]
            elif u < 0.80:
                col = cw[3]
            else:
                col = st[3]
            cv.px(x, y, col)
    # Curved arched cyan windows on drum following cylinder sag
    for wcx in (19.0, 31.5, 44.0):
        for x in range(int(wcx - 3), int(wcx + 4)):
            sag = int(round(B_shaft * math.sqrt(max(0.0, 1.0 - ((x - cx) / R_shaft) ** 2))))
            for y in range(41 + sag, min(62, 50 + sag)):
                cv.px(x, y, yl[4] if abs(x - wcx) >= 2.5 else (te[5] if x < wcx else gl[3]))

    # B. Overhanging 3/4 Elliptical Golden Gallery & Cyan-Cobalt Observatory Dome (`R_dome=30.5` -> `x=1..62` = 62px wide!)
    R_dome = 30.5
    for y in range(2, 43):
        for x in range(1, 63):
            dx = x - cx
            # Hemisphere + deep 3/4 elliptical equator (`y_eq = 24`, skirt sag `B_eave = 15.0` -> bottom lip `y = 39`!)
            if y <= 24:
                r_row = R_dome * math.sqrt(max(0.0, 1.0 - ((24.0 - y) / 21.5) ** 2))
                if abs(dx) > r_row:
                    continue
            else:
                if abs(dx) > R_dome:
                    continue
                y_lip = 24.0 + 15.0 * math.sqrt(max(0.0, 1.0 - (dx / R_dome) ** 2))
                if y > y_lip:
                    continue
                r_row = R_dome

            u = (dx / max(1.0, r_row) + 1.0) * 0.5
            # Brass telescope shutter slot & golden meridian ribs!
            in_slit = (-3.5 <= dx <= 3.5) and (7 <= y <= 34)
            y_rim = 24.0 + 15.0 * math.sqrt(max(0.0, 1.0 - min(1.0, abs(dx) / R_dome) ** 2))
            if y >= y_rim - 2.2:
                col = yl[5] if u < 0.45 else (og[4] if u < 0.75 else og[2])
            elif in_slit:
                if abs(dx) >= 2.5:
                    col = yl[5]
                else:
                    col = ch[4] if (y % 4 == 0) else gl[1]
            else:
                lon = math.asin(max(-1.0, min(1.0, dx / max(1.0, r_row))))
                rib = abs((lon * 3.8) % math.pi) < 0.22
                if rib:
                    col = yl[5] if u < 0.55 else og[3]
                elif u < 0.30:
                    col = bl[5] if (y % 4 != 0) else gl[6]
                elif u < 0.62:
                    col = bl[4] if (y % 4 != 0) else te[4]
                elif u < 0.84:
                    col = bl[3]
                else:
                    col = bl[2]
            cv.px(x, y, col)
    # Golden astrolabe finial apex (y=0..4)
    cv.vline(31, 0, 4, yl[5])
    cv.vline(32, 0, 4, og[4])
    cv.hline(29, 34, 2, yl[5])
    out.append((
        {"id": "si_tower_obs_dome_4w", "name": "천공 황금리브 청록 돔 천문탑 상부", "role": "tower_top", "w": 4, "h": 4, "projection": "radial_34"},
        cv.to_image(),
    ))

    # 25. si_tower_shaft_4w (4x2 = 64x32, tower_shaft)
    cv = Canvas(4, 2, pal)
    for y in range(32):
        for x in range(7, 57):
            dx = x - 31.5
            u = (dx / 24.5 + 1.0) * 0.5
            sag = int(round(8.0 * math.sqrt(max(0.0, 1.0 - (dx / 24.5) ** 2))))
            yc = y - sag
            if y in (0, 1):
                col = og[4] if u < 0.6 else og[2]
            elif yc % 6 == 0:
                col = cw[2] if u < 0.65 else st[2]
            elif u < 0.25:
                col = wh[5]
            elif u < 0.58:
                col = wh[6]
            elif u < 0.82:
                col = cw[3]
            else:
                col = st[3]
            cv.px(x, y, col)
    for wcx in (20.0, 43.0):
        for x in range(int(wcx - 3), int(wcx + 4)):
            sag = int(round(8.0 * math.sqrt(max(0.0, 1.0 - ((x - 31.5) / 24.5) ** 2))))
            for y in range(6 + sag, min(29, 17 + sag)):
                cv.px(x, y, yl[4] if abs(x - wcx) >= 2.5 else (te[5] if x < wcx else gl[3]))
    out.append(({"id": "si_tower_shaft_4w", "name": "천공 원통형 백대리석 천문탑 몸체", "role": "tower_shaft", "w": 4, "h": 2}, cv.to_image()))

    # 26. si_tower_base_4w (4x2 = 64x32, tower_base, radial_34, grounded=True)
    cv = Canvas(4, 2, pal)
    for x in range(5, 59):
        dx = x - 31.5
        nx = dx / 26.5
        if abs(nx) > 1.0:
            continue
        u = (nx + 1.0) * 0.5
        y_bot = int(round(22.0 + 9.0 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        for y in range(0, min(32, y_bot + 1)):
            if abs(dx) > 24.5 and y < 12:
                continue
            if y >= y_bot - 2:
                col = st[0] if y == y_bot else pv[1]
            elif y >= y_bot - 5:
                col = st[2] if u < 0.6 else st[1]
            elif y == y_bot - 6:
                col = og[4] if u < 0.6 else og[2]
            else:
                col = wh[5] if u < 0.55 else (cw[3] if u < 0.8 else st[3])
            cv.px(x, y, col)
    out.append((
        {
            "id": "si_tower_base_4w",
            "name": "천공 원통형 부유암 다듬돌 기단",
            "role": "tower_base",
            "w": 4,
            "h": 2,
            "projection": "radial_34",
            "minEllipseSagPx": 7,
            "minEllipseRatio": 0.25,
            "grounded": True,
        },
        cv.to_image(),
    ))

    # 27. si_crown_astrolabe_3w (3x2 = 48x32, crown: Golden Armillary Astrolabe Rings & Floating Cyan Crystal)
    cv = Canvas(3, 2, pal)
    # Marble & gold roof saddle pedestal (x=14..33, y=24..31)
    cv.rect(14, 25, 33, 31, wh[5])
    cv.hline(13, 34, 24, yl[5])
    cv.hline(14, 33, 30, og[4])
    cv.hline(14, 33, 31, st[2])
    # Intersecting golden armillary astrolabe rings (center 23.5, 13.0)
    for deg in range(360):
        rad = math.radians(deg)
        # Outer meridian ring
        rx1 = int(round(23.5 + 11.0 * math.cos(rad)))
        ry1 = int(round(13.0 + 10.5 * math.sin(rad)))
        cv.px(rx1, ry1, yl[5] if rx1 < 24 else og[4])
        # Tilted ecliptic 3/4 ellipse ring
        rx2 = int(round(23.5 + 13.0 * math.cos(rad)))
        ry2 = int(round(13.0 + 5.0 * math.sin(rad)))
        cv.px(rx2, ry2, og[5] if ry2 > 13 else og[3])
    # Central levitating cyan-aether crystal diamond
    for dy in range(-5, 6):
        hw = 4 - abs(dy) * 4 // 5
        for dx in range(-hw, hw + 1):
            cv.px(23 + dx, 13 + dy, wh[6] if (dx <= 0 and dy <= 0) else (te[5] if dx <= 0 else gl[4]))
    cv.vline(23, 0, 3, yl[5])
    cv.vline(24, 0, 3, og[4])
    out.append(({"id": "si_crown_astrolabe_3w", "name": "천공 황금 혼천의·에테르 수정 크라운", "role": "crown", "w": 3, "h": 2}, cv.to_image()))

    # 28. si_addon_skyspring_2w (2x2 = 32x32, prop_addon, grounded=True: Sky-Spring Marble Fountain + Golden Windchimes)
    cv = Canvas(2, 2, pal)
    # Grounded octagonal skystone fountain plinth (y=28..31, >=18px wide dark base)
    cv.rect(6, 28, 25, 29, st[2])
    cv.rect(5, 30, 26, 30, pv[1])
    cv.rect(6, 31, 25, 31, st[0])
    # 3/4 Elliptical marble fountain basin + luminous sky-spring water (`y=15..29`)
    for y in range(15, 30):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.5
            dy = (y - 22.0) / 7.5
            r = math.hypot(dx, dy)
            if r <= 1.0:
                if r >= 0.78:
                    cv.px(x, y, wh[6] if y < 22 else cw[3])
                else:
                    cv.px(x, y, wh[6] if r < 0.28 else (te[5] if (x + y) % 3 != 0 else gl[5]))
    # Golden windchime arch rising above fountain (`y=2..18`)
    cv.vline(6, 5, 19, og[4])
    cv.vline(25, 5, 19, og[3])
    cv.hline(6, 25, 4, yl[5])
    cv.hline(7, 24, 5, og[4])
    for cx_w in (10, 14, 18, 22):
        cv.vline(cx_w, 6, 12 + (cx_w % 3), yl[5])
        cv.px(cx_w, 13 + (cx_w % 3), te[5])
    out.append(({"id": "si_addon_skyspring_2w", "name": "천공 하늘샘 분수·황금 바람종 성소", "role": "prop_addon", "w": 2, "h": 2, "grounded": True}, cv.to_image()))

    # 29. si_gable_valley_1h_4w (4x1 = 64x16, gable_valley: Compact 1-Row Cross-Gable Valley for M/L Wings)
    cv = Canvas(4, 1, pal)
    for y in range(16):
        half_span = int(round(4 + (y / 15.0) * 29.0))
        xl = max(0, 31 - half_span)
        xr = min(63, 32 + half_span)
        for x in range(xl, xr + 1):
            if x in (xl, xl + 1) and y < 14:
                cv.px(x, y, yl[4] if x == xl + 1 else og[3])
            elif x in (xr - 1, xr) and y < 14:
                cv.px(x, y, og[2] if x == xr - 1 else tl[1])
            else:
                cv.px(x, y, _gable_diag_azure_px(cv, x, y))
    out.append(({"id": "si_gable_valley_1h_4w", "name": "천공 4칸 단층 박공 골지붕 연결", "role": "gable_valley", "w": 4, "h": 1}, cv.to_image()))

    # 30. si_stair_marble_4w (4x1 = 64x16, terrace_stair, grounded=True: Compact 4w Marble Steps + Cheek Bollards)
    cv = Canvas(4, 1, pal)
    for bx0, bx1 in ((0, 15), (48, 63)):
        cv.rect(bx0, 0, bx1, 2, wh[6])
        cv.hline(bx0, bx1, 3, og[4])
        for y in range(4, 16):
            for x in range(bx0, bx1 + 1):
                if y >= 13:
                    col = st[0] if y == 15 else (pv[1] if y == 14 else st[2])
                else:
                    col = cw[3] if (x + y) % 5 == 0 else wh[4]
                cv.px(x, y, col)
        cv.rect(bx0 + 5, 0, bx0 + 10, 3, yl[5])
    for y in range(16):
        sy = y % 4
        for x in range(16, 48):
            in_runner = 27 <= x <= 36
            if x in (16, 47):
                col = wh[6] if x == 16 else cw[3]
            elif y >= 14:
                col = st[2] if y == 14 else pv[1]
            elif in_runner:
                col = yl[5] if x in (27, 36) else (bl[4] if sy < 2 else bl[3])
            else:
                col = wh[6] if sy == 0 else (wh[5] if sy in (1, 2) else cw[3])
            cv.px(x, y, col)
    out.append(({"id": "si_stair_marble_4w", "name": "천공 백대리석 4칸 전면 계단", "role": "terrace_stair", "w": 4, "h": 1, "grounded": True}, cv.to_image()))

    # 31. si_roof_glass_mC (1x3 = 16x48, roof_mid: Conservatory Cyan-Glass Ribbed Skylight Roof Bay)
    cv = Canvas(1, 3, pal)
    paint_azure_slate_field(cv, 0, 8, 15, 42, seed=91)
    paint_gold_ridge_and_eaves(cv, 0, 15, ridge_y=5, eave_y=43)
    for y in range(10, 41):
        for x in range(2, 14):
            if x in (2, 13) or y in (10, 20, 30, 40):
                col = yl[5] if (x == 2 or y == 10) else og[4]
            elif x in (7, 8):
                col = og[3]
            else:
                col = gl[6] if ((x + y) % 7 == 0) else (te[5] if y < 24 else gl[4])
            cv.px(x, y, col)
    out.append(({"id": "si_roof_glass_mC", "name": "천공 약초원 청록유리 온실 지붕 중앙 C", "role": "roof_mid", "w": 1, "h": 3}, cv.to_image()))

    # 32. si_canopy_atelier_4w (4x3 = 64x48, canopy_portal, grounded=True: Aether Crystal Atelier Faceted Canopy)
    cv = Canvas(4, 3, pal)
    paint_marble_ashlar(cv, 0, 0, 63, 47, seed=93, pilaster_left=True, pilaster_right=True, grounded_plinth=True)
    # Signboard plaque (x=18..45, y=2..9)
    cv.rect(18, 2, 45, 9, og[4])
    cv.rect(19, 3, 44, 8, bl[1])
    cv.hline(25, 38, 5, te[5])
    # Projecting 3/4 Prismatic Cyan-Crystal & Gold Atelier Awning (x=3..60, y=11..21)
    for y in range(11, 22):
        for x in range(3, 61):
            stripe = ((x - 3) // 6) % 2 == 0
            if y == 11:
                col = yl[5]
            elif y >= 19:
                col = yl[5] if (x % 4 in (1, 2)) else og[3]
            elif (x - 3) % 6 == 0:
                col = og[4]
            else:
                col = te[5] if (stripe and y < 16) else (gl[5] if stripe else gl[3])
            cv.px(x, y, col)
    # Left display bay window with floating aether prism (x=6..15, y=24..38) + Right prism vitrine (x=48..57, y=24..38)
    for wx0 in (6, 48):
        cv.rect(wx0, 24, wx0 + 9, 38, og[3])
        cv.rect(wx0 + 1, 25, wx0 + 8, 36, gl[2])
        cv.rect(wx0 + 3, 28, wx0 + 6, 33, te[5])
        cv.px(wx0 + 4, 29, wh[6])
        cv.hline(wx0 - 1, wx0 + 10, 38, wh[6])
    # Central arched crystal-carver double doors (x=18..45, y=22..44)
    cv.rect(18, 22, 45, 44, og[3])
    cv.rect(20, 24, 43, 44, bl[2])
    cv.vline(31, 24, 44, yl[5])
    cv.vline(32, 24, 44, og[3])
    for px0 in (23, 35):
        cv.rect(px0, 27, px0 + 5, 36, te[4])
        cv.vline(px0 + 1, 28, 35, gl[6])
    for x in range(0, 18):
        cv.px(x, 46, pv[0])
        cv.px(x, 47, st[0])
    for x in range(46, 64):
        cv.px(x, 46, pv[0])
        cv.px(x, 47, st[0])
    for x in range(18, 46):
        cv.px(x, 44, yl[5])
        cv.px(x, 45, wh[6])
        cv.px(x, 46, cw[3])
        cv.px(x, 47, st[2])
    out.append(({"id": "si_canopy_atelier_4w", "name": "천공 에테르 보석공방 프리즘 캐노피 문", "role": "canopy_portal", "w": 4, "h": 3, "grounded": True}, cv.to_image()))

    # 33. si_arcade_sunforge_3w (3x2 = 48x32, arcade_bay, grounded=True: Open Golden Sunstone Forge Arcade)
    cv = Canvas(3, 2, pal)
    paint_marble_ashlar(cv, 0, 0, 47, 8, seed=97, grounded_plinth=False, top_shadow=True)
    cv.hline(0, 47, 7, yl[5])
    cv.hline(0, 47, 8, og[3])
    # Recessed forge alcove with blazing sunstone furnace & 3/4 golden anvil counter
    cv.rect(5, 9, 42, 28, tl[0])
    # Blazing sunstone forge hearth in back wall (x=14..33, y=11..22)
    cv.rect(13, 10, 34, 22, st[2])
    cv.rect(16, 12, 31, 21, og[4])
    cv.rect(19, 14, 28, 21, yl[5])
    cv.rect(22, 16, 25, 20, wh[6])
    # 3/4 Marble & brass smithing counter + glowing ingot (x=8..39, y=21..27)
    cv.rect(8, 21, 39, 23, wh[5])
    cv.hline(8, 39, 21, yl[5])
    cv.rect(8, 24, 39, 27, cw[2])
    cv.rect(12, 19, 17, 21, og[5])
    # Flanking fluted marble arcade piers (x=0..5 and x=42..47) + arch spandrels
    for px0 in (0, 42):
        for y in range(9, 29):
            cv.hline(px0, px0 + 5, y, wh[6] if (y % 4 != 0) else cw[3])
            cv.px(px0 + 2, y, yl[4])
    cv.rect(0, 28, 47, 29, st[2])
    cv.rect(0, 30, 47, 30, pv[1])
    cv.rect(0, 31, 47, 31, st[0])
    out.append(({"id": "si_arcade_sunforge_3w", "name": "천공 태양석 황금 대장간 개방 아케이드", "role": "arcade_bay", "w": 3, "h": 2, "grounded": True}, cv.to_image()))

    # 34. si_portal_sunforge_3w (3x3 = 48x48, portal, grounded=True: 3w Golden Sunstone Forge Pavilion Portal)
    cv = Canvas(3, 3, pal)
    paint_marble_ashlar(cv, 0, 0, 47, 47, seed=99, pilaster_left=True, pilaster_right=True, grounded_plinth=True)
    # Sunstone emblem signboard plaque (x=10..37, y=3..10)
    cv.rect(10, 3, 37, 10, og[4])
    cv.rect(11, 4, 36, 9, tl[0])
    cv.rect(21, 5, 26, 8, yl[5])
    # Golden horseshoe/sun arch portal (x=10..37, y=13..44)
    for y in range(13, 45):
        for x in range(10, 38):
            if y < 24:
                r = math.hypot(x - 23.5, 24 - y)
                if r > 14.0:
                    continue
                if r >= 11.5:
                    cv.px(x, y, yl[5] if x < 24 else og[3])
                else:
                    cv.px(x, y, og[5] if r <= 4.5 else (og[4] if (x + y) % 3 != 0 else yl[4]))
            else:
                if x in (10, 11, 36, 37):
                    cv.px(x, y, yl[4] if x < 24 else og[2])
                elif x in (23, 24):
                    cv.px(x, y, yl[5] if x == 23 else og[3])
                else:
                    cv.px(x, y, ch[4] if (y % 6 != 0) else og[4])
    for x in range(0, 12):
        cv.px(x, 46, pv[0])
        cv.px(x, 47, st[0])
    for x in range(36, 48):
        cv.px(x, 46, pv[0])
        cv.px(x, 47, st[0])
    for x in range(12, 36):
        cv.px(x, 44, yl[5])
        cv.px(x, 45, wh[5])
        cv.px(x, 46, st[2])
        cv.px(x, 47, st[1])
    out.append(({"id": "si_portal_sunforge_3w", "name": "천공 태양석 황금 아치 공방 정문", "role": "portal", "w": 3, "h": 3, "grounded": True}, cv.to_image()))

    return out


# ---------------------------------------------------------------------------
# 5 Multi-Topology Sky Island Compounds
# ---------------------------------------------------------------------------


def build_compounds() -> list[dict[str, Any]]:
    return [
        # 1. si-bgen-aether-astrolabe-sanctuary (cruciform_portico, XL 16x11 = 176 cells)
        {
            "id": "si-bgen-aether-astrolabe-sanctuary",
            "name": "천공 에테르 천구의 대신전",
            "topology": "cruciform_portico",
            "tier": "xlarge",
            "w": 16,
            "h": 11,
            "door": {"dx": 7, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 7, "dy": 6, "w": 2, "h": 1},
            "labels": {
                "ko": "천구의 대신전",
                "en": "ASTROLABE SANCTUARY",
                "ja": "天球儀大神殿",
                "zh": "天球仪大神殿",
            },
            "passableCells": [
                [0, 8], [1, 8], [2, 8], [3, 8], [4, 8], [11, 8], [12, 8], [13, 8], [14, 8], [15, 8],
                [0, 9], [1, 9], [2, 9], [3, 9], [4, 9], [11, 9], [12, 9], [13, 9], [14, 9], [15, 9],
                [0, 10], [1, 10], [2, 10], [3, 10], [4, 10], [11, 10], [12, 10], [13, 10], [14, 10], [15, 10],
            ],
            "tags": ["sky-island", "sanctuary", "temple", "astrolabe", "portico"],
            "description": "순백 운해 대리석과 황금 코니스, 청색 슬레이트 지붕 위로 회전 혼천의 크라운이 솟고 돌출 코린트 열주 포티코와 대리석 계단이 맞이하는 천공 대신전",
            "stamps": [
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 16, "left": "si_roof_hip_l", "mids": ["si_roof_hip_mA", "si_roof_hip_mB", "si_roof_hip_mA"], "right": "si_roof_hip_r"},
                {"part": "si_crown_astrolabe_3w", "x": 6, "y": 0},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 16, "left": "si_wall_marble2f_l", "mids": ["si_wall_marble2f_mA", "si_wall_marble2f_mB"], "right": "si_wall_marble2f_r"},
                {"part": "si_win_aether_lancet", "x": 2, "y": 4},
                {"part": "si_win_aether_lancet", "x": 4, "y": 4},
                {"part": "si_win_aether_lancet", "x": 11, "y": 4},
                {"part": "si_win_aether_lancet", "x": 13, "y": 4},
                # 1F Nave + flanking open marble piloti colonnades
                {"part": "si_piloti_colonnade_3w", "x": 0, "y": 6},
                {"part": "si_wall_marble1f_mA", "x": 3, "y": 6},
                {"part": "si_wall_marble1f_mB", "x": 4, "y": 6},
                {"part": "si_wall_marble1f_mA", "x": 5, "y": 6},
                {"part": "si_wall_marble1f_mA", "x": 10, "y": 6},
                {"part": "si_wall_marble1f_mB", "x": 11, "y": 6},
                {"part": "si_wall_marble1f_mA", "x": 12, "y": 6},
                {"part": "si_piloti_colonnade_3w", "x": 13, "y": 6},
                # Projecting central 4w cruciform portico + grand portal + unbroken columns + 6w marble stair
                {"macro": "gable_wing", "x": 6, "y": 2, "valley": "si_gable_valley_4w", "slope": "si_gable_slope_4w", "slopeRows": 0, "front": "si_gable_front_4w"},
                {"part": "si_portal_sanctuary_4w", "x": 6, "y": 6},
                {"part": "si_terrace_stair_6w", "x": 5, "y": 9},
                {"part": "si_porch_col_fluted_3h", "x": 6, "y": 6},
                {"part": "si_porch_col_fluted_3h", "x": 9, "y": 6},
            ],
        },
        # 2. si-bgen-cloudbridge-twin-spires (skybridge_twin, L 14x10 = 140 cells)
        {
            "id": "si-bgen-cloudbridge-twin-spires",
            "name": "구름다리 쌍둥이 비공 학술원",
            "topology": "skybridge_twin",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 10, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 10, "dy": 7, "w": 2, "h": 1},
            "labels": {
                "ko": "비공 학술원",
                "en": "CLOUDBRIDGE ACADEMY",
                "ja": "飛空学術院",
                "zh": "飞空学术院",
            },
            "passableCells": [
                [5, 7], [6, 7], [7, 7], [8, 7],
                [5, 8], [6, 8], [7, 8], [8, 8],
                [5, 9], [6, 9], [7, 9], [8, 9],
            ],
            "tags": ["sky-island", "academy", "skybridge", "twin-spires"],
            "description": "1층 부유석 바람길이 시원하게 관통하고 2층 백석 아치 구름다리가 동·서 쌍둥이 학술 탑을 잇는 비공 학술원",
            "stamps": [
                # West Spire (x=0..4)
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 5, "left": "si_roof_hip_l", "mids": ["si_roof_hip_mB"], "right": "si_roof_hip_r"},
                {"part": "si_crown_astrolabe_3w", "x": 1, "y": 0},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 5, "left": "si_wall_marble2f_l", "mids": ["si_wall_marble2f_mA", "si_wall_marble2f_mB", "si_wall_marble2f_mA"], "right": "si_wall_marble2f_r"},
                {"part": "si_win_aether_lancet", "x": 1, "y": 4},
                {"part": "si_win_aether_lancet", "x": 3, "y": 4},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 5, "left": "si_wall_marble2f_l", "mids": ["si_wall_marble2f_mB", "si_wall_marble2f_mA", "si_wall_marble2f_mB"], "right": "si_wall_marble2f_r"},
                {"part": "si_win_aether_lancet", "x": 2, "y": 6},
                {"macro": "wall_span", "x": 0, "y": 8, "w": 5, "left": "si_wall_marble1f_l", "mids": ["si_wall_marble1f_mA", "si_wall_marble1f_mB", "si_wall_marble1f_mA"], "right": "si_wall_marble1f_r"},
                {"part": "si_win_aether_lancet", "x": 1, "y": 8},
                {"part": "si_win_aether_lancet", "x": 3, "y": 8},
                # East Spire (x=9..13)
                {"macro": "ridge_span", "x": 9, "y": 1, "w": 5, "left": "si_roof_hip_l", "mids": ["si_roof_hip_mB"], "right": "si_roof_hip_r"},
                {"part": "si_crown_astrolabe_3w", "x": 10, "y": 0},
                {"macro": "wall_span", "x": 9, "y": 4, "w": 5, "left": "si_wall_marble2f_l", "mids": ["si_wall_marble2f_mA", "si_wall_marble2f_mB", "si_wall_marble2f_mA"], "right": "si_wall_marble2f_r"},
                {"part": "si_win_aether_lancet", "x": 10, "y": 4},
                {"part": "si_win_aether_lancet", "x": 12, "y": 4},
                {"macro": "wall_span", "x": 9, "y": 6, "w": 5, "left": "si_wall_marble2f_l", "mids": ["si_wall_marble2f_mB", "si_wall_marble2f_mA", "si_wall_marble2f_mB"], "right": "si_wall_marble2f_r"},
                {"part": "si_wall_marble1f_r", "x": 13, "y": 8},
                {"part": "si_portal_sanctuary_4w", "x": 9, "y": 7},
                # High-altitude 2F Cloudbridge (x=5..8, y=4..6 -> open wind channel at y=7..9!)
                {"part": "si_skybridge_cloud_4w", "x": 5, "y": 4},
            ],
        },
        # 3. si-bgen-skyship-mooring-terrace (terrace_acropolis, L 14x10 = 140 cells)
        {
            "id": "si-bgen-skyship-mooring-terrace",
            "name": "비공정 계류 부두 청사",
            "topology": "terrace_acropolis",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 6, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 6, "dy": 5, "w": 2, "h": 1},
            "labels": {
                "ko": "비공정 계류소",
                "en": "SKYSHIP MOORING",
                "ja": "飛空艇係留所",
                "zh": "飞空艇系留所",
            },
            "passableCells": [
                [0, 0], [0, 1], [0, 2], [0, 3], [0, 4], [0, 5], [0, 6], [0, 7],
                [13, 0], [13, 1], [13, 2], [13, 3], [13, 4], [13, 5], [13, 6], [13, 7],
                [5, 8], [6, 8], [7, 8], [8, 8], [5, 9], [6, 9], [7, 9], [8, 9],
            ],
            "tags": ["sky-island", "skyship", "mooring", "harbour", "terrace"],
            "description": "부유암 석축과 황동 계류주 테라스 위로 중앙 대계단이 오르고 비공정 탑승 캐노피 대문이 열린 계류 부두 청사",
            "stamps": [
                {"macro": "ridge_span", "x": 1, "y": 1, "w": 12, "left": "si_roof_hip_l", "mids": ["si_roof_hip_mA", "si_roof_hip_mB"], "right": "si_roof_hip_r"},
                {"part": "si_crown_astrolabe_3w", "x": 5, "y": 0},
                {"macro": "wall_span", "x": 1, "y": 4, "w": 12, "left": "si_wall_marble2f_l", "mids": ["si_wall_marble2f_mA", "si_wall_marble2f_mB"], "right": "si_wall_marble2f_r"},
                {"part": "si_win_aether_lancet", "x": 2, "y": 4},
                {"part": "si_win_aether_lancet", "x": 4, "y": 4},
                {"part": "si_win_aether_lancet", "x": 9, "y": 4},
                {"part": "si_win_aether_lancet", "x": 11, "y": 4},
                {"macro": "wall_span", "x": 1, "y": 6, "w": 12, "left": "si_wall_marble1f_l", "mids": ["si_wall_marble1f_mA", "si_wall_marble1f_mB"], "right": "si_wall_marble1f_r"},
                {"part": "si_portal_mooring_4w", "x": 5, "y": 5},
                # 2-tier Floating-Rock Acropolis Terrace + 6w Central Grand Stair
                {"part": "si_terrace_wall_2w", "x": 0, "y": 8},
                {"part": "si_terrace_wall_2w", "x": 2, "y": 8},
                {"part": "si_terrace_stair_6w", "x": 4, "y": 8},
                {"part": "si_terrace_wall_2w", "x": 10, "y": 8},
                {"part": "si_terrace_wall_2w", "x": 12, "y": 8},
            ],
        },
        # 4. si-bgen-windchime-cloister-abbey (cloister_quad, L 12x10 = 120 cells)
        {
            "id": "si-bgen-windchime-cloister-abbey",
            "name": "바람종 수도원 회랑 성소",
            "topology": "cloister_quad",
            "tier": "large",
            "w": 12,
            "h": 10,
            "door": {"dx": 5, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 7, "w": 2, "h": 1},
            "labels": {
                "ko": "바람종 수도원",
                "en": "WINDCHIME ABBEY",
                "ja": "風鈴修道院",
                "zh": "风铃修道院",
            },
            "passableCells": [
                [4, 5], [7, 5],
                [4, 6], [7, 6],
                [0, 8], [0, 9], [11, 8], [11, 9],
            ],
            "tags": ["sky-island", "abbey", "cloister", "courtyard", "shrine"],
            "description": "ㅁ자 백색 열주 아치 회랑이 황금 바람종과 에테르 하늘샘 분수가 빛나는 중정을 감싸는 천공 수도원 성소",
            "stamps": [
                # North Abbey Nave
                {"macro": "ridge_span", "x": 0, "y": 0, "w": 12, "left": "si_roof_hip_l", "mids": ["si_roof_hip_mA", "si_roof_hip_mB"], "right": "si_roof_hip_r"},
                {"macro": "wall_span", "x": 0, "y": 3, "w": 12, "left": "si_wall_marble1f_l", "mids": ["si_wall_marble1f_mA", "si_wall_marble1f_mB"], "right": "si_wall_marble1f_r"},
                {"part": "si_win_aether_lancet", "x": 5, "y": 3},
                {"part": "si_win_aether_lancet", "x": 6, "y": 3},
                # West & East Cloister Wings (leaving x=4..7, y=5..6 as open Sky-Spring Courtyard!)
                {"macro": "ridge_span", "x": 0, "y": 3, "w": 4, "left": "si_roof_hip_l", "mids": ["si_roof_hip_mA"], "right": "si_roof_hip_r"},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 4, "left": "si_wall_marble1f_l", "mids": ["si_wall_marble1f_mB", "si_wall_marble1f_mA"], "right": "si_wall_marble1f_mA"},
                {"macro": "ridge_span", "x": 8, "y": 3, "w": 4, "left": "si_roof_hip_l", "mids": ["si_roof_hip_mA"], "right": "si_roof_hip_r"},
                {"macro": "wall_span", "x": 8, "y": 6, "w": 4, "left": "si_wall_marble1f_mA", "mids": ["si_wall_marble1f_mA", "si_wall_marble1f_mB"], "right": "si_wall_marble1f_r"},
                # Courtyard Sky-Spring Fountain & Windchime Shrine
                {"part": "si_addon_skyspring_2w", "x": 5, "y": 5},
                # South Colonnade + Sanctuary Cloister Gate
                {"part": "si_piloti_colonnade_3w", "x": 1, "y": 8},
                {"part": "si_piloti_colonnade_3w", "x": 8, "y": 8},
                {"part": "si_portal_sanctuary_4w", "x": 4, "y": 7},
            ],
        },
        # 5. si-bgen-crystal-observatory-keep (asymmetric_tower_l, L 12x10 = 120 cells)
        {
            "id": "si-bgen-crystal-observatory-keep",
            "name": "천공 마력석 천문대 탑",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 12,
            "h": 10,
            "door": {"dx": 3, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "labels": {
                "ko": "마력석 천문대",
                "en": "CRYSTAL OBSERVATORY",
                "ja": "魔力石天文台",
                "zh": "魔力石天文台",
            },
            "passableCells": [
                [0, 8], [0, 9], [7, 8], [7, 9],
                [2, 8], [3, 8], [4, 8], [5, 8],
                [2, 9], [3, 9], [4, 9], [5, 9],
            ],
            "tags": ["sky-island", "observatory", "tower", "crystal", "scholar"],
            "description": "황금 리브와 청록 마력석으로 빚은 3/4 원통 돔 천문탑이 전진 배치되고 좌측으로 학자 관사와 대리석 계단이 이어지는 천문대 요새",
            "stamps": [
                # West Scholar Wing (x=0..8, y=1..7)
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 9, "left": "si_roof_hip_l", "mids": ["si_roof_hip_mA", "si_roof_hip_mB"], "right": "si_roof_hip_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 9, "left": "si_wall_marble2f_l", "mids": ["si_wall_marble2f_mA", "si_wall_marble2f_mB"], "right": "si_wall_marble2f_mA"},
                {"part": "si_win_aether_lancet", "x": 1, "y": 4},
                {"part": "si_win_aether_lancet", "x": 6, "y": 4},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 9, "left": "si_wall_marble1f_l", "mids": ["si_wall_marble1f_mA", "si_wall_marble1f_mB"], "right": "si_wall_marble1f_mA"},
                {"macro": "gable_wing", "x": 2, "y": 1, "valley": "si_gable_valley_4w", "slope": "si_gable_slope_4w", "slopeRows": 0, "front": "si_gable_front_4w"},
                {"part": "si_portal_sanctuary_4w", "x": 2, "y": 5},
                {"part": "si_terrace_stair_6w", "x": 1, "y": 8},
                # Forward-projecting Cylindrical Observatory Keep Tower (x=8..11, y=0..9)
                {"part": "si_tower_base_4w", "x": 8, "y": 8},
                {"part": "si_tower_shaft_4w", "x": 8, "y": 6},
                {"part": "si_tower_shaft_4w", "x": 8, "y": 4},
                {"part": "si_tower_obs_dome_4w", "x": 8, "y": 0},
            ],
        },
        # 6. si-bgen-wind-chime-sanctuary (cruciform_portico, M 8x7 = 56 cells)
        {
            "id": "si-bgen-wind-chime-sanctuary",
            "name": "풍경 소리 바람의 소신전",
            "topology": "cruciform_portico",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 3, "w": 2, "h": 1},
            "labels": {
                "ko": "바람의 소신전",
                "en": "WIND CHIME SHRINE",
                "ja": "風鈴の小神殿",
                "zh": "风铃小神殿",
            },
            "passableCells": [
                [0, 6], [1, 6], [6, 6], [7, 6],
                [3, 6], [4, 6],
            ],
            "tags": ["sky-island", "sanctuary", "shrine", "wind-chime", "portico"],
            "description": "황금 바람종과 백대리석 코린트 열주 포티코가 십자형으로 돌출하고 맑은 청슬레이트 박공 아래 대리석 전면 계단이 놓인 바람의 소신전",
            "stamps": [
                {"macro": "ridge_span", "x": 0, "y": 0, "w": 8, "left": "si_roof_hip_l", "mids": ["si_roof_hip_mA", "si_roof_hip_mB"], "right": "si_roof_hip_r"},
                {"macro": "wall_span", "x": 0, "y": 3, "w": 8, "left": "si_wall_marble2f_l", "mids": ["si_wall_marble2f_mA", "si_wall_marble2f_mB"], "right": "si_wall_marble2f_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 8, "left": "si_wall_marble1f_l", "mids": ["si_wall_marble1f_mB", "si_wall_marble1f_mA"], "right": "si_wall_marble1f_r"},
                {"part": "si_win_aether_lancet", "x": 1, "y": 4},
                {"part": "si_win_aether_lancet", "x": 6, "y": 4},
                {"macro": "gable_wing", "x": 2, "y": 0, "valley": "si_gable_valley_1h_4w", "valleyH": 1, "slopeRows": 0, "front": "si_gable_front_4w"},
                {"part": "si_portal_sanctuary_4w", "x": 2, "y": 3},
                {"part": "si_stair_marble_4w", "x": 2, "y": 6},
                {"part": "si_porch_col_fluted_3h", "x": 2, "y": 3},
                {"part": "si_porch_col_fluted_3h", "x": 5, "y": 3},
            ],
        },
        # 7. si-bgen-aether-crystal-atelier (canopy_annex, M 8x7 = 56 cells)
        {
            "id": "si-bgen-aether-crystal-atelier",
            "name": "부유석 에테르 세공 공방",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 4, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 3, "w": 2, "h": 1},
            "labels": {
                "ko": "에테르 세공공방",
                "en": "AETHER ATELIER",
                "ja": "エーテル細工工房",
                "zh": "以太晶石工坊",
            },
            "passableCells": [
                [0, 0], [4, 0], [5, 0], [6, 0], [7, 0],
                [2, 6], [7, 6], [4, 6], [5, 6],
            ],
            "tags": ["sky-island", "atelier", "crystal", "craft", "workshop", "canopy"],
            "description": "에테르 프리즘 유리 캐노피와 세공 진열창이 전면으로 돌출하고 좌측 하늘샘 연마 수조와 혼천의 크라운이 빛나는 부유석 에테르 세공 공방",
            "stamps": [
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "si_roof_hip_l", "mids": ["si_roof_hip_mB", "si_roof_glass_mC"], "right": "si_roof_hip_r"},
                {"part": "si_crown_astrolabe_3w", "x": 1, "y": 0},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 8, "left": "si_wall_marble1f_l", "mids": ["si_wall_marble1f_mA", "si_wall_marble1f_mB"], "right": "si_wall_marble1f_r"},
                {"part": "si_win_aether_lancet", "x": 1, "y": 4},
                {"part": "si_win_aether_lancet", "x": 2, "y": 4},
                {"part": "si_addon_skyspring_2w", "x": 0, "y": 5},
                {"part": "si_canopy_atelier_4w", "x": 3, "y": 3},
                {"part": "si_stair_marble_4w", "x": 3, "y": 6},
            ],
        },
        # 8. si-bgen-skyfarer-feather-inn (courtyard_u, L 10x8 = 80 cells)
        {
            "id": "si-bgen-skyfarer-feather-inn",
            "name": "천공 항해사 날개 여관",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 4, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 3, "w": 2, "h": 1},
            "labels": {
                "ko": "항해사 날개여관",
                "en": "SKYFARER INN",
                "ja": "空航士の翼宿",
                "zh": "天航者羽翼旅馆",
            },
            "passableCells": [
                [0, 0], [1, 0], [2, 0], [6, 0], [7, 0], [8, 0], [9, 0],
                [4, 6], [5, 6],
                [4, 7], [5, 7],
            ],
            "tags": ["sky-island", "inn", "tavern", "skyfarer", "courtyard"],
            "description": "동·서 쌍둥이 날개 객실동이 아늑한 ㄷ자 구름 중정을 감싸고 중앙 황동 비공정 승강 캐노피 현관이 여행자를 맞이하는 천공 항해사 여관",
            "stamps": [
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "si_roof_hip_l", "mids": ["si_roof_hip_mA", "si_roof_hip_mB"], "right": "si_roof_hip_r"},
                {"part": "si_crown_astrolabe_3w", "x": 3, "y": 0},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 10, "left": "si_wall_marble1f_l", "mids": ["si_wall_marble1f_mA", "si_wall_marble1f_mB"], "right": "si_wall_marble1f_r"},
                {"part": "si_portal_mooring_4w", "x": 3, "y": 3},
                # West & East Feather Guest Wings (x=0..3 and x=6..9, y=3..7 -> open ㄷ courtyard at x=4..5, y=6..7)
                {"macro": "ridge_span", "x": 0, "y": 3, "w": 4, "left": "si_roof_hip_l", "mids": [], "right": "si_roof_hip_r"},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 4, "left": "si_wall_marble1f_l", "mids": ["si_wall_marble1f_mA", "si_wall_marble1f_mB"], "right": "si_wall_marble1f_r"},
                {"part": "si_win_aether_lancet", "x": 1, "y": 6},
                {"part": "si_win_aether_lancet", "x": 2, "y": 6},
                {"macro": "ridge_span", "x": 6, "y": 3, "w": 4, "left": "si_roof_hip_l", "mids": [], "right": "si_roof_hip_r"},
                {"macro": "wall_span", "x": 6, "y": 6, "w": 4, "left": "si_wall_marble1f_l", "mids": ["si_wall_marble1f_mB", "si_wall_marble1f_mA"], "right": "si_wall_marble1f_r"},
                {"part": "si_win_aether_lancet", "x": 7, "y": 6},
                {"part": "si_win_aether_lancet", "x": 8, "y": 6},
            ],
        },
        # 9. si-bgen-sunstone-forge-pavilion (arcade_hall, M 9x7 = 63 cells)
        {
            "id": "si-bgen-sunstone-forge-pavilion",
            "name": "태양석 황금 대장간",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 4, "dy": 6, "w": 1, "h": 1},
            "signSlot": {"dx": 4, "dy": 4, "w": 1, "h": 1},
            "labels": {
                "ko": "태양석 대장간",
                "en": "SUNSTONE FORGE",
                "ja": "太陽石黄金鍛冶",
                "zh": "太阳石黄金锻坊",
            },
            "passableCells": [
                [0, 0], [1, 0], [2, 0], [6, 0], [7, 0], [8, 0],
                [1, 6], [7, 6],
            ],
            "tags": ["sky-island", "forge", "smith", "sunstone", "arcade"],
            "description": "1층 좌·우 개방 대리석 아케이드 안에서 태양석 황금 화로와 모루가 타오르고 지붕 위 혼천의 크라운이 태양광을 모으는 천공 대장간",
            "stamps": [
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 9, "left": "si_roof_hip_l", "mids": ["si_roof_hip_mB", "si_roof_hip_mA", "si_roof_hip_mB"], "right": "si_roof_hip_r"},
                {"part": "si_crown_astrolabe_3w", "x": 3, "y": 0},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 9, "left": "si_wall_marble2f_l", "mids": ["si_wall_marble2f_mB", "si_wall_marble2f_mA"], "right": "si_wall_marble2f_r"},
                {"part": "si_win_aether_lancet", "x": 1, "y": 4},
                {"part": "si_win_aether_lancet", "x": 7, "y": 4},
                {"part": "si_arcade_sunforge_3w", "x": 0, "y": 5},
                {"part": "si_arcade_sunforge_3w", "x": 6, "y": 5},
                {"part": "si_portal_sunforge_3w", "x": 3, "y": 4},
            ],
        },
        # 10. si-bgen-cloud-herb-conservatory (cloister_quad, L 10x8 = 80 cells)
        {
            "id": "si-bgen-cloud-herb-conservatory",
            "name": "구름 이슬 약초 유리정원",
            "topology": "cloister_quad",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 4, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 5, "w": 2, "h": 1},
            "labels": {
                "ko": "구름약초 유리원",
                "en": "CLOUD CONSERVATORY",
                "ja": "雲露薬草温室苑",
                "zh": "云露草药玻璃苑",
            },
            "passableCells": [
                [4, 4], [5, 4],
                [1, 7], [8, 7],
            ],
            "tags": ["sky-island", "conservatory", "herb", "greenhouse", "cloister"],
            "description": "청록 에테르 유리 채광 지붕의 온실 본관과 좌·우 회랑, 남측 백색 열주 아치문이 중앙 하늘샘 이슬 분수 정원을 ㅁ자로 감싸는 약초 유리정원",
            "stamps": [
                {"macro": "ridge_span", "x": 0, "y": 0, "w": 10, "left": "si_roof_hip_l", "mids": ["si_roof_glass_mC", "si_roof_hip_mB", "si_roof_glass_mC"], "right": "si_roof_hip_r"},
                {"macro": "wall_span", "x": 0, "y": 3, "w": 10, "left": "si_wall_marble1f_l", "mids": ["si_wall_marble1f_mA", "si_wall_marble1f_mB"], "right": "si_wall_marble1f_r"},
                {"part": "si_win_aether_lancet", "x": 4, "y": 3},
                {"part": "si_win_aether_lancet", "x": 5, "y": 3},
                # West & East Conservatory Wings (leaving x=4..5, y=4..5 open cloister fountain garden)
                {"macro": "ridge_span", "x": 0, "y": 2, "w": 4, "left": "si_roof_hip_l", "mids": [], "right": "si_roof_hip_r"},
                {"macro": "wall_span", "x": 0, "y": 5, "w": 4, "left": "si_wall_marble1f_l", "mids": ["si_wall_marble1f_mB", "si_wall_marble1f_mA"], "right": "si_wall_marble1f_mA"},
                {"macro": "ridge_span", "x": 6, "y": 2, "w": 4, "left": "si_roof_hip_l", "mids": [], "right": "si_roof_hip_r"},
                {"macro": "wall_span", "x": 6, "y": 5, "w": 4, "left": "si_wall_marble1f_mA", "mids": ["si_wall_marble1f_mA", "si_wall_marble1f_mB"], "right": "si_wall_marble1f_r"},
                {"part": "si_addon_skyspring_2w", "x": 4, "y": 4},
                {"part": "si_piloti_colonnade_3w", "x": 0, "y": 6},
                {"part": "si_piloti_colonnade_3w", "x": 7, "y": 6},
                {"part": "si_portal_sanctuary_4w", "x": 3, "y": 5},
            ],
        },
        # 11. si-bgen-star-cartography-hall (asymmetric_tower_l, M 9x7 = 63 cells)
        {
            "id": "si-bgen-star-cartography-hall",
            "name": "성좌 천구 지도 제작소",
            "topology": "asymmetric_tower_l",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 2, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 2, "dy": 3, "w": 2, "h": 1},
            "labels": {
                "ko": "성좌 지도제작소",
                "en": "STAR CARTOGRAPHY",
                "ja": "星座天球製図館",
                "zh": "星象天球制图馆",
            },
            "passableCells": [
                [0, 0], [1, 0], [2, 0], [3, 0], [4, 0],
                [0, 6], [2, 6], [3, 6],
            ],
            "tags": ["sky-island", "cartography", "observatory", "scholar", "tower"],
            "description": "우측 원통형 황금 리브 천구 관측탑과 좌측 유리 채광 해도 제도실 본채가 비대칭 ㄱ자로 결합된 성좌 천구 지도 제작소",
            "stamps": [
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 6, "left": "si_roof_hip_l", "mids": ["si_roof_glass_mC", "si_roof_hip_mB"], "right": "si_roof_hip_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "si_wall_marble1f_l", "mids": ["si_wall_marble1f_mA", "si_wall_marble1f_mB"], "right": "si_wall_marble1f_r"},
                {"part": "si_win_aether_lancet", "x": 0, "y": 4},
                {"part": "si_canopy_atelier_4w", "x": 1, "y": 3},
                {"part": "si_stair_marble_4w", "x": 1, "y": 6},
                # Forward-projecting Star-Cartography Cylindrical Dome Tower (x=5..8, y=0..6)
                {"part": "si_tower_base_4w", "x": 5, "y": 5},
                {"part": "si_tower_shaft_4w", "x": 5, "y": 3},
                {"part": "si_tower_obs_dome_4w", "x": 5, "y": 0},
            ],
        },
    ]


def main() -> None:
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
        "kitId": "sky-island-bgen-v1",
        "title": "천공 부유섬(sky_island) 조립형 중·대형(M·L·XL) 건축 키트 v1",
        "summary": "백대리석·황금 코니스·청슬레이트/마력석 지붕 모듈 34종 + 11대 천공 부유섬 복합 건축물",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": PALETTE_REL,
        "partsDir": "parts",
        "assembledDir": "assembled",
        "tags": ["sky-island", "celestial", "marble", "aether", "buildings", "modular", "3/4", "building-gen"],
        "parts": parts_manifest,
        "compounds": build_compounds(),
    }
    kit_path = OUT_ROOT / "kit.json"
    kit_path.write_text(json.dumps(kit_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[w6_sky_bgen] generated {len(parts_manifest)} parts & {len(kit_doc['compounds'])} compounds -> {kit_path}")


if __name__ == "__main__":
    main()
