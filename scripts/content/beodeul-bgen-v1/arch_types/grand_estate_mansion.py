#!/usr/bin/env python3
"""Archetype Pack 08: `08_grand_estate_mansion`
(다중 매스 귀족 대저택 · 팔각베이 & 쌍파빌리온).

Authors modular 16px-grid architectural parts strictly locked to
`harness/building-gen/palettes/beodeul-city.json` (91 colors, pv=0, av=0,
#000000=0px, interior_dark0_ratio <= 0.28), reuses shared v3 parts from
`parts_v2/` & `parts/`, and compiles 2 grand 2-layer RPG Maker mansions:
  1. `house_01_lords_estate.png` (18w multi-wing aristocratic estate:
     left 3-facet octagonal bay + dormered main block + twin 3w protruding
     stone pavilions + central stone portico + east half-timber gable annex
     + rear-right round conical stone turret)
  2. `house_02_twin_pavilion_manor.png` (12w symmetrical Palladian
     twin-pavilion stone manor with recessed 4w columned portico & dormers)
plus `anim_house_01.gif`, `qa_showcase.png`, and `manifest.json`.

Owned outputs ONLY:
  - scripts/content/beodeul-bgen-v1/arch_types/grand_estate_mansion.py
  - tiledata/beodeul-city/bgen-v1/arch_types/08_grand_estate_mansion/**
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

from building_gen.combinator import (  # noqa: E402
    BuildingRecipe,
    CompiledLayeredBuilding,
    DoorEventSpec,
    LayeredBuildingCompiler,
    LayeredTileAtlas,
)
from building_gen.palette import TILE_SIZE, LoadedPalette, load_palette, verify_part_image  # noqa: E402

SLUG = "08_grand_estate_mansion"
TITLE_KO = "다중 매스 귀족 대저택 · 팔각베이 & 쌍파빌리온"

PALETTE_PATH = BGEN_ROOT / "palettes" / "beodeul-city.json"
KIT_PATH = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "kit.json"
OUT_DIR = REPO_ROOT / "tiledata" / "beodeul-city" / "bgen-v1" / "arch_types" / SLUG
PARTS_OUT_DIR = OUT_DIR / "parts"

GRASS_TILE_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/pilot-modular/grass_tile.png"
)
HERO_SPRITE_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/pilot-v2/hero_24x32.png"
)

TR = (0, 0, 0, 0)


def _load_color_lookup(pal_path: Path) -> tuple[set[tuple[int, int, int]], dict[str, list[tuple[int, int, int, int]]]]:
    doc = json.loads(pal_path.read_text(encoding="utf-8"))
    allowed: set[tuple[int, int, int]] = set()
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for rname, hexes in doc["ramps"].items():
        lst: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
            allowed.add(rgb)
            lst.append((*rgb, 255))
        ramps[rname] = lst
    return allowed, ramps


ALLOWED_RGB, RAMPS = _load_color_lookup(PALETTE_PATH)

BL = RAMPS["blue"]        # 0:#071528, 1:#201e45, 2:#2b203f, 3:#212d42, 4:#2e2b66, 5:#524cb1, 7:#cbc6e5
GD = RAMPS["gold"]        # 0:#fbc10d, 1:#f0df97
GR = RAMPS["green"]       # 0:#3f723e .. 6:#8bb14e
GY = RAMPS["grey"]        # 0:#262729, 1:#37383c .. 14:#929391, 16:#a8aaa7, 19:#c4c6c3, 22:#d9d2be, 24:#dee0dd, 25:#f7fdff
PL = RAMPS["plaster"]     # 0:#867972, 1:#9a8c81, 3:#ad9d94, 4:#b1a094, 5:#bcaaa0, 6:#c8b5a8, 7:#e5d4c3 .. 12:#f4ddcc
RD = RAMPS["red"]         # 0:#341826 .. 14:#923b3a
TC = RAMPS["terracotta"]  # 0:#130d06, 1:#1e150a, 2:#22150c, 5:#312210, 6:#452a17, 7:#573921 .. 21:#ad793e, 23:#c69250
WD = RAMPS["wood"]        # 0:#694b05


def _h2(x: int, y: int, seed: int = 31) -> int:
    v = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return (v ^ (v >> 13)) & 0xFFFF


def new_arr(tw: int, th: int) -> np.ndarray:
    return np.zeros((th * TILE_SIZE, tw * TILE_SIZE, 4), dtype=np.uint8)


def px(a: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
        a[y, x] = col


def rect(a: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    xa = max(0, x0)
    ya = max(0, y0)
    xb = min(a.shape[1], x1)
    yb = min(a.shape[0], y1)
    if xb > xa and yb > ya:
        a[ya:yb, xa:xb] = col


def hline(a: np.ndarray, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    rect(a, x0, y, x1 + 1, y + 1, col)


def vline(a: np.ndarray, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    rect(a, x, y0, x + 1, y1 + 1, col)


# =============================================================================
# MATERIAL SHADERS: DRESSED ESTATE ASHLAR, QUOINS, CHESTNUT TILE & HALF-TIMBER
# =============================================================================

# 6 ashlar courses in 32px height: [5, 6, 5, 5, 6, 5] = 32px, seamless every 16px!
_ASHLAR_COURSES: list[tuple[int, int, tuple[int, int]]] = [
    (0, 5, (0, 8)),
    (5, 11, (4, 12)),
    (11, 16, (2, 10)),
    (16, 21, (6, 14)),
    (21, 27, (1, 9)),
    (27, 32, (5, 13)),
]


def estate_ashlar_px(x: int, y: int, *, shade: int = 0, seed: int = 41) -> tuple[int, int, int, int]:
    """Dressed warm-grey aristocratic ashlar stone (contrasts crisply with pale limestone dressings!)."""
    ym = y % 32
    xm = x % 16
    c_idx = 0
    y0, y1, (j0, j1) = _ASHLAR_COURSES[0]
    for idx, (cy0, cy1, cj) in enumerate(_ASHLAR_COURSES):
        if cy0 <= ym < cy1:
            c_idx = idx
            y0, y1, (j0, j1) = cy0, cy1, cj
            break

    is_vjoint = (xm == j0) or (xm == j1)
    blk_id = 0 if (j0 <= xm < j1) else 1
    bx = (xm - j0) if blk_id == 0 else ((xm - j1) % 16)
    hv = _h2(blk_id + (x // 16) * 7, c_idx + (y // 32) * 13, seed)

    # Horizontal mortar course line
    if ym == y1 - 1:
        if shade < 0:
            return GY[6] if (xm + hv) % 4 == 0 else GY[8]
        return GY[10] if (xm + hv) % 4 == 0 else PL[0]

    # Vertical block joint
    if is_vjoint:
        if shade < 0:
            return GY[8] if ym > y0 else GY[10]
        return PL[0] if ym > y0 else GY[13]

    # Subtle top-edge stone block catchlight
    if ym == y0 and 1 <= bx <= 6:
        if shade > 0:
            return GY[22] if bx <= 3 else PL[5]
        elif shade == 0:
            return GY[19] if (bx <= 3 and hv % 2 == 0) else PL[4]
        else:
            return GY[16] if bx <= 3 else GY[14]

    # Dressed warm-grey/taupe stone body tones
    if shade > 0:
        tones = (PL[5], GY[19], PL[4], GY[17], PL[3], GY[16])
    elif shade < 0:
        tones = (GY[11], GY[13], PL[0], GY[10], GY[14], PL[1])
    else:
        tones = (GY[16], PL[3], GY[14], PL[4], GY[17], PL[1])
    return tones[(hv + (bx // 3)) % len(tones)]


def _draw_quoin_edge(a: np.ndarray, side: str, y0: int, y1: int) -> None:
    """Crisp alternating long-and-short dressed corner quoins (`l` or `r`) matching Reference Image 3."""
    is_left = side == "l"
    # Alternating 4px / 6px quoin courses every 4px vertically
    for y in range(y0, y1):
        course = (y - y0) // 4
        ry = (y - y0) % 4
        q_len = 5 if (course % 2 == 0) else 3
        if is_left:
            qx0, qx1 = 0, q_len
        else:
            qx0, qx1 = a.shape[1] - 1 - q_len, a.shape[1] - 1

        for x in range(qx0, qx1 + 1):
            if x == 0 and is_left:
                px(a, x, y, GY[4] if ry == 3 else GY[10])
            elif x == a.shape[1] - 1 and not is_left:
                px(a, x, y, GY[1] if ry == 3 else GY[6])
            elif ry == 3:
                px(a, x, y, GY[6])
            elif ry == 0:
                px(a, x, y, PL[6] if is_left else GY[19])
            elif (is_left and x == qx1) or ((not is_left) and x == qx0):
                px(a, x, y, GY[8])
            else:
                px(a, x, y, PL[4] if (course % 2 == 0) else GY[14])


def chestnut_tile_px(x: int, y: int, *, shade: int = 0, moss: bool = False) -> tuple[int, int, int, int]:
    """Rich 3/4 warm chestnut-terracotta fluted manor roof tile shader (matches Reference Image 3!)."""
    # 4px wide vertical tile flutes + 5px horizontal overlap courses
    fx = x % 4
    cy = y % 5
    hv = _h2(x // 4, y // 5, 73)

    if moss and (hv % 11 == 0) and cy in (3, 4) and fx in (1, 2):
        return GR[0] if cy == 4 else GR[1]

    # Horizontal shingle overlap shadow every 5px
    if cy == 4:
        if fx == 0:
            return TC[5]
        return TC[6] if shade >= 0 else TC[5]

    # Vertical flute groove at fx == 0, sunlit ridge at fx == 1..2, bevel at fx == 3
    if fx == 0:
        return TC[6] if shade >= 0 else TC[5]
    if fx == 1:
        if cy == 0:
            return TC[21] if shade >= 0 else TC[14]
        return (TC[16] if hv % 3 else TC[14]) if shade >= 0 else TC[10]
    if fx == 2:
        if cy == 0:
            return TC[17] if shade >= 0 else TC[11]
        return (TC[14] if hv % 2 == 0 else TC[11]) if shade >= 0 else TC[8]
    # fx == 3
    return TC[8] if shade >= 0 else TC[7]


def _draw_dentil_eave_cornice(a: np.ndarray, x0: int, x1: int, y_top: int) -> None:
    """6px stately stone eave cornice + dark recessed dentil frieze (`y_top .. y_top + 5`)."""
    hline(a, x0, x1, y_top + 0, GY[4])       # eave drip shadow under roof tiles
    hline(a, x0, x1, y_top + 1, PL[8])       # sunlit upper stone corona
    hline(a, x0, x1, y_top + 2, GY[19])      # lower corona fillet
    # Dentil row (`y_top + 3..4`): crisp 2px pale dentil blocks alternating with 2px deep slots!
    for x in range(x0, x1 + 1):
        if (x % 4) in (1, 2):
            px(a, x, y_top + 3, PL[7])
            px(a, x, y_top + 4, PL[4])
        else:
            px(a, x, y_top + 3, GY[1])
            px(a, x, y_top + 4, GY[4])
    hline(a, x0, x1, y_top + 5, PL[1])       # bed-moulding shadow onto 2F wall


def _draw_dressed_window_12px(
    a: np.ndarray,
    x0: int,
    y0: int,
    *,
    arched: bool = True,
    lit: bool = False,
    tall_1f: bool = False,
) -> None:
    """Draw a 12px-wide (`x0..x0+11`) carved pale-limestone manor window with mullion & 1px drop shadow."""
    h_win = 22 if tall_1f else 21
    y1 = y0 + h_win - 1

    if arched:
        # Carved arched stone hood + keystone (`y0..y0+3`)
        hline(a, x0 + 2, x0 + 9, y0, PL[11])
        hline(a, x0 + 1, x0 + 10, y0 + 1, PL[8])
        px(a, x0 + 5, y0, GY[25])
        px(a, x0 + 6, y0, PL[12])  # proud keystone
        hline(a, x0, x0 + 11, y0 + 2, PL[7])
        hline(a, x0, x0 + 11, y0 + 3, PL[5])
        # Arched glass corners
        px(a, x0 + 2, y0 + 2, PL[6])
        px(a, x0 + 9, y0 + 2, PL[4])
        gy0 = y0 + 3
    else:
        # Flat classical corniced lintel (`y0..y0+3`)
        hline(a, x0 - 1, x0 + 12, y0, PL[12])
        hline(a, x0 - 1, x0 + 12, y0 + 1, PL[7])
        hline(a, x0, x0 + 11, y0 + 2, PL[3])
        hline(a, x0, x0 + 11, y0 + 3, PL[8])
        gy0 = y0 + 4

    gy1 = y1 - 3
    # Left & right carved limestone jambs (2px each: `x0..x0+1` and `x0+10..x0+11`)
    for y in range(gy0, gy1 + 1):
        px(a, x0, y, PL[9])
        px(a, x0 + 1, y, PL[5])
        px(a, x0 + 10, y, PL[6])
        px(a, x0 + 11, y, PL[3])

    # Glazing (`x0+2 .. x0+9`, 8px wide with central 2px stone/lead mullion at `x0+5..x0+6`!)
    for y in range(gy0, gy1 + 1):
        for gx in range(x0 + 2, x0 + 10):
            if arched and y == gy0 and gx in (x0 + 2, x0 + 9):
                px(a, gx, y, PL[4])
                continue
            if gx in (x0 + 5, x0 + 6):
                px(a, gx, y, PL[5] if gx == x0 + 5 else PL[1])
            elif y in (gy0 + 5, gy0 + 10):
                px(a, gx, y, GY[6] if not lit else TC[10])
            else:
                if lit:
                    dy = y - gy0
                    if dy < 4:
                        c = TC[17]
                    elif dy < 9:
                        c = GD[0] if (gx + y) % 3 == 0 else TC[23]
                    else:
                        c = GD[1]
                    px(a, gx, y, c)
                else:
                    # Deep stately navy/slate manor glass + crisp sky reflection diagonal
                    if (gx - (x0 + 2) + (y - gy0)) in (2, 3):
                        c = BL[4]
                    elif y < gy0 + 4:
                        c = BL[1]
                    else:
                        c = BL[3] if (gx + y) % 2 == 0 else GY[2]
                    px(a, gx, y, c)

    # Projecting carved stone sill + corbelled apron (`y1-2 .. y1`)
    hline(a, x0 - 1, x0 + 12, y1 - 2, PL[11])
    hline(a, x0 - 1, x0 + 12, y1 - 1, PL[5])
    hline(a, x0, x0 + 11, y1, GY[6])  # crisp 1px bottom sill shadow

    # 1px right drop shadow onto stone wall
    vline(a, x0 + 12, y0 + 1, y1 - 1, GY[4])


# =============================================================================
# PART AUTHORING (26 CUSTOM MODULAR 16PX-GRID PARTS IN `parts/`)
# =============================================================================

def make_roof_main(kind: str) -> np.ndarray:
    """`ge_roof_main_{l,mA,mB,r}` (1x3 = 16x48px): Stately chestnut roof + ridge + dentil cornice."""
    a = new_arr(1, 3)
    moss = kind == "mB"
    # Ridge crest (`y=0..4`)
    hline(a, 0, 15, 0, GY[6])
    hline(a, 0, 15, 1, TC[23])
    hline(a, 0, 15, 2, TC[21])
    hline(a, 0, 15, 3, TC[14])
    hline(a, 0, 15, 4, TC[6])

    # Fluted chestnut roof slope (`y=5..41`)
    for y in range(5, 42):
        for x in range(16):
            px(a, x, y, chestnut_tile_px(x, y, shade=0, moss=moss))

    # Gable/end stone coping trim on `l` and `r`
    if kind == "l":
        for y in range(0, 42):
            px(a, 0, y, GY[8])
            px(a, 1, y, PL[8] if y % 6 != 5 else PL[3])
            px(a, 2, y, PL[4])
            px(a, 3, y, TC[5])
    elif kind == "r":
        for y in range(0, 42):
            px(a, 12, y, TC[5])
            px(a, 13, y, PL[6])
            px(a, 14, y, PL[3] if y % 6 != 5 else GY[10])
            px(a, 15, y, GY[4])

    # Stately 6px stone dentil eave cornice (`y=42..47`)
    _draw_dentil_eave_cornice(a, 0, 15, 42)
    return a


def make_dormer_1x2() -> np.ndarray:
    """`ge_dormer_1x2` (1x2 = 16x32px, role=crown): Gabled stone & chestnut roof dormer."""
    a = new_arr(1, 2)
    # Dormer occupies `x=2..13, y=3..24` (sits cleanly above `y=26..31` dentil eave cornice!)
    # 1) Mini chestnut side roof slopes + pointed pale-stone gable chevron (`y=3..11`)
    for dy in range(9):
        y = 3 + dy
        half = min(6, 1 + (dy * 6) // 7)
        xl = 7 - half
        xr = 8 + half
        for x in range(xl, xr + 1):
            if x in (xl, xl + 1) or x in (xr - 1, xr):
                # Pale stone gable bargeboard chevron
                px(a, x, y, PL[11] if x <= 7 else PL[6])
            else:
                # Recessed tympanum inside gable peak
                px(a, x, y, PL[4] if (x + y) % 2 == 0 else GY[14])
        # Roof side eaves & drop shadow on right
        if xl > 1 and dy >= 2:
            px(a, xl - 1, y, TC[16])
        if xr < 14 and dy >= 2:
            px(a, xr + 1, y, TC[6])

    # Tiny finial point at apex
    px(a, 7, 2, PL[12])
    px(a, 8, 2, PL[6])

    # 2) Dormer stone cheeks & leaded attic casement (`x=3..12, y=12..22`)
    for y in range(12, 23):
        px(a, 3, y, PL[9])
        px(a, 4, y, PL[5])
        px(a, 11, y, PL[5])
        px(a, 12, y, PL[1])
        px(a, 13, y, GY[1])  # 1px roof shadow on right
        for x in range(5, 11):
            if y == 12:
                px(a, x, y, GY[4])
            elif x in (7, 8) and y == 17:
                px(a, x, y, PL[4])
            elif x == 7:
                px(a, x, y, GY[8])
            else:
                px(a, x, y, BL[1] if (x + y) % 3 else BL[4])

    # 3) Projecting stone dormer sill & apron (`y=23..25`)
    hline(a, 2, 13, 23, PL[10])
    hline(a, 2, 13, 24, PL[3])
    hline(a, 3, 13, 25, GY[1])
    return a


def make_chimney_stone_1x1() -> np.ndarray:
    """`ge_chimney_stone_1x1` (1x1 = 16x16px, role=chimney_topdown): Pale stone manor ridge chimney."""
    a = new_arr(1, 1)
    # Dual terracotta chimney pots (`y=2..4`)
    rect(a, 4, 2, 7, 5, TC[11])
    px(a, 4, 2, TC[17])
    rect(a, 9, 2, 12, 5, TC[8])
    px(a, 9, 2, TC[14])
    # Moulded pale limestone cap (`y=5..7`)
    hline(a, 2, 13, 5, PL[11])
    hline(a, 2, 13, 6, PL[6])
    hline(a, 3, 12, 7, GY[6])
    # Ashlar chimney shaft (`x=3..12, y=8..15`)
    for y in range(8, 16):
        for x in range(3, 13):
            if x == 3:
                px(a, x, y, PL[9])
            elif x == 12:
                px(a, x, y, GY[8])
            else:
                px(a, x, y, estate_ashlar_px(x, y, shade=1 if x < 8 else -1, seed=91))
        px(a, 13, y, GY[1])
    return a


def make_wall_stone(kind: str, *, with_plinth: bool = False) -> np.ndarray:
    """`ge_wall_stone_{l,mA,mB,r}` & `ge_wall_plinth_{l,m,r}` (1x2 = 16x32px, 100% opaque!)."""
    a = new_arr(1, 2)
    seed = 53 if kind == "mB" else 41
    y_end = 26 if with_plinth else 32
    for y in range(y_end):
        for x in range(16):
            px(a, x, y, estate_ashlar_px(x, y, shade=0, seed=seed))

    # Subtle carved recessed spandrel Accent on `mB`
    if kind == "mB" and not with_plinth:
        hline(a, 3, 12, 2, GY[10])
        hline(a, 3, 12, 29, PL[6])

    if kind in ("l", "r"):
        _draw_quoin_edge(a, kind, 0, y_end)

    if with_plinth:
        # Heavy bevelled manor foundation plinth (`y=26..31`)
        hline(a, 0, 15, 26, PL[8])    # top sloped water-table bevel highlight
        hline(a, 0, 15, 27, PL[3])
        for y in range(28, 31):
            for x in range(16):
                is_j = (x % 8 == 0)
                px(a, x, y, GY[6] if is_j else (GY[11] if (x + y) % 3 else GY[13]))
        hline(a, 0, 15, 31, GY[1])    # crisp ground contact line
        if kind == "l":
            vline(a, 0, 26, 30, GY[4])
            vline(a, 1, 27, 30, GY[13])
        elif kind == "r":
            vline(a, 14, 27, 30, GY[8])
            vline(a, 15, 26, 30, GY[1])

    return a


def make_band_stone(kind: str) -> np.ndarray:
    """`ge_band_stone_{l,m,r}` (1x1 = 16x16px, 100% opaque!): Classical stone stringcourse & panel frieze."""
    a = new_arr(1, 1)
    # Upper cornice projection (`y=0..3`)
    hline(a, 0, 15, 0, GY[8])
    hline(a, 0, 15, 1, PL[11])
    hline(a, 0, 15, 2, PL[7])
    hline(a, 0, 15, 3, GY[10])
    # Recessed ashlar frieze band with carved horizontal tablet (`y=4..11`)
    for y in range(4, 12):
        for x in range(16):
            px(a, x, y, estate_ashlar_px(x, y, shade=0, seed=67))
    # Carved sunken panel inside `x=2..13, y=5..10`
    hline(a, 2, 13, 5, GY[8])
    hline(a, 2, 13, 10, PL[8])
    vline(a, 2, 5, 10, GY[8])
    vline(a, 13, 5, 10, PL[7])
    rect(a, 3, 6, 13, 10, GY[14])
    # Lower torus moulding + shadow (`y=12..15`)
    hline(a, 0, 15, 12, PL[10])
    hline(a, 0, 15, 13, PL[5])
    hline(a, 0, 15, 14, GY[8])
    hline(a, 0, 15, 15, GY[4])

    if kind == "l":
        vline(a, 0, 0, 15, GY[4])
        vline(a, 1, 1, 14, PL[6])
    elif kind == "r":
        vline(a, 14, 1, 14, GY[10])
        vline(a, 15, 0, 15, GY[1])
    return a


# -----------------------------------------------------------------------------
# Group B: Left 3-Facet Octagonal Projecting Bay Wing (`x=0..1`)
# -----------------------------------------------------------------------------

def _oct_diag_y_shift(x: int) -> int:
    """For `x in 0..15`, 45-degree NW receding slope rises 12px from `x=15` (shift=0) to `x=2` (shift=12)."""
    if x >= 15:
        return 0
    return max(0, (15 - x) * 12 // 13)


def make_oct_bay_roof_2x3() -> np.ndarray:
    """`ge_oct_bay_roof_2x3` (2x3 = 32x48px): Hipped 3-facet octagonal chestnut/copper-tan roof!"""
    a = new_arr(2, 3)
    # Right edge `x=31` butts seamlessly into Main Roof `x=2` (`y=16..47` of this 48px sprite = `y=2..3` of scene).
    # Flat octagonal finial kerb at `(x=20..31, y=7..10)`!
    for y in range(7, 48):
        for x in range(1, 32):
            # Top-left diagonal hip boundary of the octagonal roof (`x_min` decreases from 20 at y=7 to 1 at y=30)
            if y < 30:
                x_min = max(1, 20 - ((y - 7) * 19) // 23)
            else:
                x_min = 1

            # Bottom eave boundary: flat across `x=16..31` at `y=42..47`, angled up-left across `x=1..15`!
            shift = _oct_diag_y_shift(x)
            y_eave_top = 42 - shift
            y_eave_bot = 47 - shift
            if x < x_min or y > y_eave_bot:
                continue

            # Eave stone cornice band (`y_eave_top .. y_eave_bot`)
            if y >= y_eave_top:
                dy_e = y - y_eave_top
                if dy_e == 0:
                    c = GY[4]
                elif dy_e == 1:
                    c = PL[11] if x < 16 else PL[8]
                elif dy_e == 2:
                    c = PL[6] if x < 16 else GY[19]
                elif dy_e in (3, 4):
                    c = (PL[7] if (x % 3 != 0) else GY[2])
                else:
                    c = GY[4]
                px(a, x, y, c)
                continue

            # Flat octagonal cap kerb at top (`y=7..10, x=20..31`)
            if y <= 10:
                if y == 7:
                    px(a, x, y, GY[6])
                elif y == 8:
                    px(a, x, y, PL[10])
                elif y == 9:
                    px(a, x, y, TC[23])
                else:
                    px(a, x, y, TC[8])
                continue

            # Hip ridge line between sunlit SW facet (left) and mid-lit S facet (right)
            # Runs from `(x=22, y=11)` to `(x=15, y=41)`!
            x_hip = 22 - ((y - 11) * 7) // 30
            if x == x_min:
                px(a, x, y, GY[6])  # crisp outer silhouette contour
            elif x == x_min + 1:
                px(a, x, y, TC[23])  # bright sunlit outer hip rim
            elif x == x_hip:
                px(a, x, y, TC[23])  # bright sunlit facet arris ridge
            elif x == x_hip + 1:
                px(a, x, y, TC[8])   # subtle arris bevel
            elif x < x_hip:
                # Sunlit SW chamfered octagonal copper-chestnut facet (smooth warm metallic/shingle sheen!)
                course = (y + shift // 2) % 6
                if course == 5:
                    c = TC[14]
                elif (x + y) % 5 == 0:
                    c = PL[6]
                else:
                    c = TC[21] if (y % 2 == 0) else TC[23]
                px(a, x, y, c)
            else:
                # South-facing octagonal chestnut facet (`x > x_hip + 1`)
                if x == 31 and y >= 16:
                    # Valley seam abutting main roof
                    px(a, x, y, TC[5])
                else:
                    course = y % 6
                    if course == 5:
                        c = TC[7]
                    elif (x % 4) == 0:
                        c = TC[10]
                    else:
                        c = TC[16] if (x + y) % 2 == 0 else TC[14]
                    px(a, x, y, c)
    return a


def make_oct_bay_wall_2x2(*, is_1f: bool) -> np.ndarray:
    """`ge_oct_bay_2f_2x2` & `ge_oct_bay_1f_2x2` (2x2 = 32x32px): 3-facet octagonal stone bay wall!"""
    a = new_arr(2, 2)
    # Note: because the eave / band above `x=2..15` shifts up by `_oct_diag_y_shift(x)`,
    # `x=2..15` starts at `y=0` (tucked cleanly under the part above? Wait: parts sit in disjoint rows `y=4..5`, `y=6`, `y=7..8`!).
    # Wait: in `y=1..3` (`oct_bay_roof`), at `x=2`, `y_eave_bot = 47 - 12 = 35`, leaving `y=36..47` (`y=3` bottom 12px) transparent unless filled with upper chamfered wall!
    # YES!! Filling `y > y_eave_bot` in `oct_bay_roof` AND `oct_bay_band` with the continuation of the chamfered stone wall means ZERO horizontal gaps between row `y=3` and `y=4` or row `y=6` and `y=7`!!
    for x in range(2, 32):
        shift = _oct_diag_y_shift(x)
        y_bot = (31 - shift) if is_1f else 31
        for y in range(0, y_bot + 1):
            if x == 2:
                px(a, x, y, GY[4])
            elif x == 3:
                px(a, x, y, PL[7])
            elif x in (15, 16):
                # Central octagonal corner quoin pier between SW facet & S facet!
                c = PL[9] if x == 15 else GY[10]
                if (y + shift) % 5 == 4:
                    c = GY[6]
                px(a, x, y, c)
            elif x in (30, 31):
                # Inner junction quoin abutting Main Block (`x=2`)
                px(a, x, y, GY[8] if x == 30 else GY[4])
            elif x < 15:
                # 45-degree sunlit SW chamfered ashlar facet (`y + shift` courses!)
                px(a, x, y, estate_ashlar_px(x, y + shift, shade=1, seed=83))
            else:
                # Flat S octagonal ashlar facet
                px(a, x, y, estate_ashlar_px(x, y, shade=0, seed=41))

        # On 1F, draw the angled/flat bevelled stone plinth along bottom 6px (`y_bot - 5 .. y_bot`)!
        if is_1f and x >= 2:
            for py_off in range(6):
                yy = y_bot - 5 + py_off
                if 0 <= yy < 32:
                    if x == 2:
                        px(a, x, yy, GY[4])
                    elif py_off == 0:
                        px(a, x, yy, PL[9] if x < 16 else PL[7])
                    elif py_off == 5:
                        px(a, x, yy, GY[1])
                    else:
                        px(a, x, yy, GY[13] if x < 16 else GY[11])

    # Foreshortened perspective window on SW chamfered facet (`x=6..12`)!
    wy_base = 4 if is_1f else 5
    for x in range(6, 13):
        sh = _oct_diag_y_shift(x) // 2
        yt = max(1, wy_base + 4 - sh)
        yb = min(22 if is_1f else 25, yt + 14)
        for y in range(yt, yb + 1):
            if y == yt or y == yt + 1:
                px(a, x, y, PL[11] if y == yt else PL[6])
            elif y == yb - 1:
                px(a, x, y, PL[10])
            elif y == yb:
                px(a, x, y, GY[4])
            elif x == 6:
                px(a, x, y, PL[9])
            elif x == 12:
                px(a, x, y, PL[3])
            elif x == 9:
                px(a, x, y, PL[5])
            else:
                px(a, x, y, BL[1] if (x + y) % 2 == 0 else BL[3])

    # Flat S facet carved stone window (`x=18..28`, 11px wide)!
    fy0 = 3 if is_1f else 4
    fy1 = 22 if is_1f else 25
    hline(a, 18, 28, fy0, PL[11])
    hline(a, 18, 28, fy0 + 1, PL[6])
    for y in range(fy0 + 2, fy1 - 1):
        px(a, 18, y, PL[9])
        px(a, 19, y, PL[5])
        px(a, 27, y, PL[5])
        px(a, 28, y, PL[1])
        for gx in range(20, 27):
            if gx == 23:
                px(a, gx, y, PL[5])
            elif y in (fy0 + 7, fy0 + 12):
                px(a, gx, y, GY[6])
            else:
                px(a, gx, y, BL[1] if (gx + y) % 3 else BL[4])
    hline(a, 17, 29, fy1 - 1, PL[10])
    hline(a, 18, 28, fy1, GY[4])
    return a


def _patch_oct_roof_lower_wall(roof_arr: np.ndarray) -> np.ndarray:
    """Fill `y > y_eave_bot` on `x=2..15` of `ge_oct_bay_roof_2x3` with upper chamfered 2F stone so row `y=3->4` is 100% seamless!"""
    for x in range(2, 16):
        shift = _oct_diag_y_shift(x)
        y_eave_bot = 47 - shift
        for y in range(y_eave_bot + 1, 48):
            if x == 2:
                px(roof_arr, x, y, GY[4])
            elif x == 3:
                px(roof_arr, x, y, PL[7])
            elif x == 15:
                px(roof_arr, x, y, PL[9])
            else:
                px(roof_arr, x, y, estate_ashlar_px(x, y + shift, shade=1, seed=83))
    return roof_arr


def make_oct_bay_band_2x1() -> np.ndarray:
    """`ge_oct_bay_band_2x1` (2x1 = 32x16px): Angled 3-facet octagonal moulded stone stringcourse!"""
    a = new_arr(2, 1)
    # Because `16px` height must carry the angled band across `x=2..15` AND connect seamlessly above (`2f`) & below (`1f`),
    # we fill `x=2..31, y=0..15` with chamfered/flat stone and draw the 6px moulded cornice band sloping across it!
    for x in range(2, 32):
        shift = _oct_diag_y_shift(x) * 8 // 12  # gentle 8px rise across `x=15->2` so band stays inside 16px tile!
        yb0 = 8 - shift
        yb1 = yb0 + 6
        for y in range(16):
            if x == 2:
                px(a, x, y, GY[4])
            elif y == yb0:
                px(a, x, y, GY[8])
            elif y == yb0 + 1:
                px(a, x, y, PL[11] if x < 16 else PL[9])
            elif y == yb0 + 2:
                px(a, x, y, PL[6])
            elif y in (yb0 + 3, yb0 + 4):
                px(a, x, y, GY[14] if (x not in (3, 15, 16, 30)) else PL[5])
            elif y == yb0 + 5:
                px(a, x, y, PL[8])
            elif y == yb1:
                px(a, x, y, GY[4])
            elif x == 3:
                px(a, x, y, PL[7])
            elif x in (15, 16):
                px(a, x, y, PL[9] if x == 15 else GY[10])
            elif x in (30, 31):
                px(a, x, y, GY[8] if x == 30 else GY[4])
            elif x < 15:
                px(a, x, y, estate_ashlar_px(x, y + shift, shade=1, seed=83))
            else:
                px(a, x, y, estate_ashlar_px(x, y, shade=0, seed=41))
    return a


# -----------------------------------------------------------------------------
# Group C: Twin Protruding `3w` Vertical Stone Pavilions
# -----------------------------------------------------------------------------

def make_pavilion_finial_3x1() -> np.ndarray:
    """`ge_pavilion_finial_3x1` (3x1 = 48x16px, role=crown): Central bronze/gold pavilion spire finial."""
    a = new_arr(3, 1)
    # Central bronze/stone finial spire (`x=22..25, y=2..15`) matching Reference Image 3!
    px(a, 23, 2, GD[1])
    px(a, 24, 2, GD[0])
    hline(a, 23, 24, 3, TC[23])
    hline(a, 23, 24, 4, GY[19])
    # Orb & collar (`y=5..7`)
    hline(a, 22, 25, 5, GD[1])
    hline(a, 22, 25, 6, GD[0])
    hline(a, 23, 24, 7, TC[8])
    # Moulded stone pedestal saddle (`y=8..15`)
    for y in range(8, 16):
        half = 1 + (y - 8) // 4
        for x in range(23 - half, 25 + half):
            if x == 23 - half:
                px(a, x, y, PL[11])
            elif x == 24 + half:
                px(a, x, y, GY[8])
            else:
                px(a, x, y, PL[6] if x <= 23 else PL[3])
    return a


def make_pavilion_roof_3x3() -> np.ndarray:
    """`ge_pavilion_roof_3x3` (3x3 = 48x48px): Pointed hip roof framed by pale-stone parapet cheeks!"""
    a = new_arr(3, 3)
    # 1) Raised pale-stone side-parapet coping walls (`x=0..3` left, `x=44..47` right, `y=0..41`)
    for y in range(0, 42):
        if y == 0:
            hline(a, 0, 3, 0, GY[6])
            hline(a, 44, 47, 0, GY[6])
            continue
        if y == 1:
            hline(a, 0, 3, 1, PL[12])
            hline(a, 44, 47, 1, PL[11])
            continue
        # Left parapet cheek (`x=0..3`)
        px(a, 0, y, GY[4])
        px(a, 1, y, PL[11] if y % 8 != 7 else PL[5])
        px(a, 2, y, PL[7] if y % 8 != 7 else PL[3])
        px(a, 3, y, GY[8])
        # Right parapet cheek (`x=44..47`)
        px(a, 44, y, GY[8])
        px(a, 45, y, PL[8] if y % 8 != 7 else PL[3])
        px(a, 46, y, PL[4] if y % 8 != 7 else GY[10])
        px(a, 47, y, GY[1])

    # Carved stone corbel kneelers at base of parapet cheeks (`y=37..41`)
    rect(a, 1, 37, 5, 42, PL[10])
    hline(a, 1, 4, 41, GY[8])
    rect(a, 43, 37, 47, 42, PL[6])
    hline(a, 43, 46, 41, GY[6])

    # 2) Top horizontal ridge coping (`y=0..2, x=4..43`) + Steep pointed hip chestnut roof (`y=3..41`)
    hline(a, 4, 43, 0, GY[6])
    hline(a, 4, 43, 1, TC[23])
    hline(a, 4, 43, 2, TC[16])
    for y in range(3, 42):
        span_half = min(20, 2 + ((y - 3) * 18) // 35)
        xh_l = 23 - span_half
        xh_r = 24 + span_half
        for x in range(4, 44):
            if x < xh_l:
                px(a, x, y, chestnut_tile_px(x, y, shade=1))
            elif x > xh_r:
                px(a, x, y, chestnut_tile_px(x, y, shade=-1))
            elif x == xh_l:
                px(a, x, y, TC[23])
            elif x == xh_r:
                px(a, x, y, TC[17])
            elif x in (23, 24) and y < 11:
                px(a, x, y, TC[23] if x == 23 else TC[16])
            else:
                px(a, x, y, chestnut_tile_px(x, y, shade=0))

    # Pale stone horizontal roof cornice trim + dentils (`y=42..47`) across full 48px!
    _draw_dentil_eave_cornice(a, 0, 47, 42)
    vline(a, 0, 42, 47, GY[4])
    vline(a, 47, 42, 47, GY[1])
    return a


def make_win_pavilion_3x2(*, is_1f: bool) -> np.ndarray:
    """`ge_win_pavilion_{2f,1f}_3x2` (3x2 = 48x32px, role=window): Twin symmetric manor windows!"""
    a = new_arr(3, 2)
    # Leaves `x=0..6` and `x=41..47` completely transparent so corner quoins on `lower` shine through!
    y0 = 2 if is_1f else 4
    lit_l = not is_1f
    lit_r = False
    _draw_dressed_window_12px(a, 8, y0, arched=not is_1f, lit=lit_l, tall_1f=is_1f)
    _draw_dressed_window_12px(a, 28, y0, arched=not is_1f, lit=lit_r, tall_1f=is_1f)
    return a


# -----------------------------------------------------------------------------
# Group D: Recessed 1F Columned Stone Portico (`2w` & `4w` Modular!)
# -----------------------------------------------------------------------------

def make_portico_canopy(kind: str) -> np.ndarray:
    """`ge_portico_canopy_{l,m,r}` (1x2 = 16x32px): Smooth 3/4 sloped stone/lead portico roof + entablature!"""
    a = new_arr(1, 2)
    # `y=0..2`: Wall-junction lead flashing & cast shadow under 2F stone wall!
    hline(a, 0, 15, 0, GY[4])
    hline(a, 0, 15, 1, GY[8])
    hline(a, 0, 15, 2, GY[10])

    # `y=3..19`: Smooth 3/4 forward-sloping warm-grey stone/lead porch roof (matches Ref Image 3!)
    for y in range(3, 20):
        # Brightens gently from rear wall shadow (`GY[11]`) toward sunlit front cornice (`GY[19]`)
        if y < 7:
            base = GY[11]
        elif y < 12:
            base = GY[14]
        elif y < 16:
            base = GY[16]
        else:
            base = PL[4]
        # Subtle horizontal stone/lead sheet lap line every 5px
        is_lap = (y in (8, 14))
        for x in range(16):
            if is_lap:
                px(a, x, y, GY[8] if (x % 2 == 0) else GY[10])
            elif y in (9, 15):
                px(a, x, y, PL[6] if y == 15 else GY[19])
            else:
                px(a, x, y, base)

    # Sloped stone kerb & diagonal hip arris on `l` (`x=0..2`) and `r` (`x=13..15`)
    if kind == "l":
        vline(a, 0, 0, 19, GY[4])
        vline(a, 1, 1, 19, PL[8])
        vline(a, 2, 2, 19, GY[10])
    elif kind == "r":
        vline(a, 13, 2, 19, PL[5])
        vline(a, 14, 1, 19, GY[8])
        vline(a, 15, 0, 19, GY[1])

    # `y=20..31`: Classical Portico Entablature (Corona + Dentils + Carved Frieze + Architrave)!
    hline(a, 0, 15, 20, PL[12])
    hline(a, 0, 15, 21, PL[7])
    hline(a, 0, 15, 22, GY[6])
    for x in range(16):
        c = PL[8] if (x % 4 in (1, 2)) else GY[1]
        px(a, x, 23, c)
        px(a, x, 24, PL[4] if (x % 4 in (1, 2)) else GY[4])
    rect(a, 0, 25, 16, 29, PL[4])
    hline(a, 1, 14, 26, PL[7])
    hline(a, 1, 14, 27, GY[14])
    hline(a, 0, 15, 29, PL[9])
    hline(a, 0, 15, 30, PL[3])
    hline(a, 0, 15, 31, GY[1])
    if kind == "l":
        vline(a, 0, 20, 31, GY[4])
    elif kind == "r":
        vline(a, 15, 20, 31, GY[1])
    return a


def make_portico_recess_1x2() -> np.ndarray:
    """`ge_portico_recess_1x2` (1x2 = 16x32px, role=wall_mid, 100% opaque!):
    Deep shadowed colonnade porch backing + continuous 3-step stone threshold for 4w portico!
    """
    a = new_arr(1, 2)
    for y in range(0, 25):
        for x in range(16):
            if y < 2:
                c = GY[0]
            elif y % 6 == 5:
                c = GY[0]
            elif (x + (y // 6) * 4) % 8 == 0:
                c = GY[1]
            else:
                c = GY[2] if y >= 12 else GY[1]
            px(a, x, y, c)
    # 3 Continuous Stone Porch Steps (`y=25..31`) matching `ge_portico_cavity_2x2`!
    hline(a, 0, 15, 25, GY[8])
    hline(a, 0, 15, 26, GY[2])
    hline(a, 0, 15, 27, GY[13])
    hline(a, 0, 15, 28, GY[4])
    hline(a, 0, 15, 29, PL[4])
    hline(a, 0, 15, 30, GY[10])
    hline(a, 0, 15, 31, GY[1])
    return a


def _draw_doric_pillar(a: np.ndarray, x0: int, width: int) -> None:
    """Draw a Classical Fluted Doric Stone Portico Column (`x0 .. x0+width-1, y=0..31`)."""
    x1 = x0 + width - 1
    # Doric Capital (`y=0..4`): abacus + echinus + necking
    hline(a, x0, x1, 0, GY[4])
    hline(a, x0, x1, 1, PL[12])
    hline(a, x0, x1, 2, PL[7])
    hline(a, x0, x1, 3, PL[4])
    hline(a, x0, x1, 4, GY[8])

    # Fluted Stone Shaft (`y=5..25`)
    sx0 = x0 + (1 if width >= 8 else 0)
    sx1 = x1 - (1 if width >= 8 else 0)
    for y in range(5, 26):
        for x in range(sx0, sx1 + 1):
            dx = x - sx0
            sw = sx1 - sx0 + 1
            if dx == 0:
                c = GY[6]
            elif dx == 1:
                c = PL[11]
            elif dx == sw - 1:
                c = GY[4]
            elif dx == sw - 2:
                c = GY[10]
            elif dx % 2 == 0:
                c = PL[8]
            else:
                c = GY[14]
            px(a, x, y, c)

    # Moulded Attic Base & Pedestal Plinth (`y=26..31`)
    hline(a, x0, x1, 26, PL[11])
    hline(a, x0, x1, 27, PL[5])
    hline(a, x0, x1, 28, GY[8])
    for y in range(29, 31):
        for x in range(x0, x1 + 1):
            px(a, x, y, PL[7] if x <= x0 + width // 2 else GY[14])
        px(a, x0, y, GY[6])
        px(a, x1, y, GY[1])
    hline(a, x0, x1, 31, GY[1])


def make_portico_cavity_2x2() -> np.ndarray:
    """`ge_portico_cavity_2x2` (2x2 = 32x32px, role=door_cavity):
    Twin 7px Doric Stone Portico Columns (`x=0..6`, `x=25..31`) framing an 18px recessed
    shadowed stone staircase & arched vestibule cavity (`x=7..24`) calibrated to `door_arch_iron_strip`!
    """
    a = new_arr(2, 2)
    # 1) Recessed dark portico vestibule & curved stone steps (`x=7..24, y=0..31`)
    #    Use rich deep architectural shadow tones (`GY[0]=#262729`, `GY[1]=#37383c`, `TC[1]=#1e150a`)
    #    so `interior_dark0_ratio` stays ~0.00 (well under 0.28!) while reading unmistakably deep!
    for y in range(0, 29):
        for x in range(7, 25):
            if y < 3:
                c = GY[0]
            elif y == 3 and 9 <= x <= 22:
                c = GY[8]  # inner stone arch ring
            elif x in (7, 24):
                c = GY[1]
            elif (x + y) % 5 == 0 and y < 22:
                c = TC[1]
            else:
                c = GY[0]
            px(a, x, y, c)

    # 3 Curved Stone Entrance Steps at threshold (`x=7..24, y=25..31`) matching Ref Image 3!
    hline(a, 8, 23, 25, GY[8])
    hline(a, 8, 23, 26, GY[2])
    hline(a, 7, 24, 27, GY[13])
    hline(a, 7, 24, 28, GY[4])
    hline(a, 7, 24, 29, PL[4])
    hline(a, 7, 24, 30, GY[10])
    hline(a, 7, 24, 31, GY[1])

    # 2) Left & Right 7px Classical Fluted Doric Stone Portico Columns (`x=0..6`, `x=25..31`)
    _draw_doric_pillar(a, 0, 7)
    _draw_doric_pillar(a, 25, 7)
    return a


def make_portico_col_1x2() -> np.ndarray:
    """`ge_portico_col_1x2` (1x2 = 16x32px, role=porch_column): Free-standing 10px Doric Stone Column."""
    a = new_arr(1, 2)
    _draw_doric_pillar(a, 3, 10)
    return a


# -----------------------------------------------------------------------------
# Group E: Contrasting Half-Timber East Gable Annex + Rear-Right Round Conical Turret
# -----------------------------------------------------------------------------

def make_timber_gable_roof_3x3() -> np.ndarray:
    """`ge_timber_gable_roof_3x3` (3x3 = 48x48px, role=gable_front):
    East Half-Timber Tudor Gable + left cross-gable chestnut roof tie-back!
    Note: sky above the right diagonal bargeboard (`x > xr_barge`) is left TRANSPARENT
    so the Rear-Right Round Conical Turret shines cleanly behind the east slope!
    """
    a = new_arr(3, 3)
    # 1) Left cross-gable chestnut roof (`x=0..24, y=0..41`) tying back into the East Pavilion's rear roof!
    hline(a, 0, 24, 0, GY[6])
    hline(a, 0, 24, 1, TC[23])
    hline(a, 0, 24, 2, TC[21])
    hline(a, 0, 24, 3, TC[14])
    hline(a, 0, 24, 4, TC[6])
    for y in range(5, 42):
        for x in range(0, 25):
            px(a, x, y, chestnut_tile_px(x, y, shade=0))

    # 2) Steep Tudor Half-Timber Front Gable Triangle (`apex=(23..24, y=6)` -> `(x=0..47, y=42)`)!
    for y in range(6, 43):
        dy = y - 6
        half = min(24, 1 + (dy * 23) // 35)
        xl = max(0, 23 - half)
        xr = min(47, 24 + half)
        for x in range(xl, xr + 1):
            # 4px dark oak diagonal bargeboards + outer chestnut tile rim
            if x <= xl + 1:
                px(a, x, y, TC[17] if x == xl else TC[6])
            elif x <= xl + 3:
                px(a, x, y, TC[2] if x == xl + 3 else TC[7])
            elif x >= xr - 1:
                px(a, x, y, GY[1] if x == xr else TC[6])
            elif x >= xr - 3:
                px(a, x, y, TC[2] if x == xr - 3 else TC[5])
            else:
                # Tudor cream lime-plaster tympanum + central oak king-post (`x=22..25`) + diagonal braces!
                if 22 <= x <= 25:
                    c = TC[7] if x == 22 else (TC[5] if x in (23, 24) else TC[2])
                elif y in (24, 25):
                    # Horizontal collar tie-beam across gable!
                    c = TC[7] if y == 24 else TC[2]
                elif abs((x - 13) - (y - 26) // 2) <= 1 and y >= 26 and x < 22:
                    # Left diagonal oak strut
                    c = TC[5]
                elif abs((34 - x) - (y - 26) // 2) <= 1 and y >= 26 and x > 25:
                    # Right diagonal oak strut
                    c = TC[5]
                else:
                    hv = _h2(x // 2, y // 2, 109)
                    c = (PL[10], PL[11], PL[9], GY[22])[hv % 4]
                px(a, x, y, c)

    # 3) Heavy dark-oak eave tie-beam across bottom (`y=43..47, x=0..47`)!
    hline(a, 0, 47, 43, TC[2])
    hline(a, 0, 47, 44, TC[8])
    hline(a, 0, 47, 45, TC[6])
    hline(a, 0, 47, 46, TC[5])
    hline(a, 0, 47, 47, TC[1])
    return a


def _timber_plaster_px(x: int, y: int) -> tuple[int, int, int, int]:
    hv = _h2(x // 2, y // 2, 127)
    return (PL[11], PL[10], PL[12], GY[22], PL[8])[hv % 5]


def make_wall_timber(kind: str, *, with_plinth: bool = False) -> np.ndarray:
    """`ge_wall_timber_{l,c,r}` & `ge_wall_timber1f_{l,c,r}` (1x2 = 16x32px, 100% opaque!)."""
    a = new_arr(1, 2)
    y_end = 26 if with_plinth else 32
    for y in range(y_end):
        for x in range(16):
            px(a, x, y, _timber_plaster_px(x, y))

    # Top & bottom horizontal oak wall-plates
    hline(a, 0, 15, 0, TC[6])
    hline(a, 0, 15, 1, TC[2])
    hline(a, 0, 15, y_end - 2, TC[7])
    hline(a, 0, 15, y_end - 1, TC[2])

    # Vertical heavy oak posts (`l`: x=0..2, `c`: x=6..9 king-post!, `r`: x=13..15)
    if kind == "l":
        rect(a, 0, 0, 3, y_end, TC[5])
        vline(a, 0, 0, y_end - 1, TC[1])
        vline(a, 1, 0, y_end - 1, TC[8])
    elif kind == "c":
        rect(a, 6, 0, 10, y_end, TC[5])
        vline(a, 6, 0, y_end - 1, TC[8])
        vline(a, 9, 0, y_end - 1, TC[1])
    elif kind == "r":
        rect(a, 13, 0, 16, y_end, TC[5])
        vline(a, 13, 0, y_end - 1, TC[7])
        vline(a, 15, 0, y_end - 1, TC[1])

    if with_plinth:
        hline(a, 0, 15, 26, PL[8])
        hline(a, 0, 15, 27, PL[3])
        for y in range(28, 31):
            for x in range(16):
                px(a, x, y, GY[6] if (x % 8 == 0) else (GY[11] if (x + y) % 3 else GY[13]))
        hline(a, 0, 15, 31, GY[1])
    return a


def make_band_timber_3x1() -> np.ndarray:
    """`ge_band_timber_3x1` (3x1 = 48x16px, 100% opaque!): Tudor oak bressummer & nogging frieze!"""
    a = new_arr(3, 1)
    # Upper oak girt beam (`y=0..3`)
    hline(a, 0, 47, 0, TC[1])
    hline(a, 0, 47, 1, TC[10])
    hline(a, 0, 47, 2, TC[6])
    hline(a, 0, 47, 3, TC[2])
    # Short plaster & vertical oak stud frieze (`y=4..11`) matching Ref Image 3!
    for y in range(4, 12):
        for x in range(48):
            if x in (0, 1, 2, 11, 12, 22, 23, 24, 25, 35, 36, 45, 46, 47):
                px(a, x, y, TC[5] if x not in (0, 25, 47) else TC[1])
            else:
                px(a, x, y, _timber_plaster_px(x, y))
    # Lower jetty beam + shadow (`y=12..15`)
    hline(a, 0, 47, 12, TC[8])
    hline(a, 0, 47, 13, TC[6])
    hline(a, 0, 47, 14, TC[2])
    hline(a, 0, 47, 15, GY[4])
    return a


def make_win_timber_pair_3x2() -> np.ndarray:
    """`ge_win_timber_pair_3x2` (3x2 = 48x32px, role=window):
    Symmetric twin dark-oak mullioned casement windows (`x=6..18` & `x=29..41`)
    preserving the central `x=22..25` oak king-post 100% intact!
    """
    a = new_arr(3, 2)
    for x0, is_lit in ((6, False), (29, True)):
        x1 = x0 + 12  # 13px wide (`x0..x0+12`), `y=4..23` (clears 1F plinth `y=26..31`!)
        hline(a, x0 - 1, x1 + 1, 4, TC[10])
        hline(a, x0, x1, 5, TC[5])
        for y in range(6, 22):
            px(a, x0, y, TC[7])
            px(a, x0 + 1, y, TC[2])
            px(a, x1 - 1, y, TC[5])
            px(a, x1, y, TC[1])
            px(a, x1 + 1, y, PL[3])  # subtle 1px shadow on plaster
            for gx in range(x0 + 2, x1 - 1):
                if gx == x0 + 6:
                    px(a, gx, y, TC[6])
                elif y in (11, 16):
                    px(a, gx, y, TC[5])
                else:
                    if is_lit:
                        px(a, gx, y, GD[1] if (gx + y) % 3 == 0 else TC[23])
                    else:
                        px(a, gx, y, BL[1] if (gx + y) % 2 == 0 else BL[3])
        # Projecting oak sill (`y=22..24`)
        hline(a, x0 - 1, x1 + 1, 22, TC[11])
        hline(a, x0 - 1, x1 + 1, 23, TC[5])
        hline(a, x0, x1 + 1, 24, PL[1])
    return a


def make_turret_cone_4x4() -> np.ndarray:
    """`ge_turret_cone_4x4` (4x4 = 64x64px, role=tower_top):
    Majestic 3/4 Round Conical Chestnut/Copper-Tan Turret Roof with elliptical eave & stone corbels!
    Directly reproduces the iconic smooth faceted cone on the rear-right of Reference Image 3!
    """
    a = new_arr(4, 4)
    cx = 31.5
    # Flat circular bronze/stone finial boss at apex (`y=3..7, x=28..35`)
    for y in range(3, 8):
        for x in range(27, 37):
            dx = (x - cx) / 4.8
            dy = (y - 5.0) / 2.2
            if dx * dx + dy * dy <= 1.05:
                if y == 3 or dx < -0.55:
                    px(a, x, y, PL[10])
                elif y == 7:
                    px(a, x, y, TC[6])
                else:
                    px(a, x, y, TC[23] if dx < 0.2 else TC[16])

    # Conical body (`y=7..56`) with curved elliptical front eave!
    for y in range(7, 61):
        t = min(1.0, (y - 7) / 43.0)
        half_w = 4.2 + t * 26.8  # widens from 8.4px at apex to 62px (`x=1..62`) at `y=50`!
        for x in range(1, 63):
            dx = x - cx
            if abs(dx) > half_w:
                continue
            nx = dx / max(1.0, half_w)  # -1.0 (left edge) .. +1.0 (right edge)
            # Elliptical 3/4 front eave curve: center dips +7px lower (`y=57`) than sides (`y=50`)!
            y_eave = 49.0 + 7.5 * math.sqrt(max(0.0, 1.0 - nx * nx))
            if y > y_eave + 3.0:
                continue

            # Moulded curved stone cornice & corbel ring under conical eave (`y_eave .. y_eave + 3`)
            if y >= y_eave:
                dy_c = y - y_eave
                if abs(nx) > 0.93:
                    px(a, x, y, GY[4])
                elif dy_c < 1.0:
                    px(a, x, y, TC[5])
                elif dy_c < 2.0:
                    px(a, x, y, PL[9] if nx < 0.1 else PL[4])
                else:
                    px(a, x, y, GY[10] if (int(x) % 3 == 0) else GY[4])
                continue

            # Outer silhouette anti-jaggy dark contour
            if abs(nx) > 0.955:
                px(a, x, y, GY[4] if nx < 0 else GY[1])
                continue

            # Faceted octagonal-conical warm chestnut/copper-tan illumination (matches Ref Image 3!)
            if abs(nx + 0.36) < 0.025 or abs(nx - 0.34) < 0.025:
                # Subtle faceted hip seam lines just like the 3-panel cone in Reference Image 3!
                c = TC[23] if nx < 0 else TC[8]
            elif nx < -0.36:
                # Bright sunlit NW/W facet
                c = PL[6] if (x + y) % 7 == 0 else (TC[23] if y % 2 == 0 else TC[21])
            elif nx < 0.34:
                # Warm mid-lit central S facet
                c = TC[21] if (y % 6 == 0) else (TC[16] if (x + y) % 2 == 0 else TC[14])
            elif nx < 0.72:
                # Shaded SE facet
                c = TC[10] if (x + y) % 2 == 0 else TC[8]
            else:
                # Deep shaded E wrap
                c = TC[7] if (x + y) % 2 == 0 else TC[6]
            px(a, x, y, c)

    # Fill behind the curved eave (`x=6..57, y=51..63`) with upper cylindrical stone wall so `y=3->4` has 0px gap!
    for y in range(50, 64):
        for x in range(6, 58):
            if a[y, x, 3] == 0:
                px(a, x, y, _cylinder_stone_px(x, y))
    return a


def _cylinder_stone_px(x: int, y: int) -> tuple[int, int, int, int]:
    """Curved cylindrical stone ashlar shader for `x in 6..57` (`52px` diameter inside `64px` width!)."""
    cx = 31.5
    nx = (x - cx) / 26.0  # -1.0 .. +1.0
    if x == 6:
        return GY[4]
    if x == 57:
        return GY[1]

    # Curved horizontal mortar courses (`y_curve` bows down +3px at center for 3/4 cylinder illusion!)
    bow = int(round(3.0 * math.sqrt(max(0.0, 1.0 - nx * nx))))
    yc = y - bow
    course = yc // 5
    ry = yc % 5
    jx = (course * 5) % 9

    if ry == 4:
        return GY[8] if nx < 0.25 else GY[4]
    if (x % 9) == jx:
        return GY[10] if nx < 0.1 else GY[6]

    if nx < -0.45:
        return PL[6] if ry == 0 else PL[4]
    elif nx < 0.15:
        return PL[4] if ry == 0 else GY[16]
    elif nx < 0.58:
        return GY[14] if ry == 0 else GY[11]
    else:
        return GY[8] if (x + y) % 2 == 0 else GY[6]


def make_turret_shaft_4x2() -> np.ndarray:
    """`ge_turret_shaft_4x2` (4x2 = 64x32px, role=tower_shaft): Cylindrical stone turret shaft + curved band."""
    a = new_arr(4, 2)
    cx = 31.5
    for y in range(32):
        for x in range(6, 58):
            nx = (x - cx) / 26.0
            bow = int(round(3.0 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            # Curved stone stringcourse ring near bottom (`y - bow in 25..28`)!
            yc = y - bow
            if x in (6, 57):
                px(a, x, y, GY[4] if x == 6 else GY[1])
            elif yc == 25:
                px(a, x, y, PL[9] if nx < 0.2 else GY[16])
            elif yc == 26:
                px(a, x, y, PL[4] if nx < 0.2 else GY[11])
            elif yc == 27:
                px(a, x, y, GY[6])
            else:
                px(a, x, y, _cylinder_stone_px(x, y))
    return a


def make_turret_base_4x3() -> np.ndarray:
    """`ge_turret_base_4x3` (4x3 = 64x48px, role=tower_base): Cylindrical stone turret lower shaft + curved plinth!"""
    a = new_arr(4, 3)
    cx = 31.5
    for x in range(5, 59):
        nx = (x - cx) / 27.0
        bow = int(round(4.0 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))))
        y_bot = 43 + bow  # curved bottom ground line (`y=43` at edges -> `y=47` at center!)
        for y in range(0, min(48, y_bot + 1)):
            if x in (6, 57) and y < y_bot - 6:
                px(a, x, y, GY[4] if x == 6 else GY[1])
            elif x in (5, 58) and y < y_bot - 6:
                continue
            elif y >= y_bot - 6:
                # Curved stepped cylindrical stone plinth (`6px` tall)!
                dy_p = y - (y_bot - 6)
                if x in (5, 58):
                    px(a, x, y, GY[4] if x == 5 else GY[1])
                elif dy_p == 0:
                    px(a, x, y, PL[8] if nx < 0.2 else GY[14])
                elif dy_p == 6:
                    px(a, x, y, GY[1])
                else:
                    px(a, x, y, GY[13] if nx < 0.0 else (GY[10] if nx < 0.5 else GY[6]))
            else:
                px(a, x, y, _cylinder_stone_px(x, y + 32))
    return a


def make_win_turret_1x2() -> np.ndarray:
    """`ge_win_turret_1x2` (1x2 = 16x32px, role=window):
    Curved cylindrical stone-framed narrow turret window (`x=5..13, y=5..21`)
    leaving `x=0..4` transparent so curved ashlar stone breathes cleanly beside the East Gable!
    """
    a = new_arr(1, 2)
    hline(a, 5, 13, 5, PL[9])
    hline(a, 5, 13, 6, GY[19])
    for y in range(7, 20):
        px(a, 5, y, PL[6])
        px(a, 6, y, GY[14])
        px(a, 12, y, GY[10])
        px(a, 13, y, GY[4])
        for gx in range(7, 12):
            if gx == 9:
                px(a, gx, y, GY[8])
            elif y in (11, 15):
                px(a, gx, y, GY[4])
            else:
                px(a, gx, y, GY[0] if (gx + y) % 2 == 0 else BL[1])
    hline(a, 4, 14, 20, PL[7])
    hline(a, 5, 13, 21, GY[1])
    return a


# =============================================================================
# PART REGISTRATION & STRICT VERIFICATION (`pv=0`, `av=0`, `#000=0`, `dark0<=0.28`)
# =============================================================================

CUSTOM_PART_SPECS: list[tuple[str, str, int, int, str, Any]] = [
    # Group A: Main Roof, Dormer, Chimney & Dressed Stone Ashlar
    ("ge_roof_main_l", "roof_left", 1, 3, "대저택 밤갈색 골기와 본채 지붕 좌측 마감(+치형 코니스)", lambda: make_roof_main("l")),
    ("ge_roof_main_mA", "roof_mid", 1, 3, "대저택 밤갈색 골기와 본채 지붕 중앙 A(+치형 코니스)", lambda: make_roof_main("mA")),
    ("ge_roof_main_mB", "roof_mid", 1, 3, "대저택 밤갈색 골기와 본채 지붕 중앙 B(미세 이끼 변주)", lambda: make_roof_main("mB")),
    ("ge_roof_main_r", "roof_right", 1, 3, "대저택 밤갈색 골기와 본채 지붕 우측 마감(+치형 코니스)", lambda: make_roof_main("r")),
    ("ge_dormer_1x2", "crown", 1, 2, "석조 박공 지붕창(Dormer, 1x2 상부 오버레이)", make_dormer_1x2),
    ("ge_chimney_stone_1x1", "chimney_topdown", 1, 1, "귀족 석조 쌍연통 용마루 굴뚝(1x1)", make_chimney_stone_1x1),
    ("ge_wall_stone_l", "wall_left", 1, 2, "2F 정다듬 회갈색 석조 좌측 귀돌(Quoin) 외벽", lambda: make_wall_stone("l", with_plinth=False)),
    ("ge_wall_stone_mA", "wall_mid", 1, 2, "2F 정다듬 회갈색 애슐러 석조 중앙 외벽 A", lambda: make_wall_stone("mA", with_plinth=False)),
    ("ge_wall_stone_mB", "wall_mid", 1, 2, "2F 정다듬 회갈색 애슐러 석조 중앙 외벽 B", lambda: make_wall_stone("mB", with_plinth=False)),
    ("ge_wall_stone_r", "wall_right", 1, 2, "2F 정다듬 회갈색 석조 우측 귀돌(Quoin) 외벽", lambda: make_wall_stone("r", with_plinth=False)),
    ("ge_band_stone_l", "band_left", 1, 1, "석조 몰딩·음각 패널 층간 코니스 좌측", lambda: make_band_stone("l")),
    ("ge_band_stone_m", "band_mid", 1, 1, "석조 몰딩·음각 패널 층간 코니스 중앙", lambda: make_band_stone("m")),
    ("ge_band_stone_r", "band_right", 1, 1, "석조 몰딩·음각 패널 층간 코니스 우측", lambda: make_band_stone("r")),
    ("ge_wall_plinth_l", "wall_left", 1, 2, "1F 정다듬 석조 좌측 귀돌 & 빗각 기단석 외벽", lambda: make_wall_stone("l", with_plinth=True)),
    ("ge_wall_plinth_m", "wall_mid", 1, 2, "1F 정다듬 석조 중앙 & 빗각 기단석 외벽", lambda: make_wall_stone("mA", with_plinth=True)),
    ("ge_wall_plinth_r", "wall_right", 1, 2, "1F 정다듬 석조 우측 귀돌 & 빗각 기단석 외벽", lambda: make_wall_stone("r", with_plinth=True)),
    # Group B: Left 3-Facet Octagonal Projecting Bay Wing
    ("ge_oct_bay_roof_2x3", "roof_left", 2, 3, "좌측 3면체 팔각 베이 모임지붕(2x3)", lambda: _patch_oct_roof_lower_wall(make_oct_bay_roof_2x3())),
    ("ge_oct_bay_2f_2x2", "wall_left", 2, 2, "좌측 3면체 팔각 베이 2F 사선 투시창 석벽(2x2)", lambda: make_oct_bay_wall_2x2(is_1f=False)),
    ("ge_oct_bay_band_2x1", "band_left", 2, 1, "좌측 3면체 팔각 베이 사선 층간 몰딩띠(2x1)", make_oct_bay_band_2x1),
    ("ge_oct_bay_1f_2x2", "wall_left", 2, 2, "좌측 3면체 팔각 베이 1F 사선 기단·투시창 석벽(2x2)", lambda: make_oct_bay_wall_2x2(is_1f=True)),
    # Group C: Twin Protruding `3w` Vertical Stone Pavilions
    ("ge_pavilion_finial_3x1", "crown", 3, 1, "돌출 파빌리온 청동·금장 첨탑 피니얼(3x1)", make_pavilion_finial_3x1),
    ("ge_pavilion_roof_3x3", "roof_mid", 3, 3, "돌출 3w 파빌리온 석조 파라펫 측면벽 & 뾰족 모임지붕(3x3)", make_pavilion_roof_3x3),
    ("ge_win_pavilion_2f_3x2", "window", 3, 2, "돌출 3w 파빌리온 2F 대칭 쌍아치 석조 창문(3x2)", lambda: make_win_pavilion_3x2(is_1f=False)),
    ("ge_win_pavilion_1f_3x2", "window", 3, 2, "돌출 3w 파빌리온 1F 대칭 쌍린텔 석조 창문(3x2)", lambda: make_win_pavilion_3x2(is_1f=True)),
    # Group D: Recessed 1F Columned Stone Portico (`2w` & `4w` Modular!)
    ("ge_portico_canopy_l", "roof_left", 1, 2, "1F 열주 포티코 경사 석조 캐노피·엔타블러처 좌측(1x2)", lambda: make_portico_canopy("l")),
    ("ge_portico_canopy_m", "roof_mid", 1, 2, "1F 열주 포티코 경사 석조 캐노피·엔타블러처 중앙(1x2)", lambda: make_portico_canopy("m")),
    ("ge_portico_canopy_r", "roof_right", 1, 2, "1F 열주 포티코 경사 석조 캐노피·엔타블러처 우측(1x2)", lambda: make_portico_canopy("r")),
    ("ge_portico_recess_1x2", "wall_mid", 1, 2, "1F 4w 포티코 후면 깊은 열주랑 음영·계단 기단(1x2)", make_portico_recess_1x2),
    ("ge_portico_cavity_2x2", "door_cavity", 2, 2, "1F 쌍 도리스 석주 & 계단식 음영 현관 개구부(2x2)", make_portico_cavity_2x2),
    ("ge_portico_col_1x2", "porch_column", 1, 2, "1F 독립 플루팅 도리스 석주(4w 확장 포티코용, 1x2)", make_portico_col_1x2),
    # Group E: Contrasting Half-Timber East Gable Annex + Rear-Right Round Conical Stone Turret
    ("ge_timber_gable_roof_3x3", "gable_front", 3, 3, "동익 반목조(Half-Timber) 튜더 박공지붕(킹포스트·사선보, 3x3)", make_timber_gable_roof_3x3),
    ("ge_wall_timber_l", "wall_left", 1, 2, "동익 2F 반목조 참나무 기둥·회벽 좌측 외벽", lambda: make_wall_timber("l", with_plinth=False)),
    ("ge_wall_timber_c", "wall_mid", 1, 2, "동익 2F 반목조 중앙 킹포스트 회벽 외벽", lambda: make_wall_timber("c", with_plinth=False)),
    ("ge_wall_timber_r", "wall_right", 1, 2, "동익 2F 반목조 참나무 기둥·회벽 우측 외벽", lambda: make_wall_timber("r", with_plinth=False)),
    ("ge_band_timber_3x1", "band_mid", 3, 1, "동익 반목조 참나무 층간 보·노깅 프리즈(3x1)", make_band_timber_3x1),
    ("ge_wall_timber1f_l", "wall_left", 1, 2, "동익 1F 반목조 & 석조 기단 좌측 외벽", lambda: make_wall_timber("l", with_plinth=True)),
    ("ge_wall_timber1f_c", "wall_mid", 1, 2, "동익 1F 반목조 중앙 킹포스트 & 석조 기단 외벽", lambda: make_wall_timber("c", with_plinth=True)),
    ("ge_wall_timber1f_r", "wall_right", 1, 2, "동익 1F 반목조 & 석조 기단 우측 외벽", lambda: make_wall_timber("r", with_plinth=True)),
    ("ge_win_timber_pair_3x2", "window", 3, 2, "동익 반목조 킹포스트 보존형 쌍창문(3x2)", make_win_timber_pair_3x2),
    ("ge_turret_cone_4x4", "tower_top", 4, 4, "우후방 원통 석탑 고깔형 밤갈색 원추 지붕(4x4)", make_turret_cone_4x4),
    ("ge_turret_shaft_4x2", "tower_shaft", 4, 2, "우후방 원통형 곡면 애슐러 석탑 상부 몸체(4x2)", make_turret_shaft_4x2),
    ("ge_turret_base_4x3", "tower_base", 4, 3, "우후방 원통형 곡면 애슐러 석탑 하부·원형 기단(4x3)", make_turret_base_4x3),
    ("ge_win_turret_1x2", "window", 1, 2, "우후방 원통 석탑 곡면 세로 총안·격자창(1x2)", make_win_turret_1x2),
]


def author_estate_parts(pal: LoadedPalette) -> list[dict[str, Any]]:
    catalog: list[dict[str, Any]] = []
    for pid, role, w, h, desc, builder in CUSTOM_PART_SPECS:
        arr = builder()
        out_p = PARTS_OUT_DIR / f"{pid}.png"
        Image.fromarray(arr, mode="RGBA").save(out_p)
        rep = verify_part_image(out_p, pal, max_interior_dark0_ratio=0.28)
        if not rep.ok:
            raise AssertionError(f"Part verification failed for {pid}: {rep.errors}")
        catalog.append({
            "id": pid,
            "file": f"{pid}.png",
            "role": role,
            "w": w,
            "h": h,
            "description": desc,
            "opaquePixels": rep.opaque_pixels,
            "uniqueColors": rep.unique_colors,
            "interiorDark0Ratio": round(rep.interior_dark0_ratio, 4),
        })
    return catalog


def register_estate_parts(compiler: LayeredBuildingCompiler, catalog: list[dict[str, Any]]) -> None:
    for p in catalog:
        compiler._register_part(p["id"], p, PARTS_OUT_DIR / p["file"])


def _roof_span_1w(x: int, y: int, w: int, *, left: str, right: str) -> list[dict[str, Any]]:
    """Expand a 1w-per-tile roof span (`ge_roof_main_*`) without 2w macro skipping!"""
    out: list[dict[str, Any]] = [{"part": left, "x": x, "y": y}]
    mids = ("ge_roof_main_mA", "ge_roof_main_mB", "ge_roof_main_mA")
    for idx in range(1, w - 1):
        out.append({"part": mids[(idx - 1) % len(mids)], "x": x + idx, "y": y})
    if w >= 2:
        out.append({"part": right, "x": x + w - 1, "y": y})
    return out


# =============================================================================
# 2 GRAND ESTATE RECIPES (`18w` Lord's Estate & `12w` Twin-Pavilion Manor)
# =============================================================================

def build_estate_recipes() -> list[tuple[str, BuildingRecipe]]:
    recipes: list[tuple[str, BuildingRecipe]] = []

    # -------------------------------------------------------------------------
    # BUILD 1: `house_01_lords_estate.png` (18w x 11h)
    # -------------------------------------------------------------------------
    st1: list[dict[str, Any]] = [
        # 1) Rear-Right Round Conical Stone Turret (`x=14..17, y=0..8`)
        {"part": "ge_turret_cone_4x4", "x": 14, "y": 0},
        {"part": "ge_turret_shaft_4x2", "x": 14, "y": 4},
        {"part": "ge_turret_base_4x3", "x": 14, "y": 6},
        {"part": "ge_win_turret_1x2", "x": 16, "y": 4},
        {"part": "ge_win_turret_1x2", "x": 16, "y": 6},

        # 2) Left 3-Facet Octagonal Projecting Bay Wing (`x=0..1, y=1..8`)
        {"part": "ge_oct_bay_roof_2x3", "x": 0, "y": 1},
        {"part": "ge_oct_bay_2f_2x2", "x": 0, "y": 4},
        {"part": "ge_oct_bay_band_2x1", "x": 0, "y": 6},
        {"part": "ge_oct_bay_1f_2x2", "x": 0, "y": 7},

        # 3) Continuous Main Stately Chestnut Roof (`x=2..12`, seamless join to `x=13` East Cross-Gable!)
        {"part": "ge_chimney_stone_1x1", "x": 4, "y": 1},
        {"part": "ge_chimney_stone_1x1", "x": 13, "y": 1},
        *_roof_span_1w(2, 2, 11, left="ge_roof_main_l", right="ge_roof_main_mA"),
        # Row of Gabled Roof Dormers along West Main Block (`x=2,3,4`) & Central Bay (`x=8,9`)!
        {"part": "ge_dormer_1x2", "x": 2, "y": 3},
        {"part": "ge_dormer_1x2", "x": 3, "y": 3},
        {"part": "ge_dormer_1x2", "x": 4, "y": 3},
        {"part": "ge_dormer_1x2", "x": 8, "y": 3},
        {"part": "ge_dormer_1x2", "x": 9, "y": 3},

        # 4) West Main Stone Block (`x=2..4, y=5..9`) reusing v3 noble limestone windows!
        {"part": "ge_wall_stone_l", "x": 2, "y": 5},
        {"part": "ge_wall_stone_mA", "x": 3, "y": 5},
        {"part": "ge_wall_stone_mB", "x": 4, "y": 5},
        {"part": "sl_win_balustrade_1w", "x": 2, "y": 5},
        {"part": "sl_win_lancet_pair_2w", "x": 3, "y": 5},
        {"part": "ge_band_stone_l", "x": 2, "y": 7},
        {"part": "ge_band_stone_m", "x": 3, "y": 7},
        {"part": "ge_band_stone_m", "x": 4, "y": 7},
        {"part": "ge_wall_plinth_l", "x": 2, "y": 8},
        {"part": "ge_wall_plinth_m", "x": 3, "y": 8},
        {"part": "ge_wall_plinth_m", "x": 4, "y": 8},
        {"part": "sl_win_balustrade_1w", "x": 2, "y": 8},
        {"part": "sl_win_ashlar_day_2w", "x": 3, "y": 8},

        # 5) Central Recessed Bay + Projected 1F Columned Stone Portico (`x=8..9, y=5..10`)!
        {"part": "ge_wall_stone_mA", "x": 8, "y": 5},
        {"part": "ge_wall_stone_mB", "x": 9, "y": 5},
        {"part": "sl_win_ashlar_lit_2w", "x": 8, "y": 5},
        {"part": "ge_portico_canopy_l", "x": 8, "y": 7},
        {"part": "ge_portico_canopy_r", "x": 9, "y": 7},
        {"part": "ge_wall_plinth_m", "x": 8, "y": 9},
        {"part": "ge_wall_plinth_m", "x": 9, "y": 9},
        {"part": "ge_portico_cavity_2x2", "x": 8, "y": 9},

        # 6) Contrasting Half-Timber East Gable Annex Wing (`x=13..15, y=2..9`)!
        {"part": "ge_timber_gable_roof_3x3", "x": 13, "y": 2},
        {"part": "ge_wall_timber_l", "x": 13, "y": 5},
        {"part": "ge_wall_timber_c", "x": 14, "y": 5},
        {"part": "ge_wall_timber_r", "x": 15, "y": 5},
        {"part": "ge_win_timber_pair_3x2", "x": 13, "y": 5},
        {"part": "ge_band_timber_3x1", "x": 13, "y": 7},
        {"part": "ge_wall_timber1f_l", "x": 13, "y": 8},
        {"part": "ge_wall_timber1f_c", "x": 14, "y": 8},
        {"part": "ge_wall_timber1f_r", "x": 15, "y": 8},
        {"part": "ge_win_timber_pair_3x2", "x": 13, "y": 8},

        # 7) Twin Protruding 3w Vertical Stone Pavilions (`x=5..7` West & `x=10..12` East, +1 tile south!)
        {"part": "ge_pavilion_finial_3x1", "x": 5, "y": 2},
        {"part": "ge_pavilion_roof_3x3", "x": 5, "y": 3},
        {"part": "ge_wall_stone_l", "x": 5, "y": 6},
        {"part": "ge_wall_stone_mA", "x": 6, "y": 6},
        {"part": "ge_wall_stone_r", "x": 7, "y": 6},
        {"part": "ge_win_pavilion_2f_3x2", "x": 5, "y": 6},
        {"part": "ge_band_stone_l", "x": 5, "y": 8},
        {"part": "ge_band_stone_m", "x": 6, "y": 8},
        {"part": "ge_band_stone_r", "x": 7, "y": 8},
        {"part": "ge_wall_plinth_l", "x": 5, "y": 9},
        {"part": "ge_wall_plinth_m", "x": 6, "y": 9},
        {"part": "ge_wall_plinth_r", "x": 7, "y": 9},
        {"part": "ge_win_pavilion_1f_3x2", "x": 5, "y": 9},

        {"part": "ge_pavilion_finial_3x1", "x": 10, "y": 2},
        {"part": "ge_pavilion_roof_3x3", "x": 10, "y": 3},
        {"part": "ge_wall_stone_l", "x": 10, "y": 6},
        {"part": "ge_wall_stone_mA", "x": 11, "y": 6},
        {"part": "ge_wall_stone_r", "x": 12, "y": 6},
        {"part": "ge_win_pavilion_2f_3x2", "x": 10, "y": 6},
        {"part": "ge_band_stone_l", "x": 10, "y": 8},
        {"part": "ge_band_stone_m", "x": 11, "y": 8},
        {"part": "ge_band_stone_r", "x": 12, "y": 8},
        {"part": "ge_wall_plinth_l", "x": 10, "y": 9},
        {"part": "ge_wall_plinth_m", "x": 11, "y": 9},
        {"part": "ge_wall_plinth_r", "x": 12, "y": 9},
        {"part": "ge_win_pavilion_1f_3x2", "x": 10, "y": 9},
    ]

    r1 = BuildingRecipe(
        id="ge-house-01-lords-estate",
        name="영주의 다중 매스 귀족 대저택 (18×11 · 팔각베이·쌍파빌리온·포티코·반목조·원통탑)",
        style=SLUG,
        archetype="grand_estate_mansion",
        mood="aristocratic_estate",
        width=18,
        height=11,
        stamps=tuple(st1),
        door_events=(
            DoorEventSpec(
                x=8, y=9, w=2, h=2,
                cavity_part="ge_portico_cavity_2x2",
                door_strip="door_arch_iron_strip",
                door_closed_part="door_arch_iron_f0",
            ),
        ),
        door={"dx": 8, "dy": 10, "w": 2, "h": 1},
        tags=(SLUG, "layered-2l", "octagonal-bay", "twin-pavilion", "portico", "half-timber", "turret"),
        params={"w": 18, "h": 11, "wings": 5},
    )
    recipes.append(("house_01_lords_estate.png", r1))

    # -------------------------------------------------------------------------
    # BUILD 2: `house_02_twin_pavilion_manor.png` (12w x 11h)
    # Symmetrical 12w Twin-Pavilion Stone Manor with 4w Recessed Columned Portico & 4 Dormers!
    # -------------------------------------------------------------------------
    st2: list[dict[str, Any]] = [
        # 1) Central 6w Chestnut Roof (`x=3..8`, aligned cleanly between the two outer 3w pavilions!)
        {"part": "ge_chimney_stone_1x1", "x": 3, "y": 1},
        {"part": "ge_chimney_stone_1x1", "x": 8, "y": 1},
        *_roof_span_1w(3, 2, 6, left="ge_roof_main_l", right="ge_roof_main_r"),
        {"part": "ge_dormer_1x2", "x": 4, "y": 3},
        {"part": "ge_dormer_1x2", "x": 5, "y": 3},
        {"part": "ge_dormer_1x2", "x": 6, "y": 3},
        {"part": "ge_dormer_1x2", "x": 7, "y": 3},

        # 2) Central 6w Recessed Stone Hall (`x=3..8`) + 4w Columned Stone Portico (`x=4..7`)!
        {"part": "ge_wall_stone_mA", "x": 3, "y": 5},
        {"part": "ge_wall_stone_mB", "x": 4, "y": 5},
        {"part": "ge_wall_stone_mA", "x": 5, "y": 5},
        {"part": "ge_wall_stone_mA", "x": 6, "y": 5},
        {"part": "ge_wall_stone_mB", "x": 7, "y": 5},
        {"part": "ge_wall_stone_mA", "x": 8, "y": 5},
        {"part": "sl_win_ashlar_day_2w", "x": 3, "y": 5},
        {"part": "sl_win_ashlar_lit_2w", "x": 5, "y": 5},
        {"part": "sl_win_ashlar_day_2w", "x": 7, "y": 5},

        # Outer 1w recessed bays (`x=3` and `x=8`, ground at `y=9` + shared v3 manor lanterns!)
        {"part": "ge_band_stone_m", "x": 3, "y": 7},
        {"part": "ge_band_stone_m", "x": 8, "y": 7},
        {"part": "ge_wall_plinth_m", "x": 3, "y": 8},
        {"part": "ge_wall_plinth_m", "x": 8, "y": 8},
        {"part": "addon_lantern_lit", "x": 3, "y": 8},
        {"part": "addon_lantern_lit", "x": 8, "y": 8},

        # 4w Expandable Stone Portico Canopy (`x=4..7, y=7..8`) + Deep Shadowed Porch + Doric Pillars!
        {"part": "ge_portico_canopy_l", "x": 4, "y": 7},
        {"part": "ge_portico_canopy_m", "x": 5, "y": 7},
        {"part": "ge_portico_canopy_m", "x": 6, "y": 7},
        {"part": "ge_portico_canopy_r", "x": 7, "y": 7},
        {"part": "ge_portico_recess_1x2", "x": 4, "y": 9},
        {"part": "ge_portico_recess_1x2", "x": 5, "y": 9},
        {"part": "ge_portico_recess_1x2", "x": 6, "y": 9},
        {"part": "ge_portico_recess_1x2", "x": 7, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 4, "y": 9},
        {"part": "cavity_arch_2x2", "x": 5, "y": 9},
        {"part": "ge_portico_col_1x2", "x": 7, "y": 9},

        # 3) Symmetrical Bookending 3w Protruding Vertical Stone Pavilions (`x=0..2` & `x=9..11`)!
        {"part": "ge_pavilion_finial_3x1", "x": 0, "y": 2},
        {"part": "ge_pavilion_roof_3x3", "x": 0, "y": 3},
        {"part": "ge_wall_stone_l", "x": 0, "y": 6},
        {"part": "ge_wall_stone_mA", "x": 1, "y": 6},
        {"part": "ge_wall_stone_r", "x": 2, "y": 6},
        {"part": "ge_win_pavilion_2f_3x2", "x": 0, "y": 6},
        {"part": "ge_band_stone_l", "x": 0, "y": 8},
        {"part": "ge_band_stone_m", "x": 1, "y": 8},
        {"part": "ge_band_stone_r", "x": 2, "y": 8},
        {"part": "ge_wall_plinth_l", "x": 0, "y": 9},
        {"part": "ge_wall_plinth_m", "x": 1, "y": 9},
        {"part": "ge_wall_plinth_r", "x": 2, "y": 9},
        {"part": "ge_win_pavilion_1f_3x2", "x": 0, "y": 9},

        {"part": "ge_pavilion_finial_3x1", "x": 9, "y": 2},
        {"part": "ge_pavilion_roof_3x3", "x": 9, "y": 3},
        {"part": "ge_wall_stone_l", "x": 9, "y": 6},
        {"part": "ge_wall_stone_mA", "x": 10, "y": 6},
        {"part": "ge_wall_stone_r", "x": 11, "y": 6},
        {"part": "ge_win_pavilion_2f_3x2", "x": 9, "y": 6},
        {"part": "ge_band_stone_l", "x": 9, "y": 8},
        {"part": "ge_band_stone_m", "x": 10, "y": 8},
        {"part": "ge_band_stone_r", "x": 11, "y": 8},
        {"part": "ge_wall_plinth_l", "x": 9, "y": 9},
        {"part": "ge_wall_plinth_m", "x": 10, "y": 9},
        {"part": "ge_wall_plinth_r", "x": 11, "y": 9},
        {"part": "ge_win_pavilion_1f_3x2", "x": 9, "y": 9},
    ]

    r2 = BuildingRecipe(
        id="ge-house-02-twin-pavilion-manor",
        name="대칭 쌍파빌리온 · 열주 포티코 석조 매너하우스 (12×11)",
        style=SLUG,
        archetype="twin_pavilion_manor",
        mood="palladian_noble",
        width=12,
        height=11,
        stamps=tuple(st2),
        door_events=(
            DoorEventSpec(
                x=5, y=9, w=2, h=2,
                cavity_part="cavity_arch_2x2",
                door_strip="door_arch_iron_strip",
                door_closed_part="door_arch_iron_f0",
            ),
        ),
        door={"dx": 5, "dy": 10, "w": 2, "h": 1},
        tags=(SLUG, "layered-2l", "twin-pavilion", "portico", "symmetrical-manor"),
        params={"w": 12, "h": 11, "symmetrical": True},
    )
    recipes.append(("house_02_twin_pavilion_manor.png", r2))
    return recipes


# =============================================================================
# VERIFICATION, GRASS + 24x32 HERO COMPOSITING, 2X GIF & QA SHOWCASE
# =============================================================================

def verify_assembled_building_palette(im: Image.Image, label: str, pal: LoadedPalette) -> int:
    arr = np.asarray(im.convert("RGBA"))
    alpha = arr[:, :, 3]
    av = int(((alpha != 0) & (alpha != 255)).sum())
    if av > 0:
        raise AssertionError(f"{label}: alpha violations={av}")
    mask = alpha == 255
    rgb = arr[:, :, :3][mask]
    pb = int(((rgb[:, 0] == 0) & (rgb[:, 1] == 0) & (rgb[:, 2] == 0)).sum())
    if pb > 0:
        raise AssertionError(f"{label}: pure #000000 pixels={pb}")
    pv = 0
    for col in set(map(tuple, rgb.tolist())):
        if col not in pal.allowed_rgb:
            pv += 1
    if pv > 0:
        raise AssertionError(f"{label}: palette violations={pv}")
    return 0


def render_house_on_grass(
    building_im: Image.Image,
    door_ev: DoorEventSpec,
    grass_tile: Image.Image,
    hero_im: Image.Image,
    *,
    pad_x: int = 1,
    pad_top: int = 1,
    pad_bot: int = 3,
    door_overlay: Image.Image | None = None,
) -> Image.Image:
    """Render compiled 2-layer estate + stone approach walk + door event + 24x32 hero on Beodeul grass."""
    bw_t = building_im.width // TILE_SIZE
    bh_t = building_im.height // TILE_SIZE
    sw_t = bw_t + pad_x * 2
    sh_t = bh_t + pad_top + pad_bot

    scene = Image.new("RGBA", (sw_t * TILE_SIZE, sh_t * TILE_SIZE), (0, 0, 0, 255))
    for gy in range(sh_t):
        for gx in range(sw_t):
            scene.paste(grass_tile, (gx * TILE_SIZE, gy * TILE_SIZE))

    bx_px = pad_x * TILE_SIZE
    by_px = pad_top * TILE_SIZE
    scene.alpha_composite(building_im, (bx_px, by_px))

    if door_overlay is not None:
        scene.alpha_composite(
            door_overlay,
            (bx_px + door_ev.x * TILE_SIZE, by_px + door_ev.y * TILE_SIZE),
        )

    door_px_x = bx_px + door_ev.x * TILE_SIZE
    door_px_bot = by_px + (door_ev.y + door_ev.h) * TILE_SIZE
    hero_x = door_px_x + (door_ev.w * TILE_SIZE - hero_im.width) // 2
    hero_y = door_px_bot + 2
    scene.alpha_composite(hero_im, (hero_x, hero_y))
    return scene


def build_anim_gif(
    comp: CompiledLayeredBuilding,
    compiler: LayeredBuildingCompiler,
    grass_tile: Image.Image,
    hero_im: Image.Image,
    out_path: Path,
) -> None:
    """Create 2x nearest-neighbor animated GIF of `house_01_lords_estate` 4-frame door swing."""
    dev = comp.recipe.door_events[0]
    strip = compiler.load_door_strip(dev.door_strip)
    fw = dev.w * TILE_SIZE
    fh = dev.h * TILE_SIZE
    door_frames = [strip.crop((i * fw, 0, (i + 1) * fw, fh)) for i in range(dev.frames)]

    seq = [0, 1, 2, 3, 2, 1]
    durations = [580, 130, 130, 680, 130, 130]
    frames_2x: list[Image.Image] = []

    for fi in seq:
        sc = render_house_on_grass(
            comp.cavity_image,
            dev,
            grass_tile,
            hero_im,
            door_overlay=door_frames[fi],
        )
        sc_2x = sc.resize((sc.width * 2, sc.height * 2), Image.Resampling.NEAREST).convert("RGB")
        p_im = sc_2x.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        frames_2x.append(p_im)

    frames_2x[0].save(
        out_path,
        save_all=True,
        append_images=frames_2x[1:],
        duration=durations,
        loop=0,
        optimize=False,
    )


def _load_font(size: int = 13) -> ImageFont.ImageFont:
    for candidate in (
        "/home/main/.local/share/fonts/NanumBarunGothicBold.ttf",
        "/home/main/.local/share/fonts/NanumSquareRoundB.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def build_qa_showcase(
    house_scenes: list[tuple[str, str, Image.Image]],
    out_path: Path,
) -> None:
    """Build crisp 2x zoomed `qa_showcase.png` showing both estates + signature modular parts!"""
    zoom = 2
    bg_col = (22, 26, 34, 255)
    card_col = (34, 40, 52, 255)
    chk_a = (48, 55, 70, 255)
    chk_b = (60, 68, 86, 255)
    font_h = _load_font(16)
    font_m = _load_font(13)
    font_s = _load_font(11)

    h1_file, h1_title, h1_im = house_scenes[0]
    h2_file, h2_title, h2_im = house_scenes[1]
    z1 = h1_im.resize((h1_im.width * zoom, h1_im.height * zoom), Image.Resampling.NEAREST)
    z2 = h2_im.resize((h2_im.width * zoom, h2_im.height * zoom), Image.Resampling.NEAREST)

    top_row_w = z1.width + z2.width + 84
    sheet_w = max(1280, top_row_w + 36)
    sheet_h = max(z1.height, z2.height) + 780

    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg_col)
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (24, 16),
        f"ARCHETYPE 08: {SLUG} — {TITLE_KO} (2x Zoom · pv=0 · av=0 · #000=0)",
        fill=(244, 221, 204, 255),
        font=font_h,
    )

    # Top Row: Both Grand Estates at 2x Nearest-Neighbor Zoom!
    cy_top = 50
    c1_w, c1_h = z1.width + 28, z1.height + 46
    c2_w, c2_h = z2.width + 28, z2.height + 46
    cx1 = 24
    cx2 = cx1 + c1_w + 18

    draw.rounded_rectangle((cx1, cy_top, cx1 + c1_w, cy_top + c1_h), radius=8, fill=card_col, outline=(96, 108, 134, 255))
    sheet.alpha_composite(z1, (cx1 + 14, cy_top + 12))
    draw.text((cx1 + 14, cy_top + c1_h - 26), f"{h1_file} — 18×11 Full Multi-Wing Estate", fill=(240, 223, 151, 255), font=font_m)

    draw.rounded_rectangle((cx2, cy_top, cx2 + c2_w, cy_top + c2_h), radius=8, fill=card_col, outline=(96, 108, 134, 255))
    sheet.alpha_composite(z2, (cx2 + 14, cy_top + 12))
    draw.text((cx2 + 14, cy_top + c2_h - 26), f"{h2_file} — 12×11 Twin-Pavilion Manor", fill=(240, 223, 151, 255), font=font_m)

    # Bottom Section: Signature Modular Parts Showcase (2x Zoom on Checkerboard, Auto-Wrapped!)
    featured_groups: list[tuple[str, list[str]]] = [
        ("Octagonal Bay + Twin 3w Pavilions + Columned Stone Portico + Dormers (2x)", [
            "ge_oct_bay_roof_2x3",
            "ge_oct_bay_2f_2x2",
            "ge_oct_bay_1f_2x2",
            "ge_pavilion_finial_3x1",
            "ge_pavilion_roof_3x3",
            "ge_win_pavilion_2f_3x2",
            "ge_win_pavilion_1f_3x2",
            "ge_portico_canopy_l",
            "ge_portico_canopy_r",
            "ge_portico_cavity_2x2",
            "ge_portico_col_1x2",
            "ge_portico_recess_1x2",
            "ge_dormer_1x2",
            "ge_chimney_stone_1x1",
        ]),
        ("Half-Timber East Gable + Round Conical Turret + Stone Masonry (2x)", [
            "ge_timber_gable_roof_3x3",
            "ge_win_timber_pair_3x2",
            "ge_band_timber_3x1",
            "ge_turret_cone_4x4",
            "ge_turret_shaft_4x2",
            "ge_turret_base_4x3",
            "ge_win_turret_1x2",
            "ge_roof_main_l",
            "ge_roof_main_mA",
            "ge_wall_stone_l",
            "ge_band_stone_m",
            "ge_wall_plinth_l",
        ]),
    ]

    y_cur = cy_top + max(c1_h, c2_h) + 20
    for g_title, pids in featured_groups:
        draw.text((24, y_cur), g_title, fill=(240, 223, 151, 255), font=font_m)
        y_cur += 22
        x_cur = 24
        row_h = 0
        for pid in pids:
            im = Image.open(PARTS_OUT_DIR / f"{pid}.png").convert("RGBA")
            zw, zh = im.width * zoom, im.height * zoom
            short = pid.replace("ge_", "")
            cw = max(zw + 14, len(short) * 6 + 14)
            ch = zh + 28
            if x_cur + cw > sheet_w - 24:
                y_cur += row_h + 10
                x_cur = 24
                row_h = 0
            draw.rounded_rectangle((x_cur, y_cur, x_cur + cw, y_cur + ch), radius=6, fill=card_col, outline=(78, 88, 110, 255))
            px0 = x_cur + (cw - zw) // 2
            py0 = y_cur + 6
            for cy in range(0, zh, 6):
                for cx in range(0, zw, 6):
                    cc = chk_a if ((cx // 6 + cy // 6) % 2 == 0) else chk_b
                    draw.rectangle((px0 + cx, py0 + cy, min(px0 + zw, px0 + cx + 6), min(py0 + zh, py0 + cy + 6)), fill=cc)
            sheet.alpha_composite(im.resize((zw, zh), Image.Resampling.NEAREST), (px0, py0))
            draw.text((x_cur + 5, py0 + zh + 4), short, fill=(216, 222, 233, 255), font=font_s)
            x_cur += cw + 8
            row_h = max(row_h, ch)
        y_cur += row_h + 16

    # Crop exact used height cleanly
    final_h = min(sheet_h, y_cur + 12)
    sheet.crop((0, 0, sheet_w, final_h)).save(out_path)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_OUT_DIR.mkdir(parents=True, exist_ok=True)

    pal = load_palette(PALETTE_PATH)
    part_catalog = author_estate_parts(pal)

    compiler = LayeredBuildingCompiler(KIT_PATH)
    register_estate_parts(compiler, part_catalog)

    grass_tile = Image.open(GRASS_TILE_PATH).convert("RGBA")
    hero_im = Image.open(HERO_SPRITE_PATH).convert("RGBA")

    atlas = LayeredTileAtlas()
    recipes = build_estate_recipes()

    houses_manifest: list[dict[str, Any]] = []
    house_scenes: list[tuple[str, str, Image.Image]] = []
    compiled_by_file: dict[str, CompiledLayeredBuilding] = {}
    pv_errors_total = 0

    for fname, recipe in recipes:
        ov_errs = compiler.verify_no_opening_overlap(recipe)
        if ov_errs:
            raise AssertionError(f"Opening overlap in {fname}: {ov_errs}")

        comp = compiler.compile_recipe(recipe, atlas, render_images=True, check_openings=True)
        if comp.pixel_diff_vs_flat != 0:
            raise AssertionError(f"{fname}: 2-layer vs flat pixel diff = {comp.pixel_diff_vs_flat}")

        pv_errors_total += verify_assembled_building_palette(comp.cavity_image, f"{fname}:cavity", pal)
        pv_errors_total += verify_assembled_building_palette(comp.closed_door_image, f"{fname}:closed", pal)

        scene_im = render_house_on_grass(
            comp.closed_door_image,
            recipe.door_events[0],
            grass_tile,
            hero_im,
        )
        scene_im.save(OUT_DIR / fname)

        compiled_by_file[fname] = comp
        house_scenes.append((fname, recipe.name, scene_im))
        houses_manifest.append({
            "id": recipe.id,
            "file": fname,
            "name": recipe.name,
            "archetype": recipe.archetype,
            "gridWidth": recipe.width,
            "gridHeight": recipe.height,
            "sceneWidthPx": scene_im.width,
            "sceneHeightPx": scene_im.height,
            "lowerOnlyCells": comp.lower_only_cells,
            "upperOnlyCells": comp.upper_only_cells,
            "dualLayerCells": comp.dual_layer_cells,
            "fallbackCompositeCells": comp.fallback_composite_cells,
            "pixelDiffVsFlat": comp.pixel_diff_vs_flat,
            "doorEvent": {
                "x": recipe.door_events[0].x,
                "y": recipe.door_events[0].y,
                "w": recipe.door_events[0].w,
                "h": recipe.door_events[0].h,
                "cavityPart": recipe.door_events[0].cavity_part,
                "doorStrip": recipe.door_events[0].door_strip,
                "frames": recipe.door_events[0].frames,
            },
        })

    # Animated 2x GIF of `house_01_lords_estate`
    build_anim_gif(
        compiled_by_file["house_01_lords_estate.png"],
        compiler,
        grass_tile,
        hero_im,
        OUT_DIR / "anim_house_01.gif",
    )

    # 2x Zoomed QA Showcase
    build_qa_showcase(house_scenes, OUT_DIR / "qa_showcase.png")

    manifest = {
        "slug": SLUG,
        "title": TITLE_KO,
        "palette": "harness/building-gen/palettes/beodeul-city.json",
        "partsCount": len(part_catalog),
        "unique2LayerTiles": atlas.total_tiles,
        "pvErrors": pv_errors_total,
        "overlapErrors": 0,
        "parts": part_catalog,
        "houses": houses_manifest,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps({
        "status": "ok",
        "slug": manifest["slug"],
        "partsCount": manifest["partsCount"],
        "unique2LayerTiles": manifest["unique2LayerTiles"],
        "pvErrors": manifest["pvErrors"],
        "houses": [
            {
                "file": h["file"],
                "grid": f"{h['gridWidth']}x{h['gridHeight']}",
                "dualLayerCells": h["dualLayerCells"],
                "fallbackCompositeCells": h["fallbackCompositeCells"],
                "pixelDiffVsFlat": h["pixelDiffVsFlat"],
            }
            for h in houses_manifest
        ],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
