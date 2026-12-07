"""Pack `m013_kr_sangga_life` — Korea Daily-Life & Entertainment Sangga (20 Buildings) for Global Modern 2,000.

Generates:
  - 6 bespoke Korean sangga 16px modular parts (`m013_*`) in:
      tiledata/modern-city/global2000/packs/m013_kr_sangga_life/parts/
  - 20 distinct 2-layer Korean neighborhood & entertainment sangga buildings in:
      tiledata/modern-city/global2000/packs/m013_kr_sangga_life/

Strict invariants:
  - Locked `fable-city.json` palette (pv=0, av=0, #000000=0px, pixelDiff=0)
  - >= 2 roof rows on every roof mass, grounded props only on solid roof cells
  - Zero floating parts (8-connected grounding gate)
  - Zero opening overlap + flush bottom-row `doorEvents`
  - Widths 5..11, heights 6..11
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

PACK_ID = "m013_kr_sangga_life"
PACK_CODE = "m013"
REGION = "kr"
PACK_TITLE = "한국 생활상가·PC방·학원가 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Korean Sangga Parts (`m013_*`)
# ---------------------------------------------------------------------------

def make_m013_sign_cvs_2x1() -> Image.Image:
    """32x16 Korean 24-hour convenience store tricolor fascia (`편의점 24시 3색 간판`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    w_bg = rc("white", 6)
    w_sh = rc("coolwhite", 4)
    g_mid = rc("green", 3)
    g_hi = rc("green", 4)
    o_mid = rc("orange", 3)
    o_hi = rc("orange", 4)
    b_mid = rc("blue", 3)
    b_hi = rc("blue", 4)
    n_dk = rc("navy", 1)

    # Sleek aluminum fascia housing
    _fill(im, 1, 2, 31, 14, st_dk)
    _fill(im, 2, 3, 30, 13, w_bg)
    # Iconic Korean CVS horizontal tricolor stripe bands across top & bottom
    _fill(im, 2, 3, 30, 4, g_hi)
    _fill(im, 2, 4, 30, 5, g_mid)
    _fill(im, 2, 11, 30, 12, o_mid)
    _fill(im, 2, 12, 30, 13, b_mid)

    # Crisp '24' backlit badge on left (x=4..12, y=6..10)
    # '2' at x=4..7
    _fill(im, 4, 6, 7, 7, b_mid)
    _set(im, 6, 7, b_mid)
    _fill(im, 4, 8, 7, 9, b_mid)
    _set(im, 4, 9, b_mid)
    _fill(im, 4, 10, 7, 11, b_mid)
    # '4' at x=8..11
    _fill(im, 8, 6, 9, 9, o_mid)
    _fill(im, 8, 8, 11, 9, o_mid)
    _fill(im, 10, 6, 11, 11, o_mid)

    # Clean dark-navy Korean convenience-store Hangul glyph blocks on right (x=14..28)
    _fill(im, 14, 6, 17, 7, n_dk)
    _fill(im, 14, 7, 15, 10, n_dk)
    _fill(im, 16, 7, 17, 10, n_dk)
    _fill(im, 14, 9, 17, 10, n_dk)

    _fill(im, 19, 6, 22, 7, g_mid)
    _fill(im, 20, 7, 21, 10, g_mid)
    _fill(im, 19, 9, 22, 10, g_mid)

    _fill(im, 24, 6, 28, 7, n_dk)
    _fill(im, 24, 8, 28, 9, n_dk)
    _fill(im, 27, 6, 28, 10, n_dk)
    _set(im, 24, 9, n_dk)

    # Subtle lower bevel shadow
    _fill(im, 2, 14, 30, 15, st_lo)
    _set(im, 29, 6, w_sh)
    _set(im, 29, 7, b_hi)
    _set(im, 29, 8, o_hi)
    return im


def make_m013_sign_pcbang_2x1() -> Image.Image:
    """32x16 Korean PC bang dark-navy neon gaming fascia (`PC방 네온 간판`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_dk = rc("steel", 1)
    n_out = rc("navy", 0)
    n_dk = rc("navy", 1)
    n_mid = rc("navy", 2)
    cy_hi = rc("glass", 5)
    cy_top = rc("glass", 6)
    tl_hi = rc("teal", 4)
    y_hi = rc("yellow", 4)
    y_top = rc("yellow", 5)
    w_hi = rc("white", 6)

    # Deep steel-framed neon lightbox
    _fill(im, 1, 2, 31, 14, st_dk)
    _fill(im, 2, 3, 30, 13, n_dk)
    # Glowing cyan neon top & bottom accent strip
    _fill(im, 2, 3, 30, 4, cy_hi)
    _fill(im, 2, 12, 30, 13, tl_hi)
    _fill(im, 3, 4, 29, 12, n_out)

    # Left glowing monitor emblem (x=4..9, y=5..11)
    _fill(im, 4, 5, 9, 10, cy_hi)
    _fill(im, 5, 6, 8, 9, n_mid)
    _set(im, 6, 7, cy_top)
    _fill(im, 5, 10, 8, 11, y_hi)

    # Crisp 'P' (x=11..14, y=5..11) and 'C' (x=16..19, y=5..11) in bright white/cyan
    _fill(im, 11, 5, 12, 11, w_hi)
    _fill(im, 12, 5, 14, 6, w_hi)
    _fill(im, 13, 6, 14, 8, w_hi)
    _fill(im, 12, 8, 14, 9, w_hi)

    _fill(im, 16, 5, 19, 6, cy_top)
    _fill(im, 16, 6, 17, 10, cy_top)
    _fill(im, 16, 10, 19, 11, cy_top)

    # Glowing yellow '방' Hangul syllable + gaming LED bar on right (x=21..28)
    _fill(im, 21, 5, 22, 9, y_top)
    _fill(im, 23, 5, 24, 9, y_top)
    _fill(im, 21, 7, 24, 8, y_hi)
    _fill(im, 25, 5, 26, 9, y_top)
    _set(im, 26, 7, y_hi)
    _fill(im, 22, 10, 26, 11, y_hi)
    # Right side LED accent dots
    _set(im, 28, 6, cy_top)
    _set(im, 28, 8, y_top)
    _set(im, 28, 10, tl_hi)

    _fill(im, 2, 14, 30, 15, n_out)
    return im


def make_m013_sign_noraebang_2x1() -> Image.Image:
    """32x16 Korean coin noraebang / neon booth signboard (`코인노래방 네온 간판`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    p_out = rc("pink", 0)
    p_lo = rc("pink", 1)
    p_mid = rc("pink", 2)
    p_hi = rc("pink", 4)
    p_top = rc("pink", 5)
    y_hi = rc("yellow", 4)
    y_top = rc("yellow", 5)
    w_hi = rc("white", 6)

    # Outer vibrant neon frame
    _fill(im, 1, 2, 31, 14, p_out)
    _fill(im, 2, 3, 30, 13, p_mid)
    _fill(im, 2, 3, 30, 4, p_hi)
    _fill(im, 2, 12, 30, 13, p_lo)

    # Marquee neon bulb dots along top & bottom edge
    for bx in range(3, 30, 4):
        _set(im, bx, 3, y_top)
        _set(im, bx, 12, y_hi)

    # Left musical note / mic emblem (x=4..9, y=5..11)
    _fill(im, 6, 5, 9, 6, y_top)
    _fill(im, 6, 6, 7, 10, y_top)
    _fill(im, 4, 9, 7, 11, y_hi)
    _set(im, 8, 6, y_hi)

    # 4 bright Hangul-rhythm neon glyph blocks (x=11..28, y=5..10)
    for idx, gx in enumerate((11, 16, 21, 26)):
        col = w_hi if idx % 2 == 0 else p_top
        _fill(im, gx, 5, gx + 3, 6, col)
        _fill(im, gx, 6, gx + 1, 9, col)
        _fill(im, gx + 2, 6, gx + 3, 9, col)
        _fill(im, gx, 8, gx + 3, 9, col)
        _fill(im, gx, 10, gx + 3, 11, y_top if idx % 2 == 1 else col)

    _fill(im, 2, 14, 30, 15, p_out)
    return im


def make_m013_sign_pharmacy_1x1() -> Image.Image:
    """16x16 Korean corner pharmacy illuminated box sign (`약국 녹색 십자 간판`)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 3)
    w_bg = rc("white", 6)
    cw_lo = rc("coolwhite", 3)
    g_out = rc("green", 1)
    g_mid = rc("green", 3)
    g_hi = rc("green", 4)

    # Square backlit acrylic box frame
    _fill(im, 2, 1, 14, 15, st_dk)
    _fill(im, 3, 2, 13, 14, w_bg)
    # Crisp emerald-green medical cross centered in upper face (x=5..11, y=3..9)
    _fill(im, 7, 3, 9, 10, g_mid)
    _fill(im, 5, 5, 11, 8, g_mid)
    _set(im, 7, 4, g_hi)
    _set(im, 6, 5, g_hi)
    # Lower green Korean '약국' banner bar (y=11..14)
    _fill(im, 3, 11, 13, 14, g_mid)
    _fill(im, 3, 11, 13, 12, g_hi)
    _fill(im, 5, 12, 7, 13, w_bg)
    _fill(im, 9, 12, 11, 13, w_bg)
    # Bottom frame shadow
    _fill(im, 3, 14, 13, 15, g_out)
    _set(im, 2, 2, st_mid)
    _set(im, 13, 2, cw_lo)
    return im


def make_m013_prop_barber_pole() -> Image.Image:
    """16x16 Classic Korean hair salon / barbershop tricolor rotating light (`삼색 회전등`)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 6)
    r_mid = rc("red", 3)
    r_hi = rc("red", 4)
    b_mid = rc("blue", 3)
    b_hi = rc("blue", 4)
    w_hi = rc("white", 6)

    # Wall mounting brackets on left side (y=4..5, y=11..12)
    _fill(im, 2, 4, 6, 6, st_dk)
    _fill(im, 2, 11, 6, 13, st_dk)
    _set(im, 3, 4, st_mid)
    _set(im, 3, 11, st_mid)

    # Top & bottom chrome domes (x=5..12)
    _fill(im, 6, 1, 11, 2, st_out)
    _fill(im, 5, 2, 12, 4, st_out)
    _fill(im, 6, 2, 11, 4, st_hi)
    _set(im, 7, 2, w_hi)

    _fill(im, 5, 12, 12, 14, st_out)
    _fill(im, 6, 12, 11, 14, st_mid)
    _fill(im, 6, 14, 11, 15, st_out)

    # Glass cylinder with diagonal red-white-blue stripes (x=5..12, y=4..12)
    _fill(im, 5, 4, 12, 12, st_out)
    for y in range(4, 12):
        for x in range(6, 11):
            phase = (x + y) % 6
            if phase in (0, 1):
                col = r_hi if x == 7 else r_mid
            elif phase in (2, 3):
                col = w_hi
            else:
                col = b_hi if x == 7 else b_mid
            _set(im, x, y, col)
    return im


def make_m013_sign_multi_vert_1x2() -> Image.Image:
    """16x32 Korean multi-tenant stacked colorful vertical protruding sign (`다층 상가 돌출간판`)."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 4)
    y_mid = rc("yellow", 3)
    y_hi = rc("yellow", 4)
    g_mid = rc("green", 3)
    g_hi = rc("green", 4)
    o_mid = rc("orange", 3)
    o_hi = rc("orange", 4)
    n_dk = rc("navy", 1)
    w_hi = rc("white", 6)

    # Solid wall mounting brackets on left edge
    _fill(im, 0, 5, 4, 7, st_dk)
    _fill(im, 0, 6, 4, 7, st_mid)
    _fill(im, 0, 24, 4, 26, st_dk)
    _fill(im, 0, 25, 4, 26, st_mid)

    # Outer steel spine casing
    _fill(im, 3, 1, 14, 31, st_dk)

    # Tenant 1 (top, y=2..10): Bright yellow lightbox with navy Hangul block
    _fill(im, 4, 2, 13, 10, y_hi)
    _fill(im, 4, 9, 13, 10, y_mid)
    _fill(im, 6, 4, 11, 5, n_dk)
    _fill(im, 6, 5, 8, 8, n_dk)
    _fill(im, 10, 5, 11, 8, n_dk)
    _fill(im, 6, 7, 11, 8, n_dk)

    # Divider seam
    _fill(im, 4, 10, 13, 11, st_dk)

    # Tenant 2 (middle, y=11..20): Bright emerald green lightbox with white Hangul block
    _fill(im, 4, 11, 13, 20, g_mid)
    _fill(im, 4, 11, 13, 12, g_hi)
    _fill(im, 6, 13, 11, 14, w_hi)
    _fill(im, 8, 14, 10, 18, w_hi)
    _fill(im, 6, 17, 11, 18, w_hi)

    # Divider seam
    _fill(im, 4, 20, 13, 21, st_dk)

    # Tenant 3 (bottom, y=21..30): Warm orange lightbox with white Hangul block
    _fill(im, 4, 21, 13, 30, o_mid)
    _fill(im, 4, 21, 13, 22, o_hi)
    _fill(im, 6, 23, 11, 24, w_hi)
    _fill(im, 6, 24, 7, 27, w_hi)
    _fill(im, 10, 24, 11, 27, w_hi)
    _fill(im, 6, 26, 11, 27, w_hi)
    _fill(im, 7, 28, 10, 29, w_hi)

    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: list[tuple[str, Image.Image]] = [
        ("m013_sign_cvs_2x1", make_m013_sign_cvs_2x1()),
        ("m013_sign_pcbang_2x1", make_m013_sign_pcbang_2x1()),
        ("m013_sign_noraebang_2x1", make_m013_sign_noraebang_2x1()),
        ("m013_sign_pharmacy_1x1", make_m013_sign_pharmacy_1x1()),
        ("m013_prop_barber_pole", make_m013_prop_barber_pole()),
        ("m013_sign_multi_vert_1x2", make_m013_sign_multi_vert_1x2()),
    ]
    ids: list[str] = []
    for pid, im in parts:
        save_modern_part(im, PARTS_DIR / f"{pid}.png", check_dark0=True)
        ids.append(pid)
    return ids


# ---------------------------------------------------------------------------
# Compact Composition Helpers (Guarantee >= 2 roof rows & clean spans)
# ---------------------------------------------------------------------------

def deck(fam: str, x: int, y: int, w: int, h: int) -> dict[str, Any]:
    assert w >= 2 and h >= 2, f"deck {fam} must be >= 2x2, got {w}x{h}"
    return {
        "macro": "deck_9slice",
        "x": x,
        "y": y,
        "w": w,
        "h": h,
        "nw": f"{fam}_nw",
        "n": f"{fam}_n",
        "ne": f"{fam}_ne",
        "w_edge": f"{fam}_w",
        "center": [f"{fam}_cA", f"{fam}_cB"],
        "e_edge": f"{fam}_e",
        "sw": f"{fam}_sw",
        "s": f"{fam}_s",
        "se": f"{fam}_se",
    }


def sloped_roof(fam: str, x: int, y: int, w: int, h: int = 2) -> list[dict[str, Any]]:
    assert w >= 3 and h >= 2, f"sloped_roof {fam} must be >= 3x2, got {w}x{h}"
    ops: list[dict[str, Any]] = [
        {
            "macro": "wall_span",
            "x": x,
            "y": y,
            "w": w,
            "left": f"{fam}_ridge_l",
            "mids": [f"{fam}_ridge_m"],
            "right": f"{fam}_ridge_r",
        }
    ]
    for sy in range(y + 1, y + h - 1):
        ops.append({
            "macro": "wall_span",
            "x": x,
            "y": sy,
            "w": w,
            "left": f"{fam}_slope_l",
            "mids": [f"{fam}_slope_mA", f"{fam}_slope_mB"],
            "right": f"{fam}_slope_r",
        })
    ops.append({
        "macro": "wall_span",
        "x": x,
        "y": y + h - 1,
        "w": w,
        "left": f"{fam}_eave_l",
        "mids": [f"{fam}_eave_m"],
        "right": f"{fam}_eave_r",
    })
    return ops


def wall_row(fam: str, x: int, y: int, w: int, *, gf: bool = False) -> dict[str, Any]:
    if gf:
        return {
            "macro": "wall_span",
            "x": x,
            "y": y,
            "w": w,
            "left": f"{fam}_gf_l",
            "mids": [f"{fam}_gf_m"],
            "right": f"{fam}_gf_r",
        }
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": f"{fam}_l",
        "mids": [f"{fam}_mA", f"{fam}_mB"],
        "right": f"{fam}_r",
    }


def wall_rows(fam: str, x: int, y0: int, y1: int, w: int) -> list[dict[str, Any]]:
    return [wall_row(fam, x, y, w) for y in range(y0, y1 + 1)]


def st(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Korean Daily-Life & Entertainment Sangga Buildings
# ---------------------------------------------------------------------------

def make_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. 24h Korean Convenience Store Corner Sangga (7x7)
    buildings.append({
        "id": "m013_cvs_corner_sangga",
        "nameKo": "24시 편의점 코너 상가",
        "nameEn": "24h Korean Convenience Store Corner Sangga",
        "category": "commercial",
        "interior": "shop",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["편의점", "24시", "상가", "코너상가", "convenience-store", "cvs", "sangga"],
        "stamps": [
            deck("kr_deck_green", 0, 0, 7, 2),
            st("kr_prop_hvac", 1, 0),
            st("kr_prop_tank_steel", 5, 0),
            *wall_rows("kr_wall_brick", 0, 2, 4, 7),
            wall_row("kr_wall_sangga", 0, 5, 7),
            wall_row("kr_wall_sangga", 0, 6, 7, gf=True),
            # 3F & 2F residential/office windows above CVS
            st("kr_win_veranda", 1, 2), st("kr_win_veranda", 3, 2), st("kr_win_veranda", 5, 2),
            st("kr_win_veranda", 1, 3), st("kr_win_casement_lit", 3, 3), st("kr_win_veranda", 5, 3),
            st("kr_win_casement", 1, 4), st("kr_win_casement_lit", 3, 4), st("kr_win_casement", 5, 4),
            # Signature 24h CVS tricolor fascia band
            st("m013_sign_cvs_2x1", 1, 5),
            st("m013_sign_cvs_2x1", 4, 5),
            # Ground floor storefront
            st("kr_win_shop_2x1", 1, 6),
            st("kr_door_sangga_2x1", 3, 6),
            st("kr_win_casement_lit", 5, 6),
        ],
    })

    # 2. 3F PC Bang Gaming Building (8x9)
    buildings.append({
        "id": "m013_pcbang_3f_gaming",
        "nameKo": "3층 PC방 게임 빌딩",
        "nameEn": "3F PC Bang Gaming Building",
        "category": "entertainment",
        "interior": "shop",
        "width": 8,
        "height": 9,
        "doorEvents": [{"x": 3, "y": 8, "w": 2, "h": 1}],
        "tags": ["PC방", "피씨방", "게임", "상가", "네온", "pc-bang", "internet-cafe", "gaming"],
        "stamps": [
            deck("kr_deck_conc", 0, 0, 8, 3),
            st("gl_prop_cooling_tower_2x2", 1, 0),
            st("kr_prop_hvac", 4, 1),
            st("kr_prop_antenna", 6, 0),
            *wall_rows("kr_wall_glass", 0, 3, 6, 8),
            wall_row("kr_wall_sangga", 0, 7, 8),
            wall_row("kr_wall_sangga", 0, 8, 8, gf=True),
            # 3F ribbon windows
            *[st("kr_win_ribbon", x, 3) for x in range(1, 7)],
            # 2F-3F neon PC bang signage + lit windows
            st("m013_sign_pcbang_2x1", 1, 4),
            st("kr_win_casement_lit", 4, 4), st("kr_win_casement_lit", 5, 4),
            *[st("kr_win_ribbon", x, 5) for x in range(1, 7)],
            st("kr_win_casement_lit", 1, 6), st("kr_win_casement_lit", 2, 6),
            st("m013_sign_pcbang_2x1", 4, 6),
            st("kr_sign_vert_1x2", 7, 4),
            # 1F entrance fascia
            st("m013_sign_pcbang_2x1", 1, 7),
            st("kr_sign_sangga_blue_2x1", 4, 7),
            # Ground floor
            st("kr_win_shop_2x1", 1, 8),
            st("kr_door_sangga_2x1", 3, 8),
            st("kr_win_shop_2x1", 5, 8),
        ],
    })

    # 3. Coin Noraebang Karaoke Building (6x8)
    buildings.append({
        "id": "m013_coin_noraebang",
        "nameKo": "코인노래방 빌딩",
        "nameEn": "Coin Noraebang Karaoke Building",
        "category": "entertainment",
        "interior": "shop",
        "width": 6,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": ["코인노래방", "노래방", "오락", "네온", "상가", "noraebang", "karaoke"],
        "stamps": [
            deck("kr_deck_green", 0, 0, 6, 2),
            st("kr_prop_hvac", 1, 0),
            st("kr_prop_antenna", 4, 0),
            *wall_rows("kr_wall_sangga", 0, 2, 6, 6),
            wall_row("kr_wall_sangga", 0, 7, 6, gf=True),
            # Upper floors
            st("kr_win_casement_lit", 1, 2), st("kr_win_casement_lit", 2, 2), st("kr_win_casement_lit", 3, 2), st("kr_win_casement_lit", 4, 2),
            st("m013_sign_noraebang_2x1", 1, 3), st("kr_win_casement_lit", 3, 3), st("kr_win_casement_lit", 4, 3),
            st("kr_win_casement_lit", 1, 4), st("kr_win_casement_lit", 2, 4), st("kr_win_balc", 3, 4), st("kr_win_balc", 4, 4),
            st("m013_sign_noraebang_2x1", 2, 5),
            st("m013_sign_multi_vert_1x2", 5, 3),
            st("kr_awning_red_2x1", 2, 6),
            # Ground floor
            st("kr_win_casement_lit", 1, 7),
            st("kr_door_sangga_2x1", 2, 7),
            st("kr_win_casement_lit", 4, 7),
        ],
    })

    # 4. Billiards & Screen-Golf Sangga (9x9, stepped asymmetric wing)
    buildings.append({
        "id": "m013_billiards_golf_sangga",
        "nameKo": "당구장·스크린골프 상가",
        "nameEn": "Billiards & Screen-Golf Sangga",
        "category": "entertainment",
        "interior": "shop",
        "width": 9,
        "height": 9,
        "doorEvents": [{"x": 2, "y": 8, "w": 2, "h": 1}],
        "tags": ["당구장", "스크린골프", "레저", "상가", "billiards", "screen-golf", "sangga"],
        "stamps": [
            # Stepped twin-level roof (main 6x3 + right terrace wing 3x2)
            deck("kr_deck_conc", 0, 0, 6, 3),
            st("kr_prop_oktapbang_2x2", 1, 0),
            st("kr_prop_solar_2x1", 3, 1),
            *wall_rows("kr_wall_apt", 0, 3, 6, 6),
            wall_row("kr_wall_sangga", 0, 7, 6),
            deck("kr_deck_green", 6, 2, 3, 2),
            st("kr_prop_hvac", 7, 2),
            *wall_rows("kr_wall_sangga", 6, 4, 7, 3),
            # Unified ground commercial podium
            wall_row("kr_wall_sangga", 0, 8, 9, gf=True),
            # Windows & multi-floor sports signs
            st("gl_win_factory_2x1", 1, 3), st("gl_win_factory_2x1", 3, 3),
            st("kr_sign_sangga_green_2x1", 1, 4), st("kr_sign_sangga_blue_2x1", 3, 4),
            st("gl_win_factory_2x1", 1, 5), st("gl_win_factory_2x1", 3, 5),
            st("kr_win_ribbon", 6, 5), st("kr_win_ribbon", 7, 5),
            *[st("kr_win_ribbon", x, 6) for x in range(1, 5)],
            st("kr_sign_sangga_green_2x1", 6, 6),
            st("m013_sign_multi_vert_1x2", 5, 3),
            # 1F fascia
            st("kr_sign_sangga_blue_2x1", 1, 7),
            st("kr_sign_sangga_green_2x1", 3, 7),
            st("kr_awning_blue_2x1", 6, 7),
            # Ground floor
            st("kr_win_casement_lit", 1, 8),
            st("gl_door_terminal_2x1", 2, 8),
            st("kr_win_shop_2x1", 4, 8),
            st("kr_win_shop_2x1", 6, 8),
        ],
    })

    # 5. Neighborhood Hair Salon (6x6)
    buildings.append({
        "id": "m013_hair_salon",
        "nameKo": "동네 미용실 상가",
        "nameEn": "Neighborhood Hair Salon",
        "category": "commercial",
        "interior": "shop",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["미용실", "헤어샵", "이발소", "회전등", "상가", "hair-salon", "barbershop"],
        "stamps": [
            *sloped_roof("kr_roof_terracotta", 0, 0, 6, 2),
            *wall_rows("kr_wall_brick", 0, 2, 4, 6),
            wall_row("kr_wall_sangga", 0, 5, 6, gf=True),
            # Upper boutique windows
            st("gl_win_arched", 1, 2), st("gl_win_arched", 3, 2), st("gl_win_arched", 4, 2),
            st("kr_win_casement_lit", 1, 3),
            st("kr_sign_sangga_red_2x1", 2, 3),
            st("kr_win_casement_lit", 4, 3),
            # Striped awnings
            st("kr_awning_red_2x1", 1, 4),
            st("kr_awning_red_2x1", 3, 4),
            # Ground floor with signature rotating barber pole
            st("m013_prop_barber_pole", 0, 5),
            st("kr_door_sangga_2x1", 1, 5),
            st("kr_win_shop_2x1", 3, 5),
        ],
    })

    # 6. Dry Cleaner & Laundromat (7x6)
    buildings.append({
        "id": "m013_dry_cleaner_laundromat",
        "nameKo": "세탁소·코인빨래방 상가",
        "nameEn": "Dry Cleaner & Laundromat",
        "category": "commercial",
        "interior": "shop",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["세탁소", "코인빨래방", "빨래방", "생활상가", "dry-cleaner", "laundromat"],
        "stamps": [
            deck("kr_deck_green", 0, 0, 7, 2),
            st("kr_prop_tank_steel", 1, 0),
            st("kr_prop_chimney", 3, 0),
            st("kr_prop_hvac", 5, 0),
            *wall_rows("kr_wall_apt", 0, 2, 3, 7),
            wall_row("kr_wall_sangga", 0, 4, 7),
            wall_row("kr_wall_sangga", 0, 5, 7, gf=True),
            st("kr_win_veranda", 1, 2), st("kr_win_veranda", 3, 2), st("kr_win_veranda", 5, 2),
            st("kr_win_casement", 1, 3),
            st("kr_sign_sangga_blue_2x1", 2, 3),
            st("kr_win_casement", 5, 3),
            st("kr_awning_blue_2x1", 1, 4),
            st("gl_awning_teal_2x1", 4, 4),
            st("kr_door_sangga_2x1", 1, 5),
            st("kr_win_shop_2x1", 3, 5),
            st("kr_win_casement_lit", 5, 5),
        ],
    })

    # 7. Corner Pharmacy Yakguk (6x7)
    buildings.append({
        "id": "m013_corner_yakguk",
        "nameKo": "코너 약국 상가",
        "nameEn": "Corner Pharmacy Yakguk",
        "category": "commercial",
        "interior": "shop",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["약국", "의원", "코너상가", "생활상가", "pharmacy", "yakguk", "drugstore"],
        "stamps": [
            deck("kr_deck_tile", 0, 0, 6, 2),
            st("kr_prop_solar_2x1", 1, 0),
            st("kr_prop_hvac", 4, 0),
            *wall_rows("gl_wall_civic_white", 0, 2, 4, 6),
            wall_row("kr_wall_sangga", 0, 5, 6),
            wall_row("kr_wall_sangga", 0, 6, 6, gf=True),
            *[st("kr_win_ribbon", x, 2) for x in range(1, 5)],
            st("kr_win_casement", 1, 3), st("kr_win_casement_lit", 2, 3), st("kr_win_casement", 3, 3),
            st("m013_sign_pharmacy_1x1", 4, 3),
            *[st("kr_win_ribbon", x, 4) for x in range(1, 5)],
            # Crisp green medical fascia across 1F
            st("m013_sign_pharmacy_1x1", 0, 5),
            st("kr_sign_sangga_green_2x1", 1, 5),
            st("kr_sign_sangga_green_2x1", 3, 5),
            st("m013_sign_pharmacy_1x1", 5, 5),
            # Ground floor
            st("kr_door_sangga_2x1", 1, 6),
            st("kr_win_shop_2x1", 3, 6),
        ],
    })

    # 8. Real-Estate Agency Budongsan (6x6)
    buildings.append({
        "id": "m013_budongsan_agency",
        "nameKo": "공인중개사 부동산 상가",
        "nameEn": "Real-Estate Agency Budongsan",
        "category": "commercial",
        "interior": "office",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["부동산", "공인중개사", "상가", "동네상가", "real-estate", "budongsan"],
        "stamps": [
            *sloped_roof("kr_roof_metal_green", 0, 0, 6, 2),
            *wall_rows("kr_wall_brick", 0, 2, 4, 6),
            wall_row("kr_wall_sangga", 0, 5, 6, gf=True),
            st("kr_win_veranda", 1, 2), st("kr_win_veranda", 2, 2), st("kr_win_veranda", 4, 2),
            st("kr_win_casement", 1, 3),
            st("kr_sign_sangga_blue_2x1", 2, 3),
            st("kr_win_casement_lit", 4, 3),
            st("kr_sign_sangga_green_2x1", 1, 4),
            st("kr_sign_sangga_blue_2x1", 3, 4),
            st("kr_door_sangga_2x1", 1, 5),
            st("kr_win_shop_2x1", 3, 5),
        ],
    })

    # 9. Hardware & Key Shop (7x6)
    buildings.append({
        "id": "m013_hardware_key_shop",
        "nameKo": "철물점·열쇠 수리 상가",
        "nameEn": "Hardware & Key Shop",
        "category": "commercial",
        "interior": "shop",
        "width": 7,
        "height": 6,
        "doorEvents": [
            {"x": 1, "y": 5, "w": 1, "h": 1},
            {"x": 4, "y": 5, "w": 2, "h": 1},
        ],
        "tags": ["철물점", "열쇠", "수리점", "공구", "상가", "hardware-shop", "locksmith"],
        "stamps": [
            deck("kr_deck_green", 0, 0, 7, 2),
            st("kr_prop_tank_steel", 1, 0),
            st("kr_prop_hvac", 5, 0),
            *wall_rows("kr_wall_brick", 0, 2, 3, 7),
            wall_row("gl_wall_industrial", 0, 4, 7),
            wall_row("gl_wall_industrial", 0, 5, 7, gf=True),
            st("kr_win_veranda", 1, 2), st("kr_win_veranda", 3, 2), st("kr_win_veranda", 5, 2),
            st("gl_win_factory_2x1", 1, 3),
            st("kr_sign_sangga_red_2x1", 4, 3),
            st("kr_sign_sangga_red_2x1", 1, 4),
            st("kr_awning_orange_2x1", 4, 4),
            # Ground floor: customer door + showcase + rolling shutter bay
            st("kr_door_villa_1x1", 1, 5),
            st("kr_win_casement_lit", 2, 5),
            st("kr_door_shutter_2x1", 4, 5),
        ],
    })

    # 10. 5F Hagwon Academy Building (10x11)
    buildings.append({
        "id": "m013_hagwon_5f_academy",
        "nameKo": "5층 종합학원 빌딩",
        "nameEn": "5F Hagwon Academy Building",
        "category": "education",
        "interior": "office",
        "width": 10,
        "height": 11,
        "doorEvents": [{"x": 4, "y": 10, "w": 2, "h": 1}],
        "tags": ["학원", "학원가", "종합학원", "입시학원", "빌딩", "hagwon", "academy", "education"],
        "stamps": [
            deck("kr_deck_conc", 0, 0, 10, 3),
            st("gl_prop_penthouse_2x2", 1, 0),
            st("kr_prop_hvac", 4, 1),
            st("kr_prop_hvac", 5, 1),
            st("kr_prop_solar_2x1", 7, 0),
            st("kr_prop_antenna", 8, 1),
            # Alternating architectural concrete & glass spandrel floors (5F..2F)
            wall_row("kr_wall_apt", 0, 3, 10),
            wall_row("kr_wall_glass", 0, 4, 10),
            wall_row("kr_wall_apt", 0, 5, 10),
            wall_row("kr_wall_glass", 0, 6, 10),
            wall_row("kr_wall_apt", 0, 7, 10),
            wall_row("kr_wall_glass", 0, 8, 10),
            wall_row("kr_wall_sangga", 0, 9, 10),
            wall_row("kr_wall_sangga", 0, 10, 10, gf=True),
            # 5F
            *[st("kr_win_ribbon", x, 3) for x in range(1, 9)],
            # 4F
            st("kr_sign_sangga_blue_2x1", 1, 4),
            *[st("kr_win_ribbon", x, 4) for x in range(3, 7)],
            st("kr_sign_sangga_green_2x1", 7, 4),
            # 3F
            st("kr_win_casement_lit", 1, 5), st("kr_win_casement_lit", 2, 5), st("kr_win_casement_lit", 3, 5),
            st("kr_win_veranda", 4, 5), st("kr_win_veranda", 5, 5),
            st("kr_win_casement_lit", 6, 5), st("kr_win_casement_lit", 7, 5), st("kr_win_casement_lit", 8, 5),
            # 2F upper
            st("kr_sign_sangga_red_2x1", 1, 6),
            *[st("kr_win_ribbon", x, 6) for x in range(3, 7)],
            st("kr_sign_sangga_blue_2x1", 7, 6),
            # 2F lower
            *[st("kr_win_ribbon", x, 7) for x in range(1, 9)],
            # Mezzanine
            st("kr_win_casement_lit", 1, 8), st("kr_win_casement_lit", 2, 8),
            st("kr_sign_sangga_green_2x1", 4, 8),
            st("kr_win_casement_lit", 7, 8), st("kr_win_casement_lit", 8, 8),
            # Stacked vertical protruding hagwon signs on right wall edge
            st("m013_sign_multi_vert_1x2", 9, 4),
            st("kr_sign_vert_1x2", 9, 7),
            # 1F fascia
            st("kr_sign_sangga_blue_2x1", 1, 9),
            st("gl_sign_civic_2x1", 4, 9),
            st("kr_sign_sangga_green_2x1", 7, 9),
            # Ground floor lobby & frontage
            st("kr_win_shop_2x1", 1, 10),
            st("kr_door_apt_2x1", 4, 10),
            st("kr_win_shop_2x1", 7, 10),
        ],
    })

    # 11. Stationery & Munbanggu Shop (5x6)
    buildings.append({
        "id": "m013_munbanggu_stationery",
        "nameKo": "학교 앞 문방구·문구점",
        "nameEn": "Stationery & Munbanggu Shop",
        "category": "commercial",
        "interior": "shop",
        "width": 5,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 1, "h": 1}],
        "tags": ["문방구", "문구점", "학교앞", "상가", "stationery", "munbanggu"],
        "stamps": [
            *sloped_roof("kr_roof_terracotta", 0, 0, 5, 2),
            *wall_rows("kr_wall_brick", 0, 2, 4, 5),
            wall_row("kr_wall_sangga", 0, 5, 5, gf=True),
            st("kr_win_casement_lit", 1, 2), st("kr_win_casement", 2, 2), st("kr_win_casement", 3, 2),
            st("kr_sign_sangga_red_2x1", 1, 3), st("kr_win_casement_lit", 3, 3),
            st("kr_awning_orange_2x1", 2, 4),
            st("kr_door_villa_1x1", 1, 5),
            st("kr_win_shop_2x1", 2, 5),
        ],
    })

    # 12. Comic Book Cafe (7x8)
    buildings.append({
        "id": "m013_comic_book_cafe",
        "nameKo": "만화카페·북카페 상가",
        "nameEn": "Comic Book Cafe",
        "category": "entertainment",
        "interior": "shop",
        "width": 7,
        "height": 8,
        "doorEvents": [{"x": 2, "y": 7, "w": 2, "h": 1}],
        "tags": ["만화카페", "만화방", "북카페", "상가", "comic-cafe", "book-cafe"],
        "stamps": [
            deck("kr_deck_tile", 0, 0, 7, 2),
            st("gl_prop_skylight_2x1", 1, 0),
            st("kr_prop_hvac", 4, 0),
            st("kr_prop_chimney", 5, 0),
            *wall_rows("kr_wall_brick", 0, 2, 3, 7),
            *wall_rows("kr_wall_hanok", 0, 4, 5, 7),
            wall_row("kr_wall_sangga", 0, 6, 7),
            wall_row("kr_wall_brick", 0, 7, 7, gf=True),
            st("kr_win_balc", 1, 2), st("kr_win_balc", 3, 2), st("kr_win_balc", 5, 2),
            st("kr_win_casement_lit", 1, 3),
            st("kr_sign_sangga_red_2x1", 2, 3),
            st("kr_win_casement_lit", 5, 3),
            st("kr_win_hanok_lattice", 1, 4), st("kr_win_hanok_lattice", 3, 4), st("kr_win_hanok_lattice", 5, 4),
            st("kr_win_casement_lit", 1, 5), st("kr_win_casement_lit", 3, 5),
            st("m013_sign_multi_vert_1x2", 6, 4),
            st("kr_awning_orange_2x1", 1, 6),
            st("kr_awning_orange_2x1", 4, 6),
            st("kr_win_casement_lit", 1, 7),
            st("kr_door_sangga_2x1", 2, 7),
            st("kr_win_shop_2x1", 4, 7),
        ],
    })

    # 13. Pet Grooming & Vet Shop (8x7)
    buildings.append({
        "id": "m013_pet_grooming_vet",
        "nameKo": "애견미용·동물병원 상가",
        "nameEn": "Pet Grooming & Vet Shop",
        "category": "commercial",
        "interior": "shop",
        "width": 8,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["동물병원", "애견미용", "펫샵", "상가", "pet-shop", "vet-clinic"],
        "stamps": [
            deck("kr_deck_green", 0, 0, 8, 2),
            st("kr_prop_solar_2x1", 1, 0),
            st("kr_prop_hvac", 4, 0),
            st("kr_prop_tank_steel", 6, 0),
            *wall_rows("gl_wall_civic_white", 0, 2, 4, 8),
            wall_row("kr_wall_sangga", 0, 5, 8),
            wall_row("kr_wall_sangga", 0, 6, 8, gf=True),
            st("gl_win_arched", 1, 2), st("gl_win_arched", 3, 2), st("gl_win_arched", 4, 2), st("gl_win_arched", 6, 2),
            st("kr_win_casement_lit", 1, 3),
            st("kr_sign_sangga_green_2x1", 3, 3),
            st("kr_win_casement_lit", 6, 3),
            st("kr_win_ribbon", 1, 4), st("kr_win_ribbon", 2, 4),
            st("m013_sign_pharmacy_1x1", 3, 4),
            st("kr_win_ribbon", 5, 4), st("kr_win_ribbon", 6, 4),
            st("gl_awning_teal_2x1", 1, 5),
            st("kr_sign_sangga_green_2x1", 3, 5),
            st("gl_awning_teal_2x1", 5, 5),
            st("kr_win_shop_2x1", 1, 6),
            st("kr_door_sangga_2x1", 3, 6),
            st("kr_win_shop_2x1", 5, 6),
        ],
    })

    # 14. Photo Studio & Self-Booth (5x7)
    buildings.append({
        "id": "m013_photo_self_booth",
        "nameKo": "인생네컷·셀프 사진관",
        "nameEn": "Photo Studio & Self-Booth",
        "category": "entertainment",
        "interior": "shop",
        "width": 5,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["사진관", "셀프사진관", "인생네컷", "네컷사진", "상가", "photo-booth", "photo-studio"],
        "stamps": [
            deck("kr_deck_tile", 0, 0, 5, 2),
            st("kr_prop_hvac", 2, 0),
            *wall_rows("gl_wall_civic_white", 0, 2, 5, 5),
            wall_row("kr_wall_sangga", 0, 6, 5, gf=True),
            st("gl_win_arched", 1, 2), st("gl_win_arched", 3, 2),
            st("kr_win_casement_lit", 1, 3), st("kr_win_casement_lit", 3, 3),
            st("m013_sign_noraebang_2x1", 1, 4),
            st("kr_awning_red_2x1", 1, 5),
            st("kr_win_casement_lit", 3, 5),
            st("kr_door_sangga_2x1", 1, 6),
            st("kr_win_casement_lit", 3, 6),
        ],
    })

    # 15. Flower & Plant Shop (6x6)
    buildings.append({
        "id": "m013_flower_plant_shop",
        "nameKo": "동네 꽃집·플라워 샵",
        "nameEn": "Flower & Plant Shop",
        "category": "commercial",
        "interior": "shop",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 1, "y": 5, "w": 2, "h": 1}],
        "tags": ["꽃집", "플라워샵", "화원", "식물가게", "상가", "flower-shop", "florist"],
        "stamps": [
            *sloped_roof("kr_roof_metal_green", 0, 0, 6, 2),
            *wall_rows("kr_wall_hanok", 0, 2, 4, 6),
            wall_row("kr_wall_brick", 0, 5, 6, gf=True),
            st("gl_win_arched", 1, 2), st("gl_win_arched", 2, 2), st("gl_win_arched", 4, 2),
            st("kr_win_balc", 1, 3),
            st("kr_sign_sangga_green_2x1", 2, 3),
            st("kr_win_balc", 4, 3),
            st("gl_awning_teal_2x1", 1, 4),
            st("gl_awning_teal_2x1", 3, 4),
            st("kr_door_sangga_2x1", 1, 5),
            st("kr_win_shop_2x1", 3, 5),
        ],
    })

    # 16. Mobile Phone & Repair Shop (6x7)
    buildings.append({
        "id": "m013_mobile_phone_shop",
        "nameKo": "휴대폰 대리점·수리 상가",
        "nameEn": "Mobile Phone & Repair Shop",
        "category": "commercial",
        "interior": "shop",
        "width": 6,
        "height": 7,
        "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1}],
        "tags": ["휴대폰", "통신사", "대리점", "폰수리", "상가", "mobile-shop", "phone-repair"],
        "stamps": [
            deck("kr_deck_conc", 0, 0, 6, 2),
            st("gl_prop_sat_dish", 1, 0),
            st("kr_prop_antenna", 4, 0),
            *wall_rows("kr_wall_glass", 0, 2, 4, 6),
            wall_row("kr_wall_sangga", 0, 5, 6),
            wall_row("kr_wall_sangga", 0, 6, 6, gf=True),
            *[st("kr_win_ribbon", x, 2) for x in range(1, 5)],
            st("kr_sign_sangga_blue_2x1", 1, 3),
            st("kr_win_casement_lit", 3, 3), st("kr_win_casement_lit", 4, 3),
            st("kr_win_ribbon", 1, 4), st("kr_win_ribbon", 2, 4),
            st("kr_sign_sangga_red_2x1", 3, 4),
            st("kr_sign_sangga_blue_2x1", 1, 5),
            st("kr_sign_sangga_red_2x1", 3, 5),
            st("gl_door_terminal_2x1", 1, 6),
            st("kr_win_shop_2x1", 3, 6),
        ],
    })

    # 17. Fitness & Pilates Center (9x8)
    buildings.append({
        "id": "m013_fitness_pilates",
        "nameKo": "피트니스·필라테스 센터",
        "nameEn": "Fitness & Pilates Center",
        "category": "entertainment",
        "interior": "shop",
        "width": 9,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["헬스장", "피트니스", "필라테스", "운동", "상가", "fitness", "gym", "pilates"],
        "stamps": [
            deck("kr_deck_conc", 0, 0, 9, 3),
            st("gl_prop_skylight_2x1", 1, 1),
            st("gl_prop_skylight_2x1", 6, 1),
            st("kr_prop_hvac", 4, 0),
            st("kr_prop_hvac", 4, 1),
            *wall_rows("kr_wall_glass", 0, 3, 4, 9),
            wall_row("kr_wall_apt", 0, 5, 9),
            wall_row("kr_wall_sangga", 0, 6, 9),
            wall_row("kr_wall_apt", 0, 7, 9, gf=True),
            st("gl_win_factory_2x1", 1, 3),
            st("kr_win_ribbon", 3, 3), st("kr_win_ribbon", 4, 3), st("kr_win_ribbon", 5, 3),
            st("gl_win_factory_2x1", 6, 3),
            st("kr_win_ribbon", 1, 4), st("kr_win_ribbon", 2, 4),
            st("gl_sign_civic_2x1", 3, 4),
            st("kr_win_ribbon", 5, 4), st("kr_win_ribbon", 6, 4), st("kr_win_ribbon", 7, 4),
            st("gl_win_factory_2x1", 1, 5),
            st("kr_win_casement_lit", 4, 5),
            st("gl_win_factory_2x1", 6, 5),
            st("kr_sign_sangga_blue_2x1", 1, 6),
            st("gl_sign_civic_2x1", 3, 6),
            st("kr_sign_sangga_green_2x1", 6, 6),
            st("kr_win_shop_2x1", 1, 7),
            st("kr_door_apt_2x1", 3, 7),
            st("kr_win_shop_2x1", 5, 7),
            st("kr_win_casement_lit", 7, 7),
        ],
    })

    # 18. Study Cafe Dokseosil (8x8)
    buildings.append({
        "id": "m013_study_cafe_dokseosil",
        "nameKo": "프리미엄 스터디카페·독서실",
        "nameEn": "Study Cafe Dokseosil",
        "category": "education",
        "interior": "office",
        "width": 8,
        "height": 8,
        "doorEvents": [{"x": 3, "y": 7, "w": 2, "h": 1}],
        "tags": ["스터디카페", "독서실", "학원가", "공부방", "study-cafe", "dokseosil"],
        "stamps": [
            deck("kr_deck_tile", 0, 0, 8, 3),
            st("kr_prop_oktapbang_2x2", 1, 0),
            st("kr_prop_solar_2x1", 4, 0),
            st("kr_prop_hvac", 5, 1),
            *wall_rows("kr_wall_brick", 0, 3, 5, 8),
            wall_row("kr_wall_sangga", 0, 6, 8),
            wall_row("kr_wall_brick", 0, 7, 8, gf=True),
            st("kr_win_casement_lit", 1, 3), st("kr_win_casement_lit", 2, 3),
            st("kr_win_casement_lit", 4, 3), st("kr_win_casement_lit", 5, 3), st("kr_win_casement_lit", 6, 3),
            st("kr_win_balc", 1, 4),
            st("kr_win_casement_lit", 3, 4), st("kr_win_casement_lit", 4, 4),
            st("kr_win_balc", 6, 4),
            st("kr_win_casement_lit", 1, 5), st("kr_win_casement_lit", 2, 5),
            st("kr_sign_sangga_green_2x1", 3, 5),
            st("kr_win_casement_lit", 5, 5), st("kr_win_casement_lit", 6, 5),
            st("kr_sign_vert_1x2", 7, 4),
            st("kr_sign_sangga_green_2x1", 1, 6),
            st("gl_awning_teal_2x1", 3, 6),
            st("kr_sign_sangga_blue_2x1", 5, 6),
            st("kr_win_shop_2x1", 1, 7),
            st("kr_door_apt_2x1", 3, 7),
            st("kr_win_shop_2x1", 5, 7),
        ],
    })

    # 19. Mini Neighborhood Mart (9x7)
    buildings.append({
        "id": "m013_mini_neighborhood_mart",
        "nameKo": "동네 식자재·미니마트",
        "nameEn": "Mini Neighborhood Mart",
        "category": "commercial",
        "interior": "shop",
        "width": 9,
        "height": 7,
        "doorEvents": [
            {"x": 3, "y": 6, "w": 2, "h": 1},
            {"x": 6, "y": 6, "w": 2, "h": 1},
        ],
        "tags": ["마트", "미니마트", "슈퍼마켓", "식자재마트", "상가", "mini-mart", "grocery"],
        "stamps": [
            deck("kr_deck_green", 0, 0, 9, 2),
            st("kr_prop_hvac", 1, 0),
            st("kr_prop_solar_2x1", 3, 0),
            st("kr_prop_hvac", 6, 0),
            st("kr_prop_tank_steel", 7, 0),
            *wall_rows("kr_wall_brick", 0, 2, 3, 9),
            *wall_rows("kr_wall_sangga", 0, 4, 5, 9),
            wall_row("kr_wall_sangga", 0, 6, 9, gf=True),
            st("kr_win_veranda", 1, 2), st("kr_win_veranda", 3, 2), st("kr_win_veranda", 5, 2), st("kr_win_veranda", 7, 2),
            st("kr_win_casement", 1, 3),
            st("kr_sign_sangga_red_2x1", 3, 3),
            st("kr_win_casement", 7, 3),
            # Wide vibrant mart sign fascia + striped awnings
            st("m013_sign_cvs_2x1", 1, 4),
            st("kr_sign_sangga_red_2x1", 3, 4),
            st("kr_sign_sangga_green_2x1", 6, 4),
            st("kr_awning_orange_2x1", 1, 5),
            st("kr_awning_red_2x1", 3, 5),
            st("kr_awning_orange_2x1", 6, 5),
            # Ground floor customer entrance + delivery shutter
            st("kr_win_shop_2x1", 1, 6),
            st("kr_door_sangga_2x1", 3, 6),
            st("kr_door_shutter_2x1", 6, 6),
        ],
    })

    # 20. 5F Multi-Sign Plaza Sangga (11x11, stepped landmark plaza)
    buildings.append({
        "id": "m013_plaza_sangga_5f",
        "nameKo": "5층 다중간판 프라자 상가",
        "nameEn": "5F Multi-Sign Plaza Sangga",
        "category": "commercial",
        "interior": "shop",
        "width": 11,
        "height": 11,
        "doorEvents": [
            {"x": 3, "y": 10, "w": 2, "h": 1},
            {"x": 7, "y": 10, "w": 2, "h": 1},
        ],
        "tags": ["프라자상가", "다중간판", "복합상가", "신도시상가", "상가빌딩", "plaza-sangga", "multi-sign"],
        "stamps": [
            # Stepped twin-roof plaza massing (main 8x3 + right annex 3x2)
            deck("kr_deck_conc", 0, 0, 8, 3),
            st("gl_prop_cooling_tower_2x2", 1, 0),
            st("kr_prop_oktapbang_2x2", 4, 0),
            st("kr_prop_antenna", 6, 1),
            # Main tower walls (x=0..7)
            wall_row("kr_wall_glass", 0, 3, 8),
            wall_row("kr_wall_sangga", 0, 4, 8),
            wall_row("kr_wall_glass", 0, 5, 8),
            wall_row("kr_wall_sangga", 0, 6, 8),
            wall_row("kr_wall_glass", 0, 7, 8),
            wall_row("kr_wall_sangga", 0, 8, 8),
            # Right wing roof + walls (x=8..10)
            deck("kr_deck_green", 8, 2, 3, 2),
            st("kr_prop_hvac", 9, 2),
            *wall_rows("kr_wall_apt", 8, 4, 8, 3),
            # Unified 1F commercial podium across full 11 tiles
            wall_row("kr_wall_sangga", 0, 9, 11),
            wall_row("kr_wall_sangga", 0, 10, 11, gf=True),
            # 5F (y=3)
            *[st("kr_win_ribbon", x, 3) for x in range(1, 7)],
            # 4F (y=4): PC bang + academy + annex
            st("m013_sign_pcbang_2x1", 1, 4),
            st("kr_win_ribbon", 3, 4), st("kr_win_ribbon", 4, 4),
            st("kr_sign_sangga_blue_2x1", 5, 4),
            st("kr_win_casement_lit", 8, 4), st("kr_win_casement_lit", 9, 4),
            # 3F (y=5): Coin noraebang + ribbon glass
            st("kr_win_ribbon", 1, 5), st("kr_win_ribbon", 2, 5),
            st("m013_sign_noraebang_2x1", 3, 5),
            st("kr_win_ribbon", 5, 5), st("kr_win_ribbon", 6, 5),
            st("kr_win_veranda", 8, 5), st("kr_win_veranda", 9, 5),
            # 2.5F (y=6): Multi-tenant horizontal signs
            st("kr_sign_sangga_green_2x1", 1, 6),
            st("kr_win_casement_lit", 3, 6), st("kr_win_casement_lit", 4, 6),
            st("kr_sign_sangga_red_2x1", 5, 6),
            st("kr_win_casement_lit", 8, 6),
            # 2F (y=7): Ribbon & balcony bays
            *[st("kr_win_ribbon", x, 7) for x in range(1, 7)],
            st("kr_win_balc", 8, 7), st("kr_win_balc", 9, 7),
            # 2F fascia (y=8)
            st("m013_sign_pcbang_2x1", 1, 8),
            st("kr_sign_sangga_blue_2x1", 4, 8),
            st("kr_sign_sangga_green_2x1", 7, 8),
            # Stacked vertical protruding signs along right tower & annex piers
            st("m013_sign_multi_vert_1x2", 7, 4),
            st("kr_sign_vert_1x2", 10, 5),
            st("m013_sign_multi_vert_1x2", 10, 7),
            # 1F street fascia (y=9): CVS + yakguk + awnings
            st("m013_sign_cvs_2x1", 1, 9),
            st("kr_awning_blue_2x1", 3, 9),
            st("m013_sign_pharmacy_1x1", 5, 9),
            st("kr_sign_sangga_green_2x1", 6, 9),
            st("kr_awning_red_2x1", 8, 9),
            # Ground floor (y=10): dual main & shop entrances + barber pole accent
            st("kr_win_shop_2x1", 1, 10),
            st("kr_door_apt_2x1", 3, 10),
            st("kr_win_shop_2x1", 5, 10),
            st("kr_door_sangga_2x1", 7, 10),
            st("m013_prop_barber_pole", 9, 10),
        ],
    })

    return buildings


def main() -> dict[str, Any]:
    bespoke_ids = build_bespoke_parts()
    print(f"[{PACK_ID}] Generated {len(bespoke_ids)} bespoke parts: {', '.join(bespoke_ids)}")
    buildings = make_buildings()
    return build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
