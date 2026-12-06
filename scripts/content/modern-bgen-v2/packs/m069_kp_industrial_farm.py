"""Pack `m069_kp_industrial_farm` — 북한 협동농장·공장·산업시설 20종 (Global Modern 2,000).

Generates 6 bespoke 16px modular architectural parts (`m069_*`) into:
  tiledata/modern-city/global2000/packs/m069_kp_industrial_farm/parts/
and compiles 20 distinct North Korean cooperative farm offices, grain silos,
textile mills, workshops, factories & industrial buildings via `build_modern_pack` into:
  tiledata/modern-city/global2000/packs/m069_kp_industrial_farm/

Architectural scope (strictly architectural — zero political portraits, zero real slogans):
  - Cooperative farm management halls, concrete grain silos, greenhouses, cold storage,
    dairy barns, forestry sawmills & rural water-pumping stations
  - Pastel-panel & brutalist precast textile mills, light-machinery workshops, tractor depots,
    thermal power turbine halls, coal mine offices, fish canneries, cement/brickworks,
    beverage/noodle plants, ceramic factories, rail cargo depots, shipyards, paper mills,
    and a grand industrial complex headquarters

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio<=0.32)
  - True 2-layer compilation (`pixelDiff=0`)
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

PACK_ID = "m069_kp_industrial_farm"
PACK_CODE = "m069"
REGION = "kp"
PACK_TITLE = "북한 협동농장·공장·산업시설 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Strictly Architectural Industrial & Farm Parts (`m069_*`)
# ---------------------------------------------------------------------------

def make_m069_prop_grain_silo_2x2() -> Image.Image:
    """32x32 twin cylindrical concrete grain/feed silos with steel bridge on roof pad."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    co_out = rc("concrete", 0)
    co_dk = rc("concrete", 1)
    co_lo = rc("concrete", 2)
    co_mid = rc("concrete", 4)
    co_hi = rc("concrete", 5)
    co_top = rc("concrete", 6)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 5)
    st_top = rc("steel", 6)
    tl_lo = rc("teal", 2)
    tl_mid = rc("teal", 4)
    tl_hi = rc("teal", 5)

    # Heavy grounded concrete equipment plinth (x=1..31, y=26..31)
    _fill(im, 1, 27, 31, 31, co_out)
    _fill(im, 2, 26, 30, 30, co_mid)
    _fill(im, 2, 26, 30, 27, co_hi)
    _fill(im, 2, 29, 30, 30, co_lo)

    # Twin cylindrical concrete grain silos (left x=3..14, right x=17..28)
    for sx0 in (3, 17):
        # Conical painted-teal/steel rain cap (y=2..6)
        _fill(im, sx0 + 3, 2, sx0 + 8, 4, st_out)
        _fill(im, sx0 + 1, 4, sx0 + 10, 6, st_out)
        _fill(im, sx0 + 4, 3, sx0 + 7, 4, tl_hi)
        _fill(im, sx0 + 2, 4, sx0 + 9, 6, tl_mid)
        _fill(im, sx0 + 6, 4, sx0 + 9, 6, tl_lo)
        # Main concrete silo drum (y=6..27)
        _fill(im, sx0, 6, sx0 + 11, 27, co_out)
        for y in range(7, 26):
            hoop = y in (11, 16, 21, 25)
            for x in range(sx0 + 1, sx0 + 10):
                dx = x - (sx0 + 1)
                if hoop:
                    col = st_lo if dx < 6 else st_dk
                elif dx <= 1:
                    col = co_hi
                elif dx <= 3:
                    col = co_top
                elif dx <= 6:
                    col = co_mid
                else:
                    col = co_lo
                _set(im, x, y, col)
        # Vertical grain elevator ladder/chute rib on right side of drum
        _fill(im, sx0 + 8, 7, sx0 + 10, 26, co_dk)
        for ly in range(8, 25, 3):
            _set(im, sx0 + 8, ly, st_hi)

    # Overhead steel auger conveyor bridge linking twin silo crowns (x=11..20, y=5..9)
    _fill(im, 11, 5, 20, 9, st_out)
    _fill(im, 12, 6, 19, 8, st_mid)
    _fill(im, 12, 6, 19, 7, st_top)
    # Lower structural tie-beam & inspection chute between silos
    _fill(im, 13, 17, 18, 21, st_out)
    _fill(im, 14, 18, 17, 20, st_mid)
    _set(im, 15, 18, st_hi)
    return im


def make_m069_prop_sawtooth_northlight_3x1() -> Image.Image:
    """48x16 3-bay industrial sawtooth north-light skylight monitor grounded on steel curb."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 5)
    st_top = rc("steel", 6)
    gl_dk = rc("glass", 2)
    gl_mid = rc("glass", 4)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    co_lo = rc("concrete", 2)
    co_mid = rc("concrete", 4)
    co_hi = rc("concrete", 5)

    # Continuous grounded concrete/steel roof curb (x=1..47, y=12..15)
    _fill(im, 1, 13, 47, 16, st_out)
    _fill(im, 2, 12, 46, 15, co_mid)
    _fill(im, 2, 12, 46, 13, co_hi)
    _fill(im, 2, 14, 46, 15, co_lo)

    # 3 crisp sawtooth factory bays (x0 = 2, 17, 32; 14px wide each)
    for bx0 in (2, 17, 32):
        _fill(im, bx0, 2, bx0 + 14, 13, st_out)
        # Glazed north-light vertical monitor window (left side of bay)
        _fill(im, bx0 + 1, 3, bx0 + 9, 12, gl_mid)
        _fill(im, bx0 + 1, 3, bx0 + 9, 5, gl_hi)
        _fill(im, bx0 + 2, 4, bx0 + 5, 6, gl_lt)
        _fill(im, bx0 + 1, 10, bx0 + 9, 12, gl_dk)
        # Steel mullion ribs
        _fill(im, bx0 + 3, 3, bx0 + 4, 12, st_dk)
        _fill(im, bx0 + 6, 3, bx0 + 7, 12, st_dk)
        _fill(im, bx0 + 1, 7, bx0 + 9, 8, st_lo)
        # Corrugated metal back-slope (right side of bay)
        _fill(im, bx0 + 9, 3, bx0 + 13, 12, st_mid)
        _fill(im, bx0 + 9, 3, bx0 + 11, 12, st_hi)
        _fill(im, bx0 + 12, 4, bx0 + 13, 12, st_lo)
        for ry in range(4, 12, 2):
            _set(im, bx0 + 10, ry, st_top)
            _set(im, bx0 + 11, ry, st_lo)
        # Sawtooth ridge flashing cap
        _fill(im, bx0 + 1, 2, bx0 + 10, 3, st_top)
        _fill(im, bx0 + 10, 2, bx0 + 13, 3, st_hi)
        # Valley drainage gutter
        _fill(im, bx0 + 13, 8, bx0 + 15, 13, st_dk)
    return im


def make_m069_prop_boiler_stack_2x2() -> Image.Image:
    """32x32 industrial boiler housing & banded concrete-brick smokestack on roof pad."""
    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    co_out = rc("concrete", 0)
    co_dk = rc("concrete", 1)
    co_lo = rc("concrete", 2)
    co_mid = rc("concrete", 4)
    co_hi = rc("concrete", 5)
    co_top = rc("concrete", 6)
    br_lo = rc("brick", 2)
    br_mid = rc("brick", 3)
    br_hi = rc("brick", 4)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 5)
    wh = rc("white", 6)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 4)

    # Heavy grounded concrete boiler-pad base (x=1..31, y=26..31)
    _fill(im, 1, 27, 31, 31, co_out)
    _fill(im, 2, 26, 30, 30, co_mid)
    _fill(im, 2, 26, 30, 27, co_hi)
    _fill(im, 2, 29, 30, 30, co_lo)

    # Left brick-and-concrete boiler intake box (x=2..14, y=14..27)
    _fill(im, 2, 14, 15, 27, co_out)
    _fill(im, 3, 15, 14, 17, co_hi)
    _fill(im, 3, 17, 14, 26, br_mid)
    _fill(im, 3, 17, 6, 26, br_hi)
    _fill(im, 11, 17, 14, 26, br_lo)
    # Boiler louver vents
    for vy in (19, 22):
        _fill(im, 5, vy, 12, vy + 2, st_dk)
        _fill(im, 5, vy, 12, vy + 1, st_lo)
    # Overhead steel exhaust flue duct from boiler box into main stack
    _fill(im, 12, 15, 18, 21, st_out)
    _fill(im, 13, 16, 17, 20, st_mid)
    _fill(im, 13, 16, 17, 17, st_hi)

    # Tall tapered concrete smokestack with aviation red/white warning bands (x=16..28, y=1..27)
    # Crown lip (y=1..3)
    _fill(im, 18, 1, 26, 4, st_out)
    _fill(im, 19, 2, 25, 3, st_dk)
    # Tapered shaft (y=3..27)
    for y in range(3, 27):
        if y < 10:
            x0, x1 = 18, 26
        elif y < 18:
            x0, x1 = 17, 27
        else:
            x0, x1 = 16, 28
        _fill(im, x0, y, x1, y + 1, co_out)
        # Aviation safety striping near crown (purely industrial warning paint)
        is_red = y in (4, 5, 8, 9)
        is_white = y in (6, 7)
        for x in range(x0 + 1, x1 - 1):
            dx = x - (x0 + 1)
            span = (x1 - 1) - (x0 + 1)
            if is_red:
                col = rd_hi if dx < span // 2 else rd_mid
            elif is_white:
                col = wh if dx < span // 2 else co_hi
            elif y in (14, 20):
                col = st_lo if dx < span // 2 else st_dk
            elif dx <= 1:
                col = co_top
            elif dx < span // 2:
                col = co_hi
            elif dx < span - 2:
                col = co_mid
            else:
                col = co_lo
            _set(im, x, y, col)
    # Base access hatch on stack plinth
    _fill(im, 20, 22, 24, 26, co_dk)
    _fill(im, 21, 23, 23, 26, st_mid)
    return im


def make_m069_prop_greenhouse_arch_3x1() -> Image.Image:
    """48x16 3-bay arched steel-and-glass hydroponic greenhouse roof monitor."""
    im = Image.new("RGBA", (48, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 5)
    st_top = rc("steel", 6)
    gl_dk = rc("glass", 2)
    gl_mid = rc("glass", 4)
    gl_hi = rc("glass", 5)
    gl_lt = rc("glass", 6)
    gr_lo = rc("green", 2)
    gr_mid = rc("green", 3)
    co_lo = rc("concrete", 2)
    co_mid = rc("concrete", 4)
    co_hi = rc("concrete", 5)

    # Continuous grounded concrete foundation curb (x=1..47, y=12..15)
    _fill(im, 1, 13, 47, 16, st_out)
    _fill(im, 2, 12, 46, 15, co_mid)
    _fill(im, 2, 12, 46, 13, co_hi)
    _fill(im, 2, 14, 46, 15, co_lo)

    # 3 arched glasshouse hoop bays (x0 = 2, 17, 32; 14px wide each)
    for bx0 in (2, 17, 32):
        # Arched steel silhouette
        _fill(im, bx0 + 3, 2, bx0 + 11, 4, st_out)
        _fill(im, bx0 + 1, 4, bx0 + 13, 6, st_out)
        _fill(im, bx0, 6, bx0 + 14, 13, st_out)
        # Translucent arched sky glazing
        _fill(im, bx0 + 4, 3, bx0 + 10, 4, gl_lt)
        _fill(im, bx0 + 2, 4, bx0 + 12, 7, gl_hi)
        _fill(im, bx0 + 1, 7, bx0 + 13, 12, gl_mid)
        # Subtle interior hydroponic crop rows visible behind lower glass
        _fill(im, bx0 + 2, 9, bx0 + 12, 12, gr_lo)
        for gx in (bx0 + 3, bx0 + 7, bx0 + 10):
            _fill(im, gx, 9, gx + 2, 11, gr_mid)
        # Glass reflection catchlight on upper-left arc
        _set(im, bx0 + 3, 5, gl_lt)
        _set(im, bx0 + 4, 4, gl_lt)
        _set(im, bx0 + 11, 10, gl_dk)
        # Crisp steel hoop mullions & ridge purlin
        _fill(im, bx0 + 6, 3, bx0 + 8, 12, st_mid)
        _fill(im, bx0 + 6, 3, bx0 + 7, 12, st_top)
        _fill(im, bx0 + 1, 7, bx0 + 13, 8, st_dk)
        _set(im, bx0 + 2, 7, st_hi)
        _set(im, bx0 + 11, 7, st_hi)
        # Gutter joining adjacent hoops
        _fill(im, bx0 + 13, 9, bx0 + 15, 13, st_dk)
    return im


def make_m069_door_tractor_bay_2x1() -> Image.Image:
    """32x16 industrial tractor depot & workshop double sliding steel bay door (door_cavity)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 5)
    co_lo = rc("concrete", 2)
    co_mid = rc("concrete", 4)
    co_hi = rc("concrete", 5)
    tl_dk = rc("teal", 1)
    tl_lo = rc("teal", 2)
    tl_mid = rc("teal", 3)
    tl_hi = rc("teal", 4)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    as_dk = rc("asphalt", 1)

    # Heavy concrete lintel & overhead steel sliding track (y=0..4)
    _fill(im, 1, 0, 31, 4, st_out)
    _fill(im, 2, 1, 30, 3, co_mid)
    _fill(im, 2, 1, 30, 2, co_hi)
    # Twin amber safety bay lamps on lintel
    _fill(im, 5, 1, 7, 3, yl_mid)
    _set(im, 5, 1, yl_hi)
    _fill(im, 25, 1, 27, 3, yl_mid)
    _set(im, 25, 1, yl_hi)

    # Outer industrial jamb frame (y=4..16)
    _fill(im, 1, 4, 31, 16, st_out)
    _fill(im, 2, 4, 4, 15, co_mid)
    _fill(im, 2, 4, 3, 15, co_hi)
    _fill(im, 28, 4, 30, 15, co_lo)
    # Industrial green-teal double sliding hangar doors (x=4..28, y=4..14)
    _fill(im, 4, 4, 28, 15, tl_lo)
    # Subtle horizontal corrugation & vertical panel ribs
    for y in range(5, 14, 2):
        _fill(im, 5, y, 27, y + 1, tl_mid)
    _fill(im, 5, 5, 15, 6, tl_hi)
    _fill(im, 17, 5, 27, 6, tl_hi)
    # Upper glazed steel transom window strip in each door leaf (y=6..8)
    _fill(im, 6, 6, 14, 8, st_dk)
    _fill(im, 7, 6, 13, 8, st_hi)
    _fill(im, 10, 6, 11, 8, st_dk)
    _fill(im, 18, 6, 26, 8, st_dk)
    _fill(im, 19, 6, 25, 8, st_hi)
    _fill(im, 22, 6, 23, 8, st_dk)
    # Center vertical meeting seam & steel handles
    _fill(im, 15, 4, 17, 15, st_dk)
    _fill(im, 14, 10, 15, 12, st_hi)
    _fill(im, 17, 10, 18, 12, st_hi)
    # Lower steel kickplate & concrete drive-in threshold (y=13..15)
    _fill(im, 4, 13, 28, 14, tl_dk)
    _fill(im, 2, 14, 30, 16, co_mid)
    _fill(im, 4, 15, 28, 16, as_dk)
    return im


def make_m069_sign_coop_fascia_2x1() -> Image.Image:
    """32x16 geometric architectural cooperative/factory facade plaque (no slogans/portraits)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_hi = rc("steel", 5)
    tl_out = rc("teal", 0)
    tl_lo = rc("teal", 2)
    tl_mid = rc("teal", 3)
    tl_hi = rc("teal", 4)
    cr_lo = rc("cream", 2)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 6)
    co_lo = rc("concrete", 2)
    yl_mid = rc("yellow", 4)

    # Molded architectural concrete & teal signboard frame (x=1..31, y=2..14)
    _fill(im, 1, 2, 31, 14, tl_out)
    _fill(im, 2, 3, 30, 13, tl_mid)
    _fill(im, 2, 3, 30, 4, tl_hi)
    _fill(im, 2, 12, 30, 13, tl_lo)
    # Recessed cream architectural inner tablet
    _fill(im, 4, 5, 28, 11, cr_mid)
    _fill(im, 4, 5, 28, 6, cr_hi)
    _fill(im, 4, 10, 28, 11, cr_lo)
    # Clean geometric industrial cog/bar architectural divider motif (purely abstract)
    _fill(im, 6, 7, 10, 9, tl_lo)
    _set(im, 7, 7, yl_mid)
    _set(im, 8, 8, yl_mid)
    _fill(im, 12, 7, 26, 8, tl_lo)
    _fill(im, 12, 9, 23, 10, co_lo)
    # Corner mounting bolts & subtle drop shadow
    for bx, by in ((2, 3), (29, 3), (2, 12), (29, 12)):
        _set(im, bx, by, st_hi)
    _fill(im, 2, 14, 30, 15, st_dk)
    _set(im, 1, 14, st_out)
    return im


def build_bespoke_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m069_prop_grain_silo_2x2": make_m069_prop_grain_silo_2x2,
        "m069_prop_sawtooth_northlight_3x1": make_m069_prop_sawtooth_northlight_3x1,
        "m069_prop_boiler_stack_2x2": make_m069_prop_boiler_stack_2x2,
        "m069_prop_greenhouse_arch_3x1": make_m069_prop_greenhouse_arch_3x1,
        "m069_door_tractor_bay_2x1": make_m069_door_tractor_bay_2x1,
        "m069_sign_coop_fascia_2x1": make_m069_sign_coop_fascia_2x1,
    }
    saved: list[Path] = []
    for name, fn in builders.items():
        im = fn()
        saved.append(save_modern_part(im, PARTS_DIR / f"{name}.png", check_dark0=True))
    return saved


# ---------------------------------------------------------------------------
# Stamp Helpers (Clean, Composable, >= 2 Roof Rows, Zero Floating Parts)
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
# 20 Distinct North Korean Cooperative Farms, Mills & Industrial Buildings
# ---------------------------------------------------------------------------

def build_specs() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Cooperative farm management hall (9x7)
    buildings.append({
        "id": "m069_coop_farm_mgmt_hall",
        "nameKo": "협동농장 관리위원회 청사",
        "nameEn": "Cooperative Farm Management Hall",
        "category": "civic",
        "style": "kp-coop-farm",
        "interior": "office",
        "width": 9,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["협동농장", "관리위원회", "농촌청사", "농장사무소", "cooperative-farm", "farm-office", "rural-hall"],
        "stamps": [
            *sloped_roof("kp_roof_green", 0, 0, 9, 3),
            *wall_rows("kp_wall_cream", 0, 3, 7, 9, ground_row=True),
            # Grounded rooftop solar array & dispatch antenna on solid slope row y=1
            p("kp_prop_solar_2x1", 2, 1),
            p("kp_prop_antenna", 6, 1),
            # Upper monumental & casement office windows
            p("kp_win_casement_lit", 1, 4),
            p("kp_win_monument_arch", 3, 4),
            p("kp_win_monument_arch", 5, 4),
            p("kp_win_casement_lit", 7, 4),
            # Architectural fascia plaque & ground colonnade entrance
            p("m069_sign_coop_fascia_2x1", 3, 5),
            p("kp_win_casement", 1, 6),
            p("kp_door_colonnade_2x1", 3, 6),
            p("kp_win_casement", 6, 6),
            p("kp_win_casement", 7, 6),
        ],
    })

    # 2. Concrete grain silo & warehouse (10x8)
    buildings.append({
        "id": "m069_concrete_grain_silo",
        "nameKo": "콘크리트 곡물 사일로·양곡 창고",
        "nameEn": "Concrete Grain Silo & Warehouse",
        "category": "industrial",
        "style": "kp-coop-farm",
        "interior": "warehouse",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 1, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["곡물사일로", "양곡창고", "협동농장", "콘크리트창고", "grain-silo", "warehouse", "agriculture"],
        "stamps": [
            # Left taller concrete silo headhouse (0..5, deck y=0..2 = 3 rows)
            deck("kp_deck_conc", 0, 0, 5, 3),
            *wall_rows("kp_wall_panel", 0, 3, 8, 5, ground_row=True),
            # Right pitched-slate grain storage wing (5..10, roof y=2..4 = 3 rows)
            *sloped_roof("kp_roof_slate", 5, 2, 5, 3),
            *wall_rows("kp_wall_rural", 5, 5, 8, 5, ground_row=True),
            # Twin concrete grain silos & steel roof vent tank (all on solid roof cells)
            p("m069_prop_grain_silo_2x2", 1, 0),
            p("kp_prop_tank", 3, 1),
            p("gl_prop_skylight_2x1", 6, 3),
            # Facade openings & tractor loading entrance
            p("kp_win_casement", 1, 4),
            p("kp_win_casement", 3, 4),
            p("m069_sign_coop_fascia_2x1", 1, 5),
            p("kp_win_casement", 6, 5),
            p("kp_win_casement", 8, 5),
            p("kp_door_rural_1x1", 2, 7),
            p("m069_door_tractor_bay_2x1", 6, 7),
        ],
    })

    # 3. Textile & silk weaving factory (12x8)
    buildings.append({
        "id": "m069_textile_silk_mill",
        "nameKo": "방직·견직물 공장",
        "nameEn": "Textile & Silk Weaving Factory",
        "category": "industrial",
        "style": "kp-light-industry",
        "interior": "factory",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["방직공장", "견직물", "섬유공장", "경공업", "톱니지붕", "textile-mill", "silk-factory", "weaving"],
        "stamps": [
            # Left main sawtooth weaving hall (0..8, deck y=0..2 = 3 rows)
            deck("kp_deck_teal", 0, 0, 8, 3),
            *wall_rows("kp_wall_mint", 0, 3, 6, 8, ground_row=False),
            *wall_rows("kp_wall_panel", 0, 6, 8, 8, ground_row=True),
            # Right stepped administration & dye wing (8..12, deck y=1..3 = 3 rows)
            deck("kp_deck_conc", 8, 1, 4, 3),
            *wall_rows("kp_wall_cream", 8, 4, 8, 4, ground_row=True),
            # Twin industrial sawtooth monitors + rooftop mechanical penthouse
            p("m069_prop_sawtooth_northlight_3x1", 1, 1),
            p("m069_prop_sawtooth_northlight_3x1", 4, 1),
            p("kp_prop_penthouse_2x2", 9, 1),
            # Broad factory glazing & architectural fascia
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 4, 4),
            p("kp_win_ribbon", 6, 4),
            p("kp_win_casement_lit", 9, 5),
            p("kp_win_casement_lit", 10, 5),
            p("m069_sign_coop_fascia_2x1", 2, 6),
            p("kp_awning_teal_2x1", 5, 6),
            p("kp_door_apt_2x1", 2, 7),
            p("gl_win_factory_2x1", 5, 7),
            p("gl_door_loading_2x1", 9, 7),
        ],
    })

    # 4. Light-machinery workshop hall (11x7)
    buildings.append({
        "id": "m069_light_machinery_hall",
        "nameKo": "경공업 기계공작소",
        "nameEn": "Light-Machinery Workshop Hall",
        "category": "industrial",
        "style": "kp-heavy-industry",
        "interior": "workshop",
        "width": 11,
        "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 8, "y": 6, "w": 1, "h": 1},
        ],
        "tags": ["기계공작소", "공작기계", "작업장", "공장", "machinery", "workshop", "metalwork"],
        "stamps": [
            # Main pitched steel machine hall (0..7, roof y=0..2 = 3 rows)
            *sloped_roof("gl_roof_steel", 0, 0, 7, 3),
            *wall_rows("gl_wall_industrial", 0, 3, 7, 7, ground_row=True),
            # Right flat concrete toolroom & office annex (7..11, deck y=1..2 = 2 rows)
            deck("gl_deck_steel", 7, 1, 4, 2),
            *wall_rows("kp_wall_panel", 7, 3, 7, 4, ground_row=True),
            # Sawtooth monitor on solid slope row y=1 + HVAC & exhaust stack
            p("m069_prop_sawtooth_northlight_3x1", 2, 1),
            p("kp_prop_hvac", 8, 1),
            p("kp_prop_chimney", 9, 1),
            # Workshop windows & heavy bay entrance
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 4, 4),
            p("kp_win_casement", 8, 4),
            p("kp_win_casement_lit", 9, 4),
            p("m069_sign_coop_fascia_2x1", 2, 5),
            p("m069_door_tractor_bay_2x1", 2, 6),
            p("kp_win_casement", 5, 6),
            p("kp_door_rural_1x1", 8, 6),
        ],
    })

    # 5. Tractor & agricultural repair depot (10x6)
    buildings.append({
        "id": "m069_tractor_repair_depot",
        "nameKo": "뜨락또르·농기계 수리소",
        "nameEn": "Tractor & Agricultural Repair Depot",
        "category": "industrial",
        "style": "kp-coop-farm",
        "interior": "garage",
        "width": 10,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 4, "y": 5, "w": 2, "h": 1},
            {"x": 8, "y": 5, "w": 1, "h": 1},
        ],
        "tags": ["트랙터", "뜨락또르", "농기계수리소", "정비고", "협동농장", "tractor-depot", "repair-shop", "farm-garage"],
        "stamps": [
            # Left wide repair shed (0..7, sloped slate roof y=0..1 = 2 rows)
            *sloped_roof("kp_roof_slate", 0, 0, 7, 2),
            *wall_rows("kp_wall_rural", 0, 2, 6, 7, ground_row=True),
            # Right concrete parts office (7..10, deck y=1..2 = 2 rows)
            deck("kp_deck_conc", 7, 1, 3, 2),
            *wall_rows("kp_wall_panel", 7, 3, 6, 3, ground_row=True),
            # Grounded skylight & chimney on solid eave/deck cells
            p("gl_prop_skylight_2x1", 2, 1),
            p("kp_prop_chimney", 8, 1),
            # Upper clerestory & signage
            p("kp_win_casement", 1, 3),
            p("m069_sign_coop_fascia_2x1", 3, 3),
            p("kp_win_casement_lit", 8, 3),
            # Dual tractor bay doors + parts counter door
            p("m069_door_tractor_bay_2x1", 1, 5),
            p("m069_door_tractor_bay_2x1", 4, 5),
            p("kp_door_rural_1x1", 8, 5),
        ],
    })

    # 6. Thermal power-station turbine hall (13x10)
    buildings.append({
        "id": "m069_thermal_power_turbine",
        "nameKo": "화력발전소 터빈동",
        "nameEn": "Thermal Power-Station Turbine Hall",
        "category": "industrial",
        "style": "kp-heavy-industry",
        "interior": "power_plant",
        "width": 13,
        "height": 10,
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 10, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["화력발전소", "터빈동", "발전소", "굴뚝", "중공업", "thermal-power", "turbine-hall", "power-station"],
        "stamps": [
            # Main tall concrete turbine hall (0..9, deck y=0..2 = 3 rows)
            deck("gl_deck_conc", 0, 0, 9, 3),
            *wall_rows("gl_wall_industrial", 0, 3, 7, 9, ground_row=False),
            *wall_rows("kp_wall_panel", 0, 7, 10, 9, ground_row=True),
            # Right switchgear & transformer wing (9..13, deck y=2..4 = 3 rows)
            deck("gl_deck_steel", 9, 2, 4, 3),
            *wall_rows("kp_wall_panel", 9, 5, 10, 4, ground_row=True),
            # Boiler smokestack, industrial cooling tower, HVAC, storage tank & mast
            p("m069_prop_boiler_stack_2x2", 1, 0),
            p("gl_prop_cooling_tower_2x2", 4, 0),
            p("kp_prop_hvac", 7, 1),
            p("kp_prop_tank", 10, 3),
            p("kp_prop_antenna", 11, 3),
            # Tall industrial clerestory factory glazing
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 4, 4),
            p("gl_win_factory_2x1", 6, 4),
            p("gl_win_factory_2x1", 1, 6),
            p("gl_win_factory_2x1", 4, 6),
            p("gl_win_factory_2x1", 6, 6),
            p("kp_win_ribbon", 10, 6),
            p("kp_win_ribbon", 11, 6),
            p("m069_sign_coop_fascia_2x1", 5, 8),
            p("gl_door_loading_2x1", 2, 9),
            p("gl_win_factory_2x1", 5, 9),
            p("gl_door_civic_2x1", 10, 9),
        ],
    })

    # 7. Coal & mineral mine office (8x7)
    buildings.append({
        "id": "m069_coal_mine_office",
        "nameKo": "탄광·광업소 관리동",
        "nameEn": "Coal & Mineral Mine Office",
        "category": "industrial",
        "style": "kp-heavy-industry",
        "interior": "office",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["탄광", "광업소", "광산사무소", "관리동", "coal-mine", "mining-office", "industrial-office"],
        "stamps": [
            deck("kp_deck_conc", 0, 0, 8, 3),
            *wall_rows("kp_wall_panel", 0, 3, 5, 8, ground_row=False),
            *wall_rows("gl_wall_industrial", 0, 5, 7, 8, ground_row=True),
            # Rooftop hoist penthouse, heating chimney & radio mast
            p("kp_prop_penthouse_2x2", 1, 0),
            p("kp_prop_chimney", 4, 1),
            p("kp_prop_antenna", 6, 1),
            # Utilitarian dispatch office windows & signage
            p("kp_win_casement", 1, 4),
            p("kp_win_casement_lit", 3, 4),
            p("kp_win_casement_lit", 4, 4),
            p("kp_win_casement", 6, 4),
            p("m069_sign_coop_fascia_2x1", 3, 5),
            p("kp_win_casement", 1, 6),
            p("kp_door_apt_2x1", 3, 6),
            p("kp_win_casement", 6, 6),
        ],
    })

    # 8. Harbor fish-canning plant (11x7)
    buildings.append({
        "id": "m069_harbor_fish_cannery",
        "nameKo": "항구 수산물 통조림 공장",
        "nameEn": "Harbor Fish-Canning Plant",
        "category": "industrial",
        "style": "kp-coastal-industry",
        "interior": "factory",
        "width": 11,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 8, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["수산물공장", "통조림공장", "어항", "수산사업소", "fish-cannery", "seafood-plant", "harbor"],
        "stamps": [
            # Left main canning hall (0..7, pitched teal roof y=0..2 = 3 rows)
            *sloped_roof("gl_roof_teal", 0, 0, 7, 3),
            *wall_rows("kp_wall_mint", 0, 3, 5, 7, ground_row=False),
            *wall_rows("kp_wall_panel", 0, 5, 7, 7, ground_row=True),
            # Right refrigeration & shipping annex (7..11, teal deck y=1..2 = 2 rows)
            deck("kp_deck_teal", 7, 1, 4, 2),
            *wall_rows("kp_wall_cream", 7, 3, 7, 4, ground_row=True),
            # Skylight, brine tank & chiller unit
            p("gl_prop_skylight_2x1", 2, 1),
            p("kp_prop_chimney", 5, 1),
            p("kp_prop_tank", 8, 1),
            p("kp_prop_hvac", 9, 1),
            # Facade glazing, teal coastal awning & dual doors
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 4, 4),
            p("kp_win_casement_lit", 8, 4),
            p("kp_win_casement", 9, 4),
            p("m069_sign_coop_fascia_2x1", 4, 5),
            p("kp_awning_teal_2x1", 8, 5),
            p("gl_door_loading_2x1", 1, 6),
            p("kp_win_shop_2x1", 4, 6),
            p("kp_door_shop_2x1", 8, 6),
        ],
    })

    # 9. Cement & brickworks hall (12x9)
    buildings.append({
        "id": "m069_cement_brickworks",
        "nameKo": "시멘트·벽돌 공장",
        "nameEn": "Cement & Brickworks Hall",
        "category": "industrial",
        "style": "kp-heavy-industry",
        "interior": "factory",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 8, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["시멘트공장", "벽돌공장", "건재공장", "요업", "cement-plant", "brickworks", "kiln"],
        "stamps": [
            # Left tall rotary-kiln & flue tower (0..5, concrete deck y=0..2 = 3 rows)
            deck("gl_deck_conc", 0, 0, 5, 3),
            *wall_rows("gl_wall_industrial", 0, 3, 9, 5, ground_row=True),
            # Right broad brick-molding & clinker hall (5..12, concrete deck y=2..4 = 3 rows)
            deck("kp_deck_conc", 5, 2, 7, 3),
            *wall_rows("kp_wall_panel", 5, 5, 9, 7, ground_row=True),
            # Heavy kiln smokestack, cement hopper silos & sawtooth monitor
            p("m069_prop_boiler_stack_2x2", 1, 0),
            p("kp_prop_chimney", 3, 1),
            p("m069_prop_grain_silo_2x2", 6, 2),
            p("m069_prop_sawtooth_northlight_3x1", 8, 3),
            # Industrial openings & wide loading gates
            p("gl_win_factory_2x1", 1, 4),
            p("kp_win_casement", 1, 6),
            p("kp_win_casement", 3, 6),
            p("gl_win_factory_2x1", 6, 6),
            p("gl_win_factory_2x1", 9, 6),
            p("m069_sign_coop_fascia_2x1", 6, 7),
            p("m069_door_tractor_bay_2x1", 1, 8),
            p("gl_door_loading_2x1", 8, 8),
        ],
    })

    # 10. Fruit-orchard cold-storage warehouse (8x7)
    buildings.append({
        "id": "m069_orchard_cold_storage",
        "nameKo": "과수원 저온저장 창고",
        "nameEn": "Fruit-Orchard Cold-Storage Warehouse",
        "category": "industrial",
        "style": "kp-coop-farm",
        "interior": "warehouse",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["과수원", "저온저장고", "사과창고", "냉장창고", "협동농장", "orchard", "cold-storage", "fruit-warehouse"],
        "stamps": [
            deck("kp_deck_cream", 0, 0, 8, 3),
            *wall_rows("kp_wall_cream", 0, 3, 5, 8, ground_row=False),
            *wall_rows("kp_wall_rural", 0, 5, 7, 8, ground_row=True),
            # Grounded refrigeration condensers & rooftop solar panel on solid row y=1
            p("kp_prop_hvac", 1, 1),
            p("kp_prop_solar_2x1", 3, 1),
            p("kp_prop_hvac", 6, 1),
            # High insulated vents, awning & loading bay
            p("kp_win_casement", 1, 4),
            p("m069_sign_coop_fascia_2x1", 3, 4),
            p("kp_win_casement", 6, 4),
            p("kp_awning_red_2x1", 3, 5),
            p("kp_win_casement", 1, 6),
            p("gl_door_loading_2x1", 3, 6),
            p("kp_win_casement", 6, 6),
        ],
    })

    # 11. Forestry & sawmill timber shed (9x6)
    buildings.append({
        "id": "m069_forestry_sawmill_shed",
        "nameKo": "임업·제재소 목재 가공장",
        "nameEn": "Forestry & Sawmill Timber Shed",
        "category": "industrial",
        "style": "kp-rural-industry",
        "interior": "workshop",
        "width": 9,
        "height": 6,
        "doorEvents": [
            {"x": 2, "y": 5, "w": 2, "h": 1},
            {"x": 6, "y": 5, "w": 1, "h": 1},
        ],
        "tags": ["임업", "제재소", "목재가공", "산림사업소", "forestry", "sawmill", "timber-shed"],
        "stamps": [
            *sloped_roof("kp_roof_giwa", 0, 0, 9, 3),
            *wall_rows("kp_wall_rural", 0, 3, 6, 9, ground_row=True),
            # Sawdust boiler chimney & ridge skylight on solid slope row y=1
            p("kp_prop_chimney", 1, 1),
            p("gl_prop_skylight_2x1", 4, 1),
            # Timber workshop clerestory & wide haul bay
            p("kp_win_casement", 1, 4),
            p("m069_sign_coop_fascia_2x1", 3, 4),
            p("kp_win_casement_lit", 6, 4),
            p("kp_win_casement", 7, 4),
            p("m069_door_tractor_bay_2x1", 2, 5),
            p("kp_door_rural_1x1", 6, 5),
        ],
    })

    # 12. Greenhouse & hydroponic farm hall (10x7)
    buildings.append({
        "id": "m069_greenhouse_hydroponic",
        "nameKo": "유리온실·수경재배 농장",
        "nameEn": "Greenhouse & Hydroponic Farm Hall",
        "category": "industrial",
        "style": "kp-coop-farm",
        "interior": "greenhouse",
        "width": 10,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["온실농장", "유리온실", "수경재배", "남새온실", "협동농장", "greenhouse", "hydroponic", "agritech"],
        "stamps": [
            deck("kp_deck_teal", 0, 0, 10, 3),
            *wall_rows("gl_wall_glass_dubai", 0, 3, 5, 10, ground_row=False),
            *wall_rows("kp_wall_cream", 0, 5, 7, 10, ground_row=True),
            # Twin arched hydroponic glasshouse monitors & irrigation water tank
            p("m069_prop_greenhouse_arch_3x1", 1, 1),
            p("kp_prop_tank", 4, 1),
            p("m069_prop_greenhouse_arch_3x1", 6, 1),
            # Continuous sunlit upper greenhouse ribbon glazing
            *[p("kp_win_ribbon", x, 3) for x in range(1, 9)],
            p("m069_sign_coop_fascia_2x1", 4, 5),
            p("kp_awning_teal_2x1", 1, 5),
            p("kp_awning_teal_2x1", 7, 5),
            p("kp_win_shop_2x1", 1, 6),
            p("kp_door_shop_2x1", 4, 6),
            p("kp_win_shop_2x1", 7, 6),
        ],
    })

    # 13. Beverage & noodle processing factory (10x8)
    buildings.append({
        "id": "m069_beverage_noodle_plant",
        "nameKo": "음료·식료품 가공공장",
        "nameEn": "Beverage & Noodle Processing Factory",
        "category": "industrial",
        "style": "kp-light-industry",
        "interior": "factory",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["식료품공장", "음료공장", "제면공장", "경공업", "food-factory", "beverage-plant", "noodle-factory"],
        "stamps": [
            deck("kp_deck_cream", 0, 0, 10, 3),
            *wall_rows("kp_wall_coral", 0, 3, 6, 10, ground_row=False),
            *wall_rows("kp_wall_cream", 0, 6, 8, 10, ground_row=True),
            # Flour/sugar silo pair, sawtooth daylight monitor & chiller unit
            p("m069_prop_grain_silo_2x2", 1, 0),
            p("m069_prop_sawtooth_northlight_3x1", 4, 1),
            p("kp_prop_hvac", 8, 1),
            # Coral-pastel industrial facade with clean horizontal window rhythm
            p("kp_win_ribbon", 1, 4),
            p("kp_win_ribbon", 2, 4),
            p("gl_win_factory_2x1", 4, 4),
            p("kp_win_ribbon", 7, 4),
            p("kp_win_ribbon", 8, 4),
            p("m069_sign_coop_fascia_2x1", 4, 5),
            p("kp_awning_teal_2x1", 6, 6),
            p("gl_door_loading_2x1", 1, 7),
            p("kp_win_casement_lit", 4, 7),
            p("kp_door_apt_2x1", 6, 7),
        ],
    })

    # 14. Rural water-pumping station (5x5)
    buildings.append({
        "id": "m069_rural_water_pump",
        "nameKo": "농촌 양수장·관개 펌프장",
        "nameEn": "Rural Water-Pumping Station",
        "category": "industrial",
        "style": "kp-coop-farm",
        "interior": "utility",
        "width": 5,
        "height": 5,
        "doorEvents": [{"x": 2, "y": 4, "w": 1, "h": 1}],
        "tags": ["양수장", "펌프장", "관개시설", "농촌시설", "water-pump", "irrigation", "pumping-station"],
        "stamps": [
            *sloped_roof("kp_roof_slate", 0, 0, 5, 2),
            *wall_rows("kp_wall_rural", 0, 2, 5, 5, ground_row=True),
            # Grounded pressure header tank on solid eave cell (2,1)
            p("kp_prop_tank", 2, 1),
            p("kp_win_casement", 1, 3),
            p("kp_win_casement", 3, 3),
            p("kp_door_rural_1x1", 2, 4),
        ],
    })

    # 15. Ceramic & porcelain factory (10x8)
    buildings.append({
        "id": "m069_ceramic_porcelain_factory",
        "nameKo": "도자기·요업 공장",
        "nameEn": "Ceramic & Porcelain Factory",
        "category": "industrial",
        "style": "kp-light-industry",
        "interior": "factory",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 1, "h": 1},
        ],
        "tags": ["도자기공장", "요업공장", "자기공장", "가마", "ceramic-factory", "porcelain", "kiln-works"],
        "stamps": [
            # Left jade-green pitched porcelain studio & showroom (0..6, roof y=0..2 = 3 rows)
            *sloped_roof("kp_roof_green", 0, 0, 6, 3),
            *wall_rows("kp_wall_cream", 0, 3, 8, 6, ground_row=True),
            # Right brick-and-concrete kiln wing (6..10, deck y=1..3 = 3 rows)
            deck("kp_deck_conc", 6, 1, 4, 3),
            *wall_rows("kp_wall_panel", 6, 4, 8, 4, ground_row=True),
            # Studio skylight + tall ceramic kiln smokestack
            p("gl_prop_skylight_2x1", 2, 1),
            p("m069_prop_boiler_stack_2x2", 7, 1),
            # Ceramic tile relief, arched studio windows & entrances
            p("kp_win_monument_arch", 1, 4),
            p("kp_prop_mosaic_2x1", 2, 4),
            p("kp_win_monument_arch", 4, 4),
            p("kp_win_casement", 7, 5),
            p("kp_win_casement", 8, 5),
            p("m069_sign_coop_fascia_2x1", 2, 6),
            p("kp_door_colonnade_2x1", 2, 7),
            p("kp_door_rural_1x1", 7, 7),
        ],
    })

    # 16. Railway cargo warehouse (13x7)
    buildings.append({
        "id": "m069_railway_cargo_warehouse",
        "nameKo": "철도 화물 창고",
        "nameEn": "Railway Cargo Warehouse",
        "category": "industrial",
        "style": "kp-transit-freight",
        "interior": "warehouse",
        "width": 13,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 5, "y": 6, "w": 2, "h": 1},
            {"x": 10, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["철도창고", "화물창고", "역전창고", "물류창고", "railway-warehouse", "cargo-depot", "freight-shed"],
        "stamps": [
            *sloped_roof("gl_roof_steel", 0, 0, 13, 3),
            *wall_rows("gl_wall_industrial", 0, 3, 7, 13, ground_row=True),
            # Twin sawtooth monitors & roof dispatch antenna on solid slope row y=1
            p("m069_prop_sawtooth_northlight_3x1", 2, 1),
            p("kp_prop_antenna", 6, 1),
            p("m069_prop_sawtooth_northlight_3x1", 8, 1),
            # Continuous freight-shed clerestory & triple loading bays
            p("gl_win_factory_2x1", 1, 4),
            p("m069_sign_coop_fascia_2x1", 5, 4),
            p("gl_win_factory_2x1", 8, 4),
            p("kp_win_casement", 11, 4),
            p("gl_door_loading_2x1", 1, 6),
            p("m069_door_tractor_bay_2x1", 5, 6),
            p("kp_win_casement", 8, 6),
            p("gl_door_loading_2x1", 10, 6),
        ],
    })

    # 17. Provincial shipyard workshop (12x9)
    buildings.append({
        "id": "m069_provincial_shipyard_hall",
        "nameKo": "지방 조선소 선박 공작장",
        "nameEn": "Provincial Shipyard Workshop",
        "category": "industrial",
        "style": "kp-coastal-industry",
        "interior": "shipyard",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["조선소", "선박공작장", "항만공장", "중공업", "shipyard", "marine-workshop", "dockyard"],
        "stamps": [
            # Left tall ship-hull fabrication shed (0..8, steel deck y=0..2 = 3 rows)
            deck("gl_deck_steel", 0, 0, 8, 3),
            *wall_rows("gl_wall_industrial", 0, 3, 9, 8, ground_row=True),
            # Right stepped coastal design & engineering office (8..12, teal deck y=2..4 = 3 rows)
            deck("kp_deck_teal", 8, 2, 4, 3),
            *wall_rows("kp_wall_mint", 8, 5, 9, 4, ground_row=True),
            # Sawtooth monitor, bridge crane headhouse, maritime radar dish & radio mast
            p("m069_prop_sawtooth_northlight_3x1", 1, 1),
            p("gl_prop_penthouse_2x2", 5, 0),
            p("gl_prop_sat_dish", 9, 3),
            p("kp_prop_antenna", 10, 3),
            # Double-tier shipyard factory bays & wide vessel-parts gates
            p("gl_win_factory_2x1", 1, 4),
            p("gl_win_factory_2x1", 5, 4),
            p("gl_win_factory_2x1", 1, 6),
            p("gl_win_factory_2x1", 5, 6),
            p("kp_win_ribbon", 9, 6),
            p("kp_win_ribbon", 10, 6),
            p("m069_sign_coop_fascia_2x1", 3, 7),
            p("m069_door_tractor_bay_2x1", 1, 8),
            p("m069_door_tractor_bay_2x1", 5, 8),
            p("kp_door_apt_2x1", 9, 8),
        ],
    })

    # 18. Paper & printing mill (11x8)
    buildings.append({
        "id": "m069_paper_printing_mill",
        "nameKo": "제지·인쇄 공장",
        "nameEn": "Paper & Printing Mill",
        "category": "industrial",
        "style": "kp-light-industry",
        "interior": "factory",
        "width": 11,
        "height": 8,
        "doorEvents": [
            {"x": 4, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["제지공장", "인쇄공장", "출판공장", "경공업", "paper-mill", "printing-plant", "factory"],
        "stamps": [
            deck("kp_deck_conc", 0, 0, 11, 3),
            *wall_rows("kp_wall_mint", 0, 3, 5, 11, ground_row=False),
            *wall_rows("kp_wall_panel", 0, 5, 8, 11, ground_row=True),
            # Pulp boiler stack, sawtooth pressroom skylight & process cooling tower
            p("m069_prop_boiler_stack_2x2", 1, 0),
            p("m069_prop_sawtooth_northlight_3x1", 4, 1),
            p("gl_prop_cooling_tower_2x2", 8, 0),
            # Pressroom windows & dual entrances
            p("gl_win_factory_2x1", 1, 4),
            p("kp_win_ribbon", 4, 4),
            p("kp_win_ribbon", 5, 4),
            p("gl_win_factory_2x1", 7, 4),
            p("kp_win_casement_lit", 9, 4),
            p("m069_sign_coop_fascia_2x1", 4, 5),
            p("gl_win_factory_2x1", 1, 6),
            p("kp_door_apt_2x1", 4, 7),
            p("gl_door_loading_2x1", 8, 7),
        ],
    })

    # 19. Livestock & dairy cooperative barn (10x7)
    buildings.append({
        "id": "m069_livestock_dairy_barn",
        "nameKo": "축산·낙농 협동농장 축사",
        "nameEn": "Livestock & Dairy Cooperative Barn",
        "category": "industrial",
        "style": "kp-coop-farm",
        "interior": "barn",
        "width": 10,
        "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 7, "y": 6, "w": 1, "h": 1},
        ],
        "tags": ["축사", "낙농장", "축산농장", "목장", "협동농장", "dairy-barn", "livestock-barn", "cooperative-farm"],
        "stamps": [
            # Left pitched terracotta cooperative barn (0..6, roof y=1..3 = 3 rows)
            *sloped_roof("gl_roof_terra", 0, 1, 6, 3),
            *wall_rows("kp_wall_rural", 0, 4, 7, 6, ground_row=True),
            # Right concrete feed-silo & milking annex (6..10, deck y=0..2 = 3 rows)
            deck("kp_deck_conc", 6, 0, 4, 3),
            *wall_rows("kp_wall_cream", 6, 3, 7, 4, ground_row=True),
            # Barn vent skylight + twin feed silos grounded on annex roof
            p("gl_prop_skylight_2x1", 2, 2),
            p("m069_prop_grain_silo_2x2", 7, 0),
            # Barn stalls, milking room windows & tractor feed gate
            p("kp_win_casement", 1, 4),
            p("kp_win_casement", 4, 4),
            p("kp_win_casement_lit", 7, 4),
            p("kp_win_casement", 8, 4),
            p("m069_sign_coop_fascia_2x1", 2, 5),
            p("m069_door_tractor_bay_2x1", 2, 6),
            p("kp_door_rural_1x1", 7, 6),
        ],
    })

    # 20. Grand industrial complex headquarters (15x11)
    buildings.append({
        "id": "m069_grand_industrial_hq",
        "nameKo": "종합 산업단지 본부 청사",
        "nameEn": "Grand Industrial Complex Headquarters",
        "category": "landmark",
        "style": "kp-industrial-landmark",
        "interior": "headquarters",
        "width": 15,
        "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 2, "h": 1},
            {"x": 12, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["산업단지", "기업소본부", "종합공장", "랜드마크", "본부청사", "industrial-hq", "complex-headquarters", "landmark"],
        "stamps": [
            # Monumental central headquarters tower (4..11, teal deck y=0..2 = 3 rows)
            deck("kp_deck_teal", 4, 0, 7, 3),
            *wall_rows("kp_wall_cream", 4, 3, 7, 7, ground_row=False),
            *wall_rows("kp_wall_mint", 4, 7, 11, 7, ground_row=True),
            # Left stepped power & testing wing (0..4, concrete deck y=2..4 = 3 rows)
            deck("kp_deck_conc", 0, 2, 4, 3),
            *wall_rows("kp_wall_panel", 0, 5, 11, 4, ground_row=True),
            # Right stepped agricultural-engineering & silo wing (11..15, concrete deck y=2..4 = 3 rows)
            deck("kp_deck_conc", 11, 2, 4, 3),
            *wall_rows("kp_wall_panel", 11, 5, 11, 4, ground_row=True),
            # Rooftop architectural spire, mechanical units, boiler stack & grain silo
            p("kp_prop_spire_2x2", 6, 0),
            p("kp_prop_hvac", 5, 1),
            p("kp_prop_hvac", 9, 1),
            p("m069_prop_boiler_stack_2x2", 1, 2),
            p("m069_prop_grain_silo_2x2", 12, 2),
            # Symmetrical monumental fenestration & architectural tile relief
            p("kp_win_monument_arch", 5, 4),
            p("kp_win_monument_arch", 7, 4),
            p("kp_win_monument_arch", 9, 4),
            p("kp_win_balc_sym", 5, 6),
            p("kp_prop_mosaic_2x1", 6, 6),
            p("kp_win_balc_sym", 9, 6),
            p("gl_win_factory_2x1", 1, 6),
            p("gl_win_factory_2x1", 12, 6),
            p("kp_win_ribbon", 5, 8),
            p("m069_sign_coop_fascia_2x1", 6, 8),
            p("kp_win_ribbon", 9, 8),
            p("gl_win_factory_2x1", 1, 8),
            p("gl_win_factory_2x1", 12, 8),
            # Triple ground-floor entrances (workshop bay + central colonnade + freight dock)
            p("m069_door_tractor_bay_2x1", 1, 10),
            p("kp_win_casement_lit", 5, 10),
            p("kp_door_colonnade_2x1", 6, 10),
            p("kp_win_casement_lit", 9, 10),
            p("gl_door_loading_2x1", 12, 10),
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
