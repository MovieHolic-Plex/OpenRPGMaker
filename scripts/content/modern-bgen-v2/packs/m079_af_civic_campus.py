"""Pack `m079_af_civic_campus` — African Civic Halls, Universities, Hospitals, Schools & Cultural Centers (20 distinct buildings).

Global Modern 2,000 (`modern_city`) pack for region `af` (`packCode="m079"`).
Generates 6 bespoke `m079_*` 16px modular parts into:
  tiledata/modern-city/global2000/packs/m079_af_civic_campus/parts/
and compiles 20 distinct African civic, educational, medical, emergency, cultural,
religious, and broadcast buildings via `build_modern_pack`.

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

PACK_ID = "m079_af_civic_campus"
PACK_CODE = "m079"
REGION = "af"
TITLE = "아프리카 시청·대학·병원·문화센터 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Pan-African Civic, Campus, Medical & Cultural Parts (`m079_*`)
# ---------------------------------------------------------------------------

def make_m079_sign_panafrican_civic_2x1() -> Image.Image:
    """Pan-African municipal & civic hall signboard with green-gold-red tricolor band & sun crest (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    cr_lo = rc("cream", 2)
    cr_hi = rc("cream", 5)
    gr_dk = rc("green", 1)
    gr_mid = rc("green", 3)
    gr_hi = rc("green", 4)
    yl_lo = rc("yellow", 2)
    yl_mid = rc("yellow", 3)
    yl_hi = rc("yellow", 5)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 4)
    wh = rc("white", 6)

    # Warm stone/cream civic signboard housing
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 3, 30, 13, gr_dk)
    _fill(im, 2, 3, 30, 4, cr_hi)

    # Pan-African tricolor lower accent bar (green / gold / red)
    _fill(im, 2, 12, 11, 13, gr_hi)
    _fill(im, 11, 12, 21, 13, yl_hi)
    _fill(im, 21, 12, 30, 13, rd_mid)

    # Left golden Pan-African rising-star crest badge (x=3..10, y=5..11)
    _fill(im, 4, 5, 9, 11, yl_lo)
    _fill(im, 3, 6, 10, 10, yl_mid)
    _fill(im, 5, 6, 8, 10, yl_hi)
    # Central dark-green star emblem
    _set(im, 6, 6, gr_dk)
    _fill(im, 5, 7, 8, 9, gr_mid)
    _set(im, 6, 9, gr_dk)
    _set(im, 6, 7, rd_hi)

    # Crisp white lettering rhythm ("CIVIC") at x=12..28, y=6..10
    glyphs = [
        [(0, 0), (1, 0), (0, 1), (0, 2), (0, 3), (1, 3)],  # C
        [(0, 0), (0, 1), (0, 2), (0, 3)],  # I
        [(0, 0), (0, 1), (0, 2), (1, 3), (2, 0), (2, 1), (2, 2)],  # V
        [(0, 0), (0, 1), (0, 2), (0, 3)],  # I
        [(0, 0), (1, 0), (0, 1), (0, 2), (0, 3), (1, 3)],  # C
    ]
    gx = 12
    for pts in glyphs:
        w_g = max(dx for dx, _ in pts) + 1
        for dx, dy in pts:
            _set(im, gx + dx, 6 + dy, wh)
        gx += w_g + 1

    # Grounded under-sign cast shadow
    _fill(im, 2, 14, 30, 15, cr_lo)
    return im


def make_m079_sign_hospital_af_2x1() -> Image.Image:
    """African General Hospital & Maternal Clinic white-emerald medical fascia sign (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    gr_out = rc("green", 0)
    gr_lo = rc("green", 2)
    gr_mid = rc("green", 3)
    gr_hi = rc("green", 4)
    rd_lo = rc("red", 2)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 4)
    wh = rc("white", 6)
    cw_lo = rc("coolwhite", 2)
    cw_hi = rc("coolwhite", 5)

    # Clean white & emerald-green clinical frame
    _fill(im, 1, 2, 31, 14, gr_out)
    _fill(im, 2, 3, 30, 13, wh)
    _fill(im, 2, 3, 30, 4, cw_hi)
    _fill(im, 2, 11, 30, 13, gr_mid)
    _fill(im, 2, 11, 30, 12, gr_hi)

    # Bold red medical cross emblem on left (x=3..11, y=4..11)
    _fill(im, 3, 4, 11, 11, cw_hi)
    _fill(im, 6, 4, 8, 11, rd_mid)
    _fill(im, 4, 6, 10, 9, rd_mid)
    _fill(im, 6, 5, 8, 7, rd_hi)
    _set(im, 5, 7, rd_hi)
    _set(im, 9, 8, rd_lo)

    # Emerald hospital lettering block ("HOSP") at x=13..28, y=5..9
    glyphs = [
        [(0, 0), (0, 1), (0, 2), (0, 3), (1, 1), (2, 0), (2, 1), (2, 2), (2, 3)],  # H
        [(0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (2, 2), (0, 3), (1, 3), (2, 3)],  # O
        [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 2), (0, 3), (1, 3), (2, 3)],  # S
        [(0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (0, 3)],  # P
    ]
    for idx, pts in enumerate(glyphs):
        gx = 13 + idx * 4
        for dx, dy in pts:
            _set(im, gx + dx, 5 + dy, gr_lo)

    # White heartbeat pulse accent along lower emerald bar
    _fill(im, 14, 12, 28, 13, wh)
    _set(im, 19, 11, wh)
    _set(im, 22, 11, wh)

    # Under-sign cast shadow
    _fill(im, 2, 14, 30, 15, cw_lo)
    return im


def make_m079_sign_police_fire_2x1() -> Image.Image:
    """African District Police & Emergency Safety royal-navy & gold fascia sign with top beacons (32x16, prop_addon)."""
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

    # Flush red & blue emergency beacons bonded directly onto top housing rim
    _fill(im, 3, 1, 8, 3, rd_lo)
    _fill(im, 4, 1, 7, 2, rd_hi)
    _fill(im, 24, 1, 29, 3, nv_dk)
    _fill(im, 25, 1, 28, 2, bl_hi)

    # Royal navy & gold civic safety signboard housing
    _fill(im, 1, 2, 31, 14, nv_out)
    _fill(im, 2, 3, 30, 13, nv_dk)
    _fill(im, 2, 3, 30, 4, yl_mid)
    _fill(im, 2, 12, 30, 13, rd_lo)

    # Left golden shield crest emblem (x=4..10, y=5..11)
    _fill(im, 4, 5, 10, 9, yl_mid)
    _fill(im, 5, 5, 9, 8, yl_hi)
    _fill(im, 5, 9, 9, 10, yl_lo)
    _fill(im, 6, 10, 8, 11, yl_lo)
    _set(im, 7, 7, bl_mid)

    # White lettering rhythm ("POLICE") at x=12..28, y=6..10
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


def make_m079_door_firebay_af_2x1() -> Image.Image:
    """African Fire Brigade & Ambulance wide crimson-and-sandstone roll-up engine bay door (32x16, door_cavity)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    rd_out = rc("red", 0)
    rd_dk = rc("red", 1)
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

    # Crimson sun-hood lintel canopy (y=0..4)
    _fill(im, 1, 0, 31, 4, rd_out)
    _fill(im, 2, 1, 30, 3, rd_mid)
    _fill(im, 2, 1, 30, 2, rd_hi)
    # Twin amber emergency beacons mounted flush on canopy
    _fill(im, 5, 1, 7, 3, yl_hi)
    _fill(im, 25, 1, 27, 3, yl_hi)

    # Sandstone/cream stucco side jambs + yellow/navy hazard stripes
    _fill(im, 1, 4, 31, 16, st_out)
    _fill(im, 2, 4, 4, 14, cr_mid)
    _fill(im, 2, 4, 3, 14, cr_hi)
    _fill(im, 28, 4, 30, 14, cr_lo)
    for hy in (5, 8, 11):
        _set(im, 3, hy, yl_hi)
        _set(im, 3, hy + 1, nv_dk)
        _set(im, 28, hy, yl_hi)
        _set(im, 28, hy + 1, nv_dk)

    # Wide crimson & steel roll-up sectional engine bay door (x=5..27, y=4..14)
    _fill(im, 5, 4, 27, 14, rd_dk)
    # Upper glazed transom observation windows (y=5..7)
    for gx0 in (7, 13, 19):
        _fill(im, gx0, 5, gx0 + 5, 8, gl_dk)
        _fill(im, gx0 + 1, 5, gx0 + 4, 7, gl_mid)
        _set(im, gx0 + 1, 5, gl_hi)
    # Ribbed horizontal metallic shutter slats (y=8..13)
    for sy in range(8, 14):
        col = st_hi if sy % 2 == 0 else st_mid
        _fill(im, 5, sy, 27, sy + 1, col)
    # Crimson center fire-brigade stripe across shutter
    _fill(im, 5, 10, 27, 12, rd_mid)
    _fill(im, 14, 10, 18, 12, yl_hi)
    # Lower steel kickplate & concrete driveway apron threshold
    _fill(im, 5, 13, 27, 14, st_lo)
    _fill(im, 2, 14, 30, 16, cn_mid)
    _fill(im, 5, 14, 27, 15, st_hi)
    return im


def make_m079_prop_brise_soleil_2x1() -> Image.Image:
    """Tropical Modernist African concrete & terracotta geometric brise-soleil sun-screen facade (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    cn_out = rc("concrete", 0)
    cn_dk = rc("concrete", 1)
    cn_lo = rc("concrete", 2)
    cn_mid = rc("concrete", 4)
    cn_hi = rc("concrete", 5)
    cn_top = rc("concrete", 6)
    gl_dk = rc("glass", 1)
    gl_lo = rc("glass", 2)
    gl_mid = rc("glass", 3)
    rt_mid = rc("rooftile", 4)
    rt_hi = rc("rooftile", 5)

    # Outer projecting sun-hood concrete frame (y=1..14)
    _fill(im, 1, 1, 31, 14, cn_out)
    _fill(im, 2, 2, 30, 13, cn_mid)
    # Top sunlit horizontal concrete overhang lip
    _fill(im, 2, 2, 30, 3, cn_top)
    _fill(im, 2, 3, 30, 4, cn_hi)

    # Deep recessed shaded window bays behind geometric screen
    _fill(im, 3, 4, 29, 12, gl_dk)
    _fill(im, 3, 5, 29, 11, gl_lo)

    # Rhythmic modernist vertical concrete fins + warm terracotta diamond sun-breakers
    for bx in range(3, 29, 4):
        _fill(im, bx, 4, bx + 1, 12, cn_hi)
        _set(im, bx + 1, 5, cn_lo)
        # Warm terracotta/ochre breeze-block diamond accents between fins
        if bx + 3 < 29:
            _set(im, bx + 2, 6, rt_hi)
            _set(im, bx + 1, 7, rt_mid)
            _set(im, bx + 2, 7, rt_hi)
            _set(im, bx + 3, 7, rt_mid)
            _set(im, bx + 2, 8, rt_mid)
            _set(im, bx + 2, 10, gl_mid)

    # Lower sill ledge + crisp cast wall shadow
    _fill(im, 2, 12, 30, 13, cn_hi)
    _fill(im, 2, 13, 30, 14, cn_lo)
    _fill(im, 2, 14, 30, 15, cn_dk)
    return im


def make_m079_prop_panafrican_flag_2x1() -> Image.Image:
    """Grounded twin Pan-African ceremonial rooftop flagpoles on stone plinth (32x16, prop_addon)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    st_hi = rc("stone", 6)
    mt_dk = rc("steel", 1)
    mt_hi = rc("steel", 5)
    yl_lo = rc("yellow", 2)
    yl_mid = rc("yellow", 4)
    yl_hi = rc("yellow", 5)
    gr_mid = rc("green", 3)
    gr_hi = rc("green", 4)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 4)

    # Grounded horizontal sandstone civic plinth linking both masts (y=12..15)
    _fill(im, 2, 12, 30, 16, st_out)
    _fill(im, 3, 13, 29, 15, st_mid)
    _fill(im, 3, 13, 29, 14, st_hi)
    _fill(im, 3, 15, 29, 16, st_lo)

    # Two slender metallic flagpoles with gold finials + waving Pan-African green-gold-red banners
    for mx in (6, 20):
        # Pedestal collar
        _fill(im, mx - 1, 11, mx + 2, 13, st_hi)
        # Mast shaft
        _fill(im, mx, 2, mx + 1, 12, mt_hi)
        _fill(im, mx + 1, 3, mx + 2, 12, mt_dk)
        # Golden ball finial
        _fill(im, mx, 1, mx + 2, 2, yl_hi)
        # Waving Pan-African flag (7px wide, 6px tall, gentle right ripple)
        # Top stripe: green
        _fill(im, mx + 2, 2, mx + 6, 4, gr_hi)
        _fill(im, mx + 6, 3, mx + 9, 5, gr_mid)
        # Middle stripe: gold/yellow
        _fill(im, mx + 2, 4, mx + 6, 6, yl_hi)
        _fill(im, mx + 6, 5, mx + 9, 7, yl_mid)
        # Bottom stripe: red
        _fill(im, mx + 2, 6, mx + 6, 8, rd_hi)
        _fill(im, mx + 6, 7, mx + 9, 9, rd_mid)
        # Subtle outline/fold shadow on flag bottom-right
        _set(im, mx + 5, 4, yl_lo)
        _set(im, mx + 8, 8, st_out)

    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m079_sign_panafrican_civic_2x1": make_m079_sign_panafrican_civic_2x1,
        "m079_sign_hospital_af_2x1": make_m079_sign_hospital_af_2x1,
        "m079_sign_police_fire_2x1": make_m079_sign_police_fire_2x1,
        "m079_door_firebay_af_2x1": make_m079_door_firebay_af_2x1,
        "m079_prop_brise_soleil_2x1": make_m079_prop_brise_soleil_2x1,
        "m079_prop_panafrican_flag_2x1": make_m079_prop_panafrican_flag_2x1,
    }
    written: list[str] = []
    for pid, fn in builders.items():
        save_modern_part(fn(), PARTS_DIR / f"{pid}.png", check_dark0=True)
        written.append(pid)
    return written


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
# 20 Distinct African Civic, University, Hospital, School & Cultural Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Modern Pan-African City Hall (14x10)
    st: list[dict[str, Any]] = []
    add_deck(st, "af_deck_conc", 0, 4, 14, 2)
    add_walls(st, "gl_wall_civic_white", 0, 6, 14, 4, ground_y=9)
    add_deck(st, "af_deck_white", 3, 0, 8, 3)
    add_walls(st, "af_wall_conc", 3, 3, 8, 7, ground_y=9)
    # Grounded rooftop props on solid deck cells
    put(st, "gl_prop_skylight_2x1", 6, 0)
    put(st, "af_prop_hvac", 4, 1)
    put(st, "af_prop_sat_dish", 9, 1)
    put(st, "m079_prop_panafrican_flag_2x1", 1, 4)
    put(st, "af_prop_solar_2x1", 11, 4)
    # Council tower facade with brise-soleil & Pan-African civic emblem
    put_row(st, "gl_win_ribbon", [4, 5, 6, 7, 8, 9], 3)
    put(st, "m079_prop_brise_soleil_2x1", 4, 4)
    put(st, "m079_sign_panafrican_civic_2x1", 6, 4)
    put(st, "m079_prop_brise_soleil_2x1", 8, 4)
    put_row(st, "gl_win_ribbon", [4, 5, 6, 7, 8, 9], 5)
    put_row(st, "af_win_louver", [1, 2, 11, 12], 6)
    put(st, "m079_prop_brise_soleil_2x1", 4, 6)
    put(st, "gl_sign_civic_2x1", 6, 6)
    put(st, "m079_prop_brise_soleil_2x1", 8, 6)
    put_row(st, "af_win_casement_lit", [1, 2, 11, 12], 7)
    put_row(st, "gl_win_ribbon", [4, 5, 6, 7, 8, 9], 7)
    put_row(st, "af_win_breeze", [1, 2, 11, 12], 8)
    put(st, "af_awning_teal_2x1", 6, 8)
    put(st, "af_door_glass_2x1", 1, 9)
    put(st, "af_win_shop_2x1", 4, 9)
    put(st, "gl_door_civic_2x1", 6, 9)
    put(st, "af_win_shop_2x1", 8, 9)
    put(st, "af_door_glass_2x1", 11, 9)
    buildings.append({
        "id": "m079_af_city_hall",
        "nameKo": "범아프리카 현대 시청사",
        "nameEn": "Modern Pan-African City Hall",
        "category": "civic",
        "style": "af_modern_civic",
        "interior": "civic",
        "width": 14, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 6, "y": 9, "w": 2, "h": 1},
            {"x": 11, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["시청", "시청사", "범아프리카", "관공서", "행정청", "city-hall", "municipal", "pan-african"],
        "stamps": st,
    })

    # 2. Neoclassical Municipal Courthouse (12x9)
    st = []
    add_sloped_roof(st, "af_roof_terra", 0, 3, 12, 2)
    add_walls(st, "gl_wall_sandstone", 0, 5, 12, 4, ground_y=8)
    add_deck(st, "af_deck_ochre", 3, 0, 6, 3)
    add_walls(st, "gl_wall_sandstone", 3, 3, 6, 6, ground_y=8)
    # Central classical dome + rooftop ceremonial flags
    put(st, "gl_prop_dome_2x2", 5, 0)
    put(st, "af_prop_crenel_2x1", 3, 2)
    put(st, "af_prop_crenel_2x1", 7, 2)
    # Classical arched windows & courthouse signage
    put_row(st, "gl_win_arched", [4, 5, 6, 7], 3)
    put(st, "af_win_arch_maghreb", 4, 4)
    put(st, "m079_sign_panafrican_civic_2x1", 5, 4)
    put(st, "af_win_arch_maghreb", 7, 4)
    put_row(st, "gl_win_arched", [1, 2, 4, 5, 6, 7, 9, 10], 5)
    put_row(st, "af_win_arch_maghreb", [1, 2, 9, 10], 6)
    put(st, "gl_win_arched", 4, 6)
    put(st, "gl_sign_civic_2x1", 5, 6)
    put(st, "gl_win_arched", 7, 6)
    put_row(st, "af_win_casement_lit", [1, 2, 4, 7, 9, 10], 7)
    put(st, "af_awning_red_2x1", 5, 7)
    put(st, "af_door_arch_1x1", 1, 8)
    put(st, "af_win_casement", 2, 8)
    put(st, "gl_door_civic_2x1", 5, 8)
    put(st, "af_win_casement", 9, 8)
    put(st, "af_door_arch_1x1", 10, 8)
    buildings.append({
        "id": "m079_af_courthouse",
        "nameKo": "신고전 시립 법원청사",
        "nameEn": "Neoclassical Municipal Courthouse",
        "category": "civic",
        "style": "af_neoclassical_civic",
        "interior": "court",
        "width": 12, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 1, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 10, "y": 8, "w": 1, "h": 1},
        ],
        "tags": ["법원", "지방법원", "신고전", "사법청", "관공서", "courthouse", "neoclassical", "justice"],
        "stamps": st,
    })

    # 3. Shaded-Arcade University Science Hall (14x9)
    st = []
    add_deck(st, "af_deck_conc", 0, 2, 14, 2)
    add_walls(st, "af_wall_white", 0, 4, 14, 5, ground_y=8)
    add_deck(st, "gl_deck_steel", 4, 0, 6, 2)
    add_walls(st, "af_wall_conc", 4, 2, 6, 3, ground_y=8)
    # Grounded lab rooftop equipment
    put(st, "gl_prop_skylight_2x1", 5, 0)
    put(st, "af_prop_hvac", 8, 0)
    put(st, "af_prop_solar_2x1", 1, 2)
    put(st, "af_prop_sat_dish", 3, 2)
    put(st, "af_prop_solar_2x1", 11, 2)
    # Upper lab clerestory & deep modernist brise-soleil arcade
    put_row(st, "gl_win_ribbon", [5, 6, 7, 8], 2)
    put(st, "m079_prop_brise_soleil_2x1", 5, 3)
    put(st, "m079_prop_brise_soleil_2x1", 7, 3)
    put(st, "m079_prop_brise_soleil_2x1", 1, 4)
    put(st, "af_win_breeze", 3, 4)
    put(st, "gl_win_ribbon", 5, 4)
    put(st, "gl_sign_civic_2x1", 6, 4)
    put(st, "gl_win_ribbon", 8, 4)
    put(st, "af_win_breeze", 10, 4)
    put(st, "m079_prop_brise_soleil_2x1", 11, 4)
    put_row(st, "af_win_louver", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], 5)
    put(st, "m079_prop_brise_soleil_2x1", 1, 6)
    put_row(st, "gl_win_ribbon", [4, 5, 6, 7, 8, 9], 6)
    put(st, "m079_prop_brise_soleil_2x1", 11, 6)
    put(st, "af_awning_teal_2x1", 1, 7)
    put(st, "af_awning_yellow_2x1", 6, 7)
    put(st, "af_awning_teal_2x1", 11, 7)
    put(st, "af_door_glass_2x1", 1, 8)
    put(st, "af_win_shop_2x1", 4, 8)
    put(st, "gl_door_civic_2x1", 6, 8)
    put(st, "af_win_shop_2x1", 8, 8)
    put(st, "af_door_glass_2x1", 11, 8)
    buildings.append({
        "id": "m079_af_univ_science_hall",
        "nameKo": "아케이드 대학 자연과학관",
        "nameEn": "Shaded-Arcade University Science Hall",
        "category": "education",
        "style": "af_tropical_modernist",
        "interior": "lab",
        "width": 14, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
            {"x": 11, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["대학교", "과학관", "연구동", "차양아케이드", "모더니즘", "university", "science-hall", "arcade"],
        "stamps": st,
    })

    # 4. University Central Library (13x9)
    st = []
    add_deck(st, "af_deck_ochre", 0, 3, 13, 2)
    add_walls(st, "af_wall_adobe", 0, 5, 13, 4, ground_y=8)
    add_deck(st, "af_deck_white", 3, 0, 7, 3)
    add_walls(st, "gl_wall_sandstone", 3, 3, 7, 6, ground_y=8)
    # Twin reading skylights + rooftop solar on solid decks
    put(st, "gl_prop_skylight_2x1", 4, 0)
    put(st, "gl_prop_skylight_2x1", 7, 0)
    put(st, "af_prop_hvac", 6, 1)
    put(st, "af_prop_solar_2x1", 1, 3)
    put(st, "m079_prop_panafrican_flag_2x1", 10, 3)
    # Brise-soleil & arched reading hall windows
    put(st, "m079_prop_brise_soleil_2x1", 4, 3)
    put(st, "m079_prop_brise_soleil_2x1", 7, 3)
    put_row(st, "af_win_arch_maghreb", [4, 5, 6, 7, 8], 4)
    put_row(st, "af_win_breeze", [1, 2, 10, 11], 5)
    put(st, "af_win_arch_maghreb", 4, 5)
    put(st, "gl_sign_civic_2x1", 5, 5)
    put(st, "af_win_arch_maghreb", 8, 5)
    put_row(st, "af_win_casement_lit", [1, 2, 10, 11], 6)
    put(st, "m079_prop_brise_soleil_2x1", 4, 6)
    put(st, "m079_prop_brise_soleil_2x1", 7, 6)
    put_row(st, "af_win_louver", [1, 2, 4, 8, 10, 11], 7)
    put(st, "af_awning_teal_2x1", 5, 7)
    put(st, "af_win_shop_2x1", 1, 8)
    put(st, "af_door_glass_2x1", 5, 8)
    put(st, "af_win_casement_lit", 8, 8)
    put(st, "gl_door_civic_2x1", 10, 8)
    buildings.append({
        "id": "m079_af_univ_library",
        "nameKo": "대학교 중앙도서관",
        "nameEn": "University Central Library",
        "category": "education",
        "style": "af_modern_campus",
        "interior": "library",
        "width": 13, "height": 9,
        "doorEvents": [
            {"x": 5, "y": 8, "w": 2, "h": 1},
            {"x": 10, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["대학도서관", "중앙도서관", "캠퍼스", "열람실", "university-library", "campus", "education"],
        "stamps": st,
    })

    # 5. Brick-and-Concrete High School Wing (12x7)
    st = []
    add_sloped_roof(st, "af_roof_tin_rust", 0, 1, 12, 2)
    add_walls(st, "af_wall_bokaap_orange", 0, 3, 12, 4, ground_y=6)
    add_deck(st, "af_deck_conc", 4, 0, 4, 2)
    add_walls(st, "af_wall_conc", 4, 2, 4, 5, ground_y=6)
    # Rooftop water tank & school flag on solid central concrete block
    put(st, "af_prop_water_tank", 5, 0)
    put(st, "af_prop_sat_dish", 6, 0)
    put(st, "af_win_breeze", 5, 2)
    put(st, "af_win_breeze", 6, 2)
    # Long classroom rows with louvered ventilation windows
    put_row(st, "af_win_louver", [1, 2, 3, 8, 9, 10], 3)
    put(st, "gl_sign_civic_2x1", 5, 3)
    put_row(st, "af_win_casement_lit", [1, 2, 3, 5, 6, 8, 9, 10], 4)
    put(st, "af_awning_yellow_2x1", 1, 5)
    put(st, "af_awning_teal_2x1", 5, 5)
    put(st, "af_awning_yellow_2x1", 9, 5)
    put(st, "af_door_shutter_2x1", 1, 6)
    put(st, "af_door_glass_2x1", 5, 6)
    put(st, "af_door_shutter_2x1", 9, 6)
    buildings.append({
        "id": "m079_af_high_school",
        "nameKo": "벽돌·콘크리트 고등학교 교사동",
        "nameEn": "Brick-and-Concrete High School Wing",
        "category": "education",
        "style": "af_school_brick",
        "interior": "school",
        "width": 12, "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 5, "y": 6, "w": 2, "h": 1},
            {"x": 9, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["고등학교", "학교", "교사동", "벽돌학교", "교육", "high-school", "school", "classroom"],
        "stamps": st,
    })

    # 6. Solar-Roof Rural Community School (10x6)
    st = []
    add_sloped_roof(st, "af_roof_tin_blue", 0, 0, 6, 2)
    add_walls(st, "af_wall_adobe", 0, 2, 6, 4, ground_y=5)
    add_deck(st, "af_deck_ochre", 5, 1, 5, 2)
    add_walls(st, "af_wall_white", 5, 3, 5, 3, ground_y=5)
    # Solar power array & rainwater storage tank on solid ochre deck
    put(st, "af_prop_solar_2x1", 6, 1)
    put(st, "af_prop_water_tank", 8, 1)
    # Bright rural school windows & sun awnings
    put_row(st, "af_win_breeze", [1, 2, 3, 4], 2)
    put_row(st, "af_win_louver", [1, 2, 3, 4, 6, 7, 8], 3)
    put(st, "af_awning_yellow_2x1", 1, 4)
    put(st, "af_awning_teal_2x1", 6, 4)
    put(st, "af_door_carved_2x1", 1, 5)
    put(st, "af_win_casement_lit", 4, 5)
    put(st, "af_door_arch_1x1", 6, 5)
    put(st, "af_win_casement_lit", 8, 5)
    buildings.append({
        "id": "m079_af_rural_solar_school",
        "nameKo": "태양광 농촌 지역학교",
        "nameEn": "Solar-Roof Rural Community School",
        "category": "education",
        "style": "af_rural_solar_school",
        "interior": "school",
        "width": 10, "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 2, "h": 1},
            {"x": 6, "y": 5, "w": 1, "h": 1},
        ],
        "tags": ["농촌학교", "태양광학교", "초등학교", "지역학교", "커뮤니티스쿨", "rural-school", "solar-school", "community"],
        "stamps": st,
    })

    # 7. Metropolitan General Hospital with Helipad (15x11)
    st = []
    add_deck(st, "gl_deck_conc", 0, 4, 15, 2)
    add_walls(st, "af_wall_conc", 0, 6, 15, 5, ground_y=10)
    add_deck(st, "af_deck_white", 3, 0, 9, 4)
    add_walls(st, "gl_wall_civic_white", 3, 4, 9, 7, ground_y=10)
    # Grounded 3x3 helipad on central 9x4 hospital roof deck + wing solar & hvac
    put(st, "gl_prop_helipad_3x3", 6, 0)
    put(st, "af_prop_hvac", 4, 1)
    put(st, "af_prop_sat_dish", 10, 1)
    put(st, "af_prop_solar_2x1", 1, 4)
    put(st, "af_prop_water_tank", 12, 4)
    put(st, "af_prop_hvac", 13, 4)
    # Clinical ward windows & medical fascia signage
    put_row(st, "gl_win_ribbon", [4, 5, 6, 7, 8, 9, 10], 4)
    put_row(st, "af_win_casement_lit", [4, 5, 9, 10], 5)
    put(st, "m079_sign_hospital_af_2x1", 6, 5)
    put(st, "gl_sign_hospital_1x1", 8, 5)
    put_row(st, "af_win_louver", [1, 2, 12, 13], 6)
    put_row(st, "gl_win_ribbon", [4, 5, 6, 7, 8, 9, 10], 6)
    put_row(st, "af_win_casement_lit", [1, 2, 4, 5, 6, 7, 8, 9, 10, 12, 13], 7)
    put(st, "m079_prop_brise_soleil_2x1", 1, 8)
    put_row(st, "gl_win_ribbon", [4, 5, 6, 7, 8, 9, 10], 8)
    put(st, "m079_prop_brise_soleil_2x1", 12, 8)
    put(st, "gl_awning_red_2x1", 1, 9)
    put(st, "af_awning_teal_2x1", 6, 9)
    put(st, "gl_awning_blue_2x1", 12, 9)
    put(st, "m079_door_firebay_af_2x1", 1, 10)
    put(st, "af_win_shop_2x1", 4, 10)
    put(st, "af_door_glass_2x1", 6, 10)
    put(st, "af_win_shop_2x1", 9, 10)
    put(st, "gl_door_terminal_2x1", 12, 10)
    buildings.append({
        "id": "m079_af_general_hospital",
        "nameKo": "대도시 종합병원 (헬리패드)",
        "nameEn": "Metropolitan General Hospital with Helipad",
        "category": "medical",
        "style": "af_modern_hospital",
        "interior": "hospital",
        "width": 15, "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 6, "y": 10, "w": 2, "h": 1},
            {"x": 12, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["종합병원", "병원", "응급실", "헬리패드", "의료센터", "hospital", "helipad", "medical"],
        "stamps": st,
    })

    # 8. Community Maternal & Health Clinic (9x7)
    st = []
    add_sloped_roof(st, "af_roof_terra", 0, 0, 6, 2)
    add_walls(st, "af_wall_white", 0, 2, 6, 5, ground_y=6)
    add_deck(st, "af_deck_white", 5, 1, 4, 2)
    add_walls(st, "af_wall_bokaap_teal", 5, 3, 4, 4, ground_y=6)
    # Solar array on side clinic terrace
    put(st, "af_prop_solar_2x1", 6, 1)
    # Clean medical signage & breezy windows
    put(st, "af_win_louver", 1, 2)
    put(st, "m079_sign_hospital_af_2x1", 2, 2)
    put(st, "af_win_louver", 4, 2)
    put_row(st, "af_win_casement_lit", [1, 2, 3, 4], 3)
    put(st, "gl_sign_hospital_1x1", 6, 3)
    put(st, "af_win_breeze", 7, 3)
    put_row(st, "af_win_louver", [1, 2, 3, 4, 6, 7], 4)
    put(st, "af_awning_teal_2x1", 2, 5)
    put(st, "af_awning_yellow_2x1", 6, 5)
    put(st, "af_win_casement", 1, 6)
    put(st, "af_door_glass_2x1", 2, 6)
    put(st, "af_door_arch_1x1", 6, 6)
    put(st, "af_win_casement_lit", 7, 6)
    buildings.append({
        "id": "m079_af_maternal_clinic",
        "nameKo": "지역 모자보건·진료소",
        "nameEn": "Community Maternal & Health Clinic",
        "category": "medical",
        "style": "af_community_clinic",
        "interior": "clinic",
        "width": 9, "height": 7,
        "doorEvents": [
            {"x": 2, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 1, "h": 1},
        ],
        "tags": ["보건소", "산부인과", "모자보건", "클리닉", "진료소", "clinic", "maternal-health", "medical"],
        "stamps": st,
    })

    # 9. Neighborhood Pharmacy & Lab (6x6)
    st = []
    add_deck(st, "af_deck_white", 0, 0, 6, 2)
    add_walls(st, "af_wall_bokaap_teal", 0, 2, 6, 4, ground_y=5)
    # Compact rooftop utilities
    put(st, "af_prop_water_tank", 1, 0)
    put(st, "af_prop_hvac", 3, 0)
    put(st, "af_prop_sat_dish", 4, 0)
    # Pharmacy facade
    put(st, "gl_sign_hospital_1x1", 1, 2)
    put(st, "m079_sign_hospital_af_2x1", 2, 2)
    put(st, "af_win_breeze", 4, 2)
    put_row(st, "af_win_casement_lit", [1, 2, 3, 4], 3)
    put(st, "af_awning_teal_2x1", 1, 4)
    put(st, "af_awning_yellow_2x1", 3, 4)
    put(st, "af_door_glass_2x1", 1, 5)
    put(st, "af_win_shop_2x1", 3, 5)
    buildings.append({
        "id": "m079_af_pharmacy_lab",
        "nameKo": "동네 약국·임상검사소",
        "nameEn": "Neighborhood Pharmacy & Lab",
        "category": "medical",
        "style": "af_neighborhood_pharmacy",
        "interior": "clinic",
        "width": 6, "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["약국", "임상검사소", "진단랩", "의원", "pharmacy", "lab", "clinic"],
        "stamps": st,
    })

    # 10. District Police Station (10x8)
    st = []
    add_deck(st, "af_deck_conc", 0, 2, 10, 2)
    add_walls(st, "af_wall_conc", 0, 4, 10, 4, ground_y=7)
    add_deck(st, "gl_deck_steel", 3, 0, 4, 2)
    add_walls(st, "gl_wall_sandstone", 3, 2, 4, 2, ground_y=7)
    # Comms mast, dish & Pan-African flag strictly on solid roof decks
    put(st, "af_prop_antenna", 4, 0)
    put(st, "af_prop_sat_dish", 5, 0)
    put(st, "m079_prop_panafrican_flag_2x1", 1, 2)
    put(st, "af_prop_hvac", 8, 2)
    # Precinct facade
    put_row(st, "af_win_breeze", [4, 5], 2)
    put(st, "m079_sign_police_fire_2x1", 4, 3)
    put_row(st, "gl_win_casement_lit", [1, 2, 3, 4, 5, 6, 7, 8], 4)
    put_row(st, "af_win_louver", [1, 2, 7, 8], 5)
    put(st, "gl_sign_civic_2x1", 4, 5)
    put(st, "gl_awning_blue_2x1", 4, 6)
    put(st, "af_win_breeze", 1, 6)
    put(st, "af_win_breeze", 2, 6)
    put(st, "af_win_breeze", 7, 6)
    put(st, "af_win_breeze", 8, 6)
    put(st, "af_door_shutter_2x1", 1, 7)
    put(st, "gl_door_civic_2x1", 4, 7)
    put(st, "af_win_shop_2x1", 7, 7)
    buildings.append({
        "id": "m079_af_police_station",
        "nameKo": "지구대·지역 경찰서",
        "nameEn": "District Police Station",
        "category": "civic",
        "style": "af_civic_safety",
        "interior": "police_station",
        "width": 10, "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 4, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["경찰서", "지구대", "치안센터", "관공서", "police", "police-station", "safety"],
        "stamps": st,
    })

    # 11. Municipal Fire Brigade Station (11x8)
    st = []
    add_sloped_roof(st, "af_roof_tin_rust", 0, 2, 8, 2)
    add_walls(st, "af_wall_white", 0, 4, 8, 4, ground_y=7)
    add_deck(st, "af_deck_conc", 7, 0, 4, 2)
    add_walls(st, "af_wall_bokaap_orange", 7, 2, 4, 6, ground_y=7)
    # Hose-drying watchtower antenna & tank
    put(st, "af_prop_antenna", 8, 0)
    put(st, "af_prop_water_tank", 9, 0)
    # Watchtower & firehouse facade
    put_row(st, "af_win_breeze", [8, 9], 2)
    put_row(st, "af_win_casement_lit", [8, 9], 3)
    put(st, "af_win_louver", 1, 4)
    put(st, "gl_sign_civic_2x1", 3, 4)
    put(st, "af_win_louver", 5, 4)
    put_row(st, "af_win_louver", [8, 9], 4)
    put_row(st, "af_win_casement_lit", [1, 2, 3, 4, 5, 6, 8, 9], 5)
    put(st, "af_awning_red_2x1", 1, 6)
    put(st, "af_awning_red_2x1", 4, 6)
    put(st, "af_awning_yellow_2x1", 8, 6)
    # Twin crimson fire engine bays + crew entrance
    put(st, "m079_door_firebay_af_2x1", 1, 7)
    put(st, "m079_door_firebay_af_2x1", 4, 7)
    put(st, "gl_door_apt_1x1", 8, 7)
    put(st, "af_win_casement", 9, 7)
    buildings.append({
        "id": "m079_af_fire_station",
        "nameKo": "시립 소방서·구조대",
        "nameEn": "Municipal Fire Brigade Station",
        "category": "civic",
        "style": "af_fire_brigade",
        "interior": "fire_station",
        "width": 11, "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 4, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 1, "h": 1},
        ],
        "tags": ["소방서", "소방대", "119", "구조대", "안전센터", "fire-station", "fire-brigade", "emergency"],
        "stamps": st,
    })

    # 12. Central Post & Telecom Office (10x8)
    st = []
    add_deck(st, "gl_deck_conc", 0, 2, 10, 2)
    add_walls(st, "gl_wall_civic_white", 0, 4, 10, 4, ground_y=7)
    add_deck(st, "gl_deck_steel", 3, 0, 4, 2)
    add_walls(st, "af_wall_bokaap_orange", 3, 2, 4, 2, ground_y=7)
    # Telecom antennas & dishes on solid steel & concrete decks
    put(st, "gl_prop_antenna", 4, 0)
    put(st, "gl_prop_sat_dish", 5, 0)
    put(st, "af_prop_sat_dish", 1, 2)
    put(st, "af_prop_antenna", 8, 2)
    # Post & telecom modernist facade
    put_row(st, "gl_win_ribbon", [4, 5], 2)
    put(st, "m079_sign_panafrican_civic_2x1", 4, 3)
    put(st, "m079_prop_brise_soleil_2x1", 1, 4)
    put_row(st, "gl_win_ribbon", [4, 5], 4)
    put(st, "m079_prop_brise_soleil_2x1", 7, 4)
    put_row(st, "af_win_casement_lit", [1, 2, 4, 5, 7, 8], 5)
    put(st, "af_awning_yellow_2x1", 1, 6)
    put(st, "gl_sign_civic_2x1", 4, 6)
    put(st, "af_awning_yellow_2x1", 7, 6)
    put(st, "af_door_glass_2x1", 1, 7)
    put(st, "af_win_shop_2x1", 4, 7)
    put(st, "gl_door_loading_2x1", 7, 7)
    buildings.append({
        "id": "m079_af_post_telecom",
        "nameKo": "중앙 우체국·통신국",
        "nameEn": "Central Post & Telecom Office",
        "category": "civic",
        "style": "af_post_telecom",
        "interior": "post_office",
        "width": 10, "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 2, "h": 1},
            {"x": 7, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["우체국", "통신국", "전화국", "우정청", "관공서", "post-office", "telecom", "civic"],
        "stamps": st,
    })

    # 13. National Museum of Art & History (14x9)
    st = []
    add_deck(st, "af_deck_ochre", 0, 3, 14, 2)
    add_walls(st, "af_wall_adobe", 0, 5, 14, 4, ground_y=8)
    add_deck(st, "gl_deck_sand", 3, 0, 8, 3)
    add_walls(st, "gl_wall_sandstone", 3, 3, 8, 6, ground_y=8)
    # Central museum dome, gallery skylights & Sahelian parapet crenellations
    put(st, "af_prop_dome_2x2", 6, 0)
    put(st, "gl_prop_skylight_2x1", 4, 1)
    put(st, "gl_prop_skylight_2x1", 8, 1)
    put(st, "af_prop_crenel_2x1", 1, 3)
    put(st, "m079_prop_panafrican_flag_2x1", 11, 3)
    # Monumental heritage facade
    put_row(st, "af_win_arch_maghreb", [4, 5, 6, 7, 8, 9], 3)
    put(st, "gl_win_mashrabiya", 4, 4)
    put(st, "m079_sign_panafrican_civic_2x1", 6, 4)
    put(st, "gl_win_mashrabiya", 9, 4)
    put_row(st, "af_win_arch_maghreb", [1, 2, 11, 12], 5)
    put(st, "m079_prop_brise_soleil_2x1", 4, 5)
    put(st, "m079_prop_brise_soleil_2x1", 8, 5)
    put_row(st, "gl_win_mashrabiya", [1, 2, 4, 5, 8, 9, 11, 12], 6)
    put(st, "gl_sign_civic_2x1", 6, 6)
    put_row(st, "af_win_breeze", [1, 2, 11, 12], 7)
    put(st, "af_awning_red_2x1", 6, 7)
    put(st, "af_door_glass_2x1", 1, 8)
    put(st, "af_win_shop_2x1", 4, 8)
    put(st, "af_door_carved_2x1", 6, 8)
    put(st, "af_win_shop_2x1", 8, 8)
    put(st, "af_door_glass_2x1", 11, 8)
    buildings.append({
        "id": "m079_af_national_museum",
        "nameKo": "국립 예술·역사 박물관",
        "nameEn": "National Museum of Art & History",
        "category": "culture",
        "style": "af_heritage_museum",
        "interior": "museum",
        "width": 14, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
            {"x": 11, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["박물관", "국립박물관", "미술관", "역사관", "문화유산", "museum", "art-history", "culture"],
        "stamps": st,
    })

    # 14. Contemporary African Cultural Center (13x9)
    st = []
    add_sloped_roof(st, "gl_roof_teal", 0, 2, 5, 2)
    add_walls(st, "af_wall_bokaap_teal", 0, 4, 5, 5, ground_y=8)
    add_deck(st, "af_deck_ochre", 4, 0, 6, 3)
    add_walls(st, "af_wall_bokaap_orange", 4, 3, 6, 6, ground_y=8)
    add_deck(st, "af_deck_conc", 9, 2, 4, 2)
    add_walls(st, "af_wall_glass", 9, 4, 4, 5, ground_y=8)
    # Rooftop skylights & solar on central gallery and glass studio wing
    put(st, "gl_prop_skylight_2x1", 5, 0)
    put(st, "gl_prop_skylight_2x1", 7, 0)
    put(st, "af_prop_solar_2x1", 10, 2)
    # Contemporary colorful African cultural facade
    put(st, "m079_prop_brise_soleil_2x1", 5, 3)
    put(st, "m079_prop_brise_soleil_2x1", 7, 3)
    put_row(st, "af_win_breeze", [1, 2, 3], 4)
    put(st, "m079_sign_panafrican_civic_2x1", 6, 4)
    put_row(st, "gl_win_ribbon", [10, 11], 4)
    put_row(st, "af_win_casement_lit", [1, 2, 3], 5)
    put_row(st, "af_win_arch_maghreb", [5, 6, 7, 8], 5)
    put_row(st, "gl_win_ribbon", [10, 11], 5)
    put(st, "m079_prop_brise_soleil_2x1", 1, 6)
    put(st, "m079_prop_brise_soleil_2x1", 5, 6)
    put(st, "m079_prop_brise_soleil_2x1", 7, 6)
    put_row(st, "gl_win_ribbon", [10, 11], 6)
    put(st, "af_awning_yellow_2x1", 1, 7)
    put(st, "af_awning_red_2x1", 6, 7)
    put(st, "af_awning_teal_2x1", 10, 7)
    put(st, "af_door_carved_2x1", 1, 8)
    put(st, "gl_door_terminal_2x1", 6, 8)
    put(st, "af_door_glass_2x1", 10, 8)
    buildings.append({
        "id": "m079_af_cultural_center",
        "nameKo": "현대 아프리카 문화예술센터",
        "nameEn": "Contemporary African Cultural Center",
        "category": "culture",
        "style": "af_contemporary_culture",
        "interior": "gallery",
        "width": 13, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 2, "h": 1},
            {"x": 10, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["문화센터", "예술센터", "공연장", "갤러리", "현대건축", "cultural-center", "contemporary", "arts"],
        "stamps": st,
    })

    # 15. Domed Urban Community Mosque / Hall (12x10)
    st = []
    add_deck(st, "af_deck_white", 0, 3, 12, 2)
    add_walls(st, "af_wall_white", 0, 5, 12, 5, ground_y=9)
    add_deck(st, "af_deck_white", 3, 0, 6, 3)
    add_walls(st, "af_wall_white", 3, 3, 6, 7, ground_y=9)
    # Centered prayer dome + whitewashed crenellated parapet accents
    put(st, "af_prop_dome_2x2", 5, 0)
    put(st, "af_prop_crenel_2x1", 1, 3)
    put(st, "af_prop_crenel_2x1", 9, 3)
    # Arched Maghreb & Mashrabiya lattice windows
    put_row(st, "af_win_arch_maghreb", [4, 5, 6, 7], 3)
    put_row(st, "gl_win_mashrabiya", [4, 5, 6, 7], 4)
    put_row(st, "af_win_arch_maghreb", [1, 2, 4, 5, 6, 7, 9, 10], 5)
    put_row(st, "gl_win_mashrabiya", [1, 2, 9, 10], 6)
    put_row(st, "af_win_arch_maghreb", [4, 5, 6, 7], 6)
    put_row(st, "af_win_breeze", [1, 2, 4, 5, 6, 7, 9, 10], 7)
    put(st, "af_awning_teal_2x1", 5, 8)
    put(st, "af_door_arch_1x1", 1, 9)
    put(st, "af_win_arch_maghreb", 2, 9)
    put(st, "af_win_arch_maghreb", 4, 9)
    put(st, "af_door_carved_2x1", 5, 9)
    put(st, "af_win_arch_maghreb", 7, 9)
    put(st, "af_win_arch_maghreb", 9, 9)
    put(st, "af_door_arch_1x1", 10, 9)
    buildings.append({
        "id": "m079_af_community_mosque",
        "nameKo": "도심 돔 모스크·커뮤니티홀",
        "nameEn": "Domed Urban Community Mosque & Hall",
        "category": "culture",
        "style": "af_urban_mosque",
        "interior": "temple",
        "width": 12, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 1, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
            {"x": 10, "y": 9, "w": 1, "h": 1},
        ],
        "tags": ["모스크", "이슬람사원", "돔", "예배당", "커뮤니티홀", "mosque", "dome", "community-hall"],
        "stamps": st,
    })

    # 16. Neighborhood Stone-and-Brick Parish Church (10x9)
    st = []
    add_sloped_roof(st, "af_roof_terra", 0, 3, 10, 2)
    add_walls(st, "gl_wall_sandstone", 0, 5, 10, 4, ground_y=8)
    add_sloped_roof(st, "gl_roof_terra", 3, 0, 4, 2)
    add_walls(st, "af_wall_adobe", 3, 2, 4, 7, ground_y=8)
    # Centered bell tower arched louvers & stained/arched nave windows
    put_row(st, "gl_win_arched", [4, 5], 2)
    put_row(st, "af_win_breeze", [4, 5], 3)
    put_row(st, "gl_win_arched", [4, 5], 4)
    put_row(st, "gl_win_arched", [1, 2, 4, 5, 7, 8], 5)
    put_row(st, "af_win_casement_lit", [1, 2, 7, 8], 6)
    put_row(st, "af_win_arch_maghreb", [4, 5], 6)
    put(st, "af_win_breeze", 1, 7)
    put(st, "af_awning_red_2x1", 4, 7)
    put(st, "af_win_breeze", 8, 7)
    put(st, "af_win_casement", 1, 8)
    put(st, "af_door_carved_2x1", 4, 8)
    put(st, "af_win_casement", 8, 8)
    buildings.append({
        "id": "m079_af_parish_church",
        "nameKo": "석조·벽돌 교구 성당",
        "nameEn": "Neighborhood Stone-and-Brick Parish Church",
        "category": "culture",
        "style": "af_parish_church",
        "interior": "temple",
        "width": 10, "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["성당", "교회", "교구성당", "종탑", "예배당", "church", "parish", "chapel"],
        "stamps": st,
    })

    # 17. Youth Sports & Football Clubhouse (11x7)
    st = []
    add_sloped_roof(st, "af_roof_tin_blue", 0, 0, 7, 2)
    add_walls(st, "af_wall_bokaap_teal", 0, 2, 7, 5, ground_y=6)
    add_deck(st, "af_deck_conc", 6, 1, 5, 2)
    add_walls(st, "af_wall_white", 6, 3, 5, 4, ground_y=6)
    # Viewing terrace solar, water tank & flags
    put(st, "m079_prop_panafrican_flag_2x1", 7, 1)
    put(st, "af_prop_water_tank", 9, 1)
    # Clubhouse facade
    put(st, "af_win_breeze", 1, 2)
    put(st, "m079_sign_panafrican_civic_2x1", 2, 2)
    put(st, "af_win_breeze", 4, 2)
    put_row(st, "af_win_louver", [1, 2, 3, 4, 7, 8, 9], 3)
    put_row(st, "af_win_casement_lit", [1, 2, 3, 4, 7, 8, 9], 4)
    put(st, "af_awning_yellow_2x1", 1, 5)
    put(st, "af_awning_red_2x1", 4, 5)
    put(st, "af_awning_teal_2x1", 8, 5)
    put(st, "af_door_glass_2x1", 1, 6)
    put(st, "af_win_shop_2x1", 4, 6)
    put(st, "af_door_shutter_2x1", 8, 6)
    buildings.append({
        "id": "m079_af_sports_clubhouse",
        "nameKo": "청소년 축구·스포츠 클럽하우스",
        "nameEn": "Youth Sports & Football Clubhouse",
        "category": "entertainment",
        "style": "af_youth_clubhouse",
        "interior": "gym",
        "width": 11, "height": 7,
        "doorEvents": [
            {"x": 1, "y": 6, "w": 2, "h": 1},
            {"x": 8, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["축구클럽", "청소년체육관", "스포츠센터", "클럽하우스", "football", "sports-club", "youth-center"],
        "stamps": st,
    })

    # 18. Public Library & Digital Hub (10x7)
    st = []
    add_deck(st, "af_deck_conc", 0, 0, 10, 2)
    add_walls(st, "af_wall_white", 0, 2, 10, 5, ground_y=6)
    # Rooftop skylight, solar & satellite connectivity
    put(st, "af_prop_solar_2x1", 1, 0)
    put(st, "gl_prop_skylight_2x1", 4, 0)
    put(st, "af_prop_sat_dish", 7, 0)
    put(st, "af_prop_hvac", 8, 0)
    # Modern civic digital hub facade
    put(st, "m079_prop_brise_soleil_2x1", 1, 2)
    put(st, "gl_sign_civic_2x1", 4, 2)
    put(st, "m079_prop_brise_soleil_2x1", 7, 2)
    put_row(st, "gl_win_ribbon", [1, 2, 3, 4, 5, 6, 7, 8], 3)
    put_row(st, "af_win_casement_lit", [1, 2, 3, 6, 7, 8], 4)
    put(st, "m079_prop_brise_soleil_2x1", 4, 4)
    put(st, "af_awning_teal_2x1", 4, 5)
    put_row(st, "af_win_breeze", [1, 2, 7, 8], 5)
    put(st, "af_win_shop_2x1", 1, 6)
    put(st, "af_door_glass_2x1", 4, 6)
    put(st, "af_win_shop_2x1", 7, 6)
    buildings.append({
        "id": "m079_af_digital_library",
        "nameKo": "공공도서관·디지털 허브",
        "nameEn": "Public Library & Digital Hub",
        "category": "education",
        "style": "af_digital_hub",
        "interior": "library",
        "width": 10, "height": 7,
        "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1}],
        "tags": ["공공도서관", "디지털허브", "코딩센터", "도서관", "청년허브", "public-library", "digital-hub", "tech-hub"],
        "stamps": st,
    })

    # 19. Regional Radio & TV Station (11x10)
    st = []
    add_deck(st, "gl_deck_steel", 0, 3, 11, 2)
    add_walls(st, "af_wall_conc", 0, 5, 11, 5, ground_y=9)
    add_deck(st, "gl_deck_steel", 3, 0, 6, 3)
    add_walls(st, "af_wall_glass", 3, 3, 6, 7, ground_y=9)
    # Broadcast penthouse, twin sat dishes & antennas strictly on solid decks
    put(st, "gl_prop_penthouse_2x2", 4, 0)
    put(st, "af_prop_antenna", 7, 0)
    put(st, "gl_prop_sat_dish", 7, 1)
    put(st, "af_prop_sat_dish", 1, 3)
    put(st, "gl_prop_antenna", 9, 3)
    # Broadcast glass studio facade
    put_row(st, "gl_win_ribbon", [4, 5, 6, 7], 3)
    put(st, "gl_win_ribbon", 4, 4)
    put(st, "gl_sign_civic_2x1", 5, 4)
    put(st, "gl_win_ribbon", 7, 4)
    put_row(st, "af_win_breeze", [1, 2, 9], 5)
    put(st, "m079_prop_brise_soleil_2x1", 4, 5)
    put(st, "m079_prop_brise_soleil_2x1", 6, 5)
    put_row(st, "af_win_casement_lit", [1, 2, 9], 6)
    put_row(st, "gl_win_ribbon", [4, 5, 6, 7], 6)
    put(st, "m079_prop_brise_soleil_2x1", 1, 7)
    put_row(st, "gl_win_ribbon", [4, 5, 6, 7], 7)
    put(st, "af_win_breeze", 9, 7)
    put(st, "gl_awning_blue_2x1", 4, 8)
    put(st, "af_win_breeze", 1, 8)
    put(st, "af_win_breeze", 9, 8)
    put(st, "gl_door_loading_2x1", 1, 9)
    put(st, "af_door_glass_2x1", 4, 9)
    put(st, "af_win_shop_2x1", 6, 9)
    put(st, "gl_door_apt_1x1", 9, 9)
    buildings.append({
        "id": "m079_af_radio_tv_station",
        "nameKo": "지역 라디오·TV 방송국",
        "nameEn": "Regional Radio & TV Station",
        "category": "civic",
        "style": "af_broadcast_media",
        "interior": "studio",
        "width": 11, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 4, "y": 9, "w": 2, "h": 1},
            {"x": 9, "y": 9, "w": 1, "h": 1},
        ],
        "tags": ["방송국", "라디오", "TV방송", "미디어센터", "송신탑", "radio-station", "tv-station", "broadcast"],
        "stamps": st,
    })

    # 20. Grand Pan-African Civic Palace (14x12)
    st = []
    add_deck(st, "af_deck_ochre", 0, 5, 14, 2)
    add_walls(st, "gl_wall_sandstone", 0, 7, 14, 5, ground_y=11)
    add_deck(st, "af_deck_white", 3, 2, 8, 2)
    add_walls(st, "gl_wall_civic_white", 3, 4, 8, 8, ground_y=11)
    add_deck(st, "gl_deck_sand", 5, 0, 4, 2)
    add_walls(st, "gl_wall_sandstone", 5, 2, 4, 2, ground_y=11)
    # Monumental 3-tier crown: centered dome on summit, crenellations on mid-terrace, twin flags on wings
    put(st, "af_prop_dome_2x2", 6, 0)
    put(st, "af_prop_crenel_2x1", 3, 2)
    put(st, "af_prop_crenel_2x1", 9, 2)
    put(st, "m079_prop_panafrican_flag_2x1", 1, 5)
    put(st, "m079_prop_panafrican_flag_2x1", 11, 5)
    # Summit drum & central assembly hall facade
    put_row(st, "af_win_arch_maghreb", [6, 7], 2)
    put_row(st, "gl_win_arched", [6, 7], 3)
    put_row(st, "gl_win_arched", [4, 5, 6, 7, 8, 9], 4)
    put(st, "m079_prop_brise_soleil_2x1", 4, 5)
    put(st, "m079_sign_panafrican_civic_2x1", 6, 5)
    put(st, "m079_prop_brise_soleil_2x1", 8, 5)
    put_row(st, "gl_win_ribbon", [4, 5, 6, 7, 8, 9], 6)
    put_row(st, "af_win_arch_maghreb", [1, 2, 11, 12], 7)
    put(st, "m079_prop_brise_soleil_2x1", 4, 7)
    put(st, "gl_sign_civic_2x1", 6, 7)
    put(st, "m079_prop_brise_soleil_2x1", 8, 7)
    put_row(st, "af_win_casement_lit", [1, 2, 4, 5, 6, 7, 8, 9, 11, 12], 8)
    put_row(st, "gl_win_mashrabiya", [1, 2, 4, 5, 8, 9, 11, 12], 9)
    put_row(st, "gl_win_arched", [6, 7], 9)
    put(st, "af_awning_yellow_2x1", 1, 10)
    put(st, "af_awning_red_2x1", 6, 10)
    put(st, "af_awning_yellow_2x1", 11, 10)
    put(st, "af_door_carved_2x1", 1, 11)
    put(st, "af_win_shop_2x1", 4, 11)
    put(st, "gl_door_civic_2x1", 6, 11)
    put(st, "af_win_shop_2x1", 8, 11)
    put(st, "af_door_carved_2x1", 11, 11)
    buildings.append({
        "id": "m079_af_grand_civic_palace",
        "nameKo": "범아프리카 시민궁·의회당",
        "nameEn": "Grand Pan-African Civic Palace",
        "category": "civic",
        "style": "af_grand_palace",
        "interior": "civic",
        "width": 14, "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 6, "y": 11, "w": 2, "h": 1},
            {"x": 11, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["시민궁", "의회당", "아프리카연합", "랜드마크", "대청사", "civic-palace", "pan-african", "landmark"],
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
