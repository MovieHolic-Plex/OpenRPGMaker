"""Pack m012 (`m012_kr_sangga_food`) — 20 Distinct Korean Neighborhood Dining & Food Sangga Buildings.

Region: `kr` (Korea) · Pack Code: `m012` · Global Modern 2,000 (`modern_city`).

Generates:
  1. 6 bespoke verified 16px modular parts (`m012_*`) in:
       tiledata/modern-city/global2000/packs/m012_kr_sangga_food/parts/
  2. 20 distinct Korean neighborhood dining & food sangga buildings compiled to true 2-layer
     RPG Maker tiles + contact sheet + manifest in:
       tiledata/modern-city/global2000/packs/m012_kr_sangga_food/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, pixelDiff=0)
  - >= 2 roof rows on every building
  - Grounded props only on solid roof/wall cells, zero floating parts (8-conn gate)
  - Flush bottom-row `doorEvents`, zero opening overlaps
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

PACK_ID = "m012_kr_sangga_food"
PACK_CODE = "m012"
REGION = "kr"
PACK_TITLE = "한국 근린상가·식당·카페 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Korean Food / Dining Sangga Modular Parts (`m012_*`)
# ---------------------------------------------------------------------------

def make_m012_sign_chicken_2x1() -> Image.Image:
    """32x16 Korean fried chicken & beer hof LED signboard (`치킨·호프 간판`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_dk = rc("steel", 1)
    r_out = rc("red", 0)
    r_lo = rc("red", 1)
    r_mid = rc("red", 3)
    o_mid = rc("orange", 3)
    o_hi = rc("orange", 4)
    y_mid = rc("yellow", 3)
    y_hi = rc("yellow", 4)
    y_top = rc("yellow", 5)
    w_hi = rc("white", 6)

    # Outer metal casing & warm red-orange LED face
    _fill(im, 1, 2, 31, 14, st_dk)
    _fill(im, 2, 3, 30, 13, r_mid)
    _fill(im, 2, 3, 30, 4, y_hi)    # top bright yellow trim
    _fill(im, 2, 12, 30, 13, r_lo)  # bottom depth bevel

    # Left beer mug & chicken emblem box (x=3..9, y=4..12)
    _fill(im, 3, 4, 9, 12, o_mid)
    _fill(im, 4, 5, 8, 7, w_hi)     # frothy beer foam top
    _fill(im, 4, 7, 8, 11, y_mid)   # golden lager glass
    _set(im, 5, 8, y_top)           # glass highlight
    _set(im, 8, 8, w_hi)            # mug handle
    _set(im, 8, 9, w_hi)

    # 4 Hangul-rhythm pixel syllable blocks (치·킨·호·프 feel)
    glyphs = [
        [(1, 0), (0, 1), (1, 1), (2, 1), (1, 2), (0, 3), (2, 3), (0, 4), (2, 4)],
        [(0, 0), (1, 0), (2, 0), (2, 1), (0, 2), (1, 2), (2, 2), (0, 3), (0, 4), (1, 4), (2, 4)],
        [(1, 0), (0, 1), (1, 1), (2, 1), (0, 2), (2, 2), (1, 3), (0, 4), (1, 4), (2, 4)],
        [(0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (1, 3), (0, 4), (1, 4), (2, 4)],
    ]
    for idx, pts in enumerate(glyphs):
        gx = 11 + idx * 5
        for dx, dy in pts:
            _set(im, gx + dx, 5 + dy, w_hi)
    # Warm lower cast shadow
    _fill(im, 2, 14, 30, 15, r_out)
    _set(im, 29, 5, o_hi)
    return im


def make_m012_sign_bbq_2x1() -> Image.Image:
    """32x16 Charcoal Korean BBQ & gukbap darkwood-maple signboard (`숯불구이·국밥 간판`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out = rc("darkwood", 1)
    dw_mid = rc("darkwood", 3)
    mp_lo = rc("maple", 1)
    mp_mid = rc("maple", 2)
    y_mid = rc("yellow", 3)
    y_hi = rc("yellow", 4)
    y_top = rc("yellow", 5)
    r_hi = rc("red", 4)
    o_hi = rc("orange", 4)
    cr_hi = rc("cream", 6)

    # Traditional darkwood frame with golden inner trim
    _fill(im, 1, 2, 31, 14, dw_out)
    _fill(im, 2, 3, 30, 13, mp_mid)
    _fill(im, 2, 3, 30, 4, y_mid)
    _fill(im, 2, 12, 30, 13, mp_lo)
    _fill(im, 2, 4, 3, 12, y_mid)
    _fill(im, 29, 4, 30, 12, y_mid)

    # Left glowing charcoal brazier / flame emblem (x=4..9, y=5..11)
    _fill(im, 4, 9, 9, 11, dw_mid)  # brazier bowl
    _fill(im, 5, 8, 8, 9, r_hi)     # glowing ember bed
    _set(im, 6, 6, y_top)           # flame tip
    _set(im, 5, 7, o_hi)
    _set(im, 6, 7, y_hi)
    _set(im, 7, 7, o_hi)

    # 4 traditional bold cream-gold Hangul syllable blocks
    glyphs = [
        [(1, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (1, 3), (0, 4), (1, 4), (2, 4)],
        [(0, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2), (0, 3), (2, 3), (0, 4), (1, 4), (2, 4)],
        [(0, 0), (1, 0), (2, 0), (2, 1), (0, 2), (1, 2), (2, 2), (1, 3), (0, 4), (1, 4), (2, 4)],
        [(0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (2, 2), (0, 3), (1, 3), (2, 3), (2, 4)],
    ]
    for idx, pts in enumerate(glyphs):
        gx = 11 + idx * 4
        if idx >= 2:
            gx += 1
        for dx, dy in pts:
            _set(im, gx + dx, 5 + dy, cr_hi)
    _fill(im, 2, 14, 30, 15, dw_out)
    return im


def make_m012_sign_cafe_2x1() -> Image.Image:
    """32x16 Warm espresso-wood bakery & roastery cafe signboard (`카페·베이커리 간판`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw_out = rc("darkwood", 1)
    wd_lo = rc("wood", 2)
    wd_mid = rc("wood", 3)
    cd_mid = rc("cedar", 4)
    cd_hi = rc("cedar", 5)
    cr_lo = rc("cream", 4)
    cr_hi = rc("cream", 6)
    w_hi = rc("white", 6)

    # Espresso-wood fascia board with warm cedar bevel
    _fill(im, 1, 2, 31, 14, dw_out)
    _fill(im, 2, 3, 30, 13, wd_mid)
    _fill(im, 2, 3, 30, 4, cd_hi)
    _fill(im, 2, 4, 30, 5, cd_mid)
    _fill(im, 2, 12, 30, 13, wd_lo)

    # Left steaming coffee cup icon (x=4..9, y=5..11)
    _set(im, 5, 5, cr_lo)           # steam wisps
    _set(im, 7, 5, cr_lo)
    _fill(im, 4, 7, 8, 11, w_hi)    # ceramic mug body
    _fill(im, 5, 8, 7, 10, cr_lo)   # inner mug shading
    _set(im, 8, 8, w_hi)            # handle
    _set(im, 8, 9, w_hi)
    _fill(im, 4, 11, 9, 12, cd_hi)  # saucer

    # Clean minimalist cafe lettering rhythm (x=11..28, y=6..10)
    for lx in (11, 15, 19, 23, 27):
        _fill(im, lx, 6, lx + 2, 11, cr_hi)
        if lx in (11, 19):
            _set(im, lx + 2, 6, cr_hi)
            _set(im, lx + 2, 10, cr_hi)
        elif lx in (15, 23):
            _set(im, lx + 2, 8, cr_hi)
            _set(im, lx + 1, 7, wd_mid)
    _fill(im, 2, 14, 30, 15, dw_out)
    return im


def make_m012_awning_pocha_2x1() -> Image.Image:
    """32x16 Korean pojangmacha / bunsik orange-red vinyl awning with hanging lanterns (`포차 주황 천막`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    o_out = rc("orange", 0)
    o_lo = rc("orange", 1)
    o_mid = rc("orange", 3)
    o_hi = rc("orange", 4)
    r_mid = rc("red", 3)
    r_hi = rc("red", 4)
    y_hi = rc("yellow", 4)
    y_top = rc("yellow", 5)
    ink_sh = rc("ink", 1)

    # Sloped orange-red ribbed vinyl tarp (y=3..11)
    _fill(im, 1, 3, 31, 4, o_out)
    for y in range(4, 10):
        for x in range(1, 31):
            is_rib = (x % 4 == 0)
            if y == 4:
                col = y_hi if is_rib else o_hi
            elif y >= 8:
                col = o_lo if is_rib else r_mid
            else:
                col = o_hi if is_rib else o_mid
            _set(im, x, y, col)
    # Scalloped vinyl flap valance (y=10..11)
    for x in range(1, 31):
        _set(im, x, 10, o_out if x % 4 == 0 else r_mid)
        _set(im, x, 11, ink_sh if x % 4 == 0 else o_lo)

    # Two glowing warm pocha lanterns directly attached beneath the valance (zero floating!)
    for lx in (7, 22):
        _fill(im, lx, 11, lx + 4, 15, o_out)
        _fill(im, lx + 1, 11, lx + 3, 14, r_hi)
        _set(im, lx + 1, 12, y_top)
        _set(im, lx + 2, 12, y_hi)
        _set(im, lx + 1, 13, y_hi)
    return im


def make_m012_prop_bbq_duct_1x1() -> Image.Image:
    """16x16 Grounded stainless steel Korean BBQ kitchen exhaust duct & hood (`고기집 배기덕트`)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 5)
    st_top = rc("steel", 6)
    w_spec = rc("white", 6)
    c_mid = rc("concrete", 2)

    # Grounded concrete curb flange at bottom (y=13..16)
    _fill(im, 3, 13, 13, 16, st_out)
    _fill(im, 4, 14, 12, 15, c_mid)

    # Vertical spiral stainless duct shaft (x=5..11, y=8..14)
    _fill(im, 5, 8, 11, 14, st_out)
    for y in range(8, 14):
        _set(im, 6, y, st_hi)
        _set(im, 7, y, w_spec)
        _set(im, 8, y, st_mid)
        _set(im, 9, y, st_lo)
        _set(im, 10, y, st_dk)
    _fill(im, 6, 10, 10, 11, st_lo)  # spiral seam ring
    _set(im, 7, 10, st_top)

    # 3/4 angled mushroom/louvered exhaust hood cap (x=2..14, y=3..9)
    _fill(im, 3, 3, 13, 5, st_out)
    _fill(im, 4, 3, 12, 4, st_top)
    _fill(im, 5, 3, 8, 4, w_spec)
    _fill(im, 2, 5, 14, 9, st_out)
    _fill(im, 3, 5, 13, 7, st_hi)
    _fill(im, 4, 5, 7, 6, w_spec)
    # Dark front exhaust louver vent slats
    _fill(im, 3, 7, 13, 8, st_dk)
    for gx in (4, 6, 8, 10, 12):
        _set(im, gx, 7, st_mid)
    return im


def make_m012_prop_rooftop_terrace_2x1() -> Image.Image:
    """32x16 Grounded Korean rooftop cafe/BBQ terrace patio parasol & wooden tables (`루프탑 파라솔·테이블`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    ink_sh = rc("ink", 1)
    dw_out = rc("darkwood", 1)
    wd_mid = rc("wood", 3)
    cd_mid = rc("cedar", 4)
    cd_hi = rc("cedar", 5)
    t_out = rc("teal", 0)
    t_lo = rc("teal", 2)
    t_mid = rc("teal", 3)
    t_hi = rc("teal", 4)
    cr_hi = rc("cream", 6)
    br_mid = rc("brick", 4)
    fg_mid = rc("foliage", 4)
    fg_hi = rc("foliage", 5)

    # Left half: 3/4 striped cafe parasol umbrella over round bistro table (x=2..15, y=1..14)
    _fill(im, 4, 11, 13, 15, ink_sh)     # grounded cast shadow
    _fill(im, 5, 10, 12, 14, dw_out)     # table & stools under umbrella
    _fill(im, 6, 11, 11, 13, cd_mid)
    _fill(im, 3, 11, 5, 13, wd_mid)      # left stool
    _fill(im, 12, 11, 14, 13, wd_mid)    # right stool

    # Striped parasol canopy (3/4 top-down octagon x=3..14, y=2..10)
    _fill(im, 5, 2, 12, 10, t_out)
    _fill(im, 3, 4, 14, 9, t_out)
    for y in range(3, 9):
        x0 = 5 if y in (3, 8) else 4
        x1 = 12 if y in (3, 8) else 13
        for x in range(x0, x1):
            stripe = ((x - 4) // 2) % 2 == 1
            if y == 3:
                col = cr_hi if stripe else t_hi
            elif y >= 7:
                col = rc("cream", 4) if stripe else t_lo
            else:
                col = cr_hi if stripe else t_mid
            _set(im, x, y, col)
    _fill(im, 8, 4, 9, 5, cd_hi)         # top wooden finial knob

    # Right half: cedar rooftop BBQ/cafe dining table + chairs + corner planter (x=17..30, y=5..14)
    _fill(im, 18, 12, 29, 15, ink_sh)    # table contact shadow
    _fill(im, 17, 7, 19, 13, dw_out)     # left bench
    _fill(im, 18, 8, 19, 12, wd_mid)
    _fill(im, 28, 7, 30, 13, dw_out)     # right bench
    _fill(im, 28, 8, 29, 12, wd_mid)
    _fill(im, 19, 5, 28, 13, dw_out)     # cedar tabletop frame
    _fill(im, 20, 6, 27, 11, cd_mid)     # tabletop surface
    _fill(im, 20, 6, 27, 7, cd_hi)       # top-left highlight plank
    _fill(im, 22, 8, 25, 10, rc("steel", 2))  # tabletop BBQ grill grate / tray
    _set(im, 23, 8, rc("orange", 4))     # tiny warm grill glow
    _fill(im, 20, 11, 27, 12, wd_mid)    # front tabletop apron

    # Tiny rooftop planter pot at top-right corner (x=27..30, y=2..6)
    _fill(im, 27, 4, 30, 7, dw_out)
    _fill(im, 28, 5, 29, 6, br_mid)
    _fill(im, 27, 2, 30, 5, fg_mid)
    _set(im, 28, 2, fg_hi)
    _set(im, 29, 3, fg_hi)
    return im


def build_bespoke_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m012_sign_chicken_2x1": make_m012_sign_chicken_2x1,
        "m012_sign_bbq_2x1": make_m012_sign_bbq_2x1,
        "m012_sign_cafe_2x1": make_m012_sign_cafe_2x1,
        "m012_awning_pocha_2x1": make_m012_awning_pocha_2x1,
        "m012_prop_bbq_duct_1x1": make_m012_prop_bbq_duct_1x1,
        "m012_prop_rooftop_terrace_2x1": make_m012_prop_rooftop_terrace_2x1,
    }
    saved: list[Path] = []
    for pid, fn in builders.items():
        im = fn()
        saved.append(save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True))
    return saved


# ---------------------------------------------------------------------------
# Macro Recipe Helpers
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2, f"Deck must have >= 2 roof rows (got h={h})"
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
        "center": [f"{prefix}_cA", f"{prefix}_cB"],
        "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw",
        "s": f"{prefix}_s",
        "se": f"{prefix}_se",
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, rows: int = 2) -> list[dict[str, Any]]:
    assert rows >= 2, f"Sloped roof must have >= 2 roof rows (got rows={rows})"
    ops: list[dict[str, Any]] = [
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
        ops.append({
            "macro": "wall_span",
            "x": x,
            "y": y + ry,
            "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    ops.append({
        "macro": "wall_span",
        "x": x,
        "y": y + rows - 1,
        "w": w,
        "left": f"{prefix}_eave_l",
        "mids": [f"{prefix}_eave_m"],
        "right": f"{prefix}_eave_r",
    })
    return ops


def wall_row(prefix: str, x: int, y: int, w: int, *, gf: bool = False) -> dict[str, Any]:
    if gf:
        return {
            "macro": "wall_span",
            "x": x,
            "y": y,
            "w": w,
            "left": f"{prefix}_gf_l",
            "mids": [f"{prefix}_gf_m"],
            "right": f"{prefix}_gf_r",
        }
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": f"{prefix}_l",
        "mids": [f"{prefix}_mA", f"{prefix}_mB"],
        "right": f"{prefix}_r",
    }


def wall_rows(prefix: str, x: int, y0: int, y1_excl: int, w: int, *, last_is_gf: bool = True) -> list[dict[str, Any]]:
    ops: list[dict[str, Any]] = []
    for y in range(y0, y1_excl):
        ops.append(wall_row(prefix, x, y, w, gf=(last_is_gf and y == y1_excl - 1)))
    return ops


def stamp(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Korean Neighborhood Dining & Food Sangga Buildings
# ---------------------------------------------------------------------------

def make_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. 2F fried chicken & beer hof sangga (7x6)
    buildings.append({
        "id": "m012_kr_chicken_hof",
        "nameKo": "치킨·호프 2층 상가",
        "nameEn": "2F Fried Chicken & Beer Hof Sangga",
        "category": "commercial",
        "style": "kr",
        "interior": "pub",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["치킨", "호프", "치맥", "근린상가", "식당", "chicken", "hof", "pub", "sangga"],
        "stamps": [
            deck("kr_deck_green", 0, 0, 7, 2),
            stamp("kr_prop_tank_steel", 1, 0),
            stamp("m012_prop_bbq_duct_1x1", 5, 0),
            *wall_rows("kr_wall_sangga", 0, 2, 6, 7),
            stamp("kr_win_casement_lit", 1, 2),
            stamp("kr_win_casement_lit", 3, 2),
            stamp("kr_win_casement_lit", 5, 2),
            stamp("m012_sign_chicken_2x1", 1, 3),
            stamp("kr_sign_sangga_red_2x1", 4, 3),
            stamp("kr_awning_orange_2x1", 1, 4),
            stamp("kr_awning_orange_2x1", 4, 4),
            stamp("kr_door_sangga_2x1", 1, 5),
            stamp("kr_win_shop_2x1", 4, 5),
        ],
    })

    # 2. Corner bunsik tteokbokki shop (5x5)
    buildings.append({
        "id": "m012_kr_bunsik_corner",
        "nameKo": "골목 떡볶이·분식집",
        "nameEn": "Corner Bunsik Tteokbokki Shop",
        "category": "commercial",
        "style": "kr",
        "interior": "restaurant",
        "width": 5,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": ["분식", "떡볶이", "오뎅", "튀김", "골목식당", "bunsik", "tteokbokki", "snack"],
        "stamps": [
            *sloped_roof("kr_roof_metal_green", 0, 0, 5, rows=2),
            *wall_rows("kr_wall_brick", 0, 2, 5, 5),
            stamp("kr_sign_sangga_red_2x1", 1, 2),
            stamp("kr_win_casement_lit", 3, 2),
            stamp("m012_awning_pocha_2x1", 1, 3),
            stamp("kr_win_casement_lit", 3, 3),
            stamp("kr_door_sangga_2x1", 1, 4),
            stamp("kr_win_casement_lit", 3, 4),
        ],
    })

    # 3. Charcoal Korean BBQ gogijip (8x6, stepped with 1F kitchen annex)
    buildings.append({
        "id": "m012_kr_charcoal_bbq",
        "nameKo": "숯불고기·삼겹살집",
        "nameEn": "Charcoal Korean BBQ Gogijip",
        "category": "commercial",
        "style": "kr",
        "interior": "restaurant",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["고기집", "삼겹살", "숯불구이", "갈비", "식당", "bbq", "gogijip", "korean-bbq"],
        "stamps": [
            # Left 2F main BBQ hall (5x6)
            deck("kr_deck_green", 0, 0, 5, 2),
            stamp("m012_prop_bbq_duct_1x1", 1, 0),
            stamp("kr_prop_chimney", 3, 0),
            *wall_rows("kr_wall_brick", 0, 2, 6, 5),
            stamp("kr_win_casement_lit", 1, 2),
            stamp("kr_win_casement_lit", 3, 2),
            stamp("m012_sign_bbq_2x1", 1, 3),
            stamp("kr_prop_hvac", 3, 3),
            stamp("kr_awning_red_2x1", 1, 4),
            stamp("m012_awning_pocha_2x1", 3, 4),
            stamp("kr_door_sangga_2x1", 1, 5),
            stamp("kr_win_shop_2x1", 3, 5),
            # Right 1F charcoal kitchen annex (3x4 at x=5..7, y=2..5)
            deck("kr_deck_conc", 5, 2, 3, 2),
            stamp("m012_prop_bbq_duct_1x1", 6, 2),
            *wall_rows("kr_wall_brick", 5, 4, 6, 3),
            stamp("kr_win_casement_lit", 6, 4),
            stamp("kr_win_casement_lit", 6, 5),
        ],
    })

    # 4. 24h gukbap soup eatery (7x5)
    buildings.append({
        "id": "m012_kr_gukbap_24h",
        "nameKo": "24시 국밥·해장국집",
        "nameEn": "24h Gukbap Soup Eatery",
        "category": "commercial",
        "style": "kr",
        "interior": "restaurant",
        "width": 7,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": ["국밥", "해장국", "순대국", "24시", "식당", "gukbap", "soup", "eatery"],
        "stamps": [
            *sloped_roof("kr_roof_metal_green", 0, 0, 7, rows=2),
            stamp("kr_prop_chimney", 5, 0),
            *wall_rows("kr_wall_sangga", 0, 2, 5, 7),
            stamp("m012_sign_bbq_2x1", 1, 2),
            stamp("kr_sign_sangga_red_2x1", 4, 2),
            stamp("kr_awning_red_2x1", 1, 3),
            stamp("kr_awning_red_2x1", 4, 3),
            stamp("kr_door_sangga_2x1", 1, 4),
            stamp("kr_win_shop_2x1", 4, 4),
        ],
    })

    # 5. Chinese jajangmyeon delivery restaurant (6x6)
    buildings.append({
        "id": "m012_kr_chinese_jajang",
        "nameKo": "동네 중화요리·짜장면집",
        "nameEn": "Chinese Jajangmyeon Delivery Restaurant",
        "category": "commercial",
        "style": "kr",
        "interior": "restaurant",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["중화요리", "짜장면", "짬뽕", "반점", "배달", "chinese", "jajangmyeon", "delivery"],
        "stamps": [
            *sloped_roof("kr_roof_terracotta", 0, 0, 6, rows=2),
            *wall_rows("kr_wall_sangga", 0, 2, 6, 6),
            stamp("kr_win_casement_lit", 1, 2),
            stamp("kr_win_casement_lit", 3, 2),
            stamp("kr_sign_sangga_red_2x1", 1, 3),
            stamp("kr_win_casement_lit", 3, 3),
            stamp("kr_sign_vert_1x2", 5, 2),
            stamp("kr_awning_red_2x1", 1, 4),
            stamp("kr_awning_orange_2x1", 3, 4),
            stamp("kr_door_sangga_2x1", 1, 5),
            stamp("kr_win_shop_2x1", 3, 5),
        ],
    })

    # 6. Kalguksu noodle house (7x6)
    buildings.append({
        "id": "m012_kr_kalguksu_house",
        "nameKo": "손칼국수·만두 전문점",
        "nameEn": "Kalguksu Noodle House",
        "category": "commercial",
        "style": "kr",
        "interior": "restaurant",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["칼국수", "만두", "국수", "면요리", "식당", "kalguksu", "noodle", "dumpling"],
        "stamps": [
            *sloped_roof("kr_roof_hanok", 0, 0, 7, rows=3),
            *wall_rows("kr_wall_hanok", 0, 3, 6, 7),
            stamp("kr_win_hanok_lattice", 1, 3),
            stamp("m012_sign_bbq_2x1", 2, 3),
            stamp("kr_win_hanok_lattice", 5, 3),
            stamp("kr_awning_orange_2x1", 1, 4),
            stamp("kr_awning_orange_2x1", 4, 4),
            stamp("kr_door_hanok_2x1", 1, 5),
            stamp("kr_win_shop_2x1", 4, 5),
        ],
    })

    # 7. Jokbal / bossam dining building (8x7)
    buildings.append({
        "id": "m012_kr_jokbal_bossam",
        "nameKo": "족발·보쌈 2층 식당",
        "nameEn": "Jokbal & Bossam Dining Building",
        "category": "commercial",
        "style": "kr",
        "interior": "restaurant",
        "width": 8,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 1, "h": 1},
        ],
        "tags": ["족발", "보쌈", "야식", "2층식당", "상가", "jokbal", "bossam", "dining"],
        "stamps": [
            deck("kr_deck_green", 0, 0, 8, 2),
            stamp("m012_prop_bbq_duct_1x1", 1, 0),
            stamp("kr_prop_hvac", 3, 0),
            stamp("kr_prop_oktapbang_2x2", 5, 0),
            *wall_rows("kr_wall_brick", 0, 2, 7, 8),
            stamp("kr_win_veranda", 1, 2),
            stamp("kr_win_veranda", 3, 2),
            stamp("kr_win_veranda", 5, 2),
            stamp("m012_sign_bbq_2x1", 1, 3),
            stamp("kr_sign_sangga_green_2x1", 4, 3),
            stamp("kr_win_casement_lit", 1, 4),
            stamp("kr_win_casement_lit", 3, 4),
            stamp("kr_win_casement_lit", 5, 4),
            stamp("kr_sign_vert_1x2", 7, 3),
            stamp("kr_awning_red_2x1", 1, 5),
            stamp("kr_awning_red_2x1", 4, 5),
            stamp("kr_door_sangga_2x1", 1, 6),
            stamp("kr_win_shop_2x1", 4, 6),
            stamp("kr_door_villa_1x1", 6, 6),
        ],
    })

    # 8. Pojangmacha corner pub building (6x5)
    buildings.append({
        "id": "m012_kr_pojangmacha_pub",
        "nameKo": "실내 포장마차·호프 코너",
        "nameEn": "Pojangmacha Corner Pub Building",
        "category": "commercial",
        "style": "kr",
        "interior": "pub",
        "width": 6,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": ["포장마차", "실내포차", "술집", "안주", "코너상가", "pojangmacha", "pocha", "pub"],
        "stamps": [
            deck("kr_deck_conc", 0, 0, 6, 2),
            stamp("kr_prop_tank_steel", 1, 0),
            stamp("kr_prop_hvac", 4, 0),
            *wall_rows("kr_wall_brick", 0, 2, 5, 6),
            stamp("m012_sign_chicken_2x1", 1, 2),
            stamp("kr_sign_sangga_red_2x1", 3, 2),
            stamp("m012_awning_pocha_2x1", 1, 3),
            stamp("m012_awning_pocha_2x1", 3, 3),
            stamp("kr_door_sangga_2x1", 1, 4),
            stamp("kr_win_shop_2x1", 3, 4),
        ],
    })

    # 9. Neighborhood bakery cafe (7x6)
    buildings.append({
        "id": "m012_kr_bakery_cafe",
        "nameKo": "동네 베이커리 카페",
        "nameEn": "Neighborhood Bakery Cafe",
        "category": "commercial",
        "style": "kr",
        "interior": "cafe",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["베이커리", "빵집", "제과점", "카페", "디저트", "bakery", "cafe", "pastry"],
        "stamps": [
            *sloped_roof("kr_roof_terracotta", 0, 0, 7, rows=2),
            *wall_rows("kr_wall_brick", 0, 2, 4, 7, last_is_gf=False),
            *wall_rows("kr_wall_sangga", 0, 4, 6, 7, last_is_gf=True),
            stamp("kr_win_balc", 1, 2),
            stamp("kr_win_balc", 3, 2),
            stamp("kr_win_balc", 5, 2),
            stamp("m012_sign_cafe_2x1", 2, 3),
            stamp("kr_awning_orange_2x1", 1, 4),
            stamp("kr_awning_orange_2x1", 4, 4),
            stamp("kr_door_sangga_2x1", 1, 5),
            stamp("kr_win_shop_2x1", 4, 5),
        ],
    })

    # 10. 2F roastery coffee house (9x8, stepped with sunlit skylight roastery wing & rooftop terrace)
    buildings.append({
        "id": "m012_kr_roastery_cafe",
        "nameKo": "2층 로스터리 커피하우스",
        "nameEn": "2F Roastery Coffee House",
        "category": "commercial",
        "style": "kr",
        "interior": "cafe",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": ["로스터리", "커피", "카페", "원두", "성수카페", "roastery", "coffee", "cafe"],
        "stamps": [
            # Left 2F brick + glass coffee loft (5x8) with 3-row parapet rooftop terrace
            deck("kr_deck_tile", 0, 0, 5, 3),
            stamp("m012_prop_rooftop_terrace_2x1", 1, 1),
            stamp("kr_prop_chimney", 3, 1),
            wall_row("kr_wall_glass", 0, 3, 5, gf=False),
            *wall_rows("kr_wall_brick", 0, 4, 8, 5, last_is_gf=True),
            stamp("kr_win_ribbon", 1, 3),
            stamp("kr_win_ribbon", 2, 3),
            stamp("kr_win_ribbon", 3, 3),
            stamp("m012_sign_cafe_2x1", 1, 4),
            stamp("kr_win_casement_lit", 3, 4),
            stamp("kr_win_shop_2x1", 1, 5),
            stamp("kr_win_casement_lit", 3, 5),
            stamp("kr_awning_blue_2x1", 1, 6),
            stamp("kr_door_sangga_2x1", 1, 7),
            stamp("kr_win_casement_lit", 3, 7),
            # Right 1F sunlit roastery wing (4x5 at x=5..8, y=3..7)
            deck("kr_deck_conc", 5, 3, 4, 2),
            stamp("gl_prop_skylight_2x1", 6, 3),
            *wall_rows("kr_wall_brick", 5, 5, 8, 4, last_is_gf=True),
            stamp("kr_win_casement_lit", 6, 5),
            stamp("kr_win_casement_lit", 7, 5),
            stamp("kr_awning_blue_2x1", 6, 6),
            stamp("kr_win_shop_2x1", 6, 7),
        ],
    })

    # 11. Dessert & bingsu cafe (6x7, 3-row rooftop terrace deck)
    buildings.append({
        "id": "m012_kr_bingsu_dessert",
        "nameKo": "디저트·빙수 카페",
        "nameEn": "Dessert & Bingsu Cafe",
        "category": "commercial",
        "style": "kr",
        "interior": "cafe",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["빙수", "디저트", "팥빙수", "카페", "케이크", "bingsu", "dessert", "cafe"],
        "stamps": [
            deck("kr_deck_tile", 0, 0, 6, 3),
            stamp("m012_prop_rooftop_terrace_2x1", 2, 1),
            *wall_rows("kr_wall_apt", 0, 3, 7, 6),
            stamp("kr_win_balc", 1, 3),
            stamp("kr_win_balc", 3, 3),
            stamp("kr_win_balc", 4, 3),
            stamp("m012_sign_cafe_2x1", 1, 4),
            stamp("kr_sign_sangga_blue_2x1", 3, 4),
            stamp("gl_awning_teal_2x1", 1, 5),
            stamp("kr_awning_blue_2x1", 3, 5),
            stamp("kr_door_sangga_2x1", 1, 6),
            stamp("kr_win_shop_2x1", 3, 6),
        ],
    })

    # 12. Gimbap corner shop (5x6)
    buildings.append({
        "id": "m012_kr_gimbap_shop",
        "nameKo": "꼬마김밥·분식 코너점",
        "nameEn": "Gimbap Corner Shop",
        "category": "commercial",
        "style": "kr",
        "interior": "restaurant",
        "width": 5,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["김밥", "꼬마김밥", "분식", "테이크아웃", "코너점", "gimbap", "kimbap", "corner-shop"],
        "stamps": [
            deck("kr_deck_green", 0, 0, 5, 2),
            stamp("kr_prop_hvac", 1, 0),
            stamp("kr_prop_antenna", 3, 0),
            *wall_rows("kr_wall_sangga", 0, 2, 6, 5),
            stamp("kr_win_casement", 1, 2),
            stamp("kr_win_casement_lit", 3, 2),
            stamp("kr_sign_sangga_blue_2x1", 1, 3),
            stamp("kr_sign_vert_1x2", 4, 2),
            stamp("kr_awning_orange_2x1", 1, 4),
            stamp("kr_door_sangga_2x1", 1, 5),
            stamp("kr_win_casement_lit", 3, 5),
        ],
    })

    # 13. Samgyetang traditional restaurant (9x6, stepped hanok dining hall + tea pavilion wing)
    buildings.append({
        "id": "m012_kr_samgyetang_hanok",
        "nameKo": "전통 한옥 삼계탕집",
        "nameEn": "Samgyetang Traditional Hanok Restaurant",
        "category": "commercial",
        "style": "kr",
        "interior": "restaurant",
        "width": 9,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["삼계탕", "한옥식당", "한식", "보양식", "전통음식", "samgyetang", "hanok", "korean-food"],
        "stamps": [
            # Main hanok hall (6x6 at x=0..5)
            *sloped_roof("kr_roof_hanok", 0, 0, 6, rows=3),
            *wall_rows("kr_wall_hanok", 0, 3, 6, 6),
            stamp("kr_win_hanok_lattice", 1, 3),
            stamp("m012_sign_bbq_2x1", 2, 3),
            stamp("kr_win_hanok_lattice", 4, 3),
            stamp("kr_win_hanok_lattice", 1, 4),
            stamp("kr_win_hanok_lattice", 4, 4),
            stamp("kr_win_hanok_lattice", 1, 5),
            stamp("kr_door_hanok_2x1", 2, 5),
            stamp("kr_win_hanok_lattice", 4, 5),
            # Right lower hanok dining annex (3x5 at x=6..8, y=1..5)
            *sloped_roof("kr_roof_hanok", 6, 1, 3, rows=2),
            *wall_rows("kr_wall_hanok", 6, 3, 6, 3),
            stamp("kr_win_hanok_lattice", 7, 4),
            stamp("kr_win_hanok_lattice", 7, 5),
        ],
    })

    # 14. Sashimi raw-fish hwaejip (8x6)
    buildings.append({
        "id": "m012_kr_hwaejip_seafood",
        "nameKo": "활어회·매운탕 횟집",
        "nameEn": "Sashimi Raw-Fish Hwaejip",
        "category": "commercial",
        "style": "kr",
        "interior": "restaurant",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["횟집", "활어회", "매운탕", "해산물", "수산식당", "hwaejip", "sashimi", "seafood"],
        "stamps": [
            deck("kr_deck_tile", 0, 0, 8, 2),
            stamp("kr_prop_tank_steel", 1, 0),
            stamp("kr_prop_hvac", 4, 0),
            stamp("kr_prop_antenna", 6, 0),
            *wall_rows("kr_wall_apt", 0, 2, 6, 8),
            stamp("kr_win_ribbon", 1, 2),
            stamp("kr_win_ribbon", 2, 2),
            stamp("kr_win_ribbon", 4, 2),
            stamp("kr_win_ribbon", 5, 2),
            stamp("kr_sign_sangga_blue_2x1", 1, 3),
            stamp("kr_sign_sangga_blue_2x1", 4, 3),
            stamp("kr_sign_vert_1x2", 7, 2),
            stamp("kr_awning_blue_2x1", 1, 4),
            stamp("gl_awning_teal_2x1", 4, 4),
            stamp("kr_door_sangga_2x1", 1, 5),
            stamp("kr_win_shop_2x1", 4, 5),
            stamp("kr_win_casement_lit", 6, 5),
        ],
    })

    # 15. Makgeolli & jeon tavern (6x6)
    buildings.append({
        "id": "m012_kr_makgeolli_jeon",
        "nameKo": "막걸리·파전 주막식당",
        "nameEn": "Makgeolli & Jeon Tavern",
        "category": "commercial",
        "style": "kr",
        "interior": "pub",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["막걸리", "파전", "전집", "민속주점", "주막", "makgeolli", "jeon", "tavern"],
        "stamps": [
            *sloped_roof("kr_roof_hanok", 0, 0, 6, rows=2),
            *wall_rows("kr_wall_hanok", 0, 2, 6, 6),
            stamp("kr_win_hanok_lattice", 1, 2),
            stamp("m012_sign_bbq_2x1", 2, 2),
            stamp("kr_win_hanok_lattice", 4, 2),
            stamp("kr_sign_sangga_green_2x1", 1, 3),
            stamp("kr_win_hanok_lattice", 4, 3),
            stamp("m012_awning_pocha_2x1", 1, 4),
            stamp("m012_awning_pocha_2x1", 3, 4),
            stamp("kr_door_hanok_2x1", 1, 5),
            stamp("kr_win_shop_2x1", 3, 5),
        ],
    })

    # 16. Sundubu stew house (7x6)
    buildings.append({
        "id": "m012_kr_sundubu_stew",
        "nameKo": "순두부찌개·백반집",
        "nameEn": "Sundubu Stew House",
        "category": "commercial",
        "style": "kr",
        "interior": "restaurant",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["순두부", "찌개", "백반", "한식", "동네식당", "sundubu", "stew", "tofu"],
        "stamps": [
            deck("kr_deck_green", 0, 0, 7, 2),
            stamp("kr_prop_solar_2x1", 1, 0),
            stamp("kr_prop_chimney", 5, 0),
            *wall_rows("kr_wall_sangga", 0, 2, 6, 7),
            stamp("kr_win_veranda", 1, 2),
            stamp("kr_win_veranda", 3, 2),
            stamp("kr_win_veranda", 5, 2),
            stamp("kr_sign_sangga_green_2x1", 1, 3),
            stamp("m012_sign_bbq_2x1", 4, 3),
            stamp("kr_awning_red_2x1", 1, 4),
            stamp("kr_awning_orange_2x1", 4, 4),
            stamp("kr_door_sangga_2x1", 1, 5),
            stamp("kr_win_shop_2x1", 4, 5),
        ],
    })

    # 17. Fusion pasta bistro sangga (8x7)
    buildings.append({
        "id": "m012_kr_pasta_bistro",
        "nameKo": "파스타·와인 비스트로 상가",
        "nameEn": "Fusion Pasta Bistro Sangga",
        "category": "commercial",
        "style": "kr",
        "interior": "restaurant",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["파스타", "비스트로", "양식", "와인바", "이탈리안", "pasta", "bistro", "fusion"],
        "stamps": [
            *sloped_roof("kr_roof_terracotta", 0, 0, 8, rows=2),
            *wall_rows("gl_wall_sandstone", 0, 2, 4, 8, last_is_gf=False),
            *wall_rows("kr_wall_brick", 0, 4, 7, 8, last_is_gf=True),
            stamp("gl_win_arched", 1, 2),
            stamp("gl_win_arched", 3, 2),
            stamp("gl_win_arched", 4, 2),
            stamp("gl_win_arched", 6, 2),
            stamp("kr_win_balc", 1, 3),
            stamp("m012_sign_cafe_2x1", 3, 3),
            stamp("kr_win_balc", 6, 3),
            stamp("kr_win_casement_lit", 1, 4),
            stamp("kr_win_casement_lit", 3, 4),
            stamp("kr_win_casement_lit", 4, 4),
            stamp("kr_win_casement_lit", 6, 4),
            stamp("kr_awning_red_2x1", 1, 5),
            stamp("kr_awning_red_2x1", 5, 5),
            stamp("kr_win_shop_2x1", 1, 6),
            stamp("kr_door_sangga_2x1", 3, 6),
            stamp("kr_win_shop_2x1", 5, 6),
        ],
    })

    # 18. Night-owl snack diner (7x7)
    buildings.append({
        "id": "m012_kr_night_diner",
        "nameKo": "심야 야식·포차 식당",
        "nameEn": "Night-Owl Snack Diner",
        "category": "commercial",
        "style": "kr",
        "interior": "restaurant",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["야식", "심야식당", "포차", "라멘", "분식", "night-diner", "late-night", "snack"],
        "stamps": [
            deck("kr_deck_green", 0, 0, 7, 2),
            stamp("kr_prop_oktapbang_2x2", 1, 0),
            stamp("kr_prop_tank_steel", 4, 0),
            stamp("kr_prop_antenna", 5, 0),
            *wall_rows("kr_wall_apt", 0, 2, 4, 7, last_is_gf=False),
            *wall_rows("kr_wall_sangga", 0, 4, 7, 7, last_is_gf=True),
            stamp("kr_win_casement_lit", 1, 2),
            stamp("kr_win_casement_lit", 3, 2),
            stamp("kr_win_casement_lit", 5, 2),
            stamp("m012_sign_chicken_2x1", 1, 3),
            stamp("kr_sign_sangga_blue_2x1", 3, 3),
            stamp("kr_sign_vert_1x2", 6, 2),
            stamp("kr_win_casement_lit", 1, 4),
            stamp("kr_win_casement_lit", 3, 4),
            stamp("kr_win_casement_lit", 5, 4),
            stamp("m012_awning_pocha_2x1", 1, 5),
            stamp("kr_awning_red_2x1", 4, 5),
            stamp("kr_door_sangga_2x1", 1, 6),
            stamp("kr_door_shutter_2x1", 4, 6),
        ],
    })

    # 19. Rooftop-terrace BBQ hall (10x8, large tier with deep 3-row furnished BBQ rooftop)
    buildings.append({
        "id": "m012_kr_rooftop_bbq_hall",
        "nameKo": "루프탑 테라스 바비큐홀",
        "nameEn": "Rooftop-Terrace BBQ Hall",
        "category": "commercial",
        "style": "kr",
        "interior": "restaurant",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["루프탑", "테라스", "바비큐", "고기집", "회식", "rooftop", "terrace", "bbq-hall"],
        "stamps": [
            deck("kr_deck_green", 0, 0, 10, 3),
            stamp("m012_prop_bbq_duct_1x1", 1, 0),
            stamp("m012_prop_bbq_duct_1x1", 5, 0),
            stamp("gl_prop_penthouse_2x2", 7, 0),
            stamp("m012_prop_rooftop_terrace_2x1", 1, 1),
            stamp("m012_prop_rooftop_terrace_2x1", 4, 1),
            wall_row("kr_wall_glass", 0, 3, 10, gf=False),
            *wall_rows("kr_wall_brick", 0, 4, 8, 10, last_is_gf=True),
            *[stamp("kr_win_ribbon", gx, 3) for gx in range(1, 9)],
            stamp("m012_sign_bbq_2x1", 1, 4),
            stamp("m012_sign_chicken_2x1", 4, 4),
            stamp("kr_sign_sangga_red_2x1", 7, 4),
            stamp("kr_win_shop_2x1", 1, 5),
            stamp("kr_win_shop_2x1", 4, 5),
            stamp("kr_win_shop_2x1", 7, 5),
            stamp("kr_awning_red_2x1", 1, 6),
            stamp("m012_awning_pocha_2x1", 4, 6),
            stamp("kr_awning_red_2x1", 7, 6),
            stamp("kr_win_shop_2x1", 1, 7),
            stamp("kr_door_sangga_2x1", 4, 7),
            stamp("kr_win_shop_2x1", 7, 7),
        ],
    })

    # 20. 4F dining complex sangga (11x10, stepped 4F tower + 3F cafe terrace wing)
    buildings.append({
        "id": "m012_kr_dining_complex_4f",
        "nameKo": "4층 먹자골목 다이닝 상가",
        "nameEn": "4F Dining Complex Sangga",
        "category": "commercial",
        "style": "kr",
        "interior": "restaurant",
        "width": 11,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 9, "y": 9, "w": 1, "h": 1},
        ],
        "tags": ["먹자골목", "4층상가", "다이닝", "근린상가", "복합식당", "dining-complex", "sangga", "food-building"],
        "stamps": [
            # Main 4F dining complex tower (8x10 at x=0..7)
            deck("kr_deck_conc", 0, 0, 8, 2),
            stamp("kr_prop_solar_2x1", 1, 0),
            stamp("m012_prop_bbq_duct_1x1", 3, 0),
            stamp("gl_prop_penthouse_2x2", 5, 0),
            wall_row("kr_wall_glass", 0, 2, 8, gf=False),
            *wall_rows("kr_wall_sangga", 0, 3, 10, 8, last_is_gf=True),
            *[stamp("kr_win_ribbon", gx, 2) for gx in range(1, 7)],
            stamp("m012_sign_cafe_2x1", 1, 3),
            stamp("kr_sign_sangga_blue_2x1", 4, 3),
            stamp("kr_win_veranda", 1, 4),
            stamp("kr_win_veranda", 3, 4),
            stamp("kr_win_veranda", 5, 4),
            stamp("m012_sign_bbq_2x1", 1, 5),
            stamp("m012_sign_chicken_2x1", 4, 5),
            stamp("kr_win_shop_2x1", 1, 6),
            stamp("kr_win_shop_2x1", 4, 6),
            stamp("kr_sign_sangga_red_2x1", 1, 7),
            stamp("kr_sign_sangga_green_2x1", 4, 7),
            stamp("kr_awning_red_2x1", 1, 8),
            stamp("kr_awning_orange_2x1", 4, 8),
            stamp("kr_door_sangga_2x1", 1, 9),
            stamp("kr_win_shop_2x1", 4, 9),
            # Right 3F setback cafe & terrace annex (3x8 at x=8..10, y=2..9)
            deck("kr_deck_green", 8, 2, 3, 2),
            stamp("kr_prop_hvac", 9, 2),
            *wall_rows("kr_wall_brick", 8, 4, 10, 3, last_is_gf=True),
            stamp("kr_win_casement_lit", 9, 4),
            stamp("kr_win_casement_lit", 9, 6),
            stamp("kr_sign_vert_1x2", 10, 5),
            stamp("kr_awning_blue_2x1", 8, 8),
            stamp("kr_door_villa_1x1", 9, 9),
        ],
    })

    return buildings


def main() -> dict[str, Any]:
    saved_parts = build_bespoke_parts()
    print(f"[{PACK_ID}] generated {len(saved_parts)} bespoke parts in {PARTS_DIR}")
    buildings = make_buildings()
    return build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
