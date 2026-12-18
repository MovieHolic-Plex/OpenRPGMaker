"""Pack `m077_af_urban_apartments` — Modern African Urban Apartments, Breeze-Block Flats & Mixed-Use Blocks (`af`).

Authors 6 bespoke 16px modular parts (`m077_*`) plus 20 distinct Nairobi, Lagos,
Casablanca, Addis Ababa, Dakar, Kigali, Accra & coastal African urban residential blocks:
  1. Nairobi cream-concrete 4F apartment with rooftop JoJo tanks (10x8)
  2. Lagos painted balcony apartment block (11x9)
  3. Casablanca white-and-ochre urban flat (10x9)
  4. Addis Ababa modern mid-rise condominium (12x10)
  5. Dakar pastel-stucco corner apartment (9x9)
  6. Tropical breeze-block shaded apartment (10x8)
  7. 1F-shop mixed-use concrete block (12x9)
  8. Solar-roof residential courtyard flat (12x8)
  9. Twin-wing urban housing slab (13x10)
 10. Modern gated-compound residence (11x8)
 11. Terraced hillside pastel apartment (12x10)
 12. Rooftop-satellite 5F city block (10x11)
 13. Kigali red-brick & concrete eco-apartment (10x9)
 14. Accra yellow-accent studio flat (7x8)
 15. Coastal ocean-breeze condo tower (8x11)
 16. Compact 3F neighborhood duplex block (6x6)
 17. Modern timber-louver residence (9x9)
 18. Corner pharmacy-under-flats block (10x9)
 19. High-rise urban residential tower (9x12)
 20. Flagship modern African residence block (13x12)

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m077_af_urban_apartments.py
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

PACK_ID = "m077_af_urban_apartments"
PACK_CODE = "m077"
REGION = "af"
PACK_TITLE = "아프리카 현대 도시 아파트·공동주택 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Modern African Urban Apartment Parts (`m077_*`)
# ---------------------------------------------------------------------------

def make_m077_prop_jojo_tanks_2x1() -> Image.Image:
    """32x16 Twin rooftop polyethylene JoJo water tanks on steel stand (`옥상 조조 물탱크 2x1`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 2)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 5)
    c_lo = rc("concrete", 2)

    # Left tank: classic African green JoJo tank
    g_out = rc("green", 0)
    g_dk = rc("green", 1)
    g_mid = rc("green", 2)
    g_hi = rc("green", 3)
    g_top = rc("green", 4)

    # Right tank: royal blue poly tank
    b_out = rc("blue", 0)
    b_dk = rc("blue", 1)
    b_mid = rc("blue", 3)
    b_hi = rc("blue", 4)
    b_top = rc("blue", 5)

    # Grounded steel platform frame & cast shadow (x=2..30, y=12..15)
    _fill(im, 3, 14, 30, 15, c_lo)
    _fill(im, 2, 12, 30, 14, st_out)
    _fill(im, 3, 12, 29, 13, st_hi)
    for lx in (4, 15, 16, 27):
        _fill(im, lx, 13, lx + 1, 15, st_dk)

    # Helper to draw a ribbed cylindrical poly tank at x0..x0+11, y=2..12
    def draw_tank(x0: int, out_c, dk_c, mid_c, hi_c, top_c) -> None:
        # Top cap dome (3/4 top-down ellipse)
        _fill(im, x0 + 2, 2, x0 + 9, 5, out_c)
        _fill(im, x0 + 3, 2, x0 + 8, 4, top_c)
        _fill(im, x0 + 2, 3, x0 + 9, 4, hi_c)
        # Screw hatch lid on top
        _fill(im, x0 + 4, 2, x0 + 7, 3, st_out)
        _set(im, x0 + 5, 2, st_hi)
        # Cylindrical ribbed tank body (y=4..12)
        _fill(im, x0 + 1, 4, x0 + 10, 12, out_c)
        _fill(im, x0 + 2, 4, x0 + 9, 12, mid_c)
        # Left sunlit cylindrical highlight & right shaded curvature
        _fill(im, x0 + 2, 4, x0 + 5, 12, hi_c)
        _fill(im, x0 + 3, 4, x0 + 4, 11, top_c)
        _fill(im, x0 + 8, 4, x0 + 9, 12, dk_c)
        # Horizontal structural ribbing rings
        for ry in (6, 9):
            _fill(im, x0 + 2, ry, x0 + 9, ry + 1, dk_c)
            _fill(im, x0 + 2, ry - 1, x0 + 6, ry, top_c)

    draw_tank(3, g_out, g_dk, g_mid, g_hi, g_top)
    draw_tank(18, b_out, b_dk, b_mid, b_hi, b_top)

    # Interconnecting galvanized steel header pipe across tanks (x=13..19, y=10..11)
    _fill(im, 13, 10, 19, 12, st_out)
    _fill(im, 13, 10, 19, 11, st_mid)
    _set(im, 15, 10, st_hi)
    _set(im, 17, 10, st_hi)
    return im


def make_m077_win_painted_balc_2x1() -> Image.Image:
    """32x16 Lagos/Dakar painted apartment balcony loggia with wrought railing (`채색 발코니창 2x1`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_lo = rc("concrete", 2)
    c_mid = rc("concrete", 4)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)

    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)
    y_hi = rc("yellow", 4)
    y_top = rc("yellow", 5)

    tl_out = rc("teal", 0)
    tl_mid = rc("teal", 3)
    tl_hi = rc("teal", 4)
    o_mid = rc("orange", 3)
    o_hi = rc("orange", 4)
    fg_mid = rc("foliage", 4)
    fg_hi = rc("foliage", 5)
    pk_hi = rc("pink", 4)

    # Upper concrete balcony slab overhang (x=1..31, y=0..2)
    _fill(im, 1, 0, 31, 2, cr_top)
    _fill(im, 1, 2, 31, 3, c_mid)
    _set(im, 1, 0, cr_hi)
    _set(im, 30, 0, c_lo)

    # Shaded loggia recess & sliding glass apartment doors (x=2..30, y=3..10)
    _fill(im, 2, 3, 30, 10, c_out)
    _fill(im, 3, 4, 15, 10, gl_mid)
    _fill(im, 3, 4, 15, 5, gl_dk)
    _set(im, 5, 6, gl_hi)
    _set(im, 6, 7, gl_hi)
    # Warm sunlit interior apartment window on right half
    _fill(im, 17, 4, 29, 10, y_hi)
    _fill(im, 18, 5, 28, 9, y_top)
    _fill(im, 17, 4, 29, 5, o_mid)
    # Center pier mullion
    _fill(im, 15, 3, 17, 10, cr_hi)

    # Vibrant painted balcony parapet + decorative wrought-iron balustrade (x=1..31, y=10..14)
    _fill(im, 1, 10, 31, 15, tl_out)
    # Top handrail cap
    _fill(im, 1, 10, 31, 11, cr_top)
    # Painted teal/coral geometric balcony apron & vertical spindles
    _fill(im, 2, 11, 30, 14, tl_mid)
    for sx in range(3, 29, 3):
        _fill(im, sx, 11, sx + 1, 14, tl_hi)
    # Center painted terracotta accent panel
    _fill(im, 12, 11, 20, 14, o_mid)
    _fill(im, 13, 11, 19, 13, o_hi)
    # Potted bougainvillea on left balcony edge
    _fill(im, 3, 8, 7, 11, fg_mid)
    _set(im, 4, 8, fg_hi)
    _set(im, 5, 9, pk_hi)
    _set(im, 6, 8, pk_hi)

    # Bottom slab edge & cast drop shadow
    _fill(im, 1, 14, 31, 15, cr_hi)
    _fill(im, 2, 15, 30, 16, c_lo)
    return im


def make_m077_win_breeze_loggia_2x1() -> Image.Image:
    """32x16 Tropical African perforated claustra breeze-block & louver bay (`브리즈블록 차양창 2x1`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    s_out = rc("soil", 0)
    s_dk = rc("soil", 1)
    s_mid = rc("soil", 3)
    cr_mid = rc("cream", 3)
    cr_hi = rc("cream", 5)
    cr_top = rc("cream", 6)
    c_lo = rc("concrete", 2)

    cd_dk = rc("cedar", 1)
    cd_mid = rc("cedar", 3)
    cd_hi = rc("cedar", 4)
    cd_top = rc("cedar", 5)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)

    # Sun-hood concrete brise-soleil frame (x=1..31, y=1..15)
    _fill(im, 1, 1, 31, 15, s_out)
    _fill(im, 2, 1, 30, 2, cr_top)
    _fill(im, 2, 2, 30, 3, cr_mid)

    # Left half: warm cream terracotta pierced claustra breeze-block screen (x=2..17, y=3..14)
    _fill(im, 2, 3, 17, 14, cr_hi)
    for by in (4, 9):
        for bx in (3, 8, 13):
            _fill(im, bx, by, bx + 3, by + 4, s_dk)
            # Diamond/cross claustra lattice bars
            _set(im, bx + 1, by, cr_top)
            _set(im, bx + 1, by + 3, cr_mid)
            _set(im, bx, by + 1, cr_top)
            _set(im, bx + 2, by + 2, s_mid)
            _set(im, bx + 1, by + 1, cr_hi)

    # Center concrete pier divider (x=17..19)
    _fill(im, 17, 3, 19, 14, cr_top)
    _fill(im, 18, 3, 19, 14, cr_mid)

    # Right half: cedar-shuttered ventilation window & shaded glass (x=19..30, y=3..14)
    _fill(im, 19, 3, 30, 14, gl_dk)
    _fill(im, 20, 4, 24, 13, gl_mid)
    _set(im, 21, 5, gl_hi)
    _set(im, 22, 6, gl_hi)
    # Hinged louvered timber shutter on right side (x=24..30)
    _fill(im, 24, 3, 30, 14, cd_dk)
    for sy in range(4, 13, 2):
        _fill(im, 25, sy, 29, sy + 1, cd_hi)
        _set(im, 25, sy, cd_top)
        _fill(im, 25, sy + 1, 29, sy + 2, cd_mid)

    # Bottom stone sill & shadow
    _fill(im, 1, 14, 31, 15, cr_hi)
    _fill(im, 2, 15, 30, 16, c_lo)
    return im


def make_m077_win_timber_louver_2x1() -> Image.Image:
    """32x16 Contemporary African iroko/cedar vertical timber-louver terrace bay (`우드루버 테라스창 2x1`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_lo = rc("concrete", 2)
    c_mid = rc("concrete", 4)
    w_top = rc("white", 6)

    cd_out = rc("cedar", 0)
    cd_dk = rc("cedar", 1)
    cd_mid = rc("cedar", 3)
    cd_hi = rc("cedar", 4)
    cd_top = rc("cedar", 5)

    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_hi = rc("glass", 5)
    gl_top = rc("glass", 6)
    cr_hi = rc("cream", 5)

    # Crisp modernist white concrete sun-blade frame (x=1..31, y=1..15)
    _fill(im, 1, 1, 31, 15, c_out)
    _fill(im, 2, 1, 30, 2, w_top)
    _fill(im, 2, 2, 30, 3, c_mid)

    # Wide panoramic glass terrace bay on left-center (x=2..21, y=3..13)
    _fill(im, 2, 3, 21, 13, gl_dk)
    _fill(im, 3, 4, 20, 12, gl_mid)
    _fill(im, 3, 4, 20, 5, gl_dk)
    # Warm indoor glow strip + diagonal sky reflection
    _fill(im, 12, 6, 17, 11, cr_hi)
    _set(im, 4, 6, gl_hi)
    _set(im, 5, 7, gl_top)
    _set(im, 6, 8, gl_hi)
    # Glass balcony rail across bottom of terrace (y=10..13)
    _fill(im, 3, 10, 20, 11, w_top)
    _fill(im, 3, 11, 20, 13, gl_hi)
    _fill(im, 11, 3, 12, 13, c_out)

    # Sliding warm cedar/iroko vertical timber-louver sun-screen on right (x=21..30, y=3..13)
    _fill(im, 21, 3, 30, 13, cd_out)
    for lx in range(22, 30, 2):
        _fill(im, lx, 3, lx + 1, 13, cd_hi)
        _set(im, lx, 3, cd_top)
        _set(im, lx, 4, cd_top)
        if lx + 1 < 30:
            _fill(im, lx + 1, 3, lx + 2, 13, cd_dk)
    # Mid horizontal timber transom bar
    _fill(im, 21, 8, 30, 9, cd_mid)

    # Clean bottom slab edge & cast drip shadow
    _fill(im, 1, 13, 31, 15, w_top)
    _fill(im, 2, 14, 30, 15, c_mid)
    _fill(im, 2, 15, 30, 16, c_lo)
    return im


def make_m077_prop_pharmacy_sign_2x1() -> Image.Image:
    """32x16 Corner urban African green-cross pharmacy fascia signboard (`코너 약국 간판 2x1`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    g_out = rc("green", 0)
    g_dk = rc("green", 1)
    g_mid = rc("green", 3)
    g_hi = rc("green", 4)
    g_top = rc("green", 5)
    w_top = rc("white", 6)
    cw_hi = rc("coolwhite", 4)
    c_lo = rc("concrete", 2)

    # Illuminated fascia cabinet (x=1..31, y=3..14)
    _fill(im, 1, 3, 31, 14, g_out)
    _fill(im, 2, 4, 30, 13, w_top)
    # Top & bottom emerald green trim bands
    _fill(im, 2, 4, 30, 5, g_mid)
    _fill(im, 2, 12, 30, 13, g_dk)

    # Crisp green pharmacy cross icon on left (x=4..9, y=6..11)
    _fill(im, 6, 6, 8, 11, g_mid)
    _fill(im, 4, 8, 10, 10, g_mid)
    _set(im, 6, 6, g_top)
    _set(im, 5, 8, g_hi)
    _set(im, 7, 8, g_hi)

    # Bold green "PHARMACIE" lettering bars on right (x=12..28, y=7..10)
    _fill(im, 12, 7, 17, 8, g_dk)
    _fill(im, 18, 7, 23, 8, g_mid)
    _fill(im, 24, 7, 28, 8, g_dk)
    _fill(im, 12, 9, 15, 10, g_mid)
    _fill(im, 17, 9, 22, 10, g_dk)
    _fill(im, 24, 9, 27, 10, g_mid)

    # Subtle lower bevel & grounded wall shadow
    _fill(im, 2, 13, 30, 14, cw_hi)
    _fill(im, 2, 14, 30, 15, c_lo)
    return im


def make_m077_prop_compound_gate_sign_2x1() -> Image.Image:
    """32x16 Modern African gated-compound & residence block entrance plaque (`단지 명판 2x1`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    nv_out = rc("navy", 0)
    nv_dk = rc("navy", 1)
    nv_mid = rc("navy", 2)
    o_dk = rc("orange", 2)
    o_mid = rc("orange", 3)
    o_hi = rc("orange", 4)
    y_hi = rc("yellow", 4)
    y_top = rc("yellow", 5)
    cr_top = rc("cream", 6)
    c_lo = rc("concrete", 2)

    # Terracotta-and-navy architectural canopy fascia (x=2..30, y=4..14)
    _fill(im, 2, 4, 30, 14, nv_out)
    _fill(im, 3, 4, 29, 6, o_hi)
    _fill(im, 3, 5, 29, 6, o_mid)
    _fill(im, 3, 6, 29, 13, nv_dk)
    _fill(im, 4, 7, 28, 12, nv_mid)

    # Warm gold/brass geometric sun emblem on left (x=5..8, y=8..11)
    _fill(im, 5, 8, 8, 11, y_hi)
    _set(im, 6, 8, y_top)
    _set(im, 5, 9, y_top)
    _set(im, 7, 10, o_dk)

    # Crisp cream/gold residence lettering bars (x=10..27, y=8..11)
    _fill(im, 10, 8, 15, 9, cr_top)
    _fill(im, 16, 8, 22, 9, y_top)
    _fill(im, 23, 8, 27, 9, cr_top)
    _fill(im, 10, 10, 18, 11, y_hi)
    _fill(im, 20, 10, 26, 11, y_hi)

    # Warm entrance security downlights at corners + wall drop shadow
    _set(im, 3, 13, y_top)
    _set(im, 28, 13, y_top)
    _fill(im, 3, 14, 29, 15, c_lo)
    return im


def build_bespoke_parts() -> list[str]:
    parts: list[tuple[str, Image.Image]] = [
        ("m077_prop_jojo_tanks_2x1", make_m077_prop_jojo_tanks_2x1()),
        ("m077_win_painted_balc_2x1", make_m077_win_painted_balc_2x1()),
        ("m077_win_breeze_loggia_2x1", make_m077_win_breeze_loggia_2x1()),
        ("m077_win_timber_louver_2x1", make_m077_win_timber_louver_2x1()),
        ("m077_prop_pharmacy_sign_2x1", make_m077_prop_pharmacy_sign_2x1()),
        ("m077_prop_compound_gate_sign_2x1", make_m077_prop_compound_gate_sign_2x1()),
    ]
    ids: list[str] = []
    for pid, im in parts:
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        ids.append(pid)
    return ids


# ---------------------------------------------------------------------------
# Modular Stamp Helpers
# ---------------------------------------------------------------------------

def deck(prefix: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert w >= 2 and h >= 2, f"deck {prefix} must be >= 2x2 (got {w}x{h})"
    return {
        "macro": "deck_9slice",
        "x": x, "y": y, "w": w, "h": h,
        "nw": f"{prefix}_nw", "n": f"{prefix}_n", "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w", "center": [f"{prefix}_cA", f"{prefix}_cB"], "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw", "s": f"{prefix}_s", "se": f"{prefix}_se",
    }


def sloped_roof(prefix: str, x: int, y: int, w: int, h: int) -> list[dict[str, Any]]:
    assert h >= 2 and w >= 2, f"sloped_roof {prefix} needs w>=2, h>=2"
    ops: list[dict[str, Any]] = [
        {"macro": "wall_span", "x": x, "y": y, "w": w,
         "left": f"{prefix}_ridge_l", "mids": [f"{prefix}_ridge_m"], "right": f"{prefix}_ridge_r"},
    ]
    for ry in range(y + 1, y + h - 1):
        ops.append({
            "macro": "wall_span", "x": x, "y": ry, "w": w,
            "left": f"{prefix}_slope_l",
            "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"],
            "right": f"{prefix}_slope_r",
        })
    ops.append({
        "macro": "wall_span", "x": x, "y": y + h - 1, "w": w,
        "left": f"{prefix}_eave_l", "mids": [f"{prefix}_eave_m"], "right": f"{prefix}_eave_r",
    })
    return ops


def walls(prefix: str, x: int, y0: int, y1: int, w: int, *, ground_row: bool = True) -> list[dict[str, Any]]:
    """Fill vertical wall rows from y0..y1 inclusive (gf row at y1 if ground_row)."""
    ops: list[dict[str, Any]] = []
    for gy in range(y0, y1 + 1):
        if ground_row and gy == y1:
            ops.append({
                "macro": "wall_span", "x": x, "y": gy, "w": w,
                "left": f"{prefix}_gf_l", "mids": [f"{prefix}_gf_m"], "right": f"{prefix}_gf_r",
            })
        else:
            mids = [f"{prefix}_mA", f"{prefix}_mB"] if gy % 2 == 0 else [f"{prefix}_mB", f"{prefix}_mA"]
            ops.append({
                "macro": "wall_span", "x": x, "y": gy, "w": w,
                "left": f"{prefix}_l", "mids": mids, "right": f"{prefix}_r",
            })
    return ops


def st(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Modern African Urban Apartments & Mixed-Use Residential Blocks
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Nairobi cream-concrete 4F apartment with rooftop JoJo tanks (10x8)
    s1: list[dict[str, Any]] = [
        deck("af_deck_conc", 0, 0, 10, 2),
        *walls("gl_wall_sandstone", 0, 2, 6, 10, ground_row=False),
        *walls("af_wall_conc", 0, 7, 7, 10, ground_row=True),
        # Signature rooftop twin JoJo water tanks & solar collector grounded on 10x2 deck
        st("m077_prop_jojo_tanks_2x1", 1, 0),
        st("af_prop_solar_2x1", 4, 0),
        st("m077_prop_jojo_tanks_2x1", 7, 0),
        st("m077_prop_compound_gate_sign_2x1", 4, 6),
    ]
    for wy in range(2, 6):
        s1.append(st("m077_win_painted_balc_2x1", 1, wy))
        s1.append(st("af_win_casement_lit" if wy % 2 == 0 else "af_win_louver", 4, wy))
        s1.append(st("af_win_louver" if wy % 2 == 0 else "af_win_casement_lit", 5, wy))
        s1.append(st("m077_win_painted_balc_2x1", 7, wy))
    for wx in (1, 2, 7, 8):
        s1.append(st("af_win_casement_lit" if wx in (2, 7) else "af_win_louver", wx, 6))
    s1.extend([
        st("af_win_shop_2x1", 1, 7),
        st("af_door_glass_2x1", 4, 7),
        st("af_win_louver", 7, 7),
        st("gl_door_apt_1x1", 8, 7),
    ])
    buildings.append({
        "id": "m077_nairobi_jojo_4f_apt",
        "nameKo": "나이로비 옥상 조조탱크 4층 아파트",
        "nameEn": "Nairobi Cream-Concrete 4F Apartment with Rooftop JoJo Tanks",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 8,
        "doorEvents": [
            {"x": 4, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 1, "h": 1},
        ],
        "tags": ["나이로비", "케냐", "조조물탱크", "크림콘크리트", "4층아파트", "nairobi", "kenya", "jojo-tank", "apartment"],
        "stamps": s1,
    })

    # 2. Lagos painted balcony apartment block (11x9)
    s2: list[dict[str, Any]] = [
        deck("af_deck_conc", 0, 0, 11, 2),
        *walls("af_wall_bokaap_orange", 0, 2, 7, 11, ground_row=False),
        *walls("af_wall_conc", 0, 8, 8, 11, ground_row=True),
        st("m077_prop_jojo_tanks_2x1", 1, 0),
        st("af_prop_hvac", 4, 0),
        st("af_prop_sat_dish", 6, 0),
        st("af_prop_antenna", 9, 0),
        st("af_awning_yellow_2x1", 1, 7),
    ]
    for wy in range(2, 7):
        s2.append(st("m077_win_painted_balc_2x1", 1, wy))
        s2.append(st("af_win_louver" if wy % 2 == 0 else "af_win_casement_lit", 4, wy))
        s2.append(st("m077_win_painted_balc_2x1" if wy % 2 == 1 else "m077_win_breeze_loggia_2x1", 5, wy))
        s2.append(st("m077_win_painted_balc_2x1", 8, wy))
    for wx in (4, 5, 7, 9):
        s2.append(st("af_win_casement_lit" if wx in (5, 9) else "af_win_breeze", wx, 7))
    s2.extend([
        st("af_door_shutter_2x1", 1, 8),
        st("af_door_glass_2x1", 5, 8),
        st("af_win_shop_2x1", 8, 8),
    ])
    buildings.append({
        "id": "m077_lagos_painted_balc_block",
        "nameKo": "라고스 채색 발코니 도시 아파트",
        "nameEn": "Lagos Painted Balcony Apartment Block",
        "category": "residential",
        "interior": "apartment",
        "width": 11, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 5, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["라고스", "나이지리아", "채색발코니", "공동주택", "lagos", "nigeria", "painted-balcony", "apartment"],
        "stamps": s2,
    })

    # 3. Casablanca white-and-ochre urban flat (10x9)
    s3: list[dict[str, Any]] = [
        deck("af_deck_white", 0, 0, 10, 2),
        *walls("af_wall_white", 0, 2, 6, 10, ground_row=False),
        *walls("af_wall_adobe", 0, 7, 8, 10, ground_row=True),
        st("af_prop_crenel_2x1", 1, 0),
        st("af_prop_solar_2x1", 4, 0),
        st("af_prop_sat_dish", 8, 0),
    ]
    for wy in range(2, 7):
        if wy % 2 == 0:
            s3.append(st("af_win_arch_maghreb", 1, wy))
            s3.append(st("gl_win_mashrabiya", 3, wy))
            s3.append(st("m077_win_breeze_loggia_2x1", 4, wy))
            s3.append(st("gl_win_mashrabiya", 6, wy))
            s3.append(st("af_win_arch_maghreb", 8, wy))
        else:
            s3.append(st("m077_win_breeze_loggia_2x1", 1, wy))
            s3.append(st("af_win_arch_maghreb", 4, wy))
            s3.append(st("af_win_arch_maghreb", 5, wy))
            s3.append(st("m077_win_breeze_loggia_2x1", 7, wy))
    for wx in (1, 3, 6, 8):
        s3.append(st("af_win_arch_maghreb", wx, 7))
    s3.extend([
        st("af_win_arch_maghreb", 1, 8),
        st("af_win_louver", 2, 8),
        st("af_door_carved_2x1", 4, 8),
        st("af_win_louver", 7, 8),
        st("af_win_arch_maghreb", 8, 8),
    ])
    buildings.append({
        "id": "m077_casablanca_white_ochre_flat",
        "nameKo": "카사블랑카 백색·황토 도시 아파트",
        "nameEn": "Casablanca White-and-Ochre Urban Flat",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["카사블랑카", "모로코", "마그레브", "백색황토", "casablanca", "morocco", "maghreb", "flat"],
        "stamps": s3,
    })

    # 4. Addis Ababa modern mid-rise condominium (12x10)
    s4: list[dict[str, Any]] = [
        # Flanking blue-tin sloped roof wings + central concrete service deck (all >= 2 roof rows)
        *sloped_roof("af_roof_tin_blue", 0, 0, 4, 2),
        deck("af_deck_conc", 4, 0, 4, 2),
        *sloped_roof("af_roof_tin_blue", 8, 0, 4, 2),
        *walls("af_wall_conc", 0, 2, 8, 12, ground_row=False),
        *walls("gl_wall_sandstone", 0, 9, 9, 12, ground_row=True),
        st("m077_prop_jojo_tanks_2x1", 5, 0),
        st("m077_prop_compound_gate_sign_2x1", 5, 8),
    ]
    for wy in range(2, 8):
        s4.append(st("m077_win_painted_balc_2x1", 1, wy))
        s4.append(st("af_win_casement_lit" if wy % 2 == 0 else "af_win_casement", 4, wy))
        s4.append(st("af_win_breeze", 5, wy))
        s4.append(st("af_win_breeze", 6, wy))
        s4.append(st("af_win_casement" if wy % 2 == 0 else "af_win_casement_lit", 7, wy))
        s4.append(st("m077_win_painted_balc_2x1", 9, wy))
    for wx in (1, 3, 8, 10):
        s4.append(st("af_win_louver", wx, 8))
    s4.extend([
        st("af_door_glass_2x1", 2, 9),
        st("af_win_shop_2x1", 5, 9),
        st("af_door_glass_2x1", 8, 9),
    ])
    buildings.append({
        "id": "m077_addis_midrise_condo",
        "nameKo": "아디스아바바 현대 중층 콘도미니엄",
        "nameEn": "Addis Ababa Modern Mid-Rise Condominium",
        "category": "residential",
        "interior": "apartment",
        "width": 12, "height": 10,
        "doorEvents": [
            {"x": 2, "y": 9, "w": 2, "h": 1},
            {"x": 8, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["아디스아바바", "에티오피아", "콘도미니엄", "중층아파트", "addis-ababa", "ethiopia", "condominium"],
        "stamps": s4,
    })

    # 5. Dakar pastel-stucco corner apartment (9x9)
    s5: list[dict[str, Any]] = [
        # Taller left corner volume (x=0..5, roof y=0..1, walls y=2..7)
        deck("af_deck_ochre", 0, 0, 6, 2),
        *walls("af_wall_bokaap_teal", 0, 2, 7, 6, ground_row=False),
        # Stepped right coastal terrace wing (x=6..8, roof y=2..3, walls y=4..7)
        deck("af_deck_white", 6, 2, 3, 2),
        *walls("af_wall_bokaap_teal", 6, 4, 7, 3, ground_row=False),
        # Unified ochre ground-floor base (x=0..8, y=8)
        *walls("af_wall_adobe", 0, 8, 8, 9, ground_row=True),
        st("af_prop_water_tank", 1, 0),
        st("af_prop_solar_2x1", 3, 0),
        st("af_prop_sat_dish", 7, 2),
        st("af_awning_teal_2x1", 1, 7),
    ]
    for wy in range(2, 7):
        s5.append(st("m077_win_painted_balc_2x1" if wy % 2 == 0 else "m077_win_breeze_loggia_2x1", 1, wy))
        s5.append(st("af_win_casement_lit" if wy % 2 == 1 else "af_win_louver", 4, wy))
    for wy in range(4, 8):
        s5.append(st("af_win_louver" if wy % 2 == 0 else "af_win_casement_lit", 7, wy))
    s5.extend([
        st("af_win_breeze", 4, 7),
        st("af_door_shutter_2x1", 1, 8),
        st("af_door_arch_1x1", 4, 8),
        st("af_win_shop_2x1", 6, 8),
    ])
    buildings.append({
        "id": "m077_dakar_pastel_corner_apt",
        "nameKo": "다카르 파스텔 스타코 코너 아파트",
        "nameEn": "Dakar Pastel-Stucco Corner Apartment",
        "category": "residential",
        "interior": "apartment",
        "width": 9, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 4, "y": 8, "w": 1, "h": 1},
        ],
        "tags": ["다카르", "세네갈", "파스텔", "코너아파트", "dakar", "senegal", "pastel", "corner-apartment"],
        "stamps": s5,
    })

    # 6. Tropical breeze-block shaded apartment (10x8)
    s6: list[dict[str, Any]] = [
        deck("gl_deck_sand", 0, 0, 10, 2),
        *walls("gl_wall_civic_white", 0, 2, 6, 10, ground_row=False),
        *walls("af_wall_adobe", 0, 7, 7, 10, ground_row=True),
        st("af_prop_water_tank", 1, 0),
        st("gl_prop_skylight_2x1", 4, 0),
        st("af_prop_hvac", 8, 0),
    ]
    for wy in range(2, 7):
        s6.append(st("m077_win_breeze_loggia_2x1", 1, wy))
        s6.append(st("af_win_breeze", 4, wy))
        s6.append(st("af_win_breeze", 5, wy))
        s6.append(st("m077_win_breeze_loggia_2x1", 7, wy))
    s6.extend([
        st("af_win_breeze", 1, 7),
        st("af_win_louver", 2, 7),
        st("af_door_carved_2x1", 4, 7),
        st("af_win_louver", 7, 7),
        st("af_win_breeze", 8, 7),
    ])
    buildings.append({
        "id": "m077_breeze_block_shaded_apt",
        "nameKo": "열대 브리즈블록 차양 아파트",
        "nameEn": "Tropical Breeze-Block Shaded Apartment",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["브리즈블록", "클라우스트라", "열대모더니즘", "차양아파트", "breeze-block", "claustra", "tropical-modern"],
        "stamps": s6,
    })

    # 7. 1F-shop mixed-use concrete block (12x9)
    s7: list[dict[str, Any]] = [
        deck("af_deck_conc", 0, 0, 12, 2),
        *walls("gl_wall_panelka", 0, 2, 6, 12, ground_row=False),
        *walls("af_wall_conc", 0, 7, 8, 12, ground_row=True),
        st("m077_prop_jojo_tanks_2x1", 1, 0),
        st("af_prop_solar_2x1", 5, 0),
        st("af_prop_sat_dish", 9, 0),
        st("af_prop_hvac", 10, 0),
        # Ground-level commercial fascia awnings & market signboard
        st("af_awning_red_2x1", 1, 7),
        st("af_sign_market_2x1", 5, 7),
        st("af_awning_yellow_2x1", 9, 7),
    ]
    for wy in range(2, 7):
        s7.append(st("m077_win_painted_balc_2x1", 1, wy))
        s7.append(st("af_win_casement_lit" if wy % 2 == 0 else "af_win_louver", 4, wy))
        s7.append(st("m077_win_breeze_loggia_2x1", 5, wy))
        s7.append(st("af_win_louver" if wy % 2 == 0 else "af_win_casement_lit", 7, wy))
        s7.append(st("m077_win_painted_balc_2x1", 9, wy))
    for wx in (3, 8):
        s7.append(st("af_win_casement_lit", wx, 7))
    s7.extend([
        st("af_door_shutter_2x1", 1, 8),
        st("af_win_shop_2x1", 3, 8),
        st("gl_door_apt_1x1", 6, 8),
        st("af_win_shop_2x1", 7, 8),
        st("af_door_shutter_2x1", 9, 8),
    ])
    buildings.append({
        "id": "m077_mixed_use_shop_block",
        "nameKo": "1층 상가 주상복합 콘크리트 블록",
        "nameEn": "1F-Shop Mixed-Use Concrete Block",
        "category": "mixed",
        "interior": "apartment",
        "width": 12, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 6, "y": 8, "w": 1, "h": 1},
            {"x": 9, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["주상복합", "1층상가", "상가주택", "도심블록", "mixed-use", "shop-under-flats", "concrete"],
        "stamps": s7,
    })

    # 8. Solar-roof residential courtyard flat (12x8)
    s8: list[dict[str, Any]] = [
        # Left & right ochre courtyard wings (x=0..3 and x=8..11, deck y=0..1, walls y=2..7)
        deck("af_deck_ochre", 0, 0, 4, 2),
        deck("af_deck_ochre", 8, 0, 4, 2),
        *walls("gl_wall_sandstone", 0, 2, 7, 4, ground_row=True),
        *walls("gl_wall_sandstone", 8, 2, 7, 4, ground_row=True),
        # Recessed central solar-topped courtyard core (x=4..7, deck y=2..3, walls y=4..7)
        deck("af_deck_conc", 4, 2, 4, 2),
        *walls("af_wall_white", 4, 4, 7, 4, ground_row=True),
        # Rooftop solar arrays grounded cleanly across all three decks
        st("af_prop_solar_2x1", 1, 0),
        st("af_prop_solar_2x1", 9, 0),
        st("gl_prop_solar_2x1", 5, 2),
        st("m077_prop_compound_gate_sign_2x1", 5, 6),
    ]
    for wy in range(2, 7):
        s8.append(st("m077_win_breeze_loggia_2x1", 1, wy))
        s8.append(st("m077_win_breeze_loggia_2x1", 9, wy))
    for wy in range(4, 6):
        s8.append(st("m077_win_timber_louver_2x1", 5, wy))
    s8.extend([
        st("af_door_arch_1x1", 1, 7),
        st("af_win_louver", 2, 7),
        st("af_door_glass_2x1", 5, 7),
        st("af_win_louver", 9, 7),
        st("af_door_arch_1x1", 10, 7),
    ])
    buildings.append({
        "id": "m077_solar_courtyard_flat",
        "nameKo": "태양광 옥상 중정형 공동주택",
        "nameEn": "Solar-Roof Residential Courtyard Flat",
        "category": "residential",
        "interior": "apartment",
        "width": 12, "height": 8,
        "doorEvents": [
            {"x": 1, "y": 7, "w": 1, "h": 1},
            {"x": 5, "y": 7, "w": 2, "h": 1},
            {"x": 10, "y": 7, "w": 1, "h": 1},
        ],
        "tags": ["태양광", "중정형", "친환경아파트", "에코주택", "solar", "courtyard", "eco-flat"],
        "stamps": s8,
    })

    # 9. Twin-wing urban housing slab (13x10)
    s9: list[dict[str, Any]] = [
        # Left & right twin residential slabs (x=0..4 and x=8..12, deck y=0..1, walls y=2..8)
        deck("af_deck_conc", 0, 0, 5, 2),
        deck("af_deck_conc", 8, 0, 5, 2),
        *walls("af_wall_conc", 0, 2, 8, 5, ground_row=False),
        *walls("af_wall_conc", 8, 2, 8, 5, ground_row=False),
        # Recessed central terracotta stairwell core (x=5..7, deck y=2..3, walls y=4..8)
        deck("gl_deck_conc", 5, 2, 3, 2),
        *walls("af_wall_bokaap_orange", 5, 4, 8, 3, ground_row=False),
        # Unified ground-floor lobby podium (x=0..12, y=9)
        *walls("af_wall_conc", 0, 9, 9, 13, ground_row=True),
        st("m077_prop_jojo_tanks_2x1", 1, 0),
        st("m077_prop_jojo_tanks_2x1", 10, 0),
        st("af_prop_antenna", 6, 2),
    ]
    for wy in range(2, 9):
        s9.append(st("m077_win_painted_balc_2x1", 1, wy))
        s9.append(st("af_win_louver" if wy % 2 == 0 else "af_win_casement_lit", 3, wy))
        s9.append(st("af_win_louver" if wy % 2 == 1 else "af_win_casement_lit", 9, wy))
        s9.append(st("m077_win_painted_balc_2x1", 10, wy))
    for wy in range(4, 9):
        s9.append(st("af_win_breeze", 6, wy))
    s9.extend([
        st("af_door_glass_2x1", 1, 9),
        st("af_win_shop_2x1", 5, 9),
        st("af_door_glass_2x1", 10, 9),
    ])
    buildings.append({
        "id": "m077_twin_wing_housing_slab",
        "nameKo": "쌍익 도시형 공동주택 판상블록",
        "nameEn": "Twin-Wing Urban Housing Slab",
        "category": "residential",
        "interior": "apartment",
        "width": 13, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 2, "h": 1},
            {"x": 10, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["쌍익아파트", "판상형", "도시공동주택", "계단실코어", "twin-wing", "housing-slab", "apartment"],
        "stamps": s9,
    })

    # 10. Modern gated-compound residence (11x8)
    s10: list[dict[str, Any]] = [
        *sloped_roof("af_roof_terra", 0, 0, 11, 2),
        *walls("gl_wall_sandstone", 0, 2, 6, 11, ground_row=False),
        *walls("af_wall_conc", 0, 7, 7, 11, ground_row=True),
        st("m077_prop_compound_gate_sign_2x1", 4, 6),
    ]
    for wy in range(2, 6):
        s10.append(st("m077_win_timber_louver_2x1", 1, wy))
        s10.append(st("af_win_casement_lit" if wy % 2 == 0 else "af_win_louver", 4, wy))
        s10.append(st("af_win_casement_lit" if wy % 2 == 1 else "af_win_louver", 6, wy))
        s10.append(st("m077_win_timber_louver_2x1", 8, wy))
    for wx in (1, 2, 8, 9):
        s10.append(st("af_win_casement_lit" if wx in (2, 8) else "af_win_louver", wx, 6))
    s10.extend([
        st("af_win_louver", 1, 7),
        st("af_win_casement_lit", 2, 7),
        st("gl_door_civic_2x1", 4, 7),
        st("af_win_casement_lit", 8, 7),
        st("af_win_louver", 9, 7),
    ])
    buildings.append({
        "id": "m077_gated_compound_residence",
        "nameKo": "현대 게이티드 컴파운드 레지던스",
        "nameEn": "Modern Gated-Compound Residence",
        "category": "residential",
        "interior": "apartment",
        "width": 11, "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["게이티드컴파운드", "고급레지던스", "킬리마니", "샌튼", "gated-compound", "residence", "terracotta-roof"],
        "stamps": s10,
    })

    # 11. Terraced hillside pastel apartment (12x10)
    s11: list[dict[str, Any]] = [
        # Top left pastel tier (x=0..5, deck y=0..1, walls y=2..3)
        deck("af_deck_white", 0, 0, 6, 2),
        *walls("af_wall_bokaap_teal", 0, 2, 3, 6, ground_row=False),
        # Mid terrace step (x=6..8, deck y=2..3) + combined mid shaft (x=0..8, walls y=4..6)
        deck("af_deck_white", 6, 2, 3, 2),
        *walls("af_wall_bokaap_teal", 0, 4, 6, 9, ground_row=False),
        # Lower right terrace step (x=9..11, deck y=5..6) + unified white base (x=0..11, walls y=7..9)
        deck("af_deck_white", 9, 5, 3, 2),
        *walls("af_wall_white", 0, 7, 9, 12, ground_row=True),
        st("af_prop_solar_2x1", 2, 0),
        st("af_prop_water_tank", 7, 2),
        st("af_prop_sat_dish", 10, 5),
    ]
    for wy in range(2, 4):
        s11.append(st("m077_win_painted_balc_2x1", 1, wy))
        s11.append(st("af_win_arch_maghreb", 4, wy))
    for wy in range(4, 7):
        s11.append(st("m077_win_painted_balc_2x1", 1, wy))
        s11.append(st("af_win_casement_lit" if wy % 2 == 0 else "af_win_louver", 4, wy))
        s11.append(st("m077_win_breeze_loggia_2x1", 6, wy))
    for wy in (7, 8):
        s11.append(st("af_win_arch_maghreb", 1, wy))
        s11.append(st("m077_win_painted_balc_2x1", 3, wy))
        s11.append(st("af_win_casement_lit", 6, wy))
        s11.append(st("m077_win_breeze_loggia_2x1", 9, wy))
    s11.extend([
        st("af_door_arch_1x1", 1, 9),
        st("af_door_glass_2x1", 5, 9),
        st("af_win_shop_2x1", 9, 9),
    ])
    buildings.append({
        "id": "m077_terraced_hillside_pastel",
        "nameKo": "언덕 계단식 파스텔 테라스 아파트",
        "nameEn": "Terraced Hillside Pastel Apartment",
        "category": "residential",
        "interior": "apartment",
        "width": 12, "height": 10,
        "doorEvents": [
            {"x": 1, "y": 9, "w": 1, "h": 1},
            {"x": 5, "y": 9, "w": 2, "h": 1},
        ],
        "tags": ["언덕아파트", "계단식", "파스텔", "케이프타운", "알제", "terraced", "hillside", "pastel"],
        "stamps": s11,
    })

    # 12. Rooftop-satellite 5F city block (10x11)
    s12: list[dict[str, Any]] = [
        deck("af_deck_conc", 0, 0, 10, 2),
        *walls("gl_wall_panelka", 0, 2, 9, 10, ground_row=False),
        *walls("af_wall_conc", 0, 10, 10, 10, ground_row=True),
        # Authentic urban skyline of rooftop satellite dishes, JoJo tanks & antenna
        st("af_prop_sat_dish", 1, 0),
        st("m077_prop_jojo_tanks_2x1", 3, 0),
        st("af_prop_antenna", 5, 0),
        st("af_prop_sat_dish", 6, 0),
        st("af_prop_hvac", 8, 0),
        st("af_awning_red_2x1", 1, 9),
    ]
    for wy in range(2, 9):
        if wy % 2 == 0:
            s12.append(st("m077_win_painted_balc_2x1", 1, wy))
            s12.append(st("af_win_casement_lit", 4, wy))
            s12.append(st("af_win_casement", 5, wy))
            s12.append(st("m077_win_painted_balc_2x1", 7, wy))
        else:
            s12.append(st("af_win_louver", 1, wy))
            s12.append(st("af_win_casement_lit", 2, wy))
            s12.append(st("m077_win_breeze_loggia_2x1", 4, wy))
            s12.append(st("af_win_casement", 7, wy))
            s12.append(st("af_win_louver", 8, wy))
    for wx in (4, 5, 7, 8):
        s12.append(st("af_win_casement_lit" if wx in (4, 7) else "af_win_louver", wx, 9))
    s12.extend([
        st("af_door_shutter_2x1", 1, 10),
        st("af_door_glass_2x1", 4, 10),
        st("af_win_shop_2x1", 7, 10),
    ])
    buildings.append({
        "id": "m077_rooftop_sat_5f_block",
        "nameKo": "옥상 위성안테나 5층 도심 아파트",
        "nameEn": "Rooftop-Satellite 5F City Block",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 11,
        "doorEvents": [
            {"x": 1, "y": 10, "w": 2, "h": 1},
            {"x": 4, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["위성안테나", "5층아파트", "도심공동주택", "고밀도", "satellite-dish", "5f-block", "urban-apartment"],
        "stamps": s12,
    })

    # 13. Kigali red-brick & concrete eco-apartment (10x9)
    s13: list[dict[str, Any]] = [
        deck("gl_deck_conc", 0, 0, 10, 2),
        # Kigali signature red-earth brick + exposed concrete slab horizontal banding
        *walls("af_wall_adobe", 0, 2, 3, 10, ground_row=False),
        *walls("af_wall_conc", 0, 4, 4, 10, ground_row=False),
        *walls("af_wall_adobe", 0, 5, 6, 10, ground_row=False),
        *walls("af_wall_conc", 0, 7, 8, 10, ground_row=True),
        st("af_prop_solar_2x1", 2, 0),
        st("gl_prop_skylight_2x1", 5, 0),
        st("af_prop_water_tank", 8, 0),
    ]
    for wy in range(2, 8):
        if wy in (2, 5, 7):
            s13.append(st("m077_win_timber_louver_2x1", 1, wy))
            s13.append(st("af_win_breeze", 4, wy))
            s13.append(st("af_win_breeze", 5, wy))
            s13.append(st("m077_win_timber_louver_2x1", 7, wy))
        else:
            s13.append(st("m077_win_breeze_loggia_2x1", 1, wy))
            s13.append(st("af_win_casement_lit", 4, wy))
            s13.append(st("af_win_louver", 5, wy))
            s13.append(st("m077_win_breeze_loggia_2x1", 7, wy))
    s13.extend([
        st("af_win_breeze", 1, 8),
        st("af_win_louver", 2, 8),
        st("af_door_glass_2x1", 4, 8),
        st("af_win_louver", 7, 8),
        st("af_win_breeze", 8, 8),
    ])
    buildings.append({
        "id": "m077_kigali_brick_eco_apt",
        "nameKo": "키갈리 적벽돌·콘크리트 에코 아파트",
        "nameEn": "Kigali Red-Brick & Concrete Eco-Apartment",
        "category": "residential",
        "interior": "apartment",
        "width": 10, "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["키갈리", "르완다", "적벽돌", "에코아파트", "친환경", "kigali", "rwanda", "brick", "eco-apartment"],
        "stamps": s13,
    })

    # 14. Accra yellow-accent studio flat (7x8)
    s14: list[dict[str, Any]] = [
        deck("af_deck_conc", 0, 0, 7, 2),
        *walls("af_wall_conc", 0, 2, 6, 7, ground_row=False),
        *walls("af_wall_bokaap_orange", 0, 7, 7, 7, ground_row=True),
        st("m077_prop_jojo_tanks_2x1", 1, 0),
        st("af_prop_sat_dish", 5, 0),
        st("af_awning_yellow_2x1", 1, 6),
        st("af_awning_yellow_2x1", 4, 6),
    ]
    for wy in range(2, 6):
        s14.append(st("m077_win_painted_balc_2x1", 1, wy))
        s14.append(st("af_win_casement_lit" if wy % 2 == 0 else "af_win_louver", 4, wy))
        s14.append(st("af_win_breeze", 5, wy))
    s14.extend([
        st("af_door_glass_2x1", 1, 7),
        st("af_win_shop_2x1", 4, 7),
    ])
    buildings.append({
        "id": "m077_accra_yellow_studio_flat",
        "nameKo": "아크라 옐로우 포인트 스튜디오 플랫",
        "nameEn": "Accra Yellow-Accent Studio Flat",
        "category": "residential",
        "interior": "apartment",
        "width": 7, "height": 8,
        "doorEvents": [{"x": 1, "y": 7, "w": 2, "h": 1}],
        "tags": ["아크라", "가나", "스튜디오", "옐로우포인트", "accra", "ghana", "studio-flat", "yellow-accent"],
        "stamps": s14,
    })

    # 15. Coastal ocean-breeze condo tower (8x11)
    s15: list[dict[str, Any]] = [
        deck("af_deck_white", 0, 0, 8, 2),
        *walls("af_wall_white", 0, 2, 9, 8, ground_row=False),
        *walls("af_wall_bokaap_teal", 0, 10, 10, 8, ground_row=True),
        st("gl_prop_penthouse_2x2", 3, 0),
        st("af_prop_hvac", 1, 0),
        st("af_prop_sat_dish", 6, 0),
    ]
    for wy in range(2, 10):
        if wy % 2 == 0:
            s15.append(st("m077_win_painted_balc_2x1", 1, wy))
            s15.append(st("gl_win_ribbon", 3, wy))
            s15.append(st("gl_win_ribbon", 4, wy))
            s15.append(st("m077_win_painted_balc_2x1", 5, wy))
        else:
            s15.append(st("m077_win_breeze_loggia_2x1", 1, wy))
            s15.append(st("af_win_casement_lit", 3, wy))
            s15.append(st("af_win_louver", 4, wy))
            s15.append(st("m077_win_breeze_loggia_2x1", 5, wy))
    s15.extend([
        st("af_win_louver", 1, 10),
        st("af_door_glass_2x1", 3, 10),
        st("af_win_louver", 6, 10),
    ])
    buildings.append({
        "id": "m077_coastal_ocean_breeze_condo",
        "nameKo": "해안 오션브리즈 콘도 타워",
        "nameEn": "Coastal Ocean-Breeze Condo Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 8, "height": 11,
        "doorEvents": [{"x": 3, "y": 10, "w": 2, "h": 1}],
        "tags": ["해안콘도", "오션브리즈", "몸바사", "다르에스살람", "coastal", "ocean-breeze", "condo-tower"],
        "stamps": s15,
    })

    # 16. Compact 3F neighborhood duplex block (6x6)
    s16: list[dict[str, Any]] = [
        *sloped_roof("af_roof_tin_rust", 0, 0, 6, 2),
        *walls("gl_wall_sandstone", 0, 2, 5, 6, ground_row=True),
        st("af_win_louver", 1, 2),
        st("af_win_casement_lit", 2, 2),
        st("af_win_casement", 3, 2),
        st("af_win_louver", 4, 2),
        st("m077_win_breeze_loggia_2x1", 1, 3),
        st("m077_win_breeze_loggia_2x1", 3, 3),
        st("af_win_casement_lit", 1, 4),
        st("af_win_breeze", 2, 4),
        st("af_win_breeze", 3, 4),
        st("af_win_casement", 4, 4),
        st("gl_door_apt_1x1", 1, 5),
        st("af_win_casement_lit", 2, 5),
        st("af_win_casement", 3, 5),
        st("gl_door_apt_1x1", 4, 5),
    ]
    buildings.append({
        "id": "m077_compact_3f_duplex_block",
        "nameKo": "콤팩트 3층 근린 듀플렉스 주택",
        "nameEn": "Compact 3F Neighborhood Duplex Block",
        "category": "residential",
        "interior": "apartment",
        "width": 6, "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 1, "h": 1},
            {"x": 4, "y": 5, "w": 1, "h": 1},
        ],
        "tags": ["콤팩트", "3층주택", "듀플렉스", "근린주거", "compact", "3f-duplex", "neighborhood"],
        "stamps": s16,
    })

    # 17. Modern timber-louver residence (9x9)
    s17: list[dict[str, Any]] = [
        deck("gl_deck_conc", 0, 0, 9, 2),
        *walls("gl_wall_civic_white", 0, 2, 7, 9, ground_row=False),
        *walls("af_wall_conc", 0, 8, 8, 9, ground_row=True),
        st("af_prop_solar_2x1", 2, 0),
        st("gl_prop_solar_2x1", 5, 0),
        st("af_prop_hvac", 1, 1),
        st("m077_prop_compound_gate_sign_2x1", 4, 7),
    ]
    for wy in range(2, 7):
        if wy % 2 == 0:
            s17.append(st("m077_win_timber_louver_2x1", 1, wy))
            s17.append(st("gl_win_ribbon", 4, wy))
            s17.append(st("m077_win_timber_louver_2x1", 6, wy))
        else:
            s17.append(st("gl_win_ribbon", 1, wy))
            s17.append(st("m077_win_timber_louver_2x1", 3, wy))
            s17.append(st("m077_win_timber_louver_2x1", 6, wy))
    for wx in (1, 2, 7):
        s17.append(st("af_win_louver", wx, 7))
    s17.extend([
        st("af_win_shop_2x1", 1, 8),
        st("af_door_glass_2x1", 4, 8),
        st("af_win_shop_2x1", 6, 8),
    ])
    buildings.append({
        "id": "m077_timber_louver_residence",
        "nameKo": "모던 우드루버 아프리카 레지던스",
        "nameEn": "Modern Timber-Louver Residence",
        "category": "residential",
        "interior": "apartment",
        "width": 9, "height": 9,
        "doorEvents": [{"x": 4, "y": 8, "w": 2, "h": 1}],
        "tags": ["우드루버", "목재차양", "모던레지던스", "친환경주거", "timber-louver", "modern-residence"],
        "stamps": s17,
    })

    # 18. Corner pharmacy-under-flats block (10x9)
    s18: list[dict[str, Any]] = [
        deck("af_deck_conc", 0, 0, 10, 2),
        *walls("af_wall_bokaap_teal", 0, 2, 6, 10, ground_row=False),
        *walls("af_wall_white", 0, 7, 8, 10, ground_row=True),
        st("m077_prop_jojo_tanks_2x1", 2, 0),
        st("af_prop_sat_dish", 5, 0),
        st("af_prop_hvac", 7, 0),
        # Ground-floor pharmacy green-cross fascia signage & teal awning
        st("m077_prop_pharmacy_sign_2x1", 1, 7),
        st("af_awning_teal_2x1", 4, 7),
        st("gl_sign_hospital_1x1", 7, 7),
    ]
    for wy in range(2, 7):
        s18.append(st("m077_win_painted_balc_2x1", 1, wy))
        s18.append(st("af_win_casement_lit" if wy % 2 == 0 else "af_win_louver", 4, wy))
        s18.append(st("af_win_breeze", 5, wy))
        s18.append(st("m077_win_breeze_loggia_2x1", 7, wy))
    s18.extend([
        st("af_win_casement_lit", 8, 7),
        st("af_door_glass_2x1", 1, 8),
        st("af_win_shop_2x1", 4, 8),
        st("af_win_louver", 7, 8),
        st("gl_door_apt_1x1", 8, 8),
    ])
    buildings.append({
        "id": "m077_corner_pharmacy_flats",
        "nameKo": "코너 약국 주상복합 아파트",
        "nameEn": "Corner Pharmacy-Under-Flats Block",
        "category": "mixed",
        "interior": "pharmacy",
        "width": 10, "height": 9,
        "doorEvents": [
            {"x": 1, "y": 8, "w": 2, "h": 1},
            {"x": 8, "y": 8, "w": 1, "h": 1},
        ],
        "tags": ["약국", "주상복합", "코너상가", "생활밀착", "pharmacy", "pharmacie", "corner-block", "mixed-use"],
        "stamps": s18,
    })

    # 19. High-rise urban residential tower (9x12)
    s19: list[dict[str, Any]] = [
        deck("gl_deck_steel", 0, 0, 9, 2),
        *walls("af_wall_glass", 0, 2, 9, 9, ground_row=False),
        *walls("af_wall_conc", 0, 10, 11, 9, ground_row=True),
        st("af_prop_antenna", 1, 0),
        st("gl_prop_penthouse_2x2", 3, 0),
        st("m077_prop_jojo_tanks_2x1", 6, 0),
        st("m077_prop_compound_gate_sign_2x1", 3, 10),
    ]
    for wy in range(2, 10):
        if wy % 2 == 0:
            s19.append(st("m077_win_timber_louver_2x1", 1, wy))
            s19.append(st("gl_win_ribbon", 4, wy))
            s19.append(st("m077_win_timber_louver_2x1", 6, wy))
        else:
            s19.append(st("gl_win_ribbon", 1, wy))
            s19.append(st("gl_win_ribbon", 2, wy))
            s19.append(st("m077_win_painted_balc_2x1", 3, wy))
            s19.append(st("gl_win_ribbon", 6, wy))
            s19.append(st("gl_win_ribbon", 7, wy))
    for wx in (1, 2, 6, 7):
        s19.append(st("af_win_louver" if wx in (1, 7) else "af_win_casement_lit", wx, 10))
    s19.extend([
        st("af_win_shop_2x1", 1, 11),
        st("gl_door_terminal_2x1", 3, 11),
        st("af_win_shop_2x1", 6, 11),
    ])
    buildings.append({
        "id": "m077_highrise_residential_tower",
        "nameKo": "고층 도시 주거 타워 아파트",
        "nameEn": "High-Rise Urban Residential Tower",
        "category": "residential",
        "interior": "apartment",
        "width": 9, "height": 12,
        "doorEvents": [{"x": 3, "y": 11, "w": 2, "h": 1}],
        "tags": ["고층아파트", "주거타워", "어퍼힐", "빅토리아아일랜드", "high-rise", "residential-tower", "glass-condo"],
        "stamps": s19,
    })

    # 20. Flagship modern African residence block (13x12)
    s20: list[dict[str, Any]] = [
        # Central flagship residence tower (x=3..9, ochre deck y=0..1, sandstone shaft y=2..8)
        deck("af_deck_ochre", 3, 0, 7, 2),
        *walls("gl_wall_sandstone", 3, 2, 8, 7, ground_row=False),
        # Stepped flanking warm-adobe residential wings (x=0..2 and x=10..12, white deck y=4..5, walls y=6..8)
        deck("af_deck_white", 0, 4, 3, 2),
        deck("af_deck_white", 10, 4, 3, 2),
        *walls("af_wall_adobe", 0, 6, 8, 3, ground_row=False),
        *walls("af_wall_adobe", 10, 6, 8, 3, ground_row=False),
        # Grand 3-row modern concrete podium (x=0..12, y=9..11)
        *walls("af_wall_conc", 0, 9, 11, 13, ground_row=True),
        # Rooftop penthouse & JoJo water tanks grounded strictly inside solid deck parapets
        st("gl_prop_penthouse_2x2", 4, 0),
        st("m077_prop_jojo_tanks_2x1", 7, 0),
        st("af_prop_water_tank", 1, 4),
        st("af_prop_sat_dish", 11, 4),
        # Grand compound entrance plaque & flanking retail awnings
        st("af_awning_yellow_2x1", 1, 10),
        st("m077_prop_compound_gate_sign_2x1", 5, 10),
        st("af_awning_teal_2x1", 10, 10),
    ]
    for wy in range(2, 9):
        if wy % 2 == 0:
            s20.append(st("m077_win_timber_louver_2x1", 4, wy))
            s20.append(st("af_win_breeze", 6, wy))
            s20.append(st("m077_win_timber_louver_2x1", 7, wy))
        else:
            s20.append(st("m077_win_breeze_loggia_2x1", 4, wy))
            s20.append(st("af_win_casement_lit", 6, wy))
            s20.append(st("m077_win_breeze_loggia_2x1", 7, wy))
    for wy in range(6, 9):
        s20.append(st("af_win_arch_maghreb" if wy % 2 == 0 else "af_win_louver", 1, wy))
        s20.append(st("af_win_arch_maghreb" if wy % 2 == 0 else "af_win_louver", 11, wy))
    for wx in (1, 2, 4, 6, 8, 10, 11):
        s20.append(st("af_win_louver" if wx in (1, 11) else "af_win_casement_lit", wx, 9))
    for wx in (3, 4, 8, 9):
        s20.append(st("af_win_breeze", wx, 10))
    s20.extend([
        st("af_door_glass_2x1", 1, 11),
        st("af_win_shop_2x1", 3, 11),
        st("gl_door_civic_2x1", 5, 11),
        st("af_win_shop_2x1", 8, 11),
        st("af_door_glass_2x1", 10, 11),
    ])
    buildings.append({
        "id": "m077_flagship_african_residence",
        "nameKo": "플래그십 현대 아프리카 레지던스 블록",
        "nameEn": "Flagship Modern African Residence Block",
        "category": "residential",
        "interior": "apartment",
        "width": 13, "height": 12,
        "doorEvents": [
            {"x": 1, "y": 11, "w": 2, "h": 1},
            {"x": 5, "y": 11, "w": 2, "h": 1},
            {"x": 10, "y": 11, "w": 2, "h": 1},
        ],
        "tags": ["플래그십", "랜드마크", "현대아프리카", "대형레지던스", "flagship", "landmark", "african-residence"],
        "stamps": s20,
    })

    return buildings


def main() -> None:
    bespoke = build_bespoke_parts()
    print(f"[{PACK_ID}] generated {len(bespoke)} bespoke parts: {', '.join(bespoke)}")
    buildings = build_20_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
