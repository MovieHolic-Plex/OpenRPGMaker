"""Pack `m059_sea_civic_transit` — Southeast Asian Transit, Civic, Hospital & School Buildings (20 distinct buildings).

Global Modern 2,000 (`modern_city`) pack for region `sea` (`packCode="m059"`).
Generates 6 bespoke `m059_*` 16px modular parts into:
  tiledata/modern-city/global2000/packs/m059_sea_civic_transit/parts/
and compiles 20 distinct Southeast Asian transit hubs (Bangkok BTS/MRT, Singapore MRT,
regional bus & tropical ferry terminals), municipal civic & safety buildings (city hall,
courthouse, police, fire station, post hub, customs, waterworks), international hospital
with helipad & community clinic, schools/universities/libraries, heritage museum,
badminton arena, and grand regional transit & civic center via `build_modern_pack`.

Strict guarantees:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, dark0Ratio<=0.32)
  - True 2-layer compilation (`pixelDiff=0`)
  - >= 2 roof rows on every roof segment
  - Grounded rooftop props only on solid roof cells (zero floating islands)
  - Flush bottom-row `doorEvents`, zero opening overlap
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

PACK_ID = "m059_sea_civic_transit"
PACK_CODE = "m059"
REGION = "sea"
TITLE = "동남아 교통·관공서·병원·학교 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Southeast Asian Civic, Transit, Medical & School Parts (`m059_*`)
# ---------------------------------------------------------------------------

def make_m059_sign_bts_mrt_2x1() -> Image.Image:
    """Bangkok BTS Skytrain / Singapore MRT transit fascia signboard (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_hi = rc("steel", 5)
    nv_dk = rc("navy", 1)
    nv_mid = rc("navy", 2)
    tl_lo = rc("teal", 2)
    tl_hi = rc("teal", 4)
    gr_hi = rc("green", 4)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    wh = rc("white", 6)

    # Sleek metallic fascia housing
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 3, 30, 13, nv_dk)
    _fill(im, 2, 3, 30, 4, st_hi)
    _fill(im, 2, 12, 30, 13, tl_lo)

    # Left circular BTS/MRT teal-and-lime train emblem badge (x=3..10, y=5..11)
    _fill(im, 4, 5, 9, 11, tl_hi)
    _fill(im, 3, 6, 10, 10, tl_hi)
    _fill(im, 5, 6, 8, 9, gr_hi)
    # Crisp white train nose icon inside badge
    _fill(im, 5, 6, 8, 8, wh)
    _set(im, 5, 8, nv_dk)
    _set(im, 7, 8, nv_dk)
    _fill(im, 5, 9, 8, 10, wh)

    # Center white capital lettering rhythm ("MRT" / "BTS") at x=12..23, y=6..10
    glyphs = [
        # M
        [(0, 0), (0, 1), (0, 2), (0, 3), (1, 1), (2, 0), (2, 1), (2, 2), (2, 3)],
        # R
        [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (1, 2), (0, 3), (2, 3)],
        # T
        [(0, 0), (1, 0), (2, 0), (1, 1), (1, 2), (1, 3)],
    ]
    for idx, pts in enumerate(glyphs):
        gx = 12 + idx * 4
        for dx, dy in pts:
            _set(im, gx + dx, 6 + dy, wh)

    # Right warm yellow transit line / exit badge (x=24..29, y=5..11)
    _fill(im, 24, 5, 29, 11, yl_mid)
    _fill(im, 24, 5, 29, 6, yl_hi)
    # Dark navy right-arrow exit chevron
    _fill(im, 25, 7, 28, 9, nv_mid)
    _set(im, 27, 6, nv_dk)
    _set(im, 28, 7, nv_dk)
    _set(im, 28, 8, nv_dk)
    _set(im, 27, 9, nv_dk)

    # Under-sign drop shadow
    _fill(im, 2, 14, 30, 15, st_dk)
    return im


def make_m059_sign_hospital_sea_2x1() -> Image.Image:
    """Southeast Asian International Hospital / Clinic white-teal medical fascia sign (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    tl_out = rc("teal", 0)
    tl_lo = rc("teal", 2)
    tl_mid = rc("teal", 3)
    tl_hi = rc("teal", 4)
    rd_lo = rc("red", 2)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 4)
    wh = rc("white", 6)
    cw_lo = rc("coolwhite", 2)
    cw_hi = rc("coolwhite", 5)

    # Clean white & medical-teal outer frame
    _fill(im, 1, 2, 31, 14, tl_out)
    _fill(im, 2, 3, 30, 13, wh)
    _fill(im, 2, 3, 30, 4, cw_hi)
    _fill(im, 2, 11, 30, 13, tl_mid)
    _fill(im, 2, 11, 30, 12, tl_hi)

    # Left red medical cross panel (x=3..11, y=4..11)
    _fill(im, 3, 4, 11, 11, cw_hi)
    _fill(im, 6, 4, 8, 11, rd_mid)
    _fill(im, 4, 6, 10, 9, rd_mid)
    _fill(im, 6, 5, 8, 7, rd_hi)
    _set(im, 5, 7, rd_hi)
    _set(im, 9, 8, rd_lo)

    # Right teal hospital lettering block ("HOSP" rhythm at x=13..28, y=5..9)
    glyphs = [
        # H
        [(0, 0), (0, 1), (0, 2), (0, 3), (1, 1), (2, 0), (2, 1), (2, 2), (2, 3)],
        # O
        [(0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (2, 2), (0, 3), (1, 3), (2, 3)],
        # S
        [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 2), (0, 3), (1, 3), (2, 3)],
        # P
        [(0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (0, 3)],
    ]
    for idx, pts in enumerate(glyphs):
        gx = 13 + idx * 4
        for dx, dy in pts:
            _set(im, gx + dx, 5 + dy, tl_lo)

    # Crisp white pulse line accent along teal lower bar
    _fill(im, 14, 12, 28, 13, wh)
    _set(im, 20, 11, wh)

    # Drop shadow
    _fill(im, 2, 14, 30, 15, cw_lo)
    return im


def make_m059_sign_police_sea_2x1() -> Image.Image:
    """Southeast Asian Police Precinct / Civic Safety royal-navy & gold fascia sign (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    nv_out = rc("navy", 0)
    nv_dk = rc("navy", 1)
    bl_mid = rc("blue", 2)
    bl_hi = rc("blue", 4)
    rd_lo = rc("red", 2)
    rd_hi = rc("red", 4)
    yl_lo = rc("yellow", 2)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    wh = rc("white", 6)
    st_dk = rc("steel", 1)

    # Flush red & blue warning beacons integrated onto top frame
    _fill(im, 3, 1, 7, 3, rd_lo)
    _fill(im, 4, 1, 6, 2, rd_hi)
    _fill(im, 25, 1, 29, 3, nv_dk)
    _fill(im, 26, 1, 28, 2, bl_hi)

    # Royal navy & crimson-accented signboard housing
    _fill(im, 1, 2, 31, 14, nv_out)
    _fill(im, 2, 3, 30, 13, nv_dk)
    _fill(im, 2, 3, 30, 4, yl_mid)
    _fill(im, 2, 12, 30, 13, rd_lo)

    # Left golden starburst crest emblem (x=4..10, y=5..11)
    _fill(im, 5, 5, 9, 10, yl_mid)
    _fill(im, 4, 7, 10, 9, yl_hi)
    _fill(im, 6, 10, 8, 11, yl_lo)
    _set(im, 7, 7, bl_mid)

    # Right white capital lettering rhythm ("POLICE") at x=12..28, y=6..10
    glyphs = [
        [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (0, 3)],  # P
        [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (1, 2), (0, 3), (1, 3)],  # O
        [(0, 0), (0, 1), (0, 2), (0, 3), (1, 3)],  # L
        [(0, 0), (0, 1), (0, 2), (0, 3)],  # I
        [(0, 0), (1, 0), (0, 1), (0, 2), (0, 3), (1, 3)],  # C
        [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (0, 3), (1, 3)],  # E
    ]
    gx = 12
    for pts in glyphs:
        w_g = max(dx for dx, _ in pts) + 1
        for dx, dy in pts:
            _set(im, gx + dx, 6 + dy, wh)
        gx += w_g + 1

    _fill(im, 2, 14, 30, 15, st_dk)
    return im


def make_m059_door_firebay_sea_2x1() -> Image.Image:
    """Tropical Fire Station wide red-and-cream roll-up engine bay door (32x16, door_cavity)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    rd_out = rc("red", 0)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 5)
    cr_lo = rc("cream", 2)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 6)
    st_out = rc("steel", 0)
    st_lo = rc("steel", 2)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 5)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 4)
    gl_hi = rc("glass", 6)
    yl_hi = rc("yellow", 4)
    nv_dk = rc("navy", 1)
    cn_mid = rc("concrete", 4)

    # Crimson tropical rain-hood lintel canopy (y=0..4)
    _fill(im, 1, 0, 31, 4, rd_out)
    _fill(im, 2, 1, 30, 3, rd_mid)
    _fill(im, 2, 1, 30, 2, rd_hi)
    # Twin amber emergency beacons on canopy
    _fill(im, 5, 1, 7, 3, yl_hi)
    _fill(im, 25, 1, 27, 3, yl_hi)

    # Cream tropical stucco side jambs + yellow/navy hazard strips
    _fill(im, 1, 4, 31, 16, st_out)
    _fill(im, 2, 4, 4, 14, cr_mid)
    _fill(im, 2, 4, 3, 14, cr_hi)
    _fill(im, 28, 4, 30, 14, cr_lo)
    for y in range(4, 14):
        col = yl_hi if (y // 2) % 2 == 0 else nv_dk
        _set(im, 4, y, col)
        _set(im, 27, y, col)

    # Corrugated steel fire-bay shutter (x=5..27, y=4..14)
    _fill(im, 5, 4, 27, 14, st_mid)
    for y in range(4, 14, 2):
        _fill(im, 5, y, 27, y + 1, st_lo)
        _fill(im, 5, y + 1, 27, y + 2, st_hi)

    # 3 recessed upper glass inspection panes (y=5..8)
    for px0 in (7, 13, 19):
        _fill(im, px0, 5, px0 + 5, 9, st_out)
        _fill(im, px0 + 1, 6, px0 + 4, 8, gl_mid)
        _fill(im, px0 + 1, 6, px0 + 4, 7, gl_dk)
        _set(im, px0 + 2, 7, gl_hi)

    # Bold red safety stripe across lower shutter slats (y=11..13)
    _fill(im, 5, 11, 27, 13, rd_mid)
    _fill(im, 5, 11, 27, 12, rd_hi)

    # Flush concrete driveway apron threshold (y=14..15)
    _fill(im, 1, 14, 31, 15, cn_mid)
    _fill(im, 1, 15, 31, 16, st_out)
    return im


def make_m059_prop_sunshade_2x1() -> Image.Image:
    """Tropical architectural concrete & teak brise-soleil horizontal sunshade louver screen (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    cn_out = rc("concrete", 0)
    cn_lo = rc("concrete", 2)
    cn_mid = rc("concrete", 4)
    wh_hi = rc("white", 6)
    wh_mid = rc("white", 4)
    cd_lo = rc("cedar", 1)
    cd_mid = rc("cedar", 3)
    cd_hi = rc("cedar", 5)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)

    # Outer projecting white concrete sunshade box frame (x=1..31, y=2..14)
    _fill(im, 1, 2, 31, 14, cn_out)
    # Deep recessed cool shaded interior behind louvers
    _fill(im, 2, 3, 30, 13, gl_dk)
    _fill(im, 3, 4, 29, 12, gl_mid)

    # Crisp sunlit top & left concrete fin border (top-left light source)
    _fill(im, 2, 2, 30, 4, wh_hi)
    _fill(im, 2, 3, 3, 13, wh_mid)
    _fill(im, 29, 3, 30, 13, cn_mid)
    _fill(im, 2, 12, 30, 13, cn_lo)

    # Vertical structural mullion dividers at x=11 and x=21
    for mx in (11, 21):
        _fill(im, mx, 3, mx + 2, 13, cn_out)
        _fill(im, mx, 3, mx + 1, 12, wh_mid)

    # 3 angled horizontal warm teak/cedar shading slats across the bay (y=5, 8, 11)
    for sy in (5, 8, 10):
        _fill(im, 3, sy, 29, sy + 1, cd_hi)
        _fill(im, 3, sy + 1, 29, sy + 2, cd_mid)
    # Shadow line directly under top slab & slats
    _fill(im, 3, 4, 29, 5, cd_lo)
    _fill(im, 3, 7, 29, 8, cd_lo)

    # Cast shadow onto facade below the projecting sunshade
    _fill(im, 2, 14, 30, 15, cn_lo)
    return im


def make_m059_prop_civic_flag_2x1() -> Image.Image:
    """Grounded tropical cream-stone plinth with twin civic flagpoles & tropical planter corners (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_mid = rc("stone", 4)
    st_hi = rc("stone", 6)
    cr_mid = rc("cream", 4)
    cr_hi = rc("cream", 6)
    sp_out = rc("steel", 0)
    sp_hi = rc("steel", 6)
    fg_lo = rc("foliage", 2)
    fg_hi = rc("foliage", 5)
    rd_mid = rc("red", 4)
    bl_mid = rc("blue", 3)
    tl_hi = rc("teal", 4)
    yl_hi = rc("yellow", 5)
    wh = rc("white", 6)
    nv = rc("navy", 1)

    # Solid grounded cream-stone civic plinth (x=3..29, y=11..15)
    _fill(im, 3, 11, 29, 15, st_out)
    _fill(im, 4, 11, 28, 12, cr_hi)
    _fill(im, 4, 12, 28, 14, cr_mid)
    _fill(im, 4, 14, 28, 15, st_mid)
    _fill(im, 3, 15, 29, 16, st_out)

    # Flanking tropical greenery tufts seated directly on plinth corners (8-connected)
    for px in (4, 25):
        _fill(im, px, 10, px + 3, 12, fg_lo)
        _fill(im, px, 9, px + 2, 11, fg_hi)

    # Left stainless flagpole (x=8..9, y=1..12) + gold finial
    _fill(im, 8, 2, 10, 12, sp_out)
    _fill(im, 9, 2, 10, 11, sp_hi)
    _set(im, 8, 1, yl_hi)
    _set(im, 9, 1, yl_hi)

    # Left national/civic striped banner (red-white-blue horizontal SEA rhythm, x=10..18, y=2..8)
    _fill(im, 10, 2, 18, 9, nv)
    _fill(im, 10, 2, 17, 4, rd_mid)
    _fill(im, 10, 4, 17, 6, wh)
    _fill(im, 10, 6, 17, 8, bl_mid)
    _set(im, 12, 3, yl_hi)

    # Right stainless flagpole (x=20..21, y=2..12) + gold finial
    _fill(im, 20, 3, 22, 12, sp_out)
    _fill(im, 21, 3, 22, 11, st_hi)
    _set(im, 20, 2, yl_hi)
    _set(im, 21, 2, yl_hi)

    # Right municipal teal-and-gold civic pennant (x=22..29, y=3..8)
    _fill(im, 22, 3, 29, 9, nv)
    _fill(im, 22, 3, 28, 8, tl_hi)
    _fill(im, 22, 5, 28, 6, yl_hi)
    _set(im, 24, 4, wh)
    _set(im, 25, 4, wh)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("m059_sign_bts_mrt_2x1", make_m059_sign_bts_mrt_2x1()),
        ("m059_sign_hospital_sea_2x1", make_m059_sign_hospital_sea_2x1()),
        ("m059_sign_police_sea_2x1", make_m059_sign_police_sea_2x1()),
        ("m059_door_firebay_sea_2x1", make_m059_door_firebay_sea_2x1()),
        ("m059_prop_sunshade_2x1", make_m059_prop_sunshade_2x1()),
        ("m059_prop_civic_flag_2x1", make_m059_prop_civic_flag_2x1()),
    ]
    ids: list[str] = []
    for pid, im in specs:
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        ids.append(pid)
    return ids


# ---------------------------------------------------------------------------
# Modular Stamp Composition Helpers
# ---------------------------------------------------------------------------

def add_deck(stamps: list[dict[str, Any]], deck: str, x: int, y: int, w: int, h: int) -> None:
    assert w >= 2 and h >= 2, f"Deck {deck} must be >= 2x2, got {w}x{h}"
    stamps.append({
        "macro": "deck_9slice",
        "x": x, "y": y, "w": w, "h": h,
        "nw": f"{deck}_nw", "n": f"{deck}_n", "ne": f"{deck}_ne",
        "w_edge": f"{deck}_w", "center": [f"{deck}_cA", f"{deck}_cB"], "e_edge": f"{deck}_e",
        "sw": f"{deck}_sw", "s": f"{deck}_s", "se": f"{deck}_se",
    })


def add_sloped_roof(stamps: list[dict[str, Any]], roof: str, x: int, y: int, w: int, h: int) -> None:
    assert w >= 2 and h >= 2, f"Sloped roof {roof} must have >= 2 rows, got {w}x{h}"
    stamps.append({
        "macro": "wall_span", "x": x, "y": y, "w": w,
        "left": f"{roof}_ridge_l", "mids": [f"{roof}_ridge_m"], "right": f"{roof}_ridge_r",
    })
    for ry in range(y + 1, y + h - 1):
        stamps.append({
            "macro": "wall_span", "x": x, "y": ry, "w": w,
            "left": f"{roof}_slope_l", "mids": [f"{roof}_slope_mA", f"{roof}_slope_mB"], "right": f"{roof}_slope_r",
        })
    stamps.append({
        "macro": "wall_span", "x": x, "y": y + h - 1, "w": w,
        "left": f"{roof}_eave_l", "mids": [f"{roof}_eave_m"], "right": f"{roof}_eave_r",
    })


def add_walls(stamps: list[dict[str, Any]], wall: str, x: int, y: int, w: int, h: int, ground_y: int) -> None:
    for ry in range(y, y + h):
        if ry == ground_y:
            stamps.append({
                "macro": "wall_span", "x": x, "y": ry, "w": w,
                "left": f"{wall}_gf_l", "mids": [f"{wall}_gf_m"], "right": f"{wall}_gf_r",
            })
        else:
            stamps.append({
                "macro": "wall_span", "x": x, "y": ry, "w": w,
                "left": f"{wall}_l", "mids": [f"{wall}_mA", f"{wall}_mB"], "right": f"{wall}_r",
            })


def put(stamps: list[dict[str, Any]], part: str, x: int, y: int) -> None:
    stamps.append({"part": part, "x": x, "y": y})


def put_row(stamps: list[dict[str, Any]], part: str, xs: list[int] | range, y: int) -> None:
    for cx in xs:
        stamps.append({"part": part, "x": cx, "y": y})


# ---------------------------------------------------------------------------
# 20 Distinct Southeast Asian Transit, Civic, Hospital & School Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Bangkok BTS / MRT Elevated-Style Transit Station (14x8)
    st: list[dict[str, Any]] = []
    add_deck(st, "sea_deck_metal", 0, 2, 14, 2)
    add_walls(st, "sea_wall_conc", 0, 4, 14, 4, ground_y=7)
    add_sloped_roof(st, "gl_roof_steel", 2, 0, 10, 2)
    add_walls(st, "gl_wall_glass_dubai", 2, 2, 10, 6, ground_y=7)
    # Grounded wing roof props (strictly outside central x=2..11)
    put(st, "sea_prop_ac_unit", 0, 2)
    put(st, "gl_prop_antenna", 1, 2)
    put(st, "sea_prop_ac_unit", 12, 2)
    put(st, "sea_prop_sat_dish", 13, 2)
    # Upper elevated platform glass ribbon & symmetrical sunshades
    put_row(st, "gl_win_ribbon", range(3, 11), 2)
    put_row(st, "gl_win_ribbon", range(3, 11), 3)
    put(st, "sea_win_breeze", 1, 4)
    put(st, "m059_prop_sunshade_2x1", 3, 4)
    put(st, "gl_win_ribbon", 5, 4)
    put(st, "m059_sign_bts_mrt_2x1", 6, 4)
    put(st, "gl_win_ribbon", 8, 4)
    put(st, "m059_prop_sunshade_2x1", 9, 4)
    put(st, "sea_win_breeze", 12, 4)
    put(st, "sea_win_casement_lit", 1, 5)
    put_row(st, "gl_win_ribbon", range(3, 11), 5)
    put(st, "sea_win_casement_lit", 12, 5)
    put(st, "gl_awning_teal_2x1", 2, 6)
    put(st, "gl_awning_blue_2x1", 6, 6)
    put(st, "gl_awning_teal_2x1", 10, 6)
    put(st, "sea_win_breeze", 0, 7)
    put(st, "gl_door_terminal_2x1", 2, 7)
    put(st, "sea_win_shop_2x1", 4, 7)
    put(st, "sea_door_glass_2x1", 6, 7)
    put(st, "sea_win_shop_2x1", 8, 7)
    put(st, "gl_door_terminal_2x1", 10, 7)
    put(st, "sea_win_breeze", 13, 7)
    buildings.append({
        "id": "m059_sea_bts_mrt_station",
        "nameKo": "방콕 BTS·MRT 고가역",
        "nameEn": "Bangkok BTS/MRT Elevated Transit Station",
        "category": "transit",
        "style": "sea_modern_transit",
        "interior": "station",
        "width": 14, "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
            {"x": 10, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["방콕", "BTS", "MRT", "고가철도", "스카이트레인", "전철역", "bangkok", "skytrain", "elevated-station"],
        "stamps": st,
    })

    # 2. Singapore MRT Glass Entrance Hall (8x6)
    st = []
    add_deck(st, "sea_deck_garden", 0, 0, 8, 2)
    add_walls(st, "gl_wall_glass_dubai", 0, 2, 8, 4, ground_y=5)
    put(st, "sea_prop_palm_planter_1x1", 1, 0)
    put(st, "gl_prop_skylight_2x1", 3, 0)
    put(st, "sea_prop_palm_planter_1x1", 6, 0)
    put(st, "gl_win_ribbon", 1, 2)
    put(st, "m059_sign_bts_mrt_2x1", 3, 2)
    put(st, "gl_win_ribbon", 6, 2)
    put_row(st, "gl_win_ribbon", [1, 2, 3, 4, 5, 6], 3)
    put(st, "m059_prop_sunshade_2x1", 1, 4)
    put(st, "gl_awning_teal_2x1", 3, 4)
    put(st, "m059_prop_sunshade_2x1", 5, 4)
    put(st, "sea_win_shop_2x1", 1, 5)
    put(st, "gl_door_terminal_2x1", 3, 5)
    put(st, "sea_win_shop_2x1", 5, 5)
    buildings.append({
        "id": "m059_sea_sg_mrt_hall",
        "nameKo": "싱가포르 MRT 유리 출입구",
        "nameEn": "Singapore MRT Glass Entrance Hall",
        "category": "transit",
        "style": "sea_garden_transit",
        "interior": "station",
        "width": 8, "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["싱가포르", "MRT", "지하철출구", "유리역사", "정원지붕", "singapore", "mrt", "metro-entrance"],
        "stamps": st,
    })

    # 3. Regional Bus Terminal & Ticket Hall (12x7)
    st = []
    add_deck(st, "sea_deck_conc", 0, 2, 12, 2)
    add_walls(st, "sea_wall_yellow", 0, 4, 12, 3, ground_y=6)
    add_sloped_roof(st, "sea_roof_tin_blue", 3, 0, 6, 2)
    add_walls(st, "sea_wall_conc", 3, 2, 6, 5, ground_y=6)
    put(st, "sea_prop_water_tank", 1, 2)
    put(st, "sea_prop_ac_unit", 2, 2)
    put(st, "sea_prop_solar_2x1", 9, 2)
    put_row(st, "sea_win_breeze", [4, 5, 6, 7], 2)
    put(st, "sea_win_louver", 4, 3)
    put(st, "m059_sign_bts_mrt_2x1", 5, 3)
    put(st, "sea_win_louver", 7, 3)
    put(st, "sea_sign_market_2x1", 1, 4)
    put_row(st, "sea_win_casement_lit", [4, 5, 6, 7], 4)
    put(st, "sea_sign_market_2x1", 9, 4)
    put(st, "sea_awning_tarp_orange_2x1", 1, 5)
    put(st, "sea_awning_tarp_blue_2x1", 4, 5)
    put(st, "sea_awning_tarp_blue_2x1", 6, 5)
    put(st, "sea_awning_tarp_orange_2x1", 9, 5)
    put(st, "sea_door_fivefoot_2x1", 1, 6)
    put(st, "gl_door_terminal_2x1", 4, 6)
    put(st, "gl_door_terminal_2x1", 6, 6)
    put(st, "sea_door_shutter_2x1", 9, 6)
    buildings.append({
        "id": "m059_sea_bus_terminal",
        "nameKo": "동남아 시외버스 터미널",
        "nameEn": "Regional Bus Terminal & Ticket Hall",
        "category": "transit",
        "style": "sea_tropical_transit",
        "interior": "station",
        "width": 12, "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 4, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["버스터미널", "시외버스", "매표소", "교통허브", "bus-terminal", "ticket-hall", "transit"],
        "stamps": st,
    })

    # 4. Tropical Ferry & Island Pier Terminal (12x7)
    st = []
    add_deck(st, "sea_deck_metal", 0, 2, 12, 2)
    add_walls(st, "sea_wall_teal", 0, 4, 12, 3, ground_y=6)
    add_sloped_roof(st, "gl_roof_teal", 3, 0, 6, 2)
    add_walls(st, "gl_wall_civic_white", 3, 2, 6, 5, ground_y=6)
    put(st, "sea_prop_sat_dish", 1, 2)
    put(st, "sea_prop_palm_planter_1x1", 2, 2)
    put(st, "sea_prop_palm_planter_1x1", 9, 2)
    put(st, "gl_prop_antenna", 10, 2)
    put_row(st, "sea_win_arched", [4, 5, 6, 7], 2)
    put(st, "sea_win_louver", 4, 3)
    put(st, "m059_sign_bts_mrt_2x1", 5, 3)
    put(st, "sea_win_louver", 7, 3)
    put_row(st, "sea_win_breeze", [1, 2, 9, 10], 4)
    put(st, "gl_win_shop_2x1", 4, 4)
    put(st, "gl_win_shop_2x1", 6, 4)
    put(st, "sea_awning_striped_2x1", 1, 5)
    put(st, "gl_awning_teal_2x1", 4, 5)
    put(st, "gl_awning_teal_2x1", 6, 5)
    put(st, "sea_awning_striped_2x1", 9, 5)
    put(st, "sea_door_fivefoot_2x1", 1, 6)
    put(st, "sea_door_glass_2x1", 4, 6)
    put(st, "sea_door_glass_2x1", 6, 6)
    put(st, "sea_door_fivefoot_2x1", 9, 6)
    buildings.append({
        "id": "m059_sea_ferry_pier_terminal",
        "nameKo": "열대 페리 여객터미널",
        "nameEn": "Tropical Ferry & Island Pier Terminal",
        "category": "transit",
        "style": "sea_coastal_transit",
        "interior": "station",
        "width": 12, "height": 7,
        "doorEvents": [
            {"x": 4, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["페리터미널", "여객선", "선착장", "항구", "섬교통", "ferry-terminal", "pier", "harbor"],
        "stamps": st,
    })

    # 5. Municipal City Hall (14x10)
    st = []
    add_deck(st, "sea_deck_conc", 0, 4, 14, 2)
    add_walls(st, "gl_wall_civic_white", 0, 6, 14, 4, ground_y=9)
    add_deck(st, "sea_deck_conc", 3, 0, 8, 3)
    add_walls(st, "gl_wall_civic_white", 3, 3, 8, 7, ground_y=9)
    # Crown spire & tropical civic flags strictly on solid decks
    put(st, "sea_prop_spire_2x2", 6, 0)
    put(st, "sea_prop_palm_planter_1x1", 4, 1)
    put(st, "sea_prop_palm_planter_1x1", 9, 1)
    put(st, "m059_prop_civic_flag_2x1", 1, 4)
    put(st, "m059_prop_civic_flag_2x1", 11, 4)
    # Facade rhythm
    put_row(st, "gl_win_arched", [4, 5, 6, 7, 8, 9], 3)
    put_row(st, "gl_win_arched", [4, 5, 8, 9], 4)
    put(st, "gl_sign_civic_2x1", 6, 4)
    put_row(st, "sea_win_arched", [4, 5, 6, 7, 8, 9], 5)
    put_row(st, "sea_win_arched", [1, 2, 11, 12], 6)
    put(st, "m059_prop_sunshade_2x1", 4, 6)
    put(st, "m059_prop_sunshade_2x1", 8, 6)
    put_row(st, "sea_win_louver", [1, 2, 11, 12], 7)
    put_row(st, "gl_win_arched", [4, 5, 6, 7, 8, 9], 7)
    put_row(st, "sea_win_breeze", [1, 2, 11, 12], 8)
    put(st, "gl_awning_teal_2x1", 6, 8)
    put(st, "sea_door_fivefoot_2x1", 1, 9)
    put(st, "gl_win_shop_2x1", 4, 9)
    put(st, "gl_door_civic_2x1", 6, 9)
    put(st, "gl_win_shop_2x1", 8, 9)
    put(st, "sea_door_fivefoot_2x1", 11, 9)
    buildings.append({
        "id": "m059_sea_city_hall",
        "nameKo": "동남아 시청사",
        "nameEn": "Southeast Asian Municipal City Hall",
        "category": "civic",
        "style": "sea_colonial_civic",
        "interior": "office",
        "width": 14, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["시청", "시청사", "관공서", "행정청", "콜로니얼", "city-hall", "municipal", "civic"],
        "stamps": st,
    })

    # 6. District Courthouse (12x9)
    st = []
    add_sloped_roof(st, "sea_roof_terra", 0, 3, 12, 2)
    add_walls(st, "gl_wall_sandstone", 0, 5, 12, 4, ground_y=8)
    add_deck(st, "gl_deck_sand", 3, 0, 6, 3)
    add_walls(st, "gl_wall_civic_white", 3, 3, 6, 6, ground_y=8)
    # Classical dome seated on 6x3 flat sandstone deck
    put(st, "gl_prop_dome_2x2", 5, 0)
    put(st, "sea_prop_palm_planter_1x1", 4, 2)
    put(st, "sea_prop_palm_planter_1x1", 7, 2)
    put_row(st, "gl_win_arched", [4, 5, 6, 7], 3)
    put(st, "gl_win_arched", 4, 4)
    put(st, "gl_sign_civic_2x1", 5, 4)
    put(st, "gl_win_arched", 7, 4)
    put_row(st, "sea_win_arched", [1, 2, 9, 10], 5)
    put_row(st, "gl_win_arched", [4, 5, 6, 7], 5)
    put_row(st, "sea_win_louver", [1, 2, 9, 10], 6)
    put(st, "m059_prop_sunshade_2x1", 4, 6)
    put(st, "m059_prop_sunshade_2x1", 6, 6)
    put_row(st, "sea_win_casement_lit", [1, 2, 9, 10], 7)
    put_row(st, "gl_win_arched", [4, 5, 6, 7], 7)
    put(st, "sea_door_teak_2x1", 1, 8)
    put(st, "gl_win_casement", 4, 8)
    put(st, "gl_door_civic_2x1", 5, 8)
    put(st, "gl_win_casement", 7, 8)
    put(st, "sea_door_teak_2x1", 9, 8)
    buildings.append({
        "id": "m059_sea_courthouse",
        "nameKo": "동남아 지방법원",
        "nameEn": "Southeast Asian District Courthouse",
        "category": "civic",
        "style": "sea_colonial_civic",
        "interior": "office",
        "width": 12, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["법원", "지방법원", "재판소", "관공서", "돔", "courthouse", "justice", "civic"],
        "stamps": st,
    })

    # 7. Tropical Police Precinct (9x7)
    st = []
    add_deck(st, "sea_deck_metal", 5, 2, 4, 2)
    add_walls(st, "sea_wall_conc", 5, 4, 4, 3, ground_y=6)
    add_deck(st, "sea_deck_conc", 0, 0, 6, 2)
    add_walls(st, "gl_wall_civic_white", 0, 2, 6, 5, ground_y=6)
    put(st, "m059_prop_civic_flag_2x1", 1, 0)
    put(st, "gl_prop_antenna", 4, 0)
    put(st, "sea_prop_sat_dish", 6, 2)
    put(st, "sea_prop_ac_unit", 7, 2)
    put_row(st, "gl_win_casement_lit", [1, 2, 3, 4], 2)
    put(st, "sea_win_breeze", 1, 3)
    put(st, "m059_sign_police_sea_2x1", 2, 3)
    put(st, "sea_win_breeze", 4, 3)
    put_row(st, "gl_win_casement_lit", [1, 2, 3, 4], 4)
    put_row(st, "sea_win_breeze", [6, 7], 4)
    put(st, "gl_awning_blue_2x1", 2, 5)
    put_row(st, "gl_win_casement", [6, 7], 5)
    put(st, "gl_win_casement", 1, 6)
    put(st, "gl_door_civic_2x1", 2, 6)
    put(st, "gl_win_casement", 4, 6)
    put(st, "sea_door_shutter_2x1", 6, 6)
    buildings.append({
        "id": "m059_sea_police_precinct",
        "nameKo": "열대 경찰서",
        "nameEn": "Tropical Police Precinct",
        "category": "civic",
        "style": "sea_civic_safety",
        "interior": "office",
        "width": 9, "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["경찰서", "파출소", "치안센터", "관공서", "police", "precinct", "safety"],
        "stamps": st,
    })

    # 8. Neighborhood Fire Station (10x7)
    st = []
    add_sloped_roof(st, "sea_roof_tin_red", 0, 2, 7, 2)
    add_walls(st, "gl_wall_civic_white", 0, 4, 7, 3, ground_y=6)
    add_deck(st, "sea_deck_conc", 6, 0, 4, 2)
    add_walls(st, "sea_wall_conc", 6, 2, 4, 5, ground_y=6)
    put(st, "sea_prop_water_tank", 7, 0)
    put(st, "gl_prop_antenna", 8, 0)
    put_row(st, "sea_win_breeze", [7, 8], 2)
    put_row(st, "gl_win_casement_lit", [7, 8], 3)
    put(st, "gl_win_casement_lit", 1, 4)
    put(st, "gl_sign_civic_2x1", 2, 4)
    put(st, "gl_win_casement_lit", 4, 4)
    put_row(st, "sea_win_breeze", [7, 8], 4)
    put(st, "gl_awning_red_2x1", 1, 5)
    put(st, "gl_awning_red_2x1", 3, 5)
    put_row(st, "sea_win_casement_lit", [7, 8], 5)
    put(st, "m059_door_firebay_sea_2x1", 1, 6)
    put(st, "m059_door_firebay_sea_2x1", 3, 6)
    put(st, "sea_door_wood_1x1", 7, 6)
    put(st, "gl_win_casement", 8, 6)
    buildings.append({
        "id": "m059_sea_fire_station",
        "nameKo": "열대 소방서",
        "nameEn": "Neighborhood Tropical Fire Station",
        "category": "civic",
        "style": "sea_civic_safety",
        "interior": "office",
        "width": 10, "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 3, "y": 6, "w": 2, "h": 1},
            {"x": 7, "y": 6, "w": 1, "h": 1},
        ],
        "tags": ["소방서", "119", "안전센터", "망루", "fire-station", "firehouse", "emergency"],
        "stamps": st,
    })

    # 9. National Post & Parcel Hub (11x7)
    st = []
    add_deck(st, "sea_deck_metal", 7, 2, 4, 2)
    add_walls(st, "sea_wall_conc", 7, 4, 4, 3, ground_y=6)
    add_sloped_roof(st, "sea_roof_terra", 0, 0, 7, 2)
    add_walls(st, "sea_wall_yellow", 0, 2, 7, 5, ground_y=6)
    put(st, "sea_prop_solar_2x1", 8, 2)
    put_row(st, "sea_win_arched", [1, 2, 3, 4, 5], 2)
    put(st, "sea_win_louver", 1, 3)
    put(st, "gl_sign_civic_2x1", 2, 3)
    put(st, "sea_win_louver", 4, 3)
    put(st, "sea_win_louver", 5, 3)
    put_row(st, "sea_win_casement_lit", [1, 2, 3, 4, 5], 4)
    put_row(st, "sea_win_breeze", [8, 9], 4)
    put(st, "sea_awning_tarp_orange_2x1", 1, 5)
    put(st, "sea_awning_tarp_orange_2x1", 4, 5)
    put(st, "gl_win_factory_2x1", 8, 5)
    put(st, "sea_door_fivefoot_2x1", 1, 6)
    put(st, "sea_win_shop_2x1", 4, 6)
    put(st, "gl_door_loading_2x1", 8, 6)
    buildings.append({
        "id": "m059_sea_post_hub",
        "nameKo": "국립 우체국·물류센터",
        "nameEn": "National Post & Parcel Hub",
        "category": "civic",
        "style": "sea_colonial_civic",
        "interior": "office",
        "width": 11, "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 8, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["우체국", "중앙우체국", "택배", "물류허브", "post-office", "parcel-hub", "civic"],
        "stamps": st,
    })

    # 10. Southeast Asian International Hospital with Helipad (15x12)
    st = []
    add_deck(st, "sea_deck_garden", 0, 5, 15, 2)
    add_walls(st, "gl_wall_civic_white", 0, 7, 15, 5, ground_y=11)
    add_deck(st, "gl_deck_conc", 3, 0, 9, 4)
    add_walls(st, "gl_wall_civic_white", 3, 4, 9, 8, ground_y=11)
    # 3x3 Helipad + cooling tower & mechanical penthouse grounded on 9x4 flat roof deck
    put(st, "gl_prop_helipad_3x3", 6, 0)
    put(st, "gl_prop_cooling_tower_2x2", 3, 1)
    put(st, "sea_prop_penthouse_2x2", 10, 1)
    # Healing garden planters on lower podium terraces (outside x=3..11)
    put(st, "sea_prop_palm_planter_1x1", 1, 5)
    put(st, "sea_prop_palm_planter_1x1", 13, 5)
    # Inpatient ward floors with tropical brise-soleil sunshades
    for ry in (4, 6):
        put_row(st, "gl_win_ribbon", range(4, 11), ry)
    put(st, "m059_prop_sunshade_2x1", 4, 5)
    put(st, "gl_sign_hospital_1x1", 7, 5)
    put(st, "m059_prop_sunshade_2x1", 9, 5)
    put_row(st, "sea_win_balc", [1, 2, 12, 13], 7)
    put(st, "m059_prop_sunshade_2x1", 4, 7)
    put(st, "m059_sign_hospital_sea_2x1", 6, 7)
    put(st, "gl_sign_hospital_1x1", 8, 7)
    put(st, "m059_prop_sunshade_2x1", 9, 7)
    put_row(st, "gl_win_casement_lit", [1, 2, 12, 13], 8)
    put_row(st, "gl_win_ribbon", range(4, 11), 8)
    put_row(st, "gl_win_casement_lit", [1, 2, 12, 13], 9)
    put_row(st, "gl_win_ribbon", range(4, 11), 9)
    put(st, "gl_awning_teal_2x1", 1, 10)
    put(st, "gl_awning_teal_2x1", 6, 10)
    put(st, "gl_awning_red_2x1", 12, 10)
    put(st, "sea_door_glass_2x1", 1, 11)
    put(st, "gl_win_shop_2x1", 4, 11)
    put(st, "gl_door_terminal_2x1", 6, 11)
    put(st, "gl_win_shop_2x1", 9, 11)
    put(st, "gl_door_loading_2x1", 12, 11)
    buildings.append({
        "id": "m059_sea_intl_hospital",
        "nameKo": "동남아 국제종합병원",
        "nameEn": "Southeast Asian International Hospital",
        "category": "medical",
        "style": "sea_modern_medical",
        "interior": "hospital",
        "width": 15, "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 6, "y": 11, "w": 2, "h": 1},
            {"x": 12, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["국제병원", "종합병원", "대학병원", "응급실", "헬기장", "hospital", "medical-center", "helipad"],
        "stamps": st,
    })

    # 11. Community Clinic & Pharmacy (6x6)
    st = []
    add_sloped_roof(st, "sea_roof_tin_blue", 0, 0, 6, 2)
    add_walls(st, "sea_wall_teal", 0, 2, 6, 4, ground_y=5)
    put(st, "gl_sign_hospital_1x1", 1, 2)
    put(st, "m059_sign_hospital_sea_2x1", 2, 2)
    put(st, "sea_win_louver", 4, 2)
    put_row(st, "sea_win_casement_lit", [1, 2, 3, 4], 3)
    put(st, "gl_awning_teal_2x1", 1, 4)
    put(st, "gl_awning_teal_2x1", 3, 4)
    put(st, "sea_door_glass_2x1", 1, 5)
    put(st, "sea_win_shop_2x1", 3, 5)
    buildings.append({
        "id": "m059_sea_community_clinic",
        "nameKo": "동네 보건소·약국",
        "nameEn": "Community Clinic & Pharmacy",
        "category": "medical",
        "style": "sea_shophouse_medical",
        "interior": "hospital",
        "width": 6, "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["보건소", "클리닉", "의원", "약국", "병원", "clinic", "pharmacy", "medical"],
        "stamps": st,
    })

    # 12. Tropical Public High School Wing (13x8)
    st = []
    add_sloped_roof(st, "sea_roof_terra", 0, 2, 13, 2)
    add_walls(st, "sea_wall_yellow", 0, 4, 13, 4, ground_y=7)
    add_sloped_roof(st, "sea_roof_terra", 4, 0, 5, 2)
    add_walls(st, "gl_wall_civic_white", 4, 2, 5, 6, ground_y=7)
    put_row(st, "sea_win_breeze", [5, 6, 7], 2)
    put(st, "gl_sign_civic_2x1", 5, 3)
    put(st, "sea_win_breeze", 7, 3)
    put_row(st, "sea_win_louver", [1, 2, 3, 9, 10, 11], 4)
    put_row(st, "sea_win_arched", [5, 6, 7], 4)
    put_row(st, "sea_win_breeze", [1, 2, 3, 9, 10, 11], 5)
    put(st, "m059_prop_sunshade_2x1", 5, 5)
    put(st, "sea_win_breeze", 7, 5)
    put_row(st, "sea_win_casement_lit", [1, 2, 3, 5, 6, 7, 9, 10, 11], 6)
    put(st, "sea_win_shop_2x1", 1, 7)
    put(st, "sea_door_fivefoot_2x1", 4, 7)
    put(st, "sea_door_fivefoot_2x1", 7, 7)
    put(st, "sea_win_shop_2x1", 10, 7)
    buildings.append({
        "id": "m059_sea_public_high_school",
        "nameKo": "열대 공립 고등학교",
        "nameEn": "Tropical Public High School Wing",
        "category": "education",
        "style": "sea_tropical_school",
        "interior": "school",
        "width": 13, "height": 8,
        "doorEvents": [
            {"x": 4, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["고등학교", "공립학교", "학교", "교실동", "회랑", "high-school", "school", "education"],
        "stamps": st,
    })

    # 13. Modern University Engineering Hall (12x10)
    st = []
    add_deck(st, "sea_deck_metal", 6, 3, 6, 2)
    add_walls(st, "sea_wall_conc", 6, 5, 6, 5, ground_y=9)
    add_deck(st, "sea_deck_garden", 0, 0, 7, 3)
    add_walls(st, "gl_wall_glass_dubai", 0, 3, 7, 7, ground_y=9)
    # Grounded rooftop eco-garden & solar arrays
    put(st, "gl_prop_skylight_2x1", 1, 0)
    put(st, "gl_prop_skylight_2x1", 4, 0)
    put(st, "sea_prop_palm_planter_1x1", 1, 1)
    put(st, "sea_prop_palm_planter_1x1", 5, 1)
    put(st, "sea_prop_solar_2x1", 7, 3)
    put(st, "sea_prop_solar_2x1", 9, 3)
    # Facade brise-soleil + STEM lab glazing
    put_row(st, "gl_win_ribbon", [1, 2, 3, 4, 5], 3)
    put(st, "m059_prop_sunshade_2x1", 1, 4)
    put(st, "m059_prop_sunshade_2x1", 4, 4)
    put_row(st, "gl_win_ribbon", [1, 2, 3, 4, 5], 5)
    put_row(st, "sea_win_breeze", [7, 8, 9, 10], 5)
    put(st, "gl_sign_civic_2x1", 2, 6)
    put(st, "gl_win_factory_2x1", 7, 6)
    put(st, "gl_win_factory_2x1", 9, 6)
    put_row(st, "gl_win_ribbon", [1, 2, 3, 4, 5], 7)
    put_row(st, "gl_win_casement_lit", [7, 8, 9, 10], 7)
    put(st, "gl_awning_teal_2x1", 2, 8)
    put(st, "m059_prop_sunshade_2x1", 8, 8)
    put(st, "gl_win_casement", 1, 9)
    put(st, "gl_door_terminal_2x1", 2, 9)
    put(st, "gl_win_casement", 5, 9)
    put(st, "sea_door_glass_2x1", 7, 9)
    put(st, "sea_win_shop_2x1", 9, 9)
    buildings.append({
        "id": "m059_sea_univ_engineering",
        "nameKo": "현대 대학 공학관",
        "nameEn": "Modern University Engineering Hall",
        "category": "education",
        "style": "sea_modern_campus",
        "interior": "school",
        "width": 12, "height": 10,
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 7, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["대학교", "공학관", "캠퍼스", "연구동", "태양광", "university", "engineering-hall", "campus"],
        "stamps": st,
    })

    # 14. University Library with Sunshades (10x9)
    st = []
    add_deck(st, "sea_deck_garden", 0, 0, 10, 3)
    add_walls(st, "gl_wall_civic_white", 0, 3, 10, 6, ground_y=8)
    # Lush reading terrace skylights & mechanical core on 10x3 roof deck
    put(st, "gl_prop_skylight_2x1", 1, 0)
    put(st, "gl_prop_penthouse_2x2", 4, 0)
    put(st, "gl_prop_skylight_2x1", 7, 0)
    put(st, "sea_prop_palm_planter_1x1", 2, 1)
    put(st, "sea_prop_palm_planter_1x1", 7, 1)
    # Iconic symmetrical 3-bay brise-soleil louver facade
    put(st, "m059_prop_sunshade_2x1", 1, 3)
    put(st, "m059_prop_sunshade_2x1", 4, 3)
    put(st, "m059_prop_sunshade_2x1", 7, 3)
    put_row(st, "gl_win_ribbon", range(1, 9), 4)
    put(st, "m059_prop_sunshade_2x1", 1, 5)
    put(st, "gl_sign_civic_2x1", 4, 5)
    put(st, "m059_prop_sunshade_2x1", 7, 5)
    put_row(st, "gl_win_ribbon", range(1, 9), 6)
    put(st, "sea_win_breeze", 1, 7)
    put(st, "sea_win_breeze", 2, 7)
    put(st, "m059_prop_sunshade_2x1", 4, 7)
    put(st, "sea_win_breeze", 7, 7)
    put(st, "sea_win_breeze", 8, 7)
    put(st, "sea_win_shop_2x1", 1, 8)
    put(st, "gl_door_terminal_2x1", 4, 8)
    put(st, "sea_win_shop_2x1", 7, 8)
    buildings.append({
        "id": "m059_sea_univ_library",
        "nameKo": "차양 루버 대학 도서관",
        "nameEn": "University Library with Sunshades",
        "category": "education",
        "style": "sea_tropical_modernist",
        "interior": "library",
        "width": 10, "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["대학도서관", "중앙도서관", "루버", "차양", "캠퍼스", "university-library", "brise-soleil", "library"],
        "stamps": st,
    })

    # 15. National Heritage Museum (12x9)
    st = []
    add_sloped_roof(st, "sea_roof_terra", 0, 3, 12, 2)
    add_walls(st, "gl_wall_sandstone", 0, 5, 12, 4, ground_y=8)
    add_deck(st, "sea_deck_conc", 3, 0, 6, 3)
    add_walls(st, "sea_wall_teak", 3, 3, 6, 6, ground_y=8)
    # Golden Southeast Asian spire crown centered on 6x3 deck
    put(st, "sea_prop_spire_2x2", 5, 0)
    put(st, "sea_prop_palm_planter_1x1", 3, 1)
    put(st, "sea_prop_palm_planter_1x1", 8, 1)
    put_row(st, "sea_win_arched", [4, 5, 6, 7], 3)
    put(st, "sea_win_breeze", 4, 4)
    put(st, "gl_sign_civic_2x1", 5, 4)
    put(st, "sea_win_breeze", 7, 4)
    put_row(st, "gl_win_arched", [1, 2, 9, 10], 5)
    put_row(st, "sea_win_arched", [4, 5, 6, 7], 5)
    put_row(st, "sea_win_louver", [1, 2, 9, 10], 6)
    put_row(st, "sea_win_casement_lit", [4, 5, 6, 7], 6)
    put(st, "sea_awning_striped_2x1", 1, 7)
    put(st, "sea_awning_striped_2x1", 9, 7)
    put(st, "sea_door_fivefoot_2x1", 1, 8)
    put(st, "sea_win_louver", 4, 8)
    put(st, "sea_door_teak_2x1", 5, 8)
    put(st, "sea_win_louver", 7, 8)
    put(st, "sea_door_fivefoot_2x1", 9, 8)
    buildings.append({
        "id": "m059_sea_heritage_museum",
        "nameKo": "동남아 국립 박물관",
        "nameEn": "National Heritage Museum",
        "category": "civic",
        "style": "sea_heritage_landmark",
        "interior": "hall",
        "width": 12, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["국립박물관", "박물관", "문화유산", "전시관", "첨탑", "heritage-museum", "museum", "culture"],
        "stamps": st,
    })

    # 16. Public Civic Library (10x7)
    st = []
    add_sloped_roof(st, "sea_roof_terra", 0, 0, 10, 2)
    add_walls(st, "sea_wall_pink", 0, 2, 10, 5, ground_y=6)
    put_row(st, "sea_win_arched", [1, 2, 3, 4, 5, 6, 7, 8], 2)
    put(st, "m059_prop_sunshade_2x1", 1, 3)
    put(st, "gl_sign_civic_2x1", 4, 3)
    put(st, "m059_prop_sunshade_2x1", 7, 3)
    put_row(st, "sea_win_casement_lit", [1, 2, 3, 4, 5, 6, 7, 8], 4)
    put(st, "sea_awning_striped_2x1", 1, 5)
    put(st, "sea_awning_striped_2x1", 4, 5)
    put(st, "sea_awning_striped_2x1", 7, 5)
    put(st, "sea_win_shop_2x1", 1, 6)
    put(st, "sea_door_fivefoot_2x1", 4, 6)
    put(st, "sea_win_shop_2x1", 7, 6)
    buildings.append({
        "id": "m059_sea_public_library",
        "nameKo": "열대 시립 도서관",
        "nameEn": "Tropical Public Civic Library",
        "category": "civic",
        "style": "sea_peranakan_civic",
        "interior": "library",
        "width": 10, "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["시립도서관", "공공도서관", "도서관", "페라나칸", "public-library", "library", "civic"],
        "stamps": st,
    })

    # 17. Sports & Badminton Arena (14x8)
    st = []
    add_deck(st, "sea_deck_metal", 0, 3, 14, 2)
    add_walls(st, "sea_wall_teal", 0, 5, 14, 3, ground_y=7)
    add_sloped_roof(st, "gl_roof_steel", 2, 0, 10, 3)
    add_walls(st, "sea_wall_conc", 2, 3, 10, 5, ground_y=7)
    # Wing rooftop mechanicals & flags (strictly outside x=2..11)
    put(st, "gl_prop_hvac", 0, 3)
    put(st, "sea_prop_ac_unit", 1, 3)
    put(st, "sea_prop_ac_unit", 12, 3)
    put(st, "gl_prop_hvac", 13, 3)
    # High stadium clerestory glazing & breeze vents
    put(st, "gl_win_factory_2x1", 3, 3)
    put(st, "gl_win_factory_2x1", 6, 3)
    put(st, "gl_win_factory_2x1", 9, 3)
    put_row(st, "sea_win_breeze", [3, 4, 5, 8, 9, 10], 4)
    put(st, "gl_sign_civic_2x1", 6, 4)
    put(st, "sea_win_breeze", 1, 5)
    put(st, "m059_prop_sunshade_2x1", 3, 5)
    put(st, "m059_prop_sunshade_2x1", 6, 5)
    put(st, "m059_prop_sunshade_2x1", 9, 5)
    put(st, "sea_win_breeze", 12, 5)
    put(st, "gl_awning_blue_2x1", 3, 6)
    put(st, "gl_awning_teal_2x1", 6, 6)
    put(st, "gl_awning_blue_2x1", 9, 6)
    put(st, "sea_win_casement_lit", 1, 7)
    put(st, "gl_door_terminal_2x1", 3, 7)
    put(st, "gl_door_terminal_2x1", 6, 7)
    put(st, "gl_door_terminal_2x1", 9, 7)
    put(st, "sea_win_casement_lit", 12, 7)
    buildings.append({
        "id": "m059_sea_badminton_arena",
        "nameKo": "동남아 배드민턴·체육관",
        "nameEn": "Southeast Asian Sports & Badminton Arena",
        "category": "civic",
        "style": "sea_modern_arena",
        "interior": "hall",
        "width": 14, "height": 8,
        "doorEvents": [
            {"x": 3, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 2, "h": 1},
            {"x": 9, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["배드민턴", "실내체육관", "스포츠아레나", "경기장", "badminton-arena", "sports-hall", "stadium"],
        "stamps": st,
    })

    # 18. Customs & Immigration Building (10x8)
    st = []
    add_deck(st, "gl_deck_conc", 0, 0, 10, 3)
    add_walls(st, "gl_wall_sandstone", 0, 3, 10, 5, ground_y=7)
    # Control penthouse, dual flags, comms dish grounded on 10x3 flat concrete roof
    put(st, "m059_prop_civic_flag_2x1", 1, 1)
    put(st, "gl_prop_penthouse_2x2", 4, 0)
    put(st, "gl_prop_antenna", 7, 1)
    put(st, "sea_prop_sat_dish", 8, 1)
    put_row(st, "gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8], 3)
    put(st, "m059_prop_sunshade_2x1", 1, 4)
    put(st, "m059_sign_police_sea_2x1", 4, 4)
    put(st, "m059_prop_sunshade_2x1", 7, 4)
    put_row(st, "sea_win_arched", [1, 2, 3, 4, 5, 6, 7, 8], 5)
    put(st, "gl_awning_blue_2x1", 1, 6)
    put(st, "gl_sign_civic_2x1", 4, 6)
    put(st, "sea_win_breeze", 7, 6)
    put(st, "sea_win_breeze", 8, 6)
    put(st, "gl_door_civic_2x1", 1, 7)
    put(st, "gl_win_shop_2x1", 4, 7)
    put(st, "gl_door_loading_2x1", 7, 7)
    buildings.append({
        "id": "m059_sea_customs_immigration",
        "nameKo": "세관·출입국관리소",
        "nameEn": "Customs & Immigration Building",
        "category": "civic",
        "style": "sea_civic_port",
        "interior": "office",
        "width": 10, "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["세관", "출입국관리소", "검역소", "국경", "항만청", "customs", "immigration", "civic"],
        "stamps": st,
    })

    # 19. Urban Waterworks & Utility Center (9x8)
    st = []
    add_deck(st, "sea_deck_metal", 0, 2, 6, 2)
    add_walls(st, "gl_wall_industrial", 0, 4, 6, 4, ground_y=7)
    add_deck(st, "gl_deck_steel", 5, 0, 4, 3)
    add_walls(st, "gl_wall_panelka", 5, 3, 4, 5, ground_y=7)
    # Cooling tower & water tanks grounded on solid decks
    put(st, "gl_prop_cooling_tower_2x2", 6, 0)
    put(st, "sea_prop_water_tank", 1, 2)
    put(st, "sea_prop_water_tank", 2, 2)
    put(st, "gl_prop_hvac", 3, 2)
    put_row(st, "sea_win_breeze", [6, 7], 3)
    put(st, "gl_win_factory_2x1", 1, 4)
    put(st, "gl_sign_civic_2x1", 3, 4)
    put_row(st, "gl_win_casement_lit", [6, 7], 4)
    put(st, "gl_win_factory_2x1", 1, 5)
    put(st, "sea_win_breeze", 3, 5)
    put(st, "sea_win_breeze", 4, 5)
    put_row(st, "sea_win_breeze", [6, 7], 5)
    put_row(st, "gl_win_casement", [1, 2, 3, 4], 6)
    put_row(st, "gl_win_casement_lit", [6, 7], 6)
    put(st, "gl_door_loading_2x1", 1, 7)
    put(st, "sea_win_breeze", 4, 7)
    put(st, "gl_door_apt_1x1", 6, 7)
    put(st, "gl_win_casement", 7, 7)
    buildings.append({
        "id": "m059_sea_waterworks_utility",
        "nameKo": "도시 상수도·전력관리소",
        "nameEn": "Urban Waterworks & Utility Center",
        "category": "civic",
        "style": "sea_urban_utility",
        "interior": "office",
        "width": 9, "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 6, "y": 7, "w": 1, "h": 1},
        ],
        "tags": ["상수도사업소", "정수장", "전력관리소", "변전소", "인프라", "waterworks", "utility", "infrastructure"],
        "stamps": st,
    })

    # 20. Grand Regional Transit & Civic Center (15x11)
    st = []
    add_deck(st, "sea_deck_garden", 0, 4, 15, 2)
    add_walls(st, "sea_wall_conc", 0, 6, 15, 5, ground_y=10)
    add_deck(st, "gl_deck_steel", 3, 0, 9, 3)
    add_walls(st, "gl_wall_glass_dubai", 3, 3, 9, 8, ground_y=10)
    # Rooftop skylights, spire/comms, civic flags & solar arrays on solid roof cells
    put(st, "gl_prop_skylight_2x1", 4, 0)
    put(st, "gl_prop_antenna", 7, 0)
    put(st, "gl_prop_skylight_2x1", 9, 0)
    put(st, "sea_prop_palm_planter_1x1", 4, 1)
    put(st, "sea_prop_sat_dish", 7, 1)
    put(st, "sea_prop_palm_planter_1x1", 10, 1)
    put(st, "m059_prop_civic_flag_2x1", 1, 4)
    put(st, "sea_prop_solar_2x1", 12, 4)
    # Concourse tower curtain wall + tropical sunshades
    put_row(st, "gl_win_ribbon", range(4, 11), 3)
    put(st, "m059_prop_sunshade_2x1", 4, 4)
    put(st, "gl_sign_civic_2x1", 6, 4)
    put(st, "gl_win_ribbon", 8, 4)
    put(st, "m059_prop_sunshade_2x1", 9, 4)
    put_row(st, "gl_win_ribbon", range(4, 11), 5)
    put_row(st, "sea_win_breeze", [1, 2, 12, 13], 6)
    put(st, "m059_prop_sunshade_2x1", 4, 6)
    put(st, "m059_sign_bts_mrt_2x1", 6, 6)
    put(st, "gl_win_ribbon", 8, 6)
    put(st, "m059_prop_sunshade_2x1", 9, 6)
    put_row(st, "sea_win_casement_lit", [1, 2, 12, 13], 7)
    put_row(st, "gl_win_ribbon", range(4, 11), 7)
    put_row(st, "sea_win_casement_lit", [1, 2, 12, 13], 8)
    put(st, "gl_win_shop_2x1", 4, 8)
    put(st, "gl_win_shop_2x1", 6, 8)
    put(st, "gl_win_casement_lit", 8, 8)
    put(st, "gl_win_shop_2x1", 9, 8)
    put(st, "gl_awning_blue_2x1", 1, 9)
    put(st, "gl_awning_teal_2x1", 6, 9)
    put(st, "gl_awning_blue_2x1", 12, 9)
    put(st, "gl_door_terminal_2x1", 1, 10)
    put(st, "sea_win_shop_2x1", 4, 10)
    put(st, "gl_door_civic_2x1", 6, 10)
    put(st, "gl_win_casement_lit", 8, 10)
    put(st, "sea_win_shop_2x1", 9, 10)
    put(st, "gl_door_terminal_2x1", 12, 10)
    buildings.append({
        "id": "m059_sea_grand_civic_transit",
        "nameKo": "동남아 광역 복합환승·시민센터",
        "nameEn": "Grand Regional Transit & Civic Center",
        "category": "transit",
        "style": "sea_modern_landmark",
        "interior": "station",
        "width": 15, "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 2, "h": 1},
            {"x": 12, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["복합환승센터", "시민센터", "광역역사", "컨벤션", "랜드마크", "transit-hub", "civic-center", "landmark"],
        "stamps": st,
    })

    return buildings


def main() -> dict[str, Any]:
    bespoke = build_bespoke_parts()
    print(f"[{PACK_ID}] generated {len(bespoke)} bespoke parts: {', '.join(bespoke)}")
    buildings = build_20_buildings()
    return build_modern_pack(PACK_ID, PACK_CODE, REGION, TITLE, buildings)


if __name__ == "__main__":
    main()
