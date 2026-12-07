#!/usr/bin/env python3
"""Archetype Pack 01: `01_thatch_gable` (황금 초가지붕 · 세로 좁은 박공 & 외벽 나무 계단 오두막).

Authors 19 modular 16px-grid golden-straw thatch & cottage parts strictly locked to
`harness/building-gen/palettes/beodeul-city.json` (pv=0, av=0, #000000=0px,
interior_dark0_ratio <= 0.28), reuses shared v3 parts (`parts_v2/*` cavities, 4-frame
animated doors, windows + `parts/tc_*` half-timber 2F, oak jetty bands, stone 1F), and
compiles 3 distinct non-boxy cottage archetypes in true 2-Layer RPG Maker format:

  1. `house_01_narrow_thatch.png` (6w tall narrow front-facing golden thatch gable house
     with receding steep straw ridge, stone chimney, half-timber gable & mullioned 2F)
  2. `house_02_thatch_ext_stairs.png` (10w golden thatch cottage with LEFT exterior wooden
     staircase climbing to a 2F landing doorway, thatch dormer, overhanging wooden entry
     hood, and raised stone flower border)
  3. `house_03_thatch_farmstead.png` (10w wide 1-story golden thatch farmstead cottage with
     open coopered-barrel & split-firewood alcove, boulder plinth, and shuttered windows)

Also outputs:
  - `anim_house_02.gif` (2x nearest-neighbor animated 4-frame door GIF of house_02 + hero)
  - `qa_showcase.png` (2x zoomed QA showcase grid of all 3 houses + key new parts)
  - `manifest.json`
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[4]
BGEN_ROOT = REPO_ROOT / "harness" / "building-gen"
if str(BGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(BGEN_ROOT))

from building_gen.combinator import (
    V2_EXTRA_PARTS,
    BuildingRecipe,
    CompiledLayeredBuilding,
    DoorEventSpec,
    LayeredBuildingCompiler,
    LayeredTileAtlas,
)
from building_gen.gates import verify_parts_collection
from building_gen.palette import TILE_SIZE, LoadedPalette, load_palette, verify_part_image

PALETTE_PATH = BGEN_ROOT / "palettes" / "beodeul-city.json"
SHARED_PARTS_V1 = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "parts"
SHARED_PARTS_V2 = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "parts_v2"

OUT_DIR = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "arch_types" / "01_thatch_gable"
PARTS_OUT = OUT_DIR / "parts"

GRASS_TILE_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/scratch/pilot-modular/grass_tile.png"
)
HERO_SPRITE_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/scratch/pilot-v2/hero_24x32.png"
)

RGB = tuple[int, int, int]


def _hash2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class Canvas:
    """Deterministic RGBA pixel buffer strictly locked to `beodeul-city.json`."""

    def __init__(self, w_tiles: int, h_tiles: int, pal: LoadedPalette) -> None:
        self.w = w_tiles * TILE_SIZE
        self.h = h_tiles * TILE_SIZE
        self.pal = pal
        self.ramps = pal.ramps
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def hex(self, hx: str) -> RGB:
        s = hx.strip().lstrip("#")
        rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
        assert rgb in self.pal.allowed_rgb, f"{hx} not in beodeul-city locked palette"
        return rgb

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

    def add_wall_shadow(self, shd_rgb: RGB) -> None:
        orig_op = self.buf[:, :, 3] == 255
        for y in range(self.h):
            for x in range(self.w):
                if orig_op[y, x]:
                    continue
                has_left = x > 0 and orig_op[y, x - 1]
                has_top = y > 0 and orig_op[y - 1, x]
                if has_left or has_top:
                    self.px(x, y, shd_rgb)

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


def _thatch_palette(cv: Canvas) -> dict[str, RGB]:
    """Curated golden straw, honey ochre, toasted rye, timber, stone, and foliage colors."""
    return {
        # Golden straw ramp (sunlit tips -> rich gold -> warm ochre -> deep straw shadows)
        "st_tip": cv.hex("#f0df97"),   # bright wheat straw highlight
        "st_gold": cv.hex("#fbc10d"),  # saturated golden straw sun-catch
        "st_ochre": cv.hex("#c69250"), # warm golden ochre body
        "st_honey": cv.hex("#ad793e"), # honey rye midtone
        "st_amber": cv.hex("#ba7033"), # toasted amber straw
        "st_rye": cv.hex("#a26e36"),   # warm dry straw
        "st_med": cv.hex("#ae6930"),   # medium ochre straw
        "st_shd1": cv.hex("#885a26"),  # straw bundle crease
        "st_olive": cv.hex("#694b05"), # damp olive-straw undertone
        "st_shd2": cv.hex("#6f4725"),  # deep bundle groove / hazel spar
        "st_shd3": cv.hex("#573921"),  # cut straw coat step
        "st_shd4": cv.hex("#452a17"),  # deep thatch butt shadow
        "st_dark": cv.hex("#312210"),  # under-eave shadow
        "shd": cv.hex("#22150c"),      # 1px crisp drop shadow
        "cav1": cv.hex("#1e150a"),
        "cav0": cv.hex("#130d06"),
        # Plaster & cream
        "pl_hi": cv.hex("#f4ddcc"),
        "pl_lt": cv.hex("#ebd5c5"),
        "pl_md": cv.hex("#e5d4c3"),
        "pl_sh": cv.hex("#c8b5a8"),
        "pl_dk": cv.hex("#9a8c81"),
        "pl_dp": cv.hex("#867972"),
        # Stone & iron
        "s_hi": cv.hex("#dee0dd"),
        "s_lt": cv.hex("#c5c7c4"),
        "s_md": cv.hex("#a8aaa7"),
        "s_m2": cv.hex("#929391"),
        "s_dk": cv.hex("#777579"),
        "s_d2": cv.hex("#595b58"),
        "s_d3": cv.hex("#4b4b52"),
        "s_dp": cv.hex("#37383c"),
        "s_bk": cv.hex("#262729"),
        # Glass
        "gl0": cv.hex("#071528"),
        "gl1": cv.hex("#201e45"),
        "gl2": cv.hex("#212d42"),
        "gl3": cv.hex("#374243"),
        "gl4": cv.hex("#5b6667"),
        # Foliage & flowers
        "gr0": cv.hex("#3f723e"),
        "gr1": cv.hex("#618c3b"),
        "gr2": cv.hex("#729c44"),
        "gr3": cv.hex("#8bb14e"),
        "fl_red": cv.hex("#a40100"),
        "fl_r2": cv.hex("#923b3a"),
        "fl_r3": cv.hex("#6b2c2b"),
        "fl_pot": cv.hex("#c87937"),
        "fl_pot2": cv.hex("#9b5d2b"),
        "fl_lav": cv.hex("#cbc6e5"),
        "fl_blu": cv.hex("#5650b5"),
    }


# =============================================================================
# 1. HORIZONTAL GOLDEN STRAW THATCH ROOF SUITE (`tg_roof_l`, `mA`, `mB`, `r`)
# =============================================================================


def _paint_horizontal_thatch_field(
    cv: Canvas,
    c: dict[str, RGB],
    x0: int,
    x1: int,
    *,
    variant: str,
) -> None:
    """Paint lush combed golden straw thatch across `y=4..47` with zero 16px X seams."""
    # 1) Plump Braided Golden Straw Ridge Roll + Hazel Cross-Spars (`y=4..9`)
    for x in range(x0, x1 + 1):
        xm = x % 16
        braid = (xm % 4)
        spar_x = xm in (3, 4, 11, 12)
        peg_x = xm in (3, 11)

        # Ridge roll top contour (`y=4`)
        cv.px(x, 4, c["st_amber"] if braid in (0, 3) else c["st_ochre"])
        # Sunlit golden straw crown (`y=5..6`)
        cv.px(x, 5, c["st_tip"] if braid in (1, 2) else c["st_gold"])
        cv.px(x, 6, c["st_gold"] if braid == 2 else (c["st_tip"] if braid == 1 else c["st_ochre"]))
        # Ridge roll lower belly + hazel cross-spar liggers (`y=7..8`)
        if spar_x:
            cv.px(x, 7, c["st_tip"] if peg_x else c["st_shd2"])
            cv.px(x, 8, c["st_shd2"] if peg_x else c["st_shd3"])
        else:
            cv.px(x, 7, c["st_ochre"] if braid in (1, 2) else c["st_amber"])
            cv.px(x, 8, c["st_med"] if (xm % 2 == 0) else c["st_shd1"])
        # Scalloped ridge apron shadow (`y=9`)
        cv.px(x, 9, c["st_shd3"] if (xm % 4 in (0, 3)) else c["st_shd2"])

    # 2) 4 Thick Overlapping Combed Golden Straw Coats (`y=10..42`)
    #    Coat boundaries: [10..17], [18..25], [26..34], [35..42]
    coats = [(10, 17, 0), (18, 25, 1), (26, 34, 2), (35, 42, 3)]
    v_seed_main = 429 if variant == "mB" else 411
    for cy0, cy1, c_idx in coats:
        ch = cy1 - cy0 + 1
        stag = (c_idx * 5 + (7 if variant == "mB" else 0)) % 16
        for y in range(cy0, cy1 + 1):
            ry = y - cy0
            for x in range(x0, x1 + 1):
                # Lock only 1px tile boundary (x%16 in {0, 15}) so mA & mB never look repetitive!
                is_edge = (x % 16) in (0, 15)
                if is_edge:
                    xm = (x + c_idx * 3) % 16
                    v_seed = 410
                else:
                    xm = (x + stag) % 16
                    v_seed = v_seed_main
                bundle_id = xm // 2
                bx = xm % 2
                h = _hash2(x if not is_edge else (x % 16), y * 7 + c_idx, v_seed)
                b_hash = _hash2(bundle_id, c_idx, v_seed)
                butt_jog = b_hash % 2

                # Silky golden wheat-straw gradient (avoids blocky vertical yellow bars)
                if c_idx == 0:
                    stalk_l = c["st_tip"] if (b_hash % 3 == 0 and ry < 5) else (c["st_gold"] if b_hash % 2 == 0 else c["st_ochre"])
                    stalk_r = c["st_ochre"] if (h % 3 != 0) else c["st_honey"]
                    crease = c["st_amber"] if (ry < ch - 2) else c["st_shd1"]
                elif c_idx == 1:
                    stalk_l = c["st_gold"] if (b_hash % 4 == 0 and ry < 4) else (c["st_ochre"] if b_hash % 2 == 0 else c["st_honey"])
                    stalk_r = c["st_honey"] if (h % 2 == 0) else c["st_amber"]
                    crease = c["st_med"] if (ry < 3) else c["st_shd1"]
                elif c_idx == 2:
                    stalk_l = c["st_ochre"] if (b_hash % 3 != 0) else c["st_honey"]
                    stalk_r = c["st_amber"] if (h % 2 == 0) else c["st_rye"]
                    crease = c["st_shd1"] if (ry < ch - 2) else c["st_shd2"]
                else:
                    stalk_l = c["st_ochre"] if (b_hash % 4 == 0 and ry < 3) else c["st_honey"]
                    stalk_r = c["st_med"] if (h % 2 == 0) else c["st_amber"]
                    crease = c["st_shd1"] if (ry < 3) else c["st_shd2"]

                if ry == ch - 1:
                    col = c["st_shd3"] if (bx == 1 or butt_jog == 0) else c["st_shd2"]
                elif ry == ch - 2 and butt_jog == 1 and bx == 1:
                    col = c["st_shd2"]
                elif bx == 0:
                    col = stalk_r if ((ry + b_hash) % 4 == 0) else stalk_l
                else:
                    is_crease = ((ry + h) % 3 == 1)
                    col = crease if is_crease else stalk_r

                cv.px(x, y, col)

    # 3) Variant B signature organic details (sun-bleached golden patch + tiny green clover/moss tuft near eave)
    if variant == "mB":
        for px_x, px_y, col in [
            (5, 20, c["st_tip"]), (6, 20, c["st_gold"]), (5, 21, c["st_tip"]), (6, 21, c["st_tip"]),
            (7, 21, c["st_gold"]), (6, 22, c["st_ochre"]),
            (10, 39, c["gr2"]), (11, 39, c["gr3"]), (10, 40, c["gr1"]), (11, 40, c["gr0"]), (12, 40, c["gr1"]),
        ]:
            if x0 <= px_x <= x1:
                cv.px(px_x, px_y, col)

    # 4) Horizontal Hazel Sway/Ledger Pole Binding near lower skirt (`y=36..37`)
    for x in range(x0, x1 + 1):
        xm = x % 16
        tie = xm in (2, 10)
        if tie:
            cv.px(x, 35, c["st_shd3"])
            cv.px(x, 36, c["st_tip"])   # willow binding knot highlight
            cv.px(x, 37, c["st_shd4"])
        else:
            cv.px(x, 36, c["st_ochre"] if (xm % 2 == 0) else c["st_tip"])
            cv.px(x, 37, c["st_shd2"] if (xm % 3 != 0) else c["st_shd3"])

    # 5) Thick Plush Shaggy Golden Straw Drip Eaves (`y=43..47`)
    for x in range(x0, x1 + 1):
        xm = x % 16
        tuft = ((xm * 5 + 3) % 4)  # 0..3 jagged straw overhang rhythm
        cv.px(x, 43, c["st_tip"] if tuft == 0 else (c["st_ochre"] if tuft in (1, 2) else c["st_med"]))
        cv.px(x, 44, c["st_ochre"] if tuft in (0, 1) else (c["st_med"] if tuft == 2 else c["st_shd2"]))
        cv.px(x, 45, c["st_shd2"] if tuft in (0, 1) else c["st_shd3"])
        cv.px(x, 46, c["st_shd3"] if tuft == 0 else c["st_shd4"])
        cv.px(x, 47, c["st_dark"] if (xm % 2 == 0) else c["shd"])


def make_horizontal_thatch_roofs(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    # 1. tg_roof_l (2x3 = 32x48, projection hip_34, 30px vertical West side eave y=18..47)
    cv_l = Canvas(2, 3, pal)
    c = _thatch_palette(cv_l)
    _paint_horizontal_thatch_field(cv_l, c, 0, 31, variant="mA")

    for y in range(4, 48):
        if y < 18:
            outer_x = int(round((1.0 - (y - 4) / 14.0) * 22))
            if outer_x > 0:
                cv_l.hline(0, outer_x - 1, y, None)
        else:
            outer_x = 0  # 30px vertical West side eave (y=18..47 >= 22px -> passes Gate hip_34!)

        if y <= 43:
            t_rib = (y - 4) / 39.0
            hip_rib = int(round(23 * (1.0 - t_rib) + 2 * t_rib))
            for x in range(outer_x, min(32, hip_rib + 3)):
                if x in (hip_rib, hip_rib + 1):
                    # Plump braided golden straw West hip roll
                    is_hi = (x == hip_rib)
                    cv_l.px(x, y, c["st_tip"] if (is_hi and y % 3 != 0) else (c["st_gold"] if is_hi else c["st_ochre"]))
                elif x == hip_rib + 2 and y >= 9:
                    cv_l.px(x, y, c["st_shd1"] if (y % 4 != 0) else c["st_shd2"])
                elif x < hip_rib:
                    # Bright sunlit West 3/4 straw hip slope combing down-left
                    diag = (x + y) % 4
                    coat_step = (y % 8) == 7
                    if x == outer_x:
                        cv_l.px(x, y, c["st_ochre"] if (y % 3 != 0) else c["st_shd1"])
                    elif coat_step:
                        cv_l.px(x, y, c["st_med"] if diag != 0 else c["st_shd1"])
                    elif diag in (0, 1):
                        cv_l.px(x, y, c["st_tip"] if (y < 28 or diag == 0) else c["st_gold"])
                    elif diag == 2:
                        cv_l.px(x, y, c["st_gold"] if y < 24 else c["st_ochre"])
                    else:
                        cv_l.px(x, y, c["st_ochre"] if y < 30 else c["st_amber"])
        else:
            cv_l.px(0, y, c["st_shd2"] if y < 46 else c["st_shd4"])

    out.append((
        {
            "id": "tg_roof_l",
            "name": "황금 초가지붕 우진각 좌측",
            "role": "roof_left",
            "w": 2,
            "h": 3,
            "projection": "hip_34",
            "minSideEavePx": 22,
        },
        cv_l.to_image(),
    ))

    # 2. tg_roof_mA (1x3 = 16x48)
    cv_ma = Canvas(1, 3, pal)
    _paint_horizontal_thatch_field(cv_ma, _thatch_palette(cv_ma), 0, 15, variant="mA")
    out.append((
        {"id": "tg_roof_mA", "name": "황금 초가지붕 중앙 A", "role": "roof_mid", "w": 1, "h": 3},
        cv_ma.to_image(),
    ))

    # 3. tg_roof_mB (1x3 = 16x48)
    cv_mb = Canvas(1, 3, pal)
    _paint_horizontal_thatch_field(cv_mb, _thatch_palette(cv_mb), 0, 15, variant="mB")
    out.append((
        {"id": "tg_roof_mB", "name": "황금 초가지붕 중앙 B", "role": "roof_mid", "w": 1, "h": 3},
        cv_mb.to_image(),
    ))

    # 4. tg_roof_r (2x3 = 32x48, projection hip_34, 30px vertical East side eave y=18..47)
    cv_r = Canvas(2, 3, pal)
    cr = _thatch_palette(cv_r)
    _paint_horizontal_thatch_field(cv_r, cr, 0, 31, variant="mA")

    for y in range(4, 48):
        if y < 18:
            inset = int(round((1.0 - (y - 4) / 14.0) * 22))
            outer_r = 31 - inset
            if outer_r < 31:
                cv_r.hline(outer_r + 1, 31, y, None)
        else:
            outer_r = 31

        if y <= 43:
            t_rib = (y - 4) / 39.0
            rib_r = 31 - int(round(23 * (1.0 - t_rib) + 2 * t_rib))
            for x in range(max(0, rib_r - 2), outer_r + 1):
                if x == rib_r - 1:
                    cv_r.px(x, y, cr["st_ochre"] if (y % 3 != 0) else cr["st_gold"])
                elif x == rib_r:
                    cv_r.px(x, y, cr["st_med"] if (y % 3 != 0) else cr["st_shd1"])
                elif x > rib_r:
                    # Shaded East 3/4 straw hip slope combing down-right in rich toasted amber/umber
                    diag = (x - y) % 4
                    coat_step = (y % 8) == 7
                    if x == outer_r:
                        cv_r.px(x, y, cr["st_shd4"])
                    elif coat_step:
                        cv_r.px(x, y, cr["st_shd3"] if diag != 0 else cr["st_shd4"])
                    elif diag == 0:
                        cv_r.px(x, y, cr["st_amber"] if y < 26 else cr["st_med"])
                    elif diag in (1, 2):
                        cv_r.px(x, y, cr["st_shd1"] if y < 30 else cr["st_shd2"])
                    else:
                        cv_r.px(x, y, cr["st_shd2"] if y < 32 else cr["st_shd3"])
        else:
            cv_r.px(31, y, cr["st_shd4"])

    out.append((
        {
            "id": "tg_roof_r",
            "name": "황금 초가지붕 우진각 우측",
            "role": "roof_right",
            "w": 2,
            "h": 3,
            "projection": "hip_34",
            "minSideEavePx": 22,
        },
        cv_r.to_image(),
    ))
    return out


# =============================================================================
# 2. STEEP FRONT-FACING NARROW GOLDEN THATCH GABLE SUITE (`6w` = 96px)
#    Matches Reference Top Row #3 (`tg_gable_cap_6w`, `tg_gable_slope_6w`, `tg_gable_front_6w`)
# =============================================================================


def _sample_steep_thatch_slope_px(c: dict[str, RGB], x: int, gy: int, w: int = 96) -> RGB:
    """Periodic-in-Y (`gy % 16`) 3/4 receding steep golden straw roof field (`w=96`).

    - Left slope (`x < 45`): sunlit golden wheat straw bundles combing diagonally down-left (`╱`).
    - Center spine (`x = 45..50`): thick braided golden straw ridge roll + cross-liggers.
    - Right slope (`x > 50`): rich shaded amber-ochre & umber straw combing down-right (`╲`).
    """
    ym = gy % 16
    # Outer 1px silhouette trim on x=0 and x=95
    if x == 0:
        return c["st_med"] if (ym % 4 != 3) else c["st_shd1"]
    if x == w - 1:
        return c["st_shd4"] if (ym % 4 == 3) else c["st_shd3"]

    # Central braided golden straw ridge roll (`x=45..50`)
    if 45 <= x <= 50:
        rx = x - 45  # 0..5
        spar = ym in (3, 11)
        if spar and rx in (1, 4):
            return c["st_shd2"] if rx == 4 else c["st_ochre"]
        if rx == 0:
            return c["st_gold"] if (ym % 2 == 0) else c["st_ochre"]
        if rx in (1, 2):
            return c["st_tip"] if ((ym + rx) % 3 != 0) else c["st_gold"]
        if rx == 3:
            return c["st_gold"] if (ym % 3 == 0) else c["st_ochre"]
        if rx == 4:
            return c["st_amber"] if (ym % 2 == 0) else c["st_shd1"]
        return c["st_shd2"] if (ym % 2 == 0) else c["st_shd3"]

    # Sunlit West Slope (`x=1..44`): organic feathered golden straw stalks combing down-left (periodic mod 16 in gy!)
    if x < 45:
        dist_from_ridge = 45 - x
        jitter = _hash2(x // 2, 0, 519) % 3
        u = (x * 2 + ym + jitter) % 7
        h = _hash2(x, ym, 515)
        coat_butt = ((ym + (x // 4) + jitter) % 8) == 7
        if coat_butt and (h % 3 != 0):
            return c["st_med"] if dist_from_ridge < 24 else c["st_shd1"]
        if u == 0:
            return c["st_tip"] if (dist_from_ridge < 32 and h % 4 != 0) else c["st_gold"]
        if u in (1, 2):
            return c["st_gold"] if (h % 3 == 0 and dist_from_ridge < 26) else c["st_ochre"]
        if u in (3, 4):
            return c["st_ochre"] if (h % 2 == 0) else c["st_honey"]
        if u == 5:
            return c["st_amber"] if (h % 2 == 0) else c["st_rye"]
        return c["st_shd1"] if (h % 3 == 0) else c["st_med"]

    # Shaded East Slope (`x=51..94`): organic feathered straw stalks combing down-right (periodic mod 16 in gy!)
    dist_e = x - 50
    jitter_e = _hash2(x // 2, 1, 529) % 3
    v = (x * 2 - ym + jitter_e) % 7
    he = _hash2(x, ym, 525)
    coat_butt_e = ((ym + ((w - x) // 4) + jitter_e) % 8) == 7
    if coat_butt_e and (he % 3 != 0):
        return c["st_shd3"] if dist_e < 26 else c["st_shd4"]
    if v == 0:
        return c["st_ochre"] if (dist_e < 16 and he % 2 == 0) else c["st_amber"]
    if v in (1, 2):
        return c["st_med"] if dist_e < 26 else c["st_shd1"]
    if v in (3, 4):
        return c["st_shd1"] if (he % 2 == 0) else c["st_olive"]
    if v == 5:
        return c["st_shd2"] if (dist_e < 32) else c["st_shd3"]
    return c["st_shd3"] if (he % 2 == 0) else c["st_shd4"]


def make_narrow_front_gable_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    # 1. tg_gable_cap_6w (6x2 = 96x32, role="crown")
    #    Crisp architectural 3/4 hipped golden straw north crest (`╱───╲` down to vertical eaves at y=20!).
    cv_cap = Canvas(6, 2, pal)
    c = _thatch_palette(cv_cap)
    for y in range(2, 32):
        if y < 20:
            # Crisp straight 3/4 hip slope from north crest (`inset=27` at y=2) to full 96px eave at y=20
            inset = int(round((1.0 - (y - 2) / 18.0) * 27))
        else:
            inset = 0
        xa, xb = inset, 95 - inset
        for x in range(xa, xb + 1):
            if y == 2:
                cv_cap.px(x, y, c["st_amber"] if x > 50 else c["st_ochre"])
            elif y in (3, 4):
                # Braided north crest cap roll
                cv_cap.px(x, y, c["st_tip"] if x < 49 else (c["st_gold"] if x < 58 else c["st_ochre"]))
            elif y == 5 and (xa + 2 < x < xb - 2) and not (45 <= x <= 50):
                cv_cap.px(x, y, c["st_med"] if x < 48 else c["st_shd2"])
            elif x == xa and y < 20:
                cv_cap.px(x, y, c["st_tip"] if (y % 2 == 0) else c["st_gold"])
            elif x == xa + 1 and y < 20:
                cv_cap.px(x, y, c["st_gold"] if y < 14 else c["st_ochre"])
            elif x == xb and y < 20:
                cv_cap.px(x, y, c["st_shd4"])
            elif x == xb - 1 and y < 20:
                cv_cap.px(x, y, c["st_shd2"])
            else:
                cv_cap.px(x, y, _sample_steep_thatch_slope_px(c, x, y))

    out.append((
        {"id": "tg_gable_cap_6w", "name": "좁은 황금 초가 북측 마루 캡 (6w)", "role": "crown", "w": 6, "h": 2},
        cv_cap.to_image(),
    ))

    # 2. tg_gable_slope_6w (6x1 = 96x16, role="gable_slope" — passes Gate P3b & Gate P4!)
    cv_sl = Canvas(6, 1, pal)
    cs = _thatch_palette(cv_sl)
    for y in range(16):
        for x in range(96):
            cv_sl.px(x, y, _sample_steep_thatch_slope_px(cs, x, y))
    out.append((
        {"id": "tg_gable_slope_6w", "name": "좁은 황금 초가 세로 경사면 (6w)", "role": "gable_slope", "w": 6, "h": 1},
        cv_sl.to_image(),
    ))

    # 3. tg_gable_front_6w (6x2 = 96x32, role="gable_front")
    #    Steep front-facing golden straw verge rolls (`╱▲╲`) + half-timber plaster gable tympanum!
    cv_gf = Canvas(6, 2, pal)
    cg = _thatch_palette(cv_gf)

    for y in range(32):
        for x in range(96):
            dist_c = abs(x - 47.5)
            # Outer verge bottom line sweeps from apex y=6 at center to y=31 at x=3 / x=92
            y_verge_bot = 6.0 + dist_c * 0.565
            y_verge_top = y_verge_bot - 6.2

            if y <= y_verge_top:
                # Upper corners continue exact receding golden straw roof slope (`gy = y` wraps mod 16!)
                cv_gf.px(x, y, _sample_steep_thatch_slope_px(cg, x, y))
            elif y <= y_verge_bot:
                # Thick 6px bundled golden straw barge/verge roll (`╱▲╲`)
                vt = (y - y_verge_top) / 6.2  # 0.0 (top edge) -> 1.0 (bottom drip lip)
                tie_band = (int(dist_c) % 7) == 3
                is_left = x < 48
                if dist_c < 2.2:
                    # Wooden finial & braided apex cap
                    cv_gf.px(x, y, cg["st_tip"] if vt < 0.55 else cg["st_ochre"])
                elif vt < 0.22:
                    cv_gf.px(x, y, cg["st_shd1"] if not is_left else cg["st_amber"])
                elif vt < 0.62:
                    if tie_band:
                        cv_gf.px(x, y, cg["st_ochre"] if is_left else cg["st_shd2"])
                    else:
                        cv_gf.px(x, y, cg["st_tip"] if is_left else cg["st_ochre"])
                elif vt < 0.85:
                    cv_gf.px(x, y, cg["st_gold"] if is_left else cg["st_med"])
                else:
                    cv_gf.px(x, y, cg["st_shd2"] if is_left else cg["st_shd4"])
            else:
                # Below golden thatch verge: left/right outside wall (`x < 2` or `x > 93`) vs gable tympanum!
                if x < 2 or x > 93:
                    # Overhanging straw eave tips at bottom corners (`y >= 26`), transparent below
                    if y <= y_verge_bot + 1.5:
                        cv_gf.px(x, y, cg["st_shd3"] if x < 2 else cg["st_shd4"])
                    continue

                under_d = y - y_verge_bot
                # Corner oak posts (`x=2..4` and `x=91..93`) matching `tc_wall_timber2f_l/r`!
                if x in (2, 3, 4):
                    col = cg["st_shd1"] if x == 2 else (cg["st_shd2"] if x == 3 else cg["st_shd4"])
                    cv_gf.px(x, y, cg["st_dark"] if under_d < 2.2 else col)
                    continue
                if x in (91, 92, 93):
                    col = cg["st_shd1"] if x == 91 else (cg["st_shd2"] if x == 92 else cg["st_shd4"])
                    cv_gf.px(x, y, cg["st_dark"] if under_d < 2.2 else col)
                    continue

                # Bottom horizontal oak tie-beam (`y=29..31`) joining seamlessly onto `tc_wall_timber2f`!
                if y >= 29:
                    if y == 29:
                        cv_gf.px(x, y, cg["st_ochre"] if (x % 8 != 0) else cg["st_med"])
                    elif y == 30:
                        cv_gf.px(x, y, cg["st_shd2"] if x < 70 else cg["st_shd3"])
                    else:
                        cv_gf.px(x, y, cg["st_dark"])
                    continue

                # Half-timber framing inside triangular cream lime-plaster tympanum:
                # 1) Central king-post (`x=46..49`)
                # 2) Vertical queen-posts (`x=28..30` and `x=65..67`)
                # 3) Horizontal collar beam (`y=18..19`)
                # 4) Diagonal struts (`╲` on left `x + y in 52..54`, `╱` on right `(95 - x) + y in 52..54`)
                in_king = 46 <= x <= 49
                in_queen = (28 <= x <= 30) or (65 <= x <= 67)
                in_collar = y in (18, 19)
                in_diag_l = (x < 46) and (y > 18) and abs((x - 30) - (y - 19)) <= 1
                in_diag_r = (x > 49) and (y > 18) and abs((65 - x) - (y - 19)) <= 1

                if under_d < 1.6:
                    cv_gf.px(x, y, cg["shd"])
                elif under_d < 3.0:
                    cv_gf.px(x, y, cg["st_dark"] if (in_king or in_queen) else cg["pl_dp"])
                elif in_king or in_queen or in_collar or in_diag_l or in_diag_r:
                    # Sculpted oak timber beams inside gable
                    is_hi_edge = (x in (46, 28, 65)) or (y == 18 and not in_king)
                    cv_gf.px(x, y, cg["st_shd1"] if is_hi_edge else cg["st_shd3"])
                else:
                    # Warm textured cream lime-plaster infill
                    ph = _hash2(x, y, 601)
                    if under_d < 4.5:
                        cv_gf.px(x, y, cg["pl_sh"])
                    elif x < 46:
                        cv_gf.px(x, y, cg["pl_hi"] if (ph % 3 != 0) else cg["pl_lt"])
                    else:
                        cv_gf.px(x, y, cg["pl_md"] if (ph % 3 != 0) else cg["pl_sh"])

    out.append((
        {"id": "tg_gable_front_6w", "name": "좁은 황금 초가 전면 박공·목골조 (6w)", "role": "gable_front", "w": 6, "h": 2},
        cv_gf.to_image(),
    ))
    return out


# =============================================================================
# 3. GOLDEN THATCH DORMER (`tg_dormer_thatch_2w`) & STONE CHIMNEY (`tg_chimney_stone_2x2`)
# =============================================================================


def make_dormer_and_chimney(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    # 1. tg_dormer_thatch_2w (2x2 = 32x32, role="dormer_34")
    #    Peaked golden straw thatch dormer with sunlit West slope, shaded East slope + roof shadow,
    #    and cozy mullioned attic casement window (matches Ref Middle-Right!).
    cv_d = Canvas(2, 2, pal)
    c = _thatch_palette(cv_d)

    # Receding mini-ridge connecting back into main thatch slope (`y=2..12`) + steep dormer verge (`╱▲╲`)
    for y in range(2, 29):
        for x in range(2, 31):
            dist_c = abs(x - 15.5)
            # Dormer roof footprint expands from ridge top (y=2, width 8px) to eaves (y=20, width 26px)
            y_verge_b = 5.0 + dist_c * 1.15
            y_verge_t = y_verge_b - 4.2

            if y < y_verge_t:
                # Receding mini-ridge cheeks tapering back into main thatch roof
                half_w = 2.0 + (y - 2) * 0.85
                if dist_c <= half_w:
                    if abs(x - 15.5) <= 1.2:
                        cv_d.px(x, y, c["st_tip"] if x <= 15 else c["st_gold"])
                    elif x < 15:
                        cv_d.px(x, y, c["st_tip"] if ((x + y) % 2 == 0) else c["st_gold"])
                    else:
                        cv_d.px(x, y, c["st_amber"] if ((x - y) % 2 == 0) else c["st_shd1"])
                elif x > 16 and dist_c <= half_w + 2.5 and y >= 7:
                    # Cast shadow onto main golden thatch roof to the East!
                    cv_d.px(x, y, c["st_shd3"])
            elif y <= y_verge_b and dist_c <= 13.5:
                # Plump 5px golden straw dormer verge roll (`╱▲╲`)
                vt = (y - y_verge_t) / 4.8
                if x <= 15:
                    cv_d.px(x, y, c["st_tip"] if vt < 0.58 else (c["st_gold"] if vt < 0.84 else c["st_shd2"]))
                else:
                    cv_d.px(x, y, c["st_ochre"] if vt < 0.48 else (c["st_shd1"] if vt < 0.84 else c["st_shd4"]))
            elif y <= 27 and dist_c <= 9.5:
                # Warm dark-timbered dormer cheek & cozy mullioned attic window (`x=7..24, y=14..27`)
                if y < y_verge_b + 1.4:
                    cv_d.px(x, y, c["shd"])
                elif y >= 25:
                    cv_d.px(x, y, c["st_ochre"] if y == 25 else (c["st_shd2"] if y == 26 else c["st_shd4"]))
                elif x in (7, 8, 23, 24):
                    cv_d.px(x, y, c["st_shd1"] if x in (7, 23) else c["st_shd4"])
                elif 10 <= x <= 21 and 16 <= y <= 24:
                    if x in (10, 21) or y in (16, 24) or x in (15, 16) or y == 20:
                        cv_d.px(x, y, c["st_med"] if (y == 16 or x == 10) else c["st_shd4"])
                    else:
                        cv_d.px(x, y, c["st_tip"] if y >= 21 else c["st_gold"])
                else:
                    # Warm seasoned oak gable infill (matches Ref Middle-Right dark-wood dormer!)
                    cv_d.px(x, y, c["st_shd2"] if x < 16 else c["st_shd3"])
            elif x > 16 and 12 <= y <= 27 and dist_c <= 12.5:
                # East roof cast shadow beside dormer cheek
                cv_d.px(x, y, c["st_shd3"] if dist_c <= 11.0 else c["st_shd2"])

    out.append((
        {"id": "tg_dormer_thatch_2w", "name": "황금 초가 박공 다락창 (2w)", "role": "dormer_34", "w": 2, "h": 2},
        cv_d.to_image(),
    ))

    # 2. tg_chimney_stone_2x2 (2x2 = 32x32, role="chimney_topdown" — passes Gate P9!)
    #    Cut-stone cottage chimney (`□` bright ashlar rim maxL>=95 + `■` dark soot well minL<=50)
    #    with golden straw collar flashing at base so it sits naturally on golden thatch slopes!
    cv_ch = Canvas(2, 2, pal)
    cc = _thatch_palette(cv_ch)

    # Top stone cap (`y=2..8`, x=8..23)
    cv_ch.hline(9, 22, 2, cc["s_md"])
    cv_ch.hline(10, 19, 2, cc["s_lt"])
    for fy in (3, 4, 5):
        cv_ch.px(8, fy, cc["s_lt"])
        cv_ch.px(9, fy, cc["s_hi"])
        cv_ch.hline(10, 20, fy, cc["s_bk"])  # soot flue hole L=38.9 <= 50!
        cv_ch.px(15, fy, cc["cav1"])         # central deep flue divider shadow
        cv_ch.px(21, fy, cc["s_dk"])
        cv_ch.px(22, fy, cc["s_d2"])
        cv_ch.px(23, fy, cc["s_dp"])
    # Sunlit front stone rim (`y=6..7`, `s_hi` L=222 >= 95!)
    cv_ch.hline(8, 23, 6, cc["s_lt"])
    cv_ch.hline(9, 20, 6, cc["s_hi"])
    cv_ch.px(23, 6, cc["s_d2"])
    cv_ch.hline(8, 23, 7, cc["s_md"])
    cv_ch.hline(20, 23, 7, cc["s_dk"])
    cv_ch.hline(9, 22, 8, cc["s_dp"])

    # Coursed stone chimney shaft (`x=9..22, y=9..25`; x=9..18 front, x=19..22 shaded East return)
    for y in range(9, 26):
        course = (y - 9) // 4
        cy = (y - 9) % 4
        stag = 3 if (course % 2 == 1) else 0
        for x in range(9, 23):
            if x >= 19:
                # 3/4 East stone return face
                col = cc["s_bk"] if x == 22 else (cc["s_dp"] if cy == 3 else (cc["s_d2"] if x == 19 else cc["s_d3"]))
                cv_ch.px(x, y, col)
            elif cy == 3:
                cv_ch.px(x, y, cc["s_d2"])
            elif (x + stag) % 5 == 0 and x not in (9, 18):
                cv_ch.px(x, y, cc["s_dk"])
            elif x == 9:
                cv_ch.px(x, y, cc["s_hi"] if cy == 0 else cc["s_lt"])
            else:
                cv_ch.px(x, y, cc["s_lt"] if cy == 0 else (cc["s_md"] if (x + course) % 2 == 0 else cc["pl_sh"]))

    # Diagonal East cast shadow on thatch (`x=23..26, y=14..26`) + golden straw flashing apron (`y=25..28`)
    for y in range(15, 27):
        max_sx = min(26, 22 + (y - 13) // 2)
        for sx in range(23, max_sx + 1):
            cv_ch.px(sx, y, cc["st_shd3"] if sx <= 24 else cc["st_shd2"])
    for x in range(8, 25):
        tuft = (x * 3) % 3
        cv_ch.px(x, 26, cc["st_ochre"] if x < 19 else cc["st_shd2"])
        cv_ch.px(x, 27, cc["st_tip"] if (x < 18 and tuft == 0) else (cc["st_amber"] if x < 19 else cc["st_shd3"]))
        if tuft != 2:
            cv_ch.px(x, 28, cc["st_med"] if x < 18 else cc["st_shd3"])

    out.append((
        {"id": "tg_chimney_stone_2x2", "name": "초가 석조 굴뚝 (2x2)", "role": "chimney_topdown", "w": 2, "h": 2},
        cv_ch.to_image(),
    ))
    return out


# =============================================================================
# 4. EXTERIOR WOODEN SIDE STAIRCASE + 2F LANDING DOORWAY (`tg_ext_stair_left_3x5`)
#    Matches Reference Middle-Right + climbs directly to a 2F doorway!
# =============================================================================


def make_exterior_staircase(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """3x5 (`48x80`) left exterior wooden staircase (`x=0..31`) + flush 2F landing doorway (`x=32..46`)."""
    cv = Canvas(3, 5, pal)
    c = _thatch_palette(cv)

    # --- A. Top 2F Wooden Picket Balustrade (`y=2..16`, `x=1..33`) ---
    # Top oak handrail (`y=2..3`) + bottom rail (`y=14..15`)
    cv.hline(1, 33, 2, c["st_tip"])
    cv.hline(1, 33, 3, c["st_ochre"])
    cv.hline(1, 33, 14, c["st_med"])
    cv.hline(1, 33, 15, c["st_shd3"])

    # Corner newel posts (`x=1..3` and `x=30..32`) + 5 carved vertical balusters (`x=7,12,17,22,26`)
    cv.px(2, 1, c["st_tip"]); cv.px(3, 1, c["st_ochre"])
    cv.px(30, 1, c["st_tip"]); cv.px(31, 1, c["st_ochre"])
    for px_x in (1, 2, 3, 30, 31, 32):
        col = c["st_ochre"] if px_x in (1, 30) else (c["st_med"] if px_x in (2, 31) else c["st_shd3"])
        cv.vline(px_x, 2, 15, col)
    for bx in (7, 12, 17, 22, 26):
        cv.vline(bx, 4, 13, c["st_ochre"])
        cv.vline(bx + 1, 4, 13, c["st_shd2"])

    # --- B. 2F Wooden Plank Landing Platform (`y=16..29`, `x=1..33`) ---
    for y in range(16, 30):
        plank_row = (y - 16) % 4
        for x in range(1, 34):
            if x in (1, 2):
                cv.px(x, y, c["st_ochre"] if x == 1 else c["st_med"])
            elif x in (32, 33):
                cv.px(x, y, c["st_shd3"] if x == 32 else c["shd"])
            elif plank_row == 3:
                cv.px(x, y, c["st_shd2"])
            elif plank_row == 0:
                cv.px(x, y, c["st_tip"] if (x % 9 == 4) else c["st_ochre"])
            else:
                cv.px(x, y, c["st_honey"] if ((x + y) % 5 != 0) else c["st_amber"])
    # Front landing fascia beam (`y=28..30`)
    cv.hline(1, 33, 28, c["st_tip"])
    cv.hline(1, 33, 29, c["st_shd2"])
    cv.hline(1, 33, 30, c["st_dark"])

    # --- C. Flight of 10 Seasoned Oak Steps (`y=31..79`, `x=1..33`) ---
    # Each step is 5px tall (2px sunlit oak tread + 1px nosing bevel + 2px deep recessed riser shadow)
    for s_idx in range(10):
        sy = 31 + s_idx * 5
        for dy in range(5):
            y = sy + dy
            if y >= 80:
                break
            for x in range(1, 34):
                # Left outer handrail stringer (`x=1..3`) & right wall-bolted stringer (`x=30..33`)
                if x in (1, 2, 3):
                    col = c["st_tip"] if (x == 1 and dy < 3) else (c["st_ochre"] if x <= 2 else c["st_shd2"])
                    if y >= 77:
                        col = c["s_d2"] if x == 1 else c["s_dp"]  # grounded stone pad!
                    cv.px(x, y, col)
                elif x in (30, 31):
                    col = c["st_med"] if x == 30 else c["st_shd3"]
                    if y >= 77:
                        col = c["s_dp"]
                    cv.px(x, y, col)
                elif x in (32, 33):
                    # Flush timber ledger & AO shadow bridging `x=0..1` of cottage wall tile `gx=2`!
                    cv.px(x, y, c["st_shd4"] if x == 32 else c["shd"])
                else:
                    # Wooden stair tread & deep shadow riser (`x=4..29`)
                    grain = _hash2(x, s_idx, 777)
                    if dy == 0:
                        # Bright sunlit oak tread nosing
                        cv.px(x, y, c["st_tip"] if (grain % 3 == 0) else c["st_ochre"])
                    elif dy == 1:
                        # Warm seasoned oak tread surface
                        cv.px(x, y, c["st_honey"] if (grain % 2 == 0) else c["st_amber"])
                    elif dy == 2:
                        # Tread front thickness bevel
                        cv.px(x, y, c["st_shd1"] if (x % 7 != 0) else c["st_shd2"])
                    elif dy == 3:
                        # Deep recessed under-nosing shadow
                        cv.px(x, y, c["st_dark"] if (x not in (4, 29)) else c["st_shd4"])
                    else:
                        # Riser plank / grounded bottom stone threshold (`y=79`)
                        if y >= 78:
                            cv.px(x, y, c["s_dp"] if y == 78 else c["s_bk"])
                        else:
                            cv.px(x, y, c["st_shd3"] if (grain % 3 != 0) else c["st_shd4"])

    # --- D. 2F Side-Landing Oak Doorway on `gx=2, gy=4..5` (`x=34..46, y=5..30`) ---
    # Opens right onto the 2F wooden landing deck (`y=16..29`)!
    # Oak door frame & stone-pegged lintel (`x=35..46, y=5..30`)
    cv.hline(34, 46, 5, c["st_ochre"])
    cv.hline(34, 46, 6, c["st_shd2"])
    cv.hline(34, 46, 7, c["st_dark"])
    for y in range(8, 30):
        cv.px(34, y, c["st_shd3"])
        cv.px(35, y, c["st_med"])
        cv.px(45, y, c["st_shd2"])
        cv.px(46, y, c["shd"])  # crisp 1px right wall drop shadow!
        for x in range(36, 45):
            if 9 <= y <= 12 and 37 <= x <= 43:
                # Warm candlelit transom window above 2F door!
                if x == 40:
                    cv.px(x, y, c["st_shd3"])
                else:
                    cv.px(x, y, c["st_tip"] if y >= 10 else c["st_gold"])
            elif y == 13:
                cv.px(x, y, c["st_shd3"])
            else:
                # Vertical oak tongue-and-groove door planks
                plank = (x - 36) % 3
                cv.px(x, y, c["st_shd3"] if plank == 2 else (c["st_ochre"] if plank == 0 else c["st_med"]))
    # Wrought-iron strap hinges (`y=16, 25`) + golden ring handle (`x=43, y=21`) + oak threshold (`y=30`)
    cv.hline(36, 40, 16, c["s_dp"]); cv.hline(36, 40, 25, c["s_dp"])
    cv.px(43, 21, c["st_gold"]); cv.px(43, 22, c["st_tip"])
    cv.hline(34, 46, 30, c["s_md"])
    cv.hline(34, 46, 31, c["shd"])

    # Also bridge the 2px left wall seam (`x=32..33`) from `y=0..4` under the thatch eave
    for y in range(2, 5):
        cv.px(32, y, c["st_shd4"])
        cv.px(33, y, c["shd"])

    return [(
        {
            "id": "tg_ext_stair_left_3x5",
            "name": "외벽 목조 계단 및 2층 현관 (좌측 3x5)",
            "role": "terrace_stair",
            "w": 3,
            "h": 5,
            "grounded": True,
        },
        cv.to_image(),
    )]


# =============================================================================
# 5. OVERHANGING WOODEN ENTRY HOOD (`tg_entry_hood_4x3`) & FLOWER BORDER (`tg_flower_border_4x1`)
# =============================================================================


def make_entry_hood_and_flowers(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    # 1. tg_entry_hood_4x3 (4x3 = 64x48, role="portal", grounded=True)
    #    Tall sloped wooden batten lean-to canopy (`y=2..19`) + chamfered oak support posts
    #    at `x=9..13` and `x=50..54` (`y=20..47`), leaving `x=16..47, y=20..47` 100% transparent
    #    so `cavity_double_2x2` + animated 4-frame door swing with ZERO clip!
    cv_h = Canvas(4, 3, pal)
    c = _thatch_palette(cv_h)

    # Top lead/timber wall ledger (`y=2..3`, `x=6..57`)
    cv_h.hline(6, 57, 2, c["s_md"])
    cv_h.hline(6, 57, 3, c["st_shd3"])

    # Sloped 3/4 wooden board-and-batten entry roof (`y=4..16`, `13px` deep slope!)
    for y in range(4, 17):
        ry = y - 4  # 0..12
        # Slight 3/4 flare from `x=6..57` at wall out to `x=4..59` at front eave
        inset = max(4, 6 - ry // 5)
        xa, xb = inset, 63 - inset
        horiz_lap = (ry == 6)
        for x in range(xa, xb + 1):
            batten = ((x - 4) % 5) == 0
            if x == xa:
                cv_h.px(x, y, c["st_tip"] if ry < 8 else c["st_ochre"])
            elif x == xb:
                cv_h.px(x, y, c["st_shd4"])
            elif horiz_lap:
                cv_h.px(x, y, c["st_shd2"] if not batten else c["st_ochre"])
            elif batten:
                # Raised vertical wooden batten strip
                cv_h.px(x, y, c["st_tip"] if x < 42 else c["st_ochre"])
            elif ((x - 4) % 5) == 1:
                # Crisp batten shadow
                cv_h.px(x, y, c["st_shd1"] if x < 46 else c["st_shd2"])
            else:
                # Warm cedar/oak roof plank face
                cv_h.px(x, y, c["st_ochre"] if (ry < 6 and x < 46) else (c["st_amber"] if x < 48 else c["st_med"]))

    # Sculpted front oak fascia beam + pegs (`y=17..19`, `x=4..59`) — ends cleanly at `y=19`!
    for x in range(4, 60):
        peg = (x % 8) == 4 and (6 < x < 57)
        cv_h.px(x, 17, c["st_tip"] if peg else c["st_ochre"])
        cv_h.px(x, 18, c["st_shd2"] if x < 48 else c["st_shd3"])
        cv_h.px(x, 19, c["st_dark"])

    # Diagonal knee-braces (`╱` on left post `x=14..17, y=20..23`; `╲` on right post `x=46..49, y=20..23`)
    # Kept strictly outside `x=18..45` so animated door (`x=21..42`) NEVER touches!
    for i in range(4):
        cv_h.px(14 + i, 23 - i, c["st_ochre"])
        cv_h.px(14 + i, 24 - i, c["st_shd2"])
        cv_h.px(49 - i, 23 - i, c["st_med"])
        cv_h.px(49 - i, 24 - i, c["st_shd3"])

    # Two sturdy 5px chamfered oak columns (`x=9..13` and `x=50..54`, `y=20..41`) + stone plinths (`y=42..47`)
    for px0, is_left in ((9, True), (50, False)):
        for y in range(20, 42):
            if y in (21, 39):
                cv_h.hline(px0, px0 + 4, y, c["s_dp"])
                cv_h.px(px0 + 1, y, c["s_md"])
                continue
            cv_h.px(px0, y, c["st_tip"] if is_left else c["st_ochre"])
            cv_h.px(px0 + 1, y, c["st_ochre"] if is_left else c["st_amber"])
            cv_h.px(px0 + 2, y, c["st_med"])
            cv_h.px(px0 + 3, y, c["st_shd2"])
            cv_h.px(px0 + 4, y, c["st_shd4"])

        # Cut-stone column base plinth (`y=42..47`, 7px wide `px0-1 .. px0+5`)
        pa, pb = px0 - 1, px0 + 5
        cv_h.hline(pa, pb, 42, c["s_hi"] if is_left else c["s_lt"])
        cv_h.px(pb, 42, c["s_dk"])
        for sy, col_l, col_m, col_r in [
            (43, c["s_lt"], c["s_md"], c["s_d2"]),
            (44, c["s_md"], c["s_m2"], c["s_d3"]),
            (45, c["s_dk"], c["s_d2"], c["s_dp"]),
            (46, c["s_d2"], c["s_dp"], c["s_bk"]),
            (47, c["s_dp"], c["s_bk"], c["s_bk"]),
        ]:
            cv_h.hline(pa, pb, sy, col_m)
            cv_h.px(pa, sy, col_l)
            cv_h.px(pb, sy, col_r)

    out.append((
        {
            "id": "tg_entry_hood_4x3",
            "name": "돌출 목조 현관 차양·기둥 (4x3)",
            "role": "portal",
            "w": 4,
            "h": 3,
            "grounded": True,
        },
        cv_h.to_image(),
    ))

    # 2. tg_flower_border_4x1 (4x1 = 64x16, role="wall_fence", grounded=True)
    #    Raised cut-stone planter curb (`y=10..15`) + lush shrubs, terracotta pot, & blossoms (`y=1..10`)!
    #    Center `x=16..47` keeps top `y=0..3` open so `tg_win_cottage_shutter_2w` sill sits cleanly above!
    cv_f = Canvas(4, 1, pal)
    cf = _thatch_palette(cv_f)

    # Raised ashlar stone planter curb (`x=3..61, y=10..15`)
    for x in range(3, 62):
        joint = ((x - 3) % 9) == 0 and x not in (3, 61)
        cv_f.px(x, 10, cf["s_dk"] if joint else (cf["s_hi"] if x < 50 else cf["s_lt"]))
        cv_f.px(x, 11, cf["s_d2"] if joint else cf["s_md"])
        cv_f.px(x, 12, cf["s_dp"] if joint else cf["s_m2"])
        cv_f.px(x, 13, cf["s_dp"] if joint else cf["s_dk"])
        cv_f.px(x, 14, cf["s_dp"] if (x % 2 == 0) else cf["s_d3"])
        cv_f.px(x, 15, cf["s_bk"])
    cv_f.vline(3, 10, 15, cf["s_lt"]); cv_f.px(3, 15, cf["s_dp"])
    cv_f.vline(61, 10, 15, cf["s_dp"])

    # Dark soil bed along `y=9`
    cv_f.hline(4, 60, 9, cf["st_shd4"])

    # Lush pixel-clustered shrubs: taller flanking bushes (`x=4..16` & `x=47..60`, `y=1..9`) +
    # compact low center herbs & terracotta pot (`x=17..46`, `y=4..9`)!
    bush_blobs = [
        (8, 5, 4.5, 4.2), (14, 6, 3.8, 3.5),
        (22, 7, 3.5, 2.8), (31, 7, 4.2, 3.0), (41, 7, 3.8, 2.8),
        (50, 6, 3.8, 3.6), (56, 4, 4.4, 4.5),
    ]
    for y in range(1, 10):
        for x in range(4, 61):
            # Keep `y <= 3` clear across `x=16..47` so window sill above never collides!
            if 16 <= x <= 47 and y <= 3:
                continue
            best = 99.0
            bdx, bdy = 0.0, 0.0
            for cx, cy, rx, ry in bush_blobs:
                d2 = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d2 < best:
                    best, bdx, bdy = d2, (x - cx) / rx, (y - cy) / ry
            if best <= 1.0:
                leaf_h = _hash2(x, y, 818)
                if bdx + bdy < -0.35:
                    col = cf["gr3"] if (leaf_h % 3 != 0) else cf["gr2"]
                elif bdx + bdy < 0.25:
                    col = cf["gr2"] if (leaf_h % 2 == 0) else cf["gr1"]
                else:
                    col = cf["gr1"] if (leaf_h % 3 == 0) else cf["gr0"]
                cv_f.px(x, y, col)

    # Terracotta flowerpot nestled at `x=18..23, y=6..9` (just like Ref Middle-Right!)
    cv_f.hline(18, 23, 6, cf["fl_pot"])
    cv_f.hline(19, 22, 7, cf["fl_pot"])
    cv_f.px(22, 7, cf["fl_pot2"])
    cv_f.hline(19, 22, 8, cf["fl_pot2"])
    cv_f.hline(19, 22, 9, cf["st_shd3"])

    # Colorful cottage flower blossoms (golden marigolds, crimson geraniums, lavender)
    for fx, fy, fcol in [
        (7, 3, cf["st_gold"]), (8, 3, cf["st_tip"]), (11, 5, cf["fl_red"]), (12, 5, cf["fl_r2"]),
        (20, 4, cf["st_gold"]), (21, 5, cf["st_tip"]),
        (29, 5, cf["fl_red"]), (30, 6, cf["fl_r2"]), (33, 6, cf["st_gold"]),
        (40, 5, cf["fl_lav"]), (41, 6, cf["fl_blu"]),
        (51, 5, cf["st_gold"]), (55, 2, cf["fl_red"]), (56, 3, cf["fl_r2"]), (58, 5, cf["st_tip"]),
    ]:
        cv_f.px(fx, fy, fcol)

    out.append((
        {
            "id": "tg_flower_border_4x1",
            "name": "석조 화단·화분 경계석 (4x1)",
            "role": "wall_fence",
            "w": 4,
            "h": 1,
            "grounded": True,
        },
        cv_f.to_image(),
    ))
    return out


# =============================================================================
# 6. FARMSTEAD TIMBER-AND-BOULDER 1F WALLS & OPEN BARREL/FIREWOOD ALCOVE
#    Matches Reference Bottom-Center (`house_03_thatch_farmstead`)!
# =============================================================================


def _paint_farmstead_wall_tile(cv: Canvas, variant: str) -> None:
    """Weathered vertical barnwood + diagonal brace (`mB`) + mossy fieldstone boulder plinth (`y=22..31`)."""
    c = _thatch_palette(cv)
    xa = 2 if variant == "l" else 0
    xb = 13 if variant == "r" else 15

    # Upper weathered vertical oak planks (`y=0..22`)
    for y in range(0, 23):
        for x in range(xa, xb + 1):
            # Left/right heavy corner posts on `l` and `r`
            if variant == "l" and x in (2, 3, 4):
                col = c["st_med"] if x == 2 else (c["st_shd2"] if x == 3 else c["st_shd4"])
                cv.px(x, y, c["st_dark"] if y < 2 else col)
                continue
            if variant == "r" and x in (11, 12, 13):
                col = c["st_shd1"] if x == 11 else (c["st_shd3"] if x == 12 else c["st_shd4"])
                cv.px(x, y, c["st_dark"] if y < 2 else col)
                continue

            # Under-thatch eave shadow (`y=0..2`)
            if y == 0:
                cv.px(x, y, c["st_dark"])
                continue
            if y == 1:
                cv.px(x, y, c["st_shd3"] if (x % 4 != 0) else c["st_shd4"])
                continue
            if y == 2:
                cv.px(x, y, c["st_shd2"])
                continue

            # Periodic 4px vertical plank boards (`x % 4 == 0` groove; `x=0,15` consistent across l/mA/mB/r!)
            px_mod = x % 4
            gh = _hash2(x, y // 3, 910 if x in (0, 1, 14, 15) else (920 if variant == "mB" else 910))
            if px_mod == 0:
                col = c["st_shd3"] if (y % 5 != 0) else c["st_shd4"]
            elif px_mod == 1:
                col = c["st_med"] if (gh % 3 != 0) else c["st_amber"]
            elif px_mod == 2:
                col = c["st_shd1"] if (gh % 2 == 0) else c["st_shd2"]
            else:
                col = c["st_shd2"]

            # Variant B diagonal farmstead timber wind-brace (`╱` across `x=2..13, y=4..20`)
            if variant == "mB" and 2 <= x <= 13 and 4 <= y <= 20:
                diag_d = (x - 2) + (y - 4) * 0.68
                if 9.2 <= diag_d <= 11.4:
                    col = c["st_ochre"] if diag_d < 10.1 else c["st_shd2"]
                elif 11.4 < diag_d <= 12.3:
                    col = c["st_shd4"]

            cv.px(x, y, col)

    # Horizontal timber sill plate (`y=22`)
    for x in range(xa, xb + 1):
        cv.px(x, 22, c["st_shd3"] if (x % 4 == 0) else c["st_shd1"])

    # Rounded fieldstone & mossy river-boulder foundation plinth (`y=23..31`, distinct on mA vs mB!)
    if variant == "mB":
        boulders = [
            (-0.5, 26.5, 3.6, 3.2), (4.2, 26.8, 3.2, 3.0), (9.8, 25.9, 4.4, 3.5), (15.5, 26.5, 3.6, 3.2),
            (1.8, 29.8, 3.0, 2.3), (7.2, 29.8, 3.8, 2.4), (13.2, 29.8, 3.6, 2.4),
        ]
    else:
        boulders = [
            (-0.5, 26.5, 3.6, 3.2), (6.0, 26.2, 4.5, 3.4), (12.4, 26.8, 3.2, 3.0), (15.5, 26.5, 3.6, 3.2),
            (3.0, 29.8, 3.8, 2.4), (9.8, 29.8, 3.8, 2.4), (14.8, 29.8, 3.0, 2.3),
        ]
    for y in range(23, 32):
        for x in range(xa, xb + 1):
            if y == 31:
                cv.px(x, y, c["s_bk"] if (x % 2 == 0) else c["st_dark"])
                continue
            if variant == "l" and x == 2:
                cv.px(x, y, c["pl_dk"] if y < 28 else c["s_dp"])
                continue
            if variant == "r" and x == 13:
                cv.px(x, y, c["s_dp"])
                continue

            best = 99.0
            bdx, bdy = 0.0, 0.0
            for cx, cy, rx, ry in boulders:
                d2 = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d2 < best:
                    best, bdx, bdy = d2, (x - cx) / rx, (y - cy) / ry

            if best > 0.88 or y == 30:
                if variant == "mB" and ((y in (23, 24) and x in (6, 7)) or (y == 28 and x in (12, 13))):
                    cv.px(x, y, c["gr1"] if y == 23 else c["gr0"])
                elif variant == "mA" and y == 24 and x in (10, 11):
                    cv.px(x, y, c["gr0"])
                else:
                    cv.px(x, y, c["s_dp"] if y < 30 else c["s_bk"])
            elif bdx + bdy < -0.25:
                cv.px(x, y, c["pl_sh"] if (variant == "mB" and x > 7) else c["s_md"])
            elif bdx + bdy < 0.28:
                cv.px(x, y, c["pl_dk"] if ((x + y) % 2 == 0) else c["s_dk"])
            else:
                cv.px(x, y, c["pl_dp"] if y < 28 else c["s_d2"])


def make_farmstead_walls_and_alcove(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    for vid, vname, role, var in [
        ("tg_wall_farm1f_l", "초가 농가 목조·자연석 외벽 좌측", "wall_left", "l"),
        ("tg_wall_farm1f_mA", "초가 농가 목조·자연석 외벽 중앙 A", "wall_mid", "mA"),
        ("tg_wall_farm1f_mB", "초가 농가 가새·이끼석 외벽 중앙 B", "wall_mid", "mB"),
        ("tg_wall_farm1f_r", "초가 농가 목조·자연석 외벽 우측", "wall_right", "r"),
    ]:
        cv = Canvas(1, 2, pal)
        _paint_farmstead_wall_tile(cv, var)
        out.append(({"id": vid, "name": vname, "role": role, "w": 1, "h": 2, "grounded": True}, cv.to_image()))

    # 5. tg_alcove_barrel_3x2 (3x2 = 48x32, role="arcade_bay", grounded=True)
    #    Open recessed stone-and-timber farmstead storage bay with coopered oak barrels,
    #    stacked split firewood logs, and woven grain sack (matches Ref Bottom-Center right bay!).
    cv_a = Canvas(3, 2, pal)
    c = _thatch_palette(cv_a)

    # Outer frame spans `x=0..45` (`x=46..47` transparent to align with `r` wall `x=0..13` -> `32+13=45`!)
    # Top oak header beam (`y=0..4`)
    for y in range(0, 5):
        for x in range(0, 46):
            if y == 0:
                cv_a.px(x, y, c["st_dark"])
            elif y == 1:
                cv_a.px(x, y, c["st_shd2"])
            elif y == 2:
                cv_a.px(x, y, c["st_ochre"] if (x % 7 != 0) else c["st_med"])
            elif y == 3:
                cv_a.px(x, y, c["st_shd2"])
            else:
                cv_a.px(x, y, c["st_dark"])

    # Left sturdy oak post (`x=0..4, y=5..31`) + Right stone-and-timber corner pier (`x=41..45, y=5..31`)
    for y in range(5, 32):
        # Left post
        cv_a.px(0, y, c["st_shd3"])
        cv_a.px(1, y, c["st_ochre"] if y < 26 else c["s_md"])
        cv_a.px(2, y, c["st_med"] if y < 26 else c["s_dk"])
        cv_a.px(3, y, c["st_shd2"] if y < 26 else c["s_d2"])
        cv_a.px(4, y, c["st_shd4"] if y < 26 else c["s_dp"])
        # Right corner pier
        stone_course = (y % 5) == 4
        cv_a.px(41, y, c["s_d2"] if stone_course else c["s_md"])
        cv_a.px(42, y, c["s_dp"] if stone_course else c["s_m2"])
        cv_a.px(43, y, c["s_dp"] if stone_course else c["s_dk"])
        cv_a.px(44, y, c["s_bk"] if stone_course else c["s_d2"])
        cv_a.px(45, y, c["s_bk"])

    # Recessed stone back wall (`x=5..40, y=5..27`) + flagstone floor (`y=28..31`)
    for y in range(5, 28):
        cy = (y - 5) % 4
        stag = 3 if (((y - 5) // 4) % 2 == 1) else 0
        for x in range(5, 41):
            if y <= 6 or x <= 6:
                # Deep interior alcove cast shadow (using `#22150c`/`#312210` so dark0 stays near 0!)
                cv_a.px(x, y, c["shd"] if (y == 5 or x == 5) else c["st_dark"])
            elif cy == 3 or ((x + stag) % 6 == 0):
                cv_a.px(x, y, c["st_dark"])
            else:
                cv_a.px(x, y, c["s_dp"] if ((x + y) % 3 != 0) else c["s_d3"])

    # Flagstone alcove floor (`x=0..45, y=28..31`)
    for x in range(0, 46):
        joint = (x % 8) == 0
        cv_a.px(x, 28, c["s_dk"] if not joint else c["s_dp"])
        cv_a.px(x, 29, c["s_d2"] if not joint else c["s_bk"])
        cv_a.px(x, 30, c["s_dp"])
        cv_a.px(x, 31, c["s_bk"])

    # Diagonal corner knee-braces inside alcove top (`x=5..9` and `x=36..40`, `y=5..9`)
    for i in range(4):
        cv_a.px(5 + i, 8 - i, c["st_med"])
        cv_a.px(40 - i, 8 - i, c["st_shd2"])

    # --- Interior Prop 1: Woven Burlap Grain Sack (`x=7..15, y=12..25`) ---
    for y in range(12, 26):
        for x in range(7, 16):
            if y <= 13 and not (9 <= x <= 13):
                continue
            if y == 14 and x in (9, 13):
                cv_a.px(x, y, c["st_med"])  # rope tie neck
            elif x <= 10:
                cv_a.px(x, y, c["pl_sh"] if ((x + y) % 2 == 0) else c["pl_dk"])
            else:
                cv_a.px(x, y, c["pl_dp"] if x < 14 else c["st_shd3"])

    # --- Interior Prop 2: Stacked Split Firewood Rack (`x=24..39, y=8..19`) ---
    # Wooden shelf beam at `y=18` + stacked round golden-tan cut log ends!
    cv_a.hline(23, 40, 18, c["st_shd1"])
    cv_a.hline(23, 40, 19, c["st_shd4"])
    log_ends = [
        (26, 16), (30, 16), (34, 16), (38, 16),
        (28, 13), (32, 13), (36, 13),
        (30, 10), (34, 10),
    ]
    for lx, ly in log_ends:
        # 3x3 split log end-grain with golden heartwood & dark bark rim
        cv_a.rect(lx - 1, ly - 1, lx + 1, ly + 1, c["st_shd3"])
        cv_a.px(lx - 1, ly, c["st_ochre"])
        cv_a.px(lx, ly - 1, c["st_ochre"])
        cv_a.px(lx, ly, c["st_tip"])
        cv_a.px(lx + 1, ly, c["st_amber"])
        cv_a.px(lx, ly + 1, c["st_med"])

    # --- Interior Prop 3: Two Plump 3D Coopered Oak Barrels with Iron Hoops! ---
    def _draw_barrel(bx0: int, by0: int, bw: int, bh: int) -> None:
        # Elliptical 3/4 top lid (`by0 .. by0+2`) + curved oak staves + 2 iron hoops
        for dy in range(bh):
            y = by0 + dy
            bulge = 1 if (2 <= dy <= bh - 3) else 0
            xa_b, xb_b = bx0 - bulge, bx0 + bw - 1 + bulge
            is_hoop = dy in (3, bh - 4)
            for x in range(xa_b, xb_b + 1):
                rel = (x - xa_b) / max(1, xb_b - xa_b)
                if dy == 0:
                    if bx0 <= x < bx0 + bw:
                        cv_a.px(x, y, c["st_ochre"])
                elif dy in (1, 2):
                    # 3/4 recessed wooden barrel head
                    if x in (xa_b, xb_b):
                        cv_a.px(x, y, c["st_shd2"])
                    else:
                        cv_a.px(x, y, c["st_tip"] if (dy == 1 and rel < 0.65) else c["st_ochre"])
                elif is_hoop:
                    # Wrought-iron barrel hoop with left specular glint
                    cv_a.px(x, y, c["s_md"] if (0.15 < rel < 0.38) else (c["s_dk"] if rel < 0.6 else c["s_bk"]))
                else:
                    # Vertical curved oak barrel staves
                    stave_seam = ((x - bx0) % 3) == 0 and (0.1 < rel < 0.9)
                    if rel < 0.16:
                        col = c["st_med"]
                    elif rel < 0.45:
                        col = c["st_shd1"] if stave_seam else (c["st_ochre"] if rel < 0.32 else c["st_amber"])
                    elif rel < 0.75:
                        col = c["st_shd3"] if stave_seam else c["st_med"]
                    else:
                        col = c["st_shd4"]
                    cv_a.px(x, y, col)

    # Rear-right barrel (`x=25..35, y=17..28`) + Hero foreground barrel (`x=12..23, y=15..28`)
    _draw_barrel(26, 17, 9, 12)
    _draw_barrel(13, 15, 10, 14)

    out.append((
        {
            "id": "tg_alcove_barrel_3x2",
            "name": "개방형 오크통·장작 수납 벽감 (3x2)",
            "role": "arcade_bay",
            "w": 3,
            "h": 2,
            "grounded": True,
        },
        cv_a.to_image(),
    ))
    return out


# =============================================================================
# 7. CUSTOM COTTAGE WINDOWS (`tg_win_mullion_triple_4w`, `tg_win_cottage_shutter_2w`)
# =============================================================================


def make_cottage_windows(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []

    # 1. tg_win_mullion_triple_4w (4x2 = 64x32, role="window")
    #    Horizontal 3-window mullioned cottage casement band from Reference Top Row #3 (`house_01` 2F)!
    cv_m = Canvas(4, 2, pal)
    c = _thatch_palette(cv_m)

    # Continuous heavy oak lintel (`y=4..6, x=4..59`) + projecting stone/oak sill (`y=22..24, x=4..59`)
    cv_m.hline(4, 59, 4, c["st_ochre"])
    cv_m.hline(4, 59, 5, c["st_med"])
    cv_m.hline(4, 59, 6, c["st_shd3"])

    # Outer oak jambs & 2 structural vertical mullions (`x=5..7`, `x=22..24`, `x=39..41`, `x=56..58`)
    for y in range(7, 22):
        for post_x in (5, 22, 39, 56):
            cv_m.px(post_x, y, c["st_ochre"])
            cv_m.px(post_x + 1, y, c["st_med"])
            cv_m.px(post_x + 2, y, c["st_shd3"])

        # 3 warm candlelit leaded casement panes (`[8..21]`, `[25..38]`, `[42..55]`)
        for px0, px1 in ((8, 21), (25, 38), (42, 55)):
            cx = (px0 + px1) * 0.5
            for x in range(px0, px1 + 1):
                # Wooden cross-muntin inside each casement (`x == int(cx)` or `y == 14`)
                if x == int(cx) or y == 14:
                    cv_m.px(x, y, c["st_shd2"] if y != 14 else c["st_shd3"])
                elif y == 7 or x in (px0, px1):
                    cv_m.px(x, y, c["st_amber"])
                else:
                    d = (((x - cx) / 6.5) ** 2 + ((y - 15.0) / 7.5) ** 2) ** 0.5
                    if d < 0.45:
                        cv_m.px(x, y, c["st_tip"])
                    elif d < 0.78:
                        cv_m.px(x, y, c["st_gold"])
                    else:
                        cv_m.px(x, y, c["st_ochre"])

    # Projecting sill + corbel pegs (`y=22..25`)
    cv_m.hline(4, 59, 22, c["pl_hi"])
    cv_m.hline(4, 59, 23, c["st_ochre"])
    cv_m.hline(5, 58, 24, c["st_shd2"])
    for bx in (7, 23, 40, 56):
        cv_m.rect(bx, 25, bx + 1, 26, c["st_shd3"])

    cv_m.add_wall_shadow(c["shd"])
    out.append((
        {"id": "tg_win_mullion_triple_4w", "name": "3연속 목조 멀리언 다락·2층 창 (4w)", "role": "window", "w": 4, "h": 2},
        cv_m.to_image(),
    ))

    # 2. tg_win_cottage_shutter_2w (2x2 = 32x32, role="window")
    #    Classic cottage casement with wide plank shutters & iron hinges (`y=3..18`),
    #    designed so `y <= 19` sits cleanly above `tg_flower_border_4x1` (`y=20..31` in center)!
    cv_w = Canvas(2, 2, pal)
    cw = _thatch_palette(cv_w)

    # Segmented stone/oak lintel (`x=3..28, y=3..5`)
    cv_w.hline(3, 28, 3, cw["pl_hi"])
    cv_w.hline(3, 28, 4, cw["s_md"])
    cv_w.hline(3, 28, 5, cw["st_shd3"])
    cv_w.px(11, 4, cw["s_dk"]); cv_w.px(20, 4, cw["s_dk"])

    # Open wide wooden plank shutters (`x=2..7` and `x=24..29`, `y=6..16`)
    for sx0, is_l in ((2, True), (24, False)):
        for y in range(6, 17):
            for dx in range(6):
                x = sx0 + dx
                if y in (6, 16) or dx in (0, 5):
                    cv_w.px(x, y, cw["st_shd3"] if dx == 5 else cw["st_shd2"])
                elif dx == 3:
                    cv_w.px(x, y, cw["st_shd2"])  # vertical shutter plank seam
                else:
                    cv_w.px(x, y, cw["st_ochre"] if (is_l and dx <= 2) else cw["st_med"])
        # Iron strap hinges on shutters
        hx = sx0 + 4 if is_l else sx0 + 1
        cv_w.hline(hx - 1, hx + 1, 8, cw["s_dp"])
        cv_w.hline(hx - 1, hx + 1, 14, cw["s_dp"])

    # Central double-casement cottage window (`x=8..23, y=6..16`)
    for y in range(6, 17):
        for x in range(8, 24):
            if x in (8, 15, 16, 23) or y in (6, 11, 16):
                cv_w.px(x, y, cw["st_shd1"] if y == 6 else cw["st_shd3"])
            else:
                # Cozy warm amber interior glow
                d = (((x - 15.5) / 7.0) ** 2 + ((y - 11.5) / 5.5) ** 2) ** 0.5
                cv_w.px(x, y, cw["st_tip"] if d < 0.45 else (cw["st_gold"] if d < 0.78 else cw["st_amber"]))

    # Stone/oak sill (`x=6..25, y=17..18`)
    cv_w.hline(6, 25, 17, cw["s_hi"])
    cv_w.hline(6, 25, 18, cw["s_dk"])
    cv_w.add_wall_shadow(cw["shd"])

    out.append((
        {"id": "tg_win_cottage_shutter_2w", "name": "초가 원목 덧창 오두막 창문 (2w)", "role": "window", "w": 2, "h": 2},
        cv_w.to_image(),
    ))
    return out


# =============================================================================
# 8. THREE DISTINCT ARCHETYPE RECIPES (2-LAYER RPG MAKER ARCHITECTURE)
# =============================================================================


def build_three_thatch_recipes() -> list[BuildingRecipe]:
    recipes: list[BuildingRecipe] = []

    # -------------------------------------------------------------------------
    # House 01: `house_01_narrow_thatch` (6w x 11h = 96x176 px)
    # Tall narrow front-facing golden thatch gable house + stone chimney + timber 2F!
    # -------------------------------------------------------------------------
    st1: list[dict[str, Any]] = [
        {"part": "tg_gable_cap_6w", "x": 0, "y": 0},
        {"part": "tg_gable_slope_6w", "x": 0, "y": 2},
        {"part": "tg_gable_slope_6w", "x": 0, "y": 3},
        {"part": "tg_chimney_stone_2x2", "x": 1, "y": 1},
        {"part": "tg_gable_front_6w", "x": 0, "y": 4},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 6,
            "w": 6,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tg_win_mullion_triple_4w", "x": 1, "y": 6},
        {
            "macro": "band_span",
            "x": 0,
            "y": 8,
            "w": 6,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        {
            "macro": "wall_span",
            "x": 0,
            "y": 9,
            "w": 6,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        {"part": "cavity_arch_2x2", "x": 1, "y": 9},
        {"part": "tg_win_cottage_shutter_2w", "x": 3, "y": 9},
    ]
    recipes.append(
        BuildingRecipe(
            id="house_01_narrow_thatch",
            name="황금 초가 세로 박공 좁은 2층집 (6w)",
            style="01_thatch_gable",
            archetype="narrow_front_thatch_gable",
            mood="golden_hearth",
            width=6,
            height=11,
            stamps=tuple(st1),
            door_events=(
                DoorEventSpec(
                    x=1,
                    y=9,
                    w=2,
                    h=2,
                    cavity_part="cavity_arch_2x2",
                    door_strip="door_arch_iron_strip",
                    door_closed_part="door_arch_iron_f0",
                ),
            ),
            door={"dx": 1, "dy": 10, "w": 2, "h": 1},
            tags=("01_thatch_gable", "narrow_gable", "golden_straw", "layered-2l"),
            params={"w": 6, "stories": 2, "roof": "steep_front_gable", "hero_dx": 3},
        )
    )

    # -------------------------------------------------------------------------
    # House 02: `house_02_thatch_ext_stairs` (10w x 9h = 160x144 px)
    # 10w golden thatch cottage with LEFT exterior wooden staircase climbing to a 2F doorway,
    # centered thatch dormer, overhanging wooden entry hood, and raised stone flower border!
    # -------------------------------------------------------------------------
    st2: list[dict[str, Any]] = [
        # Main 8w Golden Straw Thatch Roof (`x=2..9, y=1..3`) + Chimney (`x=7, y=0`) + Thatch Dormer (`x=5, y=2`)
        {
            "macro": "ridge_span",
            "x": 2,
            "y": 1,
            "w": 8,
            "left": "tg_roof_l",
            "mids": ["tg_roof_mA", "tg_roof_mB", "tg_roof_mA", "tg_roof_mB"],
            "right": "tg_roof_r",
        },
        {"part": "tg_chimney_stone_2x2", "x": 7, "y": 0},
        {"part": "tg_dormer_thatch_2w", "x": 5, "y": 2},
        # 2F Half-Timber Wall (`x=2..9, y=4..5`) + Reuse Shared v3 Windows!
        {
            "macro": "wall_span",
            "x": 2,
            "y": 4,
            "w": 8,
            "left": "tc_wall_timber2f_l",
            "mids": ["tc_wall_timber2f_mA", "tc_wall_timber2f_mB"],
            "right": "tc_wall_timber2f_r",
        },
        {"part": "tc_win_casement_lit_1w", "x": 4, "y": 4},
        {"part": "tc_win_casement_lit_2w", "x": 7, "y": 4},
        # Floor Band (`x=2..9, y=6`)
        {
            "macro": "band_span",
            "x": 2,
            "y": 6,
            "w": 8,
            "left": "tc_band_oak_l",
            "mids": ["tc_band_oak_m"],
            "right": "tc_band_oak_r",
        },
        # 1F Cut-Stone Wall (`x=2..9, y=7..8`)
        {
            "macro": "wall_span",
            "x": 2,
            "y": 7,
            "w": 8,
            "left": "tc_wall_stone1f_l",
            "mids": ["tc_wall_stone1f_mA", "tc_wall_stone1f_mB"],
            "right": "tc_wall_stone1f_r",
        },
        # Left Exterior Wooden Staircase + Flush 2F Landing Doorway (`x=0..2, y=4..8`)
        {"part": "tg_ext_stair_left_3x5", "x": 0, "y": 4},
        # 1F Left Shuttered Window (`x=3..4, y=7..8`) + Raised Stone Flower Border (`x=2..5, y=8`)
        {"part": "tg_win_cottage_shutter_2w", "x": 3, "y": 7},
        {"part": "tg_flower_border_4x1", "x": 2, "y": 8},
        # 1F Right Animated Tavern Double Doorway (`x=7..8, y=7..8`) + Overhanging Wooden Entry Hood (`x=6..9, y=6..8`)
        {"part": "cavity_double_2x2", "x": 7, "y": 7},
        {"part": "tg_entry_hood_4x3", "x": 6, "y": 6},
    ]
    recipes.append(
        BuildingRecipe(
            id="house_02_thatch_ext_stairs",
            name="외벽 나무 계단·다락창 황금 초가집 (10w)",
            style="01_thatch_gable",
            archetype="thatch_ext_stair_cottage",
            mood="blooming_cottage",
            width=10,
            height=9,
            stamps=tuple(st2),
            door_events=(
                DoorEventSpec(
                    x=7,
                    y=7,
                    w=2,
                    h=2,
                    cavity_part="cavity_double_2x2",
                    door_strip="door_tavern_double_strip",
                    door_closed_part="door_tavern_double_f0",
                ),
            ),
            door={"dx": 7, "dy": 8, "w": 2, "h": 1},
            tags=("01_thatch_gable", "exterior_stairs", "thatch_dormer", "entry_hood", "flower_border"),
            params={"w": 10, "stories": 2, "ext_stairs": "left_2w_to_2f_door", "hero_px_offset": 84},
        )
    )

    # -------------------------------------------------------------------------
    # House 03: `house_03_thatch_farmstead` (10w x 6h = 160x96 px)
    # 10w wide 1-story golden thatch cottage with open barrel/firewood alcove & shuttered windows!
    # -------------------------------------------------------------------------
    st3: list[dict[str, Any]] = [
        {
            "macro": "ridge_span",
            "x": 0,
            "y": 1,
            "w": 10,
            "left": "tg_roof_l",
            "mids": ["tg_roof_mA", "tg_roof_mB", "tg_roof_mA", "tg_roof_mB", "tg_roof_mA", "tg_roof_mB"],
            "right": "tg_roof_r",
        },
        {"part": "tg_chimney_stone_2x2", "x": 2, "y": 0},
        {
            "macro": "wall_span",
            "x": 0,
            "y": 4,
            "w": 10,
            "left": "tg_wall_farm1f_l",
            "mids": [
                "tg_wall_farm1f_mA",
                "tg_wall_farm1f_mB",
                "tg_wall_farm1f_mA",
                "tg_wall_farm1f_mA",
                "tg_wall_farm1f_mB",
                "tg_wall_farm1f_mA",
                "tg_wall_farm1f_mB",
                "tg_wall_farm1f_mA",
            ],
            "right": "tg_wall_farm1f_r",
        },
        {"part": "tg_win_cottage_shutter_2w", "x": 1, "y": 4},
        {"part": "cavity_arch_2x2", "x": 4, "y": 4},
        {"part": "tg_alcove_barrel_3x2", "x": 7, "y": 4},
    ]
    recipes.append(
        BuildingRecipe(
            id="house_03_thatch_farmstead",
            name="오크통·장작 벽감 황금 초가 농가 (10w 1층)",
            style="01_thatch_gable",
            archetype="thatch_barrel_farmstead",
            mood="rustic_harvest",
            width=10,
            height=6,
            stamps=tuple(st3),
            door_events=(
                DoorEventSpec(
                    x=4,
                    y=4,
                    w=2,
                    h=2,
                    cavity_part="cavity_arch_2x2",
                    door_strip="door_arch_iron_strip",
                    door_closed_part="door_arch_iron_f0",
                ),
            ),
            door={"dx": 4, "dy": 5, "w": 2, "h": 1},
            tags=("01_thatch_gable", "farmstead", "barrel_alcove", "shuttered_windows"),
            params={"w": 10, "stories": 1, "alcove": "barrel_firewood_3x2"},
        )
    )

    return recipes


# =============================================================================
# 9. SCENE RENDERING, ANIMATED 2X GIF, & 2X QA SHOWCASE SHEET
# =============================================================================


def make_grass_canvas(w_px: int, h_px: int, grass_tile: Image.Image) -> Image.Image:
    bg = Image.new("RGBA", (w_px, h_px), (0, 0, 0, 255))
    tw, th = grass_tile.size
    for y in range(0, h_px, th):
        for x in range(0, w_px, tw):
            bg.paste(grass_tile, (x, y))
    return bg


def render_house_with_hero(
    compiled: CompiledLayeredBuilding,
    grass_tile: Image.Image,
    hero_im: Image.Image,
    *,
    door_override: Image.Image | None = None,
    use_closed_door: bool = True,
) -> Image.Image:
    """Render compiled 2-layer cottage (`lower` + `upper` + separate door event) on grass + 24x32 hero."""
    pad_x = 16
    pad_top = 12
    pad_bot = 28
    bw, bh = compiled.cavity_image.size
    scene = make_grass_canvas(bw + pad_x * 2, bh + pad_top + pad_bot, grass_tile)

    if door_override is not None:
        scene.alpha_composite(compiled.lower_image, (pad_x, pad_top))
        scene.alpha_composite(compiled.upper_image, (pad_x, pad_top))
        dev = compiled.recipe.door_events[0]
        scene.alpha_composite(door_override, (pad_x + dev.x * TILE_SIZE, pad_top + dev.y * TILE_SIZE))
    elif use_closed_door:
        scene.alpha_composite(compiled.closed_door_image, (pad_x, pad_top))
    else:
        scene.alpha_composite(compiled.lower_image, (pad_x, pad_top))
        scene.alpha_composite(compiled.upper_image, (pad_x, pad_top))

    # Place 24x32 Hero naturally beside the entrance threshold with zero occlusion of doors/alcoves
    dev0 = compiled.recipe.door_events[0]
    if "hero_px_offset" in compiled.recipe.params:
        hx = pad_x + int(compiled.recipe.params["hero_px_offset"])
    else:
        door_right_px = pad_x + (dev0.x + dev0.w) * TILE_SIZE
        hx = min(scene.width - hero_im.width - 6, door_right_px + 2)
    hy = pad_top + bh - hero_im.height + 15
    scene.alpha_composite(hero_im, (hx, hy))
    return scene


def build_anim_house_02_gif(
    compiled_h2: CompiledLayeredBuilding,
    door_strip: Image.Image,
    grass_tile: Image.Image,
    hero_im: Image.Image,
    out_gif: Path,
) -> None:
    """Create 2x nearest-neighbor animated 4-frame door GIF of `house_02_thatch_ext_stairs` + hero."""
    frame_specs: list[tuple[Image.Image | None, int]] = [
        (door_strip.crop((0, 0, 32, 32)), 520),
        (door_strip.crop((32, 0, 64, 32)), 140),
        (door_strip.crop((64, 0, 96, 32)), 140),
        (door_strip.crop((96, 0, 128, 32)), 220),
        (None, 420),  # wide-open dark cavity under the wooden entry hood!
        (door_strip.crop((96, 0, 128, 32)), 140),
        (door_strip.crop((64, 0, 96, 32)), 140),
        (door_strip.crop((32, 0, 64, 32)), 140),
    ]
    frames_2x: list[Image.Image] = []
    durations: list[int] = []
    for d_im, dur in frame_specs:
        f1x = render_house_with_hero(
            compiled_h2,
            grass_tile,
            hero_im,
            door_override=d_im,
            use_closed_door=(d_im is not None),
        )
        f2x = f1x.resize((f1x.width * 2, f1x.height * 2), Image.Resampling.NEAREST).convert("RGB")
        frames_2x.append(f2x)
        durations.append(dur)

    frames_2x[0].save(
        out_gif,
        save_all=True,
        append_images=frames_2x[1:],
        duration=durations,
        loop=0,
        optimize=False,
    )


def _load_qa_font(size: int = 13) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for fp in (
        "/home/main/.local/share/fonts/NanumBarunGothicBold.ttf",
        "/home/main/.local/share/fonts/D2Coding-Ver1.3.2-20180524-ligature.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(fp).is_file():
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def build_qa_showcase(
    house_renders: list[tuple[str, str, Image.Image]],
    part_map: dict[str, Image.Image],
    out_png: Path,
) -> None:
    """Render 2x zoomed grid of all 3 houses + key new golden thatch, stair, hood, and alcove parts."""
    scale = 2
    bg_col = (18, 22, 28, 255)
    card_bg = (28, 34, 44, 255)
    border_col = (66, 80, 98, 255)

    font = _load_qa_font(12)
    title_font = _load_qa_font(14)

    scaled_houses = [
        (hid, title, im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST))
        for hid, title, im in house_renders
    ]

    sheet_w = 1180
    top_row_h = max(z.height for _, _, z in scaled_houses) + 56
    parts_row_h = 310
    sheet_h = 48 + top_row_h + parts_row_h + 24

    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg_col)
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (22, 14),
        "ARCHETYPE 01: 01_thatch_gable (황금 초가 · 세로 박공 & 외벽 계단) - 2x QA SHOWCASE (pv=0, av=0, #000=0)",
        fill=(248, 224, 152, 255),
        font=title_font,
    )

    # --- Top Row: All 3 Assembled Houses on Grass + 24x32 Hero (2x Nearest-Neighbor) ---
    col_widths = [310, 420, 410]
    x_cursor = 16
    y_top = 44
    for idx, (hid, title, zim) in enumerate(scaled_houses):
        cw = col_widths[idx]
        draw.rectangle([x_cursor, y_top, x_cursor + cw, y_top + top_row_h - 8], fill=card_bg, outline=border_col)
        ix = x_cursor + (cw - zim.width) // 2
        iy = y_top + 10 + (top_row_h - 46 - zim.height) // 2
        sheet.alpha_composite(zim, (ix, iy))
        draw.text((x_cursor + 10, y_top + top_row_h - 28), f"{hid}", fill=(245, 214, 138, 255), font=font)
        draw.text((x_cursor + 10, y_top + top_row_h - 44), title, fill=(214, 224, 238, 255), font=font)
        x_cursor += cw + 10

    # --- Bottom Section: Key New Modular Golden Thatch & Structural Parts (2x Nearest-Neighbor) ---
    y_parts = y_top + top_row_h + 6
    draw.rectangle([16, y_parts, sheet_w - 16, sheet_h - 14], fill=card_bg, outline=border_col)
    draw.text(
        (28, y_parts + 8),
        "KEY MODULAR PARTS (2x): Steep Gable Suite | Horizontal Thatch Seam | Ext Stair + 2F Door | Entry Hood | Flower Border | Barrel Alcove",
        fill=(245, 214, 138, 255),
        font=font,
    )

    def paste_2x(im: Image.Image, x: int, y: int, label: str) -> None:
        z = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        draw.rectangle([x - 4, y - 4, x + z.width + 4, y + z.height + 20], fill=(22, 27, 35, 255), outline=(52, 64, 80, 255))
        sheet.alpha_composite(z, (x, y))
        draw.text((x, y + z.height + 3), label, fill=(210, 220, 234, 255), font=font)

    # 1) Assembled Steep Front Gable Roof Preview (cap + slope + front)
    steep_demo = Image.new("RGBA", (96, 80), (0, 0, 0, 0))
    steep_demo.alpha_composite(part_map["tg_gable_cap_6w"], (0, 0))
    steep_demo.alpha_composite(part_map["tg_gable_slope_6w"], (0, 32))
    steep_demo.alpha_composite(part_map["tg_gable_front_6w"], (0, 48))
    paste_2x(steep_demo, 30, y_parts + 36, "steep_gable (6w)")

    # 2) Horizontal Thatch Roof 6w Seam + Dormer + Chimney
    horiz_demo = Image.new("RGBA", (96, 64), (0, 0, 0, 0))
    horiz_demo.alpha_composite(part_map["tg_roof_l"], (0, 16))
    horiz_demo.alpha_composite(part_map["tg_roof_mA"], (32, 16))
    horiz_demo.alpha_composite(part_map["tg_roof_mB"], (48, 16))
    horiz_demo.alpha_composite(part_map["tg_roof_r"], (64, 16))
    horiz_demo.alpha_composite(part_map["tg_chimney_stone_2x2"], (64, 0))
    horiz_demo.alpha_composite(part_map["tg_dormer_thatch_2w"], (32, 32))
    paste_2x(horiz_demo, 246, y_parts + 36, "thatch_roof + dormer")

    # 3) Exterior Wooden Staircase + 2F Doorway (3x5)
    paste_2x(part_map["tg_ext_stair_left_3x5"], 462, y_parts + 36, "ext_stair_3x5")

    # 4) Overhanging Entry Hood (4x3)
    paste_2x(part_map["tg_entry_hood_4x3"], 582, y_parts + 36, "entry_hood_4x3")

    # 5) Triple Mullion 2F Window (4x2) + Flower Border (4x1) stacked
    paste_2x(part_map["tg_win_mullion_triple_4w"], 734, y_parts + 36, "mullion_3pane_4w")
    paste_2x(part_map["tg_flower_border_4x1"], 734, y_parts + 136, "flower_border_4x1")

    # 6) Open Barrel & Firewood Alcove (3x2) + Shuttered Window (2x2) + Farmstead Walls
    paste_2x(part_map["tg_alcove_barrel_3x2"], 886, y_parts + 36, "alcove_barrel_3x2")
    paste_2x(part_map["tg_win_cottage_shutter_2w"], 1006, y_parts + 36, "shutter_win_2w")

    farm_wall_demo = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    for idx_w, wid in enumerate(["tg_wall_farm1f_l", "tg_wall_farm1f_mA", "tg_wall_farm1f_mB", "tg_wall_farm1f_r"]):
        farm_wall_demo.alpha_composite(part_map[wid], (idx_w * 16, 0))
    paste_2x(farm_wall_demo, 886, y_parts + 136, "farm1f_walls (4w)")

    sheet.save(out_png)


# =============================================================================
# 10. MAIN PIPELINE & STRICT VALIDATION GATES
# =============================================================================


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_OUT.mkdir(parents=True, exist_ok=True)

    pal = load_palette(PALETTE_PATH)

    # 1. Author all 19 golden-thatch & cottage modular parts
    authored: list[tuple[dict[str, Any], Image.Image]] = []
    authored.extend(make_horizontal_thatch_roofs(pal))
    authored.extend(make_narrow_front_gable_parts(pal))
    authored.extend(make_dormer_and_chimney(pal))
    authored.extend(make_exterior_staircase(pal))
    authored.extend(make_entry_hood_and_flowers(pal))
    authored.extend(make_farmstead_walls_and_alcove(pal))
    authored.extend(make_cottage_windows(pal))

    part_defs: list[dict[str, Any]] = []
    part_map: dict[str, Image.Image] = {}
    for pdef, im in authored:
        pid = pdef["id"]
        fname = f"{pid}.png"
        pdef_full = {**pdef, "file": fname}
        im.save(PARTS_OUT / fname)
        part_defs.append(pdef_full)
        part_map[pid] = im

    # Verify opaque mid-wall & slope tiles
    for op_pid in ("tg_wall_farm1f_mA", "tg_wall_farm1f_mB", "tg_gable_slope_6w"):
        arr_op = np.asarray(part_map[op_pid])
        assert bool((arr_op[:, :, 3] == 255).all()), f"{op_pid} must be 100% opaque"

    # 2. Run strict programmatic gates on every authored part (`pv=0`, `av=0`, `#000000=0`, `dark0<=0.28`, P1-P9)
    gate_errs, _gate_warns = verify_parts_collection(part_defs, PARTS_OUT, pal)
    pv_errors = 0
    av_errors = 0
    max_dark0 = 0.0
    for pdef in part_defs:
        rep = verify_part_image(PARTS_OUT / pdef["file"], pal, max_interior_dark0_ratio=0.28)
        pv_errors += rep.palette_violations
        av_errors += rep.alpha_violations
        max_dark0 = max(max_dark0, rep.interior_dark0_ratio)
        if not rep.ok:
            gate_errs.extend(f"{pdef['id']}: {e}" for e in rep.errors)

    if gate_errs:
        raise RuntimeError("Part gate failures:\n  - " + "\n  - ".join(gate_errs))

    # 3. Configure LayeredBuildingCompiler with new parts + reused shared v1/v2 parts (read-only)
    local_kit_path = OUT_DIR / "_tmp_kit.json"
    local_kit_path.write_text(
        json.dumps({"id": "01_thatch_gable", "partsDir": "parts", "parts": part_defs}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    compiler = LayeredBuildingCompiler(local_kit_path)

    for pid, pdef in V2_EXTRA_PARTS.items():
        fp = SHARED_PARTS_V2 / pdef["file"]
        if fp.is_file():
            compiler._register_part(pid, {"id": pid, **pdef}, fp)

    shared_v1_reuse = [
        ("tc_wall_timber2f_l", "wall_left", 1, 2),
        ("tc_wall_timber2f_mA", "wall_mid", 1, 2),
        ("tc_wall_timber2f_mB", "wall_mid", 1, 2),
        ("tc_wall_timber2f_r", "wall_right", 1, 2),
        ("tc_band_oak_l", "band_left", 1, 1),
        ("tc_band_oak_m", "band_mid", 1, 1),
        ("tc_band_oak_r", "band_right", 1, 1),
        ("tc_wall_stone1f_l", "wall_left", 1, 2),
        ("tc_wall_stone1f_mA", "wall_mid", 1, 2),
        ("tc_wall_stone1f_mB", "wall_mid", 1, 2),
        ("tc_wall_stone1f_r", "wall_right", 1, 2),
    ]
    for pid, role, w, h in shared_v1_reuse:
        fp = SHARED_PARTS_V1 / f"{pid}.png"
        compiler._register_part(pid, {"id": pid, "role": role, "w": w, "h": h, "file": f"{pid}.png"}, fp)

    local_kit_path.unlink(missing_ok=True)

    # 4. Compile all 3 cottages into 2-layer RPG Maker tiles & verify assembled buildings
    recipes = build_three_thatch_recipes()
    atlas = LayeredTileAtlas()
    compiled_list: list[CompiledLayeredBuilding] = []
    overlap_errors = 0

    for rec in recipes:
        ov_errs = compiler.verify_no_opening_overlap(rec)
        overlap_errors += len(ov_errs)
        if ov_errs:
            raise RuntimeError("Opening overlap errors:\n  - " + "\n  - ".join(ov_errs))

        comp = compiler.compile_recipe(rec, atlas, render_images=True, check_openings=True)
        assert comp.pixel_diff_vs_flat == 0, f"{rec.id}: 2-layer pixel_diff_vs_flat={comp.pixel_diff_vs_flat}"

        tmp_v = OUT_DIR / f"_verify_{rec.id}.png"
        comp.closed_door_image.save(tmp_v)
        rep_b = verify_part_image(tmp_v, pal, max_interior_dark0_ratio=0.28)
        tmp_v.unlink(missing_ok=True)
        pv_errors += rep_b.palette_violations
        av_errors += rep_b.alpha_violations
        max_dark0 = max(max_dark0, rep_b.interior_dark0_ratio)
        if not rep_b.ok:
            raise RuntimeError(f"Assembled house {rec.id} failed verification: {rep_b.errors}")

        compiled_list.append(comp)

    # 5. Render 3 houses on grass + 24x32 hero, animated 2x GIF, QA showcase, and manifest.json
    grass_tile = Image.open(GRASS_TILE_PATH).convert("RGBA")
    hero_im = Image.open(HERO_SPRITE_PATH).convert("RGBA")

    house_renders: list[tuple[str, str, Image.Image]] = []
    manifest_houses: list[dict[str, Any]] = []

    for comp in compiled_list:
        rec = comp.recipe
        scene_im = render_house_with_hero(comp, grass_tile, hero_im)
        out_png = OUT_DIR / f"{rec.id}.png"
        scene_im.save(out_png)
        house_renders.append((rec.id, rec.name, scene_im))

        manifest_houses.append(
            {
                "id": rec.id,
                "name": rec.name,
                "archetype": rec.archetype,
                "file": f"{rec.id}.png",
                "widthTiles": rec.width,
                "heightTiles": rec.height,
                "buildingPixelSize": [rec.width * TILE_SIZE, rec.height * TILE_SIZE],
                "scenePixelSize": [scene_im.width, scene_im.height],
                "lowerOnlyCells": comp.lower_only_cells,
                "upperOnlyCells": comp.upper_only_cells,
                "dualLayerCells": comp.dual_layer_cells,
                "pixelDiffVsFlat": comp.pixel_diff_vs_flat,
                "doorEvents": [
                    {
                        "x": d.x,
                        "y": d.y,
                        "w": d.w,
                        "h": d.h,
                        "cavityPart": d.cavity_part,
                        "doorStrip": d.door_strip,
                        "doorClosedPart": d.door_closed_part,
                        "frames": d.frames,
                    }
                    for d in rec.door_events
                ],
            }
        )

    tavern_strip = Image.open(SHARED_PARTS_V2 / "door_tavern_double_strip.png").convert("RGBA")
    build_anim_house_02_gif(compiled_list[1], tavern_strip, grass_tile, hero_im, OUT_DIR / "anim_house_02.gif")
    build_qa_showcase(house_renders, part_map, OUT_DIR / "qa_showcase.png")

    manifest = {
        "slug": "01_thatch_gable",
        "title": "황금 초가 · 세로 박공 & 외벽 계단",
        "partsCount": len(part_defs),
        "unique2LayerTiles": atlas.total_tiles,
        "pvErrors": pv_errors,
        "avErrors": av_errors,
        "overlapErrors": overlap_errors,
        "maxInteriorDark0Ratio": round(max_dark0, 4),
        "houses": manifest_houses,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"[01_thatch_gable] OK: parts={len(part_defs)}, unique2LayerTiles={atlas.total_tiles}, "
        f"pv={pv_errors}, av={av_errors}, overlap={overlap_errors}, maxDark0={max_dark0:.4f}"
    )


if __name__ == "__main__":
    main()
