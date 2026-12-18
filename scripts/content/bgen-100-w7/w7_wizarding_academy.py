#!/usr/bin/env python3
"""Wave-7 Wizarding Academy & Magical Quarter Modular Kit (`wizarding-world-bgen-v1`).

Authors ~46 hand-sculpted 3/4 RPG architectural parts (`wz_*`) and 5 flagship L/XL compounds
across 5 distinct canonical topologies:
  1. `wz-bgen-astronomy-great-hall`    (`asymmetric_tower_l`, XL 16x12)
  2. `wz-bgen-herbology-glass-cloister`(`cloister_quad`,       L 14x10)
  3. `wz-bgen-diagon-spellbook-arcade` (`arcade_hall`,         L 14x9)
  4. `wz-bgen-owlery-dorm-skybridge`   (`skybridge_twin`,      L 14x10)
  5. `wz-bgen-potions-boathouse-terrace`(`terrace_acropolis`,  L 14x10)

Strictly locked 100% to `harness/building-gen/palettes/fable-city.json` (pv=0, av=0, pb=0)
and v3 pixel craft (`P1~P10` & `C1~C6`):
  - `P7`: `hip_34` (3 roof families: Highland Slate, Verdigris Glasshouse, Whimsical Tudor) &
          `radial_34` (Conical Astronomy Spire, Owlery Belfry Spire, Botanical Glass Cupola, Cylindrical Base)
  - `P8`: Mossy dark Highland granite plinths & ground contact shadows (`botLum <= 95`)
  - `P9`: Top-down soot-flue castle stone & crooked red-brick wizarding chimneys (`□` + `■`)
  - `P10` + `C5`: Full-height stepped Gothic castle buttresses (`wz_buttress_gothic_4h`)
  - `C6`: Stair Overbite (`wz_stair_castle_4w`, `wz_terrace_potions_grand_stair_6w` — zero shadow-cut stairs!)
  - 4-locale `signSlot` + `labels` (`ko`, `en`, `ja`, `zh`) on every compound.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
BGEN_ROOT = ROOT / "harness" / "building-gen"
if str(BGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(BGEN_ROOT))

from building_gen.assemble import AssembledCompound, assemble_compound  # noqa: E402
from building_gen.gates import verify_parts_collection  # noqa: E402
from building_gen.palette import TILE_SIZE, LoadedPalette, load_palette, verify_part_image  # noqa: E402

PALETTE_PATH = BGEN_ROOT / "palettes" / "fable-city.json"
KIT_DIR = ROOT / "tiledata" / "wizarding-world" / "bgen-v1"
PARTS_DIR = KIT_DIR / "parts"
ASSEMBLED_DIR = KIT_DIR / "assembled"
KIT_PATH = KIT_DIR / "kit.json"

RGB = tuple[int, int, int]


def _h2(x: int, y: int, seed: int = 1) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class Canvas:
    """Deterministic RGBA pixel buffer locked to `fable-city.json` ramps."""

    def __init__(self, w_tiles: int, h_tiles: int, pal: LoadedPalette) -> None:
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

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


# ===========================================================================
# Shared Wizarding Material Shaders (`fable-city.json` zero-dark0 craft!)
# ===========================================================================


def slate_shingle_px(cv: Canvas, x: int, y: int, *, tone: int = 0, seed: int = 11) -> RGB:
    """Highland Wizarding Castle scalloped blue-slate roof shingles (`navy[1..5]` + `tile[2..6]`, zero dark0!)."""
    row = y // 4
    cy = y % 4
    stag = (row % 2) * 2
    sx = (x + stag) % 4
    hv = _h2((x + stag) // 4, row, seed)

    if tone > 0:
        # Sunlit West slope
        if sx == 3 or cy == 3:
            return cv.c("navy", 2) if (sx == 3 and cy == 3) else cv.c("tile", 2)
        if cy == 0 and sx in (0, 1) and hv % 9 == 0:
            return cv.c("blue", 4)
        return cv.c("tile", 5) if cy == 0 else (cv.c("navy", 4) if sx in (0, 1) else cv.c("tile", 3))

    if tone < 0:
        # Shaded East slope
        if sx == 3 or cy == 3:
            return cv.c("navy", 1)
        return cv.c("tile", 2) if (cy == 0 and sx in (0, 1)) else cv.c("kawara", 1 if cy == 2 else 2)

    # Front main slope
    if sx == 3:
        return cv.c("navy", 1)
    if cy == 3:
        return cv.c("navy", 1) if sx == 2 else cv.c("navy", 2)
    glint = hv % 23 == 0
    dark_t = hv % 7 == 0
    if cy == 0:
        if glint and sx in (0, 1):
            return cv.c("blue", 4)
        return cv.c("tile", 3 if dark_t else 4) if sx in (0, 1) else cv.c("navy", 3)
    if cy == 1:
        return cv.c("navy", 4 if (glint and sx == 0) else 3) if sx in (0, 1) else cv.c("tile", 2)
    return cv.c("tile", 2) if not dark_t else cv.c("navy", 2)


def castle_ashlar_px(cv: Canvas, x: int, y: int, *, shade: int = 0, mossy: bool = False, seed: int = 23) -> RGB:
    """Warm Highland buff-sandstone & granite castle ashlar (`concrete[2..6]`, `stone[2..6]`, `cream[2..5]`).

    16px-seamless staggered courses (`[0,5,11,16,21,27,32]`) with soft mortar (`stone[2..3]`, zero dark0!).
    """
    courses = ((0, 5, (0, 8)), (5, 11, (4, 12)), (11, 16, (2, 10)), (16, 21, (6, 14)), (21, 27, (1, 9)), (27, 32, (5, 13)))
    ym = y % 32
    xm = x % 16
    ci = 0
    y0, y1, (j0, j1) = courses[0]
    for idx, (cy0, cy1, cj) in enumerate(courses):
        if cy0 <= ym < cy1:
            ci, y0, y1, (j0, j1) = idx, cy0, cy1, cj
            break
    is_vj = xm in (j0, j1)
    blk = 0 if (j0 <= xm < j1) else 1
    hv = _h2(blk + (x // 16) * 3, ci + (y // 32) * 7, seed)

    if ym == y1 - 1 or is_vj:
        if mossy and ym >= 20 and (hv + xm) % 5 == 0:
            return cv.c("moss", 2 if shade >= 0 else 1)
        return cv.c("stone", 2 if shade < 0 else 3) if (xm + ci) % 3 == 0 else cv.c("concrete", 2 if shade < 0 else 3)

    if mossy and y >= 18 and (hv % 6 == 0) and ym >= y1 - 2:
        return cv.c("moss", 3 if shade >= 0 else 2)

    lit_pool = (cv.c("concrete", 6), cv.c("stone", 6), cv.c("cream", 4), cv.c("concrete", 5))
    mid_pool = (cv.c("concrete", 5), cv.c("stone", 5), cv.c("concrete", 4), cv.c("cream", 3), cv.c("stone", 4))
    shd_pool = (cv.c("concrete", 3), cv.c("stone", 3), cv.c("pavement", 3), cv.c("concrete", 4))

    if shade > 0:
        col = lit_pool[hv % len(lit_pool)]
    elif shade < 0:
        col = shd_pool[hv % len(shd_pool)]
    else:
        col = mid_pool[hv % len(mid_pool)]

    if ym == y0 and (hv % 4 == 0) and shade >= 0:
        return cv.c("cream", 5)
    return col


def paint_dark_granite_plinth(cv: Canvas, x0: int, x1: int, y_bot: int, *, mossy: bool = False) -> None:
    """Grounded 4px dark Highland granite plinth (`y_bot-3..y_bot`, `botLum <= 46 <= 95` -> P8!)."""
    for xx in range(x0, x1 + 1):
        joint = ((xx - x0 + 3) % 7 == 0) and (x0 < xx < x1)
        if mossy and (xx % 5 in (1, 2)):
            cv.px(xx, y_bot - 3, cv.c("moss", 2))
            cv.px(xx, y_bot - 2, cv.c("moss", 1))
        else:
            cv.px(xx, y_bot - 3, cv.c("concrete", 4) if not joint else cv.c("pavement", 2))
            cv.px(xx, y_bot - 2, cv.c("pavement", 2) if not joint else cv.c("pavement", 1))
        cv.px(xx, y_bot - 1, cv.c("asphalt", 1) if not joint else cv.c("pavement", 0))
        cv.px(xx, y_bot, cv.c("kuro", 1) if (xx % 2 == 0) else cv.c("asphalt", 0))


def paint_bronze_ridge(cv: Canvas, x0: int, x1: int, y_top: int) -> None:
    """3px ornate gilded-bronze castle roof ridge cresting."""
    for x in range(x0, x1 + 1):
        finial = (x % 8) == 3
        cv.px(x, y_top, cv.c("yellow", 4) if finial else cv.c("cedar", 4))
        cv.px(x, y_top + 1, cv.c("yellow", 3) if (x % 2 == 0) else cv.c("cedar", 5))
        cv.px(x, y_top + 2, cv.c("wood", 3))


def paint_castle_eave_cornice(cv: Canvas, x0: int, x1: int, y0: int) -> None:
    """5px Gothic stone corbel & dentil eave cornice (`y0..y0+4`, bottom 2 rows 100% opaque)."""
    for x in range(x0, x1 + 1):
        tooth = (x % 4) in (0, 1, 2)
        cv.px(x, y0, cv.c("concrete", 6))
        cv.px(x, y0 + 1, cv.c("stone", 5) if tooth else cv.c("concrete", 4))
        cv.px(x, y0 + 2, cv.c("concrete", 5) if tooth else cv.c("pavement", 2))
        cv.px(x, y0 + 3, cv.c("stone", 4) if tooth else cv.c("pavement", 1))
        cv.px(x, y0 + 4, cv.c("pavement", 2))


# ===========================================================================
# 1. Highland Castle Roofs, Gables, Walls, Buttress, Chimneys & Spires
# ===========================================================================


def build_castle_core_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    # --- 1..4. Highland Blue-Slate 3/4 Hip Roof (`wz_roof_slate_l`, `mA`, `mB`, `r`) ---
    for side in ("l", "r"):
        cv = Canvas(2, 3, pal)
        is_l = side == "l"
        for y in range(4, 43):
            outer = int(round((1.0 - (y - 4) / 15.0) * 24)) if y < 19 else 0
            t_rib = (y - 4) / 38.0
            rib = int(round(25 * (1.0 - t_rib) + 1 * t_rib))
            if is_l:
                for x in range(outer, 32):
                    if y <= 6 and x >= rib:
                        col = cv.c("yellow", 3) if y == 5 else cv.c("cedar", 4 if y == 4 else 3)
                    elif x in (rib - 1, rib):
                        col = cv.c("yellow", 3) if x == rib - 1 else cv.c("cedar", 3)
                    elif x < rib - 1:
                        col = cv.c("navy", 1) if x == outer and y >= 19 else slate_shingle_px(cv, x, y - 4, tone=1, seed=31)
                    else:
                        col = cv.c("tile", 4) if y == 41 else (cv.c("navy", 1) if y == 42 else slate_shingle_px(cv, x, y - 7, tone=0, seed=31))
                    cv.px(x, y, col)
            else:
                x_end = 31 - outer
                rib_r = 31 - rib
                for x in range(0, x_end + 1):
                    if y <= 6 and x <= rib_r:
                        col = cv.c("yellow", 3) if y == 5 else cv.c("cedar", 4 if y == 4 else 3)
                    elif x in (rib_r, rib_r + 1):
                        col = cv.c("cedar", 4) if x == rib_r else cv.c("wood", 2)
                    elif x > rib_r + 1:
                        col = cv.c("navy", 1) if x == x_end else slate_shingle_px(cv, x, y - 4, tone=-1, seed=31)
                    else:
                        col = cv.c("tile", 4) if y == 41 else (cv.c("navy", 1) if y == 42 else slate_shingle_px(cv, x, y - 7, tone=0, seed=31))
                    cv.px(x, y, col)
        paint_castle_eave_cornice(cv, 0, 31, 43)
        out.append((
            {
                "id": f"wz_roof_slate_{side}",
                "name": f"마법학교 청슬레이트 3/4 우진각지붕 {'좌' if is_l else '우'}측",
                "role": "roof_left" if is_l else "roof_right",
                "w": 2,
                "h": 3,
                "projection": "hip_34",
                "minSideEavePx": 22,
            },
            cv.to_image(),
        ))

    for var in ("A", "B"):
        cv = Canvas(1, 3, pal)
        paint_bronze_ridge(cv, 0, 15, 4)
        for y in range(7, 41):
            for x in range(16):
                cv.px(x, y, slate_shingle_px(cv, x, y - 7, tone=0, seed=(31 if var == "A" else 57)))
        cv.hline(0, 15, 41, cv.c("tile", 4))
        cv.hline(0, 15, 42, cv.c("navy", 1))
        if var == "B":
            # Pointed witch-hat slate dormer window (`x=4..11, y=18..31`) glowing warm candle-gold!
            for x in range(4, 12):
                ty = 18 + int(abs(x - 7.5) * 1.1)
                cv.px(x, ty, cv.c("cedar", 5) if x < 8 else cv.c("wood", 3))
                cv.px(x, ty + 1, cv.c("concrete", 6) if x < 8 else cv.c("stone", 4))
            cv.rect(5, 23, 10, 29, cv.c("stone", 5))
            cv.rect(6, 24, 9, 28, cv.c("yellow", 4))
            cv.px(6, 24, cv.c("yellow", 5))
            cv.vline(7, 24, 28, cv.c("wood", 3))
            cv.hline(4, 11, 30, cv.c("concrete", 5))
        paint_castle_eave_cornice(cv, 0, 15, 43)
        out.append((
            {"id": f"wz_roof_slate_m{var}", "name": f"마법학교 청슬레이트 지붕 중앙 {var}", "role": "roof_mid", "w": 1, "h": 3},
            cv.to_image(),
        ))

    # --- 5..7. Castle Gable Wing (`wz_gable_castle_valley_4w`, `wz_gable_potions_front_4w`) ---
    def _castle_gable_px(cv: Canvas, x: int, y: int) -> RGB:
        ym = y % 16
        if x in (0, 63):
            return cv.c("navy", 1)
        if x == 31:
            return cv.c("yellow", 3) if ym % 8 != 0 else cv.c("cedar", 4)
        if x == 32:
            return cv.c("cedar", 4) if ym % 8 != 0 else cv.c("wood", 3)
        if x == 33:
            return cv.c("navy", 1)
        if x < 31:
            u = (ym + ((31 - x) * 3) // 4) % 16
            ru = u % 4
            sx = (x + ((u // 4) % 2) * 2) % 4
            return cv.c("tile", 3) if ru == 0 else (cv.c("tile", 5) if sx in (1, 2) else cv.c("navy", 4))
        u = (ym + ((x - 32) * 3) // 4) % 16
        ru = u % 4
        sx = (x + ((u // 4) % 2) * 2) % 4
        return cv.c("navy", 1) if ru == 0 else (cv.c("tile", 2) if sx in (1, 2) else cv.c("kawara", 2))

    cv_gv = Canvas(4, 2, pal)
    for x in range(64):
        e = int(round((abs(x + 0.5 - 32.0) / 32.0) * 28))
        for y in range(e, 32):
            cv_gv.px(x, y, _castle_gable_px(cv_gv, x, y))
        cv_gv.px(x, e, cv_gv.c("yellow", 3) if x == 31 else cv_gv.c("navy", 1))
    out.append((
        {"id": "wz_gable_castle_valley_4w", "name": "마법학교 청슬레이트 박공 골(^) 4w", "role": "gable_valley", "w": 4, "h": 2},
        cv_gv.to_image(),
    ))

    cv_gp = Canvas(4, 2, pal)
    for x in range(64):
        ef = 2 + int(round((abs(x + 0.5 - 32.0) / 32.0) * 22))
        for y in range(0, min(32, ef)):
            cv_gp.px(x, y, _castle_gable_px(cv_gp, x, y))
        if ef < 32:
            cv_gp.px(x, ef, cv_gp.c("concrete", 6) if x < 32 else cv_gp.c("stone", 5))
        if ef + 1 < 32:
            cv_gp.px(x, ef + 1, cv_gp.c("stone", 4))
        for y in range(ef + 2, 32):
            if x <= 2:
                cv_gp.px(x, y, cv_gp.c("concrete", 6))
            elif x >= 61:
                cv_gp.px(x, y, cv_gp.c("pavement", 2))
            else:
                cv_gp.px(x, y, cv_gp.c("concrete", 5) if y == 29 else (cv_gp.c("pavement", 2) if y >= 30 else castle_ashlar_px(cv_gp, x, y, shade=0, seed=61)))
    # Glowing Emerald Serpent/Cauldron Rose Oculus (`cx=31.5, cy=18.0, r=5.6`)
    for y in range(12, 25):
        for x in range(25, 39):
            d = math.hypot(x - 31.5, y - 18.0)
            if 4.5 <= d <= 5.8:
                cv_gp.px(x, y, cv_gp.c("concrete", 6) if x < 32 else cv_gp.c("pavement", 2))
            elif d < 4.5:
                cv_gp.px(x, y, cv_gp.c("green", 5) if d < 1.8 else (cv_gp.c("teal", 4) if (x + y) % 2 == 0 else cv_gp.c("green", 2)))
    out.append((
        {"id": "wz_gable_potions_front_4w", "name": "마법약 연구동 에메랄드 장미창 박공 4w", "role": "gable_front", "w": 4, "h": 2},
        cv_gp.to_image(),
    ))

    # --- 8..16. Castle Ashlar Walls (`2F`, `1F Plinth`, `Mossy`, `Band`, & `4h Gothic Buttress`) ---
    for kind in ("l", "mA", "mB", "r"):
        cv = Canvas(1, 2, pal)
        x0 = 2 if kind == "l" else 0
        x1 = 13 if kind == "r" else 15
        seed = 71 if kind != "mB" else 97
        for y in range(32):
            q_long = ((y // 5) % 2) == 0
            for x in range(x0, x1 + 1):
                if kind == "l" and x <= (6 if q_long else 4):
                    col = cv.c("stone", 3) if y % 5 == 4 else (cv.c("concrete", 6) if x == 2 else cv.c("cream", 4))
                elif kind == "r" and x >= (9 if q_long else 11):
                    col = cv.c("pavement", 2) if (y % 5 == 4 or x == 13) else cv.c("concrete", 4)
                else:
                    col = castle_ashlar_px(cv, x, y, shade=(1 if kind == "l" else (-1 if kind == "r" else 0)), seed=seed)
                cv.px(x, y, col)
        if kind == "mB":
            # Subtle carved stone heraldic quatrefoil block (`x=5..10, y=12..17`)
            cv.rect(5, 12, 10, 16, cv.c("stone", 4))
            cv.px(7, 14, cv.c("yellow", 3))
            cv.px(8, 14, cv.c("cedar", 4))
        role = "wall_left" if kind == "l" else ("wall_right" if kind == "r" else "wall_mid")
        out.append(({"id": f"wz_wall_castle2f_{kind}", "name": f"마법성채 마름돌 외벽 {kind}", "role": role, "w": 1, "h": 2}, cv.to_image()))

    for kind in ("l", "m", "r"):
        cv = Canvas(1, 2, pal)
        x0 = 2 if kind == "l" else 0
        x1 = 13 if kind == "r" else 15
        for y in range(28):
            q_long = ((y // 5) % 2) == 0
            for x in range(x0, x1 + 1):
                if kind == "l" and x <= (6 if q_long else 4):
                    col = cv.c("stone", 3) if y % 5 == 4 else cv.c("concrete", 6)
                elif kind == "r" and x >= (9 if q_long else 11):
                    col = cv.c("pavement", 2) if (y % 5 == 4 or x == 13) else cv.c("concrete", 4)
                else:
                    col = castle_ashlar_px(cv, x, y, shade=0, mossy=True, seed=83)
                cv.px(x, y, col)
        paint_dark_granite_plinth(cv, x0, x1, 31, mossy=True)
        role = "wall_left" if kind == "l" else ("wall_right" if kind == "r" else "wall_mid")
        out.append((
            {"id": f"wz_wall_castle1f_{kind}", "name": f"마법성채 이끼 화강암 1층 외벽 {kind}", "role": role, "w": 1, "h": 2, "grounded": True},
            cv.to_image(),
        ))

    for kind in ("l", "m", "r"):
        cv = Canvas(1, 1, pal)
        x0 = 1 if kind == "l" else 0
        x1 = 14 if kind == "r" else 15
        wx0 = 2 if kind == "l" else 0
        wx1 = 13 if kind == "r" else 15
        for x in range(x0, x1 + 1):
            tooth = (x % 4) in (0, 1, 2)
            cv.px(x, 0, cv.c("concrete", 6))
            cv.px(x, 1, cv.c("cream", 4))
            cv.px(x, 2, cv.c("concrete", 5) if tooth else cv.c("pavement", 2))
            cv.px(x, 3, cv.c("stone", 4) if tooth else cv.c("pavement", 1))
            cv.px(x, 4, cv.c("pavement", 2))
        for y in range(5, 16):
            for x in range(wx0, wx1 + 1):
                cv.px(x, y, cv.c("stone", 3) if y == 5 else castle_ashlar_px(cv, x, y, shade=0, seed=89))
        role = "band_left" if kind == "l" else ("band_right" if kind == "r" else "band_mid")
        out.append(({"id": f"wz_band_castle_{kind}", "name": f"마법성채 코니스 띠 {kind}", "role": role, "w": 1, "h": 1}, cv.to_image()))

    # Stepped Full-Height Gothic Castle Buttress (`1x4` = 16x64, `porch_column`, `64px` unbroken `y=0..63` -> P10 + C5!)
    cv_bt = Canvas(1, 4, pal)
    for y in range(64):
        if y <= 3:
            xa, xb = 3, 12
        elif y < 28:
            xa, xb = 5, 10
        elif y <= 32:
            xa, xb = 4, 11
        elif y < 58:
            xa, xb = 4, 11
        else:
            xa, xb = 2, 13
        joint = y in (12, 21, 30, 41, 50, 58)
        for x in range(xa, xb + 1):
            u = (x - xa) / max(1.0, xb - xa)
            if y in (0, 28, 58):
                col = cv.c("concrete", 6) if u < 0.6 else cv.c("stone", 4)
            elif y >= 61:
                col = cv.c("pavement", 2 if y == 61 else (1 if y == 62 else 0))
            elif joint:
                col = cv.c("stone", 3)
            else:
                col = cv.c("cream", 5) if u < 0.25 else (cv.c("concrete", 5) if u < 0.65 else (cv.c("stone", 4) if u < 0.85 else cv.c("pavement", 2)))
            cv_bt.px(x, y, col)
        if xb + 1 < 16 and 4 <= y <= 59:
            cv_bt.px(xb + 1, y, cv.c("stone", 2))
    out.append((
        {"id": "wz_buttress_gothic_4h", "name": "마법성채 2단 단차 고딕 석조 부벽 4h", "role": "porch_column", "w": 1, "h": 4, "minShaftPx": 58},
        cv_bt.to_image(),
    ))

    # Full 5-Tile Stepped Gothic Castle Buttress (`1x5` = 16x80, `porch_column`, `79px` `y=0..78` -> P10 + C5 to ground plinth!)
    cv_bt5 = Canvas(1, 5, pal)
    for y in range(79):
        if y <= 3:
            xa, xb = 3, 12
        elif y < 32:
            xa, xb = 5, 10
        elif y <= 36:
            xa, xb = 4, 11
        elif y < 73:
            xa, xb = 4, 11
        else:
            xa, xb = 2, 13
        joint = y in (12, 22, 34, 46, 58, 68, 74)
        for x in range(xa, xb + 1):
            u = (x - xa) / max(1.0, xb - xa)
            if y in (0, 32, 73):
                col = cv_bt5.c("concrete", 6) if u < 0.6 else cv_bt5.c("stone", 4)
            elif y >= 76:
                col = cv_bt5.c("pavement", 2 if y == 76 else (1 if y == 77 else 0))
            elif joint:
                col = cv_bt5.c("stone", 3)
            else:
                col = cv_bt5.c("cream", 5) if u < 0.25 else (cv_bt5.c("concrete", 5) if u < 0.65 else (cv_bt5.c("stone", 4) if u < 0.85 else cv_bt5.c("pavement", 2)))
            cv_bt5.px(x, y, col)
        if xb + 1 < 16 and 4 <= y <= 74:
            cv_bt5.px(xb + 1, y, cv_bt5.c("stone", 2))
    out.append((
        {"id": "wz_buttress_gothic_5h", "name": "마법성채 전고 2단 단차 고딕 석조 부벽 5h", "role": "porch_column", "w": 1, "h": 5, "minShaftPx": 72},
        cv_bt5.to_image(),
    ))

    # --- 17. Top-Down Castle Stone Chimney (`wz_chimney_castle_stone`, 2x2, chimney_topdown — P9!) ---
    cv_ch = Canvas(2, 2, pal)
    for x0, yt, yb in ((4, 1, 28), (18, 3, 29)):
        cv_ch.hline(x0, x0 + 8, yt, cv.c("concrete", 5))
        for fy in (yt + 1, yt + 2):
            cv_ch.px(x0 - 1, fy, cv.c("concrete", 5))
            cv_ch.px(x0, fy, cv.c("coolwhite", 5))
            # Deep soot flue well `■` (`kuro[0]` L=19.0 <= 50!)
            cv_ch.hline(x0 + 1, x0 + 6, fy, cv.c("kuro", 0))
            cv_ch.px(x0 + 7, fy, cv.c("stone", 4))
            cv_ch.px(x0 + 8, fy, cv.c("pavement", 2))
        # Sunlit front 3/4 rim `□` (`coolwhite[5]` L=238 >= 95!)
        cv_ch.hline(x0 - 1, x0 + 8, yt + 3, cv.c("coolwhite", 5))
        cv_ch.px(x0 + 8, yt + 3, cv.c("pavement", 2))
        cv_ch.hline(x0 - 1, x0 + 8, yt + 4, cv.c("stone", 4))
        cv_ch.hline(x0, x0 + 8, yt + 5, cv.c("pavement", 1))
        for sy in range(yt + 6, yb):
            for sx in range(x0, x0 + 8):
                is_m = ((sy - yt) % 4) == 3
                cv_ch.px(sx, sy, cv.c("pavement", 2) if sx >= x0 + 6 else (cv.c("stone", 3) if is_m else cv.c("concrete", 5 if sx < x0 + 3 else 4)))
        cv_ch.hline(x0 - 1, x0 + 8, yb, cv.c("pavement", 2))
    out.append((
        {"id": "wz_chimney_castle_stone", "name": "마법성채 쌍둥이 화강암 연통 굴뚝", "role": "chimney_topdown", "w": 2, "h": 2},
        cv_ch.to_image(),
    ))

    # --- 18..20. Great Hall Candlelit Lancet, Emerald Potions Lancet, Portal, & Overbite Stair ---
    cv_wc = Canvas(2, 2, pal)
    for y in range(2, 28):
        hw = 2.0 + (((y - 2) / 9.0) ** 0.72) * 10.0 if y < 11 else 12.0
        xl, xr = max(4, int(round(15.5 - hw))), min(27, int(round(15.5 + hw)))
        for x in range(xl, xr + 1):
            if x in (xl, xl + 1):
                col = cv.c("concrete", 6) if x == xl else cv.c("cream", 4)
            elif x in (xr - 1, xr):
                col = cv.c("stone", 4) if x == xr - 1 else cv.c("pavement", 2)
            elif x in (15, 16) and y >= 10:
                col = cv.c("concrete", 5) if x == 15 else cv.c("stone", 3)
            elif y < 10 and math.hypot(x - 15.5, y - 7.5) <= 2.8:
                col = cv.c("yellow", 5) if math.hypot(x - 15.5, y - 7.5) <= 1.3 else cv.c("orange", 4)
            elif y in (15, 21):
                col = cv.c("pavement", 2)
            else:
                # Warm golden floating-candle glow inside tall stained-glass lancets!
                is_candle = (x in (9, 12, 19, 22)) and (y in (12, 13, 18, 19, 24))
                is_flame = (x in (9, 12, 19, 22)) and (y in (11, 17, 23))
                if is_flame:
                    col = cv.c("yellow", 5)
                elif is_candle:
                    col = cv.c("white", 6)
                elif y >= 18:
                    col = cv.c("yellow", 4) if (x + y) % 2 == 0 else cv.c("orange", 4)
                else:
                    col = cv.c("blue", 4) if (x + y) % 4 == 0 else cv.c("navy", 3)
            cv_wc.px(x, y, col)
    cv_wc.hline(3, 28, 28, cv_wc.c("concrete", 6))
    cv_wc.hline(4, 27, 29, cv_wc.c("pavement", 2))
    out.append((
        {"id": "wz_win_candle_lancet_2w", "name": "마법학교 공중촛불 스테인드글라스 쌍창", "role": "window", "w": 2, "h": 2},
        cv_wc.to_image(),
    ))

    cv_wp = Canvas(2, 2, pal)
    for y in range(2, 28):
        hw = 2.0 + (((y - 2) / 9.0) ** 0.72) * 10.0 if y < 11 else 12.0
        xl, xr = max(4, int(round(15.5 - hw))), min(27, int(round(15.5 + hw)))
        for x in range(xl, xr + 1):
            if x in (xl, xl + 1, xr - 1, xr):
                col = cv_wp.c("concrete", 6) if x <= xl + 1 else cv_wp.c("pavement", 2)
            elif x in (15, 16) and y >= 10:
                col = cv_wp.c("stone", 4)
            elif y in (15, 21):
                col = cv_wp.c("pavement", 1)
            else:
                # Slytherin/Potions emerald & cauldron-vapor teal glow!
                col = cv_wp.c("green", 5) if ((x + y) % 5 == 0 and y >= 16) else (cv_wp.c("teal", 4) if y >= 16 else cv_wp.c("teal", 2))
            cv_wp.px(x, y, col)
    cv_wp.hline(3, 28, 28, cv_wp.c("concrete", 5))
    cv_wp.hline(4, 27, 29, cv_wp.c("pavement", 1))
    out.append((
        {"id": "wz_win_potions_emerald_2w", "name": "마법약 연구동 에메랄드 고딕 쌍창", "role": "window", "w": 2, "h": 2},
        cv_wp.to_image(),
    ))

    # --- 21. Great Hall Griffon/Phoenix Arch Portal (`wz_portal_great_hall`, 4x3 = 64x48, grand_portal) ---
    cv_ghp = Canvas(4, 3, pal)
    for y in range(48):
        for x in range(64):
            cv_ghp.px(x, y, castle_ashlar_px(cv_ghp, x, y, shade=0, mossy=(y >= 34), seed=101))
    # Pointed Gothic gabled hood-mold (`y=1..18`) + Golden Phoenix Crest (`cx=31.5, cy=8`)
    for x in range(8, 56):
        hy = 2 + int(abs(x - 31.5) * 0.65)
        cv_ghp.px(x, hy, cv_ghp.c("concrete", 6) if x < 32 else cv_ghp.c("stone", 5))
        cv_ghp.px(x, hy + 1, cv_ghp.c("cream", 4) if x < 32 else cv_ghp.c("pavement", 2))
    for dy in range(-3, 4):
        for dx in range(-4, 5):
            if abs(dx) + abs(dy) <= 4:
                cv_ghp.px(31 + dx, 10 + dy, cv_ghp.c("yellow", 5 if dy <= 0 else 3))

    # Pointed Gothic Oak Great Hall Doors (`x=16..47, y=14..43`) + Sunlit Flagstone Landing (`y=44..47`, C6-safe!)
    for y in range(14, 44):
        hw = 3.0 + ((y - 14) / 10.0) * 13.0 if y < 24 else 16.0
        for x in range(13, 51):
            adx = abs(x - 31.5)
            if hw < adx <= hw + 2.8:
                cv_ghp.px(x, y, cv_ghp.c("concrete", 6) if x < 32 else cv_ghp.c("stone", 4))
            elif adx <= hw:
                if y < 23:
                    cv_ghp.px(x, y, cv_ghp.c("yellow", 4) if adx < 4.5 else (cv_ghp.c("blue", 4) if (x + y) % 2 == 0 else cv_ghp.c("navy", 3)))
                elif x in (31, 32):
                    cv_ghp.px(x, y, cv_ghp.c("yellow", 3) if x == 31 else cv_ghp.c("darkwood", 1))
                elif y in (27, 34, 40):
                    cv_ghp.px(x, y, cv_ghp.c("yellow", 4) if x % 5 == 0 else cv_ghp.c("steel", 2))
                else:
                    cv_ghp.px(x, y, cv_ghp.c("wood", 5 if (x % 4 == 1 and x < 32) else (4 if x < 32 else 3)))

    # Flanking Crimson/Gold House Banners (`x=4..8` & `x=55..59`) + Crest Sign Plaque (`x=50..60, y=18..27` -> dx=8, dy=8)
    for bx0 in (4, 55):
        cv_ghp.hline(bx0 - 1, bx0 + 5, 15, cv_ghp.c("yellow", 4))
        for by in range(16, 32):
            for bdx in range(5):
                if by >= 30 and bdx in (0, 4):
                    continue
                cv_ghp.px(bx0 + bdx, by, cv_ghp.c("yellow", 4) if bdx == 2 and 20 <= by <= 25 else cv_ghp.c("red", 3 if bdx < 3 else 2))
    cv_ghp.rect(50, 18, 60, 27, cv_ghp.c("darkwood", 2))
    cv_ghp.rect(51, 19, 59, 26, cv_ghp.c("navy", 3))
    cv_ghp.rect(53, 21, 57, 24, cv_ghp.c("yellow", 4))

    paint_dark_granite_plinth(cv_ghp, 0, 11, 47, mossy=True)
    paint_dark_granite_plinth(cv_ghp, 52, 63, 47, mossy=True)
    # Sunlit Flagstone Threshold (`x=12..51, y=44..47`, L > 175 -> C6 Stair Overbite!)
    for ym in range(44, 48):
        cv_ghp.hline(12, 51, ym, cv_ghp.c("concrete", 6 if ym <= 45 else 5))
    out.append((
        {"id": "wz_portal_great_hall", "name": "마법학교 대연회장 불사조 고딕 대문", "role": "grand_portal", "w": 4, "h": 3},
        cv_ghp.to_image(),
    ))

    # --- 22. Overbite Castle Approach Stair (`wz_stair_castle_4w`, 4x1 = 64x16, terrace_stair, grounded=True) ---
    cv_cs = Canvas(4, 1, pal)
    for y in range(16):
        sy = y % 4
        for x in range(4, 60):
            if x <= 11 or x >= 52:
                cv_cs.px(x, y, cv_cs.c("kuro", 1) if y == 15 else (cv_cs.c("pavement", 1) if y == 14 else cv_cs.c("concrete", 5 if x <= 11 else 4)))
            elif y == 15:
                cv_cs.px(x, y, cv_cs.c("kuro", 1))
            elif y == 14:
                cv_cs.px(x, y, cv_cs.c("pavement", 1))
            elif sy == 0:
                cv_cs.px(x, y, cv_cs.c("concrete", 6))
            elif sy in (1, 2):
                cv_cs.px(x, y, cv_cs.c("stone", 5) if x < 34 else cv_cs.c("concrete", 5))
            else:
                cv_cs.px(x, y, cv_cs.c("stone", 3))
    # Burning golden braziers on stair cheek piers!
    for tx in (7, 55):
        cv_cs.rect(tx, 5, tx + 1, 7, cv_cs.c("yellow", 5))
        cv_cs.px(tx, 4, cv_cs.c("orange", 4))
        cv_cs.rect(tx, 8, tx + 1, 10, cv_cs.c("steel", 2))
    out.append((
        {"id": "wz_stair_castle_4w", "name": "마법성채 횃불 소매돌 4단 석계단", "role": "terrace_stair", "w": 4, "h": 1, "grounded": True},
        cv_cs.to_image(),
    ))

    return out


# ===========================================================================
# 2. Cylindrical Astronomy & Owlery Towers (`radial_34` Conical Spires & Drums)
# ===========================================================================


def _paint_cyl_stone_drum(
    cv: Canvas,
    y_start: int,
    y_end: int,
    *,
    cx: float = 31.5,
    R: float = 24.5,
    B_sag: float = 12.5,
    grounded_bottom: bool = False,
    seed: int = 131,
) -> None:
    for y in range(max(0, y_start), min(cv.h, y_end + 1)):
        for x in range(cv.w):
            dx = x - cx
            flare = 2.0 * max(0.0, (y - (y_end - 8)) / 8.0) if grounded_bottom else 0.0
            r_loc = R + flare
            if abs(dx) > r_loc:
                continue
            nx = dx / r_loc
            sag = B_sag * math.sqrt(max(0.0, 1.0 - nx * nx))
            if grounded_bottom:
                y_lim = (y_end - B_sag) + sag
                if y > y_lim:
                    continue
                d_bot = int(round(y_lim - y))
                if d_bot == 0:
                    cv.px(x, y, cv.c("kuro", 1))
                    continue
                if d_bot in (1, 2, 3):
                    cv.px(x, y, cv.c("pavement", d_bot - 1) if d_bot < 3 else cv.c("moss", 2 if (x % 5 == 0) else 1))
                    continue

            u = (nx + 1.0) * 0.5
            yc = y - sag
            row_i = int(math.floor(yc / 5.0))
            cy_m = yc - row_i * 5.0
            ang = int((math.acos(max(-0.99, min(0.99, -nx))) / math.pi) * 9.0)
            vj = abs(((math.acos(max(-0.99, min(0.99, -nx))) / math.pi) * 9.0 + (0.5 if row_i % 2 else 0.0)) % 1.0 - 0.5) < 0.08
            hv = _h2(ang, row_i, seed)
            if abs(dx) >= r_loc - 0.9:
                col = cv.c("concrete", 6) if dx < 0 else cv.c("pavement", 1)
            elif cy_m < 0.85 or vj:
                col = cv.c("stone", 3) if u < 0.65 else cv.c("pavement", 2)
            elif u < 0.25:
                col = cv.c("cream", 5) if hv % 3 == 0 else cv.c("concrete", 6)
            elif u < 0.60:
                col = cv.c("concrete", 5) if hv % 2 == 0 else cv.c("stone", 5)
            elif u < 0.82:
                col = cv.c("stone", 4) if hv % 2 == 0 else cv.c("concrete", 3)
            else:
                col = cv.c("pavement", 2)
            cv.px(x, y, col)


def _paint_conical_slate_spire_roof(cv: Canvas, *, y_a: float = 3.5, H: float = 27.0, R: float = 30.0, B: float = 15.0, seed: int = 149) -> None:
    """True 3/4 Overhanging Pointed Witch-Hat Conical Blue-Slate Spire (`B > R + 18` -> P7 `radial_34`!)."""
    cx = 31.5
    H2_B2 = H * H - B * B
    for y in range(int(y_a), int(y_a + H + B + 2)):
        dy = y - y_a
        if dy < 0.0:
            continue
        for x in range(cv.w):
            dx = x - cx
            if abs(dx) > R:
                continue
            disc = dy * dy - H2_B2 * ((dx / R) ** 2)
            if disc < 0.0:
                continue
            s = (H * dy - B * math.sqrt(disc)) / H2_B2
            if not (0.0 <= s <= 1.0):
                continue
            y_eave = y_a + H + B * math.sqrt(max(0.0, 1.0 - (dx / R) ** 2))
            if y > y_eave + 0.35:
                continue
            nx_c = max(-1.0, min(1.0, dx / max(1.2, s * R)))
            u = (nx_c + 1.0) * 0.5
            ring_f = s * 9.5
            row_i = int(ring_f)
            cy_f = ring_f - row_i
            ang_f = (math.acos(max(-0.99, min(0.99, -nx_c))) / math.pi) * max(3.0, round(s * 16.0))
            sx_f = (ang_f + (0.5 if row_i % 2 else 0.0)) % 1.0
            hv = _h2(int(ang_f), row_i, seed)

            if y >= y_eave - 1.1 or s >= 0.96:
                col = cv.c("blue", 4) if u < 0.25 else (cv.c("navy", 4) if u < 0.62 else cv.c("navy", 1))
            elif cy_f > 0.76 or sx_f > 0.80:
                col = cv.c("navy", 2 if u < 0.4 else 1)
            elif u < 0.34:
                col = cv.c("blue", 4) if (cy_f < 0.32 and hv % 6 == 0) else cv.c("tile", 4 if cy_f < 0.55 else 3)
            elif u < 0.66:
                col = cv.c("navy", 4 if cy_f < 0.4 else 3)
            elif u < 0.86:
                col = cv.c("tile", 2) if cy_f < 0.45 else cv.c("navy", 2)
            else:
                col = cv.c("navy", 1)
            cv.px(x, y, col)


def build_cylindrical_tower_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    # 1. wz_tower_astronomy_spire (`4x4` = 64x64, `tower_top`, `radial_34`)
    cv_as = Canvas(4, 4, pal)
    _paint_cyl_stone_drum(cv_as, 24, 63, R=24.5, B_sag=13.0, seed=151)
    # Brass observatory telescope & celestial oculus arches (`bcx = 21, 42`)
    for bcx, is_scope in ((21.0, False), (41.5, True)):
        for x in range(int(bcx - 4), int(bcx + 5)):
            sag = 13.0 * math.sqrt(max(0.0, 1.0 - ((x - 31.5) / 24.5) ** 2))
            ya, yb = int(40 + sag), min(62, int(49 + sag))
            for y in range(ya, yb + 1):
                if abs(x - bcx) >= 3.3:
                    cv_as.px(x, y, cv_as.c("concrete", 6) if x < bcx else cv_as.c("stone", 4))
                else:
                    cv_as.px(x, y, cv_as.c("yellow", 4) if (y == ya + 2 and abs(x - bcx) < 1.5) else cv_as.c("navy", 1))
        if is_scope:
            # Projecting brass refractor telescope tube pointing SE toward the night sky!
            for i in range(7):
                cv_as.px(int(bcx) + i, 50 + i // 3, cv_as.c("yellow", 5 if i == 6 else 4))
                cv_as.px(int(bcx) + i, 51 + i // 3, cv_as.c("cedar", 4))
    _paint_conical_slate_spire_roof(cv_as, y_a=4.0, H=26.5, R=30.0, B=15.0, seed=153)
    # Golden Crescent-Moon & Spinning Astrolabe Spire Finial (`y=0..5`)
    cv_as.vline(31, 0, 5, cv_as.c("yellow", 5))
    cv_as.px(30, 1, cv_as.c("yellow", 4))
    cv_as.px(29, 2, cv_as.c("yellow", 5))
    cv_as.px(30, 3, cv_as.c("yellow", 4))
    cv_as.px(33, 2, cv_as.c("orange", 4))
    out.append((
        {
            "id": "wz_tower_astronomy_spire",
            "name": "마법학교 황금혼천의·망원경 원추 청슬레이트 천문탑",
            "role": "tower_top",
            "w": 4,
            "h": 4,
            "projection": "radial_34",
        },
        cv_as.to_image(),
    ))

    # 2. wz_tower_owlery_top (`4x4` = 64x64, `tower_top`, `radial_34`)
    cv_ow = Canvas(4, 4, pal)
    _paint_cyl_stone_drum(cv_ow, 24, 63, R=24.5, B_sag=13.0, seed=161)
    # Open Owlery Roost Arches with perched Snowy & Tawny Owls (`bcx = 20.5, 31.5, 42.5`)!
    for bcx, owl_col in ((20.5, "white"), (31.5, "cedar"), (42.5, "white")):
        for x in range(int(bcx - 3), int(bcx + 4)):
            sag = 13.0 * math.sqrt(max(0.0, 1.0 - ((x - 31.5) / 24.5) ** 2))
            ya, yb = int(41 + sag), min(62, int(49 + sag))
            for y in range(ya, yb + 1):
                if abs(x - bcx) >= 2.6:
                    cv_ow.px(x, y, cv_ow.c("concrete", 5))
                else:
                    cv_ow.px(x, y, cv_ow.c("darkwood", 1))
            # Wooden owl perch + cute 3x4 pixel owl silhouette!
            cv_ow.hline(int(bcx - 3), int(bcx + 3), yb, cv_ow.c("cedar", 5))
        ox = int(round(bcx))
        oy = int(45 + 13.0 * math.sqrt(max(0.0, 1.0 - ((ox - 31.5) / 24.5) ** 2)))
        cv_ow.rect(ox - 1, oy, ox + 1, oy + 2, cv_ow.c(owl_col, 6 if owl_col == "white" else 5))
        cv_ow.px(ox - 1, oy, cv_ow.c("yellow", 5))
        cv_ow.px(ox + 1, oy, cv_ow.c("yellow", 5))
    _paint_conical_slate_spire_roof(cv_ow, y_a=4.0, H=26.5, R=30.0, B=15.0, seed=167)
    cv_ow.vline(31, 0, 5, cv_ow.c("yellow", 5))
    cv_ow.hline(29, 34, 2, cv_ow.c("yellow", 4))
    out.append((
        {
            "id": "wz_tower_owlery_top",
            "name": "마법학교 흰올빼미 횃대·원추 청슬레이트 우편탑",
            "role": "tower_top",
            "w": 4,
            "h": 4,
            "projection": "radial_34",
        },
        cv_ow.to_image(),
    ))

    # 3. wz_tower_cylinder_lancet_4w (`4x2` = 64x32, `tower_shaft`)
    cv_cl = Canvas(4, 2, pal)
    _paint_cyl_stone_drum(cv_cl, 0, 31, R=24.5, B_sag=12.5, seed=173)
    for wx_c in (21.5, 41.5):
        for x in range(int(wx_c - 3), int(wx_c + 4)):
            sag = 12.5 * math.sqrt(max(0.0, 1.0 - ((x - 31.5) / 24.5) ** 2))
            wy0, wy1 = max(1, int(4 + sag)), min(30, int(14 + sag))
            for y in range(wy0, wy1 + 1):
                if abs(x - wx_c) >= 2.5:
                    cv_cl.px(x, y, cv_cl.c("concrete", 6) if x < wx_c else cv_cl.c("stone", 4))
                else:
                    cv_cl.px(x, y, cv_cl.c("yellow", 4) if y >= wy0 + 5 else cv_cl.c("blue", 3))
    out.append((
        {"id": "wz_tower_cylinder_lancet_4w", "name": "마법학교 3/4 원통형 색유리 탑신 4w", "role": "tower_shaft", "w": 4, "h": 2},
        cv_cl.to_image(),
    ))

    # 4. wz_tower_cylinder_base_4w (`4x2` = 64x32, `tower_base`, `radial_34`, `grounded=True`)
    cv_cb = Canvas(4, 2, pal)
    _paint_cyl_stone_drum(cv_cb, 0, 31, R=24.5, B_sag=8.5, grounded_bottom=True, seed=179)
    cv_cb.vline(31, 9, 18, cv_cb.c("pavement", 0))
    cv_cb.vline(30, 9, 18, cv_cb.c("concrete", 6))
    cv_cb.hline(29, 33, 13, cv_cb.c("pavement", 0))
    out.append((
        {
            "id": "wz_tower_cylinder_base_4w",
            "name": "마법학교 3/4 원통형 타원(◡) 이끼화강암 기단 4w",
            "role": "tower_base",
            "w": 4,
            "h": 2,
            "projection": "radial_34",
            "minEllipseSagPx": 7,
            "minEllipseRatio": 0.25,
            "grounded": True,
        },
        cv_cb.to_image(),
    ))

    return out


# ===========================================================================
# 3. Herbology Verdigris Wrought-Iron & Glass Conservatory Parts
# ===========================================================================


def _glasshouse_pane_px(cv: Canvas, x: int, y: int, *, tone: int = 0) -> RGB:
    """Victorian botanical conservatory glass + oxidized verdigris iron muntins + lush inner foliage."""
    rib_x = (x % 8) == 0
    rib_y = (y % 6) == 0
    if rib_x or rib_y:
        return cv.c("teal", 3 if (rib_x and tone >= 0) else (2 if tone >= 0 else 1))
    glint = ((x + y) % 11) in (0, 1) and y < 22
    if glint and tone >= 0:
        return cv.c("glass", 6 if (x + y) % 11 == 0 else 5)
    if y >= 26 and ((x * 3 + y) % 5 in (0, 1)):
        return cv.c("foliage", 5 if tone >= 0 else 3)
    if tone > 0:
        return cv.c("glass", 5 if (x % 8 < 4) else 4)
    if tone < 0:
        return cv.c("glass", 2 if y < 24 else 1)
    return cv.c("glass", 4 if y < 20 else 3)


def build_herbology_glass_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    # 1..4. Verdigris Iron & Glass 3/4 Hip Roof (`wz_roof_glass_l`, `mA`, `mB`, `r`)
    for side in ("l", "r"):
        cv = Canvas(2, 3, pal)
        is_l = side == "l"
        for y in range(4, 44):
            outer = int(round((1.0 - (y - 4) / 14.0) * 24)) if y < 18 else 0
            rib = int(round(25 * (1.0 - (y - 4) / 39.0) + 1))
            if is_l:
                for x in range(outer, 32):
                    if y <= 6 and x >= rib:
                        col = cv.c("yellow", 4) if (y == 4 and x % 6 == 0) else cv.c("teal", 4 if y == 5 else 2)
                    elif x in (rib - 1, rib):
                        col = cv.c("teal", 5 if x == rib - 1 else 3)
                    elif x < rib - 1:
                        col = cv.c("teal", 2) if x == outer else _glasshouse_pane_px(cv, x, y - 4, tone=1)
                    else:
                        col = _glasshouse_pane_px(cv, x, y - 4, tone=0)
                    cv.px(x, y, col)
            else:
                x_end = 31 - outer
                rib_r = 31 - rib
                for x in range(0, x_end + 1):
                    if y <= 6 and x <= rib_r:
                        col = cv.c("yellow", 4) if (y == 4 and x % 6 == 0) else cv.c("teal", 4 if y == 5 else 2)
                    elif x in (rib_r, rib_r + 1):
                        col = cv.c("teal", 3 if x == rib_r else 1)
                    elif x > rib_r + 1:
                        col = cv.c("teal", 1) if x == x_end else _glasshouse_pane_px(cv, x, y - 4, tone=-1)
                    else:
                        col = _glasshouse_pane_px(cv, x, y - 4, tone=0)
                    cv.px(x, y, col)
        # Verdigris iron gutter & limestone frieze (`y=44..47`)
        cv.hline(0, 31, 44, cv.c("teal", 4))
        cv.hline(0, 31, 45, cv.c("teal", 2))
        cv.hline(0, 31, 46, cv.c("concrete", 5))
        cv.hline(0, 31, 47, cv.c("stone", 3))
        out.append((
            {
                "id": f"wz_roof_glass_{side}",
                "name": f"약초온실 청록연철 유리 3/4 지붕 {'좌' if is_l else '우'}측",
                "role": "roof_left" if is_l else "roof_right",
                "w": 2,
                "h": 3,
                "projection": "hip_34",
                "minSideEavePx": 22,
            },
            cv.to_image(),
        ))

    for var in ("A", "B"):
        cv = Canvas(1, 3, pal)
        for x in range(16):
            cv.px(x, 4, cv.c("yellow", 4) if x % 4 == 1 else cv.c("teal", 4))
            cv.px(x, 5, cv.c("teal", 5))
            cv.px(x, 6, cv.c("teal", 2))
        for y in range(7, 44):
            for x in range(16):
                col = _glasshouse_pane_px(cv, x + (4 if var == "B" else 0), y - 4, tone=0)
                if var == "B" and 5 <= x <= 10 and 16 <= y <= 21:
                    # Hinged open greenhouse roof vent louver!
                    col = cv.c("teal", 4) if y in (16, 21) or x in (5, 10) else cv.c("glass", 6 if y == 17 else 3)
                cv.px(x, y, col)
        cv.hline(0, 15, 44, cv.c("teal", 4))
        cv.hline(0, 15, 45, cv.c("teal", 2))
        cv.hline(0, 15, 46, cv.c("concrete", 5))
        cv.hline(0, 15, 47, cv.c("stone", 3))
        out.append((
            {"id": f"wz_roof_glass_m{var}", "name": f"약초온실 유리 지붕 중앙 {var}", "role": "roof_mid", "w": 1, "h": 3},
            cv.to_image(),
        ))

    # 5. wz_crown_glass_dome_4w (`4x3` = 64x48, `crown`, `radial_34`)
    cv_gd = Canvas(4, 3, pal)
    cx = 31.5
    R_d, B_d = 27.0, 13.5
    # Lower cylindrical glass lantern drum (`y=22..35 + sag`)
    for x in range(6, 58):
        nx = max(-1.0, min(1.0, (x - cx) / 25.0))
        sag = 12.0 * math.sqrt(max(0.0, 1.0 - nx * nx))
        for y in range(int(22 + sag), min(47, int(35 + sag) + 1)):
            if y >= int(33 + sag):
                cv_gd.px(x, y, cv_gd.c("teal", 4 if nx < 0.2 else 2))
            elif int(x) % 5 == 0:
                cv_gd.px(x, y, cv_gd.c("teal", 3))
            else:
                cv_gd.px(x, y, cv_gd.c("foliage", 5) if y >= int(29 + sag) else cv_gd.c("glass", 4 if nx < 0.2 else 2))
    # Ribbed Botanical Glass Cupola Dome (`glass[2..6]` has B > R + 18 -> passes P7 radial_34!)
    for y in range(6, 37):
        for x in range(4, 60):
            nx = (x - cx) / R_d
            if abs(nx) > 1.0:
                continue
            rad = math.sqrt(max(0.0, 1.0 - nx * nx))
            y_eave = 22.5 + B_d * rad
            y_cap = 22.5 - 15.5 * rad
            if not (y_cap <= y <= y_eave):
                continue
            t_lat = (y - y_cap) / max(1.0, y_eave - y_cap)
            sin_lat = math.sin(max(0.08, min(1.0, t_lat) * (math.pi * 0.5)))
            r_lat = R_d * sin_lat
            is_rib = any(abs((x - cx) - r_lat * math.sin(rl)) <= 0.85 for rl in (-1.1, -0.55, 0.0, 0.55, 1.1))
            if y >= y_eave - 1.2:
                cv_gd.px(x, y, cv_gd.c("glass", 5 if nx < 0.2 else 3))
            elif is_rib:
                cv_gd.px(x, y, cv_gd.c("teal", 4 if nx < 0.2 else 2))
            else:
                glint = (nx < -0.15 and 0.25 < t_lat < 0.65 and (x + y) % 5 == 0)
                cv_gd.px(x, y, cv_gd.c("glass", 6 if glint else (5 if nx < 0.0 else (4 if nx < 0.45 else 2))))
    cv_gd.vline(31, 0, 6, cv_gd.c("yellow", 5))
    cv_gd.hline(29, 33, 3, cv_gd.c("yellow", 4))
    out.append((
        {
            "id": "wz_crown_glass_dome_4w",
            "name": "약초온실 3/4 청록연철 보타니컬 유리돔",
            "role": "crown",
            "w": 4,
            "h": 3,
            "projection": "radial_34",
        },
        cv_gd.to_image(),
    ))

    # 6..8. Glass Conservatory Gable Trio (`valley`, `slope`, `front` — 4w)
    def _gable_glass_px(cv: Canvas, x: int, y: int) -> RGB:
        ym = y % 8
        if x in (0, 63):
            return cv.c("teal", 1)
        if x in (31, 32):
            return cv.c("yellow", 4) if (x == 31 and ym == 0) else cv.c("teal", 4 if x == 31 else 2)
        dx = int(round(abs(x - 31.5)))
        d = (ym - int(round(dx * 0.72))) % 4
        rib_v = (x % 8) == 0
        if x < 31:
            if d == 0 or rib_v:
                return cv.c("teal", 3)
            return cv.c("glass", 6 if (d == 1 and x % 8 in (2, 3)) else 5)
        if d == 0 or rib_v:
            return cv.c("teal", 1)
        return cv.c("glass", 3 if d == 1 else 2)

    cv_gval = Canvas(4, 2, pal)
    for x in range(64):
        e = int(round((abs(x + 0.5 - 32.0) / 32.0) * 28))
        for y in range(e, 32):
            cv_gval.px(x, y, _gable_glass_px(cv_gval, x, y))
        cv_gval.px(x, e, cv_gval.c("teal", 4 if x < 32 else 1))
    out.append((
        {"id": "wz_gable_glass_valley_4w", "name": "약초온실 유리 박공 골(^) 4w", "role": "gable_valley", "w": 4, "h": 2},
        cv_gval.to_image(),
    ))

    cv_gsl = Canvas(4, 1, pal)
    for y in range(16):
        for x in range(64):
            cv_gsl.px(x, y, _gable_glass_px(cv_gsl, x, y))
    out.append((
        {"id": "wz_gable_glass_slope_4w", "name": "약초온실 유리 박공 사면 4w", "role": "gable_slope", "w": 4, "h": 1},
        cv_gsl.to_image(),
    ))

    cv_gfr = Canvas(4, 2, pal)
    for x in range(64):
        ef = 2 + int(round((abs(x + 0.5 - 32.0) / 32.0) * 22))
        for y in range(0, min(32, ef)):
            cv_gfr.px(x, y, _gable_glass_px(cv_gfr, x, y))
        if ef < 32:
            cv_gfr.px(x, ef, cv_gfr.c("teal", 5 if x < 32 else 3))
        if ef + 1 < 32:
            cv_gfr.px(x, ef + 1, cv_gfr.c("yellow", 4) if x % 5 == 0 else cv_gfr.c("teal", 2))
        for y in range(ef + 2, 32):
            if y >= 29:
                cv_gfr.px(x, y, cv_gfr.c("teal", 4 if y == 29 else 2))
            elif x in (0, 1, 62, 63) or (x % 8 == 0):
                cv_gfr.px(x, y, cv_gfr.c("teal", 3 if x < 32 else 2))
            else:
                cv_gfr.px(x, y, cv_gfr.c("foliage", 5) if y >= 24 else cv_gfr.c("glass", 4 if x < 32 else 2))
    # Wrought-iron botanical sun-rose medallion (`cx=31.5, cy=18.5`)
    for y in range(13, 25):
        for x in range(26, 38):
            d = math.hypot(x - 31.5, y - 18.5)
            if 4.0 <= d <= 5.2:
                cv_gfr.px(x, y, cv_gfr.c("yellow", 4))
            elif d < 4.0:
                cv_gfr.px(x, y, cv_gfr.c("foliage", 6) if d < 1.8 else cv_gfr.c("teal", 4))
    out.append((
        {"id": "wz_gable_glass_front_4w", "name": "약초온실 연철장식 유리 박공 정면 4w", "role": "gable_front", "w": 4, "h": 2},
        cv_gfr.to_image(),
    ))

    # 9..13. Glazed Greenhouse Walls, Mandrake Planters, Cloister Walk, & Iron Gable Gate
    cv_gw = Canvas(1, 2, pal)
    for y in range(32):
        for x in range(16):
            if y < 22:
                if x in (0, 7, 15) or y in (0, 10, 21):
                    cv_gw.px(x, y, cv_gw.c("teal", 3 if x < 12 else 2))
                elif y >= 14 and (x + y) % 3 == 0:
                    cv_gw.px(x, y, cv_gw.c("foliage", 5 if y < 18 else 4))
                else:
                    cv_gw.px(x, y, cv_gw.c("glass", 5 if (x in (2, 9) and y in (3, 4)) else 3))
            else:
                cv_gw.px(x, y, castle_ashlar_px(cv_gw, x, y, mossy=True, seed=181))
    paint_dark_granite_plinth(cv_gw, 0, 15, 31, mossy=True)
    out.append((
        {"id": "wz_wall_glasshouse_m", "name": "약초온실 이끼석축 유리벽 중앙", "role": "wall_mid", "w": 1, "h": 2, "grounded": True},
        cv_gw.to_image(),
    ))

    cv_gbay = Canvas(4, 2, pal)
    for y in range(32):
        for x in range(64):
            if y < 22:
                if x in (0, 1, 16, 31, 32, 47, 62, 63) or y in (0, 1, 11, 21):
                    cv_gbay.px(x, y, cv_gbay.c("teal", 4 if y == 0 else (3 if x < 32 else 2)))
                else:
                    cv_gbay.px(x, y, cv_gbay.c("glass", 5 if (x % 15 in (4, 5) and y < 8) else 2))
            else:
                cv_gbay.px(x, y, castle_ashlar_px(cv_gbay, x, y, mossy=True, seed=185))
    # Potted Mandrakes & Glowing Magical Flora visible inside greenhouse bays!
    for mx in (9, 23, 39, 54):
        cv_gbay.rect(mx - 2, 17, mx + 2, 20, cv_gbay.c("rooftile", 4))  # terracotta pot
        cv_gbay.hline(mx - 3, mx + 3, 16, cv_gbay.c("rooftile", 5))
        cv_gbay.rect(mx - 2, 12, mx + 2, 15, cv_gbay.c("foliage", 5))
        cv_gbay.px(mx, 11, cv_gbay.c("foliage", 6))
        cv_gbay.px(mx + 1, 14, cv_gbay.c("pink", 4) if mx in (23, 54) else cv_gbay.c("yellow", 5))
    paint_dark_granite_plinth(cv_gbay, 0, 63, 31, mossy=True)
    out.append((
        {"id": "wz_bay_glasshouse_wing_4w", "name": "약초온실 맨드레이크 화분 진열 익랑 4w", "role": "arcade_bay", "w": 4, "h": 2, "grounded": True},
        cv_gbay.to_image(),
    ))

    cv_hp = Canvas(4, 2, pal)
    for y in range(32):
        for x in range(64):
            cv_hp.px(x, y, castle_ashlar_px(cv_hp, x, y, mossy=True, seed=189))
    for y in range(2, 32):
        for x in range(12, 52):
            dx = abs(x - 31.5)
            if y < 12 and dx > 6.0 + (y - 2) * 1.4:
                continue
            if dx >= 17.5 or y in (2, 3):
                cv_hp.px(x, y, cv_hp.c("teal", 4))
            elif y >= 28:
                cv_hp.px(x, y, cv_hp.c("concrete", 5) if y < 30 else cv_hp.c("pavement", 1))
            elif x in (31, 32):
                cv_hp.px(x, y, cv_hp.c("yellow", 4) if x == 31 else cv_hp.c("teal", 1))
            else:
                cv_hp.px(x, y, cv_hp.c("foliage", 5) if (y >= 20 and (x + y) % 3 == 0) else cv_hp.c("glass", 4 if y < 16 else 3))
    paint_dark_granite_plinth(cv_hp, 0, 11, 31, mossy=True)
    paint_dark_granite_plinth(cv_hp, 52, 63, 31, mossy=True)
    out.append((
        {"id": "wz_portal_herbology_conservatory", "name": "약초온실 중앙 팜하우스 유리 아치문", "role": "portal", "w": 4, "h": 2, "grounded": True},
        cv_hp.to_image(),
    ))

    # Raised Courtyard Mandrake Planter Bed (`2x1` = 32x16, `prop_addon`, `grounded=True`)
    cv_mb = Canvas(2, 1, pal)
    cv_mb.rect(2, 6, 29, 13, cv_mb.c("stone", 4))
    cv_mb.hline(2, 29, 6, cv_mb.c("concrete", 6))
    cv_mb.rect(4, 7, 27, 9, cv_mb.c("soil", 2))
    for px_m, col_b in ((7, "pink"), (13, "yellow"), (19, "foliage"), (24, "pink")):
        cv_mb.rect(px_m - 1, 3, px_m + 1, 7, cv_mb.c("foliage", 5))
        cv_mb.px(px_m, 2, cv_mb.c(col_b, 5))
    paint_dark_granite_plinth(cv_mb, 2, 29, 15, mossy=True)
    out.append((
        {"id": "wz_prop_mandrake_bed_2w", "name": "약초온실 중정 맨드레이크 석조 화단", "role": "prop_addon", "w": 2, "h": 1, "grounded": True},
        cv_mb.to_image(),
    ))

    # South Verdigris Glass Cloister Walkway (`2x2` = 32x32, `piloti_bay`, `grounded=True`, `bot_trans=22 >= 16` -> P6!)
    cv_pc = Canvas(2, 2, pal)
    for y in range(0, 8):
        for x in range(32):
            cv_pc.px(x, y, cv_pc.c("teal", 4) if y in (0, 7) else _glasshouse_pane_px(cv_pc, x, y, tone=0))
    cv_pc.hline(0, 31, 8, cv_pc.c("concrete", 6))
    cv_pc.hline(0, 31, 9, cv_pc.c("teal", 2))
    # Outer verdigris-and-stone piers (`x=0..4` & `x=27..31`, `y=10..31`) + arched iron scroll (`y=10..16`)
    for y in range(10, 32):
        for x in range(32):
            if x <= 4 or x >= 27:
                if y >= 28:
                    cv_pc.px(x, y, cv_pc.c("kuro", 1) if y == 31 else cv_pc.c("pavement", 2 if y == 28 else 1))
                else:
                    cv_pc.px(x, y, cv_pc.c("teal", 4 if x in (1, 28) else 2))
            elif y < 16:
                r = math.hypot((x - 15.5) / 11.5, (16 - y) / 6.0)
                if r >= 0.92:
                    cv_pc.px(x, y, cv_pc.c("teal", 3 if r < 1.08 else 2))
    out.append((
        {"id": "wz_piloti_glass_cloister_2w", "name": "약초온실 남측 청록연철 개방 회랑 2w", "role": "piloti_bay", "w": 2, "h": 2, "grounded": True},
        cv_pc.to_image(),
    ))

    # Ornate Wrought-Iron Botanical Gable Entrance (`2x3` = 32x48, `arcade_bay`, `grounded=True`)
    cv_ig = Canvas(2, 3, pal)
    for x in range(32):
        ey = 4 + int(abs(x - 15.5) * 1.05)
        for y in range(max(1, ey - 3), 25):
            if y <= ey:
                cv_ig.px(x, y, cv_ig.c("yellow", 4) if y == ey - 3 and x in (15, 16) else cv_ig.c("teal", 4 if x < 16 else 2))
            elif y == 24:
                cv_ig.px(x, y, cv_ig.c("concrete", 6))
            else:
                cv_ig.px(x, y, cv_ig.c("glass", 5 if (x + y) % 4 == 0 else 3))
    cv_ig.px(15, 0, cv_ig.c("yellow", 5))
    cv_ig.px(16, 0, cv_ig.c("yellow", 4))
    cv_ig.rect(13, 13, 18, 18, cv_ig.c("yellow", 4))
    cv_ig.rect(14, 14, 17, 17, cv_ig.c("foliage", 5))
    # Open archway (`x=6..25` open below `y=31`) + Leaf Sign Plaque on right pier (`x=24..31, y=25..33` -> dx=8, dy=8!)
    for y in range(25, 48):
        for x in range(32):
            if x <= 5 or x >= 26:
                if y >= 44:
                    cv_ig.px(x, y, cv_ig.c("kuro", 1) if y == 47 else cv_ig.c("pavement", 1))
                else:
                    cv_ig.px(x, y, cv_ig.c("concrete", 5 if x <= 5 else 4))
            elif y < 32:
                r = math.hypot((x - 15.5) / 10.5, (32 - y) / 7.0)
                if r >= 0.90:
                    cv_ig.px(x, y, cv_ig.c("yellow", 4) if abs(r - 0.96) < 0.08 else cv_ig.c("teal", 3))
    # Hanging glowing botanical lantern at arch keystone (`x=15..16, y=31..35`) + Botanical Leaf Plaque (`x=25..31, y=26..33`)
    cv_ig.rect(15, 32, 16, 34, cv_ig.c("yellow", 5))
    cv_ig.px(15, 31, cv_ig.c("teal", 2))
    cv_ig.rect(25, 26, 31, 33, cv_ig.c("teal", 2))
    cv_ig.rect(26, 27, 30, 32, cv_ig.c("foliage", 4))
    cv_ig.rect(27, 28, 29, 30, cv_ig.c("yellow", 4))
    out.append((
        {"id": "wz_gate_iron_conservatory_2w", "name": "약초온실 황금잎 연철 박공 아치 정문", "role": "arcade_bay", "w": 2, "h": 3, "grounded": True},
        cv_ig.to_image(),
    ))

    return out


# ===========================================================================
# 4. Diagon Spellbook & Wand Shop Tudor Arcade + Wooden Skybridge + Boathouse Terrace
# ===========================================================================


def build_diagon_skybridge_terrace_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    # --- 1..4. Warm Burgundy-Plum Tudor Shingle 3/4 Hip Roof (`wz_roof_tudor_l`, `mA`, `mB`, `r`) ---
    def _tudor_shingle_px(cv: Canvas, x: int, y: int, tone: int, seed: int) -> RGB:
        row = y // 4
        cy = y % 4
        sx = (x + (row % 2) * 2) % 4
        hv = _h2((x + (row % 2) * 2) // 4, row, seed)
        if tone > 0:
            return cv.c("brick", 2) if (cy == 3 or sx == 3) else cv.c("rooftile", 5 if cy == 0 else 4)
        if tone < 0:
            return cv.c("rooftile", 0) if (cy == 3 or sx == 3) else cv.c("rooftile", 2 if cy == 0 else 1)
        if cy == 3 or sx == 3:
            return cv.c("rooftile", 1)
        return cv.c("rooftile", 5 if (cy == 0 and hv % 5 == 0) else (4 if cy == 0 else (3 if hv % 3 != 0 else 2)))

    for side in ("l", "r"):
        cv = Canvas(2, 3, pal)
        is_l = side == "l"
        for y in range(5, 44):
            outer = int(round((1.0 - (y - 5) / 14.0) * 24)) if y < 19 else 0
            rib = int(round(25 * (1.0 - (y - 5) / 38.0) + 1))
            if is_l:
                for x in range(outer, 32):
                    if y <= 7 and x >= rib:
                        col = cv.c("rooftile", 5 if y == 6 else 3)
                    elif x in (rib - 1, rib):
                        col = cv.c("rooftile", 6 if x == rib - 1 else 4)
                    elif x < rib - 1:
                        col = _tudor_shingle_px(cv, x, y - 5, 1, 201)
                    else:
                        col = _tudor_shingle_px(cv, x, y - 5, 0, 201)
                    cv.px(x, y, col)
            else:
                x_end = 31 - outer
                rib_r = 31 - rib
                for x in range(0, x_end + 1):
                    if y <= 7 and x <= rib_r:
                        col = cv.c("rooftile", 5 if y == 6 else 3)
                    elif x in (rib_r, rib_r + 1):
                        col = cv.c("rooftile", 4 if x == rib_r else 1)
                    elif x > rib_r + 1:
                        col = _tudor_shingle_px(cv, x, y - 5, -1, 201)
                    else:
                        col = _tudor_shingle_px(cv, x, y - 5, 0, 201)
                    cv.px(x, y, col)
        cv.hline(0, 31, 44, cv.c("wood", 5))
        cv.hline(0, 31, 45, cv.c("darkwood", 3))
        cv.hline(0, 31, 46, cv.c("wood", 4))
        cv.hline(0, 31, 47, cv.c("darkwood", 2))
        out.append((
            {
                "id": f"wz_roof_tudor_{side}",
                "name": f"마법상점가 자주빛 기와 3/4 지붕 {'좌' if is_l else '우'}측",
                "role": "roof_left" if is_l else "roof_right",
                "w": 2,
                "h": 3,
                "projection": "hip_34",
                "minSideEavePx": 22,
            },
            cv.to_image(),
        ))

    for var in ("A", "B"):
        cv = Canvas(1, 3, pal)
        cv.hline(0, 15, 5, cv.c("rooftile", 3))
        cv.hline(0, 15, 6, cv.c("rooftile", 5))
        cv.hline(0, 15, 7, cv.c("rooftile", 2))
        for y in range(8, 44):
            for x in range(16):
                cv.px(x, y, _tudor_shingle_px(cv, x, y - 5, 0, 201 if var == "A" else 227))
        if var == "B":
            # Whimsical crooked cat-slide gablet window (`x=3..12, y=19..31`)
            for x in range(3, 13):
                ty = 19 + int(abs(x - 7.5) * 0.9)
                cv.px(x, ty, cv.c("cedar", 5))
                cv.px(x, ty + 1, cv.c("wood", 3))
            cv.rect(5, 24, 10, 30, cv.c("darkwood", 2))
            cv.rect(6, 25, 9, 29, cv.c("yellow", 4))
            cv.px(7, 26, cv.c("yellow", 5))
        cv.hline(0, 15, 44, cv.c("wood", 5))
        cv.hline(0, 15, 45, cv.c("darkwood", 3))
        cv.hline(0, 15, 46, cv.c("wood", 4))
        cv.hline(0, 15, 47, cv.c("darkwood", 2))
        out.append((
            {"id": f"wz_roof_tudor_m{var}", "name": f"마법상점가 자주빛 기와 지붕 중앙 {var}", "role": "roof_mid", "w": 1, "h": 3},
            cv.to_image(),
        ))

    # --- 5. Crooked Stepped Red-Brick Chimney (`wz_chimney_crooked_brick`, 2x2, chimney_topdown — P9!) ---
    cv_cb = Canvas(2, 2, pal)
    for x_base, yt, lean in ((5, 1, -1), (19, 3, +1)):
        cx0 = x_base + lean
        cv_cb.hline(cx0, cx0 + 7, yt, cv_cb.c("cream", 5))
        for fy in (yt + 1, yt + 2):
            cv_cb.px(cx0 - 1, fy, cv_cb.c("brick", 5))
            cv_cb.px(cx0, fy, cv_cb.c("cream", 6))
            cv_cb.hline(cx0 + 1, cx0 + 5, fy, cv_cb.c("kuro", 0))  # minL = 19.0 <= 50!
            cv_cb.px(cx0 + 6, fy, cv_cb.c("brick", 4))
            cv_cb.px(cx0 + 7, fy, cv_cb.c("brick", 2))
        cv_cb.hline(cx0 - 1, cx0 + 7, yt + 3, cv_cb.c("cream", 5))  # maxL >= 230 >= 95!
        cv_cb.hline(cx0 - 1, cx0 + 7, yt + 4, cv_cb.c("brick", 4))
        for sy in range(yt + 5, 29):
            shift = (lean * (28 - sy)) // 10
            sx0 = x_base + shift
            for sx in range(sx0, sx0 + 8):
                cv_cb.px(sx, sy, cv_cb.c("brick", 1 if sx >= sx0 + 6 else (2 if sy % 3 == 0 else (5 if sx == sx0 else 4))))
        cv_cb.hline(x_base - 1, x_base + 8, 29, cv_cb.c("pavement", 2))
    out.append((
        {"id": "wz_chimney_crooked_brick", "name": "마법상점가 삐뚤빼뚤 적벽돌 쌍굴뚝", "role": "chimney_topdown", "w": 2, "h": 2},
        cv_cb.to_image(),
    ))

    # --- 6..7. Tudor Cross-Gable (`wz_gable_tudor_valley_4w`, `wz_gable_tudor_front_4w`) ---
    def _tudor_gable_px(cv: Canvas, x: int, y: int) -> RGB:
        ym = y % 8
        if x in (0, 63):
            return cv.c("rooftile", 1)
        if x in (31, 32):
            return cv.c("rooftile", 6 if x == 31 else 3)
        d = (ym - int(round(abs(x - 31.5) * 0.72))) % 4
        if x < 31:
            return cv.c("rooftile", 2 if d == 0 else (5 if d == 3 else 4))
        return cv.c("rooftile", 0 if d == 0 else (2 if d == 3 else 1))

    cv_tv = Canvas(4, 2, pal)
    for x in range(64):
        e = int(round((abs(x + 0.5 - 32.0) / 32.0) * 28))
        for y in range(e, 32):
            cv_tv.px(x, y, _tudor_gable_px(cv_tv, x, y))
    out.append((
        {"id": "wz_gable_tudor_valley_4w", "name": "마법상점가 자주빛 박공 골(^) 4w", "role": "gable_valley", "w": 4, "h": 2},
        cv_tv.to_image(),
    ))

    cv_tf = Canvas(4, 2, pal)
    for x in range(64):
        ef = 2 + int(round((abs(x + 0.5 - 32.0) / 32.0) * 22))
        for y in range(0, min(32, ef)):
            cv_tf.px(x, y, _tudor_gable_px(cv_tf, x, y))
        if ef < 32:
            cv_tf.px(x, ef, cv_tf.c("cedar", 5 if x < 32 else 3))
        if ef + 1 < 32:
            cv_tf.px(x, ef + 1, cv_tf.c("darkwood", 2))
        for y in range(ef + 2, 32):
            if y >= 28:
                cv_tf.px(x, y, cv_tf.c("wood", 5 if y == 28 else 3) if y < 31 else cv_tf.c("darkwood", 2))
            elif x in (0, 1, 2, 30, 31, 32, 33, 61, 62, 63) or abs((x - 16) + (y - 22)) <= 1 or abs((x - 47) - (y - 22)) <= 1:
                cv_tf.px(x, y, cv_tf.c("wood", 4 if x < 32 else 3))
            else:
                cv_tf.px(x, y, cv_tf.c("cream", 5 if (x + y) % 5 != 0 else 4))
    # Star-and-Moon Diamond-Pane Attic Window (`x=25..38, y=13..24`)
    cv_tf.rect(25, 13, 38, 24, cv_tf.c("darkwood", 2))
    cv_tf.rect(27, 15, 36, 22, cv_tf.c("navy", 3))
    cv_tf.px(29, 17, cv_tf.c("yellow", 5))
    cv_tf.px(34, 19, cv_tf.c("yellow", 4))
    cv_tf.vline(31, 14, 23, cv_tf.c("cedar", 4))
    cv_tf.hline(26, 37, 18, cv_tf.c("cedar", 4))
    out.append((
        {"id": "wz_gable_tudor_front_4w", "name": "마법상점가 튜더 반목조 별빛 박공 4w", "role": "gable_front", "w": 4, "h": 2},
        cv_tf.to_image(),
    ))

    # --- 8..12. Whimsical Tudor Half-Timber 2F Walls & Oriel Window ---
    for kind in ("l", "mA", "mB", "r"):
        cv = Canvas(1, 2, pal)
        xa = 2 if kind == "l" else 0
        xb = 13 if kind == "r" else 15
        for y in range(32):
            for x in range(xa, xb + 1):
                if y in (0, 1, 23, 24, 29, 30, 31):
                    cv.px(x, y, cv.c("wood", 5 if y in (1, 23, 29) else 3))
                elif (kind == "l" and x in (2, 3, 4)) or (kind == "r" and x in (11, 12, 13)) or x in (0, 14, 15):
                    cv.px(x, y, cv.c("wood", 4 if x in (2, 14) else 3))
                elif kind == "mA" and abs((x - 2) - (22 - y) // 2) <= 1 and 3 <= y <= 22:
                    cv.px(x, y, cv.c("wood", 4))
                elif kind == "mB" and abs((x - 13) + (22 - y) // 2) <= 1 and 3 <= y <= 22:
                    cv.px(x, y, cv.c("wood", 3))
                else:
                    cv.px(x, y, cv.c("cream", 5 if (x + y) % 4 != 0 else 4))
        role = "wall_left" if kind == "l" else ("wall_right" if kind == "r" else "wall_mid")
        out.append(({"id": f"wz_wall_tudor2f_{kind}", "name": f"마법상점가 튜더 반목조 2층벽 {kind}", "role": role, "w": 1, "h": 2}, cv.to_image()))

    cv_ow2 = Canvas(2, 2, pal)
    cv_ow2.hline(5, 26, 3, cv_ow2.c("cedar", 5))
    cv_ow2.rect(6, 4, 25, 23, cv_ow2.c("wood", 3))
    for px0 in (8, 17):
        cv_ow2.rect(px0, 6, px0 + 6, 21, cv_ow2.c("navy", 2))
        # Diamond leaded muntins + glowing spellbook & candle!
        for dy in range(15):
            for dx in range(7):
                if (dx + dy) % 4 == 0:
                    cv_ow2.px(px0 + dx, 6 + dy, cv_ow2.c("cedar", 4))
        cv_ow2.rect(px0 + 2, 16, px0 + 4, 19, cv_ow2.c("yellow", 4))
        cv_ow2.px(px0 + 3, 15, cv_ow2.c("yellow", 5))
    cv_ow2.hline(5, 26, 24, cv_ow2.c("cedar", 5))
    cv_ow2.hline(7, 24, 25, cv_ow2.c("darkwood", 2))
    out.append((
        {"id": "wz_win_tudor_oriel_2w", "name": "마법상점가 다이아몬드 납유리 돌출창", "role": "window", "w": 2, "h": 2},
        cv_ow2.to_image(),
    ))

    # --- 13..15. Diagon Wand Shop Bay, Spellbook Shop Bay, & Owl Portal ---
    def _make_diagon_shop_bay(mode: str) -> Image.Image:
        cv = Canvas(4, 2, pal)
        # Carved dark-oak arcade bressummer (`y=0..3`), recessed cobble apron (`y=24..31`), & 3 oak columns on stone plinths!
        for x in range(64):
            cv.px(x, 0, cv.c("cedar", 5) if x % 6 != 0 else cv.c("yellow", 4))
            cv.px(x, 1, cv.c("wood", 4))
            cv.px(x, 2, cv.c("wood", 3))
            cv.px(x, 3, cv.c("darkwood", 2))
        for y in range(4, 26):
            for x in range(64):
                cv.px(x, y, cv.c("darkwood", 2 if y < 8 else 3))
        # Bowed 18th-century multipane wizarding shopwindows in left (`x=8..27`) & right (`x=36..55`) bays!
        win_tint = "navy" if mode == "wand" else "teal"
        for bx0 in (8, 36):
            cv.hline(bx0 - 1, bx0 + 20, 6, cv.c("cedar", 5))
            cv.rect(bx0, 7, bx0 + 19, 22, cv.c("wood", 4))
            cv.rect(bx0 + 1, 8, bx0 + 18, 20, cv.c(win_tint, 2))
            for gx_m in (bx0 + 6, bx0 + 13):
                cv.vline(gx_m, 8, 20, cv.c("cedar", 4))
            cv.hline(bx0 + 1, bx0 + 18, 14, cv.c("cedar", 4))
            if mode == "wand":
                # Stacked wand boxes + glowing golden wand on velvet cushion!
                cv.rect(bx0 + 2, 16, bx0 + 5, 19, cv.c("red", 3))
                cv.rect(bx0 + 8, 17, bx0 + 11, 19, cv.c("pink", 3))
                cv.px(bx0 + 9, 16, cv.c("yellow", 5))
                cv.px(bx0 + 10, 15, cv.c("yellow", 5))
                cv.rect(bx0 + 14, 15, bx0 + 17, 19, cv.c("blue", 3))
            else:
                # Open glowing grimoires + brass astrolabe + stacked copper cauldrons!
                cv.rect(bx0 + 2, 16, bx0 + 5, 19, cv.c("cream", 5))
                cv.rect(bx0 + 8, 16, bx0 + 11, 19, cv.c("yellow", 4))
                cv.rect(bx0 + 14, 16, bx0 + 17, 19, cv.c("orange", 4))
        for y in range(25, 30):
            for x in range(64):
                cv.px(x, y, cv.c("pavement", 3 if (x + y) % 5 != 0 else 2))
        paint_dark_granite_plinth(cv, 0, 63, 31, mossy=False)
        # 3 Foreground Cylindrical Dark-Oak Arcade Columns + Sculpted Stone Plinths `┴`
        for px0, pw in ((1, 5), (29, 6), (58, 5)):
            for yy in range(4, 27):
                for dx in range(pw):
                    cv.px(px0 + dx, yy, cv.c("cedar", 5 if dx == 1 else 4) if dx <= 1 else cv.c("wood", 4 if dx == 2 else 2))
            cv.hline(px0 - 1, px0 + pw, 27, cv.c("concrete", 6))
            cv.hline(px0 - 1, px0 + pw, 28, cv.c("stone", 4))
        return cv.to_image()

    out.append((
        {"id": "wz_arcade_wand_shop_4w", "name": "마법상점가 지팡이 쇼윈도 기둥 아케이드", "role": "arcade_bay", "w": 4, "h": 2, "grounded": True},
        _make_diagon_shop_bay("wand"),
    ))
    out.append((
        {"id": "wz_arcade_spellbook_shop_4w", "name": "마법상점가 마도서·가마솥 기둥 아케이드", "role": "arcade_bay", "w": 4, "h": 2, "grounded": True},
        _make_diagon_shop_bay("book"),
    ))

    # Diagon Central Owl-Sign Tudor Portal (`4x3` = 64x48, `grand_portal`, `grounded=True`, 0px-inset oak corner posts!)
    cv_dp = Canvas(4, 3, pal)
    for y in range(48):
        for x in range(64):
            if x in (0, 1, 2):
                cv_dp.px(x, y, cv_dp.c("cedar", 5 if x == 1 else 4))
            elif x in (61, 62, 63):
                cv_dp.px(x, y, cv_dp.c("wood", 3 if x < 63 else 2))
            else:
                cv_dp.px(x, y, castle_ashlar_px(cv_dp, x, y, shade=0, seed=233))
    cv_dp.rect(0, 0, 63, 3, cv_dp.c("wood", 4))
    cv_dp.hline(0, 63, 0, cv_dp.c("cedar", 5))
    # Pointed Tudor Carved Timber Arch & Starry Stained-Glass Fanlight (`x=14..49, y=8..43`)
    for y in range(8, 44):
        for x in range(13, 51):
            dx = abs(x - 31.5)
            if y < 20 and dx > 5.0 + (y - 8) * 1.15:
                continue
            if dx >= 16.5 or y in (8, 9):
                cv_dp.px(x, y, cv_dp.c("cedar", 5 if x < 32 else 3))
            elif y < 19:
                cv_dp.px(x, y, cv_dp.c("yellow", 5) if dx < 2.5 else cv_dp.c("navy", 3 if (x + y) % 2 == 0 else 4))
            elif x in (31, 32):
                cv_dp.px(x, y, cv_dp.c("yellow", 4) if x == 31 else cv_dp.c("darkwood", 1))
            else:
                cv_dp.px(x, y, cv_dp.c("red", 3 if x < 32 else 2) if (22 <= y <= 38 and 18 <= x <= 45 and x not in (30, 33)) else cv_dp.c("wood", 4))
    # Wrought-Iron Bracket + Perched Snowy Owl & Hanging Spellbook Sign (`x=49..60, y=10..28` -> signSlot dx=8, dy=7!)
    cv_dp.hline(48, 60, 16, cv_dp.c("steel", 2))
    # Sculpted Snowy Owl (`x=52..57, y=10..17` — ear tufts, amber eyes, folded wings, tail below perch!)
    cv_dp.px(52, 10, cv_dp.c("white", 5))
    cv_dp.px(56, 10, cv_dp.c("white", 5))
    cv_dp.rect(52, 11, 56, 15, cv_dp.c("white", 6))
    cv_dp.vline(56, 12, 15, cv_dp.c("white", 4))
    cv_dp.px(53, 12, cv_dp.c("yellow", 5))
    cv_dp.px(55, 12, cv_dp.c("yellow", 5))
    cv_dp.px(54, 13, cv_dp.c("orange", 4))
    cv_dp.rect(53, 17, 55, 17, cv_dp.c("white", 4))
    cv_dp.rect(50, 19, 59, 28, cv_dp.c("wood", 4))
    cv_dp.rect(51, 20, 58, 27, cv_dp.c("navy", 3))
    cv_dp.rect(52, 22, 57, 25, cv_dp.c("yellow", 4))
    paint_dark_granite_plinth(cv_dp, 0, 63, 47, mossy=False)
    for sy_d, sc_d in ((43, 6), (44, 4), (45, 5), (46, 2)):
        cv_dp.hline(14, 49, sy_d, cv_dp.c("concrete", sc_d))
    out.append((
        {"id": "wz_portal_diagon_owl_arch", "name": "마법상점가 흰올빼미 현판 튜더 대아치문", "role": "grand_portal", "w": 4, "h": 3, "grounded": True},
        cv_dp.to_image(),
    ))

    # --- 16..17. Dormitory Clock-Arch Portal & Covered Wooden Skybridge (`P6`!) ---
    cv_dmp = Canvas(4, 3, pal)
    for y in range(48):
        for x in range(64):
            cv_dmp.px(x, y, castle_ashlar_px(cv_dmp, x, y, mossy=(y >= 34), seed=241))
    for y in range(8, 48):
        for x in range(13, 51):
            dx = abs(x - 31.5)
            if y < 20 and dx > 4.0 + (y - 8) * 1.2:
                continue
            if dx >= 16.5:
                cv_dmp.px(x, y, cv_dmp.c("concrete", 6 if x < 32 else 4))
            elif y >= 43:
                cv_dmp.px(x, y, cv_dmp.c("concrete", 5) if y in (43, 45) else (cv_dmp.c("pavement", 2) if y == 44 else cv_dmp.c("kuro", 1)))
            elif y < 19:
                cv_dmp.px(x, y, cv_dmp.c("yellow", 4) if dx < 3.0 else cv_dmp.c("red", 3))
            else:
                cv_dmp.px(x, y, cv_dmp.c("yellow", 4) if (x in (31, 32) and y == 32) else cv_dmp.c("wood", 4 if x < 32 else 3))
    # Owl-post plaque at `x=50..60, y=18..27` (`dx=4, dy=7`)
    cv_dmp.rect(50, 18, 60, 27, cv_dmp.c("wood", 3))
    cv_dmp.rect(51, 19, 59, 26, cv_dmp.c("red", 2))
    cv_dmp.rect(53, 21, 57, 24, cv_dmp.c("yellow", 5))
    paint_dark_granite_plinth(cv_dmp, 0, 12, 47, mossy=True)
    paint_dark_granite_plinth(cv_dmp, 51, 63, 47, mossy=True)
    out.append((
        {"id": "wz_portal_dorm_clock_arch", "name": "기숙사 성채 문장 고딕 대문", "role": "grand_portal", "w": 4, "h": 3, "grounded": True},
        cv_dmp.to_image(),
    ))

    # Covered Wooden Skybridge (`4x3` = 64x48, `skybridge`, `grounded=True`, `bot_trans=40 >= 24` -> P6!)
    cv_sb = Canvas(4, 3, pal)
    paint_bronze_ridge(cv_sb, 0, 63, 1)
    for y in range(4, 11):
        for x in range(64):
            cv_sb.px(x, y, slate_shingle_px(cv_sb, x, y - 4, tone=0, seed=251))
    # Open-Timber X-Truss Covered Gallery (`y=11..25`) with glowing hanging lanterns!
    cv_sb.hline(0, 63, 11, cv_sb.c("cedar", 5))
    cv_sb.hline(0, 63, 12, cv_sb.c("wood", 4))
    for y in range(13, 23):
        for x in range(64):
            in_post = (x % 16) in (0, 1, 15)
            lx_b = x % 16
            in_x = abs(lx_b - 8) == abs(y - 18)
            if in_post or in_x:
                cv_sb.px(x, y, cv_sb.c("cedar", 5 if in_post else 4))
            elif y >= 19:
                cv_sb.px(x, y, cv_sb.c("wood", 3))
            else:
                cv_sb.px(x, y, cv_sb.c("yellow", 5) if (lx_b == 8 and y in (15, 16)) else cv_sb.c("darkwood", 2))
    cv_sb.hline(0, 63, 23, cv_sb.c("cedar", 5))
    cv_sb.hline(0, 63, 24, cv_sb.c("wood", 4))
    cv_sb.hline(0, 63, 25, cv_sb.c("darkwood", 2))
    # Stone Bridge Spandrels (`y=26..47`) + 40px Clear Gothic Breezeway (`x=12..51` transparent at `y=47`!)
    for y in range(26, 48):
        for x in range(64):
            cv_sb.px(x, y, castle_ashlar_px(cv_sb, x, y, mossy=(y >= 38), seed=257))
    # Courtyard Clock/Sundial Medallion on bridge spandrel (`cx=10, cy=31`)
    for y in range(28, 35):
        for x in range(7, 14):
            if math.hypot(x - 10, y - 31) <= 3.0:
                cv_sb.px(x, y, cv_sb.c("yellow", 4) if math.hypot(x - 10, y - 31) >= 2.0 else cv_sb.c("white", 6))
    for y in range(28, 48):
        for x in range(10, 54):
            dx = x - 31.5
            dy = min(0.0, y - 39.0)
            r_n = math.hypot(dx / 20.0, dy / 10.5) if y < 39 else (abs(dx) / 20.0)
            if r_n < 1.0:
                # 3/4 recessed dark stone vault rib at top of arch, keeping y=47 (`x=12..51`) 100% transparent!
                r_v = math.hypot((dx - 1.2) / 20.0, min(0.0, (y - 41.5)) / 10.5) if y < 41 else 0.0
                if y < 41 and r_v >= 0.88:
                    cv_sb.px(x, y, cv_sb.c("pavement", 1))
                else:
                    cv_sb.px(x, y, None)
            elif r_n <= 1.15:
                cv_sb.px(x, y, cv_sb.c("concrete", 6 if dx < 0 else 4))
    paint_dark_granite_plinth(cv_sb, 0, 11, 47, mossy=True)
    paint_dark_granite_plinth(cv_sb, 52, 63, 47, mossy=True)
    out.append((
        {"id": "wz_skybridge_wooden_covered", "name": "기숙사·부엉이탑 2층 목조 지붕 구름다리", "role": "skybridge", "w": 4, "h": 3, "grounded": True},
        cv_sb.to_image(),
    ))

    # Bridge-to-Cylindrical-Tower Seamless Socket (`1x3` = 16x48, `prop_addon`, `grounded=True`)
    # Fills `x=0..9` at `(10, 6..8)` behind the Owlery cylinder (`x_local=7..15`) so the bridge roof,
    # timber gallery, and stone pier plug with 0px gap directly into the curved round tower wall!
    cv_ba = Canvas(1, 3, pal)
    paint_bronze_ridge(cv_ba, 0, 9, 1)
    for y in range(4, 11):
        for x in range(0, 10):
            cv_ba.px(x, y, slate_shingle_px(cv_ba, x, y - 4, tone=0, seed=251))
    cv_ba.hline(0, 9, 11, cv_ba.c("cedar", 5))
    cv_ba.hline(0, 9, 12, cv_ba.c("wood", 4))
    for y in range(13, 23):
        for x in range(0, 10):
            cv_ba.px(x, y, cv_ba.c("cedar", 4) if x in (0, 1, 7) else cv_ba.c("wood", 3 if y >= 19 else 2))
    cv_ba.hline(0, 9, 23, cv_ba.c("cedar", 5))
    cv_ba.hline(0, 9, 24, cv_ba.c("wood", 4))
    cv_ba.hline(0, 9, 25, cv_ba.c("darkwood", 2))
    for y in range(26, 48):
        for x in range(0, 10):
            cv_ba.px(x, y, castle_ashlar_px(cv_ba, x, y, mossy=(y >= 38), seed=259))
    paint_dark_granite_plinth(cv_ba, 0, 9, 47, mossy=True)
    out.append((
        {"id": "wz_tower_bridge_abutment_1w", "name": "원통탑 구름다리 석조 결합부", "role": "prop_addon", "w": 1, "h": 3, "grounded": True},
        cv_ba.to_image(),
    ))

    # --- 18..20. Potions Portal, Mossy Boathouse Water-Gate Bastion, & `C6` Grand Stair ---
    cv_pp = Canvas(4, 2, pal)
    for y in range(32):
        for x in range(64):
            cv_pp.px(x, y, castle_ashlar_px(cv_pp, x, y, mossy=True, seed=263))
    for y in range(2, 29):
        for x in range(15, 49):
            dx = abs(x - 31.5)
            if y < 11 and dx > 4.0 + (y - 2) * 1.3:
                continue
            if dx >= 14.5:
                cv_pp.px(x, y, cv_pp.c("concrete", 6 if x < 32 else 4))
            elif y < 10:
                cv_pp.px(x, y, cv_pp.c("green", 5) if dx < 3.0 else cv_pp.c("teal", 3))
            elif x in (31, 32):
                cv_pp.px(x, y, cv_pp.c("teal", 4) if x == 31 else cv_pp.c("darkwood", 1))
            else:
                cv_pp.px(x, y, cv_pp.c("wood", 4 if x < 32 else 3))
    # Cauldron Sign Plaque at `x=50..60, y=8..17` (`dx=8, dy=6`)
    cv_pp.rect(50, 8, 60, 17, cv_pp.c("darkwood", 2))
    cv_pp.rect(51, 9, 59, 16, cv_pp.c("teal", 2))
    cv_pp.rect(53, 12, 57, 15, cv_pp.c("yellow", 4))
    cv_pp.hline(54, 56, 11, cv_pp.c("green", 5))
    # Sunlit Flagstone Landing across `y=29..31` (`L > 175` -> ZERO C6 shadow trench!)
    for ym in range(29, 32):
        cv_pp.hline(0, 63, ym, cv_pp.c("concrete", 6 if ym == 29 else 5))
    out.append((
        {"id": "wz_portal_potions_hall", "name": "마법약 연구동 에메랄드 가마솥 고딕문", "role": "portal", "w": 4, "h": 2},
        cv_pp.to_image(),
    ))

    # Mossy Granite Lakeshore Boathouse Water-Gate Bastion (`4x2` = 64x32, `wall_fence`, `grounded=True`)
    cv_bh = Canvas(4, 2, pal)
    cv_bh.hline(0, 63, 0, cv_bh.c("concrete", 6))
    cv_bh.hline(0, 63, 1, cv_bh.c("stone", 5))
    for y in range(2, 7):
        for x in range(64):
            cv_bh.px(x, y, cv_bh.c("concrete", 5) if (x % 4 in (1, 2)) else cv_bh.c("pavement", 2))
    cv_bh.hline(0, 63, 7, cv_bh.c("concrete", 5))
    for y in range(8, 32):
        for x in range(64):
            cv_bh.px(x, y, castle_ashlar_px(cv_bh, x, y, mossy=True, seed=271))
    # Pointed Gothic Boathouse Water-Gate Arch (`x=14..49, y=10..31`) + Iron Portcullis + Moored Skiff & Shimmering Lake Water!
    for y in range(10, 32):
        for x in range(13, 51):
            dx = abs(x - 31.5)
            if y < 20 and dx > 3.5 + (y - 10) * 1.45:
                continue
            if dx >= 16.5:
                cv_bh.px(x, y, cv_bh.c("concrete", 5 if x < 32 else 3))
            elif y < 18:
                # Iron portcullis teeth & hanging emerald boathouse lantern (`x=31..32, y=14..16`)
                if x in (31, 32) and 14 <= y <= 16:
                    cv_bh.px(x, y, cv_bh.c("yellow", 5))
                elif x % 4 == 0 or y == 14:
                    cv_bh.px(x, y, cv_bh.c("steel", 3))
                else:
                    cv_bh.px(x, y, cv_bh.c("kuro", 1))
            elif y < 27:
                # Wooden wizard boat prow moored inside the dark boathouse cavern (`x=25..38, y=21..26`)
                if 25 <= x <= 38 and y >= 21 and abs(x - 31.5) <= (y - 19) * 1.1:
                    cv_bh.px(x, y, cv_bh.c("cedar", 5 if y == 21 else 4) if x < 32 else cv_bh.c("wood", 3))
                else:
                    cv_bh.px(x, y, cv_bh.c("teal", 1 if y < 24 else 2))
            else:
                # Shimmering dark lake-water apron & submerged stone sill (`botLum <= 48` -> P8!)
                ripple = (y == 28 and x in (20, 21, 41, 42))
                cv_bh.px(x, y, cv_bh.c("teal", 4) if ripple else (cv_bh.c("teal", 1) if y < 30 else cv_bh.c("teal", 0)))
    paint_dark_granite_plinth(cv_bh, 0, 13, 31, mossy=True)
    paint_dark_granite_plinth(cv_bh, 50, 63, 31, mossy=True)
    out.append((
        {"id": "wz_terrace_boathouse_watergate_4w", "name": "호숫가 이끼화강암 보트하우스 고딕 수문축대", "role": "wall_fence", "w": 4, "h": 2, "grounded": True},
        cv_bh.to_image(),
    ))

    # Mossy Granite Potions Grand Staircase (`6x2` = 96x32, `terrace_stair`, `grounded=True` — C6!)
    cv_ts = Canvas(6, 2, pal)
    for x0, x1 in ((0, 15), (80, 95)):
        cv_ts.hline(x0, x1, 0, cv_ts.c("concrete", 6))
        for y in range(1, 7):
            for x in range(x0, x1 + 1):
                cv_ts.px(x, y, cv_ts.c("concrete", 5) if (x % 4 in (1, 2)) else cv_ts.c("pavement", 2))
        for y in range(7, 32):
            for x in range(x0, x1 + 1):
                cv_ts.px(x, y, castle_ashlar_px(cv_ts, x, y, mossy=True, seed=277))
        paint_dark_granite_plinth(cv_ts, x0, x1, 31, mossy=True)

    # Central 64px (`x=16..79`) 8-Step Ceremonial Flagstone Grand Stair (`y=0..31`, C6 continuous sunlit top tread!)
    for y in range(32):
        sy = y % 4
        for x in range(16, 80):
            if x <= 20 or x >= 75:
                cv_ts.px(x, y, cv_ts.c("kuro", 1) if y == 31 else cv_ts.c("concrete", 5 if x <= 20 else 4))
            elif y == 31:
                cv_ts.px(x, y, cv_ts.c("kuro", 1))
            elif y == 30:
                cv_ts.px(x, y, cv_ts.c("pavement", 1))
            elif 43 <= x <= 52:
                # Emerald & silver-gold Potions Academy stair runner!
                cv_ts.px(x, y, cv_ts.c("yellow", 4) if x in (43, 52) else cv_ts.c("teal", 3 if sy == 0 else 2))
            elif sy == 0:
                cv_ts.px(x, y, cv_ts.c("concrete", 6))
            elif sy in (1, 2):
                cv_ts.px(x, y, cv_ts.c("stone", 5) if (x + y) % 6 != 0 else cv_ts.c("moss", 3))
            else:
                cv_ts.px(x, y, cv_ts.c("stone", 3))
    # Emerald-flame iron torches on stair newel piers!
    for nx in (17, 76):
        cv_ts.rect(nx, 2, nx + 2, 4, cv_ts.c("green", 5))
        cv_ts.px(nx + 1, 1, cv_ts.c("yellow", 5))
        cv_ts.rect(nx, 22, nx + 2, 24, cv_ts.c("green", 5))
        cv_ts.px(nx + 1, 21, cv_ts.c("yellow", 5))
    out.append((
        {"id": "wz_terrace_potions_grand_stair_6w", "name": "호숫가 성벽단 에메랄드 횃불 광폭 대계단", "role": "terrace_stair", "w": 6, "h": 2, "grounded": True},
        cv_ts.to_image(),
    ))

    return out


# ===========================================================================
# 4b. Hogsmeade & Diagon Magical Village Everyday Parts (23 Parts)
# ===========================================================================


def build_hogsmeade_village_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    def _mint_shingle_px(cv: Canvas, x: int, y: int, tone: int, seed: int) -> RGB:
        row = y // 4
        cy = y % 4
        sx = (x + (row % 2) * 2) % 4
        hv = _h2((x + (row % 2) * 2) // 4, row, seed)
        if tone > 0:
            return cv.c("teal", 2) if (cy == 3 or sx == 3) else cv.c("teal", 5 if cy == 0 else 4)
        if tone < 0:
            return cv.c("teal", 1) if (cy == 3 or sx == 3) else cv.c("teal", 2 if cy == 0 else 1)
        if cy == 3 or sx == 3:
            return cv.c("teal", 2)
        return cv.c("green", 5) if (cy == 0 and hv % 7 == 0) else cv.c("teal", 4 if cy == 0 else 3)

    def _thatch_shingle_px(cv: Canvas, x: int, y: int, tone: int, seed: int) -> RGB:
        hv = _h2(x // 2, y // 3, seed)
        reed = (x + y * 2) % 5 == 0
        if tone > 0:
            return cv.c("cedar", 4) if reed else cv.c("straw", 5 if hv % 3 != 0 else 4)
        if tone < 0:
            return cv.c("wood", 2) if reed else cv.c("straw", 2 if hv % 3 != 0 else 1)
        if reed or y % 6 == 5:
            return cv.c("cedar", 3)
        return cv.c("straw", 4 if hv % 3 != 0 else 3)

    # 1-4: Honeydukes Mint-Verdigris Cottage 3/4 Hip Roof (`2x2` ends `hip_34`, `1x2` mids)
    for side in ("l", "r"):
        cv = Canvas(2, 2, pal)
        is_l = side == "l"
        for y in range(2, 28):
            outer = int(round((1.0 - (y - 2) / 8.0) * 18)) if y < 10 else 0
            rib = int(round(20 * (1.0 - (y - 2) / 25.0) + 2))
            if is_l:
                for x in range(outer, 32):
                    if y <= 4 and x >= rib:
                        col = cv.c("cream", 6 if y == 2 else 5)
                    elif x in (rib - 1, rib):
                        col = cv.c("cream", 6 if x == rib - 1 else 4)
                    elif x < rib - 1:
                        col = cv.c("teal", 2) if x == outer else _mint_shingle_px(cv, x, y - 2, 1, 301)
                    else:
                        col = _mint_shingle_px(cv, x, y - 2, 0, 301)
                    cv.px(x, y, col)
            else:
                x_end = 31 - outer
                rib_r = 31 - rib
                for x in range(0, x_end + 1):
                    if y <= 4 and x <= rib_r:
                        col = cv.c("cream", 6 if y == 2 else 4)
                    elif x in (rib_r, rib_r + 1):
                        col = cv.c("cream", 5 if x == rib_r else 3)
                    elif x > rib_r + 1:
                        col = cv.c("teal", 1) if x == x_end else _mint_shingle_px(cv, x, y - 2, -1, 301)
                    else:
                        col = _mint_shingle_px(cv, x, y - 2, 0, 301)
                    cv.px(x, y, col)
        cv.hline(0, 31, 28, cv.c("cream", 6))
        cv.hline(0, 31, 29, cv.c("pink", 4))
        cv.hline(0, 31, 30, cv.c("cream", 5))
        cv.hline(0, 31, 31, cv.c("wood", 3))
        out.append((
            {
                "id": f"wz_roof_mint_{side}",
                "name": f"마법과자점 박하색 비늘지붕 {'좌' if is_l else '우'}측",
                "role": "roof_left" if is_l else "roof_right",
                "w": 2,
                "h": 2,
                "projection": "hip_34",
                "minSideEavePx": 20,
            },
            cv.to_image(),
        ))

    for var in ("A", "B"):
        cv = Canvas(1, 2, pal)
        cv.hline(0, 15, 2, cv.c("cream", 6))
        cv.hline(0, 15, 3, cv.c("pink", 4))
        for y in range(4, 28):
            for x in range(16):
                cv.px(x, y, _mint_shingle_px(cv, x, y - 2, 0, 301 if var == "A" else 313))
        if var == "B":
            for x in range(4, 12):
                ty = 10 + int(abs(x - 7.5) * 0.9)
                cv.px(x, ty, cv.c("pink", 5 if x % 2 == 0 else 3))
            cv.rect(5, 14, 10, 22, cv.c("cream", 6))
            cv.rect(6, 15, 9, 20, cv.c("yellow", 5))
        cv.hline(0, 15, 28, cv.c("cream", 6))
        cv.hline(0, 15, 29, cv.c("pink", 4))
        cv.hline(0, 15, 30, cv.c("cream", 5))
        cv.hline(0, 15, 31, cv.c("wood", 3))
        out.append((
            {"id": f"wz_roof_mint_m{var}", "name": f"마법과자점 박하색 비늘지붕 중앙 {var}", "role": "roof_mid", "w": 1, "h": 2},
            cv.to_image(),
        ))

    # 5-7: Peppermint Sweetshop Gable (`4x2` valley + front) & Storefront Portal (`4x2`)
    def _mint_gable_px(cv: Canvas, x: int, y: int) -> RGB:
        ym = y % 8
        if x in (0, 63):
            return cv.c("teal", 1)
        if x in (31, 32):
            return cv.c("cream", 6 if x == 31 else 4)
        d = (ym - int(round(abs(x - 31.5) * 0.72))) % 4
        if x < 31:
            return cv.c("teal", 3 if d == 0 else (5 if d == 1 else 4))
        return cv.c("teal", 1 if d == 0 else (3 if d == 1 else 2))

    cv_mv = Canvas(4, 2, pal)
    for x in range(64):
        e = int(round((abs(x + 0.5 - 32.0) / 32.0) * 28))
        for y in range(e, 32):
            cv_mv.px(x, y, _mint_gable_px(cv_mv, x, y))
    out.append((
        {"id": "wz_gable_mint_valley_4w", "name": "마법과자점 박하지붕 박공 골(^) 4w", "role": "gable_valley", "w": 4, "h": 2},
        cv_mv.to_image(),
    ))

    cv_mf = Canvas(4, 2, pal)
    for x in range(64):
        ef = 2 + int(round((abs(x + 0.5 - 32.0) / 32.0) * 22))
        for y in range(0, min(32, ef)):
            cv_mf.px(x, y, _mint_gable_px(cv_mf, x, y))
        if ef < 32:
            cv_mf.px(x, ef, cv_mf.c("pink", 5 if x % 4 < 2 else 3))
        if ef + 1 < 32:
            cv_mf.px(x, ef + 1, cv_mf.c("cream", 6))
        for y in range(ef + 2, 32):
            cv_mf.px(x, y, cv_mf.c("teal", 4) if y >= 29 else cv_mf.c("cream", 6 if (x + y) % 5 != 0 else 5))
    # Swirled Peppermint Lollipop Roundel (`cx=31.5, cy=19.0, r=5.5`)
    for y in range(13, 26):
        for x in range(25, 39):
            d = math.hypot(x - 31.5, y - 19.0)
            if 4.3 <= d <= 5.6:
                cv_mf.px(x, y, cv_mf.c("teal", 4))
            elif d < 4.3:
                cv_mf.px(x, y, cv_mf.c("pink", 4) if ((x - 31) * (y - 19) >= 0) else cv_mf.c("white", 6))
    out.append((
        {"id": "wz_gable_mint_front_4w", "name": "마법과자점 페퍼민트 롤리팝 박공 4w", "role": "gable_front", "w": 4, "h": 2},
        cv_mf.to_image(),
    ))

    cv_swp = Canvas(4, 2, pal)
    for y in range(28):
        for x in range(64):
            cv_swp.px(x, y, cv_swp.c("cream", 6 if (x + y) % 4 != 0 else 5))
    for y in range(2, 9):
        for x in range(2, 62):
            st = ((x // 4) % 2 == 0)
            cv_swp.px(x, y, cv_swp.c("pink", 4 if y < 6 else 3) if st else cv_swp.c("teal", 5 if y < 6 else 4))
    cv_swp.rect(22, 0, 41, 4, cv_swp.c("teal", 3))
    cv_swp.rect(24, 1, 39, 3, cv_swp.c("pink", 4))
    for wx0 in (4, 44):
        cv_swp.rect(wx0, 10, wx0 + 15, 23, cv_swp.c("teal", 4))
        cv_swp.rect(wx0 + 1, 11, wx0 + 14, 22, cv_swp.c("glass", 4))
        cv_swp.rect(wx0 + 2, 16, wx0 + 5, 21, cv_swp.c("pink", 4))
        cv_swp.rect(wx0 + 7, 15, wx0 + 9, 21, cv_swp.c("yellow", 5))
        cv_swp.rect(wx0 + 11, 17, wx0 + 13, 21, cv_swp.c("green", 5))
    cv_swp.rect(21, 9, 42, 27, cv_swp.c("cream", 6))
    for y in range(10, 28):
        for x in range(23, 41):
            if x in (31, 32):
                cv_swp.px(x, y, cv_swp.c("wood", 3))
            elif 11 <= y <= 17 and x not in (23, 30, 33, 40):
                cv_swp.px(x, y, cv_swp.c("yellow", 5))
            else:
                cv_swp.px(x, y, cv_swp.c("teal", 4 if x < 32 else 3))
    paint_dark_granite_plinth(cv_swp, 0, 63, 31, mossy=False)
    out.append((
        {"id": "wz_portal_sweetshop_4w", "name": "마법과자점 캔디 쇼윈도 출입문 4w", "role": "portal", "w": 4, "h": 2, "grounded": True},
        cv_swp.to_image(),
    ))

    # 8-10: Wandmaker's Pavilion Turret (`3x3` top + `3x2` base) & Ollivander Atelier Portal (`4x2`)
    cv_wt = Canvas(3, 3, pal)
    cv_wt.vline(23, 0, 3, cv_wt.c("yellow", 5))
    cv_wt.px(22, 1, cv_wt.c("yellow", 4))
    cv_wt.px(25, 1, cv_wt.c("orange", 4))
    for y in range(4, 27):
        inset = max(0, (11 - y) * 2) if y < 11 else 0
        xl, xr = 2 + inset, 45 - inset
        for x in range(xl, xr + 1):
            if y <= 6:
                col = cv_wt.c("rooftile", 5 if x < 24 else 3)
            elif y >= 25:
                col = cv_wt.c("cedar", 5 if y == 25 else 3)
            elif x in (xl, xl + 1):
                col = cv_wt.c("rooftile", 5)
            elif x in (xr - 1, xr):
                col = cv_wt.c("rooftile", 1)
            else:
                col = cv_wt.c("rooftile", 4 if ((x + y) % 4 != 0 and x < 24) else (3 if x < 32 else 2))
            cv_wt.px(x, y, col)
    for y in range(27, 48):
        for x in range(7, 41):
            if x in (7, 8, 23, 24, 39, 40) or y in (27, 28, 46, 47):
                cv_wt.px(x, y, cv_wt.c("wood", 4 if x < 24 else 3))
            else:
                cv_wt.px(x, y, cv_wt.c("cream", 5 if (x + y) % 4 != 0 else 4))
    for wx0 in (12, 28):
        cv_wt.rect(wx0, 32, wx0 + 7, 42, cv_wt.c("navy", 2))
        cv_wt.rect(wx0 + 2, 37, wx0 + 5, 41, cv_wt.c("yellow", 4))
    out.append((
        {
            "id": "wz_tower_wandmaker_top_3w",
            "name": "지팡이공방 황금지팡이 풍향계 반목조 첨탑 3w",
            "role": "tower_top",
            "w": 3,
            "h": 3,
            "projection": "pavilion_34",
            "minSideEavePx": 10,
        },
        cv_wt.to_image(),
    ))

    cv_wb = Canvas(3, 2, pal)
    for y in range(0, 28):
        for x in range(7, 41):
            cv_wb.px(x, y, castle_ashlar_px(cv_wb, x, y, mossy=(y >= 18), seed=331))
    cv_wb.rect(19, 6, 28, 19, cv_wb.c("darkwood", 2))
    cv_wb.rect(20, 7, 27, 18, cv_wb.c("navy", 3))
    cv_wb.rect(22, 13, 25, 17, cv_wb.c("yellow", 5))
    paint_dark_granite_plinth(cv_wb, 5, 42, 31, mossy=True)
    out.append((
        {"id": "wz_tower_wandmaker_base_3w", "name": "지팡이공방 석조 첨탑 기단 3w", "role": "tower_base", "w": 3, "h": 2, "grounded": True},
        cv_wb.to_image(),
    ))

    cv_wp = Canvas(4, 2, pal)
    for y in range(28):
        for x in range(64):
            cv_wp.px(x, y, cv_wp.c("darkwood", 3 if (x + y) % 5 != 0 else 2))
    cv_wp.hline(0, 63, 0, cv_wp.c("cedar", 5))
    cv_wp.rect(20, 1, 43, 6, cv_wp.c("wood", 4))
    cv_wp.rect(22, 2, 41, 5, cv_wp.c("navy", 2))
    cv_wp.hline(25, 38, 3, cv_wp.c("yellow", 5))  # golden wand emblem
    for wx0 in (3, 45):
        cv_wp.rect(wx0, 8, wx0 + 15, 24, cv_wp.c("cedar", 4))
        cv_wp.rect(wx0 + 1, 9, wx0 + 14, 23, cv_wp.c("navy", 2))
        cv_wp.vline(wx0 + 7, 9, 23, cv_wp.c("cedar", 4))
        cv_wp.hline(wx0 + 1, wx0 + 14, 16, cv_wp.c("cedar", 4))
        cv_wp.rect(wx0 + 2, 18, wx0 + 6, 22, cv_wp.c("red", 3))
        cv_wp.hline(wx0 + 8, wx0 + 13, 20, cv_wp.c("yellow", 5))
    cv_wp.rect(21, 8, 42, 27, cv_wp.c("cedar", 5))
    for y in range(9, 28):
        for x in range(23, 41):
            if x in (31, 32):
                cv_wp.px(x, y, cv_wp.c("yellow", 4) if y == 19 else cv_wp.c("darkwood", 1))
            elif 11 <= y <= 16 and x not in (23, 30, 33, 40):
                cv_wp.px(x, y, cv_wp.c("yellow", 4))
            else:
                cv_wp.px(x, y, cv_wp.c("wood", 4 if x < 32 else 3))
    paint_dark_granite_plinth(cv_wp, 0, 63, 31, mossy=False)
    out.append((
        {"id": "wz_portal_wandmaker_4w", "name": "지팡이 장인 보우윈도 목공 상점문 4w", "role": "portal", "w": 4, "h": 2, "grounded": True},
        cv_wp.to_image(),
    ))

    # 11-12: Butterbeer Hearth Pub Portal (`4x2`) & Cask Canopy Annex (`3x3`)
    cv_bbp = Canvas(4, 2, pal)
    for y in range(28):
        for x in range(64):
            cv_bbp.px(x, y, castle_ashlar_px(cv_bbp, x, y, mossy=True, seed=347))
    cv_bbp.rect(20, 1, 43, 6, cv_bbp.c("darkwood", 2))
    cv_bbp.rect(22, 2, 41, 5, cv_bbp.c("cedar", 5))
    cv_bbp.rect(30, 2, 33, 4, cv_bbp.c("yellow", 5))
    cv_bbp.hline(30, 33, 2, cv_bbp.c("white", 6))  # foaming butterbeer mug crest
    for wx0 in (4, 46):
        cv_bbp.rect(wx0, 9, wx0 + 13, 22, cv_bbp.c("wood", 4))
        cv_bbp.rect(wx0 + 1, 10, wx0 + 12, 21, cv_bbp.c("orange", 4))
        cv_bbp.rect(wx0 + 3, 14, wx0 + 9, 20, cv_bbp.c("yellow", 5))
    cv_bbp.rect(20, 8, 43, 27, cv_bbp.c("cedar", 5))
    for y in range(9, 28):
        for x in range(22, 42):
            if x in (31, 32):
                cv_bbp.px(x, y, cv_bbp.c("darkwood", 1))
            elif 11 <= y <= 16 and x not in (22, 30, 33, 41):
                cv_bbp.px(x, y, cv_bbp.c("yellow", 5))
            else:
                cv_bbp.px(x, y, cv_bbp.c("wood", 4 if x < 32 else 3))
    paint_dark_granite_plinth(cv_bbp, 0, 63, 31, mossy=True)
    out.append((
        {"id": "wz_portal_butterbeer_4w", "name": "버터맥주 벽난로 주점 정문 4w", "role": "portal", "w": 4, "h": 2, "grounded": True},
        cv_bbp.to_image(),
    ))

    cv_bbc = Canvas(3, 3, pal)
    for y in range(4, 18):
        for x in range(48):
            cv_bbc.px(x, y, slate_shingle_px(cv_bbc, x, y - 4, tone=0, seed=353))
    cv_bbc.hline(0, 47, 18, cv_bbc.c("cedar", 5))
    cv_bbc.hline(0, 47, 19, cv_bbc.c("wood", 3))
    cv_bbc.rect(0, 20, 47, 43, cv_bbc.c("darkwood", 1))
    for px0 in (1, 22, 43):
        cv_bbc.rect(px0, 20, px0 + 3, 43, cv_bbc.c("wood", 4))
    # Hanging golden hearth lanterns & stacked oak butterbeer barrels
    for lx0 in (11, 33):
        cv_bbc.rect(lx0, 23, lx0 + 2, 26, cv_bbc.c("yellow", 5))
    for bx0 in (6, 14, 27, 35):
        cv_bbc.rect(bx0, 33, bx0 + 6, 42, cv_bbc.c("cedar", 4))
        cv_bbc.hline(bx0, bx0 + 6, 36, cv_bbc.c("steel", 3))
        cv_bbc.hline(bx0, bx0 + 6, 40, cv_bbc.c("steel", 3))
    paint_dark_granite_plinth(cv_bbc, 0, 47, 47, mossy=True)
    out.append((
        {"id": "wz_canopy_butterbeer_3w", "name": "버터맥주 오크통 야외 캐노피 별채 3w", "role": "arcade_bay", "w": 3, "h": 3, "grounded": True},
        cv_bbc.to_image(),
    ))

    # 13-14: Grimoire & Scroll Bookshop Arcade (`3x2`) & Portal (`3x2`)
    cv_gsa = Canvas(3, 2, pal)
    cv_gsa.hline(0, 47, 0, cv_gsa.c("cedar", 5))
    cv_gsa.rect(0, 1, 47, 3, cv_gsa.c("wood", 4))
    cv_gsa.rect(0, 4, 47, 27, cv_gsa.c("darkwood", 2))
    for bx0 in (5, 26):
        cv_gsa.rect(bx0, 6, bx0 + 16, 22, cv_gsa.c("cedar", 4))
        cv_gsa.rect(bx0 + 1, 7, bx0 + 15, 21, cv_gsa.c("teal", 2))
        cv_gsa.vline(bx0 + 8, 7, 21, cv_gsa.c("cedar", 4))
        # Stacked spellbooks & golden parchment scroll rolls
        cv_gsa.rect(bx0 + 2, 15, bx0 + 6, 20, cv_gsa.c("red", 3))
        cv_gsa.rect(bx0 + 10, 14, bx0 + 14, 20, cv_gsa.c("cream", 5))
        cv_gsa.px(bx0 + 12, 12, cv_gsa.c("yellow", 5))
    for px0 in (0, 22, 44):
        cv_gsa.rect(px0, 4, min(47, px0 + 3), 27, cv_gsa.c("wood", 4))
    paint_dark_granite_plinth(cv_gsa, 0, 47, 31, mossy=False)
    out.append((
        {"id": "wz_arcade_scroll_3w", "name": "고서적·양피지 쇼윈도 기둥 아케이드 3w", "role": "arcade_bay", "w": 3, "h": 2, "grounded": True},
        cv_gsa.to_image(),
    ))

    cv_gsp = Canvas(3, 2, pal)
    for y in range(28):
        for x in range(48):
            cv_gsp.px(x, y, cv_gsp.c("darkwood", 2))
    cv_gsp.hline(0, 47, 0, cv_gsp.c("cedar", 5))
    cv_gsp.rect(13, 1, 34, 6, cv_gsp.c("cedar", 5))
    cv_gsp.rect(15, 2, 32, 5, cv_gsp.c("teal", 3))
    cv_gsp.rect(21, 2, 26, 4, cv_gsp.c("cream", 6))  # open grimoire sign
    cv_gsp.rect(8, 8, 39, 27, cv_gsp.c("cedar", 5))
    for y in range(9, 28):
        for x in range(10, 38):
            if x in (23, 24):
                cv_gsp.px(x, y, cv_gsp.c("yellow", 4) if y == 19 else cv_gsp.c("darkwood", 1))
            elif 11 <= y <= 16 and x not in (10, 22, 25, 37):
                cv_gsp.px(x, y, cv_gsp.c("yellow", 5 if (x + y) % 3 == 0 else 4))
            else:
                cv_gsp.px(x, y, cv_gsp.c("wood", 4 if x < 24 else 3))
    paint_dark_granite_plinth(cv_gsp, 0, 47, 31, mossy=False)
    out.append((
        {"id": "wz_portal_grimoire_3w", "name": "고서적 마법서점 중앙 참나무 정문 3w", "role": "portal", "w": 3, "h": 2, "grounded": True},
        cv_gsp.to_image(),
    ))

    # 15-16: Potion Cauldron Apothecary Portal (`4x2`) & Cauldron Canopy Annex (`3x3`)
    cv_pap = Canvas(4, 2, pal)
    for y in range(28):
        for x in range(64):
            cv_pap.px(x, y, castle_ashlar_px(cv_pap, x, y, mossy=True, seed=367))
    cv_pap.rect(20, 1, 43, 6, cv_pap.c("darkwood", 2))
    cv_pap.rect(22, 2, 41, 5, cv_pap.c("teal", 2))
    cv_pap.rect(29, 3, 34, 5, cv_pap.c("yellow", 4))
    cv_pap.hline(30, 33, 2, cv_pap.c("green", 5))
    for wx0 in (4, 45):
        cv_pap.rect(wx0, 9, wx0 + 14, 23, cv_pap.c("darkwood", 2))
        cv_pap.rect(wx0 + 1, 10, wx0 + 13, 22, cv_pap.c("navy", 1))
        cv_pap.rect(wx0 + 2, 16, wx0 + 5, 21, cv_pap.c("green", 5))
        cv_pap.rect(wx0 + 6, 15, wx0 + 8, 21, cv_pap.c("pink", 4))
        cv_pap.rect(wx0 + 10, 17, wx0 + 12, 21, cv_pap.c("yellow", 5))
    cv_pap.rect(21, 8, 42, 27, cv_pap.c("stone", 5))
    for y in range(9, 28):
        for x in range(23, 41):
            if x in (31, 32):
                cv_pap.px(x, y, cv_pap.c("darkwood", 1))
            elif 11 <= y <= 16 and x not in (23, 30, 33, 40):
                cv_pap.px(x, y, cv_pap.c("green", 5 if (x + y) % 2 == 0 else 4))
            else:
                cv_pap.px(x, y, cv_pap.c("darkwood", 4 if x < 32 else 3))
    paint_dark_granite_plinth(cv_pap, 0, 63, 31, mossy=True)
    out.append((
        {"id": "wz_portal_apothecary_4w", "name": "가마솥 마법약재 상점 정문 4w", "role": "portal", "w": 4, "h": 2, "grounded": True},
        cv_pap.to_image(),
    ))

    cv_pcc = Canvas(3, 3, pal)
    for y in range(4, 18):
        for x in range(48):
            cv_pcc.px(x, y, slate_shingle_px(cv_pcc, x, y - 4, tone=0, seed=373))
    cv_pcc.hline(0, 47, 18, cv_pcc.c("concrete", 5))
    cv_pcc.rect(0, 19, 47, 43, cv_pcc.c("kuro", 1))
    for px0 in (1, 22, 43):
        cv_pcc.rect(px0, 19, px0 + 3, 43, cv_pcc.c("stone", 4))
    # Stacked brass/iron cauldrons & bubbling emerald potion cauldron!
    cv_pcc.rect(8, 35, 16, 42, cv_pcc.c("steel", 3))
    cv_pcc.hline(9, 15, 34, cv_pcc.c("green", 5))
    cv_pcc.px(12, 32, cv_pcc.c("green", 5))
    cv_pcc.rect(28, 36, 34, 42, cv_pcc.c("yellow", 4))
    cv_pcc.rect(35, 34, 40, 42, cv_pcc.c("cedar", 4))
    paint_dark_granite_plinth(cv_pcc, 0, 47, 47, mossy=True)
    out.append((
        {"id": "wz_canopy_cauldron_3w", "name": "가마솥·약초 건조 야외 캐노피 별채 3w", "role": "arcade_bay", "w": 3, "h": 3, "grounded": True},
        cv_pcc.to_image(),
    ))

    # 17-23: Gamekeeper's Thatch Roof (`2x2`/`1x2`), Smokehouse Stone Turret (`3x3` + `3x2`), & Giant Pumpkin Portal (`4x2`)
    for side in ("l", "r"):
        cv = Canvas(2, 2, pal)
        is_l = side == "l"
        for y in range(2, 28):
            outer = int(round((1.0 - (y - 2) / 8.0) * 18)) if y < 10 else 0
            rib = int(round(20 * (1.0 - (y - 2) / 25.0) + 2))
            if is_l:
                for x in range(outer, 32):
                    if y <= 4 and x >= rib:
                        col = cv.c("straw", 5 if y == 2 else 4)
                    elif x in (rib - 1, rib):
                        col = cv.c("straw", 5 if x == rib - 1 else 3)
                    elif x < rib - 1:
                        col = cv.c("wood", 3) if x == outer else _thatch_shingle_px(cv, x, y - 2, 1, 383)
                    else:
                        col = _thatch_shingle_px(cv, x, y - 2, 0, 383)
                    cv.px(x, y, col)
            else:
                x_end = 31 - outer
                rib_r = 31 - rib
                for x in range(0, x_end + 1):
                    if y <= 4 and x <= rib_r:
                        col = cv.c("straw", 5 if y == 2 else 3)
                    elif x in (rib_r, rib_r + 1):
                        col = cv.c("straw", 4 if x == rib_r else 2)
                    elif x > rib_r + 1:
                        col = cv.c("wood", 2) if x == x_end else _thatch_shingle_px(cv, x, y - 2, -1, 383)
                    else:
                        col = _thatch_shingle_px(cv, x, y - 2, 0, 383)
                    cv.px(x, y, col)
        cv.hline(0, 31, 28, cv.c("straw", 5))
        cv.hline(0, 31, 29, cv.c("cedar", 4))
        cv.hline(0, 31, 30, cv.c("wood", 3))
        cv.hline(0, 31, 31, cv.c("darkwood", 2))
        out.append((
            {
                "id": f"wz_roof_thatch_{side}",
                "name": f"숲지기 오두막 억새 초가지붕 {'좌' if is_l else '우'}측",
                "role": "roof_left" if is_l else "roof_right",
                "w": 2,
                "h": 2,
                "projection": "hip_34",
                "minSideEavePx": 20,
            },
            cv.to_image(),
        ))

    for var in ("A", "B"):
        cv = Canvas(1, 2, pal)
        cv.hline(0, 15, 2, cv.c("straw", 5))
        cv.hline(0, 15, 3, cv.c("cedar", 4))
        for y in range(4, 28):
            for x in range(16):
                cv.px(x, y, _thatch_shingle_px(cv, x, y - 2, 0, 383 if var == "A" else 397))
        if var == "B":
            cv.rect(4, 15, 11, 22, cv.c("wood", 3))
            cv.rect(6, 17, 9, 21, cv.c("orange", 5))
        cv.hline(0, 15, 28, cv.c("straw", 5))
        cv.hline(0, 15, 29, cv.c("cedar", 4))
        cv.hline(0, 15, 30, cv.c("wood", 3))
        cv.hline(0, 15, 31, cv.c("darkwood", 2))
        out.append((
            {"id": f"wz_roof_thatch_m{var}", "name": f"숲지기 오두막 억새 초가지붕 중앙 {var}", "role": "roof_mid", "w": 1, "h": 2},
            cv.to_image(),
        ))

    cv_pht = Canvas(3, 3, pal)
    cv_pht.rect(22, 0, 25, 3, cv_pht.c("stone", 5))
    cv_pht.px(23, 0, cv_pht.c("kuro", 1))
    for y in range(4, 27):
        inset = max(0, (11 - y) * 2) if y < 11 else 0
        xl, xr = 2 + inset, 45 - inset
        for x in range(xl, xr + 1):
            if y >= 25:
                col = cv_pht.c("straw", 5 if y == 25 else 3)
            else:
                col = _thatch_shingle_px(cv_pht, x, y, 1 if x < 16 else (-1 if x > 32 else 0), 401)
            cv_pht.px(x, y, col)
    for y in range(27, 48):
        for x in range(7, 41):
            cv_pht.px(x, y, castle_ashlar_px(cv_pht, x, y, mossy=True, seed=409))
    cv_pht.rect(20, 33, 27, 42, cv_pht.c("darkwood", 2))
    cv_pht.rect(21, 34, 26, 41, cv_pht.c("orange", 5))
    out.append((
        {
            "id": "wz_tower_pumpkin_hut_3w",
            "name": "숲지기 석조 훈제실 초가 팔각탑 3w",
            "role": "tower_top",
            "w": 3,
            "h": 3,
            "projection": "pavilion_34",
            "minSideEavePx": 10,
        },
        cv_pht.to_image(),
    ))

    cv_phb = Canvas(3, 2, pal)
    for y in range(0, 28):
        for x in range(7, 41):
            cv_phb.px(x, y, castle_ashlar_px(cv_phb, x, y, mossy=True, seed=419))
    # Giant orange magical pumpkin patch nestled at base of stone tower!
    for px_c, py_c, pr in ((12, 23, 4.5), (35, 23, 4.8)):
        for yy in range(18, 28):
            for xx in range(6, 42):
                if math.hypot(xx - px_c, yy - py_c) <= pr:
                    cv_phb.px(xx, yy, cv_phb.c("orange", 5 if xx < px_c else 3))
        cv_phb.px(px_c, 18, cv_phb.c("foliage", 5))
    paint_dark_granite_plinth(cv_phb, 5, 42, 31, mossy=True)
    out.append((
        {"id": "wz_tower_pumpkin_base_3w", "name": "숲지기 석조 호박밭 탑기단 3w", "role": "tower_base", "w": 3, "h": 2, "grounded": True},
        cv_phb.to_image(),
    ))

    cv_ppl = Canvas(4, 2, pal)
    for y in range(28):
        for x in range(64):
            cv_ppl.px(x, y, castle_ashlar_px(cv_ppl, x, y, mossy=True, seed=421))
    cv_ppl.rect(21, 1, 42, 6, cv_ppl.c("wood", 4))
    cv_ppl.rect(23, 2, 40, 5, cv_ppl.c("darkwood", 2))
    cv_ppl.rect(30, 2, 33, 4, cv_ppl.c("orange", 5))
    # Giant Prize Magical Pumpkins flanking heavy oak lodge door!
    for px_c in (10, 53):
        for yy in range(17, 28):
            for xx in range(px_c - 6, px_c + 7):
                if math.hypot((xx - px_c) * 0.85, yy - 22.5) <= 5.2:
                    rib_p = (xx - px_c) in (-3, 0, 3)
                    cv_ppl.px(xx, yy, cv_ppl.c("orange", 3 if rib_p else (5 if xx < px_c else 4)))
        cv_ppl.rect(px_c - 1, 15, px_c + 1, 17, cv_ppl.c("foliage", 5))
    cv_ppl.rect(21, 8, 42, 27, cv_ppl.c("wood", 5))
    for y in range(9, 28):
        for x in range(23, 41):
            if x in (31, 32):
                cv_ppl.px(x, y, cv_ppl.c("darkwood", 1))
            elif y in (14, 22):
                cv_ppl.px(x, y, cv_ppl.c("steel", 3))
            else:
                cv_ppl.px(x, y, cv_ppl.c("cedar", 4 if x < 32 else 3))
    paint_dark_granite_plinth(cv_ppl, 0, 63, 31, mossy=True)
    out.append((
        {"id": "wz_portal_pumpkin_lodge_4w", "name": "숲지기 대왕호박 오두막 참나무문 4w", "role": "portal", "w": 4, "h": 2, "grounded": True},
        cv_ppl.to_image(),
    ))

    return out


# ===========================================================================
# 5. Assemble 5 Multi-Topology Wizarding Compounds
# ===========================================================================


def build_wizarding_compounds() -> list[dict[str, Any]]:
    sl_r_mids = ["wz_roof_slate_mA", "wz_roof_slate_mB"]
    c2_mids = ["wz_wall_castle2f_mA", "wz_wall_castle2f_mB"]
    gl_r_mids = ["wz_roof_glass_mA", "wz_roof_glass_mB"]
    tu_r_mids = ["wz_roof_tudor_mA", "wz_roof_tudor_mB"]
    tu_w_mids = ["wz_wall_tudor2f_mA", "wz_wall_tudor2f_mB"]

    # 1. wz-bgen-astronomy-great-hall (asymmetric_tower_l, XL 16x12)
    c1_stamps: list[dict[str, Any]] = [
        {"part": "wz_chimney_castle_stone", "x": 1, "y": 1},
        {"part": "wz_chimney_castle_stone", "x": 9, "y": 1},
        {"macro": "ridge_span", "x": 0, "y": 2, "w": 13, "left": "wz_roof_slate_l", "mids": sl_r_mids, "right": "wz_roof_slate_r"},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 13, "left": "wz_wall_castle2f_l", "mids": c2_mids, "right": "wz_wall_castle2f_mA"},
        {"part": "wz_win_candle_lancet_2w", "x": 1, "y": 5},
        {"part": "wz_win_candle_lancet_2w", "x": 5, "y": 5},
        {"part": "wz_win_candle_lancet_2w", "x": 7, "y": 5},
        {"part": "wz_win_candle_lancet_2w", "x": 10, "y": 5},
        {"macro": "band_span", "x": 0, "y": 7, "w": 13, "left": "wz_band_castle_l", "mids": ["wz_band_castle_m"], "right": "wz_band_castle_m"},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 13, "left": "wz_wall_castle1f_l", "mids": ["wz_wall_castle1f_m"], "right": "wz_wall_castle1f_m"},
        {"part": "wz_win_candle_lancet_2w", "x": 1, "y": 8},
        {"part": "wz_win_candle_lancet_2w", "x": 10, "y": 8},
        # Full-height 5-tile stepped Gothic buttresses (`y=5..9`, `gy_top-1=79` roof eave, `gy_bot+1=159` ground plinth -> C5!)
        {"part": "wz_buttress_gothic_5h", "x": 3, "y": 5},
        {"part": "wz_buttress_gothic_5h", "x": 9, "y": 5},
        # Great Hall Portal (`y=7..9`) + Overbite Castle Stair (`y=10` -> C6!)
        {"part": "wz_portal_great_hall", "x": 5, "y": 7},
        {"part": "wz_stair_castle_4w", "x": 5, "y": 10},
        # Forward-stepping 6-Storey Cylindrical Astronomy Spire Tower (`x=12..15, y=0..11`)
        {"part": "wz_tower_cylinder_base_4w", "x": 12, "y": 10},
        {"part": "wz_tower_cylinder_lancet_4w", "x": 12, "y": 8},
        {"part": "wz_tower_cylinder_lancet_4w", "x": 12, "y": 6},
        {"part": "wz_tower_cylinder_lancet_4w", "x": 12, "y": 4},
        {"part": "wz_tower_astronomy_spire", "x": 12, "y": 0},
    ]

    # 2. wz-bgen-herbology-glass-cloister (cloister_quad, L 14x10)
    c2_stamps: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 14, "left": "wz_roof_glass_l", "mids": gl_r_mids, "right": "wz_roof_glass_r"},
        {"part": "wz_crown_glass_dome_4w", "x": 5, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 14, "left": "wz_wall_glasshouse_m", "mids": ["wz_wall_glasshouse_m"], "right": "wz_wall_glasshouse_m"},
        {"part": "wz_portal_herbology_conservatory", "x": 5, "y": 4},
        # West (`x=0..3`) & East (`x=10..13`) Glasshouse Conservatory Wings (`y=2..9`)
        {
            "macro": "gable_wing",
            "x": 0,
            "y": 2,
            "valley": "wz_gable_glass_valley_4w",
            "slope": "wz_gable_glass_slope_4w",
            "slopeRows": 2,
            "front": "wz_gable_glass_front_4w",
        },
        {"part": "wz_bay_glasshouse_wing_4w", "x": 0, "y": 8},
        {
            "macro": "gable_wing",
            "x": 10,
            "y": 2,
            "valley": "wz_gable_glass_valley_4w",
            "slope": "wz_gable_glass_slope_4w",
            "slopeRows": 2,
            "front": "wz_gable_glass_front_4w",
        },
        {"part": "wz_bay_glasshouse_wing_4w", "x": 10, "y": 8},
        # Central Botanical Quad Mandrake Planter Beds (`x=4..5` & `x=8..9`, `y=6`)
        {"part": "wz_prop_mandrake_bed_2w", "x": 4, "y": 6},
        {"part": "wz_prop_mandrake_bed_2w", "x": 8, "y": 6},
        # South Verdigris Glass Cloister Screen & Ornate Iron Botanical Gable Gate (`x=4..9, y=7..9`)
        {"part": "wz_piloti_glass_cloister_2w", "x": 4, "y": 8},
        {"part": "wz_piloti_glass_cloister_2w", "x": 8, "y": 8},
        {"part": "wz_gate_iron_conservatory_2w", "x": 6, "y": 7},
    ]

    # 3. wz-bgen-diagon-spellbook-arcade (arcade_hall, L 14x9)
    c3_stamps: list[dict[str, Any]] = [
        {"part": "wz_chimney_crooked_brick", "x": 1, "y": 0},
        {"part": "wz_chimney_crooked_brick", "x": 11, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 14, "left": "wz_roof_tudor_l", "mids": tu_r_mids, "right": "wz_roof_tudor_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 14, "left": "wz_wall_tudor2f_l", "mids": tu_w_mids, "right": "wz_wall_tudor2f_r"},
        {"part": "wz_win_tudor_oriel_2w", "x": 1, "y": 4},
        {"part": "wz_win_tudor_oriel_2w", "x": 11, "y": 4},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 14, "left": "wz_wall_castle1f_l", "mids": ["wz_wall_castle1f_m"], "right": "wz_wall_castle1f_r"},
        {"part": "wz_arcade_wand_shop_4w", "x": 1, "y": 6},
        {"part": "wz_arcade_spellbook_shop_4w", "x": 9, "y": 6},
        # Forward-stepping Crooked Tudor Gable & Snowy-Owl Portal (`x=5..8, y=2..8`)
        {
            "macro": "gable_wing",
            "x": 5,
            "y": 2,
            "valley": "wz_gable_tudor_valley_4w",
            "slopeRows": 0,
            "front": "wz_gable_tudor_front_4w",
        },
        {"part": "wz_portal_diagon_owl_arch", "x": 5, "y": 6},
    ]

    # 4. wz-bgen-owlery-dorm-skybridge (skybridge_twin, L 14x10)
    c4_stamps: list[dict[str, Any]] = [
        # Left 6w House Dormitory Keep (`x=0..5, y=0..8`)
        {"part": "wz_chimney_castle_stone", "x": 1, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 6, "left": "wz_roof_slate_l", "mids": sl_r_mids, "right": "wz_roof_slate_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "wz_wall_castle2f_l", "mids": c2_mids, "right": "wz_wall_castle2f_r"},
        {"part": "wz_win_candle_lancet_2w", "x": 1, "y": 4},
        {"part": "wz_win_candle_lancet_2w", "x": 3, "y": 4},
        {"macro": "band_span", "x": 0, "y": 6, "w": 6, "left": "wz_band_castle_l", "mids": ["wz_band_castle_m"], "right": "wz_band_castle_m"},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 6, "left": "wz_wall_castle1f_l", "mids": ["wz_wall_castle1f_m"], "right": "wz_wall_castle1f_m"},
        {"part": "wz_portal_dorm_clock_arch", "x": 1, "y": 6},
        # Central 4w Courtyard Breezeway & 2F Covered Wooden Skybridge (`x=6..9, y=6..8`) + Seamless Tower Socket at `(10, 6)`!
        {"part": "wz_skybridge_wooden_covered", "x": 6, "y": 6},
        {"part": "wz_tower_bridge_abutment_1w", "x": 10, "y": 6},
        # Right 4w Cylindrical Owlery Post Tower (`x=10..13, y=0..9`, stepping +1 tile south!)
        {"part": "wz_tower_cylinder_base_4w", "x": 10, "y": 8},
        {"part": "wz_tower_cylinder_lancet_4w", "x": 10, "y": 6},
        {"part": "wz_tower_cylinder_lancet_4w", "x": 10, "y": 4},
        {"part": "wz_tower_owlery_top", "x": 10, "y": 0},
    ]

    # 5. wz-bgen-potions-boathouse-terrace (terrace_acropolis, L 14x10)
    c5_stamps: list[dict[str, Any]] = [
        {"part": "wz_chimney_castle_stone", "x": 2, "y": 0},
        {"part": "wz_chimney_castle_stone", "x": 10, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 14, "left": "wz_roof_slate_l", "mids": sl_r_mids, "right": "wz_roof_slate_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 14, "left": "wz_wall_castle2f_l", "mids": c2_mids, "right": "wz_wall_castle2f_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 14, "left": "wz_wall_castle1f_l", "mids": ["wz_wall_castle1f_m"], "right": "wz_wall_castle1f_r"},
        {"part": "wz_win_potions_emerald_2w", "x": 1, "y": 4},
        {"part": "wz_win_potions_emerald_2w", "x": 11, "y": 4},
        {"part": "wz_win_potions_emerald_2w", "x": 1, "y": 6},
        {"part": "wz_win_potions_emerald_2w", "x": 11, "y": 6},
        # Central Potions Gable (`y=2..5`) + Portal (`y=6..7`)
        {
            "macro": "gable_wing",
            "x": 5,
            "y": 2,
            "valley": "wz_gable_castle_valley_4w",
            "slopeRows": 0,
            "front": "wz_gable_potions_front_4w",
        },
        {"part": "wz_portal_potions_hall", "x": 5, "y": 6},
        # Lower Full-Width Mossy Granite Boathouse Bastion & `C6` Grand Stair (`x=0..13, y=8..9`)
        {"part": "wz_terrace_boathouse_watergate_4w", "x": 0, "y": 8},
        {"part": "wz_terrace_potions_grand_stair_6w", "x": 4, "y": 8},
        {"part": "wz_terrace_boathouse_watergate_4w", "x": 10, "y": 8},
        # Full-height stepped Gothic buttresses (`y=4..7`, `gy_top-1=63` roof eave, `gy_bot+1=128` terrace parapet -> C5!)
        {"part": "wz_buttress_gothic_4h", "x": 4, "y": 4},
        {"part": "wz_buttress_gothic_4h", "x": 9, "y": 4},
    ]

    return [
        {
            "id": "wz-bgen-astronomy-great-hall",
            "name": "마법학교 대연회장·천문탑 성채",
            "topology": "asymmetric_tower_l",
            "tier": "xlarge",
            "w": 16,
            "h": 12,
            "door": {"dx": 6, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 8, "dy": 8, "w": 1, "h": 1},
            "labels": {
                "ko": "대연회장·천문탑",
                "en": "GREAT HALL",
                "ja": "大広間・天文塔",
                "zh": "大礼堂·天文塔",
            },
            "description": "공중 촛불이 빛나는 고딕 스테인드글라스 대연회장 우측으로 황금 혼천의와 황동 망원경이 달린 6층 원추 청슬레이트 천문탑이 남향 돌출한 마법학교 본관 성채.",
            "tags": ["wizarding", "academy", "great-hall", "astronomy-tower", "castle"],
            "stamps": c1_stamps,
        },
        {
            "id": "wz-bgen-herbology-glass-cloister",
            "name": "약초학 마법 유리온실 정원",
            "topology": "cloister_quad",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 6, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 7, "dy": 8, "w": 1, "h": 1},
            "labels": {
                "ko": "약초학 온실",
                "en": "HERBOLOGY",
                "ja": "薬草学温室",
                "zh": "草药学温室",
            },
            "passableCells": [
                [6, 6], [7, 6],
                [4, 7], [5, 7], [6, 7], [7, 7], [8, 7], [9, 7],
                [6, 8], [7, 8],
            ],
            "description": "보타니컬 유리돔 본관과 동·서 맨드레이크 온실 익랑, 남측 청록 연철 박공 아치 정문이 석조 약초 화단 중정을 ㅁ자로 감싸는 마법 약초학 온실.",
            "tags": ["wizarding", "academy", "herbology", "greenhouse", "cloister"],
            "stamps": c2_stamps,
        },
        {
            "id": "wz-bgen-diagon-spellbook-arcade",
            "name": "마법 상점가 지팡이·마도서 아케이드",
            "topology": "arcade_hall",
            "tier": "large",
            "w": 14,
            "h": 9,
            "door": {"dx": 6, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 8, "dy": 7, "w": 1, "h": 1},
            "labels": {
                "ko": "마도서·지팡이 상가",
                "en": "SPELL ARCADE",
                "ja": "魔導書・杖街",
                "zh": "魔杖魔法书廊",
            },
            "description": "삐뚤빼뚤 적벽돌 굴뚝과 매력적인 튜더 반목조 2층 아래로 좌측 지팡이 상점과 우측 마도서·가마솥 쇼윈도 기둥 아케이드가 열리고 흰올빼미 현판 중앙 박공문이 돌출한 마법 상점가.",
            "tags": ["wizarding", "diagon", "wand-shop", "spellbook", "arcade"],
            "stamps": c3_stamps,
        },
        {
            "id": "wz-bgen-owlery-dorm-skybridge",
            "name": "기숙사 탑·부엉이 우편탑 구름다리",
            "topology": "skybridge_twin",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 2, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 7, "w": 1, "h": 1},
            "labels": {
                "ko": "기숙사·부엉이탑",
                "en": "OWLERY BRIDGE",
                "ja": "寮塔・梟郵便塔",
                "zh": "宿舍·猫头鹰塔",
            },
            "passableCells": [
                [7, 7], [8, 7],
                [6, 8], [7, 8], [8, 8], [9, 8],
                [6, 9], [7, 9], [8, 9], [9, 9],
            ],
            "description": "좌측 기숙사 성채와 우측 원통형 흰올빼미 우편탑 사이를 1층 시계 중정 관통 통로와 2층 X트러스 목조 지붕 구름다리로 연결한 마법학교 쌍둥이 동.",
            "tags": ["wizarding", "dormitory", "owlery", "skybridge", "castle"],
            "stamps": c4_stamps,
        },
        {
            "id": "wz-bgen-potions-boathouse-terrace",
            "name": "호숫가 지하감옥·보트하우스 성벽단",
            "topology": "terrace_acropolis",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 6, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 8, "dy": 6, "w": 1, "h": 1},
            "labels": {
                "ko": "마법약·보트하우스",
                "en": "POTIONS KEEP",
                "ja": "魔法薬・艇庫壇",
                "zh": "魔药地窖·船屋",
            },
            "description": "나룻배가 정박한 고딕 수문 아치와 이끼 낀 화강암 호숫가 성벽 축대·광폭 에메랄드 횃불 대계단 위에 에메랄드 장미창 마법약 연구동이 솟은 성벽단.",
            "tags": ["wizarding", "potions", "boathouse", "dungeon", "terrace"],
            "stamps": c5_stamps,
        },
        # 6. Wandmaker Atelier & Woodcraft Shop (`asymmetric_tower_l`, M 9x7 = 63 cells)
        {
            "id": "wz-bgen-wandmaker-atelier-shop",
            "name": "지팡이 장인 목공 상점",
            "topology": "asymmetric_tower_l",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 2, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 2, "dy": 5, "w": 2, "h": 1},
            "labels": {
                "ko": "지팡이 목공방",
                "en": "WAND ATELIER",
                "ja": "杖職人の工房店",
                "zh": "魔杖匠人木工坊",
            },
            "description": "수천 개의 지팡이 상자가 쌓인 황금 지팡이 풍향계 반목조 다락 첨탑이 우측에 솟고 벨벳 보우윈도 쇼윈도가 달린 마법 지팡이 공방 상점.",
            "tags": ["wizarding", "wandmaker", "atelier", "shop", "village"],
            "stamps": [
                {"part": "wz_chimney_crooked_brick", "x": 1, "y": 1},
                {"macro": "ridge_span", "x": 0, "y": 2, "w": 7, "left": "wz_roof_tudor_l", "mids": tu_r_mids, "right": "wz_roof_tudor_r"},
                {"macro": "wall_span", "x": 0, "y": 5, "w": 7, "left": "wz_wall_castle1f_l", "mids": ["wz_wall_castle1f_m"], "right": "wz_wall_castle1f_m"},
                {"part": "wz_portal_wandmaker_4w", "x": 1, "y": 5},
                {"part": "wz_tower_wandmaker_base_3w", "x": 6, "y": 3},
                {"part": "wz_tower_wandmaker_base_3w", "x": 6, "y": 5},
                {"part": "wz_tower_wandmaker_top_3w", "x": 6, "y": 0},
            ],
        },
        # 7. Butterbeer Hearth Pub & Inn (`canopy_annex`, L 10x8 = 80 cells)
        {
            "id": "wz-bgen-butterbeer-hearth-pub",
            "name": "버터맥주 벽난로 주점 여관",
            "topology": "canopy_annex",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 2, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 2, "dy": 6, "w": 2, "h": 1},
            "labels": {
                "ko": "버터맥주 주점",
                "en": "BUTTERBEER PUB",
                "ja": "バタービール酒場",
                "zh": "黄油啤酒壁炉酒馆",
            },
            "description": "삐뚤빼뚤 적벽돌 굴뚝과 따스한 벽난로 불빛이 새어 나오는 튜더 반목조 본관 우측에 오크통 캐노피 별채가 붙은 마법 마을 버터맥주 여관 주점.",
            "tags": ["wizarding", "butterbeer", "pub", "tavern", "inn"],
            "stamps": [
                {"part": "wz_chimney_crooked_brick", "x": 1, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 7, "left": "wz_roof_tudor_l", "mids": tu_r_mids, "right": "wz_roof_tudor_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 7, "left": "wz_wall_tudor2f_l", "mids": tu_w_mids, "right": "wz_wall_tudor2f_mB"},
                {"part": "wz_win_tudor_oriel_2w", "x": 1, "y": 4},
                {"part": "wz_win_tudor_oriel_2w", "x": 4, "y": 4},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 7, "left": "wz_wall_castle1f_l", "mids": ["wz_wall_castle1f_m"], "right": "wz_wall_castle1f_m"},
                {"part": "wz_portal_butterbeer_4w", "x": 1, "y": 6},
                {"part": "wz_canopy_butterbeer_3w", "x": 7, "y": 5},
            ],
        },
        # 8. Mint-Gable Magical Sweetshop (`cruciform_portico`, M 8x7 = 56 cells)
        {
            "id": "wz-bgen-sweetshop-mint-gable",
            "name": "박하지붕 마법 과자점",
            "topology": "cruciform_portico",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "labels": {
                "ko": "박하 마법과자점",
                "en": "SWEETSHOP",
                "ja": "薄荷屋根の魔法菓子店",
                "zh": "薄荷魔法糖果店",
            },
            "passableCells": [[0, 6], [1, 6], [6, 6], [7, 6]],
            "description": "박하색 비늘지붕과 분홍 사탕 장식 본채 정면으로 페퍼민트 롤리팝 둥근창 박공과 알록달록 마법 사탕 병 쇼윈도 포티코가 돌출한 마법 과자점.",
            "tags": ["wizarding", "sweetshop", "candy", "mint", "shop"],
            "stamps": [
                {"part": "wz_chimney_crooked_brick", "x": 1, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "wz_roof_mint_l", "mids": ["wz_roof_mint_mA", "wz_roof_mint_mB"], "right": "wz_roof_mint_r"},
                {"macro": "wall_span", "x": 0, "y": 3, "w": 8, "left": "wz_wall_tudor2f_l", "mids": tu_w_mids, "right": "wz_wall_tudor2f_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 8, "left": "wz_wall_castle1f_l", "mids": ["wz_wall_castle1f_m"], "right": "wz_wall_castle1f_r"},
                {"macro": "gable_wing", "x": 2, "y": 1, "valley": "wz_gable_mint_valley_4w", "slopeRows": 0, "front": "wz_gable_mint_front_4w"},
                {"part": "wz_portal_sweetshop_4w", "x": 2, "y": 5},
            ],
        },
        # 9. Grimoire & Scroll Magical Bookshop (`arcade_hall`, M 9x7 = 63 cells)
        {
            "id": "wz-bgen-grimoire-scroll-bookshop",
            "name": "고서적·양피지 마법 서점",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 4, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 5, "w": 2, "h": 1},
            "labels": {
                "ko": "마도서·양피지서점",
                "en": "GRIMOIRE SHOP",
                "ja": "古魔導書・羊皮紙書店",
                "zh": "古魔导书羊皮纸书店",
            },
            "description": "튜더 돌출창 2층 서고 아래 가죽 장정 마도서와 황금 양피지 두루마리가 진열된 3연 참나무 기둥 아케이드가 펼쳐진 마법 서점.",
            "tags": ["wizarding", "bookshop", "grimoire", "scroll", "arcade"],
            "stamps": [
                {"part": "wz_chimney_crooked_brick", "x": 1, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 6, "left": "wz_roof_tudor_l", "mids": tu_r_mids, "right": "wz_roof_tudor_r"},
                {"macro": "ridge_span", "x": 5, "y": 2, "w": 4, "left": "wz_roof_mint_l", "mids": [], "right": "wz_roof_mint_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 9, "left": "wz_wall_tudor2f_l", "mids": tu_w_mids, "right": "wz_wall_tudor2f_r"},
                {"part": "wz_win_tudor_oriel_2w", "x": 1, "y": 4},
                {"part": "wz_win_tudor_oriel_2w", "x": 6, "y": 4},
                {"part": "wz_arcade_scroll_3w", "x": 0, "y": 5},
                {"part": "wz_portal_grimoire_3w", "x": 3, "y": 5},
                {"part": "wz_arcade_scroll_3w", "x": 6, "y": 5},
            ],
        },
        # 10. Potion & Cauldron Apothecary (`canopy_annex`, M 8x7 = 56 cells)
        {
            "id": "wz-bgen-potion-cauldron-apothecary",
            "name": "가마솥 마법약재 상점",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 1, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 1, "dy": 5, "w": 2, "h": 1},
            "labels": {
                "ko": "가마솥 약재상",
                "en": "CAULDRON SHOP",
                "ja": "大釜・魔法薬材店",
                "zh": "坩埚魔药材店",
            },
            "description": "에메랄드 약병이 빛나는 청슬레이트 석조 약방 우측으로 황동·무쇠 가마솥이 끓어오르는 야외 캐노피 작업장이 연결된 마법약재 상점.",
            "tags": ["wizarding", "potion", "cauldron", "apothecary", "shop"],
            "stamps": [
                {"part": "wz_chimney_castle_stone", "x": 1, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 5, "left": "wz_roof_slate_l", "mids": ["wz_roof_slate_mB"], "right": "wz_roof_slate_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 5, "left": "wz_wall_castle2f_l", "mids": ["wz_wall_castle2f_mA"], "right": "wz_wall_castle2f_mB"},
                {"part": "wz_win_potions_emerald_2w", "x": 1, "y": 4},
                {"macro": "wall_span", "x": 0, "y": 5, "w": 5, "left": "wz_wall_castle1f_l", "mids": ["wz_wall_castle1f_m"], "right": "wz_wall_castle1f_m"},
                {"part": "wz_portal_apothecary_4w", "x": 0, "y": 5},
                {"part": "wz_canopy_cauldron_3w", "x": 5, "y": 4},
            ],
        },
        # 11. Gamekeeper Stone & Pumpkin Lodge (`asymmetric_tower_l`, M 9x7 = 63 cells)
        {
            "id": "wz-bgen-gamekeeper-pumpkin-lodge",
            "name": "숲지기 석조 호박 오두막",
            "topology": "asymmetric_tower_l",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 5, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 5, "w": 2, "h": 1},
            "labels": {
                "ko": "숲지기 호박오두막",
                "en": "PUMPKIN LODGE",
                "ja": "森番の南瓜石小屋",
                "zh": "守林人南瓜石屋",
            },
            "description": "이끼 낀 화강암 훈제실 초가 팔각탑이 좌측에 자리하고 대왕 마법 호박들이 현관 앞을 지키는 금지된 숲 어귀의 숲지기 오두막.",
            "tags": ["wizarding", "gamekeeper", "pumpkin", "lodge", "cottage"],
            "stamps": [
                {"part": "wz_chimney_castle_stone", "x": 6, "y": 1},
                {"macro": "ridge_span", "x": 2, "y": 2, "w": 7, "left": "wz_roof_thatch_l", "mids": ["wz_roof_thatch_mA", "wz_roof_thatch_mB"], "right": "wz_roof_thatch_r"},
                {"macro": "wall_span", "x": 2, "y": 4, "w": 7, "left": "wz_wall_castle2f_mA", "mids": c2_mids, "right": "wz_wall_castle2f_r"},
                {"macro": "wall_span", "x": 2, "y": 5, "w": 7, "left": "wz_wall_castle1f_m", "mids": ["wz_wall_castle1f_m"], "right": "wz_wall_castle1f_r"},
                {"part": "wz_portal_pumpkin_lodge_4w", "x": 4, "y": 5},
                {"part": "wz_tower_pumpkin_base_3w", "x": 0, "y": 3},
                {"part": "wz_tower_pumpkin_base_3w", "x": 0, "y": 5},
                {"part": "wz_tower_pumpkin_hut_3w", "x": 0, "y": 0},
            ],
        },
    ]


def main() -> int:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    ASSEMBLED_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    authored: list[tuple[dict[str, Any], Image.Image]] = []
    authored.extend(build_castle_core_parts(pal))
    authored.extend(build_cylindrical_tower_parts(pal))
    authored.extend(build_herbology_glass_parts(pal))
    authored.extend(build_diagon_skybridge_terrace_parts(pal))
    authored.extend(build_hogsmeade_village_parts(pal))

    parts_meta: list[dict[str, Any]] = []
    part_defs: dict[str, dict[str, Any]] = {}
    part_images: dict[str, Image.Image] = {}
    for pdef, pim in authored:
        pid = str(pdef["id"])
        fname = f"{pid}.png"
        out_png = PARTS_DIR / fname
        pim.save(out_png, format="PNG", optimize=True)
        rep = verify_part_image(out_png, pal)
        assert rep.ok, f"{pid} failed verify_part_image: {rep}"
        entry = {**pdef, "file": fname}
        parts_meta.append(entry)
        part_defs[pid] = entry
        part_images[pid] = pim

    p_errs, p_warns = verify_parts_collection(parts_meta, PARTS_DIR, pal)
    if p_warns:
        print("Wizarding part warnings:", p_warns)
    assert not p_errs, "Wizarding part gate errors:\n  - " + "\n  - ".join(p_errs)

    comp_specs = build_wizarding_compounds()
    compounds: list[AssembledCompound] = []
    comp_errs: list[str] = []
    for cspec in comp_specs:
        comp, cerrs = assemble_compound(cspec, part_defs, part_images)
        comp_errs.extend(cerrs)
        compounds.append(comp)
    assert not comp_errs, "Wizarding compound gate errors:\n  - " + "\n  - ".join(comp_errs)

    kit_doc = {
        "kitId": "wizarding-world-bgen-v1",
        "title": "마법학교·마법상점가(wizarding_world) 조립형 중·대형(M·L·XL) 11동 시공 건축 키트 v1",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/building-gen/palettes/fable-city.json",
        "partsDir": "parts",
        "assembledDir": "assembled",
        "parts": parts_meta,
        "compounds": comp_specs,
    }
    KIT_PATH.write_text(json.dumps(kit_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {KIT_PATH} ({len(parts_meta)} parts, {len(comp_specs)} compounds)")

    env = {"PYTHONPATH": str(BGEN_ROOT)}
    for verb in ("verify", "assemble", "sheet", "pack"):
        subprocess.run(
            [sys.executable, "-m", "building_gen.cli", verb, str(KIT_PATH)],
            cwd=ROOT,
            env={**os.environ, **env},
            check=True,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
