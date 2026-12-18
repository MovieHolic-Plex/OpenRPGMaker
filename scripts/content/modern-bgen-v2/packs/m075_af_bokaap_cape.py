"""Pack m075 (`m075_af_bokaap_cape`) — 20 Distinct Cape Town Bo-Kaap Vivid Pastel Townhouses & South African Coastal/Urban Buildings.

Region: `af` (Africa) · Pack Code: `m075` · Global Modern 2,000 (`modern_city`).

Generates:
  1. 6 bespoke verified 16px modular parts (`m075_*`) in:
       tiledata/modern-city/global2000/packs/m075_af_bokaap_cape/parts/
  2. 20 distinct Cape Town Bo-Kaap vivid pastel townhouses, Cape Malay spice shops,
     Victorian-veranda roasters, Camps Bay concrete-and-glass villas, Stellenbosch
     Cape-Dutch wineries, V&A Waterfront halls, Woodstock design lofts, Maboneng
     art galleries, harbor clock-offices, sunset bistros & grand waterfront hotels
     compiled to true 2-layer RPG Maker tiles + contact sheet + manifest in:
       tiledata/modern-city/global2000/packs/m075_af_bokaap_cape/

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, pixelDiff=0)
  - >= 2 roof rows on every building and setback wing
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

PACK_ID = "m075_af_bokaap_cape"
PACK_CODE = "m075"
REGION = "af"
PACK_TITLE = "아프리카 케이프타운 보카프·남아공 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Cape Town Bo-Kaap & South African Modular Parts (`m075_*`)
# ---------------------------------------------------------------------------

def make_m075_prop_capedutch_crest_2x1() -> Image.Image:
    """32x16 Iconic whitewashed Cape-Dutch holbol baroque parapet gable crest (grounded on roof)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wh_out = rc("white", 0)
    wh_lo = rc("white", 2)
    wh_mid = rc("white", 4)
    wh_hi = rc("white", 5)
    wh_top = rc("white", 6)
    cr_mid = rc("cream", 3)
    cr_hi = rc("cream", 5)
    tl_mid = rc("teal", 3)
    yl_hi = rc("yellow", 4)
    st_lo = rc("stone", 1)

    # Wide grounded cornice pedestal merging solidly into roof edge (y=11..15)
    _fill(im, 1, 11, 31, 16, wh_out)
    _fill(im, 2, 11, 30, 12, wh_top)
    _fill(im, 2, 12, 30, 14, wh_hi)
    _fill(im, 2, 14, 30, 15, wh_lo)

    # Concave-convex (holbol) Cape-Dutch baroque scroll tiers (y=2..11)
    _fill(im, 3, 9, 29, 12, wh_out)
    _fill(im, 4, 9, 28, 12, wh_hi)
    _fill(im, 6, 7, 26, 10, wh_out)
    _fill(im, 7, 7, 25, 10, wh_hi)
    _fill(im, 9, 5, 23, 8, wh_out)
    _fill(im, 10, 5, 22, 9, wh_top)
    # Central semicircular Cape-Dutch pediment crown + urn finial (y=1..5)
    _fill(im, 12, 3, 20, 6, wh_out)
    _fill(im, 13, 3, 19, 6, wh_top)
    _fill(im, 14, 1, 18, 4, wh_out)
    _fill(im, 15, 2, 17, 4, cr_hi)

    # Top-left sunlit white volute highlights & right shaded bevel
    _fill(im, 4, 9, 8, 10, wh_top)
    _fill(im, 7, 7, 11, 8, wh_top)
    _fill(im, 24, 9, 28, 11, wh_mid)
    _fill(im, 22, 7, 25, 9, wh_mid)
    _fill(im, 19, 4, 21, 7, wh_lo)

    # Central Cape-Dutch carved plaster date-cartouche & decorative plaster relief (x=13..19, y=6..11)
    _fill(im, 13, 6, 19, 11, st_lo)
    _fill(im, 14, 7, 18, 10, cr_mid)
    _fill(im, 15, 7, 17, 9, yl_hi)
    _set(im, 15, 9, tl_mid)
    _set(im, 16, 9, tl_mid)

    # Flanking Cape-Dutch moulded pilaster bands along lower frieze
    for px in (6, 10, 21, 25):
        _fill(im, px, 10, px + 1, 13, wh_lo)
        _set(im, px, 10, wh_top)
    return im


def make_m075_prop_stoep_veranda_2x1() -> Image.Image:
    """32x16 Cape Town Victorian bullnose corrugated veranda awning with white broekie-lace iron frieze."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    tl_out = rc("teal", 0)
    tl_lo = rc("teal", 1)
    tl_mid = rc("teal", 2)
    tl_hi = rc("teal", 4)
    wh_out = rc("white", 1)
    wh_mid = rc("white", 4)
    wh_top = rc("white", 6)
    st_out = rc("steel", 1)
    st_mid = rc("steel", 3)
    cr_hi = rc("cream", 5)

    # Top flashing strip anchored against facade wall (y=1..3)
    _fill(im, 1, 1, 31, 3, tl_out)
    _fill(im, 2, 2, 30, 3, wh_top)

    # Bullnose striped corrugated Cape Victorian veranda canopy (y=3..9)
    for y in range(3, 10):
        for x in range(1, 31):
            stripe = ((x - 1) // 3) % 2 == 0
            if stripe:
                col = tl_hi if y <= 4 else (tl_lo if y >= 8 else tl_mid)
            else:
                col = wh_top if y <= 5 else (wh_out if y >= 8 else cr_hi)
            _set(im, x, y, col)

    # Gutter lip & delicate Victorian white cast-iron broekie-lace valance (y=10..13)
    _fill(im, 1, 10, 31, 11, tl_out)
    _fill(im, 2, 10, 30, 11, wh_top)
    for x in range(2, 30):
        if x % 2 == 0:
            _set(im, x, 11, wh_top)
            _set(im, x, 12, wh_mid)
        else:
            _set(im, x, 11, st_out)
            _set(im, x, 12, wh_top if (x % 4 == 1) else st_out)
        if x % 4 == 0:
            _set(im, x, 13, wh_mid)

    # Slender cast-iron corner verandah brackets connecting cleanly down (x=2..3, 28..29)
    for bx in (2, 28):
        _fill(im, bx, 10, bx + 2, 16, st_out)
        _fill(im, bx, 11, bx + 1, 15, wh_top)
        _set(im, bx + 1, 12, st_mid)
    return im


def make_m075_win_georgian_sash_1x1() -> Image.Image:
    """16x16 Cape Georgian / Bo-Kaap multi-pane white sash window flanked by louvered teak/teal shutters."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    wh_out = rc("white", 1)
    wh_mid = rc("white", 4)
    wh_top = rc("white", 6)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gr_out = rc("green", 0)
    gr_lo = rc("green", 1)
    gr_mid = rc("green", 2)
    gr_hi = rc("green", 3)
    yl_hi = rc("yellow", 4)
    st_lo = rc("stone", 1)

    # Crisp white Georgian molded lintel & outer architrave (x=1..14, y=1..14)
    _fill(im, 1, 1, 15, 3, wh_out)
    _fill(im, 1, 1, 15, 2, wh_top)

    # Flanking Cape heritage emerald-green louvered wooden shutters (left x=1..3, right x=12..14)
    for sx in (1, 12):
        _fill(im, sx, 3, sx + 3, 13, gr_out)
        _fill(im, sx + 1, 3, sx + 2, 12, gr_mid)
        for sy in (4, 6, 8, 10):
            _set(im, sx + 1, sy, gr_hi)
            _set(im, sx + 1, sy + 1, gr_lo)

    # Central white Georgian 6-over-6 sash window frame (x=4..11, y=2..13)
    _fill(im, 4, 2, 12, 13, wh_top)
    _fill(im, 5, 3, 11, 12, gl_dk)
    _fill(im, 5, 4, 11, 11, gl_mid)
    # Warm sunlit pane highlights & glazing bars
    _set(im, 6, 4, gl_hi)
    _set(im, 9, 5, gl_hi)
    _set(im, 6, 9, yl_hi)
    _set(im, 9, 10, gl_hi)
    # Crisp white sash meeting rail + vertical mullion
    _fill(im, 5, 7, 11, 8, wh_top)
    _fill(im, 7, 3, 9, 12, wh_mid)
    _fill(im, 7, 3, 8, 12, wh_top)

    # Projecting stone & whitewash Georgian sill (y=13..15)
    _fill(im, 1, 13, 15, 14, wh_top)
    _fill(im, 1, 14, 15, 15, st_lo)
    return im


def make_m075_sign_cape_bistro_2x1() -> Image.Image:
    """32x16 Cape Malay / Waterfront deep-navy enamel fascia signboard with protea emblem & saffron trim."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    nv_out = rc("navy", 0)
    nv_lo = rc("navy", 1)
    nv_mid = rc("navy", 2)
    nv_hi = rc("navy", 3)
    og_mid = rc("orange", 3)
    og_hi = rc("orange", 4)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)
    pk_hi = rc("pink", 4)
    gr_hi = rc("green", 4)
    cr_top = rc("cream", 6)

    # Molded deep-navy & saffron-gold outer signboard frame
    _fill(im, 1, 2, 31, 14, nv_out)
    _fill(im, 2, 3, 30, 13, nv_mid)
    _fill(im, 2, 3, 30, 4, og_hi)     # sunlit saffron top border
    _fill(im, 2, 12, 30, 13, og_mid)  # lower saffron border
    _fill(im, 2, 4, 3, 12, yl_hi)
    _fill(im, 29, 4, 30, 12, og_mid)
    _fill(im, 3, 4, 29, 5, nv_hi)     # top-left bevel sheen
    _fill(im, 3, 11, 29, 12, nv_lo)

    # Left Cape King-Protea / spice-sunburst emblem (x=4..10, y=5..11)
    _fill(im, 5, 6, 9, 10, pk_hi)
    _fill(im, 6, 5, 8, 11, yl_top)
    _set(im, 4, 7, pk_hi)
    _set(im, 9, 7, pk_hi)
    _fill(im, 5, 10, 9, 11, gr_hi)    # fynbos leaf calyx

    # Crisp cream & gold artisan fascia lettering rhythm (x=12..27)
    for lx in (12, 15, 18, 21, 24):
        _fill(im, lx, 5, lx + 2, 11, cr_top)
        if lx in (12, 18, 24):
            _set(im, lx + 1, 7, nv_mid)
            _set(im, lx, 5, yl_top)
        else:
            _set(im, lx + 1, 9, nv_lo)
            _set(im, lx + 1, 6, yl_hi)
    _fill(im, 27, 6, 28, 10, og_hi)

    # Grounded shadow bevel under fascia plaque
    _fill(im, 2, 14, 30, 15, nv_out)
    return im


def make_m075_prop_harbor_clock_2x1() -> Image.Image:
    """32x16 Historic V&A Waterfront Victorian harbor clock pediment (brick & cream stone, grounded)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    bk_out = rc("brick", 0)
    bk_lo = rc("brick", 1)
    bk_mid = rc("brick", 3)
    bk_hi = rc("brick", 4)
    cr_lo = rc("cream", 2)
    cr_mid = rc("cream", 4)
    cr_top = rc("cream", 6)
    wh_top = rc("white", 6)
    yl_hi = rc("yellow", 4)
    yl_top = rc("yellow", 5)
    ink_dk = rc("ink", 1)

    # Solid grounded stone cornice base (x=2..30, y=12..15)
    _fill(im, 2, 12, 30, 16, bk_out)
    _fill(im, 3, 12, 29, 13, wh_top)
    _fill(im, 3, 13, 29, 15, cr_mid)
    _fill(im, 3, 14, 29, 15, cr_lo)

    # Victorian terracotta-brick pediment body with stepped sandstone scrolls (y=2..12)
    _fill(im, 5, 7, 27, 12, bk_out)
    _fill(im, 6, 8, 26, 12, bk_mid)
    _fill(im, 8, 4, 24, 9, bk_out)
    _fill(im, 9, 5, 23, 12, bk_mid)
    _fill(im, 11, 2, 21, 5, bk_out)
    _fill(im, 12, 3, 20, 5, bk_hi)
    # Gilded rooftop weather-finial cap (y=0..3, 8-connected)
    _fill(im, 15, 0, 17, 3, yl_hi)
    _set(im, 15, 0, yl_top)

    # Sunlit left cream sandstone molding trim
    _fill(im, 6, 7, 9, 8, cr_top)
    _fill(im, 9, 4, 12, 5, cr_top)
    _fill(im, 12, 2, 20, 3, wh_top)
    _fill(im, 24, 8, 26, 12, bk_lo)

    # Luminous circular harbor clock dial with gold bezel & dark hands (x=12..20, y=4..12)
    _fill(im, 13, 4, 19, 12, yl_hi)
    _fill(im, 12, 5, 20, 11, yl_hi)
    _fill(im, 13, 5, 19, 11, wh_top)
    _fill(im, 14, 5, 18, 11, cr_top)
    # Clock hands (pointing ~10:10) & cardinal tick dots
    _set(im, 16, 6, ink_dk)
    _set(im, 16, 7, ink_dk)
    _set(im, 16, 8, ink_dk)
    _set(im, 17, 7, ink_dk)
    _set(im, 18, 6, ink_dk)
    _set(im, 15, 7, ink_dk)
    _set(im, 14, 8, cr_lo)
    _set(im, 18, 8, cr_lo)
    _set(im, 16, 10, cr_lo)
    return im


def make_m075_prop_rooftop_pergola_2x1() -> Image.Image:
    """32x16 Cape coastal cedar sun-pergola & lush fynbos/protea rooftop terrace planter (grounded)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 0)
    wd_lo = rc("wood", 2)
    cd_mid = rc("cedar", 3)
    cd_hi = rc("cedar", 5)
    cd_top = rc("cedar", 6)
    st_out = rc("stone", 1)
    st_mid = rc("stone", 4)
    st_hi = rc("stone", 6)
    fg_dk = rc("foliage", 2)
    fg_mid = rc("foliage", 4)
    fg_hi = rc("foliage", 5)
    pk_hi = rc("pink", 4)
    og_hi = rc("orange", 4)

    # Slatted cedar rooftop pergola canopy beam (x=2..30, y=1..5)
    _fill(im, 2, 1, 30, 5, wd_out)
    _fill(im, 3, 2, 29, 4, cd_mid)
    for sx in range(3, 29, 3):
        _fill(im, sx, 2, sx + 2, 3, cd_top)
        _set(im, sx, 3, cd_hi)
    # Left/right pergola timber columns down into planter & stone curb (x=4..6, 26..28, y=4..15)
    for px in (4, 26):
        _fill(im, px, 4, px + 2, 15, wd_out)
        _fill(im, px, 5, px + 1, 14, cd_hi)
        _set(im, px + 1, 6, wd_lo)

    # Lush Cape fynbos & coral-pink king-protea foliage cluster under pergola (x=6..26, y=6..12)
    _fill(im, 7, 7, 25, 12, fg_dk)
    _fill(im, 8, 6, 24, 11, fg_mid)
    for fx in (9, 13, 18, 22):
        _fill(im, fx, 7, fx + 2, 10, fg_hi)
    # Bright protea / strelitzia floral accents
    for bx, by, col in ((10, 7, pk_hi), (15, 6, og_hi), (20, 7, pk_hi), (23, 8, og_hi)):
        _set(im, bx, by, col)
        _set(im, bx + 1, by, pk_hi if col == og_hi else og_hi)

    # Grounded stone rooftop terrace planter box & curb base (x=2..30, y=11..15)
    _fill(im, 2, 11, 30, 16, st_out)
    _fill(im, 3, 11, 29, 12, st_hi)
    _fill(im, 3, 12, 29, 15, st_mid)
    _fill(im, 3, 14, 29, 15, st_out)
    return im


def build_bespoke_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m075_prop_capedutch_crest_2x1": make_m075_prop_capedutch_crest_2x1,
        "m075_prop_stoep_veranda_2x1": make_m075_prop_stoep_veranda_2x1,
        "m075_win_georgian_sash_1x1": make_m075_win_georgian_sash_1x1,
        "m075_sign_cape_bistro_2x1": make_m075_sign_cape_bistro_2x1,
        "m075_prop_harbor_clock_2x1": make_m075_prop_harbor_clock_2x1,
        "m075_prop_rooftop_pergola_2x1": make_m075_prop_rooftop_pergola_2x1,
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
# 20 Distinct Cape Town Bo-Kaap & South African Modern Coastal/Urban Buildings
# ---------------------------------------------------------------------------

def make_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Vivid orange Bo-Kaap flat-roof townhouse (5x6)
    buildings.append({
        "id": "m075_af_bokaap_orange_townhouse",
        "nameKo": "비비드 오렌지 보카프 타운하우스",
        "nameEn": "Vivid Orange Bo-Kaap Flat-Roof Townhouse",
        "category": "residential",
        "style": "af",
        "interior": "house",
        "width": 5,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["케이프타운", "보카프", "타운하우스", "비비드오렌지", "남아공", "cape-town", "bo-kaap", "townhouse", "vivid-orange", "flat-roof", "south-africa"],
        "stamps": [
            deck("af_deck_white", 0, 0, 5, 2),
            stamp("m075_prop_capedutch_crest_2x1", 1, 0),
            stamp("af_prop_sat_dish", 3, 0),
            *wall_rows("af_wall_bokaap_orange", 0, 2, 6, 5, last_is_gf=True),
            stamp("m075_win_georgian_sash_1x1", 1, 2),
            stamp("m075_win_georgian_sash_1x1", 3, 2),
            stamp("af_win_casement_lit", 1, 3),
            stamp("af_win_louver", 3, 3),
            stamp("m075_prop_stoep_veranda_2x1", 1, 4),
            stamp("af_door_carved_2x1", 1, 5),
            stamp("m075_win_georgian_sash_1x1", 3, 5),
        ],
    })

    # 2. Vivid teal Bo-Kaap corner house (7x7)
    buildings.append({
        "id": "m075_af_bokaap_teal_corner",
        "nameKo": "비비드 틸 보카프 코너 하우스",
        "nameEn": "Vivid Teal Bo-Kaap Corner House",
        "category": "residential",
        "style": "af",
        "interior": "house",
        "width": 7,
        "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 5, "y": 6, "w": 1, "h": 1},
        ],
        "tags": ["보카프", "코너하우스", "틸", "케이프타운", "남아공", "bo-kaap", "corner-house", "vivid-teal", "cape-town", "south-africa"],
        "stamps": [
            # Main 4-wide Bo-Kaap corner townhouse (x=0..3, y=0..6)
            deck("af_deck_white", 0, 0, 4, 2),
            stamp("m075_prop_capedutch_crest_2x1", 1, 0),
            *wall_rows("af_wall_bokaap_teal", 0, 2, 7, 4, last_is_gf=True),
            # Stepped 3-wide side terrace wing (x=4..6, y=1..6, 2 roof rows)
            deck("af_deck_ochre", 4, 1, 3, 2),
            stamp("af_prop_water_tank", 5, 1),
            *wall_rows("af_wall_bokaap_teal", 4, 3, 7, 3, last_is_gf=True),
            # Sash & louver openings
            stamp("m075_win_georgian_sash_1x1", 1, 2),
            stamp("m075_win_georgian_sash_1x1", 2, 2),
            stamp("af_win_casement_lit", 1, 3),
            stamp("af_win_casement", 2, 3),
            stamp("m075_win_georgian_sash_1x1", 5, 3),
            stamp("af_win_louver", 1, 4),
            stamp("af_win_breeze", 2, 4),
            stamp("af_win_casement_lit", 5, 4),
            stamp("m075_prop_stoep_veranda_2x1", 1, 5),
            stamp("af_awning_yellow_2x1", 4, 5),
            stamp("af_door_carved_2x1", 1, 6),
            stamp("af_door_arch_1x1", 5, 6),
        ],
    })

    # 3. Twin orange-and-teal Bo-Kaap rowhouse (10x6)
    buildings.append({
        "id": "m075_af_bokaap_twin_rowhouse",
        "nameKo": "오렌지·틸 트윈 보카프 연립주택",
        "nameEn": "Twin Orange-and-Teal Bo-Kaap Rowhouse",
        "category": "residential",
        "style": "af",
        "interior": "house",
        "width": 10,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 7, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["보카프", "트윈연립", "오렌지틸", "케이프타운", "컬러풀", "bo-kaap", "twin-rowhouse", "orange-teal", "cape-town", "pastel"],
        "stamps": [
            # Left 5-wide vivid orange townhouse (x=0..4)
            deck("af_deck_white", 0, 0, 5, 2),
            stamp("m075_prop_capedutch_crest_2x1", 1, 0),
            *wall_rows("af_wall_bokaap_orange", 0, 2, 6, 5, last_is_gf=True),
            # Right 5-wide vivid teal townhouse (x=5..9)
            deck("af_deck_ochre", 5, 0, 5, 2),
            stamp("m075_prop_capedutch_crest_2x1", 7, 0),
            *wall_rows("af_wall_bokaap_teal", 5, 2, 6, 5, last_is_gf=True),
            # Symmetrical Cape Georgian sash bays
            stamp("m075_win_georgian_sash_1x1", 1, 2),
            stamp("m075_win_georgian_sash_1x1", 3, 2),
            stamp("m075_win_georgian_sash_1x1", 6, 2),
            stamp("m075_win_georgian_sash_1x1", 8, 2),
            stamp("af_win_casement_lit", 1, 3),
            stamp("af_win_louver", 3, 3),
            stamp("af_win_louver", 6, 3),
            stamp("af_win_casement_lit", 8, 3),
            stamp("m075_prop_stoep_veranda_2x1", 1, 4),
            stamp("af_awning_yellow_2x1", 7, 4),
            stamp("af_door_carved_2x1", 1, 5),
            stamp("af_win_casement", 3, 5),
            stamp("af_win_casement", 6, 5),
            stamp("af_door_carved_2x1", 7, 5),
        ],
    })

    # 4. Cape Malay spice & bakery shop (6x6)
    buildings.append({
        "id": "m075_af_cape_malay_spice_bakery",
        "nameKo": "케이프 말레이 향신료·베이커리 상점",
        "nameEn": "Cape Malay Spice & Bakery Shop",
        "category": "commercial",
        "style": "af",
        "interior": "shop",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["케이프말레이", "향신료가게", "베이커리", "보카프", "상점", "cape-malay", "spice-shop", "bakery", "bo-kaap", "cape-town"],
        "stamps": [
            *sloped_roof("af_roof_terra", 0, 0, 6, rows=2),
            stamp("m075_prop_capedutch_crest_2x1", 2, 0),
            *wall_rows("af_wall_bokaap_orange", 0, 2, 5, 6, last_is_gf=False),
            wall_row("af_wall_white", 0, 5, 6, gf=True),
            stamp("af_win_arch_maghreb", 1, 2),
            stamp("m075_win_georgian_sash_1x1", 2, 2),
            stamp("m075_win_georgian_sash_1x1", 3, 2),
            stamp("af_win_arch_maghreb", 4, 2),
            stamp("m075_sign_cape_bistro_2x1", 2, 3),
            stamp("af_win_louver", 1, 3),
            stamp("af_win_louver", 4, 3),
            stamp("af_awning_yellow_2x1", 1, 4),
            stamp("af_awning_teal_2x1", 3, 4),
            stamp("af_door_carved_2x1", 1, 5),
            stamp("af_win_shop_2x1", 3, 5),
        ],
    })

    # 5. Cape Town Victorian-veranda coffee roaster (7x7)
    buildings.append({
        "id": "m075_af_victorian_coffee_roaster",
        "nameKo": "케이프타운 빅토리안 베란다 커피 로스터리",
        "nameEn": "Cape Town Victorian-Veranda Coffee Roaster",
        "category": "commercial",
        "style": "af",
        "interior": "cafe",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["커피로스터리", "빅토리안베란다", "카페", "케이프타운", "브루키레이스", "coffee-roaster", "victorian-veranda", "cafe", "broekie-lace", "cape-town"],
        "stamps": [
            *sloped_roof("af_roof_tin_blue", 0, 0, 7, rows=2),
            stamp("af_prop_hvac", 1, 0),
            stamp("af_prop_solar_2x1", 4, 0),
            *wall_rows("af_wall_white", 0, 2, 6, 7, last_is_gf=False),
            wall_row("af_wall_bokaap_teal", 0, 6, 7, gf=True),
            stamp("m075_win_georgian_sash_1x1", 1, 2),
            stamp("af_win_casement_lit", 3, 2),
            stamp("m075_win_georgian_sash_1x1", 5, 2),
            stamp("af_win_louver", 1, 3),
            stamp("af_win_casement_lit", 2, 3),
            stamp("af_win_casement_lit", 4, 3),
            stamp("af_win_louver", 5, 3),
            stamp("m075_sign_cape_bistro_2x1", 2, 4),
            # Full Victorian broekie-lace cast-iron stoep veranda across storefront
            stamp("m075_prop_stoep_veranda_2x1", 1, 5),
            stamp("m075_prop_stoep_veranda_2x1", 4, 5),
            stamp("af_door_glass_2x1", 2, 6),
            stamp("af_win_shop_2x1", 4, 6),
        ],
    })

    # 6. Camps Bay modern concrete-and-glass villa (9x6)
    buildings.append({
        "id": "m075_af_campsbay_modern_villa",
        "nameKo": "캠프스베이 모던 콘크리트·글라스 빌라",
        "nameEn": "Camps Bay Modern Concrete-and-Glass Villa",
        "category": "residential",
        "style": "af",
        "interior": "house",
        "width": 9,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["캠프스베이", "모던빌라", "콘크리트글라스", "해안주택", "케이프타운", "camps-bay", "modern-villa", "concrete-glass", "coastal-luxury", "cape-town"],
        "stamps": [
            # Left 5-wide panoramic Atlantic-view glass pavilion (x=0..4, y=0..5)
            deck("af_deck_conc", 0, 0, 5, 2),
            stamp("af_prop_solar_2x1", 1, 0),
            stamp("af_prop_hvac", 3, 0),
            *wall_rows("af_wall_glass", 0, 2, 4, 5, last_is_gf=False),
            *wall_rows("af_wall_conc", 0, 4, 6, 5, last_is_gf=True),
            # Right 4-wide stepped coastal sun-deck & pergola wing (x=5..8, y=1..5, 2 roof rows)
            deck("gl_deck_conc", 5, 1, 4, 2),
            stamp("m075_prop_rooftop_pergola_2x1", 6, 1),
            *wall_rows("af_wall_conc", 5, 3, 6, 4, last_is_gf=True),
            # Glazed ribbon openings & breeze-block privacy screens
            stamp("gl_win_ribbon", 1, 2),
            stamp("gl_win_ribbon", 2, 2),
            stamp("gl_win_ribbon", 3, 2),
            stamp("gl_win_ribbon", 6, 3),
            stamp("af_win_breeze", 7, 3),
            stamp("af_win_casement_lit", 1, 4),
            stamp("af_win_breeze", 3, 4),
            stamp("af_win_casement_lit", 6, 4),
            stamp("af_door_glass_2x1", 2, 5),
            stamp("af_win_shop_2x1", 6, 5),
        ],
    })

    # 7. Stellenbosch Cape-Dutch whitewashed winery hall (11x7)
    buildings.append({
        "id": "m075_af_stellenbosch_winery_hall",
        "nameKo": "스텔렌보스 케이프더치 화이트 와이너리 홀",
        "nameEn": "Stellenbosch Cape-Dutch Whitewashed Winery Hall",
        "category": "commercial",
        "style": "af",
        "interior": "restaurant",
        "width": 11,
        "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["스텔렌보스", "케이프더치", "와이너리", "화이트워시", "초가지붕", "stellenbosch", "cape-dutch", "winery", "whitewashed", "thatch-roof", "south-africa"],
        "stamps": [
            # Central 5-wide Cape-Dutch manor hall with thatch roof & holbol gable (x=3..7, y=0..6)
            *sloped_roof("af_roof_thatch", 3, 0, 5, rows=2),
            stamp("m075_prop_capedutch_crest_2x1", 4, 0),
            *wall_rows("af_wall_white", 3, 2, 7, 5, last_is_gf=True),
            # Left 3-wide winery tasting wing (x=0..2, y=1..6, 2 roof rows)
            *sloped_roof("af_roof_thatch", 0, 1, 3, rows=2),
            *wall_rows("af_wall_white", 0, 3, 7, 3, last_is_gf=True),
            # Right 3-wide barrel cellar wing (x=8..10, y=1..6, 2 roof rows)
            *sloped_roof("af_roof_thatch", 8, 1, 3, rows=2),
            *wall_rows("af_wall_white", 8, 3, 7, 3, last_is_gf=True),
            # Crisp Georgian sash symmetry across manor facade
            stamp("m075_win_georgian_sash_1x1", 4, 2),
            stamp("m075_win_georgian_sash_1x1", 6, 2),
            stamp("m075_win_georgian_sash_1x1", 1, 3),
            stamp("af_win_casement_lit", 4, 3),
            stamp("af_win_casement_lit", 6, 3),
            stamp("m075_win_georgian_sash_1x1", 9, 3),
            stamp("af_win_louver", 1, 4),
            stamp("m075_sign_cape_bistro_2x1", 4, 4),
            stamp("af_win_louver", 9, 4),
            stamp("m075_prop_stoep_veranda_2x1", 4, 5),
            stamp("m075_win_georgian_sash_1x1", 1, 5),
            stamp("m075_win_georgian_sash_1x1", 9, 5),
            stamp("af_door_carved_2x1", 4, 6),
        ],
    })

    # 8. Waterfront craft-beer & seafood hall (10x7)
    buildings.append({
        "id": "m075_af_waterfront_seafood_hall",
        "nameKo": "V&A 워터프론트 크래프트비어·시푸드 홀",
        "nameEn": "Waterfront Craft-Beer & Seafood Hall",
        "category": "commercial",
        "style": "af",
        "interior": "restaurant",
        "width": 10,
        "height": 7,
        "doorEvents": [
            {"x": 4, "y": 6, "w": 2, "h": 1},
            {"x": 1, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["워터프론트", "크래프트비어", "시푸드홀", "항구레스토랑", "케이프타운", "waterfront", "craft-beer", "seafood-hall", "va-waterfront", "cape-town"],
        "stamps": [
            *sloped_roof("af_roof_tin_rust", 0, 0, 10, rows=2),
            stamp("gl_prop_skylight_2x1", 1, 0),
            stamp("m075_prop_harbor_clock_2x1", 4, 0),
            stamp("gl_prop_skylight_2x1", 7, 0),
            *wall_rows("gl_wall_industrial", 0, 2, 5, 10, last_is_gf=False),
            *wall_rows("gl_wall_sandstone", 0, 5, 7, 10, last_is_gf=True),
            # Harbor warehouse multi-pane factory windows
            stamp("gl_win_factory_2x1", 1, 2),
            stamp("gl_win_factory_2x1", 4, 2),
            stamp("gl_win_factory_2x1", 7, 2),
            stamp("af_win_casement_lit", 1, 3),
            stamp("af_win_casement_lit", 2, 3),
            stamp("af_win_casement_lit", 7, 3),
            stamp("af_win_casement_lit", 8, 3),
            stamp("m075_sign_cape_bistro_2x1", 4, 4),
            stamp("af_awning_red_2x1", 1, 5),
            stamp("m075_prop_stoep_veranda_2x1", 4, 5),
            stamp("af_awning_teal_2x1", 7, 5),
            stamp("af_door_shutter_2x1", 1, 6),
            stamp("af_door_glass_2x1", 4, 6),
            stamp("af_win_shop_2x1", 7, 6),
        ],
    })

    # 9. Modern Woodstock brick-and-steel design loft (8x8)
    buildings.append({
        "id": "m075_af_woodstock_design_loft",
        "nameKo": "우드스톡 모던 브릭·스틸 디자인 로프트",
        "nameEn": "Modern Woodstock Brick-and-Steel Design Loft",
        "category": "commercial",
        "style": "af",
        "interior": "office",
        "width": 8,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 5, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["우드스톡", "디자인로프트", "브릭스틸", "창작스튜디오", "케이프타운", "woodstock", "design-loft", "brick-steel", "industrial-modern", "cape-town"],
        "stamps": [
            deck("gl_deck_steel", 0, 0, 8, 2),
            stamp("gl_prop_skylight_2x1", 1, 0),
            stamp("af_prop_hvac", 4, 0),
            stamp("af_prop_antenna", 6, 0),
            *wall_rows("gl_wall_industrial", 0, 2, 7, 8, last_is_gf=False),
            wall_row("af_wall_conc", 0, 7, 8, gf=True),
            # Loft studio factory glazing & ribbon windows
            stamp("gl_win_factory_2x1", 1, 2),
            stamp("gl_win_factory_2x1", 5, 2),
            stamp("gl_win_ribbon", 1, 3),
            stamp("gl_win_ribbon", 2, 3),
            stamp("af_win_breeze", 4, 3),
            stamp("gl_win_ribbon", 5, 3),
            stamp("gl_win_ribbon", 6, 3),
            stamp("gl_win_factory_2x1", 1, 4),
            stamp("gl_win_factory_2x1", 5, 4),
            stamp("af_win_casement_lit", 1, 5),
            stamp("af_sign_market_2x1", 3, 5),
            stamp("af_win_casement_lit", 6, 5),
            stamp("af_awning_teal_2x1", 5, 6),
            stamp("gl_door_loading_2x1", 1, 7),
            stamp("af_door_glass_2x1", 5, 7),
        ],
    })

    # 10. Coastal surf & outdoor shop (6x5)
    buildings.append({
        "id": "m075_af_coastal_surf_outdoor_shop",
        "nameKo": "케이프 해안 서핑·아웃도어 숍",
        "nameEn": "Coastal Surf & Outdoor Shop",
        "category": "commercial",
        "style": "af",
        "interior": "shop",
        "width": 6,
        "height": 5,
        "doorEvents": [{"x": 1, "y": 4, "w": 2, "h": 1}],
        "tags": ["서핑숍", "아웃도어", "뮤젠버그", "해안상점", "케이프타운", "surf-shop", "outdoor-gear", "muizenberg", "coastal-shop", "cape-town"],
        "stamps": [
            *sloped_roof("af_roof_tin_blue", 0, 0, 6, rows=2),
            stamp("af_prop_solar_2x1", 2, 0),
            *wall_rows("af_wall_bokaap_teal", 0, 2, 5, 6, last_is_gf=True),
            stamp("af_win_louver", 1, 2),
            stamp("af_sign_market_2x1", 2, 2),
            stamp("af_win_louver", 4, 2),
            stamp("af_awning_yellow_2x1", 1, 3),
            stamp("af_awning_red_2x1", 3, 3),
            stamp("af_door_glass_2x1", 1, 4),
            stamp("af_win_shop_2x1", 3, 4),
        ],
    })

    # 11. Johannesburg Maboneng art-gallery block (9x8)
    buildings.append({
        "id": "m075_af_maboneng_art_gallery",
        "nameKo": "요하네스버그 마보넹 아트 갤러리 블록",
        "nameEn": "Johannesburg Maboneng Art-Gallery Block",
        "category": "cultural",
        "style": "af",
        "interior": "museum",
        "width": 9,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["요하네스버그", "마보넹", "아트갤러리", "현대미술관", "남아공", "johannesburg", "maboneng", "art-gallery", "contemporary-art", "south-africa"],
        "stamps": [
            deck("af_deck_conc", 0, 0, 9, 2),
            stamp("m075_prop_rooftop_pergola_2x1", 1, 0),
            stamp("gl_prop_skylight_2x1", 4, 0),
            stamp("af_prop_hvac", 7, 0),
            # Left 5-wide architectural concrete gallery block (x=0..4, y=2..7)
            *wall_rows("af_wall_conc", 0, 2, 8, 5, last_is_gf=True),
            # Right 4-wide glazed contemporary exhibition atrium (x=5..8, y=2..7)
            *wall_rows("af_wall_glass", 5, 2, 8, 4, last_is_gf=True),
            # Bold modernist rhythm
            stamp("af_win_breeze", 1, 2),
            stamp("af_win_breeze", 2, 2),
            stamp("af_win_breeze", 3, 2),
            stamp("gl_win_ribbon", 6, 2),
            stamp("gl_win_ribbon", 7, 2),
            stamp("gl_win_factory_2x1", 1, 3),
            stamp("gl_win_ribbon", 6, 3),
            stamp("gl_win_ribbon", 7, 3),
            stamp("af_win_casement_lit", 1, 4),
            stamp("af_win_breeze", 3, 4),
            stamp("gl_win_ribbon", 6, 4),
            stamp("gl_win_ribbon", 7, 4),
            stamp("gl_sign_civic_2x1", 2, 5),
            stamp("af_awning_red_2x1", 6, 6),
            stamp("af_door_glass_2x1", 2, 7),
            stamp("gl_door_civic_2x1", 6, 7),
        ],
    })

    # 12. Boutique guest-lodge townhouse (7x7)
    buildings.append({
        "id": "m075_af_boutique_guest_lodge",
        "nameKo": "부티크 게스트 롯지 타운하우스",
        "nameEn": "Boutique Guest-Lodge Townhouse",
        "category": "commercial",
        "style": "af",
        "interior": "hotel",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["게스트롯지", "부티크호텔", "타운하우스", "케이프타운", "숙박", "guest-lodge", "boutique-hotel", "townhouse", "cape-town", "south-africa"],
        "stamps": [
            *sloped_roof("af_roof_terra", 0, 0, 7, rows=2),
            stamp("m075_prop_capedutch_crest_2x1", 2, 0),
            stamp("af_prop_water_tank", 5, 0),
            *wall_rows("af_wall_adobe", 0, 2, 6, 7, last_is_gf=False),
            wall_row("af_wall_white", 0, 6, 7, gf=True),
            stamp("m075_win_georgian_sash_1x1", 1, 2),
            stamp("af_win_arch_maghreb", 3, 2),
            stamp("m075_win_georgian_sash_1x1", 5, 2),
            stamp("af_win_casement_lit", 1, 3),
            stamp("af_win_louver", 3, 3),
            stamp("af_win_casement_lit", 5, 3),
            stamp("m075_sign_cape_bistro_2x1", 2, 4),
            stamp("m075_prop_stoep_veranda_2x1", 1, 5),
            stamp("m075_prop_stoep_veranda_2x1", 4, 5),
            stamp("af_door_carved_2x1", 2, 6),
            stamp("m075_win_georgian_sash_1x1", 5, 6),
        ],
    })

    # 13. Jazz & live-music club house (7x6)
    buildings.append({
        "id": "m075_af_jazz_livemusic_club",
        "nameKo": "케이프 재즈·라이브뮤직 클럽 하우스",
        "nameEn": "Jazz & Live-Music Club House",
        "category": "commercial",
        "style": "af",
        "interior": "bar",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["재즈클럽", "라이브뮤직", "롱스트리트", "케이프타운", "바", "jazz-club", "live-music", "long-street", "cape-town", "nightlife"],
        "stamps": [
            deck("af_deck_conc", 0, 0, 7, 2),
            stamp("af_prop_hvac", 1, 0),
            stamp("m075_prop_rooftop_pergola_2x1", 4, 0),
            *wall_rows("af_wall_bokaap_orange", 0, 2, 5, 7, last_is_gf=False),
            wall_row("gl_wall_industrial", 0, 5, 7, gf=True),
            stamp("af_win_casement_lit", 1, 2),
            stamp("af_win_arch_maghreb", 3, 2),
            stamp("af_win_casement_lit", 5, 2),
            stamp("af_win_louver", 1, 3),
            stamp("m075_sign_cape_bistro_2x1", 2, 3),
            stamp("af_win_louver", 5, 3),
            stamp("m075_prop_stoep_veranda_2x1", 1, 4),
            stamp("af_awning_red_2x1", 4, 4),
            stamp("af_door_carved_2x1", 2, 5),
            stamp("af_win_shop_2x1", 4, 5),
        ],
    })

    # 14. Corner bookstore & deli (6x6)
    buildings.append({
        "id": "m075_af_corner_bookstore_deli",
        "nameKo": "코너 서점·델리 타운하우스",
        "nameEn": "Corner Bookstore & Deli",
        "category": "commercial",
        "style": "af",
        "interior": "shop",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 1, "h": 1}],
        "tags": ["코너서점", "델리", "북카페", "클루프스트리트", "케이프타운", "bookstore", "deli", "corner-shop", "kloof-street", "cape-town"],
        "stamps": [
            deck("af_deck_white", 0, 0, 6, 2),
            stamp("af_prop_sat_dish", 1, 0),
            stamp("af_prop_solar_2x1", 3, 0),
            *wall_rows("af_wall_bokaap_teal", 0, 2, 5, 6, last_is_gf=False),
            wall_row("af_wall_white", 0, 5, 6, gf=True),
            stamp("m075_win_georgian_sash_1x1", 1, 2),
            stamp("af_win_casement_lit", 2, 2),
            stamp("af_win_casement_lit", 3, 2),
            stamp("m075_win_georgian_sash_1x1", 4, 2),
            stamp("m075_sign_cape_bistro_2x1", 2, 3),
            stamp("af_awning_teal_2x1", 1, 4),
            stamp("af_awning_yellow_2x1", 3, 4),
            stamp("af_door_arch_1x1", 1, 5),
            stamp("af_win_shop_2x1", 3, 5),
        ],
    })

    # 15. Colorful 3-bay Bo-Kaap terraced block (12x6)
    buildings.append({
        "id": "m075_af_bokaap_3bay_terrace",
        "nameKo": "보카프 3연립 컬러풀 테라스 블록",
        "nameEn": "Colorful 3-Bay Bo-Kaap Terraced Block",
        "category": "residential",
        "style": "af",
        "interior": "house",
        "width": 12,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 5, "y": 5, "w": 2, "h": 1},
            {"x": 9, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["보카프", "3연립", "컬러풀테라스", "웨일스트리트", "케이프타운", "bo-kaap", "3-bay-terrace", "wale-street", "colorful-row", "cape-town"],
        "stamps": [
            # Bay 1: Vivid Orange Bo-Kaap house (x=0..3)
            deck("af_deck_white", 0, 0, 4, 2),
            stamp("m075_prop_capedutch_crest_2x1", 1, 0),
            *wall_rows("af_wall_bokaap_orange", 0, 2, 6, 4, last_is_gf=True),
            # Bay 2: Vivid Teal Bo-Kaap house (x=4..7)
            deck("af_deck_ochre", 4, 0, 4, 2),
            stamp("m075_prop_capedutch_crest_2x1", 5, 0),
            *wall_rows("af_wall_bokaap_teal", 4, 2, 6, 4, last_is_gf=True),
            # Bay 3: Crisp Whitewash Cape-Malay house (x=8..11)
            deck("af_deck_white", 8, 0, 4, 2),
            stamp("af_prop_crenel_2x1", 9, 0),
            *wall_rows("af_wall_white", 8, 2, 6, 4, last_is_gf=True),
            # Facade openings across all 3 terraced bays
            stamp("m075_win_georgian_sash_1x1", 1, 2),
            stamp("m075_win_georgian_sash_1x1", 2, 2),
            stamp("af_win_arch_maghreb", 5, 2),
            stamp("af_win_arch_maghreb", 6, 2),
            stamp("m075_win_georgian_sash_1x1", 9, 2),
            stamp("m075_win_georgian_sash_1x1", 10, 2),
            stamp("af_win_casement_lit", 1, 3),
            stamp("af_win_louver", 2, 3),
            stamp("af_win_casement_lit", 5, 3),
            stamp("af_win_casement_lit", 6, 3),
            stamp("af_win_louver", 9, 3),
            stamp("af_win_casement_lit", 10, 3),
            stamp("m075_prop_stoep_veranda_2x1", 1, 4),
            stamp("af_awning_yellow_2x1", 5, 4),
            stamp("af_awning_teal_2x1", 9, 4),
            stamp("af_door_carved_2x1", 1, 5),
            stamp("af_door_carved_2x1", 5, 5),
            stamp("af_door_carved_2x1", 9, 5),
        ],
    })

    # 16. Botanical garden conservatory cafe (10x6)
    buildings.append({
        "id": "m075_af_botanical_conservatory_cafe",
        "nameKo": "커스텐보시 보태니컬 온실 카페",
        "nameEn": "Botanical Garden Conservatory Cafe",
        "category": "commercial",
        "style": "af",
        "interior": "cafe",
        "width": 10,
        "height": 6,
        "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 1}],
        "tags": ["보태니컬가든", "온실카페", "커스텐보시", "핀보스", "케이프타운", "botanical-garden", "conservatory", "glasshouse-cafe", "kirstenbosch", "fynbos"],
        "stamps": [
            # Central 4-wide glass conservatory dome pavilion (x=3..6, y=0..5)
            deck("af_deck_white", 3, 0, 4, 2),
            stamp("af_prop_dome_2x2", 4, 0),
            *wall_rows("af_wall_glass", 3, 2, 6, 4, last_is_gf=True),
            # Left 3-wide fynbos pergola garden terrace wing (x=0..2, y=1..5, 2 roof rows)
            deck("af_deck_ochre", 0, 1, 3, 2),
            stamp("m075_prop_rooftop_pergola_2x1", 1, 1),
            *wall_rows("af_wall_white", 0, 3, 6, 3, last_is_gf=True),
            # Right 3-wide protea pergola tea wing (x=7..9, y=1..5, 2 roof rows)
            deck("af_deck_ochre", 7, 1, 3, 2),
            stamp("m075_prop_rooftop_pergola_2x1", 7, 1),
            *wall_rows("af_wall_white", 7, 3, 6, 3, last_is_gf=True),
            # Glass conservatory & garden facade windows
            stamp("gl_win_ribbon", 4, 2),
            stamp("gl_win_ribbon", 5, 2),
            stamp("m075_win_georgian_sash_1x1", 1, 3),
            stamp("m075_sign_cape_bistro_2x1", 4, 3),
            stamp("m075_win_georgian_sash_1x1", 8, 3),
            stamp("af_win_louver", 1, 4),
            stamp("m075_prop_stoep_veranda_2x1", 4, 4),
            stamp("af_win_louver", 8, 4),
            stamp("af_win_casement_lit", 1, 5),
            stamp("af_door_glass_2x1", 4, 5),
            stamp("af_win_casement_lit", 8, 5),
        ],
    })

    # 17. Modern timber-and-stone eco townhouse (6x7)
    buildings.append({
        "id": "m075_af_timber_stone_eco_townhouse",
        "nameKo": "모던 목재·석재 에코 타운하우스",
        "nameEn": "Modern Timber-and-Stone Eco Townhouse",
        "category": "residential",
        "style": "af",
        "interior": "house",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["에코타운하우스", "목재석재", "친환경주택", "태양광", "남아공", "eco-townhouse", "timber-stone", "solar-roof", "sustainable", "cape-town"],
        "stamps": [
            *sloped_roof("gl_roof_steel", 0, 0, 6, rows=2),
            stamp("af_prop_solar_2x1", 1, 0),
            stamp("af_prop_solar_2x1", 3, 0),
            *wall_rows("gl_wall_sandstone", 0, 2, 5, 6, last_is_gf=False),
            *wall_rows("af_wall_adobe", 0, 5, 7, 6, last_is_gf=True),
            # Timber louvers, breeze-blocks & warm passive-solar windows
            stamp("af_win_louver", 1, 2),
            stamp("gl_win_ribbon", 2, 2),
            stamp("gl_win_ribbon", 3, 2),
            stamp("af_win_louver", 4, 2),
            stamp("af_win_breeze", 1, 3),
            stamp("af_win_casement_lit", 2, 3),
            stamp("af_win_casement_lit", 3, 3),
            stamp("af_win_breeze", 4, 3),
            stamp("af_win_louver", 1, 4),
            stamp("af_win_louver", 4, 4),
            stamp("m075_prop_stoep_veranda_2x1", 2, 5),
            stamp("af_door_glass_2x1", 2, 6),
        ],
    })

    # 18. Historic harbor clock-office (8x9)
    buildings.append({
        "id": "m075_af_harbor_clock_office",
        "nameKo": "역사적 케이프 항구 시계탑 오피스",
        "nameEn": "Historic Harbor Clock-Office",
        "category": "civic",
        "style": "af",
        "interior": "office",
        "width": 8,
        "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["항구시계탑", "워터프론트", "빅토리안", "관공서", "랜드마크", "harbor-clock", "clock-tower", "va-waterfront", "victorian-office", "cape-town"],
        "stamps": [
            # Left 4-wide historic red-ochre Victorian harbor clock tower (x=0..3, y=0..8)
            *sloped_roof("af_roof_tin_rust", 0, 0, 4, rows=2),
            stamp("m075_prop_harbor_clock_2x1", 1, 0),
            *wall_rows("af_wall_bokaap_orange", 0, 2, 7, 4, last_is_gf=False),
            *wall_rows("gl_wall_sandstone", 0, 7, 9, 4, last_is_gf=True),
            # Right 4-wide harbor master whitewash office wing (x=4..7, y=2..8, 2 roof rows)
            *sloped_roof("af_roof_tin_blue", 4, 2, 4, rows=2),
            stamp("af_prop_antenna", 6, 2),
            *wall_rows("af_wall_white", 4, 4, 9, 4, last_is_gf=True),
            # Clock-tower bays
            stamp("af_win_arch_maghreb", 1, 2),
            stamp("af_win_arch_maghreb", 2, 2),
            stamp("m075_win_georgian_sash_1x1", 1, 3),
            stamp("m075_win_georgian_sash_1x1", 2, 3),
            stamp("af_win_casement_lit", 1, 4),
            stamp("af_win_casement_lit", 2, 4),
            stamp("m075_win_georgian_sash_1x1", 5, 4),
            stamp("m075_win_georgian_sash_1x1", 6, 4),
            stamp("gl_sign_civic_2x1", 1, 5),
            stamp("af_win_casement_lit", 5, 5),
            stamp("af_win_casement_lit", 6, 5),
            stamp("af_win_louver", 1, 6),
            stamp("af_win_louver", 2, 6),
            stamp("m075_sign_cape_bistro_2x1", 5, 6),
            stamp("m075_prop_stoep_veranda_2x1", 1, 7),
            stamp("af_awning_teal_2x1", 5, 7),
            stamp("gl_door_civic_2x1", 1, 8),
            stamp("af_door_glass_2x1", 5, 8),
        ],
    })

    # 19. Sunset rooftop-terrace bistro (9x7)
    buildings.append({
        "id": "m075_af_sunset_rooftop_bistro",
        "nameKo": "선셋 루프탑 테라스 비스트로",
        "nameEn": "Sunset Rooftop-Terrace Bistro",
        "category": "commercial",
        "style": "af",
        "interior": "restaurant",
        "width": 9,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["루프탑비스트로", "선셋테라스", "시포인트", "케이프타운", "레스토랑", "rooftop-bistro", "sunset-terrace", "sea-point", "cape-town", "dining"],
        "stamps": [
            # Spacious 3-row sunset ochre rooftop terrace deck (y=0..2)
            deck("af_deck_ochre", 0, 0, 9, 3),
            stamp("m075_prop_rooftop_pergola_2x1", 1, 0),
            stamp("m075_prop_rooftop_pergola_2x1", 6, 0),
            stamp("gl_prop_skylight_2x1", 3, 1),
            stamp("af_prop_hvac", 7, 1),
            *wall_rows("af_wall_white", 0, 3, 5, 9, last_is_gf=False),
            *wall_rows("af_wall_bokaap_orange", 0, 5, 7, 9, last_is_gf=True),
            # Sunlit dining windows & coastal signage
            stamp("af_win_casement_lit", 1, 3),
            stamp("gl_win_ribbon", 3, 3),
            stamp("gl_win_ribbon", 4, 3),
            stamp("gl_win_ribbon", 5, 3),
            stamp("af_win_casement_lit", 7, 3),
            stamp("af_win_louver", 1, 4),
            stamp("m075_sign_cape_bistro_2x1", 3, 4),
            stamp("af_win_louver", 7, 4),
            stamp("m075_prop_stoep_veranda_2x1", 1, 5),
            stamp("af_awning_yellow_2x1", 3, 5),
            stamp("m075_prop_stoep_veranda_2x1", 6, 5),
            stamp("af_win_shop_2x1", 1, 6),
            stamp("af_door_glass_2x1", 3, 6),
            stamp("af_win_shop_2x1", 6, 6),
        ],
    })

    # 20. Grand Cape waterfront hotel (13x10)
    buildings.append({
        "id": "m075_af_grand_cape_waterfront_hotel",
        "nameKo": "그랜드 케이프 워터프론트 호텔",
        "nameEn": "Grand Cape Waterfront Hotel",
        "category": "landmark",
        "style": "af",
        "interior": "hotel",
        "width": 13,
        "height": 10,
        "doorEvents": [
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 10, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["그랜드호텔", "워터프론트", "랜드마크", "케이프타운", "테이블베이", "grand-hotel", "waterfront-hotel", "landmark", "cape-town", "south-africa"],
        "stamps": [
            # Central 7-wide grand waterfront hotel pavilion (x=3..9, y=0..9)
            *sloped_roof("gl_roof_teal", 3, 0, 7, rows=2),
            stamp("m075_prop_harbor_clock_2x1", 5, 0),
            stamp("af_prop_hvac", 4, 0),
            stamp("af_prop_hvac", 8, 0),
            *wall_rows("af_wall_white", 3, 2, 8, 7, last_is_gf=False),
            *wall_rows("gl_wall_sandstone", 3, 8, 10, 7, last_is_gf=True),
            # Left 3-wide Bo-Kaap vivid orange heritage wing (x=0..2, y=2..9, 2 roof rows)
            deck("af_deck_white", 0, 2, 3, 2),
            stamp("m075_prop_capedutch_crest_2x1", 1, 2),
            *wall_rows("af_wall_bokaap_orange", 0, 4, 10, 3, last_is_gf=True),
            # Right 3-wide Bo-Kaap vivid teal heritage wing (x=10..12, y=2..9, 2 roof rows)
            deck("af_deck_white", 10, 2, 3, 2),
            stamp("m075_prop_capedutch_crest_2x1", 10, 2),
            *wall_rows("af_wall_bokaap_teal", 10, 4, 10, 3, last_is_gf=True),
            # Grand central upper hotel suites (y=2..6)
            stamp("m075_win_georgian_sash_1x1", 4, 2),
            stamp("af_win_arch_maghreb", 6, 2),
            stamp("m075_win_georgian_sash_1x1", 8, 2),
            stamp("af_win_casement_lit", 4, 3),
            stamp("af_win_casement_lit", 5, 3),
            stamp("af_win_casement_lit", 7, 3),
            stamp("af_win_casement_lit", 8, 3),
            # Wings & central mid floors (y=4..7)
            stamp("m075_win_georgian_sash_1x1", 1, 4),
            stamp("m075_win_georgian_sash_1x1", 4, 4),
            stamp("af_win_arch_maghreb", 6, 4),
            stamp("m075_win_georgian_sash_1x1", 8, 4),
            stamp("m075_win_georgian_sash_1x1", 11, 4),
            stamp("af_win_casement_lit", 1, 5),
            stamp("af_win_louver", 4, 5),
            stamp("af_win_casement_lit", 5, 5),
            stamp("af_win_casement_lit", 7, 5),
            stamp("af_win_louver", 8, 5),
            stamp("af_win_casement_lit", 11, 5),
            stamp("af_win_louver", 1, 6),
            stamp("m075_win_georgian_sash_1x1", 4, 6),
            stamp("m075_win_georgian_sash_1x1", 8, 6),
            stamp("af_win_louver", 11, 6),
            stamp("af_win_casement_lit", 1, 7),
            stamp("m075_sign_cape_bistro_2x1", 5, 7),
            stamp("af_win_casement_lit", 11, 7),
            # Ground-floor grand Victorian stoep verandas & triple waterfront entrances
            stamp("af_awning_yellow_2x1", 1, 8),
            stamp("m075_prop_stoep_veranda_2x1", 4, 8),
            stamp("m075_prop_stoep_veranda_2x1", 7, 8),
            stamp("af_awning_teal_2x1", 10, 8),
            stamp("af_door_glass_2x1", 1, 9),
            stamp("gl_door_civic_2x1", 5, 9),
            stamp("af_door_carved_2x1", 10, 9),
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
