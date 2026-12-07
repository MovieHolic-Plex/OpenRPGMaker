"""Global Modern 2,000 Pack `m021_cn_hutong_siheyuan` — Beijing Hutong & Renovated Siheyuan (20 Buildings).

Authors 6 bespoke `m021_*` Beijing hutong/siheyuan 16px modular parts + 20 distinct
Beijing hutong & renovated courtyard siheyuan buildings into:
  tiledata/modern-city/global2000/packs/m021_cn_hutong_siheyuan/

Run:
    PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/packs/m021_cn_hutong_siheyuan.py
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

PACK_ID = "m021_cn_hutong_siheyuan"
PACK_CODE = "m021"
REGION = "cn"
PACK_TITLE = "중국 베이징 후퉁·사합원 20종"
PARTS_DIR = PACKS_ROOT / PACK_ID / "parts"


# ---------------------------------------------------------------------------
# 6 Bespoke Beijing Hutong & Siheyuan Parts (`m021_*`)
# ---------------------------------------------------------------------------

def make_m021_door_hutong_glass_2x1() -> Image.Image:
    """32x16 renovated Beijing hutong timber-and-glass courtyard entrance (flush bottom row)."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_md, st_hi = rc("stone", 0), rc("stone", 1), rc("stone", 3), rc("stone", 5)
    dw_out, dw_md = rc("darkwood", 1), rc("darkwood", 3)
    r_lo, r_md, r_hi = rc("red", 1), rc("red", 2), rc("red", 3)
    gl_dk, gl_md, gl_lt, gl_hi = rc("glass", 1), rc("glass", 2), rc("glass", 4), rc("glass", 5)
    warm_lo, warm_hi = rc("cedar", 3), rc("yellow", 4)
    gold = rc("yellow", 5)

    # Grey-brick projecting lintel & vermilion lacquered beam header (y=0..3)
    _fill(im, 1, 0, 31, 1, st_out)
    _fill(im, 1, 1, 31, 2, st_hi)
    _fill(im, 2, 2, 30, 3, r_md)
    _fill(im, 3, 2, 29, 3, r_hi)
    _fill(im, 1, 3, 31, 4, dw_out)

    # Outer carved grey-brick jamb piers + timber door frame
    _fill(im, 2, 4, 5, 15, st_out)
    _fill(im, 3, 4, 5, 14, st_md)
    _fill(im, 3, 4, 4, 14, st_hi)
    _fill(im, 27, 4, 30, 15, st_out)
    _fill(im, 27, 4, 29, 14, st_md)
    _fill(im, 28, 4, 29, 14, st_lo)

    _fill(im, 5, 4, 27, 14, dw_out)
    _fill(im, 6, 4, 26, 14, r_lo)

    # Twin modern full-height glass door leaves framed in darkwood
    for dx0, dx1 in ((7, 15), (17, 25)):
        _fill(im, dx0, 5, dx1, 14, gl_md)
        _fill(im, dx0, 5, dx1, 7, gl_dk)
        _fill(im, dx0, 11, dx1, 14, warm_lo)  # warm wooden interior floor glow
        for k in range(4):
            _set(im, dx0 + 1 + k, 10 - k, gl_hi if k % 2 == 0 else gl_lt)
        _set(im, dx0 + 4, 6, warm_hi)

    # Center timber stile + brass bar handles
    _fill(im, 15, 4, 17, 14, dw_out)
    _fill(im, 13, 8, 14, 11, gold)
    _fill(im, 18, 8, 19, 11, gold)
    _fill(im, 6, 4, 26, 5, dw_md)

    # Flush grey-stone threshold doorstep (y=14..15)
    _fill(im, 1, 14, 31, 15, st_hi)
    _fill(im, 2, 15, 30, 16, st_md)
    _set(im, 1, 15, st_out)
    _set(im, 30, 15, st_out)
    return im


def make_m021_win_moon_1x1() -> Image.Image:
    """16x16 Beijing siheyuan circular moon-window (`月洞窗` / `漏窗`) with lattice."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_md, st_hi = rc("stone", 0), rc("stone", 2), rc("stone", 4), rc("stone", 5)
    dw_out, wd_md = rc("darkwood", 1), rc("wood", 3)
    r_md = rc("red", 2)
    cr_lo, cr_md, cr_hi = rc("cream", 3), rc("cream", 5), rc("cream", 6)
    warm = rc("yellow", 4)

    # Circular carved grey-brick surround (centered at 7.5, 7.5)
    cx, cy = 7.5, 7.5
    for y in range(1, 15):
        for x in range(1, 15):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 <= 44.0:
                if d2 > 34.0:
                    _set(im, x, y, st_out)
                elif d2 > 24.0:
                    col = st_hi if (x + y) < 15 else (st_md if y < 12 else st_lo)
                    _set(im, x, y, col)
                elif d2 > 18.0:
                    _set(im, x, y, r_md if y < 11 else dw_out)
                else:
                    col = cr_hi if (x + y) < 13 else (cr_md if y < 10 else cr_lo)
                    _set(im, x, y, col)

    # Delicate wooden lattice cross & central diamond inside the moon circle
    for x in range(4, 12):
        _set(im, x, 7, wd_md)
        _set(im, x, 8, dw_out)
    for y in range(4, 12):
        _set(im, 7, y, wd_md)
        _set(im, 8, y, dw_out)
    _set(im, 7, 7, warm)
    _set(im, 8, 7, cr_hi)
    _set(im, 6, 5, cr_hi)
    _set(im, 9, 5, cr_hi)
    return im


def make_m021_win_hutong_bay_2x1() -> Image.Image:
    """32x16 renovated Beijing hutong wide timber-and-glass showcase bay window."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    st_out, st_lo, st_md, st_hi = rc("stone", 0), rc("stone", 1), rc("stone", 3), rc("stone", 5)
    dw_out, wd_md = rc("darkwood", 1), rc("wood", 3)
    r_md, r_hi = rc("red", 2), rc("red", 3)
    gl_dk, gl_md, gl_lt, gl_hi, gl_top = (
        rc("glass", 1), rc("glass", 3), rc("glass", 4), rc("glass", 5), rc("glass", 6)
    )
    warm_lo, warm_hi, cr_hi = rc("cedar", 2), rc("yellow", 4), rc("cream", 6)

    # Carved grey-brick top lintel + crimson-trimmed darkwood window frame
    _fill(im, 1, 1, 31, 14, dw_out)
    _fill(im, 2, 1, 30, 2, st_hi)
    _fill(im, 2, 2, 30, 3, r_md)
    _fill(im, 3, 2, 16, 3, r_hi)
    _fill(im, 2, 3, 30, 13, wd_md)

    # Three bright glass showcase bays with warm interior ambiance
    _fill(im, 3, 3, 29, 12, gl_md)
    _fill(im, 3, 3, 29, 5, gl_dk)
    _fill(im, 11, 5, 21, 10, gl_lt)
    _fill(im, 3, 10, 29, 12, warm_lo)

    # Hanging interior warm cafe/gallery lamps
    for lx in (6, 15, 24):
        _set(im, lx, 5, warm_hi)
        _set(im, lx + 1, 5, cr_hi)
        _set(im, lx, 6, warm_hi)

    # Crisp top-left diagonal daylight reflections
    for k in range(5):
        _set(im, 4 + k, 9 - k, gl_hi)
        _set(im, 13 + k, 9 - k, gl_top if k < 2 else gl_hi)
        _set(im, 22 + k, 9 - k, gl_hi)

    # Darkwood mullions dividing 3 bays
    _fill(im, 10, 3, 12, 13, dw_out)
    _fill(im, 20, 3, 22, 13, dw_out)
    _fill(im, 11, 3, 12, 12, wd_md)
    _fill(im, 21, 3, 22, 12, wd_md)

    # Carved grey-brick window sill
    _fill(im, 1, 13, 31, 14, st_hi)
    _fill(im, 1, 14, 31, 15, st_md)
    _fill(im, 2, 15, 30, 16, st_lo)
    return im


def make_m021_sign_hutong_plaque_2x1() -> Image.Image:
    """32x16 Beijing black-lacquer carved courtyard plaque signboard (`匾额`) with gold script & red seal."""
    im = Image.new("RGBA", (32, 16), TRANSPARENT)
    k_out, k_bg = rc("kuro", 1), rc("kuro", 2)
    dw_md, cd_hi = rc("darkwood", 2), rc("cedar", 4)
    g_lo, g_md, g_hi = rc("rooftile", 4), rc("yellow", 4), rc("yellow", 5)
    r_seal = rc("red", 3)
    st_out = rc("stone", 0)

    # Top mounting brackets
    _fill(im, 6, 1, 8, 3, st_out)
    _fill(im, 24, 1, 26, 3, st_out)

    # Molded darkwood & gold-beaded plaque border (x=1..31, y=2..14)
    _fill(im, 1, 2, 31, 14, dw_md)
    _fill(im, 2, 3, 30, 13, g_lo)
    _fill(im, 2, 3, 30, 4, cd_hi)
    _fill(im, 3, 4, 29, 12, k_bg)
    _fill(im, 3, 4, 29, 5, k_out)

    # Gold corner brackets
    for sx, sy in ((3, 4), (28, 4), (3, 11), (28, 11)):
        _set(im, sx, sy, g_hi)

    # Red vermilion calligraphy stamp seal on left
    _fill(im, 5, 6, 7, 10, r_seal)
    _set(im, 5, 6, rc("red", 4))

    # Three crisp golden Chinese calligraphy glyph blocks
    for idx, gx in enumerate((9, 15, 21)):
        _fill(im, gx, 6, gx + 4, 7, g_hi)
        _fill(im, gx + 1, 6, gx + 3, 10, g_md)
        if idx == 0:
            _fill(im, gx, 8, gx + 4, 9, g_hi)
            _set(im, gx, 10, g_md)
            _set(im, gx + 3, 10, g_hi)
        elif idx == 1:
            _fill(im, gx, 6, gx + 1, 10, g_hi)
            _fill(im, gx + 3, 6, gx + 4, 10, g_md)
            _fill(im, gx + 1, 9, gx + 3, 10, g_hi)
        else:
            _set(im, gx, 8, g_hi)
            _set(im, gx + 3, 8, g_hi)
            _fill(im, gx, 10, gx + 4, 11, g_hi)

    # Subtle bottom cast shadow
    _fill(im, 2, 14, 30, 15, st_out)
    return im


def make_m021_prop_stone_drum_1x1() -> Image.Image:
    """16x16 Beijing siheyuan carved grey-stone gate drum (`抱鼓石 / 门墩`), flush on bottom row."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    st_out, st_lo, st_md, st_hi, st_top = (
        rc("stone", 0), rc("stone", 1), rc("stone", 3), rc("stone", 5), rc("stone", 6)
    )
    ib_lo = rc("ibushi", 1)

    # Rounded carved upper drum scroll (x=4..12, y=3..11)
    _fill(im, 5, 3, 11, 4, st_out)
    _fill(im, 4, 4, 12, 10, st_out)
    _fill(im, 5, 4, 11, 10, st_md)
    _fill(im, 5, 4, 10, 6, st_hi)
    _set(im, 6, 4, st_top)
    _set(im, 7, 4, st_top)
    # Spiral relief carving motif on drum face
    _fill(im, 6, 6, 10, 9, st_lo)
    _fill(im, 7, 6, 9, 8, st_top)
    _set(im, 8, 7, st_md)

    # Carved lotus waist collar (y=10..12)
    _fill(im, 3, 10, 13, 12, st_out)
    _fill(im, 4, 10, 12, 11, st_hi)
    _fill(im, 4, 11, 12, 12, st_lo)

    # Grounded stepped rectangular granite plinth flush to bottom row (y=12..16)
    _fill(im, 2, 12, 14, 16, st_out)
    _fill(im, 3, 12, 13, 13, st_top)
    _fill(im, 3, 13, 13, 15, st_md)
    _fill(im, 3, 14, 13, 15, ib_lo)
    return im


def make_m021_prop_pomegranate_pot_1x1() -> Image.Image:
    """16x16 Beijing siheyuan glazed ceramic planter with flowering pomegranate shrub (`石榴盆景`)."""
    im = Image.new("RGBA", (16, 16), TRANSPARENT)
    t_out, t_lo, t_md, t_hi = rc("teal", 0), rc("teal", 1), rc("teal", 3), rc("teal", 4)
    st_hi = rc("stone", 5)
    soil = rc("soil", 1)
    dw = rc("darkwood", 2)
    f_dk, f_md, f_hi, f_top = rc("foliage", 2), rc("foliage", 3), rc("foliage", 4), rc("foliage", 5)
    r_md, r_hi = rc("red", 3), rc("red", 4)
    or_hi = rc("orange", 4)

    # Glazed teal-jade ceramic courtyard pot flush on bottom row (x=3..13, y=10..16)
    _fill(im, 3, 10, 13, 16, t_out)
    _fill(im, 2, 10, 14, 12, t_out)
    _fill(im, 3, 10, 13, 11, st_hi)  # bright ceramic lip rim
    _fill(im, 4, 11, 12, 15, t_md)
    _fill(im, 4, 11, 7, 15, t_hi)
    _fill(im, 9, 12, 12, 15, t_lo)
    _fill(im, 5, 10, 11, 11, soil)

    # Twisted woody bonsai trunk rising from soil (y=6..10)
    _fill(im, 7, 7, 9, 11, dw)
    _set(im, 6, 8, dw)
    _set(im, 9, 8, dw)

    # Lush rounded foliage crown (y=2..9)
    crown = [
        (5, 2, f_hi), (6, 2, f_top), (7, 2, f_top), (8, 2, f_hi), (9, 2, f_md),
        (4, 3, f_hi), (5, 3, f_top), (6, 3, f_hi), (7, 3, f_hi), (8, 3, f_top), (9, 3, f_hi), (10, 3, f_md),
        (3, 4, f_md), (4, 4, f_hi), (5, 4, f_md), (6, 4, f_hi), (7, 4, f_md), (8, 4, f_hi), (9, 4, f_md), (10, 4, f_hi), (11, 4, f_dk),
        (3, 5, f_md), (4, 5, f_hi), (5, 5, f_hi), (6, 5, f_md), (7, 5, f_hi), (8, 5, f_md), (9, 5, f_hi), (10, 5, f_md), (11, 5, f_dk),
        (4, 6, f_dk), (5, 6, f_md), (6, 6, f_hi), (7, 6, f_md), (8, 6, f_md), (9, 6, f_dk), (10, 6, f_dk),
        (4, 7, f_dk), (5, 7, f_md), (6, 7, f_dk), (9, 7, f_md), (10, 7, f_dk),
        (5, 8, f_dk), (10, 8, f_dk),
    ]
    for lx, ly, col in crown:
        _set(im, lx, ly, col)

    # Crimson pomegranate fruits/blossoms nestled in canopy
    for px, py, col in ((5, 4, r_hi), (6, 4, r_md), (9, 3, or_hi), (10, 5, r_hi), (4, 6, r_md), (8, 6, r_hi)):
        _set(im, px, py, col)
    return im


def build_bespoke_parts() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "m021_door_hutong_glass_2x1": make_m021_door_hutong_glass_2x1,
        "m021_win_moon_1x1": make_m021_win_moon_1x1,
        "m021_win_hutong_bay_2x1": make_m021_win_hutong_bay_2x1,
        "m021_sign_hutong_plaque_2x1": make_m021_sign_hutong_plaque_2x1,
        "m021_prop_stone_drum_1x1": make_m021_prop_stone_drum_1x1,
        "m021_prop_pomegranate_pot_1x1": make_m021_prop_pomegranate_pot_1x1,
    }
    for pid, fn in builders.items():
        save_modern_part(fn(), PARTS_DIR / f"{pid}.png", check_dark0=True)


# ---------------------------------------------------------------------------
# Stamp Macro Helpers
# ---------------------------------------------------------------------------

def cn_roof(x: int, y: int, w: int, rows: int = 3, prefix: str = "cn_roof_grey") -> list[dict[str, Any]]:
    """Emit >=2 rows of 3/4 Chinese sloped roof (ridge + 0..N slopes + eave)."""
    assert rows >= 2, "Roof must have >= 2 rows"
    out: list[dict[str, Any]] = [
        {"macro": "wall_span", "x": x, "y": y, "w": w, "left": f"{prefix}_ridge_l", "mids": [f"{prefix}_ridge_m"], "right": f"{prefix}_ridge_r"},
    ]
    for r in range(1, rows - 1):
        out.append({
            "macro": "wall_span", "x": x, "y": y + r, "w": w,
            "left": f"{prefix}_slope_l", "mids": [f"{prefix}_slope_mA", f"{prefix}_slope_mB"], "right": f"{prefix}_slope_r",
        })
    out.append({
        "macro": "wall_span", "x": x, "y": y + rows - 1, "w": w,
        "left": f"{prefix}_eave_l", "mids": [f"{prefix}_eave_m"], "right": f"{prefix}_eave_r",
    })
    return out


def flat_deck(x: int, y: int, w: int, h: int, prefix: str = "cn_deck_tile") -> dict[str, Any]:
    """Emit >=2-row 9-slice parapet roof deck."""
    assert h >= 2 and w >= 2
    return {
        "macro": "deck_9slice", "x": x, "y": y, "w": w, "h": h,
        "nw": f"{prefix}_nw", "n": f"{prefix}_n", "ne": f"{prefix}_ne",
        "w_edge": f"{prefix}_w", "center": [f"{prefix}_cA", f"{prefix}_cB"], "e_edge": f"{prefix}_e",
        "sw": f"{prefix}_sw", "s": f"{prefix}_s", "se": f"{prefix}_se",
    }


def wall_block(x: int, y0: int, y1: int, w: int, prefix: str = "cn_wall_hutong", *, has_gf: bool = True) -> list[dict[str, Any]]:
    """Emit opaque wall rows from y0..y1 inclusive (with ground-floor plinth on y1 if has_gf)."""
    out: list[dict[str, Any]] = []
    for gy in range(y0, y1 + 1):
        if has_gf and gy == y1:
            out.append({
                "macro": "wall_span", "x": x, "y": gy, "w": w,
                "left": f"{prefix}_gf_l", "mids": [f"{prefix}_gf_m"], "right": f"{prefix}_gf_r",
            })
        else:
            out.append({
                "macro": "wall_span", "x": x, "y": gy, "w": w,
                "left": f"{prefix}_l", "mids": [f"{prefix}_mA", f"{prefix}_mB"], "right": f"{prefix}_r",
            })
    return out


def st(part: str, x: int, y: int) -> dict[str, Any]:
    return {"part": part, "x": x, "y": y}


# ---------------------------------------------------------------------------
# 20 Distinct Beijing Hutong & Renovated Siheyuan Courtyard Buildings
# ---------------------------------------------------------------------------

def build_20_buildings() -> list[dict[str, Any]]:
    buildings: list[dict[str, Any]] = []

    # 1. Classic grey-brick siheyuan gatehouse (7x6)
    buildings.append({
        "id": "m021_siheyuan_gatehouse",
        "nameKo": "베이징 청벽돌 사합원 대문채",
        "nameEn": "Classic Grey-Brick Siheyuan Gatehouse",
        "category": "residential",
        "style": "cn-hutong-siheyuan",
        "interior": "house",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["hutong", "siheyuan", "gatehouse", "beijing", "grey-brick", "후퉁", "사합원", "대문채", "청벽돌"],
        "stamps": [
            *cn_roof(0, 0, 7, rows=3, prefix="cn_roof_grey"),
            *wall_block(0, 3, 5, 7, "cn_wall_hutong"),
            st("m021_sign_hutong_plaque_2x1", 2, 3),
            st("cn_win_lattice", 1, 4),
            st("cn_win_lattice", 5, 4),
            st("cn_prop_lanterns_2x1", 2, 4),
            st("cn_door_crimson_2x1", 2, 5),
            st("m021_prop_stone_drum_1x1", 1, 5),
            st("m021_prop_stone_drum_1x1", 4, 5),
            st("m021_prop_pomegranate_pot_1x1", 0, 5),
            st("m021_prop_pomegranate_pot_1x1", 6, 5),
        ],
    })

    # 2. Renovated hutong coffee bar (8x6)
    buildings.append({
        "id": "m021_hutong_coffee_bar",
        "nameKo": "리모델링 후퉁 커피 바",
        "nameEn": "Renovated Hutong Coffee Bar",
        "category": "commercial",
        "style": "cn-hutong-siheyuan",
        "interior": "cafe",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["hutong", "coffee", "cafe", "renovated", "beijing", "후퉁카페", "커피바", "리모델링"],
        "stamps": [
            *cn_roof(0, 0, 8, rows=3, prefix="cn_roof_grey"),
            *wall_block(0, 3, 5, 8, "cn_wall_hutong"),
            st("gl_prop_skylight_2x1", 3, 1),
            st("m021_sign_hutong_plaque_2x1", 3, 3),
            st("m021_win_moon_1x1", 1, 3),
            st("m021_win_moon_1x1", 6, 3),
            st("m021_win_hutong_bay_2x1", 1, 4),
            st("m021_win_hutong_bay_2x1", 5, 4),
            st("cn_prop_lanterns_2x1", 3, 4),
            st("m021_door_hutong_glass_2x1", 3, 5),
            st("m021_prop_pomegranate_pot_1x1", 0, 5),
            st("m021_prop_pomegranate_pot_1x1", 7, 5),
        ],
    })

    # 3. Courtyard boutique hotel (11x8)
    buildings.append({
        "id": "m021_courtyard_boutique_hotel",
        "nameKo": "베이징 사합원 부티크 호텔",
        "nameEn": "Siheyuan Courtyard Boutique Hotel",
        "category": "hospitality",
        "style": "cn-hutong-siheyuan",
        "interior": "inn",
        "width": 11,
        "height": 8,
        "doorEvents": [{"x": 4, "y": 7, "w": 2, "h": 1}],
        "tags": ["siheyuan", "hotel", "boutique", "courtyard", "beijing", "사합원호텔", "부티크호텔", "중정"],
        "stamps": [
            # Rear elevated main hall (cols 1..9, rows 0..7)
            *cn_roof(1, 0, 9, rows=3, prefix="cn_roof_crimson"),
            *wall_block(1, 3, 7, 9, "cn_wall_hutong"),
            # Left projecting courtyard wing (cols 0..3, rows 3..7)
            *cn_roof(0, 3, 4, rows=2, prefix="cn_roof_grey"),
            *wall_block(0, 5, 7, 4, "cn_wall_hutong"),
            # Right projecting courtyard wing (cols 7..10, rows 3..7)
            *cn_roof(7, 3, 4, rows=2, prefix="cn_roof_grey"),
            *wall_block(7, 5, 7, 4, "cn_wall_hutong"),
            st("gl_prop_skylight_2x1", 4, 1),
            st("cn_sign_gold_red_2x1", 4, 3),
            st("cn_win_lattice", 1, 5),
            st("cn_win_casement_lit", 2, 5),
            st("cn_win_casement_lit", 8, 5),
            st("cn_win_lattice", 9, 5),
            st("m021_win_hutong_bay_2x1", 4, 5),
            st("m021_win_moon_1x1", 1, 6),
            st("m021_win_moon_1x1", 9, 6),
            st("cn_prop_lanterns_2x1", 4, 6),
            st("cn_door_crimson_2x1", 4, 7),
            st("m021_prop_stone_drum_1x1", 3, 7),
            st("m021_prop_stone_drum_1x1", 6, 7),
            st("m021_prop_pomegranate_pot_1x1", 0, 7),
            st("m021_prop_pomegranate_pot_1x1", 10, 7),
        ],
    })

    # 4. 2F hutong residence (7x7)
    buildings.append({
        "id": "m021_hutong_2f_residence",
        "nameKo": "2층 베이징 후퉁 주택",
        "nameEn": "2F Beijing Hutong Residence",
        "category": "residential",
        "style": "cn-hutong-siheyuan",
        "interior": "house",
        "width": 7,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["hutong", "2f", "residence", "house", "beijing", "2층후퉁", "후퉁주택", "민가"],
        "stamps": [
            # Full-width 2-story grey-brick Beijing hutong residence (2-row roof 0..1 + 5 wall rows 2..6)
            *cn_roof(0, 0, 7, rows=2, prefix="cn_roof_grey"),
            *wall_block(0, 2, 6, 7, "cn_wall_hutong"),
            st("cn_prop_hvac", 5, 1),
            st("cn_win_casement_lit", 1, 2),
            st("cn_win_balc", 3, 2),
            st("cn_win_casement", 5, 2),
            st("cn_win_lattice", 1, 4),
            st("cn_win_casement_lit", 3, 4),
            st("cn_win_lattice", 5, 4),
            st("cn_awning_teal_2x1", 2, 5),
            st("cn_door_crimson_2x1", 2, 6),
            st("m021_prop_stone_drum_1x1", 1, 6),
            st("m021_prop_pomegranate_pot_1x1", 5, 6),
        ],
    })

    # 5. Crimson-door merchant house (8x6)
    buildings.append({
        "id": "m021_crimson_merchant_house",
        "nameKo": "주칠대문 베이징 상인 저택",
        "nameEn": "Crimson-Door Merchant House",
        "category": "residential",
        "style": "cn-hutong-siheyuan",
        "interior": "house",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["siheyuan", "merchant", "crimson-door", "beijing", "주칠대문", "상인저택", "사합원"],
        "stamps": [
            *cn_roof(0, 0, 8, rows=3, prefix="cn_roof_crimson"),
            *wall_block(0, 3, 5, 8, "cn_wall_hutong"),
            st("cn_sign_gold_red_2x1", 3, 3),
            st("m021_win_moon_1x1", 1, 3),
            st("m021_win_moon_1x1", 6, 3),
            st("cn_win_lattice", 1, 4),
            st("cn_win_lattice", 6, 4),
            st("cn_prop_lanterns_2x1", 3, 4),
            st("cn_door_crimson_2x1", 3, 5),
            st("m021_prop_stone_drum_1x1", 2, 5),
            st("m021_prop_stone_drum_1x1", 5, 5),
            st("m021_prop_pomegranate_pot_1x1", 0, 5),
            st("m021_prop_pomegranate_pot_1x1", 7, 5),
        ],
    })

    # 6. Hutong calligraphy gallery (8x6)
    buildings.append({
        "id": "m021_calligraphy_gallery",
        "nameKo": "후퉁 서예·화랑 갤러리",
        "nameEn": "Hutong Calligraphy Gallery",
        "category": "cultural",
        "style": "cn-hutong-siheyuan",
        "interior": "museum",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["hutong", "calligraphy", "gallery", "art", "beijing", "서예", "화랑", "갤러리"],
        "stamps": [
            *cn_roof(0, 0, 8, rows=3, prefix="cn_roof_grey"),
            *wall_block(0, 3, 5, 8, "cn_wall_tonglau"),
            st("gl_prop_skylight_2x1", 3, 1),
            st("m021_sign_hutong_plaque_2x1", 3, 3),
            st("m021_win_moon_1x1", 1, 4),
            st("m021_win_moon_1x1", 6, 4),
            st("m021_door_hutong_glass_2x1", 3, 5),
            st("m021_prop_pomegranate_pot_1x1", 1, 5),
            st("m021_prop_pomegranate_pot_1x1", 6, 5),
        ],
    })

    # 7. Neighborhood dumpling shop (7x5)
    buildings.append({
        "id": "m021_hutong_dumpling_shop",
        "nameKo": "골목 만두·자오쯔 가게",
        "nameEn": "Neighborhood Hutong Dumpling Shop",
        "category": "commercial",
        "style": "cn-hutong-siheyuan",
        "interior": "restaurant",
        "width": 7,
        "height": 5,
        "doorEvents": [{"x": 4, "y": 4, "w": 2, "h": 1}],
        "tags": ["hutong", "dumpling", "jiaozi", "restaurant", "beijing", "만두집", "자오쯔", "골목식당"],
        "stamps": [
            *cn_roof(0, 0, 7, rows=2, prefix="cn_roof_grey"),
            *wall_block(0, 2, 4, 7, "cn_wall_hutong"),
            st("cn_sign_gold_red_2x1", 1, 2),
            st("cn_prop_lanterns_2x1", 4, 2),
            st("cn_awning_red_2x1", 1, 3),
            st("cn_awning_red_2x1", 4, 3),
            st("cn_win_shop_2x1", 1, 4),
            st("cn_door_shop_2x1", 4, 4),
            st("m021_prop_pomegranate_pot_1x1", 0, 4),
        ],
    })

    # 8. Alley teahouse (8x6)
    buildings.append({
        "id": "m021_alley_teahouse",
        "nameKo": "후퉁 골목 전통 찻집",
        "nameEn": "Hutong Alley Traditional Teahouse",
        "category": "commercial",
        "style": "cn-hutong-siheyuan",
        "interior": "cafe",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["hutong", "teahouse", "tea", "alley", "beijing", "찻집", "다관", "후퉁찻집"],
        "stamps": [
            # Lower east tea annex (cols 5..7, rows 2..5) stamped first
            *cn_roof(5, 2, 3, rows=2, prefix="cn_roof_grey"),
            *wall_block(5, 4, 5, 3, "cn_wall_hutong"),
            # Main west teahouse hall (cols 0..5, rows 0..5)
            *cn_roof(0, 0, 6, rows=3, prefix="cn_roof_crimson"),
            *wall_block(0, 3, 5, 6, "cn_wall_hutong"),
            st("m021_sign_hutong_plaque_2x1", 2, 3),
            st("cn_win_lattice", 1, 4),
            st("cn_win_lattice", 4, 4),
            st("m021_win_moon_1x1", 6, 4),
            st("cn_prop_lanterns_2x1", 2, 4),
            st("cn_door_crimson_2x1", 2, 5),
            st("m021_prop_pomegranate_pot_1x1", 0, 5),
            st("m021_prop_pomegranate_pot_1x1", 6, 5),
        ],
    })

    # 9. Solar-water-heater hutong home (6x5)
    buildings.append({
        "id": "m021_solar_hutong_home",
        "nameKo": "태양열 온수기 후퉁 민가",
        "nameEn": "Solar-Water-Heater Hutong Home",
        "category": "residential",
        "style": "cn-hutong-siheyuan",
        "interior": "house",
        "width": 6,
        "height": 5,
        "doorEvents": [{"x": 3, "y": 4, "w": 2, "h": 1}],
        "tags": ["hutong", "solar", "home", "residential", "beijing", "태양열온수기", "후퉁민가", "서민주택"],
        "stamps": [
            *cn_roof(0, 0, 6, rows=2, prefix="cn_roof_grey"),
            *wall_block(0, 2, 4, 6, "cn_wall_hutong"),
            st("cn_prop_solar_2x1", 1, 1),
            st("cn_prop_sat_dish", 4, 1),
            st("cn_win_balc", 1, 2),
            st("cn_win_casement_lit", 3, 2),
            st("cn_win_casement", 4, 2),
            st("cn_prop_hvac", 1, 3),
            st("cn_door_crimson_2x1", 3, 4),
            st("m021_prop_pomegranate_pot_1x1", 0, 4),
        ],
    })

    # 10. Modern glass-annex siheyuan (10x7)
    buildings.append({
        "id": "m021_glass_annex_siheyuan",
        "nameKo": "현대 유리 별채 사합원",
        "nameEn": "Modern Glass-Annex Siheyuan",
        "category": "commercial",
        "style": "cn-hutong-siheyuan",
        "interior": "office",
        "width": 10,
        "height": 7,
        "doorEvents": [{"x": 2, "y": 6, "w": 2, "h": 1}],
        "tags": ["siheyuan", "modern", "glass-annex", "renovated", "beijing", "유리별채", "현대사합원", "리노베이션"],
        "stamps": [
            # Right modern flat-deck glass annex (cols 6..9, rows 2..6) stamped first
            flat_deck(6, 2, 4, 2, "cn_deck_conc"),
            *wall_block(6, 4, 6, 4, "cn_wall_glass"),
            # Left classic grey-tile siheyuan hall (cols 0..6, rows 0..6)
            *cn_roof(0, 0, 7, rows=3, prefix="cn_roof_grey"),
            *wall_block(0, 3, 6, 7, "cn_wall_hutong"),
            st("gl_prop_skylight_2x1", 2, 1),
            st("cn_prop_hvac", 8, 2),
            st("m021_sign_hutong_plaque_2x1", 2, 3),
            st("cn_win_lattice", 1, 4),
            st("cn_win_lattice", 5, 4),
            st("m021_win_hutong_bay_2x1", 2, 4),
            st("cn_win_ribbon", 7, 4),
            st("cn_win_ribbon", 8, 4),
            st("m021_win_hutong_bay_2x1", 7, 5),
            st("m021_door_hutong_glass_2x1", 2, 6),
            st("m021_prop_stone_drum_1x1", 1, 6),
            st("m021_prop_pomegranate_pot_1x1", 5, 6),
            st("m021_prop_pomegranate_pot_1x1", 9, 6),
        ],
    })

    # 11. Brick corner noodle shop (6x6)
    buildings.append({
        "id": "m021_corner_noodle_shop",
        "nameKo": "벽돌 코너 국수·자장면 가게",
        "nameEn": "Brick Corner Hutong Noodle Shop",
        "category": "commercial",
        "style": "cn-hutong-siheyuan",
        "interior": "restaurant",
        "width": 6,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["hutong", "noodle", "zhajiangmian", "brick", "corner", "국수집", "자장면", "벽돌상가"],
        "stamps": [
            *cn_roof(0, 0, 6, rows=2, prefix="cn_roof_grey"),
            *wall_block(0, 2, 5, 6, "cn_wall_shikumen"),
            st("cn_prop_solar_2x1", 2, 1),
            st("cn_sign_gold_red_2x1", 1, 2),
            st("cn_sign_neon_hk_1x2", 5, 2),
            st("cn_win_casement_lit", 1, 3),
            st("cn_win_casement_lit", 3, 3),
            st("cn_awning_red_2x1", 1, 4),
            st("cn_awning_red_2x1", 3, 4),
            st("cn_win_shop_2x1", 1, 5),
            st("cn_door_shop_2x1", 3, 5),
        ],
    })

    # 12. Alley bookstore (7x5)
    buildings.append({
        "id": "m021_alley_bookstore",
        "nameKo": "후퉁 골목 독립 서점",
        "nameEn": "Hutong Alley Independent Bookstore",
        "category": "commercial",
        "style": "cn-hutong-siheyuan",
        "interior": "shop",
        "width": 7,
        "height": 5,
        "doorEvents": [{"x": 4, "y": 4, "w": 2, "h": 1}],
        "tags": ["hutong", "bookstore", "bookshop", "alley", "beijing", "서점", "독립서점", "후퉁서점"],
        "stamps": [
            *cn_roof(0, 0, 7, rows=2, prefix="cn_roof_grey"),
            *wall_block(0, 2, 4, 7, "cn_wall_hutong"),
            st("m021_sign_hutong_plaque_2x1", 2, 2),
            st("m021_win_moon_1x1", 5, 2),
            st("m021_win_hutong_bay_2x1", 1, 3),
            st("cn_prop_lanterns_2x1", 4, 3),
            st("m021_door_hutong_glass_2x1", 4, 4),
            st("m021_prop_pomegranate_pot_1x1", 0, 4),
            st("m021_prop_pomegranate_pot_1x1", 2, 4),
        ],
    })

    # 13. Jade & antique shop (7x6)
    buildings.append({
        "id": "m021_jade_antique_shop",
        "nameKo": "류리창 옥·골동품 상점",
        "nameEn": "Jade & Antique Curio Shop",
        "category": "commercial",
        "style": "cn-hutong-siheyuan",
        "interior": "shop",
        "width": 7,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["hutong", "jade", "antique", "curio", "liulichang", "옥상점", "골동품", "류리창"],
        "stamps": [
            *cn_roof(0, 0, 7, rows=3, prefix="cn_roof_crimson"),
            *wall_block(0, 3, 5, 7, "cn_wall_hutong"),
            st("cn_sign_gold_red_2x1", 2, 3),
            st("cn_win_lattice", 1, 3),
            st("cn_win_lattice", 5, 3),
            st("m021_win_moon_1x1", 1, 4),
            st("m021_win_moon_1x1", 5, 4),
            st("cn_awning_teal_2x1", 2, 4),
            st("cn_door_shikumen_2x1", 2, 5),
            st("m021_prop_stone_drum_1x1", 1, 5),
            st("m021_prop_stone_drum_1x1", 4, 5),
            st("m021_prop_pomegranate_pot_1x1", 6, 5),
        ],
    })

    # 14. Rooftop-terrace hutong pub (9x7)
    buildings.append({
        "id": "m021_rooftop_hutong_pub",
        "nameKo": "루프탑 테라스 후퉁 펍",
        "nameEn": "Rooftop-Terrace Hutong Pub",
        "category": "commercial",
        "style": "cn-hutong-siheyuan",
        "interior": "tavern",
        "width": 9,
        "height": 7,
        "doorEvents": [{"x": 3, "y": 6, "w": 2, "h": 1}],
        "tags": ["hutong", "pub", "bar", "rooftop", "terrace", "루프탑펍", "후퉁바", "테라스"],
        "stamps": [
            # Full rooftop garden/tile terrace deck (rows 0..2) over 2F+1F brick & hutong body
            flat_deck(0, 0, 9, 3, "cn_deck_garden"),
            *wall_block(0, 3, 4, 9, "cn_wall_shikumen", has_gf=False),
            *wall_block(0, 5, 6, 9, "cn_wall_hutong", has_gf=True),
            # Grounded terrace props on solid deck interior (y=1)
            st("m021_prop_pomegranate_pot_1x1", 1, 1),
            st("gl_prop_skylight_2x1", 3, 1),
            st("m021_prop_pomegranate_pot_1x1", 7, 1),
            st("cn_prop_hvac", 6, 1),
            # 2F bar facade
            st("m021_sign_hutong_plaque_2x1", 3, 3),
            st("cn_win_casement_lit", 1, 3),
            st("cn_win_casement_lit", 7, 3),
            st("cn_sign_neon_hk_1x2", 8, 3),
            st("m021_win_hutong_bay_2x1", 1, 4),
            st("m021_win_hutong_bay_2x1", 5, 4),
            # 1F entrance row
            st("cn_prop_lanterns_2x1", 3, 5),
            st("m021_door_hutong_glass_2x1", 3, 6),
            st("m021_prop_pomegranate_pot_1x1", 0, 6),
            st("m021_prop_pomegranate_pot_1x1", 7, 6),
        ],
    })

    # 15. Twin-courtyard compound (12x8)
    buildings.append({
        "id": "m021_twin_courtyard_compound",
        "nameKo": "쌍중정 베이징 사합원 대저택",
        "nameEn": "Twin-Courtyard Siheyuan Compound",
        "category": "residential",
        "style": "cn-hutong-siheyuan",
        "interior": "house",
        "width": 12,
        "height": 8,
        "doorEvents": [
            {"x": 2, "y": 7, "w": 2, "h": 1},
            {"x": 8, "y": 7, "w": 2, "h": 1},
        ],
        "tags": ["siheyuan", "twin-courtyard", "compound", "beijing", "쌍중정", "대사합원", "복합주택"],
        "stamps": [
            # Central courtyard bridge gallery (cols 4..7, rows 2..7; 3-row tile deck 2..4) stamped first
            flat_deck(4, 2, 4, 3, "cn_deck_tile"),
            *wall_block(4, 5, 7, 4, "cn_wall_hutong"),
            # West courtyard pavilion (cols 0..4, rows 0..7)
            *cn_roof(0, 0, 5, rows=3, prefix="cn_roof_grey"),
            *wall_block(0, 3, 7, 5, "cn_wall_hutong"),
            # East courtyard pavilion (cols 7..11, rows 0..7)
            *cn_roof(7, 0, 5, rows=3, prefix="cn_roof_grey"),
            *wall_block(7, 3, 7, 5, "cn_wall_hutong"),
            # Rooftop solar heater & terrace greenery grounded on solid cells
            st("cn_prop_solar_2x1", 1, 1),
            st("gl_prop_skylight_2x1", 5, 3),
            st("cn_prop_solar_2x1", 9, 1),
            # Plaques, windows, lanterns
            st("m021_sign_hutong_plaque_2x1", 1, 3),
            st("m021_sign_hutong_plaque_2x1", 8, 3),
            st("cn_win_lattice", 1, 4),
            st("cn_win_lattice", 3, 4),
            st("cn_win_lattice", 8, 4),
            st("cn_win_lattice", 10, 4),
            st("m021_win_moon_1x1", 5, 5),
            st("m021_win_moon_1x1", 6, 5),
            st("cn_prop_lanterns_2x1", 2, 6),
            st("cn_prop_lanterns_2x1", 8, 6),
            # Twin crimson gates + stone drums
            st("cn_door_crimson_2x1", 2, 7),
            st("cn_door_crimson_2x1", 8, 7),
            st("m021_prop_stone_drum_1x1", 1, 7),
            st("m021_prop_stone_drum_1x1", 10, 7),
            st("m021_prop_pomegranate_pot_1x1", 5, 7),
            st("m021_prop_pomegranate_pot_1x1", 6, 7),
        ],
    })

    # 16. Narrow lane barber (5x5)
    buildings.append({
        "id": "m021_narrow_lane_barber",
        "nameKo": "좁은 골목 후퉁 이발소",
        "nameEn": "Narrow Lane Hutong Barber",
        "category": "commercial",
        "style": "cn-hutong-siheyuan",
        "interior": "shop",
        "width": 5,
        "height": 5,
        "doorEvents": [{"x": 3, "y": 4, "w": 1, "h": 1}],
        "tags": ["hutong", "barber", "narrow", "lane", "beijing", "이발소", "좁은골목", "후퉁이발소"],
        "stamps": [
            *cn_roof(0, 0, 5, rows=2, prefix="cn_roof_grey"),
            *wall_block(0, 2, 4, 5, "cn_wall_tonglau"),
            st("cn_sign_neon_teal_1x2", 4, 2),
            st("cn_win_casement_lit", 1, 2),
            st("cn_win_casement_lit", 2, 2),
            st("cn_awning_teal_2x1", 1, 3),
            st("cn_win_shop_2x1", 1, 4),
            st("cn_door_apt_1x1", 3, 4),
            st("m021_prop_pomegranate_pot_1x1", 0, 4),
        ],
    })

    # 17. Traditional medicine apothecary (8x6)
    buildings.append({
        "id": "m021_tcm_apothecary",
        "nameKo": "베이징 전통 한약방·중의원",
        "nameEn": "Traditional Chinese Medicine Apothecary",
        "category": "commercial",
        "style": "cn-hutong-siheyuan",
        "interior": "shop",
        "width": 8,
        "height": 6,
        "doorEvents": [{"x": 3, "y": 5, "w": 2, "h": 1}],
        "tags": ["hutong", "apothecary", "tcm", "medicine", "pharmacy", "한약방", "중의원", "약재상"],
        "stamps": [
            *cn_roof(0, 0, 8, rows=3, prefix="cn_roof_gold"),
            *wall_block(0, 3, 5, 8, "cn_wall_hutong"),
            st("cn_sign_gold_red_2x1", 3, 3),
            st("cn_win_lattice", 1, 3),
            st("cn_win_lattice", 6, 3),
            st("cn_win_lattice", 1, 4),
            st("cn_win_lattice", 6, 4),
            st("cn_prop_lanterns_2x1", 3, 4),
            st("cn_door_crimson_2x1", 3, 5),
            st("m021_prop_stone_drum_1x1", 2, 5),
            st("m021_prop_stone_drum_1x1", 5, 5),
            st("m021_prop_pomegranate_pot_1x1", 0, 5),
            st("m021_prop_pomegranate_pot_1x1", 7, 5),
        ],
    })

    # 18. Music bar siheyuan (9x6)
    buildings.append({
        "id": "m021_music_bar_siheyuan",
        "nameKo": "허우하이 사합원 뮤직 바",
        "nameEn": "Houhai Music Bar Siheyuan",
        "category": "commercial",
        "style": "cn-hutong-siheyuan",
        "interior": "tavern",
        "width": 9,
        "height": 6,
        "doorEvents": [{"x": 2, "y": 5, "w": 2, "h": 1}],
        "tags": ["siheyuan", "music-bar", "livehouse", "houhai", "beijing", "뮤직바", "라이브바", "허우하이"],
        "stamps": [
            # Right modern dark-glass live lounge wing (cols 5..8, rows 2..5) stamped first
            flat_deck(5, 2, 4, 2, "cn_deck_tile"),
            *wall_block(5, 4, 5, 4, "cn_wall_glass"),
            # Left classic grey-tile music bar hall (cols 0..5, rows 0..5)
            *cn_roof(0, 0, 6, rows=3, prefix="cn_roof_crimson"),
            *wall_block(0, 3, 5, 6, "cn_wall_hutong"),
            st("cn_prop_hvac", 7, 2),
            st("cn_sign_gold_red_2x1", 2, 3),
            st("cn_sign_neon_hk_1x2", 0, 3),
            st("cn_sign_neon_teal_1x2", 8, 4),
            st("cn_prop_lanterns_2x1", 2, 4),
            st("m021_win_hutong_bay_2x1", 6, 4),
            st("m021_door_hutong_glass_2x1", 2, 5),
            st("m021_prop_pomegranate_pot_1x1", 1, 5),
            st("m021_prop_pomegranate_pot_1x1", 5, 5),
        ],
    })

    # 19. Artist studio courtyard (10x7)
    buildings.append({
        "id": "m021_artist_studio_courtyard",
        "nameKo": "베이징 아티스트 스튜디오 사합원",
        "nameEn": "Beijing Artist Studio Courtyard",
        "category": "cultural",
        "style": "cn-hutong-siheyuan",
        "interior": "office",
        "width": 10,
        "height": 7,
        "doorEvents": [{"x": 5, "y": 6, "w": 2, "h": 1}],
        "tags": ["siheyuan", "artist", "studio", "courtyard", "beijing", "아티스트스튜디오", "작업실", "창작공간"],
        "stamps": [
            # Left garden-terrace white studio wing (cols 0..3, rows 2..6) stamped first
            flat_deck(0, 2, 4, 2, "cn_deck_garden"),
            *wall_block(0, 4, 6, 4, "cn_wall_xiaoqu"),
            # Main east pitched grey-brick studio hall (cols 3..9, rows 0..6)
            *cn_roof(3, 0, 7, rows=3, prefix="cn_roof_grey"),
            *wall_block(3, 3, 6, 7, "cn_wall_hutong"),
            st("gl_prop_skylight_2x1", 5, 1),
            st("m021_prop_pomegranate_pot_1x1", 1, 2),
            st("m021_sign_hutong_plaque_2x1", 5, 3),
            st("m021_win_moon_1x1", 8, 3),
            st("m021_win_hutong_bay_2x1", 1, 4),
            st("m021_win_hutong_bay_2x1", 4, 4),
            st("m021_win_hutong_bay_2x1", 7, 4),
            st("cn_win_arched", 1, 5),
            st("m021_door_hutong_glass_2x1", 5, 6),
            st("m021_prop_pomegranate_pot_1x1", 0, 6),
            st("m021_prop_pomegranate_pot_1x1", 4, 6),
            st("m021_prop_pomegranate_pot_1x1", 9, 6),
        ],
    })

    # 20. Grand Beijing courtyard manor (12x9)
    buildings.append({
        "id": "m021_grand_beijing_manor",
        "nameKo": "베이징 왕부 대사합원 저택",
        "nameEn": "Grand Beijing Courtyard Manor",
        "category": "landmark",
        "style": "cn-hutong-siheyuan",
        "interior": "museum",
        "width": 12,
        "height": 9,
        "doorEvents": [
            {"x": 3, "y": 8, "w": 2, "h": 1},
            {"x": 7, "y": 8, "w": 2, "h": 1},
        ],
        "tags": ["siheyuan", "manor", "wangfu", "grand", "landmark", "beijing", "왕부", "대사합원", "랜드마크"],
        "stamps": [
            # Upper 2F imperial gold-roofed main manor pavilion (cols 2..9, roof rows 0..2, walls rows 3..4)
            *cn_roof(2, 0, 8, rows=3, prefix="cn_roof_gold"),
            *wall_block(2, 3, 5, 8, "cn_wall_hutong", has_gf=False),
            # Full-width sweeping 1F grey-tile skirt roof (cols 0..11, rows 5..6)
            *cn_roof(0, 5, 12, rows=2, prefix="cn_roof_grey"),
            # Grand 1F grey-brick courtyard podium (cols 0..11, rows 7..8)
            *wall_block(0, 7, 8, 12, "cn_wall_hutong"),
            # Upper hall facade details
            st("cn_sign_gold_red_2x1", 5, 3),
            st("m021_win_moon_1x1", 3, 3),
            st("m021_win_moon_1x1", 8, 3),
            st("cn_win_lattice", 3, 4),
            st("cn_prop_lanterns_2x1", 5, 4),
            st("cn_win_lattice", 8, 4),
            # Grand 1F courtyard facade
            st("cn_win_lattice", 1, 7),
            st("cn_prop_lanterns_2x1", 3, 7),
            st("m021_win_moon_1x1", 5, 7),
            st("m021_win_moon_1x1", 6, 7),
            st("cn_prop_lanterns_2x1", 7, 7),
            st("cn_win_lattice", 10, 7),
            # Twin grand crimson doors flanked by carved stone gate drums & pomegranate planters
            st("cn_door_crimson_2x1", 3, 8),
            st("cn_door_crimson_2x1", 7, 8),
            st("m021_prop_stone_drum_1x1", 2, 8),
            st("m021_prop_stone_drum_1x1", 5, 8),
            st("m021_prop_stone_drum_1x1", 6, 8),
            st("m021_prop_stone_drum_1x1", 9, 8),
            st("m021_prop_pomegranate_pot_1x1", 0, 8),
            st("m021_prop_pomegranate_pot_1x1", 11, 8),
        ],
    })

    return buildings


def main() -> None:
    build_bespoke_parts()
    buildings = build_20_buildings()
    build_modern_pack(PACK_ID, PACK_CODE, REGION, PACK_TITLE, buildings)


if __name__ == "__main__":
    main()
