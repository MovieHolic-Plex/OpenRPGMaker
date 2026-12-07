"""Global Modern 2,000 Pack `m031_us_brownstones` — NYC / Brooklyn / Boston Brownstones, Tenements & Cast-Iron Lofts (20 Buildings).

Generates 6 bespoke US East Coast urban modular parts (`m031_*`) and compiles 20 distinct
New York, Brooklyn, Boston, and Philadelphia brownstones, tenements, cast-iron lofts,
rowhouses, walkups, and pre-war apartments into:
  tiledata/modern-city/global2000/packs/m031_us_brownstones/

Run:
  PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m031_us_brownstones.py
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

PACK_ID = "m031_us_brownstones"
PACK_CODE = "m031"
REGION = "us"
PACK_TITLE = "미국 뉴욕 브라운스톤·로프트 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke NYC / Brooklyn / Boston Architectural Parts (`m031_*`)
# ---------------------------------------------------------------------------

def make_m031_win_castiron_2x1() -> Image.Image:
    """32x16 SoHo Cast-Iron Corinthian Triple Arched Loft Window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    cw_out = rc("coolwhite", 0)
    cw_lo = rc("coolwhite", 2)
    cw_mid = rc("coolwhite", 4)
    w_hi = rc("white", 6)
    st_dk = rc("steel", 1)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_lt = rc("glass", 4)
    gl_hi = rc("glass", 5)
    gl_sp = rc("glass", 6)
    warm_lo = rc("orange", 3)
    warm_hi = rc("yellow", 4)

    # Outer molded cast-iron surround & top spandrel cornice
    _fill(im, 1, 0, 31, 1, cw_out)
    _fill(im, 1, 1, 31, 15, cw_mid)
    _fill(im, 1, 1, 31, 2, w_hi)
    _fill(im, 1, 1, 2, 15, cw_out)
    _fill(im, 30, 1, 31, 15, cw_out)

    # Three tall Corinthian arched loft bays: x=(3..10), (12..20), (22..29)
    bays = ((3, 10, False), (12, 20, True), (22, 29, False))
    for bx0, bx1, is_warm in bays:
        # Rounded arch crown
        _fill(im, bx0 + 1, 2, bx1 - 1, 3, st_dk)
        _fill(im, bx0, 3, bx1, 13, st_dk)
        _fill(im, bx0 + 1, 3, bx1 - 1, 4, gl_dk)
        _fill(im, bx0 + 1, 4, bx1 - 1, 12, gl_mid if not is_warm else gl_lt)
        _fill(im, bx0 + 1, 4, bx1 - 1, 6, gl_dk)
        # Cast-iron arch keystone highlight
        mid_x = (bx0 + bx1) // 2
        _set(im, mid_x, 1, w_hi)
        # Fine loft window transom & muntin bars
        _fill(im, bx0 + 1, 7, bx1 - 1, 8, cw_lo)
        _fill(im, mid_x, 4, mid_x + 1, 12, cw_lo)
        # Glass glints or cozy studio loft glow
        if is_warm:
            _fill(im, bx0 + 2, 9, bx1 - 2, 12, warm_lo)
            _set(im, bx0 + 2, 10, warm_hi)
            _set(im, bx1 - 3, 9, warm_hi)
            _set(im, bx0 + 2, 5, gl_sp)
        else:
            _set(im, bx0 + 2, 9, gl_hi)
            _set(im, bx0 + 3, 8, gl_hi)
            _set(im, bx0 + 2, 5, gl_hi)

    # Fluted cast-iron Corinthian columns between bays (x=2, 10..12, 20..22, 29)
    for cx in (2, 10, 20, 29):
        _fill(im, cx, 2, cx + 1, 13, w_hi)
    for cx in (11, 21):
        _fill(im, cx, 2, cx + 1, 13, cw_lo)
        _set(im, cx, 2, w_hi)  # capital highlight

    # Projecting molded sill & cast-iron rosette brackets (y=13..15)
    _fill(im, 1, 13, 31, 14, w_hi)
    _fill(im, 1, 14, 31, 15, cw_lo)
    _fill(im, 1, 15, 31, 16, cw_out)
    for rx in (5, 15, 25):
        _fill(im, rx, 14, rx + 2, 15, cw_out)
    return im


def make_m031_prop_rooftop_garden_2x1() -> Image.Image:
    """32x16 NYC Rooftop Terrace Cedar Pergola, Planter Boxes & Bistro Lights (grounded)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd_out = rc("wood", 0)
    wd_lo = rc("wood", 2)
    wd_mid = rc("cedar", 3)
    wd_hi = rc("cedar", 5)
    br_dk = rc("brick", 1)
    br_mid = rc("brick", 3)
    br_hi = rc("brick", 4)
    fg_out = rc("foliage", 0)
    fg_dk = rc("foliage", 2)
    fg_mid = rc("foliage", 4)
    fg_hi = rc("foliage", 5)
    fg_top = rc("foliage", 6)
    yel = rc("yellow", 5)
    red_fl = rc("red", 4)
    pnk_fl = rc("pink", 4)

    # Cedar timber pergola frame (posts x=2..4 & 28..30, crossbeam y=2..4)
    _fill(im, 2, 2, 30, 4, wd_out)
    _fill(im, 3, 2, 29, 3, wd_hi)
    for rx in (6, 11, 16, 21, 26):
        _set(im, rx, 1, wd_hi)
        _set(im, rx, 2, wd_mid)
    for px in (3, 27):
        _fill(im, px, 3, px + 2, 15, wd_out)
        _fill(im, px, 3, px + 1, 14, wd_hi if px == 3 else wd_mid)

    # Warm rooftop bistro string lights draped under pergola crossbeam
    for lx in (7, 12, 16, 20, 24):
        _set(im, lx, 4, wd_lo)
        _set(im, lx, 5, yel)

    # Lush layered foliage bushes growing across twin terracotta planter beds (y=6..11)
    _fill(im, 5, 7, 27, 12, fg_out)
    _fill(im, 6, 7, 26, 11, fg_dk)
    for bx in (6, 10, 14, 18, 22):
        _fill(im, bx, 6, bx + 4, 10, fg_mid)
        _fill(im, bx + 1, 6, bx + 3, 8, fg_hi)
        _set(im, bx + 1, 6, fg_top)
    # Tiny blooms & vine tendrils connecting to pergola posts
    _set(im, 4, 7, fg_mid)
    _set(im, 27, 7, fg_mid)
    _set(im, 8, 8, red_fl)
    _set(im, 15, 7, yel)
    _set(im, 21, 8, pnk_fl)
    _set(im, 24, 7, red_fl)

    # Grounded brick/terracotta planter boxes + cedar deck curb flush at y=11..15
    _fill(im, 2, 11, 30, 15, wd_out)
    _fill(im, 5, 11, 15, 14, br_mid)
    _fill(im, 5, 11, 15, 12, br_hi)
    _fill(im, 17, 11, 27, 14, br_mid)
    _fill(im, 17, 11, 27, 12, br_hi)
    _fill(im, 15, 11, 17, 14, wd_mid)  # central cedar bench/step
    _fill(im, 5, 13, 15, 14, br_dk)
    _fill(im, 17, 13, 27, 14, br_dk)
    _fill(im, 1, 14, 31, 15, wd_mid)
    _fill(im, 1, 15, 31, 16, wd_out)
    return im


def make_m031_sign_bodega_2x1() -> Image.Image:
    """32x16 Classic NYC Corner Bodega / Deli / Pizza Illuminated Fascia Sign."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_lo = rc("steel", 2)
    st_hi = rc("steel", 5)
    rd_out = rc("red", 1)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 4)
    gr_mid = rc("green", 3)
    gr_hi = rc("green", 4)
    yw_hi = rc("yellow", 5)
    yw_mid = rc("yellow", 4)
    w_hi = rc("white", 6)

    # Aluminum lightbox casing + top awning drip hood
    _fill(im, 1, 2, 31, 14, st_out)
    _fill(im, 2, 2, 30, 3, st_hi)
    _fill(im, 2, 3, 30, 13, rd_mid)
    _fill(im, 2, 3, 30, 4, rd_hi)

    # Classic NYC deli/bodega tricolor accent stripes (yellow top rule, green lower band)
    _fill(im, 3, 4, 29, 5, yw_mid)
    _fill(im, 3, 10, 29, 12, gr_mid)
    _fill(im, 3, 10, 29, 11, gr_hi)

    # Crisp illuminated pixel-lettering rhythm ("BODEGA" / "PIZZA" 6-block cadence)
    for gx in (4, 8, 12, 16, 20, 24):
        _fill(im, gx, 6, gx + 3, 9, w_hi)
        _set(im, gx + 1, 7, rd_out)
        _set(im, gx + 2, 8, yw_hi)

    # Lower small subtext dots ("24HR DELI • COFFEE")
    for sx in range(5, 27, 3):
        _fill(im, sx, 11, sx + 2, 12, yw_hi)

    # Underside cast shadow lip
    _fill(im, 2, 13, 30, 14, st_lo)
    _fill(im, 1, 14, 31, 15, st_out)
    return im


def make_m031_sign_jazz_1x2() -> Image.Image:
    """16x32 Greenwich Village / Boutique Hotel Vintage Vertical Neon Blade Sign."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    ir_out = rc("ink", 0)
    st_mid = rc("steel", 3)
    st_hi = rc("steel", 5)
    nv_out = rc("navy", 0)
    nv_mid = rc("navy", 2)
    nv_hi = rc("navy", 3)
    rd_mid = rc("red", 3)
    rd_hi = rc("red", 4)
    yw_mid = rc("yellow", 4)
    yw_hi = rc("yellow", 5)
    or_hi = rc("orange", 4)
    w_hi = rc("white", 6)

    # Left-side wrought-iron wall mounting brackets (x=0..4)
    _fill(im, 0, 6, 5, 8, ir_out)
    _fill(im, 0, 7, 5, 8, st_hi)
    _fill(im, 0, 23, 5, 25, ir_out)
    _fill(im, 0, 24, 5, 25, st_hi)
    # Decorative iron scroll brace
    _set(im, 2, 5, st_mid)
    _set(im, 3, 5, ir_out)
    _set(im, 2, 25, st_mid)

    # Vintage crowned marquee top finial (y=1..5)
    _fill(im, 5, 2, 13, 5, ir_out)
    _fill(im, 6, 3, 12, 5, rd_mid)
    _fill(im, 7, 1, 11, 3, ir_out)
    _fill(im, 8, 2, 10, 4, yw_hi)

    # Main vertical deep-navy & crimson neon blade housing (x=4..14, y=5..29)
    _fill(im, 4, 5, 14, 29, nv_out)
    _fill(im, 5, 6, 13, 28, nv_mid)
    _fill(im, 5, 6, 6, 28, nv_hi)
    # Warm golden inner marquee frame
    _fill(im, 6, 7, 12, 27, or_hi)
    _fill(im, 7, 8, 11, 26, nv_out)

    # 4 bright stacked neon vertical letter glyphs ("J-A-Z-Z" / "H-O-T-L")
    for gy, col in ((9, w_hi), (13, yw_hi), (17, rd_hi), (21, yw_hi)):
        _fill(im, 7, gy, 11, gy + 3, col)
        _set(im, 9, gy + 1, nv_mid)

    # Chasing warm marquee bulbs down right outer rim
    for by in range(7, 27, 3):
        _set(im, 12, by, yw_hi)
        _set(im, 5, by + 1, yw_mid)

    # Bottom tapered iron drop-finial
    _fill(im, 6, 29, 12, 31, ir_out)
    _fill(im, 7, 29, 11, 30, rd_hi)
    return im


def make_m031_door_cellar_1x1() -> Image.Image:
    """16x16 NYC Brownstone Sunken Garden-Level / Jazz-Cellar Basement Entry (flush bottom)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    st_hi = rc("stone", 5)
    wd_out = rc("darkwood", 0)
    wd_mid = rc("wood", 3)
    wd_hi = rc("cedar", 4)
    ir_out = rc("ink", 0)
    ir_hi = rc("steel", 4)
    yel_hi = rc("yellow", 5)
    or_mid = rc("orange", 3)

    # Rusticated brownstone arch lintel & jambs
    _fill(im, 1, 0, 15, 15, st_out)
    _fill(im, 2, 1, 14, 3, st_hi)
    _fill(im, 2, 3, 4, 14, st_mid)
    _fill(im, 12, 3, 14, 14, st_lo)
    # Warm brass cellar sconce lantern on left jamb
    _set(im, 2, 4, yel_hi)
    _set(im, 3, 4, yel_hi)
    _set(im, 2, 5, or_mid)

    # Recessed shadowed cellar doorway + glowing amber speakeasy pane
    _fill(im, 4, 3, 12, 13, wd_out)
    _fill(im, 5, 4, 11, 12, wd_mid)
    _fill(im, 6, 5, 10, 8, or_mid)
    _fill(im, 7, 5, 9, 7, yel_hi)
    _set(im, 9, 9, yel_hi)  # brass knob
    _fill(im, 6, 9, 8, 11, wd_hi)

    # Wrought-iron sidewalk cellar handrail + stone entry steps flush at bottom
    _fill(im, 1, 10, 4, 11, ir_hi)
    _fill(im, 12, 10, 15, 11, ir_hi)
    _fill(im, 1, 11, 3, 15, ir_out)
    _fill(im, 13, 11, 15, 15, ir_out)
    _fill(im, 4, 12, 12, 13, st_hi)
    _fill(im, 3, 13, 13, 14, st_mid)
    _fill(im, 2, 14, 14, 15, st_lo)
    _fill(im, 1, 15, 15, 16, st_out)
    return im


def make_m031_prop_cornice_2x1() -> Image.Image:
    """32x16 19th-Century Pressed-Tin & Carved Brownstone Bracketed Roofline Cornice."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("stone", 0)
    st_dk = rc("stone", 1)
    st_lo = rc("stone", 2)
    st_mid = rc("stone", 4)
    st_hi = rc("stone", 5)
    st_top = rc("stone", 6)
    br_lo = rc("brick", 2)
    br_mid = rc("brick", 3)

    # Central arched classical pediment crest (x=10..22, y=5..9)
    _fill(im, 12, 5, 20, 6, st_out)
    _fill(im, 10, 6, 22, 9, st_out)
    _fill(im, 11, 6, 21, 8, st_top)
    _fill(im, 12, 7, 20, 9, br_mid)
    _fill(im, 15, 6, 17, 9, st_hi)  # carved keystone medallion

    # Full-width overhanging molded cornice shelf (y=8..13)
    _fill(im, 0, 8, 32, 9, st_out)
    _fill(im, 0, 9, 32, 10, st_top)
    _fill(im, 0, 10, 32, 11, st_hi)
    _fill(im, 0, 11, 32, 13, st_mid)
    _fill(im, 0, 13, 32, 14, br_lo)
    _fill(im, 0, 14, 32, 16, st_out)

    # Carved corbel brackets & dentil rhythm along underside (y=11..15)
    for bx in (1, 6, 11, 16, 21, 26, 30):
        _fill(im, bx, 11, min(32, bx + 2), 15, st_dk)
        _set(im, bx, 11, st_top)
        _set(im, bx, 12, st_hi)
        _set(im, bx, 13, st_lo)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: list[tuple[str, Image.Image]] = [
        ("m031_win_castiron_2x1", make_m031_win_castiron_2x1()),
        ("m031_prop_rooftop_garden_2x1", make_m031_prop_rooftop_garden_2x1()),
        ("m031_sign_bodega_2x1", make_m031_sign_bodega_2x1()),
        ("m031_sign_jazz_1x2", make_m031_sign_jazz_1x2()),
        ("m031_door_cellar_1x1", make_m031_door_cellar_1x1()),
        ("m031_prop_cornice_2x1", make_m031_prop_cornice_2x1()),
    ]
    ids: list[str] = []
    for pid, im in parts:
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        ids.append(pid)
    return ids


# ---------------------------------------------------------------------------
# Modular Stamp Helpers (Guarantees >=2 Roof Rows & Clean 3/4 Massing)
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert h >= 2, f"Flat deck height must be >= 2 (got {h})"
    return {
        "macro": "deck_9slice",
        "x": x, "y": y, "w": w, "h": h,
        "nw": f"{prefix}_nw", "n": f"{prefix}_n", "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w", "center": [f"{prefix}_cA", f"{prefix}_cB"], "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw", "s": f"{prefix}_s", "se": f"{prefix}_se",
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, h: int) -> list[dict[str, Any]]:
    assert h >= 2, f"Sloped roof height must be >= 2 (got {h})"
    ops: list[dict[str, Any]] = [
        {"macro": "wall_span", "x": x, "y": y, "w": w,
         "left": f"{prefix}_ridge_l", "mids": [f"{prefix}_ridge_m"], "right": f"{prefix}_ridge_r"}
    ]
    for dy in range(1, h - 1):
        ops.append({
            "macro": "wall_span", "x": x, "y": y + dy, "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    ops.append({
        "macro": "wall_span", "x": x, "y": y + h - 1, "w": w,
        "left": f"{prefix}_eave_l", "mids": [f"{prefix}_eave_m"], "right": f"{prefix}_eave_r",
    })
    return ops


def walls(prefix: str, x: int, y0: int, y1: int, w: int, *, include_gf: bool = True) -> list[dict[str, Any]]:
    """Stamp wall spans from y0..y1 (inclusive); bottom row y1 uses gf_ plinth if include_gf."""
    ops: list[dict[str, Any]] = []
    for gy in range(y0, y1 + 1):
        if include_gf and gy == y1:
            ops.append({
                "macro": "wall_span", "x": x, "y": gy, "w": w,
                "left": f"{prefix}_gf_l", "mids": [f"{prefix}_gf_m"], "right": f"{prefix}_gf_r",
            })
        else:
            ops.append({
                "macro": "wall_span", "x": x, "y": gy, "w": w,
                "left": f"{prefix}_l",
                "mids": [f"{prefix}_mA", f"{prefix}_mB"] if gy % 2 == 0 else [f"{prefix}_mB", f"{prefix}_mA"],
                "right": f"{prefix}_r",
            })
    return ops


def st(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct NYC / Brooklyn / Boston Brownstones, Tenements & Lofts
# ---------------------------------------------------------------------------

def build_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = [
        # 1. Classic Brooklyn stoop brownstone (6x8)
        {
            "id": "m031_01_brooklyn_stoop",
            "nameKo": "브루클린 클래식 스툽 브라운스톤",
            "nameEn": "Classic Brooklyn Stoop Brownstone",
            "category": "residential",
            "style": "us_brownstone",
            "interior": "townhouse",
            "width": 6,
            "height": 8,
            "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1, "label": "브라운스톤 스툽"}],
            "tags": ["브라운스톤", "브루클린", "스툽", "타운하우스", "brownstone", "brooklyn", "stoop", "townhouse"],
            "stamps": [
                deck("us_deck_tar", 0, 0, 6, 2),
                *walls("us_wall_brownstone", 0, 2, 7, 6),
                # Rooftop grounded props & roofline cornice
                st("us_prop_chimney", 1, 0),
                st("us_prop_skylight_2x1", 3, 0),
                st("m031_prop_cornice_2x1", 1, 1),
                st("m031_prop_cornice_2x1", 3, 1),
                # Upper residential floors (rows 2..6)
                st("us_win_sash", 1, 2),
                st("us_win_sash_lit", 2, 2),
                st("us_win_sash", 4, 2),
                st("us_win_bay_2x1", 1, 3),
                st("us_win_arched", 4, 3),
                st("us_win_bay_2x1", 1, 4),
                st("us_win_sash_lit", 4, 4),
                st("us_win_bay_2x1", 1, 5),
                st("us_win_arched", 4, 5),
                st("us_win_sash_lit", 1, 6),
                st("us_win_sash", 2, 6),
                st("us_win_arched", 4, 6),
                # Ground floor with classic arched stoop (row 7)
                st("us_win_sash_lit", 1, 7),
                st("us_door_stoop_2x1", 3, 7),
            ],
        },

        # 2. Twin brownstone townhouses (10x8)
        {
            "id": "m031_02_twin_brownstones",
            "nameKo": "쌍둥이 브라운스톤 타운하우스",
            "nameEn": "Twin Brownstone Townhouses",
            "category": "residential",
            "style": "us_brownstone",
            "interior": "townhouse",
            "width": 10,
            "height": 8,
            "doorEvents": [
                {"x": 1, "y": 7, "w": 2, "h": 1, "label": "좌측 타운하우스 현관"},
                {"x": 7, "y": 7, "w": 2, "h": 1, "label": "우측 타운하우스 현관"},
            ],
            "tags": ["쌍둥이주택", "브라운스톤", "타운하우스", "연립주택", "twin-brownstone", "townhouse", "rowhouse"],
            "stamps": [
                # Left red-brick brownstone unit (x=0..4) + Right warm sandstone brownstone unit (x=5..9)
                deck("us_deck_tar", 0, 0, 5, 2),
                *walls("us_wall_brownstone", 0, 2, 7, 5),
                deck("us_deck_tar", 5, 0, 5, 2),
                *walls("gl_wall_sandstone", 5, 2, 7, 5),
                # Grounded chimneys, skylight & twin cornices
                st("us_prop_chimney", 1, 0),
                st("us_prop_chimney", 8, 0),
                st("us_prop_skylight_2x1", 6, 0),
                st("m031_prop_cornice_2x1", 1, 1),
                st("m031_prop_cornice_2x1", 7, 1),
                # Left townhouse facade (x=1..3, rows 2..6)
                st("us_win_sash", 1, 2),
                st("us_win_sash_lit", 3, 2),
                st("us_win_arched", 1, 3),
                st("us_win_bay_2x1", 2, 3),
                st("us_win_sash_lit", 1, 4),
                st("us_win_bay_2x1", 2, 4),
                st("us_win_arched", 1, 5),
                st("us_win_sash", 3, 5),
                st("us_win_sash", 1, 6),
                st("us_win_sash_lit", 3, 6),
                # Right townhouse facade (x=6..8, rows 2..6)
                st("us_win_sash_lit", 6, 2),
                st("us_win_sash", 8, 2),
                st("us_win_bay_2x1", 6, 3),
                st("us_win_arched", 8, 3),
                st("us_win_bay_2x1", 6, 4),
                st("us_win_sash_lit", 8, 4),
                st("us_win_sash", 6, 5),
                st("us_win_arched", 8, 5),
                st("us_win_sash_lit", 6, 6),
                st("us_win_sash", 8, 6),
                # Ground floor mirrored twin stoops (row 7)
                st("us_door_stoop_2x1", 1, 7),
                st("us_win_sash_lit", 3, 7),
                st("us_win_sash", 6, 7),
                st("us_door_stoop_2x1", 7, 7),
            ],
        },

        # 3. Lower East Side red-brick tenement with fire escape (7x10)
        {
            "id": "m031_03_les_tenement",
            "nameKo": "로어이스트사이드 비상계단 적벽돌 테너먼트",
            "nameEn": "Lower East Side Red-Brick Tenement with Fire Escape",
            "category": "residential",
            "style": "us_tenement",
            "interior": "apartment",
            "width": 7,
            "height": 10,
            "doorEvents": [{"x": 2, "y": 9, "w": 2, "h": 1, "label": "테너먼트 현관"}],
            "tags": ["로어이스트사이드", "테너먼트", "비상계단", "적벽돌", "뉴욕아파트", "tenement", "fire-escape", "les"],
            "stamps": [
                deck("us_deck_tar", 0, 0, 7, 3),
                *walls("us_wall_brownstone", 0, 3, 9, 7),
                # Rooftop water tower, chimney, antenna & heavy tenement cornice
                st("us_prop_water_tower_2x2", 1, 0),
                st("us_prop_chimney", 4, 1),
                st("us_prop_antenna", 5, 0),
                st("m031_prop_cornice_2x1", 1, 2),
                st("m031_prop_cornice_2x1", 4, 2),
                # 6-story dense red-brick tenement windows (rows 3..8)
                st("us_win_sash", 1, 3),
                st("us_win_sash_lit", 3, 3),
                st("us_win_sash", 5, 3),
                st("us_win_sash_lit", 1, 4),
                st("us_win_sash", 3, 4),
                st("us_win_sash_lit", 5, 4),
                st("us_win_sash", 1, 5),
                st("us_win_sash_lit", 3, 5),
                st("us_win_sash", 5, 5),
                st("us_win_sash", 1, 6),
                st("us_win_sash", 3, 6),
                st("us_win_sash_lit", 5, 6),
                st("us_win_sash_lit", 1, 7),
                st("us_win_sash", 3, 7),
                st("us_win_sash", 5, 7),
                st("us_win_sash", 1, 8),
                st("us_win_sash_lit", 3, 8),
                st("us_win_sash_lit", 5, 8),
                # Iconic vertical wrought-iron zig-zag fire escape spine down center
                st("us_prop_fire_escape_1x2", 3, 3),
                st("us_prop_fire_escape_1x2", 3, 5),
                st("us_prop_fire_escape_1x2", 3, 7),
                # Ground floor (row 9)
                st("us_win_sash", 1, 9),
                st("us_door_stoop_2x1", 2, 9),
                st("us_win_sash_lit", 5, 9),
            ],
        },

        # 4. SoHo cast-iron loft building (9x10)
        {
            "id": "m031_04_soho_castiron_loft",
            "nameKo": "소호 주철 로프트 빌딩",
            "nameEn": "SoHo Cast-Iron Loft Building",
            "category": "commercial",
            "style": "us_castiron",
            "interior": "loft",
            "width": 9,
            "height": 10,
            "doorEvents": [{"x": 3, "y": 9, "w": 2, "h": 1, "label": "갤러리 로비"}],
            "tags": ["소호", "주철건물", "로프트", "갤러리", "뉴욕상가", "soho", "cast-iron", "loft", "gallery"],
            "stamps": [
                deck("us_deck_conc", 0, 0, 9, 3),
                *walls("gl_wall_civic_white", 0, 3, 9, 9),
                # Rooftop elevator penthouse, skylight & HVAC
                st("us_prop_skylight_2x1", 1, 1),
                st("us_prop_hvac", 4, 1),
                st("us_prop_penthouse_2x2", 6, 0),
                st("m031_prop_cornice_2x1", 1, 2),
                st("m031_prop_cornice_2x1", 3, 2),
                st("m031_prop_cornice_2x1", 6, 2),
                # Classic SoHo Corinthian cast-iron triple-arched loft window grid (rows 3..8)
                st("m031_win_castiron_2x1", 1, 3),
                st("m031_win_castiron_2x1", 3, 3),
                st("m031_win_castiron_2x1", 6, 3),
                st("m031_win_castiron_2x1", 1, 4),
                st("m031_win_castiron_2x1", 3, 4),
                st("m031_win_castiron_2x1", 6, 4),
                st("m031_win_castiron_2x1", 1, 5),
                st("m031_win_castiron_2x1", 3, 5),
                st("m031_win_castiron_2x1", 6, 5),
                st("m031_win_castiron_2x1", 1, 6),
                st("m031_win_castiron_2x1", 3, 6),
                st("m031_win_castiron_2x1", 6, 6),
                st("m031_win_castiron_2x1", 1, 7),
                st("m031_win_castiron_2x1", 3, 7),
                st("m031_win_castiron_2x1", 6, 7),
                st("us_win_arched", 1, 8),
                st("us_win_arched", 2, 8),
                st("us_awning_blue_2x1", 3, 8),
                st("us_win_arched", 6, 8),
                st("us_win_arched", 7, 8),
                # 1F boutique gallery storefronts & brass lobby (row 9)
                st("us_win_shop_2x1", 1, 9),
                st("us_door_lobby_2x1", 3, 9),
                st("us_win_shop_2x1", 6, 9),
            ],
        },

        # 5. Harlem corner brownstone with rooftop water tower (8x9)
        {
            "id": "m031_05_harlem_corner_tower",
            "nameKo": "할렘 코너 브라운스톤·옥상 물탱크",
            "nameEn": "Harlem Corner Brownstone with Rooftop Water Tower",
            "category": "residential",
            "style": "us_brownstone",
            "interior": "apartment",
            "width": 8,
            "height": 9,
            "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1, "label": "코너 스툽 현관"}],
            "tags": ["할렘", "브라운스톤", "물탱크", "코너건물", "harlem", "brownstone", "water-tower", "corner"],
            "stamps": [
                deck("us_deck_tar", 0, 0, 8, 3),
                *walls("us_wall_brownstone", 0, 3, 8, 8),
                # Rooftop signature NYC wooden water tower + brick chimney + HVAC
                st("us_prop_chimney", 1, 1),
                st("us_prop_hvac", 3, 1),
                st("us_prop_water_tower_2x2", 5, 0),
                st("m031_prop_cornice_2x1", 1, 2),
                st("m031_prop_cornice_2x1", 5, 2),
                # Corner bay-window stack on left + arched/sash bays + fire escape on right (rows 3..7)
                st("us_win_bay_2x1", 1, 3),
                st("us_win_arched", 4, 3),
                st("us_win_sash_lit", 6, 3),
                st("us_win_bay_2x1", 1, 4),
                st("us_win_sash_lit", 4, 4),
                st("us_win_sash", 6, 4),
                st("us_win_bay_2x1", 1, 5),
                st("us_win_arched", 4, 5),
                st("us_win_sash_lit", 6, 5),
                st("us_win_bay_2x1", 1, 6),
                st("us_win_sash", 4, 6),
                st("us_win_sash", 6, 6),
                st("us_win_sash_lit", 1, 7),
                st("us_win_sash", 2, 7),
                st("us_win_sash_lit", 4, 7),
                st("us_win_sash", 6, 7),
                st("us_prop_fire_escape_1x2", 6, 4),
                st("us_prop_fire_escape_1x2", 6, 6),
                # Ground floor (row 8)
                st("us_win_sash_lit", 1, 8),
                st("us_door_stoop_2x1", 3, 8),
                st("us_win_shop_2x1", 5, 8),
            ],
        },

        # 6. Greenwich Village jazz-cellar townhouse (6x8)
        {
            "id": "m031_06_village_jazz_cellar",
            "nameKo": "그리니치 빌리지 재즈 셀러 타운하우스",
            "nameEn": "Greenwich Village Jazz-Cellar Townhouse",
            "category": "commercial",
            "style": "us_brownstone",
            "interior": "bar",
            "width": 6,
            "height": 8,
            "doorEvents": [
                {"x": 1, "y": 7, "w": 1, "h": 1, "label": "재즈 셀러 입구"},
                {"x": 3, "y": 7, "w": 2, "h": 1, "label": "타운하우스 현관"},
            ],
            "tags": ["그리니치빌리지", "재즈클럽", "재즈바", "지하클럽", "타운하우스", "greenwich-village", "jazz", "cellar", "bar"],
            "stamps": [
                deck("us_deck_tar", 0, 0, 6, 2),
                *walls("us_wall_brownstone", 0, 2, 7, 6),
                # Rooftop chimney & studio skylight
                st("us_prop_chimney", 1, 0),
                st("us_prop_skylight_2x1", 3, 0),
                st("m031_prop_cornice_2x1", 2, 1),
                # Upper Village townhouse floors (rows 2..6)
                st("us_win_arched", 1, 2),
                st("us_win_sash_lit", 3, 2),
                st("us_win_sash", 4, 2),
                st("us_win_sash_lit", 1, 3),
                st("us_win_bay_2x1", 2, 3),
                st("us_win_sash", 1, 4),
                st("us_win_sash_lit", 2, 4),
                st("us_win_arched", 1, 5),
                st("us_win_sash_lit", 2, 5),
                # Glowing vintage vertical JAZZ neon blade sign on right wall (rows 4..5)
                st("m031_sign_jazz_1x2", 4, 4),
                # Red jazz-club awning over sunken cellar entrance
                st("us_awning_red_2x1", 1, 6),
                st("us_win_sash_lit", 4, 6),
                # Ground floor: sunken jazz cellar door + townhouse stoop (row 7)
                st("m031_door_cellar_1x1", 1, 7),
                st("us_door_stoop_2x1", 3, 7),
            ],
        },

        # 7. Tribeca brick condo loft (10x10)
        {
            "id": "m031_07_tribeca_brick_loft",
            "nameKo": "트라이베카 적벽돌 콘도 로프트",
            "nameEn": "Tribeca Brick Condo Loft",
            "category": "residential",
            "style": "us_loft",
            "interior": "loft",
            "width": 10,
            "height": 10,
            "doorEvents": [{"x": 4, "y": 9, "w": 2, "h": 1, "label": "콘도 로프트 로비"}],
            "tags": ["트라이베카", "적벽돌", "로프트", "콘도", "창고개조", "tribeca", "condo", "loft", "brick"],
            "stamps": [
                deck("us_deck_tar", 0, 0, 10, 3),
                *walls("us_wall_brownstone", 0, 3, 9, 10),
                # Luxury rooftop penthouse, terrace garden & historic wooden water tower
                st("us_prop_penthouse_2x2", 1, 0),
                st("m031_prop_rooftop_garden_2x1", 4, 1),
                st("us_prop_water_tower_2x2", 7, 0),
                st("m031_prop_cornice_2x1", 1, 2),
                st("m031_prop_cornice_2x1", 4, 2),
                st("m031_prop_cornice_2x1", 7, 2),
                # Wide converted industrial-loft & cast-iron condo windows (rows 3..8)
                st("gl_win_factory_2x1", 1, 3),
                st("m031_win_castiron_2x1", 4, 3),
                st("gl_win_factory_2x1", 7, 3),
                st("gl_win_factory_2x1", 1, 4),
                st("m031_win_castiron_2x1", 4, 4),
                st("gl_win_factory_2x1", 7, 4),
                st("gl_win_factory_2x1", 1, 5),
                st("m031_win_castiron_2x1", 4, 5),
                st("gl_win_factory_2x1", 7, 5),
                st("gl_win_factory_2x1", 1, 6),
                st("m031_win_castiron_2x1", 4, 6),
                st("gl_win_factory_2x1", 7, 6),
                st("gl_win_factory_2x1", 1, 7),
                st("m031_win_castiron_2x1", 4, 7),
                st("gl_win_factory_2x1", 7, 7),
                st("us_win_arched", 1, 8),
                st("us_win_arched", 2, 8),
                st("us_awning_blue_2x1", 4, 8),
                st("us_win_arched", 7, 8),
                st("us_win_arched", 8, 8),
                # Heritage iron fire escape accent on right bay
                st("us_prop_fire_escape_1x2", 8, 4),
                st("us_prop_fire_escape_1x2", 8, 6),
                # 1F luxury brass lobby flanked by ground storefronts (row 9)
                st("us_win_shop_2x1", 1, 9),
                st("us_door_lobby_2x1", 4, 9),
                st("us_win_shop_2x1", 7, 9),
            ],
        },

        # 8. Boston Back Bay bay-window rowhouse (6x9)
        {
            "id": "m031_08_boston_backbay_row",
            "nameKo": "보스턴 백베이 베이윈도우 로우하우스",
            "nameEn": "Boston Back Bay Bay-Window Rowhouse",
            "category": "residential",
            "style": "us_boston",
            "interior": "townhouse",
            "width": 6,
            "height": 9,
            "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1, "label": "백베이 현관"}],
            "tags": ["보스턴", "백베이", "베이윈도우", "로우하우스", "슬레이트지붕", "boston", "back-bay", "bay-window", "rowhouse"],
            "stamps": [
                *sloped_roof("us_roof_slate", 0, 0, 6, 3),
                *walls("us_wall_brownstone", 0, 3, 8, 6),
                # Twin New England brick chimneys grounded on slate roof
                st("us_prop_chimney", 1, 0),
                st("us_prop_chimney", 4, 0),
                # Full-height Back Bay bow/bay window projection on left + arched windows on right (rows 3..7)
                st("us_win_bay_2x1", 1, 3),
                st("us_win_arched", 4, 3),
                st("us_win_bay_2x1", 1, 4),
                st("us_win_sash_lit", 4, 4),
                st("us_win_bay_2x1", 1, 5),
                st("us_win_arched", 4, 5),
                st("us_win_bay_2x1", 1, 6),
                st("us_win_sash_lit", 4, 6),
                st("us_win_bay_2x1", 1, 7),
                st("us_win_arched", 4, 7),
                # Ground floor Back Bay arched stoop entrance (row 8)
                st("us_win_sash_lit", 1, 8),
                st("us_door_stoop_2x1", 3, 8),
            ],
        },

        # 9. Philadelphia brick rowhouse (5x7)
        {
            "id": "m031_09_philly_brick_row",
            "nameKo": "필라델피아 적벽돌 로우하우스",
            "nameEn": "Philadelphia Brick Rowhouse",
            "category": "residential",
            "style": "us_philly",
            "interior": "townhouse",
            "width": 5,
            "height": 7,
            "doorEvents": [{"x": 1, "y": 6, "w": 1, "h": 1, "label": "로우하우스 현관"}],
            "tags": ["필라델피아", "적벽돌", "로우하우스", "타운하우스", "philadelphia", "rowhouse", "brick"],
            "stamps": [
                *sloped_roof("us_roof_red", 0, 0, 5, 2),
                *walls("us_wall_brownstone", 0, 2, 6, 5),
                # Grounded colonial chimney
                st("us_prop_chimney", 3, 0),
                # Classic narrow Philadelphia 2-bay sash rhythm (rows 2..5)
                st("us_win_sash", 1, 2),
                st("us_win_sash_lit", 3, 2),
                st("us_win_sash_lit", 1, 3),
                st("us_win_sash", 3, 3),
                st("us_win_sash", 1, 4),
                st("us_win_sash_lit", 3, 4),
                st("us_win_arched", 1, 5),
                st("us_win_sash", 3, 5),
                # Ground floor classic colonial front door + parlor window (row 6)
                st("us_door_porch_1x1", 1, 6),
                st("us_win_sash_lit", 3, 6),
            ],
        },

        # 10. 5F walkup apartment with green awning (8x11)
        {
            "id": "m031_10_walkup_green_awning",
            "nameKo": "초록 어닝 5층 워크업 아파트",
            "nameEn": "5F Walkup Apartment with Green Awning",
            "category": "residential",
            "style": "us_tenement",
            "interior": "apartment",
            "width": 8,
            "height": 11,
            "doorEvents": [{"x": 3, "y": 10, "w": 2, "h": 1, "label": "워크업 현관"}],
            "tags": ["워크업", "5층아파트", "초록어닝", "뉴욕아파트", "walkup", "apartment", "green-awning"],
            "stamps": [
                deck("us_deck_tar", 0, 0, 8, 3),
                *walls("us_wall_brownstone", 0, 3, 10, 8),
                # Rooftop HVAC, skylight, antenna & sculpted cornice
                st("us_prop_hvac", 1, 1),
                st("us_prop_skylight_2x1", 3, 1),
                st("us_prop_antenna", 6, 0),
                st("m031_prop_cornice_2x1", 1, 2),
                st("m031_prop_cornice_2x1", 5, 2),
                # 5F..2F walkup residential windows (rows 3..9)
                st("us_win_sash", 1, 3),
                st("us_win_sash_lit", 3, 3),
                st("us_win_sash", 4, 3),
                st("us_win_sash", 6, 3),
                st("us_win_sash_lit", 1, 4),
                st("us_win_sash", 3, 4),
                st("us_win_sash_lit", 4, 4),
                st("us_win_sash", 6, 4),
                st("us_win_sash", 1, 5),
                st("us_win_sash", 3, 5),
                st("us_win_sash", 4, 5),
                st("us_win_sash_lit", 6, 5),
                st("us_win_sash", 1, 6),
                st("us_win_sash_lit", 3, 6),
                st("us_win_sash", 4, 6),
                st("us_win_sash", 6, 6),
                st("us_win_sash_lit", 1, 7),
                st("us_win_sash", 3, 7),
                st("us_win_sash_lit", 4, 7),
                st("us_win_sash_lit", 6, 7),
                st("us_win_sash", 1, 8),
                st("us_win_sash_lit", 3, 8),
                st("us_win_sash", 4, 8),
                st("us_win_sash", 6, 8),
                # Fire escape on left wing
                st("us_prop_fire_escape_1x2", 1, 4),
                st("us_prop_fire_escape_1x2", 1, 6),
                # Row 9: signature green walkup canopy above central entrance
                st("us_win_sash_lit", 1, 9),
                st("us_awning_green_2x1", 3, 9),
                st("us_win_sash", 6, 9),
                # Ground floor (row 10)
                st("us_win_sash", 1, 10),
                st("us_door_lobby_2x1", 3, 10),
                st("us_win_sash_lit", 6, 10),
            ],
        },

        # 11. Corner brick bodega-under-tenement (9x9)
        {
            "id": "m031_11_corner_bodega_tenement",
            "nameKo": "코너 보데가 적벽돌 테너먼트",
            "nameEn": "Corner Brick Bodega-Under-Tenement",
            "category": "commercial",
            "style": "us_tenement",
            "interior": "convenience",
            "width": 9,
            "height": 9,
            "doorEvents": [
                {"x": 3, "y": 8, "w": 2, "h": 1, "label": "코너 보데가"},
                {"x": 7, "y": 8, "w": 1, "h": 1, "label": "테너먼트 출입구"},
            ],
            "tags": ["보데가", "델리", "코너상가", "테너먼트", "뉴욕편의점", "bodega", "deli", "tenement", "corner-shop"],
            "stamps": [
                deck("us_deck_tar", 0, 0, 9, 3),
                *walls("us_wall_brownstone", 0, 3, 8, 9),
                # Rooftop water tower, HVAC & chimney
                st("us_prop_hvac", 1, 1),
                st("us_prop_chimney", 3, 1),
                st("us_prop_water_tower_2x2", 6, 0),
                st("m031_prop_cornice_2x1", 1, 2),
                st("m031_prop_cornice_2x1", 5, 2),
                # Upper residential tenement floors (rows 3..6)
                st("us_win_sash", 1, 3),
                st("us_win_sash_lit", 3, 3),
                st("us_win_sash", 5, 3),
                st("us_win_sash_lit", 7, 3),
                st("us_win_sash_lit", 1, 4),
                st("us_win_sash", 3, 4),
                st("us_win_sash_lit", 5, 4),
                st("us_win_sash", 7, 4),
                st("us_win_sash", 1, 5),
                st("us_win_sash_lit", 3, 5),
                st("us_win_sash", 5, 5),
                st("us_win_sash_lit", 7, 5),
                st("us_win_sash_lit", 1, 6),
                st("us_win_sash", 3, 6),
                st("us_win_sash", 5, 6),
                st("us_win_sash", 7, 6),
                # Fire escape down bay 5
                st("us_prop_fire_escape_1x2", 5, 3),
                st("us_prop_fire_escape_1x2", 5, 5),
                # Row 7: iconic NYC Bodega lightbox signboard & striped deli awning
                st("m031_sign_bodega_2x1", 1, 7),
                st("us_awning_green_2x1", 3, 7),
                st("us_win_sash_lit", 6, 7),
                st("us_win_sash", 7, 7),
                # 1F Bodega display + entrance + side apartment door (row 8)
                st("us_win_shop_2x1", 1, 8),
                st("us_door_diner_2x1", 3, 8),
                st("us_win_sash_lit", 5, 8),
                st("us_door_porch_1x1", 7, 8),
            ],
        },

        # 12. Renovated limestone townhouse (6x9)
        {
            "id": "m031_12_limestone_townhouse",
            "nameKo": "리노베이션 라임스톤 타운하우스",
            "nameEn": "Renovated Limestone Townhouse",
            "category": "residential",
            "style": "us_limestone",
            "interior": "townhouse",
            "width": 6,
            "height": 9,
            "doorEvents": [
                {"x": 1, "y": 8, "w": 2, "h": 1, "label": "라임스톤 로비"},
                {"x": 4, "y": 8, "w": 1, "h": 1, "label": "정원 출입구"},
            ],
            "tags": ["라임스톤", "어퍼이스트", "고급타운하우스", "리노베이션", "limestone", "townhouse", "ues"],
            "stamps": [
                deck("us_deck_conc", 0, 0, 6, 3),
                *walls("us_wall_artdeco", 0, 3, 8, 6),
                # Rooftop garden terrace + skylight
                st("m031_prop_rooftop_garden_2x1", 1, 1),
                st("us_prop_skylight_2x1", 3, 0),
                st("m031_prop_cornice_2x1", 2, 2),
                # Beaux-Arts limestone facade (rows 3..7)
                st("us_win_arched", 1, 3),
                st("us_win_arched", 2, 3),
                st("us_win_arched", 4, 3),
                st("m031_win_castiron_2x1", 1, 4),
                st("us_win_sash_lit", 4, 4),
                st("us_win_bay_2x1", 1, 5),
                st("us_win_arched", 4, 5),
                st("us_win_bay_2x1", 1, 6),
                st("us_win_sash_lit", 4, 6),
                st("us_win_arched", 1, 7),
                st("us_win_arched", 2, 7),
                st("us_win_sash", 4, 7),
                # Ground floor formal limestone portal + garden entry (row 8)
                st("us_door_lobby_2x1", 1, 8),
                st("m031_door_cellar_1x1", 4, 8),
            ],
        },

        # 13. Artists' skylight loft building (8x8)
        {
            "id": "m031_13_artists_skylight_loft",
            "nameKo": "아티스트 스카이라이트 로프트",
            "nameEn": "Artists' Skylight Loft Building",
            "category": "commercial",
            "style": "us_loft",
            "interior": "studio",
            "width": 8,
            "height": 8,
            "doorEvents": [
                {"x": 1, "y": 7, "w": 2, "h": 1, "label": "아틀리에 화물입구"},
                {"x": 4, "y": 7, "w": 1, "h": 1, "label": "스튜디오 현관"},
            ],
            "tags": ["아티스트로프트", "스카이라이트", "아틀리에", "작업실", "브루클린로프트", "artists-loft", "skylight", "studio"],
            "stamps": [
                deck("us_deck_metal", 0, 0, 8, 3),
                *walls("gl_wall_industrial", 0, 3, 7, 8),
                # Twin north-light rooftop skylights + brick flue + HVAC
                st("us_prop_skylight_2x1", 1, 1),
                st("us_prop_skylight_2x1", 4, 1),
                st("us_prop_chimney", 6, 0),
                st("us_prop_hvac", 6, 1),
                # Oversized studio factory & cast-iron loft windows (rows 3..6)
                st("gl_win_factory_2x1", 1, 3),
                st("gl_win_factory_2x1", 4, 3),
                st("m031_win_castiron_2x1", 1, 4),
                st("m031_win_castiron_2x1", 4, 4),
                st("gl_win_factory_2x1", 1, 5),
                st("gl_win_factory_2x1", 4, 5),
                st("us_win_ribbon", 1, 6),
                st("us_win_ribbon", 2, 6),
                st("us_win_sash_lit", 4, 6),
                st("us_win_ribbon", 5, 6),
                st("us_win_ribbon", 6, 6),
                # Side fire escape
                st("us_prop_fire_escape_1x2", 6, 3),
                # Ground floor: roll-up freight studio bay + gallery door + display window (row 7)
                st("us_door_warehouse_2x1", 1, 7),
                st("us_door_porch_1x1", 4, 7),
                st("us_win_shop_2x1", 5, 7),
            ],
        },

        # 14. Rooftop-garden brownstone (7x8)
        {
            "id": "m031_14_rooftop_garden_brownstone",
            "nameKo": "옥상 정원 브라운스톤",
            "nameEn": "Rooftop-Garden Brownstone",
            "category": "residential",
            "style": "us_brownstone",
            "interior": "townhouse",
            "width": 7,
            "height": 8,
            "doorEvents": [
                {"x": 2, "y": 7, "w": 2, "h": 1, "label": "정원 브라운스톤 스툽"},
                {"x": 5, "y": 7, "w": 1, "h": 1, "label": "지하 정원 입구"},
            ],
            "tags": ["옥상정원", "루프탑가든", "브라운스톤", "친환경타운하우스", "rooftop-garden", "brownstone", "pergola"],
            "stamps": [
                deck("us_deck_tar", 0, 0, 7, 3),
                *walls("us_wall_brownstone", 0, 3, 7, 7),
                # Lush double cedar pergola rooftop garden + skylight + chimney
                st("us_prop_skylight_2x1", 2, 0),
                st("us_prop_chimney", 5, 0),
                st("m031_prop_rooftop_garden_2x1", 1, 1),
                st("m031_prop_rooftop_garden_2x1", 4, 1),
                st("m031_prop_cornice_2x1", 2, 2),
                # Warm residential brownstone facade (rows 3..6)
                st("us_win_arched", 1, 3),
                st("us_win_sash_lit", 3, 3),
                st("us_win_arched", 5, 3),
                st("us_win_bay_2x1", 1, 4),
                st("us_win_sash_lit", 4, 4),
                st("us_win_sash", 5, 4),
                st("us_win_bay_2x1", 1, 5),
                st("us_win_arched", 4, 5),
                st("us_win_sash_lit", 5, 5),
                st("us_win_sash_lit", 1, 6),
                st("us_win_sash", 3, 6),
                st("us_win_sash_lit", 5, 6),
                # Ground floor stoop + sunken garden door (row 7)
                st("us_win_sash_lit", 1, 7),
                st("us_door_stoop_2x1", 2, 7),
                st("m031_door_cellar_1x1", 5, 7),
            ],
        },

        # 15. Brick courtyard apartment block (12x9)
        {
            "id": "m031_15_brick_courtyard_apt",
            "nameKo": "적벽돌 중정 아파트 블록",
            "nameEn": "Brick Courtyard Apartment Block",
            "category": "residential",
            "style": "us_prewar",
            "interior": "apartment",
            "width": 12,
            "height": 9,
            "doorEvents": [{"x": 5, "y": 8, "w": 2, "h": 1, "label": "중정 아파트 로비"}],
            "tags": ["중정아파트", "적벽돌", "뉴욕블록", "프리워", "courtyard-apartment", "brick-block", "prewar"],
            "stamps": [
                # U-shaped courtyard massing: Left wing (x=0..3) + Right wing (x=8..11) + Recessed Center (x=4..7)
                deck("us_deck_tar", 0, 0, 4, 2),
                *walls("us_wall_brownstone", 0, 2, 8, 4),
                deck("us_deck_tar", 8, 0, 4, 2),
                *walls("us_wall_brownstone", 8, 2, 8, 4),
                deck("us_deck_tar", 4, 1, 4, 2),
                *walls("us_wall_brownstone", 4, 3, 8, 4),
                # Grounded rooftop features across wings
                st("us_prop_chimney", 1, 0),
                st("us_prop_skylight_2x1", 5, 1),
                st("us_prop_water_tower_2x2", 9, 0),
                st("m031_prop_cornice_2x1", 5, 2),
                # Left wing facade (x=1..2, rows 2..8)
                st("us_win_sash", 1, 2),
                st("us_win_sash_lit", 2, 2),
                st("us_win_bay_2x1", 1, 3),
                st("us_win_bay_2x1", 1, 4),
                st("us_win_sash_lit", 1, 5),
                st("us_win_sash", 2, 5),
                st("us_win_sash", 1, 6),
                st("us_win_sash_lit", 2, 6),
                st("us_win_arched", 1, 7),
                st("us_win_arched", 2, 7),
                st("us_win_sash_lit", 1, 8),
                st("us_win_sash", 2, 8),
                # Right wing facade (x=9..10, rows 2..8)
                st("us_win_sash_lit", 9, 2),
                st("us_win_sash", 10, 2),
                st("us_win_bay_2x1", 9, 3),
                st("us_win_bay_2x1", 9, 4),
                st("us_win_sash", 9, 5),
                st("us_win_sash_lit", 10, 5),
                st("us_win_sash_lit", 9, 6),
                st("us_win_sash", 10, 6),
                st("us_win_arched", 9, 7),
                st("us_win_arched", 10, 7),
                st("us_win_sash", 9, 8),
                st("us_win_sash_lit", 10, 8),
                # Recessed center courtyard link (x=4..7, rows 3..8)
                st("us_win_arched", 5, 3),
                st("us_win_arched", 6, 3),
                st("us_win_sash_lit", 4, 4),
                st("us_win_sash", 5, 4),
                st("us_win_sash_lit", 6, 4),
                st("us_win_sash", 7, 4),
                st("us_win_sash", 4, 5),
                st("m031_win_castiron_2x1", 5, 5),
                st("us_win_sash_lit", 7, 5),
                st("us_win_sash_lit", 4, 6),
                st("us_win_sash", 5, 6),
                st("us_win_sash", 6, 6),
                st("us_win_sash_lit", 7, 6),
                st("us_awning_green_2x1", 5, 7),
                st("us_door_lobby_2x1", 5, 8),
            ],
        },

        # 16. Historic hotel brownstone (9x10)
        {
            "id": "m031_16_historic_hotel_brownstone",
            "nameKo": "히스토릭 부티크 호텔 브라운스톤",
            "nameEn": "Historic Hotel Brownstone",
            "category": "commercial",
            "style": "us_hotel",
            "interior": "hotel",
            "width": 9,
            "height": 10,
            "doorEvents": [{"x": 3, "y": 9, "w": 2, "h": 1, "label": "부티크 호텔 로비"}],
            "tags": ["히스토릭호텔", "부티크호텔", "브라운스톤호텔", "숙박", "historic-hotel", "boutique-hotel", "brownstone"],
            "stamps": [
                *sloped_roof("us_roof_slate", 0, 0, 9, 3),
                *walls("us_wall_brownstone", 0, 3, 8, 9, include_gf=False),
                *walls("us_wall_artdeco", 0, 9, 9, 9, include_gf=True),
                # Twin slate-roof chimneys
                st("us_prop_chimney", 1, 0),
                st("us_prop_chimney", 7, 0),
                # Symmetrical boutique hotel floors (rows 3..8)
                st("us_win_arched", 1, 3),
                st("us_win_arched", 3, 3),
                st("us_win_arched", 5, 3),
                st("us_win_arched", 7, 3),
                st("us_win_sash_lit", 1, 4),
                st("us_win_bay_2x1", 3, 4),
                st("us_win_sash_lit", 6, 4),
                st("us_win_sash", 1, 5),
                st("us_win_bay_2x1", 3, 5),
                st("us_win_sash_lit", 6, 5),
                st("us_win_sash_lit", 1, 6),
                st("us_win_sash", 3, 6),
                st("us_win_sash_lit", 4, 6),
                st("us_win_sash", 6, 6),
                st("us_win_arched", 1, 7),
                st("us_win_sash_lit", 3, 7),
                st("us_win_sash_lit", 4, 7),
                st("us_win_arched", 6, 7),
                # Vintage illuminated vertical hotel blade sign on right edge (rows 5..6)
                st("m031_sign_jazz_1x2", 7, 5),
                # Blue hotel marquee canopy over lobby
                st("us_win_sash_lit", 1, 8),
                st("us_awning_blue_2x1", 3, 8),
                st("us_win_sash_lit", 6, 8),
                # 1F limestone hotel base with revolving brass lobby + lounge windows (row 9)
                st("us_win_shop_2x1", 1, 9),
                st("us_door_lobby_2x1", 3, 9),
                st("us_win_shop_2x1", 6, 9),
            ],
        },

        # 17. Bookshop-ground townhouse (7x8)
        {
            "id": "m031_17_bookshop_townhouse",
            "nameKo": "1층 서점 브라운스톤 타운하우스",
            "nameEn": "Bookshop-Ground Townhouse",
            "category": "commercial",
            "style": "us_brownstone",
            "interior": "bookstore",
            "width": 7,
            "height": 8,
            "doorEvents": [
                {"x": 3, "y": 7, "w": 1, "h": 1, "label": "서점 입구"},
                {"x": 5, "y": 7, "w": 1, "h": 1, "label": "고서 지하실"},
            ],
            "tags": ["서점", "독립서점", "타운하우스", "웨스트빌리지", "bookshop", "bookstore", "townhouse"],
            "stamps": [
                *sloped_roof("us_roof_slate", 0, 0, 7, 2),
                *walls("gl_wall_sandstone", 0, 2, 7, 7),
                # Grounded rooftop chimney
                st("us_prop_chimney", 5, 0),
                # Cozy literary West Village townhouse upper floors (rows 2..6)
                st("us_win_sash", 1, 2),
                st("us_win_sash_lit", 3, 2),
                st("us_win_sash", 5, 2),
                st("us_win_bay_2x1", 1, 3),
                st("us_win_arched", 4, 3),
                st("us_win_sash_lit", 5, 3),
                st("us_win_bay_2x1", 1, 4),
                st("us_win_sash_lit", 4, 4),
                st("us_win_sash", 5, 4),
                st("us_win_arched", 1, 5),
                st("us_win_sash_lit", 3, 5),
                st("us_win_arched", 5, 5),
                # Striped green bookshop awning above display window
                st("us_awning_green_2x1", 1, 6),
                st("us_win_sash_lit", 4, 6),
                st("us_win_sash", 5, 6),
                # 1F bookshop display + cozy wood entrance + cellar rare-books door (row 7)
                st("us_win_shop_2x1", 1, 7),
                st("us_door_porch_1x1", 3, 7),
                st("m031_door_cellar_1x1", 5, 7),
            ],
        },

        # 18. Corner pizza-under-walkup (8x9)
        {
            "id": "m031_18_corner_pizza_walkup",
            "nameKo": "코너 피자집 4층 워크업",
            "nameEn": "Corner Pizza-Under-Walkup",
            "category": "commercial",
            "style": "us_tenement",
            "interior": "restaurant",
            "width": 8,
            "height": 9,
            "doorEvents": [
                {"x": 3, "y": 8, "w": 2, "h": 1, "label": "뉴욕 피자집"},
                {"x": 6, "y": 8, "w": 1, "h": 1, "label": "워크업 현관"},
            ],
            "tags": ["뉴욕피자", "피자집", "슬라이스피자", "워크업", "코너상가", "pizza", "pizzeria", "walkup", "nyc"],
            "stamps": [
                deck("us_deck_tar", 0, 0, 8, 3),
                *walls("us_wall_brownstone", 0, 3, 8, 8),
                # Rooftop HVAC, pizza-oven brick chimney & antenna
                st("us_prop_hvac", 1, 1),
                st("us_prop_chimney", 5, 1),
                st("us_prop_antenna", 6, 0),
                st("m031_prop_cornice_2x1", 1, 2),
                st("m031_prop_cornice_2x1", 5, 2),
                # 3 upper walkup residential floors (rows 3..6)
                st("us_win_sash", 1, 3),
                st("us_win_sash_lit", 3, 3),
                st("us_win_sash", 5, 3),
                st("us_win_sash", 6, 3),
                st("us_win_sash_lit", 1, 4),
                st("us_win_sash", 3, 4),
                st("us_win_sash_lit", 5, 4),
                st("us_win_sash", 6, 4),
                st("us_win_sash", 1, 5),
                st("us_win_sash_lit", 3, 5),
                st("us_win_sash", 5, 5),
                st("us_win_sash_lit", 6, 5),
                st("us_win_sash_lit", 1, 6),
                st("us_win_sash", 3, 6),
                st("us_win_sash_lit", 5, 6),
                st("us_win_sash", 6, 6),
                # Fire escape on right side
                st("us_prop_fire_escape_1x2", 5, 3),
                st("us_prop_fire_escape_1x2", 5, 5),
                # Row 7: bright illuminated pizza sign + red-white striped pizzeria awning
                st("m031_sign_bodega_2x1", 1, 7),
                st("us_awning_red_2x1", 3, 7),
                st("us_win_sash_lit", 6, 7),
                # 1F NYC slice counter storefront + glass entrance + walkup side door (row 8)
                st("us_win_shop_2x1", 1, 8),
                st("us_door_diner_2x1", 3, 8),
                st("us_door_porch_1x1", 6, 8),
            ],
        },

        # 19. Twin fire-escape residential block (11x11)
        {
            "id": "m031_19_twin_fireescape_block",
            "nameKo": "쌍둥이 비상계단 주거 블록",
            "nameEn": "Twin Fire-Escape Residential Block",
            "category": "residential",
            "style": "us_tenement",
            "interior": "apartment",
            "width": 11,
            "height": 11,
            "doorEvents": [
                {"x": 1, "y": 10, "w": 2, "h": 1, "label": "서측 동 현관"},
                {"x": 8, "y": 10, "w": 2, "h": 1, "label": "동측 동 현관"},
            ],
            "tags": ["비상계단", "쌍둥이아파트", "적벽돌블록", "뉴욕주거", "fire-escape", "tenement-block", "apartment"],
            "stamps": [
                deck("us_deck_tar", 0, 0, 11, 3),
                *walls("us_wall_brownstone", 0, 3, 10, 11),
                # Iconic NYC rooftop silhouette: wooden water tower + stairwell penthouse + HVAC + antenna
                st("us_prop_water_tower_2x2", 1, 0),
                st("us_prop_penthouse_2x2", 5, 0),
                st("us_prop_hvac", 8, 1),
                st("us_prop_antenna", 9, 0),
                st("m031_prop_cornice_2x1", 1, 2),
                st("m031_prop_cornice_2x1", 4, 2),
                st("m031_prop_cornice_2x1", 8, 2),
                # 7 residential stories (rows 3..9)
                st("us_win_sash", 1, 3),
                st("us_win_sash_lit", 2, 3),
                st("us_win_arched", 5, 3),
                st("us_win_sash_lit", 8, 3),
                st("us_win_sash", 9, 3),
                st("us_win_sash_lit", 1, 4),
                st("us_win_sash", 2, 4),
                st("us_win_bay_2x1", 4, 4),
                st("us_win_sash", 8, 4),
                st("us_win_sash_lit", 9, 4),
                st("us_win_sash", 1, 5),
                st("us_win_sash_lit", 2, 5),
                st("us_win_bay_2x1", 4, 5),
                st("us_win_sash_lit", 8, 5),
                st("us_win_sash", 9, 5),
                st("us_win_sash", 1, 6),
                st("us_win_sash", 2, 6),
                st("us_win_bay_2x1", 4, 6),
                st("us_win_sash", 8, 6),
                st("us_win_sash_lit", 9, 6),
                st("us_win_sash_lit", 1, 7),
                st("us_win_sash", 2, 7),
                st("us_win_sash_lit", 4, 7),
                st("us_win_sash", 6, 7),
                st("us_win_sash_lit", 8, 7),
                st("us_win_sash", 9, 7),
                st("us_win_sash", 1, 8),
                st("us_win_sash_lit", 2, 8),
                st("us_win_sash", 4, 8),
                st("us_win_sash_lit", 6, 8),
                st("us_win_sash", 8, 8),
                st("us_win_sash", 9, 8),
                st("us_win_sash_lit", 1, 9),
                st("us_win_sash", 2, 9),
                st("us_win_arched", 4, 9),
                st("us_win_arched", 6, 9),
                st("us_win_sash", 8, 9),
                st("us_win_sash_lit", 9, 9),
                # Twin symmetrical wrought-iron zig-zag fire escape stacks on x=2 and x=8
                st("us_prop_fire_escape_1x2", 2, 4),
                st("us_prop_fire_escape_1x2", 2, 6),
                st("us_prop_fire_escape_1x2", 2, 8),
                st("us_prop_fire_escape_1x2", 8, 4),
                st("us_prop_fire_escape_1x2", 8, 6),
                st("us_prop_fire_escape_1x2", 8, 8),
                # Ground floor twin arched brownstone stoops + central parlor windows (row 10)
                st("us_door_stoop_2x1", 1, 10),
                st("us_win_sash_lit", 4, 10),
                st("us_win_sash", 6, 10),
                st("us_door_stoop_2x1", 8, 10),
            ],
        },

        # 20. Grand Manhattan pre-war apartment (12x12)
        {
            "id": "m031_20_grand_manhattan_prewar",
            "nameKo": "맨해튼 그랜드 프리워 아파트",
            "nameEn": "Grand Manhattan Pre-War Apartment",
            "category": "residential",
            "style": "us_prewar",
            "interior": "apartment",
            "width": 12,
            "height": 12,
            "doorEvents": [{"x": 5, "y": 11, "w": 2, "h": 1, "label": "도어맨 그랜드 로비"}],
            "tags": ["맨해튼", "프리워아파트", "센트럴파크웨스트", "도어맨", "고급아파트", "manhattan", "prewar", "doorman", "setback"],
            "stamps": [
                # Classic Manhattan setback crown (x=2..9, rows 0..3)
                deck("us_deck_conc", 2, 0, 8, 2),
                *walls("us_wall_brownstone", 2, 2, 3, 8, include_gf=False),
                # Side setback terrace decks (x=0..1 and x=10..11, rows 2..3)
                deck("us_deck_conc", 0, 2, 2, 2),
                deck("us_deck_conc", 10, 2, 2, 2),
                # Main full-width brick tower (rows 4..9) over 2-story limestone base (rows 10..11)
                *walls("us_wall_brownstone", 0, 4, 9, 12, include_gf=False),
                *walls("us_wall_artdeco", 0, 10, 11, 12, include_gf=True),
                # Crown rooftop water tower, terrace garden & brick chimney
                st("us_prop_water_tower_2x2", 3, 0),
                st("m031_prop_rooftop_garden_2x1", 6, 0),
                st("us_prop_chimney", 8, 0),
                st("m031_prop_cornice_2x1", 5, 1),
                # Penthouse setback floors (rows 2..3, x=2..9)
                st("us_win_arched", 3, 2),
                st("m031_win_castiron_2x1", 5, 2),
                st("us_win_arched", 8, 2),
                st("us_win_sash_lit", 3, 3),
                st("us_win_bay_2x1", 5, 3),
                st("us_win_sash_lit", 8, 3),
                # Main pre-war upper residential floors (rows 4..9)
                st("us_win_sash", 1, 4),
                st("us_win_bay_2x1", 2, 4),
                st("us_win_arched", 5, 4),
                st("us_win_arched", 6, 4),
                st("us_win_bay_2x1", 8, 4),
                st("us_win_sash_lit", 10, 4),
                st("us_win_sash_lit", 1, 5),
                st("us_win_bay_2x1", 2, 5),
                st("us_win_sash_lit", 5, 5),
                st("us_win_sash", 6, 5),
                st("us_win_bay_2x1", 8, 5),
                st("us_win_sash", 10, 5),
                st("us_win_sash", 1, 6),
                st("us_win_sash_lit", 2, 6),
                st("us_win_sash", 3, 6),
                st("m031_win_castiron_2x1", 5, 6),
                st("us_win_sash", 8, 6),
                st("us_win_sash_lit", 9, 6),
                st("us_win_sash_lit", 10, 6),
                st("us_win_sash_lit", 1, 7),
                st("us_win_bay_2x1", 2, 7),
                st("us_win_sash", 5, 7),
                st("us_win_sash_lit", 6, 7),
                st("us_win_bay_2x1", 8, 7),
                st("us_win_sash", 10, 7),
                st("us_win_sash", 1, 8),
                st("us_win_bay_2x1", 2, 8),
                st("us_win_arched", 5, 8),
                st("us_win_arched", 6, 8),
                st("us_win_bay_2x1", 8, 8),
                st("us_win_sash_lit", 10, 8),
                st("us_win_sash_lit", 1, 9),
                st("us_win_sash", 3, 9),
                st("us_win_sash_lit", 5, 9),
                st("us_win_sash", 6, 9),
                st("us_win_sash_lit", 8, 9),
                st("us_win_sash", 10, 9),
                # 2-story limestone base with doorman marquee canopy (row 10)
                st("us_win_arched", 1, 10),
                st("us_win_arched", 2, 10),
                st("us_win_arched", 3, 10),
                st("us_awning_blue_2x1", 5, 10),
                st("us_win_arched", 8, 10),
                st("us_win_arched", 9, 10),
                st("us_win_arched", 10, 10),
                # Ground floor grand brass revolving lobby & symmetrical parlor windows (row 11)
                st("us_win_shop_2x1", 1, 11),
                st("us_win_arched", 3, 11),
                st("us_door_lobby_2x1", 5, 11),
                st("us_win_arched", 8, 11),
                st("us_win_shop_2x1", 9, 11),
            ],
        },
    ]
    return buildings


def main() -> None:
    part_ids = build_bespoke_parts()
    print(f"[{PACK_ID}] generated {len(part_ids)} bespoke parts: {', '.join(part_ids)}")
    buildings = build_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
