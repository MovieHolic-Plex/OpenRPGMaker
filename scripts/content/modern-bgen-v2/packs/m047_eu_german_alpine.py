"""Pack m047 (`m047_eu_german_alpine`) — 20 Distinct German, Swiss & Austrian Modern Timber, Alpine & Gabled Town Buildings.

Region: `eu` (Europe) · Pack Code: `m047` · Global Modern 2,000 (`modern_city`).

Generates:
  1. 6 bespoke verified 16px modular parts (`m047_*`) in:
       tiledata/modern-city/global2000/packs/m047_eu_german_alpine/parts/
  2. 20 distinct German/Swiss/Austrian modern timber, alpine, Bauhaus, Hanseatic brick & gabled town buildings
     compiled to true 2-layer RPG Maker tiles + contact sheet + manifest in:
       tiledata/modern-city/global2000/packs/m047_eu_german_alpine/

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

PACK_ID = "m047_eu_german_alpine"
PACK_CODE = "m047"
REGION = "eu"
PACK_TITLE = "유럽 독일·스위스·알프스 건축 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke German / Swiss / Alpine Modular Parts (`m047_*`)
# ---------------------------------------------------------------------------

def make_m047_prop_timber_balc_2x1() -> Image.Image:
    """32x16 Carved Swiss/Alpine cedar timber balcony with diagonal braces & red geranium planter."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 1)
    wd_lo = rc("wood", 3)
    wd_mid = rc("wood", 4)
    wd_hi = rc("wood", 5)
    cd_mid = rc("cedar", 4)
    cd_hi = rc("cedar", 5)
    cd_top = rc("cedar", 6)
    fg_lo = rc("foliage", 2)
    fg_mid = rc("foliage", 4)
    fg_hi = rc("foliage", 5)
    r_mid = rc("red", 3)
    r_hi = rc("red", 4)
    pk_hi = rc("pink", 4)

    # Side carved timber corbel brackets & bottom floor slab (y=11..15)
    _fill(im, 1, 11, 31, 14, wd_out)
    _fill(im, 2, 11, 30, 13, cd_mid)
    _fill(im, 2, 11, 30, 12, cd_top)
    _fill(im, 2, 13, 5, 15, wd_lo)
    _fill(im, 27, 13, 30, 15, wd_lo)
    _fill(im, 14, 13, 18, 15, wd_lo)

    # Carved chalet railing posts & balustrade panels (y=5..11)
    _fill(im, 1, 5, 31, 7, wd_out)
    _fill(im, 2, 5, 30, 6, cd_top)   # sunlit cedar handrail
    _fill(im, 1, 6, 3, 12, wd_out)
    _fill(im, 2, 6, 3, 11, cd_hi)
    _fill(im, 29, 6, 31, 12, wd_out)
    _fill(im, 29, 6, 30, 11, cd_mid)

    # Vertical scalloped timber pickets with dark shadow gaps
    for px in range(4, 28, 3):
        _fill(im, px, 7, px + 2, 11, wd_mid)
        _set(im, px, 7, cd_hi)
        _set(im, px, 9, wd_hi)
        _fill(im, px + 2, 7, px + 3, 11, wd_out)

    # Overflowing Alpine red/pink geranium flowerboxes resting along handrail (y=2..6)
    for bx in (4, 12, 20):
        _fill(im, bx, 3, bx + 7, 6, fg_lo)
        _fill(im, bx + 1, 2, bx + 6, 5, fg_mid)
        _set(im, bx + 1, 2, fg_hi)
        _set(im, bx + 4, 2, fg_hi)
        _set(im, bx + 2, 3, r_hi)
        _set(im, bx + 3, 4, r_mid)
        _set(im, bx + 5, 3, pk_hi)
        _set(im, bx + 1, 4, r_hi)
    return im


def make_m047_win_fachwerk_2x1() -> Image.Image:
    """32x16 German half-timbered (Fachwerk) oak-truss bay with twin warm leaded casement windows."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 1)
    wd_lo = rc("wood", 2)
    wd_mid = rc("wood", 4)
    wd_hi = rc("wood", 5)
    cr_lo = rc("cream", 3)
    cr_mid = rc("cream", 5)
    cr_hi = rc("cream", 6)
    gl_lo = rc("glass", 2)
    gl_mid = rc("glass", 4)
    y_hi = rc("yellow", 4)
    y_top = rc("yellow", 5)
    o_hi = rc("orange", 4)

    # Heavy oak outer timber frame & top/bottom crossbeams (x=1..31, y=1..15)
    _fill(im, 1, 1, 31, 15, wd_out)
    _fill(im, 2, 2, 30, 14, cr_mid)
    _fill(im, 2, 2, 30, 3, cr_hi)
    _fill(im, 1, 1, 31, 3, wd_lo)
    _fill(im, 2, 1, 30, 2, wd_hi)
    _fill(im, 1, 13, 31, 15, wd_lo)
    _fill(im, 2, 13, 30, 14, wd_mid)

    # Vertical oak posts (left, center king-post, right)
    for px in (1, 15, 29):
        _fill(im, px, 2, px + 2, 14, wd_lo)
        _fill(im, px, 2, px + 1, 14, wd_mid)

    # Classic German diagonal Fachwerk corner braces in upper & lower corners
    for d in range(4):
        _set(im, 3 + d, 3 + d, wd_lo)
        _set(im, 14 - d, 3 + d, wd_lo)
        _set(im, 17 + d, 3 + d, wd_lo)
        _set(im, 28 - d, 3 + d, wd_lo)

    # Twin leaded casement windows (left x=5..13, right x=19..27, y=4..12)
    for wx in (5, 19):
        _fill(im, wx, 4, wx + 8, 12, wd_out)
        _fill(im, wx + 1, 5, wx + 7, 11, y_hi if wx == 5 else gl_mid)
        if wx == 5:
            _fill(im, wx + 1, 5, wx + 4, 8, y_top)
            _fill(im, wx + 4, 8, wx + 7, 11, o_hi)
        else:
            _fill(im, wx + 1, 5, wx + 4, 8, y_hi)
            _fill(im, wx + 4, 8, wx + 7, 11, gl_lo)
        # Cream timber mullions (crossbar)
        _fill(im, wx + 3, 5, wx + 5, 11, cr_lo)
        _fill(im, wx + 1, 7, wx + 7, 8, cr_lo)
        _set(im, wx + 1, 12, cr_hi)
        _fill(im, wx, 12, wx + 8, 13, wd_hi)
    return im


def make_m047_sign_biergarten_2x1() -> Image.Image:
    """32x16 Bavarian blue-and-white diamond & golden pretzel tavern/bakery fascia signboard."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 1)
    wd_mid = rc("wood", 4)
    b_lo = rc("blue", 2)
    b_mid = rc("blue", 3)
    b_hi = rc("blue", 4)
    w_mid = rc("white", 5)
    w_hi = rc("white", 6)
    y_mid = rc("yellow", 3)
    y_hi = rc("yellow", 4)
    o_mid = rc("orange", 3)

    # Carved oak sign board frame (x=1..31, y=2..14)
    _fill(im, 1, 2, 31, 14, wd_out)
    _fill(im, 2, 3, 30, 13, w_mid)
    _fill(im, 2, 3, 30, 4, y_hi)     # top brass trim
    _fill(im, 2, 12, 30, 13, y_mid)  # lower brass trim

    # Left Bavarian blue-and-white lozenge crest (x=3..10, y=4..12)
    for y in range(4, 12):
        for x in range(3, 10):
            col = b_hi if ((x + y) % 4 in (0, 1)) else w_hi
            _set(im, x, y, col)
    _fill(im, 3, 4, 10, 5, b_lo)
    _fill(im, 3, 11, 10, 12, b_lo)

    # Golden pretzel / Brauhaus badge + crisp Bavarian gothic lettering cadence (x=11..29, y=4..12)
    _fill(im, 10, 4, 30, 12, b_lo)
    _fill(im, 11, 5, 29, 11, b_mid)
    # Mini golden pretzel emblem at x=12..16, y=6..10
    for px, py in ((13, 6), (14, 6), (12, 7), (15, 7), (13, 8), (14, 8), (12, 9), (15, 9), (13, 10), (14, 10)):
        _set(im, px, py, y_hi if py < 9 else o_mid)
    # Crisp white gothic lettering rhythm (x=18..28, y=6..10)
    for lx in (18, 21, 24, 27):
        _fill(im, lx, 6, lx + 2, 10, w_hi)
        if lx in (18, 24):
            _set(im, lx + 1, 8, b_mid)
        else:
            _set(im, lx + 1, 6, y_hi)

    _fill(im, 2, 14, 30, 15, wd_mid)
    return im


def make_m047_sign_swiss_clock_2x1() -> Image.Image:
    """32x16 Swiss/German heritage burgundy & brass signboard with white cross & golden clock emblem."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 1)
    st_mid = rc("steel", 3)
    r_lo = rc("red", 1)
    r_mid = rc("red", 2)
    r_hi = rc("red", 3)
    y_mid = rc("yellow", 3)
    y_hi = rc("yellow", 4)
    y_top = rc("yellow", 5)
    w_hi = rc("white", 6)
    cr_hi = rc("cream", 6)

    # Brushed bronze/steel outer casing & deep Swiss burgundy enamel field
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 3, 30, 13, r_mid)
    _fill(im, 2, 3, 30, 4, y_hi)
    _fill(im, 2, 12, 30, 13, y_mid)

    # Left Swiss red shield with crisp white cross (x=3..9, y=5..11)
    _fill(im, 3, 5, 9, 11, r_hi)
    _fill(im, 5, 6, 7, 10, w_hi)
    _fill(im, 4, 7, 8, 9, w_hi)

    # Center-right gilded Swiss horology / civic serif lettering (x=11..23)
    for lx in (11, 14, 17, 20):
        _fill(im, lx, 6, lx + 2, 10, cr_hi)
        if lx % 2 == 1:
            _set(im, lx + 1, 7, r_mid)
        else:
            _set(im, lx, 6, y_top)

    # Right golden precision clock dial medallion (x=24..29, y=5..11)
    _fill(im, 24, 5, 29, 11, y_mid)
    _fill(im, 25, 6, 28, 10, w_hi)
    _set(im, 26, 7, st_out)
    _set(im, 26, 8, st_out)
    _set(im, 27, 7, st_out)
    _set(im, 24, 5, y_top)

    _fill(im, 2, 14, 30, 15, st_mid)
    _set(im, 2, 11, r_lo)
    _set(im, 29, 11, r_lo)
    return im


def make_m047_prop_gable_crest_2x1() -> Image.Image:
    """32x16 Grounded German stepped crow-stepped gable (Treppengiebel) with brick steps & stone coping."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    br_out = rc("brick", 1)
    br_lo = rc("brick", 2)
    br_mid = rc("brick", 3)
    br_hi = rc("brick", 4)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 6)
    st_lo = rc("stone", 2)
    wd_lo = rc("wood", 2)
    gl_hi = rc("glass", 5)
    y_hi = rc("yellow", 4)

    # Stepped Hanseatic/Bavarian crow-stepped gable silhouette grounded cleanly to y=15
    steps = [
        (2, 13, 19),
        (3, 12, 20),
        (4, 12, 20),
        (5, 9, 23),
        (6, 9, 23),
        (7, 9, 23),
        (8, 6, 26),
        (9, 6, 26),
        (10, 6, 26),
        (11, 3, 29),
        (12, 3, 29),
        (13, 2, 30),
        (14, 2, 30),
        (15, 2, 30),
    ]
    for y, x0, x1 in steps:
        _fill(im, x0, y, x1, y + 1, br_out)
        _fill(im, x0 + 1, y, x1 - 1, y + 1, br_mid if (y % 2 == 0) else br_hi)

    # Cream stone step coping ledges on every crow-step shoulder
    for sy, sx0, sx1 in ((2, 13, 19), (5, 9, 12), (5, 20, 23), (8, 6, 9), (8, 23, 26), (11, 3, 6), (11, 26, 29)):
        _fill(im, sx0, sy, sx1, sy + 1, cr_hi)
    # Tiny gilded apex finial
    _fill(im, 15, 1, 17, 2, y_hi)

    # Central cream-framed attic oculus window + subtle timber cross-truss (x=12..20, y=6..13)
    _fill(im, 13, 6, 19, 12, cr_mid)
    _fill(im, 14, 7, 18, 11, wd_lo)
    _fill(im, 15, 8, 17, 10, gl_hi)
    # Grounded stone cornice base molding at y=14..15
    _fill(im, 2, 14, 30, 15, cr_hi)
    _fill(im, 2, 15, 30, 16, st_lo)
    _set(im, 15, 12, br_lo)
    _set(im, 16, 12, br_lo)
    return im


def make_m047_awning_alpine_2x1() -> Image.Image:
    """32x16 Alpine forest-green & cream striped timber-trimmed storefront awning."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 1)
    cd_hi = rc("cedar", 5)
    g_out = rc("green", 1)
    g_mid = rc("green", 2)
    g_hi = rc("green", 3)
    b_mid = rc("blue", 3)
    b_hi = rc("blue", 4)
    cr_mid = rc("cream", 5)
    cr_hi = rc("cream", 6)
    st_lo = rc("stone", 1)

    # Carved cedar timber mounting beam along top edge (y=2..4)
    _fill(im, 1, 2, 31, 4, wd_out)
    _fill(im, 2, 2, 30, 3, cd_hi)

    # Sloped Alpine striped fabric canopy (forest green / cream / Bavarian sky-blue pinstripe)
    for y in range(4, 11):
        for x in range(1, 31):
            phase = (x - 1) % 6
            if phase in (0, 1, 2):
                col = g_hi if y <= 5 else (g_out if y >= 9 else g_mid)
            elif phase in (3, 4):
                col = cr_hi if y <= 7 else cr_mid
            else:
                col = b_hi if y <= 6 else b_mid
            _set(im, x, y, col)

    # Scalloped valance edge & cast drop shadow (y=11..14)
    _fill(im, 1, 11, 31, 12, wd_out)
    _fill(im, 2, 11, 30, 12, cd_hi)
    for x in range(1, 31):
        flap = (x % 3) != 0
        _set(im, x, 12, g_mid if ((x // 3) % 2 == 0) else cr_mid)
        _set(im, x, 13, g_out if flap else st_lo)
        if flap:
            _set(im, x, 14, st_lo)
    return im


def build_bespoke_parts() -> list[Path]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m047_prop_timber_balc_2x1": make_m047_prop_timber_balc_2x1,
        "m047_win_fachwerk_2x1": make_m047_win_fachwerk_2x1,
        "m047_sign_biergarten_2x1": make_m047_sign_biergarten_2x1,
        "m047_sign_swiss_clock_2x1": make_m047_sign_swiss_clock_2x1,
        "m047_prop_gable_crest_2x1": make_m047_prop_gable_crest_2x1,
        "m047_awning_alpine_2x1": make_m047_awning_alpine_2x1,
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
# 20 Distinct German / Swiss / Austrian Timber, Alpine & Gabled Town Buildings
# ---------------------------------------------------------------------------

def make_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Munich brick-and-plaster beer hall (10x8)
    buildings.append({
        "id": "m047_eu_munich_beer_hall",
        "nameKo": "뮌헨 브라우하우스 비어홀",
        "nameEn": "Munich Brick-and-Plaster Beer Hall",
        "category": "commercial",
        "style": "eu",
        "interior": "pub",
        "width": 10,
        "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 1, "h": 1},
        ],
        "tags": ["비어홀", "브라우하우스", "뮌헨", "바이에른", "맥주집", "beer-hall", "munich", "brauhaus", "bavarian", "german"],
        "stamps": [
            # Main 7x8 Munich brick-and-plaster hall (x=0..6, y=0..7)
            *sloped_roof("eu_roof_red", 0, 0, 7, rows=3),
            stamp("eu_prop_cupola_2x2", 2, 0),
            stamp("eu_prop_chimney_pots", 5, 0),
            *wall_rows("eu_wall_med", 0, 3, 5, 7, last_is_gf=False),
            *wall_rows("eu_wall_victorian", 0, 5, 8, 7, last_is_gf=True),
            stamp("m047_win_fachwerk_2x1", 1, 3),
            stamp("eu_win_arched", 3, 3),
            stamp("m047_win_fachwerk_2x1", 4, 3),
            stamp("eu_win_shutter", 1, 4),
            stamp("m047_sign_biergarten_2x1", 2, 4),
            stamp("eu_win_shutter", 5, 4),
            stamp("eu_win_arched", 1, 5),
            stamp("eu_win_arched", 3, 5),
            stamp("eu_win_arched", 5, 5),
            stamp("m047_awning_alpine_2x1", 1, 6),
            stamp("eu_awning_bistro_2x1", 4, 6),
            stamp("eu_door_pub_2x1", 1, 7),
            stamp("eu_win_shop_2x1", 4, 7),
            # Right 3x6 Biergarten pavilion wing (x=7..9, y=2..7)
            *sloped_roof("eu_roof_red", 7, 2, 3, rows=2),
            *wall_rows("eu_wall_med", 7, 4, 6, 3, last_is_gf=False),
            *wall_rows("eu_wall_victorian", 7, 6, 8, 3, last_is_gf=True),
            stamp("eu_win_casement_lit", 8, 4),
            stamp("eu_win_casement_lit", 8, 5),
            stamp("eu_prop_flowerbox_1x1", 8, 6),
            stamp("eu_door_med_1x1", 8, 7),
        ],
    })

    # 2. German modern Bäckerei bakery (6x6)
    buildings.append({
        "id": "m047_eu_german_backerei",
        "nameKo": "독일 동네 베이커리",
        "nameEn": "German Modern Baeckerei Bakery",
        "category": "commercial",
        "style": "eu",
        "interior": "bakery",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["베이커리", "빵집", "베커라이", "독일상가", "프레첼", "bakery", "backerei", "german", "pastry"],
        "stamps": [
            *sloped_roof("eu_roof_terra", 0, 0, 6, rows=2),
            stamp("eu_prop_chimney_pots", 4, 0),
            stamp("eu_win_dormer", 2, 1),
            *wall_rows("eu_wall_ochre", 0, 2, 6, 6, last_is_gf=True),
            stamp("m047_win_fachwerk_2x1", 1, 2),
            stamp("eu_win_shutter", 4, 2),
            stamp("eu_win_casement_lit", 1, 3),
            stamp("m047_sign_biergarten_2x1", 3, 3),
            stamp("eu_awning_cafe_2x1", 1, 4),
            stamp("eu_awning_cafe_2x1", 3, 4),
            stamp("eu_door_glass_2x1", 1, 5),
            stamp("eu_win_shop_2x1", 3, 5),
        ],
    })

    # 3. Swiss timber-balcony chalet hotel (10x8)
    buildings.append({
        "id": "m047_eu_swiss_chalet_hotel",
        "nameKo": "스위스 목조 발코니 샬레 호텔",
        "nameEn": "Swiss Timber-Balcony Chalet Hotel",
        "category": "hospitality",
        "style": "eu",
        "interior": "hotel",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["샬레", "스위스호텔", "알프스호텔", "목조발코니", "리조트", "chalet", "swiss", "alpine", "hotel", "timber"],
        "stamps": [
            *sloped_roof("eu_roof_slate", 0, 0, 10, rows=3),
            stamp("eu_prop_chimney_pots", 1, 0),
            stamp("eu_prop_chimney_pots", 8, 0),
            stamp("eu_win_dormer", 3, 1),
            stamp("eu_win_dormer", 6, 1),
            *wall_rows("eu_wall_nordic", 0, 3, 7, 10, last_is_gf=False),
            wall_row("eu_wall_haussmann", 0, 7, 10, gf=True),
            stamp("eu_win_shutter", 1, 3),
            stamp("eu_win_casement_lit", 3, 3),
            stamp("eu_win_casement_lit", 4, 3),
            stamp("eu_win_casement_lit", 5, 3),
            stamp("eu_win_casement_lit", 6, 3),
            stamp("eu_win_shutter", 8, 3),
            stamp("m047_prop_timber_balc_2x1", 1, 4),
            stamp("m047_prop_timber_balc_2x1", 4, 4),
            stamp("m047_prop_timber_balc_2x1", 7, 4),
            stamp("eu_win_casement_lit", 1, 5),
            stamp("m047_sign_swiss_clock_2x1", 4, 5),
            stamp("eu_win_casement_lit", 8, 5),
            stamp("m047_awning_alpine_2x1", 1, 6),
            stamp("eu_awning_bistro_2x1", 4, 6),
            stamp("m047_awning_alpine_2x1", 7, 6),
            stamp("eu_win_shop_2x1", 1, 7),
            stamp("eu_door_haussmann_2x1", 4, 7),
            stamp("eu_win_shop_2x1", 7, 7),
        ],
    })

    # 4. Bavarian Rathaus clock-gable hall (12x10)
    buildings.append({
        "id": "m047_eu_bavarian_rathaus",
        "nameKo": "바이에른 라트하우스 시계탑 시청",
        "nameEn": "Bavarian Rathaus Clock-Gable Hall",
        "category": "civic",
        "style": "eu",
        "interior": "office",
        "width": 12,
        "height": 10,
        "doorEvents": [{"x": 5, "y": 9, "w": 2, "h": 1}],
        "tags": ["라트하우스", "시청", "시계탑", "바이에른", "관공서", "rathaus", "town-hall", "clock-gable", "bavarian", "civic"],
        "stamps": [
            # Central 6x10 symmetric clock-gable civic hall (x=3..8, y=0..9)
            *sloped_roof("gl_roof_teal", 3, 0, 6, rows=3),
            stamp("eu_prop_clock_2x2", 5, 0),
            *wall_rows("eu_wall_ochre", 3, 3, 8, 6, last_is_gf=False),
            *wall_rows("gl_wall_sandstone", 3, 8, 10, 6, last_is_gf=True),
            stamp("eu_win_arched", 4, 3),
            stamp("eu_win_arched", 7, 3),
            stamp("eu_win_french_balc", 4, 4),
            stamp("eu_win_french_balc", 7, 4),
            stamp("eu_win_arched", 4, 5),
            stamp("eu_win_arched", 7, 5),
            stamp("m047_sign_swiss_clock_2x1", 5, 6),
            stamp("gl_sign_civic_2x1", 5, 7),
            stamp("eu_win_arched", 4, 8),
            stamp("eu_win_arched", 7, 8),
            stamp("gl_door_civic_2x1", 5, 9),
            # Left 3x8 wing (x=0..2, y=2..9)
            *sloped_roof("eu_roof_red", 0, 2, 3, rows=2),
            stamp("eu_prop_chimney_pots", 1, 2),
            *wall_rows("eu_wall_ochre", 0, 4, 8, 3, last_is_gf=False),
            *wall_rows("gl_wall_sandstone", 0, 8, 10, 3, last_is_gf=True),
            stamp("eu_win_arched", 1, 4),
            stamp("eu_win_casement_lit", 1, 5),
            stamp("eu_win_casement", 1, 6),
            stamp("eu_prop_flowerbox_1x1", 1, 7),
            stamp("eu_win_arched", 1, 8),
            # Right 3x8 wing (x=9..11, y=2..9)
            *sloped_roof("eu_roof_red", 9, 2, 3, rows=2),
            stamp("eu_prop_chimney_pots", 10, 2),
            *wall_rows("eu_wall_ochre", 9, 4, 8, 3, last_is_gf=False),
            *wall_rows("gl_wall_sandstone", 9, 8, 10, 3, last_is_gf=True),
            stamp("eu_win_arched", 10, 4),
            stamp("eu_win_casement_lit", 10, 5),
            stamp("eu_win_casement", 10, 6),
            stamp("eu_prop_flowerbox_1x1", 10, 7),
            stamp("eu_win_arched", 10, 8),
        ],
    })

    # 5. Black Forest sloped-roof guesthouse (8x7)
    buildings.append({
        "id": "m047_eu_blackforest_guesthouse",
        "nameKo": "슈바르츠발트 박공 게스트하우스",
        "nameEn": "Black Forest Sloped-Roof Guesthouse",
        "category": "residential",
        "style": "eu",
        "interior": "house",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["슈바르츠발트", "검은숲", "게스트하우스", "민박", "박공지붕", "black-forest", "schwarzwald", "guesthouse", "german"],
        "stamps": [
            *sloped_roof("eu_roof_slate", 0, 0, 8, rows=3),
            stamp("eu_prop_chimney_pots", 6, 0),
            stamp("eu_win_dormer", 2, 1),
            stamp("eu_win_dormer", 5, 1),
            *wall_rows("eu_wall_nordic", 0, 3, 5, 8, last_is_gf=False),
            *wall_rows("eu_wall_med", 0, 5, 7, 8, last_is_gf=True),
            stamp("eu_win_shutter", 1, 3),
            stamp("eu_win_casement_lit", 3, 3),
            stamp("eu_win_casement_lit", 4, 3),
            stamp("eu_win_shutter", 6, 3),
            stamp("m047_prop_timber_balc_2x1", 1, 4),
            stamp("eu_prop_flowerbox_1x1", 3, 4),
            stamp("m047_prop_timber_balc_2x1", 5, 4),
            stamp("eu_win_shutter", 1, 5),
            stamp("m047_sign_biergarten_2x1", 3, 5),
            stamp("eu_win_shutter", 6, 5),
            stamp("eu_prop_flowerbox_1x1", 1, 6),
            stamp("eu_door_pub_2x1", 3, 6),
            stamp("eu_prop_flowerbox_1x1", 6, 6),
        ],
    })

    # 6. Berlin Prenzlauer Berg corner Altbau flat (9x10)
    buildings.append({
        "id": "m047_eu_berlin_altbau",
        "nameKo": "베를린 프렌츨라우어베르크 알트바우",
        "nameEn": "Berlin Prenzlauer Berg Corner Altbau Flat",
        "category": "residential",
        "style": "eu",
        "interior": "apartment",
        "width": 9,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["베를린", "알트바우", "공동주택", "코너아파트", "프렌츨라우어베르크", "berlin", "altbau", "prenzlauer-berg", "apartment", "flat"],
        "stamps": [
            *sloped_roof("eu_roof_mansard", 0, 0, 9, rows=2),
            stamp("eu_prop_chimney_pots", 1, 0),
            stamp("eu_prop_chimney_pots", 7, 0),
            stamp("eu_win_dormer", 3, 1),
            stamp("eu_win_dormer", 5, 1),
            *wall_rows("eu_wall_ochre", 0, 2, 8, 9, last_is_gf=False),
            *wall_rows("eu_wall_haussmann", 0, 8, 10, 9, last_is_gf=True),
            stamp("eu_win_casement", 1, 2),
            stamp("eu_win_casement", 3, 2),
            stamp("eu_win_casement", 5, 2),
            stamp("eu_win_casement", 7, 2),
            stamp("eu_win_french_balc", 1, 3),
            stamp("eu_win_french_balc", 3, 3),
            stamp("eu_win_french_balc", 5, 3),
            stamp("eu_win_french_balc", 7, 3),
            stamp("eu_win_casement_lit", 1, 4),
            stamp("eu_win_casement_lit", 3, 4),
            stamp("eu_win_casement_lit", 5, 4),
            stamp("eu_win_casement_lit", 7, 4),
            stamp("eu_win_french_balc", 1, 5),
            stamp("eu_win_french_balc", 3, 5),
            stamp("eu_win_french_balc", 5, 5),
            stamp("eu_win_french_balc", 7, 5),
            stamp("eu_win_casement_lit", 1, 6),
            stamp("eu_prop_flowerbox_1x1", 2, 6),
            stamp("eu_win_casement", 4, 6),
            stamp("eu_prop_flowerbox_1x1", 6, 6),
            stamp("eu_win_casement_lit", 7, 6),
            stamp("eu_win_arched", 1, 7),
            stamp("eu_win_arched", 3, 7),
            stamp("eu_sign_bistro_2x1", 5, 7),
            stamp("eu_awning_bistro_2x1", 3, 8),
            stamp("eu_awning_bistro_2x1", 6, 8),
            stamp("eu_door_haussmann_2x1", 1, 9),
            stamp("eu_win_shop_2x1", 3, 9),
            stamp("eu_door_glass_2x1", 6, 9),
        ],
    })

    # 7. Hamburg red-brick Kontorhaus office (10x10)
    buildings.append({
        "id": "m047_eu_hamburg_kontorhaus",
        "nameKo": "함부르크 적벽돌 콘토어하우스",
        "nameEn": "Hamburg Red-Brick Kontorhaus Office",
        "category": "commercial",
        "style": "eu",
        "interior": "office",
        "width": 10,
        "height": 10,
        "doorEvents": [{"x": 2, "y": 9, "w": 2, "h": 1}],
        "tags": ["함부르크", "콘토어하우스", "적벽돌", "오피스빌딩", "한자도시", "hamburg", "kontorhaus", "brick", "office", "expressionist"],
        "stamps": [
            # Main 6x10 Brick Expressionist office block (x=0..5, y=0..9)
            deck("eu_deck_zinc", 0, 0, 6, 2),
            stamp("m047_prop_gable_crest_2x1", 2, 0),
            stamp("gl_prop_hvac", 4, 0),
            *wall_rows("eu_wall_victorian", 0, 2, 10, 6, last_is_gf=True),
            stamp("gl_win_ribbon", 1, 2),
            stamp("gl_win_ribbon", 2, 2),
            stamp("gl_win_ribbon", 3, 2),
            stamp("gl_win_ribbon", 4, 2),
            stamp("gl_win_factory_2x1", 1, 3),
            stamp("gl_win_factory_2x1", 3, 3),
            stamp("gl_win_ribbon", 1, 4),
            stamp("gl_win_ribbon", 2, 4),
            stamp("gl_win_ribbon", 3, 4),
            stamp("gl_win_ribbon", 4, 4),
            stamp("gl_win_factory_2x1", 1, 5),
            stamp("gl_win_factory_2x1", 3, 5),
            stamp("gl_win_ribbon", 1, 6),
            stamp("gl_win_ribbon", 2, 6),
            stamp("gl_win_ribbon", 3, 6),
            stamp("gl_win_ribbon", 4, 6),
            stamp("eu_win_arched", 1, 7),
            stamp("gl_sign_civic_2x1", 2, 7),
            stamp("eu_win_arched", 4, 7),
            stamp("eu_win_arched", 1, 8),
            stamp("eu_win_arched", 2, 8),
            stamp("eu_win_arched", 3, 8),
            stamp("eu_win_arched", 4, 8),
            stamp("gl_door_civic_2x1", 2, 9),
            # East stepped 4x8 Kontorhaus wing (x=6..9, y=2..9)
            deck("eu_deck_zinc", 6, 2, 4, 2),
            stamp("eu_prop_skylight_2x1", 7, 2),
            *wall_rows("eu_wall_victorian", 6, 4, 10, 4, last_is_gf=True),
            stamp("gl_win_ribbon", 7, 4),
            stamp("gl_win_ribbon", 8, 4),
            stamp("gl_win_factory_2x1", 7, 5),
            stamp("gl_win_ribbon", 7, 6),
            stamp("gl_win_ribbon", 8, 6),
            stamp("gl_win_factory_2x1", 7, 7),
            stamp("eu_win_arched", 7, 8),
            stamp("eu_win_arched", 8, 8),
            stamp("eu_win_shop_2x1", 7, 9),
        ],
    })

    # 8. Zurich lakeside stone bank (10x8)
    buildings.append({
        "id": "m047_eu_zurich_stone_bank",
        "nameKo": "취리히 호반 석조 은행",
        "nameEn": "Zurich Lakeside Stone Bank",
        "category": "civic",
        "style": "eu",
        "interior": "bank",
        "width": 10,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["취리히", "스위스은행", "석조은행", "금융가", "호반건축", "zurich", "swiss-bank", "bank", "stone", "civic"],
        "stamps": [
            deck("eu_deck_zinc", 0, 0, 10, 2),
            stamp("eu_prop_chimney_pots", 1, 0),
            stamp("eu_prop_cupola_2x2", 4, 0),
            stamp("gl_prop_skylight_2x1", 7, 0),
            *wall_rows("gl_wall_sandstone", 0, 2, 6, 10, last_is_gf=False),
            *wall_rows("eu_wall_haussmann", 0, 6, 8, 10, last_is_gf=True),
            stamp("eu_win_arched", 1, 2),
            stamp("eu_win_arched", 3, 2),
            stamp("eu_win_arched", 6, 2),
            stamp("eu_win_arched", 8, 2),
            stamp("eu_win_french_balc", 1, 3),
            stamp("eu_win_french_balc", 3, 3),
            stamp("eu_win_french_balc", 6, 3),
            stamp("eu_win_french_balc", 8, 3),
            stamp("eu_win_arched", 1, 4),
            stamp("eu_win_arched", 3, 4),
            stamp("eu_win_arched", 6, 4),
            stamp("eu_win_arched", 8, 4),
            stamp("eu_win_casement_lit", 1, 5),
            stamp("m047_sign_swiss_clock_2x1", 4, 5),
            stamp("eu_win_casement_lit", 8, 5),
            stamp("eu_win_arched", 1, 6),
            stamp("eu_win_arched", 3, 6),
            stamp("eu_win_arched", 6, 6),
            stamp("eu_win_arched", 8, 6),
            stamp("eu_win_shop_2x1", 1, 7),
            stamp("gl_door_civic_2x1", 4, 7),
            stamp("eu_win_shop_2x1", 7, 7),
        ],
    })

    # 9. Alpine ski-resort lodge (11x7)
    buildings.append({
        "id": "m047_eu_alpine_ski_lodge",
        "nameKo": "알프스 스키 리조트 로지",
        "nameEn": "Alpine Ski-Resort Lodge",
        "category": "hospitality",
        "style": "eu",
        "interior": "hotel",
        "width": 11,
        "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 8, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["스키장", "알프스로지", "리조트", "산장호텔", "오스트리아", "ski-lodge", "alpine", "resort", "chalet", "austria"],
        "stamps": [
            # Main 7x7 timber alpine ski lodge (x=0..6, y=0..6)
            *sloped_roof("eu_roof_slate", 0, 0, 7, rows=3),
            stamp("eu_prop_chimney_pots", 1, 0),
            stamp("eu_prop_chimney_pots", 5, 0),
            stamp("eu_win_dormer", 3, 1),
            *wall_rows("eu_wall_nordic", 0, 3, 6, 7, last_is_gf=False),
            wall_row("gl_wall_sandstone", 0, 6, 7, gf=True),
            stamp("eu_win_casement_lit", 1, 3),
            stamp("eu_win_casement_lit", 3, 3),
            stamp("eu_win_casement_lit", 5, 3),
            stamp("m047_prop_timber_balc_2x1", 1, 4),
            stamp("m047_prop_timber_balc_2x1", 4, 4),
            stamp("m047_awning_alpine_2x1", 1, 5),
            stamp("m047_sign_swiss_clock_2x1", 4, 5),
            stamp("eu_door_pub_2x1", 2, 6),
            stamp("eu_win_shop_2x1", 4, 6),
            # Right 4x5 snow-terrace & ski rental wing (x=7..10, y=2..6)
            deck("eu_deck_nordic", 7, 2, 4, 2),
            stamp("eu_prop_skylight_2x1", 8, 2),
            *wall_rows("eu_wall_nordic", 7, 4, 6, 4, last_is_gf=False),
            wall_row("gl_wall_sandstone", 7, 6, 4, gf=True),
            stamp("eu_win_casement_lit", 8, 4),
            stamp("eu_win_casement_lit", 9, 4),
            stamp("m047_awning_alpine_2x1", 8, 5),
            stamp("eu_door_glass_2x1", 8, 6),
        ],
    })

    # 10. German neighborhood Metzgerei butcher (5x6)
    buildings.append({
        "id": "m047_eu_german_metzgerei",
        "nameKo": "독일 동네 메츠거라이 정육점",
        "nameEn": "German Neighborhood Metzgerei Butcher",
        "category": "commercial",
        "style": "eu",
        "interior": "shop",
        "width": 5,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 1, "h": 1}],
        "tags": ["정육점", "메츠거라이", "소시지가게", "독일상점", "근린상가", "metzgerei", "butcher", "german", "shop", "deli"],
        "stamps": [
            *sloped_roof("eu_roof_red", 0, 0, 5, rows=2),
            stamp("eu_prop_chimney_pots", 3, 0),
            *wall_rows("eu_wall_med", 0, 2, 6, 5, last_is_gf=True),
            stamp("m047_win_fachwerk_2x1", 1, 2),
            stamp("eu_win_shutter", 3, 2),
            stamp("eu_win_casement_lit", 1, 3),
            stamp("m047_sign_biergarten_2x1", 2, 3),
            stamp("eu_prop_flowerbox_1x1", 1, 4),
            stamp("eu_awning_bistro_2x1", 2, 4),
            stamp("eu_door_med_1x1", 1, 5),
            stamp("eu_win_shop_2x1", 2, 5),
        ],
    })

    # 11. Heidelberg old-town bookshop (6x7)
    buildings.append({
        "id": "m047_eu_heidelberg_bookshop",
        "nameKo": "하이델베르크 구시가지 서점",
        "nameEn": "Heidelberg Old-Town Bookshop",
        "category": "commercial",
        "style": "eu",
        "interior": "shop",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["하이델베르크", "구시가지서점", "책방", "대학가", "고서점", "heidelberg", "bookshop", "bookstore", "old-town", "german"],
        "stamps": [
            *sloped_roof("eu_roof_red", 0, 0, 6, rows=2),
            stamp("m047_prop_gable_crest_2x1", 2, 0),
            stamp("eu_prop_chimney_pots", 4, 0),
            *wall_rows("eu_wall_ochre", 0, 2, 7, 6, last_is_gf=True),
            stamp("eu_win_shutter", 1, 2),
            stamp("eu_win_shutter", 4, 2),
            stamp("m047_win_fachwerk_2x1", 1, 3),
            stamp("eu_win_casement_lit", 4, 3),
            stamp("eu_prop_flowerbox_1x1", 1, 4),
            stamp("m047_sign_swiss_clock_2x1", 3, 4),
            stamp("m047_awning_alpine_2x1", 1, 5),
            stamp("eu_awning_cafe_2x1", 3, 5),
            stamp("eu_door_haussmann_2x1", 1, 6),
            stamp("eu_win_shop_2x1", 3, 6),
        ],
    })

    # 12. Modern Bauhaus white-cube villa (9x6)
    buildings.append({
        "id": "m047_eu_bauhaus_villa",
        "nameKo": "모던 바우하우스 화이트큐브 빌라",
        "nameEn": "Modern Bauhaus White-Cube Villa",
        "category": "residential",
        "style": "eu",
        "interior": "house",
        "width": 9,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["바우하우스", "화이트큐브", "모더니즘", "독일빌라", "현대주택", "bauhaus", "white-cube", "modernist", "villa", "dessau"],
        "stamps": [
            # Left 5x6 Bauhaus main cubic volume (x=0..4, y=0..5)
            deck("gl_deck_conc", 0, 0, 5, 2),
            stamp("gl_prop_skylight_2x1", 1, 0),
            *wall_rows("gl_wall_civic_white", 0, 2, 6, 5, last_is_gf=True),
            stamp("gl_win_ribbon", 1, 2),
            stamp("gl_win_ribbon", 2, 2),
            stamp("gl_win_ribbon", 3, 2),
            stamp("gl_win_ribbon", 1, 3),
            stamp("gl_win_ribbon", 2, 3),
            stamp("gl_win_ribbon", 3, 3),
            stamp("gl_win_shop_2x1", 1, 4),
            stamp("eu_door_glass_2x1", 2, 5),
            # Right 4x5 cantilevered terrace glass volume (x=5..8, y=1..5)
            deck("gl_deck_conc", 5, 1, 4, 2),
            stamp("eu_prop_solar_2x1", 6, 1),
            *wall_rows("gl_wall_civic_white", 5, 3, 5, 4, last_is_gf=False),
            wall_row("gl_wall_glass_dubai", 5, 5, 4, gf=True),
            stamp("gl_win_ribbon", 6, 3),
            stamp("gl_win_ribbon", 7, 3),
            stamp("gl_win_shop_2x1", 6, 4),
        ],
    })

    # 13. Freiburg solar eco-townhouse (7x7)
    buildings.append({
        "id": "m047_eu_freiburg_eco_house",
        "nameKo": "프라이부르크 태양광 에코 타운하우스",
        "nameEn": "Freiburg Solar Eco-Townhouse",
        "category": "residential",
        "style": "eu",
        "interior": "house",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["프라이부르크", "태양광주택", "에코하우스", "패시브하우스", "친환경타운하우스", "freiburg", "solar", "eco-townhouse", "passive-house"],
        "stamps": [
            deck("eu_deck_nordic", 0, 0, 7, 2),
            stamp("eu_prop_solar_2x1", 1, 0),
            stamp("eu_prop_solar_2x1", 4, 0),
            *wall_rows("eu_wall_nordic", 0, 2, 5, 7, last_is_gf=False),
            *wall_rows("gl_wall_civic_white", 0, 5, 7, 7, last_is_gf=True),
            stamp("gl_win_ribbon", 1, 2),
            stamp("gl_win_ribbon", 2, 2),
            stamp("gl_win_ribbon", 4, 2),
            stamp("gl_win_ribbon", 5, 2),
            stamp("m047_prop_timber_balc_2x1", 1, 3),
            stamp("m047_prop_timber_balc_2x1", 4, 3),
            stamp("eu_win_casement_lit", 1, 4),
            stamp("eu_win_casement_lit", 3, 4),
            stamp("eu_win_casement_lit", 5, 4),
            stamp("eu_prop_flowerbox_1x1", 1, 5),
            stamp("gl_win_ribbon", 3, 5),
            stamp("gl_win_ribbon", 4, 5),
            stamp("eu_prop_flowerbox_1x1", 5, 5),
            stamp("eu_door_glass_2x1", 1, 6),
            stamp("eu_win_shop_2x1", 4, 6),
        ],
    })

    # 14. Alpine timber cafe & pastry house (7x6)
    buildings.append({
        "id": "m047_eu_alpine_pastry_cafe",
        "nameKo": "알프스 목조 카페·콘디토라이",
        "nameEn": "Alpine Timber Cafe & Pastry House",
        "category": "commercial",
        "style": "eu",
        "interior": "cafe",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 1}],
        "tags": ["알프스카페", "콘디토라이", "제과점", "디저트카페", "오스트리아카페", "alpine-cafe", "konditorei", "pastry", "timber", "austria"],
        "stamps": [
            *sloped_roof("eu_roof_terra", 0, 0, 7, rows=2),
            stamp("eu_prop_chimney_pots", 5, 0),
            stamp("eu_win_dormer", 2, 1),
            *wall_rows("eu_wall_nordic", 0, 2, 4, 7, last_is_gf=False),
            *wall_rows("eu_wall_med", 0, 4, 6, 7, last_is_gf=True),
            stamp("eu_win_shutter", 1, 2),
            stamp("m047_prop_timber_balc_2x1", 2, 2),
            stamp("eu_win_shutter", 5, 2),
            stamp("eu_win_casement_lit", 1, 3),
            stamp("m047_sign_biergarten_2x1", 3, 3),
            stamp("eu_win_casement_lit", 5, 3),
            stamp("eu_awning_cafe_2x1", 1, 4),
            stamp("m047_awning_alpine_2x1", 4, 4),
            stamp("eu_win_shop_2x1", 1, 5),
            stamp("eu_door_glass_2x1", 4, 5),
        ],
    })

    # 15. Swiss watchmaker boutique (6x7)
    buildings.append({
        "id": "m047_eu_swiss_watchmaker",
        "nameKo": "스위스 워치메이커 부티크",
        "nameEn": "Swiss Watchmaker Boutique",
        "category": "commercial",
        "style": "eu",
        "interior": "shop",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["시계부티크", "워치메이커", "스위스시계", "명품상가", "제네바", "watchmaker", "swiss", "boutique", "horology", "geneva"],
        "stamps": [
            *sloped_roof("eu_roof_mansard", 0, 0, 6, rows=2),
            stamp("eu_prop_clock_2x2", 2, 0),
            *wall_rows("eu_wall_haussmann", 0, 2, 7, 6, last_is_gf=True),
            stamp("eu_win_arched", 1, 2),
            stamp("eu_win_arched", 4, 2),
            stamp("eu_win_french_balc", 1, 3),
            stamp("eu_win_french_balc", 4, 3),
            stamp("eu_win_casement_lit", 1, 4),
            stamp("m047_sign_swiss_clock_2x1", 2, 4),
            stamp("eu_win_casement_lit", 4, 4),
            stamp("eu_awning_gelato_2x1", 1, 5),
            stamp("eu_awning_gelato_2x1", 3, 5),
            stamp("eu_door_haussmann_2x1", 1, 6),
            stamp("eu_win_shop_2x1", 3, 6),
        ],
    })

    # 16. Bavarian corner tavern Gasthof (8x7)
    buildings.append({
        "id": "m047_eu_bavarian_gasthof",
        "nameKo": "바이에른 코너 가스트호프 선술집",
        "nameEn": "Bavarian Corner Tavern Gasthof",
        "category": "commercial",
        "style": "eu",
        "interior": "pub",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["가스트호프", "선술집", "바이에른주점", "코너타번", "하프팀버", "gasthof", "tavern", "bavarian", "inn", "fachwerk"],
        "stamps": [
            *sloped_roof("eu_roof_red", 0, 0, 8, rows=2),
            stamp("eu_prop_chimney_pots", 6, 0),
            stamp("eu_win_dormer", 2, 1),
            stamp("eu_win_dormer", 5, 1),
            *wall_rows("eu_wall_med", 0, 2, 6, 8, last_is_gf=False),
            wall_row("gl_wall_sandstone", 0, 6, 8, gf=True),
            stamp("m047_win_fachwerk_2x1", 1, 2),
            stamp("eu_win_shutter", 3, 2),
            stamp("m047_win_fachwerk_2x1", 5, 2),
            stamp("eu_win_casement_lit", 1, 3),
            stamp("m047_prop_timber_balc_2x1", 3, 3),
            stamp("eu_win_casement_lit", 6, 3),
            stamp("eu_prop_flowerbox_1x1", 1, 4),
            stamp("m047_sign_biergarten_2x1", 3, 4),
            stamp("eu_prop_flowerbox_1x1", 6, 4),
            stamp("m047_awning_alpine_2x1", 1, 5),
            stamp("eu_awning_bistro_2x1", 4, 5),
            stamp("eu_door_pub_2x1", 1, 6),
            stamp("eu_win_shop_2x1", 4, 6),
        ],
    })

    # 17. Modern timber-frame community hall (10x6)
    buildings.append({
        "id": "m047_eu_timber_community_hall",
        "nameKo": "현대 목구조 커뮤니티 홀",
        "nameEn": "Modern Timber-Frame Community Hall",
        "category": "civic",
        "style": "eu",
        "interior": "community",
        "width": 10,
        "height": 6,
        "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 1}],
        "tags": ["커뮤니티홀", "목구조건축", "시민회관", "포어아를베르크", "현대목조", "community-hall", "timber-frame", "holzbau", "civic", "austria"],
        "stamps": [
            *sloped_roof("gl_roof_steel", 0, 0, 10, rows=2),
            stamp("eu_prop_solar_2x1", 1, 0),
            stamp("gl_prop_skylight_2x1", 4, 0),
            stamp("eu_prop_solar_2x1", 7, 0),
            *wall_rows("eu_wall_nordic", 0, 2, 6, 10, last_is_gf=True),
            stamp("gl_win_ribbon", 1, 2),
            stamp("gl_win_ribbon", 2, 2),
            stamp("gl_win_factory_2x1", 4, 2),
            stamp("gl_win_ribbon", 7, 2),
            stamp("gl_win_ribbon", 8, 2),
            stamp("gl_win_factory_2x1", 1, 3),
            stamp("gl_sign_civic_2x1", 4, 3),
            stamp("gl_win_factory_2x1", 7, 3),
            stamp("gl_win_ribbon", 1, 4),
            stamp("gl_win_ribbon", 2, 4),
            stamp("gl_awning_teal_2x1", 4, 4),
            stamp("gl_win_ribbon", 7, 4),
            stamp("gl_win_ribbon", 8, 4),
            stamp("eu_win_shop_2x1", 1, 5),
            stamp("gl_door_terminal_2x1", 4, 5),
            stamp("eu_win_shop_2x1", 7, 5),
        ],
    })

    # 18. Cologne narrow gabled rowhouse (5x8)
    buildings.append({
        "id": "m047_eu_cologne_rowhouse",
        "nameKo": "쾰른 협소 박공 타운하우스",
        "nameEn": "Cologne Narrow Gabled Rowhouse",
        "category": "residential",
        "style": "eu",
        "interior": "house",
        "width": 5,
        "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 1, "h": 1}],
        "tags": ["쾰른", "협소주택", "박공연립주택", "라인강", "구시가지", "cologne", "rowhouse", "gabled", "narrow", "altstadt"],
        "stamps": [
            *sloped_roof("eu_roof_slate", 0, 0, 5, rows=2),
            stamp("m047_prop_gable_crest_2x1", 1, 0),
            stamp("eu_prop_chimney_pots", 3, 0),
            *wall_rows("eu_wall_ochre", 0, 2, 8, 5, last_is_gf=True),
            stamp("m047_win_fachwerk_2x1", 1, 2),
            stamp("eu_win_casement_lit", 3, 2),
            stamp("eu_win_shutter", 1, 3),
            stamp("eu_win_shutter", 3, 3),
            stamp("eu_win_french_balc", 1, 4),
            stamp("eu_win_french_balc", 3, 4),
            stamp("eu_win_casement_lit", 1, 5),
            stamp("eu_prop_flowerbox_1x1", 2, 5),
            stamp("eu_win_casement_lit", 3, 5),
            stamp("eu_prop_flowerbox_1x1", 1, 6),
            stamp("eu_awning_cafe_2x1", 2, 6),
            stamp("eu_door_med_1x1", 1, 7),
            stamp("eu_win_shop_2x1", 2, 7),
        ],
    })

    # 19. Alpine wellness spa chalet (11x7)
    buildings.append({
        "id": "m047_eu_alpine_spa_chalet",
        "nameKo": "알프스 웰니스 스파 샬레",
        "nameEn": "Alpine Wellness Spa Chalet",
        "category": "hospitality",
        "style": "eu",
        "interior": "spa",
        "width": 11,
        "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 8, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["웰니스스파", "온천샬레", "알프스스파", "스위스온천", "리조트스파", "wellness", "spa", "chalet", "alpine", "thermal"],
        "stamps": [
            # Main 7x7 copper-roofed Alpine spa chalet (x=0..6, y=0..6)
            *sloped_roof("gl_roof_teal", 0, 0, 7, rows=2),
            stamp("gl_prop_skylight_2x1", 2, 0),
            stamp("eu_prop_chimney_pots", 5, 0),
            *wall_rows("eu_wall_nordic", 0, 2, 5, 7, last_is_gf=False),
            *wall_rows("gl_wall_sandstone", 0, 5, 7, 7, last_is_gf=True),
            stamp("eu_win_arched", 1, 2),
            stamp("eu_win_arched", 3, 2),
            stamp("eu_win_arched", 5, 2),
            stamp("m047_prop_timber_balc_2x1", 1, 3),
            stamp("m047_prop_timber_balc_2x1", 4, 3),
            stamp("eu_win_casement_lit", 1, 4),
            stamp("m047_sign_swiss_clock_2x1", 3, 4),
            stamp("eu_win_casement_lit", 5, 4),
            stamp("eu_prop_flowerbox_1x1", 1, 5),
            stamp("eu_awning_gelato_2x1", 2, 5),
            stamp("eu_prop_flowerbox_1x1", 5, 5),
            stamp("eu_door_glass_2x1", 2, 6),
            stamp("eu_win_shop_2x1", 4, 6),
            # Right 4x5 glass thermal bath pavilion wing (x=7..10, y=2..6)
            deck("eu_deck_nordic", 7, 2, 4, 2),
            stamp("gl_prop_skylight_2x1", 8, 2),
            *wall_rows("gl_wall_glass_dubai", 7, 4, 6, 4, last_is_gf=False),
            wall_row("gl_wall_sandstone", 7, 6, 4, gf=True),
            stamp("gl_win_ribbon", 8, 4),
            stamp("gl_win_ribbon", 9, 4),
            stamp("eu_awning_gelato_2x1", 8, 5),
            stamp("gl_door_civic_2x1", 8, 6),
        ],
    })

    # 20. Grand German guild-style market hall (13x10)
    buildings.append({
        "id": "m047_eu_german_market_hall",
        "nameKo": "독일 길드 양식 중앙 시장 홀",
        "nameEn": "Grand German Guild-Style Market Hall",
        "category": "commercial",
        "style": "eu",
        "interior": "market",
        "width": 13,
        "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 1, "h": 1},
            {"x": 4, "y": 9, "w": 2, "h": 1},
            {"x": 7, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 1, "h": 1},
        ],
        "tags": ["중앙시장", "길드홀", "마르크트할레", "실내시장", "독일대형건축", "market-hall", "markthalle", "guild-hall", "german", "landmark"],
        "stamps": [
            # Central 7x10 twin-gable grand brick guild hall (x=3..9, y=0..9)
            *sloped_roof("eu_roof_red", 3, 0, 7, rows=3),
            stamp("m047_prop_gable_crest_2x1", 4, 0),
            stamp("m047_prop_gable_crest_2x1", 7, 0),
            stamp("eu_prop_chimney_pots", 6, 0),
            stamp("eu_prop_skylight_2x1", 5, 2),
            *wall_rows("eu_wall_victorian", 3, 3, 8, 7, last_is_gf=False),
            *wall_rows("eu_wall_haussmann", 3, 8, 10, 7, last_is_gf=True),
            stamp("m047_win_fachwerk_2x1", 4, 3),
            stamp("m047_win_fachwerk_2x1", 7, 3),
            stamp("gl_win_factory_2x1", 4, 4),
            stamp("gl_win_factory_2x1", 7, 4),
            stamp("eu_win_arched", 4, 5),
            stamp("m047_sign_swiss_clock_2x1", 5, 5),
            stamp("eu_win_arched", 8, 5),
            stamp("gl_win_factory_2x1", 4, 6),
            stamp("gl_win_factory_2x1", 7, 6),
            stamp("m047_sign_biergarten_2x1", 5, 7),
            stamp("eu_awning_bistro_2x1", 4, 8),
            stamp("eu_prop_flowerbox_1x1", 6, 8),
            stamp("eu_awning_bistro_2x1", 7, 8),
            stamp("eu_door_haussmann_2x1", 4, 9),
            stamp("eu_door_haussmann_2x1", 7, 9),
            # Left 3x8 market arcade wing (x=0..2, y=2..9)
            *sloped_roof("eu_roof_red", 0, 2, 3, rows=2),
            stamp("eu_prop_chimney_pots", 1, 2),
            *wall_rows("eu_wall_victorian", 0, 4, 8, 3, last_is_gf=False),
            *wall_rows("eu_wall_haussmann", 0, 8, 10, 3, last_is_gf=True),
            stamp("eu_win_arched", 1, 4),
            stamp("eu_win_casement_lit", 1, 5),
            stamp("eu_win_arched", 1, 6),
            stamp("eu_win_arched", 1, 7),
            stamp("eu_prop_flowerbox_1x1", 1, 8),
            stamp("eu_door_med_1x1", 1, 9),
            # Right 3x8 market arcade wing (x=10..12, y=2..9)
            *sloped_roof("eu_roof_red", 10, 2, 3, rows=2),
            stamp("eu_prop_chimney_pots", 11, 2),
            *wall_rows("eu_wall_victorian", 10, 4, 8, 3, last_is_gf=False),
            *wall_rows("eu_wall_haussmann", 10, 8, 10, 3, last_is_gf=True),
            stamp("eu_win_arched", 11, 4),
            stamp("eu_win_casement_lit", 11, 5),
            stamp("eu_win_arched", 11, 6),
            stamp("eu_win_arched", 11, 7),
            stamp("eu_prop_flowerbox_1x1", 11, 8),
            stamp("eu_door_med_1x1", 11, 9),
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
