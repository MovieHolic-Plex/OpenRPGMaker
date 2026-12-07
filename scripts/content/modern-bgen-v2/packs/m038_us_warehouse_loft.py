"""Pack `m038_us_warehouse_loft` — 미국 벽돌 창고·양조장·로프트 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular parts (`m038_*`) into:
  tiledata/modern-city/global2000/packs/m038_us_warehouse_loft/parts/
and compiles 20 distinct American brick warehouses, craft breweries, coffee
roasteries, artist lofts, freight sheds & adaptive-reuse industrial halls via
`build_modern_pack(...)` into:
  tiledata/modern-city/global2000/packs/m038_us_warehouse_loft/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, pixelDiff=0)
  - >= 2 roof rows on every volume; grounded rooftop props only on solid roof cells
  - Zero floating 8-connected components; zero opening overlaps
  - Flush bottom-row `doorEvents` matching every entrance
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from PIL import Image

REPO = Path(__file__).resolve().parents[4]
if str(REPO / "harness/building-gen") not in sys.path:
    sys.path.insert(0, str(REPO / "harness/building-gen"))

from building_gen.modern2000_lib import (  # noqa: E402
    PACKS_ROOT,
    TRANSPARENT,
    build_modern_pack,
    rc,
    save_modern_part,
)
from building_gen.modern_art_primitives import _fill, _set  # noqa: E402

PACK_ID = "m038_us_warehouse_loft"
PACK_CODE = "m038"
REGION = "us"
PACK_TITLE = "미국 벽돌 창고·양조장·로프트 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Modular Parts (`m038_*`)
# ---------------------------------------------------------------------------

def make_m038_prop_sawtooth_skylight_3x1() -> Image.Image:
    """48x16 3/4 industrial sawtooth north-light monitor skylights grounded on steel curb."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_mid = rc("steel", 3)
    st_hi = rc("steel", 5)
    st_top = rc("steel", 6)
    gl_dk = rc("glass", 2)
    gl_mid = rc("glass", 4)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    co_lo = rc("concrete", 2)
    co_mid = rc("concrete", 4)

    # Continuous grounded steel/concrete roof curb (x=1..47, y=12..15)
    _fill(im, 1, 13, 47, 16, st_out)
    _fill(im, 2, 12, 46, 15, co_mid)
    _fill(im, 2, 14, 46, 15, co_lo)

    # 3 crisp industrial sawtooth bays (x0 = 2, 17, 32; each 14px wide)
    for bx0 in (2, 17, 32):
        # Outer dark steel truss outline
        _fill(im, bx0, 2, bx0 + 14, 13, st_out)
        # Steep glazed north-light front panel (left half of each sawtooth bay)
        _fill(im, bx0 + 1, 3, bx0 + 9, 12, gl_mid)
        _fill(im, bx0 + 1, 3, bx0 + 9, 5, gl_hi)
        _fill(im, bx0 + 2, 4, bx0 + 5, 6, gl_lt)
        _fill(im, bx0 + 1, 10, bx0 + 9, 12, gl_dk)
        # Crisp steel glazing mullions
        _fill(im, bx0 + 3, 3, bx0 + 4, 12, st_dk)
        _fill(im, bx0 + 6, 3, bx0 + 7, 12, st_dk)
        _fill(im, bx0 + 1, 7, bx0 + 9, 8, st_lo)
        # Sloped corrugated metal back-pitch (right side of bay)
        _fill(im, bx0 + 9, 3, bx0 + 13, 12, st_mid)
        _fill(im, bx0 + 9, 3, bx0 + 11, 12, st_hi)
        _fill(im, bx0 + 12, 4, bx0 + 13, 12, st_lo)
        for ry in range(4, 12, 2):
            _set(im, bx0 + 10, ry, st_top)
            _set(im, bx0 + 11, ry, st_lo)
        # Sawtooth ridge cap highlight
        _fill(im, bx0 + 1, 2, bx0 + 10, 3, st_top)
        _fill(im, bx0 + 10, 2, bx0 + 13, 3, st_hi)
        # Gutter seam between bays
        _fill(im, bx0 + 13, 8, bx0 + 15, 13, st_dk)
    return im


def make_m038_prop_brew_silo_2x2() -> Image.Image:
    """32x32 craft brewery / coffee roastery twin steel & copper grain silos on roof pad."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 5)
    st_top = rc("steel", 6)
    co_out = rc("concrete", 0)
    co_lo = rc("concrete", 2)
    co_mid = rc("concrete", 4)
    co_hi = rc("concrete", 5)
    cp_out = rc("wood", 1)
    cp_lo = rc("cedar", 2)
    cp_mid = rc("cedar", 4)
    cp_hi = rc("cedar", 6)
    or_hi = rc("orange", 4)

    # Heavy grounded concrete equipment pad (x=1..31, y=26..31)
    _fill(im, 1, 27, 31, 31, co_out)
    _fill(im, 2, 26, 30, 30, co_mid)
    _fill(im, 2, 26, 30, 27, co_hi)
    _fill(im, 2, 29, 30, 30, co_lo)

    # Left stainless-steel fermentation/grain silo (x=3..14, y=3..27)
    _fill(im, 5, 2, 12, 4, st_out)
    _fill(im, 4, 4, 13, 6, st_out)
    _fill(im, 3, 6, 14, 27, st_out)
    # Conical stainless dome
    _fill(im, 6, 3, 11, 4, st_top)
    _fill(im, 5, 4, 12, 6, st_hi)
    _fill(im, 9, 4, 12, 6, st_mid)
    # Cylindrical body with top-left specular highlight
    for y in range(6, 26):
        band = y in (11, 17, 23)
        for x in range(4, 13):
            if band:
                col = st_lo if x > 9 else st_dk
            elif x <= 5:
                col = st_hi
            elif x <= 7:
                col = st_top
            elif x <= 10:
                col = st_mid
            else:
                col = st_lo
            _set(im, x, y, col)

    # Right burnished copper brew-kettle / roaster silo (x=16..27, y=5..27)
    _fill(im, 18, 4, 25, 6, cp_out)
    _fill(im, 17, 6, 26, 8, cp_out)
    _fill(im, 16, 8, 27, 27, cp_out)
    _fill(im, 19, 5, 24, 6, cp_hi)
    _fill(im, 18, 6, 25, 8, cp_mid)
    _fill(im, 18, 6, 21, 8, or_hi)
    for y in range(8, 26):
        band = y in (13, 19, 24)
        for x in range(17, 26):
            if band:
                col = cp_out if x > 22 else cp_lo
            elif x <= 18:
                col = cp_hi
            elif x <= 20:
                col = or_hi
            elif x <= 23:
                col = cp_mid
            else:
                col = cp_lo
            _set(im, x, y, col)

    # Overhead stainless transfer duct & catwalk rail joining twin silos
    _fill(im, 11, 8, 19, 11, st_out)
    _fill(im, 12, 9, 18, 10, st_hi)
    _fill(im, 13, 17, 17, 20, st_out)
    _fill(im, 13, 18, 17, 19, st_mid)

    # Tall steam-vent exhaust stack on right edge (x=27..30, y=2..27)
    _fill(im, 27, 2, 31, 27, st_out)
    _fill(im, 28, 3, 30, 26, st_mid)
    _fill(im, 28, 3, 29, 26, st_hi)
    _fill(im, 27, 2, 31, 3, st_top)
    return im


def make_m038_win_factory_arch_2x1() -> Image.Image:
    """32x16 Brooklyn brick-warehouse twin arched steel-mullion factory loft windows."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 3)
    st_hi = rc("steel", 5)
    sn_lo = rc("stone", 2)
    sn_mid = rc("stone", 4)
    sn_hi = rc("stone", 6)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 5)
    yl_hi = rc("yellow", 4)

    # Continuous projecting limestone window sill + drop shadow (y=13..15)
    _fill(im, 1, 13, 31, 14, sn_hi)
    _fill(im, 1, 14, 31, 15, sn_mid)
    _fill(im, 2, 15, 30, 16, st_out)

    # Twin arched factory loft openings (x=2..15 and x=17..30)
    for ax0 in (2, 17):
        ax1 = ax0 + 13
        # Limestone arch voussoir rim & keystone
        _fill(im, ax0 + 3, 0, ax1 - 3, 1, sn_mid)
        _fill(im, ax0 + 5, 0, ax0 + 8, 2, sn_hi)
        # Charcoal iron outer arched frame
        _fill(im, ax0 + 2, 1, ax1 - 2, 2, st_out)
        _fill(im, ax0 + 1, 2, ax1 - 1, 4, st_out)
        _fill(im, ax0, 4, ax1, 13, st_out)
        # Recessed industrial multi-pane glazing (cool sky top, warm amber loft glow bottom)
        _fill(im, ax0 + 2, 2, ax1 - 2, 4, gl_dk)
        _fill(im, ax0 + 1, 4, ax1 - 1, 8, gl_mid)
        _fill(im, ax0 + 1, 8, ax1 - 1, 12, cr_mid)
        _fill(im, ax0 + 2, 9, ax1 - 2, 12, cr_hi)
        # Subtle skylight sheen & warm pendant filament accent
        _set(im, ax0 + 2, 4, gl_hi)
        _set(im, ax0 + 3, 5, gl_hi)
        _set(im, ax0 + 6, 9, yl_hi)
        # Crisp 3x2 dark-steel factory muntin bars
        _fill(im, ax0 + 4, 2, ax0 + 5, 13, st_dk)
        _fill(im, ax0 + 8, 2, ax0 + 9, 13, st_dk)
        _fill(im, ax0 + 1, 6, ax1 - 1, 7, st_dk)
        _fill(im, ax0 + 1, 9, ax1 - 1, 10, st_mid)
        _set(im, ax0 + 4, 6, st_hi)
        _set(im, ax0 + 8, 6, st_hi)
        # Side stone jamb shadow ticks
        _set(im, ax0, 12, sn_lo)
        _set(im, ax1 - 1, 12, sn_lo)
    return im


def make_m038_door_loading_bay_2x1() -> Image.Image:
    """32x16 American warehouse roll-up freight loading bay with safety bollards & dock lamp."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 5)
    as_dk = rc("asphalt", 1)
    as_mid = rc("asphalt", 2)
    co_lo = rc("concrete", 2)
    co_mid = rc("concrete", 4)
    co_hi = rc("concrete", 5)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    or_hi = rc("orange", 4)

    # Outer heavy concrete/steel loading-bay portal frame
    _fill(im, 0, 1, 32, 16, st_out)
    _fill(im, 1, 1, 31, 3, co_hi)     # concrete lintel header
    _fill(im, 1, 2, 31, 3, co_lo)
    # Yellow/charcoal safety hazard bumper bollards flanking jambs
    for bx in (1, 29):
        _fill(im, bx, 3, bx + 2, 15, as_dk)
        for sy in (4, 7, 10, 13):
            _fill(im, bx, sy, bx + 2, sy + 2, yl_hi if sy % 2 == 0 else yl_mid)

    # Corrugated galvanized steel roll-up shutter (upper half y=3..10)
    _fill(im, 4, 3, 28, 10, st_mid)
    for ry in (3, 5, 7, 9):
        _fill(im, 4, ry, 28, ry + 1, st_hi)
        _fill(im, 4, ry + 1, 28, ry + 2, st_lo)
    # Shutter bottom rail bar & pull handle
    _fill(im, 4, 10, 28, 11, st_dk)
    _fill(im, 14, 9, 18, 10, st_out)

    # Open lower freight dock cavity & warm interior pallet shadow (y=11..14)
    _fill(im, 4, 11, 28, 14, as_dk)
    _fill(im, 6, 12, 13, 14, as_mid)
    _fill(im, 20, 12, 26, 14, as_mid)
    _set(im, 15, 11, st_hi)

    # Flush concrete loading-dock apron & curb edge (y=14..15)
    _fill(im, 1, 14, 31, 15, co_hi)
    _fill(im, 1, 15, 31, 16, co_mid)
    _set(im, 0, 15, st_out)
    _set(im, 31, 15, st_out)

    # Center overhead amber loading-dock gooseneck lamp
    _fill(im, 14, 0, 18, 2, st_dk)
    _fill(im, 15, 1, 17, 2, yl_hi)
    _set(im, 15, 2, or_hi)
    return im


def make_m038_sign_loft_marquee_2x1() -> Image.Image:
    """32x16 Brooklyn riveted iron & painted cream warehouse signboard with twin gooseneck lamps."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 3)
    st_hi = rc("steel", 5)
    br_lo = rc("brick", 2)
    br_mid = rc("brick", 4)
    br_hi = rc("brick", 5)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 6)
    as_dk = rc("asphalt", 1)
    yl_hi = rc("yellow", 5)
    yl_mid = rc("yellow", 4)

    # Drop shadow beneath signboard
    _fill(im, 2, 14, 30, 15, st_out)
    # Riveted dark-iron outer frame (x=1..31, y=3..14)
    _fill(im, 1, 3, 31, 14, st_out)
    _fill(im, 2, 4, 30, 13, st_dk)
    # Painted vintage red top stripe & warm cream center plate
    _fill(im, 3, 4, 29, 6, br_mid)
    _fill(im, 3, 4, 29, 5, br_hi)
    _fill(im, 3, 6, 29, 12, cr_hi)
    _fill(im, 3, 11, 29, 12, cr_mid)
    # Corner rivets
    for rx, ry in ((2, 4), (29, 4), (2, 12), (29, 12)):
        _set(im, rx, ry, st_hi)

    # Crisp bold stencil typography bars (vintage American warehouse lettering rhythm)
    for bx in (5, 9, 13, 18, 22, 26):
        _fill(im, bx, 7, bx + 2, 11, as_dk)
        _set(im, bx + 2, 8, br_lo)
    _fill(im, 16, 8, 17, 10, br_mid)  # center diamond/dot separator

    # Twin overhead industrial gooseneck floodlights (x=7..10 and x=22..25)
    for lx in (8, 23):
        _fill(im, lx, 1, lx + 2, 3, st_mid)
        _fill(im, lx - 1, 2, lx + 3, 3, st_hi)
        _fill(im, lx, 3, lx + 2, 4, yl_hi)
        _set(im, lx, 4, yl_mid)
    return im


def make_m038_prop_hoist_gantry_2x1() -> Image.Image:
    """32x16 rooftop industrial steel hoist gantry & ventilated ridge clerestory monitor."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 5)
    br_dk = rc("brick", 1)
    br_mid = rc("brick", 3)
    br_hi = rc("brick", 4)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    co_lo = rc("concrete", 2)
    co_hi = rc("concrete", 5)

    # Grounded concrete/steel mounting plinth base (x=1..31, y=12..15)
    _fill(im, 1, 13, 31, 16, st_out)
    _fill(im, 2, 12, 30, 15, co_hi)
    _fill(im, 2, 14, 30, 15, co_lo)

    # Rear vented steel clerestory monitor housing (grounded into base, gives solid 3/4 bulk)
    _fill(im, 6, 5, 26, 13, st_out)
    _fill(im, 7, 6, 25, 12, st_mid)
    _fill(im, 7, 6, 25, 7, st_hi)
    for vx in range(9, 24, 3):
        _fill(im, vx, 8, vx + 2, 11, st_dk)
        _set(im, vx, 8, st_lo)

    # Heavy rust-red painted steel gantry A-frame piers (left x=2..6, right x=26..30)
    for px0 in (2, 26):
        _fill(im, px0, 3, px0 + 4, 14, st_out)
        _fill(im, px0 + 1, 3, px0 + 3, 13, br_mid)
        _fill(im, px0 + 1, 3, px0 + 2, 13, br_hi)
        _set(im, px0 + 2, 12, br_dk)

    # Overhead horizontal I-beam hoist girder (x=1..31, y=1..5)
    _fill(im, 1, 1, 31, 5, st_out)
    _fill(im, 2, 2, 30, 3, br_hi)
    _fill(im, 2, 3, 30, 4, br_mid)
    _fill(im, 2, 4, 30, 5, br_dk)

    # Center yellow safety pulley trolley & hoist hook block
    _fill(im, 13, 2, 19, 8, st_out)
    _fill(im, 14, 3, 18, 7, yl_mid)
    _fill(im, 14, 3, 17, 5, yl_hi)
    _fill(im, 15, 8, 17, 11, st_dk)
    _set(im, 16, 10, st_hi)
    return im


def build_bespoke_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m038_prop_sawtooth_skylight_3x1": make_m038_prop_sawtooth_skylight_3x1,
        "m038_prop_brew_silo_2x2": make_m038_prop_brew_silo_2x2,
        "m038_win_factory_arch_2x1": make_m038_win_factory_arch_2x1,
        "m038_door_loading_bay_2x1": make_m038_door_loading_bay_2x1,
        "m038_sign_loft_marquee_2x1": make_m038_sign_loft_marquee_2x1,
        "m038_prop_hoist_gantry_2x1": make_m038_prop_hoist_gantry_2x1,
    }
    saved: list[Path] = []
    for name, fn in builders.items():
        im = fn()
        saved.append(save_modern_part(im, PARTS_DIR / f"{name}.png", check_dark0=True))
    return saved


# ---------------------------------------------------------------------------
# Stamp Helpers (Clean, Composable, Zero Floating Parts)
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2 and w >= 2, f"deck {prefix} must be >= 2x2"
    return {
        "macro": "deck_9slice",
        "x": x,
        "y": y,
        "w": w,
        "h": h,
        "nw": f"{prefix}_nw",
        "n": f"{prefix}_n",
        "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w",
        "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw",
        "s": f"{prefix}_s",
        "se": f"{prefix}_se",
        "center": [f"{prefix}_cA", f"{prefix}_cB"],
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, rows: int) -> list[dict[str, Any]]:
    assert rows >= 2 and w >= 2, f"sloped_roof {prefix} must be >= 2 rows"
    out: list[dict[str, Any]] = [
        {
            "macro": "wall_span",
            "x": x,
            "y": y,
            "w": w,
            "left": f"{prefix}_ridge_l",
            "mids": [f"{prefix}_ridge_m"],
            "right": f"{prefix}_ridge_r",
        }
    ]
    for ry in range(1, rows - 1):
        out.append({
            "macro": "wall_span",
            "x": x,
            "y": y + ry,
            "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    out.append({
        "macro": "wall_span",
        "x": x,
        "y": y + rows - 1,
        "w": w,
        "left": f"{prefix}_eave_l",
        "mids": [f"{prefix}_eave_m"],
        "right": f"{prefix}_eave_r",
    })
    return out


def wall_rows(prefix: str, x: int, y0: int, y1_excl: int, w: int, *, ground_row: bool = False) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for y in range(y0, y1_excl):
        if ground_row and y == y1_excl - 1:
            out.append({
                "macro": "wall_span",
                "x": x,
                "y": y,
                "w": w,
                "left": f"{prefix}_gf_l",
                "mids": [f"{prefix}_gf_m"],
                "right": f"{prefix}_gf_r",
            })
        else:
            out.append({
                "macro": "wall_span",
                "x": x,
                "y": y,
                "w": w,
                "left": f"{prefix}_l",
                "mids": [f"{prefix}_mA", f"{prefix}_mB"],
                "right": f"{prefix}_r",
            })
    return out


def p(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct American Warehouses, Craft Breweries, Roasteries & Lofts
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Brooklyn brick craft brewery (12x8)
    buildings.append({
        "id": "m038_brooklyn_craft_brewery",
        "nameKo": "브루클린 벽돌 수제맥주 양조장",
        "nameEn": "Brooklyn Brick Craft Brewery",
        "category": "industrial",
        "style": "us-brooklyn-warehouse",
        "interior": "brewery",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["브루클린", "양조장", "브루어리", "수제맥주", "벽돌창고", "brooklyn", "craft-brewery", "brewery", "brick", "warehouse"],
        "stamps": [
            # Left main taproom & brew hall (0..8, roof y=0..2 = 3 rows)
            deck("us_deck_tar", 0, 0, 8, 3),
            *wall_rows("us_wall_brownstone", 0, 3, 8, 8, ground_row=True),
            # Right stepped brewhouse silo wing (8..12, roof y=1..3 = 3 rows)
            deck("us_deck_metal", 8, 1, 4, 3),
            *wall_rows("us_wall_brownstone", 8, 4, 8, 4, ground_row=True),
            # Grounded roof props on solid roof cells
            p("us_prop_water_tower_2x2", 1, 0),
            p("m038_prop_sawtooth_skylight_3x1", 4, 1),
            p("m038_prop_brew_silo_2x2", 9, 1),
            # Facade arched factory windows, signage, awnings & dual portals
            p("m038_win_factory_arch_2x1", 1, 4),
            p("m038_win_factory_arch_2x1", 5, 4),
            p("m038_sign_loft_marquee_2x1", 3, 5),
            p("us_win_arched", 9, 5),
            p("us_win_arched", 10, 5),
            p("us_awning_red_2x1", 2, 6),
            p("us_awning_red_2x1", 5, 6),
            p("us_door_lobby_2x1", 2, 7),
            p("us_win_shop_2x1", 5, 7),
            p("m038_door_loading_bay_2x1", 8, 7),
        ],
    })

    # 2. Industrial coffee roastery hall (10x7)
    buildings.append({
        "id": "m038_coffee_roastery_hall",
        "nameKo": "인더스트리얼 커피 로스터리 홀",
        "nameEn": "Industrial Coffee Roastery Hall",
        "category": "cafe",
        "style": "us-brooklyn-warehouse",
        "interior": "roastery",
        "width": 10,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["로스터리", "커피공장", "벽돌카페", "브루클린", "창고카페", "coffee", "roastery", "warehouse", "cafe", "brick"],
        "stamps": [
            # Left pitched-slate roaster shed (0..6, roof y=0..2 = 3 rows)
            *sloped_roof("us_roof_slate", 0, 0, 6, 3),
            *wall_rows("us_wall_brownstone", 0, 3, 7, 6, ground_row=True),
            # Right flat concrete coffee-silo annex (6..10, roof y=1..2 = 2 rows)
            deck("us_deck_tar", 6, 1, 4, 2),
            *wall_rows("us_wall_brownstone", 6, 3, 7, 4, ground_row=True),
            # Grounded roof props
            p("us_prop_skylight_2x1", 2, 1),
            p("m038_prop_brew_silo_2x2", 7, 1),
            p("us_prop_chimney", 1, 1),
            # Facade openings & tasting room storefront
            p("m038_win_factory_arch_2x1", 1, 4),
            p("m038_sign_loft_marquee_2x1", 4, 4),
            p("us_win_sash_lit", 7, 4),
            p("us_win_sash_lit", 8, 4),
            p("us_awning_green_2x1", 1, 5),
            p("us_awning_green_2x1", 7, 5),
            p("us_win_shop_2x1", 1, 6),
            p("us_door_warehouse_2x1", 4, 6),
            p("us_win_shop_2x1", 7, 6),
        ],
    })

    # 3. Skylight artist loft warehouse (9x9)
    buildings.append({
        "id": "m038_skylight_artist_loft",
        "nameKo": "채광창 아티스트 로프트 창고",
        "nameEn": "Skylight Artist Loft Warehouse",
        "category": "residential",
        "style": "us-soho-loft",
        "interior": "loft",
        "width": 9,
        "height": 9,
        "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}],
        "tags": ["로프트", "아티스트", "아틀리에", "채광창", "소호", "벽돌창고", "artist-loft", "skylight", "soho", "studio"],
        "stamps": [
            deck("us_deck_tar", 0, 0, 9, 3),
            *wall_rows("us_wall_brownstone", 0, 3, 9, 9, ground_row=True),
            # Twin industrial sawtooth studio skylight + classic NYC water tower + HVAC
            p("us_prop_water_tower_2x2", 1, 0),
            p("m038_prop_sawtooth_skylight_3x1", 4, 1),
            p("us_prop_hvac", 7, 1),
            # Multi-floor loft windows & fire escape
            p("m038_win_factory_arch_2x1", 1, 4),
            p("m038_win_factory_arch_2x1", 4, 4),
            p("us_win_sash_lit", 7, 4),
            p("m038_win_factory_arch_2x1", 1, 6),
            p("m038_win_factory_arch_2x1", 4, 6),
            p("us_prop_fire_escape_1x2", 7, 5),
            p("m038_sign_loft_marquee_2x1", 3, 7),
            p("us_win_shop_2x1", 1, 8),
            p("us_door_lobby_2x1", 3, 8),
            p("us_win_shop_2x1", 6, 8),
        ],
    })

    # 4. Dockside cargo freight shed (13x6)
    buildings.append({
        "id": "m038_dockside_freight_shed",
        "nameKo": "부두 화물 하역 창고",
        "nameEn": "Dockside Cargo Freight Shed",
        "category": "industrial",
        "style": "us-harbor-industrial",
        "interior": "warehouse",
        "width": 13,
        "height": 6,
        "doorEvents": [
            {"x": 2, "y": 5, "w": 2, "h": 1},
            {"x": 6, "y": 5, "w": 2, "h": 1},
            {"x": 9, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["부두", "항만", "화물창고", "물류", "하역장", "dockside", "cargo", "freight-shed", "harbor", "warehouse"],
        "stamps": [
            *sloped_roof("gl_roof_steel", 0, 0, 13, 3),
            *wall_rows("gl_wall_industrial", 0, 3, 6, 13, ground_row=True),
            # Grounded roof gantry & skylights on solid sloped roof cells
            p("us_prop_skylight_2x1", 2, 1),
            p("m038_prop_hoist_gantry_2x1", 5, 1),
            p("us_prop_skylight_2x1", 9, 1),
            # Clerestory factory ribbon windows & triple dockside freight bays
            p("gl_win_factory_2x1", 1, 3),
            p("gl_win_factory_2x1", 4, 3),
            p("gl_win_factory_2x1", 7, 3),
            p("gl_win_factory_2x1", 10, 3),
            p("m038_sign_loft_marquee_2x1", 5, 4),
            p("m038_door_loading_bay_2x1", 2, 5),
            p("us_door_warehouse_2x1", 6, 5),
            p("m038_door_loading_bay_2x1", 9, 5),
        ],
    })

    # 5. Steel-framed logistics warehouse (14x7)
    buildings.append({
        "id": "m038_steel_logistics_warehouse",
        "nameKo": "철골 물류 센터 창고",
        "nameEn": "Steel-Framed Logistics Warehouse",
        "category": "industrial",
        "style": "us-modern-industrial",
        "interior": "warehouse",
        "width": 14,
        "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
            {"x": 11, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["물류센터", "철골창고", "배송센터", "하역도크", "산업단지", "logistics", "steel-warehouse", "distribution", "freight"],
        "stamps": [
            # Main high-bay distribution hall (0..10, roof y=0..2 = 3 rows)
            deck("gl_deck_steel", 0, 0, 10, 3),
            *wall_rows("gl_wall_industrial", 0, 3, 7, 10, ground_row=True),
            # Right dispatch office annex (10..14, roof y=1..2 = 2 rows)
            deck("us_deck_conc", 10, 1, 4, 2),
            *wall_rows("gl_wall_panelka", 10, 3, 7, 4, ground_row=True),
            # Grounded roof mechanicals & solar array
            p("gl_prop_cooling_tower_2x2", 1, 0),
            p("gl_prop_solar_2x1", 4, 1),
            p("gl_prop_solar_2x1", 7, 1),
            p("us_prop_hvac", 11, 1),
            p("us_prop_antenna", 12, 1),
            # Upper warehouse glazing + dispatch ribbon windows + loading bays
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 4, 4),
            p("gl_win_factory_2x1", 7, 4),
            p("us_win_ribbon", 11, 4),
            p("us_win_ribbon", 12, 4),
            p("gl_sign_civic_2x1", 11, 5),
            p("m038_door_loading_bay_2x1", 2, 6),
            p("gl_door_loading_2x1", 6, 6),
            p("us_door_lobby_2x1", 11, 6),
        ],
    })

    # 6. Brick textile factory converted to offices (12x10)
    buildings.append({
        "id": "m038_textile_factory_offices",
        "nameKo": "벽돌 방직공장 개조 오피스",
        "nameEn": "Brick Textile Factory Converted to Offices",
        "category": "office",
        "style": "us-brooklyn-warehouse",
        "interior": "office",
        "width": 12,
        "height": 10,
        "doorEvents": [{"x": 5, "y": 9, "w": 2, "h": 1}],
        "tags": ["방직공장", "개조오피스", "리모델링", "벽돌빌딩", "크리에이티브오피스", "textile-factory", "adaptive-reuse", "office", "loft"],
        "stamps": [
            deck("us_deck_tar", 0, 0, 12, 3),
            *wall_rows("us_wall_brownstone", 0, 3, 10, 12, ground_row=True),
            # Water tower, brick penthouse & sawtooth monitor
            p("us_prop_water_tower_2x2", 1, 0),
            p("us_prop_penthouse_2x2", 5, 0),
            p("m038_prop_sawtooth_skylight_3x1", 8, 1),
            # Rhythmic 3-tier mill-factory arched fenestration + iron fire escape
            p("m038_win_factory_arch_2x1", 1, 4),
            p("m038_win_factory_arch_2x1", 4, 4),
            p("m038_win_factory_arch_2x1", 7, 4),
            p("us_win_arched", 10, 4),
            p("m038_win_factory_arch_2x1", 1, 6),
            p("m038_win_factory_arch_2x1", 4, 6),
            p("m038_win_factory_arch_2x1", 7, 6),
            p("us_prop_fire_escape_1x2", 10, 6),
            p("us_win_sash_lit", 1, 8),
            p("us_win_sash_lit", 3, 8),
            p("m038_sign_loft_marquee_2x1", 5, 8),
            p("us_win_sash_lit", 8, 8),
            p("us_win_sash_lit", 9, 8),
            # Ground-floor grand lobby & retail bays
            p("us_win_shop_2x1", 1, 9),
            p("us_door_lobby_2x1", 5, 9),
            p("us_win_shop_2x1", 8, 9),
        ],
    })

    # 7. Vintage print-shop loft (6x7)
    buildings.append({
        "id": "m038_vintage_print_shop_loft",
        "nameKo": "빈티지 인쇄소 벽돌 로프트",
        "nameEn": "Vintage Print-Shop Loft",
        "category": "commercial",
        "style": "us-brooklyn-warehouse",
        "interior": "workshop",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["인쇄소", "활판인쇄", "로프트", "벽돌공방", "빈티지", "print-shop", "letterpress", "loft", "brick", "workshop"],
        "stamps": [
            deck("us_deck_tar", 0, 0, 6, 2),
            *wall_rows("us_wall_brownstone", 0, 2, 7, 6, ground_row=True),
            # Grounded compact rooftop skylight, chimney & HVAC
            p("us_prop_chimney", 1, 0),
            p("us_prop_skylight_2x1", 2, 0),
            p("us_prop_hvac", 4, 0),
            # Compact narrow-lot loft facade
            p("m038_win_factory_arch_2x1", 1, 3),
            p("us_win_sash_lit", 4, 3),
            p("m038_sign_loft_marquee_2x1", 2, 4),
            p("us_awning_blue_2x1", 2, 5),
            p("us_win_sash_lit", 1, 6),
            p("us_door_warehouse_2x1", 2, 6),
            p("us_win_sash_lit", 4, 6),
        ],
    })

    # 8. Film & recording studio warehouse (11x7)
    buildings.append({
        "id": "m038_film_recording_studio",
        "nameKo": "영화·레코딩 스튜디오 창고",
        "nameEn": "Film & Recording Studio Warehouse",
        "category": "entertainment",
        "style": "us-modern-industrial",
        "interior": "studio",
        "width": 11,
        "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 8, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["영화스튜디오", "사운드스테이지", "녹음실", "레코딩스튜디오", "촬영장", "film-studio", "recording-studio", "soundstage"],
        "stamps": [
            # Acoustic soundstage bay (0..7) + brick production wing (7..11)
            deck("us_deck_metal", 0, 0, 7, 3),
            *wall_rows("gl_wall_industrial", 0, 3, 7, 7, ground_row=True),
            deck("us_deck_tar", 7, 1, 4, 2),
            *wall_rows("us_wall_brownstone", 7, 3, 7, 4, ground_row=True),
            # Studio rooftop dish, penthouse, HVACs & antenna
            p("us_prop_penthouse_2x2", 1, 0),
            p("gl_prop_sat_dish", 4, 1),
            p("us_prop_hvac", 5, 1),
            p("us_prop_hvac", 8, 1),
            p("us_prop_antenna", 9, 1),
            # Soundproof upper facade + marquee + stage truck bay & talent lobby
            p("m038_sign_loft_marquee_2x1", 2, 4),
            p("us_win_ribbon", 8, 4),
            p("us_win_ribbon", 9, 4),
            p("us_awning_blue_2x1", 8, 5),
            p("m038_door_loading_bay_2x1", 2, 6),
            p("gl_win_factory_2x1", 4, 6),
            p("us_door_lobby_2x1", 8, 6),
        ],
    })

    # 9. Food-hall market warehouse (13x8)
    buildings.append({
        "id": "m038_food_hall_warehouse",
        "nameKo": "푸드홀 마켓 벽돌 창고",
        "nameEn": "Food-Hall Market Warehouse",
        "category": "commercial",
        "style": "us-brooklyn-warehouse",
        "interior": "market",
        "width": 13,
        "height": 8,
        "doorEvents": [
            {"x": 4, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["푸드홀", "첼시마켓", "실내시장", "벽돌창고", "미식마켓", "food-hall", "market", "chelsea-market", "brick"],
        "stamps": [
            # Central tall monitor hall (3..10, roof y=0..2)
            *sloped_roof("us_roof_slate", 3, 0, 7, 3),
            *wall_rows("us_wall_brownstone", 3, 3, 8, 7, ground_row=True),
            # Left & right flat brick vendor wings (0..3 & 10..13, roof y=2..3 = 2 rows)
            deck("us_deck_tar", 0, 2, 3, 2),
            *wall_rows("us_wall_brownstone", 0, 4, 8, 3, ground_row=True),
            deck("us_deck_tar", 10, 2, 3, 2),
            *wall_rows("us_wall_brownstone", 10, 4, 8, 3, ground_row=True),
            # Grounded roof skylights & chimneys
            p("m038_prop_sawtooth_skylight_3x1", 5, 1),
            p("us_prop_chimney", 1, 2),
            p("us_prop_hvac", 11, 2),
            # Lively food-hall arches, marquee, colorful awnings & twin market portals
            p("m038_win_factory_arch_2x1", 4, 4),
            p("m038_win_factory_arch_2x1", 7, 4),
            p("us_win_arched", 1, 5),
            p("m038_sign_loft_marquee_2x1", 5, 5),
            p("us_win_arched", 11, 5),
            p("us_awning_red_2x1", 1, 6),
            p("us_awning_green_2x1", 4, 6),
            p("us_awning_red_2x1", 7, 6),
            p("us_awning_blue_2x1", 10, 6),
            p("us_win_shop_2x1", 1, 7),
            p("us_door_lobby_2x1", 4, 7),
            p("us_door_lobby_2x1", 7, 7),
            p("us_win_shop_2x1", 10, 7),
        ],
    })

    # 10. Metalworking & fabrication shop (8x5)
    buildings.append({
        "id": "m038_metalworking_fab_shop",
        "nameKo": "금속 가공·용접 공방 창고",
        "nameEn": "Metalworking & Fabrication Shop",
        "category": "industrial",
        "style": "us-harbor-industrial",
        "interior": "workshop",
        "width": 8,
        "height": 5,
        "doorEvents": [
            {"x": 1, "y": 4, "w": 2, "h": 1},
            {"x": 6, "y": 4, "w": 1, "h": 1},
        ],
        "tags": ["금속공방", "용접소", "철공소", "제작소", "공업창고", "metalworking", "fabrication", "welding", "shop", "industrial"],
        "stamps": [
            # Compact single-story pitched-steel workshop (roof y=0..1 = 2 rows, walls y=2..4 = 3 rows)
            *sloped_roof("gl_roof_steel", 0, 0, 8, 2),
            *wall_rows("gl_wall_industrial", 0, 2, 5, 8, ground_row=True),
            # Grounded roof gantry & twin exhaust chimneys
            p("us_prop_chimney", 1, 0),
            p("m038_prop_hoist_gantry_2x1", 3, 0),
            p("us_prop_chimney", 6, 0),
            # Clerestory factory windows, loading bay & worker side door
            p("gl_win_factory_2x1", 1, 2),
            p("gl_win_factory_2x1", 5, 2),
            p("m038_door_loading_bay_2x1", 1, 4),
            p("us_win_garage_2x1", 3, 4),
            p("us_door_porch_1x1", 6, 4),
        ],
    })

    # 11. Cold-storage harbor depot (11x9)
    buildings.append({
        "id": "m038_cold_storage_depot",
        "nameKo": "항만 냉동·냉장 보관 창고",
        "nameEn": "Cold-Storage Harbor Depot",
        "category": "industrial",
        "style": "us-harbor-industrial",
        "interior": "warehouse",
        "width": 11,
        "height": 9,
        "doorEvents": [
            {"x": 2, "y": 8, "w": 2, "h": 1},
            {"x": 7, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["냉동창고", "냉장창고", "항만물류", "수산창고", "콘크리트창고", "cold-storage", "harbor", "depot", "refrigerated"],
        "stamps": [
            deck("us_deck_conc", 0, 0, 11, 3),
            *wall_rows("gl_wall_panelka", 0, 3, 7, 11, ground_row=False),
            *wall_rows("us_wall_artdeco", 0, 7, 9, 11, ground_row=True),
            # Heavy industrial refrigeration plant on roof (cooling tower + chiller silos + HVACs)
            p("gl_prop_cooling_tower_2x2", 1, 0),
            p("us_prop_hvac", 4, 1),
            p("us_prop_hvac", 5, 1),
            p("m038_prop_brew_silo_2x2", 7, 0),
            # Insulated minimal-window upper cold vaults + twin freight docks
            p("us_win_ribbon", 2, 4),
            p("m038_sign_loft_marquee_2x1", 4, 4),
            p("us_win_ribbon", 8, 4),
            p("gl_win_factory_2x1", 1, 6),
            p("gl_win_factory_2x1", 8, 6),
            p("m038_door_loading_bay_2x1", 2, 8),
            p("us_win_sash", 5, 8),
            p("m038_door_loading_bay_2x1", 7, 8),
        ],
    })

    # 12. Railway freight house (13x6)
    buildings.append({
        "id": "m038_railway_freight_house",
        "nameKo": "철도 화물 취급소 창고",
        "nameEn": "Railway Freight House",
        "category": "transit",
        "style": "us-historic-rail",
        "interior": "warehouse",
        "width": 13,
        "height": 6,
        "doorEvents": [
            {"x": 2, "y": 5, "w": 2, "h": 1},
            {"x": 6, "y": 5, "w": 2, "h": 1},
            {"x": 10, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["철도창고", "화물취급소", "기차역창고", "벽돌창고", "물류역", "railway", "freight-house", "rail-depot", "brick"],
        "stamps": [
            # Classic long pitched red-roof American brick railway freight depot
            *sloped_roof("us_roof_red", 0, 0, 13, 3),
            *wall_rows("us_wall_brownstone", 0, 3, 6, 13, ground_row=True),
            # Roof gantry, skylight & brick station-office chimney
            p("us_prop_chimney", 1, 1),
            p("m038_prop_hoist_gantry_2x1", 5, 1),
            p("us_prop_skylight_2x1", 9, 1),
            # Arched transom windows & wide rail-platform freight doors
            p("m038_win_factory_arch_2x1", 1, 3),
            p("m038_sign_loft_marquee_2x1", 5, 3),
            p("m038_win_factory_arch_2x1", 9, 3),
            p("us_awning_red_2x1", 2, 4),
            p("us_awning_red_2x1", 10, 4),
            p("us_door_warehouse_2x1", 2, 5),
            p("m038_door_loading_bay_2x1", 6, 5),
            p("us_door_warehouse_2x1", 10, 5),
        ],
    })

    # 13. Auto custom-shop garage (10x6)
    buildings.append({
        "id": "m038_auto_custom_garage",
        "nameKo": "미국식 커스텀 자동차 정비소",
        "nameEn": "Auto Custom-Shop Garage",
        "category": "commercial",
        "style": "us-retro-industrial",
        "interior": "garage",
        "width": 10,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 7, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["자동차정비소", "커스텀개러지", "튜닝샵", "차고", "정비공장", "auto-shop", "custom-garage", "mechanic", "retro"],
        "stamps": [
            # Main repair bays (0..7) + retro stainless office corner (7..10)
            deck("us_deck_metal", 0, 0, 7, 2),
            *wall_rows("us_wall_brownstone", 0, 2, 6, 7, ground_row=True),
            deck("us_deck_metal", 7, 0, 3, 2),
            *wall_rows("us_wall_diner", 7, 2, 6, 3, ground_row=True),
            # Grounded roof skylight, HVAC & radio antenna
            p("us_prop_skylight_2x1", 1, 0),
            p("us_prop_hvac", 4, 0),
            p("us_prop_antenna", 8, 0),
            # Retro signage, garage lift bays & customer office door
            p("us_sign_diner_2x1", 2, 3),
            p("us_win_ribbon", 8, 3),
            p("us_awning_blue_2x1", 7, 4),
            p("m038_door_loading_bay_2x1", 1, 5),
            p("us_win_garage_2x1", 4, 5),
            p("us_door_diner_2x1", 7, 5),
        ],
    })

    # 14. Indoor climbing gym warehouse (10x9)
    buildings.append({
        "id": "m038_climbing_gym_warehouse",
        "nameKo": "실내 클라이밍 짐 창고",
        "nameEn": "Indoor Climbing Gym Warehouse",
        "category": "sports",
        "style": "us-brooklyn-warehouse",
        "interior": "gym",
        "width": 10,
        "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["클라이밍", "볼더링", "실내암벽", "체육관창고", "스포츠로프트", "climbing-gym", "bouldering", "warehouse", "sports"],
        "stamps": [
            # Tall double-height lead-wall hall (0..7, sloped steel roof) + boulder deck wing (7..10)
            *sloped_roof("gl_roof_steel", 0, 0, 7, 3),
            *wall_rows("us_wall_brownstone", 0, 3, 7, 7, ground_row=False),
            *wall_rows("us_wall_glass", 0, 7, 9, 7, ground_row=True),
            deck("us_deck_tar", 7, 1, 3, 2),
            *wall_rows("us_wall_brownstone", 7, 3, 9, 3, ground_row=True),
            # Grounded sawtooth skylight & rooftop hoist truss
            p("m038_prop_sawtooth_skylight_3x1", 1, 1),
            p("m038_prop_hoist_gantry_2x1", 4, 1),
            p("us_prop_hvac", 8, 1),
            # High-bay factory windows, bold marquee & glass gym storefront
            p("m038_win_factory_arch_2x1", 1, 4),
            p("m038_win_factory_arch_2x1", 4, 4),
            p("us_win_sash_lit", 8, 4),
            p("m038_sign_loft_marquee_2x1", 2, 6),
            p("us_win_sash_lit", 8, 6),
            p("us_awning_blue_2x1", 1, 7),
            p("us_win_shop_2x1", 1, 8),
            p("us_door_lobby_2x1", 4, 8),
            p("us_win_shop_2x1", 7, 8),
        ],
    })

    # 15. Antique furniture showroom loft (8x9)
    buildings.append({
        "id": "m038_antique_furniture_loft",
        "nameKo": "앤티크 가구 쇼룸 로프트",
        "nameEn": "Antique Furniture Showroom Loft",
        "category": "commercial",
        "style": "us-soho-loft",
        "interior": "showroom",
        "width": 8,
        "height": 9,
        "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}],
        "tags": ["앤티크가구", "쇼룸", "빈티지가구", "소호로프트", "인테리어샵", "antique-furniture", "showroom", "soho", "loft"],
        "stamps": [
            deck("us_deck_tar", 0, 0, 8, 3),
            *wall_rows("us_wall_artdeco", 0, 3, 6, 8, ground_row=False),
            *wall_rows("us_wall_brownstone", 0, 6, 9, 8, ground_row=True),
            # Water tower, skylight & chimney
            p("us_prop_water_tower_2x2", 1, 0),
            p("us_prop_skylight_2x1", 4, 1),
            p("us_prop_chimney", 6, 1),
            # Projecting bay windows + arched factory showrooms
            p("us_win_bay_2x1", 1, 4),
            p("us_win_bay_2x1", 5, 4),
            p("m038_win_factory_arch_2x1", 1, 6),
            p("m038_sign_loft_marquee_2x1", 3, 6),
            p("m038_win_factory_arch_2x1", 5, 6),
            p("us_awning_green_2x1", 1, 7),
            p("us_awning_green_2x1", 5, 7),
            p("us_win_shop_2x1", 1, 8),
            p("us_door_stoop_2x1", 3, 8),
            p("us_win_shop_2x1", 5, 8),
        ],
    })

    # 16. Brick bottling plant (12x8)
    buildings.append({
        "id": "m038_brick_bottling_plant",
        "nameKo": "벽돌 음료 보틀링 공장",
        "nameEn": "Brick Bottling Plant",
        "category": "industrial",
        "style": "us-brooklyn-warehouse",
        "interior": "factory",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["보틀링공장", "음료공장", "병입공장", "벽돌공장", "산업유산", "bottling-plant", "soda-works", "brick-factory"],
        "stamps": [
            # Tall central brick bottling line (0..8, roof y=0..2)
            deck("us_deck_tar", 0, 0, 8, 3),
            *wall_rows("us_wall_brownstone", 0, 3, 8, 8, ground_row=True),
            # Right concrete shipping annex (8..12, roof y=1..3 = 3 rows)
            deck("us_deck_conc", 8, 1, 4, 3),
            *wall_rows("gl_wall_civic_white", 8, 4, 8, 4, ground_row=True),
            # Grounded silos, sawtooth skylight & chimney
            p("m038_prop_brew_silo_2x2", 1, 0),
            p("m038_prop_sawtooth_skylight_3x1", 4, 1),
            p("us_prop_chimney", 9, 2),
            p("us_prop_hvac", 10, 2),
            # Factory facade with bottling line windows & dual shipping entrances
            p("m038_win_factory_arch_2x1", 1, 4),
            p("m038_win_factory_arch_2x1", 4, 4),
            p("m038_sign_loft_marquee_2x1", 2, 5),
            p("us_win_sash_lit", 6, 5),
            p("gl_win_factory_2x1", 9, 5),
            p("us_door_warehouse_2x1", 2, 7),
            p("gl_win_factory_2x1", 5, 7),
            p("m038_door_loading_bay_2x1", 9, 7),
        ],
    })

    # 17. Lumber & building-supply hall (11x6)
    buildings.append({
        "id": "m038_lumber_supply_hall",
        "nameKo": "목재·건축자재 대형 창고",
        "nameEn": "Lumber & Building-Supply Hall",
        "category": "commercial",
        "style": "us-historic-rail",
        "interior": "warehouse",
        "width": 11,
        "height": 6,
        "doorEvents": [
            {"x": 2, "y": 5, "w": 2, "h": 1},
            {"x": 7, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["목재상", "건축자재", "목재창고", "철물창고", "하드웨어", "lumber-yard", "building-supply", "timber-hall", "hardware"],
        "stamps": [
            # Wide shingle-pitched timber supply hall over clapboard & brick base
            *sloped_roof("us_roof_shingle", 0, 0, 11, 3),
            *wall_rows("us_wall_clapboard", 0, 3, 5, 11, ground_row=False),
            *wall_rows("us_wall_brownstone", 0, 5, 6, 11, ground_row=True),
            # Grounded timber hoist gantry & roof skylights
            p("us_prop_skylight_2x1", 2, 1),
            p("m038_prop_hoist_gantry_2x1", 5, 1),
            p("us_prop_chimney", 9, 1),
            # Supply-hall windows, red awning & twin drive-through bays
            p("gl_win_factory_2x1", 1, 3),
            p("m038_sign_loft_marquee_2x1", 4, 3),
            p("gl_win_factory_2x1", 8, 3),
            p("us_awning_red_2x1", 7, 4),
            p("m038_door_loading_bay_2x1", 2, 5),
            p("us_win_garage_2x1", 4, 5),
            p("us_door_warehouse_2x1", 7, 5),
        ],
    })

    # 18. Modern tech-incubator factory (12x9)
    buildings.append({
        "id": "m038_tech_incubator_factory",
        "nameKo": "테크 인큐베이터 개조 공장",
        "nameEn": "Modern Tech-Incubator Factory",
        "category": "office",
        "style": "us-modern-loft",
        "interior": "office",
        "width": 12,
        "height": 9,
        "doorEvents": [{"x": 8, "y": 8, "w": 2, "h": 1}],
        "tags": ["스타트업", "테크인큐베이터", "코워킹", "개조공장", "IT오피스", "tech-incubator", "startup-hub", "coworking", "loft"],
        "stamps": [
            # Left historic brick factory wing (0..7, roof y=0..2)
            deck("us_deck_tar", 0, 0, 7, 3),
            *wall_rows("us_wall_brownstone", 0, 3, 9, 7, ground_row=True),
            # Right modern glass curtain-wall tech atrium addition (7..12, roof y=1..2 = 2 rows)
            deck("gl_deck_conc", 7, 1, 5, 2),
            *wall_rows("us_wall_glass", 7, 3, 9, 5, ground_row=True),
            # Rooftop solar arrays, sawtooth studio light & glass penthouse
            p("m038_prop_sawtooth_skylight_3x1", 1, 1),
            p("gl_prop_solar_2x1", 4, 1),
            p("gl_prop_penthouse_2x2", 8, 1),
            # Brick arches fused with gleaming tech curtain-glass facade
            p("m038_win_factory_arch_2x1", 1, 4),
            p("m038_win_factory_arch_2x1", 4, 4),
            p("us_win_ribbon", 8, 4),
            p("us_win_ribbon", 9, 4),
            p("us_win_ribbon", 10, 4),
            p("m038_win_factory_arch_2x1", 1, 6),
            p("m038_sign_loft_marquee_2x1", 4, 6),
            p("us_win_ribbon", 8, 6),
            p("us_win_ribbon", 9, 6),
            p("us_win_ribbon", 10, 6),
            p("us_win_shop_2x1", 1, 8),
            p("us_win_shop_2x1", 4, 8),
            p("gl_door_civic_2x1", 8, 8),
        ],
    })

    # 19. Urban hydroponic greenhouse loft (9x8)
    buildings.append({
        "id": "m038_hydroponic_greenhouse_loft",
        "nameKo": "도심 수경재배 온실 로프트",
        "nameEn": "Urban Hydroponic Greenhouse Loft",
        "category": "industrial",
        "style": "us-brooklyn-warehouse",
        "interior": "greenhouse",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["스마트팜", "수경재배", "도심온실", "루프탑농장", "벽돌로프트", "hydroponic", "urban-farm", "greenhouse", "loft"],
        "stamps": [
            # Metal greenhouse deck over upper glass grow-floor & lower brick warehouse base
            deck("us_deck_metal", 0, 0, 9, 3),
            *wall_rows("us_wall_glass", 0, 3, 5, 9, ground_row=False),
            *wall_rows("us_wall_brownstone", 0, 5, 8, 9, ground_row=True),
            # Rooftop water tower, sawtooth greenhouse skylights & solar panel (all inside parapet)
            p("us_prop_water_tower_2x2", 1, 0),
            p("m038_prop_sawtooth_skylight_3x1", 3, 1),
            p("gl_prop_solar_2x1", 6, 1),
            # Sunlit upper hydroponic glasshouse + brick market base
            *[p("gl_win_ribbon", x, 3) for x in range(1, 8)],
            p("m038_win_factory_arch_2x1", 1, 5),
            p("us_win_arched", 4, 5),
            p("m038_win_factory_arch_2x1", 6, 5),
            p("us_awning_green_2x1", 1, 6),
            p("m038_sign_loft_marquee_2x1", 3, 6),
            p("us_awning_green_2x1", 6, 6),
            p("us_win_shop_2x1", 1, 7),
            p("us_door_warehouse_2x1", 3, 7),
            p("us_win_shop_2x1", 6, 7),
        ],
    })

    # 20. Grand waterfront pier warehouse (15x11)
    buildings.append({
        "id": "m038_grand_pier_warehouse",
        "nameKo": "그랜드 워터프론트 부두 창고",
        "nameEn": "Grand Waterfront Pier Warehouse",
        "category": "landmark",
        "style": "us-harbor-landmark",
        "interior": "pier_hall",
        "width": 15,
        "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 2, "h": 1},
            {"x": 12, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["워터프론트", "부두창고", "피어", "랜드마크", "대형벽돌창고", "레드훅", "waterfront", "pier-warehouse", "landmark", "red-hook"],
        "stamps": [
            # Monumental central pitched-slate pier hall (4..11, roof y=0..2 = 3 rows)
            *sloped_roof("us_roof_slate", 4, 0, 7, 3),
            *wall_rows("us_wall_brownstone", 4, 3, 11, 7, ground_row=True),
            # Twin flanking stepped brick pier headhouse wings (0..4 & 11..15, roof y=2..4 = 3 rows)
            deck("us_deck_tar", 0, 2, 4, 3),
            *wall_rows("us_wall_brownstone", 0, 5, 11, 4, ground_row=True),
            deck("us_deck_tar", 11, 2, 4, 3),
            *wall_rows("us_wall_brownstone", 11, 5, 11, 4, ground_row=True),
            # Grounded roof gantry, sawtooth monitor, water tower & mechanical penthouse (all inside parapets)
            p("m038_prop_sawtooth_skylight_3x1", 5, 1),
            p("m038_prop_hoist_gantry_2x1", 8, 1),
            p("us_prop_water_tower_2x2", 1, 2),
            p("us_prop_penthouse_2x2", 12, 2),
            # Rhythmic 3-level pier warehouse fenestration & iron fire escapes
            p("m038_win_factory_arch_2x1", 5, 4),
            p("m038_win_factory_arch_2x1", 8, 4),
            p("m038_win_factory_arch_2x1", 5, 6),
            p("m038_win_factory_arch_2x1", 8, 6),
            p("us_win_arched", 1, 6),
            p("us_win_arched", 2, 6),
            p("us_win_arched", 12, 6),
            p("us_win_arched", 13, 6),
            p("us_prop_fire_escape_1x2", 1, 7),
            p("us_prop_fire_escape_1x2", 13, 7),
            p("us_win_arched", 5, 8),
            p("m038_sign_loft_marquee_2x1", 6, 8),
            p("us_win_arched", 9, 8),
            p("us_awning_red_2x1", 4, 9),
            p("us_awning_red_2x1", 9, 9),
            # Ground floor: flanking freight loading bays + central grand pier portal
            p("m038_door_loading_bay_2x1", 1, 10),
            p("us_win_shop_2x1", 4, 10),
            p("us_door_lobby_2x1", 6, 10),
            p("us_win_shop_2x1", 9, 10),
            p("m038_door_loading_bay_2x1", 12, 10),
        ],
    })

    return buildings


def main() -> None:
    saved_parts = build_bespoke_parts()
    print(f"[{PACK_ID}] Generated {len(saved_parts)} bespoke parts -> {PARTS_DIR.relative_to(REPO)}")
    buildings = build_specs()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
