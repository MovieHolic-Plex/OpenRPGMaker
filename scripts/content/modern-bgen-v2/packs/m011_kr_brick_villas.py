"""Global Modern 2,000 Pack `m011_kr_brick_villas` — Korean Residential Villas & Houses (20 Buildings).

Generates 6 bespoke Korean residential modular parts (`m011_*`) and compiles 20 distinct
Korean villas, multi-family dagagu houses, piloti villas, yangok detached homes, and
sharehouse residences into:
  tiledata/modern-city/global2000/packs/m011_kr_brick_villas/

Run:
  PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m011_kr_brick_villas.py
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

PACK_ID = "m011_kr_brick_villas"
PACK_CODE = "m011"
REGION = "kr"
PACK_TITLE = "한국 적벽돌 빌라·옥탑방 주택 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Korean Villa & Residential Parts (`m011_*`)
# ---------------------------------------------------------------------------

def make_m011_prop_piloti_bay_2x1() -> Image.Image:
    """32x16 Korean 1F piloti parking bay opening (`필로티 주차장 개구부`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_mid = rc("concrete", 3)
    c_hi = rc("concrete", 5)
    st_mid = rc("stone", 4)
    st_hi = rc("stone", 5)
    a_dk = rc("asphalt", 0)
    a_sh = rc("asphalt", 1)
    a_mid = rc("asphalt", 2)
    p_mid = rc("pavement", 4)
    p_lo = rc("pavement", 2)
    s_lo = rc("steel", 2)
    s_mid = rc("steel", 3)
    s_hi = rc("steel", 5)
    gl_dk = rc("glass", 2)
    gl_hi = rc("glass", 4)
    yel = rc("yellow", 4)
    yel_hi = rc("yellow", 5)

    # Top structural concrete beam
    _fill(im, 1, 0, 31, 1, c_out)
    _fill(im, 1, 1, 31, 3, c_hi)
    _fill(im, 1, 3, 31, 4, c_mid)

    # Recessed dark parking cavity
    _fill(im, 4, 4, 28, 15, a_sh)
    _fill(im, 4, 4, 28, 6, a_dk)  # deep ceiling shadow
    # Concrete driveway apron flush on bottom
    _fill(im, 4, 13, 28, 15, p_mid)
    _fill(im, 4, 15, 28, 16, p_lo)

    # Subtle parked compact sedan front silhouette inside piloti bay
    _fill(im, 9, 6, 23, 9, s_lo)
    _fill(im, 10, 7, 22, 9, gl_dk)   # windshield
    _set(im, 11, 7, gl_hi)
    _set(im, 12, 7, gl_hi)
    _fill(im, 8, 9, 24, 13, s_mid)   # hood & bumper
    _fill(im, 9, 9, 23, 10, s_hi)    # hood highlight
    _fill(im, 12, 11, 20, 12, a_dk)  # radiator grille
    _fill(im, 9, 10, 11, 12, yel_hi) # left headlight
    _fill(im, 21, 10, 23, 12, yel_hi) # right headlight
    _fill(im, 9, 13, 12, 14, a_dk)   # left tire
    _fill(im, 20, 13, 23, 14, a_dk)  # right tire

    # Flanking granite-clad piloti structural columns with yellow-black safety bumpers
    for cx0, cx1 in ((1, 5), (27, 31)):
        _fill(im, cx0, 1, cx1, 16, c_out)
        _fill(im, cx0 + 1, 2, cx1 - 1, 15, st_mid)
        _fill(im, cx0 + 1, 2, cx0 + 2, 11, st_hi)
        # Safety stripes near column foot
        _fill(im, cx0 + 1, 11, cx1 - 1, 12, yel)
        _fill(im, cx0 + 1, 12, cx1 - 1, 13, a_dk)
        _fill(im, cx0 + 1, 13, cx1 - 1, 14, yel)
        _fill(im, cx0 + 1, 14, cx1 - 1, 15, a_dk)
    return im


def make_m011_win_villa_balc_2x1() -> Image.Image:
    """32x16 Korean villa wide veranda balcony (`빌라 베란다 발코니`) with planter & mini AC."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 3)
    st_hi = rc("steel", 5)
    cw_mid = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 5)
    w_hi = rc("white", 6)
    gl_dk = rc("glass", 1)
    gl_mid = rc("glass", 3)
    gl_lt = rc("glass", 4)
    gl_hi = rc("glass", 5)
    c_lo = rc("concrete", 1)
    c_mid = rc("concrete", 3)
    c_hi = rc("concrete", 5)

    # Wide PVC sliding veranda window opening (x=3..29, y=1..12)
    _fill(im, 2, 1, 30, 13, st_dk)
    _fill(im, 3, 2, 29, 12, w_hi)
    # 3 sliding glass panes
    _fill(im, 4, 3, 11, 11, gl_mid)
    _fill(im, 12, 3, 20, 11, gl_lt)
    _fill(im, 21, 3, 28, 11, gl_mid)
    _fill(im, 4, 3, 28, 5, gl_dk)  # lintel shadow
    # Sliding frame bars
    _fill(im, 11, 2, 12, 12, cw_mid)
    _fill(im, 20, 2, 21, 12, cw_mid)
    # Crisp sky glints
    for gx, gy in ((5, 8), (6, 7), (14, 8), (15, 7), (23, 7), (24, 6)):
        _set(im, gx, gy, gl_hi)

    # Cozy terracotta planter pot on left balcony ledge (x=4..9)
    _fill(im, 4, 9, 9, 12, rc("brick", 4))
    _fill(im, 5, 10, 8, 12, rc("brick", 3))
    _set(im, 5, 8, rc("foliage", 5))
    _set(im, 6, 8, rc("foliage", 4))
    _set(im, 7, 8, rc("foliage", 5))
    _set(im, 6, 7, rc("red", 4))

    # Mini white AC outdoor condenser tucked on right corner (x=23..28)
    _fill(im, 23, 8, 29, 13, st_dk)
    _fill(im, 24, 9, 28, 12, cw_hi)
    _fill(im, 25, 10, 27, 12, st_mid)

    # Projecting stainless balcony handrail & vertical bars (y=8..14)
    _fill(im, 1, 8, 31, 9, w_hi)
    _fill(im, 1, 9, 31, 10, st_mid)
    for bx in range(2, 31, 3):
        _fill(im, bx, 10, bx + 1, 13, st_hi)
    _fill(im, 1, 8, 2, 14, st_out)
    _fill(im, 30, 8, 31, 14, st_out)

    # Balcony floor slab bevel & underside cast shadow
    _fill(im, 1, 13, 31, 14, c_hi)
    _fill(im, 1, 14, 31, 15, c_mid)
    _fill(im, 2, 15, 30, 16, c_lo)
    return im


def make_m011_win_stairwell_1x2() -> Image.Image:
    """16x32 Korean villa 2-story vertical stairwell glass-block window (`계단실 세로 유리창`)."""
    im = Image.new("RGBA", (16, 32), TRANSPARENT)
    c_out = rc("concrete", 0)
    c_lo = rc("concrete", 2)
    c_mid = rc("concrete", 4)
    c_hi = rc("concrete", 5)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 3)
    gl_dk = rc("glass", 2)
    gl_mid = rc("glass", 3)
    gl_lt = rc("glass", 4)
    gl_hi = rc("glass", 5)
    cw_hi = rc("coolwhite", 5)
    yel_mid = rc("yellow", 4)
    yel_hi = rc("yellow", 5)

    # Outer recessed concrete vertical surround
    _fill(im, 3, 1, 13, 31, c_out)
    _fill(im, 4, 2, 12, 30, c_hi)
    _fill(im, 5, 3, 11, 29, st_dk)

    # Stacked square glass-block panes (upper & lower flights)
    for y in range(4, 28):
        if y in (14, 15, 16, 17):
            continue
        for x in range(6, 10):
            if (y - 4) % 4 == 0:
                _set(im, x, y, cw_hi)
            elif x == 6:
                _set(im, x, y, gl_lt)
            elif x == 9:
                _set(im, x, y, gl_dk)
            else:
                _set(im, x, y, gl_mid)
        if (y - 4) % 4 == 1:
            _set(im, 7, y, gl_hi)

    # Warm interior stairwell landing bulb glow behind middle glass blocks
    _fill(im, 6, 9, 10, 13, yel_mid)
    _fill(im, 7, 10, 9, 12, yel_hi)
    _fill(im, 6, 12, 10, 13, cw_hi)

    # Mid-floor concrete stairwell landing slab band
    _fill(im, 4, 14, 12, 15, c_hi)
    _fill(im, 4, 15, 12, 17, c_mid)
    _fill(im, 4, 17, 12, 18, c_lo)
    _fill(im, 5, 18, 11, 19, st_mid)

    # Bottom sill
    _fill(im, 3, 29, 13, 30, c_hi)
    _fill(im, 3, 30, 13, 31, c_out)
    return im


def make_m011_door_gate_yangok_2x1() -> Image.Image:
    """32x16 Classic Korean detached yangok house iron double gate & brick piers (`양옥 대문`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    b_out = rc("brick", 0)
    b_lo = rc("brick", 2)
    b_mid = rc("brick", 3)
    b_hi = rc("brick", 4)
    cw_mid = rc("coolwhite", 3)
    cw_hi = rc("coolwhite", 5)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_lo = rc("steel", 2)
    st_mid = rc("steel", 3)
    st_hi = rc("steel", 5)
    a_sh = rc("asphalt", 1)
    s_hi = rc("stone", 5)
    s_out = rc("stone", 0)
    yel = rc("yellow", 4)

    # Recessed shadowed walkway behind wrought-iron gate
    _fill(im, 6, 3, 26, 15, a_sh)

    # Double wrought-iron gate leaves (x=6..26, y=3..14)
    _fill(im, 6, 3, 26, 4, st_out)
    _fill(im, 6, 4, 26, 5, st_hi)
    _fill(im, 15, 3, 17, 15, st_out)  # center double-leaf meeting seam
    for gx in range(8, 25, 3):
        if gx in (15, 16):
            continue
        _fill(im, gx, 4, gx + 1, 14, st_mid)
        _set(im, gx, 3, st_hi)  # spear tip highlight
    # Mid horizontal ornamental bar + gold diamond accents
    _fill(im, 6, 9, 26, 10, st_dk)
    _set(im, 11, 7, yel)
    _set(im, 20, 7, yel)
    # Lower solid dark-steel kickplate panel
    _fill(im, 7, 10, 15, 14, st_lo)
    _fill(im, 17, 10, 25, 14, st_lo)
    _fill(im, 8, 11, 14, 13, st_mid)
    _fill(im, 18, 11, 24, 13, st_mid)
    _set(im, 14, 9, yel)
    _set(im, 17, 9, yel)

    # Left & right red-brick gate pillars with concrete coping caps
    for px0, px1 in ((1, 6), (26, 31)):
        _fill(im, px0, 1, px1, 15, b_out)
        _fill(im, px0, 1, px1, 3, cw_hi)
        _fill(im, px0, 3, px1, 4, cw_mid)
        for y in range(4, 15):
            for x in range(px0 + 1, px1 - 1):
                if y % 3 == 0:
                    _set(im, x, y, b_lo)
                elif (x + y) % 2 == 0:
                    _set(im, x, y, b_hi)
                else:
                    _set(im, x, y, b_mid)

    # Blue Korean street address plate (`도로명 주소판`) on left brick pier
    _fill(im, 2, 5, 5, 8, rc("blue", 3))
    _set(im, 3, 6, rc("white", 6))
    # Intercom bell on right brick pier
    _fill(im, 27, 7, 30, 10, st_dk)
    _set(im, 28, 8, yel)

    # Flush stone threshold step (`디딤돌`)
    _fill(im, 1, 14, 31, 15, s_hi)
    _fill(im, 1, 15, 31, 16, s_out)
    return im


def make_m011_prop_rooftop_drying_2x1() -> Image.Image:
    """32x16 Grounded Korean rooftop laundry drying rack + kimchi jars (`옥상 빨래건조대·장독대`)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out = rc("steel", 0)
    st_mid = rc("steel", 3)
    st_hi = rc("steel", 5)
    w_hi = rc("white", 6)
    w_lo = rc("coolwhite", 3)
    b_mid = rc("blue", 4)
    b_lo = rc("blue", 2)
    pk_hi = rc("pink", 4)
    pk_lo = rc("pink", 2)
    ch_out = rc("cha", 0)
    ch_dk = rc("cha", 1)
    ch_mid = rc("cha", 3)
    ch_hi = rc("cha", 5)
    s_hi = rc("stone", 5)
    s_lo = rc("stone", 2)
    sh = rc("ink", 1)

    # Left: Stainless steel folding laundry drying rack (x=2..19, y=3..14)
    _fill(im, 3, 14, 18, 15, sh)
    # Legs
    _fill(im, 3, 5, 5, 14, st_out)
    _fill(im, 4, 5, 5, 13, st_hi)
    _fill(im, 16, 5, 18, 14, st_out)
    _fill(im, 16, 5, 17, 13, st_mid)
    # Top drying bars
    _fill(im, 2, 4, 19, 5, st_out)
    _fill(im, 3, 5, 18, 6, st_hi)
    # 3 hanging colorful folded garments/towels
    _fill(im, 5, 5, 9, 12, w_hi)
    _fill(im, 5, 11, 9, 12, w_lo)
    _fill(im, 9, 5, 13, 11, b_mid)
    _fill(im, 9, 10, 13, 11, b_lo)
    _fill(im, 13, 5, 16, 12, pk_hi)
    _fill(im, 13, 11, 16, 12, pk_lo)

    # Right: Traditional stone pad + 2 glossy earthenware jangdok jars (x=20..30)
    _fill(im, 20, 12, 31, 14, s_hi)
    _fill(im, 20, 14, 31, 15, s_lo)
    _fill(im, 21, 15, 30, 16, sh)
    # Larger left jar (x=21..26, y=5..13)
    _fill(im, 22, 5, 25, 6, ch_out)
    _fill(im, 21, 6, 26, 13, ch_out)
    _fill(im, 22, 6, 25, 7, ch_hi)   # lid
    _fill(im, 22, 7, 25, 12, ch_mid)
    _set(im, 22, 8, ch_hi)
    _set(im, 22, 9, ch_hi)
    _fill(im, 24, 8, 25, 12, ch_dk)
    # Smaller right jar (x=26..30, y=7..13)
    _fill(im, 26, 7, 30, 13, ch_out)
    _fill(im, 27, 8, 29, 9, ch_hi)
    _fill(im, 27, 9, 29, 12, ch_mid)
    _set(im, 27, 10, ch_hi)
    return im


def make_m011_prop_villa_plaque_1x1() -> Image.Image:
    """16x16 Korean villa engraved stone nameplate & stainless mailbox cluster (`빌라 현판·우편함`)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    n_out = rc("navy", 0)
    n_dk = rc("navy", 1)
    st_out = rc("steel", 0)
    st_dk = rc("steel", 1)
    st_mid = rc("steel", 4)
    st_hi = rc("steel", 6)
    cr_hi = rc("cream", 5)
    yel = rc("yellow", 4)
    r_acc = rc("red", 4)

    # Upper polished dark granite villa nameplate (x=2..14, y=2..8)
    _fill(im, 2, 2, 14, 8, n_out)
    _fill(im, 3, 3, 13, 7, n_dk)
    _fill(im, 3, 3, 13, 4, cr_hi)  # top bevel
    # Gold engraved calligraphy strokes
    for gx in (4, 7, 10):
        _fill(im, gx, 5, gx + 2, 6, yel)

    # Lower stainless steel 3x2 mailbox cluster (x=2..14, y=9..15)
    _fill(im, 2, 9, 14, 15, st_out)
    for row_y in (10, 12):
        for col_x in (3, 7, 11):
            _fill(im, col_x, row_y, col_x + 3, row_y + 2, st_mid)
            _set(im, col_x, row_y, st_hi)
            _set(im, col_x + 1, row_y, st_dk)  # mail slot
            _set(im, col_x + 2, row_y + 1, r_acc if col_x == 7 else st_dk)
    return im


def build_bespoke_parts() -> list[str]:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts: list[tuple[str, Image.Image]] = [
        ("m011_prop_piloti_bay_2x1", make_m011_prop_piloti_bay_2x1()),
        ("m011_win_villa_balc_2x1", make_m011_win_villa_balc_2x1()),
        ("m011_win_stairwell_1x2", make_m011_win_stairwell_1x2()),
        ("m011_door_gate_yangok_2x1", make_m011_door_gate_yangok_2x1()),
        ("m011_prop_rooftop_drying_2x1", make_m011_prop_rooftop_drying_2x1()),
        ("m011_prop_villa_plaque_1x1", make_m011_prop_villa_plaque_1x1()),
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
# 20 Distinct Korean Brick Villas & Residential Houses
# ---------------------------------------------------------------------------

def build_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = [
        # 1. Classic 1990s red-brick 4F villa with green urethane roof (8x7)
        {
            "id": "m011_01_redbrick_4f",
            "nameKo": "90년대 적벽돌 4층 빌라",
            "nameEn": "1990s Red-Brick 4F Villa",
            "category": "residential",
            "style": "kr_villa",
            "interior": "villa",
            "width": 8,
            "height": 7,
            "doorEvents": [{"x": 3, "y": 6, "w": 1, "h": 1, "label": "현관"}],
            "tags": ["빌라", "적벽돌", "4층", "다세대", "녹색옥상", "villa", "red-brick", "residential"],
            "stamps": [
                deck("kr_deck_green", 0, 0, 8, 3),
                *walls("kr_wall_brick", 0, 3, 6, 8),
                # Rooftop grounded props
                st("kr_prop_tank_steel", 1, 1),
                st("m011_prop_rooftop_drying_2x1", 3, 1),
                st("kr_prop_hvac", 6, 1),
                # Upper facade (rows 3..5)
                st("m011_win_villa_balc_2x1", 1, 3),
                st("kr_win_casement_lit", 3, 3),
                st("kr_win_casement", 4, 3),
                st("m011_win_villa_balc_2x1", 5, 3),
                st("m011_win_villa_balc_2x1", 1, 4),
                st("m011_win_stairwell_1x2", 3, 4),
                st("kr_win_casement", 4, 4),
                st("m011_win_villa_balc_2x1", 5, 4),
                st("m011_win_villa_balc_2x1", 1, 5),
                st("kr_win_casement_lit", 4, 5),
                st("m011_win_villa_balc_2x1", 5, 5),
                # Ground floor (row 6)
                st("kr_win_veranda", 1, 6),
                st("kr_door_villa_1x1", 3, 6),
                st("m011_prop_villa_plaque_1x1", 4, 6),
                st("kr_win_casement_lit", 5, 6),
                st("kr_win_casement", 6, 6),
            ],
        },

        # 2. Red-brick villa with oktapbang rooftop room (8x8)
        {
            "id": "m011_02_oktapbang_villa",
            "nameKo": "옥탑방 적벽돌 빌라",
            "nameEn": "Red-Brick Villa with Oktapbang",
            "category": "residential",
            "style": "kr_villa",
            "interior": "villa",
            "width": 8,
            "height": 8,
            "doorEvents": [{"x": 4, "y": 7, "w": 1, "h": 1, "label": "현관"}],
            "tags": ["옥탑방", "적벽돌", "빌라", "녹색옥상", "장독대", "oktapbang", "rooftop-room", "villa"],
            "stamps": [
                deck("kr_deck_green", 0, 0, 8, 3),
                *walls("kr_wall_brick", 0, 3, 7, 8),
                # Rooftop oktapbang + clothesline + steel water tank
                st("kr_prop_oktapbang_2x2", 1, 0),
                st("kr_prop_antenna", 4, 0),
                st("kr_prop_tank_steel", 6, 1),
                st("m011_prop_rooftop_drying_2x1", 4, 1),
                # Upper facade (rows 3..6)
                st("kr_win_veranda", 1, 3),
                st("kr_win_casement_lit", 2, 3),
                st("kr_win_casement", 4, 3),
                st("kr_win_veranda", 5, 3),
                st("kr_win_balc", 6, 3),
                st("m011_win_villa_balc_2x1", 1, 4),
                st("m011_win_stairwell_1x2", 4, 4),
                st("kr_win_veranda", 5, 4),
                st("kr_win_casement_lit", 6, 4),
                st("m011_win_villa_balc_2x1", 1, 5),
                st("kr_win_balc", 5, 5),
                st("kr_win_casement", 6, 5),
                st("kr_win_veranda", 1, 6),
                st("kr_win_casement", 2, 6),
                st("kr_win_casement_lit", 4, 6),
                st("m011_win_villa_balc_2x1", 5, 6),
                # Ground floor (row 7)
                st("kr_win_casement_lit", 1, 7),
                st("kr_win_casement", 2, 7),
                st("m011_prop_villa_plaque_1x1", 3, 7),
                st("kr_door_villa_1x1", 4, 7),
                st("kr_win_veranda", 6, 7),
            ],
        },

        # 3. Piloti modern stone-clad villa (8x8)
        {
            "id": "m011_03_piloti_stone_villa",
            "nameKo": "필로티 석재 모던 빌라",
            "nameEn": "Piloti Modern Stone-Clad Villa",
            "category": "residential",
            "style": "kr_piloti",
            "interior": "villa",
            "width": 8,
            "height": 8,
            "doorEvents": [{"x": 5, "y": 7, "w": 2, "h": 1, "label": "공동현관"}],
            "tags": ["필로티", "석재빌라", "신축빌라", "주차장", "piloti", "stone-villa", "modern"],
            "stamps": [
                deck("kr_deck_conc", 0, 0, 8, 2),
                *walls("gl_wall_sandstone", 0, 2, 7, 8),
                # Rooftop props
                st("kr_prop_hvac", 1, 0),
                st("kr_prop_solar_2x1", 3, 0),
                st("kr_prop_hvac", 6, 0),
                # Upper facade (rows 2..6)
                st("m011_win_villa_balc_2x1", 1, 2),
                st("kr_win_veranda", 3, 2),
                st("kr_win_ribbon", 5, 2),
                st("kr_win_ribbon", 6, 2),
                st("m011_win_villa_balc_2x1", 1, 3),
                st("kr_win_casement_lit", 3, 3),
                st("m011_win_stairwell_1x2", 5, 3),
                st("kr_win_balc", 6, 3),
                st("kr_win_veranda", 1, 4),
                st("kr_win_veranda", 2, 4),
                st("kr_win_casement", 3, 4),
                st("kr_win_casement_lit", 6, 4),
                st("m011_win_villa_balc_2x1", 1, 5),
                st("kr_win_casement", 3, 5),
                st("m011_win_stairwell_1x2", 5, 5),
                st("kr_win_balc", 6, 5),
                st("kr_win_veranda", 1, 6),
                st("kr_win_casement_lit", 2, 6),
                st("kr_win_casement", 3, 6),
                st("kr_win_casement", 6, 6),
                # 1F Piloti parking + modern lobby entrance (row 7)
                st("m011_prop_piloti_bay_2x1", 1, 7),
                st("m011_prop_piloti_bay_2x1", 3, 7),
                st("kr_door_apt_2x1", 5, 7),
            ],
        },

        # 4. Cream-stucco multi-family dagagu house (7x7)
        {
            "id": "m011_04_cream_dagagu",
            "nameKo": "크림 스터코 다가구 주택",
            "nameEn": "Cream-Stucco Multi-Family Dagagu House",
            "category": "residential",
            "style": "kr_dagagu",
            "interior": "villa",
            "width": 7,
            "height": 7,
            "doorEvents": [{"x": 2, "y": 6, "w": 1, "h": 1, "label": "현관"}],
            "tags": ["다가구", "스터코", "크림벽", "원룸주택", "dagagu", "stucco", "multi-family"],
            "stamps": [
                deck("kr_deck_green", 0, 0, 7, 2),
                *walls("kr_wall_sangga", 0, 2, 6, 7),
                # Rooftop props
                st("kr_prop_tank_steel", 1, 0),
                st("m011_prop_rooftop_drying_2x1", 3, 0),
                st("kr_prop_hvac", 5, 0),
                # Upper facade (rows 2..5)
                st("kr_win_casement", 1, 2),
                st("kr_win_casement_lit", 2, 2),
                st("m011_win_villa_balc_2x1", 4, 2),
                st("kr_win_balc", 1, 3),
                st("m011_win_stairwell_1x2", 2, 3),
                st("kr_win_veranda", 4, 3),
                st("kr_win_casement_lit", 5, 3),
                st("kr_win_casement_lit", 1, 4),
                st("m011_win_villa_balc_2x1", 4, 4),
                st("kr_win_veranda", 1, 5),
                st("kr_win_casement", 2, 5),
                st("kr_win_balc", 4, 5),
                st("kr_win_casement", 5, 5),
                # Ground floor (row 6)
                st("kr_win_casement_lit", 1, 6),
                st("kr_door_villa_1x1", 2, 6),
                st("m011_prop_villa_plaque_1x1", 3, 6),
                st("m011_prop_piloti_bay_2x1", 4, 6),
            ],
        },

        # 5. 2F detached yangok house with green roof (7x5)
        {
            "id": "m011_05_yangok_green_2f",
            "nameKo": "2층 초록지붕 양옥 단독주택",
            "nameEn": "2F Detached Yangok House with Green Roof",
            "category": "residential",
            "style": "kr_yangok",
            "interior": "house",
            "width": 7,
            "height": 5,
            "doorEvents": [{"x": 2, "y": 4, "w": 2, "h": 1, "label": "대문"}],
            "tags": ["양옥", "단독주택", "초록지붕", "2층주택", "yangok", "detached", "green-roof"],
            "stamps": [
                *sloped_roof("kr_roof_metal_green", 0, 0, 7, 3),
                *walls("kr_wall_brick", 0, 3, 4, 7),
                # Rooftop chimney & TV antenna grounded on solid roof
                st("kr_prop_antenna", 1, 0),
                st("kr_prop_chimney", 5, 0),
                # 2F facade (row 3)
                st("m011_win_villa_balc_2x1", 1, 3),
                st("kr_win_casement_lit", 4, 3),
                st("kr_win_casement", 5, 3),
                # 1F facade with ornate yangok iron gate (row 4)
                st("m011_prop_villa_plaque_1x1", 1, 4),
                st("m011_door_gate_yangok_2x1", 2, 4),
                st("kr_win_veranda", 4, 4),
                st("kr_win_casement_lit", 5, 4),
            ],
        },

        # 6. Hillside terraced red-brick house (9x7)
        {
            "id": "m011_06_hillside_terraced",
            "nameKo": "언덕 계단식 적벽돌 주택",
            "nameEn": "Hillside Terraced Red-Brick House",
            "category": "residential",
            "style": "kr_villa",
            "interior": "house",
            "width": 9,
            "height": 7,
            "doorEvents": [
                {"x": 2, "y": 6, "w": 1, "h": 1, "label": "상층 현관"},
                {"x": 6, "y": 6, "w": 1, "h": 1, "label": "하층 현관"},
            ],
            "tags": ["언덕주택", "계단식", "적벽돌", "테라스", "hillside", "terraced", "red-brick"],
            "stamps": [
                # Upper left hillside volume (x=0..4, y=0..6)
                deck("kr_deck_green", 0, 0, 5, 2),
                *walls("kr_wall_brick", 0, 2, 6, 5),
                # Lower right terraced volume (x=5..8, y=2..6)
                deck("kr_deck_green", 5, 2, 4, 2),
                *walls("kr_wall_brick", 5, 4, 6, 4),
                # Grounded rooftop props on both terrace levels
                st("kr_prop_tank_steel", 1, 0),
                st("kr_prop_chimney", 3, 0),
                st("m011_prop_rooftop_drying_2x1", 6, 2),
                # Left wing facade (rows 2..6)
                st("kr_win_veranda", 1, 2),
                st("kr_win_casement_lit", 3, 2),
                st("m011_win_villa_balc_2x1", 1, 3),
                st("kr_win_casement", 3, 3),
                st("kr_win_balc", 1, 4),
                st("m011_win_stairwell_1x2", 2, 4),
                st("kr_win_casement_lit", 3, 4),
                st("kr_win_casement", 1, 5),
                st("kr_win_veranda", 3, 5),
                st("m011_prop_villa_plaque_1x1", 1, 6),
                st("kr_door_villa_1x1", 2, 6),
                st("kr_win_casement_lit", 3, 6),
                # Right terrace wing facade (rows 4..6)
                st("kr_win_veranda", 6, 4),
                st("kr_win_casement_lit", 7, 4),
                st("kr_win_balc", 6, 5),
                st("kr_win_casement", 7, 5),
                st("kr_door_villa_1x1", 6, 6),
                st("kr_win_casement", 7, 6),
            ],
        },

        # 7. Corner brick villa with 1F garage (8x7)
        {
            "id": "m011_07_corner_garage_villa",
            "nameKo": "1층 차고 코너 벽돌 빌라",
            "nameEn": "Corner Brick Villa with 1F Garage",
            "category": "residential",
            "style": "kr_villa",
            "interior": "villa",
            "width": 8,
            "height": 7,
            "doorEvents": [
                {"x": 4, "y": 6, "w": 1, "h": 1, "label": "현관"},
                {"x": 1, "y": 6, "w": 2, "h": 1, "label": "차고"},
            ],
            "tags": ["차고", "코너빌라", "적벽돌", "셔터", "garage", "corner-villa", "red-brick"],
            "stamps": [
                deck("kr_deck_tile", 0, 0, 8, 2),
                *walls("kr_wall_brick", 0, 2, 6, 8),
                # Rooftop props
                st("kr_prop_hvac", 1, 0),
                st("kr_prop_hvac", 2, 0),
                st("kr_prop_solar_2x1", 5, 0),
                # Upper facade (rows 2..5)
                st("m011_win_villa_balc_2x1", 1, 2),
                st("kr_win_casement", 4, 2),
                st("kr_win_casement_lit", 5, 2),
                st("kr_win_veranda", 6, 2),
                st("m011_win_villa_balc_2x1", 1, 3),
                st("m011_win_stairwell_1x2", 4, 3),
                st("kr_win_casement", 5, 3),
                st("kr_win_casement_lit", 6, 3),
                st("m011_win_villa_balc_2x1", 1, 4),
                st("kr_win_casement_lit", 5, 4),
                st("kr_win_balc", 6, 4),
                st("kr_win_veranda", 1, 5),
                st("kr_win_casement", 2, 5),
                st("kr_win_casement", 4, 5),
                st("kr_win_veranda", 5, 5),
                st("kr_win_casement_lit", 6, 5),
                # Ground floor with 1F garage shutter + side villa entry (row 6)
                st("kr_door_shutter_2x1", 1, 6),
                st("kr_door_villa_1x1", 4, 6),
                st("m011_prop_villa_plaque_1x1", 5, 6),
                st("kr_win_casement", 6, 6),
            ],
        },

        # 8. Narrow studio one-room villa (5x9)
        {
            "id": "m011_08_narrow_oneroom",
            "nameKo": "협소 원룸 빌라",
            "nameEn": "Narrow Studio One-Room Villa",
            "category": "residential",
            "style": "kr_villa",
            "interior": "studio",
            "width": 5,
            "height": 9,
            "doorEvents": [{"x": 1, "y": 8, "w": 1, "h": 1, "label": "원룸 현관"}],
            "tags": ["원룸", "협소빌라", "자취방", "적벽돌", "oneroom", "studio", "narrow-villa"],
            "stamps": [
                deck("kr_deck_green", 0, 0, 5, 2),
                *walls("kr_wall_brick", 0, 2, 8, 5),
                # Rooftop props
                st("kr_prop_tank_steel", 1, 0),
                st("kr_prop_hvac", 3, 0),
                # Narrow 6-story studio facade (rows 2..7)
                st("kr_win_casement", 1, 2),
                st("kr_win_veranda", 2, 2),
                st("kr_win_casement_lit", 3, 2),
                st("m011_win_stairwell_1x2", 1, 3),
                st("kr_win_balc", 2, 3),
                st("kr_win_casement", 3, 3),
                st("kr_win_casement_lit", 2, 4),
                st("kr_win_balc", 3, 4),
                st("m011_win_stairwell_1x2", 1, 5),
                st("kr_win_veranda", 2, 5),
                st("kr_win_casement", 3, 5),
                st("kr_win_casement", 2, 6),
                st("kr_win_casement_lit", 3, 6),
                st("kr_win_casement_lit", 1, 7),
                st("kr_win_balc", 2, 7),
                st("kr_win_casement", 3, 7),
                # Ground floor (row 8)
                st("kr_door_villa_1x1", 1, 8),
                st("m011_prop_villa_plaque_1x1", 2, 8),
                st("kr_win_casement_lit", 3, 8),
            ],
        },

        # 9. Terracotta-roof suburban villa (8x6)
        {
            "id": "m011_09_terracotta_suburban",
            "nameKo": "테라코타 지붕 교외 빌라",
            "nameEn": "Terracotta-Roof Suburban Villa",
            "category": "residential",
            "style": "kr_villa",
            "interior": "villa",
            "width": 8,
            "height": 6,
            "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1, "label": "현관"}],
            "tags": ["테라코타", "교외빌라", "유럽풍빌라", "전원주택", "terracotta", "suburban", "villa"],
            "stamps": [
                *sloped_roof("kr_roof_terracotta", 0, 0, 8, 3),
                *walls("kr_wall_sangga", 0, 3, 5, 8),
                # Grounded rooftop chimney
                st("kr_prop_chimney", 6, 0),
                # Upper facade (rows 3..4)
                st("m011_win_villa_balc_2x1", 1, 3),
                st("gl_win_arched", 3, 3),
                st("gl_win_arched", 4, 3),
                st("m011_win_villa_balc_2x1", 5, 3),
                st("kr_win_veranda", 1, 4),
                st("kr_win_casement_lit", 2, 4),
                st("kr_win_casement", 3, 4),
                st("kr_win_casement_lit", 4, 4),
                st("kr_win_casement", 5, 4),
                st("kr_win_veranda", 6, 4),
                # Ground floor (row 5)
                st("kr_win_casement_lit", 1, 5),
                st("kr_door_apt_2x1", 3, 5),
                st("m011_prop_villa_plaque_1x1", 5, 5),
                st("kr_win_casement", 6, 5),
            ],
        },

        # 10. Twin-wing row villa (10x7)
        {
            "id": "m011_10_twin_wing_row",
            "nameKo": "쌍둥이 동 연립 빌라",
            "nameEn": "Twin-Wing Row Villa",
            "category": "residential",
            "style": "kr_villa",
            "interior": "villa",
            "width": 10,
            "height": 7,
            "doorEvents": [
                {"x": 2, "y": 6, "w": 1, "h": 1, "label": "A동 현관"},
                {"x": 7, "y": 6, "w": 1, "h": 1, "label": "B동 현관"},
            ],
            "tags": ["연립주택", "쌍둥이빌라", "적벽돌", "다세대", "row-villa", "twin-wing", "red-brick"],
            "stamps": [
                # Twin joined green urethane decks (x=0..4 & x=5..9)
                deck("kr_deck_green", 0, 0, 5, 2),
                deck("kr_deck_green", 5, 0, 5, 2),
                *walls("kr_wall_brick", 0, 2, 6, 5),
                *walls("kr_wall_brick", 5, 2, 6, 5),
                # Rooftop props on both wings
                st("kr_prop_tank_steel", 1, 0),
                st("kr_prop_hvac", 3, 0),
                st("m011_prop_rooftop_drying_2x1", 6, 0),
                st("kr_prop_hvac", 8, 0),
                # Left wing facade (x=1..3, rows 2..5)
                st("kr_win_veranda", 1, 2),
                st("kr_win_casement_lit", 2, 2),
                st("kr_win_veranda", 3, 2),
                st("kr_win_balc", 1, 3),
                st("m011_win_stairwell_1x2", 2, 3),
                st("kr_win_balc", 3, 3),
                st("kr_win_casement_lit", 1, 4),
                st("kr_win_casement", 3, 4),
                st("kr_win_veranda", 1, 5),
                st("kr_win_casement", 2, 5),
                st("kr_win_veranda", 3, 5),
                # Right wing facade (x=6..8, rows 2..5)
                st("kr_win_veranda", 6, 2),
                st("kr_win_casement", 7, 2),
                st("kr_win_veranda", 8, 2),
                st("kr_win_balc", 6, 3),
                st("m011_win_stairwell_1x2", 7, 3),
                st("kr_win_balc", 8, 3),
                st("kr_win_casement", 6, 4),
                st("kr_win_casement_lit", 8, 4),
                st("kr_win_veranda", 6, 5),
                st("kr_win_casement_lit", 7, 5),
                st("kr_win_veranda", 8, 5),
                # Ground floor twin entrances (row 6)
                st("kr_win_casement", 1, 6),
                st("kr_door_villa_1x1", 2, 6),
                st("m011_prop_villa_plaque_1x1", 3, 6),
                st("m011_prop_villa_plaque_1x1", 6, 6),
                st("kr_door_villa_1x1", 7, 6),
                st("kr_win_casement_lit", 8, 6),
            ],
        },

        # 11. Retro blue-tile detached home (7x5)
        {
            "id": "m011_11_retro_bluetile_home",
            "nameKo": "레트로 파란기와 단독주택",
            "nameEn": "Retro Blue-Tile Detached Home",
            "category": "residential",
            "style": "kr_yangok",
            "interior": "house",
            "width": 7,
            "height": 5,
            "doorEvents": [{"x": 2, "y": 4, "w": 2, "h": 1, "label": "대문"}],
            "tags": ["레트로", "파란기와", "단독주택", "양옥", "retro", "blue-tile", "detached"],
            "stamps": [
                *sloped_roof("gl_roof_teal", 0, 0, 7, 2),
                *walls("kr_wall_brick", 0, 2, 4, 7),
                # Grounded retro chimney & satellite dish
                st("kr_prop_chimney", 1, 0),
                st("gl_prop_sat_dish", 5, 0),
                # Upper facade (rows 2..3)
                st("kr_win_veranda", 1, 2),
                st("kr_win_casement_lit", 3, 2),
                st("kr_win_veranda", 5, 2),
                st("kr_win_balc", 1, 3),
                st("kr_win_casement", 3, 3),
                st("kr_win_balc", 5, 3),
                # Ground floor with yangok gate (row 4)
                st("m011_prop_villa_plaque_1x1", 1, 4),
                st("m011_door_gate_yangok_2x1", 2, 4),
                st("kr_win_casement_lit", 5, 4),
            ],
        },

        # 12. 3F balcony brick house (7x6)
        {
            "id": "m011_12_balcony_brick_3f",
            "nameKo": "3층 발코니 벽돌 주택",
            "nameEn": "3F Balcony Brick House",
            "category": "residential",
            "style": "kr_villa",
            "interior": "house",
            "width": 7,
            "height": 6,
            "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1, "label": "현관"}],
            "tags": ["3층주택", "발코니", "적벽돌", "베란다", "balcony", "brick-house", "3f"],
            "stamps": [
                deck("kr_deck_green", 0, 0, 7, 2),
                *walls("kr_wall_brick", 0, 2, 5, 7),
                # Rooftop skylight + HVAC
                st("gl_prop_skylight_2x1", 1, 0),
                st("kr_prop_hvac", 5, 0),
                # Generous stacked balconies (rows 2..4)
                st("m011_win_villa_balc_2x1", 1, 2),
                st("m011_win_villa_balc_2x1", 4, 2),
                st("m011_win_villa_balc_2x1", 1, 3),
                st("m011_win_villa_balc_2x1", 4, 3),
                st("kr_win_balc", 1, 4),
                st("kr_win_casement_lit", 2, 4),
                st("kr_win_casement", 4, 4),
                st("kr_win_balc", 5, 4),
                # Ground floor (row 5)
                st("m011_prop_villa_plaque_1x1", 1, 5),
                st("kr_door_apt_2x1", 2, 5),
                st("kr_win_casement_lit", 5, 5),
            ],
        },

        # 13. Modern white-concrete townhouse (6x7)
        {
            "id": "m011_13_white_concrete_townhouse",
            "nameKo": "모던 화이트 콘크리트 타운하우스",
            "nameEn": "Modern White-Concrete Townhouse",
            "category": "residential",
            "style": "kr_townhouse",
            "interior": "house",
            "width": 6,
            "height": 7,
            "doorEvents": [{"x": 1, "y": 6, "w": 2, "h": 1, "label": "현관"}],
            "tags": ["타운하우스", "화이트콘크리트", "모던주택", "필로티", "townhouse", "white-concrete", "modern"],
            "stamps": [
                deck("kr_deck_conc", 0, 0, 6, 2),
                *walls("gl_wall_civic_white", 0, 2, 6, 6),
                # Rooftop skylight & HVAC
                st("gl_prop_skylight_2x1", 1, 0),
                st("kr_prop_hvac", 4, 0),
                # Clean architectural fenestration (rows 2..5)
                st("kr_win_ribbon", 1, 2),
                st("kr_win_ribbon", 2, 2),
                st("kr_win_ribbon", 3, 2),
                st("kr_win_ribbon", 4, 2),
                st("kr_win_veranda", 1, 3),
                st("kr_win_veranda", 3, 3),
                st("kr_win_casement_lit", 4, 3),
                st("kr_win_ribbon", 1, 4),
                st("kr_win_ribbon", 2, 4),
                st("kr_win_balc", 3, 4),
                st("kr_win_balc", 4, 4),
                st("m011_win_villa_balc_2x1", 1, 5),
                st("kr_win_casement_lit", 4, 5),
                # Ground floor entrance + piloti garage (row 6)
                st("kr_door_apt_2x1", 1, 6),
                st("m011_prop_piloti_bay_2x1", 3, 6),
            ],
        },

        # 14. Renovated brick duplex (8x6)
        {
            "id": "m011_14_renovated_duplex",
            "nameKo": "리모델링 적벽돌 듀플렉스",
            "nameEn": "Renovated Brick Duplex",
            "category": "residential",
            "style": "kr_townhouse",
            "interior": "house",
            "width": 8,
            "height": 6,
            "doorEvents": [
                {"x": 1, "y": 5, "w": 2, "h": 1, "label": "좌측 출입구"},
                {"x": 5, "y": 5, "w": 1, "h": 1, "label": "우측 출입구"},
            ],
            "tags": ["리모델링", "듀플렉스", "적벽돌", "복층주택", "renovated", "duplex", "brick"],
            "stamps": [
                deck("kr_deck_conc", 0, 0, 8, 2),
                # Two-tone renovation: red brick upper + crisp white concrete lower
                *walls("kr_wall_brick", 0, 2, 3, 8, include_gf=False),
                *walls("gl_wall_civic_white", 0, 4, 5, 8, include_gf=True),
                # Rooftop skylight + solar panel
                st("gl_prop_skylight_2x1", 1, 0),
                st("kr_prop_solar_2x1", 4, 0),
                # Upper brick floors (rows 2..3)
                st("kr_win_ribbon", 1, 2),
                st("kr_win_ribbon", 2, 2),
                st("kr_win_balc", 4, 2),
                st("kr_win_casement_lit", 6, 2),
                st("m011_win_villa_balc_2x1", 1, 3),
                st("kr_win_casement", 4, 3),
                st("m011_win_villa_balc_2x1", 5, 3),
                # Lower white renovated studio/duplex floors (rows 4..5)
                st("kr_win_shop_2x1", 1, 4),
                st("kr_win_casement_lit", 4, 4),
                st("kr_win_shop_2x1", 5, 4),
                st("kr_door_sangga_2x1", 1, 5),
                st("m011_prop_villa_plaque_1x1", 4, 5),
                st("kr_door_villa_1x1", 5, 5),
                st("kr_win_casement_lit", 6, 5),
            ],
        },

        # 15. Corner veranda villa (8x7)
        {
            "id": "m011_15_corner_veranda_villa",
            "nameKo": "코너 베란다 다세대 빌라",
            "nameEn": "Corner Veranda Villa",
            "category": "residential",
            "style": "kr_villa",
            "interior": "villa",
            "width": 8,
            "height": 7,
            "doorEvents": [{"x": 3, "y": 6, "w": 1, "h": 1, "label": "현관"}],
            "tags": ["베란다", "코너빌라", "적벽돌", "다세대", "veranda", "corner-villa", "red-brick"],
            "stamps": [
                deck("kr_deck_green", 0, 0, 8, 2),
                *walls("kr_wall_brick", 0, 2, 6, 8),
                # Rooftop props
                st("m011_prop_rooftop_drying_2x1", 1, 0),
                st("kr_prop_antenna", 4, 0),
                st("kr_prop_tank_steel", 6, 0),
                # Corner veranda rhythm + central stairwell glass strip (rows 2..5)
                st("kr_win_veranda", 1, 2),
                st("kr_win_veranda", 2, 2),
                st("m011_win_stairwell_1x2", 3, 2),
                st("kr_win_veranda", 5, 2),
                st("kr_win_veranda", 6, 2),
                st("kr_win_veranda", 1, 3),
                st("kr_win_casement_lit", 2, 3),
                st("kr_win_casement", 5, 3),
                st("kr_win_veranda", 6, 3),
                st("kr_win_veranda", 1, 4),
                st("kr_win_veranda", 2, 4),
                st("m011_win_stairwell_1x2", 3, 4),
                st("kr_win_veranda", 5, 4),
                st("kr_win_veranda", 6, 4),
                st("kr_win_balc", 1, 5),
                st("kr_win_casement_lit", 2, 5),
                st("kr_win_veranda", 5, 5),
                st("kr_win_balc", 6, 5),
                # Ground floor (row 6)
                st("m011_prop_piloti_bay_2x1", 1, 6),
                st("kr_door_villa_1x1", 3, 6),
                st("m011_prop_villa_plaque_1x1", 4, 6),
                st("kr_win_veranda", 5, 6),
                st("kr_win_casement_lit", 6, 6),
            ],
        },

        # 16. Solar-roof detached house (7x6)
        {
            "id": "m011_16_solar_detached",
            "nameKo": "태양광 지붕 단독주택",
            "nameEn": "Solar-Roof Detached House",
            "category": "residential",
            "style": "kr_townhouse",
            "interior": "house",
            "width": 7,
            "height": 6,
            "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1, "label": "대문"}],
            "tags": ["태양광", "단독주택", "친환경주택", "모던주택", "solar-roof", "detached", "eco-home"],
            "stamps": [
                *sloped_roof("gl_roof_steel", 0, 0, 7, 3),
                *walls("kr_wall_apt", 0, 3, 5, 7),
                # Twin solar panel arrays grounded cleanly on solid roof slope row 1
                st("kr_prop_solar_2x1", 1, 1),
                st("kr_prop_solar_2x1", 4, 1),
                # Upper facade (rows 3..4)
                st("m011_win_villa_balc_2x1", 1, 3),
                st("kr_win_veranda", 4, 3),
                st("kr_win_veranda", 5, 3),
                st("kr_win_casement_lit", 1, 4),
                st("kr_win_casement", 2, 4),
                st("kr_win_balc", 5, 4),
                # Ground floor (row 5)
                st("m011_prop_villa_plaque_1x1", 1, 5),
                st("m011_door_gate_yangok_2x1", 2, 5),
                st("kr_win_casement_lit", 5, 5),
            ],
        },

        # 17. 5F elevator modern villa (8x10)
        {
            "id": "m011_17_elevator_5f_villa",
            "nameKo": "5층 엘리베이터 신축 빌라",
            "nameEn": "5F Elevator Modern Villa",
            "category": "residential",
            "style": "kr_piloti",
            "interior": "apartment",
            "width": 8,
            "height": 10,
            "doorEvents": [{"x": 3, "y": 9, "w": 2, "h": 1, "label": "엘리베이터 로비"}],
            "tags": ["5층빌라", "엘리베이터", "신축빌라", "필로티", "elevator-villa", "5f", "modern"],
            "stamps": [
                deck("kr_deck_conc", 0, 0, 8, 3),
                *walls("kr_wall_apt", 0, 3, 9, 8),
                # Rooftop elevator machine room penthouse + HVACs + antenna
                st("gl_prop_penthouse_2x2", 3, 0),
                st("kr_prop_hvac", 1, 1),
                st("kr_prop_hvac", 6, 1),
                st("kr_prop_antenna", 6, 0),
                # 5F..2F symmetrical modern elevator villa facade (rows 3..8)
                st("m011_win_villa_balc_2x1", 1, 3),
                st("m011_win_stairwell_1x2", 3, 3),
                st("kr_win_casement", 4, 3),
                st("m011_win_villa_balc_2x1", 5, 3),
                st("kr_win_veranda", 1, 4),
                st("kr_win_ribbon", 2, 4),
                st("kr_win_casement_lit", 4, 4),
                st("kr_win_ribbon", 5, 4),
                st("kr_win_veranda", 6, 4),
                st("m011_win_villa_balc_2x1", 1, 5),
                st("m011_win_stairwell_1x2", 3, 5),
                st("kr_win_casement", 4, 5),
                st("m011_win_villa_balc_2x1", 5, 5),
                st("kr_win_veranda", 1, 6),
                st("kr_win_casement_lit", 2, 6),
                st("kr_win_casement", 4, 6),
                st("kr_win_casement_lit", 5, 6),
                st("kr_win_veranda", 6, 6),
                st("m011_win_villa_balc_2x1", 1, 7),
                st("m011_win_stairwell_1x2", 3, 7),
                st("kr_win_casement_lit", 4, 7),
                st("m011_win_villa_balc_2x1", 5, 7),
                st("kr_win_ribbon", 1, 8),
                st("kr_win_ribbon", 2, 8),
                st("kr_win_casement", 4, 8),
                st("kr_win_ribbon", 5, 8),
                st("kr_win_ribbon", 6, 8),
                # 1F Piloti parking flanking central security elevator lobby (row 9)
                st("m011_prop_piloti_bay_2x1", 1, 9),
                st("kr_door_apt_2x1", 3, 9),
                st("m011_prop_piloti_bay_2x1", 5, 9),
            ],
        },

        # 18. Courtyard brick family home (10x6)
        {
            "id": "m011_18_courtyard_brick_home",
            "nameKo": "중정형 적벽돌 가족 주택",
            "nameEn": "Courtyard Brick Family Home",
            "category": "residential",
            "style": "kr_yangok",
            "interior": "house",
            "width": 10,
            "height": 6,
            "doorEvents": [{"x": 4, "y": 5, "w": 2, "h": 1, "label": "중정 대문"}],
            "tags": ["중정주택", "적벽돌", "가족주택", "마당집", "courtyard", "brick-home", "family"],
            "stamps": [
                # Left terracotta-roofed wing (x=0..3, y=0..5)
                *sloped_roof("kr_roof_terracotta", 0, 0, 4, 2),
                *walls("kr_wall_brick", 0, 2, 5, 4),
                # Right terracotta-roofed wing (x=6..9, y=0..5)
                *sloped_roof("kr_roof_terracotta", 6, 0, 4, 2),
                *walls("kr_wall_brick", 6, 2, 5, 4),
                # Recessed central courtyard link (x=4..5, y=1..5)
                deck("kr_deck_green", 4, 1, 2, 2),
                *walls("kr_wall_brick", 4, 3, 5, 2),
                # Grounded rooftop chimneys on side wings
                st("kr_prop_chimney", 1, 0),
                st("kr_prop_chimney", 8, 0),
                # Left wing facade
                st("kr_win_veranda", 1, 2),
                st("kr_win_casement_lit", 2, 2),
                st("m011_win_villa_balc_2x1", 1, 3),
                st("kr_win_casement", 1, 4),
                st("kr_win_casement_lit", 2, 4),
                st("kr_win_casement", 1, 5),
                st("m011_prop_villa_plaque_1x1", 2, 5),
                # Right wing facade
                st("kr_win_casement", 7, 2),
                st("kr_win_veranda", 8, 2),
                st("m011_win_villa_balc_2x1", 7, 3),
                st("kr_win_casement_lit", 7, 4),
                st("kr_win_casement", 8, 4),
                st("kr_win_casement_lit", 7, 5),
                st("kr_win_casement", 8, 5),
                # Central courtyard link facade + gate
                st("gl_win_arched", 4, 3),
                st("gl_win_arched", 5, 3),
                st("kr_win_shop_2x1", 4, 4),
                st("m011_door_gate_yangok_2x1", 4, 5),
            ],
        },

        # 19. Stone-plinth urban house (6x6)
        {
            "id": "m011_19_stone_plinth_house",
            "nameKo": "석재 기단 도심 주택",
            "nameEn": "Stone-Plinth Urban House",
            "category": "residential",
            "style": "kr_yangok",
            "interior": "house",
            "width": 6,
            "height": 6,
            "doorEvents": [
                {"x": 4, "y": 5, "w": 1, "h": 1, "label": "현관"},
                {"x": 1, "y": 5, "w": 2, "h": 1, "label": "지하 차고"},
            ],
            "tags": ["석재기단", "도심주택", "반지하차고", "적벽돌", "stone-plinth", "urban-house"],
            "stamps": [
                *sloped_roof("kr_roof_metal_green", 0, 0, 6, 2),
                # Upper brick residential volume + lower heavy stone plinth base
                *walls("kr_wall_brick", 0, 2, 3, 6, include_gf=False),
                *walls("gl_wall_sandstone", 0, 4, 5, 6, include_gf=True),
                # Grounded chimney
                st("kr_prop_chimney", 4, 0),
                # Upper brick facade (rows 2..3)
                st("m011_win_villa_balc_2x1", 2, 2),
                st("kr_win_casement_lit", 1, 3),
                st("kr_win_veranda", 2, 3),
                st("kr_win_casement", 4, 3),
                # Stone plinth base (rows 4..5)
                st("kr_win_veranda", 1, 4),
                st("kr_win_casement", 2, 4),
                st("kr_win_casement_lit", 4, 4),
                st("kr_door_shutter_2x1", 1, 5),
                st("m011_prop_villa_plaque_1x1", 3, 5),
                st("kr_door_villa_1x1", 4, 5),
            ],
        },

        # 20. Neighborhood sharehouse villa (9x7)
        {
            "id": "m011_20_sharehouse_villa",
            "nameKo": "동네 셰어하우스 빌라",
            "nameEn": "Neighborhood Sharehouse Villa",
            "category": "residential",
            "style": "kr_villa",
            "interior": "villa",
            "width": 9,
            "height": 7,
            "doorEvents": [{"x": 4, "y": 6, "w": 2, "h": 1, "label": "셰어하우스 현관"}],
            "tags": ["셰어하우스", "코리빙", "옥상라운지", "청년주택", "sharehouse", "coliving", "villa"],
            "stamps": [
                deck("kr_deck_green", 0, 0, 9, 3),
                # Warm cream sharehouse upper floors + grounded red-brick 1F community base
                *walls("kr_wall_sangga", 0, 3, 5, 9, include_gf=False),
                *walls("kr_wall_brick", 0, 6, 6, 9, include_gf=True),
                # Lively rooftop community deck props
                st("kr_prop_oktapbang_2x2", 1, 0),
                st("kr_prop_tank_steel", 3, 1),
                st("kr_prop_solar_2x1", 6, 0),
                st("m011_prop_rooftop_drying_2x1", 4, 1),
                st("kr_prop_hvac", 7, 1),
                # Upper sharehouse rooms (rows 3..5)
                st("m011_win_villa_balc_2x1", 1, 3),
                st("kr_win_casement_lit", 4, 3),
                st("m011_win_villa_balc_2x1", 6, 3),
                st("kr_win_balc", 1, 4),
                st("kr_win_casement_lit", 2, 4),
                st("m011_win_stairwell_1x2", 4, 4),
                st("m011_win_villa_balc_2x1", 6, 4),
                st("kr_awning_orange_2x1", 1, 5),
                st("kr_win_veranda", 6, 5),
                st("kr_win_casement_lit", 7, 5),
                # 1F community lounge + main entrance (row 6)
                st("kr_win_shop_2x1", 1, 6),
                st("m011_prop_villa_plaque_1x1", 3, 6),
                st("kr_door_sangga_2x1", 4, 6),
                st("kr_win_casement_lit", 7, 6),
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
